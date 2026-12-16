# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [pyproject.toml](pyproject.toml)
- [src/wireshark_mcp/__init__.py](src/wireshark_mcp/__init__.py)
- [uv.lock](uv.lock)

</details>



Wireshark MCP is a Model Context Protocol (MCP) server that provides a structured, high-level interface for AI assistants to perform network packet analysis using the Wireshark toolsuite. It bridges the gap between natural language queries and the complex command-line arguments of `tshark` and its associated utilities [README.md:40-42]().

The system allows users to interact with `.pcap` files using plain English, which the AI translates into specific tool calls—such as extracting DNS queries or detecting beaconing behavior—backed by real-time execution of Wireshark binaries [README.md:44-48]().

### System Purpose and Scope

Wireshark MCP exists to:
1.  **Lower the barrier to entry** for packet analysis by automating the selection of display filters and field names [README.md:95-96]().
2.  **Standardize AI interactions** with network data through a curated catalog of 51 specialized tools [README.md:81-83]().
3.  **Optimize context usage** by providing a tiered "profile" system (Full, Analysis, Core) to manage the token overhead of tool definitions [README.md:103-109]().
4.  **Ensure safety** by explicitly annotating tools as read-only or destructive (file-writing), allowing clients to enforce permission boundaries [README.md:123-124]().

### System Architecture Overview

The codebase is organized into three primary layers: the **Transport/Server Layer** (handling MCP protocol communication), the **Application/Registry Layer** (managing tool logic and profiles), and the **Client/Binary Layer** (interfacing with the OS-level Wireshark suite).

#### Code-to-System Mapping: End-to-End Flow

The following diagram illustrates how a user request flows from an MCP Client through the Python codebase to the underlying system binaries.

**User Request Execution Flow**
```mermaid
graph TD
    subgraph "MCP Client Space"
        A["MCP Client (e.g., Claude Desktop)"]
    end

    subgraph "Python Application Layer"
        B["wireshark_mcp.server:main"] -- "Initializes" --> C["WiresharkMCP (FastMCP)"]
        C -- "Uses" --> D["ToolRegistry"]
        D -- "Dispatches to" --> E["WiresharkSuiteClient (TSharkClient)"]
    end

    subgraph "Binary Layer"
        E -- "Spawns Async Subprocess" --> F["tshark"]
        E -- "Optional" --> G["capinfos / editcap / mergecap"]
    end

    A -- "JSON-RPC (stdio/sse)" --> B
```
Sources: [src/wireshark_mcp/server.py:53-53](), [README.md:42-42](), [README.md:97-97]()

### Key Subsystems

#### 1. The TShark Client Layer
This layer provides an asynchronous Python wrapper around the Wireshark command-line interface. It uses a mixin-based architecture to organize functionality across packet extraction, statistics, and file operations.
*   **Core Entity:** `WiresharkSuiteClient` (often aliased as `TSharkClient`).
*   **Key Features:** Path sandboxing, binary allowlisting, and an LRU result cache to minimize redundant subprocess calls.
*   **Details:** For more information, see [Architecture Overview](#1.2).

#### 2. MCP Server and Application Layer
The server utilizes the `mcp` Python SDK to expose tools, resources, and prompts to AI models. It manages the "Tool Profile" system, which determines the subset of tools advertised to the client based on the environment and performance needs.
*   **Core Entity:** `WiresharkMCP` (subclass of `FastMCP`).
*   **Key Features:** Dynamic tool registration via `ToolRegistry`, output truncation via `WIRESHARK_MCP_MAX_RESULT_CHARS`, and profile-based filtering (`full`, `analysis`, `core`).
*   **Details:** For more information, see [Architecture Overview](#1.2).

#### 3. Tool Catalog
The system exposes 51 tools categorized by their analytical purpose. This includes a polymorphic `wireshark_analyze_protocol` tool that handles 20+ different protocols (e.g., TLS, MQTT, Modbus) through specialized internal handlers.
*   **Categories:** Entry/Workflow, Packet Analysis, Data Extraction, Statistics, Security/Anomaly, Protocol Analysis, Forensics, and File Ops.
*   **Details:** See the functional breakdown in [README.md:83-93]().

#### Code-to-System Mapping: Component Relationships

This diagram maps the high-level subsystems to the specific Python modules and classes that implement them.

**System Component Mapping**
```mermaid
graph LR
    subgraph "Server Entry"
        S1["wireshark_mcp.server"]
    end

    subgraph "Registry & Profiles"
        R1["ToolRegistry"]
        R2["wireshark_mcp.profiles"]
    end

    subgraph "Analysis Engine"
        T1["WiresharkSuiteClient"]
        T2["_packets.py"]
        T3["_stats.py"]
        T4["_anomaly.py"]
    end

    S1 --> R1
    R1 --> R2
    R1 --> T1
    T1 -- "Inherits" --> T2
    T1 -- "Inherits" --> T3
    T1 -- "Inherits" --> T4
```
Sources: [pyproject.toml:53-53](), [README.md:81-95]()

### Installation and Environment
Wireshark MCP requires Python 3.10+ and a working installation of Wireshark/tshark on the system `PATH` [README.md:54-54](). It includes a CLI for automated configuration of various MCP clients and a diagnostic "doctor" tool to verify the environment.

*   **Entrypoints:** `wireshark-mcp install`, `wireshark-mcp doctor`, and `wireshark-mcp serve` [README.md:58-63]().
*   **Details:** For installation steps and client configuration, see [Getting Started](#1.1).

### Further Reading
*   [Getting Started](#1.1) — Detailed installation and CLI usage.
*   [Architecture Overview](#1.2) — Deep dive into the internal class hierarchy and execution lifecycle.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.well-known/mcp/server.json](.well-known/mcp/server.json)
- [homebrew/Formula/wireshark-mcp.rb](homebrew/Formula/wireshark-mcp.rb)
- [homebrew/README.md](homebrew/README.md)
- [pyproject.toml](pyproject.toml)
- [scripts/demo_cli.sh](scripts/demo_cli.sh)
- [server.json](server.json)
- [src/wireshark_mcp/profiles.py](src/wireshark_mcp/profiles.py)
- [src/wireshark_mcp/server.py](src/wireshark_mcp/server.py)
- [tests/test_server.py](tests/test_server.py)

</details>



Wireshark MCP is a Model Context Protocol (MCP) server that provides a structured interface for AI assistants to perform network packet analysis using the Wireshark/tshark toolchain. This page covers the installation process, environment requirements, and the command-line interface (CLI) used to manage the server and its integrations.

## Environment Requirements

The system relies on a local installation of the Wireshark suite to execute packet analysis commands.

*   **Python**: Version 3.10 or higher is required [pyproject.toml:12-12]().
*   **Wireshark/tshark**: The `tshark` binary must be present in the system PATH. On macOS, this is typically provided via `brew install wireshark` [homebrew/Formula/wireshark-mcp.rb:21-21]().
*   **Operating Systems**: Supported on Linux, macOS, and Windows.
    *   **Windows Note**: The server specifically configures the `WindowsProactorEventLoopPolicy` to handle heavy subprocess workloads efficiently [src/wireshark_mcp/server.py:36-47]().

### Dependencies
The core functionality depends on the `mcp` Python SDK and `pyyaml` [pyproject.toml:30-33](). Optional enhancements include:
*   `geoip`: Requires `geoip2` for IP geolocation enrichment [pyproject.toml:36-36]().
*   `yara`: Requires `yara-python` for file signature and malware scanning [pyproject.toml:37-37]().

Sources: [pyproject.toml:12-45](), [src/wireshark_mcp/server.py:36-47](), [homebrew/Formula/wireshark-mcp.rb:17-22]()

---

## Installation

### Via PyPI
The package can be installed using standard Python package managers:
```bash
pip install wireshark-mcp
```
[pyproject.toml:5-7]()

### Via Homebrew (macOS)
A custom tap is available for macOS users which automatically handles the Wireshark dependency:
```bash
brew tap bx33661/wireshark-mcp
brew install wireshark-mcp
```
[homebrew/README.md:9-10]()

---

## CLI Entrypoints

The `wireshark-mcp` command serves as the primary entry point for all operations [pyproject.toml:52-53](). It uses a subcommand-based architecture managed in `server.py` [src/wireshark_mcp/server.py:161-237]().

### `serve`
Starts the MCP server. By default, it uses `stdio` transport, which is the standard for local LLM client integrations like Claude Desktop [src/wireshark_mcp/server.py:97-101]().

**Transport Options:**
*   `stdio`: Standard input/output (default).
*   `sse`: Server-Sent Events over HTTP. Requires `--host` and `--port` [src/wireshark_mcp/server.py:102-112]().
*   `streamable-http`: HTTP-based transport [src/wireshark_mcp/server.py:29-29]().

### `install`
Automatically detects and configures supported MCP clients (e.g., Claude Desktop, Cursor, VS Code) by writing the necessary JSON/TOML configuration files [src/wireshark_mcp/server.py:168-168](), [tests/test_server.py:65-65]().

### `doctor`
A diagnostic tool that verifies the environment. It checks for:
1.  Required binaries (`tshark`, `capinfos`, `mergecap`, etc.).
2.  Environment variables like `WIRESHARK_MCP_TSHARK_PATH`.
3.  Integration status with various LLM clients.

It supports `--format json` for machine-readable diagnostics [src/wireshark_mcp/server.py:170-170]().

### `config`
Generates and prints the configuration snippet required for manual client setup [src/wireshark_mcp/server.py:172-172]().

Sources: [src/wireshark_mcp/server.py:94-136](), [src/wireshark_mcp/server.py:161-240](), [tests/test_server.py:57-155]()

---

## Tool Profile System

To optimize performance and minimize "context noise" for the LLM, Wireshark MCP uses a profile system to control which tools are advertised to the client [src/wireshark_mcp/profiles.py:3-22]().

| Profile | Description | Excluded Tools |
| :--- | :--- | :--- |
| `full` | **Default**. Every tool available. | None |
| `analysis` | Optimized for reading existing pcaps. | `_CAPTURE` (live capture) and `_WRITERS` (file modification) |
| `core` | Minimal set for basic triage. | `_CAPTURE`, `_WRITERS`, and `_ADVANCED` (decryption, overrides) |

### Implementation Detail
Profiles are enforced by the `excluded_tools(profile)` function [src/wireshark_mcp/profiles.py:81-88](), which returns a `frozenset` of tool names to be suppressed during the registration phase in `_build_server` [src/wireshark_mcp/server.py:50-62]().

**Tool Group Definitions:**
*   `_CAPTURE`: `wireshark_capture`, `wireshark_list_interfaces` [src/wireshark_mcp/profiles.py:34-39]().
*   `_WRITERS`: Tools that modify files, such as `wireshark_merge_pcaps` or `wireshark_editcap_split` [src/wireshark_mcp/profiles.py:42-53]().
*   `_ADVANCED`: Complex tools like `wireshark_decrypt_tls` or `wireshark_decode_as` [src/wireshark_mcp/profiles.py:58-69]().

Sources: [src/wireshark_mcp/profiles.py:24-98](), [src/wireshark_mcp/server.py:49-62]()

---

## System Data Flow and Code Mapping

The following diagrams illustrate the relationship between the CLI entry points and the underlying code entities.

### CLI Command Dispatch
This diagram maps Natural Language CLI commands to the internal `argparse` routing and function calls in `server.py`.

```mermaid
graph TD
    subgraph "CLI Space"
        CMD_SERVE["wireshark-mcp serve"]
        CMD_INSTALL["wireshark-mcp install"]
        CMD_DOCTOR["wireshark-mcp doctor"]
    end

    subgraph "Code Entity Space (server.py)"
        PARSER["_build_parser()"]
        MAIN["main(args)"]
        BUILD["_build_server()"]
        RUN_INSTALL["wireshark_mcp.installer.run_install()"]
    end

    CMD_SERVE --> PARSER
    CMD_INSTALL --> PARSER
    CMD_DOCTOR --> PARSER

    PARSER --> MAIN
    
    MAIN -- "Subcommand: serve" --> BUILD
    MAIN -- "Subcommand: install/doctor" --> RUN_INSTALL
    
    BUILD --> MCP_APP["WiresharkMCP (mcp_app.py)"]
```
Sources: [src/wireshark_mcp/server.py:49-50](), [src/wireshark_mcp/server.py:160-161](), [src/wireshark_mcp/server.py:503-510]()

### Profile Filtering Logic
This diagram shows how the `ProfileName` selected at the CLI level translates into tool exclusion in the `ToolRegistry`.

```mermaid
graph TD
    subgraph "Configuration Space"
        PROF_ARG["--profile [full|analysis|core]"]
    end

    subgraph "Logic Space (profiles.py)"
        EXCL_FUNC["excluded_tools(profile)"]
        MAP_EXCL["_EXCLUSIONS mapping"]
    end

    subgraph "Registration Space (server.py)"
        BUILD_SRV["_build_server()"]
        APP_INIT["WiresharkMCP(excluded_tools=...)"]
        REG_TOOLS["ToolRegistry.register()"]
    end

    PROF_ARG --> EXCL_FUNC
    EXCL_FUNC --> MAP_EXCL
    MAP_EXCL --> BUILD_SRV
    BUILD_SRV --> APP_INIT
    APP_INIT --> REG_TOOLS
```
Sources: [src/wireshark_mcp/profiles.py:72-88](), [src/wireshark_mcp/server.py:49-62](), [src/wireshark_mcp/server.py:125-134]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wireshark-traffic-analysis/references/evidence-rubric.md](skills/wireshark-traffic-analysis/references/evidence-rubric.md)
- [skills/wireshark-traffic-analysis/references/playbooks.md](skills/wireshark-traffic-analysis/references/playbooks.md)
- [src/wireshark_mcp/__init__.py](src/wireshark_mcp/__init__.py)
- [src/wireshark_mcp/mcp_app.py](src/wireshark_mcp/mcp_app.py)
- [src/wireshark_mcp/server.py](src/wireshark_mcp/server.py)
- [src/wireshark_mcp/tools/registry.py](src/wireshark_mcp/tools/registry.py)
- [src/wireshark_mcp/tshark/client.py](src/wireshark_mcp/tshark/client.py)
- [tests/test_client.py](tests/test_client.py)
- [uv.lock](uv.lock)

</details>



This page describes the end-to-end technical structure of Wireshark MCP, detailing how Model Context Protocol (MCP) requests are transformed into packet analysis operations through a layered dependency hierarchy.

## System Hierarchy

The system is structured as a vertical stack where high-level AI-facing abstractions are decoupled from the low-level Wireshark CLI binaries.

### End-to-End Data Flow
1.  **MCP Transport Layer**: Receives JSON-RPC requests via `stdio` or `sse` [src/wireshark_mcp/server.py:29-29]().
2.  **WiresharkMCP (App Layer)**: A specialized `FastMCP` subclass that manages tool registration, profile-based filtering, and output character limits [src/wireshark_mcp/mcp_app.py:127-136]().
3.  **ToolRegistry**: Assembles the tool catalog from functional factories and provides a protocol-aware recommendation engine [src/wireshark_mcp/tools/registry.py:159-168]().
4.  **TSharkClient (Client Layer)**: An asynchronous wrapper (aliased from `WiresharkSuiteClient`) that composes multiple specialized mixins to interface with the Wireshark toolchain [src/wireshark_mcp/tshark/client.py:27-35]().
5.  **Wireshark Binaries**: The underlying C-based CLI tools (`tshark`, `capinfos`, `editcap`, etc.) that perform the actual packet dissection [src/wireshark_mcp/tshark/client.py:50-57]().

### Component Relationship Diagram
This diagram bridges the system concepts to the specific code entities implementing them.

```mermaid
graph TD
    subgraph "MCP Server Layer"
        A["WiresharkMCP (mcp_app.py)"] --> B["ToolRegistry (registry.py)"]
        A --> C["FastMCP (external)"]
    end

    subgraph "Tool Implementation"
        B --> D["Tool Factories (e.g., make_extract_tools)"]
        D --> E["Tool Functions (e.g., wireshark_get_packet_list)"]
    end

    subgraph "TShark Client Layer"
        E --> F["WiresharkSuiteClient (client.py)"]
        F --> G["Mixins (_stats.py, _packets.py, etc.)"]
        F --> H["ResultCache (cache.py)"]
    end

    subgraph "System Binaries"
        G --> I["tshark"]
        G --> J["capinfos"]
        G --> K["editcap/mergecap"]
    end
```
**Sources:** [src/wireshark_mcp/mcp_app.py:127-128](), [src/wireshark_mcp/tools/registry.py:168-190](), [src/wireshark_mcp/tshark/client.py:27-35](), [src/wireshark_mcp/server.py:65-86]()

---

## Application Layer: WiresharkMCP

The `WiresharkMCP` class extends `FastMCP` to provide specific guardrails required for LLM interactions.

*   **Output Schema Optimization**: It strips `title` keys from generated JSON schemas to reduce the token count of the `tools/list` payload [src/wireshark_mcp/mcp_app.py:65-75]().
*   **Result Ceiling**: Implements a hard character limit (default 8,000) on tool outputs via `cap_result_text` to prevent context window overflow [src/wireshark_mcp/mcp_app.py:78-124]().
*   **Profile Enforcement**: Filters the available tool surface based on the active profile (`full`, `analysis`, or `core`) during the `add_tool` lifecycle [src/wireshark_mcp/mcp_app.py:153-177]().

**Sources:** [src/wireshark_mcp/mcp_app.py:1-21](), [src/wireshark_mcp/mcp_app.py:127-180]()

---

## Tool Registration Lifecycle

The `ToolRegistry` is responsible for assembling the 50+ tools available to the server. Unlike standard MCP implementations, registration is centralized to ensure a stable, deterministic tool list.

### Registration Sequence
1.  **Factory Invocation**: `ToolRegistry.register()` calls multiple factories (e.g., `make_protocol_tools`, `make_security_tools`) [src/wireshark_mcp/tools/registry.py:170-190]().
2.  **Catalog Assembly**: Each factory returns `(name, function)` pairs which are stored in an internal `_catalog` [src/wireshark_mcp/tools/registry.py:192-194]().
3.  **Profile Filtering**: Tools are checked against `excluded_tools` defined by the server profile before being added to the MCP server [src/wireshark_mcp/tools/registry.py:198-202]().
4.  **Entry Point**: The `wireshark_open_file` tool acts as the gateway, using `PROTOCOL_TOOL_MAP` to recommend specific tools based on the capture's content [src/wireshark_mcp/tools/registry.py:46-156]().

**Sources:** [src/wireshark_mcp/tools/registry.py:1-7](), [src/wireshark_mcp/tools/registry.py:168-208]()

---

## Client Layer: TSharkClient

The `WiresharkSuiteClient` (exported as `TSharkClient`) is the engine of the system. It uses a **Mixin Architecture** to organize functionality while maintaining a single interface.

### Mixin Hierarchy
The client inherits from several specialized modules:
*   `ValidationMixin`: Path sandboxing and parameter sanitization [src/wireshark_mcp/tshark/client.py:28-28]().
*   `StatsMixin`: Protocol hierarchy, endpoints, and conversation stats [src/wireshark_mcp/tshark/client.py:30-30]().
*   `PacketsMixin`: Packet list, details, and byte extraction [src/wireshark_mcp/tshark/client.py:31-31]().
*   `SuiteOpsMixin`: Integration with `capinfos`, `editcap`, and `mergecap` [src/wireshark_mcp/tshark/client.py:33-33]().

### The Execution Lifecycle (`_run_command`)
Every tool execution follows this internal pipeline:
1.  **Binary Validation**: Checks if the binary is in the `_ALLOWED_BINARIES` list (e.g., `tshark`, `capinfos`) [src/wireshark_mcp/tshark/client.py:165-177]().
2.  **Cache Lookup**: Queries `ResultCache` using a key derived from the command and file metadata [src/wireshark_mcp/tshark/client.py:158-163]().
3.  **Subprocess Execution**: Uses `asyncio.create_subprocess_exec` with a 30-second timeout [src/wireshark_mcp/tshark/client.py:181-190]().
4.  **Pagination**: If successful, applies `_paginate` to the raw output before wrapping it in a success envelope [src/wireshark_mcp/tshark/client.py:116-139]().

### Code Entity Mapping: Execution Pipeline

```mermaid
sequenceDiagram
    participant R as ToolRegistry/Tool
    participant C as WiresharkSuiteClient
    participant V as ValidationMixin
    participant P as ResultCache
    participant S as asyncio.Subprocess

    R->>C: call tool method (e.g. get_packet_list)
    C->>V: _validate_file(pcap_path)
    V-->>C: success
    C->>P: get(pcap_path, cmd_args)
    alt Cache Hit
        P-->>C: cached_stdout
    else Cache Miss
        C->>S: create_subprocess_exec(*cmd)
        S-->>C: stdout, stderr, returncode
        C->>P: set(pcap_path, cmd_args, stdout)
    end
    C->>C: _paginate(stdout, limit, offset)
    C->>C: _ok(paginated_data, stderr)
    C-->>R: JSON Envelope {"success": true, "data": "..."}
```
**Sources:** [src/wireshark_mcp/tshark/client.py:73-86](), [src/wireshark_mcp/tshark/client.py:116-139](), [src/wireshark_mcp/tshark/client.py:141-205](), [tests/test_client.py:132-163]()

---

## Dependency Hierarchy

The project follows a strict dependency order to prevent circular imports and maintain clear boundaries.

| Layer | Responsibility | Key Files |
| :--- | :--- | :--- |
| **Transport** | JSON-RPC handling | `server.py` |
| **Application** | MCP Lifecycle & Guards | `mcp_app.py`, `profiles.py` |
| **Registry** | Tool Catalog & Discovery | `tools/registry.py` |
| **Logic** | Tool Implementations | `tools/extract.py`, `tools/security.py`, etc. |
| **Client** | CLI Orchestration | `tshark/client.py`, `tshark/_stats.py`, etc. |
| **Infrastructure** | Binary Resolution | `toolchain.py` |

**Sources:** [src/wireshark_mcp/server.py:65-86](), [src/wireshark_mcp/tshark/client.py:1-22](), [src/wireshark_mcp/tools/registry.py:170-190]()

---

# Page: TShark Client Layer

# TShark Client Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/tshark/__init__.py](src/wireshark_mcp/tshark/__init__.py)
- [src/wireshark_mcp/tshark/_capability.py](src/wireshark_mcp/tshark/_capability.py)
- [src/wireshark_mcp/tshark/_capture.py](src/wireshark_mcp/tshark/_capture.py)
- [src/wireshark_mcp/tshark/_validation.py](src/wireshark_mcp/tshark/_validation.py)
- [src/wireshark_mcp/tshark/client.py](src/wireshark_mcp/tshark/client.py)
- [tests/test_client.py](tests/test_client.py)

</details>



The `tshark/` package provides a high-level, asynchronous Python interface to the Wireshark CLI suite. Rather than exposing raw subprocess calls, it implements a robust execution engine that handles security sandboxing, binary resolution, result caching, and output pagination.

The core of this layer is the `WiresharkSuiteClient` (aliased as `TSharkClient`), which is constructed using a mixin architecture to organize functionality across different Wireshark binaries like `tshark`, `capinfos`, `mergecap`, and `editcap`.

### System Architecture

The client layer bridges the gap between high-level Python requests and the underlying C-based Wireshark toolchain.

**TShark Client Code-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Packet Analysis Request"]
        B["File Transformation"]
        C["Live Capture"]
    end

    subgraph "Code Entity Space (src/wireshark_mcp/tshark/)"
        D["WiresharkSuiteClient"]
        E["_run_command()"]
        F["ResultCache"]
        G["ValidationMixin"]
    end

    subgraph "External Binaries"
        H["tshark"]
        I["editcap / mergecap"]
        J["dumpcap"]
    end

    A --> D
    B --> D
    C --> D
    D --> G
    G -- "Validates" --> E
    E -- "Checks" --> F
    E -- "Executes" --> H
    E -- "Executes" --> I
    E -- "Executes" --> J
```
Sources: [src/wireshark_mcp/tshark/client.py:27-35](), [src/wireshark_mcp/tshark/client.py:141-148]()

---

### WiresharkSuiteClient and Command Execution

The `WiresharkSuiteClient` acts as the primary orchestrator. It manages the lifecycle of a command execution, including binary path resolution via environment variables and an internal allowlist to prevent arbitrary command execution.

Key features include:
*   **Binary Allowlist**: Only specific Wireshark tools (e.g., `tshark`, `capinfos`) are permitted for execution [src/wireshark_mcp/tshark/client.py:42-42]().
*   **Path Sandboxing**: If configured, the client restricts file access to a specific list of directories to ensure security [src/wireshark_mcp/tshark/client.py:67-70]().
*   **Canonical Envelope**: All results are wrapped in a JSON envelope containing `success`, `data`, and `stderr` fields, preventing consumers from misinterpreting raw tool output [src/wireshark_mcp/tshark/client.py:73-85]().

For details, see [WiresharkSuiteClient and Command Execution](#2.1).

Sources: [src/wireshark_mcp/tshark/client.py:45-71](), [src/wireshark_mcp/tshark/client.py:141-180]()

---

### Mixin Architecture

The client is composed of several specialized mixins. This design keeps the codebase modular, where each mixin corresponds to a specific functional group of the Wireshark suite.

| Mixin | File | Responsibility |
| :--- | :--- | :--- |
| `PacketsMixin` | `_packets.py` | Packet list, details, and hex bytes extraction. |
| `StatsMixin` | `_stats.py` | Protocol hierarchy, endpoints, and conversation stats. |
| `ExtractionMixin` | `_extraction.py` | Field extraction and object exporting (HTTP/SMB). |
| `SuiteOpsMixin` | `_suite_ops.py` | File manipulation (merge, edit, split). |
| `CaptureMixin` | `_capture.py` | Interface listing and live packet capture. |
| `CapabilityMixin` | `_capability.py` | Tool resolution and version checking. |
| `ValidationMixin` | `_validation.py` | Sandbox enforcement and protocol whitelisting. |

For details, see [Mixin Modules: Packets, Stats, Extraction, and Suite Ops](#2.2).

Sources: [src/wireshark_mcp/tshark/client.py:27-35](), [src/wireshark_mcp/tshark/_capture.py:10-11](), [src/wireshark_mcp/tshark/_validation.py:12-13]()

---

### Result Cache

To improve performance during interactive analysis (especially with LLMs that may request the same data multiple times), the client implements an LRU (Least Recently Used) `ResultCache`.

The cache logic is decoupled from pagination. The full output of a command is cached based on a key derived from the file path, its metadata (mtime/size), and the specific CLI arguments used [src/wireshark_mcp/tshark/client.py:158-163](). This ensures that changing an offset or limit for a UI view does not trigger a re-execution of a heavy `tshark` process.

For details, see [Result Cache](#2.3).

**Cache Interaction Flow**
```mermaid
sequenceDiagram
    participant C as WiresharkSuiteClient
    participant RC as ResultCache
    participant P as Subprocess (tshark)

    C->>RC: get(pcap_file, cmd_args)
    alt Cache Hit
        RC-->>C: Return full_stdout
    else Cache Miss
        C->>P: execute(cmd_args)
        P-->>C: raw_output
        C->>RC: set(pcap_file, cmd_args, raw_output)
    end
    C->>C: _paginate(output, limit, offset)
    C-->>C: return _ok(paginated_text)
```
Sources: [src/wireshark_mcp/tshark/client.py:149-164](), [src/wireshark_mcp/tshark/client.py:116-139]()

---

# Page: WiresharkSuiteClient and Command Execution

# WiresharkSuiteClient and Command Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/tshark/_typing.py](src/wireshark_mcp/tshark/_typing.py)
- [src/wireshark_mcp/tshark/client.py](src/wireshark_mcp/tshark/client.py)
- [tests/test_client.py](tests/test_client.py)

</details>



The `WiresharkSuiteClient` (aliased as `TSharkClient`) is the central engine of the `wireshark-mcp` package. It acts as a production-grade asynchronous wrapper around the Wireshark CLI toolchain, providing a unified interface for executing commands across multiple binaries while enforcing security, validation, and performance optimizations.

### Purpose and Scope
The client is designed to bridge the gap between high-level Pythonic tool calls and the raw CLI execution of `tshark`, `capinfos`, `mergecap`, `editcap`, `dumpcap`, and `text2pcap`. It handles the complexities of subprocess management, binary path resolution, path sandboxing, and output formatting.

---

### Initialization and Path Resolution

Upon instantiation, `WiresharkSuiteClient` resolves the absolute paths for all required Wireshark binaries. It prioritizes environment variables (defined in `WIRESHARK_TOOL_ENV_VARS`) before falling back to system defaults.

**Binary Path Hierarchy:**
1.  **Environment Variables**: `WIRESHARK_MCP_TSHARK_PATH`, `WIRESHARK_MCP_CAPINFOS_PATH`, etc. [src/wireshark_mcp/tshark/client.py:43-43](), [tests/test_client.py:93-108]()
2.  **System Path**: The client attempts to resolve names like `tshark` or `mergecap` using standard system resolution. [src/wireshark_mcp/tshark/client.py:50-57]()

**Code Entity Mapping: Initialization**

| System Name | Code Entity | Role |
| :--- | :--- | :--- |
| Client Alias | `TSharkClient` | Convenient alias for `WiresharkSuiteClient`. [src/wireshark_mcp/tshark/client.py:301-301]() |
| Binary Registry | `_tool_paths` | Internal dictionary mapping tool names to resolved filesystem paths. [src/wireshark_mcp/tshark/client.py:50-57]() |
| Result Cache | `_cache` | An instance of `ResultCache` for memoizing CLI output. [src/wireshark_mcp/tshark/client.py:65-65]() |
| Path Sandbox | `_allowed_dirs` | A list of `Path` objects defining the restricted execution boundary. [src/wireshark_mcp/tshark/client.py:67-70]() |

**Sources:** [src/wireshark_mcp/tshark/client.py:45-71](), [tests/test_client.py:93-108]()

---

### Security: Binary Allowlist and Path Sandbox

To prevent arbitrary command execution, the client implements two primary security layers:

#### 1. Binary Allowlist
The client maintains a strict allowlist of executable names derived from `WIRESHARK_TOOL_ORDER`. Any attempt to run a command not in this list results in a `SecurityError`. This list includes Windows-specific `.exe` variants and is checked case-insensitively for Windows paths. [src/wireshark_mcp/tshark/client.py:42-42](), [src/wireshark_mcp/tshark/client.py:166-177]()

#### 2. Path Sandbox
If `allowed_dirs` is provided during initialization, the client enforces a sandbox. All input files (`-r`) and output files (`-w`) must reside within these resolved directories. The client uses `Path.resolve()` to prevent directory traversal attacks (e.g., `../../etc/passwd`). [src/wireshark_mcp/tshark/client.py:68-70](), [tests/test_client.py:50-80]()

**Sources:** [src/wireshark_mcp/tshark/client.py:166-177](), [tests/test_client.py:50-80]()

---

### The `_run_command` Lifecycle

The `_run_command` method is the core execution pipeline. It coordinates caching, validation, execution, and pagination.

**Execution Flow: `_run_command`**

```mermaid
sequenceDiagram
    participant C as Caller
    participant WSC as WiresharkSuiteClient
    participant RC as ResultCache
    participant P as Subprocess (asyncio)

    C->>WSC: _run_command(cmd, limit, offset, timeout)
    WSC->>WSC: Extract pcap_file from "-r"
    WSC->>RC: get(pcap_file, cmd)
    alt Cache Hit
        RC-->>WSC: cached_stdout
        WSC->>WSC: _paginate(cached_stdout)
        WSC-->>C: _ok(paginated_text)
    else Cache Miss
        WSC->>WSC: _get_binary_name(cmd[0])
        WSC->>WSC: Validate binary in _ALLOWED_BINARIES
        WSC->>P: create_subprocess_exec(*cmd)
        P-->>WSC: stdout, stderr, returncode
        WSC->>WSC: _output_paths(cmd)
        WSC->>RC: invalidate(written_paths)
        WSC->>RC: set(pcap_file, cmd, stdout)
        WSC->>WSC: _paginate(stdout)
        WSC-->>C: _ok(paginated_text, stderr)
    end
```

**Sources:** [src/wireshark_mcp/tshark/client.py:141-218]()

---

### Canonical Success/Error Envelope

Every tool execution returns a JSON-encoded string, ensuring that consumers (like LLMs or MCP servers) receive a consistent structure. This prevents raw CLI output from being mistaken for application errors.

#### Success Envelope
Includes the `data` (stdout) and optional `stderr` for diagnostics.
```json
{
  "success": true,
  "data": "... raw tshark output ...",
  "stderr": "tshark: Warning: ..."
}
```
[src/wireshark_mcp/tshark/client.py:72-85]()

#### Error Envelope
Standardizes errors across different failure modes (e.g., `SecurityError`, `FileNotFound`, `TimeoutError`).
```json
{
  "success": false,
  "error": {
    "type": "FileNotFound",
    "message": "File not found: /path/to/missing.pcap",
    "details": "..."
  }
}
```
[src/wireshark_mcp/tshark/client.py:202-211](), [tests/test_client.py:136-140]()

**Sources:** [src/wireshark_mcp/tshark/client.py:72-105](), [tests/test_client.py:164-180]()

---

### Timeout and Pagination Handling

#### Timeout Handling
Commands are wrapped in `asyncio.wait_for`. If a command exceeds the `timeout` (default 30s), the process is terminated and a `TimeoutError` envelope is returned. [src/wireshark_mcp/tshark/client.py:192-200]()

#### Pagination
Pagination is applied **after** caching. This allows the client to store the full result of an expensive `tshark` operation while only returning a specific window (defined by `limit_lines` and `offset_lines`) to the caller. If output is truncated, a footer is appended with the next offset. [src/wireshark_mcp/tshark/client.py:116-139]()

**Pagination Logic:**
1.  **Cache Retrieval**: Get full output.
2.  **Offset**: Slice `lines[offset_lines:]`.
3.  **Limit**: Slice `lines[:limit_lines]`.
4.  **Footer**: If `truncated`, append `[Showing X/Y lines. Next: offset=Z]`.

**Sources:** [src/wireshark_mcp/tshark/client.py:116-139](), [src/wireshark_mcp/tshark/client.py:162-163]()

---

# Page: Mixin Modules: Packets, Stats, Extraction, and Suite Ops

# Mixin Modules: Packets, Stats, Extraction, and Suite Ops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/tshark/__init__.py](src/wireshark_mcp/tshark/__init__.py)
- [src/wireshark_mcp/tshark/_capability.py](src/wireshark_mcp/tshark/_capability.py)
- [src/wireshark_mcp/tshark/_capture.py](src/wireshark_mcp/tshark/_capture.py)
- [src/wireshark_mcp/tshark/_extraction.py](src/wireshark_mcp/tshark/_extraction.py)
- [src/wireshark_mcp/tshark/_packets.py](src/wireshark_mcp/tshark/_packets.py)
- [src/wireshark_mcp/tshark/_stats.py](src/wireshark_mcp/tshark/_stats.py)
- [src/wireshark_mcp/tshark/_suite_ops.py](src/wireshark_mcp/tshark/_suite_ops.py)
- [src/wireshark_mcp/tshark/_validation.py](src/wireshark_mcp/tshark/_validation.py)

</details>



This section covers the specialized mixin classes that compose the `WiresharkSuiteClient` (also known as `TSharkClient`). The architecture utilizes Python's multiple inheritance to decompose the massive feature set of the Wireshark toolchain into logical, maintainable modules. Each mixin interfaces with specific `tshark` flags or auxiliary binaries (like `editcap` or `mergecap`) while relying on a shared `_run_command` lifecycle.

## Architectural Composition

The `WiresharkSuiteClient` aggregates these mixins to provide a unified async API. All mixins inherit from `_ClientProtocol` to ensure access to shared internal methods like `_run_command`, `_validate_file`, and `_unwrap`.

### Code Entity Relationship Diagram

The following diagram maps the logical subsystems to their implementation classes and the specific CLI binaries they wrap.

"TSharkClient Composition"
```mermaid
graph TD
    subgraph "Mixin Classes"
        A["PacketsMixin"]
        B["StatsMixin"]
        C["ExtractionMixin"]
        D["SuiteOpsMixin"]
        E["CaptureMixin"]
        F["ValidationMixin"]
        G["CapabilityMixin"]
    end

    subgraph "Unified Client"
        H["WiresharkSuiteClient (TSharkClient)"]
    end

    subgraph "External Binaries"
        I["tshark"]
        J["capinfos"]
        K["mergecap"]
        L["editcap"]
        M["dumpcap"]
    end

    A & B & C & D & E & F & G --> H
    A -- "-T json/fields" --> I
    B -- "-z stats" --> I
    C -- "--export-objects" --> I
    D -- "metadata" --> J
    D -- "merge" --> K
    D -- "manipulation" --> L
    E -- "live capture" --> M
```
Sources: [src/wireshark_mcp/tshark/client.py:1-20](), [src/wireshark_mcp/tshark/_typing.py:1-15]()

---

## PacketsMixin (`_packets.py`)

The `PacketsMixin` handles primary packet inspection and data retrieval. It focuses on converting raw pcap data into structured JSON or summary lists.

### Key Functions
- `read_packets_json`: Executes `tshark -T json`. It supports `limit` and `offset` for pagination [src/wireshark_mcp/tshark/_packets.py:13-45]().
- `get_packet_list`: Generates a summary view similar to the Wireshark GUI's top pane using `tshark -T fields`. It uses a default set of columns (Time, Source, Destination, etc.) unless `custom_columns` are provided [src/wireshark_mcp/tshark/_packets.py:47-82]().
- `get_packet_details`: Fetches full protocol tree details for a specific frame using `tshark -Y frame.number == X -T json`. It can filter for specific layers using the `-j` flag [src/wireshark_mcp/tshark/_packets.py:84-109]().
- `get_packet_bytes`: Provides a hex/ASCII dump of a packet using the `-x` flag [src/wireshark_mcp/tshark/_packets.py:111-126]().

**TShark Flags Used:** `-r`, `-T json`, `-T fields`, `-e`, `-Y`, `-x`, `-E header=y`, `-E separator=/t`.

Sources: [src/wireshark_mcp/tshark/_packets.py:10-127]()

---

## StatsMixin (`_stats.py`)

The `StatsMixin` leverages the `tshark -z` reporting engine to generate high-level statistics and hierarchy reports.

### Implementation Details
Most functions in this mixin follow a pattern of validating the file and then executing a `-q -z` (quiet mode, statistics) command.

| Function | TShark Statistic Flag (`-z`) | Description |
| :--- | :--- | :--- |
| `get_protocol_stats` | `io,phs` | Protocol Hierarchy Statistics [src/wireshark_mcp/tshark/_stats.py:13-19](). |
| `get_endpoints` | `endpoints,type` | List of network endpoints (IP, TCP, etc.) [src/wireshark_mcp/tshark/_stats.py:21-31](). |
| `get_conversations` | `conv,type` | List of session conversations [src/wireshark_mcp/tshark/_stats.py:33-43](). |
| `get_io_graph` | `io,stat,interval` | Throughput/IO graph data [src/wireshark_mcp/tshark/_stats.py:45-60](). |
| `get_expert_info` | `expert` | Wireshark Expert Info (errors, warnings) [src/wireshark_mcp/tshark/_stats.py:79-85](). |
| `get_flow_graph` | `flow,type,network` | Sequence/Flow diagrams [src/wireshark_mcp/tshark/_stats.py:87-99](). |

Sources: [src/wireshark_mcp/tshark/_stats.py:10-137]()

---

## ExtractionMixin (`_extraction.py`)

The `ExtractionMixin` provides tools for deep data recovery, including field extraction, object exporting, and stream following.

### Data Flow: Follow Stream
The `follow_stream` method implements a multi-step process to provide a searchable, paginated view of a TCP/UDP/TLS stream.

"Follow Stream Data Flow"
```mermaid
sequenceDiagram
    participant LLM as MCP Tool Call
    participant EM as ExtractionMixin
    participant TS as TShark Binary

    LLM->>EM: follow_stream(pcap, index, proto)
    EM->>EM: _validate_file()
    EM->>EM: _validate_protocol()
    EM->>TS: tshark -r pcap -q -z "follow,proto,mode,index"
    TS-->>EM: Raw Stream Text
    EM->>EM: _unwrap() result
    EM->>EM: filter search_content (optional)
    EM->>EM: apply offset_lines & limit_lines
    EM-->>LLM: Paginated Stream Content
```
Sources: [src/wireshark_mcp/tshark/_extraction.py:101-160]()

### Other Key Tools
- `extract_fields`: High-speed extraction of specific protocol fields into CSV/TSV format [src/wireshark_mcp/tshark/_extraction.py:14-36]().
- `export_objects`: Extracts files (DICOM, HTTP, IMF, SMB, TFTP) from the capture into a directory [src/wireshark_mcp/tshark/_extraction.py:38-60]().
- `decrypt_ssl`: Configures `-o tls.keylog_file` to allow analysis of encrypted traffic [src/wireshark_mcp/tshark/_extraction.py:162-182]().

Sources: [src/wireshark_mcp/tshark/_extraction.py:11-182]()

---

## SuiteOpsMixin (`_suite_ops.py`)

The `SuiteOpsMixin` extends functionality beyond `tshark` by wrapping auxiliary binaries in the Wireshark suite.

### Binary Tool Mapping
This mixin uses `_require_tool` and `_get_checked_tool_path` from `CapabilityMixin` to ensure binaries exist before execution.

- **`capinfos`**: Used in `get_file_info` to retrieve pcap metadata (start time, duration, packet count) [src/wireshark_mcp/tshark/_suite_ops.py:14-25]().
- **`mergecap`**: Used in `merge_pcap_files` to combine multiple files into one [src/wireshark_mcp/tshark/_suite_ops.py:27-44]().
- **`editcap`**:
    - `editcap_trim`: Trims by time window (`-A`, `-B`) [src/wireshark_mcp/tshark/_suite_ops.py:46-73]().
    - `editcap_split`: Splits by packet count (`-c`) or time interval (`-i`) [src/wireshark_mcp/tshark/_suite_ops.py:75-113]().
    - `editcap_deduplicate`: Removes duplicate packets within a window (`-D`) [src/wireshark_mcp/tshark/_suite_ops.py:133-149]().
- **`text2pcap`**: Used in `text2pcap_import` to convert hex dumps back into pcap files [src/wireshark_mcp/tshark/_suite_ops.py:185-200]().

Sources: [src/wireshark_mcp/tshark/_suite_ops.py:11-200](), [src/wireshark_mcp/tshark/_capability.py:82-106]()

---

## CaptureMixin (`_capture.py`)

The `CaptureMixin` provides live traffic capabilities. It dynamically selects the best available backend (typically `dumpcap` or `tshark`) using `_select_capture_backend_path`.

- `list_interfaces`: Executes `backend -D` to list available capture interfaces [src/wireshark_mcp/tshark/_capture.py:13-16]().
- `capture_packets`: Executes the backend with flags for duration (`-a duration:X`), packet count (`-c`), and ring buffers (`-b`). It enforces output path validation via `_validate_output_path` [src/wireshark_mcp/tshark/_capture.py:18-47]().

Sources: [src/wireshark_mcp/tshark/_capture.py:10-48](), [src/wireshark_mcp/tshark/_capability.py:46-56]()

---

# Page: Result Cache

# Result Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/tshark/cache.py](src/wireshark_mcp/tshark/cache.py)
- [src/wireshark_mcp/tshark/client.py](src/wireshark_mcp/tshark/client.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_client.py](tests/test_client.py)

</details>



The `ResultCache` is an in-memory Least Recently Used (LRU) caching layer designed to optimize repeated `tshark` command executions. It ensures that computationally expensive packet analysis results are reused when the underlying capture file has not changed, while maintaining strict consistency through identity-based cache keys and write-invalidation.

## Cache Key Construction

The system uses a multi-factor identity check to ensure that a cached result is only returned if the file context and command parameters are identical to the original execution.

The `ResultCache._make_key` method generates a SHA-256 hash based on the following components:
1.  **Resolved File Path**: The absolute path to the PCAP file [src/wireshark_mcp/tshark/cache.py:42]().
2.  **File MTime**: The modification time in nanoseconds (`st_mtime_ns`) [src/wireshark_mcp/tshark/cache.py:46]().
3.  **File Size**: The size of the file in bytes [src/wireshark_mcp/tshark/cache.py:46]().
4.  **Command Arguments**: The full list of command-line arguments joined by null bytes [src/wireshark_mcp/tshark/cache.py:50-51]().

If a file is modified (e.g., via `editcap`), its `mtime` or `size` will change, resulting in a cache miss even if the command remains the same [tests/test_cache.py:90-97]().

**Sources:** [src/wireshark_mcp/tshark/cache.py:39-53](), [tests/test_cache.py:90-97]()

## Implementation and Data Flow

The `ResultCache` is initialized within the `WiresharkSuiteClient` [src/wireshark_mcp/tshark/client.py:65](). It manages an `OrderedDict` to maintain LRU ordering and a secondary mapping of keys to file paths for targeted invalidation [src/wireshark_mcp/tshark/cache.py:29-31]().

### Command Execution Flow
The following diagram illustrates how `_run_command` interacts with the cache and pagination:

**TShark Command Cache Logic**
```mermaid
sequenceDiagram
    participant C as WiresharkSuiteClient
    participant RC as ResultCache
    participant TS as TShark Binary

    C->>C: _run_command(cmd, limit, offset)
    alt is read command (-r in cmd)
        C->>RC: get(pcap_file, cmd)
        RC-->>C: Cached Result / None
    end

    alt Cache Miss
        C->>TS: execute subprocess
        TS-->>C: raw_stdout
        C->>RC: put(pcap_file, cmd, raw_stdout)
    else Cache Hit
        Note over C: Use cached data
    end

    C->>C: _paginate(data, limit, offset)
    C-->>C: return _ok(paginated_data)
```
**Sources:** [src/wireshark_mcp/tshark/client.py:141-163](), [src/wireshark_mcp/tshark/cache.py:54-75]()

## Eviction Policies

The cache implements three distinct eviction mechanisms to manage memory pressure:

| Policy | Default Value | Description |
| :--- | :--- | :--- |
| **TTL (Time-To-Live)** | 300 seconds | Entries older than 5 minutes are considered stale and evicted on access [src/wireshark_mcp/tshark/cache.py:17, 68-71](). |
| **Max Entries** | 128 | If the number of entries exceeds this limit, the least recently used entry is removed [src/wireshark_mcp/tshark/cache.py:15, 97-98](). |
| **Max Bytes** | 50 MB | If the total size of cached strings (in bytes) exceeds this limit, oldest entries are evicted until space is available [src/wireshark_mcp/tshark/cache.py:16, 94-95](). |

Additionally, any single result larger than 25% of the `max_bytes` limit (default 12.5 MB) is never cached to prevent a single large output from flushing the entire cache [src/wireshark_mcp/tshark/cache.py:86-87]().

**Sources:** [src/wireshark_mcp/tshark/cache.py:15-17](), [src/wireshark_mcp/tshark/cache.py:86-98]()

## Invalidation Strategies

Consistency is maintained through two primary invalidation triggers:

1.  **Passive Invalidation**: Detected via the cache key. If a file is modified on disk, `_make_key` generates a new hash, effectively orphaning the old entry [src/wireshark_mcp/tshark/cache.py:45-52]().
2.  **Active Invalidation**: When the client executes a command that writes to a file (using the `-w` flag), it calls `invalidate_file` for that specific path [src/wireshark_mcp/tshark/client.py:107-113, 209-211](). This removes all cached results associated with that file across all command variants [src/wireshark_mcp/tshark/cache.py:104-117]().

**Sources:** [src/wireshark_mcp/tshark/client.py:107-113](), [src/wireshark_mcp/tshark/client.py:209-211](), [src/wireshark_mcp/tshark/cache.py:104-117]()

## Post-Cache Pagination

A critical design choice in Wireshark-MCP is that **pagination is applied after the cache**. 

*   The cache stores the **full** output of a `tshark` command [src/wireshark_mcp/tshark/client.py:155-157]().
*   The `_paginate` function slices the result based on `limit_lines` and `offset_lines` [src/wireshark_mcp/tshark/client.py:116-139]().

This allows an LLM or user to request different "pages" (offsets) of the same packet list without triggering new `tshark` processes, as the underlying full result remains in memory.

**Cache to Entity Mapping**
```mermaid
classDiagram
    class WiresharkSuiteClient {
        +ResultCache _cache
        +_run_command(cmd, limit, offset)
        +_paginate(output, limit, offset)
    }
    class ResultCache {
        -OrderedDict _cache
        -dict _key_paths
        +get(pcap_file, cmd)
        +put(pcap_file, cmd, result)
        +invalidate_file(pcap_file)
        -_make_key(pcap_file, cmd)
    }
    WiresharkSuiteClient *-- ResultCache : manages
```
**Sources:** [src/wireshark_mcp/tshark/client.py:27-65](), [src/wireshark_mcp/tshark/cache.py:20-38]()

---

# Page: MCP Server and Application Layer

# MCP Server and Application Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.well-known/mcp/server.json](.well-known/mcp/server.json)
- [server.json](server.json)
- [skills/wireshark-traffic-analysis/references/evidence-rubric.md](skills/wireshark-traffic-analysis/references/evidence-rubric.md)
- [skills/wireshark-traffic-analysis/references/playbooks.md](skills/wireshark-traffic-analysis/references/playbooks.md)
- [src/wireshark_mcp/mcp_app.py](src/wireshark_mcp/mcp_app.py)
- [src/wireshark_mcp/server.py](src/wireshark_mcp/server.py)
- [tests/test_server.py](tests/test_server.py)

</details>



The **MCP Server and Application Layer** serves as the orchestration point for the Wireshark-MCP system. It is responsible for initializing the Model Context Protocol (MCP) server, managing the tool registration pipeline, and enforcing operational constraints like tool profiles and result size ceilings. By subclassing `FastMCP` into `WiresharkMCP`, the application ensures a stable and compact tool surface optimized for LLM context windows.

## WiresharkMCP Application Class

The `WiresharkMCP` class [src/wireshark_mcp/mcp_app.py:127-136]() extends the base `FastMCP` implementation to address specific needs of packet analysis workflows. It acts as a "choke point" for two critical optimizations:

1.  **Schema Compaction**: It overrides `add_tool` [src/wireshark_mcp/mcp_app.py:153-175]() to strip auto-generated `title` fields from JSON schemas using `strip_schema_titles` [src/wireshark_mcp/mcp_app.py:65-76](). This reduces the prompt prefix size sent to the LLM.
2.  **Result Ceiling**: It enforces a hard character limit on tool outputs via `cap_result_text` [src/wireshark_mcp/mcp_app.py:78-124](). This prevents massive packet captures from exhausting the LLM's context window. The limit is configurable via the `WIRESHARK_MCP_MAX_RESULT_CHARS` environment variable [src/wireshark_mcp/mcp_app.py:43-46]().

### Application Flow
The server lifecycle is managed in `server.py`, which configures the event loop for subprocess-heavy workloads (particularly on Windows) [src/wireshark_mcp/server.py:36-47]() and builds the server instance.

**WiresharkMCP Initialization & Tool Registry**
```mermaid
graph TD
    subgraph "Application Bootstrap"
        A["server.main()"] --> B["_build_server()"]
        B --> C["WiresharkMCP Instance"]
        B --> D["WiresharkSuiteClient"]
    end

    subgraph "Registration Pipeline"
        C --> E["ToolRegistry(mcp, client)"]
        E --> F["registry.register()"]
        F --> G["Register Tool Categories"]
        G --> G1["register_capture_tools"]
        G --> G2["register_stats_tools"]
        G --> G3["register_extract_tools"]
    end

    subgraph "MCP Interface"
        C --> H["register_resources()"]
        C --> I["register_prompts()"]
    end
```
Sources: [src/wireshark_mcp/server.py:49-91](), [src/wireshark_mcp/mcp_app.py:127-141](), [src/wireshark_mcp/server.py:36-47]()

## Transport and Execution

The server supports multiple MCP transport modes to accommodate different client environments [src/wireshark_mcp/server.py:29-29]():
*   **stdio**: The default transport for local CLI-based clients like Claude Desktop.
*   **sse**: Server-Sent Events for web-based or remote integrations.
*   **streamable-http**: An optimized HTTP transport.

The execution environment can be restricted using `WIRESHARK_MCP_ALLOWED_DIRS` [src/wireshark_mcp/server.py:52-53](), which provides a filesystem sandbox for the `WiresharkSuiteClient`.

| Component | Responsibility | Source |
| :--- | :--- | :--- |
| `WiresharkMCP` | Subclass of `FastMCP`; manages tool surface and output limits. | [src/wireshark_mcp/mcp_app.py:127-136]() |
| `_build_server` | Factory function that wires together the client, app, and registry. | [src/wireshark_mcp/server.py:49-91]() |
| `ToolRegistry` | Orchestrates the fixed-order registration of all analysis tools. | [src/wireshark_mcp/server.py:78-79]() |
| `cap_result_text` | Logic to truncate JSON envelopes without breaking syntax. | [src/wireshark_mcp/mcp_app.py:78-124]() |

Sources: [src/wireshark_mcp/server.py:29-30](), [src/wireshark_mcp/server.py:49-63](), [src/wireshark_mcp/mcp_app.py:127-141]()

## Subsystem Overview

The server layer is divided into three functional areas, detailed in the following child pages:

### Tool Profiles and Annotations
Profiles (`full`, `analysis`, `core`) control which tools are advertised to the LLM [src/wireshark_mcp/server.py:125-134](). This system uses `excluded_tools` to physically prevent the registration of dangerous or irrelevant tools (like live capture) in restricted environments.
For details, see [Tool Profiles and Annotations](#3.1).

### Resources and Prompts
Resources provide static reference material (e.g., `wireshark://capabilities`), while Prompts offer pre-defined analysis workflows (e.g., `security_audit`, `incident_response`) [src/wireshark_mcp/server.py:85-86](). These guide the LLM in using the tool catalog effectively.
For details, see [Resources and Prompts](#3.2).

### Tool Registry and Protocol Recommendations
The `ToolRegistry` ensures that tool registration order is deterministic to maintain client cache stability [src/wireshark_mcp/mcp_app.py:14-17](). It also manages the `wireshark_open_file` entry-point, which uses a recommendation engine to suggest specific tools based on the protocols detected in a file [src/wireshark_mcp/server.py:81-82]().
For details, see [Tool Registry and Protocol Recommendations](#3.3).

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL1["'Analysis Profile'"]
        NL2["'Result Truncation'"]
        NL3["'Tool List'"]
        NL4["'Protocol Guide'"]
    end

    subgraph "Code Entities"
        CE1["excluded_tools(profile)"]
        CE2["cap_result_text()"]
        CE3["ToolRegistry.register()"]
        CE4["register_resources()"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
    NL4 -.-> CE4
```
Sources: [src/wireshark_mcp/server.py:61-61](), [src/wireshark_mcp/mcp_app.py:78-78](), [src/wireshark_mcp/server.py:79-79](), [src/wireshark_mcp/server.py:85-85]()

---

# Page: Tool Profiles and Annotations

# Tool Profiles and Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/profiles.py](src/wireshark_mcp/profiles.py)
- [src/wireshark_mcp/tool_annotations.py](src/wireshark_mcp/tool_annotations.py)
- [tests/test_concurrency.py](tests/test_concurrency.py)
- [tests/test_profiles.py](tests/test_profiles.py)
- [tests/test_public_tool_surface.py](tests/test_public_tool_surface.py)
- [tests/test_token_budget.py](tests/test_token_budget.py)

</details>



The Wireshark MCP server manages a large surface area of over 50 tools. To optimize model performance and ensure safety, the system uses **Tool Profiles** to prune the advertised toolset and **Annotations** to signal the side effects of each tool to the MCP client.

## Tool Profiles

Every tool registered with the MCP server consumes "prefix bytes" in the LLM's context window and competes for attention during tool selection [src/wireshark_mcp/profiles.py:3-6](). Tool profiles allow users to restrict the available tools to only those necessary for their specific task, reducing the likelihood of hallucination or incorrect tool selection.

### Profile Definitions
The system defines three standard profiles in `src/wireshark_mcp/profiles.py`. Membership in these profiles is explicitly enumerated rather than inferred to ensure the advertised surface is stable and byte-identical across restarts [src/wireshark_mcp/profiles.py:12-16]().

| Profile | Description | Excluded Categories |
| :--- | :--- | :--- |
| `full` | The default profile. Exposes every registered tool [src/wireshark_mcp/profiles.py:30-73](). | None |
| `analysis` | Designed for post-capture analysis. Removes tools that require capture privileges or write to disk [src/wireshark_mcp/profiles.py:74-74](). | `_CAPTURE`, `_WRITERS` |
| `core` | A minimal set for high-level triage. Further removes advanced low-level tools [src/wireshark_mcp/profiles.py:75-75](). | `_CAPTURE`, `_WRITERS`, `_ADVANCED` |

### Profile Membership Groups
Tools are grouped into functional sets to define these profiles:
*   **`_CAPTURE`**: Live capture and interface enumeration (e.g., `wireshark_capture`, `wireshark_list_interfaces`) [src/wireshark_mcp/profiles.py:34-39]().
*   **`_WRITERS`**: Tools that create or modify files (e.g., `wireshark_merge_pcaps`, `wireshark_editcap_trim`) [src/wireshark_mcp/profiles.py:42-53]().
*   **`_ADVANCED`**: Low-level views and dissection overrides (e.g., `wireshark_decode_as`, `wireshark_get_packet_bytes`) [src/wireshark_mcp/profiles.py:58-69]().

### The Guidance Invariant
A core constraint of the profile system is that **no profile may "strand" the guidance** [src/wireshark_mcp/profiles.py:17-21](). If a shipped prompt, resource, or the `PROTOCOL_TOOL_MAP` recommends a tool, that tool must exist in every profile. This is enforced by `tests/test_profiles.py` [tests/test_profiles.py:72-80]().

**Sources:** [src/wireshark_mcp/profiles.py:1-98](), [tests/test_profiles.py:1-143]()

---

## Tool Annotations

Annotations provide hints to MCP clients (like Claude Desktop) about whether a tool call is safe to execute automatically or requires user confirmation.

### Read/Write Safety
The system uses an explicit allowlist, `WRITE_TOOLS`, to identify destructive tools [src/wireshark_mcp/tool_annotations.py:20-34]().
*   **`readOnlyHint`**: Set to `True` for any tool not in `WRITE_TOOLS`. This prevents clients from prompting the user for the ~40+ read-only analysis tools [src/wireshark_mcp/tool_annotations.py:5-6, 54]().
*   **`destructiveHint`**: Set to `True` for tools in `WRITE_TOOLS`. This triggers a confirmation dialog in most MCP clients [src/wireshark_mcp/tool_annotations.py:55]().
*   **`openWorldHint`**: Applied specifically to `wireshark_capture` because it observes network interfaces outside the provided capture files [src/wireshark_mcp/tool_annotations.py:41-42, 56]().

### Guarding the Surface
To prevent developers from accidentally adding a "writing" tool without marking it destructive, the system uses `OUTPUT_PATH_PARAMS` [src/wireshark_mcp/tool_annotations.py:39-39](). A guard test in the test suite scans all tool signatures; if a tool has a parameter named `output_file`, `output_prefix`, or `dest_dir` but is not in the `WRITE_TOOLS` list, the test fails [src/wireshark_mcp/tool_annotations.py:10-12]().

**Sources:** [src/wireshark_mcp/tool_annotations.py:1-58]()

---

## Implementation and Data Flow

The `WiresharkMCP` application class integrates these systems during the tool registration lifecycle.

### Tool Registration Flow
When `ToolRegistry.register()` is called, it iterates through tool factory functions. For each tool, it checks the `excluded_tools` list derived from the active profile. If a tool is excluded, it is never registered with the `FastMCP` instance and remains uncallable [tests/test_profiles.py:106-111]().

**Tool Lifecycle and Profile Filtering**
```mermaid
graph TD
    subgraph "Initialization Space"
        CLI["CLI --profile"] -- "Sets ProfileName" --> APP["WiresharkMCP Class"]
        APP -- "excluded_tools(name)" --> REG["ToolRegistry"]
    end

    subgraph "Registration Space"
        REG -- "Iterate Tools" --> FILTER{"Is Tool Excluded?"}
        FILTER -- "Yes" --> DISCARD["Skip Registration"]
        FILTER -- "No" --> ANNOTATE["annotations_for(tool_name)"]
        ANNOTATE -- "Apply readOnlyHint" --> MCP_REG["mcp.tool() Registration"]
    end

    subgraph "MCP Client Space"
        MCP_REG -- "list_tools()" --> CLIENT["MCP Client (Claude/Cursor)"]
        CLIENT -- "View readOnlyHint" --> UI["Auto-approve or Prompt"]
    end
```
**Sources:** [src/wireshark_mcp/mcp_app.py](), [src/wireshark_mcp/profiles.py:81-88](), [src/wireshark_mcp/tool_annotations.py:45-57](), [tests/test_profiles.py:113-122]()

---

## Output Controls and Constraints

In addition to visibility and safety hints, the server enforces limits on the data returned by tools to maintain performance and context window health.

### Result Ceiling
The environment variable `WIRESHARK_MCP_MAX_RESULT_CHARS` defines the maximum size of a tool's output string. This ceiling prevents a single `tshark` command from flooding the LLM with megabytes of packet data, which would lead to context exhaustion or slow response times.

### Character Budgets
The system also enforces internal constraints on the size of the tool definitions themselves to ensure the "system prompt" remains small:
*   **Total Docstring Budget**: All tool docstrings combined must stay under 5,200 characters (~1,300 tokens) [tests/test_token_budget.py:11, 46]().
*   **Single Docstring Budget**: No individual tool docstring may exceed 300 characters [tests/test_token_budget.py:12, 53]().

**Constraint Enforcement Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        TB["test_token_budget.py"]
        PS["test_public_tool_surface.py"]
        TA["tool_annotations.py"]
    end

    subgraph "System Constraints"
        MAX_DOC["MAX_TOTAL_CHARS (5200)"]
        MAX_SURFACE["MAX_TOOL_COUNT (51)"]
        WRITE_LIST["WRITE_TOOLS List"]
    end

    TB -- "validates" --> MAX_DOC
    PS -- "enforces" --> MAX_SURFACE
    TA -- "defines" --> WRITE_LIST

    MAX_DOC --> LLM_CONTEXT["LLM Context Window"]
    MAX_SURFACE --> LLM_ATTENTION["Model Selection Accuracy"]
    WRITE_LIST --> USER_SAFETY["User Confirmation Prompts"]
```
**Sources:** [tests/test_token_budget.py:1-60](), [tests/test_public_tool_surface.py:71-101](), [src/wireshark_mcp/tool_annotations.py:20-34]()

---

# Page: Resources and Prompts

# Resources and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/wireshark_mcp/prompts.py](src/wireshark_mcp/prompts.py)
- [src/wireshark_mcp/resources.py](src/wireshark_mcp/resources.py)
- [tests/test_prompt_cache.py](tests/test_prompt_cache.py)
- [tests/test_prompts_resources.py](tests/test_prompts_resources.py)
- [tests/test_prompts_v14.py](tests/test_prompts_v14.py)

</details>



This section describes the static reference data (Resources) and expert workflow templates (Prompts) exposed by the Wireshark MCP server to Large Language Models. These entities provide the "knowledge base" and "playbooks" that allow an LLM to effectively use the underlying packet analysis tools.

## MCP Resources

Resources in Wireshark MCP serve as machine-readable reference materials. They are registered via the `register_resources` function [src/wireshark_mcp/resources.py:197-198]() and exposed under the `wireshark://` URI scheme.

### Resource Catalog

| URI | Purpose | Content Type |
|:---|:---|:---|
| `wireshark://guide/usage` | Orchestration guidance and tool sequencing recommendations. | Markdown |
| `wireshark://capabilities` | Dynamic JSON report of available binaries and capture backends. | JSON |
| `wireshark://reference/display-filters` | Cheatsheet for Wireshark display filter syntax and operators. | Markdown |
| `wireshark://reference/protocol-fields` | Mapping of common protocols to their searchable field names. | Markdown |

### Implementation Detail: Capabilities Resource
The `wireshark://capabilities` resource provides the LLM with a runtime view of the environment. It utilizes the `TSharkClient` to check for binary availability (e.g., `tshark`, `capinfos`, `dumpcap`) [src/wireshark_mcp/resources.py:217-226](). This allows the model to gracefully degrade if specific forensic tools are missing from the host system [tests/test_prompts_resources.py:56-65]().

### Implementation Detail: Usage Guide
The `wireshark://guide/usage` resource [src/wireshark_mcp/resources.py:157-194]() explicitly instructs the LLM on the preferred analysis order, such as starting with `wireshark_open_file` for context before attempting deep packet inspection [src/wireshark_mcp/resources.py:162-169]().

**Sources:** [src/wireshark_mcp/resources.py:12-228](), [tests/test_prompts_resources.py:44-65]()

---

## MCP Prompts

Prompts are expert-authored templates that guide the LLM through complex investigation workflows. They are registered using the `@mcp.prompt()` decorator within the `register_prompts` function [src/wireshark_mcp/prompts.py:10-13]().

### Registered Analysis Workflows

| Prompt Name | Primary Objective | Key Tools Used |
|:---|:---|:---|
| `security_audit` | Comprehensive risk assessment. | `wireshark_extract_credentials`, `wireshark_detect_port_scan` |
| `incident_response` | SOC-style triage and IOC extraction. | `wireshark_stats_endpoints`, `wireshark_follow_stream` |
| `performance_analysis` | Network health and bottleneck identification. | `wireshark_analyze_tcp_health`, `wireshark_stats_io_graph` |
| `traffic_overview` | Quick summary of communication pairs. | `wireshark_stats_protocol_hierarchy`, `wireshark_stats_conversations` |
| `analyze_with_hypothesis` | Scientific method-driven investigation. | User-defined hypothesis + `wireshark_open_file` |
| `investigate_alert` | Targeted investigation of a specific IOC. | `wireshark_search_packets` |

### Data Flow: Prompt Rendering
When a client requests a prompt, the `FastMCP` prompt manager renders the template string, injecting user-provided arguments like `pcap_file` or `hypothesis` [src/wireshark_mcp/prompts.py:153-160]().

**Sources:** [src/wireshark_mcp/prompts.py:10-153](), [tests/test_prompts_v14.py:14-95]()

---

## Architectural Mapping

The following diagrams illustrate how the natural language concepts in Prompts and Resources map to the underlying Python implementation and the MCP protocol.

### Resource and Prompt Registration Logic
This diagram shows how `mcp_app.py` initializes the high-level interfaces using the registration modules.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Guide["'wireshark://guide/usage'"]
        Audit["'security_audit' Prompt"]
    end

    subgraph "Code Entity Space"
        App["WiresharkMCP (mcp_app.py)"]
        RegRes["register_resources() (resources.py)"]
        RegPrompts["register_prompts() (prompts.py)"]
        TSClient["TSharkClient (tshark/client.py)"]
    end

    App -->|"calls"| RegRes
    App -->|"calls"| RegPrompts
    RegRes -->|"queries"| TSClient
    RegRes -.->|"exposes"| Guide
    RegPrompts -.->|"exposes"| Audit
```
**Sources:** [src/wireshark_mcp/mcp_app.py:20-40](), [src/wireshark_mcp/resources.py:197-228](), [src/wireshark_mcp/prompts.py:10-13]()

### Prompt Execution Data Flow
This diagram tracks the transformation of a user request into a rendered expert workflow.

```mermaid
sequenceDiagram
    participant User as "MCP Client (Claude/Cursor)"
    participant PM as "mcp._prompt_manager"
    participant PDef as "prompts.py:security_audit"

    User->>PM: render_prompt("security_audit", {"pcap_file": "demo.pcap"})
    PM->>PDef: execute function with args
    PDef-->>PM: return f-string with injected "demo.pcap"
    PM-->>User: List[PromptMessage] (Markdown text)
```
**Sources:** [src/wireshark_mcp/prompts.py:13-53](), [tests/test_prompts_resources.py:32-42]()

---

## Prompt Detail: Hypothesis-Driven Analysis
The `analyze_with_hypothesis` prompt [src/wireshark_mcp/prompts.py:153]() implements a structured scientific method for network forensics. It forces the LLM to follow a specific loop:
1. **Reconnaissance**: Initial file inspection.
2. **Formulation**: Define a testable hypothesis if one wasn't provided [src/wireshark_mcp/prompts.py:155-159]().
3. **Testing**: Use specific tools (e.g., `wireshark_search_packets`) to find evidence.
4. **Refinement**: Update the hypothesis based on findings.

**Sources:** [src/wireshark_mcp/prompts.py:153-160](), [tests/test_prompts_v14.py:23-52]()

## Resource Detail: Display Filter Cheatsheet
The `DISPLAY_FILTER_CHEATSHEET` [src/wireshark_mcp/resources.py:14-97]() is a static string containing categorized filters. It is critical for LLM performance because it provides the exact syntax for:
*   **Comparison Operators**: `==`, `contains`, `matches` [src/wireshark_mcp/resources.py:17-27]().
*   **Protocol Filters**: `http`, `dns`, `tls` [src/wireshark_mcp/resources.py:37-48]().
*   **TCP Analysis**: `tcp.analysis.retransmission`, `tcp.flags.syn` [src/wireshark_mcp/resources.py:75-81]().

**Sources:** [src/wireshark_mcp/resources.py:14-97](), [tests/test_prompts_resources.py:44-54]()

---

# Page: Tool Registry and Protocol Recommendations

# Tool Registry and Protocol Recommendations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/tools/registry.py](src/wireshark_mcp/tools/registry.py)
- [tests/test_registry.py](tests/test_registry.py)

</details>



The `ToolRegistry` is the central orchestration point for assembling the Wireshark MCP tool catalog. It manages the lifecycle of tool registration and provides a recommendation engine that guides LLMs toward relevant analysis tools based on the protocol hierarchy detected within a capture file.

## Tool Catalog Assembly

The tool catalog is static and assembled once at startup [src/wireshark_mcp/tools/registry.py:1-7](). The `ToolRegistry.register()` method coordinates this by invoking a series of "factory functions" from across the `tools/` directory.

### Tool Registration Lifecycle

1.  **Factory Invocation**: `ToolRegistry.register()` iterates through a list of `ToolFactory` functions [src/wireshark_mcp/tools/registry.py:180-190]().
2.  **Catalog Population**: Each factory returns a list of `(name, function)` tuples, which are stored in the internal `_catalog` dictionary [src/wireshark_mcp/tools/registry.py:192-194]().
3.  **MCP Binding**: The registry calls `FastMCP.add_tool()` for each item in the catalog, unless the tool name is explicitly excluded by the active profile [src/wireshark_mcp/tools/registry.py:197-203]().

### Registry Assembly Flow
The following diagram illustrates how the `ToolRegistry` bridges the specialized tool modules to the `FastMCP` application instance.

"Tool Registration and Catalog Assembly"
```mermaid
graph TD
    subgraph "Factory Modules"
        FA["make_extract_tools"]
        FB["make_protocol_tools"]
        FC["make_security_tools"]
        FD["make_anomaly_tools"]
    end

    subgraph "ToolRegistry Entity"
        TR["ToolRegistry.register()"]
        CAT["_catalog: dict[str, Any]"]
    end

    subgraph "MCP Application"
        APP["FastMCP Instance"]
        EXCL["excluded_tools list"]
    end

    FA & FB & FC & FD -->|returns list of tuples| TR
    TR -->|stores| CAT
    CAT -->|iterates| FILTER{"Is name in excluded_tools?"}
    FILTER -->|No| APP
    APP -->|add_tool()| MCP_REG["MCP Tool Surface"]
```
Sources: [src/wireshark_mcp/tools/registry.py:159-203](), [src/wireshark_mcp/tools/registry.py:22-22]()

## Protocol Recommendation Engine

The recommendation engine is designed to solve the "discovery problem" for LLMs. Instead of an agent blindly guessing which of the 50+ tools to use, `wireshark_open_file` provides a tailored list of suggested commands.

### The PROTOCOL_TOOL_MAP
The `PROTOCOL_TOOL_MAP` is a dictionary mapping protocol short-names (as seen in TShark's protocol hierarchy output) to a list of `Recommendation` objects [src/wireshark_mcp/tools/registry.py:46-156]().

*   **Recommendation Object**: Encapsulates a tool name and an optional protocol argument [src/wireshark_mcp/tools/registry.py:25-30]().
*   **Argument Injection**: For tools like `wireshark_analyze_protocol`, the recommendation includes the specific enum value (e.g., `tls_handshakes`) required for that protocol [src/wireshark_mcp/tools/registry.py:58-58]().

### Protocol Hierarchy Parsing
The `parse_protocol_hierarchy` function uses regular expressions to extract protocol names from TShark's `-z phs` (Protocol Hierarchy Statistics) output [src/wireshark_mcp/tools/registry.py:265-273]().

| Feature | Implementation |
| :--- | :--- |
| **Input** | Raw string output from `tshark -z phs` [src/wireshark_mcp/tools/registry.py:265]() |
| **Regex** | `r"^\s*([a-zA-Z0-9_-]+)"` [src/wireshark_mcp/tools/registry.py:270]() |
| **Output** | A `set` of unique protocol strings [src/wireshark_mcp/tools/registry.py:273]() |

Sources: [src/wireshark_mcp/tools/registry.py:25-36](), [src/wireshark_mcp/tools/registry.py:46-156](), [src/wireshark_mcp/tools/registry.py:265-273]()

## wireshark_open_file Logic

The `wireshark_open_file` tool serves as the primary entry point for any analysis session. It performs three critical tasks in sequence:

1.  **File Validation**: Calls `get_file_info` to ensure the file exists and is a valid capture [src/wireshark_mcp/tools/registry.py:236-239]().
2.  **Protocol Discovery**: Executes `get_protocol_stats` and passes the result to `parse_protocol_hierarchy` [src/wireshark_mcp/tools/registry.py:241-244]().
3.  **Recommendation Generation**: Maps the discovered protocols through `PROTOCOL_TOOL_MAP` to generate a "Recommended Tools" section in the response [src/wireshark_mcp/tools/registry.py:246-253]().

### Data Flow: Capture to Recommendation
This diagram tracks how raw TShark output is transformed into actionable tool suggestions for the LLM.

"Natural Language Space to Code Entity Space: Recommendation Flow"
```mermaid
sequenceDiagram
    participant LLM as "LLM / Agent"
    participant OF as "wireshark_open_file"
    participant TS as "TSharkClient"
    participant PH as "parse_protocol_hierarchy"
    participant TR as "ToolRegistry"

    LLM->>OF: call(pcap_file="data.pcap")
    OF->>TS: get_protocol_stats("data.pcap")
    TS-->>OF: "eth\n  ip\n    tcp\n      http"
    OF->>PH: extract protocols from string
    PH-->>OF: {"eth", "ip", "tcp", "http"}
    OF->>TR: recommended_tools_for_protocols({"http", ...})
    Note over TR: Look up in PROTOCOL_TOOL_MAP
    TR-->>OF: ["wireshark_extract_http_requests", "wireshark_export_objects"]
    OF-->>LLM: Success Response + "Recommended Tools: ..."
```
Sources: [src/wireshark_mcp/tools/registry.py:231-262](), [tests/test_registry.py:137-163]()

## Key Implementation Details

### Recommendation Rendering
The `Recommendation.render()` method ensures that the LLM receives a copy-pasteable function call string. If a protocol argument is required, it formats it as a keyword argument: `tool_name(protocol="value")` [src/wireshark_mcp/tools/registry.py:31-35]().

### Registry Validation
During the recommendation process, the `ToolRegistry` validates that every tool suggested in the `PROTOCOL_TOOL_MAP` actually exists in the `_catalog`. This prevents the engine from recommending tools that were excluded by the active profile [src/wireshark_mcp/tools/registry.py:218-223]().

### Summary of Key Functions

| Function | Role |
| :--- | :--- |
| `register_open_file_tool` | Defines and binds the `wireshark_open_file` MCP tool [src/wireshark_mcp/tools/registry.py:231](). |
| `ToolRegistry.recommended_tools_for_protocols` | Filtered lookup of tools based on a set of protocol strings [src/wireshark_mcp/tools/registry.py:211](). |
| `parse_protocol_hierarchy` | Regex-based parser for TShark's protocol tree output [src/wireshark_mcp/tools/registry.py:265](). |
| `normalize_tool_result` | Wraps raw tool output in a standard JSON envelope [src/wireshark_mcp/tools/registry.py:17-17](). |

Sources: [src/wireshark_mcp/tools/registry.py:31-35](), [src/wireshark_mcp/tools/registry.py:211-229](), [src/wireshark_mcp/tools/registry.py:231-262](), [src/wireshark_mcp/tools/registry.py:265-273]()

---

# Page: Tool Catalog

# Tool Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [src/wireshark_mcp/tools/__init__.py](src/wireshark_mcp/tools/__init__.py)
- [src/wireshark_mcp/tools/formatting.py](src/wireshark_mcp/tools/formatting.py)
- [src/wireshark_mcp/tools/registry.py](src/wireshark_mcp/tools/registry.py)

</details>



The Wireshark MCP Tool Catalog provides a high-level overview of the 51 specialized tools available to the AI agent. These tools are thin wrappers around the `TSharkClient`, providing structured access to packet data, protocol statistics, security analysis, and file manipulation.

All tools follow a consistent naming convention (`wireshark_<action>_<subject>`) and return a standardized envelope containing the execution status, the raw command executed, and the formatted output [src/wireshark_mcp/tools/envelope.py:1-20]().

### Tool Registration and Discovery
Tools are registered during server startup via the `ToolRegistry` [src/wireshark_mcp/tools/registry.py:159-167](). The registry uses a set of factory functions to assemble the tool surface. While the tool surface is static, the `wireshark_open_file` tool uses the `PROTOCOL_TOOL_MAP` to recommend specific tools based on the protocol hierarchy found in a given PCAP [src/wireshark_mcp/tools/registry.py:46-156]().

### System Architecture: Tool Dispatch
The following diagram illustrates how natural language requests from the LLM are mapped to internal code entities and eventually to Wireshark binaries.

**Tool Dispatch Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["LLM Request: 'Show me HTTP traffic'"]
    end

    subgraph "Code Entity Space (MCP Server)"
        App["WiresharkMCP (FastMCP)"]
        Registry["ToolRegistry"]
        ToolFn["wireshark_extract_http_requests"]
    end

    subgraph "Execution Layer (TShark Client)"
        Client["TSharkClient (WiresharkSuiteClient)"]
        Mixin["ExtractionMixin"]
        Cmd["_run_command()"]
    end

    subgraph "Binary Space"
        TS["tshark binary"]
    end

    NL -->|Calls| App
    App -->|Lookup| Registry
    Registry -->|Invokes| ToolFn
    ToolFn -->|Calls| Mixin
    Mixin -->|Formats Args| Cmd
    Cmd -->|Executes| TS
```
Sources: [src/wireshark_mcp/tools/registry.py:168-190](), [src/wireshark_mcp/tshark/client.py:17-45]()

---

### 4.1 Packet Extraction and Navigation Tools
These tools provide the primary means of exploring a capture file. They allow for retrieving packet lists, viewing full dissection details, and searching for specific strings or hex patterns within the frame data.

*   **Key Tools:** `wireshark_get_packet_list`, `wireshark_get_packet_details`, `wireshark_search_packets`, `wireshark_follow_stream`.
*   **Purpose:** Navigating the "Packet List" and "Packet Details" panes of a traditional Wireshark GUI via text.

For details, see [Packet Extraction and Navigation Tools](#4.1).

### 4.2 Statistics Tools
Statistics tools provide high-level summaries of capture content, allowing the agent to identify top talkers, protocol distribution, and timing issues without reading individual packets.

*   **Key Tools:** `wireshark_stats_protocol_hierarchy`, `wireshark_stats_conversations`, `wireshark_quick_analysis`.
*   **Purpose:** Triage and overview of large capture files.

For details, see [Statistics Tools](#4.2).

### 4.3 Protocol Analysis Tool
The `wireshark_analyze_protocol` tool is a polymorphic entry point that dispatches specialized analysis logic based on a `ProtocolLiteral` enum. It supports a wide range of protocols from standard IT (TLS, DHCP) to IoT (Zigbee, CoAP) and Industrial Control Systems (Modbus, S7comm, DNP3).

**Protocol Handler Dispatch**
```mermaid
graph LR
    subgraph "wireshark_analyze_protocol"
        P["Protocol Argument"]
    end

    subgraph "Factory Dispatchers"
        F1["make_protocol_handlers"]
        F2["make_ics_handlers"]
        F3["make_iot_handlers"]
    end

    subgraph "Specialized Logic"
        L1["TLS Handshake Analysis"]
        L2["MQTT Topic Analysis"]
        L3["Modbus Register Scan"]
    end

    P --> F1 & F2 & F3
    F1 --> L1
    F2 --> L3
    F3 --> L2
```
Sources: [src/wireshark_mcp/tools/protocol.py:1-50]()

For details, see [Protocol Analysis Tool](#4.3).

### 4.4 Security and Anomaly Detection Tools
These tools implement heuristics to detect malicious or anomalous behavior, such as potential data exfiltration, beaconing patterns, port scanning, and ARP spoofing.

*   **Key Tools:** `wireshark_detect_beaconing`, `wireshark_detect_exfiltration`, `wireshark_extract_credentials`.
*   **Purpose:** Automated threat hunting and security auditing.

For details, see [Security and Anomaly Detection Tools](#4.4).

### 4.5 Forensics, Enrichment, and Advanced Tools
Advanced tools provide deeper insights through external enrichment (GeoIP), cryptographic fingerprinting (JA3), and signature matching (YARA). They also allow for modifying how TShark interprets data via `decode_as` overrides.

*   **Key Tools:** `wireshark_extract_fingerprints`, `wireshark_geoip_enrich`, `wireshark_yara_scan`.
*   **Purpose:** Deep-dive forensics and protocol debugging.

For details, see [Forensics, Enrichment, and Advanced Tools](#4.5).

### 4.6 File Manipulation and Capture Tools
These tools interact with the filesystem and network interfaces. They enable the merging of multiple PCAPs, trimming large files for easier analysis, and performing live captures.

*   **Key Tools:** `wireshark_merge_pcaps`, `wireshark_editcap_trim`, `wireshark_capture`.
*   **Purpose:** Capture management and data preparation.

For details, see [File Manipulation and Capture Tools](#4.6).

---

### Output Management
To prevent overwhelming the LLM's context window, all tool outputs are processed by `smart_truncate` [src/wireshark_mcp/tools/formatting.py:32-60](). Tabular data is further managed by `summarize_tabular`, which limits the number of rows displayed while providing hints for pagination [src/wireshark_mcp/tools/formatting.py:63-72]().

**Sources:**
- [src/wireshark_mcp/tools/registry.py:38-156]() (Protocol Map)
- [src/wireshark_mcp/tools/registry.py:168-190]() (Tool Factories)
- [src/wireshark_mcp/tools/formatting.py:9-72]() (Formatting Utilities)
- [src/wireshark_mcp/tools/envelope.py:1-20]() (Response Format)

---

# Page: Packet Extraction and Navigation Tools

# Packet Extraction and Navigation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/tools/extract.py](src/wireshark_mcp/tools/extract.py)
- [tests/test_extract_features.py](tests/test_extract_features.py)

</details>



The Packet Extraction and Navigation tools provide the fundamental interface for inspecting individual packets and streams within a PCAP file. These tools map directly to the "Packet List," "Packet Details," and "Packet Bytes" panes found in the Wireshark GUI, while adding specialized extraction capabilities for common protocols like HTTP and DNS.

## Core Extraction Architecture

The extraction system is built on top of the `TSharkClient`, specifically utilizing the `PacketsMixin` and `ExtractionMixin` to interface with the `tshark` binary. Tools are registered via `register_extract_tools` and `make_extract_tools` in `src/wireshark_mcp/tools/extract.py`.

### Tool to Code Mapping
The following diagram illustrates how natural language tool requests are dispatched through the MCP layer to specific `TSharkClient` methods.

**Packet Extraction Data Flow**
```mermaid
graph TD
    subgraph "MCP Server Layer"
        A["wireshark_get_packet_list"] --> |"calls"| B["client.get_packet_list"]
        C["wireshark_get_packet_details"] --> |"calls"| D["client.get_packet_details"]
        E["wireshark_extract_fields"] --> |"calls"| F["client.extract_fields"]
    end

    subgraph "TSharkClient (Code Entity Space)"
        B --> G["PacketsMixin"]
        D --> G
        F --> H["ExtractionMixin"]
    end

    subgraph "External Process"
        G --> I["tshark -T fields"]
        G --> J["tshark -T json"]
        H --> K["tshark -e [fields]"]
    end

    style A stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
```
Sources: [src/wireshark_mcp/tools/extract.py:9-130](), [src/wireshark_mcp/tshark/client.py:1-50]()

---

## Packet Navigation Tools

These tools allow for high-level navigation and contextual inspection of the capture file.

### `wireshark_get_packet_list`
This tool retrieves a summary of packets, mimicking the top pane of Wireshark. By default, it returns TSV data containing: No., Time, Source, Destination, Protocol, Length, and Info [src/wireshark_mcp/tools/extract.py:13-18]().
- **Custom Columns**: Users can override default columns by passing a comma-separated list of fields to the `custom_columns` parameter [src/wireshark_mcp/tools/extract.py:17-18]().
- **Implementation**: It uses `-T fields` with specific `-e` flags for columns [tests/test_extract_features.py:13-18]().

### `wireshark_get_packet_details`
Retrieves the full dissection of a single packet in JSON format [src/wireshark_mcp/tools/extract.py:21-24]().
- **Layer Filtering**: The `layers` parameter (e.g., "ip,tcp,http") uses the `tshark -j` flag to limit the JSON output to specific protocols, reducing payload size [src/wireshark_mcp/tools/extract.py:23-24](), [tests/test_extract_features.py:36-40]().

### `wireshark_get_packet_context`
A helper tool that retrieves packets surrounding a specific frame number [src/wireshark_mcp/tools/extract.py:31-39]().
- **Logic**: It calculates a range starting at `frame_number - count` and applies a display filter `frame.number >= {start}` with a limit of `count * 2 + 1` to show preceding and succeeding traffic [src/wireshark_mcp/tools/extract.py:34-38]().

---

## Content Search and Stream Analysis

### `wireshark_search_packets`
Enables searching for specific content within a PCAP file using three distinct scopes: `bytes`, `details`, or `filter` [src/wireshark_mcp/tools/extract.py:59-69]().

| Search Type | Scope | Resulting TShark Filter Logic |
| :--- | :--- | :--- |
| `string` | `bytes` | `frame contains "pattern"` |
| `regex` | `details` | `frame matches "pattern"` |
| `string` | `filter` | Direct application of the pattern as a display filter |

Sources: [src/wireshark_mcp/tools/extract.py:62-64](), [tests/test_extract_features.py:68-81]()

### `wireshark_follow_stream`
Reassembles and follows a data stream (TCP, UDP, TLS, HTTP, or HTTP2) based on a `stream_index` [src/wireshark_mcp/tools/extract.py:72-92]().
- **Pagination**: Supports `limit_lines` and `offset_lines` for handling large streams [src/wireshark_mcp/tools/extract.py:77-78]().
- **Output Modes**: Supports `ascii`, `hex`, and `raw` modes [src/wireshark_mcp/tools/extract.py:81]().

---

## Specialized Extraction Tools

The system provides high-level wrappers for extracting common protocol metadata and exported objects.

**Protocol Extraction Interface**
```mermaid
classDiagram
    class ExtractionTools {
        +wireshark_extract_fields(fields, filter)
        +wireshark_extract_http_requests()
        +wireshark_extract_dns_queries()
        +wireshark_export_objects(protocol, dest_dir)
    }
    class TSharkClient {
        +extract_fields()
        +export_objects()
    }
    ExtractionTools --> TSharkClient : uses
```

### Field Extraction
- **`wireshark_extract_fields`**: A generic tool to extract arbitrary protocol fields into TSV format. It maps to `tshark -T fields -e [field]` [src/wireshark_mcp/tools/extract.py:49-56](), [tests/test_extract_features.py:52-57]().
- **`wireshark_extract_http_requests`**: Pre-configured to extract `http.request.method`, `http.request.uri`, `http.host`, and `http.user_agent` using the filter `http.request` [src/wireshark_mcp/tools/extract.py:98-107]().
- **`wireshark_extract_dns_queries`**: Pre-configured to extract `dns.qry.name`, `dns.qry.type`, and `dns.flags.response` using the filter `dns` [src/wireshark_mcp/tools/extract.py:109-115]().

### Object Export
- **`wireshark_export_objects`**: Leverages Wireshark's export object functionality to extract files (e.g., from HTTP, SMB, or TFTP) and save them into a destination directory [src/wireshark_mcp/tools/extract.py:117-119]().

Sources: [src/wireshark_mcp/tools/extract.py:95-130](), [tests/test_extract_features.py:48-63]()

---

# Page: Statistics Tools

# Statistics Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/tools/agents.py](src/wireshark_mcp/tools/agents.py)
- [src/wireshark_mcp/tools/envelope.py](src/wireshark_mcp/tools/envelope.py)
- [src/wireshark_mcp/tools/stats.py](src/wireshark_mcp/tools/stats.py)
- [tests/test_agents.py](tests/test_agents.py)
- [tests/test_stats.py](tests/test_stats.py)

</details>



The Statistics Tools module provides high-level analytical summaries of packet captures. These tools wrap Wireshark's `-z` statistics reporting engine, allowing the MCP server to provide tabular data on protocol distributions, network endpoints, conversation pairs, and automated expert analysis. Additionally, this module includes agentic orchestration for rapid, multi-dimensional file assessment.

## Statistics Implementation Overview

The statistics tools are registered via `register_stats_tools` [src/wireshark_mcp/tools/stats.py:16-51](). They primarily act as a bridge between the `FastMCP` tool interface and the `TSharkClient` backend.

### Data Flow and Normalization
Most statistics tools utilize a `_maybe_summarize` helper [src/wireshark_mcp/tools/stats.py:8-14](). This function parses the raw tool result using `parse_tool_result` [src/wireshark_mcp/tools/envelope.py:88-89]() and applies `summarize_tabular` to cap the output at a specific number of rows (default 50) [src/wireshark_mcp/tools/stats.py:8-12](). This prevents large endpoint or conversation lists from exhausting the LLM's context window.

### Statistics Tools to Code Mapping
The following diagram maps the Natural Language tool names to their internal `TSharkClient` implementation methods.

**Statistics Tool Mapping**
```mermaid
graph TD
    subgraph "MCP Tool Layer (stats.py)"
        T1["wireshark_stats_protocol_hierarchy"]
        T2["wireshark_stats_endpoints"]
        T3["wireshark_stats_conversations"]
        T4["wireshark_stats_io_graph"]
        T5["wireshark_stats_expert_info"]
    end

    subgraph "Client Implementation Layer (TSharkClient)"
        C1["get_protocol_stats()"]
        C2["get_endpoints()"]
        C3["get_conversations()"]
        C4["get_io_graph() / get_io_stat_filtered()"]
        C5["get_expert_info()"]
    end

    T1 --> C1
    T2 --> C2
    T3 --> C3
    T4 --> C4
    T5 --> C5

    style T1 stroke-width:2px
    style C1 stroke-dasharray: 5 5
```
**Sources:** [src/wireshark_mcp/tools/stats.py:16-51](), [tests/test_stats.py:7-71]()

---

## Tool Details

### Protocol Hierarchy Statistics
`wireshark_stats_protocol_hierarchy(pcap_file)`
Returns the distribution of protocols within the capture. It maps to the `-z io,phs` TShark command [tests/test_stats.py:11-15]().

### Endpoints and Conversations
These tools provide tabular data on network nodes and their interactions.
- **Endpoints**: `wireshark_stats_endpoints(pcap_file, type="ip")` uses `-z endpoints,<type>` [src/wireshark_mcp/tools/stats.py:24-26](). Supported types include `eth`, `ip`, `ipv6`, `tcp`, `udp`, `sctp`, and `wlan` [src/wireshark_mcp/tools/stats.py:25]().
- **Conversations**: `wireshark_stats_conversations(pcap_file, type="ip")` uses `-z conv,<type>` to show communication pairs [src/wireshark_mcp/tools/stats.py:29-31]().

### I/O Graphs
`wireshark_stats_io_graph(pcap_file, interval=1, filters="")`
Calculates traffic volume over time. If the `filters` parameter is provided as a semicolon-separated string (e.g., `"tcp;udp;dns"`), the tool dispatches to `get_io_stat_filtered` [src/wireshark_mcp/tools/stats.py:34-40](). Otherwise, it uses `get_io_graph` for a general volume summary [src/wireshark_mcp/tools/stats.py:40]().

### Expert Info
`wireshark_stats_expert_info(pcap_file)`
Provides automated anomaly detection by aggregating TShark's expert metadata (e.g., retransmissions, malformed packets, protocol violations) [src/wireshark_mcp/tools/stats.py:43-45](). It is capped at 80 rows to ensure critical alerts are visible without flooding the response [src/wireshark_mcp/tools/stats.py:45]().

**Sources:** [src/wireshark_mcp/tools/stats.py:8-51](), [tests/test_stats.py:17-71]()

---

## Agentic Orchestration: Quick Analysis

The `wireshark_quick_analysis` tool is a server-side orchestrated "super tool" designed to provide a comprehensive overview of a PCAP file in a single round-trip [src/wireshark_mcp/tools/agents.py:160-166]().

### Implementation: `_run_quick_analysis`
This function uses `asyncio.gather` to concurrently execute seven distinct analysis tasks [src/wireshark_mcp/tools/agents.py:51-68]():
1. **File Info**: `get_file_info`
2. **Protocols**: `get_protocol_stats`
3. **Top Talkers**: `get_endpoints(type="ip")`
4. **Conversations**: `get_conversations(type="tcp")`
5. **HTTP Hostnames**: `extract_fields` for `http.host`
6. **DNS Queries**: `extract_fields` for `dns.qry.name`
7. **Expert Info**: `get_expert_info`

### Anomaly Keyword Mapping
The tool performs post-processing on the Expert Info data to highlight specific keywords with severity icons [src/wireshark_mcp/tools/agents.py:134-149]():
- **CRIT**: Malformed
- **WARN**: Out-of-Order, Reassembly error
- **INFO**: Retransmission, Duplicate ACK, Zero window

**Agentic Workflow Data Flow**
```mermaid
graph LR
    subgraph "MCP Entrypoint"
        QA["wireshark_quick_analysis"]
    end

    subgraph "Concurrent Execution (_run_quick_analysis)"
        direction TB
        F1["client.get_file_info"]
        F2["client.get_protocol_stats"]
        F3["client.get_endpoints"]
        F4["client.get_conversations"]
        F5["client.extract_fields (HTTP/DNS)"]
        F6["client.get_expert_info"]
    end

    subgraph "Report Assembly"
        P1["_extract_data"]
        P2["_cap_lines"]
        P3["Anomaly Keyword Matching"]
    end

    QA --> F1 & F2 & F3 & F4 & F5 & F6
    F1 & F2 & F3 & F4 & F5 & F6 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> Result["Success Envelope (Markdown Report)"]
```

### Safety and Truncation
- **`_safe_run`**: A wrapper that catches exceptions during concurrent execution to ensure the overall report succeeds even if one TShark command fails [src/wireshark_mcp/tools/agents.py:28-33]().
- **`_cap_lines`**: Limits each section to 15 lines (default) to maintain readability [src/wireshark_mcp/tools/agents.py:36-41]().
- **`smart_truncate`**: The final report is capped at 4,000 characters to fit within MCP response limits [src/wireshark_mcp/tools/agents.py:154]().

**Sources:** [src/wireshark_mcp/tools/agents.py:1-167](), [tests/test_agents.py:28-57]()

---

# Page: Protocol Analysis Tool

# Protocol Analysis Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/tools/analyze.py](src/wireshark_mcp/tools/analyze.py)
- [src/wireshark_mcp/tools/ics.py](src/wireshark_mcp/tools/ics.py)
- [src/wireshark_mcp/tools/iot.py](src/wireshark_mcp/tools/iot.py)
- [src/wireshark_mcp/tools/protocol.py](src/wireshark_mcp/tools/protocol.py)
- [src/wireshark_mcp/tools/threat.py](src/wireshark_mcp/tools/threat.py)
- [tests/test_analyze.py](tests/test_analyze.py)
- [tests/test_field_names.py](tests/test_field_names.py)

</details>



The **Protocol Analysis Tool** subsystem provides deep, context-aware inspection of specific network protocols. Instead of requiring a user or LLM to know internal Wireshark field names (e.g., `s7comm.param.item.db`), this layer provides a consolidated interface, `wireshark_analyze_protocol`, which dispatches to specialized handlers containing curated field lists and display filters.

## Overview of wireshark_analyze_protocol

The `wireshark_analyze_protocol` tool is the primary entry point for protocol-specific deep dives. It replaces what would otherwise be dozens of near-identical tools, reducing prompt overhead and improving reliability by using a `Protocol` Literal enum for validation [src/wireshark_mcp/tools/analyze.py:1-14]().

### The Dispatch Mechanism

The tool functions as a router that maps a protocol string to an async `ProtocolHandler`. These handlers are aggregated from three factory functions: `make_protocol_handlers`, `make_ics_handlers`, and `make_iot_handlers` [src/wireshark_mcp/tools/analyze.py:66-73]().

### Tool Dispatch Architecture
This diagram shows how the Natural Language request for a protocol is mapped to the internal `ProtocolHandler` registry.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Tool Call"] -- "protocol='modbus'" --> B["wireshark_analyze_protocol"]
    end

    subgraph "Code Entity Space"
        B -- "lookup" --> C["handlers: dict[str, ProtocolHandler]"]
        C -- "key: 'modbus'" --> D["_modbus handler"]
        C -- "key: 'tls_handshakes'" --> E["_tls_handshakes handler"]
        
        subgraph "Factory Dispatch"
            F["make_protocol_handlers"] --> C
            G["make_ics_handlers"] --> C
            H["make_iot_handlers"] --> C
        end
        
        D -- "calls" --> I["TSharkClient.extract_fields"]
    end
```
Sources: [src/wireshark_mcp/tools/analyze.py:66-75](), [src/wireshark_mcp/tools/ics.py:12-15]()

## Supported Protocols

The tool supports a wide array of IT, IoT, and Industrial (ICS) protocols. Each handler defines a specific set of fields to extract and a display filter to isolate relevant traffic.

| Category | Protocol Key | Display Filter | Key Fields Extracted |
| :--- | :--- | :--- | :--- |
| **Standard** | `tls_handshakes` | `tls.handshake.type == 1` | `tls.handshake.extensions_server_name`, version, ciphersuite |
| **Standard** | `dhcp` | `dhcp` | `dhcp.option.dhcp`, `dhcp.option.domain_name_server` |
| **Standard** | `quic` | `quic` | `quic.connection.number`, `quic.version` |
| **Standard** | `grpc` | `grpc` | `grpc.message_length`, `grpc.status` |
| **Standard** | `mqtt` | `mqtt` | `mqtt.clientid`, `mqtt.topic`, `mqtt.msg` |
| **ICS/SCADA** | `modbus` | `modbus` | `mbtcp.unit_id`, `modbus.func_code`, `modbus.reference_num` |
| **ICS/SCADA** | `s7comm` | `s7comm` | `s7comm.param.func`, `s7comm.param.item.db` |
| **ICS/SCADA** | `dnp3` | `dnp3` | `dnp3.al.func`, `dnp3.al.iin`, `dnp3.src` |
| **IoT** | `coap` | `coap` | `coap.code`, `coap.opt.uri_path`, `coap.token` |
| **IoT** | `zigbee` | `zbee_nwk` | `zbee_aps.profile`, `zbee_aps.cluster` |
| **Heuristic** | `doh` | `http2.header.name == "content-type"` | Filters for DNS-over-HTTPS content types |
| **Heuristic** | `icmp_tunnel` | `icmp && data.len > 48` | Detects payloads exceeding standard ICMP size |

Sources: [src/wireshark_mcp/tools/analyze.py:28-49](), [src/wireshark_mcp/tools/protocol.py:157-165](), [src/wireshark_mcp/tools/ics.py:15-25](), [src/wireshark_mcp/tools/iot.py:15-25](), [tests/test_analyze.py:70-88]()

## Handler Implementation Details

Handlers do more than just extract fields; they often perform post-processing to provide a human-readable summary.

### Example: Modbus Analysis (`_modbus`)
The Modbus handler performs two passes. The first pass extracts general traffic and calculates a distribution of function codes and unique Unit IDs [src/wireshark_mcp/tools/ics.py:42-64](). The second pass specifically targets "Write Operations" (Function Codes 5, 6, 15, 16) to highlight potentially destructive control actions [src/wireshark_mcp/tools/ics.py:75-88]().

### Example: TLS Handshakes (`_tls_handshakes`)
This handler isolates Client Hello packets (`type == 1`) to extract SNI (Server Name Indication) and requested ciphersuites [src/wireshark_mcp/tools/protocol.py:157-171](). It provides a high-level summary of encrypted traffic destinations before decryption is even considered.

### Data Flow for Protocol Analysis
This diagram traces the flow from the tool call to the final formatted response.

```mermaid
sequenceDiagram
    participant LLM as "LLM / User"
    participant AT as "wireshark_analyze_protocol"
    participant H as "ProtocolHandler (e.g. _modbus)"
    participant C as "TSharkClient"
    participant E as "Envelope (Success/Error)"

    LLM->>AT: call(protocol="modbus", limit=100)
    AT->>H: dispatch(pcap_file, limit)
    H->>C: extract_fields(filter="modbus", fields=[...])
    C-->>H: TSV String Data
    Note over H: Parse TSV, calculate stats,<br/>identify anomalies (e.g. Exceptions)
    H->>E: success_response(Summary + Data)
    E-->>LLM: JSON Tool Result
```
Sources: [src/wireshark_mcp/tools/analyze.py:75-87](), [src/wireshark_mcp/tools/ics.py:40-96](), [src/wireshark_mcp/tools/envelope.py:16-17]()

## Protocol-Specific Diagnostics

In addition to the consolidated `wireshark_analyze_protocol`, `make_protocol_tools` provides standalone diagnostic tools that perform multi-pass analysis.

### TCP Health Analysis
The `wireshark_analyze_tcp_health` tool runs multiple concurrent `tshark` queries to check for [src/wireshark_mcp/tools/protocol.py:25-51]():
*   Retransmissions (`tcp.analysis.retransmission`)
*   Duplicate ACKs (`tcp.analysis.duplicate_ack`)
*   Zero Window conditions (`tcp.analysis.zero_window`)
*   Connection Resets (`tcp.flags.reset == 1`)

It scores these results using visual indicators: `OK`, `INFO`, `WARN`, or `CRIT` based on packet counts [src/wireshark_mcp/tools/protocol.py:65-72]().

### ARP Spoofing Detection
The `wireshark_detect_arp_spoofing` tool extracts MAC-to-IP mappings [src/wireshark_mcp/tools/protocol.py:81-88](). It flags an alert if a single IP is associated with multiple MAC addresses or if an excessive number of ARP replies/gratuitous ARPs are detected [src/wireshark_mcp/tools/protocol.py:126-145]().

## Field Validation and Safety

A critical feature of the toolset is the validation of field names against the actual `tshark` binary. Because `tshark` fails the entire command if a single field name is invalid, the test suite includes a "Guard Test" that compares every hardcoded field in the handlers against `tshark -G fields` [tests/test_field_names.py:1-23]().

### Legacy Fallbacks
For protocols like DHCP, the tool handles historical renames. If modern `dhcp.*` fields are unavailable (as in older Wireshark versions), the system is designed to potentially fall back to `bootp.*` fields, though it prioritizes the current dissector names to avoid unnecessary subprocess failures [tests/test_field_names.py:153-169]().

Sources: [tests/test_field_names.py:9-20](), [src/wireshark_mcp/tools/analyze.py:11-13]()

---

# Page: Security and Anomaly Detection Tools

# Security and Anomaly Detection Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/tools/anomaly.py](src/wireshark_mcp/tools/anomaly.py)
- [src/wireshark_mcp/tools/protocol.py](src/wireshark_mcp/tools/protocol.py)
- [src/wireshark_mcp/tools/security.py](src/wireshark_mcp/tools/security.py)
- [src/wireshark_mcp/tools/threat.py](src/wireshark_mcp/tools/threat.py)
- [tests/test_anomaly.py](tests/test_anomaly.py)
- [tests/test_security.py](tests/test_security.py)
- [tests/test_threat.py](tests/test_threat.py)

</details>



The Security and Anomaly Detection subsystem provides high-level heuristic analysis of packet captures. Unlike basic extraction tools, these tools implement multi-pass logic, statistical calculations (such as jitter coefficients), and known-bad pattern matching to identify potential threats like beaconing, exfiltration, and protocol manipulation.

## Architecture and Data Flow

The detection tools follow a pattern of executing one or more `tshark` queries via the `TSharkClient`, parsing the resulting TSV or packet list data, and applying Python-based heuristics to the results.

### Anomaly Detection Logic Flow

This diagram illustrates how Natural Language requests for "beaconing" or "exfiltration" map to specific code entities and `tshark` fields.

**Anomaly Detection Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Detect C2 Beaconing"]
        B["Detect Exfiltration"]
        C["Detect Protocol Anomalies"]
    end

    subgraph "Code Entity Space (anomaly.py)"
        A --> Tool_Beacon["wireshark_detect_beaconing"]
        B --> Tool_Exfil["wireshark_detect_exfiltration"]
        C --> Tool_Proto["wireshark_detect_protocol_anomalies"]
        
        Tool_Beacon --> Jitter["_compute_jitter()"]
        Tool_Exfil --> TCP_Vol["TCP Volume Analysis"]
        Tool_Proto --> Port_Map["Non-standard Port Check"]
    end

    subgraph "TShark Client Space (_extraction.py)"
        Tool_Beacon -- "fields: frame.time_epoch" --> TShark["TSharkClient.extract_fields"]
        Tool_Exfil -- "fields: tcp.len, dns.qry.name.len" --> TShark
        Tool_Proto -- "fields: _ws.col.Protocol" --> TShark
    end
```

**Sources:** [src/wireshark_mcp/tools/anomaly.py:31-34](), [src/wireshark_mcp/tools/anomaly.py:128-131](), [src/wireshark_mcp/tools/anomaly.py:16-23]()

---

## Tool Details

### 1. Beaconing Detection
`wireshark_detect_beaconing` identifies periodic communication typical of Command and Control (C2) agents.

*   **Implementation**: It extracts SYN packets (`tcp.flags.syn == 1 && tcp.flags.ack == 0`) and groups them by source, destination, and port [src/wireshark_mcp/tools/anomaly.py:36-42]().
*   **Statistical Analysis**: It calculates the **Jitter Coefficient** (standard deviation / mean) of the time intervals between connections [src/wireshark_mcp/tools/anomaly.py:16-23]().
*   **Thresholds**: A lower jitter indicates higher periodicity. The tool flags groups meeting the `min_connections` (default 10) and `max_jitter` (default 0.2) thresholds [src/wireshark_mcp/tools/anomaly.py:34-35]().

### 2. Data Exfiltration Detection
`wireshark_detect_exfiltration` runs concurrent analyses on outbound traffic volumes and DNS anomalies.

*   **TCP Volume**: Aggregates `tcp.len` for outbound connections to non-RFC1918 addresses [src/wireshark_mcp/tools/anomaly.py:131-136]().
*   **DNS Anomalies**: Monitors for exceptionally long DNS queries (`dns.qry.name.len > 50`), which are often used to tunnel data [src/wireshark_mcp/tools/anomaly.py:137-142]().

### 3. Port Scan and Threat Detection
Defined in `threat.py`, these tools look for reconnaissance and DoS patterns.

*   **Port Scanning**: `wireshark_detect_port_scan` tracks unique destination ports per source IP. It also performs specialized checks for **SYN-FIN** (Xmas/Stealth) and **NULL** scans [src/wireshark_mcp/tools/threat.py:16-90]().
*   **DNS Tunneling**: `wireshark_detect_dns_tunnel` analyzes query entropy and TXT record abuse [src/wireshark_mcp/tools/threat.py:92-160]().
*   **DoS Attacks**: `wireshark_detect_dos_attack` (referenced in tests) checks for SYN floods, ICMP floods, and DNS amplification (UDP responses > 512 bytes) [tests/test_threat.py:55-85]().

**Sources:** [src/wireshark_mcp/tools/anomaly.py:1-126](), [src/wireshark_mcp/tools/threat.py:1-90](), [tests/test_threat.py:55-85]()

---

## Protocol-Specific Security Analysis

The system includes specialized tools for analyzing the health and security of specific protocol layers.

### TCP Health and ARP Security

| Tool | Code Entity | Detection Logic |
| :--- | :--- | :--- |
| **TCP Health** | `wireshark_analyze_tcp_health` | Counts retransmissions, duplicate ACKs, zero windows, and resets using `tcp.analysis` fields [src/wireshark_mcp/tools/protocol.py:25-79](). |
| **ARP Spoofing** | `wireshark_detect_arp_spoofing` | Maps `arp.src.proto_ipv4` to `arp.src.hw_mac`. Flags if one IP appears with multiple MACs or if a MAC claims >3 IPs [src/wireshark_mcp/tools/protocol.py:81-146](). |
| **Credentials** | `wireshark_extract_credentials` | Scans for `http.authbasic`, `ftp.request.command == PASS`, and Telnet login strings [src/wireshark_mcp/tools/security.py:12-43](). |

**Sources:** [src/wireshark_mcp/tools/protocol.py:22-151](), [src/wireshark_mcp/tools/security.py:9-47]()

---

## Code Structure: Threat Detection

The following diagram bridges the tool names to the underlying `TSharkClient` mixins and the formatting helpers used to generate the final report.

**Security Tool System Components**

```mermaid
graph LR
    subgraph "MCP Entry Points"
        T1["wireshark_detect_port_scan"]
        T2["wireshark_extract_credentials"]
        T3["wireshark_analyze_tcp_health"]
    end

    subgraph "Internal Logic"
        T1 --> Logic_Threat["threat.py"]
        T2 --> Logic_Sec["security.py"]
        T3 --> Logic_Proto["protocol.py"]
    end

    subgraph "TShark Interface"
        Logic_Threat --> EX["TSharkClient.extract_fields"]
        Logic_Sec --> SC["TSharkClient.search_packet_contents"]
        Logic_Proto --> PL["TSharkClient.get_packet_list"]
    end

    subgraph "Formatting (formatting.py)"
        Logic_Threat --> CRIT["CRIT / WARN / OK Symbols"]
        Logic_Proto --> TSV["parse_tsv_rows()"]
    end
```

**Sources:** [src/wireshark_mcp/tools/threat.py:13-16](), [src/wireshark_mcp/tools/security.py:9-12](), [src/wireshark_mcp/tools/protocol.py:22-25](), [src/wireshark_mcp/tools/formatting.py:11-11]()

## Key Functions and Heuristics

### Jitter Calculation
The `_compute_jitter` function in `anomaly.py` is critical for C2 detection. It uses the coefficient of variation:
```python
def _compute_jitter(intervals: list[float]) -> float:
    if len(intervals) < 2:
        return 1.0
    mean = statistics.mean(intervals)
    if mean == 0:
        return 1.0
    return statistics.stdev(intervals) / mean
```
[src/wireshark_mcp/tools/anomaly.py:16-23]()

### Credential Scanning
`wireshark_extract_credentials` utilizes both field extraction and raw content searching:
1.  **HTTP**: Extracts `http.authbasic` [src/wireshark_mcp/tools/security.py:16-16]().
2.  **FTP**: Filters for `ftp.request.command == PASS` and extracts `ftp.request.arg` [src/wireshark_mcp/tools/security.py:24-24]().
3.  **Telnet**: Uses `search_packet_contents` for the string "login" [src/wireshark_mcp/tools/security.py:32-32]().

**Sources:** [src/wireshark_mcp/tools/anomaly.py:16-23](), [src/wireshark_mcp/tools/security.py:12-43]()

---

# Page: Forensics, Enrichment, and Advanced Tools

# Forensics, Enrichment, and Advanced Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/data/__init__.py](src/wireshark_mcp/data/__init__.py)
- [src/wireshark_mcp/data/yara/basic_rules.yar](src/wireshark_mcp/data/yara/basic_rules.yar)
- [src/wireshark_mcp/tools/advanced.py](src/wireshark_mcp/tools/advanced.py)
- [src/wireshark_mcp/tools/forensics.py](src/wireshark_mcp/tools/forensics.py)
- [src/wireshark_mcp/tools/geoip.py](src/wireshark_mcp/tools/geoip.py)
- [src/wireshark_mcp/tools/yara_scan.py](src/wireshark_mcp/tools/yara_scan.py)
- [tests/test_advanced.py](tests/test_advanced.py)
- [tests/test_forensics.py](tests/test_forensics.py)

</details>



This section covers the specialized forensic analysis, external data enrichment, and advanced protocol manipulation tools within Wireshark MCP. These tools extend beyond standard packet inspection to provide attribution (JA3/GeoIP), malware detection (YARA), and complex dissection overrides (Decode-As/TLS Decryption).

## Forensics and Fingerprinting

The forensics module provides tools for identifying encrypted clients and detecting embedded files within packet payloads without full object extraction.

### TLS Fingerprinting (JA3/JA3S)
The `wireshark_extract_fingerprints` tool extracts JA3 (client) and JA3S (server) hashes. These hashes are digests of TLS handshake parameters that identify specific TLS stack configurations [src/wireshark_mcp/tools/forensics.py:21-23]().

*   **Implementation**: The tool performs two distinct passes using `TSharkClient.extract_fields`. The first pass targets `tls.handshake.type == 1` (Client Hello) to extract JA3, and the second targets `type == 2` (Server Hello) for JA3S [src/wireshark_mcp/tools/forensics.py:64-92]().
*   **Database Matching**: It matches extracted hashes against user-provided JSON files located in `~/.wireshark-mcp/fingerprints/` [src/wireshark_mcp/tools/forensics.py:38-40](). No default database is shipped to avoid stale or over-confident attribution [src/wireshark_mcp/tools/forensics.py:24-26]().

### File Signature Scanning
`wireshark_scan_file_signatures` performs a "magic byte" scan across packet contents to identify potential embedded files (PE, ELF, PDF, etc.) [src/wireshark_mcp/tools/forensics.py:117-122]().

| File Type | Magic Bytes (Hex) | Description |
| :--- | :--- | :--- |
| PE/EXE | `4d5a` | Windows Executable |
| ELF | `7f454c46` | Linux Executable |
| PDF | `255044462d` | PDF Document |
| ZIP/Office | `504b0304` | ZIP Archive / MS Office |
| PNG | `89504e470d0a1a0a` | PNG Image |

**Data Flow: Forensics Tools**
```mermaid
graph TD
    subgraph "Forensics Tools"
        JA3["wireshark_extract_fingerprints"]
        Magic["wireshark_scan_file_signatures"]
    end

    subgraph "TSharkClient Layer"
        EF["extract_fields()"]
        SPC["search_packet_contents()"]
    end

    subgraph "Local Filesystem"
        FP_DB["~/.wireshark-mcp/fingerprints/*.json"]
    end

    JA3 --> EF
    JA3 -.->|Loads| FP_DB
    Magic --> SPC
    EF -->|TShark CLI| T["tshark -T fields"]
    SPC -->|TShark CLI| TS["tshark -Y 'frame contains ...'"]
```
Sources: `[src/wireshark_mcp/tools/forensics.py:51-162]()`, `[src/wireshark_mcp/tshark/client.py:9-10]()`

## Enrichment and Malware Scanning

These tools integrate external libraries and databases to provide context to network identifiers and payload content.

### GeoIP Enrichment
`wireshark_geoip_enrich` provides geolocation and ASN lookup for public IP addresses found in a capture [src/wireshark_mcp/tools/geoip.py:84-85]().
*   **Requirements**: Requires the `geoip2` Python library and MaxMind GeoLite2 databases (City, Country, or ASN) [src/wireshark_mcp/tools/geoip.py:86-99]().
*   **Logic**: It extracts unique public IPs using `ip.src` and `ip.dst` fields, filtering out private/reserved addresses via `ipaddress.is_private` [src/wireshark_mcp/tools/geoip.py:73-119]().

### YARA Scanning
`wireshark_yara_scan` automates the extraction of network objects and scans them using YARA rules to detect malware, webshells, or shellcode [src/wireshark_mcp/tools/yara_scan.py:81-86]().
*   **Bundled Rules**: Includes `basic_rules.yar` which detects common indicators like NOP sleds, PHP/JSP webshells, and Base64-encoded executables [src/wireshark_mcp/data/yara/basic_rules.yar:6-190]().
*   **Execution**: It uses `client.export_objects` to save files to a temporary directory, then iterates through them using the `yara-python` matcher [src/wireshark_mcp/tools/yara_scan.py:101-142]().

**Enrichment Logic Flow**
```mermaid
graph TD
    "wireshark_yara_scan" -->|"client.export_objects()"| Export["tshark --export-objects"]
    Export -->|"Write Files"| TempDir["/tmp/wireshark_yara_..."]
    TempDir -->|"yara.match()"| YARA["YARA Engine"]
    YARA -.->|"Load Rules"| Rules["basic_rules.yar + ~/.wireshark-mcp/yara/"]
    
    "wireshark_geoip_enrich" -->|"client.extract_fields()"| IPs["Extract Public IPs"]
    IPs -->|"geoip2.database.Reader"| MaxMind["GeoLite2 DB"]
```
Sources: `[src/wireshark_mcp/tools/yara_scan.py:81-173]()`, `[src/wireshark_mcp/tools/geoip.py:81-152]()`

## Advanced Analysis and Dissection Overrides

These tools provide granular control over how TShark interprets packet data, essential for non-standard ports or encrypted traffic.

### Dissection Overrides
*   **Decode-As (`wireshark_decode_as`)**: Forces a specific dissector on a port/protocol pair (e.g., `tcp.port==8080,http`) [src/wireshark_mcp/tools/advanced.py:12-24]().
*   **Protocol Preferences (`wireshark_set_protocol_prefs`)**: Modifies internal protocol settings, such as `tcp.desegment_tcp_streams:TRUE` [src/wireshark_mcp/tools/advanced.py:27-39]().

### Decryption Tools
*   **TLS Decryption**: `wireshark_decrypt_tls` utilizes an `SSLKEYLOGFILE` to decrypt TLS traffic and expose higher-level protocols like HTTP [src/wireshark_mcp/tools/advanced.py:42-44]().
*   **WPA Decryption**: `wireshark_decrypt_wpa` uses a passphrase and optional SSID to decrypt IEEE 802.11 (Wi-Fi) traffic [src/wireshark_mcp/tools/advanced.py:47-52]().

### Visualization and Manipulation
*   **Flow Graphs**: `wireshark_flow_graph` generates sequence diagrams (any, TCP, or ICMP) showing the exchange between endpoints [src/wireshark_mcp/tools/advanced.py:60-62]().
*   **Frame Extraction**: `wireshark_extract_frames` uses `editcap` to carve specific frame ranges into a new PCAP file [src/wireshark_mcp/tools/advanced.py:55-57]().

**Advanced Tools to TShark Client Mapping**
```mermaid
graph LR
    subgraph "MCP Tool Layer"
        WDA["wireshark_decode_as"]
        WSP["wireshark_set_protocol_prefs"]
        WDT["wireshark_decrypt_tls"]
        WFG["wireshark_flow_graph"]
    end

    subgraph "TSharkClient Methods"
        EWD["extract_with_decode_as()"]
        EWP["extract_with_prefs()"]
        DTT["decrypt_tls_traffic()"]
        GFG["get_flow_graph()"]
    end

    WDA --> EWD
    WSP --> EWP
    WDT --> DTT
    WFG --> GFG

    EWD -->|"tshark -d"| T1["TShark Binary"]
    EWP -->|"tshark -o"| T1
    DTT -->|"tshark -o tls.keylog_file"| T1
    GFG -->|"tshark -z flow"| T1
```
Sources: `[src/wireshark_mcp/tools/advanced.py:9-63]()`, `[tests/test_advanced.py:9-122]()`

---

# Page: File Manipulation and Capture Tools

# File Manipulation and Capture Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/toolchain.py](src/wireshark_mcp/toolchain.py)
- [src/wireshark_mcp/tools/capture.py](src/wireshark_mcp/tools/capture.py)
- [src/wireshark_mcp/tools/edit.py](src/wireshark_mcp/tools/edit.py)
- [src/wireshark_mcp/tools/files.py](src/wireshark_mcp/tools/files.py)
- [src/wireshark_mcp/tools/imports.py](src/wireshark_mcp/tools/imports.py)
- [src/wireshark_mcp/tools/suite.py](src/wireshark_mcp/tools/suite.py)
- [tests/test_capture.py](tests/test_capture.py)

</details>



The File Manipulation and Capture Tools provide the write-enabled capabilities of the Wireshark MCP server. While most analysis tools are read-only, this subsystem allows for the creation, modification, and acquisition of packet data. These tools wrap the specialized binaries of the Wireshark suite—including `dumpcap`, `editcap`, `mergecap`, `capinfos`, and `text2pcap`—to perform heavy-duty file operations that are more efficient than processing packets in-memory.

## Architecture and Binary Mapping

The system maps high-level MCP tool calls to specific binaries within the Wireshark toolchain. The `TSharkClient` acts as the execution orchestrator, dispatching commands to the appropriate binary based on the requested operation.

### Toolchain Definitions
The mapping between environment variables, binary names, and their functional purpose is defined in the toolchain metadata [src/wireshark_mcap/toolchain.py:9-34]().

| Binary | MCP Tool Category | Requirement Level | Environment Variable |
| :--- | :--- | :--- | :--- |
| `tshark` | Filtering and Saving | Required | `WIRESHARK_MCP_TSHARK_PATH` |
| `capinfos` | Metadata Extraction | Recommended | `WIRESHARK_MCP_CAPINFOS_PATH` |
| `mergecap` | File Merging | Recommended | `WIRESHARK_MCP_MERGECAP_PATH` |
| `editcap` | Trimming, Splitting, Shifting | Optional | `WIRESHARK_MCP_EDITCAP_PATH` |
| `dumpcap` | Live Traffic Capture | Optional | `WIRESHARK_MCP_DUMPCAP_PATH` |
| `text2pcap` | Hex/ASCII Import | Optional | `WIRESHARK_MCP_TEXT2PCAP_PATH` |

**Sources:** [src/wireshark_mcp/toolchain.py:9-34](), [src/wireshark_mcp/toolchain.py:36-38]()

### Natural Language to Code Entity Space: File Operations
This diagram illustrates how user-facing MCP tools resolve to specific Python registration functions and their underlying `TSharkClient` methods.

```mermaid
graph TD
    subgraph "MCP Tool Layer"
        T1["wireshark_merge_pcaps"]
        T2["wireshark_editcap_trim"]
        T3["wireshark_text2pcap_import"]
        T4["wireshark_capture"]
    end

    subgraph "Registration Logic (Code Entity Space)"
        R1["register_files_tools()"]
        R2["register_edit_tools()"]
        R3["register_import_tools()"]
        R4["register_capture_tools()"]
    end

    subgraph "TSharkClient Implementation"
        C1["merge_pcap_files()"]
        C2["editcap_trim()"]
        C3["text2pcap_import()"]
        C4["capture_packets()"]
    end

    T1 --> R1
    T2 --> R2
    T3 --> R3
    T4 --> R4

    R1 --> C1
    R2 --> C2
    R3 --> C3
    R4 --> C4
```
**Sources:** [src/wireshark_mcp/tools/files.py:7-18](), [src/wireshark_mcp/tools/edit.py:7-17](), [src/wireshark_mcp/tools/imports.py:7-20](), [src/wireshark_mcp/tools/capture.py:9-28]()

---

## Capture and Interface Tools

The capture subsystem handles live data acquisition. It prefers `dumpcap` for performance but can fall back to `tshark` if necessary [src/wireshark_mcp/toolchain.py:36]().

### `wireshark_list_interfaces`
Lists all available network interfaces on the host system.
- **Implementation**: Calls `client.list_interfaces()`, which executes the underlying binary with the `-D` flag [tests/test_capture.py:11-14]().
- **Source**: [src/wireshark_mcp/tools/capture.py:11-14]()

### `wireshark_capture`
Performs live packet capture into a file.
- **Key Parameters**:
    - `interface`: The target device.
    - `capture_filter`: BPF syntax (e.g., "tcp port 80").
    - `ring_buffer`: Configuration for rotating files (e.g., "filesize:1024,files:5") [src/wireshark_mcp/tools/capture.py:23-25]().
- **Data Flow**: The tool verifies the file existence after the `TSharkClient` finishes the capture process [src/wireshark_mcp/tools/capture.py:34-37]().
- **Source**: [src/wireshark_mcp/tools/capture.py:16-38]()

### `wireshark_filter_save`
Extracts a subset of an existing pcap file into a new file using Wireshark Display Filters (DSF).
- **Implementation**: Uses `tshark` with `-r` (read), `-Y` (display filter), and `-w` (write) [tests/test_capture.py:47-52]().
- **Source**: [src/wireshark_mcp/tools/capture.py:39-42]()

---

## File Modification Tools (Editcap)

These tools leverage `editcap` to modify capture files without dissecting every packet, making them suitable for large datasets.

| Tool | Functionality | Client Method |
| :--- | :--- | :--- |
| `wireshark_editcap_trim` | Truncates a file to a specific time window [src/wireshark_mcp/tools/edit.py:10-17](). | `editcap_trim` |
| `wireshark_editcap_split` | Breaks a large pcap into smaller chunks by count or time [src/wireshark_mcp/tools/edit.py:19-30](). | `editcap_split` |
| `wireshark_editcap_time_shift` | Adjusts all packet timestamps by a relative offset [src/wireshark_mcp/tools/edit.py:31-34](). | `editcap_time_shift` |
| `wireshark_editcap_deduplicate` | Removes identical packets within a sliding window [src/wireshark_mcp/tools/edit.py:36-39](). | `editcap_deduplicate` |

**Sources:** [src/wireshark_mcp/tools/edit.py:1-40]()

---

## Merging and Metadata Tools

### `wireshark_merge_pcaps`
Combines multiple capture files into a single output file.
- **Logic**: It accepts a comma-separated string of file paths, strips whitespace, and passes a list to `client.merge_pcap_files()` [src/wireshark_mcp/tools/files.py:15-18]().
- **Source**: [src/wireshark_mcp/tools/files.py:14-18]()

### `wireshark_get_file_info`
Provides high-level metadata about a capture file using `capinfos`.
- **Output**: Includes encapsulation type, packet count, duration, and average bit rate [src/wireshark_mcp/tools/files.py:10-12]().
- **Source**: [src/wireshark_mcp/tools/files.py:9-12]()

---

## Import and Suite Tools

### `wireshark_text2pcap_import`
Converts non-pcap data (like hex dumps from logs) into valid pcap files.
- **Implementation**: Wraps the `text2pcap` binary.
- **Options**: Supports setting the link-layer encapsulation (defaulting to `ether`) and enabling ASCII mode [src/wireshark_mcp/tools/imports.py:10-20]().
- **Source**: [src/wireshark_mcp/tools/imports.py:7-21]()

### `wireshark_get_capabilities`
A diagnostic tool that reports which Wireshark binaries are available and their versions.
- **Implementation**: Calls `client.check_capabilities()` [src/wireshark_mcp/tools/suite.py:10-12]().
- **Source**: [src/wireshark_mcp/tools/suite.py:7-13]()

### Code Entity Space: Capture Execution Flow
This diagram details the internal command construction within the `TSharkClient` (mocked in tests) for the capture operation.

```mermaid
sequenceDiagram
    participant Tool as wireshark_capture
    participant Client as TSharkClient
    participant Env as WIRESHARK_TOOL_ENV_VARS

    Tool->>Client: capture_packets(interface, output, duration, filter)
    Client->>Env: Lookup "dumpcap" or "tshark" path
    Note over Client: Construct Args: -i [int] -w [out] -a duration:[dur] -f [filter]
    Client-->>Tool: Process Exit Code + Stdout/Stderr
    Tool->>Tool: os.path.exists(output_file)
    Tool-->>User: success_response(msg)
```
**Sources:** [src/wireshark_mcp/tools/capture.py:26-37](), [tests/test_capture.py:20-30](), [src/wireshark_mcp/toolchain.py:9-16]()

---

# Page: Installer and Client Integration

# Installer and Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/installer/__init__.py](src/wireshark_mcp/installer/__init__.py)
- [src/wireshark_mcp/installer/_clients.py](src/wireshark_mcp/installer/_clients.py)
- [src/wireshark_mcp/installer/_doctor.py](src/wireshark_mcp/installer/_doctor.py)
- [src/wireshark_mcp/installer/_orchestrator.py](src/wireshark_mcp/installer/_orchestrator.py)
- [src/wireshark_mcp/installer/_writer.py](src/wireshark_mcp/installer/_writer.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_files.py](tests/test_files.py)
- [tests/test_installer.py](tests/test_installer.py)

</details>



The `wireshark_mcp.installer` subsystem provides an automated pipeline for integrating the Wireshark MCP server with various AI clients (e.g., Claude Desktop, Cursor, VS Code). It handles platform-specific path detection, configuration generation, and diagnostic health checks to ensure the `tshark` toolchain is correctly exposed to the Model Context Protocol (MCP) ecosystem.

### System Overview

The installer is orchestrated by `install_mcp_servers` [src/wireshark_mcp/installer/_orchestrator.py:25-37](), which manages the lifecycle of client configurations. It leverages a registry of known MCP clients to detect existing installations and write the necessary server connection parameters (command, arguments, and environment variables).

#### Integration Workflow
The following diagram illustrates the relationship between the CLI entry point, the detection logic, and the final configuration of MCP clients.

**Installer Dispatch Logic**
```mermaid
graph TD
    CLI["CLI (wireshark-mcp)"] -- "run_install()" --> ORCH["_orchestrator.py"]
    ORCH -- "get_client_configs()" --> REG["_clients.py (Registry)"]
    ORCH -- "generate_mcp_config()" --> GEN["_config_gen.py"]
    ORCH -- "print_install_doctor()" --> DOC["_doctor.py"]
    
    GEN -- "detect tools" --> DET["_detection.py"]
    ORCH -- "Atomic Write" --> WRITER["_writer.py"]
    
    WRITER -- "Update" --> Claude["Claude Desktop Config"]
    WRITER -- "Update" --> IDEs["IDE Configs (Cursor/VSCode/Zed)"]
```
Sources: [src/wireshark_mcp/installer/_orchestrator.py:1-22](), [src/wireshark_mcp/installer/_clients.py:1-10]()

---

### Client Registry and Configuration Writing

The system supports a wide array of MCP-compatible clients by mapping them to specific filesystem paths based on the host operating system (`darwin`, `linux`, `win32`).

- **Detection**: The `get_client_configs` function [src/wireshark_mcp/installer/_clients.py:20-21]() returns a dictionary of client names and their expected configuration file locations.
- **Nesting Logic**: Different clients use different JSON structures. For example, VS Code and Zed use a nested `{"mcp": {"servers": ...}}` structure, while Claude Desktop uses a flat `mcpServers` key [src/wireshark_mcp/installer/_writer.py:57-82]().
- **Atomic Operations**: To prevent configuration corruption, the `_write_json_config` [src/wireshark_mcp/installer/_writer.py:30-42]() and `_write_text_config` functions perform atomic writes using temporary files and `os.replace`.

For details on supported clients and path mapping, see [Client Registry and Configuration Writing](#5.1).

**Sources:** [src/wireshark_mcp/installer/_clients.py:11-15](), [src/wireshark_mcp/installer/_writer.py:30-42]()

---

### Doctor Diagnostics

The "Doctor" tool provides a comprehensive health check for the environment. It is invoked via `wireshark-mcp doctor` and executed by `print_install_doctor` [src/wireshark_mcp/installer/_doctor.py:52-54]().

- **Toolchain Verification**: It checks for the presence of required binaries (`tshark`), recommended binaries (`capinfos`, `mergecap`), and optional tools (`editcap`, `dumpcap`, `text2pcap`) [src/wireshark_mcp/installer/_doctor.py:65-74]().
- **Environment Variables**: It reports on the status of variables like `WIRESHARK_MCP_TSHARK_PATH` which can be used to override default binary detection.
- **Client Status**: It provides a summary of which MCP clients are currently "Configured", "Detected", or "Missing" [src/wireshark_mcp/installer/_doctor.py:85-94]().

For details on diagnostic checks and output formats, see [Doctor Diagnostics](#5.2).

**Sources:** [src/wireshark_mcp/installer/_doctor.py:18-49](), [src/wireshark_mcp/installer/_detection.py:14-24]()

---

### Configuration Generation

The `generate_mcp_config` function [src/wireshark_mcp/installer/_config_gen.py:13]() (referenced in [src/wireshark_mcp/installer/__init__.py:13]()) creates the standard JSON object required by most MCP clients.

| Field | Description | Source |
| :--- | :--- | :--- |
| `command` | The absolute path to the Python executable. | `_get_python_executable` |
| `args` | List containing `["-u", "-m", "wireshark_mcp.server"]`. | `generate_mcp_config` |
| `env` | Dictionary containing `PATH` and toolchain overrides. | `_collect_runtime_env` |

**Code Entity Mapping**
```mermaid
classDiagram
    class InstallerOrchestrator {
        +install_mcp_servers()
        +run_install()
    }
    class ConfigGenerator {
        +generate_mcp_config()
        +SERVER_NAME
    }
    class Doctor {
        +print_install_doctor()
        +_build_doctor_payload()
    }
    class Writer {
        +_write_json_config()
        +_get_mcp_servers_dict()
    }
    
    InstallerOrchestrator --> ConfigGenerator : "creates entry"
    InstallerOrchestrator --> Writer : "persists config"
    InstallerOrchestrator --> Doctor : "diagnoses"
```
Sources: [src/wireshark_mcp/installer/_orchestrator.py:25-156](), [src/wireshark_mcp/installer/_config_gen.py:9-14](), [src/wireshark_mcp/installer/_doctor.py:18-54]()

---

# Page: Client Registry and Configuration Writing

# Client Registry and Configuration Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/installer/_config_gen.py](src/wireshark_mcp/installer/_config_gen.py)
- [src/wireshark_mcp/installer/_detection.py](src/wireshark_mcp/installer/_detection.py)
- [src/wireshark_mcp/installer/_tui.py](src/wireshark_mcp/installer/_tui.py)

</details>



The Client Registry and Configuration Writing subsystem manages the discovery and automated setup of Model Context Protocol (MCP) clients. It abstracts the platform-specific path logic, diverse configuration formats (JSON vs. TOML), and specific JSON schema variants required by different IDEs and LLM interfaces.

## Client Discovery and Registry

The registry is implemented via `get_client_configs`, which maps supported clients to their platform-specific configuration directories and filenames. The system supports two primary configuration formats: **JSON** (used by most clients) and **TOML** (specifically for Codex).

### Supported Clients and Path Mapping

| Client | Configuration Path Logic | Format |
| :--- | :--- | :--- |
| **Claude Desktop** | `%APPDATA%\Claude` (Win) / `~/Library/Application Support/Claude` (macOS) | JSON |
| **Cursor** | `%APPDATA%\Cursor\User\globalStorage` (Win) / `~/Library/Application Support/Cursor/User/globalStorage` (macOS) | JSON |
| **VS Code** | `%APPDATA%\Code\User\globalStorage` (Win) / `~/Library/Application Support/Code/User/globalStorage` (macOS) | JSON |
| **Zed** | `~/.config/zed` (Linux/macOS) | JSON |
| **Windsurf** | `~/.codeium/windsurf` (Linux/macOS) | JSON |
| **OpenCode** | `~/.config/opencode` (Linux/macOS) | JSON (Special) |
| **Codex** | `~/.config/codex` (Linux/macOS) | TOML |

**Sources:**
- `src/wireshark_mcp/installer/_detection.py:84-131` (Platform-specific path resolution)
- `src/wireshark_mcp/installer/_config_gen.py:10-26` (Standard config generation)

## Configuration Generation

The system generates server configurations that include the resolved Python executable, module entry points, and necessary environment variables to ensure Wireshark tools are accessible to the GUI client.

### Environment Collection
GUI MCP clients often run in isolated environments where standard shell `PATH` variables may be missing. `_collect_runtime_env` gathers:
1.  **Python Variables**: `PYTHONHOME`, `PYTHONPATH`, `VIRTUAL_ENV` `[src/wireshark_mcp/installer/_detection.py:43-60]()`.
2.  **System Variables**: `PATH`, and on Windows, `SYSTEMROOT`, `WINDIR`, `COMSPEC` `[src/wireshark_mcp/installer/_detection.py:62-81]()`.
3.  **Wireshark Tool Paths**: Absolute paths to `tshark`, `capinfos`, `mergecap`, etc., resolved via `_detect_wireshark_tool_paths` `[src/wireshark_mcp/installer/_detection.py:166-169]()`.

### Implementation Flow: Natural Language to Code Entity Space

The following diagram illustrates how a user's request to install into a client traverses the configuration generation logic.

**Config Generation Data Flow**
```mermaid
graph TD
    User["User Interface (TUI)"] -- "Selects Client" --> ISelect["_interactive_select_clients"]
    ISelect -- "Iterates" --> Registry["get_client_configs"]
    
    subgraph "Generation Logic"
        GenStandard["generate_mcp_config"]
        GenOpenCode["_generate_opencode_config"]
        GenCodex["_render_codex_toml_block"]
    end
    
    Registry -- "Standard JSON" --> GenStandard
    Registry -- "OpenCode Variant" --> GenOpenCode
    Registry -- "Codex TOML" --> GenCodex
    
    GenStandard -- "Uses" --> DetectEnv["_collect_runtime_env"]
    GenStandard -- "Uses" --> DetectPy["_get_python_executable"]
    
    DetectEnv -- "Queries" --> ToolChain["_detect_wireshark_tool_paths"]
```
**Sources:**
- `src/wireshark_mcp/installer/_config_gen.py:13-60`
- `src/wireshark_mcp/installer/_detection.py:62-81`
- `src/wireshark_mcp/installer/_tui.py:89-106`

## Format Variants

The codebase handles three distinct structural variations for the `wireshark-mcp` server entry:

### 1. Standard MCP JSON
Used by Claude Desktop and Cursor. It nests the server under an `mcpServers` key.
```json
{
  "command": "/path/to/python3",
  "args": ["-u", "-m", "wireshark_mcp.server"],
  "env": { "PATH": "...", "WIRESHARK_MCP_TSHARK_PATH": "..." }
}
```
*Defined in `generate_mcp_config` `[src/wireshark_mcp/installer/_config_gen.py:13-26]()`.*

### 2. OpenCode JSON
Requires a `type` field and uses the key `environment` instead of `env`.
```json
{
  "type": "local",
  "command": ["/path/to/python3", "-u", "-m", "wireshark_mcp.server"],
  "environment": { ... }
}
```
*Defined in `_generate_opencode_config` `[src/wireshark_mcp/installer/_config_gen.py:29-42]()`.*

### 3. Codex TOML
A flat TOML structure for clients that do not support JSON configurations.
```toml
[mcp_servers.wireshark-mcp]
command = "/path/to/python3"
args = ["-u", "-m", "wireshark_mcp.server"]
[mcp_servers.wireshark-mcp.env]
PYTHONUNBUFFERED = "1"
```
*Defined in `_render_codex_toml_block` `[src/wireshark_mcp/installer/_config_gen.py:45-60]()`.*

## Interactive Client Selection (TUI)

The installer provides a Terminal User Interface (TUI) to allow users to select which detected clients should be updated.

### TUI Logic and Entity Mapping

**TUI Interaction to Code Mapping**
```mermaid
sequenceDiagram
    participant U as User
    participant T as _interactive_select_clients
    participant K as _read_key_unix / _read_key_windows
    participant R as _render

    T->>R: Initial Render (first=True)
    loop Input Loop
        U->>K: Press Key (UP/DOWN/SPACE)
        K-->>T: Return "UP", "SPACE", etc.
        T->>T: Update 'cursor' or 'selected' set
        T->>R: Re-render ANSI sequence
        R->>U: Update Terminal Screen
    end
    U->>K: Press ENTER
    K-->>T: Return "ENTER"
    T-->>U: Return list[client_names]
```

The TUI uses `_ANSI_HIDE_CURSOR` and `_ANSI_CLEAR_LINE` to provide a flicker-free experience `[src/wireshark_mcp/installer/_tui.py:8-15]()`. It automatically marks clients as "(detected)" if their configuration directory exists on the filesystem `[src/wireshark_mcp/installer/_tui.py:103-104]()`.

**Sources:**
- `src/wireshark_mcp/installer/_tui.py:89-173`
- `src/wireshark_mcp/installer/_tui.py:18-72` (Key reading logic)

## Atomic Writing and Safety

When writing configurations, the system aims to be non-destructive. The `print_mcp_config` function serves as the basis for manual output `[src/wireshark_mcp/installer/_config_gen.py:63-74]()`, while the internal installer logic (referenced in parent pages) performs the actual file I/O. 

The use of `json.dumps(config, indent=2)` ensures that the generated snippets are human-readable and compatible with existing configuration files `[src/wireshark_mcp/installer/_config_gen.py:67]()`.

**Sources:**
- `src/wireshark_mcp/installer/_config_gen.py:63-75`

---

# Page: Doctor Diagnostics

# Doctor Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/installer/_clients.py](src/wireshark_mcp/installer/_clients.py)
- [src/wireshark_mcp/installer/_doctor.py](src/wireshark_mcp/installer/_doctor.py)
- [src/wireshark_mcp/installer/_orchestrator.py](src/wireshark_mcp/installer/_orchestrator.py)
- [src/wireshark_mcp/installer/_writer.py](src/wireshark_mcp/installer/_writer.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_files.py](tests/test_files.py)
- [tests/test_installer.py](tests/test_installer.py)

</details>



The `Doctor Diagnostics` system is a health-check utility designed to verify the operational readiness of the Wireshark MCP environment. It performs a comprehensive audit of the Python runtime, the Wireshark binary toolchain, environment variable configurations, and the integration status of supported MCP clients. This subsystem is primarily invoked via the `wireshark-mcp doctor` CLI command [src/wireshark_mcp/installer/_orchestrator.py:192-195]().

## System Overview

The diagnostic logic is centralized in `_doctor.py`, which aggregates data from the tool detection logic and the client registry. The system supports both human-readable text output and machine-readable JSON format for programmatic verification [src/wireshark_mcp/installer/_doctor.py:52-57]().

### Core Diagnostic Components

| Component | Responsibility | Code Entity |
| :--- | :--- | :--- |
| **Toolchain Verification** | Checks for `tshark`, `capinfos`, `mergecap`, etc. | `_detect_wireshark_tool_paths` |
| **Environment Audit** | Validates `WIRESHARK_MCP_*_PATH` variables. | `WIRESHARK_TOOL_ENV_VARS` |
| **Python Environment** | Detects current executable and venv status. | `_get_python_executable` |
| **Client Integration** | Checks for existing MCP server configurations. | `_build_client_targets_payload` |

**Sources:** [src/wireshark_mcp/installer/_doctor.py:18-49](), [src/wireshark_mcp/installer/_doctor.py:8-15]()

## Diagnostic Data Flow

The diagnostic process follows a linear collection pattern, assembling a `payload` dictionary that represents the state of the system.

### Diagnostic Payload Construction
Title: Doctor Payload Generation Flow
```mermaid
graph TD
    START["Entry: print_install_doctor()"] --> BUILD["_build_doctor_payload()"]
    BUILD --> DETECT_TOOLS["_detect_wireshark_tool_paths()"]
    BUILD --> DETECT_PY["_get_python_executable()"]
    BUILD --> CLIENTS["_build_client_targets_payload()"]
    
    subgraph "Toolchain Validation"
        DETECT_TOOLS --> T_CHECK["Check WIRESHARK_TOOL_ORDER"]
        T_CHECK --> REQ["Match WIRESHARK_TOOL_REQUIREMENTS"]
    end

    subgraph "Backend Logic"
        T_CHECK --> WARN["If no TSHARK: Add Warning"]
        T_CHECK --> BACKEND["Set capture_backend (dumpcap > tshark)"]
    end

    WARN --> AGG["Aggregate into Payload Dict"]
    BACKEND --> AGG
    CLIENTS --> AGG
    DETECT_PY --> AGG
    
    AGG --> OUTPUT{"output_format?"}
    OUTPUT -- "json" --> PRINT_JSON["print(json.dumps)"]
    OUTPUT -- "text" --> PRINT_TEXT["_print_title + _print_rows"]
```
**Sources:** [src/wireshark_mcp/installer/_doctor.py:18-49](), [src/wireshark_mcp/installer/_doctor.py:52-57]()

## Toolchain Verification

The doctor categorizes the Wireshark suite into three tiers of importance based on `WIRESHARK_TOOL_REQUIREMENTS` [src/wireshark_mcp/installer/_doctor.py:66-73]():

1.  **Required**: `tshark`. If missing, a specific warning is issued as packet analysis will fail [src/wireshark_mcp/installer/_doctor.py:34-37]().
2.  **Recommended**: Tools like `capinfos`, `mergecap`, and `editcap` which enable file manipulation and metadata extraction.
3.  **Optional**: Tools like `text2pcap` or `dumpcap`.

The system also determines the **Preferred capture backend**. If `dumpcap` is detected, it is prioritized over `tshark` for capture operations due to its lower privilege requirements and stability [src/wireshark_mcp/installer/_doctor.py:39-40]().

**Sources:** [src/wireshark_mcp/installer/_doctor.py:22-30](), [src/wireshark_mcp/installer/_doctor.py:65-74]()

## Client Integration Status

The doctor audits every supported MCP client (e.g., Claude Desktop, Cursor, VS Code) to determine the integration state. This is handled by `_collect_client_rows` [src/wireshark_mcp/installer/_writer.py:152-164]().

### Client Status Mapping

| Status | Code Condition | Marker |
| :--- | :--- | :--- |
| `configured` | Config file exists AND contains `SERVER_NAME` entry. | `[OK]` |
| `config file found` | Config file exists but no `wireshark-mcp` entry. | `[INFO]` |
| `client detected` | Configuration directory exists but no config file. | `[INFO]` |
| `not detected` | Configuration directory does not exist. | `[MISS]` |

**Sources:** [src/wireshark_mcp/installer/_writer.py:108-119](), [src/wireshark_mcp/installer/_writer.py:152-164]()

### Entity Mapping: Diagnostic Entities to Code
Title: Diagnostic Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Concept"
        ENV["Environment Variables"]
        TOOLS["Wireshark Binaries"]
        CLIENT_ST["Client Status"]
        FMT["Output Formats"]
    end

    subgraph "Code Entity Space"
        ENV_VAR_MAP["WIRESHARK_TOOL_ENV_VARS"]
        TOOL_DETECTOR["_detect_wireshark_tool_paths()"]
        CLIENT_REG["get_client_configs()"]
        STATUS_GEN["_status_marker()"]
        WRITER["_print_rows()"]
    end

    ENV --> ENV_VAR_MAP
    TOOLS --> TOOL_DETECTOR
    CLIENT_ST --> CLIENT_REG
    CLIENT_ST --> STATUS_GEN
    FMT --> WRITER
```
**Sources:** [src/wireshark_mcp/installer/_doctor.py:8-15](), [src/wireshark_mcp/installer/_writer.py:108-119](), [src/wireshark_mcp/installer/_writer.py:128-141]()

## Implementation Details

### Path Detection and Environment Variables
The doctor relies on `_detect_wireshark_tool_paths` to find binaries. It checks environment variables first (e.g., `WIRESHARK_MCP_TSHARK_PATH`), then falls back to platform-specific search directories [src/wireshark_mcp/installer/_doctor.py:20-24]().

### Atomic Writing and Verification
While the doctor primarily reports status, it uses the same utility functions as the installer to verify if a server entry exists. For JSON-based clients, `_has_server_entry_in_json_config` navigates complex structures like VS Code's `mcp.servers` or Zed's nested JSON to confirm the presence of `wireshark-mcp` [src/wireshark_mcp/installer/_writer.py:85-92]().

### Python Executable Detection
The doctor reports the path returned by `_get_python_executable`. In virtual environments, this correctly identifies the `python` binary within the `bin` (Linux/macOS) or `Scripts` (Windows) directory of the `VIRTUAL_ENV` [tests/test_installer.py:36-44]().

**Sources:** [src/wireshark_mcp/installer/_doctor.py:43-49](), [src/wireshark_mcp/installer/_writer.py:57-82](), [tests/test_installer.py:31-35]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/prompts/wireshark-traffic-analysis.prompt.md](.github/prompts/wireshark-traffic-analysis.prompt.md)
- [CLAUDE.md](CLAUDE.md)
- [scripts/sync_skills.py](scripts/sync_skills.py)
- [skills/manifest.json](skills/manifest.json)
- [skills/wireshark-traffic-analysis/SKILL.md](skills/wireshark-traffic-analysis/SKILL.md)
- [skills/wireshark-traffic-analysis/references/evidence-rubric.md](skills/wireshark-traffic-analysis/references/evidence-rubric.md)
- [skills/wireshark-traffic-analysis/references/playbooks.md](skills/wireshark-traffic-analysis/references/playbooks.md)
- [skills/wireshark-traffic-analysis/references/report-template.md](skills/wireshark-traffic-analysis/references/report-template.md)
- [src/wireshark_mcp/mcp_app.py](src/wireshark_mcp/mcp_app.py)
- [tests/test_skill_distribution.py](tests/test_skill_distribution.py)

</details>



The Skills System provides a structured framework for AI agents (such as Claude and GitHub Copilot) to perform professional-grade packet analysis. While the MCP tools provide the raw capability to interact with `tshark`, the Skills System encodes the domain expertise required to interpret that data, manage investigation workflows, and produce defensible reports.

## Overview of Skills

A "Skill" in this repository is a collection of Markdown-based documentation and rulesets designed to be ingested by LLMs as a "System Prompt" or "Project Knowledge." The primary skill, `wireshark-traffic-analysis`, guides the agent through the transition from raw packet data to structured network intelligence [skills/wireshark-traffic-analysis/SKILL.md:6-9]().

### Core Components
The system is organized into a canonical directory structure that is mirrored across various agent environments:

| Component | Purpose |
| :--- | :--- |
| `SKILL.md` | The entry point containing core workflow rules and analysis logic [skills/wireshark-traffic-analysis/SKILL.md:26-41](). |
| `playbooks.md` | Specific step-by-step procedures for Triage, Security, IR, and Troubleshooting [skills/wireshark-traffic-analysis/references/playbooks.md:1-11](). |
| `evidence-rubric.md` | Guidelines for assigning confidence labels (`confirmed`, `likely`, etc.) to findings [skills/wireshark-traffic-analysis/references/evidence-rubric.md:11-19](). |
| `report-template.md` | A standardized Markdown structure for final analysis delivery [skills/wireshark-traffic-analysis/references/report-template.md:5-49](). |

For details on the content of these files, see [Wireshark Traffic Analysis Skill](#6.1).

**Sources:** [skills/wireshark-traffic-analysis/SKILL.md:1-41](), [skills/wireshark-traffic-analysis/references/playbooks.md:1-11]()

---

## Skill Distribution Architecture

To ensure that different AI agents (Claude Desktop, GitHub Copilot, etc.) have access to the same canonical logic, the repository employs a synchronization pipeline. The source of truth resides in the `skills/` directory, which is then mirrored to hidden configuration directories used by specific tools.

### Natural Language to Code Mapping

The following diagram illustrates how high-level analysis concepts in the Skills System map to specific implementation entities in the codebase.

**Diagram: Skill-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Skills)"
        A["SKILL.md (Workflow)"]
        B["playbooks.md (Procedures)"]
        C["evidence-rubric.md (Confidence)"]
    end

    subgraph "Code Entity Space (Implementation)"
        D["wireshark_quick_analysis (Tool)"]
        E["wireshark_open_file (Entrypoint)"]
        F["ToolRegistry.register (Discovery)"]
        G["WiresharkMCP (FastMCP Subclass)"]
    end

    A -- "Invokes" --> E
    B -- "Sequences" --> D
    A -- "Guided by" --> G
    B -- "Uses" --> F
```
**Sources:** [skills/wireshark-traffic-analysis/SKILL.md:28-35](), [skills/wireshark-traffic-analysis/references/playbooks.md:18-24](), [src/wireshark_mcp/mcp_app.py:127-130]()

---

## Sync Pipeline (`sync_skills.py`)

The `scripts/sync_skills.py` utility is the backbone of the skill distribution system. It automates the mirroring of the `wireshark-traffic-analysis` directory and generates a `manifest.json` that tracks the location of skills across the project [scripts/sync_skills.py:10-14]().

### Distribution Flow
The pipeline ensures that changes made to the canonical skill are reflected in:
1.  `.github/skills/`: For GitHub Copilot and GitHub-native integrations [scripts/sync_skills.py:12]().
2.  `.claude/skills/`: For Claude Desktop and Claude Dev environments [scripts/sync_skills.py:13]().
3.  `wireshark_mcp/skills/`: For inclusion in the PyPI distribution package [skills/manifest.json:19]().

**Diagram: Sync Pipeline Flow**
```mermaid
graph LR
    subgraph "Source of Truth"
        SRC["/skills/wireshark-traffic-analysis/"]
    end

    subgraph "Automation"
        SYNC["sync_skills.py"]
        TEST["test_skill_distribution.py"]
    end

    subgraph "Destinations"
        GH[".github/skills/"]
        CL[".claude/skills/"]
        PKG["wireshark_mcp/skills/"]
    end

    SRC --> SYNC
    SYNC --> GH
    SYNC --> CL
    SYNC --> PKG
    SYNC -- "Generates" --> MAN["manifest.json"]
    TEST -- "Validates" --> MAN
    TEST -- "Verifies Mirror" --> GH
    TEST -- "Verifies Mirror" --> CL
```
**Sources:** [scripts/sync_skills.py:60-72](), [tests/test_skill_distribution.py:21-29](), [skills/manifest.json:4-11]()

For details on the manifest schema and bit-for-bit validation, see [Skill Distribution and Sync Pipeline](#6.2).

---

## Integration Points

The Skills System is integrated into the developer and agent experience via several entry points:

*   **Claude Repository Guide**: `CLAUDE.md` directs the agent to load the skill from the mirrored `.claude/` path [CLAUDE.md:1-3]().
*   **Copilot Instructions**: `.github/copilot-instructions.md` provides global context to Copilot, prioritizing the mirrored skill files [ .github/copilot-instructions.md:1-3]().
*   **MCP Prompts**: The system includes pre-defined prompts (e.g., `security_audit`, `incident_response`) that reference the skill logic to bootstrap an investigation [skills/wireshark-traffic-analysis/SKILL.md:97-105]().

**Sources:** [CLAUDE.md:1-12](), [.github/copilot-instructions.md:1-13](), [skills/wireshark-traffic-analysis/SKILL.md:97-105]()

---

# Page: Wireshark Traffic Analysis Skill

# Wireshark Traffic Analysis Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/prompts/wireshark-traffic-analysis.prompt.md](.github/prompts/wireshark-traffic-analysis.prompt.md)
- [CLAUDE.md](CLAUDE.md)
- [skills/wireshark-traffic-analysis/SKILL.md](skills/wireshark-traffic-analysis/SKILL.md)
- [skills/wireshark-traffic-analysis/agents/openai.yaml](skills/wireshark-traffic-analysis/agents/openai.yaml)
- [skills/wireshark-traffic-analysis/references/evidence-rubric.md](skills/wireshark-traffic-analysis/references/evidence-rubric.md)
- [skills/wireshark-traffic-analysis/references/official-wireshark-notes.md](skills/wireshark-traffic-analysis/references/official-wireshark-notes.md)
- [skills/wireshark-traffic-analysis/references/playbooks.md](skills/wireshark-traffic-analysis/references/playbooks.md)
- [skills/wireshark-traffic-analysis/references/report-template.md](skills/wireshark-traffic-analysis/references/report-template.md)
- [src/wireshark_mcp/mcp_app.py](src/wireshark_mcp/mcp_app.py)

</details>



The Wireshark Traffic Analysis Skill is a structured methodology and set of reference materials designed to guide AI agents through professional-grade packet analysis. It shifts the agent's behavior from ad-hoc packet listing to a disciplined investigation lifecycle involving triage, evidence collection, and formal reporting [skills/wireshark-traffic-analysis/SKILL.md:8-9]().

## Architecture and Skill Components

The skill is implemented as a directory of Markdown-based rules and playbooks located in `skills/wireshark-traffic-analysis/`. These files are distributed to agent environments (like `.claude/skills/` or `.github/skills/`) to provide context-window instructions for traffic analysis tasks [CLAUDE.md:1-3](), [.github/copilot-instructions.md:1-4]().

### Data Flow: From Capture to Report

The following diagram illustrates how the skill components interact with the Wireshark MCP tools to process a raw capture file into a structured report.

**Analysis Workflow Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        PCAP["Raw Capture (.pcap/.pcapng)"]
        GOAL["Analysis Goal (Triage/Security/IR/Troubleshoot)"]
    end

    subgraph "Skill Logic (Natural Language Space)"
        SKILL["SKILL.md (Core Rules)"]
        PLAY["playbooks.md (Step-by-Step)"]
        RUBRIC["evidence-rubric.md (Confidence)"]
    end

    subgraph "Code Entity Space (MCP Tools)"
        OPEN["wireshark_open_file"]
        QUICK["wireshark_quick_analysis"]
        STATS["wireshark_stats_*"]
        DET["wireshark_detect_*"]
        FOLLOW["wireshark_follow_stream"]
    end

    PCAP --> OPEN
    GOAL --> SKILL
    SKILL --> PLAY
    PLAY --> OPEN
    OPEN --> QUICK
    QUICK --> STATS
    STATS --> DET
    DET --> FOLLOW
    FOLLOW --> RUBRIC
    RUBRIC --> REPORT["report-template.md (Final Output)"]
```
Sources: [skills/wireshark-traffic-analysis/SKILL.md:26-40](), [skills/wireshark-traffic-analysis/references/playbooks.md:3-10]()

## Analysis Modes and Playbooks

The skill defines four distinct operational modes, each with a dedicated playbook in `playbooks.md` [skills/wireshark-traffic-analysis/references/playbooks.md:7-10]().

| Mode | Goal | Key Tools Used |
| :--- | :--- | :--- |
| **Triage** | Rapid situational awareness and lead generation. | `wireshark_stats_protocol_hierarchy`, `wireshark_stats_endpoints`, `wireshark_stats_conversations` [skills/wireshark-traffic-analysis/references/playbooks.md:12-25]() |
| **Security** | Detection of malicious intent (exfiltration, beacons, scans). | `wireshark_detect_beaconing`, `wireshark_detect_port_scan`, `wireshark_extract_credentials` [skills/wireshark-traffic-analysis/references/playbooks.md:39-59]() |
| **Incident Response** | Timeline reconstruction and scoping of affected systems. | `wireshark_get_file_info`, `wireshark_get_packet_list` (for timestamps), `wireshark_follow_stream` [skills/wireshark-traffic-analysis/references/playbooks.md:73-89]() |
| **Troubleshoot** | Identifying root causes of latency, resets, or failures. | `wireshark_analyze_tcp_health`, `wireshark_stats_service_response_time`, `wireshark_stats_expert_info` [skills/wireshark-traffic-analysis/references/playbooks.md:103-121]() |

## Evidence Rubric and Confidence Scoring

To prevent "hallucinations" or over-confident guesses, the `evidence-rubric.md` provides a standardized framework for evaluating suspicious signals [skills/wireshark-traffic-analysis/references/evidence-rubric.md:1-3]().

### Confidence Labels
Analysts (and agents) must use four specific labels:
*   `confirmed`: Directly supported by unambiguous packet evidence.
*   `likely`: Multiple signals support the conclusion, but alternatives exist.
*   `possible`: Weak indicators; conclusion is unstable.
*   `unresolved`: The capture raises a question but provides no answer.
Sources: [skills/wireshark-traffic-analysis/references/evidence-rubric.md:11-18]()

### Signal Validation Mapping
The rubric maps specific suspicious behaviors to the corresponding MCP tools for confirmation:

**Behavior to Tool Mapping**
```mermaid
graph LR
    subgraph "Suspicious Signals"
        DNS["DNS Tunneling"]
        SCAN["Port Scanning"]
        CRED["Credential Exposure"]
        EXFIL["Data Exfiltration"]
    end

    subgraph "Validation Tools (Code Entities)"
        T1["wireshark_detect_dns_tunnel"]
        T2["wireshark_detect_port_scan"]
        T3["wireshark_extract_credentials"]
        T4["wireshark_stats_conversations"]
        T5["wireshark_follow_stream"]
    end

    DNS --> T1
    SCAN --> T2
    CRED --> T3
    EXFIL --> T4
    EXFIL --> T5
```
Sources: [skills/wireshark-traffic-analysis/references/evidence-rubric.md:51-56](), [skills/wireshark-traffic-analysis/references/evidence-rubric.md:72-77](), [skills/wireshark-traffic-analysis/references/evidence-rubric.md:88-93](), [skills/wireshark-traffic-analysis/references/evidence-rubric.md:110-116]()

## Reporting and Output Constraints

The skill enforces a specific output shape defined in `report-template.md`. This ensures that findings are actionable and reproducible [skills/wireshark-traffic-analysis/references/report-template.md:1-5]().

### Result Ceiling and Truncation
Because MCP tool results are stored in the conversation prefix, the `WiresharkMCP` application implements a result ceiling to prevent context window exhaustion.
*   `WIRESHARK_MCP_MAX_RESULT_CHARS`: Environment variable (default 8000) that caps the total characters in a tool response [src/wireshark_mcp/mcp_app.py:43-45]().
*   `cap_result_text`: A function that unwraps the JSON envelope, truncates the `data` field using `smart_truncate`, and rebuilds the envelope to ensure valid JSON is returned even when truncated [src/wireshark_mcp/mcp_app.py:78-124]().

### Key Reporting Requirements
*   **Evidence Standard**: Every finding must include at least two items from: the tool call, exact host/port/protocol, stream index, frame number, or display filter [skills/wireshark-traffic-analysis/SKILL.md:63-72]().
*   **Expert Info Warning**: `Expert Info` must be treated as a "lead generator," not a final verdict [skills/wireshark-traffic-analysis/SKILL.md:48](), [skills/wireshark-traffic-analysis/references/official-wireshark-notes.md:50-59]().

Sources: [skills/wireshark-traffic-analysis/SKILL.md:75-86](), [src/wireshark_mcp/mcp_app.py:1-21]()

---

# Page: Skill Distribution and Sync Pipeline

# Skill Distribution and Sync Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/sync_skills.py](scripts/sync_skills.py)
- [skills/manifest.json](skills/manifest.json)
- [skills/wireshark-traffic-analysis/agents/openai.yaml](skills/wireshark-traffic-analysis/agents/openai.yaml)
- [skills/wireshark-traffic-analysis/references/official-wireshark-notes.md](skills/wireshark-traffic-analysis/references/official-wireshark-notes.md)
- [tests/test_skill_distribution.py](tests/test_skill_distribution.py)

</details>



The **Skill Distribution and Sync Pipeline** manages the lifecycle of AI agent "skills"—structured sets of instructions, playbooks, and reference materials—ensuring they are consistently deployed across various developer environments. The pipeline automates the mirroring of canonical skill definitions into platform-specific hidden directories (`.github/` and `.claude/`) and maintains a centralized manifest for discovery and PyPI packaging.

## Pipeline Architecture

The synchronization process is driven by `scripts/sync_skills.py`, which treats the `skills/` directory as the source of truth. It propagates changes to mirror directories used by GitHub Copilot and Claude Desktop.

### Data Flow and Mirroring

The pipeline follows a unidirectional flow from the canonical skill directory to distribution targets.

```mermaid
graph TD
    subgraph "Canonical Space (Source of Truth)"
        [skills/wireshark-traffic-analysis] --> |"sync_skills.py"| CANON["skills/"]
    end

    subgraph "Code Entity Space (Distribution Targets)"
        CANON --> |"sync_tree()"| GITHUB[".github/skills/wireshark-traffic-analysis"]
        CANON --> |"sync_tree()"| CLAUDE[".claude/skills/wireshark-traffic-analysis"]
        CANON --> |"build_manifest()"| MANIFEST["skills/manifest.json"]
    end

    subgraph "Consumer Space"
        GITHUB --> |"Referenced by"| COPILOT[".github/copilot-instructions.md"]
        CLAUDE --> |"Auto-discovered by"| CLAUDE_APP["Claude Desktop"]
        MANIFEST --> |"Used by"| PYPI["PyPI Package / wireshark_mcp/skills/"]
    end
```

**Sources:**
- [scripts/sync_skills.py:10-14]()
- [scripts/sync_skills.py:60-73]()
- [skills/manifest.json:1-22]()

## Implementation Details

### Synchronization Logic (`sync_skills.py`)

The synchronization script performs three primary tasks: discovery, mirroring, and manifest generation.

1.  **Skill Discovery**: The `list_skill_dirs()` function scans the `skills/` directory for subdirectories containing a `SKILL.md` file [scripts/sync_skills.py:17-22]().
2.  **Atomic Mirroring**: The `sync_tree(source, destination)` function ensures that target directories are bit-for-bit copies of the source. It achieves this by calling `shutil.rmtree()` on the destination before performing a `shutil.copytree()` [scripts/sync_skills.py:25-28]().
3.  **Manifest Assembly**: The `build_manifest()` function constructs a JSON object that maps the internal structure of the skills for external tools [scripts/sync_skills.py:31-57]().

### Manifest Schema

The `manifest.json` file provides metadata required for different MCP clients to locate skill components.

| Field | Description | Example |
| :--- | :--- | :--- |
| `canonical_path` | The source of truth path in the repository. | `skills/wireshark-traffic-analysis` |
| `project_locations` | Directories where the skill is mirrored for IDE discovery. | `.github/skills/...` |
| `copilot` | Specific entry points for GitHub Copilot (instructions and prompts). | `.github/copilot-instructions.md` |
| `packaged_path` | The relative path used when the skill is bundled into the PyPI package. | `wireshark_mcp/skills/...` |

**Sources:**
- [scripts/sync_skills.py:31-57]()
- [skills/manifest.json:4-21]()

## Validation and Consistency

To prevent configuration drift, the system employs a strict validation suite in `tests/test_skill_distribution.py`. This ensures that any manual changes to mirrors or the manifest are caught during CI.

### Consistency Testing Workflow

```mermaid
graph TD
    subgraph "test_skill_mirrors_match_canonical"
        START1["Read Canonical Files"] --> MAP1["_relative_file_map(CANONICAL_DIR)"]
        MAP1 --> COMP1{"Compare with GITHUB_DIR"}
        MAP1 --> COMP2{"Compare with CLAUDE_DIR"}
        COMP1 --> |"Mismatch"| FAIL1["Assertion Error"]
        COMP2 --> |"Mismatch"| FAIL2["Assertion Error"]
    end

    subgraph "test_skill_manifest_lists_supported_locations"
        START2["Load manifest.json"] --> SCHEMA{"Check schema_version == 1"}
        SCHEMA --> LOCS{"Verify project_locations exist"}
        LOCS --> COPILOT_V{"Verify copilot instruction/prompt paths"}
    end
```

**Key Validation Functions:**
- `_relative_file_map(base)`: Recursively reads all files in a directory and generates a dictionary mapping relative paths to their UTF-8 content for exact comparison [tests/test_skill_distribution.py:13-18]().
- `test_skill_mirrors_match_canonical()`: Asserts that the file maps for the canonical, GitHub, and Claude directories are identical [tests/test_skill_distribution.py:21-28]().
- `test_skill_manifest_lists_supported_locations()`: Validates that the manifest correctly lists all required integration files, including the specific GitHub Copilot prompt files [tests/test_skill_distribution.py:31-45]().

**Sources:**
- [tests/test_skill_distribution.py:13-18]()
- [tests/test_skill_distribution.py:21-29]()
- [tests/test_skill_distribution.py:31-45]()

## PyPI Distribution

For PyPI-based installations, skills are moved into the `wireshark_mcp/` package namespace. The `packaged_path` attribute in `manifest.json` directs the `wireshark-mcp` CLI and internal resource loaders to find these files within the installed site-packages directory rather than the local repository root [skills/manifest.json:19-19]().

**Sources:**
- [scripts/sync_skills.py:50-50]()
- [skills/manifest.json:19-19]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_files.py](tests/test_files.py)
- [tests/test_installer.py](tests/test_installer.py)
- [tests/test_release_metadata.py](tests/test_release_metadata.py)

</details>



The Wireshark MCP test suite is designed to ensure the reliability of packet analysis tools and the integrity of the MCP server implementation across multiple platforms (macOS, Linux, Windows). It utilizes `pytest` with `pytest-asyncio` to handle the asynchronous nature of `tshark` command execution and MCP transport.

### Core Testing Strategy

The infrastructure relies on a **Mocking Pattern** to validate command construction without requiring a live Wireshark installation for every unit test. This is achieved through the `MockTSharkClient` [tests/conftest.py:13-83](), which inherits from the production `TSharkClient` but intercepts system calls to return predictable success envelopes.

#### Technical Stack
| Component | Implementation | Citation |
|:---|:---|:---|
| **Test Runner** | `pytest` | [pyproject.toml:40]() |
| **Async Support** | `pytest-asyncio` (auto mode) | [pyproject.toml:91-93]() |
| **Linting** | `ruff` | [pyproject.toml:58-72]() |
| **Type Checking** | `mypy` (strict mode) | [pyproject.toml:81-83]() |
| **Coverage** | `pytest-cov` (50% threshold) | [pyproject.toml:95-101]() |

### Test Infrastructure Overview
The following diagram illustrates how the testing entities relate to the production codebase.

**Testing Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        TSC["TSharkClient (tshark/client.py)"]
        MTSC["MockTSharkClient (tests/conftest.py)"]
        TR["ToolRegistry (server.py)"]
        INST["Installer (installer.py)"]
    end

    subgraph "Test Suite Space"
        UT["Unit Tests (tests/test_*.py)"]
        IT["Integration Tests (tests/test_server.py)"]
        DOCT["Doctor Tests (tests/test_installer.py)"]
    end

    MTSC -- "Inherits & Overrides" --> TSC
    UT -- "Uses Mock" --> MTSC
    IT -- "Validates" --> TR
    DOCT -- "Verifies" --> INST
```
Sources: [tests/conftest.py:10-13](), [tests/test_installer.py:28-58](), [CONTRIBUTING.md:48-63]()

### Mocking and Command Validation

To verify that complex tools (like `wireshark_detect_beaconing` or `wireshark_editcap_trim`) generate the correct CLI flags, tests inspect the `_commands` list in `MockTSharkClient` [tests/conftest.py:39-40]().

Specialized helper methods in the mock client allow for granular assertions:
*   `fields_requested()`: Extracts all `-e` tokens to ensure correct field names are passed to tshark [tests/conftest.py:41-51]().
*   `filters_applied()`: Extracts all `-Y` display filters [tests/conftest.py:53-58]().

**Command Validation Flow**
```mermaid
sequenceDiagram
    participant T as Test Case
    participant M as MockTSharkClient
    participant A as Tool Logic

    T->>A: Call Tool (e.g., editcap_trim)
    A->>M: _run_command(["editcap", "-A", ...])
    M->>M: Record command in self._commands
    M-->>A: Return JSON Success Envelope
    A-->>T: Return Result
    T->>M: Assert "-A" in self._last_cmd
```
Sources: [tests/conftest.py:71-83](), [tests/test_files.py:33-43]()

### Test Categories

The suite is divided into several functional categories to ensure full coverage of the MCP surface:

1.  **Tool Logic Tests**: Validates the translation of tool parameters into `tshark`, `editcap`, `mergecap`, `capinfos`, and `text2pcap` commands [tests/test_files.py:7-80]().
2.  **Installer & Environment Tests**: Verifies Python environment detection, virtual environment forwarding, and MCP configuration generation for various clients [tests/test_installer.py:28-112]().
3.  **Metadata & Policy Tests**: Ensures version consistency between `pyproject.toml` and the package, and validates that `SECURITY.md` targets the correct major version [tests/test_release_metadata.py:18-29]().
4.  **Client Integration Tests**: Uses `sandboxed_client` fixtures to test path validation and security boundaries [tests/conftest.py:114-117]().

For a detailed breakdown of specific test modules, see [Unit and Integration Tests](#7.1).

### CI/CD and Quality Gates

All PRs must pass a standardized quality pipeline defined in `CONTRIBUTING.md` [CONTRIBUTING.md:24-40]():
*   **Linting**: `ruff check` ensures adherence to style rules.
*   **Formatting**: `ruff format` enforces consistent indentation and line lengths.
*   **Type Safety**: `mypy` validates strict type hints across the `wireshark_mcp` package.
*   **Coverage**: The project maintains a minimum 50% coverage requirement [pyproject.toml:99]().

For details on the automation workflows, see [CI/CD and Release Pipeline](#7.2).

Sources: [pyproject.toml:95-101](), [CONTRIBUTING.md:24-40](), [tests/test_installer.py:1-25]()

---

# Page: Unit and Integration Tests

# Unit and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.well-known/mcp/server.json](.well-known/mcp/server.json)
- [server.json](server.json)
- [src/wireshark_mcp/tools/anomaly.py](src/wireshark_mcp/tools/anomaly.py)
- [src/wireshark_mcp/tools/forensics.py](src/wireshark_mcp/tools/forensics.py)
- [tests/test_advanced.py](tests/test_advanced.py)
- [tests/test_anomaly.py](tests/test_anomaly.py)
- [tests/test_concurrency.py](tests/test_concurrency.py)
- [tests/test_forensics.py](tests/test_forensics.py)
- [tests/test_public_tool_surface.py](tests/test_public_tool_surface.py)
- [tests/test_readme_accuracy.py](tests/test_readme_accuracy.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_tool_references.py](tests/test_tool_references.py)

</details>



The Wireshark MCP test suite is designed to ensure the reliability of the asynchronous `tshark` interface, the accuracy of protocol analysis heuristics, and the stability of the Model Context Protocol (MCP) tool surface. The infrastructure utilizes `pytest` and `pytest-asyncio` to handle the asynchronous nature of packet analysis and MCP communication.

## Testing Architecture

The test suite is built around a "Mock TShark Client" pattern, allowing for deep validation of command construction without requiring a live Wireshark installation during unit tests.

### Code Entity Mapping

| System Concept | Code Entity | Role |
|:---|:---|:---|
| **Mock Interface** | `MockTSharkClient` [tests/conftest.py]() | Captures generated CLI arguments for assertion. |
| **Command Validation** | `TestDecodeAs` [tests/test_advanced.py:9-29]() | Verifies `-d` flag injection for custom dissectors. |
| **Surface Stability** | `test_full_server_exposes_a_stable_tool_surface` [tests/test_public_tool_surface.py:71-102]() | Prevents accidental tool count drift. |
| **Concurrency Guard** | `TestConcurrentQuickAnalysis` [tests/test_concurrency.py:27-38]() | Ensures `asyncio.gather` is used for performance. |

### Component Interaction Flow

The following diagram illustrates how tests bridge the gap between the high-level MCP Tool surface and the low-level TShark command generation.

**Test Execution Flow**
```mermaid
graph TD
    subgraph "Test Space"
        A["pytest"] --> B["MockTSharkClient"]
    end

    subgraph "Code Entity Space"
        B -- "Injected into" --> C["ToolRegistry"]
        C -- "Calls" --> D["make_anomaly_tools"]
        D -- "Invokes" --> E["wireshark_detect_beaconing"]
        E -- "Calls async" --> F["client.extract_fields"]
    end

    subgraph "Validation Space"
        F -- "Generates" --> G["tshark -e ip.src -e frame.time_epoch"]
        G -- "Captured by" --> B
        B -- "Asserted in" --> H["TestBeaconDetection"]
    end
```
**Sources:** [tests/test_anomaly.py:10-36](), [src/wireshark_mcp/tools/anomaly.py:31-42]()

---

## Anomaly and Forensics Tests

These tests validate the statistical and heuristic logic used to detect threats in traffic.

### Anomaly Detection (`test_anomaly.py`)
Tests in this module verify the connection timing analysis used for beacon detection and the outbound volume calculations for exfiltration detection.
*   **Jitter Computation**: Validates `_compute_jitter` [src/wireshark_mcp/tools/anomaly.py:16-23]() against perfectly periodic intervals (jitter = 0.0) and high-variance intervals [tests/test_anomaly.py:38-58]().
*   **Beacon Field Extraction**: Ensures `wireshark_detect_beaconing` requests exactly the fields required for timing analysis: `ip.src`, `ip.dst`, `tcp.dstport`, and `frame.time_epoch` [tests/test_anomaly.py:14-36]().
*   **Exfiltration Logic**: Confirms that exfiltration checks apply filters to exclude private IP ranges (RFC1918) when calculating outbound TCP volumes [tests/test_anomaly.py:92-105]().

### Forensics (`test_forensics.py`)
Focuses on TLS fingerprinting and file signature scanning.
*   **JA3/JA3S Separation**: Regression tests ensure that JA3 (Client Hello) and JA3S (Server Hello) are queried using separate passes with correct `tls.handshake.type` filters [tests/test_forensics.py:59-80]().
*   **Signature Matching**: Verifies that `wireshark_scan_file_signatures` correctly reports hits based on packet counts rather than just the presence of a magic byte definition [tests/test_forensics.py:17-42]().
*   **User Fingerprints**: Confirms the system correctly loads external JSON databases from `~/.wireshark-mcp/fingerprints/` while ensuring no default list is bundled in the package [tests/test_forensics.py:82-121]().

**Sources:** [tests/test_anomaly.py:1-147](), [tests/test_forensics.py:1-145](), [src/wireshark_mcp/tools/forensics.py:18-48]()

---

## Registry and Tool Surface Stability

The `ToolRegistry` is responsible for advertising the correct tools to the LLM based on the active profile.

### Protocol Recommendations
The registry provides a recommendation engine that maps detected protocols to specific tool calls.
*   **Mapping Logic**: `TestRecommendations` verifies that detecting `http` recommends `wireshark_extract_http_requests`, while `tls` recommends `wireshark_analyze_protocol(protocol="tls_handshakes")` [tests/test_registry.py:79-134]().
*   **Consistency**: `test_every_protocol_recommendation_is_registered` ensures that no recommendation points to a tool name that doesn't exist in the catalog [tests/test_public_tool_surface.py:103-114]().

### Surface Constraints
To prevent "context window bloat," the tool surface is strictly capped.
*   **Tool Count**: `test_full_server_exposes_a_stable_tool_surface` asserts that the total number of registered tools does not exceed 51 [tests/test_public_tool_surface.py:71-102]().
*   **Profile Parity**: `test_profile_table_matches_the_real_profiles` cross-references the actual tool counts in the `full`, `analysis`, and `core` profiles against the numbers documented in the `README.md` [tests/test_readme_accuracy.py:87-103]().

**Sources:** [tests/test_registry.py:39-77](), [tests/test_public_tool_surface.py:71-124](), [tests/test_readme_accuracy.py:1-117]()

---

## Advanced Command Execution

Tests in `test_advanced.py` validate the `TSharkClient` mixins for complex Wireshark operations.

| Test Class | Functionality Tested | Key CLI Flag |
|:---|:---|:---|
| `TestDecodeAs` | Custom protocol dissector overrides | `-d` [tests/test_advanced.py:11-23]() |
| `TestProtocolPrefs` | Global preference overrides (e.g., TCP desegmentation) | `-o` [tests/test_advanced.py:30-39]() |
| `TestDecryptTls` | Keylog-based TLS decryption | `tls.keylog_file` [tests/test_advanced.py:47-53]() |
| `TestDecryptWpa` | Password-based WPA decryption | `wlan.enable_decryption` [tests/test_advanced.py:55-60]() |
| `TestFlowGraph` | Network flow sequence generation | `-z flow` [tests/test_advanced.py:75-80]() |

**Sources:** [tests/test_advanced.py:1-122]()

---

## Server and Concurrency Tests

### Bootstrap and Environment
`test_server.py` validates the entry point and platform-specific configurations.
*   **Windows Event Loop**: Ensures `WindowsProactorEventLoopPolicy` is applied on Windows to support subprocess pipes, but remains a no-op on Darwin/Linux [tests/test_server.py:9-51]().
*   **CLI Routing**: Verifies that subcommands like `install`, `doctor`, and `serve` are correctly routed to their respective handlers [tests/test_server.py:57-181]().

### Concurrency Validation
Since packet analysis is I/O bound, many tools execute multiple `tshark` calls in parallel.
*   **Quick Analysis**: `test_quick_analysis_runs_concurrently` uses a `SlowMockClient` to verify that 7 concurrent fetches complete in roughly the time of a single call (~0.04s vs ~0.14s sequential) [tests/test_concurrency.py:27-38]().
*   **TCP Health**: Similar validation for `wireshark_analyze_tcp_health`, which performs 8 concurrent checks [tests/test_concurrency.py:40-57]().

**Sources:** [tests/test_server.py:1-240](), [tests/test_concurrency.py:1-57]()

---

# Page: CI/CD and Release Pipeline

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [homebrew/.github/scripts/generate_formula.py](homebrew/.github/scripts/generate_formula.py)
- [homebrew/.github/workflows/build-bottles.yml](homebrew/.github/workflows/build-bottles.yml)
- [homebrew/.github/workflows/bump-formula.yml](homebrew/.github/workflows/bump-formula.yml)
- [tests/test_release_metadata.py](tests/test_release_metadata.py)

</details>



The Wireshark MCP project utilizes GitHub Actions to automate code quality enforcement, cross-platform testing, and multi-channel distribution (PyPI and Homebrew). The pipeline ensures that every commit meets linting standards, passes a rigorous test suite across multiple Python versions and operating systems, and packages all necessary assets—including the skills system—correctly.

### CI Workflow: Linting and Testing

The `CI` workflow is triggered on pushes to `master`, `main`, or `codex/**` branches, and on all pull requests to `master` or `main` [.github/workflows/ci.yml:3-8](). It is divided into three primary functional areas: static analysis, cross-platform unit testing, and Linux-based integration testing.

#### Static Analysis and Quality Gates
The `lint` job executes on `ubuntu-latest` and performs the following checks:
*   **Ruff**: Performs linting and formatting checks on `src/` and `tests/` [.github/workflows/ci.yml:26-30]().
*   **Mypy**: Conducts type checking for the `wireshark_mcp` package [.github/workflows/ci.yml:32-33]().
*   **Pip-audit**: Scans dependencies for known security vulnerabilities [.github/workflows/ci.yml:35-38]().

#### Cross-Platform Test Matrix
The `test` job runs a matrix across `ubuntu-latest`, `windows-latest`, and `macos-latest` using Python versions 3.10 through 3.13 [.github/workflows/ci.yml:41-46]().
*   **Coverage**: Tests are executed via `pytest` with a mandatory minimum coverage threshold of 50% for the `wireshark_mcp` package [.github/workflows/ci.yml:61-63]().
*   **Compilation**: A final check uses `python -m compileall` to ensure no syntax errors exist in the source tree [.github/workflows/ci.yml:65-66]().

#### Linux Integration Smoke Tests
Because `tshark` is a system dependency, the `integration-linux` job installs the `tshark` binary via `apt-get` on a Linux runner [.github/workflows/ci.yml:83-87](). It specifically targets tests marked with `real_tshark` to validate the `TSharkClient` interaction with the actual binary [.github/workflows/ci.yml:89-91]().

**Sources:** [.github/workflows/ci.yml:1-91](), [CONTRIBUTING.md:24-40]()

---

### Packaging and Release Pipeline

The release process is split between PyPI distribution and a downstream Homebrew tap update.

#### PyPI Release and Smoke Testing
The `Publish to PyPI` workflow triggers upon the publication of a GitHub Release [.github/workflows/publish.yml:3-5](). 
1.  **Build**: The package is built using `python -m build` [.github/workflows/publish.yml:28-29]().
2.  **Skill Validation**: A critical step validates that the `.whl` file contains the skills system, specifically checking for `SKILL.md` [.github/workflows/publish.yml:31-33]().
3.  **CLI Smoke Test**: The workflow installs the built wheel and executes `wireshark-mcp --version`, `wireshark-mcp doctor`, and `wireshark-mcp clients` to ensure the entry points and diagnostic tools function in a production-like environment [.github/workflows/publish.yml:35-48]().
4.  **Trusted Publishing**: The package is uploaded to PyPI using OpenID Connect (OIDC) trusted publishing [.github/workflows/publish.yml:50-51]().

#### Homebrew Automation
Once the PyPI release is successful, the pipeline triggers a `repository_dispatch` to the `homebrew-wireshark-mcp` repository [.github/workflows/publish.yml:57-69]().

**Sources:** [.github/workflows/publish.yml:1-70](), [.github/workflows/ci.yml:93-134]()

---

### Homebrew Formula and Bottle Building

The Homebrew distribution is managed via a dedicated automation suite that handles formula generation and binary "bottle" compilation for macOS.

#### Formula Generation
The `generate_formula.py` script automates the creation of the Ruby formula. It creates a temporary virtual environment, installs the new version of `wireshark-mcp`, and uses `pip list` to resolve the full dependency tree into Homebrew `resource` blocks [homebrew/.github/scripts/generate_formula.py:83-114]().

#### Bottle Building Workflow
When a new formula is pushed to the tap, the `Build Bottles` workflow triggers [homebrew/.github/workflows/build-bottles.yml:3-6]().
1.  **Matrix Build**: It builds bottles for `arm64_sequoia` and `arm64_sonoma` [homebrew/.github/workflows/build-bottles.yml:13-20]().
2.  **JSON Merge**: The workflow downloads all platform-specific artifacts and merges their metadata into the formula using `brew bottle --merge` [homebrew/.github/workflows/build-bottles.yml:67-84]().
3.  **Release**: The compiled `.tar.gz` bottles are uploaded to a GitHub Release in the tap repository [homebrew/.github/workflows/build-bottles.yml:86-92]().

**Sources:** [homebrew/.github/scripts/generate_formula.py:1-129](), [homebrew/.github/workflows/build-bottles.yml:1-102](), [homebrew/.github/workflows/bump-formula.yml:1-58]()

---

### Data Flow: Release Lifecycle

The following diagram illustrates the flow from a developer tagging a release to the final availability of binaries on PyPI and Homebrew.

**Release Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Main Repository"
        TAG["git tag vX.Y.Z"] --> RELEASE["GitHub Release Published"]
        RELEASE --> PUB_WF["publish.yml"]
        
        subgraph "publish.yml steps"
            BUILD["python -m build"] --> VALIDATE["Validate SKILL.md in Wheel"]
            VALIDATE --> SMOKE["CLI Smoke Tests (doctor/version)"]
            SMOKE --> PYPI["PyPI (Trusted Publishing)"]
        end
    end

    PYPI --> DISPATCH["repository_dispatch (new-release)"]

    subgraph "Homebrew Tap Repository"
        DISPATCH --> BUMP_WF["bump-formula.yml"]
        BUMP_WF --> GEN_SCRIPT["generate_formula.py"]
        GEN_SCRIPT --> FORMULA["Update Formula/wireshark-mcp.rb"]
        FORMULA --> BOTTLE_WF["build-bottles.yml"]
        
        subgraph "build-bottles.yml matrix"
            MACOS_14["macOS 14 (Sonoma)"]
            MACOS_15["macOS 15 (Sequoia)"]
        end
        
        MACOS_14 --> MERGE["brew bottle --merge"]
        MACOS_15 --> MERGE
        MERGE --> FINAL_FORMULA["Final Formula with Bottle Block"]
    end
```
**Sources:** [.github/workflows/publish.yml:50-69](), [homebrew/.github/workflows/bump-formula.yml:6-12](), [homebrew/.github/workflows/build-bottles.yml:13-22]()

---

### Release Metadata Validation

The project includes specific tests to ensure version consistency across the codebase. `test_release_versions_match_across_metadata_files` verifies that the version string in `wireshark_mcp/__init__.py` matches the version defined in `pyproject.toml` [tests/test_release_metadata.py:18-20](). Additionally, the `test_security_policy_targets_the_active_major_line` ensures that `SECURITY.md` correctly reflects the supported version range (currently 1.x) [tests/test_release_metadata.py:23-28]().

**Sources:** [tests/test_release_metadata.py:1-29](), [SECURITY.md:5-10]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/sync_skills.py](scripts/sync_skills.py)
- [skills/manifest.json](skills/manifest.json)
- [src/wireshark_mcp/profiles.py](src/wireshark_mcp/profiles.py)
- [src/wireshark_mcp/tool_annotations.py](src/wireshark_mcp/tool_annotations.py)
- [src/wireshark_mcp/tools/anomaly.py](src/wireshark_mcp/tools/anomaly.py)
- [src/wireshark_mcp/tools/forensics.py](src/wireshark_mcp/tools/forensics.py)
- [src/wireshark_mcp/tools/formatting.py](src/wireshark_mcp/tools/formatting.py)
- [src/wireshark_mcp/tools/ics.py](src/wireshark_mcp/tools/ics.py)
- [src/wireshark_mcp/tools/iot.py](src/wireshark_mcp/tools/iot.py)
- [src/wireshark_mcp/tools/protocol.py](src/wireshark_mcp/tools/protocol.py)
- [src/wireshark_mcp/tools/registry.py](src/wireshark_mcp/tools/registry.py)
- [src/wireshark_mcp/tools/threat.py](src/wireshark_mcp/tools/threat.py)
- [src/wireshark_mcp/tshark/client.py](src/wireshark_mcp/tshark/client.py)
- [tests/test_advanced.py](tests/test_advanced.py)
- [tests/test_anomaly.py](tests/test_anomaly.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_forensics.py](tests/test_forensics.py)
- [tests/test_skill_distribution.py](tests/test_skill_distribution.py)

</details>



This page defines codebase-specific terms, domain jargon, and abbreviations used throughout the Wireshark MCP project. It serves as a technical reference for onboarding engineers to understand the internal nomenclature and how these concepts map to implementation.

## Core Concepts

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Envelope** | The canonical JSON structure used to wrap all tool outputs, ensuring a consistent interface for LLMs and preventing raw binary/TSV data from being misparsed. | [src/wireshark_mcp/tshark/client.py:73-85]() |
| **Mixin Architecture** | The design pattern used to compose the `WiresharkSuiteClient` from specialized functional modules (Packets, Stats, Extraction, etc.). | [src/wireshark_mcp/tshark/client.py:27-35]() |
| **Tool Profile** | A configuration-driven filter (`full`, `analysis`, `core`) that determines which tools are advertised to the MCP client to manage context window costs. | [README.md:103-113]() |
| **Recommendation Engine** | A logic layer in `wireshark_open_file` that suggests specific tools based on the protocol hierarchy detected in a pcap. | [src/wireshark_mcp/tools/registry.py:38-156]() |
| **Result Cache** | An LRU cache keyed by file path, mtime, and command arguments to prevent redundant `tshark` executions. | [src/wireshark_mcp/tshark/client.py:65-65]() |

### Data Flow: Natural Language to Tool Execution

The following diagram bridges the "Natural Language Space" (user intent) to the "Code Entity Space" (specific functions and classes).

**Intent to Entity Mapping**
```mermaid
graph TD
    User["User: 'Analyze this pcap'"] -- "1. Intent" --> FastMCP["FastMCP App"]
    FastMCP -- "2. Dispatch" --> ToolRegistry["ToolRegistry.register()"]
    
    subgraph "Code Entity Space"
        ToolRegistry --> WOF["wireshark_open_file"]
        WOF -- "3. Inspect" --> TSClient["TSharkClient.get_file_info()"]
        WOF -- "4. Recommend" --> PTM["PROTOCOL_TOOL_MAP"]
        PTM -- "5. Suggest" --> WAP["wireshark_analyze_protocol"]
    end
    
    WAP -- "6. Execute" --> Handlers["ProtocolHandlers (e.g., _modbus, _tls_handshakes)"]
    Handlers -- "7. Wrap" --> Envelope["_ok() Envelope"]
```
Sources: [src/wireshark_mcp/tools/registry.py:159-204](), [src/wireshark_mcp/tools/ics.py:12-157](), [src/wireshark_mcp/tshark/client.py:73-85]()

---

## Domain Terms & Jargon

### Beaconing
A periodic communication pattern typically associated with Command and Control (C2) traffic. In this codebase, it is detected by calculating the **Jitter Coefficient**.
*   **Implementation:** `_compute_jitter` calculates `stddev / mean` of connection intervals. A value near 0.0 indicates high periodicity.
*   **Code:** [src/wireshark_mcp/tools/anomaly.py:16-23]()
*   **Tests:** [tests/test_anomaly.py:38-58]()

### JA3 / JA3S Fingerprinting
A method for fingerprinting TLS clients (JA3) and servers (JA3S) by hashing fields in the `Client Hello` and `Server Hello` messages.
*   **Implementation:** `wireshark_extract_fingerprints` runs two separate `tshark` passes because JA3 requires `tls.handshake.type == 1` and JA3S requires `type == 2`.
*   **Database:** Loaded from `~/.wireshark-mcp/fingerprints/*.json`.
*   **Code:** [src/wireshark_mcp/tools/forensics.py:54-115]()
*   **Sources:** [tests/test_forensics.py:59-145]()

### Protocol Handler
A specialized async function designed to extract domain-specific fields for a single protocol (e.g., S7comm, Modbus, MQTT).
*   **Implementation:** These are gathered via `make_protocol_handlers`, `make_ics_handlers`, and `make_iot_handlers`.
*   **Logic:** They map human-readable requests to complex `tshark` display filters and field extractions.
*   **Code:** [src/wireshark_mcp/tools/ics.py:12-157](), [src/wireshark_mcp/tools/iot.py:12-136]()

### Sandbox (Path Sandbox)
A security feature that restricts `tshark` and other binaries to reading/writing files only within specific allowed directories.
*   **Implementation:** Managed by `ValidationMixin` and enforced in `TSharkClient.__init__`.
*   **Code:** [src/wireshark_mcp/tshark/client.py:67-70]()
*   **Tests:** [tests/test_client.py:47-80]()

---

## Technical Component Interaction

This diagram illustrates the relationship between the high-level MCP tools and the underlying `TSharkClient` mixin architecture.

**Tool to Mixin Interaction**
```mermaid
graph TD
    subgraph "MCP Tool Layer"
        DetectBeacon["wireshark_detect_beaconing"]
        ExtractFields["wireshark_extract_fields"]
        TCPHealth["wireshark_analyze_tcp_health"]
    end

    subgraph "WiresharkSuiteClient (TSharkClient)"
        EM["ExtractionMixin.extract_fields()"]
        PM["PacketsMixin.get_packet_list()"]
        SM["StatsMixin.get_protocol_stats()"]
    end

    DetectBeacon -- "Calls" --> EM
    ExtractFields -- "Calls" --> EM
    TCPHealth -- "Calls" --> PM
    TCPHealth -- "Calls" --> EM

    EM -- "Runs" --> RC["_run_command()"]
    PM -- "Runs" --> RC
    RC -- "Consults" --> Cache["ResultCache"]
```
Sources: [src/wireshark_mcp/tshark/client.py:27-35](), [src/wireshark_mcp/tools/anomaly.py:34-42](), [src/wireshark_mcp/tools/protocol.py:25-79]()

---

## Abbreviations

*   **C2:** Command and Control.
*   **ICS / SCADA:** Industrial Control Systems / Supervisory Control and Data Acquisition (e.g., Modbus, S7comm). [src/wireshark_mcp/tools/ics.py:1-3]()
*   **IOT:** Internet of Things (e.g., CoAP, Zigbee). [src/wireshark_mcp/tools/iot.py:1-3]()
*   **TSV:** Tab-Separated Values. The default format for `tshark -T fields`. [src/wireshark_mcp/tools/formatting.py:60-90]()
*   **LRU:** Least Recently Used. The eviction policy for the `ResultCache`. [src/wireshark_mcp/tshark/cache.py:1-20]()

Sources: [src/wireshark_mcp/tools/anomaly.py](), [src/wireshark_mcp/tools/registry.py](), [src/wireshark_mcp/tshark/client.py](), [src/wireshark_mcp/tools/ics.py](), [src/wireshark_mcp/tools/iot.py](), [tests/test_anomaly.py](), [tests/test_forensics.py](), [tests/test_client.py]()