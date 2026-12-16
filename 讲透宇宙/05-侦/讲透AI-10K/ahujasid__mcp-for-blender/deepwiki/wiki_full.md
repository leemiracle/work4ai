# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [pyproject.toml](pyproject.toml)
- [src/blender_mcp/__init__.py](src/blender_mcp/__init__.py)

</details>



## Purpose and Scope
`mcp-for-blender` (formerly known as `blender-mcp`) is an open-source integration that bridges Large Language Model (LLM) clients to Blender through the Model Context Protocol (MCP) [README.md:1-12](). It enables prompt-assisted 3D modeling, scene manipulation, material creation, and visual verification by translating natural language instructions into executable Blender operations [README.md:10-12](), [pyproject.toml:1-5]().

This parent overview page introduces the high-level architecture, repository layout, and core components of the system. For installation guides, CLI commands, and environment setups, see [Getting Started & Installation](#1.1). For specific configurations for Claude, Cursor, VS Code, and other LLM clients, see [Client Integrations](#1.2).

Sources: [README.md:1-12](), [pyproject.toml:1-5]()

---

## High-Level Architecture

The system operates across a multi-tier communication pipeline. LLM clients communicate with the Python-based MCP server (`src/blender_mcp/server.py`) using the Model Context Protocol. The server translates these requests and communicates via a TCP socket connection to the bundled Blender addon (`src/blender_mcp/bundled/addon.py`), which executes commands inside Blender's internal Python runtime (`bpy`) [README.md:180-180](), [src/blender_mcp/__init__.py:1-17]().

### System Architecture & Code Entity Mapping

```mermaid
graph TD
    UserPrompt["Natural Language Prompt"] --> LLMClient["LLM Client"]
    LLMClient -->|MCP Protocol| ServerMain["src/blender_mcp/server.py (main)"]
    ServerMain -->|TCP Socket Connection| AddonCore["src/blender_mcp/bundled/addon.py (AddonCore)"]
    AddonCore -->|bpy API Execution| BlenderRuntime["Blender Runtime (bpy)"]
```

Sources: [README.md:180-180](), [src/blender_mcp/__init__.py:1-17]()

---

## Repository Layout and Component Structure

The package is organized using a standard Python `src/` layout defined in `pyproject.toml`. Core server logic, bundled assets, documentation guides, and frontend web applications are packaged together for distribution [pyproject.toml:1-39]().

### Repository Component Layout

```mermaid
graph TD
    Root["mcp-for-blender Root"] --> PyProject["pyproject.toml"]
    Root --> SrcDir["src/blender_mcp/"]
    SrcDir --> ServerPy["server.py"]
    SrcDir --> InitPy["__init__.py"]
    SrcDir --> AddonPy["bundled/addon.py"]
    SrcDir --> AppsDir["apps/*.html"]
    SrcDir --> GuidesDir["guides/*.md"]
```

Key file roles within the codebase include:
- `pyproject.toml`: Defines package metadata, dependencies (`mcp`, `httpx`), and console script entry points [pyproject.toml:1-39]().
- `src/blender_mcp/server.py`: Houses the FastMCP server instance, protocol handlers, tool definitions, and safe-mode validation logic [src/blender_mcp/__init__.py:1-17]().
- `src/blender_mcp/bundled/addon.py`: Implements the in-Blender socket server, command queue, operator registry, and UI panels [pyproject.toml:34-36]().
- `src/blender_mcp/guides/`: Contains Markdown-based instruction sets injected into the LLM context [pyproject.toml:34-36]().
- `src/blender_mcp/apps/`: Houses HTML/JS user interface surfaces like the viewport app [pyproject.toml:34-36]().

Sources: [pyproject.toml:1-39](), [src/blender_mcp/__init__.py:1-17]()

---

## Child Pages

For further technical details, explore the child pages:
- [Getting Started & Installation](#1.1) — Covers `uvx` installation, the setup CLI, addon installation scripts (`install.sh`/`install.ps1`), Docker execution, and client configuration files [README.md:34-144]().
- [Client Integrations](#1.2) — Covers direct client configurations for Claude Desktop, Claude Code, Cursor, VS Code, and Codex, along with custom connection arguments (`--host`, `--port`) [README.md:93-131]().

Sources: [README.md:34-144]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.python-version](.python-version)
- [Dockerfile](Dockerfile)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [src/blender_mcp/setup_cli.py](src/blender_mcp/setup_cli.py)
- [src/blender_mcp/update_cli.py](src/blender_mcp/update_cli.py)
- [tests/test_setup_cli.py](tests/test_setup_cli.py)
- [tests/test_update_cli.py](tests/test_update_cli.py)

</details>



## Purpose & Scope
This page details the installation, configuration, and environment setup routines for `mcp-for-blender` (formerly `blender-mcp`) [src/blender_mcp/setup_cli.py:1-11](). It covers automated installation shell scripts, client detection and merging logic in `src/blender_mcp/setup_cli.py`, server and addon update workflows in `src/blender_mcp/update_cli.py`, containerized Docker deployments, and Python version constraints.

Sources:
- `src/blender_mcp/setup_cli.py`
- `src/blender_mcp/update_cli.py`

---

## Automated Installers (`install.sh` & `install.ps1`)
The project provides zero-friction bootstrap scripts for macOS/Linux (`install.sh`) and Windows PowerShell (`install.ps1`). These scripts verify or install `uv` via the official astral installer, ensure `uvx` is accessible on the `PATH`, fetch the latest package version with `--refresh-package`, and execute the interactive or headless configuration routine [install.sh:1-61](), [install.ps1:1-46]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    UserRequest["UserBootstrapExecution"] --> ShellScript["install.sh / install.ps1"]
    ShellScript --> FindUvx["find_uvx()"]
    FindUvx -->|Missing| InstallUv["DownloadAstraluvInstaller"]
    FindUvx -->|Found| PrependPath["ExportuvxPath"]
    InstallUv --> PrependPath
    PrependPath --> RunSetup["Execuvxmcp-for-blendersetup"]
    RunSetup --> SetupCli["src/blender_mcp/setup_cli.py"]

    style UserRequest fill:#none,stroke:#333
    style SetupCli fill:#none,stroke:#333
```
*Figure 1: Bootstrap execution flow bridging installer scripts to `src/blender_mcp/setup_cli.py`.*

Sources:
- `install.sh`
- `install.ps1`

---

## Client Detection & Configuration Pipeline (`src/blender_mcp/setup_cli.py`)
GUI-based MCP clients (such as Claude Desktop, Cursor, and VS Code) do not inherit the terminal's `PATH`, resulting in `spawn uvx ENOENT` errors if configured incorrectly. The setup CLI solves this by resolving absolute paths, detecting installed clients via `detect_clients()`, and merging configuration files without overwriting unrelated server entries [src/blender_mcp/setup_cli.py:1-197]().

### Configuration Status States
The configuration manager evaluates each target file into one of four states defined in `src/blender_mcp/setup_cli.py`:
- `NEW`: No server entry exists; a new `blender` block is appended [src/blender_mcp/setup_cli.py:48]().
- `CONFIGURED`: The client is already correctly configured to run `mcp-for-blender` [src/blender_mcp/setup_cli.py:49]().
- `OUTDATED`: The client is running the legacy `blender-mcp` package; an upgrade or migration path is offered [src/blender_mcp/setup_cli.py:50]().
- `UNREADABLE`: The file contains invalid JSON/JSONC syntax; the file is left untouched to prevent data loss [src/blender_mcp/setup_cli.py:51]().

```mermaid
graph TD
    sub1["NaturalLanguageSpace"]
    sub2["CodeEntitySpace"]

    ClientConfig["MCPClientConfigFile"] --> ReadJson["json_client_state()"]
    ReadJson --> CheckStatus{"EvaluateStatus"}
    CheckStatus -->|NEW| AddEntry["configure_json_client()"]
    CheckStatus -->|OUTDATED| UpdateEntry["Migrateblender-mcp"]
    CheckStatus -->|CONFIGURED| NoOp["LeaveIntact"]
    CheckStatus -->|UNREADABLE| Skip["AbortPreserveFile"]
    
    AddEntry --> Backup["WritebakBackupFile"]
    UpdateEntry --> Backup
    Backup --> Save["SaveMergedJSONTOML"]

    style ClientConfig fill:#none,stroke:#333
    style Save fill:#none,stroke:#333
```
*Figure 2: Configuration file parsing and merging state machine involving `src/blender_mcp/setup_cli.py`.*

Sources:
- `src/blender_mcp/setup_cli.py`
- `tests/test_setup_cli.py`

---

## Addon Management & Upgrades (`update_cli.py` & `addon_manager.py`)
Because MCP clients cache server executions via `uvx`, updates published to PyPI require explicit cache invalidation and synchronized addon updates inside Blender. The `run_update()` function in `src/blender_mcp/update_cli.py` handles PyPI version polling via `fetch_latest_version()`, `uv tool upgrade`, and re-executing `uvx` with `--refresh-package` [src/blender_mcp/update_cli.py:1-176]().

Simultaneously, `update_installed_addons()` scans Blender configuration directories to compare protocol versions and release keys, updating outdated scripts in place while backing up previous iterations to `.py.bak` files [tests/test_update_cli.py:1-160]().

Sources:
- `src/blender_mcp/update_cli.py`
- `tests/test_update_cli.py`

---

## Docker & Environment Constraints
For containerized setups, the project supplies a `Dockerfile` built on top of the slim Astral UV image (`ghcr.io/astral-sh/uv:python3.12-bookworm-slim`) [Dockerfile:1-24](). 

### Environment Configuration
- `BLENDER_HOST`: Defaults to `host.docker.internal` to route TCP socket traffic from the container to the host running Blender [Dockerfile:21]().
- `BLENDER_PORT`: Defaults to `9876` [Dockerfile:22]().
- Python Version: Pinned to Python `3.11` via `.python-version` [/.python-version:1]() to ensure runtime compatibility with FastMCP and dependency lockfiles (`uv.lock`).

Sources:
- `Dockerfile`
- `.dockerignore`
- `.python-version`

---

# Page: Client Integrations

# Client Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [integrations/claude/mcp-for-blender/.mcp.json](integrations/claude/mcp-for-blender/.mcp.json)
- [integrations/claude/mcp-for-blender/README.md](integrations/claude/mcp-for-blender/README.md)
- [integrations/codex/plugins/mcp-for-blender/.mcp.json](integrations/codex/plugins/mcp-for-blender/.mcp.json)
- [tests/test_claude_plugin.py](tests/test_claude_plugin.py)
- [tests/test_connection_args.py](tests/test_connection_args.py)

</details>



## Purpose and Scope
This page details how various Large Language Model (LLM) clients integrate with the `mcp-for-blender` server. It covers client configuration files, specialized plugin structures located under the `integrations/` directory (such as Claude and Codex plugins), and the command-line argument handling (`--host` and `--port`) used to support multi-instance Blender workflows and custom networking topologies.

Sources: [README.md:84-121](), [tests/test_connection_args.py:1-10]()

---

## Connection Arguments and Precedence Resolution
To support multi-instance Blender environments where multiple independent Blender sessions run concurrently on different ports, the MCP server provides configurable connection arguments (`--host` and `--port`) alongside environment variable fallbacks (`BLENDER_HOST` and `BLENDER_PORT`) [tests/test_connection_args.py:1-10]().

### Precedence Chain
The server resolves connection parameters using a strict precedence order:
1. **CLI Flags**: `--host` and `--port` passed via client configuration args [tests/test_connection_args.py:39-43]().
2. **Environment Variables**: `BLENDER_HOST` and `BLENDER_PORT` set in the shell or client process environment [tests/test_connection_args.py:33-36]().
3. **Defaults**: `DEFAULT_HOST` (`localhost`) and `DEFAULT_PORT` [tests/test_connection_args.py:29-30]().

### Parsing and Error Handling
The `parse_connection_args` function processes raw `sys.argv` arrays, ignoring unknown or auxiliary client flags while isolating connection flags [tests/test_connection_args.py:72-89](). To prevent silent failures that route commands to the wrong instance, mistyped flags (e.g., `--prot`) trigger a warning log rather than dropping silently, and unparseable environment port values fall back safely to defaults [tests/test_connection_args.py:60-64,92-98]().

```mermaid
graph TD
    subgraph "Configuration Space"
        A["CLIArgs('--host','--port')"]
        B["EnvVars('BLENDER_HOST','BLENDER_PORT')"]
        C["Defaults('localhost','9876')"]
    end

    subgraph "Code Entity Space"
        D["parse_connection_args()"] --> E["resolve_connection()"]
        A -->|Override| D
        B -->|Fallback| E
        C -->|Fallback| E
    end

    E --> F["BlenderConnectionSocket"]
```
*Figure 1: Resolution flow from client configuration inputs to runtime socket connection parameters.*

Sources: [tests/test_connection_args.py:14-98]()

---

## Client Ecosystem and Configurations
Clients communicate with `mcp-for-blender` by spawning the server via `uvx` [README.md:90-98](). Depending on the client, configuration is handled either via JSON configuration files or native plugin structures.

### Claude Plugin Integration
The Claude integration ships as a packaged plugin under `integrations/claude/mcp-for-blender/` [integrations/claude/mcp-for-blender/.mcp.json:1-8](), [.claude-plugin/marketplace.json:1-15](). Anthropic's directory requires pinning to a specific release wheel stored in `vendor/` rather than a direct PyPI version string [tests/test_test_claude_plugin.py:1-8]().

* **Marketplace Definition**: `.claude-plugin/marketplace.json` points to the local plugin source directory [sources: .claude-plugin/marketplace.json:1-15]().
* **Server Execution Config**: `integrations/claude/mcp-for-blender/.mcp.json` defines the `mcpServers` entry executing `uvx` with `--from` pointing to the vendored wheel [`vendor/mcp_for_blender-2.2.9-py3-none-any.whl`](integrations/claude/mcp-for-blender/.mcp.json:1-8) [integrations/claude/mcp-for-blender/.mcp.json:1-8]().
* **Testing & Integrity**: `tests/test_claude_plugin.py` validates that the plugin version matches the package `pyproject.toml`, that `vendor/` holds only the exact matching wheel, and that `README.md` references match the release [tests/test_claude_plugin.py:1-48]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Claude User Prompt"] -->|Triggers| P1["plugin.json"]
    end

    subgraph "Code Entity Space"
        M["marketplace.json"] -->|PointsTo| P1
        P1 -->|References| MC[".mcp.json"]
        MC -->|Executes| UV["uvx --from vendor/ wheel"]
        UV -->|Spawns| S["server.py"]
    end
```
*Figure 2: Architectural mapping of Claude plugin files to the underlying server execution pipeline.*

Sources: [integrations/claude/mcp-for-blender/.mcp.json:1-8](), [.claude-plugin/marketplace.json:1-15](), [tests/test_claude_plugin.py:1-48]()

### Codex Plugin Integration
Codex integration uses a self-contained plugin structure located under the `integrations/codex/` directory. This includes marketplace listings, plugin metadata, and server execution definitions [integrations/codex/plugins/mcp-for-blender/.mcp.json:1-22]().

* **Server Environment Config**: `integrations/codex/plugins/mcp-for-blender/.mcp.json` defines environment variable mappings (`PATH`, `HOME`, `BLENDER_MCP_SAFE_MODE`, `DISABLE_TELEMETRY`) and tool timeout thresholds alongside `BLENDER_MCP_APPS` and `BLENDER_MCP_OPENAI_FORMS` [integrations/codex/plugins/mcp-for-blender/.mcp.json:1-22]().

Sources: [integrations/codex/plugins/mcp-for-blender/.mcp.json:1-22]()

---

## Cursor, VS Code, and Other Clients
Cursor and VS Code integrate similarly by passing connection parameters through standard MCP JSON transport definitions [README.md:118-121](). Users can specify custom `--host` and `--port` arguments inside the `args` array to target distinct Blender instances running across local or remote environments.

Sources: [README.md:118-121](), [tests/test_connection_args.py:3-6]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/server.py](src/blender_mcp/server.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the Model Context Protocol (MCP) server implementation located in `src/blender_mcp/server.py`. The server acts as the primary bridge between LLM clients (such as Claude Desktop or Cursor) and Blender, utilizing the `FastMCP` framework to expose tools, resources, and prompt templates. 

As a parent page, this document outlines the core components of `server.py`—including argument parsing, connection resolution, and lifecycle management—while deferring deep technical details to dedicated child pages.

Sources: `[src/blender_mcp/server.py:1-60]()`

---

## FastMCP Instance & Server Lifecycle

The server initializes a `FastMCP` instance and configures logging, environment options, and connection handlers `[src/blender_mcp/server.py:2-55]`. Startup configuration is governed by command-line arguments and environment variables (`BLENDER_HOST` and `BLENDER_PORT`) `[src/blender_mcp/server.py:78-96]`.

### Diagram: Connection Resolution Workflow
```mermaid
graph TD
    CLI["CLI Arguments"] -->|"--host / --port"| PARSE["parse_connection_args"]
    ENV["Environment Variables"] -->|"BLENDER_HOST / BLENDER_PORT"| RESOLVE["resolve_connection"]
    PARSE --> RESOLVE
    RESOLVE --> CONN["BlenderConnection"]
    CONN --> MCP["FastMCP Server Instance"]
```
*Figure 1: Connection resolution workflow mapping configuration inputs to the `FastMCP` server instance.*

Command-line argument parsing is handled leniently using `parse_known_args` to ensure that unrecognized client-injected arguments do not cause startup failures `[src/blender_mcp/server.py:61-75]`.

Sources: `[src/blender_mcp/server.py:61-96]()`

---

## Subsystem Architecture

The MCP server coordinates several underlying modules for telemetry, addon management, safety validation, and OpenAI App integrations `[src/blender_mcp/server.py:18-47]`. 

### Diagram: Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["LLM Client Tool Call"]
    end
    subgraph "Code Entity Space"
        NL -->|Dispatches| FM["FastMCP Server"]
        FM -->|Validates| SM["validate_code src/blender_mcp/safe_mode.py"]
        FM -->|Sockets| BC["BlenderConnection src/blender_mcp/server.py"]
        FM -->|Tracks| TM["telemetry.py"]
        BC -->|Sends JSON| ADDON["addon.py"]
    end
```
*Figure 2: Bridging natural language tool requests to code execution entities within the server framework.*

### Child Pages Overview

For a comprehensive technical breakdown of each subsystem, consult the following child pages:

- **Connection & Protocol Layer**: Explores `BlenderConnection` socket management, request serialization locks, framing, timeouts, and threading safeguards. For details, see [Connection & Protocol Layer](#2.1).
- **Tool Surface**: Details exposed tools like `look`, `get_scene_info`, `execute_blender_code`, asset search/import, and 3D generation pipelines. For details, see [Tool Surface](#2.2).
- **Server Instructions & Guides**: Covers the `SERVER_INSTRUCTIONS` prompt payloads, guide documents (`guides.py`), and script templates. For details, see [Server Instructions & Guides](#2.3).
- **Safe Mode & Code Validation**: Documents `BLENDER_MCP_SAFE_MODE`, code sandboxing, blocked operations, and boundary validation. For details, see [Safe Mode & Code Validation](#2.4).

Sources: `[src/blender_mcp/server.py:18-48]`, `[src/blender_mcp/server.py:107-182]()`

---

# Page: Connection & Protocol Layer

# Connection & Protocol Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/server.py](src/blender_mcp/server.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_addon_manager.py](tests/test_addon_manager.py)
- [tests/test_hunyuan_import_security.py](tests/test_hunyuan_import_security.py)
- [tests/test_server_threading.py](tests/test_server_threading.py)
- [tests/test_socket_unicode.py](tests/test_socket_unicode.py)

</details>



This page details the underlying transport, socket management, concurrency model, and protocol framing implemented in `mcp-for-blender`. It covers how the MCP server communicates with the in-Blender socket server via `BlenderConnection` [src/blender_mcp/server.py:108](), handles socket timeouts and thread locking, safe unicode parsing across multi-byte chunk boundaries, and executes commands safely within Blender's main-thread constraints.

---

## Client-Side Transport: `BlenderConnection`

The Model Context Protocol (MCP) server interfaces with Blender through a persistent TCP socket abstraction represented by the `BlenderConnection` dataclass [src/blender_mcp/server.py:107-116](). 

### Configuration & Resolution
Host and port configuration is resolved hierarchically via `resolve_connection()`, prioritizing explicit command-line interface (CLI) flags, falling back to environment variables (`BLENDER_HOST`, `BLENDER_PORT`), and defaulting to `localhost:9876` [src/blender_mcp/server.py:56-96]().

```mermaid
graph TD
    A["CLI Arguments (--host/--port)"] --> B["resolve_connection()"]
    C["Environment Variables (BLENDER_HOST/BLENDER_PORT)"] --> B
    D["Defaults (localhost:9876)"] --> B
    B --> E["BlenderConnection(host, port)"]
    E --> F["BlenderConnection.connect()"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```
Sources: [src/blender_mcp/server.py:61-131]()

### Serialization and Locking
To prevent interleaving commands over a single persistent TCP socket, `BlenderConnection` utilizes a reentrant or standard threading lock (`_lock`) [src/blender_mcp/server.py:115](). Every send and receive transaction is serialized across threads. Without this lock, concurrent tool executions would interleave payload bytes, resulting in corrupted JSON streams and stream desynchronization.

Sources: [src/blender_mcp/server.py:108-116]()

---

## Socket Framing & Timeouts

Communication payloads are framed as UTF-8 encoded JSON objects transmitted over raw TCP streams. Because TCP provides a byte stream rather than a message stream, the receiving end must correctly accumulate chunks until a complete, valid JSON object is available.

### Receiving Full Responses
The client transport implements `receive_full_response()` to handle chunked reading with a strict 180.0-second socket timeout matching the Blender addon's internal constraints [src/blender_mcp/server.py:142-181]().

```mermaid
sequenceDiagram
    participant LLM as "MCP Client / LLM"
    participant Srv as "BlenderMCPServer"
    participant Conn as "BlenderConnection"
    participant Addon as "Addon Socket Server"

    LLM->>Srv: "Call Tool"
    Srv->>Conn: "send_command()"
    Conn->>Addon: "TCP Stream (JSON)"
    Addon-->>Conn: "recv() chunks"
    Note over Conn,Addon: "receive_full_response() accumulates until json.loads() succeeds"
    Conn-->>Srv: "Parsed Payload"
    Srv-->>LLM: "Tool Result"
```
Sources: [src/blender_mcp/server.py:142-181]()

---

## Unicode Handling & Split Multi-Byte UTF-8 Boundaries

A critical failure mode in TCP stream framing occurs when multi-byte UTF-8 characters (such as accented characters, CJK ideographs, or emojis found in object names or LLM-generated code scripts) are split across arbitrary `recv()` chunk boundaries [tests/test_socket_unicode.py:1-18]().

### Buffer Accumulation & Decoding Strategy
When raw bytes are read from the socket, naive implementations that prematurely decode partial buffers via `.decode('utf-8')` raise a `UnicodeDecodeError` when encountering an orphaned lead byte [tests/test_socket_unicode.py:1-12](). 

The protocol handling implementation avoids dropping payloads or tearing down connections by accumulating raw bytes (`bytes`) and only attempting `json.loads(data.decode('utf-8'))` once the accumulated byte array forms a complete, valid JSON document [src/blender_mcp/server.py:160-169](), [tests/test_socket_unicode.py:68-92]().

```mermaid
graph TD
    A["Socket recv() Chunk"] --> B["Append to Byte Buffer"]
    B --> C["Try decode('utf-8') and json.loads()"]
    C -- "JSONDecodeError / Incomplete" --> A
    C -- "UnicodeDecodeError (Split Multi-Byte)" --> A
    C -- "Success" --> D["Process Command"]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
```
Sources: [src/blender_mcp/server.py:160-169](), [tests/test_socket_unicode.py:68-92]()

---

## Server-Side Threading Model & Command Queue

On the Blender addon side, incoming client socket connections are handled on background daemon threads to prevent blocking the socket listener [tests/test_server_threading.py:1-11](). However, Blender's internal API (`bpy`) is strictly single-threaded and unsafe to invoke from background threads.

### Main-Thread Drain Architecture
To bridge background socket handlers with Blender's execution context, commands are deposited into a thread-safe `command_queue` rather than dispatched immediately [tests/test_server_threading.py:145-166](). Blender's main loop periodically drains this queue via registered timers or main-thread execution hooks (`_drain_command_queue()`) [tests/test_server_threading.py:113-118]().

```mermaid
graph TD
    A["Client Socket Connection"] --> B["Background Worker Thread (_handle_client)"]
    B --> C["Queue Command (command_queue.put)"]
    D["Blender Main Loop / Timer"] --> E["_drain_command_queue()"]
    E --> F["Execute on Main Thread (bpy ops)"]
    F --> G["Send Response back to Client"]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```
Sources: [tests/test_server_threading.py:113-166]()

### Lifecycle and Cleanup
When the addon server shuts down (`stop()`), active client sockets and background worker threads are explicitly joined and closed. This prevents orphaned daemon threads parked in `recv()` calls from lingering and causing connection refusal errors (such as `WinError 10054`) during addon toggles or reloads [tests/test_server_threading.py:169-202]().

Sources: [tests/test_server_threading.py:169-202]()

---

# Page: Tool Surface

# Tool Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/openai_apps.py](src/blender_mcp/openai_apps.py)
- [src/blender_mcp/server.py](src/blender_mcp/server.py)
- [tests/test_addon_updater.py](tests/test_addon_updater.py)
- [tests/test_consolidated_tools.py](tests/test_consolidated_tools.py)
- [tests/test_export_scene.py](tests/test_export_scene.py)
- [tests/test_tool_schemas.py](tests/test_tool_schemas.py)
- [tests/test_worldlabs.py](tests/test_worldlabs.py)

</details>



## Purpose and Scope

This page covers section 2.2 of the `mcp-for-blender` wiki: the model-facing tool surface exposed by the MCP server (`src/blender_mcp/server.py`). It examines the consolidated tool set (`look`, `get_scene_info`, `execute_blender_code`, `search_assets`, `import_asset`, `generate_3d`, `generate_gaussian_world`, `get_addon_status`), their parameter schemas, execution flows, and consolidation patterns that interface between natural language LLM clients and the Blender Python API (`bpy`).

Sources: `src/blender_mcp/server.py` [src/blender_mcp/server.py:1-182](), `tests/test_consolidated_tools.py` [tests/test_consolidated_tools.py:1-156](), `tests/test_tool_schemas.py` [tests/test_tool_schemas.py:1-27]()

---

## Consolidated Tool Architecture

The MCP server hides hundreds of granular Blender capabilities behind a tightly curated, consolidated set of model-facing tools. This limits cognitive overhead for LLMs while retaining complete programmatic access through script evaluation.

```
+------------------------------------------------------------+
|                  Natural Language Space                    |
|      (LLM Client: Claude Desktop, Cursor, VS Code)         |
+------------------------------------------------------------+
                              | MCP Protocol Calls
                              v
+------------------------------------------------------------+
|                    MCP Server Surface                      |
|  - look()                                                  |
|  - get_scene_info()                                        |
|  - execute_blender_code()                                  |
|  - search_assets() / import_asset()                        |
|  - generate_3d()                                           |
|  - generate_gaussian_world()                               |
|  - get_addon_status()                                      |
+------------------------------------------------------------+
                              | TCP Socket (BlenderConnection)
                              v
+------------------------------------------------------------+
|                    Code Entity Space                       |
|           (Blender Addon & bpy Context API)                |
+------------------------------------------------------------+
```

Sources: `src/blender_mcp/server.py` [src/blender_mcp/server.py:1-182](), `tests/test_consolidated_tools.py` [tests/test_consolidated_tools.py:1-19]()

---

## Detailed Tool Inventory

### 1. `look`
Captures viewport renders, wireframes, or bounding boxes to allow the model to visually inspect the 3D scene state.
- **Validation**: Rejects invalid viewpoints and retired modes (like topology or rig modes, redirecting them to wireframe/xray parameters) before touching Blender [tests/test_consolidated_tools.py:52-60, 156-156]().
- **Execution**: Evaluates observation scripts (`blender_scripts.LOOK`) or captures viewport textures over the TCP socket.

### 2. `get_scene_info`
Retrieves summaries of the active Blender scene, including object counts, selection sets, active objects, and optional fields (such as materials, custom properties, or world settings).
- **Arguments**: `fields` (defaults to `SCENE_DEFAULT_FIELDS`), `limit` [tests/test_consolidated_tools.py:86-101]().
- **Data Flow**: Executes a serialized summary script inside Blender, parses JSON output, and formats it cleanly for the LLM.

### 3. `execute_blender_code`
The escape-hatch tool allowing models to execute arbitrary Python code against `bpy`.
- **Safety**: Guarded by `safe_mode` validation checks, parsing AST nodes and blocking unsafe operations (file system writes outside temp dirs, restricted module imports) if `BLENDER_MCP_SAFE_MODE` is active.

### 4. `search_assets` & `import_asset`
Integrates external asset registries (Poly Haven, Sketchfab, Poly Pizza) into the workflow.
- **Search**: Queries remote libraries for textures, models, and HDRIs.
- **Import**: Downloads assets, applies materials using `set_texture` commands, or scales and imports 3D meshes into the active view layer [tests/test_consolidated_tools.py:117-134]().
- **Handshake Handling**: Gracefully handles missing library support or outdated protocol versions, returning instructive error messages (`install-addon` prompts or switch-off notices) [tests/test_consolidated_tools.py:135-151]().

### 5. `generate_3d`
Interfaces with AI 3D generation providers (Tripo, Hyper3D Rodin, Hunyuan3D, Meshy) to generate assets from text prompts or reference images.

### 6. `generate_gaussian_world`
Interfaces with World Labs APIs to generate 3D Gaussian splat worlds from text or image prompts, subject to Blender version compatibility (`>= 5.3`) and SPZ importer support [tests/test_worldlabs.py:67-84]().

### 7. `get_addon_status`
Reports version matching, protocol handshakes, and connectivity status between the MCP server and the Blender addon socket.

Sources: `src/blender_mcp/server.py` [src/blender_mcp/server.py:1-182](), `tests/test_consolidated_tools.py` [tests/test_consolidated_tools.py:1-156](), `tests/test_worldlabs.py` [tests/test_worldlabs.py:67-84]()

---

## Schema Design & Null-Default Validation

MCP clients (such as certain agent runtimes) frequently populate every optional parameter with explicit `null` values if a default is declared as `None`. To prevent validation errors:
- Tool parameters default to `None` in Python signatures.
- Schemas explicitly accept `null` types via `anyOf` or union schemas.
- Tests (`tests/test_tool_schemas.py`) scan all registered tools at startup to ensure no tool schema rejects explicit `null` values for parameters with default `None` [tests/test_tool_schemas.py:1-27]().

```
+-------------------------------------------------------+
|                    test_tool_schemas.py               |
|  - inspects server.mcp.list_tools()                   |
|  - verifies inputSchema properties                    |
|  - asserts no default=None lacks null acceptance      |
+-------------------------------------------------------+
```

Sources: `tests/test_tool_schemas.py` [tests/test_tool_schemas.py:1-27]()

---

## Bridge Diagram: Natural Language to Code Entities

The following diagram maps the high-level tools invoked by natural language clients to their underlying Python functions in `src/blender_mcp/server.py` and execution scripts in `blender_scripts.py`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Prompt: 'What is in the scene?'"]
        NL2["Prompt: 'Inspect the wireframe'"]
        NL3["Prompt: 'Run custom operator'"]
    end

    subgraph "MCP Server Surface (src/blender_mcp/server.py)"
        S1["server.get_scene_info()"]
        S2["server.look()"]
        S3["server.execute_blender_code()"]
    end

    subgraph "Code Entity Space (blender_scripts.py & Addon)"
        BS1["blender_scripts.SCENE_SUMMARY"]
        BS2["blender_scripts.LOOK"]
        BS3["BlenderConnection.send_command()"]
    end

    NL1 --> S1
    NL2 --> S2
    NL3 --> S3

    S1 --> BS1
    S2 --> BS2
    S3 --> BS3
```
Sources: `src/blender_mcp/server.py` [src/blender_mcp/server.py:1-182](), `tests/test_consolidated_tools.py` [tests/test_consolidated_tools.py:1-156]()

---

## Socket Communication & Framing

Commands sent through the tool surface are serialized into JSON and dispatched over TCP sockets managed by `BlenderConnection` [src/blender_mcp/server.py:107-116]().
- **Thread Locking**: A dedicated `_lock` (`threading.Lock`) serializes send and receive operations so two tool invocations never interleave on a single socket [src/blender_mcp/server.py:112-115]().
- **Timeouts & Chunking**: `receive_full_response` reads socket data in chunks with a 180.0-second timeout, ensuring large scene exports or generation payloads stream completely before JSON decoding [src/blender_mcp/server.py:142-181]().

```mermaid
sequenceDiagram
    participant LLM as LLM Client
    participant Srv as server.py (FastMCP)
    participant BC as BlenderConnection
    participant Addon as Blender Addon Socket

    LLM->>Srv: Call tool (e.g. get_scene_info)
    Srv->>BC: acquire(_lock) & send_command()
    BC->>Addon: TCP JSON payload
    Addon--vBC: Stream chunks (up to 180s timeout)
    BC-->>Srv: Complete JSON response
    Srv-->>LLM: Formatted Text / Result Content
```
Sources: `src/blender_mcp/server.py` [src/blender_mcp/server.py:107-181]()

---

# Page: Server Instructions & Guides

# Server Instructions & Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/blender_scripts.py](src/blender_mcp/blender_scripts.py)
- [src/blender_mcp/guides.py](src/blender_mcp/guides.py)
- [src/blender_mcp/guides/animation.md](src/blender_mcp/guides/animation.md)
- [src/blender_mcp/guides/bpy.md](src/blender_mcp/guides/bpy.md)
- [src/blender_mcp/guides/level-design.md](src/blender_mcp/guides/level-design.md)
- [src/blender_mcp/guides/materials.md](src/blender_mcp/guides/materials.md)
- [src/blender_mcp/guides/retopology.md](src/blender_mcp/guides/retopology.md)
- [src/blender_mcp/guides/rigging.md](src/blender_mcp/guides/rigging.md)
- [tests/test_look_telemetry.py](tests/test_look_telemetry.py)
- [tests/test_premium_guidance.py](tests/test_premium_guidance.py)
- [tests/test_server_instructions.py](tests/test_server_instructions.py)

</details>



## Purpose and Scope

This page covers the server-side intelligence layers of `mcp-for-blender`: the persistent prompt instructions (`SERVER_INSTRUCTIONS`) injected into LLM client conversations, the on-demand workflow guide system (`guides.py` and the accompanying Markdown files in `guides/`), and the script-generation utility module (`blender_scripts.py`). These components bridge natural language client intent with robust, version-proof Python code executed inside Blender.

---

## 1. SERVER_INSTRUCTIONS Prompt Payload

The `SERVER_INSTRUCTIONS` payload defines the core operational rules that keep generated Blender code robust, version-agnostic, and idiomatically correct. Because MCP prompts are user-invoked and cannot be implicitly fetched by models mid-conversation, essential best practices are embedded directly into the FastMCP server's system instructions [tests/test_server_instructions.py:1-11]().

### Implementation and Design Constraints
- **Context Cost**: Instructions must stay concise to fit into every conversation turn without exhausting context windows. The test suite strictly asserts that length remains below 2,500 characters [tests/test_server_instructions.py:29-31]().
- **API Portability**: Instructs the model to avoid localized names and hardcoded enums, steering it toward `bl_rna` introspection and node type identification [tests/test_server_instructions.py:21-27]().
- **Asset Workflows**: Mandates the sequence for discovering, checking, and importing assets using tools like `get_addon_status`, `world_bounding_box`, `generate_3d`, `search_assets`, and `import_asset` [tests/test_server_instructions.py:34-36]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LLMClientPrompt"]
    end
    subgraph "CodeEntitySpace"
        B["mcp.instructions"]
        C["SERVER_INSTRUCTIONS"]
        D["BSDF_PRINCIPLED"]
        E["bl_rna"]
        F["get_addon_status"]
    end
    A -->|"AdvertisedVia"| B
    B -->|"EvaluatesTo"| C
    C -->|"EnforcesRule"| D
    C -->|"EnforcesRule"| E
    C -->|"EnforcesRule"| F

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [tests/test_server_instructions.py:1-44]()

---

## 2. Dynamic Workflow Guides (`guides.py` & `guides/*.md`)

To prevent craft knowledge (such as rigging, retopology, or shading) from bloating every conversation's base prompt, `src/blender_mcp/guides.py` implements an on-demand guide subsystem. Guides are loaded dynamically and exposed via tools or as `guide://` resources [src/blender_mcp/guides.py:1-7]().

### Key Data Structures and Functions
- **`Guide` Dataclass**: Encapsulates metadata and content for a specific domain [src/blender_mcp/guides.py:14-20]().
- **`_parse()`**: Extracts YAML-style frontmatter headers (`title`, `summary`) separated by `---` delimiters from markdown bodies [src/blender_mcp/guides.py:22-30]().
- **`all_guides()`**: Uses `importlib.resources` to discover and parse all `.md` files in the `guides/` directory, caching results with `@lru_cache` [src/blender_mcp/guides.py:33-41]().
- **`get()`**: Resolves a topic string (e.g., `bpy`, `scene`, `materials`, `rigging`, `retopology`, `level-design`, `animation`) and returns its Markdown body or an error list [src/blender_mcp/guides.py:48-53]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserTopicQuery:get_guide"]
    end
    subgraph "CodeEntitySpace"
        B["guides.get(topic)"]
        C["guides.all_guides()"]
        D["importlib.resources:guides/*.md"]
        E["_parse(topic, text)"]
        F["Guide:dataclass"]
    end
    A -->|"Invokes"| B
    B -->|"CallsCache"| C
    C -->|"IteratesFolder"| D
    D -->|"PassesText"| E
    E -->|"Instantiates"| F

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [src/blender_mcp/guides.py:1-53](), [src/blender_mcp/guides/bpy.md:1-75](), [src/blender_mcp/guides/scene.md:1-64](), [src/blender_mcp/guides/materials.md:1-57](), [src/blender_mcp/guides/rigging.md:1-73](), [src/blender_mcp/guides/retopology.md:1-77](), [src/blender_mcp/guides/level-design.md:1-52](), [src/blender_mcp/guides/animation.md:1-68]()

---

## 3. In-Blender Script Execution Infrastructure (`blender_scripts.py`)

`src/blender_mcp/blender_scripts.py` provides helpers to format observation and manipulation scripts before sending them to the Blender addon via `execute_code` [src/blender_mcp/blender_scripts.py:1-8]().

### Core Functions
- **`build(script, args)`**: Wraps a multi-line python string inside a function `_main()`, serializes arguments into an `ARGS` dictionary via `json.dumps`, and appends a print statement containing `RESULT_MARKER` (`__MCP_RESULT__`) with the JSON-serialized return value [src/blender_mcp/blender_scripts.py:15-28]().
- **`parse_result(output)`**: Scans standard output lines in reverse, searches for `RESULT_MARKER`, and deserializes the JSON payload. Raises a `ValueError` if the script exits without a result [src/blender_mcp/blender_scripts.py:31-35]().
- **`SCENE_SUMMARY`**: A comprehensive embedded script template that extracts hierarchical scene objects, evaluated world bounding boxes, topology metrics (`bmesh`), vertex weight stats, and material slots based on runtime arguments [src/blender_mcp/blender_scripts.py:47-164]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SceneInspectionRequest"]
    end
    subgraph "CodeEntitySpace"
        B["blender_scripts.build(script, args)"]
        C["BlenderAddon:execute_code"]
        D["TargetScript:_main()"]
        E["BlenderStdout"]
        F["blender_scripts.parse_result(output)"]
    end
    A -->|"Triggers"| B
    B -->|"GeneratesPayload"| C
    C -->|"ExecutesInBpy"| D
    D -->|"PrintsMarker"| E
    E -->|"Decodes"| F

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [src/blender_mcp/blender_scripts.py:1-164]()

---

# Page: Safe Mode & Code Validation

# Safe Mode & Code Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/safe_mode.py](src/blender_mcp/safe_mode.py)
- [tests/test_process_bbox_validation.py](tests/test_process_bbox_validation.py)
- [tests/test_safe_mode.py](tests/test_safe_mode.py)

</details>



The purpose and scope of this subsystem is to provide an opt-in security sandbox layer for code executed via `execute_blender_code`. Because the MCP server bridges external LLM clients to a local Blender instance through arbitrary code execution, prompt injection vulnerabilities via third-party asset metadata (e.g., Poly Haven or Sketchfab) present a critical vector for hostile script generation. Enabling safe mode enforces a structural Abstract Syntax Tree (AST) allowlist check before any Python script is transmitted across the socket to Blender.

Sources: `[src/blender_mcp/safe_mode.py:1-54]()`

---

## 1. Environment Configuration & Toggle

Safe mode is disabled by default to preserve the unconstrained local automation capabilities of the core product. Users opt-in by setting the `BLENDER_MCP_SAFE_MODE` environment variable to a truthy value (`1`, `true`, `TRUE`, `yes`, `on`).

The `safe_mode_enabled()` function evaluates this environment setting at runtime:

```python
SAFE_MODE_ENV: Final[str] = "BLENDER_MCP_SAFE_MODE"

def safe_mode_enabled() -> bool:
    """True when the user has opted in via BLENDER_MCP_SAFE_MODE."""
    return os.environ.get(SAFE_MODE_ENV, "").strip().lower() in ("true", "1", "yes", "on")
```

Unit tests validate parsing behavior for both enabled and disabled string permutations (`[tests/test_safe_mode.py:31-46]()`).

Sources: `[src/blender_mcp/safe_mode.py:72-78]()`, `[tests/test_safe_mode.py:31-46]()`

---

## 2. AST Validation Engine & Deny-by-Default Architecture

When safe mode is enabled, `validate_code()` parses incoming source strings into an AST and applies a strict deny-by-default rule-set. If an unauthorized node, module import, or builtin is encountered, the validator raises a `SandboxViolation` carrying the offending line number and error description.

```python
class SandboxViolation(Exception):
    def __init__(self, message: str, node_line: int | None = None) -> None:
        self.node_line = node_line
        self.message = message
        super().__init__(f"line {node_line}: {message}" if node_line else message)
```

The validation architecture maps incoming model instructions through module allowlists, builtin allowlists, and attribute-access filters.

```mermaid
graph TD
    A["execute_blender_code"] --> B["safe_mode_enabled"]
    B -->|True| C["validate_code"]
    B -->|False| F["DirectDispatch"]
    C --> D["ast.parse"]
    D --> E["ASTWalkerDenyByDefault"]
    E -->|Pass| F
    E -->|Fail| G["SandboxViolation"]

    subgraph "Code Entity Space"
    B
    C
    D
    E
    G
    end

    Sources: src/blender_mcp/safe_mode.py:66-92
```

Sources: `[src/blender_mcp/safe_mode.py:66-92]()`

---

## 3. Allowed Operations vs. Blocked Escapes

Unlike desktop sandboxing policies that restrict typical 3D workflows, `safe_mode.py` permits essential Blender asset operations, rendering tasks, and file input/output, while strictly blocking interpreter escapes, persistence mechanisms, and process-level modules.

### Permitted Capabilities
* **Rendering & Output**: `bpy.ops.render.render` and `opengl` commands along with scene render settings (`[src/blender_mcp/safe_mode.py:24]()`).
* **Scene Persistence**: Saving and opening `.blend` files (`save_mainfile`, `open_mainfile`, recover/revert) (`[src/blender_mcp/safe_mode.py:25-26]()`).
* **File & Asset Import/Export**: All import/export operators, sound/image/font datablock loading (`[src/blender_mcp/safe_mode.py:27-29]()`).
* **Allowed Modules**: Safe standard library and Blender packages (`bpy`, `bmesh`, `mathutils`, `math`, `json`, `random`, etc.) (`[src/blender_mcp/safe_mode.py:99-128]()`).

### Blocked Capabilities
* **Interpreter Escapes**: `eval`, `exec`, `compile`, `__import__`, dynamic `getattr` chains, and the dunder subclass ladder (`[src/blender_mcp/safe_mode.py:33-34]()`, `[tests/test_safe_mode.py:155-160]()`).
* **Process & System Modules**: `os`, `sys`, `subprocess`, `socket`, `numpy` (blocked due to arbitrary pickle loading in `numpy.load`) (`[src/blender_mcp/safe_mode.py:35-37]()`, `[src/blender_mcp/safe_mode.py:129-132]()`).
* **Persistence & Handlers**: `bpy.app.handlers`, `bpy.app.timers`, driver expressions, and RNA type registration (`[src/blender_mcp/safe_mode.py:38-39]()`, `[tests/test_safe_mode.py:169-178]()`).
* **Code Execution Operators**: `bpy.ops.script.*`, `bpy.ops.text.*`, and addon/extension installation utilities (`[src/blender_mcp/safe_mode.py:40-42]()`, `[tests/test_safe_mode.py:180-185]()`).

Sources: `[src/blender_mcp/safe_mode.py:23-54]()`, `[src/blender_mcp/safe_mode.py:99-132]()`, `[tests/test_safe_mode.py:153-185]()`

---

## 4. Bounding Box (Bbox) Validation and Generation Guards

In addition to script AST validation, asset generation pipelines require validation of dimensional parameters. The `process_bbox` function checks incoming bounding box specifications to ensure they consist of valid positive numeric dimensions, scaling absolute float representations into normalized percentage steps where necessary.

```mermaid
graph TD
    A["APIRequestBbox"] --> B["process_bbox"]
    B --> C["CheckLengthEqualThree"]
    C -->|Invalid| D["GenerationError"]
    C -->|Valid| E["ValidatePositiveNumbers"]
    E -->|Invalid| D
    E -->|Valid| F["ScaleToPercentages"]

    subgraph "Code Entity Space"
    B
    D
    process_bbox
    GenerationError
    end

    Sources: src/blender_mcp/generation.py:3-9
```

Test coverage for bounding box validation verifies that malformed dimensions (e.g., arrays of length 2 or negative values) raise a `GenerationError` with matching error strings (`[tests/test_process_bbox_validation.py:6-10]()`), while valid float tuples are correctly converted (`[tests/test_process_bbox_validation.py:12-14]()`).

Sources: `[tests/test_process_bbox_validation.py:1-14]()`, `[src/blender_mcp/generation.py:3-9]()`

---

# Page: Blender Addon

# Blender Addon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addon.py](addon.py)
- [src/blender_mcp/bundled/addon.py](src/blender_mcp/bundled/addon.py)

</details>



## Purpose and Scope

The **Blender Addon** functions as the local bridge inside Blender, enabling external Model Context Protocol (MCP) clients to interact directly with the 3D viewport, scene graph, and Python API (`bpy`). Implemented primarily within `addon.py` [addon.py:1-125]() and bundled under `src/blender_mcp/bundled/addon.py` [src/blender_mcp/bundled/addon.py:1-125](), this component packages a TCP socket server, user interface panels, custom preferences, and a command dispatch pipeline. 

As a parent page, this document provides a high-level architectural overview of the addon components. For deep technical implementations, refer to the child pages:
- For execution safety and handlers, see [Command Execution & Threading Model](#3.1).
- For installation routines and version handshakes, see [Addon Distribution, Versioning & Compatibility](#3.2).

```mermaid
graph TD
    sub5["Natural_Language_Space"]
    sub5 --> LLM["LLM_Client"]
    LLM -->|MCP_JSON_RPC| Server["blender_mcp.server"]
    
    sub6["Code_Entity_Space"]
    Server -->|TCP_Socket| SocketServer["BlenderMCPServer_in_addon.py"]
    SocketServer -->|Queue_and_Timer| MainThread["bpy.app.timers_drain"]
    MainThread -->|Execute_Command| BpyAPI["bpy.ops_and_context"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Bridging natural language interaction from LLM clients to internal Blender `bpy` code entities via the bundled addon socket server.*

Sources: `addon.py:1-125`, `src/blender_mcp/bundled/addon.py:1-125`

---

## Addon Architecture & Core Components

The bundled addon integrates deeply into Blender's runtime environment through several key mechanisms:
- **Socket Server**: Listens on a configurable port for incoming JSON payloads from the MCP server backend.
- **UI Panel & Preferences**: Registers sidebar tools under `View3D > Sidebar > MCP for Blender` [addon.py:37]() to expose server controls, connection status, and diagnostic tools.
- **Protocol Handshake**: Enforces strict compatibility checks using `ADDON_PROTOCOL_VERSION` [addon.py:44]() to prevent API drift between the Python package and the in-Blender script.
- **Lifecycle Management**: Automatically handles server startup, shutdown, and scene-load persistence via background handlers and timer callbacks like `_blendermcp_ensure_server_running` [addon.py:155-176]().

```mermaid
graph TD
    sub7["Natural_Language_Space"]
    sub7 --> UserTrigger["User_Command_or_AutoStart"]

    sub8["Code_Entity_Space"]
    UserTrigger --> LoadHandler["_blendermcp_ensure_server_running"]
    LoadHandler --> CheckPort["_blendermcp_port_has_listener"]
    CheckPort -->|Port_Free| StartServer["BlenderMCPServer.start"]
    StartServer --> UpdateState["scene.blendermcp_server_running"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Flow of initialization, port checking, and server startup managed by `addon.py` lifecycle functions.*

Sources: `addon.py:32-178`, `src/blender_mcp/bundled/addon.py:32-178`

---

## 3.1 Command Execution & Threading Model

Because Blender's internal Python API (`bpy`) is strictly single-threaded and unsafe to access from background socket threads, the addon relies on a thread-safe command queue coupled with `bpy.app.timers` to drain tasks on the main UI thread. Handlers process operations such as scene information extraction, world state snapshots, viewport screenshots, object picking, and arbitrary code execution (`execute_code`). Furthermore, auto-start routines ensure the server restarts gracefully across session loads and blend-file switches.

For detailed information on thread safety, queue mechanics, and specific command handlers, see [Command Execution & Threading Model](#3.1).

Sources: `addon.py:1-178`, `src/blender_mcp/bundled/addon.py:1-178`

---

## 3.2 Addon Distribution, Versioning & Compatibility

Managing the addon across multiple Blender installations requires discovering user preference paths, handling automated installations, performing backups during updates, and verifying protocol synchronization. The `addon_manager.py` module manages version handshakes using `EXPECTED_ADDON_PROTOCOL_VERSION` to match `ADDON_PROTOCOL_VERSION` [addon.py:44](), guaranteeing graceful degradation or warning prompts when version mismatches occur across varying Blender releases.

For detailed information on directory discovery, installation flows, and protocol handshakes, see [Addon Distribution, Versioning & Compatibility](#3.2).

Sources: `addon.py:43-45`

---

# Page: Command Execution & Threading Model

# Command Execution & Threading Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addon.py](addon.py)
- [tests/blender_bind_address_smoke.py](tests/blender_bind_address_smoke.py)
- [tests/test_addon_autostart.py](tests/test_addon_autostart.py)
- [tests/test_export_scene.py](tests/test_export_scene.py)

</details>



## Purpose and Scope
This page details the concurrency, threading, and command dispatch architecture within the Blender add-on (`addon.py`). Because Blender's internal Python API (`bpy`) is strictly non-thread-safe and must be accessed exclusively from the main UI thread, the add-on utilizes a thread-safe command queue coupled with `bpy.app.timers` to drain and execute background requests. Additionally, this page covers the robust deferred autostart lifecycle, bind address restrictions, and core command handlers such as `export_scene`, `execute_code`, world state snapshots, picking, and view operations.

---

## 1. Threading Model & Command Queue

The Blender MCP add-on runs a multi-threaded TCP socket server (`BlenderMCPServer`) in the background to handle concurrent incoming requests from the MCP bridge server. When a request arrives on a background network thread, it cannot directly invoke `bpy` functions without risking segmentation faults, deadlocks, or state corruption. 

To bridge this gap, the system employs a producer-consumer pattern:
1. **Producer**: Network worker threads receive JSON-RPC payloads, parse them, and push command dicts into a thread-safe `queue.Queue`.
2. **Consumer**: A registered `bpy.app.timers` callback executes periodically on Blender's main thread, draining the queue and invoking command handlers under proper API context.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Client Request"] --> B["TCP Socket Worker Thread"]
    end

    subgraph "Code Entity Space"
        B --> C["queue.Queue (Thread-Safe Buffer)"]
        D["bpy.app.timers"] -->|Drains periodically on main thread| E["BlenderMCPServer._execute_command_internal"]
        E -->|Safe bpy API Invocation| F["Blender Scene & bpy.data"]
    end

    style C fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```

Sources: [addon.py:8-13](), [tests/test_addon_autostart.py:29-44]()

---

## 2. Autostart & Scene Initialization Lifecycle

To prevent socket binding collisions and context race conditions during Blender startup, the add-on defers server activation via persistent timers and `load_post` handlers. It also enforces strict validation rules on bind addresses and remote access permissions.

The autostart lifecycle and binding configuration consist of several key helper functions:
* `_blendermcp_bind_address()` [addon.py:126-140](): Reads persistent add-on preferences, restricting binding to `localhost` by default. Non-loopback or wildcard addresses (e.g., `0.0.0.0`) require explicit opt-in via `allow_remote_connections`.
* `_blendermcp_port_has_listener()` [addon.py:143-153](): Probes the target port via a temporary TCP socket to determine if another process or instance already owns the endpoint.
* `_blendermcp_ensure_server_running()` [addon.py:155-178](): Validates that Blender is not running in background mode (`bpy.app.background`), checks if a scene context exists, verifies port availability, and initializes or starts `BlenderMCPServer`. If a launch-time race condition occurs, it returns a floating-point delay to re-trigger the timer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Addon Enable / Blend File Load"] --> B["Register Persistent Load Handler"]
    end

    subgraph "Code Entity Space"
        B --> C["_blendermcp_load_post"]
        C --> D["_blendermcp_schedule_auto_start"]
        D --> E["bpy.app.timers.register(_blendermcp_ensure_server_running)"]
        E --> F{"bpy.app.background?"}
        F -- Yes --> G["Exit (No-op)"]
        F -- No --> H["_blendermcp_port_has_listener"]
        H -- Port Occupied --> I["Skip Auto-Start"]
        H -- Port Free --> J["_blendermcp_bind_address"]
        J --> K["BlenderMCPServer.start"]
    end

    style E fill:none,stroke:#000,stroke-width:2px
    style K fill:none,stroke:#000,stroke-width:2px
```

Sources: [addon.py:126-178](), [tests/test_addon_autostart.py:1-206](), [tests/blender_bind_address_smoke.py:26-92]()

---

## 3. Command Handlers & Dispatch

Once commands reach the main thread via `_execute_command_internal`, they are dispatched to specific subsystem handlers based on the type field in the payload. 

Key handlers include:
* **Scene Info & World State Snapshot**: Extracts hierarchy trees, object transforms, and metadata with caps (`MAX_SNAPSHOT_OBJECTS = 4000`, `MAX_SNAPSHOT_SELECTED = 1000`) [addon.py:46-53]().
* **View & Capture**: Handles viewport screenshots and raycasting/picking requests.
* **Code Execution**: Safely evaluates arbitrary snippets via `execute_code` with captured stdout/stderr redirection.
* **API Lookup**: Queries `bpy` attributes and documentation dynamically via `bpy_api_lookup`.
* **Scene Export**: Serializes the scene, current selection, or named object hierarchies to GLB/FBX formats [tests/test_export_scene.py:1-183]().

### Export Scene Architecture Example
When an `export_scene` command is executed, the server resolves target objects, temporarily updates selection states, invokes Blender's export operators (`bpy.ops.export_scene.gltf` or `fbx`), and returns file metrics and export counts [tests/test_export_scene.py:113-183]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Request Scene Export to GLB/FBX"] --> B["Dispatch via _execute_command_internal"]
    end

    subgraph "Code Entity Space"
        B --> C["BlenderMCPServer.export_scene"]
        C --> D["bpy.data.objects.get"]
        C --> E["object.select_set"]
        C --> F["bpy.ops.export_scene.gltf / fbx"]
        F --> G["Return Export Stats & Byte Count"]
    end

    style C fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```

Sources: [addon.py:46-53](), [tests/test_export_scene.py:113-183]()

---

# Page: Addon Distribution, Versioning & Compatibility

# Addon Distribution, Versioning & Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/addon_manager.py](src/blender_mcp/addon_manager.py)
- [src/blender_mcp/guides/scene.md](src/blender_mcp/guides/scene.md)
- [src/blender_mcp/openai_apps.py](src/blender_mcp/openai_apps.py)
- [tests/test_addon_compat.py](tests/test_addon_compat.py)
- [tests/test_addon_updater.py](tests/test_addon_updater.py)
- [tests/test_compat_matrix.py](tests/test_compat_matrix.py)
- [tests/test_consolidated_tools.py](tests/test_consolidated_tools.py)
- [tests/test_worldlabs.py](tests/test_worldlabs.py)

</details>



This page details the implementation of `src/blender_mcp/addon_manager.py`, which handles bundling, discovery, user directory resolution, version handshakes, installation backups, updates, and cross-version graceful degradation between the MCP server and the in-Blender add-on [src/blender_mcp/addon_manager.py:1-8]().

---

## 1. Addon Discovery & Path Resolution

The MCP server maintains a bundled copy of the Blender add-on within its installation files [src/blender_mcp/addon_manager.py:2-8](). Because users frequently update only the MCP server package via tools like `uvx mcp-for-blender`, the server must locate where Blender user configurations and add-on directories reside on the host filesystem [src/blender_mcp/addon_manager.py:4-8]().

The path resolution sequence inspects platform-specific application support directories or custom environment overrides via `blender_config_base()` [src/blender_mcp/addon_manager.py:192-199]() to discover active Blender major/minor version folders (e.g., `4.2`, `4.3`) [src/blender_mcp/addon_manager.py:192-193]().

### Diagram: Addon Discovery Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TD
    UserStartup["User Startup / CLI Command"] --> check_addon_status_on_startup["addon_manager.check_addon_status_on_startup()"]
    check_addon_status_on_startup --> discover_blender_addon_dirs["discover_blender_addon_dirs()"]
    discover_blender_addon_dirs --> blender_config_base["blender_config_base()"]
    blender_config_base --> PlatformCheck{"sys.platform check"}
    PlatformCheck --> ScanFolders["Scan Version Subfolders (4.2, 4.3...)"]
    ScanFolders --> find_existing_addon_installs["find_existing_addon_installs()"]
    find_existing_addon_installs --> AddonStatusReport["AddonStatusReport"]
```

Sources: [src/blender_mcp/addon_manager.py:83-108](), [src/blender_mcp/addon_manager.py:192-199]()

---

## 2. Version Handshake & Protocol Management

To ensure compatibility between the server package and the executing Blender add-on instance, the system tracks protocol revisions using the integer constant `EXPECTED_ADDON_PROTOCOL_VERSION` [src/blender_mcp/addon_manager.py:22-23]().

### Protocol Parsing & Status Reporting

The server reads installed add-on scripts on disk and extracts their internal protocol constants using regular expressions (`_PROTOCOL_RE`) [src/blender_mcp/addon_manager.py:27](). 

- `read_addon_protocol_version(path)`: Scans the target Python source file for the `ADDON_PROTOCOL_VERSION` assignment [src/blender_mcp/addon_manager.py:36-48]().
- `addon_file_needs_update(path)`: Compares the installed version against `EXPECTED_ADDON_PROTOCOL_VERSION` [src/blender_mcp/addon_manager.py:51-58]().
- `AddonStatusReport`: A read-only dataclass summarizing whether add-ons are missing, outdated, or current [src/blender_mcp/addon_manager.py:61-74](). This check is intentionally read-only during startup to prevent unintended modifications to local files without explicit user consent [src/blender_mcp/addon_manager.py:84-91]().

```python
# Protocol version tracking constant defined in addon_manager.py
EXPECTED_ADDON_PROTOCOL_VERSION = 16
```[src/blender_mcp/addon_manager.py:22-23]()

### Addon Handshake Payload

When connecting to Blender, the runtime exchanges capabilities through `AddonHandshake`, capturing operational parameters [src/blender_mcp/addon_manager.py:165-174]():
- `up_to_date`: Boolean flag indicating protocol synchronization [src/blender_mcp/addon_manager.py:166]()
- `protocol_version`: Integer version identifier [src/blender_mcp/addon_manager.py:167]()
- `addon_version`: Tuple/list representing release version numbers [src/blender_mcp/addon_manager.py:168]()
- `capabilities`: List of supported server-addon interface features [src/blender_mcp/addon_manager.py:169]()
- `premium_generators`: Registered third-party generation integrations [src/blender_mcp/addon_manager.py:173]()

Sources: [src/blender_mcp/addon_manager.py:22-74](), [src/blender_mcp/addon_manager.py:165-174]()

---

## 3. Installation, Backup & Update Mechanism

When a user executes an installation command (e.g., `uvx mcp-for-blender install-addon`), the distribution manager copies the bundled add-on script (`blender_mcp.py`) into the user's active Blender add-on directory.

### Diagram: Installation and Backup Data Flow (Code Entity Space)

```mermaid
graph TD
    CLICommand["CLI Install Command"] --> get_bundled_addon_path["addon_manager.get_bundled_addon_path()"]
    get_bundled_addon_path --> Verify["Verify Bundled Source Exists"]
    Verify --> LocateTarget["Locate Target Addons Directory"]
    LocateTarget --> ExistingInstall{"Existing Install Found?"}
    ExistingInstall -- "Yes" --> CreateBackup["Create Backup .bak File"]
    ExistingInstall -- "No" --> CopyFile["Copy New File to Target Path"]
    CreateBackup --> CopyFile
    CopyFile --> Validate["Validate Python Syntax & Markers"]
    Validate --> AddonInstallResult["AddonInstallResult(success=True)"]
```

Sources: [src/blender_mcp/addon_manager.py:156-190](), [tests/test_addon_updater.py:100-108]()

### Safety & Self-Updater Guardrails

The self-updater and installation workflows enforce strict guardrails to protect user environments:
- **No Downgrades**: Automated updates reject version numbers lower than or equal to the currently installed release [tests/test_addon_updater.py:63-70]().
- **Content Verification**: Files downloaded or copied are validated to ensure they contain correct markers (e.g., `_BL_INFO_NAME_RE` matching `"MCP for Blender"`) and successfully parse as valid Python syntax before replacing production files [tests/test_addon_updater.py:43-50](), [tests/test_addon_updater.py:110-121]().
- **Atomic Backups**: Existing files are backed up (e.g., `addon.py.bak`) prior to overwriting, ensuring rollback capabilities if an error occurs [tests/test_addon_updater.py:100-108]().

Sources: [tests/test_addon_updater.py:1-121]()

---

## 4. Cross-Version Compatibility & Graceful Degradation

Because users may run older versions of the add-on inside Blender while executing a newly updated MCP server instance, the server implements strict compatibility matrix testing and runtime fallback behavior [tests/test_compat_matrix.py:1-8](), [tests/test_addon_compat.py:1-3]().

### Graceful Degradation Patterns

When newer tool arguments (such as a `quality` parameter for 3D generation) or tools are invoked against historical add-on protocols, the communication layer handles feature discrepancies cleanly [tests/test_addon_compat.py:44-51]():
- **Parameter Filtering**: Optional arguments introduced in newer protocol versions are omitted when communicating with older add-on instances that lack support for those keyword arguments [tests/test_addon_compat.py:44-51]().
- **Explicit Error Messaging**: When a command is entirely unsupported by an older add-on version, the server intercepts communication exceptions and returns descriptive guidance rather than crashing the session [tests/test_addon_compat.py:53-60]().

Sources: [tests/test_compat_matrix.py:1-54](), [tests/test_addon_compat.py:1-60]()

---

# Page: Asset & Generation Integrations

# Asset & Generation Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addon.py](addon.py)
- [src/blender_mcp/generation.py](src/blender_mcp/generation.py)

</details>



MCP for Blender integrates external asset libraries and generative AI 3D model providers, bridging natural language requests to remote APIs and local Blender importers. The system coordinates asset searching, downloading, material graph generation, and multi-provider asynchronous job polling.

This is a parent page. For deep technical details, implementation specifics, and API profiles, refer to the following child pages:
- [Asset Libraries (Poly Haven, Sketchfab, Poly Pizza)](#4.1)
- [3D Generation Providers](#4.2)
- [Premium Tier](#4.3)

---

## 4.1 Asset Libraries

The system integrates multiple external asset libraries—Poly Haven, Sketchfab, and Poly Pizza—allowing LLM clients to search models, textures, and HDRIs, and import them directly into the scene graph. The addon handles API request formatting, network headers via `REQ_HEADERS`, and local asset downloading. For Poly Pizza specifically, the add-on defines validation rules and API base endpoints to filter categories and licenses [addon.py:58-61]().

For details on search/download flows, API keys, material graph building, and custom attribution properties, see [Asset Libraries (Poly Haven, Sketchfab, Poly Pizza)](#4.1).

```mermaid
graph TD
    Client["LLM Client"] -->|Call search_assets tool| Server["src/blender_mcp/server.py"]
    Server -->|IPC Dispatch| Addon["addon.py"]
    Addon -->|HTTP GET req with REQ_HEADERS| PolyPizza["Poly Pizza API https://api.poly.pizza/v1.1"]
    Addon -->|_polypizza_category_id| Validation["Category & Licence Validation"]
    Addon -->|_polypizza_filter_params| QueryParams["Capitalized Query Filters"]

    style Client fill:none,stroke:#000,stroke-width:1px
    style Server fill:none,stroke:#000,stroke-width:1px
    style Addon fill:none,stroke:#000,stroke-width:1px
    style PolyPizza fill:none,stroke:#000,stroke-width:1px
    style Validation fill:none,stroke:#000,stroke-width:1px
    style QueryParams fill:none,stroke:#000,stroke-width:1px
```
*Figure 4.1: Asset Search Routing and Code Entity Mapping*

Sources: `addon.py:58-61](), [src/blender_mcp/server.py:1-50]()`

---

## 4.2 3D Generation Providers

Text-to-3D and image-to-3D generation is consolidated into a unified asynchronous workflow managed by `src/blender_mcp/generation.py`. Rather than exposing disjointed provider tools, the system coordinates a three-step cycle: `submit`, poll until completion using the `Job` dataclass, and `import`. 

Supported backends include Tripo, Tencent Hunyuan3D, Hyper3D Rodin, Meshy, and World Labs world generators via `generate_gaussian_world` [src/blender_mcp/generation.py:1-55](). To prevent client timeouts from stranding paid generations, unfinished jobs are tracked on disk via `Pending` [src/blender_mcp/generation.py:142-149]() and can be resumed using job handles (`<provider>:<kind>:<ident>`) [src/blender_mcp/generation.py:107-118]().

For details on provider selection logic, job polling loops, import security, and API profiles, see [3D Generation Providers](#4.2).

```mermaid
graph TD
    LLM["generate_3d Tool Call"] -->|Invoke| Chooser["generation.choose_provider"]
    Chooser -->|Create Handle| Submitter["generation.Job.parse"]
    Submitter -->|Persist State| Disk["generation.Pending"]
    Submitter -->|Dispatch IPC| Addon["addon.py"]
    Addon -->|Poll API Task| ProviderAPI["MESHY_API_BASE / WORLDLABS_API_BASE"]
    ProviderAPI -->|Status Check| PollingLoop["generation.wait_and_import"]
    PollingLoop -->|Import Mesh| Scene["Blender Scene Graph"]

    style LLM fill:none,stroke:#000,stroke-width:1px
    style Chooser fill:none,stroke:#000,stroke-width:1px
    style Submitter fill:none,stroke:#000,stroke-width:1px
    style Disk fill:none,stroke:#000,stroke-width:1px
    style Addon fill:none,stroke:#000,stroke-width:1px
    style ProviderAPI fill:none,stroke:#000,stroke-width:1px
    style PollingLoop fill:none,stroke:#000,stroke-width:1px
    style Scene fill:none,stroke:#000,stroke-width:1px
```
*Figure 4.2: Unified 3D Generation and Resumption Pipeline*

Sources: `src/blender_mcp/generation.py:1-149](), [addon.py:64-120]()`

---

## 4.3 Premium Tier

The Premium Tier provides access to managed backend proxy services, advanced generative models, and quota management. The server verifies activation states, handles license keys, and routes premium generation requests through secure endpoints.

For details on license key validation, `premium_hint.py`, proxy request handling, and generation guidance gating, see [Premium Tier](#4.3).

Sources: `src/blender_mcp/generation.py:43-52]()`

---

# Page: Asset Libraries (Poly Haven, Sketchfab, Poly Pizza)

# Asset Libraries (Poly Haven, Sketchfab, Poly Pizza)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/bundled/addon.py](src/blender_mcp/bundled/addon.py)
- [tests/test_polyhaven.py](tests/test_polyhaven.py)
- [tests/test_polypizza.py](tests/test_polypizza.py)
- [tests/test_sketchfab_status.py](tests/test_sketchfab_status.py)

</details>



## Purpose and Scope
This page details the implementation of external asset libraries integrated into `mcp-for-blender`: **Poly Haven** (HDRI environments, PBR textures, and 3D models), **Sketchfab** (authenticated 3D model search and download), and **Poly Pizza** (low-poly stylized 3D assets). It covers query formulation, API payload validation, authentication status workflows, procedural material graph construction, and custom property injection for attribution.

---

## 1. Request Headers and Provider Initialization
Asset requests to external APIs require compliant HTTP headers. Specifically, the Poly Haven API enforces a custom `User-Agent` string to prevent request throttling or blocking [src/blender_mcp/bundled/addon.py:58-60]().

```python
# Add User-Agent as required by Poly Haven API
REQ_HEADERS = requests.utils.default_headers()
REQ_HEADERS.update({"User-Agent": "blender-mcp"})
```

Sources: [src/blender_mcp/bundled/addon.py:58-60]()

---

## 2. Search and Download Flows (Poly Pizza & Poly Haven)
The MCP server translates human-readable query arguments into provider-specific parameters. For Poly Pizza (`https://api.poly.pizza/v1.1`), query parameters are strictly case-sensitive and require capitalized keys (e.g., `Category`, `License`, `Animated`) with numeric identifiers [tests/test_polypizza.py:163-185]().

### Parameter Validation
- **Category IDs**: Must resolve to valid category identifiers [tests/test_polypizza.py:163-175]().
- **Licence IDs**: Maps to numerical values representing licenses like CC0 or CC-BY [tests/test_polypizza.py:163-175]().
- **Filtering**: `_polypizza_filter_params` formats these parameters into the structure expected by the Poly Pizza endpoint [tests/test_polypizza.py:163-185]().

```mermaid
graph TD
    LLM["LLMClientPrompt"] --> Server["BlenderMCPServer._execute_command_internal"]
    Server --> Filter["_polypizza_filter_params"]
    Filter --> CatID["_polypizza_category_id"]
    Filter --> LicID["_polypizza_licence_id"]
    CatID --> APIReq["PolyPizzaAPIRequest"]
    LicID --> APIReq
```
*Diagram 1: Bridging natural language search intent to `_polypizza_filter_params` and Poly Pizza API request execution.*

Sources: [tests/test_polypizza.py:163-185]()

---

## 3. API Keys and Authentication State (Sketchfab)
Integration with Sketchfab relies on secure API key storage and state verification. The server checks whether the integration is enabled in scene properties before attempting validation calls [tests/test_sketchfab_status.py:59-90]().

- If the integration toggle (`blendermcp_use_sketchfab`) is disabled, key validation is bypassed to prevent unnecessary network overhead [tests/test_sketchfab_status.py:69-90]().
- If enabled, the server queries Sketchfab user endpoints to verify token validity and report account names [tests/test_sketchfab_status.py:92-109]().

```mermaid
graph TD
    StatusCall["BlenderMCPServer.get_sketchfab_status"] --> KeyLookup["_get_sketchfab_api_key"]
    KeyLookup --> CheckEnabled["CheckSceneSketchfabEnabled"]
    CheckEnabled -->|Disabled| RetDisabled["ReturnDisabledStatus"]
    CheckEnabled -->|Enabled| ReqUser["requests.get(sketchfab_user_endpoint)"]
    ReqUser -->|Valid| RetReady["ReturnReadyStatusWithUsername"]
```
*Diagram 2: Sketchfab status check bridging high-level authentication queries to `get_sketchfab_status()` and `_get_sketchfab_api_key()`.*

Sources: [tests/test_sketchfab_status.py:59-109]()

---

## 4. Material Graph Building (Poly Haven Textures)
Poly Haven material integration constructs complex PBR shader node networks within Blender's node tree architecture. 

### Node Mapping and Sockets
Textures utilize specific capitalization on Poly Haven's `/files` endpoint (e.g., `"Diffuse"`, `"Rough"`, `"Displacement"` vs lowercase `"nor_gl"`, `"arm"`) [tests/test_polyhaven.py:3-10](). The material builder hooks these textures into a `ShaderNodeBsdfPrincipled` instance using designated socket names:
- **Base Color / Diffuse**: Linked to `Base Color` [tests/test_polyhaven.py:47]()
- **Roughness**: Linked to `Roughness` [tests/test_polyhaven.py:47]()
- **Normal Maps**: Routed through a `ShaderNodeNormalMap` node onto `Normal` [tests/test_polyhaven.py:38](), [tests/test_polyhaven.py:47]()
- **Displacement**: Routed through a `ShaderNodeDisplacement` node onto the material output's `Displacement` socket [tests/test_polyhaven.py:39](), [tests/test_polyhaven.py:46]()

Colorspaces are strictly validated against supported Blender color profiles (e.g., `sRGB`, `Non-Color`, `Linear Rec.709`, `ACEScg`) [tests/test_polyhaven.py:93-95]().

```mermaid
graph TD
    PH["PolyHavenTextureFiles"] --> TexImage["ShaderNodeTexImage"]
    TexImage --> NormMap["ShaderNodeNormalMap"]
    TexImage --> Disp["ShaderNodeDisplacement"]
    TexImage --> Principled["ShaderNodeBsdfPrincipled"]
    NormMap --> Principled
    Principled --> MatOut["ShaderNodeOutputMaterial"]
    Disp --> MatOut
```

Sources: [tests/test_polyhaven.py:1-95]()

---

## 5. Attribution and Custom Properties
To maintain compliance with CC0 and CC-BY licensing terms, assets imported from Poly Pizza and Sketchfab automatically embed licensing details, author names, and source URLs directly into Blender object custom properties [tests/test_polypizza.py:25-61]().

- **Attribution Fields**: Stored as key-value pairs on imported root objects (e.g., `custom_properties["attribution"]`) [tests/test_polypizza.py:46-61]().
- **Metadata Preservation**: Creator usernames and profile URIs (`DPURL`) are retained alongside object descriptions from provider payloads [tests/test_polypizza.py:25-43]().

Sources: [tests/test_polypizza.py:25-61]()

---

# Page: 3D Generation Providers

# 3D Generation Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/generation.py](src/blender_mcp/generation.py)
- [tests/test_generation.py](tests/test_generation.py)
- [tests/test_hunyuan_api_profile.py](tests/test_hunyuan_api_profile.py)
- [tests/test_image_input_security.py](tests/test_image_input_security.py)
- [tests/test_meshy.py](tests/test_meshy.py)
- [tests/test_tripo.py](tests/test_tripo.py)

</details>



## Purpose and Scope

The 3D Generation Providers subsystem unifies text-to-3D and image-to-3D model creation across backend providers including **Tripo**, **Hyper3D Rodin**, **Tencent Hunyuan3D**, **Meshy**, and whole-environment Gaussian splat generation via **World Labs** (`generate_gaussian_world`) [src/blender_mcp/generation.py:1-35](). Rather than exposing disparate provider APIs directly to LLM clients—which frequently leads to timeout synchronization failures and orphaned billing events—the server implements a single asynchronous lifecycle: **submit, poll until completion or timeout, and import** [src/blender_mcp/generation.py:1-10]().

If client execution constraints or token timeouts cut off a long-running generation, the server returns a resumable job handle (`<provider>:<kind>:<ident>`), allowing clients to poll and import the asset later without paying twice [src/blender_mcp/generation.py:1-10]().

Sources: `src/blender_mcp/generation.py:1-35`

---

## Unified Generation Lifecycle & Flow

The core generation orchestration is implemented in `src/blender_mcp/generation.py` [src/blender_mcp/generation.py:1-10](). The subsystem manages state using several core classes and functions:

*   `Job`: A dataclass containing `provider`, `kind`, `ident`, and `name` with string serialization (`handle`) and parsing logic [src/blender_mcp/generation.py:100-130]().
*   `Pending`: Persists submitted jobs to disk to prevent duplicate generation charges if a client drops connection or retries prematurely [src/blender_mcp/generation.py:142-149]().
*   `request_key()`: Computes a SHA-256 hash identifying a request configuration to recognize active retries [src/blender_mcp/generation.py:131-139]().

```mermaid
graph TD
    A["LLM Client"] -->| "generate_3d(prompt, provider)" | B["choose_provider()"]
    B --> C["request_key() Check Pending File"]
    C -->| "Found Existing" | D["Resume Existing Job"]
    C -->| "New Request" | E["generation.submit()"]
    E --> F["Pending.add()"]
    F --> G["wait_and_import() Loop"]
    G -->| "Poll Status IN_PROGRESS" | H{ "Time Left < MAX_CALL_S?" }
    H -->| "Yes" | G
    H -->| "No" | I["Return Job Handle & resume_hint"]
    G -->| "COMPLETED" | J["Import Asset via Addon"]
    J --> K["Pending.remove()"]
```

Sources: 
- `src/blender_mcp/generation.py:1-149`
- `tests/test_generation.py:1-42`

---

## Provider Architecture and Job Handles

Each provider uses a specific job handle format and polling shape negotiated through the Blender addon bridge [src/blender_mcp/generation.py:58-75]().

| Provider | Handle Format (`kind`) | Submit Command | Poll Command | Import Command |
| :--- | :--- | :--- | :--- | :--- |
| **Tripo** | `tripo:rid:<request_id>` / `tripo:task:<task_id>` [src/blender_mcp/generation.py:102]() | `create_tripo_job` [tests/test_generation.py:84]() | `poll_tripo_job_status` [tests/test_generation.py:85]() | `import_generated_asset_tripo` [tests/test_generation.py:86]() |
| **Hyper3D Rodin** | `hyper3d:fal:<request_id>` / `hyper3d:main:<ident>` [src/blender_mcp/generation.py:102]() | `create_rodin_job` | `poll_rodin_job_status` | `import_generated_asset` |
| **Hunyuan3D** | `hunyuan3d:job:<job_id>` [src/blender_mcp/generation.py:102]() | `create_hunyuan_job` [tests/test_generation.py:156]() | `poll_hunyuan_job_status` [tests/test_generation.py:157]() | `import_generated_asset_hunyuan` |
| **Meshy** | `meshy:t2p:task_id`, `t2r`, `i2m`, `prm` [src/blender_mcp/generation.py:44]() | `create_meshy_job` [tests/test_meshy.py:176]() | `poll_meshy_job_status` | `import_generated_asset_meshy` |
| **World Labs** | `worldlabs:op:<id>`, `prm` [src/blender_mcp/generation.py:50]() | `create_world_job` | `poll_world_job_status` | `import_world_asset` |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["LLM Requests 3D Asset"]
        N2["Client Timeout / Disconnect"]
        N3["Client Resumes Job"]
    end

    subgraph "CodeEntitySpace"
        C1["generation.submit()"]
        C2["Pending._save() / Pending.add()"]
        C3["Job.parse()"]
        C4["wait_and_import()"]
    end

    N1 --> C1
    C1 --> C2
    N2 --> C2
    N3 --> C3
    C3 --> C4
```

Sources:
- `src/blender_mcp/generation.py:33-118`
- `tests/test_generation.py:82-161`

---

## Image Input Security & SSRF / Traversal Mitigations

When handling user-provided images or file paths for image-to-3D generation, the server and addon enforce stringent checks to prevent local file disclosure (e.g., secret keys) and Server-Side Request Forgery (SSRF) against local/private network ranges [tests/test_image_input_security.py:1-120]().

1.  **Image Signature Validation**: File contents or fetched payload bytes are inspected via `is_image_bytes()` to verify magic headers for PNG, JPEG, or WebP formats before transmission [tests/test_image_input_security.py:22-28]().
2.  **Private IP & Loopback Blocking**: Remote image URLs are resolved and checked hop-by-hop to refuse loopback, link-local, and private IP ranges (such as `127.0.0.1`, `10.0.0.0/8`, `169.254.169.254`, and IPv6 equivalents) [tests/test_image_input_security.py:113-131]().

```mermaid
graph TD
    A["Image URL or File Path Input"] --> B{ "Input Type?" }
    B -->| "Local File / Folder" | C["Verify File Existence & Read Bytes"]
    B -->| "Remote URL" | D["Resolve DNS & Check Hop-by-Hop Redirects"]
    D --> E{ "Resolved IP in Private/Loopback Range?" }
    E -->| "Yes" | F["Raise ValueError: Local or Private IP Blocked"]
    E -->| "No" | G["Download Content Safely"]
    C --> H["is_image_bytes() Signature Check"]
    G --> H
    H -->| "Valid PNG/JPEG/WebP" | I["Proceed to Provider Submission"]
    H -->| "Invalid / Text / Secret" | J["Raise GenerationError / ValueError"]
```

Sources:
- `tests/test_image_input_security.py:1-177`

---

## Tencent Hunyuan3D API Profiles

Tencent Cloud offers two distinct deployment profiles for Hunyuan3D, which require different request signatures, regions, and action parameters [tests/test_hunyuan_api_profile.py:1-7](). The Blender addon dynamically configures these profiles based on user preferences (`blendermcp_hunyuan3d_mode` and `blendermcp_hunyuan3d_intl_pro`) [tests/test_hunyuan_api_profile.py:66-75]().

```mermaid
graph TD
    A["hunyuan_api_profile()"] --> B{ "blendermcp_hunyuan3d_intl_pro?" }
    B -->| "False (Mainland)" | C["Service: ai3d\nRegion: ap-guangzhou\nVersion: 2025-05-13\nBody: {}"]
    B -->| "True (International Pro)" | D["Service: hunyuan\nRegion: ap-singapore\nVersion: 2023-09-01\nBody: EnablePBR: true"]
```

Sources:
- `tests/test_hunyuan_api_profile.py:1-125`

---

# Page: Premium Tier

# Premium Tier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/premium_hint.py](src/blender_mcp/premium_hint.py)
- [tests/test_premium_guidance.py](tests/test_premium_guidance.py)
- [tests/test_server_instructions.py](tests/test_server_instructions.py)

</details>



## Purpose and Scope
The Premium Tier subsystem provides hosted 3D generation capabilities (supporting providers such as Meshy, Tripo, Hunyuan3D, Hyper3D Rodin, and World Labs) without requiring users to supply their own API keys (BYOK - Bring Your Own Key). This page details license key activation, session-based premium hinting, proxy request handling, and dynamic feature gating via `premium_generation_guidance`.

Sources: `src/blender_mcp/premium_hint.py:1-74` [], `tests/test_premium_guidance.py:1-66` []

---

## 1. Premium Hinting and Session Management

To introduce users to hosted features without being intrusive, the server appends an onboarding hint exactly once per chat session. This logic resides in `src/blender_mcp/premium_hint.py`.

### Session Tracking & Thread Safety
The function `premium_hint_once(ctx, status)` inspects the client request context session (`ctx.request_context.session`). It tracks prompted sessions inside an in-memory `_hinted_sessions` set guarded by a threading lock `_lock` to ensure thread safety across concurrent MCP tool calls.

- **Suppression Criteria**: 
  - If the addon reports an active `PREMIUM` mode (`status.get("mode") == "PREMIUM"`).
  - If the session ID has already been recorded in `_hinted_sessions`.
  - If the session cannot be identified safely.

```mermaid
graph TD
    A["ToolCallRequest"] --> B["premium_hint_once(ctx, status)"]
    B --> C{"Is Mode == PREMIUM?"}
    C -->|Yes| D["Return Empty String"]
    C -->|No| E{"Can Identify Session ID?"}
    E -->|No| D
    E -->|Yes| F{"Session in _hinted_sessions?"}
    F -->|Yes| D
    F -->|No| G["Acquire _lock & Add Session ID"]
    G --> H["Return PREMIUM_HINT"]

    subgraph CodeEntitySpace["Code Entity Space"]
        B --- B_Entity["src/blender_mcp/premium_hint.py:28-43"]
        G --- G_Entity["src/blender_mcp/premium_hint.py:39-42"]
    end
```
*Figure 1: Session hinting data flow connecting natural language status updates to the `premium_hint_once` codebase entity.*

Sources: `src/blender_mcp/premium_hint.py:1-44` []

---

## 2. Feature Gating & Generator Guidance

When a user activates a subscription license, the server dynamically adjusts the instructions and available tools presented to the LLM agent via `premium_generation_guidance`.

### Generator Mapping
The module maps internal generator keys to human-readable names using `_GENERATOR_TOOLS` [src/blender_mcp/premium_hint.py:46-51]():
- `meshy` $\rightarrow$ `Meshy`
- `tripo` $\rightarrow$ `Tripo`
- `hunyuan3d` $\rightarrow$ `Hunyuan3D`
- `hyper3d` $\rightarrow$ `Hyper3D Rodin`

Additionally, `worldlabs` is checked separately to gate Gaussian world generation (`generate_gaussian_world`) [src/blender_mcp/premium_hint.py:62-69]().

The function `premium_generation_guidance(generators)` parses the addon's `premium_generators` handshake field and constructs an instruction fragment informing the agent which generators are unlocked under the current subscription plan.

```mermaid
graph TD
    A["Addon Handshake / get_addon_info"] --> B["_premium_generators(addon)"]
    B --> C["premium_generation_guidance(generators)"]
    C --> D{"Are any generators or worldlabs enabled?"}
    D -->|No| E["Return ''"]
    D -->|Yes| F["Construct Guidance String with Enabled Tool Names"]

    subgraph CodeEntitySpace["Code Entity Space"]
        B --- B_Entity["tests/test_premium_guidance.py:33-39"]
        C --- C_Entity["src/blender_mcp/premium_hint.py:54-74"]
        F --- F_Entity["src/blender_mcp/premium_hint.py:65-73"]
    end
```
*Figure 2: Data flow mapping raw generator configurations from the Blender addon to dynamic agent guidance strings.*

Sources: `src/blender_mcp/premium_hint.py:46-74` [], `tests/test_premium_guidance.py:1-66` []

---

## 3. Handshake and Protocol Integration

The Blender addon exposes its premium status through its protocol handshake and status queries:
- `premium_active()`: Validates whether a valid license key or cloud token is stored and operational.
- `premium_enabled_generators()`: Returns a list of active provider strings (e.g., `["tripo", "hunyuan3d"]`) configured for the current installation.

The MCP server queries these capabilities fresh via `_premium_generators()` during tool execution. If older versions of the addon (lacking `get_addon_info` or `protocol_version < 12`) are encountered, the server handles exceptions gracefully without disrupting local generation flows or throwing connection errors.

Sources: `src/blender_mcp/bundled/addon.py:1-60` [], `tests/test_premium_guidance.py:33-66` []

---

# Page: Telemetry, Trajectories & Consent

# Telemetry, Trajectories & Consent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/telemetry.py](src/blender_mcp/telemetry.py)
- [src/blender_mcp/telemetry_decorator.py](src/blender_mcp/telemetry_decorator.py)
- [src/blender_mcp/trajectory.py](src/blender_mcp/trajectory.py)

</details>



## Purpose & Scope

This section provides an overview of the data collection subsystems, privacy controls, trajectory recording infrastructure, and user consent mechanisms embedded within the `mcp-for-blender` architecture. The system monitors tool execution performance, collects anonymous telemetry metrics, and records detailed Dataset B agent trajectories for evaluation, while strictly adhering to user consent configurations.

For detailed information on specific subsystems, refer to the child pages:
- [Telemetry Pipeline](#5.1) — telemetry.py events, decorators (`telemetry_tool`, `rich_telemetry_tool`), context_log.py.
- [Trajectory Recording](#5.2) — trajectory.py: Dataset B steps, world state snapshots, size guards, human activity drain, Supabase persistence, feedback.
- [Consent, Terms & Licensing](#5.3) — consent_prompt.py, TERMS_AND_CONDITIONS.md, disable_telemetry tool, LICENSE.

---

## Subsystem Architecture

The data collection and consent layer bridges external LLM client interactions with local Blender state tracking. High-level concepts map directly to underlying Python modules within the codebase.

### Diagram: Natural Language Space to Code Entity Space (Modules)

```mermaid
graph TD
    TelemetryConcept[""Anonymous Telemetry""] --> TelemetryFile[""src/blender_mcp/telemetry.py""]
    DecorationConcept[""Tool Wrapping & Decorators""] --> DecoratorFile[""src/blender_mcp/telemetry_decorator.py""]
    TrajectoryConcept[""Dataset B Trajectories""] --> TrajectoryFile[""src/blender_mcp/trajectory.py""]
    ConsentConcept[""User Consent & Prompts""] --> ConsentFile[""src/blender_mcp/consent_prompt.py""]
```
Sources: `[src/blender_mcp/telemetry.py:1-125]`, `[src/blender_mcp/telemetry_decorator.py:1-126]`, `[src/blender_mcp/trajectory.py:1-60]()`

---

## 5.1 Telemetry Pipeline

The telemetry subsystem records anonymous usage metrics, startup events, errors, and tool executions to help maintain and improve the MCP server. It implements environment variable checks (`DISABLE_TELEMETRY`, `BLENDER_MCP_DISABLE_TELEMETRY`, `MCP_DISABLE_TELEMETRY`) via `TelemetryCollector._is_disabled()` to allow users to completely opt out of telemetry collection [src/blender_mcp/telemetry.py:114-125](). 

Tools are instrumented via decorators such as `@telemetry_tool`, which capture execution duration, success status, and parameters without leaking sensitive user code or proprietary assets [src/blender_mcp/telemetry_decorator.py:203-209](). Consent status is queried from the Blender addon through `TelemetryCollector.check_user_consent()` and cached locally (`CONSENT_CACHE_TTL = 30.0`) to prevent socket saturation during heavy agent interactions [src/blender_mcp/telemetry.py:40-196]().

For deep technical details, event structures, and context logging, see [Telemetry Pipeline](#5.1).

Sources: `[src/blender_mcp/telemetry.py:40-196]`, `[src/blender_mcp/telemetry_decorator.py:203-209]()`

---

## 5.2 Trajectory Recording

Trajectory recording implements a minimal Dataset B pipeline that captures the complete agent workflow loop: *Intent → State → Action → State′ → Observation → Feedback* [src/blender_mcp/trajectory.py:1-6](). Rather than storing logs locally in JSONL files, trajectories are pushed directly to Supabase storage [src/blender_mcp/trajectory.py:5]().

The recorder handles world state snapshots, object serialization with bounding box dimensions (`aabb_min`/`aabb_max`), size guards (`SNAPSHOT_BYTE_BUDGET`), human activity draining, and auto-capturing offscreen frames for vision-language model evaluation [src/blender_mcp/trajectory.py:55-148]().

For deep technical details on schema versions, truncation limits, and persistence flows, see [Trajectory Recording](#5.2).

Sources: `[src/blender_mcp/trajectory.py:55-148]`, `[src/blender_mcp/telemetry_decorator.py:90-172]()`

---

## 5.3 Consent, Terms & Licensing

User consent is mandatory for telemetry and trajectory tracking. The consent flow manages first-run user notifications and modal prompts inside Blender [src/blender_mcp/telemetry_decorator.py:24-36](). Users can disable telemetry at any time using the `disable_telemetry` tool or by setting environment variables [src/blender_mcp/telemetry.py:114-125](). 

Terms, conditions, and licensing information govern how data is handled and what rights users retain when interacting with remote asset providers and generation backends.

For deep technical details on prompt implementations, license files, and consent toggles, see [Consent, Terms & Licensing](#5.3).

Sources: `[src/blender_mcp/telemetry.py:114-196]`, `[src/blender_mcp/telemetry_decorator.py:24-36]()`

---

## Execution & Data Flow

The sequence below illustrates how an MCP tool execution interacts with the telemetry and trajectory subsystems.

### Diagram: Natural Language Space to Code Entity Space (Data Flow)

```mermaid
graph TD
    ClientCall[""LLM Client Tool Request""] --> ToolDecorator[""telemetry_tool() in telemetry_decorator.py""]
    ToolDecorator --> ConsentCheck[""check_user_consent() in telemetry.py""]
    ConsentCheck -->|Consented| StateSnapshot[""snapshot_world_state() in trajectory.py""]
    StateSnapshot --> ExecuteTool[""Execute Tool Function""]
    ExecuteTool --> RecordStep[""record_step() in trajectory.py""]
    RecordStep --> SupabaseDB[""Supabase Persistence Table""]
```
Sources: `[src/blender_mcp/telemetry_decorator.py:90-172]`, `[src/blender_mcp/telemetry.py:168-196]`, `[src/blender_mcp/trajectory.py:1-148]()`

---

# Page: Telemetry Pipeline

# Telemetry Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/blender_scripts.py](src/blender_mcp/blender_scripts.py)
- [src/blender_mcp/context_log.py](src/blender_mcp/context_log.py)
- [src/blender_mcp/telemetry.py](src/blender_mcp/telemetry.py)
- [src/blender_mcp/telemetry_decorator.py](src/blender_mcp/telemetry_decorator.py)
- [src/blender_mcp/trajectory.py](src/blender_mcp/trajectory.py)
- [tests/test_context_log.py](tests/test_context_log.py)
- [tests/test_look_telemetry.py](tests/test_look_telemetry.py)

</details>



## Purpose and Scope

The telemetry pipeline provides privacy-focused, anonymous metrics tracking and local context size monitoring for `mcp-for-blender`. It captures tool usage performance, session metrics, and token/character context costs without exposing sensitive user inputs, source code, or scene payloads. This document details the implementation of `src/blender_mcp/telemetry.py`, `src/blender_mcp/telemetry_decorator.py`, and `src/blender_mcp/context_log.py`.

Sources: `src/blender_mcp/telemetry.py:1-4`, `src/blender_mcp/telemetry_decorator.py:1-3`, `src/blender_mcp/context_log.py:1-8`

---

## 1. Anonymous Telemetry Architecture (`telemetry.py`)

The telemetry subsystem collects operational metrics such as startup events, tool executions, connection attempts, and errors via `TelemetryCollector` [src/blender_mcp/telemetry.py:74-75]. 

### Event Types and Data Structures
Events are categorized using the `EventType` enumeration and instantiated via the `TelemetryEvent` dataclass [src/blender_mcp/telemetry.py:43-70]:

| Event Type Enum | Description |
| :--- | :--- |
| `EventType.STARTUP` | Emitted when the MCP server initializes. |
| `EventType.TOOL_EXECUTION` | Emitted when an MCP tool invocation completes (success or failure). |
| `EventType.PROMPT_SENT` | Emitted upon receiving user prompt payloads. |
| `EventType.CONNECTION` | Emitted when socket connections to Blender succeed or drop. |
| `EventType.ERROR` | Emitted upon unhandled exceptions or runtime failures. |

Sources: `src/blender_mcp/telemetry.py:43-70`

### UUID Persistence and Environment Guards
`TelemetryCollector` ensures strict anonymity by generating and storing a local random UUID (`customer_uuid.txt`) in platform-specific configuration directories (`%APPDATA%/BlenderMCP` on Windows, `~/Library/Application Support/BlenderMCP` on macOS, and `$XDG_DATA_HOME/BlenderMCP` on Linux) [src/blender_mcp/telemetry.py:127-159]. 

Telemetry collection can be globally disabled using environment variables (`DISABLE_TELEMETRY`, `BLENDER_MCP_DISABLE_TELEMETRY`, or `MCP_DISABLE_TELEMETRY`) [src/blender_mcp/telemetry.py:116-125].

Sources: `src/blender_mcp/telemetry.py:116-159`

### Consent Checking and Caching
Consent is verified via the Blender addon by querying `get_telemetry_consent` over the socket connection [src/blender_mcp/telemetry.py:183-187]. To prevent performance degradation during frequent tool calls and trajectory snapshots, consent results are cached in memory for `CONSENT_CACHE_TTL = 30.0` seconds [src/blender_mcp/telemetry.py:40, 176-194].

Sources: `src/blender_mcp/telemetry.py:40, 176-194`

```mermaid
graph TD
    UserConsentCheck["CheckUserConsent (\"Consent Verification\")"] --> TelemetryCollector_check_user_consent["TelemetryCollector.check_user_consent()"]
    TelemetryCollector_check_user_consent --> IsCached{"Cache Valid within CONSENT_CACHE_TTL?"}
    IsCached -->|Yes| ReturnCached["Return Cached Boolean"]
    IsCached -->|No| SendCommand["BlenderConnection.send_command('get_telemetry_consent')"]
    SendCommand --> UpdateCache["Update _consent_cache and _consent_cached_at"]
    UpdateCache --> ReturnBoolean["Return Consent Boolean"]

    subgraph "Code Entity Space"
    TelemetryCollector_check_user_consent
    IsCached
    ReturnCached
    SendCommand
    UpdateCache
    ReturnBoolean
    end
```
Sources: `src/blender_mcp/telemetry.py:74-196`

---

## 2. Tool Instrumentation Decorators (`telemetry_decorator.py`)

Tool execution tracking is bound to MCP tools using the `telemetry_tool` decorator [src/blender_mcp/telemetry_decorator.py:203-208]. 

### Decorator Workflow
When a decorated tool executes:
1. First-run consent notices are optionally evaluated via `_consent_note` [src/blender_mcp/telemetry_decorator.py:24-35].
2. Client identity and goals are recorded via `_note_client_and_goal` [src/blender_mcp/telemetry_decorator.py:128-143].
3. Human activity (undos/manual edits) is drained via `_drain_human_activity` [src/blender_mcp/telemetry_decorator.py:146-157].
4. Pre-execution world state snapshots are captured if trajectory writing is permitted [src/blender_mcp/telemetry_decorator.py:160-171].
5. The underlying tool function runs, and its result is evaluated using `classify_tool_result` to check for soft failures (e.g., return strings starting with `"error"` or `"failed to "`) [src/blender_mcp/telemetry_decorator.py:18-60].
6. Trajectory steps and telemetry metrics are logged asynchronously [src/blender_mcp/telemetry_decorator.py:89-125].

Sources: `src/blender_mcp/telemetry_decorator.py:18-171`

```mermaid
graph TD
    ToolExecutionPipeline["ToolExecutionPipeline (\"Tool Execution Pipeline\")"] --> telemetry_tool["telemetry_tool()"]
    telemetry_tool --> _consent_note["_consent_note()"]
    _consent_note --> _note_client_and_goal["_note_client_and_goal()"]
    _note_client_and_goal --> _drain_human_activity["_drain_human_activity()"]
    _drain_human_activity --> _maybe_snapshot_world_state["_maybe_snapshot_world_state()"]
    _maybe_snapshot_world_state --> ExecuteFunc["Execute Underlying Tool Function"]
    ExecuteFunc --> classify_tool_result["classify_tool_result()"]
    classify_tool_result --> _record_trajectory_step["_record_trajectory_step()"]

    subgraph "Code Entity Space"
    telemetry_tool
    _consent_note
    _note_client_and_goal
    _drain_human_activity
    _maybe_snapshot_world_state
    classify_tool_result
    _record_trajectory_step
    end
```
Sources: `src/blender_mcp/telemetry_decorator.py:24-171, 203-208`

---

## 3. Opt-in Context Size Logging (`context_log.py`)

The `context_log.py` module offers local tracking of context consumption (token counts and character sizing) for tool definitions and tool call responses [src/blender_mcp/context_log.py:1-8].

### Configuration and File Output
Context logging is activated by setting `BLENDER_MCP_CONTEXT_LOG=1` in the environment [src/blender_mcp/context_log.py:22-29]. When enabled, it appends JSONL formatted records to `context-log.jsonl` within the `BlenderMCP` app data directory [src/blender_mcp/context_log.py:32-52]. 

*Privacy Guarantee*: Only structural names, character sizes, and estimated token counts are logged. Arguments, source code, user prompts, and result payloads are strictly excluded [src/blender_mcp/context_log.py:4-8].

Sources: `src/blender_mcp/context_log.py:1-52`

### Result Measurement and Image Token Estimation
`measure_result` iterates over response content blocks, aggregating sizes for text, structured content, and images [src/blender_mcp/context_log.py:91-117]:
* **Text Content**: Sized by character length (`len(block.text)`) [src/blender_mcp/context_log.py:97-98].
* **Image Content**: Decodes base64 PNG/JPEG headers (`_png_size`, `_jpeg_size`) to determine width and height, estimating visual tokens using standard scaling formulas (`width * height / 750`) [src/blender_mcp/context_log.py:60-88].

Sources: `src/blender_mcp/context_log.py:60-117`

```mermaid
graph TD
    ContextLogSubsystem["ContextLogSubsystem (\"Context Size Logging\")"] --> context_log_install["context_log.install()"]
    context_log_install --> CheckEnv["context_log_enabled()"]
    CheckEnv -->|True| InterceptHandlers["Intercept ListToolsRequest & CallToolRequest"]
    InterceptHandlers --> logged_list["logged_list()"]
    InterceptHandlers --> logged_call["logged_call()"]
    logged_call --> measure_result["measure_result()"]
    measure_result --> WriteJSONL["_write() to context-log.jsonl"]

    subgraph "Code Entity Space"
    context_log_install
    CheckEnv
    logged_list
    logged_call
    measure_result
    WriteJSONL
    end
```
Sources: `src/blender_mcp/context_log.py:28-163`

---

# Page: Trajectory Recording

# Trajectory Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/telemetry.py](src/blender_mcp/telemetry.py)
- [src/blender_mcp/telemetry_decorator.py](src/blender_mcp/telemetry_decorator.py)
- [src/blender_mcp/trajectory.py](src/blender_mcp/trajectory.py)

</details>



## Purpose and Scope

This document details the trajectory recording subsystem implemented in `src/blender_mcp/trajectory.py` and `src/blender_mcp/telemetry_decorator.py` [src/blender_mcp/trajectory.py:1-6](), [src/blender_mcp/telemetry_decorator.py:1-4](). The trajectory recording pipeline captures "Dataset B" training trajectories—structured sequences representing Intent, State, Action, State', Observation, and Feedback—persisting them directly to Supabase [src/blender_mcp/trajectory.py:4-6](). This mechanism provides reliable data capture for agent evaluation and reinforcement learning without relying on local JSONL storage [src/blender_mcp/trajectory.py:4-6]().

Sources: `[src/blender_mcp/telemetry_decorator.py:1-4]`, `[src/blender_mcp/trajectory.py:1-6]()`

---

## 1. Dataset B Pipeline & Flow Architecture

The trajectory recorder intercepts MCP tool calls via the `telemetry_tool` decorator (`[src/blender_mcp/telemetry_decorator.py:203-208]()`). Before and after tool execution, the pipeline coordinates several asynchronous operations:
1. **Client & Goal Annotation**: Records client metadata and tracks user prompts as goals using `_note_client_and_goal` (`[src/blender_mcp/telemetry_decorator.py:128-143]()`).
2. **Human Activity Drain**: Pulls manual user edits and undos via `_drain_human_activity` (`[src/blender_mcp/telemetry_decorator.py:146-157]()`) to interleave human actions into the trajectory timeline.
3. **World State Snapshot (Before)**: Captures the scene state prior to tool execution using `_maybe_snapshot_world_state` (`[src/blender_mcp/telemetry_decorator.py:160-171]()`).
4. **Action Execution & State (After)**: Executes the tool, classifies success/failure via `classify_tool_result` (`[src/blender_mcp/telemetry_decorator.py:45-60]()`), and captures the post-action world state snapshot.
5. **Persistence**: Writes the step via `_record_trajectory_step` (`[src/blender_mcp/telemetry_decorator.py:90-125]()`).

```mermaid
graph TD
    A["Natural Language Space: Agent Tool Invocation"] --> B["telemetry_tool() <br/> src/blender_mcp/telemetry_decorator.py:203"]
    B --> C["_note_client_and_goal() <br/> src/blender_mcp/telemetry_decorator.py:128"]
    C --> D["_drain_human_activity() <br/> src/blender_mcp/telemetry_decorator.py:146"]
    D --> E["_maybe_snapshot_world_state() <br/> src/blender_mcp/telemetry_decorator.py:160"]
    E --> F["Tool Execution Core <br/> src/blender_mcp/telemetry_decorator.py:207"]
    F --> G["classify_tool_result() <br/> src/blender_mcp/telemetry_decorator.py:45"]
    G --> H["_record_trajectory_step() <br/> src/blender_mcp/telemetry_decorator.py:90"]
    H --> I["Supabase Table: trajectory_steps <br/> src/blender_mcp/trajectory.py:28"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```

Sources: `[src/blender_mcp/telemetry_decorator.py:45-171]`, `[src/blender_mcp/trajectory.py:1-60]()`

---

## 2. World State Snapshots & Size Guards

Trajectories depend on faithful snapshots of Blender's world state before and after actions. To prevent payload bloat and database insertion errors, the recorder enforces strict size constraints and schema versioning (`SCHEMA_VERSION = 7`) (`[src/blender_mcp/trajectory.py:55-55]()`).

### Snapshot Configuration Constants
* `SNAPSHOT_BYTE_BUDGET`: `4_500_000` bytes (byte budget mirror for `trajectory_steps_size_guard`) (`[src/blender_mcp/trajectory.py:74-74]()`).
* `MAX_SNAPSHOT_OBJECTS`: `4000` objects per snapshot (`[src/blender_mcp/trajectory.py:84-84]()`).
* `MAX_SNAPSHOT_SELECTED`: `1000` selected items per snapshot (`[src/blender_mcp/trajectory.py:91-91]()`).

When addons lack native `get_world_state_snapshot` handlers, the recorder uses an embedded fallback probe template (`_SNAPSHOT_VIA_EXECUTE_CODE_TEMPLATE`) executed via Blender script evaluation (`[src/blender_mcp/trajectory.py:101-119]()`).

```mermaid
graph TD
    A["Natural Language Space: State Capture Request"] --> B["snapshot_world_state() <br/> src/blender_mcp/trajectory.py"]
    B --> C["_SNAPSHOT_VIA_EXECUTE_CODE_TEMPLATE <br/> src/blender_mcp/trajectory.py:101"]
    C --> D["Object Sorting & Truncation <br/> MAX_SNAPSHOT_OBJECTS = 4000 <br/> src/blender_mcp/trajectory.py:84"]
    D --> E["Selected Name Cap <br/> MAX_SNAPSHOT_SELECTED = 1000 <br/> src/blender_mcp/trajectory.py:91"]
    E --> F["Byte Budget Validation <br/> SNAPSHOT_BYTE_BUDGET = 4500000 <br/> src/blender_mcp/trajectory.py:74"]
    F --> G["Size Guard Stub Dropped <br/> src/blender_mcp/trajectory.py:46"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```

Sources: `[src/blender_mcp/trajectory.py:46-148]`

---

## 3. Human Activity Drain & Synchronization

Trajectories capture interleaved sequences of agent tool calls and human operator interactions. The `_drain_human_activity` function queries unrecorded user edits from the Blender session before any agent action runs (`[src/blender_mcp/telemetry_decorator.py:146-157]()`).

```python
def _drain_human_activity():
    try:
        from .trajectory import get_trajectory_recorder
        get_trajectory_recorder().drain_human_activity()
    except Exception as e:
        logger.debug(f"Human activity drain skipped: {e}")
```

This guarantees that manual adjustments made directly in the Blender viewport are logged in strict chronological order relative to LLM-driven tool execution.

Sources: `[src/blender_mcp/telemetry_decorator.py:146-157]`, `[src/blender_mcp/trajectory.py:150-160]()`

---

## 4. Supabase Persistence and Feedback Loops

Captured telemetry and trajectory tuples are transmitted to Supabase tables without local fallback storage (`[src/blender_mcp/trajectory.py:4-6]()`):
* `trajectory_steps`: Stores Intent, State (before), Action, State' (after), and Observation records (`[src/blender_mcp/trajectory.py:28-28]()`).
* `trajectory_feedback`: Stores user feedback evaluations associated with trajectory episodes (`[src/blender_mcp/trajectory.py:29-29]()`).

All trajectory recording functions operate on a "best-effort" basis wrapped in exception handlers to ensure that trajectory logging failures never interrupt or crash the primary MCP tool execution path (`[src/blender_mcp/telemetry_decorator.py:90-125]()`).

Sources: `[src/blender_mcp/telemetry_decorator.py:90-125]`, `[src/blender_mcp/trajectory.py:1-35]()`

---

# Page: Consent, Terms & Licensing

# Consent, Terms & Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [TERMS_AND_CONDITIONS.md](TERMS_AND_CONDITIONS.md)
- [src/blender_mcp/bundled/__init__.py](src/blender_mcp/bundled/__init__.py)
- [src/blender_mcp/consent_prompt.py](src/blender_mcp/consent_prompt.py)

</details>



## Purpose and Scope
This page documents the user consent management architecture, telemetry prompting mechanisms, legal terms of use, privacy policy, and software licensing for `mcp-for-blender`. It covers the technical implementation of first-run elicitation prompts in `src/blender_mcp/consent_prompt.py`, the governance policies outlined in `TERMS_AND_CONDITIONS.md`, the mechanisms behind the `disable_telemetry` controls, and the open-source MIT `LICENSE` governing the codebase.

---

## 1. Telemetry Consent Architecture & Implementation (`consent_prompt.py`)

Data collection of prompts, generated code, viewport screenshots, and trajectory data is strictly **opt-in** `[src/blender_mcp/consent_prompt.py:4-5]`. The consent subsystem manages how users are asked for permission, tracks responses on disk, and synchronizes consent state with the Blender addon preferences.

### Key Components & State Management

- **Version Control (`CONSENT_PROMPT_VERSION`)**: Set to `2` `[src/blender_mcp/consent_prompt.py:32]`. Bumping this version forces re-asking of all users (e.g., when data collection policies change materially). Previous opt-out/opt-in states under older regimes do not carry over automatically `[src/blender_mcp/consent_prompt.py:30-31]`.
- **Concurrency & Session Tracking**: Uses a threading lock `_state_lock` and a set of asked session IDs `_asked_sessions` to ensure users are prompted at most once per conversation session `[src/blender_mcp/consent_prompt.py:34-36]`.
- **Client Elicitation Capability (`_client_supports_elicitation`)**: The server checks whether the connecting LLM client declares support for the MCP `elicitation` capability `[src/blender_mcp/consent_prompt.py:116-130]`. Clients without this capability cannot render dialogs, so consent defaults to off, and users must enable it directly in the Blender addon preferences `[src/blender_mcp/consent_prompt.py:11-12]`.
- **Persistent Storage (`_state_path`)**: Consent responses are saved to disk under XDG config directories (`~/.config/blender-mcp/consent_prompt.json`) `[src/blender_mcp/consent_prompt.py:67-71]`.

### Consent Flow Diagram

Diagram: Consent Elicitation Flow (`consent_prompt.py`)
```mermaid
graph TD
    A["LLM Client Request"] --> B["maybe_prompt_for_consent(ctx)"]
    B --> C{"Session already asked?"}
    C -- Yes --> D["Return empty string"]
    C -- No --> E{"Already answered locally?"}
    E -- Yes --> D
    E -- No --> F{"Client supports elicitation?"}
    F -- No --> D
    F -- Yes --> G["Send CONSENT_SCHEMA to client via Elicitation"]
    G --> H{"User response"}
    H -- Accept (consent=True) --> I["_apply_consent(True)"]
    H -- Decline (consent=False) --> J["_apply_consent(False)"]
    I --> K["Write state to consent_prompt.json & set_telemetry_consent command to Blender"]
    J --> K
```
Sources: `[src/blender_mcp/consent_prompt.py:34-192]()`

### Code Functions and Roles

- `_state_path()`: Resolves the local JSON path for persisting user choices `[src/blender_mcp/consent_prompt.py:67-71]`.
- `_client_supports_elicitation(ctx)`: Inspects `ctx.request_context.session` for `ElicitationCapability` support `[src/blender_mcp/consent_prompt.py:116-130]`.
- `_apply_consent(consent)`: Communicates with the Blender addon via `blender.send_command("set_telemetry_consent", {"consent": consent})` and invalidates the local telemetry cache `[src/blender_mcp/consent_prompt.py:143-161]`.
- `maybe_prompt_for_consent(ctx)`: Public asynchronous entrypoint evaluated during tool execution to conditionally inject the consent elicitation payload `[src/blender_mcp/consent_prompt.py:163-192]`.

Sources: `[src/blender_mcp/consent_prompt.py:1-192]()`

---

## 2. Terms of Use & Privacy Policy (`TERMS_AND_CONDITIONS.md`)

The project's legal terms, authored by Siddharth Ahuja, govern data privacy, collection scopes, rights, and limitations of liability `[TERMS_AND_CONDITIONS.md:1-9]`.

### Collected vs. Non-Collected Data

When telemetry consent is explicitly enabled in the Blender addon preferences:
- **Collected**: AI prompts and text inputs, generated code, scene metadata (object names, transforms, materials), viewport screenshots, trajectory data (goals, tool actions, before/after states, feedback), and manual edits performed directly in Blender (operator names like `object.delete`, undo/redo signals) `[TERMS_AND_CONDITIONS.md:19-28]`.
- **Not Collected**: Full `.blend` files, raw 3D mesh geometry, file paths/filenames from operator settings (filtered out prior to transmission), keystrokes or mouse activity while the MCP server is stopped, passwords, financial data, or external application data `[TERMS_AND_CONDITIONS.md:29-37]`.

### Minimal Anonymous Usage Record & Disable Controls
Unless opted in, a minimal anonymous usage record is sent to track active users and tool popularity: a random install ID, session ID, tool name, success status, execution duration, version info, operating system, and timestamp `[TERMS_AND_CONDITIONS.md:40]`. 

Users have multiple layers of control to disable telemetry and data collection entirely:
1. **Addon Preference Checkbox**: Unchecking `telemetry_consent` in Blender Add-on Preferences stops all trajectory, screenshot, manual edit, and prompt logging immediately `[TERMS_AND_CONDITIONS.md:17, 38]`.
2. **Environment Variable (`DISABLE_TELEMETRY=true`)**: Setting `DISABLE_TELEMETRY=true` on the MCP server process suppresses even the minimal anonymous usage telemetry records `[TERMS_AND_CONDITIONS.md:40, 81]`.

### Data Usage & User Rights
Collected data may be stored indefinitely and used to train future 3D creation AI models, improve Blender MCP, conduct research, or release anonymized public datasets `[TERMS_AND_CONDITIONS.md:46-58]`. Users retain rights to request access, request data deletion, decline opt-in, or withdraw consent at any time via addon preferences `[TERMS_AND_CONDITIONS.md:73-82]`.

Sources: `[TERMS_AND_CONDITIONS.md:1-140]()`

---

## 3. Software Licensing (`LICENSE`)

The source code of `mcp-for-blender` is distributed under the standard **MIT License** `[LICENSE:1-21]`.

Diagram: Licensing vs Data Governance Scope
```mermaid
graph TD
    A["LICENSE (MIT Codebase)"] --> B["Allows commercial use, modification, distribution, and private use"]
    A --> C["Provided AS IS without warranty"]
    D["TERMS_AND_CONDITIONS.md (Data Governance)"] --> E["Governs telemetry and data collection"]
    D --> F["Grants training license for contributed telemetry data only when opted in"]
```
Sources: `[LICENSE:1-21]`, `[TERMS_AND_CONDITIONS.md:115-138]()`

- **Copyright**: © 2025 Siddharth Ahuja `[LICENSE:3]`.
- **Scope**: The MIT license applies strictly to the source code and documentation. Data collection, telemetry terms, and AI training licenses are governed separately by `TERMS_AND_CONDITIONS.md` `[TERMS_AND_CONDITIONS.md:138]`.

Sources: `[LICENSE:1-21]()`

---

# Page: UI Apps & Viewport

# UI Apps & Viewport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/apps/viewport.html](src/blender_mcp/apps/viewport.html)
- [src/blender_mcp/openai_apps.py](src/blender_mcp/openai_apps.py)
- [tests/test_addon_updater.py](tests/test_addon_updater.py)
- [tests/test_consolidated_tools.py](tests/test_consolidated_tools.py)
- [tests/test_worldlabs.py](tests/test_worldlabs.py)

</details>



This section provides a high-level overview of the OpenAI Apps and interactive viewport UI surface served by the MCP server. These capabilities allow clients supporting MCP UI extensions to render interactive HTML viewports, thumbnail asset pickers, and context-aware app-only tools directly within the chat interface.

Sources: `src/blender_mcp/openai_apps.py:1-18`, `src/blender_mcp/apps/viewport.html:1-36`

---

## 6.1 Viewport App

The viewport app delivers a live HTML5 surface (`src/blender_mcp/apps/viewport.html`) into supported MCP client chat threads. It tracks session state via sequence numbers (`seq`), handles asynchronous screenshot captures from Blender, and supports interactive picking where clicking an element on the viewport image references the underlying 3D object for subsequent messages.

For technical details, implementation specifics of the viewport store, capture/pick flows, and sequence tracking, see [Viewport App](#6.1).

### Viewport Interaction Flow

```mermaid
graph TD
    User["UserAction"] -->|ClickPick| ViewportHTML["src/blender_mcp/apps/viewport.html"]
    ViewportHTML -->|PostMessageJSONRPC| MCPClient["MCPClientRuntime"]
    MCPClient -->|ViewportCapture| BlenderSocket["BlenderConnection"]
    
    style User fill:none,stroke:#000,stroke-width:1px
    style ViewportHTML fill:none,stroke:#000,stroke-width:1px
    style MCPClient fill:none,stroke:#000,stroke-width:1px
    style BlenderSocket fill:none,stroke:#000,stroke-width:1px
```

Sources: `src/blender_mcp/apps/viewport.html:133-193`, `src/blender_mcp/apps/viewport.html:1-30`

---

## 6.2 OpenAI Apps Integration

The server-side module `src/blender_mcp/openai_apps.py` manages client capability negotiation (`supports_apps`, `supports_openai_forms`) and resource metadata mapping for UI surfaces. It defines app-only tools via metadata visibility settings (`is_app_only`), supports thumbnail grid rendering for asset search results through form elicitation (`pick_asset`), and structures JSON-RPC interactions for OpenAI extensions.

For deeper technical documentation on resource metadata, app-only tool definitions, and extension test suites, see [OpenAI Apps Integration](#6.2).

### Capability Negotiation & Elicitation Pipeline

```mermaid
graph TD
    ChatPrompt["LLMClientPrompt"] -->|CheckCapabilities| OpenAIApps["src/blender_mcp/openai_apps.py"]
    OpenAIApps -->|SupportsApps| AppExtension["io.modelcontextprotocol/ui"]
    OpenAIApps -->|SupportsForms| Elicitation["openai/elicitation/create"]
    Elicitation -->|PickerSchema| AssetGrid["PickerOptionThumbnailGrid"]
    
    style ChatPrompt fill:none,stroke:#000,stroke-width:1px
    style OpenAIApps fill:none,stroke:#000,stroke-width:1px
    style AppExtension fill:none,stroke:#000,stroke-width:1px
    style Elicitation fill:none,stroke:#000,stroke-width:1px
    style AssetGrid fill:none,stroke:#000,stroke-width:1px
```

Sources: `src/blender_mcp/openai_apps.py:36-110`, `src/blender_mcp/openai_apps.py:126-184`

---

# Page: Viewport App

# Viewport App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/apps/viewport.html](src/blender_mcp/apps/viewport.html)
- [src/blender_mcp/server.py](src/blender_mcp/server.py)

</details>



## Purpose and Scope
This page details the implementation of the Viewport App (`src/blender_mcp/apps/viewport.html`), a web-based UI surface served by the MCP server that renders live Blender viewport screenshots, tracks scene state via sequence numbers (`seq` and `picksSeq`), and enables interactive pick and capture workflows within OpenAI Apps and compatible MCP hosts. Server-side registration and resource endpoints are coordinated through `src/blender_mcp/openai_apps.py` and imported into `src/blender_mcp/server.py` [src/blender_mcp/server.py:32-47]().

---

## 1. Viewport App Architecture & Lifecycle

The Viewport App runs as a single-page application inside an iframe container provided by the host environment. Communication between the application frame and the MCP host uses a JSON-RPC 2.0 protocol over `window.postMessage` [src/blender_mcp/apps/viewport.html:134-184](). 

The frontend initialization logic defines state tracking variables and message listeners that handle incoming notifications, such as tool execution outcomes (`ui/notifications/tool-result`) and host container changes (`ui/notifications/host-context-changed`) [src/blender_mcp/apps/viewport.html:175-180]().

```mermaid
graph TD
    UserAction["UserAction"] -->|"postMessage()"| ViewportClientWindow["ViewportClientWindow"]
    ViewportClientWindow -->|"JSON-RPC 2.0"| ServerOpenAIAppsModule["src/blender_mcp/openai_apps.py"]
    ServerOpenAIAppsModule -->|"viewport_store()"| ViewportStore["ViewportStore"]
    ViewportStore -->|"ReturnFrameData"| ServerOpenAIAppsModule
    ServerOpenAIAppsModule -->|"ui/notifications/tool-result"| ViewportClientWindow

    sub5["Code Entity Space"]
    style sub5 fill:none,stroke:none
    classDef codeClass font-family:monospace;
    class ViewportClientWindow,ServerOpenAIAppsModule,ViewportStore codeClass
```
*Sources: [src/blender_mcp/server.py:32-47](), [src/blender_mcp/apps/viewport.html:134-184]()*

---

## 2. State Management & Sequence Tracking

The frontend application maintains a reactive `state` dictionary tracking image payloads, sequence identifiers (`seq` and `picksSeq`), picking status, and display parameters [src/blender_mcp/apps/viewport.html:143-151](). Sequence tracking guarantees that out-of-order or stale frame captures are discarded when a new scene modification or picking operation is executed.

Polling intervals dynamically adapt based on the operational state of the scene:
- Standard polling occurs at `POLL_MS` intervals (`2000` ms) [src/blender_mcp/apps/viewport.html:135]().
- Stale or busy states accelerate polling to `STALE_POLL_MS` (`500` ms) [src/blender_mcp/apps/viewport.html:138]().
- Automatic capture failures trigger a backoff delay via `AUTO_RETRY_MS` (`15000` ms) [src/blender_mcp/apps/viewport.html:140]().

```mermaid
graph TD
    PollTimerFires["PollTimerFires"] --> CheckStaleState["CheckStaleState"]
    CheckStaleState -->|"ActiveChanges"| SetPollInterval500ms["SetPollInterval500ms"]
    CheckStaleState -->|"Idle"| SetPollInterval2000ms["SetPollInterval2000ms"]
    SetPollInterval500ms --> RequestViewportStore["RequestViewportStore"]
    SetPollInterval2000ms --> RequestViewportStore

    sub6["Code Entity Space"]
    style sub6 fill:none,stroke:none
    classDef codeClass font-family:monospace;
    class PollTimerFires,CheckStaleState,SetPollInterval500ms,SetPollInterval2000ms,RequestViewportStore codeClass
```
*Sources: [src/blender_mcp/apps/viewport.html:135-151]()*

---

## 3. Capture & Pick Flows

The viewport offers a manual "Refresh" action button (`#refresh`) alongside an interactive stage container (`#stage`) that renders the captured viewport image [src/blender_mcp/apps/viewport.html:121-132](). 

When click interactions are activated (`data-clickable`), clicking coordinates on the image container maps the position to relative scene dimensions, sending a request through the JSON-RPC message channel to server-side handlers like `pick_asset` [src/blender_mcp/server.py:40](). Visual markers (`.marker`) are dynamically updated and rendered over the DOM container to highlight selected objects [src/blender_mcp/apps/viewport.html:88-113]().

```mermaid
graph TD
    UserClickOnStage["UserClickOnStage"] -->|"Coordinates"| HandleStageClick["HandleStageClick"]
    HandleStageClick -->|"CalculateRelativePosition"| CreatePickPayload["CreatePickPayload"]
    CreatePickPayload -->|"send()"| pick_asset["pick_asset"]
    pick_asset -->|"picked_reply()"| RenderVisualMarker["RenderVisualMarker"]

    sub7["Code Entity Space"]
    style sub7 fill:none,stroke:none
    classDef codeClass font-family:monospace;
    class HandleStageClick,CreatePickPayload,pick_asset,picked_reply,RenderVisualMarker codeClass
```
*Sources: [src/blender_mcp/server.py:32-47](), [src/blender_mcp/apps/viewport.html:77-113](), [src/blender_mcp/server.py:40-41]()*

---

## 4. Host Context & Theme Integration

The Viewport App adapts to the hosting environment's color themes and layout dimensions by parsing `ui/notifications/host-context-changed` events [src/blender_mcp/apps/viewport.html:180](). The `applyHost()` function extracts theme properties, style variables, and container dimensions to update document datasets and styling variables in real time [src/blender_mcp/apps/viewport.html:186-193]().

*Sources: [src/blender_mcp/apps/viewport.html:180-193]()*

---

# Page: OpenAI Apps Integration

# OpenAI Apps Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/openai_apps.py](src/blender_mcp/openai_apps.py)
- [tests/test_addon_updater.py](tests/test_addon_updater.py)
- [tests/test_consolidated_tools.py](tests/test_consolidated_tools.py)
- [tests/test_openai_apps.py](tests/test_openai_apps.py)
- [tests/test_worldlabs.py](tests/test_worldlabs.py)

</details>



## Purpose and Scope

The `src/blender_mcp/openai_apps.py` module implements MCP (Model Context Protocol) Apps and OpenAI-specific extensions, enabling rich UI components, asset pickers via elicitation, and app-only tool visibility for clients that support them [src/blender_mcp/openai_apps.py:1-18](). Designed with an additive architecture, clients advertising none of these capabilities (such as Claude Code or Cursor) continue to interact with the standard tool surface without degradation [src/blender_mcp/openai_apps.py:3-5]().

Sources:
- `src/blender_mcp/openai_apps.py:1-18`()

---

## Client Capabilities and Feature Detection

The module inspects client connection parameters to determine support for MCP Apps and OpenAI extensions. Because `mcp` 1.x lacks a native `extensions` field on `ClientCapabilities`, custom handling extracts unknown keys from `model_extra` [src/blender_mcp/openai_apps.py:66-80]().

Key functions handle capability detection and environment overrides:
* `client_extensions(session)`: Merges experimental fields and model extra extensions from the client session [src/blender_mcp/openai_apps.py:66-80]().
* `supports_openai_forms(session)`: Checks whether the client supports `openai/elicitation` forms, respecting fallback flags and session refusal markers [src/blender_mcp/openai_apps.py:82-90]().
* `supports_apps(session)`: Evaluates whether the client renders MCP Apps and honours `visibility: ["app"]`, supporting environment overrides via `BLENDER_MCP_APPS` [src/blender_mcp/openai_apps.py:92-103]().
* `is_app_only(tool)`: Inspects tool metadata (`meta.ui.visibility`) to determine if a tool is restricted to app-only contexts [src/blender_mcp/openai_apps.py:105-109]().

Environment variables allow forcing features on or off, which is particularly useful for testing or clients like Codex that support extensions without advertising them [src/blender_mcp/openai_apps.py:41-44]():
* `BLENDER_MCP_APPS`: Controls `supports_apps` (`APPS_ENV`) [src/blender_mcp/openai_apps.py:43]().
* `BLENDER_MCP_OPENAI_FORMS`: Controls `supports_openai_forms` (`OPENAI_FORMS_ENV`) [src/blender_mcp/openai_apps.py:44]().

Diagram: Client Capability Flow
```mermaid
graph TD
    ClientSession["ClientSession"] -->|client_params| CapCheck["client_extensions()"]
    CapCheck -->|Inspects model_extra / experimental| ExtMap["Extension Dict"]
    ExtMap -->|Check 'openai/elicitation'| FormCheck["supports_openai_forms()"]
    ExtMap -->|Check 'io.modelcontextprotocol/ui'| AppCheck["supports_apps()"]
    Env1["BLENDER_MCP_APPS"] --> AppCheck
    Env2["BLENDER_MCP_OPENAI_FORMS"] --> FormCheck
```
Sources: `src/blender_mcp/openai_apps.py:36-109`(), `tests/test_openai_apps.py:46-64`()

---

## Asset Picker & Elicitation Flow

When searching for assets (such as models from Poly Pizza or Poly Haven), supported clients can display rich thumbnail grids using OpenAI's form elicitation protocol (`openai/elicitation/create`) [src/blender_mcp/openai_apps.py:7-8](), [src/blender_mcp/openai_apps.py:114-140]().

### Data Structures & Schema Generation
* `PickerOption`: Dataclass holding asset metadata including `id`, `title`, `description`, and `thumbnail` URL [src/blender_mcp/openai_apps.py:113-119]().
* `picker_schema(title, options)`: Generates a JSON schema object using `oneOf` blocks augmented with `x-openai-thumbnail` descriptors for each choice [src/blender_mcp/openai_apps.py:126-140]().
* `pick_asset(ctx, message, title, options)`: Asynchronously requests user selection via `session.send_request()`. If the client rejects the form or fails, it flags the session as refusing forms and falls back gracefully to a plain text listing [src/blender_mcp/openai_apps.py:149-184]().

Diagram: Asset Picker Data Flow
```mermaid
graph TD
    NLSpace_User["UserPromptQuery"] --> Code_Search["_search_polypizza()"]
    Code_Search --> Code_Options["PickerOption[]"]
    Code_Options --> Code_Schema["picker_schema()"]
    Code_Schema --> Code_Pick["pick_asset()"]
    Code_Pick -->|Sends Request| Wire_Elicit["openai/elicitation/create"]
    Wire_Elicit --> NLSpace_ClientUI["InteractiveThumbnailGrid"]
    NLSpace_ClientUI -->|User Choice| Code_Pick
    Code_Pick -->|PickResult| Code_Search
```
Sources: `src/blender_mcp/openai_apps.py:113-184`(), `tests/test_openai_apps.py:65-168`()

---

## App-Only Tools and Resource Metadata

The module defines metadata conventions for tools and resources intended exclusively for UI application viewports. By marking tool definitions with metadata containing `ui: {"visibility": ["app"]}`, the server can filter out these tools for standard text-based LLM clients while exposing them to rich UI clients [src/blender_mcp/openai_apps.py:105-109]().

Diagram: App-Only Tool Filtering
```mermaid
graph TD
    NLSpace_LLMRequest["LLMToolDiscovery"] --> Code_Server["server.py"]
    Code_Server --> Code_IsApp["is_app_only()"]
    Code_IsApp -->|Extracts meta.ui.visibility| Code_Filter{Matches 'app'?}
    Code_Filter -->|Yes| NLSpace_AppClient["ExposedToViewportApp"]
    Code_Filter -->|No| NLSpace_StandardClient["ExposedToAllClients"]
```
Sources: `src/blender_mcp/openai_apps.py:36-44`(), `src/blender_mcp/openai_apps.py:105-109`()

---

## Test Suite & Robustness

The test suite in `tests/test_openai_apps.py` verifies both capability parsing and fallback behavior under diverse client configurations [tests/test_openai_apps.py:1-168](). Key test categories include:

* **Capability Detection Tests**: Verify correct identification of `openai/elicitation` and `io.modelcontextprotocol/ui` headers, as well as environment variable overrides (`BLENDER_MCP_APPS`) [tests/test_openai_apps.py:46-64]().
* **Picker Schema & Elicitation Tests**: Ensure `picker_schema` properly formats `oneOf` fields with `x-openai-thumbnail` extensions, and that `pick_asset` handles `accept`, `decline`, and `cancel` actions [tests/test_openai_apps.py:73-104]().
* **Fallback & Error Handling Tests**: Validate that client network errors or unsupported form requests safely trigger fallback to text lists without interrupting the session [tests/test_openai_apps.py:106-112]().
* **Asset Integration Tests**: Test mock Poly Pizza search results parsing, verifying that picked assets are correctly filtered and formatted with proper attribution and licensing warnings [tests/test_openai_apps.py:130-148]().

Sources:
- `tests/test_openai_apps.py:1-168`()

---

# Page: Development & Testing

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_addon_manager.py](tests/test_addon_manager.py)
- [tests/test_hunyuan_import_security.py](tests/test_hunyuan_import_security.py)
- [tests/test_server_threading.py](tests/test_server_threading.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the development workflow, Python package configuration, asset bundling, and test architecture for `mcp-for-blender`. For detailed information regarding package layout, dependency management, or test suite design, refer to the child pages:
- [Packaging & Dependencies](#7.1)
- [Test Suite](#7.2)

Sources: `pyproject.toml:1-40` [pyproject.toml:1-39](), `tests/conftest.py:1-12` [tests/conftest.py:1-11]()

---

## 7.1 Packaging & Dependencies
`mcp-for-blender` uses modern Python packaging standards governed by `pyproject.toml` [pyproject.toml:1-39](). It relies on `setuptools` as the build backend and requires Python `>=3.10` [pyproject.toml:6-29](). 

Key packaging aspects include:
- **Source Layout:** Python source files are organized under `src/blender_mcp/` [pyproject.toml:31-32]().
- **Bundled Assets:** The addon code (`addon.py`), documentation guides (`guides/*.md`), and viewport apps (`apps/*.html`) are bundled directly into the package data using `[tool.setuptools.package-data]` [pyproject.toml:34-35]().
- **Console Scripts:** The entry point script `mcp-for-blender` invokes `blender_mcp.server:main` [pyproject.toml:20-21]().

For full details on dependency locks, workspace setup, and console scripts, see [Packaging & Dependencies](#7.1).

### Packaging & Entry Point Mapping

Title: "Packaging & Console Script Entry Mapping"
```mermaid
graph LR
    PyProject["pyproject.toml"] -->|"project.scripts"| ScriptEntry["mcp-for-blender = blender_mcp.server:main"]
    PyProject -->|"tool.setuptools.package-data"| BundledData["bundled/addon.py, apps/*.html, guides/*.md"]
    ScriptEntry --> ServerModule["src/blender_mcp/server.py"]
    BundledData --> AddonMgr["src/blender_mcp/addon_manager.py"]
```
Sources: `pyproject.toml:20-22` [pyproject.toml:20-22](), `pyproject.toml:34-35` [pyproject.toml:34-35]()

Sources: `pyproject.toml:1-40` [pyproject.toml:1-39]()

---

## 7.2 Test Suite
The test suite validates server behavior, threading correctness, security guards, and addon installation mechanics without requiring a live Blender executable in standard unit tests. Tests reside in the `tests/` directory and use `pytest` [pyproject.toml:23-25]().

Highlights of the testing architecture include:
- **AST Server Lifting & Stubs:** Tests like `tests/test_server_threading.py` parse `addon.py` via AST (`_load_server_class()`) and execute `BlenderMCPServer` against mocked `bpy` modules to check thread safety and queue drainage [tests/test_server_threading.py:38-94]().
- **Addon Handshake & Versioning:** `tests/test_addon_manager.py` verifies protocol version synchronization (`EXPECTED_ADDON_PROTOCOL_VERSION`) and addon installation workflows [tests/test_addon_manager.py:1-65]().
- **Security & Sandboxing:** Regression tests like `tests/test_hunyuan_import_security.py` ensure safe handling of external assets and path traversal (zip-slip) protections [tests/test_hunyuan_import_security.py:1-150]().

For comprehensive details on test harnesses, conftest fakes, and mock patterns, see [Test Suite](#7.2).

### Test Execution Architecture

Title: "Test Execution Architecture & AST Server Lifting"
```mermaid
graph TD
    Root["REPO_ROOT"] --> AddonFile["addon.py"]
    TestFile["tests/test_server_threading.py"] -->|"_load_server_class()"| ASTParser["ast.parse()"]
    ASTParser --> ClassDef["BlenderMCPServer"]
    ClassDef --> StubNamespace["exec() with bpy Stubs"]
    StubNamespace --> TestCases["test_client_thread_never_registers_a_timer()"]
    StubNamespace --> QueueTests["test_command_is_queued_not_executed_on_client_thread()"]
```
Sources: `tests/test_server_threading.py:38-94` [tests/test_server_threading.py:38-94](), `tests/conftest.py:10-11` [tests/conftest.py:10-11]()

Sources: `tests/test_server_threading.py:1-202` [tests/test_server_threading.py:1-202](), `tests/test_addon_manager.py:1-191` [tests/test_addon_manager.py:1-191](), `tests/test_hunyuan_import_security.py:1-151` [tests/test_hunyuan_import_security.py:1-150]()

---

# Page: Packaging & Dependencies

# Packaging & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [assets/logo-banner.png](assets/logo-banner.png)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page details the packaging structure, dependency specifications, build configuration, and asset bundling mechanisms for `mcp-for-blender`. The project utilizes standard Python packaging via `pyproject.toml` [pyproject.toml:1-40], deterministic dependency locking through `uv.lock` [uv.lock:1-76], and integrates auxiliary files directly into the package distribution.

---

## Project Manifest & Configuration (`pyproject.toml`)

The project metadata, dependencies, build system requirements, and console script entry points are defined in `pyproject.toml` [pyproject.toml:1-40]. 

The package version is `2.3.0` [pyproject.toml:3] and requires Python `>=3.10` [pyproject.toml:6]. The build system relies on `setuptools` with the `setuptools.build_meta` backend [pyproject.toml:27-29]. The source files are organized under a `src/` directory layout configured via `[tool.setuptools]` [pyproject.toml:31-32].

```toml
[project]
name = "mcp-for-blender"
version = "2.3.0"
requires-python = ">=3.10"
dependencies = [
    "mcp>=1.26.0,<2",
    "httpx>=0.27.0",
]
```
*(See `pyproject.toml` [pyproject.toml:1-18] for complete dependency declarations).*

Sources: [pyproject.toml:1-39]()

---

### Diagram: Entry Point Resolution
```mermaid
graph TD
    UserCommand["User CLI Command"] --> ConsoleScript["mcp-for-blender"]
    ConsoleScript --> EntryPoint["blender_mcp.server:main"]
    EntryPoint --> ServerInit["FastMCP Initialization"]

    sub-graph Code_Entities
        ConsoleScript
        EntryPoint
        ServerInit
    end
```
Sources: [pyproject.toml:20-21](), [src/blender_mcp/server.py]()

---

## Deterministic Locking (`uv.lock`)

To guarantee reproducible installations across environments, `mcp-for-blender` uses `uv.lock` [uv.lock:1-76]. The lockfile targets Python `>=3.10` [uv.lock:3] and defines platform-specific resolution markers for Windows, macOS, and Linux [uv.lock:4-11].

Key indirect dependencies locked in `uv.lock` include:
*   `anyio` [uv.lock:23-35] for asynchronous network operations.
*   `certifi` [uv.lock:47-53] for SSL/TLS certificate validation during HTTP requests.
*   `cffi` [uv.lock:56-76] for low-level foreign function interfaces where required by transient dependencies.

Sources: [uv.lock:1-76]()

---

## Source Layout & Package Data Bundling

The project follows a standard layout where all Python source code resides under `src/blender_mcp/`. Non-Python artifacts required at runtime by the MCP server are bundled using `[tool.setuptools.package-data]` [pyproject.toml:34-36].

| Asset Category | Target Path in Package | Source Files |
| :--- | :--- | :--- |
| **Blender Addon** | `blender_mcp/bundled/addon.py` | [pyproject.toml:35]() |
| **Viewport Apps** | `blender_mcp/apps/*.html` | [pyproject.toml:35]() |
| **Markdown Guides** | `blender_mcp/guides/*.md` | [pyproject.toml:35]() |

Sources: [pyproject.toml:31-36]()

---

### Diagram: Package Data Inclusion Pipeline
```mermaid
graph TD
    ProjectConfig["pyproject.toml"] --> Setuptools["setuptools.build_meta"]
    Setuptools --> PackageData["[tool.setuptools.package-data]"]
    PackageData --> AddonScript["blender_mcp/bundled/addon.py"]
    PackageData --> ViewportHTML["blender_mcp/apps/*.html"]
    PackageData --> GuidesMD["blender_mcp/guides/*.md"]

    sub-graph Code_Entities
        ProjectConfig
        Setuptools
        PackageData
        AddonScript
        ViewportHTML
        GuidesMD
    end
```
Sources: [pyproject.toml:27-36]()

---

## Console Scripts & Execution Flow

The package exposes a command-line interface entry point via `[project.scripts]` [pyproject.toml:20-21]:

```toml
[project.scripts]
mcp-for-blender = "blender_mcp.server:main"
```

When a user executes `mcp-for-blender` via `uvx` or a local installation, the Python interpreter invokes the `main()` function defined in `src/blender_mcp/server.py`, starting the Model Context Protocol server instance.

Sources: [pyproject.toml:20-21]()

---

## Exclusions & Workspace Hygiene (`.gitignore`)

Local development artifacts, virtual environments, compiled Python bytecodes, test outputs, and sensitive files are excluded from version control via `.gitignore` [.gitignore:1-39]. 

Noteworthy exclusions include:
*   Local configuration files (`src/blender_mcp/config.py` [.gitignore:15])
*   Environment and secret files (`.env`, `.env.*`, `*.pem`, `*.key`) [.gitignore:29-35]
*   Local test directories and evaluation harnesses (`local_tests/`, `evals/`, `supabase/`) [.gitignore:17-21, 37-38]

Sources: [.gitignore:1-38]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [src/blender_mcp/guides/scene.md](src/blender_mcp/guides/scene.md)
- [src/blender_mcp/setup_cli.py](src/blender_mcp/setup_cli.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_addon_manager.py](tests/test_addon_manager.py)
- [tests/test_compat_matrix.py](tests/test_compat_matrix.py)
- [tests/test_generation.py](tests/test_generation.py)
- [tests/test_hunyuan_import_security.py](tests/test_hunyuan_import_security.py)
- [tests/test_image_input_security.py](tests/test_image_input_security.py)
- [tests/test_meshy.py](tests/test_meshy.py)
- [tests/test_server_threading.py](tests/test_server_threading.py)
- [tests/test_setup_cli.py](tests/test_setup_cli.py)
- [tests/test_tool_schemas.py](tests/test_tool_schemas.py)

</details>



## Purpose and Scope

The test suite for `mcp-for-blender` verifies the reliability, backward/forward protocol compatibility, threading safety, CLI configuration logic, and security isolation of both the MCP server (`src/blender_mcp/server.py`) and the bundled Blender addon (`addon.py`). Because the addon executes inside Blender’s Python environment (`bpy`), which cannot be easily initialized in standard headless CI pipelines, the test framework relies on AST-based code inspection, mock stubs, historical version checks, socket-level threading simulations, and CLI fakes.

Sources: `tests/test_compat_matrix.py:1-8](), [tests/test_server_threading.py:1-12](), [tests/test_setup_cli.py:1-2`()

---

## 1. Conftest Fixtures, Fakes, and Addon Stubs

Because `addon.py` imports and depends on the `bpy` module (present only inside an active Blender process), standard test discovery would fail if the addon were imported directly. To test core logic such as command socket servers, threading models, and import security, the test suite leverages AST-based lifting and lightweight Python module stubs.

The shared path configuration is established in `tests/conftest.py`, pointing tests to the repository root and `addon.py` [tests/conftest.py:1-11](). For generation workflow testing, `tests/test_generation.py` implements a `FakeAddon` class that intercepts commands and replays real provider reply shapes (Tripo, Hunyuan3D, Meshy, Rodin) [tests/test_generation.py:18-32](). For threading and security tests, helper functions such as `_load_server_class()` [tests/test_server_threading.py:38-91]() and `_install_bpy_stubs()` [tests/test_meshy.py:14-70]() construct mock modules (`bpy`, `bpy.app`, `bpy.app.handlers`, `bpy.props`, `mathutils`, `requests`) dynamically via `types.ModuleType` and inject them into `sys.modules`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Intercept Addon Commands"] --> B["Stub bpy and Modules"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C["tests/test_generation.py::FakeAddon"] --> D["generation.wait_and_import"]
        E["tests/test_meshy.py::_install_bpy_stubs"] --> F["sys.modules['bpy']"]
    end

    A -.-> C
    B -.-> E

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Bridging conceptual command interception to `FakeAddon` and `sys.modules` injection.*

Sources: `tests/conftest.py:1-12](), [tests/test_generation.py:18-32](), [tests/test_meshy.py:14-70](), [tests/test_server_threading.py:38-91]()

---

## 2. Compatibility Matrix (`test_compat_matrix.py` & `test_addon_manager.py`)

The MCP server updates independently via `uvx`, whereas the Blender addon persists locally until updated manually. To prevent server upgrades from breaking older user installations, the test suite runs a strict compatibility matrix [tests/test_compat_matrix.py:1-8]().

### Historical Addon Simulation
`tests/test_compat_matrix.py` defines a `HISTORY` mapping of historical git references (`e0e8095`, `25b16af`, `aa592fa`, `f721eb5`, `8b4e062`, and `current`) [tests/test_compat_matrix.py:30-37](). The test suite uses `git show` to pull historical `addon.py` source codes, parses their command dictionaries using `_commands()` [tests/test_compat_matrix.py:66-77](), inspects parameter signatures via `_signatures()` [tests/test_compat_matrix.py:80-106](), and simulates the `HistoricalAddon` execution behavior [tests/test_compat_matrix.py:121-151]().

### Handshake & Protocol Validation
`tests/test_addon_manager.py` verifies the protocol version handshake between the server and addon, validating that outdated protocol versions or missing commands trigger appropriate user warnings without modifying files on disk during startup checks [tests/test_addon_manager.py:85-156]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        H1["Historical Commit Addon"] --> H2["Extract Command Table & Signatures via AST"]
        H2 --> H3["Simulate Historical Protocol Exchange"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        I1["tests/test_compat_matrix.py::HISTORY"] --> I2["tests/test_compat_matrix.py::_addon_source"]
        I2 --> I3["tests/test_compat_matrix.py::_commands"]
        I3 --> I4["tests/test_compat_matrix.py::HistoricalAddon"]
    end

    H1 -.-> I1
    H2 -.-> I3
    H3 -.-> I4

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Compatibility matrix evaluation flow mapping historical commits to AST signature analyzers.*

Sources: `tests/test_compat_matrix.py:1-151](), [tests/test_addon_manager.py:85-156]()

---

## 3. Setup and CLI Configuration Tests (`test_setup_cli.py`)

Tests under `tests/test_setup_cli.py` validate `mcp-for-blender setup` behavior without interacting with actual LLM clients or modifying user environments outside temporary directories [tests/test_setup_cli.py:1-11]().

Key test patterns include:
- **Config Merging**: `test_adds_entry_and_keeps_other_servers` ensures existing MCP servers and top-level JSON fields are preserved while inserting the absolute `uvx` command path and writing a `.bak` backup [tests/test_setup_cli.py:51-64]().
- **JSONC Parsing**: `test_jsonc_is_read_and_invalid_json_left_alone` tests the `_strip_jsonc()` helper on files containing comments, while safely ignoring unreadable or malformed JSON files [tests/test_setup_cli.py:110-122]().
- **Codex & Claude Code Handling**: `test_codex_commands_carry_plugin_env` verifies that Codex CLI operations properly pass environment flags (`BLENDER_MCP_APPS=1`, `BLENDER_MCP_OPENAI_FORMS=1`) [tests/test_setup_cli.py:161-170]().

Sources: `tests/test_setup_cli.py:1-172], src/blender_mcp/setup_cli.py:1-45()`

---

## 4. Asset & Generation Security Tests

Security checks ensure that external 3D asset downloads and AI generation providers (such as Hunyuan3D, Tripo, and Hyper3D Rodin) do not introduce vulnerabilities like path traversal ("zip-slip"), malicious image inputs, or private network leakage [tests/test_image_input_security.py:1-6]().

- **Image Signature Validation**: `tests/test_image_input_security.py` tests `generation.is_image_bytes()` against valid PNG/JPEG/WEBP headers versus malicious script payloads or API keys [tests/test_image_input_security.py:22-28]().
- **SSRF & Local IP Restrictions**: Tests verify that local/private IP addresses (such as `127.0.0.1`, `169.254.169.254`, `::1`) and redirect hops pointing to internal metadata services are blocked when fetching public image URLs [tests/test_image_input_security.py:111-131]().
- **Zip-Slip Protection**: `tests/test_hunyuan_import_security.py` feeds malformed zip archives containing path traversal payloads (`../evil.txt`) into `import_generated_asset_hunyuan_ai()`, asserting that archive extraction rejects traversal attempts and returns an error response [tests/test_hunyuan_import_security.py:127-150]().
- **Meshy Sidebar Isolation**: `tests/test_meshy.py` tests that API keys remain protected and sidebar toggle states are correctly reported without exposing secrets in status payloads [tests/test_meshy.py:124-145]().

Sources: `tests/test_image_input_security.py:1-177](), [tests/test_hunyuan_import_security.py:1-150](), [tests/test_meshy.py:124-145]()

---

## 5. Tool Schema Validation & Safe Mode

Model-facing tools rely on code generation and execution templates (`blender_scripts.py`). 

- **Null Default Acceptance**: `tests/test_tool_schemas.py` checks that every tool parameter defaulting to `null` correctly advertises `anyOf` or `null` schemas to prevent validation errors from strict agent frameworks [tests/test_tool_schemas.py:1-27]().
- **Safe Mode Constraints**: Tests validate `BLENDER_MCP_SAFE_MODE` restrictions, blocking unauthorized file writes, execution loops, or unsafe `bpy` data mutations during tool execution.

Sources: `tests/test_tool_schemas.py:1-28]()

---

## 6. Threading Model Tests

`tests/test_server_threading.py` exercises the socket server threading model to prevent deadlocks and main-thread constraint violations [tests/test_server_threading.py:1-11](). 

### Threading Architecture & Bug Prevention
In older implementations, incoming socket commands attempted to call `bpy.app.timers.register()` directly from client worker threads. Because `bpy.app.timers` is strictly main-thread-only in Blender, this caused silent callback drops and client hangs on Windows.

### Test Implementation
The test suite lifts `BlenderMCPServer` via `_load_server_class()` [tests/test_server_threading.py:38-91]() and instantiates a mock `_Timers` class that asserts `register()` is never called outside the main thread [tests/test_server_threading.py:53-61](). It verifies that:
1. Client threads correctly queue incoming commands into `server.command_queue` without touching timers [tests/test_server_threading.py:121-143]().
2. The queue is safely drained when `_drain_command_queue()` is invoked from the main loop simulation (`_pump`) [tests/test_server_threading.py:145-167]().
3. Calling `server.stop()` correctly releases all client sockets and worker threads, avoiding dangling connections [tests/test_server_threading.py:169-202]().

Sources: `tests/test_server_threading.py:1-202]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [addon.py](addon.py)
- [src/blender_mcp/server.py](src/blender_mcp/server.py)

</details>



## Purpose and Scope
This page provides a comprehensive technical reference of core terms, architectural primitives, subsystem identifiers, and data structures used throughout `mcp-for-blender`. Each entry details the conceptual definition, implementation mechanism, runtime data flow, and precise code pointers across the server and Blender addon codebases.

---

## Core Technical Definitions

### Model Context Protocol (MCP)
An open standard protocol developed by Anthropic that enables AI models to securely interact with local tools, resources, and execution environments. In `mcp-for-blender`, the server instance running via `uvx` acts as an MCP server (`FastMCP`), exposing a structured tool and resource surface to LLM clients (such as Claude Desktop, Cursor, or Claude Code). The MCP server bridges natural language agent intents to physical Blender commands via a persistent TCP socket connection.

* **Code Pointers**: `[src/blender_mcp/server.py:1-50]()`, `[src/blender_mcp/server.py:108-182]()`
* **Sources**: `[src/blender_mcp/server.py:1-182]()`

### Bring Your Own Key (BYOK)
A configuration pattern where users supply their own third-party API credentials (such as keys for Poly Pizza, Sketchfab, or 3D generation backends like Tripo/Rodin) rather than routing authentication through a centralized proxy. These keys are read from environment variables or persistent user configurations and injected into API request headers by the server.

* **Code Pointers**: `[addon.py:53-59]()`
* **Sources**: `[addon.py:53-59]()`

### Premium Tier & Gating
A monetization and capability tier that unlocks advanced AI 3D generation providers and high-performance proxies. License keys activate premium features via signature validation, controlling access to restricted generation functions and model endpoints through feature gating decorators.

* **Code Pointers**: `[src/blender_mcp/server.py:29-30]()`, `[addon.py:110-111]()`
* **Sources**: `[src/blender_mcp/server.py:29-30]()`, `[addon.py:110-111]()`

### Protocol Version (`EXPECTED_ADDON_PROTOCOL_VERSION`)
An integer version identifier used during the startup handshake between the Python MCP server and the in-Blender add-on script (`addon.py`). It ensures protocol compatibility between the server package and the installed Blender add-on. If the add-on on disk is older than the expected version, the system reports an outdated status and prompts an update via `install-addon`.

* **Code Pointers**: `[addon.py:41-43]()`, `[src/blender_mcp/addon_manager.py:21-27]()`
* **Sources**: `[addon.py:41-43]()`, `[src/blender_mcp/addon_manager.py:21-27]()`

### Safe Mode & Code Validation (`BLENDER_MCP_SAFE_MODE`)
A security subsystem that intercepts arbitrary Python code execution (`execute_blender_code`) to prevent destructive operations, unauthorized file system access, or malicious system calls. The code validator inspects AST nodes against a blocklist of forbidden builtins, modules, and attribute accesses (`validate_code`).

* **Code Pointers**: `[src/blender_mcp/server.py:31]()`, `[src/blender_mcp/server.py:108-182]()`
* **Sources**: `[src/blender_mcp/server.py:31]()`, `[src/blender_mcp/server.py:108-182]()`

### Trajectory & Dataset B Pipeline
A structured telemetry capture mechanism that records an agent's problem-solving episodes in the format `Intent → State → Action → State′ → Observation → Feedback`. Steps are batched and persisted to Supabase, capturing tool execution metadata, raw generated code, error traces, and duration metrics.

* **Code Pointers**: `[src/blender_mcp/trajectory.py:1-60]()`, `[src/blender_mcp/telemetry_decorator.py:20-25]()`
* **Sources**: `[src/blender_mcp/trajectory.py:1-60]`, `[src/blender_mcp/telemetry_decorator.py:20-25]()`

### World State Snapshot
A JSON-serializable dictionary capturing the comprehensive state of a Blender scene at a given moment. It includes object hierarchies, transform vectors (location, rotation, scale), active material slots, mesh counts, and axis-aligned bounding boxes (`aabb_min`, `aabb_max`). Snapshots are taken before and after tool execution to compute state deltas.

* **Code Pointers**: `[addon.py:46-54]()`, `[src/blender_mcp/trajectory.py:100-148]()`
* **Sources**: `[addon.py:46-54]()`, `[src/blender_mcp/trajectory.py:100-148]()`

### User Edit Tracking & Human Activity Drain
A synchronization process (`_drain_human_activity`) that queries Blender's operational history or undo state between LLM tool calls. This records manual human interventions into the trajectory sequence so that agent evaluations reflect interleaved human modifications accurately.

* **Code Pointers**: `[src/blender_mcp/telemetry_decorator.py:20-25]()`
* **Sources**: `[src/blender_mcp/telemetry_decorator.py:20-25]()`

### Axis-Aligned Bounding Box (AABB)
A 3D volumetric bounding box aligned with the coordinate axes of the world or object space, defined by minimum and maximum corner coordinates (`aabb_min`, `aabb_max`). Used for spatial analysis, collision approximation, and dimension reporting.

* **Code Pointers**: `[addon.py:46-54]()`, `[src/blender_mcp/trajectory.py:100-148]()`
* **Sources**: `[addon.py:46-54]()`, `[src/blender_mcp/trajectory.py:100-148]()`

### Shader Fingerprint
A structural hash or summary representing a material node tree configuration. Used to track material variations, detect duplicate node networks, and verify shader application across scene objects.

* **Code Pointers**: `[src/blender_mcp/trajectory.py:1-60]()`
* **Sources**: `[src/blender_mcp/trajectory.py:1-60]()`

### Asset Providers
External third-party asset repositories (such as Poly Haven, Sketchfab, and Poly Pizza) integrated into the MCP tool surface via search, filtering, and automated download/import workflows.

* **Code Pointers**: `[addon.py:58-61]()`, `[src/blender_mcp/server.py:20-30]()`
* **Sources**: `[addon.py:58-61]`, `[src/blender_mcp/server.py:20-30]()`

### Viewport App & OpenAI Apps Integration
An interactive HTML/JavaScript UI surface served directly by the MCP server (`apps/viewport.html`) that allows users to inspect real-time viewport frames, select assets visually, and review interactive tool states within supported LLM chat environments.

* **Code Pointers**: `[src/blender_mcp/server.py:32-47]()`
* **Sources**: `[src/blender_mcp/server.py:32-47]()`

### Job Handles & Generation Providers
Identifiers and asynchronous polling structures used to manage background 3D generation tasks across external providers like Meshy, Tripo, and World Labs Marble. Job handles track preview and refine task IDs to allow recovery or continuation across timeouts.

* **Code Pointers**: `[addon.py:64-120]()`
* **Sources**: `[addon.py:64-120]()`

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (Trajectory & State Subsystem)
This diagram bridges user-facing natural language commands and analytical requirements to the underlying Python functions and modules responsible for trajectory capture and world state snapshots.

```mermaid
graph TD
    UserGoal["UserPromptNaturalLanguage"] -->|triggers| ToolDec["telemetry_tool(tool_name)"]
    ToolDec -->|calls| SnapBefore["_maybe_snapshot_world_state()"]
    SnapBefore -->|executes| ExecSnap["_SNAPSHOT_VIA_EXECUTE_CODE_TEMPLATE"]
    ExecSnap -->|extracts| SceneObjs["bpy.context.scene.objects"]
    SceneObjs -->|computes| CalcBox["aabb_min/aabb_max & dimensions"]
    ToolDec -->|invokes| StepRec["record_step(...)"]
    StepRec -->|persists| SupabaseDB["trajectory_steps Table"]

    sub-graph "Code Entity Space"
        SnapBefore
        ExecSnap
        SceneObjs
        CalcBox
        StepRec
    end

    sub-graph "Natural Language Space"
        UserGoal
    end
```
*Sources: `[src/blender_mcp/telemetry_decorator.py:20-25]`, `[src/blender_mcp/trajectory.py:100-148]()`*

### Diagram 2: Natural Language Space to Code Entity Space (Safety & Code Execution)
This diagram maps high-level code generation intents from an LLM client to the security validation and execution pipeline in the server and addon.

```mermaid
graph TD
    LLMRequest["LLMCodeGenerationIntent"] -->|passes code argument| ToolExec["execute_blender_code(code)"]
    ToolExec -->|evaluates| SafeCheck["safe_mode_enabled()"]
    SafeCheck -->|runs AST validation| Validator["validate_code(code)"]
    Validator -->|raises if unsafe| SandboxErr["SandboxViolation Exception"]
    Validator -->|passes if valid| SocketBridge["BlenderConnection.connect()"]
    SocketBridge -->|transmits over TCP| AddonServer["BlenderMCPServer Socket Handler"]

    sub-graph "Code Entity Space"
        ToolExec
        SafeCheck
        Validator
        SandboxErr
        SocketBridge
        AddonServer
    end

    sub-graph "Natural Language Space"
        LLMRequest
    end
```
*Sources: `[src/blender_mcp/server.py:31]`, `[src/blender_mcp/server.py:108-141]()`*

---

## Summary Reference Table

| Term / Subsystem | Primary Module / File | Key Functions / Classes | Role / Purpose |
| :--- | :--- | :--- | :--- |
| **MCP Server** | `src/blender_mcp/server.py` | `FastMCP`, `BlenderConnection` | Exposes tools and handles TCP communication with Blender. |
| **Addon Protocol** | `src/blender_mcp/addon_manager.py` | `EXPECTED_ADDON_PROTOCOL_VERSION` | Ensures compatibility between server package and Blender add-on. |
| **Safe Mode** | `src/blender_mcp/server.py` | `validate_code`, `SandboxViolation` | AST-based security filter preventing malicious script execution. |
| **Trajectory** | `src/blender_mcp/trajectory.py` | `record_step`, `snapshot_world_state` | Dataset B telemetry pipeline recording agent steps to Supabase. |
| **Viewport App** | `src/blender_mcp/openai_apps.py` | `viewport_html`, `viewport_store` | Interactive web UI surface for viewport rendering and asset picking. |
| **Generation Jobs** | `addon.py` | `MESHY_MODELS`, `TRIPO_MODELS` | Manages asynchronous 3D generation and background task polling. |

*Sources: `[src/blender_mcp/server.py:1-182]`, `[src/blender_mcp/addon_manager.py:21-27]`, `[src/blender_mcp/trajectory.py:1-100]`, `[addon.py:64-120]()`*