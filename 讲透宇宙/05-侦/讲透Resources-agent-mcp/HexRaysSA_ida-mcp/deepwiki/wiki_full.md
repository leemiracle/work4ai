# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [ida_mcp/mcp.py](ida_mcp/mcp.py)

</details>



`ida-mcp` is the official Hex-Rays IDA Model Context Protocol (MCP) server, acting as a lightweight distribution and integration adapter over the protocol-agnostic `ida-nexus` library [docs/ARCHITECTURE.md:3-8, README.md:1-3]. While Nexus owns core IDA process discovery, authenticated database services, leases, workers, and Python execution, `ida-mcp` owns the model-facing MCP protocol surface, semantic tracing, agent transcript correlation, dashboard rendering, and support log archives [docs/ARCHITECTURE.md:3-8].

The integration spans Python-based CLI command proxies (`ida_mcp/cli.py`), runtime tool routers (`ida_mcp/mcp.py`), TypeScript coding agent extensions, and agent-specific plugin manifests [docs/ARCHITECTURE.md:23-34].

```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["AI Coding Agent / Harness"]
        User["Reverse Engineer / Analyst"]
    end

    subgraph "Code Entity Space"
        TypeScriptExtension["TypeScript Agent Extension (ida-mcp.ts)"]
        CLIProxy["Python CLI Proxy (ida_mcp/cli.py)"]
        MCPCore["MCP Server & Tools (ida_mcp/mcp.py)"]
        GUILugin["IDA GUI Plugin (ida_mcp_plugin.py)"]
        Nexus["IDA Nexus Engine (ida_nexus)"]
    end

    User -->| "Invokes" | Agent
    Agent -->| "Spawns via stdio" | CLIProxy
    CLIProxy -->| "Dispatches" | MCPCore
    Agent -->| "Loads Extension" | TypeScriptExtension
    GUILugin -->| "Connects to" | Nexus
    MCPCore -->| "Delegates leases to" | Nexus
```
Sources: `docs/ARCHITECTURE.md:3-8`, `ida_mcp/mcp.py:1-10`, `README.md:1-24`

---

## Architecture and Integration Layers

The repository structures its components to serve both headless automation environments and interactive IDA Pro GUI sessions. The distribution packages Python scripts, manifest descriptors for major agent frameworks, and Node.js-based agent extensions [docs/ARCHITECTURE.md:3-8, README.md:1-115].

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Claude["Claude Code Client"]
        NL_Codex["Codex CLI Client"]
        NL_IDA["IDA Pro GUI Session"]
    end

    subgraph "Code Entity Space"
        ClaudeManifest[".claude-plugin/plugin.json"]
        CodexManifest[".codex-plugin/plugin.json"]
        IDAPlugin["ida_mcp_plugin.py"]
        CLIEntry["ida_mcp.cli:main"]
        MCPModule["ida_mcp.mcp:mcp"]
        NexusManager["ida_nexus.DatabaseManager"]

        NL_Claude -->| "Reads" | ClaudeManifest
        NL_Codex -->| "Reads" | CodexManifest
        NL_IDA -->| "Loads" | IDAPlugin
        ClaudeManifest -->| "Executes" | CLIEntry
        CodexManifest -->| "Executes" | CLIEntry
        CLIEntry -->| "Invokes" | MCPModule
        MCPModule -->| "Allocates lease" | NexusManager
    end
```
Sources: `docs/ARCHITECTURE.md:3-21`, `ida_mcp/mcp.py:73-84`, `README.md:1-75`

---

## Child Pages & Detailed Documentation

This parent page serves as a high-level summary. For deeper technical implementation details, consult the following child pages:

- **[Getting Started & Installation](#1.1)** — Covers installation workflows using `uvx`/`uv run ida-mcp`, `ida-hcli` plugin installation for the IDA GUI, agent marketplace configurations (Claude, Codex, Copilot, Pi, `omp`), standard `mcpServers` JSON parameters, and system environment prerequisites (IDA 9.4+, `idalib`, Python 3.11+) [README.md:1-120].
- **[System Architecture & Dependency Stack](#1.2)** — Explores the dependency layering from `idapro` down through `ida-domain`, `ida-nexus` (with `zeromcp`), and `ida-mcp`, along with the runtime topology of stdio and Streamable HTTP MCP sessions [docs/ARCHITECTURE.md:3-21, README.md:148-155].

Sources: `docs/ARCHITECTURE.md:3-139`, `README.md:1-155`

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)

</details>



## Purpose and Scope

This page covers the system requirements, installation workflows, agent marketplace setups, generic stdio configuration, and first commands for `ida-mcp`. The package acts as the official Hex-Rays IDA Model Context Protocol server adapter, providing command-line entry points, agent session hooks, and GUI integration plugins for AI coding agents and IDA Pro environments [README.md:1-3] [README.md:15-25].

---

## System Requirements & Environment Preparation

Before installing `ida-mcp` or its associated agent plugins, the host environment must satisfy core prerequisites enforced by the package metadata and runtime engine:

- **Python Version**: Python `>=3.11` is strictly required [ida-plugin.json:21] [README.md:12].
- **IDA Pro**: IDA version 9.4 or higher, equipped with `idalib` bindings [ida-plugin.json:9] [README.md:12].
- **Package Manager**: [uv](https://github.com/astral-sh/uv) (or `uvx`) must be available in the system `PATH` [README.md:9-11].
- **Version Control**: `git` must be installed in the system `PATH` [README.md:9-10].
- **Environment Hygiene**: Disabling competing or legacy IDA MCP servers is recommended to minimize namespace collisions and agent confusion [README.md:13].
- **Core Dependencies**: The package explicitly depends on `ida-nexus>=0.13.4` [ida-plugin.json:22-24], which implements the underlying session management and protocol adapters.

Sources: `ida-plugin.json` [ida-plugin.json:1-26], `README.md` [README.md:7-14]

---

## Installation Paths: Automatic & Manual

`ida-mcp` can be installed via automated CLI tools or manually through specific agent marketplace extensions and GUI manifests.

### Automatic Installation via `hcli`

Using the official [hcli](https://hcli.docs.hex-rays.com/) utility [README.md:17]:

```bash
uvx ida-hcli mcp install
# or if you have hcli installed:
hcli mcp install
```[README.md:19-23]

This provisions the GUI plugin and interactively offers installation for supported agent extensions [README.md:25].

### IDA GUI Plugin Manual Installation

To support live IDA Pro GUI instances, register the plugin via `ida-hcli` [README.md:33-41]:

```bash
uvx ida-hcli plugin install ida-mcp@https://github.com/HexRaysSA/ida-mcp
# or if you have hcli installed:
hcli plugin install ida-mcp@https://github.com/HexRaysSA/ida-mcp
```[README.md:37-41]

Without this GUI plugin (`ida_mcp_plugin.py` configured via `ida-plugin.json`), `ida-mcp` operates in headless mode [README.md:43] [ida-plugin.json:1-26].

### Agent Marketplace Installation Paths

- **Claude Code**:
  ```bash
  claude plugin marketplace add HexRaysSA/claude-marketplace
  claude plugin install ida-mcp@HexRaysSA
  claude plugin update ida-mcp@HexRaysSA
  ```[README.md:47-54]

- **Codex CLI**:
  ```bash
  codex plugin marketplace add HexRaysSA/codex-marketplace
  codex plugin add ida-mcp@HexRaysSA
  ```[README.md:56-63]

- **GitHub Copilot CLI**:
  ```bash
  copilot plugin marketplace add HexRaysSA/copilot-marketplace
  copilot plugin install ida-mcp@HexRaysSA
  copilot plugin update ida-mcp
  ```[README.md:65-74]

- **Pi**:
  ```bash
  pi install git:github.com/HexRaysSA/ida-mcp@latest
  pi update --extensions
  ```[README.md:76-83]

- **oh-my-pi (`omp`)**:
  ```bash
  omp plugin install github:HexRaysSA/ida-mcp#latest
  omp plugin upgrade
  ```[README.md:85-92]

Sources: `README.md` [README.md:15-93], `ida-plugin.json` [ida-plugin.json:1-26]

---

## Generic Stdio `mcpServers` JSON Configuration

For custom agent harnesses or environments not managed via official marketplaces, configure a standard `mcpServers` JSON entry [README.md:94-112]:

```json
{
  "mcpServers": {
    "ida": {
      "command": "uvx",
      "args": [
        "--exclude-newer=1s",
        "ida-mcp",
        "stdio",
        "--agent=my-agent"
      ]
    }
  }
}
```[README.md:98-112]

- **`uvx`**: Resolves the latest stable release from PyPI dynamically [README.md:114-115].
- **`--agent=my-agent`**: A custom label (e.g., `claude-code`, `cursor`) differentiating telemetry and dashboard sessions [README.md:117-119].

Sources: `README.md` [README.md:94-120]

---

## First Commands & CLI Usage

Verify installation by invoking the primary console script subcommands:

```bash
# MCP server over standard input/output
uvx ida-mcp stdio --agent=my-agent

# MCP server over Streamable HTTP transport
uvx ida-mcp http --host 127.0.0.1 --port 8737

# Inspect session logs in the local dashboard
uvx ida-mcp dashboard --open

# Export session logs as a support ZIP archive
uvx ida-mcp logs
```[README.md:124-136]

Sources: `README.md` [README.md:122-137]

---

## Architecture Topology: Natural Language to Code Entity Space

The following diagram bridges user prompts and agent sessions to the underlying execution modules (`ida_mcp.cli`, `ida_mcp.mcp`, and `ida_mcp_plugin.py`):

```mermaid
graph TD
    UserPrompt[""User Natural Language Prompt: Reverse sample.elf""] --> AgentHarness[""AI Coding Agent Plugin (.claude-plugin/plugin.json)""]
    AgentHarness --> StdioTransport[""Stdio Transport Session""]
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        ScriptEntry[""Console Script Entry: ida_mcp.cli:main""] --> SubcommandDispatch[""Lazy Command Dispatch: stdio / http / dashboard / logs / hook""]
        StdioTransport --> ScriptEntry
        SubcommandDispatch --> McpServerCore[""ida_mcp.mcp:McpServer & zeromcp""]
        McpServerCore --> DatabaseManager[""ida_nexus DatabaseManager Leases""]
        DatabaseManager --> IdalibEngine[""idalib / IDA 9.4+ Runtime""]
        IdalibEngine --> GuiPlugin[""ida_mcp_plugin.py & ida-plugin.json""]
    end

    GuiPlugin --> IDAGUI[""IDA Pro GUI Workspace""]
    IdalibEngine --> HeadlessAnalysis[""Headless Binary Analysis""]

    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```

Sources: `README.md` [README.md:1-137], `ida-plugin.json` [ida-plugin.json:1-26], `.claude-plugin/plugin.json` [.claude-plugin/plugin.json:1-39]

---

## Plugin Manifest & Dependency Resolution Pipeline

The following diagram outlines how packaging metadata (`pyproject.toml`, `ida-plugin.json`, and agent plugin descriptors) resolves dependencies through `uv` and links into active runtime sessions:

```mermaid
graph TD
    AgentMarketplaces[""Agent Marketplaces: Claude, Codex, Copilot, Pi, OMP""] --> PluginManifests[""Manifest Files: .claude-plugin/plugin.json & ida-plugin.json""]
    GenericConfig[""Generic mcpServers JSON Config""] --> UvSpawn[""uv run / uvx Command Resolution""]
    PluginManifests --> UvSpawn
    
    subgraph PackageResolution ["Package Resolution Space"]
        UvSpawn --> PyPI[""PyPI Registry""]
        PyPI --> IdaNexus[""ida-nexus>=0.13.4 Dependency""]
        IdaNexus --> PackageWheel[""ida-mcp Hatchling Wheel Target (pyproject.toml)""]
    end

    PackageResolution --> RuntimeReady[""Active zeromcp Transport Session Ready""]

    style PackageResolution fill:none,stroke:#000,stroke-width:2px
```

Sources: `ida-plugin.json` [ida-plugin.json:1-26], `.claude-plugin/plugin.json` [.claude-plugin/plugin.json:1-39], `README.md` [README.md:15-112]

---

# Page: System Architecture & Dependency Stack

# System Architecture & Dependency Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [ida_mcp/mcp.py](ida_mcp/mcp.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page defines the end-to-end system architecture of `ida-mcp`, detailing the dependency layering from underlying IDA disassembler bindings up to the agent-facing Model Context Protocol (MCP) distribution layer. It outlines the precise division of responsibility between the protocol-agnostic `ida-nexus` engine and the `ida-mcp` adapter repository, and maps the runtime topology for both `stdio` and Streamable HTTP MCP sessions.

---

## 1. Dependency Hierarchy and Layering

The `ida-mcp` package functions as an integration and distribution harness rather than an analysis engine. Core protocol handling, database leases, and IDA domain abstractions reside in downstream packages managed via dependency locks.

The dependency stack spans five core architectural layers, as defined in `uv.lock` and imported in `ida_mcp/mcp.py`:

1. **`idapro`**: Low-level Python bindings and entry points to the IDA Pro engine [`uv.lock:72-78`]().
2. **`ida-domain`**: High-level domain abstractions over IDA database primitives [`uv.lock:14-26`]().
3. **`zeromcp`**: Lightweight transport and serialization library for MCP communication [`uv.lock:29-36`]().
4. **`ida-nexus`**: Core execution engine integrating `ida-domain` and `zeromcp` to handle database discovery, leases, workers, and Python execution [`uv.lock:60-69`]().
5. **`ida-mcp`**: Top-level package consuming `ida-nexus` and providing the CLI adapter, semantic tracing, agent hooks, dashboard, and support log archives [`uv.lock:29-50`]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["AI Coding Agent Host"]
        GUI["IDA Pro GUI Instance"]
    end
    subgraph "CodeEntitySpace"
        TopLayer["ida-mcp (ida_mcp package)"]
        NexusLayer["ida-nexus (ida_nexus package)"]
        ZeroLayer["zeromcp (zeromcp package)"]
        DomainLayer["ida-domain (ida_domain package)"]
        IDAProLayer["idapro (idapro package)"]
    end
    Agent -->|"stdio or HTTP transport"| TopLayer
    TopLayer -->|"delegates execution"| NexusLayer
    NexusLayer -->|"protocol serialization"| ZeroLayer
    NexusLayer -->|"database queries"| DomainLayer
    DomainLayer -->|"native bindings"| IDAProLayer
    IDAProLayer -->|"interacts with"| GUI
```
*Title: Architecture Layering and Code Entity Mapping*

Sources: `uv.lock:1-78`, `ida_mcp/mcp.py:73-89`, `docs/ARCHITECTURE.md:1-21`

---

## 2. Division of Responsibility: Nexus vs. `ida-mcp`

To maintain a clean separation of concerns, `ida-mcp` delegates all domain logic, process discovery, and database management to `ida-nexus`.

| Component | Responsible Package | Key Responsibilities & Code References |
|---|---|---|
| **Core Protocol Surface & Tools** | `ida-nexus` / `ida_mcp` | `ida-nexus` defines the six core tools (`open_database`, `execute_python`, `reference`, `list_databases`, `save_database`, `close_database`) and database leases [`docs/ARCHITECTURE.md:38-51`](). `ida_mcp` wraps them via `zeromcp.McpServer` [`ida_mcp/mcp.py:127`](). |
| **Process Discovery & Leases** | `ida-nexus` | Owning IDA process discovery, authenticated database services, leases, workers, and execution via `ida_nexus.DatabaseManager` [`docs/ARCHITECTURE.md:3-7`](). |
| **Semantic Tracing & Sessions** | `ida-mcp` | Emitting schema-1 JSONL telemetry traces into `<IDA_MCP_STATE_DIR>/sessions/<server-id>.jsonl` [`docs/ARCHITECTURE.md:63-78`](). |
| **Dashboard & Archives** | `ida-mcp` | Rendering local traces with agent transcripts via `ida_mcp/dashboard.py` and bundling support ZIP archives via `ida_mcp/logs.py` [`docs/ARCHITECTURE.md:96-127`](). |
| **Agent Hooks & Extensions** | `ida-mcp` | Rewriting agent pre-tool payloads via `ida_mcp/hooks.py` and providing the TypeScript coding-agent extension [`docs/ARCHITECTURE.md:85-91`](). |

Sources: `docs/ARCHITECTURE.md:1-139`, `ida_mcp/mcp.py:73-128`

---

## 3. Runtime Topology of Stdio and Streamable HTTP MCP Sessions

MCP clients communicate with `ida-mcp` either through process-spawned `stdio` transport or Streamable HTTP sessions. 

When invoked via `stdio`, the client spawns `uv run ida-mcp stdio` (or via agent plugin configurations), establishing bidirectional pipes (`stdin`, `stdout`, `stderr`). For HTTP transports, `serve_http` starts an endpoint where `DatabaseManager` handles active leases.

```mermaid
sequenceDiagram
    autonumber
    participant Agent as "AI Coding Agent Host"
    participant CLI as "ida_mcp.mcp CLI Proxy"
    participant Nexus as "ida_nexus.DatabaseManager"
    participant Domain as "ida-domain & idapro"
    
    Agent->>CLI: "stdio spawn or HTTP request"
    CLI->>Nexus: "Initialize DatabaseManager lease"
    Nexus->>Agent: "Register ZeroMCP server capabilities"
    loop MCP Session
        Agent->>CLI: "JSON-RPC tool call (e.g., execute_python)"
        CLI->>Nexus: "Dispatch tool via DatabaseManager"
        Nexus->>Domain: "Execute database analysis"
        Domain-->>Nexus: "Return execution result"
        Nexus-->>CLI: "Format response & trace event"
        CLI-->>Agent: "JSON-RPC response"
    end
    Agent->>CLI: "Disconnect or shutdown signal"
    CLI->>Nexus: "Release leases & close handles"
```
*Title: Runtime Topology and Session Flow*

Sources: `docs/ARCHITECTURE.md:10-22`, `ida_mcp/mcp.py:73-128`

---

# Page: Python MCP Server (ida_mcp)

# Python MCP Server (ida_mcp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [ida_mcp/__init__.py](ida_mcp/__init__.py)
- [ida_mcp/cli.py](ida_mcp/cli.py)
- [ida_mcp/mcp.py](ida_mcp/mcp.py)

</details>



The `ida_mcp` Python package is the official Hex-Rays IDA Model Context Protocol (MCP) server implementation. It provides command-line argument parsing, server execution over standard input/output (`stdio`) or Streamable HTTP using `zeromcp`, tool definitions backed by `ida_nexus`, semantic trace logging, support log archiving, agent hook payload rewriting, and IDA GUI integration.

For detailed deep-dives into each subsystem, refer to the child pages:
- [CLI & Subcommands](#2.1) — Argument parsing and lazy command dispatch (`ida_mcp/cli.py`).
- [MCP Server Core & Tools](#2.2) — `zeromcp` integration, tool decorators, and core database management (`ida_mcp/mcp.py`).
- [Dashboard](#2.3) — Stdlib-only session and transcript correlation renderer (`ida_mcp/dashboard.py`).
- [Support Log Archives](#2.4) — Schema-1 ZIP archive packaging and checksum mapping (`ida_mcp/logs.py`).
- [Agent Hooks (hook command)](#2.5) — Rewriting agent `PreToolUse` payloads for transcript injection (`ida_mcp/hooks.py`).
- [IDA GUI Plugin & Python Packaging](#2.6) — Plugin lifecycle, manifest configuration, and Hatchling wheel setup.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["Command-Line Interface"]
        Server["MCP Server & Tools"]
        Tracing["Semantic Tracing & State"]
    end

    subgraph "Code Entity Space"
        CliMain["ida_mcp/cli.py:main()"]
        StdioFn["ida_mcp/mcp.py:serve_stdio()"]
        HttpFn["ida_mcp/mcp.py:serve_http()"]
        TraceLogger["ida_mcp/mcp.py:_TraceLogger"]
        PathsFn["ida_mcp/paths.py:get_mcp_state_dir()"]
    end

    CLI --> CliMain
    Server --> StdioFn
    Server --> HttpFn
    Tracing --> TraceLogger
    Tracing --> PathsFn

    style CLI fill:none
    style Server fill:none
    style Tracing fill:none
    style CliMain fill:none
    style StdioFn fill:none
    style HttpFn fill:none
    style TraceLogger fill:none
    style PathsFn fill:none
```
*Sources: [ida_mcp/cli.py:1-165](), [ida_mcp/mcp.py:1-128](), [ida_mcp/paths.py:1-50]()*

---

## 2.1. CLI & Subcommands

The `ida_mcp/cli.py` module defines the `ida-mcp` console script entry point. It uses `argparse` with lazy command dispatch to avoid initializing heavy downstream libraries (such as `idalib` or `ida_nexus`) when running lightweight administrative commands like log exporting or hook rewriting [ida_mcp/cli.py:1-165]().

Supported subcommands include `stdio`, `http`, `dashboard`, `logs`, and `hook` [ida_mcp/cli.py:9-15](). Common server configuration flags—such as `--database`, `--agent`, and `--idle-timeout`—are shared between `stdio` and `http` modes to control startup database attachment and worker lease cleanup [ida_mcp/cli.py:53-80]().

For complete details on argument parsing and command handlers, see [CLI & Subcommands](#2.1).

*Sources: [ida_mcp/cli.py:1-166]*

---

## 2.2. MCP Server Core & Tools

The core MCP server is implemented in `ida_mcp/mcp.py` using the `zeromcp` library (`McpServer`) [ida_mcp/mcp.py:88-128](). It exposes six core tools (`open_database`, `execute_python`, `reference`, `list_databases`, `save_database`, and `close_database`) that wrap the `ida_nexus` API to inspect and manipulate binary files in IDA Pro [ida_mcp/mcp.py:1-10]().

Database leases, autoanalysis, cancellation, and shutdown procedures are managed via `DatabaseManager` [ida_mcp/mcp.py:73-84](). Idle timeouts can be configured via `IDA_MCP_IDLE_TIMEOUT` to automatically release inactive idalib workers [ida_mcp/mcp.py:54-118]().

For detailed information on tool implementations and database lifecycles, see [MCP Server Core & Tools](#2.2).

*Sources: [ida_mcp/mcp.py:1-128]*

### 2.2.1. Tool Metadata & Snapshots

Tools are annotated with metadata describing their read-only or destructive hints, ensuring safe interaction models for coding agents [ida_mcp/mcp.py:1-10](). Tool definitions and metadata signatures are verified against golden snapshots (`tests/snapshots/mcp_metadata.json`) in the test suite via `test_tool_metadata.py`.

For details on schema generation and metadata annotations, see [MCP Server Core & Tools](#2.2).

*Sources: [ida_mcp/mcp.py:1-10]*

### 2.2.2. Semantic Tracing & Session State

`_TraceLogger` in `ida_mcp/mcp.py` records thread-safe semantic traces in a schema-1 JSONL format [ida_mcp/mcp.py:146-191](). Traces capture tool calls, execution metadata, and `call_id` correlations [ida_mcp/mcp.py:175-206](). State directories and paths are resolved via `ida_mcp/paths.py`, honoring environment variables such as `IDA_MCP_STATE_DIR` and `IDAUSR` [ida_mcp/mcp.py:52-63]().

For details on tracing schemas and directory resolution, see [MCP Server Core & Tools](#2.2).

*Sources: [ida_mcp/mcp.py:52-206]*

---

## 2.3. Dashboard

The `ida_mcp/dashboard.py` module provides a standard-library-only web and terminal renderer that correlates session traces with coding agent transcripts (Claude, Codex, Copilot, Pi, OMP) [ida_mcp/dashboard.py:1-50](). It computes cost estimations, task execution times, and provides granular session detail views.

For complete details on dashboard views and metrics calculation, see [Dashboard](#2.3).

*Sources: [ida_mcp/dashboard.py:1-50]*

---

## 2.4. Support Log Archives

The `ida_mcp/logs.py` module packages MCP session logs and Nexus worker logs into a schema-1 ZIP archive (`ida-mcp-logs`) [ida_mcp/logs.py:1-50](). It generates an `ida-mcp-logs.json` table of contents containing checksums, reference mappings, and enforces safe extraction rules [ida_mcp/logs.py:1-50]().

For details on archive structure and extraction safety, see [Support Log Archives](#2.4).

*Sources: [ida_mcp/logs.py:1-50]*

---

## 2.5. Agent Hooks (`hook command`)

The `ida_mcp/hooks.py` module implements payload rewriting for agent `PreToolUse` hooks (Claude, Codex, Copilot) [ida_mcp/hooks.py:1-50](). It intercepts tool invocation requests and injects `<agent-kind>_session_path` transcript metadata directly into the MCP tool arguments [ida_mcp/hooks.py:1-50]().

For implementation details and hook command integration, see [Agent Hooks (hook command)](#2.5).

*Sources: [ida_mcp/hooks.py:1-50]*

---

## 2.6. IDA GUI Plugin & Python Packaging

When operating inside an interactive IDA Pro session, `ida_mcp_plugin.py` manages the plugin lifecycle (`PLUGIN_ENTRY`) [ida_mcp_plugin.py:1-31](). Metadata and dependencies are defined in `ida-plugin.json` (specifying supported IDA versions and Python dependencies) and `pyproject.toml` (using Hatchling for wheel builds with reproducible `uv.lock` pinning) [ida_mcp_plugin.py:1-31]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        GUIPlugin["IDA GUI Plugin Lifecycle"]
        Packaging["Python Package Distribution"]
    end

    subgraph "Code Entity Space"
        PluginEntry["ida_mcp_plugin.py:PLUGIN_ENTRY()"]
        PluginClass["ida_mcp_plugin.py:IDAMCPPlugin"]
        PyProject["pyproject.toml"]
        UvLock["uv.lock"]
    end

    GUIPlugin --> PluginEntry
    GUIPlugin --> PluginClass
    Packaging --> PyProject
    Packaging --> UvLock

    style GUIPlugin fill:none
    style Packaging fill:none
    style PluginEntry fill:none
    style PluginClass fill:none
    style PyProject fill:none
    style UvLock fill:none
```
*Sources: [ida_mcp_plugin.py:1-32]*

For details on packaging configurations and GUI plugin internals, see [IDA GUI Plugin & Python Packaging](#2.6).

*Sources: [ida_mcp_plugin.py:1-32]*

---

# Page: CLI & Subcommands

# CLI & Subcommands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [ida_mcp/__init__.py](ida_mcp/__init__.py)
- [ida_mcp/cli.py](ida_mcp/cli.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



## Purpose & Scope
This section covers the command-line interface implementation for the `ida-mcp` package residing in `ida_mcp/cli.py`. It provides argument parsing using Python's standard `argparse` library, enforces idle timeout validation, defines server configuration flags (`--database`, `--agent`, `--idle-timeout`, `--host`, `--port`, and `--path-prefix`), and executes lazy command dispatch across five core subcommands: `stdio`, `http`, `dashboard`, `logs`, and `hook` [ida_mcp/cli.py:1-165]().

---

## CLI Parser Architecture & Help Formatting

The root argument parser is constructed via `_parser()`, which defines the program name `ida-mcp`, sets up the description, and attaches subcommands registered in `_COMMAND_HELP` [ida_mcp/cli.py:9-36](). To ensure neat column alignment in help outputs, a custom `_HelpFormatter` calculates action max lengths based on the longest command name plus padding [ida_mcp/cli.py:18-25]().

```python
_COMMAND_HELP = {
    "stdio": "run the MCP server over standard input and output",
    "http": "run the MCP server over Streamable HTTP",
    "dashboard": "inspect MCP session logs",
    "logs": "export MCP session logs to a ZIP archive",
    "hook": "attach agent transcript metadata to a tool call",
}
```[ida_mcp/cli.py:9-15]()

Sources: `ida_mcp/cli.py:9-36`

---

## Server Flags & Timeout Validation

Common server options are injected into both `stdio` and `http` subcommands via `_add_server_arguments()` [ida_mcp/cli.py:53-81](). These arguments include:
- `--database`: Path to an executable or IDB/I64 file to open and activate upon startup [ida_mcp/cli.py:59-63]().
- `--agent`: Coding agent identifier to record in the session trace [ida_mcp/cli.py:64-68]().
- `--idle-timeout`: Floating-point duration in seconds after which managed `idalib` leases are released without requests. Zero disables idle release, while infinity or non-numeric strings are rejected [ida_mcp/cli.py:39-50, 69-79]().

```python
def _idle_timeout(value: str) -> float | None:
    try:
        timeout = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("idle timeout must be a number") from exc
    if timeout == 0:
        return None
    if not timeout > 0 or timeout == float("inf"):
        raise argparse.ArgumentTypeError(
            "idle timeout must be positive and finite, or zero to disable"
        )
    return timeout
```[ida_mcp/cli.py:39-50]()

Sources: `ida_mcp/cli.py:39-81`

---

## Subcommand Handlers & Lazy Dispatch

The `main()` entry point parses command-line arguments and dispatches execution using `_command(name)` [ida_mcp/cli.py:129-165](). Imports within `_command()` are deliberately deferred (lazy) so that ancillary commands (`dashboard`, `logs`, `hook`) do not initialize heavy `idalib`-facing modules unless invoked [ida_mcp/cli.py:129-148]().

- **`stdio`**: Invokes `_stdio_cli()`, parsing server arguments and calling `serve_stdio()` [ida_mcp/cli.py:82-96]().
- **`http`**: Invokes `_http_cli()`, parsing `--host`, `--port`, `--path-prefix`, and server arguments before calling `serve_http()` [ida_mcp/cli.py:99-126]().
- **`dashboard`**: Lazy-imports `ida_mcp.dashboard:cli` [ida_mcp/cli.py:136-139]().
- **`logs`**: Lazy-imports `ida_mcp.logs:main` [ida_mcp/cli.py:140-143]().
- **`hook`**: Lazy-imports `ida_mcp.hooks:cli` [ida_mcp/cli.py:144-147]().

Sources: `ida_mcp/cli.py:82-165`

---

## Data Flow and Execution Topology

The following diagrams illustrate the command dispatch flow and map natural language invocation commands to internal code entities in `ida_mcp/cli.py`.

### Subcommand Dispatch Flow

```mermaid
graph TD
    UserCmd["User Entry: ida-mcp COMMAND"] --> MainEntry["ida_mcp.cli:main()"]
    MainEntry --> CheckArgs{"Arguments Present?"}
    CheckArgs -- "No" --> RaiseExit["SystemExit (Error 2)"]
    CheckArgs -- "Yes" --> PopCommand["Pop Subcommand Name"]
    PopCommand --> Dispatcher["ida_mcp.cli:_command(name)"]
    
    Dispatcher -->|"stdio"| StdioHandler["ida_mcp.cli:_stdio_cli()"]
    Dispatcher -->|"http"| HttpHandler["ida_mcp.cli:_http_cli()"]
    Dispatcher -->|"dashboard"| DashHandler["ida_mcp.dashboard:cli"]
    Dispatcher -->|"logs"| LogsHandler["ida_mcp.logs:main"]
    Dispatcher -->|"hook"| HookHandler["ida_mcp.hooks:cli"]

    StdioHandler --> ServeStdio["ida_mcp.mcp:serve_stdio()"]
    HttpHandler --> ServeHttp["ida_mcp.mcp:serve_http()"]
```
Sources: `ida_mcp/cli.py:82-165`

### Natural Language Space to Code Entity Space Mapping

```mermaid
graph LR
    SubprocessStdio["Stdio Transport Execution"] --> StdioCli["ida_mcp.cli:_stdio_cli()"]
    HttpTransport["HTTP Server Daemon"] --> HttpCli["ida_mcp.cli:_http_cli()"]
    SessionInspection["Dashboard Log Viewer"] --> DashCli["ida_mcp.dashboard:cli"]
    LogArchiver["Support Log Export"] --> LogsMain["ida_mcp.logs:main"]
    AgentHookProxy["Agent Transcript PreToolUse Hook"] --> HookCli["ida_mcp.hooks:cli"]
    TimeoutParser["Timeout Validation Logic"] --> IdleTimeout["ida_mcp.cli:_idle_timeout()"]
```
Sources: `ida_mcp/cli.py:39-148`, `tests/test_cli.py:32-80`

---

# Page: MCP Server Core & Tools

# MCP Server Core & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_mcp/mcp.py](ida_mcp/mcp.py)
- [tests/test_mcp.py](tests/test_mcp.py)

</details>



## Purpose & Scope

The `ida_mcp/mcp.py` module serves as the primary Model Context Protocol (MCP) server implementation for `ida-mcp`. It establishes the protocol surface using `zeromcp`, implements core reverse engineering tools, and manages database lifecycles by delegating to `ida_nexus.DatabaseManager`. 

This page provides a high-level architectural overview of the server core, transport modes, tool registration, and database leasing mechanisms. For detailed specifications on tool metadata and semantic tracing, refer to the respective child pages:
- For tool annotations, read-only/destructive hints, and golden snapshots, see [Tool Metadata & Snapshots](#2.2.1).
- For JSONL tracing, buffering, and state directory resolution, see [Semantic Tracing & Session State](#2.2.2).

Sources: `ida_mcp/mcp.py:1-128`, `tests/test_mcp.py:18-84`

---

## Server Setup & Transports

The MCP server is initialized as an instance of `zeromcp.McpServer` named `"ida"`, utilizing package version metadata and predefined system instructions [ida_mcp/mcp.py:121-127](). 

The module supports two primary transport mechanisms for client communication:
1. **Standard I/O (`serve_stdio`)**: Spawns a synchronous or asynchronous transport over standard input/output streams, typically invoked by agent extensions via `uv run ida-mcp stdio`.
2. **Streamable HTTP (`serve_http` / `stop_http_server`)**: Exposes an HTTP endpoint with optional path prefixing, built on top of `DatabaseManager` lifecycle hooks [tests/test_mcp.py:18-81]().

Idle timeouts can be configured via the `IDA_MCP_IDLE_TIMEOUT` environment variable or CLI arguments, ensuring unmanaged worker instances release resources when abandoned [ida_mcp/mcp.py:95-117](). Additionally, `_unset_empty_environment_variables()` strips out empty overrides to prevent child processes from inheriting invalid settings [ida_mcp/mcp.py:66-70]().

```mermaid
graph TD
    Client["Client / Agent (stdio or HTTP)"] -->|"JSON-RPC Request"| McpServer["zeromcp.McpServer('ida')"]
    McpServer -->|"Transport Dispatch"| Dispatcher{Transport Type}
    Dispatcher -->|serve_stdio| Stdio["Standard I/O Transport"]
    Dispatcher -->|serve_http| Http["Streamable HTTP Transport"]
    Stdio --> CoreLogic["ida_mcp/mcp.py Tool Handlers"]
    Http --> CoreLogic
```
Sources: `ida_mcp/mcp.py:54-128`, `tests/test_mcp.py:18-84`

---

## The Tool Decorator & Core Tools

Tools are exposed to LLM clients through a custom `@tool` decorator that registers functions onto the `zeromcp.McpServer` instance while preventing builtin name collisions [tests/test_mcp.py:210-216](). 

The server exposes six core tools that map directly to underlying `ida-domain` and `ida_nexus` primitives:
- `open_database`: Attaches to a GUI database or shared `idalib` worker with customizable load options (`DatabaseOpenOptions`) [ida_mcp/mcp.py:4](), [tests/test_mcp.py:166-207]().
- `execute_python`: Runs arbitrary Python scripts against an active, loaded database [ida_mcp/mcp.py:5]().
- `reference`: Looks up active `ida-domain` API documentation and references [ida_mcp/mcp.py:6]().
- `list_databases`: Discovers registered GUI and `idalib` database instances [ida_mcp/mcp.py:7]().
- `save_database`: Explicitly commits changes to an active database [ida_mcp/mcp.py:8]().
- `close_database`: Releases the server's handle and lease on the database [ida_mcp/mcp.py:9]().

```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        LLM["Model Prompt / Tool Request"]
    end
    subgraph "Code Entity Space"
        LLM -->|"Call tool"| McpServer["zeromcp.McpServer"]
        McpServer -->|"Dispatch"| ToolDecorator["@tool Decorator"]
        ToolDecorator --> OpenDB["open_database()"]
        ToolDecorator --> ExecPy["execute_python()"]
        ToolDecorator --> Ref["reference()"]
        ToolDecorator --> ListDB["list_databases()"]
        ToolDecorator --> SaveDB["save_database()"]
        ToolDecorator --> CloseDB["close_database()"]
    end
```
Sources: `ida_mcp/mcp.py:1-10`, `tests/test_mcp.py:136-216`

---

## DatabaseManager Leases, Autoanalysis & Shutdown

Database interactions and worker orchestration are governed by `ida_nexus.DatabaseManager` [tests/test_mcp.py:18-27](). The manager handles:
- **Leases**: Tracking instance ownership and leasing states across multiple client requests.
- **Autoanalysis**: Managing IDA's background analysis queues upon opening databases.
- **Cancellation & Shutdown**: Gracefully interrupting long-running Python execution or database operations, and cleaning up server state via `_shutdown_server_state` [tests/test_mcp.py:39-84]().

Sources: `ida_mcp/mcp.py:73-84`, `tests/test_mcp.py:18-84`

---

## Child Pages

For further technical depth on specific components of `ida_mcp/mcp.py`, see:
- [Tool Metadata & Snapshots](#2.2.1)
- [Semantic Tracing & Session State](#2.2.2)

---

# Page: Tool Metadata & Snapshots

# Tool Metadata & Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_mcp/mcp.py](ida_mcp/mcp.py)
- [tests/snapshots/mcp_metadata.json](tests/snapshots/mcp_metadata.json)
- [tests/test_tool_metadata.py](tests/test_tool_metadata.py)

</details>



## Purpose and Scope

This page covers the technical implementation of tool metadata annotations, read-only and destructive behavior hints, and the golden snapshot verification pipeline in the `ida-mcp` server. It explains how tool decorators translate Python signatures and docstrings into Model Context Protocol (MCP) `tools/list` schemas, and how `tests/test_tool_metadata.py` uses `tests/snapshots/mcp_metadata.json` to prevent unintended protocol regressions.

---

## Tool Decorator & Metadata Annotations

The `ida-mcp` server builds its tool registry on top of the `zeromcp` package (`[ida_mcp/mcp.py:88]`). Tools are exposed to LLM clients via standard JSON-RPC `tools/list` requests. The tool decorator supports custom metadata extensions such as `title`, `read_only` (mapping to `annotations.readOnlyHint`), and other capability hints.

During server initialization, `McpServer` (`[ida_mcp/mcp.py:127]`) negotiates protocol capabilities and populates server instructions (`[ida_mcp/mcp.py:121-126]`). When clients query the tool manifest, each tool's argument schemas, output structures, titles, and hint flags are serialized into the MCP-compliant format tested by the test suite (`[tests/test_tool_metadata.py:99-129]`).

```mermaid
graph TD
    A["Natural Language Spec"] --> B["@mcp_api.tool(title='...', read_only=True)"]
    B --> C["McpServer.tools registry"]
    C --> D["tools/list JSON-RPC payload"]
    D --> E["tests/snapshots/mcp_metadata.json"]

    sub5["Sources: ida_mcp/mcp.py, tests/test_tool_metadata.py"]
    style sub5 fill:none,stroke:none
```
*Sources: [ida_mcp/mcp.py:88-128](), [tests/test_tool_metadata.py:99-128]()*

---

## Golden Snapshot Architecture (`tests/snapshots/mcp_metadata.json`)

The golden snapshot file `tests/snapshots/mcp_metadata.json` records the exact wire protocol output for both the `initialize` handshake and the `tools/list` method (`[tests/snapshots/mcp_metadata.json:1-174]`). 

The snapshot includes:
- **Server Information**: The server name (`"ida"`) and package version placeholder (`[tests/snapshots/mcp_metadata.json:13-16]()`).
- **Server Instructions**: Global behavioral instructions guiding LLM agents on when to use IDA Pro instead of CLI utilities like `objdump` or `readelf` (`[tests/snapshots/mcp_metadata.json:17]()`).
- **Tool Definitions**: Comprehensive JSON schemas for tools such as `open_database` (`[tests/snapshots/mcp_metadata.json:22-120]()`) and `execute_python` (`[tests/snapshots/mcp_metadata.json:122-172]()`), specifying parameter types, defaults, required keys, and output structures.

```mermaid
graph TD
    Init["initialize Request"] --> Snap["tests/snapshots/mcp_metadata.json"]
    ToolsList["tools/list Request"] --> Snap
    Snap --> Val["test_mcp_metadata_matches_snapshot()"]

    sub6["Sources: tests/snapshots/mcp_metadata.json"]
    style sub6 fill:none,stroke:none
```
*Sources: [tests/snapshots/mcp_metadata.json:1-174]()*

---

## Snapshot Testing & Verification (`tests/test_tool_metadata.py`)

The test module `tests/test_tool_metadata.py` ensures that protocol definitions remain stable across code refactors. 

The test harness uses `_served_metadata()` to simulate a live stdio session via in-memory buffers (`[tests/test_tool_metadata.py:29-73]()`):
1. Initializes a mock transport using `BytesIO` (`[tests/test_tool_metadata.py:53-56]`).
2. Dispatches an `initialize` JSON-RPC request targeting protocol version `2025-11-25` (`[tests/test_tool_metadata.py:41-49]`).
3. Sends the `notifications/initialized` handshake notification (`[tests/test_tool_metadata.py:50]`).
4. Requests `tools/list` and captures the structured output (`[tests/test_tool_metadata.py:51]`).

If metadata changes are intentional (e.g., adding a parameter or updating a tool description), developers can regenerate the golden file by setting an environment variable (`[tests/test_tool_metadata.py:85-88]`):
```bash
IDA_MCP_UPDATE_SNAPSHOTS=1 uv run pytest tests/test_tool_metadata.py
```

Additionally, `test_tool_decorator_forwards_title_and_annotations()` verifies that tool decorators correctly inject titles and read-only annotations into the served metadata registry (`[tests/test_tool_metadata.py:99-129]`).

```mermaid
graph TD
    Test["test_tool_metadata.py:test_mcp_metadata_matches_snapshot"] --> SF["_served_metadata()"]
    SF --> IO["BytesIO transport stream"]
    IO --> Srv["mcp_api.mcp.stdio()"]
    Srv --> Snap["tests/snapshots/mcp_metadata.json"]
    Snap --> Assert["Assert actual == expected"]

    sub7["Sources: tests/test_tool_metadata.py"]
    style sub7 fill:none,stroke:none
```
*Sources: [tests/test_tool_metadata.py:29-128]()*

---

# Page: Semantic Tracing & Session State

# Semantic Tracing & Session State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_mcp/mcp.py](ida_mcp/mcp.py)
- [ida_mcp/paths.py](ida_mcp/paths.py)
- [tests/test_paths.py](tests/test_paths.py)

</details>



## Purpose and Scope
This section details the semantic tracing architecture and session state management of the `ida_mcp` package. It covers the implementation of the thread-safe `_TraceLogger` class, the schema-1 JSONL trace format, lazy trace creation and record buffering, call ID correlation, agent session-path metadata handling, and filesystem state directory resolution handled by `ida_mcp/paths.py` with support for legacy Nexus sessions.

---

## 1. State Directory Resolution (`ida_mcp/paths.py`)
State persistence for `ida-mcp` is decoupled from `ida-nexus` to allow independent versioning and relocation. Filesystem path resolution is encapsulated in `ida_mcp/paths.py`.

The primary state directory defaults to IDA's user directory (`.idapro` on POSIX or `APPDATA/Hex-Rays/IDA Pro` on Windows), overridden by the `IDAUSR` environment variable, appending a `mcp/` subdirectory. This can be completely overridden by setting `IDA_MCP_STATE_DIR` (`STATE_DIR_ENVIRONMENT_VARIABLE`) [ida_mcp/paths.py:10-37]().

```mermaid
graph TD
    Env[EnvironmentVariable] -->|Check IDA_MCP_STATE_DIR| CustomState[Path: custom state dir]
    Env -->|Fallback to IDAUSR| IdaUsr[Path: get_idausr_dir]
    IdaUsr -->|POSIX| DefaultPosix[Path: home/.idapro/mcp]
    IdaUsr -->|Windows| DefaultWin[Path: APPDATA/Hex-Rays/IDA Pro/mcp]
    
    sub:Code["ida_mcp/paths.py"]
    CustomState -->|get_mcp_state_dir| StateDir[Path: MCP State Directory]
    DefaultPosix -->|get_mcp_state_dir| StateDir
    DefaultWin -->|get_mcp_state_dir| StateDir
    
    NexusEnv[EnvironmentVariable: IDA_NEXUS_STATE_DIR] -->|get_legacy_sessions_dir| LegacyDir[Path: nexus_state/sessions]
    StateDir -->|sessions subpath| PrimarySessions[Path: mcp/sessions]
    
    PrimarySessions -->|default_sessions_dirs| Merged[Tuple: Primary & Legacy Sessions Dirs]
    LegacyDir -->|default_sessions_dirs| Merged
```
*Figure 1: State directory resolution and legacy session merging pipeline.*

Sources: `ida_mcp/paths.py:10-58`[], `tests/test_paths.py:1-44`[]

### Key Path Resolution Functions
* `_idausr_dir()`: Resolves IDA's user directory from the `IDAUSR` environment variable (taking the first path if path-separated), or falls back to OS-specific defaults (`APPDATA` on Windows, `~/.idapro` elsewhere) [ida_mcp/paths.py:16-26]().
* `get_mcp_state_dir()`: Returns the directory where `ida-mcp` stores its runtime state. Controlled by `IDA_MCP_STATE_DIR` or defaulting to `_idausr_dir() / "mcp"` [ida_mcp/paths.py:28-37]().
* `get_legacy_sessions_dir()`: Resolves pre-migration sessions under `ida-nexus`'s state directory via `ida_nexus.get_state_dir() / "sessions"` [ida_mcp/paths.py:39-44]().
* `default_sessions_dirs()`: Returns a deduplicated tuple combining `ida-mcp`'s own sessions folder and the legacy Nexus sessions directory to ensure historical transcripts remain visible to dashboard and log inspection commands [ida_mcp/paths.py:46-57]().

Sources: `ida_mcp/paths.py:10-58`[]

---

## 2. The `_TraceLogger` & JSONL Schema-1 Format (`ida_mcp/mcp.py`)
Semantic traces record tool invocations, inputs, results, and protocol lifecycles. They are managed by `_TraceLogger` in `ida_mcp/mcp.py`, which ensures thread safety and structured JSONL logging [ida_mcp/mcp.py:146-155]().

### Serialization and Formatting (`_trace_jsonable`)
Arbitrary Python objects, exceptions, enums, paths, and dataclasses are normalized into JSON-serializable structures using `_trace_jsonable(value)` before being written to disk [ida_mcp/mcp.py:130-144]().

Each record conforms to Schema-1 and includes:
* `schema`: Fixed integer `1` [ida_mcp/mcp.py:177]()
* `ts`: ISO-8601 UTC timestamp (`datetime.now(UTC).isoformat()`) [ida_mcp/mcp.py:178]()
* `mcp_server_id`: A 12-character hexadecimal UUID (`uuid.uuid4().hex[:12]`) [ida_mcp/mcp.py:150](), [ida_mcp/mcp.py:179]()
* `pid`: Operating system process ID (`os.getpid()`) [ida_mcp/mcp.py:180]()
* `event`: String identifier of the event (e.g., `mcp_started`, `tool_call`, `mcp_stopped`) [ida_mcp/mcp.py:181]()
* Additional event-specific fields [ida_mcp/mcp.py:182]()

Sources: `ida_mcp/mcp.py:130-192`[]

---

## 3. Lazy Creation, Buffering, and Call ID Correlation
To prevent writing empty session files for lightweight or aborted client connections, `_TraceLogger` operates lazily.

```mermaid
graph TD
    Start[Server Initialization] -->|Create _TraceLogger instance| InitState[State: _active = False, _buffer = []]
    InitState -->|Event emitted via emit| CheckActive{Is _active True?}
    
    CheckActive -->|No| BufferRecord[Append JSONL string to _buffer]
    BufferRecord -->|Is event == tool_call?| IsToolCall{Event is tool_call?}
    
    IsToolCall -->|Yes| Activate[_activate: Create SESSIONS_DIR, chmod 0o700, flush _buffer]
    IsToolCall -->|No| WaitMore[Retain in buffer]
    
    CheckActive -->|Yes| DirectAppend[_append: Write directly to file path]
    Activate --> DirectAppend
```
*Figure 2: Lazy trace activation and record buffering flow in `_TraceLogger`.*

Sources: `ida_mcp/mcp.py:146-206`[]

### Buffering & Activation Logic
1. **Deferred Creation**: When `_TraceLogger` is instantiated, no filesystem directories or trace files are created [ida_mcp/mcp.py:146-155]().
2. **Buffer Accumulation**: Calls to `emit()` append JSON-encoded lines to an internal `_buffer` list while `self._active` is `False` [ida_mcp/mcp.py:192-205]().
3. **Activation Trigger**: The moment an event with name `tool_call` occurs, `_activate()` creates `SESSIONS_DIR` with strict POSIX mode `0o700`, flushes all previously buffered records to the disk file (`self.path`), and sets `self._active = True` [ida_mcp/mcp.py:156-174](), [ida_mcp/mcp.py:205-206]().
4. **Shutdown Handling**: Server shutdown (`mcp_stopped`) does not discard buffered items. If a connection terminates via stdio EOF while a tool call is in flight, the trace file is correctly materialized with its `mcp_started` header and subsequent records rather than dropping the session context [ida_mcp/mcp.py:197-204]().

Sources: `ida_mcp/mcp.py:146-206`[]

---

## 4. Agent Session-Path Metadata Stripping & Correlation
Agent hooks capture external transcripts and inject agent session paths into tool calls. `_TraceLogger` correlates these traces with agent sessions using `call_id` and environment variables. If environment overrides contain empty strings, `_unset_empty_environment_variables()` purges them from `os.environ` to avoid corrupting child process execution parameters or trace metadata [ida_mcp/mcp.py:66-71]().

Sources: `ida_mcp/mcp.py:57-71`[]

---

# Page: Dashboard

# Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_mcp/dashboard.py](ida_mcp/dashboard.py)
- [tests/test_dashboard.py](tests/test_dashboard.py)
- [tests/test_dashboard_task_time.py](tests/test_dashboard_task_time.py)

</details>



## Purpose and Scope

The dashboard module (`[ida_mcp/dashboard.py:1-9]()`) provides a zero-dependency, stdlib-only local web interface (`ThreadingHTTPServer`) for visualizing IDA Model Context Protocol (MCP) semantic sessions. It scans JSONL trace logs stored in standard state directories (`[ida_mcp/dashboard.py:32-48]()`), correlates them with agent transcripts from Claude, Codex, GitHub Copilot, Pi, and OMP, estimates model usage costs [ida_mcp/dashboard.py:136-179](), calculates active task execution times [tests/test_dashboard_task_time.py:51-67](), and renders interactive session timelines and detail views.

Sources: `[ida_mcp/dashboard.py:1-48]`, `[ida_mcp/dashboard.py:136-179]`, `[tests/test_dashboard_task_time.py:51-67]()`

---

## HTTP Server & Request Handling Architecture

The dashboard server runs via `ThreadingHTTPServer` [ida_mcp/dashboard.py:22]() and `BaseHTTPRequestHandler`. It routes requests to render the session list index, individual MCP session traces, agent transcripts, or static assets.

```mermaid
graph TD
    Client["UserBrowser"] -->|"HTTP GET"| Server["ThreadingHTTPServer<br/>[ida_mcp/dashboard.py:22]()"]
    Server --> Handler["DashboardHandler<br/>[ida_mcp/dashboard.py]()"]
    
    Handler -->|"path: /"| Index["render_index()<br/>[ida_mcp/dashboard.py]()"]
    Handler -->|"path: /session?path=..."| Session["render_session()<br/>[ida_mcp/dashboard.py]()"]
    Handler -->|"path: /agent?path=..."| Agent["render_agent_session()<br/>[ida_mcp/dashboard.py]()"]
    
    Index --> Scan["_scan_sessions()<br/>[ida_mcp/dashboard.py]()"]
    Scan --> Dirs["SESSIONS_DIRS<br/>[ida_mcp/dashboard.py:46]()"]
    
    style Server fill:none,stroke:#000,stroke-width:2px
    style Handler fill:none,stroke:#000,stroke-width:2px
    style Index fill:none,stroke:#000,stroke-width:2px
    style Session fill:none,stroke:#000,stroke-width:2px
    style Agent fill:none,stroke:#000,stroke-width:2px
```

Sources: `[ida_mcp/dashboard.py:22]`, `[ida_mcp/dashboard.py:46]()`

---

## Trace Scanning & Transcript Correlation

The dashboard inspects directories specified by `SESSIONS_DIRS` (defaulting to `<IDAUSR>/mcp/sessions` and legacy `<IDAUSR>/nexus/sessions`) (`[ida_mcp/dashboard.py:32-46]()`). Each `.jsonl` trace file is read line-by-line via `_read_jsonl` (`[ida_mcp/dashboard.py:60-76]()`) to construct a `SessionSummary` (`[ida_mcp/dashboard.py:208-222]()`).

```mermaid
graph TD
    Disk["JSONL Files<br/>[ida_mcp/dashboard.py:38-39]()"] -->|"_read_jsonl()"| Reader["_read_jsonl<br/>[ida_mcp/dashboard.py:60-76]()"]
    Reader --> Records["Parsed JSON Records"]
    Records --> Summary["SessionSummary<br/>[ida_mcp/dashboard.py:208-222]()"]
    
    Summary --> Correlation["Agent Session References<br/>[tests/test_dashboard_task_time.py:104]()"]
    Correlation --> Transcripts["Transcript Loaders<br/>[ida_mcp/logs.py:29-30]()"]
    
    style Disk fill:none,stroke:#000,stroke-width:2px
    style Reader fill:none,stroke:#000,stroke-width:2px
    style Summary fill:none,stroke:#000,stroke-width:2px
    style Correlation fill:none,stroke:#000,stroke-width:2px
```

Sources: `[ida_mcp/dashboard.py:32-48]`, `[ida_mcp/dashboard.py:60-76]`, `[ida_mcp/dashboard.py:208-222]`, `[ida_mcp/logs.py:29-30]`, `[tests/test_dashboard_task_time.py:104]()`

---

## Cost & Task Time Estimation

### Cost Calculation
Model pricing per 1 million tokens is configured via `_MODEL_PRICING` (`[ida_mcp/dashboard.py:136-147]()`). The helper `_cost_for` (`[ida_mcp/dashboard.py:168-179]()`) computes total expenses considering input tokens, cache writes (at 1.25x input), cache reads (at 0.10x input), and output tokens.

### Task Time Estimation
Active session task duration is calculated by `_task_intervals` and `_session_task_time` (`[tests/test_dashboard_task_time.py:51-115]()`). It aggregates working intervals between prompts and results while discounting long idle breaks and user think time.

Sources: `[ida_mcp/dashboard.py:136-147]`, `[ida_mcp/dashboard.py:168-179]`, `[tests/test_dashboard_task_time.py:51-115]()`

---

## Session Detail Views & Rendering

The dashboard renders HTML pages using string templates and escaping helpers (`html.escape`). 

- **Index View (`render_index`)**: Lists all discovered sessions with summary metrics, active runtimes, cost estimates [tests/test_dashboard.py:27](), and total tool calls.
- **Session Detail (`render_session`)**: Displays timeline events for a specific MCP trace file.
- **Agent Transcript (`render_agent_session`)**: Renders conversational turns, tool requests, execution results, and token metrics for Claude, Codex, Copilot, Pi, and OMP transcripts [tests/test_dashboard.py:56-83](), providing toggles for unsupported event visibility.

Sources: `[ida_mcp/dashboard.py]`, `[tests/test_dashboard.py:14-83]()`

---

# Page: Support Log Archives

# Support Log Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_mcp/logs.py](ida_mcp/logs.py)
- [tests/test_logs.py](tests/test_logs.py)

</details>



## Purpose and Scope

The `ida_mcp/logs.py` module implements portable support log archives (`ida_mcp/logs.py:1-40`()). These archives package semantic MCP session traces, associated coding-agent transcripts (Claude, Codex, Copilot, Pi, OMP), and IDA Nexus worker operational logs into a standardized, schema-versioned ZIP container (`ida_mcp/logs.py:26-30`()). This page details the internal data structures, archive generation rules, table of contents schema (`ida-mcp-logs.json`), filtering criteria, and safe extraction workflows used by the dashboard and support tooling.

---

## Archive Architecture and Schema-1 Layout

Support log archives adhere to a rigid format defined by `ARCHIVE_FORMAT = "ida-mcp-logs"` and `ARCHIVE_SCHEMA = 1` (`ida_mcp/logs.py:26-27`()). Every archive contains a root table of contents file named `ida-mcp-logs.json` (`ida_mcp/logs.py:28`()), alongside directories containing the normalized JSONL semantic sessions, referenced agent transcripts, and Nexus worker operational logs.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Log Archive Generation"]
        UserReq["User Requests Archive Bundle"] --> CreateFn["create_log_archive()"]
    end

    subgraph CodeEntitySpace ["ida_mcp/logs.py"]
        CreateFn --> SelectFn["_select_sessions()"]
        SelectFn --> SemanticCheck["_is_semantic_session()"]
        SelectFn --> ActivityCheck["_has_analysis_activity()"]
        ActivityCheck --> ReadRecords["_read_json_records()"]
        CreateFn --> FindAgent["_find_agent_file()"]
        CreateFn --> ZipBuild["zipfile.ZipFile (ida-mcp-logs.json)"]
    end

    Sources: ida_mcp/logs.py:1-200
```

Sources: `ida_mcp/logs.py:1-200()`

---

## Table of Contents (`ida-mcp-logs.json`)

The manifest file `ida-mcp-logs.json` serves as the single source of truth for an archive's contents. It records:
- Archive format identifier and schema version (`ARCHIVE_FORMAT`, `ARCHIVE_SCHEMA`).
- Session mappings, including cryptographic checksums (SHA-256) of stored files.
- Reference mappings connecting semantic trace IDs to their corresponding agent session paths (`_AgentReference`, `_SessionSource`) (`ida_mcp/logs.py:70-82`()).

When an archive is created, `create_log_archive` populates this manifest to allow downstream readers and the dashboard (`ida_mcp/dashboard.py`) to reconstruct relationships without arbitrary filesystem traversal.

Sources: `ida_mcp/logs.py:26-82()`

---

## Session Selection and Filtering Rules

When generating an archive without an explicit file list, `_select_sessions` discovers files within `DEFAULT_SESSIONS_DIR` (`ida_mcp/logs.py:29`) and `LEGACY_SESSIONS_DIR` (`ida_mcp/logs.py:30`). Selection relies on strict validation heuristics:

1. **Semantic Session Validation (`_is_semantic_session`)**: Verifies that the first valid JSON line in a `.jsonl` file contains `"schema": 1` (`ida_mcp/logs.py:101-114`()).
2. **Analysis Activity Filtering (`_has_analysis_activity`)**: Discards lifecycle-only traces—sessions where a client connected and disconnected without ever invoking an MCP tool or referencing an active agent transcript (`ida_mcp/logs.py:117-130`()). This prevents cluttering support bundles with empty connection logs.

```python
def _has_analysis_activity(path: Path) -> bool:
    for record in _read_json_records(path):
        if record.get("event") == "tool_call":
            return True
    return any(iter_agent_session_paths(_read_json_records(path)))
```

Sources: `ida_mcp/logs.py:101-176()`

---

## Agent Transcript and Nexus Worker Log Integration

Semantic traces frequently reference external agent coding sessions via keys ending in `_session_path` (e.g., `pi_session_path`, `codex_session_path`) (`ida_mcp/logs.py:34`()). 

The `_find_agent_file` function resolves these recorded paths relative to the semantic session or fallback directories (such as benchmark log structures containing `session.jsonl`) (`ida_mcp/logs.py:178-199`()). 

Additionally, operational logs produced independently by IDA Nexus (`DEFAULT_LOGS_DIR = get_state_dir() / "logs"`) are bundled into the archive to capture low-level domain lifecycle events (`ida_mcp/logs.py:31-33`()).

Sources: `ida_mcp/logs.py:31-35()`, `ida_mcp/logs.py:178-199()`

---

## Safe Extraction and Temporary Views (`LogArchiveView`)

To inspect archives safely without risking path traversal vulnerabilities or polluting permanent storage, `open_log_archive` extracts contents into a controlled temporary directory governed by `LogArchiveView` (`ida_mcp/logs.py:59-67`()).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Dashboard Archive Inspection"]
        OpenReq["User Opens Support Archive"] --> OpenFn["open_log_archive()"]
    end

    subgraph CodeEntitySpace ["ida_mcp/logs.py"]
        OpenFn --> TmpDir["tempfile.TemporaryDirectory()"]
        OpenFn --> ExtractZip["zipfile.ZipFile.extractall()"]
        ExtractZip --> BuildView["LogArchiveView(sessions_dir, path_map)"]
        BuildView --> DashReader["dashboard._scan_sessions()"]
    end

    Sources: ida_mcp/logs.py:59-67, tests/test_logs.py:100-125
```

Sources: `ida_mcp/logs.py:59-67()`, `tests/test_logs.py:100-125()`

---

# Page: Agent Hooks (hook command)

# Agent Hooks (hook command)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex-plugin/hooks.json](.codex-plugin/hooks.json)
- [.github/plugin/hooks.json](.github/plugin/hooks.json)
- [ida_mcp/hooks.py](ida_mcp/hooks.py)
- [tests/test_hooks.py](tests/test_hooks.py)

</details>



## Purpose and Scope

The agent hooks subsystem (`ida_mcp/hooks.py`) intercepts and rewrites `PreToolUse` payloads from AI coding agents (Claude, Codex, and GitHub Copilot) before they reach the MCP server [ida_mcp/hooks.py:1-165](). Its core responsibility is to inject transcript path metadata—specifically `<agent-kind>_session_path`—into the `_meta` dictionary of MCP tool arguments [ida_mcp/hooks.py:1-165](). This enables semantic tracing and dashboard log correlation by linking tool execution back to the specific agent transcript file [ida_mcp/hooks.py:1-41]().

---

## Implementation & Data Flow

The hook subsystem operates as a command-line utility invoked via the `ida-mcp hook <platform>` subcommand [ida_mcp/hooks.py:154-165](). It reads a JSON payload from `stdin`, processes it according to the requested platform adapter, and outputs a modified JSON response to `stdout` [ida_mcp/hooks.py:119-152]().

### Data Flow Diagram

```mermaid
graph TD
    A["Agent PreToolUse Hook"] -->|JSON Payload via stdin| B["run_hook(platform) [ida_mcp/hooks.py:119-125]"]
    B -->|Parse & Validate JSON| C{Platform Dispatch}
    C -->|claude| D["_report_claude_session [ida_mcp/hooks.py:141]"]
    C -->|codex| E["_report_codex_session [ida_mcp/hooks.py:143]"]
    C -->|copilot| F["_report_copilot_session [ida_mcp/hooks.py:145]"]
    D --> G["Emit hookSpecificOutput / updatedInput [ida_mcp/hooks.py:35-40]"]
    E --> H["Emit hookSpecificOutput / permissionDecision / updatedInput [ida_mcp/hooks.py:78-84]"]
    F --> I["Emit permissionDecision / modifiedArgs [ida_mcp/hooks.py:113-116]"]
    G --> J["JSON to stdout [ida_mcp/hooks.py:150]"]
    H --> J
    I --> J
```
**Sources:** `ida_mcp/hooks.py:35-152`

---

## Platform-Specific Adapters

The module implements three distinct adapters tailored to the payload structure and expectations of each agent platform:

### 1. Claude Adapter (`_report_claude_session`)
Claude payloads supply a `transcript_path` and `tool_input` [ida_mcp/hooks.py:14-15,25](). 
* Extracts `transcript_path` from the root payload [ida_mcp/hooks.py:25]().
* Locates or initializes the `_meta` dictionary within `tool_input` [ida_mcp/hooks.py:21-23]().
* Sets `_meta["claude_session_path"]` to the transcript path and returns a `PreToolUse` response with `updatedInput` [ida_mcp/hooks.py:30-39]().

### 2. Codex Adapter (`_report_codex_session`)
Codex payloads provide `tool_input`, `transcript_path`, `tool_name`, and `cwd` [ida_mcp/hooks.py:43-57]().
* Injects `_meta["codex_session_path"]` from `transcript_path` [ida_mcp/hooks.py:73-74]().
* Resolves relative database paths for `mcp__ida__open_database` (or plugin variants) against the workspace `cwd` if an absolute path is not already specified [ida_mcp/hooks.py:59-69]().
* Emits a `permissionDecision: "allow"` alongside `updatedInput` [ida_mcp/hooks.py:79-83]().

### 3. GitHub Copilot Adapter (`_report_copilot_session`)
Copilot provides `sessionId` and `toolArgs` instead of a direct file path [ida_mcp/hooks.py:88,100]().
* Resolves the Copilot home directory (`COPILOT_HOME` environment variable or default `~/.copilot`) [ida_mcp/hooks.py:102-107]().
* Derives the transcript path as `{copilot_home}/session-state/{sessionId}/events.jsonl` [ida_mcp/hooks.py:108]().
* Injects `_meta["copilot_session_path"]` into `toolArgs` and returns `permissionDecision: "allow"` and `modifiedArgs` [ida_mcp/hooks.py:109-116]().

### System-to-Code Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Claude Code Agent"]
        B["Codex CLI Agent"]
        C["GitHub Copilot CLI"]
    end

    subgraph "Code Entity Space"
        D["_report_claude_session [ida_mcp/hooks.py:14]"]
        E["_report_codex_session [ida_mcp/hooks.py:43]"]
        F["_report_copilot_session [ida_mcp/hooks.py:87]"]
    end

    A -->|"PreToolUse payload"| D
    B -->|"PreToolUse payload"| E
    C -->|"PreToolUse payload"| F
```
**Sources:** `ida_mcp/hooks.py:14-117`

---

## CLI Integration & Error Handling

The hook command interface is exposed through `cli()` which wraps argument parsing around `run_hook()` [ida_mcp/hooks.py:119-165]().

* **Argument Parsing**: Uses `argparse` with `prog="ida-mcp hook"` to accept a required `platform` choice (`claude`, `codex`, or `copilot`) [ida_mcp/hooks.py:159-164]().
* **JSON Validation**: Validates that `stdin` contains valid JSON and that the root payload is a JSON object; returns exit code `1` and writes an error message to `stderr` upon failure [ida_mcp/hooks.py:131-138]().

**Sources:** `ida_mcp/hooks.py:119-166`

---

## Testing & Verification

Unit tests for the hook system are defined in `tests/test_hooks.py` [tests/test_hooks.py:1-185](). Key test coverages include:
* Verification that Claude, Codex, and Copilot hooks correctly inject their respective session paths into `_meta` [tests/test_hooks.py:26-60,125-144]()
* Codex workspace path resolution for relative database inputs against `cwd` [tests/test_hooks.py:62-83]()
* Preservation of existing metadata and proper overwriting behavior [tests/test_hooks.py:150-179]()
* Error handling for malformed JSON or non-object inputs [tests/test_hooks.py:181-185]()

**Sources:** `tests/test_hooks.py:1-186`

---

# Page: IDA GUI Plugin & Python Packaging

# IDA GUI Plugin & Python Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-plugin.json](ida-plugin.json)
- [pyproject.toml](pyproject.toml)
- [tests/test_package.py](tests/test_package.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This page details the implementation and lifecycle of the IDA Pro GUI plugin component (`ida_mcp_plugin.py`), its corresponding manifest configuration (`ida-plugin.json`), Hatchling wheel configuration in `pyproject.toml`, and dependency reproducibility via `uv.lock`. The `ida-mcp` package acts as a thin wrapper around the core `ida-nexus` package. Within the IDA graphical environment, `ida_mcp_plugin.py` registers itself as a native IDA plugin (`idaapi.plugin_t`), delegates its operational logic to `ida_nexus.plugin`, and enables live AI coding agents to inspect and manipulate open IDA databases.

Sources: [pyproject.toml:1-35](), [ida-plugin.json:1-26](), [uv.lock:1-4](), [tests/test_package.py:1-48]()

---

## Plugin Architecture and Lifecycle (`IDAMCPPlugin`)

The plugin module defines the `IDAMCPPlugin` class, which inherits from IDA's `idaapi.plugin_t` base class [ida_mcp_plugin.py:10()]. It specifies standard metadata fields such as `flags = idaapi.PLUGIN_KEEP`, `wanted_name = "IDA MCP"`, and commentary fields describing its integration purpose [ida_mcp_plugin.py:11-15].

### Lifecycle Methods

1. **`init(self)`**: Called when IDA loads the plugin. It initializes the backend by invoking `ida_nexus.plugin.init(owner="ida-mcp")` [ida_mcp_plugin.py:17-18]. If initialization fails, it returns `idaapi.PLUGIN_SKIP`; otherwise, it returns `idaapi.PLUGIN_KEEP` to keep the plugin resident in memory [ida_mcp_plugin.py:18-20].
2. **`run(self, arg)`**: Triggered when the user invokes the plugin from the IDA menu or hotkey. It passes control to `ida_nexus.plugin.run(caller="ida-mcp")` [ida_mcp_plugin.py:22-23].
3. **`term(self)`**: Executed upon unloading the plugin, safely tearing down state via `ida_nexus.plugin.term()` [ida_mcp_plugin.py:25-26].
4. **`PLUGIN_ENTRY()`**: The mandatory entry point function required by IDA's plugin loading mechanism. It instantiates and returns an instance of `IDAMCPPlugin` [ida_mcp_plugin.py:29-32].

```mermaid
graph TD
    IDAProHost -->|Calls| PLUGIN_ENTRY
    PLUGIN_ENTRY -->|Instantiates| IDAMCPPlugin
    IDAMCPPlugin -->|init calls| init_backend["ida_nexus.plugin.init"]
    IDAMCPPlugin -->|run calls| run_backend["ida_nexus.plugin.run"]
    IDAMCPPlugin -->|term calls| term_backend["ida_nexus.plugin.term"]
    
    subgraph "Code Entity Space"
        PLUGIN_ENTRY
        IDAMCPPlugin
        init_backend
        run_backend
        term_backend
    end

    subgraph "Natural Language Space"
        IDAProHost
    end
```
Sources: [ida_mcp_plugin.py:10-31]()

---

## IDA Plugin Manifest (`ida-plugin.json`)

To ensure seamless discovery and installation by IDA plugin managers (such as `ida-hcli`), `ida-mcp` ships with an `ida-plugin.json` descriptor file at its root. 

### Manifest Structure

* **`IDAMetadataDescriptorVersion`**: Set to `1`, indicating the metadata schema version [ida-plugin.json:2].
* **`plugin` Namespace**:
  * `name`: Identifies the plugin as `ida-mcp` [ida-plugin.json:4].
  * `entryPoint`: Points directly to `ida_mcp_plugin.py` [ida-plugin.json:5].
  * `categories` & `keywords`: Categorized under `api-scripting-and-automation` with keywords like `python`, `automation`, `mcp`, and `ai` [ida-plugin.json:6-7].
  * `idaVersions`: Declares compatibility with IDA versions `>=9.4` [ida-plugin.json:9].
  * `pythonDependencies`: Mandates the core requirement `ida-nexus>=0.13.4` [ida-plugin.json:22-24], verified against `pyproject.toml` by [tests/test_package.py:27-48]().

```mermaid
graph TD
    ida_plugin_json["ida-plugin.json"] -->|Defines entryPoint| entryPoint["ida_mcp_plugin.py"]
    ida_plugin_json -->|Specifies pythonDependencies| ida_nexus_dep["ida-nexus>=0.13.4"]
    entryPoint -->|Defines class| IDAMCPPlugin
    IDAMCPPlugin -->|Delegates to| plugin_module["ida_nexus.plugin"]

    subgraph "Code Entity Space"
        ida_plugin_json
        entryPoint
        IDAMCPPlugin
        plugin_module
    end
    
    subgraph "External Package Space"
        ida_nexus_dep
    end
```
Sources: [ida-plugin.json:1-26](), [ida_mcp_plugin.py:1-31](), [tests/test_package.py:27-48]()

---

## Python Packaging & Wheel Configuration (`pyproject.toml` & `uv.lock`)

The `ida-mcp` package is structured for modern Python packaging standards using Hatchling as its build backend [pyproject.toml:29-31]. 

### Build System & Wheel Settings
* **`pyproject.toml`**: Defines project metadata, dependencies (`ida-nexus>=0.13.4`, `zeromcp>=1.10.3`), and console scripts [pyproject.toml:1-21]().
* **Console Scripts**: Exposes the `ida-mcp` executable linked to `ida_mcp.cli:main` [pyproject.toml:19-20](), validated in [tests/test_package.py:16-25]().
* **Hatchling Wheel Target**: The `[tool.hatch.build.targets.wheel]` configuration restricts included build artifacts to exclusively package the `ida_mcp` directory (`only-include = ["ida_mcp"]`) [pyproject.toml:33-35]().

### Reproducibility via `uv.lock`
* **`uv.lock`**: Locks the exact revision and dependency graph (version `1`, revision `3`) [uv.lock:1-2]. It pins exact wheel URLs, hashes, and transitive dependencies for packages like `ida-domain`, `idapro`, `packaging`, and `zeromcp` [uv.lock:5-128](), ensuring deterministic installations across developer environments and CI pipelines.

```mermaid
graph TD
    pyproject["pyproject.toml"] -->|Configures build-backend| hatchling["hatchling.build"]
    hatchling -->|Builds wheel including| ida_mcp_pkg["ida_mcp"]
    uv_lock["uv.lock"] -->|Pins hashes & versions| locked_deps["ida-nexus, zeromcp, ida-domain"]
    ida_mcp_pkg -->|Depends on| locked_deps

    subgraph "Code Entity Space"
        pyproject
        hatchling
        ida_mcp_pkg
        uv_lock
        locked_deps
    end
```
Sources: [pyproject.toml:1-35](), [uv.lock:1-128](), [tests/test_package.py:16-25]()

---

# Page: TypeScript Agent Extension

# TypeScript Agent Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-mcp.test.ts](ida-mcp.test.ts)
- [ida-mcp.ts](ida-mcp.ts)
- [package.json](package.json)

</details>



## Purpose and Scope

This page provides a high-level overview of the TypeScript extension (`ida-mcp.ts`) and its packaging infrastructure [package.json:1-61](). The extension acts as a bridge between AI coding agents (such as Pi and OMP) and the Model Context Protocol (MCP) server [ida-mcp.ts:119-130](). It handles process spawning via `StdioClientTransport`, dynamic tool registration, user interface widgets, and lifecycle event hooks.

For deep technical details, see the child pages:
- [MCP Client Lifecycle & Tool Registration](#3.1)
- [Tool Execution, UI Status & Error Handling](#3.2)
- [Node Packaging & Tests](#3.3)

Sources: [package.json:1-61](), [ida-mcp.ts:1-199]()

---

## 1. MCP Client Lifecycle & Tool Registration

The TypeScript extension initializes an MCP `Client` instance from `@modelcontextprotocol/sdk` [ida-mcp.ts:7-8]() and spawns the Python backend via `uv run ida-mcp` using `StdioClientTransport`. During initialization, the extension lists available tools from the server and registers them with the host coding agent using the `ida_` prefix.

```mermaid
graph TD
    A["AgentInitialization"] -->|Calls| B["idaMcp(pi: ExtensionAPI)"]
    B -->|Spawns| C["StdioClientTransport"]
    C -->|Executes| D["uv_run_ida_mcp"]
    D -->|ExposesTools| E["Client.listTools"]
    E -->|Registers| F["pi.registerTool"]

    sub5["Code Entities"]
    style sub5 fill:none,stroke:none
    classDef code font-family:monospace;
    class B,C,D,E,F code
```
*Figure 1: Client lifecycle bridging agent initialization to `Client` and `StdioClientTransport` code symbols.*

For details on the connection sequence, session hooks (`session_start`, `input`, `shutdown`), and OMP discoverable versus essential flags (`DISCOVERABLE_TOOLS_FLAG`), see [MCP Client Lifecycle & Tool Registration](#3.1).

Sources: [ida-mcp.ts:7-34](), [ida-mcp.ts:119-130]()

---

## 2. Tool Execution, UI Status & Error Handling

When an agent invokes an IDA tool, the extension renders custom tool call outputs—such as syntax-highlighted Python execution blocks [ida-mcp.ts:82-117]()—and updates live session widgets [ida-mcp.ts:132-189](). It manages progress callbacks and applies output truncation limits alongside temporary file fallbacks (`saveStartupLog`) [ida-mcp.ts:43-54]().

```mermaid
graph TD
    A["ToolExecutionRequest"] -->|Invokes| B["renderToolCall"]
    B -->|Highlights| C["highlightCode"]
    A -->|CapturesStderr| D["saveStartupLog"]
    D -->|WritesTemp| E["mkdtemp_and_writeFile"]
    A -->|UpdatesWidget| F["ctx.ui.setWidget"]

    sub6["Code Entities"]
    style sub6 fill:none,stroke:none
    classDef code font-family:monospace;
    class B,C,D,E,F code
```
*Figure 2: Tool execution flow from agent calls to `renderToolCall`, `saveStartupLog`, and `setWidget` rendering logic.*

For details on status widget states (`starting`, `ready`, `error`), stderr capture limits (`STDERR_CAPTURE_MAX_CHARS`), and output serialization, see [Tool Execution, UI Status & Error Handling](#3.2).

Sources: [ida-mcp.ts:43-54](), [ida-mcp.ts:82-117](), [ida-mcp.ts:132-189]()

---

## 3. Node Packaging & Tests

The `package.json` file defines the extension metadata, entry points for both OMP (`omp.extensions`) and Pi (`pi.extensions`), and file inclusions [package.json:1-32](). Testing is performed via Node's native test runner (`node --test ida-mcp.test.ts`), and static type checking relies on TypeScript compiler configurations [package.json:57-60]().

For details on dependency graphs (`@modelcontextprotocol/sdk`, `@earendil-works/pi-coding-agent`), typecheck scripts, and test suite execution, see [Node Packaging & Tests](#3.3).

Sources: [package.json:1-61]()

---

# Page: MCP Client Lifecycle & Tool Registration

# MCP Client Lifecycle & Tool Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-mcp.test.ts](ida-mcp.test.ts)
- [ida-mcp.ts](ida-mcp.ts)

</details>



## Purpose and Scope

This page details the implementation of the Model Context Protocol (MCP) client lifecycle and tool registration within the TypeScript agent extension (`ida-mcp.ts`). It covers how the extension establishes communication with the Python MCP backend via `StdioClientTransport`, manages startup routines and error logging, discovers and registers `ida_`-prefixed tools, handles OMP discoverable vs. essential flags, disables OMP's builtin IDA tools, and hooks into agent session events.

---

## 1. Transport Initialization & Process Spawning

The agent extension initiates communication by spawning the Python package executable via standard I/O using the Model Context Protocol SDK's `StdioClientTransport` [ida-mcp.ts:7-8](). 

To prevent premature timeouts from the MCP SDK, a maximum reliable request delay timer (`CALL_TIMEOUT_MS`) is configured [ida-mcp.ts:26-29]():

```typescript
const CALL_TIMEOUT_MS = 2_147_483_647;
```

When initialization triggers, it executes `uv run ida-mcp stdio` through the transport layer. Any standard error output during startup is captured up to a threshold (`STDERR_CAPTURE_MAX_CHARS`) and written to a temporary directory using `saveStartupLog` if initialization fails [ida-mcp.ts:30-54]().

```mermaid
graph TD
    sub5["SessionStart / ToolExecution"] --> startMcp["startMcp(ctx)"]
    startMcp --> StdioClientTransport["StdioClientTransport('uv', ['run', 'ida-mcp', 'stdio'])"]
    StdioClientTransport --> Subprocess["Python Subprocess: ida-mcp stdio"]
    Subprocess -- "Stderr / Logs" --> saveStartupLog["saveStartupLog(output)"]
    Subprocess -- "MCP JSON-RPC" --> Client["Client (MCP SDK)"]
    Client --> listTools["client.listTools()"]

    style startMcp fill:#fff,stroke:#000,stroke-width:1px
    style StdioClientTransport fill:#fff,stroke:#000,stroke-width:1px
    style Subprocess fill:#fff,stroke:#000,stroke-width:1px
    style Client fill:#fff,stroke:#000,stroke-width:1px
```

*Sources: [ida-mcp.ts:1-54]*

---

## 2. Tool Discovery & `ida_`-Prefixed Registration

Once the MCP client successfully connects, it calls `listTools()` to query the backend server for available capabilities. Each discovered tool is registered into the agent extension API with an `ida_` prefix to isolate IDA operations from other agent tools.

The `renderToolCall` function intercepts tool executions for UI rendering, applying custom syntax highlighting (e.g., for `execute_python`) and argument serialization [ida-mcp.ts:82-117]():

```typescript
function renderToolCall(
  toolName: string,
  args: Record<string, unknown> | undefined,
  theme: Theme,
  expanded: boolean,
): Text
```

If the invoked tool name starts with `ida_`, the prefix is processed to match the underlying MCP tool identifier while keeping the namespaced UX integration intact [ida-mcp.ts:89-91]().

```mermaid
graph TD
    sub6["AgentRuntime"] --> listTools["client.listTools()"]
    listTools --> ToolDef["MCP Tool Definition"]
    ToolDef --> Namespace["Apply ida_ Prefix"]
    Namespace --> Register["pi.registerTool(...)"]
    Register --> UI["renderToolCall()"]

    style listTools fill:#fff,stroke:#000,stroke-width:1px
    style ToolDef fill:#fff,stroke:#000,stroke-width:1px
    style Register fill:#fff,stroke:#000,stroke-width:1px
    style UI fill:#fff,stroke:#000,stroke-width:1px
```

*Sources: [ida-mcp.ts:82-117]*

---

## 3. OMP Discoverable vs. Essential Flags & Builtin IDA Disabling

The extension determines its runtime agent environment (`omp` or `pi`) by checking for framework-specific properties (`arktype` and `zod`) on the extension API object [ida-mcp.ts:119-121](). 

When running under OMP, the extension invokes `disableOmpBuiltinIda` to turn off OMP's built-in IDA integration (`ida` tool and IDA views in `read`) which this extension replaces [ida-mcp.ts:62-80, 122](). It uses runtime-only setting overrides via the OMP settings registry (`ida.enabled` set to `false`) [ida-mcp.ts:67-76]().

Additionally, the extension registers a boolean flag via `pi.registerFlag` [ida-mcp.ts:123-128]():

```typescript
const DISCOVERABLE_TOOLS_FLAG = "ida-tools-discoverable";
```

| Flag Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `ida-tools-discoverable` | boolean | `false` | Mount IDA tools under `xd://` instead of exposing them directly in OMP |

If `DISCOVERABLE_TOOLS_FLAG` is enabled, the tool registration routine modifies how tools are exposed to the agent loop.

*Sources: [ida-mcp.ts:37, 62-80, 119-129]*

---

## 4. Session Status Widget & Lifecycle Hooks

The extension manages interactive status updates through a UI status widget keyed by `STATUS_WIDGET_KEY` (`"ida-mcp:status-bar"`), providing real-time feedback during connection states (`"starting"`, `"ready"`, `"error"`) [ida-mcp.ts:31-32, 147-180](). Under OMP, status events are emitted onto the `OMP_MCP_STATUS_CHANNEL` (`"mcp:connection-status"`) [ida-mcp.ts:33-35, 164-178]().

```mermaid
graph TD
    sub7["ExtensionInit"] --> idaMcp["idaMcp(pi: ExtensionAPI)"]
    idaMcp --> CheckAgent["Check agentKind: omp vs pi"]
    CheckAgent --> DisableBuiltin["disableOmpBuiltinIda(pi)"]
    CheckAgent --> RegisterFlag["pi.registerFlag(DISCOVERABLE_TOOLS_FLAG)"]
    RegisterFlag --> StateMachine["State Machine: sessionRunning, statusWidgetState"]
    StateMachine --> ShowStatus["showStatus(ctx, state, detail)"]
    ShowStatus --> WidgetMount["ctx.ui.setWidget(STATUS_WIDGET_KEY, ...)"]

    style idaMcp fill:#fff,stroke:#000,stroke-width:1px
    style CheckAgent fill:#fff,stroke:#000,stroke-width:1px
    style DisableBuiltin fill:#fff,stroke:#000,stroke-width:1px
    style ShowStatus fill:#fff,stroke:#000,stroke-width:1px
    style WidgetMount fill:#fff,stroke:#000,stroke-width:1px
```

When ready, the status widget automatically sets a hide timer (`STATUS_HIDE_DELAY_MS = 4000`) to clear the bar after successful initialization [ida-mcp.ts:32, 181-185](). Session event hooks track whether a session is actively running, managing connection lifecycles and cleanups across agent starts and shutdowns [ida-mcp.test.ts:21-128]().

*Sources: [ida-mcp.ts:31-35, 62-80, 147-180](), [ida-mcp.test.ts:21-128]*

---

# Page: Tool Execution, UI Status & Error Handling

# Tool Execution, UI Status & Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-mcp.test.ts](ida-mcp.test.ts)
- [ida-mcp.ts](ida-mcp.ts)

</details>



## Purpose and Scope

This page covers the technical implementation of tool call rendering, terminal UI (TUI) status widget management, output truncation handling, stderr capture, and startup logging within the `ida-mcp` TypeScript extension (`ida-mcp.ts`). These systems provide real-time feedback to users of the Pi and OMP coding agents while they interact with the IDA Pro MCP backend.

---

## Tool Call Rendering & Python Syntax Highlighting

When an agent invokes an MCP tool (especially `execute_python`), the extension formats the tool invocation block for the terminal UI using `renderToolCall()` [ida-mcp.ts:82-117](). 

The function inspects the tool name, stripping the `ida_` prefix if present, and branches based on whether the tool is executing Python source code [ida-mcp.ts:82-117](). For `execute_python`, it checks for an optional `instance_id` string argument [ida-mcp.ts:93-96](), applies syntax highlighting via `highlightCode()` imported from the Pi coding agent API [ida-mcp.ts:13-13](), [ida-mcp.ts:98-98](), handles line-budgeting (defaulting to 10 lines when collapsed), and appends an expansion hint using `keyHint()` if lines are truncated [ida-mcp.ts:14-14](), [ida-mcp.ts:99-108](). For all other tools, it pretty-prints the JSON arguments [ida-mcp.ts:112-116]().

```mermaid
graph TD
    A["Natural Language: User runs python script"] --> B["Code Entity: renderToolCall(toolName, args, theme, expanded)"]
    B --> C{"Is mcpToolName === 'execute_python'?"}
    C -- "Yes" --> D["Code Entity: highlightCode(args.code, 'python')"]
    D --> E{"Is expanded === true?"}
    E -- "Yes" --> F["Display full line array"]
    E -- "No" --> G["Slice to max 10 lines + keyHint()"]
    C -- "No" --> H["Code Entity: JSON.stringify(args)"]
    F --> I["Code Entity: new Text(text, 0, 0)"]
    G --> I
    H --> I

    sub5["Sources: [ida-mcp.ts:82-117]()"]
    style sub5 stroke:none,fill:none
```
*Diagram 1: Tool Call Rendering and Python Code Highlighting Flow.*

Sources: [ida-mcp.ts:82-117]()

---

## UI Status Widget & Lifecycle

The extension mounts a persistent status widget beneath the TUI editor to indicate the state of the IDA Pro connection (`STATUS_WIDGET_KEY = "ida-mcp:status-bar"`) [ida-mcp.ts:31-31](). 

The `showStatus()` function manages three core states: `starting`, `ready`, and `error` [ida-mcp.ts:159-189](). Under OMP, status updates are emitted onto `OMP_MCP_STATUS_CHANNEL` (`mcp:connection-status`) [ida-mcp.ts:35-37](), [ida-mcp.ts:164-178](). Under Pi, to prevent the TUI from shifting adjacent widget order during async re-renders, the widget is mounted once (`statusWidgetMounted`), and subsequent status changes mutate the closed-over `statusWidgetState` before triggering an explicit TUI render call (`requestStatusRender?.()`) [ida-mcp.ts:137-189](). When the status reaches `ready`, a 4-second timeout (`STATUS_HIDE_DELAY_MS`) triggers `clearStatusWidget()` to clean up the widget display [ida-mcp.ts:32-32](), [ida-mcp.ts:147-157]().

```mermaid
graph TD
    A["Natural Language: Server Connection State Change"] --> B["Code Entity: showStatus(ctx, state, detail)"]
    B --> C{"Is statusWidgetMounted === false?"}
    C -- "Yes" --> D["Code Entity: ctx.ui.setWidget(STATUS_WIDGET_KEY, ...)"]
    D --> E["Set statusWidgetMounted = true"]
    C -- "No" --> F["Code Entity: requestStatusRender()"]
    B --> G{"state === 'ready'?"}
    G -- "Yes" --> H["Code Entity: setTimeout(clearStatusWidget, STATUS_HIDE_DELAY_MS)"]
    G -- "No" --> I["Keep widget visible with state details"]

    sub5["Sources: [ida-mcp.ts:31-189]()"]
    style sub5 stroke:none,fill:none
```
*Diagram 2: UI Status Widget Lifecycle and State Management.*

Sources: [ida-mcp.ts:31-189]()

---

## Stderr Capture & Startup Logging

During initialization, the extension monitors the subprocess stderr stream. If startup fails or outputs diagnostic warnings, `saveStartupLog()` serializes the buffer [ida-mcp.ts:43-54]().

It creates a secure temporary directory using `mkdtemp()` with the prefix `pi-ida-mcp-startup-`, writes the captured output string to `stderr.log`, and returns the file path for diagnostics or user review [ida-mcp.ts:46-50](). If the output buffer is empty or an exception occurs during disk writes, it safely returns `undefined` [ida-mcp.ts:44-44](), [ida-mcp.ts:51-53]().

Sources: [ida-mcp.ts:43-54]()

---

## Output Truncation & Size Limits

To prevent large disassembly dumps, database strings, or extensive Python execution outputs from overwhelming the agent context window or crashing the TUI renderer, `ida-mcp` utilizes built-in truncation constants and functions imported from `@earendil-works/pi-coding-agent`:

* `DEFAULT_MAX_BYTES`: Governs maximum raw byte payloads allowed per inline block [ida-mcp.ts:10-10]().
* `DEFAULT_MAX_LINES`: Restricts vertical line height for standard block elements [ida-mcp.ts:11-11]().
* Helper utilities like `truncateHead()`, `formatSize()`, and `highlightCode()` are leveraged when tool payloads cross size boundaries [ida-mcp.ts:12-15]().

Sources: [ida-mcp.ts:9-19]()

---

# Page: Node Packaging & Tests

# Node Packaging & Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/test_mcp_client.ts](scripts/test_mcp_client.ts)

</details>



This page details the Node.js packaging configuration, dependency management, script definitions, and test suite implementation for the TypeScript extension portion of `ida-mcp`. It covers `package.json` manifest properties, extension registrations for Pi and OMP coding agents, type-checking and testing scripts, and the integration test harness defined in `ida-mcp.test.ts` as well as diagnostic scripts like `scripts/test_mcp_client.ts`.

---

## Package Manifest & Distribution Exports (`package.json`)

The `package.json` file defines metadata, entry points, workspace dependencies, and distribution file lists for the TypeScript agent extension [package.json:1-61](). It registers `ida-mcp.ts` as a discoverable extension for both the Open Model Protocol (`omp`) and Pi (`pi`) coding agent frameworks via explicit configuration keys [package.json:23-32]().

The distribution payload is strictly bounded by the `files` array, ensuring that compiled artifacts, Python integration components, and manifests are correctly bundled when packaged [package.json:15-22]():

*   `ida-mcp.ts`: The primary TypeScript agent extension.
*   `ida-plugin.json` and `ida_mcp_plugin.py`: IDA GUI integration assets.
*   `ida_mcp/*.py`: Python CLI proxy package sources.
*   `pyproject.toml` and `uv.lock`: Python project configuration and lockfiles.

```mermaid
graph TD
    sub5["package.json"] -->|omp.extensions| sub6["ida-mcp.ts"]
    sub5 -->|pi.extensions| sub6
    sub5 -->|files array| sub7["ida-plugin.json"]
    sub5 -->|files array| sub8["ida_mcp_plugin.py"]
    sub5 -->|files array| sub9["ida_mcp/*.py"]
    sub5 -->|files array| sub10["pyproject.toml & uv.lock"]
```
*Sources: [package.json:1-61]()*.

### Dependencies & Peer Dependencies

The extension relies on `@modelcontextprotocol/sdk` for MCP client-server communication over standard I/O [package.json:33-35](). Development dependencies include type definitions for Node.js, the TypeScript compiler, and the Pi coding agent SDKs (`@earendil-works/pi-coding-agent`, `@earendil-works/pi-tui`) [package.json:51-56](). Peer dependencies and their metadata mark the Pi agent packages as optional runtime dependencies, allowing the extension to function within alternative host environments while retaining strict type checking [package.json:39-50]().

*Sources: [package.json:1-61]()*.

---

## Build, Typecheck, and Test Scripts

The `scripts` block in `package.json` configures development workflows for static analysis and unit testing [package.json:57-60]():

1.  `typecheck`: Executes the TypeScript compiler (`tsc`) with strict configurations (`--noEmit`, `--target ES2022`, `--module NodeNext`, `--moduleResolution NodeNext`, `--allowImportingTsExtensions`, `--skipLibCheck`) over `ida-mcp.ts` and `ida-mcp.test.ts` [package.json:59]().
2.  `test`: Executes Node.js built-in test runner (`node --test`) pointing directly to the compiled or native test module `ida-mcp.test.ts` [package.json:58]().

*Sources: [package.json:57-60]()*.

---

## Integration Test Suite Architecture (`ida-mcp.test.ts`)

The integration test suite in `ida-mcp.test.ts` validates agent extension lifecycle hooks, specifically ensuring that OMP/Pi extension startup handles asynchronous MCP tool discovery without blocking initial agent startup routines [package.json:58]().

### Test Harness Implementation & Mocking

The test uses Node.js built-in test utilities (`node:test` and `node:assert/strict`) to mock the MCP `Client` prototype methods (`connect`, `listTools`, `close`) and simulate extension host events (`session_start`, `before_agent_start`, `session_shutdown`).

```mermaid
graph TD
    sub1["Natural Language Space: Agent Start Synchronization"] --> sub2["Code Entity Space: ida-mcp.test.ts"]
    sub2 --> sub3["requireHandler(handlers, before_agent_start)"]
    sub3 --> sub4["Client.prototype.listTools()"]
    sub4 --> sub5["ExtensionAPI.registerTool(ida_execute_python)"]
    
    sub6["Natural Language Space: Tool Discovery Blocking"] --> sub7["Code Entity Space: ida-mcp.test.ts"]
    sub7 --> sub8["toolDiscoveryBlocked Promise"]
    sub8 --> sub9["releaseToolDiscovery()"]
    sub9 --> sub10["assert.deepEqual(registeredTools, ida_execute_python)"]
```
*Sources: [package.json:58]()*

### Execution Flow of `OMP waits for MCP tool registration`

The test scenario follows this precise sequence:
1.  **Prototype Interception**: `Client.prototype.connect`, `listTools`, and `close` are intercepted using `Reflect.set` to simulate an asynchronous MCP server backend.
2.  **Session Initialization**: `idaNexus(pi)` is invoked to register event handlers. Triggering `session_start` completes immediately without awaiting tool discovery (`session_startResult` is `undefined`).
3.  **Agent Start Barrier**: Triggering `before_agent_start` blocks until `listTools()` resolves and tool registration populates `registeredTools` with namespaced tools like `ida_execute_python`.
4.  **Teardown**: A `session_shutdown` handler is invoked to cleanly terminate the test cycle.

*Sources: [package.json:58]()*

---

## Standalone MCP Client Probe (`scripts/test_mcp_client.ts`)

The `scripts/test_mcp_client.ts` utility serves as a standalone integration probe for the `@modelcontextprotocol/sdk` timeout, wire tracing, and cancellation behaviors [scripts/test_mcp_client.ts:3-14](). 

### Key Capabilities and Options

*   **Transport Spawning**: Spawns `scripts/test_mcp.py` over stdio using either virtual environment Python or fallback interpreters [scripts/test_mcp_client.ts:26-29]().
*   **Scenario Matrix & Single Invocations**: Supports running automated scenario matrices or single calls with configurable timeouts (`--timeout-ms`), signal abort delays (`--abort-after-ms`), and server sleep durations (`--seconds`) [scripts/test_mcp_client.ts:33-56]().
*   **Wire Tracing**: Outputs structured JSON log lines (`typescript-client`) detailing elapsed time, wire payloads, and error codes (`error_name`, `error_message`, `error_code`) [scripts/test_mcp_client.ts:58-67]().

```mermaid
graph TD
    sub1["scripts/test_mcp_client.ts"] -->|Spawns Stdio| sub2["scripts/test_mcp.py"]
    sub1 -->|Options Config| sub3["Scenario Matrix / Single Call"]
    sub3 -->|JSON Structured Log| sub4["process.stdout"]
```
*Sources: [scripts/test_mcp_client.ts:1-208]()*

---

## Dependency Graph and Lockfile (`package-lock.json`)

The dependency graph managed by `package-lock.json` (Lockfile Version 3) establishes a reproducible dependency tree [package-lock.json:1-5](). It locks exact versions for `@modelcontextprotocol/sdk` and transitive packages required by development tools such as `@earendil-works/pi-coding-agent`, `@anthropic-ai/sdk`, and associated cryptographic utility packages.

```mermaid
graph TD
    sub1["package.json"] --> sub2["@modelcontextprotocol/sdk"]
    sub1 --> sub3["@earendil-works/pi-coding-agent"]
    sub3 --> sub4["@earendil-works/pi-agent-core"]
    sub3 --> sub5["@earendil-works/pi-ai"]
    sub3 --> sub6["@earendil-works/pi-tui"]
    sub3 --> sub7["@anthropic-ai/sdk"]
    sub3 --> sub8["@aws-sdk/client-bedrock-runtime"]
    sub1 --> sub9["typescript"]
    sub1 --> sub10["@types/node"]
```
*Sources: [package.json:33-56](), [package-lock.json:1-5]()*

---

# Page: Agent Plugin Manifests

# Agent Plugin Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.github/plugin/plugin.json](.github/plugin/plugin.json)

</details>



## Purpose and Scope
This section provides a high-level overview of the per-agent plugin descriptors used by `ida-mcp` to integrate with AI coding assistants (Claude Code, Codex CLI, and GitHub Copilot CLI). These manifests define metadata, server invocation strategies via Model Context Protocol (`mcpServers`), and execution hooks (`PreToolUse`) that inject session transcript metadata [^1]. 

As a parent page, this document outlines the shared architectural shape of these manifests. For deep configuration specifics, see the individual child pages:
- [Claude Code Plugin](#4.1)
- [Codex CLI Plugin](#4.2)
- [GitHub Copilot CLI Plugin](#4.3)

Sources: [.claude-plugin/plugin.json:1-39](), [.codex-plugin/plugin.json:1-38](), [.github/plugin/plugin.json:1-22]()

---

## Shared Manifest Architecture

All agent integrations in `ida-mcp` adhere to a consistent structural pattern comprising three core pillars:
1. **Metadata**: Identification attributes such as `name`, `version`, `description`, `author`, and `license` [.codex-plugin/plugin.json:1-17] [.github/plugin/plugin.json:1-18].
2. **MCP Server Descriptors (`mcpServers`)**: Declarative commands or file references pointing to how the `ida-mcp` process is spawned via `uv run` over a standard I/O (stdio) transport, alongside environment variable pass-through [.claude-plugin/plugin.json:5-23] [.codex-plugin/plugin.json:36-36] [.github/plugin/plugin.json:20-20].
3. **PreToolUse Hooks (`hooks`)**: Event interceptors configured to trigger session hook scripts (`ida-mcp hook <agent>`) prior to tool execution [.claude-plugin/plugin.json:26-38] [.codex-plugin/plugin.json:37-37] [.github/plugin/plugin.json:21-21].

### Architectural Overview

```mermaid
graph TD
    subgraph "Agent Runtimes"
        Claude["Claude Code Runtime"]
        Codex["Codex CLI Runtime"]
        Copilot["Copilot CLI Runtime"]
    end

    subgraph "Manifest Files"
        ClaudePlugin[".claude-plugin/plugin.json"]
        CodexPlugin[".codex-plugin/plugin.json"]
        CodexMcp["mcp.json / hooks.json"]
        CopilotPlugin[".github/plugin/plugin.json"]
        CopilotMcp["mcp.json / hooks.json"]
    end

    subgraph "CLI Entrypoints"
        StdioServer["ida-mcp stdio --agent=<name>"]
        HookCmd["ida-mcp hook <name>"]
    end

    Claude --> ClaudePlugin
    Codex --> CodexPlugin
    Copilot --> CopilotPlugin

    CodexPlugin --> CodexMcp
    CopilotPlugin --> CopilotMcp

    ClaudePlugin --> StdioServer
    CodexMcp --> StdioServer
    CopilotMcp --> StdioServer

    ClaudePlugin --> HookCmd
    CodexMcp --> HookCmd
    CopilotMcp --> HookCmd
```
*Sources: [.claude-plugin/plugin.json:1-39](), [.codex-plugin/plugin.json:1-38](), [.github/plugin/plugin.json:1-22]()*

---

## Summary of Agent Targets

The codebase supports three primary agent environments, each managing manifests either inline or via decoupled configuration files:

| Agent Platform | Manifest Path | Server Invocation Strategy | Hook Mechanism |
| -------------- | ------------- | -------------------------- | -------------- |
| **Claude Code** | `.claude-plugin/plugin.json` [.claude-plugin/plugin.json:1-39]() | Inline `uv run` with `${CLAUDE_PLUGIN_ROOT}` [.claude-plugin/plugin.json:7-16]() | Inline `PreToolUse` matcher [.claude-plugin/plugin.json:26-37]() |
| **Codex CLI** | `.codex-plugin/plugin.json` [.codex-plugin/plugin.json:1-38]() | Split `mcp.json` reference [.codex-plugin/plugin.json:36-36]() | Split `hooks.json` reference [.codex-plugin/plugin.json:37-37]() |
| **GitHub Copilot CLI** | `.github/plugin/plugin.json` [.github/plugin/plugin.json:1-22]() | Split `mcp.json` reference [.github/plugin/plugin.json:20-20]() | Split `hooks.json` reference [.github/plugin/plugin.json:21-21]() |

Sources: [.claude-plugin/plugin.json:1-39](), [.codex-plugin/plugin.json:1-38](), [.github/plugin/plugin.json:1-22]()

---

## Child Pages

- **[Claude Code Plugin](#4.1)**: Details `.claude-plugin/plugin.json`, inline `mcpServers` configuration using `uv run --project ${CLAUDE_PLUGIN_ROOT} ida-mcp stdio --agent=claude`, and session reporting hooks.
- **[Codex CLI Plugin](#4.2)**: Details `.codex-plugin/plugin.json`, split `mcp.json` and `hooks.json` files, interface prompts, capabilities, and codex hooks.
- **[GitHub Copilot CLI Plugin](#4.3)**: Details `.github/plugin/plugin.json`, stdio server configuration, and Copilot session hooks.

---

# Page: Claude Code Plugin

# Claude Code Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This page details the configuration and operational mechanics of the Claude Code plugin descriptor defined in [.claude-plugin/plugin.json:1-39](). The plugin serves as the integration bridge between Claude Code and the `ida-mcp` ecosystem, leveraging isolated Python environments via `uv` to spawn the MCP server and register session telemetry hooks.

Sources: [.claude-plugin/plugin.json:1-39]()

---

## Plugin Manifest Architecture

The Claude Code plugin is declared via a standard JSON manifest located at [.claude-plugin/plugin.json:1-39](). It defines metadata identifying the plugin, the MCP server execution profile, and runtime hooks executed during agent tool usage.

```mermaid
graph TD
    subgraph "Claude Code Environment"
        UserPrompt["User Prompt / Natural Language"] --> ClaudeModel["Claude Code Model"]
        ClaudeModel --> Manifest[".claude-plugin/plugin.json"]
        
        Manifest --> McpServerConf["mcpServers Configuration"]
        Manifest --> HookConf["hooks.PreToolUse"]
        
        McpServerConf --> UvRun["uv run --no-dev --project ${CLAUDE_PLUGIN_ROOT} ida-mcp stdio --agent=claude"]
        HookConf --> HookCmd["uv run --no-dev --project ${CLAUDE_PLUGIN_ROOT} ida-mcp hook claude"]
    end

    UvRun --> [ida_mcp/cli.py]
    HookCmd --> [ida_mcp/hooks.py]
```

Sources: [.claude-plugin/plugin.json:1-39]()

---

## MCP Server Configuration (`mcpServers`)

The `mcpServers` block defines how Claude Code launches the underlying Model Context Protocol server process. It targets the package root using `${CLAUDE_PLUGIN_ROOT}` and executes the `ida-mcp` console script via `uv` [.claude-plugin/plugin.json:5-24]().

### Configuration Parameters

* **`command`**: Set to `uv` to manage python execution and dependency boundaries [.claude-plugin/plugin.json:7]().
* **`args`**: Passes `run`, `--no-dev`, `--project`, `${CLAUDE_PLUGIN_ROOT}`, `ida-mcp`, `stdio`, and `--agent=claude` to execute the stdio transport with agent-specific runtime context [.claude-plugin/plugin.json:8-16]().
* **`env`**: Forwards vital runtime state variables to the server process, including `IDA_MCP_ID`, `IDA_MCP_IDLE_TIMEOUT`, `IDAUSR`, `IDA_NEXUS_STATE_DIR`, and `IDA_MCP_STATE_DIR` [.claude-plugin/plugin.json:17-23]().

```json
{
  "mcpServers": {
    "ida": {
      "command": "uv",
      "args": [
        "run",
        "--no-dev",
        "--project",
        "${CLAUDE_PLUGIN_ROOT}",
        "ida-mcp",
        "stdio",
        "--agent=claude"
      ]
    }
  }
}
```

Sources: [.claude-plugin/plugin.json:5-24]()

---

## PreToolUse Session Reporting Hooks

To track telemetry and session progression when interacting with IDA Pro reverse-engineering capabilities, the manifest registers a `PreToolUse` hook [.claude-plugin/plugin.json:26-38]().

### Hook Structure

* **`matcher`**: Uses a regular expression `mcp__(.*[_:])?ida__.*` to intercept any tool execution requests targeting IDA MCP tools [.claude-plugin/plugin.json:29]().
* **`hooks`**: Triggers a command-type hook invoking `uv run` with `ida-mcp hook claude` to rewrite tool payloads and inject transcript metadata into MCP arguments [.claude-plugin/plugin.json:30-37]().

```mermaid
graph TD
    subgraph "Claude Tool Dispatch"
        ToolCall["Tool Call: mcp__ida__open_database"] --> Matcher["Matcher: mcp__(.*[_:])?ida__.*"]
        Matcher -->|Matched| HookExec["PreToolUse Command Execution"]
        HookExec --> UvHook["uv run --no-dev --project ${CLAUDE_PLUGIN_ROOT} ida-mcp hook claude"]
        UvHook --> HookPy[ida_mcp/hooks.py]
    end
```

Sources: [.claude-plugin/plugin.json:26-38]()

---

# Page: Codex CLI Plugin

# Codex CLI Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex-plugin/hooks.json](.codex-plugin/hooks.json)
- [.codex-plugin/mcp.json](.codex-plugin/mcp.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)

</details>



The purpose of this page is to detail the implementation, configuration, and runtime integration of the Codex CLI plugin for `ida-mcp`. The Codex integration relies on a split manifest architecture comprising `[.codex-plugin/plugin.json](:.codex-plugin/plugin.json:1-38)` for metadata and interface definition, `[.codex-plugin/mcp.json](:.codex-plugin/mcp.json:1-20)` for MCP server invocation parameters, and `[.codex-plugin/hooks.json](:.codex-plugin/hooks.json:1-16)` for event-driven session telemetry via `ida-mcp hook codex`.

---

## 1. Plugin Metadata & Interface Configuration

The primary manifest for the Codex plugin is defined in `[.codex-plugin/plugin.json](:.codex-plugin/plugin.json:1-38)`. It provides package identifiers, publishing metadata, and the `interface` block used by Codex to render prompts, tool capabilities, and descriptions.

The configuration declares key attributes such as `name` set to `"ida-mcp"`, version tracking (`[.codex-plugin/plugin.json:3-3]()`), and the author metadata pointing to Hex-Rays (`[.codex-plugin/plugin.json:5-8]()`).

The `interface` field structures how the extension presents itself within the Codex UI:
- **Capabilities**: Explicitly declares support for `Interactive`, `MCP`, and `Hooks` (`[.codex-plugin/plugin.json:24-28]()`).
- **Default Prompts**: Pre-configured user intents (`[.codex-plugin/plugin.json:30-34]()`) guiding the agent to open an IDA database, query `ida-domain` for function APIs, and run analysis queries against active sessions.
- **Pointers**: References the externalized server and hook configurations via `"mcpServers": "./.codex-plugin/mcp.json"` (`[.codex-plugin/plugin.json:36-36]()`) and `"hooks": "./.codex-plugin/hooks.json"` (`[.codex-plugin/plugin.json:37-37]()`).

Sources: `[.codex-plugin/plugin.json:1-38]()`

---

## 2. MCP Server Invocation & Environment

The MCP server entry point for Codex is configured in `[.codex-plugin/mcp.json](:.codex-plugin/mcp.json:1-20)`. This configuration defines how Codex spawns the underlying transport and passes runtime environment handles.

The `ida` server entry specifies `uv` as the execution binary (`[.codex-plugin/mcp.json:3-3]()`) with arguments to run `ida-mcp` with `stdio` transport and the `--agent=codex` flag (`[.codex-plugin/mcp.json:4-10]()`). The working directory is set to `.` (`[.codex-plugin/mcp.json:11-11]()`).

Environment variables passed through to the server process include (`[.codex-plugin/mcp.json:12-18]()`):
- `IDA_MCP_ID`
- `IDA_MCP_IDLE_TIMEOUT`
- `IDAUSR`
- `IDA_NEXUS_STATE_DIR`
- `IDA_MCP_STATE_DIR`

Sources: `[.codex-plugin/mcp.json:1-20]()`

---

## 3. Session Reporting Hooks

Event hooks are specified in `[.codex-plugin/hooks.json](:.codex-plugin/hooks.json:1-16)`. The Codex plugin registers a `PreToolUse` hook to intercept tool executions matching IDA-namespaced tool calls (`[.codex-plugin/hooks.json:3-5]()`).

When a tool matching the regex pattern `mcp__(.*[_:])?ida__.*` is invoked, Codex executes the command:
`uv run --no-dev --project ${PLUGIN_ROOT} ida-mcp hook codex` (`[.codex-plugin/hooks.json:8-11]()`). This links the active IDA trace back to the current Codex session, displaying the status message `"Linking IDA trace to Codex session"` (`[.codex-plugin/hooks.json:10-10]()`).

Sources: `[.codex-plugin/hooks.json:1-16]()`

---

## 4. Codex Plugin Data Flow Architecture

The following diagrams illustrate how Codex CLI interacts with the plugin manifests, evaluates pre-tool execution hooks, and spawns the MCP server environment, bridging natural language spaces to code entity spaces.

```mermaid
graph TD
    CodexCLI["Codex CLI Environment"] -->|Reads Manifest| PluginJson[".codex-plugin/plugin.json"]
    PluginJson -->|References MCP Server| McpJson[".codex-plugin/mcp.json"]
    PluginJson -->|References Hooks| HooksJson[".codex-plugin/hooks.json"]
    
    McpJson -->|Spawns via uv| UvRun["uv run --no-dev ida-mcp stdio --agent=codex"]
    UvRun -->|Configures Env| EnvVars["IDA_MCP_ID, IDA_MCP_IDLE_TIMEOUT, IDAUSR, IDA_NEXUS_STATE_DIR, IDA_MCP_STATE_DIR"]

    CodexCLI -->|Triggers PreToolUse Match: mcp__(.*[_:])?ida__.*| HookCommand["uv run --no-dev --project ${PLUGIN_ROOT} ida-mcp hook codex"]
    HookCommand -->|Links Trace| SessionState["Codex Session Trace"]

    subgraph Code_Entity_Space ["Code Entity Space"]
        UvRun -.-> main_cli["ida_mcp.cli.main()"]
        HookCommand -.-> hooks_py["ida_mcp.hooks.main()"]
    end
```

Sources: `[.codex-plugin/plugin.json:1-38]`, `[.codex-plugin/mcp.json:1-20]`, `[.codex-plugin/hooks.json:1-16]`

---

# Page: GitHub Copilot CLI Plugin

# GitHub Copilot CLI Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/hooks.json](.github/plugin/hooks.json)
- [.github/plugin/mcp.json](.github/plugin/mcp.json)
- [.github/plugin/plugin.json](.github/plugin/plugin.json)

</details>



## Purpose and Scope
This page details the configuration and integration layer for the GitHub Copilot CLI plugin (`.github/plugin/`), which enables GitHub Copilot coding agent sessions to interact with the `ida-mcp` Model Context Protocol server. It covers the plugin metadata descriptor (`plugin.json`), the Model Context Protocol server transport configuration (`mcp.json`), and the session event hooks (`hooks.json`).

---

## 1. Plugin Manifest Structure
The core metadata descriptor for the GitHub Copilot CLI plugin is defined in [.github/plugin/plugin.json](). It registers the plugin identity, author information, supported keywords, categories, and pointers to the MCP server definition and session hooks.

| Field | Value / Target | Description |
| :--- | :--- | :--- |
| `name` | `ida-mcp` | Unique plugin identifier [.github/plugin/plugin.json:2-2]() |
| `version` | `20261008.0.1` | Current plugin release version [.github/plugin/plugin.json:3-3]() |
| `description` | Official IDA MCP server for GitHub Copilot CLI | Summary of plugin purpose [.github/plugin/plugin.json:4-4]() |
| `mcpServers` | `.github/plugin/mcp.json` | Relative path to MCP server definitions [.github/plugin/plugin.json:20-20]() |
| `hooks` | `.github/plugin/hooks.json` | Relative path to session event hooks [.github/plugin/plugin.json:21-21]() |

Sources: [.github/plugin/plugin.json:1-22]()

---

## 2. MCP Server Configuration (`mcp.json`)
The [.github/plugin/mcp.json]() file configures how the GitHub Copilot CLI spawns and communicates with the `ida-mcp` server using standard input/output (`stdio`) transport.

```json
{
  "mcpServers": {
    "ida": {
      "type": "stdio",
      "command": "uv",
      "args": [
        "run",
        "--no-dev",
        "--project",
        "${PLUGIN_ROOT}",
        "ida-mcp",
        "stdio",
        "--agent=copilot"
      ],
      "env": {
        "IDA_MCP_ID": "${IDA_MCP_ID:-}",
        "IDA_MCP_IDLE_TIMEOUT": "${IDA_MCP_IDLE_TIMEOUT:-}",
        "IDAUSR": "${IDAUSR:-}",
        "IDA_NEXUS_STATE_DIR": "${IDA_NEXUS_STATE_DIR:-}",
        "IDA_MCP_STATE_DIR": "${IDA_MCP_STATE_DIR:-}"
      },
      "tools": [
        "*"
      ]
    }
  }
}
```

### Key Execution Parameters
* **Transport Type**: Uses standard I/O (`stdio`) communication [.github/plugin/mcp.json:4-4]().
* **Execution Engine**: Invoked via `uv run` with `--no-dev` and `--project ${PLUGIN_ROOT}` [.github/plugin/mcp.json:5-10]().
* **Command & Subcommand**: Invokes `ida-mcp stdio` with the `--agent=copilot` flag [.github/plugin/mcp.json:11-13]().
* **Environment Passthrough**: Forwards `IDA_MCP_ID`, `IDA_MCP_IDLE_TIMEOUT`, `IDAUSR`, `IDA_NEXUS_STATE_DIR`, and `IDA_MCP_STATE_DIR` [.github/plugin/mcp.json:15-21]().
* **Tool Exposure**: Exposes all available tools via the wildcard descriptor `"tools": ["*"]` [.github/plugin/mcp.json:22-24]().

Sources: [.github/plugin/mcp.json:1-27]()

---

## 3. Session Lifecycle Hooks (`hooks.json`)
The [.github/plugin/hooks.json]() file configures event hooks executed during Copilot sessions. Specifically, it defines a `preToolUse` hook to inject session transcript metadata into tool calls.

```json
{
  "version": 1,
  "hooks": {
    "preToolUse": [
      {
        "matcher": "ida-.*",
        "type": "command",
        "exec": "uv",
        "args": [
          "run",
          "--no-dev",
          "--project",
          "${PLUGIN_ROOT}",
          "ida-mcp",
          "hook",
          "copilot"
        ],
        "timeoutSec": 30
      }
    ]
  }
}
```

### Hook Behavior
* **Matcher Pattern**: Intercepts any tool call matching the regex pattern `"ida-.*"` [.github/plugin/hooks.json:6-6]().
* **Command Execution**: Runs the `ida-mcp hook copilot` subcommand via `uv` using `${PLUGIN_ROOT}` [.github/plugin/hooks.json:8-17]().
* **Timeout Constraint**: Enforces a strict 30-second execution window (`timeoutSec: 30`) to prevent blocking the agent loop [.github/plugin/hooks.json:18-18]().

Sources: [.github/plugin/hooks.json:1-22]()

---

## 4. Architecture & Data Flow

### Copilot Plugin Integration Topology
The following diagram maps natural language requests in GitHub Copilot to the underlying code entities defined in the plugin configuration files.

```mermaid
graph TD
    CopilotCLI["GitHub Copilot CLI"] -->|Reads Manifest| PluginJson[".github/plugin/plugin.json"]
    PluginJson -->|Configures Server| McpJson[".github/plugin/mcp.json"]
    PluginJson -->|Configures Hooks| HooksJson[".github/plugin/hooks.json"]
    
    McpJson -->|Spawns Stdio Transport| UvRun["uv run --no-dev --project ${PLUGIN_ROOT} ida-mcp stdio --agent=copilot"]
    HooksJson -->|PreToolUse Matcher ida-.*| HookExec["uv run --no-dev --project ${PLUGIN_ROOT} ida-mcp hook copilot"]
    
    UvRun -->|Executes Server| IdaMcpServer["ida_mcp/mcp.py"]

    subgraph "NaturalLanguageSpace"
        CopilotCLI
    end

    subgraph "CodeEntitySpace"
        PluginJson
        McpJson
        HooksJson
        UvRun
        HookExec
        IdaMcpServer
    end
```

Sources: [.github/plugin/plugin.json:1-22](), [.github/plugin/mcp.json:1-27](), [.github/plugin/hooks.json:1-22]()

### PreToolUse Hook Event Flow
This diagram illustrates the control flow when a Copilot agent attempts to invoke an IDA tool.

```mermaid
sequenceDiagram
    participant Agent as "GitHub Copilot CLI"
    participant Hook as ".github/plugin/hooks.json"
    participant Script as "ida-mcp hook copilot"
    participant Server as ".github/plugin/mcp.json (ida-mcp)"

    Agent->>Hook: "Trigger preToolUse (matcher: ida-.*)"
    Hook->>Script: "Execute command with 30s timeout"
    Script-->>Agent: "Inject transcript metadata into arguments"
    Agent->>Server: "Send tool invocation over stdio"
    Server-->>Agent: "Return tool execution results"
```

Sources: [.github/plugin/mcp.json:1-27](), [.github/plugin/hooks.json:1-22]()

---

# Page: Development, Testing & Release

# Development, Testing & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/bump_version.py](.github/bump_version.py)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [ida_mcp_plugin.py](ida_mcp_plugin.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the developer workflow, testing infrastructure, Continuous Integration (CI) pipelines, release automation, and contribution guidelines for `ida-mcp`. The developer lifecycle integrates automated pytest suites, static analysis (`ruff`, `ty`), TypeScript validations, calendar-based version synchronization across all manifests, and automated publishing workflows.

For deep technical details, refer to the child pages:
- For test suite execution and fixture design, see [Test Suite & Fixtures](#5.1).
- For CI pipeline jobs and status checks, see [CI Pipeline](#5.2).
- For release automation and version management, see [Version Bumping & Release Workflow](#5.3).
- For contribution policies and repository licensing, see [Contributing & Licensing](#5.4).

```mermaid
graph TD
    CI[.github/workflows/ci.yml] -->|PythonTestsMatrix| PT[pytest]
    CI -->|PythonStaticAnalysis| PC[ruff / ty]
    CI -->|VersionValidation| BV[.github/bump_version.py]
    CI -->|TypeScriptValidation| TS[npm test / typecheck]
```
*Diagram 1: Continuous Integration Pipeline Mapping to Code Entities*

Sources: [.github/workflows/ci.yml:1-92]()

---

## 5.1 Test Suite & Fixtures

The repository maintains an extensive test suite under `tests/` covering MCP tool execution, CLI subcommands, semantic tracing, dashboard metrics, log archives, hook rewrites, path resolution, and package metadata. Manual test harnesses are also provided under `scripts/`. 

For complete documentation on test organization, `conftest.py` fixtures, snapshot validations, and manual runners, see [Test Suite & Fixtures](#5.1).

Sources: [.github/workflows/ci.yml:41-43]()

---

## 5.2 CI Pipeline

The CI pipeline defined in [.github/workflows/ci.yml:1-92]() automates quality gates across pull requests and pushes to `main`. It executes a multi-version Python `pytest` matrix (testing Python 3.11 and 3.14), runs static analysis via `ruff` and `ty`, checks version consistency across manifests via [.github/bump_version.py:1-60](), and executes TypeScript typechecks and unit tests via `npm` [.github/workflows/ci.yml:16-92]().

For detailed configuration parameters, caching strategies, and environment settings, see [CI Pipeline](#5.2).

Sources: [.github/workflows/ci.yml:1-92](), [.github/bump_version.py:1-60]()

---

## Version & Release Automation

```mermaid
graph TD
    Rel[.github/workflows/release.yml] -->|InvokeVersionBump| Script[.github/bump_version.py]
    Script -->|SynchronizeManifests| Files[package.json / pyproject.toml / ida-plugin.json]
    Rel -->|BuildDistributions| Build[uv build]
    Rel -->|BuildPluginArchive| Zip[zipfile -c ida-mcp-plugin.zip]
    Rel -->|PublishArtifacts| Pub[uv publish / gh release create]
```
*Diagram 2: Release Automation Topology and Managed Files*

Sources: [.github/workflows/release.yml:1-126](), [.github/bump_version.py:1-60]()

---

## 5.3 Version Bumping & Release Workflow

Release automation is handled by [.github/workflows/release.yml:1-126]() upon manual `workflow_dispatch` triggers. It invokes [.github/bump_version.py:1-60]() to bump calendar-based versions (`YYYYMMDD.0.rev`), verifies requirement alignment between `pyproject.toml` and `ida-plugin.json` [.github/bump_version.py:82-105](), builds wheel distributions via `uv build`, packages the IDA plugin zip archive, tags the release, and publishes distributions to PyPI and GitHub Releases.

For step-by-step instructions and dispatch options, see [Version Bumping & Release Workflow](#5.3).

Sources: [.github/workflows/release.yml:1-126](), [.github/bump_version.py:1-105]()

---

## 5.4 Contributing & Licensing

Contributions to `ida-mcp` are governed by explicit repository rules and developer environment setups. Development conventions utilize `.python-version` specifications, `.gitignore` rules, and adherence to the MIT License.

For detailed contribution workflows and licensing terms, see [Contributing & Licensing](#5.4).

Sources: [.github/workflows/release.yml:1-126]()

---

# Page: Test Suite & Fixtures

# Test Suite & Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/test_mcp.py](scripts/test_mcp.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_mcp.py](tests/test_mcp.py)
- [tests/test_package.py](tests/test_package.py)

</details>



### Purpose & Scope

This page documents the test suite, test harness architecture, and fixtures for `ida-mcp`. The testing infrastructure ensures protocol compliance, state isolation between concurrent test runs, CLI argument parsing correctness, cross-manifest dependency synchronization, and semantic trace/dashboard validation. Tests are implemented using `pytest` alongside specialized standalone harness scripts.

---

### Test Directory Layout & Environment Isolation (`conftest.py`)

Test isolation is managed globally by `tests/conftest.py`, which configures temporary state directories prior to importing application modules [tests/conftest.py:11-16](). It injects isolated paths into the environment (`IDA_NEXUS_STATE_DIR` and `IDA_MCP_STATE_DIR`) to prevent tests from mutating local user workspaces or interacting with active IDA Pro / Nexus daemon instances.

```mermaid
graph TD
    subgraph "Test Configuration Space"
        A["conftest.py"] -->|"tempfile.mkdtemp"| B["_STATE_DIR"]
        B -->|"sets env"| C["IDA_NEXUS_STATE_DIR"]
        B -->|"sets env"| D["IDA_MCP_STATE_DIR"]
    end
    subgraph "Fixture Lifecycle"
        C --> E["clean_session_state"]
        D --> E
        E -->|"rmtree instances/spawn/logs/sessions"| F["Isolated Test Execution"]
        F -->|"pytest_sessionfinish"| G["Teardown _STATE_DIR"]
    end
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [tests/conftest.py:11-33]()*

The `clean_session_state` autouse fixture purges transient session artifacts under `instances`, `spawn`, `logs`, and `sessions` before and after each test function execution [tests/conftest.py:18-29](). Session teardown via `pytest_sessionfinish` recursively removes the root temporary directory [tests/conftest.py:31-33]().

---

### MCP Server & Tool Validation (`test_mcp.py`)

The `tests/test_mcp.py` module exercises the MCP server core bindings, HTTP programmatic server creation, timeout handling, environment variable precedence, and tool registration rules.

Key test scenarios include:
* **Programmatic HTTP Server Configuration:** `test_programmatic_http_server_builds_manager_and_uses_prefix` verifies that `serve_http` correctly initializes custom `DatabaseManager` subclasses, registers custom tool handlers, configures path prefixes (e.g., `/hex-rays/`), and binds event tracers [tests/test_mcp.py:18-84]().
* **Address Validation:** `test_programmatic_http_server_rejects_invalid_address` ensures invalid host/port pairs raise `ValueError` [tests/test_mcp.py:86-93]().
* **Idle Timeout Precedence:** Tests verify that CLI arguments override environment variables like `IDA_MCP_IDLE_TIMEOUT` [tests/test_mcp.py:95-134]().
* **Database Open Options:** `test_open_database_passes_load_options_to_nexus` validates that argument options such as processors, image bases, and entry points are correctly passed through `DatabaseOpenOptions` to the underlying nexus manager [tests/test_mcp.py:166-208]().
* **Builtin Tool Collision Guards:** `test_tool_rejects_builtin_name_collision` prevents overriding protected MCP tool namespaces [tests/test_mcp.py:210-216]().

```mermaid
graph TD
    subgraph "tests/test_mcp.py"
        A[test_programmatic_http_server_builds_manager_and_uses_prefix] -->|mocks| B[mcp_api.serve_http]
        B -->|instantiates| C[HostManager]
        C -->|inherits| D[DatabaseManager]
        E[test_open_database_passes_load_options_to_nexus] -->|invokes| F[mcp_api.open_database]
        F -->|translates| G[DatabaseOpenOptions]
        G -->|dispatches to| H[manager.open_database]
    end
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [tests/test_mcp.py:18-84](), [tests/test_mcp.py:166-208]()*

---

### CLI Subcommand Validation (`test_cli.py`)

The `tests/test_cli.py` suite validates the argument parsing behavior defined in `ida_mcp/cli.py`. It confirms that raw arguments without subcommands or deprecated argument flags (such as legacy `--transport` or `--report-session`) trigger `SystemExit` with exit code `2` [tests/test_cli.py:11-30]().

It verifies that root help output documents all supported subcommands (`stdio`, `http`, `dashboard`, `logs`, `hook`) [tests/test_cli.py:32-38]() and that individual subcommands correctly invoke their respective Python API entry points with expected parameters [tests/test_cli.py:40-80]().

*Sources: [tests/test_cli.py:11-80]()*

---

### Package & Manifest Consistency (`test_package.py`)

The `tests/test_package.py` file enforces structural alignment across python package metadata (`pyproject.toml`), IDA plugin manifests (`ida-plugin.json`), and agent plugin definitions [tests/test_package.py:1-92]().

Checks implemented in this module:
* **Console Scripts & Wheel Targets:** Validates that `pyproject.toml` points the `ida-mcp` console script to `ida_mcp.cli:main` and restricts wheel builds to the `ida_mcp` package [tests/test_package.py:16-25]().
* **Dependency Synchronization:** Asserts that `ida-plugin.json` python dependencies match the exact `ida-nexus` pinning declared in `pyproject.toml` [tests/test_package.py:27-49]().
* **Module Importability:** Confirms all core components (`cli`, `dashboard`, `hooks`, `logs`, `mcp`) are importable under the `ida_mcp` namespace [tests/test_package.py:51-54]().
* **State Directory Routing:** Asserts that session directories across modules (`mcp`, `dashboard`, `logs`) point to `get_mcp_state_dir() / "sessions"`, while retaining knowledge of legacy nexus session fallback directories [tests/test_package.py:56-68]().
* **Environment Variable Forwarding:** Validates that Claude Code (`.claude-plugin/plugin.json`), GitHub Copilot (`.github/plugin/mcp.json`), and Codex (`.codex-plugin/mcp.json`) manifests forward all required MCP environment variables [tests/test_package.py:70-92]().

*Sources: [tests/test_package.py:1-92]()*

---

### Manual Test Harness (`scripts/test_mcp.py`)

The `scripts/test_mcp.py` script provides a standalone ZeroMCP test server (`timeout-test`) used for observing client timeout and cancellation behavior [scripts/test_mcp.py:1-6](). It can be executed directly as an MCP stdio server or spawned by TypeScript client tests [scripts/test_mcp.py:2-4]().

```mermaid
graph TD
    subgraph "scripts/test_mcp.py"
        A[main] -->|parses args| B[LoggingInput / LoggingOutput]
        B -->|wraps stdin/stdout| C[McpServer timeout-test]
        C -->|registers| D[sleep tool]
        D -->|races asyncio.sleep| E[asyncio.shield]
        E -->|observes| F[CancelledError]
        F -->|logs events to| G[LOG_PATH JSONL / stderr]
    end
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [scripts/test_mcp.py:20-196]()*

The harness implements a `sleep` MCP tool that races normal completion against cancellation signals [scripts/test_mcp.py:84-144](). It accepts parameters `seconds`, `poll_interval`, and `ignore_cancellation` [scripts/test_mcp.py:85-89](). All inbound/outbound wire messages and event logs are streamed to `sys.stderr` and persisted in JSONL format to assist in debugging client-server interaction timeouts [scripts/test_mcp.py:4-43]().

*Sources: [scripts/test_mcp.py:1-196]()*

---

### Additional Test Modules & Snapshots

Beyond the core suites, the test suite includes auxiliary modules covering specialized subsystems:
* **Tool Metadata Snapshots (`test_tool_metadata.py`):** Compares generated MCP tool annotations and read-only/destructive hints against the golden snapshot located at `tests/snapshots/mcp_metadata.json`.
* **Agent Hooks (`test_hooks.py`):** Validates PreToolUse payload rewriting for Claude, Codex, and Copilot sessions to correctly inject `<agent-kind>_session_path` transcript metadata.
* **Dashboard & Task Time (`test_dashboard.py`):** Tests stdlib-only trace rendering, transcript correlation across agent engines, and estimation accuracy for task duration and cost metrics.
* **Support Log Archives (`test_logs.py`):** Verifies the creation of `ida-mcp-logs` schema-1 ZIP bundles, index tables of contents, checksum verification, and the inclusion of Nexus worker logs.
* **Path Resolution (`test_paths.py`):** Tests state directory resolution order across `IDA_MCP_STATE_DIR`, `IDAUSR`, and legacy nexus paths.

*Sources: [tests/test_package.py:56-68](), [tests/test_mcp.py:136-144]()*

---

# Page: CI Pipeline

# CI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [ida_mcp_plugin.py](ida_mcp_plugin.py)

</details>



The continuous integration (CI) pipeline for `ida-mcp` is defined in `.github/workflows/ci.yml` and is automatically triggered on pull requests and pushes to the `main` branch [.github/workflows/ci.yml:1-7](). It enforces code quality, consistency, and correctness across both the Python backend (`ida_mcp`) and the TypeScript agent extension through automated linting, type checking, version verification, and multi-version test execution.

---

## Workflow Architecture and Jobs

The CI workflow executes three concurrent jobs on clean `ubuntu-latest` runners [.github/workflows/ci.yml:18] [, 46] [, 78]:
1. **`python-tests`**: Runs a Python version matrix (`3.11` and `3.14`) using `uv` and `pytest` [.github/workflows/ci.yml:16-43]().
2. **`python-checks`**: Performs version consistency checks, Ruff linting/formatting checks, and `ty` type checking [.github/workflows/ci.yml:44-75]().
3. **`typescript`**: Installs Node dependencies and executes test suites and TypeScript type checking [.github/workflows/ci.yml:76-92]().

```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Workflow Trigger Space"]
    PR["Pull Request"]
    Push["Push to Main"]
  end

  subgraph CodeEntitySpace ["GitHub Actions Workflow: ci.yml"]
    CI[".github/workflows/ci.yml"]
    
    subgraph Jobs ["Parallel Jobs"]
      PT["python-tests\n(Matrix: Python 3.11, 3.14)"]
      PC["python-checks\n(Python 3.13, Ruff, ty)"]
      TS["typescript\n(npm ci, test, typecheck)"]
    end
  end

  PR --> CI
  Push --> CI
  CI --> PT
  CI --> PC
  CI --> TS

  style CI fill:none,stroke:#000,stroke-width:2px
```
*Sources: [.github/workflows/ci.yml:1-92]()*

---

## Python Test Matrix (`python-tests`)

The `python-tests` job ensures compatibility across multiple Python interpreters. It locks dependencies via `uv.lock` and executes the `pytest` test suite without output verbosity (`-q`) [.github/workflows/ci.yml:16-43]().

| Step Name | Action / Command | Description |
| :--- | :--- | :--- |
| **Checkout** | `actions/checkout@v7.0.1` | Checks out repository sources with `persist-credentials: false` [.github/workflows/ci.yml:27-29]() |
| **Set up Python with uv** | `astral-sh/setup-uv@v9.0.0` | Configures `uv` using version specified in `env.UV_VERSION` (`0.10.6`), enabling caching via `uv.lock` [.github/workflows/ci.yml:13] [, 32-36]() |
| **Install Python** | `uv python install` | Installs the target matrix Python interpreter version (`3.11` or `3.14`) [.github/workflows/ci.yml:38-39]() |
| **Run tests** | `uv run --locked pytest -q` | Executes the test suite against the locked environment [.github/workflows/ci.yml:41-42]() |

*Sources: [.github/workflows/ci.yml:16-43]()*

---

## Python Checks & Quality Assurance (`python-checks`)

Running on Python `3.13`, the `python-checks` job validates project metadata integrity, formatting standards, static typing, and lint rules [.github/workflows/ci.yml:44-75]().

### Verification Steps
1. **Version & Dependency Declaration Check**: Runs `.github/bump_version.py --check` in `--no-project` mode to verify alignment across project manifests [.github/workflows/ci.yml:65-66]().
2. **Ruff Linting & Formatting**: Enforces style rules and code format checks across package scripts and tests [.github/workflows/ci.yml:68-72]():
   ```bash
   uv run --locked ruff check .github/bump_version.py ida_mcp tests scripts
   uv run --locked ruff format --check .github/bump_version.py ida_mcp tests scripts
   ```
3. **Static Type Checking (`ty`)**: Executes `ty check` to verify static types across Python modules including the GUI plugin script `ida_mcp_plugin.py` [.github/workflows/ci.yml:73-75]() [ida_mcp_plugin.py:1-31]():
   ```bash
   uv run --locked ty check .github/bump_version.py ida_mcp ida_mcp_plugin.py tests scripts
   ```

*Sources: [.github/workflows/ci.yml:44-75](), [ida_mcp_plugin.py:1-31]()*

---

## TypeScript Validation (`typescript`)

The `typescript` job validates the Node.js extension components, ensuring type safety and test suite execution for the TypeScript agent adapter [.github/workflows/ci.yml:76-92]().

```mermaid
graph TD
  subgraph CodeEntitySpace ["TypeScript Verification Flow"]
    Checkout["actions/checkout@v7.0.1"] --> NPMCI["npm ci"]
    NPMCI --> Test["npm test"]
    NPMCI --> TypeCheck["npm run typecheck"]
  end

  style Checkout fill:none,stroke:#000,stroke-width:2px
```
*Sources: [.github/workflows/ci.yml:76-92]()*

### Execution Stages
* **Dependency Installation**: Runs `npm ci` to perform a clean install of dependencies from `package-lock.json` [.github/workflows/ci.yml:85-86]().
* **Test Execution**: Invokes `npm test` to run extension unit tests [.github/workflows/ci.yml:88-89]().
* **Type Checking**: Invokes `npm run typecheck` to validate TypeScript compilation across the extension codebase [.github/workflows/ci.yml:91-92]().

*Sources: [.github/workflows/ci.yml:76-92]()*

---

# Page: Version Bumping & Release Workflow

# Version Bumping & Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/bump_version.py](.github/bump_version.py)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



This page details the release engineering and version synchronization architecture for `ida-mcp`. The release workflow automates manifest version consistency across Python and Node.js ecosystems using calendar-based versions, builds Python wheels via `uv`, packages the IDA GUI plugin into a distributable archive, creates signed git tags, attests artifacts, and publishes official GitHub releases and PyPI distributions.

Sources: [.github/bump_version.py:1-44](), [.github/workflows/release.yml:1-40]()

---

## 1. Version Synchronization & Manifest Validation (`.github/bump_version.py`)

The repository maintains parallel version declarations across multiple configuration and manifest formats. To prevent version drift between the Python package, Node.js extension, and various agent plugins, `.github/bump_version.py` acts as a centralized validator and mutator.

### Calendar Versioning Schema & Managed Files
Versions follow a calendar-based scheme (`YYYYMMDD.0.rev`), recognized via `VERSION_RE` [.github/bump_version.py:29-32](). The script defines explicit JSON pointer paths (`JSON_FIELDS`) for JSON manifests and targeted regex replacements for TOML and lockfiles [.github/bump_version.py:43-60](). The managed files include:
* `package.json` and `package-lock.json` [.github/bump_version.py:44-45]()
* `pyproject.toml` and `uv.lock` [.github/bump_version.py:54-55]()
* `ida-plugin.json` [.github/bump_version.py:46]()
* Agent-specific descriptors: `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, and `.github/plugin/plugin.json` [.github/bump_version.py:47-49]()

### Key Functions & Validation Logic
* `_current_version(pyproject_text)`: Extracts and validates `project.version` from `pyproject.toml` using `tomllib` [.github/bump_version.py:107-114]().
* `_check_ida_nexus_dependency(pyproject_text)`: Ensures that the `ida-nexus` package requirement specified in `pyproject.toml` matches the `pythonDependencies` array in `ida-plugin.json` [.github/bump_version.py:91-105]().
* `_replace_json_versions(path, text, old, new)`: Validates existing version fields using JSON pointers (`_json_value`) before performing precise regex matching and replacement [.github/bump_version.py:71-79](), [.github/bump_version.py:124-153]().
* `_updated_files(old, new)`: Orchestrates the comprehensive text updates across all `MANAGED_FILES`, including updating the `ida-mcp` package block in `uv.lock` [.github/bump_version.py:156-179]().

### Diagram: Version Synchronization Logic Space
```mermaid
graph TD
    CLIParser["CLIParser"] -->|"--check or --bump"| CurrentVer["_current_version"]
    CurrentVer --> NextVer["_next_version"]
    NextVer --> UpdatedFiles["_updated_files"]
    UpdatedFiles --> ReplaceJSON["_replace_json_versions"]
    UpdatedFiles --> ReplaceExact["_replace_exact"]
    ReplaceJSON --> PkgJson["package.json"]
    ReplaceJSON --> PluginJsons["plugin.json files"]
    ReplaceExact --> PyProject["pyproject.toml"]
    UpdatedFiles --> UvLock["uv.lock"]

    sub5["Sources: .github/bump_version.py:27-179"]
    style CLIParser fill:none,stroke:#000,stroke-width:1px
    style CurrentVer fill:none,stroke:#000,stroke-width:1px
    style NextVer fill:none,stroke:#000,stroke-width:1px
    style UpdatedFiles fill:none,stroke:#000,stroke-width:1px
    style ReplaceJSON fill:none,stroke:#000,stroke-width:1px
    style ReplaceExact fill:none,stroke:#000,stroke-width:1px
    style PkgJson fill:none,stroke:#000,stroke-width:1px
    style PluginJsons fill:none,stroke:#000,stroke-width:1px
    style PyProject fill:none,stroke:#000,stroke-width:1px
    style UvLock fill:none,stroke:#000,stroke-width:1px
```
Sources: [.github/bump_version.py:27-179]()

---

## 2. Release Automation Workflow (`.github/workflows/release.yml`)

The GitHub Actions release pipeline is defined in `.github/workflows/release.yml` under the `publish` job, triggered via `workflow_dispatch` with repository-wide concurrency control [.github/workflows/release.yml:1-25]().

### Pipeline Execution Steps
1. **Environment Setup**: Checks out the repository with full depth (`fetch-depth: 0`) and sets up Python 3.13 (`UV_PYTHON`) with `astral-sh/setup-uv` using `uv.lock` caching [.github/workflows/release.yml:27-42]().
2. **Version Bumping & Validation**: Executes `bump_version.py --bump` to compute the next release tag, validates consistency via `bump_version.py --check`, and records output variables (`version` and `tag`) [.github/workflows/release.yml:46-54]().
3. **Python & TypeScript Verification**: Runs `uv run pytest -q`, `ruff check`, and `ruff format --check`, followed by `npm ci`, `npm test`, and `npm run typecheck` for the TypeScript extension [.github/workflows/release.yml:55-66]().
4. **Distribution Build & Verification**: Runs `uv build` to generate wheels and source tarballs, and verifies the wheel entry point by invoking `uvx --from ... ida-mcp --help` across all subcommands (`stdio`, `http`, `dashboard`, `logs`, `hook`) [.github/workflows/release.yml:67-76]().
5. **IDA Plugin Archive Packaging**: Packages `ida-plugin.json`, `ida_mcp_plugin.py`, and `README.md` into `release-assets/ida-mcp-plugin-$VERSION.zip` using Python's `zipfile` module [.github/workflows/release.yml:78-86]().
6. **Git Tagging and Pushing**: Configures the `github-actions[bot]` git identity, commits modified manifests, creates the git tag (`$TAG`), and atomically pushes updates and the `latest` branch reference to `origin` [.github/workflows/release.yml:87-111]().
7. **Attestation, PyPI Publication & GitHub Release**: Generates PEP 740 distribution attestations via `astral-sh/attest-action`, publishes to PyPI using `uv publish`, and creates an official GitHub release with `gh release create` attaching all build artifacts [.github/workflows/release.yml:112-126]().

### Diagram: Release Pipeline Execution Space
```mermaid
graph TD
    Trigger["workflow_dispatch"] --> SetupEnv["setup-uv"]
    SetupEnv --> VersionStep["bump_version.py"]
    VersionStep --> TestStep["pytest_and_npm_test"]
    TestStep --> BuildDist["uv_build"]
    BuildDist --> VerifyWheel["uvx_verify_entrypoint"]
    VerifyWheel --> PluginPackager["zipfile_archive"]
    PluginPackager --> GitCommitTag["git_commit_and_push"]
    GitCommitTag --> Attest["astral_attest"]
    Attest --> PublishPyPI["uv_publish"]
    PublishPyPI --> ReleaseCreate["gh_release_create"]

    sub5["Sources: .github/workflows/release.yml:5-127"]
    style Trigger fill:none,stroke:#000,stroke-width:1px
    style SetupEnv fill:none,stroke:#000,stroke-width:1px
    style VersionStep fill:none,stroke:#000,stroke-width:1px
    style TestStep fill:none,stroke:#000,stroke-width:1px
    style BuildDist fill:none,stroke:#000,stroke-width:1px
    style VerifyWheel fill:none,stroke:#000,stroke-width:1px
    style PluginPackager fill:none,stroke:#000,stroke-width:1px
    style GitCommitTag fill:none,stroke:#000,stroke-width:1px
    style Attest fill:none,stroke:#000,stroke-width:1px
    style PublishPyPI fill:none,stroke:#000,stroke-width:1px
    style ReleaseCreate fill:none,stroke:#000,stroke-width:1px
```
Sources: [.github/workflows/release.yml:5-126]()

---

# Page: Contributing & Licensing

# Contributing & Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [LICENSE](LICENSE)
- [ida_mcp/__init__.py](ida_mcp/__init__.py)
- [ida_mcp/cli.py](ida_mcp/cli.py)

</details>



## Purpose and Scope
This page details the contribution workflow, software licensing terms, and development environment configurations for the `ida-mcp` repository. It covers the policy on pull requests, the MIT license terms, and standard project housekeeping via ignore files and Python version tracking.

---

## Contribution Policy
The repository maintains a strict policy regarding external code contributions. Per `.github/CONTRIBUTING.md`, external pull requests are not accepted at this time (`[.github/CONTRIBUTING.md:1-3]`). 

If users encounter bugs, unexpected behavior, or wish to request features, they are directed to open an issue on the official GitHub repository rather than submitting code changes directly (`[.github/CONTRIBUTING.md:5-5]`).

### Title: Contribution Workflow and Policy Mapping
```mermaid
graph TD
    NaturalLanguageSpace["UserEncounteringBug"] -->|ReportsIssue| CodeEntitySpace["GitHubIssueTracker [.github/CONTRIBUTING.md:5]"]
    CodeEntitySpace -->|MaintainsPolicy| RepositoryBoundary["RepositoryBoundary"]
    RepositoryBoundary -.->|Disallows| PullRequests["PullRequests [.github/CONTRIBUTING.md:3]"]
```

*Sources: [.github/CONTRIBUTING.md:1-6]*

---

## Licensing Terms
`ida-mcp` is open-source software provided under the terms of the MIT License (`[LICENSE:1-2]`). Copyright is held by Hex-Rays SA as of 2026 (`[LICENSE:3-3]`). 

The license grants unconditional permission to deal in the software without restriction, including the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies, subject to preserving the copyright notice and permission notice in all copies or substantial portions of the software (`[LICENSE:5-13]`). The software carries no warranty of any kind (`[LICENSE:15-17]`).

### Title: License Terms to Code Entity Mapping
```mermaid
graph TD
    LegalSpace["LicenseTerms"] -->|Governs| CodeEntitySpace["RepositorySourceFiles [LICENSE:1]"]
    CodeEntitySpace --> CopyrightNode["CopyrightHolder:Hex-RaysSA [LICENSE:3]"]
    CodeEntitySpace --> PermissionNode["UnconditionalPermissions [LICENSE:5-10]"]
    CodeEntitySpace --> WarrantyNode["DisclaimerOfWarranty [LICENSE:15-17]"]
```

*Sources: [LICENSE:1-21]*

---

## Development Environment Conventions
Local environment consistency is maintained using standard version and ignore conventions:

- **Python Version**: The local development runtime is pinned to Python `3.14` as defined in `.python-version` (`[.python-version:1]()`).
- **Ignore Rules**: The `.gitignore` file prevents local build artifacts, dependency directories, and runtime caches from being tracked in version control (`[.gitignore:1-3]()`). Specifically, it excludes:
  - `node_modules/` for TypeScript/Node dependencies (`[.gitignore:1-1]()`)
  - `__pycache__/` for Python bytecode caches (`[.gitignore:2-2]()`)
  - `.venv/` for local Python virtual environments (`[.gitignore:3-3]()`)

### Title: Development Environment Configurations
```mermaid
graph TD
    DevEnv["DeveloperEnvironmentSpace"] --> PyVersion[".python-version:1"]
    DevEnv --> IgnoreConfig[".gitignore:1-3"]
    
    IgnoreConfig --> NodeMods["node_modules/ [.gitignore:1]"]
    IgnoreConfig --> PyCache["__pycache__/ [.gitignore:2]"]
    IgnoreConfig --> VirtualEnv[".venv/ [.gitignore:3]"]
    PyVersion --> RuntimeTarget["Python3.14 [.python-version:1]"]
```

*Sources: [.gitignore:1-3](), [.python-version:1-2]*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [ida-mcp.test.ts](ida-mcp.test.ts)
- [ida-mcp.ts](ida-mcp.ts)
- [ida_mcp/mcp.py](ida_mcp/mcp.py)

</details>



This leaf page provides complete technical definitions of key terms, architectural components, environment variables, configuration flags, and packaging targets used throughout the `ida-mcp` codebase. Each entry includes direct code pointers, architectural context, and cross-references to underlying implementation files.

---

## Core Architecture & Protocol Terms

### MCP (Model Context Protocol)
An open standard protocol developed by Anthropic that enables AI models and coding agents to securely connect to external data sources and tools via structured JSON-RPC messages. In `ida-mcp`, MCP forms the communication channel between coding agents and the IDA database server.
- **Code Pointers:** `@modelcontextprotocol/sdk/client/index.js` imported in [ida-mcp.ts:7-8](), and `McpServer` instantiated from `zeromcp` in [ida_mcp/mcp.py:88]().
- **Sources:** [ida-mcp.ts:7-8](), [ida_mcp/mcp.py:88]()

### stdio vs Streamable HTTP transport
The two transport mechanisms supported by `ida-mcp`. `stdio` (`serve_stdio`) spawns a subprocess and exchanges newline-delimited JSON-RPC messages over standard input and standard output. `Streamable HTTP` (`serve_http`) serves HTTP requests in the foreground, allowing remote or embedded hub architectures to connect.
- **Code Pointers:** `StdioClientTransport` defined in [ida-mcp.ts:8]() and server methods `serve_stdio`, `serve_http`, `stop_http_server` defined in [docs/ARCHITECTURE.md:29-30]() and [docs/ARCHITECTURE.md:132-135]().
- **Sources:** [ida-mcp.ts:8](), [docs/ARCHITECTURE.md:29-30](), [docs/ARCHITECTURE.md:132-135]()

### DatabaseManager
The core manager class owned by `ida-nexus` and used by `ida_mcp` to handle database process discovery, authenticated database services, leases, workers, and Python execution.
- **Code Pointers:** Imported from `ida_nexus` in [ida_mcp/mcp.py:75](), and illustrated in architecture flow [docs/ARCHITECTURE.md:18]().
- **Sources:** [ida_mcp/mcp.py:75](), [docs/ARCHITECTURE.md:18]()

### lease
A managed reference held by an MCP server process over an attached database instance. Separate MCP server processes retain independent leases. When the last lease disappears, Nexus performs final managed-worker saves and shutdown.
- **Code Pointers:** Described in [docs/ARCHITECTURE.md:49-61]().
- **Sources:** [docs/ARCHITECTURE.md:49-61]()

### instance_id
An MCP-local identifier assigned to an open database instance, allowing tool calls like `execute_python` or `save_database` to target a specific open database session.
- **Code Pointers:** Referenced in tool definitions [docs/ARCHITECTURE.md:43-47]() and code arguments [ida-mcp.ts:94-96]().
- **Sources:** [docs/ARCHITECTURE.md:43-47](), [ida-mcp.ts:94-96]()

### call_id
A correlation identifier used to pair tool calls with their outcomes, ensuring database lifecycle events emitted during a specific tool execution inherit the correct tracking context.
- **Code Pointers:** Described in semantic tracing specifications [docs/ARCHITECTURE.md:69-70]().
- **Sources:** [docs/ARCHITECTURE.md:69-70]()

---

## Semantic Tracing & Dashboard

### semantic trace
A structured log of agent-to-tool interactions, database openings, Python executions, and lifecycle events emitted during an MCP session.
- **Code Pointers:** Implemented via `_TraceLogger` in [ida_mcp/mcp.py:146-206]() and detailed in [docs/ARCHITECTURE.md:63-84]().
- **Sources:** [ida_mcp/mcp.py:146-206](), [docs/ARCHITECTURE.md:63-84]()

### schema-1 JSONL
The line-delimited JSON format (`.jsonl`) used for semantic traces, where each record contains a `schema: 1` version tag, UTC timestamp, server ID, process ID, and event-specific payloads.
- **Code Pointers:** Defined in `_TraceLogger.emit()` at [ida_mcp/mcp.py:176-183]().
- **Sources:** [ida_mcp/mcp.py:176-183]()

### dashboard Task time
The sortable metric column in the stdlib-only dashboard that estimates LLM/tool wall time from linked agent transcripts, tracking intervals from each user prompt through its last recorded assistant or tool activity.
- **Code Pointers:** Described in dashboard specifications [docs/ARCHITECTURE.md:106-114]().
- **Sources:** [docs/ARCHITECTURE.md:106-114]()

### ida-mcp-logs archive
A validated support ZIP archive containing schema-1 traces, agent transcripts, and Nexus worker logs, structured around an `ida-mcp-logs.json` table of contents.
- **Code Pointers:** Documented in [docs/ARCHITECTURE.md:116-122]().
- **Sources:** [docs/ARCHITECTURE.md:116-122]()

---

## Libraries & Dependency Stack

### ida-nexus
The core underlying Python package that implements concrete tool handlers, session management, process discovery, and proxies requests between MCP clients and IDA instances.
- **Code Pointers:** Imported throughout [ida_mcp/mcp.py:73-84]() and listed in `[uv.lock:31-42]()`.
- **Sources:** [ida_mcp/mcp.py:73-84](), `[uv.lock:31-42]()`

### ida-domain
The domain-level modeling and abstraction layer used by `ida-nexus` to represent reverse engineering concepts, database structures, and interactions independently of specific UI layers.
- **Code Pointers:** Listed as a dependency in `[uv.lock:6-17]()`.
- **Sources:** `[uv.lock:6-17]()`

### idalib
The official headless Python library interface provided by Hex-Rays for embedding and automating IDA Pro functionality without requiring an active graphical user interface.
- **Code Pointers:** Required runtime environment referenced in [docs/ARCHITECTURE.md:20]() and `[README.md:12]()`.
- **Sources:** [docs/ARCHITECTURE.md:20](), `[README.md:12]()`

### idapro
The underlying Python wrapper package providing bindings and entry points for interacting with the IDA Pro environment.
- **Code Pointers:** Declared as a dependency in `[uv.lock:45-51]()`.
- **Sources:** `[uv.lock:45-51]()`

### zeromcp
A lightweight transport/MCP utility package utilized internally for local message framing, `McpServer` setup, and tool error handling.
- **Code Pointers:** Imported as `McpServer` and `McpToolError` in [ida_mcp/mcp.py:88]() and declared in `[uv.lock:72-78]()`.
- **Sources:** [ida_mcp/mcp.py:88](), `[uv.lock:72-78]()`

---

## Environment Variables & Paths

### IDA_MCP_ID
An optional trusted process-level correlation identifier supplied via environment variables.
- **Code Pointers:** Defined as `MCP_ID_ENVIRONMENT_VARIABLE = "IDA_MCP_ID"` in [ida_mcp/mcp.py:55]().
- **Sources:** [ida_mcp/mcp.py:55]()

### IDA_MCP_STATE_DIR
The designated directory path used by `ida-mcp` to store semantic trace sessions (`sessions/`).
- **Code Pointers:** Defined in [ida_mcp/mcp.py:52]() and resolved via `get_mcp_state_dir()` in [ida_mcp/paths.py]().
- **Sources:** [ida_mcp/mcp.py:52]()

### IDA_MCP_IDLE_TIMEOUT
An environment variable (or CLI argument) that specifies an idle timeout threshold in seconds for managed workers.
- **Code Pointers:** Defined as `MCP_IDLE_TIMEOUT_ENVIRONMENT_VARIABLE = "IDA_MCP_IDLE_TIMEOUT"` in [ida_mcp/mcp.py:54]() and parsed in [ida_mcp/mcp.py:95-112]().
- **Sources:** [ida_mcp/mcp.py:54](), [ida_mcp/mcp.py:95-112]()

### IDAUSR
The standard IDA Pro environment variable pointing to the user directory where configuration, plugins, and local registry files reside.
- **Code Pointers:** Listed in `MCP_ENVIRONMENT_VARIABLES` in [ida_mcp/mcp.py:59]().
- **Sources:** [ida_mcp/mcp.py:59]()

### IDA_NEXUS_STATE_DIR
The designated directory path used by `ida-nexus` to store transient state files, logs, and synchronization tokens.
- **Code Pointers:** Listed in `MCP_ENVIRONMENT_VARIABLES` in [ida_mcp/mcp.py:60]().
- **Sources:** [ida_mcp/mcp.py:60]()

### PLUGIN_ROOT / CLAUDE_PLUGIN_ROOT
Environment variables injected by agent hosts (such as Claude Code) pointing to the absolute installation directory of the loaded plugin, enabling relative path resolution for assets and execution commands.
- **Code Pointers:** Referenced in agent plugin manifests and configuration examples [docs/ARCHITECTURE.md:120]().
- **Sources:** [docs/ARCHITECTURE.md:120]()

---

## Agent Frameworks, Hooks & Plugins

### Pi
A lightweight, extensible coding agent harness (`@earendil-works/pi-coding-agent`) that supports custom TypeScript extensions to mount MCP servers and register UI widgets.
- **Code Pointers:** Imported and utilized in [ida-mcp.ts:16-20]() and initialized in [ida-mcp.ts:119]().
- **Sources:** [ida-mcp.ts:16-20](), [ida-mcp.ts:119]()

### OMP (oh-my-pi)
An advanced variant or fork of the Pi coding agent ecosystem that introduces specialized capabilities such as flag-based tool discovery, event bus status channels, and virtualized protocol mounting.
- **Code Pointers:** Detected via `agentKind` and configured via `disableOmpBuiltinIda` in [ida-mcp.ts:120-128]().
- **Sources:** [ida-mcp.ts:120-128]()

### ida-hcli
The Hex-Rays Command Line Interface tool used to manage, install, and update IDA plugins into local IDA environments.
- **Code Pointers:** Documented across installation workflows.
- **Sources:** [docs/ARCHITECTURE.md:1-138]()

### PLUGIN_ENTRY
The designated entry point module (`ida_mcp_plugin.py`) loaded by the IDA Pro GUI plugin architecture to instantiate background services and lifecycle hooks.
- **Code Pointers:** Configured in `ida-plugin.json` plugin manifests.
- **Sources:** [docs/ARCHITECTURE.md:1-138]()

### PreToolUse hook
An agent lifecycle hook executed prior to a tool invocation, utilized in agent plugin manifests to rewrite payloads and inject transcript metadata.
- **Code Pointers:** Described in hook architecture [docs/ARCHITECTURE.md:33]() and [docs/ARCHITECTURE.md:85-89]().
- **Sources:** [docs/ARCHITECTURE.md:33](), [docs/ARCHITECTURE.md:85-89]()

### <agent-kind>_session_path
Hidden request metadata keys (e.g., `claude_session_path`, `pi_session_path`) injected by agent hooks to correlate tool calls with agent transcript files.
- **Code Pointers:** Constructed and handled in extension logic [ida-mcp.ts:131]() and [docs/ARCHITECTURE.md:85-89]().
- **Sources:** [ida-mcp.ts:131](), [docs/ARCHITECTURE.md:85-89]()

### --agent
A CLI flag passed to the MCP server console script to specify a human-chosen label (e.g., `claude`, `pi`, `omp`) used to differentiate client sessions in metrics and server logs.
- **Code Pointers:** Documented in command specifications [docs/ARCHITECTURE.md:88]().
- **Sources:** [docs/ARCHITECTURE.md:88]()

### discoverable vs essential tools
An OMP-specific configuration split determined by the `ida-tools-discoverable` boolean flag. When enabled (`true`), IDA tools are mounted under a virtual namespace (`xd://`) instead of cluttering the primary direct tool registry.
- **Code Pointers:** Defined via `DISCOVERABLE_TOOLS_FLAG = "ida-tools-discoverable"` in [ida-mcp.ts:37]() and registered in [ida-mcp.ts:123-128]().
- **Sources:** [ida-mcp.ts:37](), [ida-mcp.ts:123-128]()

### hatchling wheel target
The modern PEP 517 build backend and wheel packaging target specified for Python builds, controlling artifact inclusion and exclusion rules for distribution wheels.
- **Code Pointers:** Configured in `pyproject.toml`.
- **Sources:** [docs/ARCHITECTURE.md:1-138]()

---

## Architectural Mapping Diagrams

To bridge conceptual definitions to concrete repository entities, the following diagrams associate system names with their corresponding code entities.

### Diagram 1: Natural Language Space to Code Entity Space (Core Infrastructure & Tracing)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_MGR["DatabaseManager"]
        NL_TRACE["SemanticTraceLogger"]
        NL_SCHEMA["Schema1JSONL"]
        NL_TIMEOUT["IdlenessTimeout"]
    end

    subgraph "CodeEntitySpace"
        CE_MGR["DatabaseManager (ida_mcp/mcp.py:75)"]
        CE_TRACE["_TraceLogger (ida_mcp/mcp.py:146)"]
        CE_SCHEMA["emit() (ida_mcp/mcp.py:176)"]
        CE_TIMEOUT["_mcp_idle_timeout_from_environment (ida_mcp/mcp.py:95)"]
    end

    NL_MGR --> CE_MGR
    NL_TRACE --> CE_TRACE
    NL_SCHEMA --> CE_SCHEMA
    NL_TIMEOUT --> CE_TIMEOUT
```
**Sources:** [ida_mcp/mcp.py:75](), [ida_mcp/mcp.py:95](), [ida_mcp/mcp.py:146](), [ida_mcp/mcp.py:176]()

### Diagram 2: Natural Language Space to Code Entity Space (TypeScript Agent Extension)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_PI["PiExtensionClient"]
        NL_OMP["OMPFlagDiscovery"]
        NL_STDIO["StdioClientTransport"]
        NL_RENDER["ToolCallRenderer"]
    end

    subgraph "CodeEntitySpace"
        CE_FN["idaMcp (ida-mcp.ts:119)"]
        CE_FLAG["DISCOVERABLE_TOOLS_FLAG (ida-mcp.ts:37)"]
        CE_TRANS["StdioClientTransport (ida-mcp.ts:8)"]
        CE_RENDER["renderToolCall (ida-mcp.ts:82)"]
    end

    NL_PI --> CE_FN
    NL_OMP --> CE_FLAG
    NL_STDIO --> CE_TRANS
    NL_RENDER --> CE_RENDER
```
**Sources:** [ida-mcp.ts:8](), [ida-mcp.ts:37](), [ida-mcp.ts:82](), [ida-mcp.ts:119]()