# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binary_ninja_headless_mcp.py](binary_ninja_headless_mcp.py)
- [binary_ninja_headless_mcp/__init__.py](binary_ninja_headless_mcp/__init__.py)

</details>



## Purpose and Scope

`binary-ninja-headless-mcp` is a headless Model Context Protocol (MCP) server that exposes deep [Binary Ninja](https://binary.ninja/) reverse-engineering capabilities to AI agents via JSON-RPC, alongside a comprehensive command-line client (`binja_cli`) [README.md:1-3, README.md:21](). It is designed for containerized or sandboxed environments where an AI agent requires programmatic control over binary analysis, disassembly, intermediate language (IL) lifting, patching, typing, and cross-reference queries without a graphical user interface [README.md:5, README.md:11]().

For core package components and initialization routines, see `binary_ninja_headless_mcp/__init__.py:1-12` and `binary_ninja_headless_mcp.py:1-10`.

Sources: [README.md:1-25](), [binary_ninja_headless_mcp/__init__.py:1-11]()

---

## Architecture Map

The system bridges external AI agents and command-line operators to Binary Ninja's core analysis engine through a structured MCP JSON-RPC protocol layer and a stateful backend bridge.

```mermaid
graph TD
    subgraph "Client Space"
        Agent[""AI Agent / MCP Client""]
        CLI[""binja_cli (binary_ninja_headless_mcp.cli)""]
    end

    subgraph "Transport & Protocol Layer"
        Stdio[""Stdio Transport (serve_stdio)""]
        Tcp[""TCP Transport (serve_tcp)""]
        Server[""SimpleMcpServer (binary_ninja_headless_mcp.server)""]
    end

    subgraph "Backend Bridge Layer"
        Backend[""BinjaBackend (binary_ninja_headless_mcp.backend)""]
        FakeBackend[""Fake Backend (binary_ninja_headless_mcp.fake_binja)""]
    end

    subgraph "Analysis Engine"
        BinjaAPI[""Binary Ninja Python API (binaryninja)""]
    end

    Agent -->|JSON-RPC via Stdio/TCP| Stdio
    Agent -->|JSON-RPC via Stdio/TCP| Tcp
    CLI -->|MCP Wire Protocol| Stdio
    CLI -->|MCP Wire Protocol| Tcp
    Stdio --> Server
    Tcp --> Server
    Server -->|Tool Dispatch| Backend
    Backend -->|Native API Calls| BinjaAPI
    Backend -.->|"--fake-backend mode"| FakeBackend
```
*Figure 1: High-level architecture map of the binary-ninja-headless-mcp stack.*

Sources: [README.md:16-25](), [binary_ninja_headless_mcp/__init__.py:1-11]()

---

## Child Pages and Sub-Topics

This repository is organized into distinct functional layers, detailed in the following child pages:

- [Getting Started and Configuration](#1.1) — Installation via `pyproject.toml`, entry points (`binary_ninja_headless_mcp`, `binja_cli`), transport configurations (`stdio` vs `tcp`), `--fake-backend` mode execution, environment variables, and sample fixtures like `samples/ls`.
- [Repository Layout and Docs](#1.2) — Package structure tour, test suites, fixtures, core documentation files (`README.md`, `BINJA_CLI.md`, `CLI_VERIFICATION.md`), license configuration, and `.gitignore` rules.

Sources: [README.md:26-45](), [README.md:170-177]()

---

# Page: Getting Started and Configuration

# Getting Started and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binary_ninja_headless_mcp/cli.py](binary_ninja_headless_mcp/cli.py)
- [pyproject.toml](pyproject.toml)
- [samples/ls](samples/ls)
- [tests/test_backend_advanced.py](tests/test_backend_advanced.py)
- [tests/test_registry_consistency.py](tests/test_registry_consistency.py)

</details>



## Purpose and Scope
This document covers installation procedures, entrypoint definitions, transport configurations (`stdio` and `tcp`), runtime modes including the license-free `--fake-backend` flag, environment variables, and sample binary usage within the `binary-ninja-headless-mcp` codebase. 

---

## 1. Installation via `pyproject.toml`

The package is configured as a standard Python project using `setuptools`. It specifies a minimum Python version of `3.11` and declares package entrypoints under `[project.scripts]` [pyproject.toml:5-28](). 

To install the package locally from the repository root:
```bash
pip install .
```
Alternatively, install directly from the remote repository URL:
```bash
pip install git+https://github.com/mrphrazer/binary-ninja-headless-mcp.git
```

Sources: [pyproject.toml:1-29](), [README.md:32-44]()

---

## 2. Package Entrypoints

The package exposes four console script entrypoints [pyproject.toml:24-28]() mapping to CLI and server runners:

* `binary_ninja_headless_mcp` / `binary-ninja-headless-mcp`: Maps to `binary_ninja_headless_mcp.cli:main`, responsible for launching the MCP server over `stdio` or `tcp` [pyproject.toml:27-28](), [binary_ninja_headless_mcp/cli.py:48-66]().
* `binja_cli` / `binja-cli`: Maps to `binary_ninja_headless_mcp.binja_cli:main`, providing the command-line client for interacting with the MCP server [pyproject.toml:25-26]().

### Diagram: Entrypoint Execution Flow
```mermaid
graph TD
    A["UserCommand"] --> B["binja_cli" / "binary_ninja_headless_mcp"]
    B --> C["pyproject.toml [project.scripts]"]
    C --> D["binary_ninja_headless_mcp.cli:main"]
    C --> E["binary_ninja_headless_mcp.binja_cli:main"]
    D --> F["binary_ninja_headless_mcp/cli.py"]
    E --> G["binary_ninja_headless_mcp/binja_cli.py"]

    subCode["Code Entity Space"]
    style subCode fill:none,stroke:none
```
Sources: [pyproject.toml:24-28](), [binary_ninja_headless_mcp/cli.py:48-66]()

---

## 3. Command-Line Arguments and Configuration (`cli.py`)

The server configuration parameters are parsed via `build_parser()` in `binary_ninja_headless_mcp/cli.py` [binary_ninja_headless_mcp/cli.py:15-30]():

| Argument | Default | Description |
| :--- | :--- | :--- |
| `--transport` | `stdio` | Transport mechanism (`stdio` or `tcp`) [binary_ninja_headless_mcp/cli.py:18-22]() |
| `--host` | `127.0.0.1` | Binding IP address for TCP transport [binary_ninja_headless_mcp/cli.py:23]() |
| `--port` | `8765` | Listening port for TCP transport [binary_ninja_headless_mcp/cli.py:24]() |
| `--fake-backend` | `False` | Forces the use of the mock fake backend instead of the real Binary Ninja API [binary_ninja_headless_mcp/cli.py:25-29]() |

### Diagram: Server Startup Sequence
```mermaid
sequenceDiagram
    participant User as "User / Agent"
    participant CLI as "binary_ninja_headless_mcp.cli:main"
    participant Parser as "build_parser"
    participant Loader as "load_binja_module"
    participant Backend as "BinjaBackend"
    participant Server as "SimpleMcpServer"

    User->>CLI: "Execute CLI / Python script"
    CLI->>Parser: "parse_args(argv)"
    Parser-->>CLI: "Namespace(transport, host, port, fake_backend)"
    CLI->>Loader: "load_binja_module(args.fake_backend)"
    Loader-->>CLI: "bn_module (binaryninja or fake)"
    CLI->>Backend: "BinjaBackend(bn_module)"
    CLI->>Server: "SimpleMcpServer(backend)"
    
    alt Transport == tcp
        CLI->>Server: "serve_tcp(args.host, args.port)"
    else Transport == stdio
        CLI->>Server: "serve_stdio()"
    end
```
Sources: [binary_ninja_headless_mcp/cli.py:15-66]()

---

## 4. Transports (`stdio` vs `tcp`)

The server supports two communication transports handled in `cli.py` [binary_ninja_headless_mcp/cli.py:57-65]():
* **`stdio`**: Uses standard input and output streams. This is the default transport utilized by AI agent hosts such as Claude Code [README.md:72-76]().
* **`tcp`**: Binds to a specified host and port (default `127.0.0.1:8765`), printing connection status to `sys.stderr` before entering the socket serving loop [binary_ninja_headless_mcp/cli.py:57-63]().

Sources: [binary_ninja_headless_mcp/cli.py:57-65](), [README.md:72-82]()

---

## 5. The `--fake-backend` Mode and Environment Variables

To allow testing, CI pipelines, and deployments without a valid Binary Ninja commercial license, the server provides a fake backend implementation [README.md:24-30]().

`load_binja_module()` checks both the CLI flag and the environment variable `BINARY_NINJA_HEADLESS_MCP_FAKE_BACKEND` [binary_ninja_headless_mcp/cli.py:33-35]():

```python
def load_binja_module(use_fake: bool) -> ModuleType:
    if use_fake or os.environ.get("BINARY_NINJA_HEADLESS_MCP_FAKE_BACKEND") == "1":
        return make_fake_module()  # type: ignore[return-value]
...
```

If neither is set, it attempts to import the real `binaryninja` module [binary_ninja_headless_mcp/cli.py:37-45]():
* If the import fails due to an absent installation, a `RuntimeError` is raised advising the user to configure Binary Ninja or specify `--fake-backend` [binary_ninja_headless_mcp/cli.py:40-44]().

Sources: [binary_ninja_headless_mcp/cli.py:33-46](), [README.md:24-30]()

---

## 6. Sample Binaries (`samples/ls`)

The repository includes sample fixtures such as `samples/ls` for validating analytical workflows and running integration tests [README.md:124](), [samples/ls:1]() [tool.setuptools.package-data] [pyproject.toml:38-39](). When initializing sessions or verifying client commands, paths relative to the repository root (e.g., `samples/ls`) resolve correctly when the working directory is set to the repository root [README.md:124]().

Sources: [pyproject.toml:38-39](), [samples/ls:1](), [README.md:124]()

---

# Page: Repository Layout and Docs

# Repository Layout and Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [BINJA_CLI.md](BINJA_CLI.md)
- [CLI_VERIFICATION.md](CLI_VERIFICATION.md)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This page provides a technical tour of the repository layout, package structure, test assets, documentation suite (`README`, `BINJA_CLI.md`, `CLI_VERIFICATION.md`), license terms, and exclusion rules (`.gitignore`). It details how the source tree, documentation artifacts, and ignore policies support development, headless Binary Ninja integration, and verifiable CLI testing.

---

## Package and Repository Structure

The repository organizes its core MCP server logic, CLI client, test suites, fixtures, and documentation into a structured layout designed for package distribution and headless execution.

- **`binary_ninja_headless_mcp/`**: Contains the primary Python package, including JSON-RPC transport handling, tool catalog definitions, the stateful `BinjaBackend`, and the `binja_cli` client implementation.
- **`tests/`**: Houses the test suites, mock fake backends, fuzzers (`McpFeatureFuzzer`, `LifecycleFuzzer`), and test fixtures.
- **Root Documentation**: Key Markdown references detailing CLI commands, verification evidence, and repository setup.

```mermaid
graph TD
    Repo["Repository Root"] --> GitIgnore[".gitignore"]
    Repo --> License["LICENSE"]
    Repo --> BinjaCliDoc["BINJA_CLI.md"]
    Repo --> CliVerifyDoc["CLI_VERIFICATION.md"]
    Repo --> Pkg["binary_ninja_headless_mcp/"]
    Repo --> Tests["tests/"]

    Pkg --> ServerCode["SimpleMcpServer & Transports"]
    Pkg --> CatalogCode["catalog.py & TOOL_DEFINITIONS"]
    Pkg --> BackendCode["BinjaBackend & LifecycleMixin"]
    Pkg --> ClientCode["binja_cli Command-Line Client"]

    Tests --> FakeBackend["fake_binja.py"]
    Tests --> Fuzzers["McpFeatureFuzzer & LifecycleFuzzer"]
    Tests --> Fixtures["tests/fixtures/"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping the repository layout and core module responsibilities.*

**Sources:**
- `[.gitignore:1-28]()`
- `[BINJA_CLI.md:1-167]()`
- `[CLI_VERIFICATION.md:1-80]()`

---

## Documentation Suite

The repository documentation provides specifications for command-line usage, architectural integration, and empirical verification results.

### CLI Command Reference (`BINJA_CLI.md`)
`BINJA_CLI.md` exposes the complete Binary Ninja Headless MCP tool catalog to shells and agents [BINJA_CLI.md:1-5](). It specifies:
- Installation procedures via standard package setup [BINJA_CLI.md:12-20]().
- Transport selection precedence (explicit `--in-process` or `--fake-backend`, environment variables like `BINJA_CLI_CONNECT`, managed servers, and default in-process backends) [BINJA_CLI.md:53-66]().
- Persistent native workflows using managed server start/stop cycles and session environment variables (`BINJA_CLI_SESSION`) [BINJA_CLI.md:68-86]().
- Global flags (`--connect`, `--in-process`, `--fake-backend`, `--timeout`, `--session-id`, `--raw`, `--quiet`, `--field`) [BINJA_CLI.md:108-124]().
- Subcommand verbs (`call`, `list`, `tools`, `describe`, `raw`) [BINJA_CLI.md:128-167]().

### CLI Verification Report (`CLI_VERIFICATION.md`)
`CLI_VERIFICATION.md` records reproducible verification metrics for `binja_cli` and the shared MCP backend across architectures (AArch64 and x86-64) [CLI_VERIFICATION.md:1-8](). It details:
- Native matrix test results covering 181 tools across multiple transport and argument cells [CLI_VERIFICATION.md:10-41]().
- Exact native request/response parity checks and semantic assertions [CLI_VERIFICATION.md:52-80]().
- Checkpoint hashes, fixture identities, and independent audit compliance [CLI_VERIFICATION.md:18-41]().

```mermaid
graph TD
    Docs["Documentation Suite"] --> BinjaCli["BINJA_CLI.md"]
    Docs --> CliVerify["CLI_VERIFICATION.md"]

    BinjaCli --> Invocation["Installation & Invocation"]
    BinjaCli --> Transports["Transport Rules & Managed Servers"]
    BinjaCli --> Verbs["CLI Verbs: call, list, tools, describe, raw"]

    CliVerify --> Matrices["Native Verification Matrices"]
    CliVerify --> Assertions["Semantic Assertions & Parity Checks"]
    CliVerify --> Artifacts["Checkpoints & Fixture Hashes"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Documentation suite architecture mapping usage guides and verification telemetry to operational workflows.*

**Sources:**
- `[BINJA_CLI.md:1-167]()`
- `[CLI_VERIFICATION.md:1-80]()`

---

## License and Exclusion Rules

### License (`LICENSE`)
The project is licensed under the **GNU General Public License Version 2 (GPLv2)** [LICENSE:1-2](). The license guarantees user freedoms to share, modify, and distribute the software under the condition that derivative works inherit the same open-source terms and provide complete source availability [LICENSE:11-133]().

### Gitignore Rules (`.gitignore`)
The `.gitignore` file prevents local build artifacts, virtual environments, environment secrets, and Binary Ninja database files from being committed to version control [.gitignore:1-28](). Key patterns include:
- **Python Artifacts**: `__pycache__/`, `*.pyc`, `.pytest_cache/`, `.ruff_cache/`, `.venv/` [.gitignore:1-10]().
- **Environment and Secrets**: `.env`, `.env.*` [.gitignore:12-15]().
- **Binary Ninja Databases**: `*.bndb` (preventing large stateful analysis files from polluting git history) [.gitignore:16-18]().
- **Compiled Test Fixtures**: `tests/fixtures/hello` [.gitignore:27-28]().

**Sources:**
- `[LICENSE:1-133]()`
- `[.gitignore:1-28]()`

---

# Page: MCP Server Layer

# MCP Server Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/server.py](binary_ninja_headless_mcp/server.py)

</details>



## Purpose and Scope

The MCP Server Layer serves as the communication and orchestration boundary for `binary-ninja-headless-mcp`. At its core is `SimpleMcpServer`, defined in `binary_ninja_headless_mcp/server.py`, which implements a lightweight, dependency-minimized JSON-RPC protocol handler. It exposes Binary Ninja's reverse-engineering capabilities as structured tools to AI agents and CLI clients over standard I/O (`stdio`) or TCP sockets [binary_ninja_headless_mcp/server.py:1-33]().

This parent page provides a high-level overview of how the server manages transport mechanics, tool registries, and request routing. For complete technical details, refer to the child pages:
- [JSON-RPC Protocol and Transports](#2.1)
- [Tool Catalog and Definitions](#2.2)
- [Tool Handler Routing](#2.3)

---

## 2.1 JSON-RPC Protocol and Transports

The server handles incoming JSON-RPC messages by parsing standard requests such as `initialize`, `ping`, `shutdown`, `tools.list`, and `tools.call`. It supports dual transport mechanisms: synchronous stdio via `serve_stdio` and threaded TCP connections via `_ThreadingTcpServer` [binary_ninja_headless_mcp/server.py:25-32](). Special attention is paid to stdout isolation to ensure diagnostic logging does not corrupt the JSON-RPC wire format.

For full implementation details, pagination, filtering, error codes, and thread safety behavior, see [JSON-RPC Protocol and Transports](#2.1).

```mermaid
graph TD
    sub5["NaturalLanguageSpace: ClientRequest"] --> sub6["CodeEntitySpace: SimpleMcpServer"]
    sub6 --> sub7["CodeEntitySpace: _ThreadingTcpServer"]
    sub6 --> sub8["CodeEntitySpace: serve_stdio"]
    
    sub6[""SimpleMcpServer""] --> sub9[""JsonRpcError""]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Transport and Protocol Routing to Server Entities*

Sources: [binary_ninja_headless_mcp/server.py:17-33]()

---

## 2.2 Tool Catalog and Definitions

Tool declarations are decoupled from their execution logic. The system defines its capabilities via `TOOL_DEFINITIONS` imported from the catalog module [binary_ninja_headless_mcp/server.py:13](). This catalog covers 36 distinct feature groups, providing strict JSON schemas for every exposed operation, defining whether responses return structured content (`structuredContent`) or raw text strings, and ensuring schema consistency across the registry.

For a complete breakdown of the catalog structure, feature groups, and validation rules, see [Tool Catalog and Definitions](#2.2).

Sources: [binary_ninja_headless_mcp/server.py:13-14]()

---

## 2.3 Tool Handler Routing

Incoming `tools.call` requests are dispatched by `SimpleMcpServer` through an internal routing dictionary (`self._tool_handlers`) that maps tool names (e.g., `health.ping`, `binja.info`, `binary.functions`, `memory.read`) directly to corresponding backend wrapper methods [binary_ninja_headless_mcp/server.py:35-133](). The handler layer is responsible for argument validation, automatic `session_id` injection for stateful operations, and error trapping.

For detailed information on method mappings, argument coercion, and server-level unit tests, see [Tool Handler Routing](#2.3).

```mermaid
graph TD
    sub10["NaturalLanguageSpace: ToolExecution"] --> sub11["CodeEntitySpace: SimpleMcpServer"]
    sub11 --> sub12["CodeEntitySpace: _tool_handlers"]
    sub12 --> sub13["CodeEntitySpace: BinjaBackend"]
    
    sub12[""MappingRegistry""] --> sub14[""TOOL_DEFINITIONS""]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Tool Dispatch and Backend Mapping*

Sources: [binary_ninja_headless_mcp/server.py:35-133]()

---

# Page: JSON-RPC Protocol and Transports

# JSON-RPC Protocol and Transports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/server.py](binary_ninja_headless_mcp/server.py)
- [tests/test_cli_subprocess.py](tests/test_cli_subprocess.py)
- [tests/test_transport_lifecycle.py](tests/test_transport_lifecycle.py)

</details>



This page details the JSON-RPC protocol implementation within `binary-ninja-headless-mcp`, focusing on how requests are handled, the available transports (stdio and TCP), and mechanisms for pagination, filtering, error reporting, and stdout isolation. The `SimpleMcpServer` class is central to this functionality, acting as the dispatcher for all incoming JSON-RPC requests.

## JSON-RPC Request Handling

The `SimpleMcpServer` [binary_ninja_headless_mcp/server.py:32-35]() is responsible for processing JSON-RPC 2.0 requests. It maintains a dictionary of `_tool_handlers` [binary_ninja_headless_mcp/server.py:37-133]() that map method names to internal handler functions.

### Core Methods

The server implements several core JSON-RPC methods:

*   **`initialize`**: This method is typically the first call made by a client to establish communication and retrieve server capabilities. It returns basic server information.
*   **`health.ping`**: A simple method to check if the server is alive and responsive. It returns a "pong" message.
*   **`shutdown`**: This method is used to gracefully shut down the server.
*   **`tools/list`**: This method allows clients to discover the available tools (methods) exposed by the server. It can include filtering and pagination parameters.
*   **`tools/call`**: This is the primary method for invoking any of the registered Binary Ninja backend tools. It takes the tool `name` and its `arguments` as parameters.

### Request-Response Flow

All communication adheres to the JSON-RPC 2.0 specification. Requests are JSON objects with `jsonrpc`, `id`, `method`, and `params` fields. Responses include `jsonrpc`, `id`, and either `result` or `error` fields.

#### JSON-RPC Request Structure

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "session.open",
    "arguments": {
      "path": "/path/to/binary",
      "update_analysis": false
    }
  }
}
```
Sources: [tests/test_cli_subprocess.py:17-24]()

#### JSON-RPC Response Structure (Success)

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "isError": false,
    "structuredContent": {
      "serverInfo": {
        "name": "binary_ninja_headless_mcp",
        "version": "0.1.0",
        "binja_version": "3.x.y"
      }
    }
  }
}
```
Sources: [tests/test_cli_subprocess.py:43-46]()

#### JSON-RPC Response Structure (Error)

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32000,
    "message": "Server error",
    "data": {
      "isError": true,
      "structuredContent": {
        "error": "Session not found",
        "code": "SESSION_NOT_FOUND"
      }
    }
  }
}
```
Sources: [binary_ninja_headless_mcp/server.py:18-23]()

### Diagram: JSON-RPC Request Processing

```mermaid
graph TD
    A[Client] --> B{JSON-RPC Request};
    B --> C[SimpleMcpServer.handle_request];
    C -- "method: initialize" --> D[SimpleMcpServer._tool_initialize];
    C -- "method: health.ping" --> E[SimpleMcpServer._tool_ping];
    C -- "method: tools/list" --> F[SimpleMcpServer._tool_tools_list];
    C -- "method: tools/call" --> G[SimpleMcpServer._tool_tools_call];
    G --> H{Lookup handler in _tool_handlers};
    H -- "Found handler" --> I[Call corresponding _tool_* method];
    H -- "No handler" --> J[Return Method Not Found Error];
    I --> K[BinjaBackend];
    K --> L[Binary Ninja API];
    I --> M[Format Result];
    J --> M;
    M --> N{JSON-RPC Response};
    N --> A;
```
Sources: [binary_ninja_headless_mcp/server.py:32-35](), [binary_ninja_headless_mcp/server.py:37-133]()

## Pagination and Filtering

The `tools/list` method supports pagination and filtering to manage the potentially large number of available tools.

*   **Pagination**: Clients can specify `offset` and `limit` parameters to retrieve a subset of tools.
*   **Filtering**: Tools can be filtered by various criteria, though the specific filtering capabilities are determined by the `_tool_tools_list` implementation.

## Error Codes

The server uses standard JSON-RPC error codes, augmented with custom error data for more specific information. The `JsonRpcError` dataclass [binary_ninja_headless_mcp/server.py:17-23]() is used to represent these errors internally.

Common error codes include:

*   `-32601`: Method not found.
*   `-32602`: Invalid params.
*   `-32000`: Server error (general).

When an error occurs, the `result` field in the JSON-RPC response will be replaced by an `error` field containing `code`, `message`, and optionally `data` for structured error details. The `data` field often contains an `isError: true` flag and a `structuredContent` object with an `error` message and a `code` specific to the application.

## Transports

The `SimpleMcpServer` supports two primary transports for communication: standard I/O (stdio) and TCP sockets.

### `serve_stdio`

The `serve_stdio` method [binary_ninja_headless_mcp/server.py:230-231]() handles JSON-RPC communication over standard input and output. Each line read from `stdin` is expected to be a complete JSON-RPC request. Each response is written as a single line to `stdout`. This is a blocking operation.

```python
# Example of how serve_stdio is called
server = SimpleMcpServer(backend)
server.serve_stdio()
```
Sources: [binary_ninja_headless_mcp/server.py:230-231]()

This transport is commonly used for single-process or subprocess communication where the client and server are tightly coupled.

### `serve_tcp`

The `serve_tcp` method [binary_ninja_headless_mcp/server.py:233-234]() enables communication over a TCP socket, allowing for remote clients and concurrent connections. It uses `socketserver.ThreadingTCPServer` [binary_ninja_headless_mcp/server.py:25-30]() to handle multiple client connections concurrently, with each client connection processed in a separate thread.

```python
# Example of how serve_tcp is called
server = SimpleMcpServer(backend)
server.serve_tcp("127.0.0.1", 0) # Binds to a random available port
```
Sources: [binary_ninja_headless_mcp/server.py:233-234]()

The `_ThreadingTcpServer` [binary_ninja_headless_mcp/server.py:25-30]() is configured with `allow_reuse_address = True` and `daemon_threads = True`. `daemon_threads` ensures that idle client threads do not prevent the main process from exiting during shutdown.

### Diagram: Transport Mechanisms

```mermaid
graph TD
    subgraph "Client"
        C1[CLI Client]
        C2[AI Agent]
    end

    subgraph "Server Process"
        S[SimpleMcpServer]
        B[BinjaBackend]
        BN[Binary Ninja API]
    end

    subgraph "Transports"
        T1[Standard I/O (stdin/stdout)]
        T2[TCP Socket]
    end

    C1 -- "JSON-RPC Request" --> T1;
    T1 -- "Request Line" --> S.serve_stdio;
    S.serve_stdio -- "JSON-RPC Response" --> T1;
    T1 -- "Response Line" --> C1;

    C2 -- "JSON-RPC Request" --> T2;
    T2 -- "Request Stream" --> S.serve_tcp;
    S.serve_tcp -- "JSON-RPC Response" --> T2;
    T2 -- "Response Stream" --> C2;

    S --> B;
    B --> BN;
```
Sources: [binary_ninja_headless_mcp/server.py:230-231](), [binary_ninja_headless_mcp/server.py:233-234](), [binary_ninja_headless_mcp/server.py:25-30]()

## Stdout Isolation

A critical aspect of the JSON-RPC protocol, especially when dealing with tools that might print to standard output (e.g., `binja.eval`), is to prevent such output from corrupting the JSON-RPC stream. The `SimpleMcpServer` ensures that any `stdout` generated by tool execution is captured and included within the `structuredContent` of the JSON-RPC response, rather than being printed directly to the transport stream. This is demonstrated in `test_stdio_binja_eval_print_does_not_corrupt_json_stream` [tests/test_cli_subprocess.py:103-166](), where `print('hello from eval')` output is correctly encapsulated in the `stdout` field of the `binja.eval` tool's response.

This isolation is crucial for maintaining the integrity of the JSON-RPC communication channel, ensuring that clients can reliably parse responses without interference from arbitrary print statements.

Sources:
*   [binary_ninja_headless_mcp/server.py:17-23]()
*   [binary_ninja_headless_mcp/server.py:25-30]()
*   [binary_ninja_headless_mcp/server.py:32-35]()
*   [binary_ninja_headless_mcp/server.py:37-133]()
*   [binary_ninja_headless_mcp/server.py:230-231]()
*   [binary_ninja_headless_mcp/server.py:233-234]()
*   [tests/test_cli_subprocess.py:17-24]()
*   [tests/test_cli_subprocess.py:43-46]()
*   [tests/test_cli_subprocess.py:103-166]()
*   [tests/test_transport_lifecycle.py:23-26]()

---

# Page: Tool Catalog and Definitions

# Tool Catalog and Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/catalog.py](binary_ninja_headless_mcp/catalog.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_backend_advanced.py](tests/test_backend_advanced.py)
- [tests/test_cli_catalog.py](tests/test_cli_catalog.py)
- [tests/test_registry_consistency.py](tests/test_registry_consistency.py)

</details>



## Purpose and Scope
This page details the implementation of the backend-independent tool catalog in `binary_ninja_headless_mcp/catalog.py`. It covers the `TOOL_DEFINITIONS` data structure, the 36 feature groups exposed to AI agents, JSON schema validation constraints (such as array item declarations), MCP response formatting (`structuredContent` versus `content[0].text`), and the AST-based registry consistency rules that bind the catalog to `SimpleMcpServer` [binary_ninja_headless_mcp/server.py]() and `BinjaBackend` [binary_ninja_headless_mcp/backend.py]().

---

## 1. Catalog Architecture and `catalog.py` Structure

The catalog module acts as a single source of truth for all MCP tool declarations. It is designed to be imported independently of the Binary Ninja native runtime, allowing the CLI client and documentation generators to inspect schemas without loading the `binaryninja` module [tests/test_cli_catalog.py:69-80]().

Tool metadata is generated via the `_tool()` helper function [binary_ninja_headless_mcp/catalog.py:12-32](), which constructs standard MCP `inputSchema` objects specifying object properties, required parameters, and extra schema constraints.

```mermaid
graph TD
    A["catalog.py"] -->|_tool() helper| B["TOOL_DEFINITIONS"]
    B -->|Imported by| C["SimpleMcpServer (server.py)"]
    B -->|Imported by| D["binja_cli Client"]
    B -->|Verified by| E["test_registry_consistency.py"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
*Sources: `binary_ninja_headless_mcp/catalog.py:1-33](), [tests/test_registry_consistency.py:1-10()`, [tests/test_cli_catalog.py:69-81`*

---

## 2. The 36 Feature Groups and JSON Schemas

The catalog defines tools spanning 36 logical feature groups. These groups bridge high-level agent queries down to concrete reverse-engineering operations. Major groups include:

* **Health and Metadata**: `health.ping`, `mcp.response_format`, `binja.info` [binary_ninja_headless_mcp/catalog.py:37-43]()
* **Generic API Bridge**: `binja.call`, `binja.eval` [binary_ninja_headless_mcp/catalog.py:45-63]()
* **Session Management**: `session.open`, `session.open_bytes`, `session.open_existing`, `session.close`, `session.list`, `session.mode`, `session.set_mode` [binary_ninja_headless_mcp/catalog.py:65-123]()
* **Analysis Lifecycle**: `analysis.status`, `analysis.progress`, `analysis.update`, `analysis.update_and_wait`, `analysis.abort`, `analysis.set_hold` [binary_ninja_headless_mcp/catalog.py:125-162]()
* **Binary Inspection & Search**: `binary.summary`, `binary.save`, `binary.functions`, `binary.strings`, `binary.search_text` [binary_ninja_headless_mcp/catalog.py:164-203]()
* **Advanced Types, Debugging, Workflows, and IL Rewriting**: Covering type libraries (`.bntl`), type archives (`.bnta`), workflow manipulation, and low/medium-level IL transformations [tests/test_backend_advanced.py:29-180]().

### Strict JSON Schema Compliance
All tool schemas adhere to strict validation requirements. For example, any schema defining an `array` type must explicitly declare an `items` field to satisfy strict JSON Schema consumers such as the Vercel AI SDK [tests/test_registry_consistency.py:110-146]().

```mermaid
graph TD
    A["TOOL_DEFINITIONS Spec"] -->|inputSchema| B["Object Type Properties"]
    B -->|Array Validation| C["_array_without_items() AST Check"]
    C -->|Fails if missing| D["Strict Client Rejection"]
    C -->|Passes if valid| E["MCP Server Execution"]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
*Sources: `tests/test_registry_consistency.py:110-147`*

---

## 3. Response Formatting (`structuredContent` vs `content text`)

MCP tool executions return results structured for dual consumption by programmatic agents and human operators:

* **`structuredContent`**: Contains the full, unfiltered JSON data structure returned by the backend method. This allows agents to parse complex objects, lists, and metadata reliably.
* **`content[0].text`**: Provides a concise text summary or stringified representation suitable for plain text logging and conversational context windows.

The `mcp.response_format` tool explicitly documents this dual payload structure to incoming agents [binary_ninja_headless_mcp/catalog.py:38-42]().

```mermaid
graph TD
    A["Tool Execution Handler"] -->|Returns Dict/JSON| B["SimpleMcpServer Response Formatter"]
    B -->|Full Payload| C["structuredContent (Machine-Readable JSON)"]
    B -->|Stringified Summary| D["content[0].text (Agent Summary)"]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
```
*Sources: `binary_ninja_headless_mcp/catalog.py:38-42`*

---

## 4. Registry Consistency and Validation Rules

To prevent drift between the catalog, the MCP server routing table, and the underlying backend implementation, the test suite uses Python's `ast` module to statically verify code consistency [tests/test_registry_consistency.py:1-109]().

```mermaid
sequenceDiagram
    participant T as "test_registry_consistency.py"
    participant S as "server.py (SimpleMcpServer)"
    participant B as "backend.py (BinjaBackend)"
    participant C as "catalog.py (TOOL_DEFINITIONS)"

    T->>C: Extract all tool names from TOOL_DEFINITIONS
    T->>S: Parse _tool_handlers dictionary in SimpleMcpServer.__init__
    T->>T: Assert handlers match definitions exactly
    T->>S: Walk _tool_* methods to find _backend attribute calls
    T->>B: Parse public methods on BinjaBackend class
    T->>T: Assert no missing backend methods and no dead public API
```
*Sources: `tests/test_registry_consistency.py:1-109`*

Additionally, offline catalog tests verify that effective handler default arguments (`TOOL_DEFAULTS`) precisely align with omitted optional properties in `TOOL_DEFINITIONS` [tests/test_cli_catalog.py:43-58]().

*Sources: `tests/test_registry_consistency.py:1-147](), [tests/test_cli_catalog.py:1-81`*

---

# Page: Tool Handler Routing

# Tool Handler Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/server.py](binary_ninja_headless_mcp/server.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_server_advanced.py](tests/test_server_advanced.py)
- [tests/test_server_core_additional.py](tests/test_server_core_additional.py)
- [tests/test_server_core_extra.py](tests/test_server_core_extra.py)

</details>



## Purpose and Scope

This page documents the tool handler routing architecture in `binary-ninja-headless-mcp`. It covers how `SimpleMcpServer` maps incoming JSON-RPC tool names to specific backend methods on `BinjaBackend`, how arguments and sessions are validated and injected, how execution exceptions are caught and reported, and how server-level routing is verified through tests.

Sources: `binary_ninja_headless_mcp/server.py` `[binary_ninja_headless_mcp/server.py:1-133]()`

---

## 1. Handler Mapping and Dispatch Architecture

When an MCP client invokes a tool via a JSON-RPC `tools/call` request, `SimpleMcpServer` looks up the requested tool name in its internal routing registry dictionary, `self._tool_handlers`. This dictionary maps canonical tool strings (such as `"health.ping"`, `"session.open"`, or `"binary.functions"`) directly to instance methods of `SimpleMcpServer`.

The following diagram bridges the abstract JSON-RPC protocol space to the concrete Python code entities inside the server implementation:

```mermaid
graph TD
    A["Incoming JSON-RPC Request (tools/call)"] --> B["SimpleMcpServer.handle_request()"]
    B --> C["Lookup _tool_handlers dictionary"]
    C --> D1["health.ping -> SimpleMcpServer._tool_ping()"]
    C --> D2["session.open -> SimpleMcpServer._tool_session_open()"]
    C --> D3["binary.functions -> SimpleMcpServer._tool_binary_functions()"]
    C --> D4["binja.call -> SimpleMcpServer._tool_binja_call()"]
    D1 --> E["BinjaBackend Methods"]
    D2 --> E
    D3 --> E
    D4 --> E
```

Sources: `binary_ninja_headless_mcp/server.py` `[binary_ninja_headless_mcp/server.py:32-133]()`

---

## 2. Argument Validation and Session Injection

Tool handlers receive a dictionary of arguments extracted from the JSON-RPC `params.arguments` field. Prior to invoking underlying backend capabilities, handlers perform several validation steps:

1. **Schema Validation**: Tool definitions in `TOOL_DEFINITIONS` provide expected input schemas `[binary_ninja_headless_mcp/server.py:13]()`.
2. **Session Identification**: State-dependent tools require a `session_id` argument. The routing layer ensures that if a session-bound tool is invoked without an active or valid `session_id`, an appropriate error structure is returned rather than letting the backend raise an unhandled lookup exception `[tests/test_server_core_extra.py:121-154]()`.
3. **Parameter Coercion**: Optional arguments are assigned sensible defaults or checked for type correctness before passing them down to `BinjaBackend` methods `[binary_ninja_headless_mcp/server.py:35-133]()`.

The relationship between the wire protocol arguments and backend session management is illustrated below:

```mermaid
graph TD
    sub5["JSON-RPC Layer"]
    subbackend["Backend Layer"]
    
    JSONReq["tools/call request"] --> HandleReq["SimpleMcpServer.handle_request()"]
    HandleReq --> ValidateArgs["Argument & session_id Validation"]
    ValidateArgs --> InjectSession["Inject session_id into Backend Call"]
    InjectSession --> BackendMethod["BinjaBackend Session Action"]
```

Sources: `binary_ninja_headless_mcp/server.py` `[binary_ninja_headless_mcp/server.py:32-133]`, `binary_ninja_headless_mcp/catalog.py` `[binary_ninja_headless_mcp/catalog.py:1-15]()`, `tests/test_server_core_extra.py` `[tests/test_server_core_extra.py:121-154]()`

---

## 3. Error Handling and Server Resilience

Tool handlers wrap execution blocks to ensure robust error recovery. If a backend method raises a `BinjaBackendError` or an unexpected runtime exception (such as `RuntimeError`), the routing layer catches the exception instead of crashing the JSON-RPC transport stream.

```mermaid
graph TD
    Call["Tool Handler Execution"] --> TryBlock{Try / Except}
    TryBlock -->|Success| ReturnResult["Return Structured Content & Result"]
    TryBlock -->|BinjaBackendError| CatchBinja["Capture Domain Error"]
    TryBlock -->|Unexpected Exception| CatchUnexp["Capture RuntimeError / Exception"]
    CatchBinja --> FormatErr["Set isError = True & Format Error Message"]
    CatchUnexp --> FormatErr
    FormatErr --> ServerSurvives["Return Clean JSON-RPC Response & Server Survives"]
```

As demonstrated in `test_unexpected_tool_exception_is_reported_and_server_survives`, even if a custom or faulty handler raises an unhandled exception (`RuntimeError: boom`), the server catches the failure, reports `isError: true` with the serialized error description in `structuredContent`, and keeps the server alive to service subsequent requests like `health.ping` `[tests/test_server_core_additional.py:208-234]()`.

Sources: `tests/test_server_core_additional.py` `[tests/test_server_core_additional.py:208-234]()`, `binary_ninja_headless_mcp/server.py` `[binary_ninja_headless_mcp/server.py:12-24]()`

---

## 4. Server-Level Routing Tests

The correctness of tool handler routing is validated across several test suites under the `tests/` directory:

- `tests/test_server.py`: Exercises basic server initialization, `tools/list` pagination and filtering, and compact text responses `[tests/test_server.py:78-223]()`.
- `tests/test_server_core_extra.py`: Validates schema checks, argument validation errors (e.g., missing `session_id` or `path`), and core byte/session navigation tools `[tests/test_server_core_extra.py:121-221]()`.
- `tests/test_server_advanced.py`: Verifies advanced subsystem routing including type parsers, type libraries, workflows, and project APIs `[tests/test_server_advanced.py:55-227]()`.
- `tests/test_server_core_additional.py`: Confirms auxiliary core coverage, memory readers/writers, metadata stores, and resilience against unexpected handler exceptions `[tests/test_server_core_additional.py:58-234]()`.

Sources: `tests/test_server.py` `[tests/test_server.py:78-223]()`, `tests/test_server_core_extra.py` `[tests/test_server_core_extra.py:121-221]()`, `tests/test_server_advanced.py` `[tests/test_server_advanced.py:55-227]()`, `tests/test_server_core_additional.py` `[tests/test_server_core_additional.py:58-234]()`

---

# Page: Binary Ninja Backend

# Binary Ninja Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/backend.py](binary_ninja_headless_mcp/backend.py)

</details>



## Purpose and Scope

The Binary Ninja backend serves as the core stateful bridge between JSON-RPC MCP tool requests and the underlying `binaryninja` Python API. Centered around the `BinjaBackend` class [binary_ninja_headless_mcp/backend.py:33-46], it manages active analysis sessions, coordinates multi-threaded task lifecycles, and exposes a comprehensive suite of reverse-engineering primitives ranging from safe inspection queries to stateful binary mutations and dynamic expression evaluation. 

This page provides a high-level overview of the backend architecture. For detailed technical information, refer to the child pages:
- [Sessions, Modes and Safety](#3.1)
- [Analysis and Task Lifecycle](#3.2)
- [Inspection Capabilities](#3.3)
- [Mutation Capabilities](#3.4)
- [Generic API Bridge (binja.call / binja.eval)](#3.5)

```mermaid
graph TD
    subgraph "Natural Language Space"
        AI["AI Agent Tool Request"] -->|JSON-RPC| MCP["SimpleMcpServer Layer"]
    end

    subgraph "Code Entity Space"
        MCP -->|Dispatch| BB["BinjaBackend\n(binary_ninja_headless_mcp/backend.py:33)"]
        BB -->|Inherits| LM["LifecycleMixin\n(binary_ninja_headless_mcp/lifecycle.py)"]
        BB -->|Manages| SR["SessionRecord\n(binary_ninja_headless_mcp/lifecycle.py)"]
        BB -->|Tracks| TR["TaskRecord\n(binary_ninja_headless_mcp/backend.py:39)"]
        SR -->|Wraps| BV["binaryninja.BinaryView"]
    end

    Sources: binary_ninja_headless_mcp/backend.py:33-46
```

---

## Architectural Overview

`BinjaBackend` acts as a facade that encapsulates all state required for headless reverse engineering. It maintains dictionaries of active sessions (`_sessions`), background or blocking tasks (`_tasks`), type libraries, type archives, and project handles [binary_ninja_headless_mcp/backend.py:38-44]. By inheriting from `LifecycleMixin`, it provides robust concurrency controls, operation scoping, and graceful degradation or cleanup during timeouts and cancellations.

```mermaid
graph LR
    subgraph "Code Entity Space"
        Client["MCP Tool Dispatcher"] -->|Calls| Backend["BinjaBackend"]
        Backend -->|Session Management| Sessions["SessionRecord Map"]
        Backend -->|Task Tracking| Tasks["TaskRecord Map"]
        Backend -->|Environment Control| Env["DETERMINISM_ENV_KEYS"]
    end

    Sources: binary_ninja_headless_mcp/backend.py:24-46
```

---

## 3.1 Sessions, Modes and Safety

Sessions represent isolated binary workspaces. The backend supports opening binaries from file paths via `open_session()` [binary_ninja_headless_mcp/backend.py:50-65], raw byte arrays via `open_session_from_bytes()` [binary_ninja_headless_mcp/backend.py:94-142], or cloning existing sessions via `open_session_from_existing()` [binary_ninja_headless_mcp/backend.py:143-170]. 

To ensure deterministic analysis results across runs, the backend manages specific environment variables through `DETERMINISM_ENV_KEYS` [binary_ninja_headless_mcp/backend.py:24-28]. Sessions can transition between read-only and read-write modes dynamically using `set_session_mode()` [binary_ninja_headless_mcp/backend.py:176-193].

For details, see [Sessions, Modes and Safety](#3.1).

Sources: binary_ninja_headless_mcp/backend.py:24-193

---

## 3.2 Analysis and Task Lifecycle

Analysis runs and long-running operations are governed by `LifecycleMixin` internals. The backend wraps operations in `SessionRecord` and `TaskRecord` constructs, enforcing operation scopes, thread-safe locking, control generations, and cancellation mechanisms. Drain timeouts ensure that background analysis threads exit cleanly during server shutdown.

For details, see [Analysis and Task Lifecycle](#3.2).

Sources: binary_ninja_headless_mcp/backend.py:19-21

---

## 3.3 Inspection Capabilities

The backend exposes rich read-only query capabilities against the underlying `BinaryView`. This includes parsing functions, strings, sections, segments, symbols, data variables, cross-references (xrefs), and disassembly or intermediate languages (LLIL, MLIL, HLIL, SSA). Native memory reads are bounded by safety limits such as `MAX_MEMORY_READ_BYTES` [binary_ninja_headless_mcp/backend.py:30].

For details, see [Inspection Capabilities](#3.3).

Sources: binary_ninja_headless_mcp/backend.py:30-31

---

## 3.4 Mutation Capabilities

For active engineering workflows, the backend provides mutation primitives including byte patching, symbol and comment annotations, type parsing, type libraries and archives management, database snapshots (BNDB), workflow modifications, and loader rebasing. All mutations interact safely with binaryninja's undo transaction machinery.

For details, see [Mutation Capabilities](#3.4).

Sources: binary_ninja_headless_mcp/backend.py:33-46

---

## 3.5 Generic API Bridge (binja.call / binja.eval)

To support advanced programmatic exploration beyond pre-defined MCP tools, the backend provides `binja.call` and `binja.eval` interfaces. These execute arbitrary Python expressions against the binary ninja API within the context of a session, capturing stdout and protecting session state during execution while handling security and error boundaries.

For details, see [Generic API Bridge (binja.call / binja.eval)](#3.5).

Sources: binary_ninja_headless_mcp/backend.py:33-46

---

# Page: Sessions, Modes and Safety

# Sessions, Modes and Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/backend.py](binary_ninja_headless_mcp/backend.py)
- [tests/test_backend.py](tests/test_backend.py)

</details>



## Purpose and Scope

This page documents the session management, safety modes, determinism controls, and binary summarization features provided by `BinjaBackend` in the `binary-ninja-headless-mcp` package. It covers how binaries are loaded from paths, base64-encoded byte streams, or existing sessions; how read-only and read-write security modes are enforced and transitioned; how reproducible analysis environments are configured via determinism environment variables; and how sessions are listed, inspected, and closed.

Sources: `binary_ninja_headless_mcp/backend.py:1-205` [binary_ninja_headless_mcp/backend.py:1-205](), `tests/test_backend.py:1-100` [tests/test_backend.py:1-100]()

---

## Session Opening Mechanisms

The backend exposes three distinct entry points for creating and registering analysis sessions. Each method loads a binary view into Binary Ninja, initializes session metadata, and optionally triggers analysis updates and binary summarization.

### Path-Based Session Opening
`BinjaBackend.open_session()` accepts a file system path to a binary and delegates to `BinjaBackend._open_session_path()` [binary_ninja_headless_mcp/backend.py:50-93](). It verifies that a non-empty path is supplied, applies determinism environment keys if requested, loads the binary view without immediately triggering analysis updates, registers the session record, and finalizes the open operation.

### Byte-Based Session Opening
`BinjaBackend.open_session_from_bytes()` enables clients to upload raw binary data encoded in base64 [binary_ninja_headless_mcp/backend.py:94-142](). 
1. Decodes `data_base64` using `base64.b64decode()` with validation [binary_ninja_headless_mcp/backend.py:107-110]().
2. Writes the raw bytes into a securely created temporary file via `tempfile.NamedTemporaryFile()` with prefix `binary_ninja_headless_mcp-` [binary_ninja_headless_mcp/backend.py:116-122]().
3. Loads the view from the temporary file path [binary_ninja_headless_mcp/backend.py:125-129](). If loading fails, the temporary file is unlinked [binary_ninja_headless_mcp/backend.py:130-133]().
4. Registers the session, preserving the `temp_path` reference for lifecycle cleanup [binary_ninja_headless_mcp/backend.py:135-140]().

### Reopening Existing Sessions
`BinjaBackend.open_session_from_existing()` allows spawning a new session derived from an active source session [binary_ninja_headless_mcp/backend.py:143-170](). It retrieves the source `SessionRecord`, inspects its file path via `source.view.file.filename`, and invokes `_open_session_path()` with the resolved filename and any associated temporary file paths [binary_ninja_headless_mcp/backend.py:152-169]().

Sources: `binary_ninja_headless_mcp/backend.py:50-175` [binary_ninja_headless_mcp/backend.py:50-175]()

---

## Read-Only vs. Read-Write Transitions and Safety

Sessions are initialized with a safety model controlled by the `read_only` flag. When a session is marked `read_only=True`, mutations are restricted or trigger automatic mode transitions depending on the tool and execution context.

- **Mode Inspection**: `BinjaBackend.session_mode()` returns the current `read_only` and `deterministic` flags along with the active determinism environment snapshot [binary_ninja_headless_mcp/backend.py:194-202]().
- **Explicit Transitions**: `BinjaBackend.set_session_mode()` allows clients to dynamically update `read_only` or `deterministic` settings on an active session record [binary_ninja_headless_mcp/backend.py:176-193]().
- **Implicit Transitions via Eval/Call**: Generic execution methods like `eval_code` and `call_api` interact with safety controls. For instance, executing expressions that inspect or modify state can trigger safety mode adjustments, returning transition flags in their execution results (`mode_transitioned` and `transitioned_session_ids`) [tests/test_backend.py:79-100]().

Sources: `binary_ninja_headless_mcp/backend.py:176-202` [binary_ninja_headless_mcp/backend.py:176-202](), `tests/test_backend.py:79-100` [tests/test_backend.py:79-100]()

---

## Determinism Environment Configuration

To ensure reproducible analysis runs across different host environments, `BinjaBackend` manages a set of determinism environment keys defined in `DETERMINISM_ENV_KEYS` [binary_ninja_headless_mcp/backend.py:24-28]():

```python
DETERMINISM_ENV_KEYS = (
    "BN_DISABLE_USER_SETTINGS",
    "BN_DISABLE_USER_PLUGINS",
    "BN_DISABLE_REPOSITORY_PLUGINS",
)
```

When `deterministic=True` is passed during session opening or mode configuration, `BinjaBackend._apply_determinism_env()` sets these environment variables to restrict loading user-level configurations, plugins, and repositories that could introduce non-deterministic analysis behavior.

Sources: `binary_ninja_headless_mcp/backend.py:24-31` [binary_ninja_headless_mcp/backend.py:24-31]()

---

## Session Listing, Closing, and Binary Summary

- **Listing Sessions**: `BinjaBackend.list_sessions()` enumerates all active sessions managed in memory, returning their identifiers, associated files, modes, and task states.
- **Closing Sessions**: `BinjaBackend.close_session()` gracefully shuts down a session, respecting drain timeouts (`CLOSE_DRAIN_TIMEOUT_S`) and cleaning up temporary files and background task handles [binary_ninja_headless_mcp/backend.py:203-205]().
- **Binary Summary**: `BinjaBackend.binary_summary()` extracts architectural metadata, entry points, endianness, and basic properties from the active `BinaryView` (`bv`) to provide a concise overview upon opening [binary_ninja_headless_mcp/backend.py:174-174](), [tests/test_backend.py:55-77]().

Sources: `binary_ninja_headless_mcp/backend.py:171-205` [binary_ninja_headless_mcp/backend.py:171-205](), `tests/test_backend.py:55-77` [tests/test_backend.py:55-77]()

---

## Architecture and Data Flow Diagrams

### Diagram 1: Session Opening Data Flow (Natural Language to Code Entity Space)
This diagram bridges the conceptual opening request to internal Python methods in `BinjaBackend`.

```mermaid
graph TD
    Client["AI Agent / Client Request"] -->| "open_session / open_session_from_bytes" | Backend["BinjaBackend"]
    
    subgraph "Session Creation Pipeline"
        Backend -->|"_open_session_path"| PathLoad["Load Binary View"]
        Backend -->|"open_session_from_bytes"| TempFile["NamedTemporaryFile Base64 Decode"]
        TempFile --> PathLoad
        Backend -->|"open_session_from_existing"| SourceRef["Inspect source.view.file.filename"]
        SourceRef --> PathLoad
        
        PathLoad -->|"_register_session"| Record["Create SessionRecord"]
        Record -->|"_finalize_open"| Summary["Binary Summary & Analysis Update"]
    end

    Summary --> Client

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `binary_ninja_headless_mcp/backend.py:50-175` [binary_ninja_headless_mcp/backend.py:50-175]()

### Diagram 2: Safety Mode and Determinism Enforcement (Code Entity Mapping)
This diagram maps safety and determinism controls to their respective functions and environment flags.

```mermaid
graph TD
    Call["Client API Call / Eval / Mode Update"] --> SetMode["BinjaBackend.set_session_mode"]
    
    subgraph "Safety and Determinism Enforcement"
        SetMode --> CheckRO["Update SessionRecord.read_only"]
        SetMode --> CheckDet["Update SessionRecord.deterministic"]
        CheckDet --> EnvApply["BinjaBackend._apply_determinism_env"]
        
        EnvApply --> Keys["DETERMINISM_ENV_KEYS: BN_DISABLE_USER_SETTINGS, BN_DISABLE_USER_PLUGINS, BN_DISABLE_REPOSITORY_PLUGINS"]
    end

    Keys --> ModeReturn["BinjaBackend.session_mode Snapshot"]
    ModeReturn --> ClientResponse["Return Status to Client"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `binary_ninja_headless_mcp/backend.py:24-31` [binary_ninja_headless_mcp/backend.py:24-31](), `binary_ninja_headless_mcp/backend.py:176-202` [binary_ninja_headless_mcp/backend.py:176-202]()

---

# Page: Analysis and Task Lifecycle

# Analysis and Task Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/lifecycle.py](binary_ninja_headless_mcp/lifecycle.py)
- [binary_ninja_headless_mcp/lifecycle_fuzzer.py](binary_ninja_headless_mcp/lifecycle_fuzzer.py)
- [tests/test_adversarial_lifecycle.py](tests/test_adversarial_lifecycle.py)
- [tests/test_analysis_lifecycle.py](tests/test_analysis_lifecycle.py)

</details>



This page details the internal mechanisms governing session management, analysis execution, and task lifecycle within the `BinjaBackend`. It covers the core data structures like `SessionRecord`, `AnalysisRun`, and `TaskRecord`, explains how operations are scoped and locked, and describes the handling of cancellation, aborts, control generations, drain timeouts, and shutdown procedures.

## Core Data Structures

The lifecycle management relies on several key dataclasses to track the state of sessions, analysis runs, and individual tasks.

### SessionRecord

The `SessionRecord` [binary_ninja_headless_mcp/lifecycle.py:44-69]() dataclass holds all the state associated with a Binary Ninja `BinaryView` (referred to as `view`). It tracks its unique `session_id`, whether it's `read_only` or `deterministic`, and its temporary file path if applicable. It also manages the lifecycle state of the session, including:
- `closing`: A flag indicating if the session is in the process of being closed.
- `replacing`: A flag indicating if the session's underlying `BinaryView` is being replaced (e.g., during a rebase operation).
- `active_operations`: A counter for ongoing operations that hold a lease on the session.
- `active_analysis`: An `AnalysisRun` instance if an analysis is currently active.
- `control_generation` and `control_operations`: Used for managing concurrent access and modifications.
- `last_analysis_status`, `last_analysis_error`: Stores the outcome of the most recent analysis.
- `resume_after_abort`: A flag indicating if analysis needs to be resumed after an abort.
- `close_abort`: A `Future` for tracking an abort operation during session closure.
- `close_lock`: A `threading.Lock` to protect session closure.

### AnalysisRun

The `AnalysisRun` [binary_ninja_headless_mcp/lifecycle.py:32-41]() dataclass represents a single execution of Binary Ninja's analysis. It tracks:
- `run_id`: A unique identifier for the analysis run.
- `task_id`: The ID of the `TaskRecord` associated with this analysis.
- `started`, `native_done`: Flags indicating the progress of the analysis.
- `cancel_requested`: A flag to signal cancellation.
- `abort_future`: A `Future` representing the asynchronous abort operation.
- `control_generation`: A counter to manage concurrent analysis attempts.
- `initial_discovery_pending`: A flag for initial analysis discovery state.

### TaskRecord

The `TaskRecord` [binary_ninja_headless_mcp/lifecycle.py:72-82]() dataclass encapsulates an asynchronous operation requested by the client. It contains:
- `task_id`: A unique identifier for the task.
- `kind`: A string describing the type of task.
- `future`: A `concurrent.futures.Future` object representing the result of the task.
- `session_id`: The session this task operates on, if any.
- `cancel_hook`: A callable to execute when the task is cancelled.
- `cancel_requested`: A flag indicating if cancellation has been requested.
- `created_at`: Timestamp of task creation.
- `worker_future`: An optional `Future` for the underlying worker thread.
- `analysis_run`: An `AnalysisRun` instance if this task is an analysis.

Sources:
- [binary_ninja_headless_mcp/lifecycle.py:32-82]()

## LifecycleMixin Internals

The `LifecycleMixin` [binary_ninja_headless_mcp/lifecycle.py:84-84]() provides the core logic for managing sessions and tasks. It uses various synchronization primitives and helper methods.

### Initialization and State

The `_init_lifecycle` [binary_ninja_headless_mcp/lifecycle.py:87-98]() method initializes the mixin's internal state:
- `_lock`: An `threading.RLock` for general synchronization.
- `_condition`: A `threading.Condition` associated with `_lock` for waiting and notifying.
- `_local`: A `threading.local` object to store thread-specific state, such as active session leases.
- `_active_calls`: A counter for currently active MCP calls.
- `_shutting_down`, `_shutdown_complete`, `_shutdown_lock`: Flags and a lock for managing the backend shutdown process.
- `_executor`: A `ThreadPoolExecutor` for running asynchronous tasks.

The `_ensure_running` [binary_ninja_headless_mcp/lifecycle.py:99-102]() method checks if the backend is shutting down and raises a `BinjaBackendError` if it is.

### Session Lookup and Access Control

- `_lookup_record(session_id)` [binary_ninja_headless_mcp/lifecycle.py:104-108()]: Retrieves a `SessionRecord` by its ID, raising an error if not found.
- `_get_record(session_id)` [binary_ninja_headless_mcp/lifecycle.py:110-121()]: Retrieves a `SessionRecord` and performs access checks. It ensures that operations are not performed on sessions that are `closing` or `replacing` unless the current thread is the one performing the replacement.
- `_owns_replacement(session_id)` [binary_ninja_headless_mcp/lifecycle.py:123-124()]: Checks if the current thread is responsible for replacing the given session.

### Operation Scopes and Locking

The `LifecycleMixin` uses context managers to manage access to `SessionRecord` objects and to ensure proper locking and state transitions.

#### `_allow_record`

The `_allow_record` [binary_ninja_headless_mcp/lifecycle.py:159-171]() context manager increments a thread-local counter for a given `SessionRecord`. This mechanism tracks how many times a session is "leased" by the current thread, allowing nested operations on the same session.

#### `_operation_scope`

The `_operation_scope` [binary_ninja_headless_mcp/lifecycle.py:173-186]() context manager is crucial for managing session leases across an entire MCP call. It identifies sessions involved in the operation (from `session_id` arguments) and acquires leases on them. This prevents sessions from being closed or rebased while an operation is actively using them. It also handles special "metadata tools" that don't require session leases.

#### `_exclusive_session`

The `_exclusive_session` [binary_ninja_headless_mcp/lifecycle.py:127-157]() context manager is used for operations that require exclusive access to a session, such as rebasing. It ensures that no analysis or other operations are active on the session before allowing the exclusive operation. It sets the `replacing` flag on the `SessionRecord` and adds the session to a thread-local `replacements` set.

### Diagram: Session Access Control Flow

```mermaid
graph TD
    A["MCP Request (tools/call)"] --> B{{"_operation_scope()"}};
    B --> C{"Identify session_id in arguments"};
    C --> D{"For each session_id"};
    D --> E{"_get_record(session_id)"};
    E --> F{"Check record.closing and record.replacing"};
    F -- "If closing/replacing and not owned" --> G["Raise BinjaBackendError"];
    F -- "If valid" --> H{"_allow_record(record)"};
    H --> I["Execute tool handler logic"];
    I --> J{"Release _allow_record lease"};
    J --> K{"Return result"};

    SubGraph Exclusive_Session_Flow
        L["Rebase Operation"] --> M{{"_exclusive_session(session_id)"}};
        M --> N{"_get_record(session_id)"};
        N --> O{"Check record.closing or record.replacing"};
        O -- "If closing/replacing" --> P["Raise BinjaBackendError"];
        O -- "If not closing/replacing" --> Q{"Check record.active_analysis or record.active_operations > own_leases"};
        Q -- "If active" --> R["Raise BinjaBackendError"];
        Q -- "If inactive" --> S["Set record.replacing = True"];
        S --> T["Increment record.active_operations"];
        T --> U["Add session_id to _local.replacements"];
        U --> V{"_allow_record(record)"};
        V --> W["Perform rebase logic"];
        W --> X{"Release _allow_record lease"};
        X --> Y["Remove session_id from _local.replacements"];
        Y --> Z["Set record.replacing = False"];
        Z --> AA["Decrement record.active_operations"];
        AA --> BB["Notify _condition.notify_all()"];
    end

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [binary_ninja_headless_mcp/lifecycle.py:87-186]()
- [tests/test_adversarial_lifecycle.py:140-169]()

### Task Management

The `LifecycleMixin` provides methods for creating, managing, and cancelling asynchronous tasks.

#### `_submit_task`

The `_submit_task` [binary_ninja_headless_mcp/lifecycle.py:200-226]() method submits a callable to the internal `_executor` and wraps its execution in a `TaskRecord`. It handles exceptions, sets the task's result or exception, and manages the `cancel_hook`.

#### `_get_task`

The `_get_task` [binary_ninja_headless_mcp/lifecycle.py:228-233]() method retrieves a `TaskRecord` by its `task_id`, raising an error if the task is unknown or already completed.

#### `task_cancel`

The `task_cancel` [binary_ninja_headless_mcp/lifecycle.py:235-250]() method attempts to cancel a running task. It sets `cancel_requested` on the `TaskRecord` and calls the `cancel_hook` if provided. For analysis tasks, it also sets `cancel_requested` on the associated `AnalysisRun`.

### Analysis Lifecycle

The lifecycle of Binary Ninja analysis is tightly managed to handle concurrency, cancellation, and aborts.

#### `_start_analysis`

The `_start_analysis` [binary_ninja_headless_mcp/lifecycle.py:300-349]() method initiates a new analysis run. It creates an `AnalysisRun` object, updates the `SessionRecord`, and submits the actual analysis work to the executor. It handles:
- **Concurrency**: Ensures only one analysis is active per session.
- **Control Generations**: Increments `control_generation` to invalidate older analysis attempts.
- **Cancellation**: Sets up a `cancel_hook` to abort native analysis if requested.
- **Initial Discovery**: Manages the `initial_discovery_pending` state.
- **Resume after Abort**: If `resume_after_abort` is set, it calls `view.workflow.machine.enable()` to resume analysis.

#### `_complete_analysis`

The `_complete_analysis` [binary_ninja_headless_mcp/lifecycle.py:351-386]() method is called when native analysis finishes (either successfully, failed, or aborted). It updates the `SessionRecord` with the final status, clears the `active_analysis`, and notifies waiting threads. It also handles the `recover_initial_discovery` flag.

#### `_abort_analysis`

The `_abort_analysis` [binary_ninja_headless_mcp/lifecycle.py:388-414]() method triggers an abort of the currently running native analysis. It sets `cancel_requested` on the `AnalysisRun` and calls `view.abort_analysis()`. It also manages the `abort_future` to track the completion of the abort operation.

#### `analysis_abort`

The `analysis_abort` [binary_ninja_headless_mcp/lifecycle.py:416-430]() method is the public interface for aborting analysis. It acquires the session lock, sets `resume_after_abort` to `True`, and calls `_abort_analysis`.

### Diagram: Analysis State Transitions

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> StartingAnalysis: analysis.update
    StartingAnalysis --> RunningAnalysis: _start_analysis success
    RunningAnalysis --> Completed: _complete_analysis success
    RunningAnalysis --> Failed: _complete_analysis error
    RunningAnalysis --> Cancelled: task.cancel / _abort_analysis
    Cancelled --> Idle: _complete_analysis after abort
    Failed --> Idle: _complete_analysis after error

    state StartingAnalysis {
        direction LR
        StartingAnalysis : Acquire session lock
        StartingAnalysis : Create AnalysisRun
        StartingAnalysis : Submit to executor
    }

    state RunningAnalysis {
        direction LR
        RunningAnalysis : Native analysis running
        RunningAnalysis : Can be cancelled
        RunningAnalysis : Can be aborted
    }

    state Completed {
        direction LR
        Completed : Analysis finished successfully
        Completed : Update SessionRecord
    }

    state Failed {
        direction LR
        Failed : Analysis encountered error
        Failed : Update SessionRecord
    }

    state Cancelled {
        direction LR
        Cancelled : Analysis stopped by request
        Cancelled : Update SessionRecord
    }

    Idle --> StartingAnalysis: analysis.update_and_wait
    StartingAnalysis --> RunningAnalysis
    RunningAnalysis --> Completed
    RunningAnalysis --> Failed
    RunningAnalysis --> Cancelled
    Cancelled --> Idle
    Failed --> Idle
```
Sources:
- [binary_ninja_headless_mcp/lifecycle.py:200-430]()
- [tests/test_analysis_lifecycle.py:36-59]()
- [tests/test_adversarial_lifecycle.py:75-98]()

### Control Generations

Control generations are used to manage concurrent analysis attempts and ensure that only the latest analysis request is honored. When a new analysis starts, the `control_generation` on the `SessionRecord` is incremented. The `AnalysisRun` also stores this generation. If an older analysis attempt tries to complete, it checks its `control_generation` against the session's current generation. If they don't match, the older analysis is effectively ignored or marked as superseded. This prevents race conditions where an older, slower analysis might overwrite the results of a newer one.

- `SessionRecord.control_generation` [binary_ninja_headless_mcp/lifecycle.py:55]()
- `AnalysisRun.control_generation` [binary_ninja_headless_mcp/lifecycle.py:39]()

### Cancellation and Abort

- **Cancellation**: A client can request to cancel a task using `task.cancel`. This sets `cancel_requested` on the `TaskRecord` and calls its `cancel_hook`. For analysis tasks, it also sets `cancel_requested` on the `AnalysisRun`. The native analysis loop is expected to periodically check `analysis_is_aborted` and terminate if true.
- **Abort**: `analysis.abort` explicitly tells Binary Ninja to stop its analysis via `view.abort_analysis()`. This is a more forceful stop. The `_abort_analysis` method handles this by setting `cancel_requested` on the `AnalysisRun` and calling the native abort function. The `abort_future` tracks the completion of the native abort.
- **Resume after Abort**: If `resume_after_abort` is set on the `SessionRecord`, the next `analysis.update` call will attempt to resume analysis by calling `view.workflow.machine.enable()`. This is important for scenarios where analysis was temporarily paused.

Sources:
- [binary_ninja_headless_mcp/lifecycle.py:235-250]()
- [binary_ninja_headless_mcp/lifecycle.py:388-430]()
- [tests/test_analysis_lifecycle.py:52-59]()
- [tests/test_adversarial_lifecycle.py:75-98]()

### Drain Timeouts and Shutdown

#### `_drain_tasks`

The `_drain_tasks` [binary_ninja_headless_mcp/lifecycle.py:432-449]() method waits for all active tasks associated with a given session to complete or be cancelled. It uses `CLOSE_DRAIN_TIMEOUT_S` [binary_ninja_headless_mcp/lifecycle.py:15]() as a timeout. This is crucial during session closure to ensure no operations are left hanging.

#### `_shutdown`

The `_shutdown` [binary_ninja_headless_mcp/lifecycle.py:451-478]() method orchestrates the graceful shutdown of the backend.
1. It sets `_shutting_down` to `True` to prevent new operations.
2. It waits for all active MCP calls (`_active_calls`) to complete.
3. It iterates through all active sessions, marks them as `closing`, and attempts to abort any active analysis.
4. It then closes all sessions, draining their tasks.
5. Finally, it shuts down the `_executor` and sets `_shutdown_complete`.

#### `shutdown`

The public `shutdown` [binary_ninja_headless_mcp/lifecycle.py:480-485]() method acquires a `_shutdown_lock` to ensure only one shutdown process can run at a time and then calls `_shutdown`.

### Diagram: Backend Shutdown Sequence

```mermaid
sequenceDiagram
    participant Client
    participant Backend
    participant SessionRecords
    participant TaskRecords
    participant ThreadPoolExecutor

    Client->>Backend: shutdown()
    Backend->>Backend: Acquire _shutdown_lock
    Backend->>Backend: Set _shutting_down = true
    Backend->>Backend: Wait for _active_calls to be 0
    loop For each SessionRecord in _sessions
        Backend->>SessionRecords: Set record.closing = true
        alt If record.active_analysis exists
            Backend->>Backend: Call _abort_analysis(record)
        end
        Backend->>Backend: Call _close_session(record.session_id)
        Backend->>Backend: Call _drain_tasks(record.session_id)
        Backend->>SessionRecords: Remove record
        Backend->>Backend: Close native view
    end
    Backend->>ThreadPoolExecutor: shutdown()
    ThreadPoolExecutor-->>Backend: Executor terminated
    Backend->>Backend: Set _shutdown_complete = true
    Backend->>Backend: Release _shutdown_lock
    Backend-->>Client: Shutdown complete
```
Sources:
- [binary_ninja_headless_mcp/lifecycle.py:15]()
- [binary_ninja_headless_mcp/lifecycle.py:432-485]()
- [binary_ninja_headless_mcp/lifecycle_fuzzer.py:102-116]()

---

# Page: Inspection Capabilities

# Inspection Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/backend.py](binary_ninja_headless_mcp/backend.py)
- [tests/test_backend_core_extra.py](tests/test_backend_core_extra.py)
- [tests/test_bounded_native_reads.py](tests/test_bounded_native_reads.py)

</details>



## Purpose and Scope

This page details the implementation and data flow of inspection capabilities within `BinjaBackend` (`binary_ninja_headless_mcp/backend.py`). The inspection subsystem provides stateful access to binary metadata, structural elements (functions, sections, segments, symbols, and data variables), pattern matching search engines, cross-references (xrefs), disassembly listings, and multi-level Intermediate Language (IL) queries (LLIL, MLIL, HLIL, SSA). It also enforces strict memory bounds and iterator consumption limits to protect the headless MCP server from unbounded allocations when parsing large binaries.

Sources: `binary_ninja_headless_mcp/backend.py:1-5887`, `tests/test_bounded_native_reads.py:1-63`

---

## Structural Inspection: Functions, Sections, Segments, Symbols, and Data Variables

The inspection layer exposes core Binary Ninja view attributes (`binaryninja.BinaryView`) through structured JSON-serializable dictionaries. 

### Implementation Architecture
When an MCP inspection tool is invoked (e.g., listing functions or querying sections), `BinjaBackend` locks the session record and queries the underlying BinaryView API:
* **Functions:** Retrieved via iteration over `view.functions`, supporting pagination (`offset`, `limit`) and range filtering [binary_ninja_headless_mcp/backend.py:1-5886]().
* **Sections & Segments:** Mapped from `view.sections` and `view.segments`, capturing base addresses, lengths, semantics, and protection flags.
* **Symbols & Data Variables:** Queried via `view.symbols` and `view.data_vars`, resolving symbol types, ordinal mappings, and typed variable boundaries.

```mermaid
graph TD
    Client["AI Agent / MCP Client"] -->|Call Tool: list_functions / list_sections| Server["SimpleMcpServer"]
    Server -->|Dispatch| Backend["BinjaBackend"]
    Backend -->|Lock & Validate Session| SessionRecord["SessionRecord"]
    Backend -->|Query BinaryView API| BinaryView["binaryninja.BinaryView"]
    BinaryView -->|Extract Meta| StructData["JSON-Serializable Dict"]
    StructData -->|Return Response| Client

    subcode ["Code Entity Space"]
    Backend
    SessionRecord
    BinaryView
    end

    Sources: binary_ninja_headless_mcp/backend.py:1-5887
```

Sources: `binary_ninja_headless_mcp/backend.py:1-5887`, `tests/test_backend_core_extra.py:83-117`

---

## Search Engines and Pattern Matching

`BinjaBackend` provides robust search capabilities across text strings, raw byte patterns, and numeric constants. These engines support both localized navigation (`find_next_*`) and range-bounded bulk collection (`find_all_*`).

### Bounded Native Iterator Consumption
To prevent native Binary Ninja iterators from consuming excessive memory or holding unmanaged references during broad searches, the backend wraps generators with strict limits and guards against unbounded allocations [tests/test_bounded_native_reads.py:40-62]().

```mermaid
graph TD
    ClientSearch["Client Search Request"] -->|search_text / search_data| BackendMethods["BinjaBackend.search_*"]
    BackendMethods -->|Invoke Native Iterator| BinjaViewSearch["BinaryView.search"]
    BinjaViewSearch -->|Yield Matches| IteratorGuard["Iterator Consumption Guard"]
    IteratorGuard -->|Enforce limit Parameter| BoundedResults["Bounded Match List"]
    BoundedResults -->|JSON Response| ClientSearch

    subcode ["Code Entity Space"]
    BackendMethods
    BinjaViewSearch
    IteratorGuard
    end

    Sources: binary_ninja_headless_mcp/backend.py:1-5887, tests/test_bounded_native_reads.py:40-63
```

Sources: `binary_ninja_headless_mcp/backend.py:1-5887`, `tests/test_bounded_native_reads.py:40-63`, `tests/test_backend_core_extra.py:83-117`

---

## Disassembly and Intermediate Language (IL)

The inspection subsystem exposes disassembly streams and Binary Ninja's comprehensive Intermediate Language hierarchy:
* **Linear Disassembly (`disasm_linear`):** Streams formatted lines with pagination support while ensuring transient line objects are garbage-collected and not retained in memory [tests/test_bounded_native_reads.py:13-38]().
* **Low-Level IL (LLIL):** Exposes machine-independent register transfer language.
* **Medium-Level IL (MLIL):** Simplifies stack variables and control flow structures.
* **High-Level IL (HLIL):** Provides high-level C-like abstractions (loops, if-else blocks).
* **Static Single Assignment (SSA):** Exposes versioned variables and data flow chains.

Sources: `binary_ninja_headless_mcp/backend.py:1-5887`, `tests/test_bounded_native_reads.py:13-38`

---

## Bounded Native Reads and Memory Safety

Memory inspection tools (such as `read_bytes` and memory view analysis) enforce global limits defined by `MAX_MEMORY_READ_BYTES` (64 KiB) to protect the MCP communication channel and prevent denial-of-service vectors via massive memory dumps [binary_ninja_headless_mcp/backend.py:24-31]().

Sources: `binary_ninja_headless_mcp/backend.py:24-31`, `tests/test_backend_core_extra.py:118-152`

---

# Page: Mutation Capabilities

# Mutation Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/backend.py](binary_ninja_headless_mcp/backend.py)
- [tests/test_backend_core_additional.py](tests/test_backend_core_additional.py)
- [tests/test_external_actions.py](tests/test_external_actions.py)

</details>



### Purpose and Scope

This page documents the mutation operations exposed by `BinjaBackend` within `binary_ninja_headless_mcp/backend.py`. These capabilities allow AI agents and clients to modify binary views, write raw bytes, manage symbols and annotations, execute undo/redo transactions, manipulate type libraries and archives, handle databases and snapshots, configure workflows, rebase loaders, manage projects, and interact with plugins and repositories. All mutation operations require the session to be configured in read-write mode (`read_only=False`).

Sources: `[binary_ninja_headless_mcp/backend.py:1-46]()`, `[binary_ninja_headless_mcp/backend.py:176-205]()`

---

## Byte Read/Write and Patching Operations

The backend provides low-level memory inspection and mutation through reader and writer primitives. Modifications to binary content are performed via methods like `writer_write`, which translates integer values and byte sequences into direct writes on the active `BinaryView`.

```python
# Conceptual mapping of writer operations in tests
writer = real_backend.writer_write(
    session_id,
    main_start_int,
    1,
    reader["value"],
    endian="little",
)
```

Patching operations alter the underlying bytes of the `BinaryView`, automatically respecting view mutability settings and triggering incremental analysis updates when appropriate.

Diagram: Natural Language Space to Code Entity Space for Byte Operations
```mermaid
graph TD
    A["AgentRequest:WriteBytes"] --> B["BinjaBackend:writer_write"]
    B --> C["BinaryView:write"]
    C --> D["BinaryBuffer:Update"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `[tests/test_backend_core_additional.py:94-112]()`

---

## Annotations, Renames, and Metadata

Mutations to function metadata, variable names, comments, and symbols are executed directly against the active session view. Function metadata store/query/remove operations allow clients to attach structured data to specific functions or addresses.

```python
stored = real_backend.function_metadata_store(
    session_id,
    main_start,
    "mcp.fn.key",
    {"hello": "world"},
)
```

Symbol renames, comment insertions, and type applications update the Binary Ninja intermediate representation and symbol table, persisting state changes for subsequent analysis passes.

Sources: `[tests/test_backend_core_additional.py:113-126]()`

---

## Undo and Redo Transactions

Binary Ninja supports transactional edits via its undo and redo transaction mechanisms. The backend wraps these operations to ensure that batch mutations can be committed or rolled back atomically.

Diagram: Transaction State Flow
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> TransactionActive : begin_undo_transaction
    TransactionActive --> Mutating : write/annotation/patch
    Mutating --> TransactionActive : additional ops
    TransactionActive --> Committed : commit_undo_transaction
    TransactionActive --> RolledBack : abort_undo_transaction
    Committed --> Idle
    RolledBack --> Idle
```
Sources: `[binary_ninja_headless_mcp/backend.py:33-46]()`

---

## Types, Parsing, Libraries, and Archives

The backend maintains internal dictionaries for type libraries (`self._type_libraries`) and type archives (`self._type_archives`), instantiated during session initialization or loaded dynamically.
- Type parsing (`type_parse`) evaluates C-style type definitions into Binary Ninja type objects.
- Type libraries (`BNTL`) and type archives (`BNTA`) can be queried, loaded, and attached to views to resolve platform-specific APIs and standard library signatures.

Sources: `[binary_ninja_headless_mcp/backend.py:33-46]()`

---

## Databases, Snapshots, and UIDF

Binary views can be serialized into Binary Ninja Database format (`.bndb`) or snapshot archives.
- **Databases**: `database_save` writes the current state of the view to disk.
- **Snapshots**: Capture point-in-time analysis states and delta modifications.
- **UIDF**: Unified Intermediate Database Format support enables interchange of analysis databases across different backends and instances.

Sources: `[binary_ninja_headless_mcp/backend.py:33-46]()`

---

## Workflows, Loader Rebase, and Projects

- **Workflows**: Custom analysis workflows can be cloned and modified. The backend tracks workflow clones in `self._workflow_clones`.
- **Loader Rebase**: Allows shifting the base address of a loaded binary view to a new target address, updating all dependent relocations and pointer references.
- **Projects**: Managed via `self._projects`, project structures group multiple binary views and analysis databases under a unified context.

Sources: `[binary_ninja_headless_mcp/backend.py:33-46]()`

---

## Plugins and Repositories

External plugin actions, repository updates, and plugin execution commands are handled through safe abstractions. To prevent unsafe filesystem modifications during headless operation, repository actions utilize managed test doubles or controlled environment checks unless explicitly permitted.

Diagram: Natural Language Space to Code Entity Space for Plugin Operations
```mermaid
graph TD
    A["AgentRequest:ExecutePlugin"] --> B["BinjaBackend:plugin.execute"]
    B --> C["PluginCommand:execute"]
    C --> D["PluginCommandContext:view"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `[tests/test_external_actions.py:13-61]()`

---

# Page: Generic API Bridge (binja.call / binja.eval)

# Generic API Bridge (binja.call / binja.eval)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/backend.py](binary_ninja_headless_mcp/backend.py)
- [tests/test_cli_subprocess.py](tests/test_cli_subprocess.py)

</details>



The Generic API Bridge subsystem provides dynamic expression evaluation and function calling against active Binary Ninja sessions (`bv`) and the core Binary Ninja module (`bn`). This mechanism allows advanced users, automated AI agents, and custom scripts to execute arbitrary Python snippets inside the headless server environment while ensuring that standard output streams remain isolated and session security policies are enforced.

---

## 1. Expression Execution and Environment

The bridge exposes capabilities for dynamic evaluation through tool handlers that bind local evaluation contexts to specific session records (`SessionRecord`). When an evaluation request is processed, the execution environment injects key handles such as the active `BinaryView` (`bv`) and the Binary Ninja API module (`bn`), allowing direct interaction with low-level analysis objects, functions, and symbols.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentEvalRequest"]
    end
    subgraph "CodeEntitySpace"
        B["SessionRecord"] -->|holds| C["BinaryView_bv"]
        D["BinjaBackend"] -->|injects| E["Module_bn"]
        F["BinjaEvalHandler"] -->|executes| G["PythonEvalCode"]
    end
    A --> F
    C --> G
    E --> G

    classDef default fill:none,stroke:#000,stroke-width:2px;
```

*Sources: binary_ninja_headless_mcp/backend.py:33-46, tests/test_cli_subprocess.py:143-162*

---

## 2. Stdout Isolation and Stream Protection

When executing dynamic code via `binja.eval` or related bridge calls, user scripts frequently invoke printing functions (e.g., `print('hello from eval')`) for debugging or returning status summaries [tests/test_cli_subprocess.py:151-151](). In a headless JSON-RPC server operating over standard input/output streams (`stdio`), uncaptured standard output would corrupt the JSON-RPC wire protocol frames.

To prevent protocol corruption, the backend utilizes context managers such as `redirect_stdout` and `redirect_stderr` [binary_ninja_headless_mcp/backend.py:12-12]() to intercept all output generated during expression evaluation. This captured text is accumulated and safely returned inside the structured response payload rather than leaking to the raw process stdout channel [tests/test_cli_subprocess.py:158-162]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ScriptPrintCall"]
    end
    subgraph "CodeEntitySpace"
        B["BinjaEvalExecution"] -->|wrappedBy| C["redirect_stdout_StreamCapture"]
        C -->|capturesText| D["StructuredResponseStdout"]
        E["JSONRPCStream"] -->|protects| F["StdioTransportLayer"]
    end
    A --> B
    D --> F

    classDef default fill:none,stroke:#000,stroke-width:2px;
```

*Sources: binary_ninja_headless_mcp/backend.py:12-12, tests/test_cli_subprocess.py:103-162*

---

## 3. Session Protection and Safety Controls

Generic API evaluation operates within the boundaries established by the active session's security mode. Sessions can be instantiated in read-only or read-write modes (`read_only: bool`), and can enforce deterministic behavior via environment isolation flags (`DETERMINISM_ENV_KEYS`) [binary_ninja_headless_mcp/backend.py:24-28, 56-57]().

```markdown
| Mode Parameter | Default | Effect on Generic Bridge Execution |
| -------------- | ------- | ---------------------------------- |
| `read_only`    | `True`  | Restricts modifications to database views and underlying binaries. |
| `deterministic`| `True`  | Applies environment overrides (`BN_DISABLE_USER_SETTINGS`, etc.) to stabilize analysis outputs. |
```

*Sources: binary_ninja_headless_mcp/backend.py:24-31, 50-65*

---

## 4. Security Implications and Sandbox Considerations

The `binja.call` and `binja.eval` capabilities execute arbitrary Python code within the security context of the host process running the Binary Ninja headless MCP server. Consequently, this bridge introduces significant security implications:
* **Code Execution Privilege**: Any client or agent with access to the MCP server can execute arbitrary system commands or Python APIs if the underlying OS environment permits.
* **Session Isolation**: While sessions isolate Binary Ninja `BinaryView` instances and state variables, Python code execution shares the global interpreter space unless explicitly sandboxed externally.
* **Mitigation Strategies**: Deployments exposed to untrusted agents should enforce strict network access controls, operate containers with minimal privileges, and configure sessions with appropriate read-only constraints.

*Sources: binary_ninja_headless_mcp/backend.py:33-65, tests/test_cli_subprocess.py:103-162*

---

# Page: binja_cli Command-Line Client

# binja_cli Command-Line Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BINJA_CLI.md](BINJA_CLI.md)
- [binary_ninja_headless_mcp/binja_cli.py](binary_ninja_headless_mcp/binja_cli.py)

</details>



## Purpose and Scope

The `binja_cli` command-line client (also aliased as `binja-cli`) exposes the complete Binary Ninja Headless MCP tool catalog directly to shell environments, scripts, and AI agents without requiring them to speak raw JSON-RPC over stdio or TCP [BINJA_CLI.md:3-7](). Implemented in `binary_ninja_headless_mcp/binja_cli.py`, the client acts as a thin wrapper over a unified `dispatch(method, params)` interface [binary_ninja_headless_mcp/binja_cli.py:1-18](). It supports schema-derived flags, automatic type coercion, output rendering controls, session tracking, and background server lifecycle management [BINJA_CLI.md:3-127]().

This page provides a high-level architectural overview of the CLI client. Detailed mechanics are organized into the following child pages:
- **4.1** [Commands, Flags and Schema Coercion](#4.1) — Covers subcommands (`call`, `list`, `tools`, `describe`, `raw`, `batch`, `server`), schema-derived flags, type coercion, `@file` and stdin data sources, output formatting, and auto-session behavior.
- **4.2** [Transports and Managed Servers](#4.2) — Covers `InProcessTransport`, `RemoteTransport`, managed server live state, background server start/stop workflows, and parity with in-process dispatch.
- **4.3** [CLI Verification Harness](#4.3) — Covers the `cli_verify` test suite covering reads, mutations, stateful sessions, wire communication, and worker processes.

Sources: `BINJA_CLI.md:1-127](), [binary_ninja_headless_mcp/binja_cli.py:1-45]()`

---

## Architectural Overview

The CLI client bridges external tool invocations to the core server and backend infrastructure. Depending on the invocation flags and environment variables, `binja_cli` instantiates either a local in-process execution context (using `SimpleMcpServer` and `BinjaBackend`) or a remote TCP client communicating via line-delimited JSON-RPC [binary_ninja_headless_mcp/binja_cli.py:1-18]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["UserShellOrAgent"]
        Command["BinjaCliCommandInvocation"]
    end

    subgraph "Code Entity Space"
        CliMain["binary_ninja_headless_mcp/binja_cli.py"] --> Coerce["coerce_value()"]
        CliMain --> Transports["RemoteTransport / InProcessTransport"]
        Transports --> Server["SimpleMcpServer.handle_request()"]
        Server --> Backend["BinjaBackend"]
    end

    CLI --> Command
    Command --> CliMain

    style CLI fill:none,stroke:#333,stroke-width:2px
    style Command fill:none,stroke:#333,stroke-width:2px
    style CliMain fill:none,stroke:#333,stroke-width:2px
    style Coerce fill:none,stroke:#333,stroke-width:2px
    style Transports fill:none,stroke:#333,stroke-width:2px
    style Server fill:none,stroke:#333,stroke-width:2px
    style Backend fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: `binja_cli` request dispatch architecture bridging user shell invocations to core backend components.*

Sources: `binary_ninja_headless_mcp/binja_cli.py:1-37](), [BINJA_CLI.md:3-67]()`

---

## Sub-Topics and Child Pages

### 4.1 Commands, Flags and Schema Coercion

The CLI client provides specialized verbs (`call`, `list`, `tools`, `describe`, `raw`, `batch`, and `server`) designed to mirror tool definitions derived from `binary_ninja_headless_mcp.catalog.TOOL_DEFINITIONS` [BINJA_CLI.md:130-167](). Arguments passed to `call` undergo strict validation and type coercion via functions such as `coerce_value()` and `_parse_int()` [binary_ninja_headless_mcp/binja_cli.py:81-192](). Output rendering supports raw JSON envelopes, quiet summary modes, and dotpath field extractions (`--raw`, `--quiet`, `--field`) [BINJA_CLI.md:108-127]().

For detailed information on subcommand syntax, schema-derived flag generation, `@file` and stdin value loading, and auto-session management, see [Commands, Flags and Schema Coercion](#4.1).

Sources: `BINJA_CLI.md:130-167](), [binary_ninja_headless_mcp/binja_cli.py:81-192]()`

### 4.2 Transports and Managed Servers

Invocation requests are routed through transport abstractions that determine whether execution occurs locally or across a network socket [binary_ninja_headless_mcp/binja_cli.py:8-15](). The client supports ephemeral in-process backends, explicit TCP connections (`--connect HOST:PORT`), and managed background servers (`binja_cli server start/stop`) that maintain session state across multiple command invocations [BINJA_CLI.md:46-107]().

For detailed information on `InProcessTransport`, `RemoteTransport`, managed server state files, and parity rules, see [Transports and Managed Servers](#4.2).

Sources: `BINJA_CLI.md:46-107](), [binary_ninja_headless_mcp/binja_cli.py:8-18]()`

### 4.3 CLI Verification Harness

To ensure that every tool in the catalog operates correctly against real binaries, the test suite includes a comprehensive verification harness (`cli_verify`). This harness exercises reads, mutations, stateful transitions, wire protocols, and worker concurrency end-to-end [CLI_VERIFICATION.md:1-50]().

For detailed information on running verification scripts, interpreting test results, and handling binary fixtures, see [CLI Verification Harness](#4.3).

Sources: `BINJA_CLI.md:1-127]()`

---

# Page: Commands, Flags and Schema Coercion

# Commands, Flags and Schema Coercion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/binja_cli.py](binary_ninja_headless_mcp/binja_cli.py)
- [binary_ninja_headless_mcp/cli_docs.py](binary_ninja_headless_mcp/cli_docs.py)
- [tests/test_binja_cli.py](tests/test_binja_cli.py)
- [tests/test_binja_cli_docs.py](tests/test_binja_cli_docs.py)

</details>



This page details the implementation, command structure, flag parsing logic, schema-derived option generation, type coercion rules, input sources, and output rendering mechanisms of the `binja_cli` client (`[binary_ninja_headless_mcp/binja_cli.py:1-202]()`). The native command-line interface provides shells, scripts, and AI agents with direct access to all server tools without requiring a native MCP JSON-RPC wire transport for every interaction.

---

## Subcommands Overview

The `binja_cli` entry point exposes a suite of subcommands designed for interactive use, batch scripting, debugging, and running embedded server instances. The main entry handler parses arguments and dispatches to specific subcommand logic:

* `call`: Invokes a specific tool name with flags derived dynamically from its JSON schema.
* `list`: Enumerates all available tool names in the registry.
* `tools`: Prints a complete catalog of tools and their JSON schemas.
* `describe`: Inspects the schema, description, and effective defaults of a single tool.
* `raw`: Dispatches a raw JSON-RPC request line-by-line via stdin or arguments.
* `batch`: Executes multiple JSON-RPC requests sequentially from a file or stream.
* `server`: Boots a standalone MCP server instance (stdio or TCP).

Sources: `[binary_ninja_headless_mcp/binja_cli.py:1-48]()`

---

## Schema-Derived Flags and Argument Parsing

Every tool defined in `[binary_ninja_headless_mcp/catalog.py]()` contains an `inputSchema` specifying its properties, types, and constraints. `binja_cli` dynamically builds argparse flags from these schemas at runtime:

1. **Flag Generation**: For each property in a tool's `inputSchema`, flags like `--property` and type-overridden variants (`--property:json`, `--property:bool`, etc.) are registered.
2. **Value Sources**: Arguments can be provided via direct string literals, `@file` syntax (reading content from a file path), or `-` (reading a single stream from standard input, cached in `_STDIN_CACHE`) `[binary_ninja_headless_mcp/binja_cli.py:58-110]()`.
3. **Type Coercion**: `coerce_value()` inspects the property's schema type (`integer`, `number`, `boolean`, `object`, `array`, or union/untyped types) and safely converts the raw string input `[binary_ninja_headless_mcp/binja_cli.py:167-202]()`. Address fields (`oneOf[integer, string]`) are passed through as raw strings so Binary Ninja can interpret hex strings (e.g., `0x401000`) or decimals natively.

```mermaid
graph TD
    A["UserCommand"] --> B["binja_cli.py:build_cli_parser"]
    B --> C["binja_cli.py:parse_tool_rest"]
    C --> D["binja_cli.py:coerce_value"]
    D --> E["ParsedArgumentsDict"]
    
    subclass A natural_language_space
    subclass E code_entity_space

    Sources: [binary_ninja_headless_mcp/binja_cli.py:167-202]()
```

Sources: `[binary_ninja_headless_mcp/binja_cli.py:58-202](), [binary_ninja_headless_mcp/catalog.py:1-50]()`

---

## Auto-Session and Environment Integration

When interacting with stateful backends, `binja_cli` supports automatic session management via environment variables or explicit flags. 
* If a session ID is not explicitly provided on invocations that require one, the client checks environmental configuration or automatically initializes or utilizes cached session contexts.
* The client supports both **In-process** execution (instantiating `BinjaBackend` and `SimpleMcpServer` directly within the same process for ephemeral calls) and **Remote** execution (connecting via TCP socket using `BINJA_CLI_CONNECT`) `[binary_ninja_headless_mcp/binja_cli.py:8-15]()`.

Sources: `[binary_ninja_headless_mcp/binja_cli.py:8-15]()`

---

## Output Rendering and Formatting

Tool results can be formatted and filtered at the client level using specialized output flags:

* `--raw`: Outputs the complete JSON-RPC response dictionary containing wrapper structures like `structuredContent` and metadata `[tests/test_binja_cli.py:171-183]()`.
* `--quiet`: Suppresses decorative formatting and extracts primary content fields.
* `--field <path>`: Extracts a nested value using dot-notation paths (e.g., `a.0.b`) via `_extract_path()`, raising `CliUsageError` if the path traversal fails or indices are out of bounds `[tests/test_binja_cli.py:190-195]()`.

```mermaid
graph TD
    A["ToolExecutionResult"] --> B["binja_cli.py:main"]
    B --> C{"OutputFlag"}
    C -->|"--raw"| D["PrintFullJsonRpcEnvelope"]
    C -->|"--field"| E["binja_cli.py:_extract_path"]
    C -->|"--quiet"| F["PrintStreamContent"]
    C -->|"Default"| G["PrintStandardJson"]

    subclass A natural_language_space
    subclass E code_entity_space

    Sources: [binary_ninja_headless_mcp/binja_cli.py:1-202](), [tests/test_binja_cli.py:171-195]()
```

Sources: `[binary_ninja_headless_mcp/binja_cli.py:1-202](), [tests/test_binja_cli.py:171-195]()`

---

# Page: Transports and Managed Servers

# Transports and Managed Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/managed_cli.py](binary_ninja_headless_mcp/managed_cli.py)
- [tests/test_binja_cli_independent.py](tests/test_binja_cli_independent.py)
- [tests/test_binja_cli_managed.py](tests/test_binja_cli_managed.py)
- [tests/test_binja_cli_parity.py](tests/test_binja_cli_parity.py)
- [tests/test_binja_cli_subprocess.py](tests/test_binja_cli_subprocess.py)

</details>



## Purpose and Scope

This page documents the transport mechanisms and background server management infrastructure implemented in `binary_ninja_headless_mcp`. The `binja_cli` client communicates with MCP servers through an abstract dispatch interface, supporting both zero-overhead in-process execution (`InProcessTransport`) and networked TCP communication (`RemoteTransport`). Additionally, the managed server subsystem (`binary_ninja_headless_mcp/managed_cli.py` [binary_ninja_headless_mcp/managed_cli.py:1-419]()) provides secure, user-owned, persistent background workers with process-identity verification, locking, and automatic port cleanup.

---

## 1. Transport Abstraction Layer (`InProcessTransport` vs `RemoteTransport`)

The CLI client abstracts JSON-RPC server interaction behind a uniform dispatch interface. Depending on invocation flags or environment variables, `binja_cli` selects between direct in-process calls and remote TCP sockets.

### Architecture and Data Flow

```mermaid
graph TD
    subgraph "Client Space"
        CLI["binja_cli main entrypoint"] --> Trans{Select Transport}
    end

    subgraph "Transport Implementations"
        Trans -->| "--fake-backend or direct" | IPT["InProcessTransport"]
        Trans -->| "--connect or managed" | RT["RemoteTransport"]
    end

    subgraph "Server Target"
        IPT -->| "Direct call" | SMS["SimpleMcpServer\n(binary_ninja_headless_mcp/server.py)"]
        RT -->| "TCP JSON-RPC socket" | TCP["TCP Listener / Worker Process\n(binary_ninja_headless_mcp/managed_cli.py)"]
    end

    style CLI fill:#fff,stroke:#333,stroke-width:2px
    style Trans fill:#fff,stroke:#333,stroke-width:2px
    style IPT fill:#fff,stroke:#333,stroke-width:2px
    style RT fill:#fff,stroke:#333,stroke-width:2px
    style SMS fill:#fff,stroke:#333,stroke-width:2px
    style TCP fill:#fff,stroke:#333,stroke-width:2px
```

*   **`InProcessTransport`**: Bypasses network and serialization overhead by instantiating a `SimpleMcpServer` [tests/test_binja_cli_parity.py:16-16]() directly inside the client process. Tool calls are dispatched as Python dictionary structures matching the JSON-RPC method signatures.
*   **`RemoteTransport`**: Opens a TCP socket connection to a specified host and port (or a managed background server) [tests/test_binja_cli_independent.py:60-65](). It serializes requests into newline-delimited JSON-RPC 2.0 payloads and parses incoming responses [tests/test_binja_cli_independent.py:38-43]().

Sources: `binary_ninja_headless_mcp/managed_cli.py`, `tests/test_binja_cli_independent.py`, `tests/test_binja_cli_parity.py`

---

## 2. Managed Server Lifecycle (`managed_cli`)

The managed server system allows users to spawn, inspect, restart, and stop persistent background workers via `binja-cli server` commands [tests/test_binja_cli_subprocess.py:59-100](). State and control tokens are restricted to the local user via strict filesystem permissions.

### State Directory and File Locking

Managed state is stored within a private cache directory (configurable via `BINJA_CLI_HOME` or `XDG_RUNTIME_DIR`) [binary_ninja_headless_mcp/managed_cli.py:37-43](). To prevent race conditions during concurrent server startups or shutdowns, the module utilizes exclusive POSIX file locking (`flock`) on a lockfile [binary_ninja_headless_mcp/managed_cli.py:46-77]().

```mermaid
sequenceDiagram
    participant User as "binja_cli server"
    participant Lock as "_locked() (server.lock)"
    participant State as "_write_state() (server.json)"
    participant Worker as "_worker() Background Process"

    User->>Lock: Acquire exclusive POSIX flock
    Lock--is authorized-->User: Lock acquired
    User->>Worker: Spawn background server subprocess
    Worker->>State: Write server.json (pid, token, host, port)
    User->>Lock: Release lock via flock unlock
    Note over User,Worker: Background server is now live and managed
```

Sources: `binary_ninja_headless_mcp/managed_cli.py`

---

## 3. Live State Verification and Process Identity

To guard against PID recycling vulnerabilities (where an OS assigns a dead server's PID to an unrelated new process) and stale configuration files, `managed_cli.py` implements rigorous process verification checks.

### Process Identity (`_identity`)
On Linux systems, the worker extracts start ticks and boot identifiers from `/proc/{pid}/stat` and `/proc/sys/kernel/random/boot_id` [binary_ninja_headless_mcp/managed_cli.py:79-90](). If a process has terminated (marked as zombie `Z` in stat) or if the system boot UUID has changed, the stored PID is recognized as stale [binary_ninja_headless_mcp/managed_cli.py:84-87]().

### Verification Flow (`_verify`)
Before treating a background server as active, `live_state()` [binary_ninja_headless_mcp/managed_cli.py:175-186]() performs:
1. State file loading and structural validation (`_read_state`) [binary_ninja_headless_mcp/managed_cli.py:92-115]().
2. Process identity verification against `/proc` [binary_ninja_headless_mcp/managed_cli.py:177]().
3. An authenticated JSON-RPC handshake (`binja-cli/identity`) to confirm token ownership and protocol compatibility [binary_ninja_headless_mcp/managed_cli.py:161-173]().

Sources: `binary_ninja_headless_mcp/managed_cli.py`, `tests/test_binja_cli_managed.py`

---

## 4. Parity and Dispatch Consistency

The test suite enforces strict behavioral parity between in-process dispatch and remote/managed server dispatch. Every tool defined in `catalog.py` (`TOOL_DEFINITIONS`) undergoes validation to ensure argument coercion, envelope structures (`structuredContent` vs `content`), and error handling match identically regardless of transport [tests/test_binja_cli_parity.py:39-77]().

```mermaid
graph TD
    subgraph "Test Harness"
        TD["TOOL_DEFINITIONS\n(catalog.py)"] --> PT["test_every_tool_preserves_arguments_and_mcp_envelope"]
    end

    subgraph "Dispatch Paths"
        PT -->| "In-Process Route" | ISS["SimpleMcpServer.handle_request()"]
        PT -->| "CLI Route" | CLI["binja_cli.main() -> RemoteTransport"]
    end

    subgraph "Assertions"
        ISS --> Assert["Assert identical JSON-RPC results and caps"]
        CLI --> Assert
    end

    style TD fill:#fff,stroke:#333,stroke-width:2px
    style PT fill:#fff,stroke:#333,stroke-width:2px
    style ISS fill:#fff,stroke:#333,stroke-width:2px
    style CLI fill:#fff,stroke:#333,stroke-width:2px
    style Assert fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `binary_ninja_headless_mcp/catalog.py`, `tests/test_binja_cli_parity.py`, `tests/test_binja_cli_subprocess.py`

---

# Page: CLI Verification Harness

# CLI Verification Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLI_VERIFICATION.md](CLI_VERIFICATION.md)
- [binary_ninja_headless_mcp/cli_verify.py](binary_ninja_headless_mcp/cli_verify.py)
- [binary_ninja_headless_mcp/cli_verify_mutations.py](binary_ninja_headless_mcp/cli_verify_mutations.py)
- [binary_ninja_headless_mcp/cli_verify_reads.py](binary_ninja_headless_mcp/cli_verify_reads.py)
- [binary_ninja_headless_mcp/cli_verify_special.py](binary_ninja_headless_mcp/cli_verify_special.py)
- [binary_ninja_headless_mcp/cli_verify_stateful.py](binary_ninja_headless_mcp/cli_verify_stateful.py)
- [binary_ninja_headless_mcp/cli_verify_wire.py](binary_ninja_headless_mcp/cli_verify_wire.py)
- [binary_ninja_headless_mcp/cli_verify_worker.py](binary_ninja_headless_mcp/cli_verify_worker.py)

</details>



## Purpose and Scope

The CLI Verification Harness (`binary_ninja_headless_mcp.cli_verify`) is an auditable, fail-closed testing framework designed to exercise every registered tool end-to-end against a real, compiled binary (`binja_cli_native.c`). Unlike standard unit tests that might mock backend state or verify only exit codes, the verification harness enforces that every tool in the catalog has an explicit, successful semantic assertion across multiple transport mechanisms, argument styles, and variants.

Sources: `binary_ninja_headless_mcp/cli_verify.py:1-8` [binary_ninja_headless_mcp/cli_verify.py:1-8]()

---

## Harness Architecture and Execution Flow

The harness compiles a controlled test binary, initializes isolated workspace directories, and coordinates multiple specialized verification modules (`reads`, `mutations`, `stateful`, `special`). It supports multiple transport and execution strategies, including in-process dispatch, loopback TCP via transparent wire recording (`cli_verify_wire.py`), and persistent subprocess workers (`cli_verify_worker.py`).

```mermaid
graph TD
    A["CLI Verification Entry Point"] --> B["Build Fixture binary_ninja_headless_mcp/cli_verify.py:158-205"]
    B --> C["Execute Reads cli_verify_reads.py:10-12"]
    B --> D["Execute Mutations cli_verify_mutations.py:12-25"]
    B --> E["Execute Stateful Tests cli_verify_stateful.py:17-18"]
    B --> F["Execute Special Fixtures cli_verify_special.py:1-7"]
    C --> G["Transport Dispatch binja_cli_worker.py:77-105"]
    D --> G
    E --> G
    F --> G
    G --> H["Wire Recorder cli_verify_wire.py:138-163"]
    H --> I["Coverage Ledger & Evidence"]

    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
    style H fill:#fff,stroke:#000,stroke-width:2px
    style I fill:#fff,stroke:#000,stroke-width:2px
```
Sources: `binary_ninja_headless_mcp/cli_verify.py:158-205` [binary_ninja_headless_mcp/cli_verify.py:158-205](), `binary_ninja_headless_mcp/cli_verify_reads.py:10-12` [binary_ninja_headless_mcp/cli_verify_reads.py:10-12](), `binary_ninja_headless_mcp/cli_verify_mutations.py:12-25` [binary_ninja_headless_mcp/cli_verify_mutations.py:12-25](), `binary_ninja_headless_mcp/cli_verify_stateful.py:17-18` [binary_ninja_headless_mcp/cli_verify_stateful.py:17-18](), `binary_ninja_headless_mcp/cli_verify_special.py:1-7` [binary_ninja_headless_mcp/cli_verify_special.py:1-7](), `binary_ninja_headless_mcp/cli_verify_wire.py:138-163` [binary_ninja_headless_mcp/cli_verify_wire.py:138-162](), `binary_ninja_headless_mcp/cli_verify_worker.py:77-105` [binary_ninja_headless_mcp/cli_verify_worker.py:77-105]()

---

## Verification Module Family

The verification logic is partitioned into modular test files, each handling a distinct functional domain of Binary Ninja's capabilities.

### Inspection and Read Tools (`cli_verify_reads.py`)
`run_reads` exercises inspection and architecture tools, verifying binary summaries, pagination limits, function lookups, basic block enumeration, linear disassemblies, and all Intermediate Language (IL) levels (`llil`, `mlil`, `hlil`) along with their SSA variants.

Sources: `binary_ninja_headless_mcp/cli_verify_reads.py:10-12` [binary_ninja_headless_mcp/cli_verify_reads.py:10-12]()

### Mutation Scenarios (`cli_verify_mutations.py`)
`run_mutations` tests mutable `BinaryView` operations through the CLI transport, ensuring independent readback and reversible fixtures. It covers memory editing (`memory.read`, `memory.write`, `memory.writer_write`, `memory.reader_read`), raw view insertions/removals, annotations, metadata, undo transactions, patch operations, and loader rebasing (`loader.rebase`).

Sources: `binary_ninja_headless_mcp/cli_verify_mutations.py:12-25` [binary_ninja_headless_mcp/cli_verify_mutations.py:12-25]()

### Stateful Persistence (`cli_verify_stateful.py`)
Stateful verification tests complex object persistence across session boundaries, such as native project creation (`project.create`), folder hierarchies, file attachments, metadata nesting (`project.metadata_store`), type library serialization (`type_library.create`), and symbol/type exports.

Sources: `binary_ninja_headless_mcp/cli_verify_stateful.py:17-18` [binary_ninja_headless_mcp/cli_verify_stateful.py:17-18]()

### Special Fixtures (`cli_verify_special.py`)
`cli_verify_special.py` handles debug parsers, plugin command registrations, and repository manager actions. Because these require specific hook registrations prior to licensed runtime initialization, this module runs before core initialization and configures isolated user directories.

Sources: `binary_ninja_headless_mcp/cli_verify_special.py:1-7` [binary_ninja_headless_mcp/cli_verify_special.py:1-7]()

---

## Transport and Worker Infrastructure

### Transparent TCP Wire Recorder (`cli_verify_wire.py`)
The wire recorder provides a loopback proxy server (`_RecorderServer`) that records raw JSON-RPC requests and responses passing between the CLI client and the MCP server. It writes audit logs as JSONL records without altering or inspecting traffic payloads during normal proxying.

```python
@contextlib.contextmanager
def record_proxy(target_host: str, target_port: int, output_path: str | Path) -> Iterator[Any]:
    ...
```
Sources: `binary_ninja_headless_mcp/cli_verify_wire.py:1-6` [binary_ninja_headless_mcp/cli_verify_wire.py:1-6](), `binary_ninja_headless_mcp/cli_verify_wire.py:138-163` [binary_ninja_headless_mcp/cli_verify_wire.py:138-162]()

### Persistent Subprocess Worker (`cli_verify_worker.py`)
`CliWorker` accelerates verification by running sequential CLI commands inside a single persistent child process (`binary_ninja_headless_mcp.cli_verify_worker`). It manages non-blocking pipes using `selectors` and handles timeouts and stderr capturing.

```python
class CliWorker:
    def __init__(self, env: Mapping[str, str] | None = None) -> None:
        ...
    def invoke(self, argv: list[str], stdin: str = "", timeout: float = 180) -> dict[str, Any]:
        ...
```
Sources: `binary_ninja_headless_mcp/cli_verify_worker.py:1-7` [binary_ninja_headless_mcp/cli_verify_worker.py:1-7](), `binary_ninja_headless_mcp/cli_verify_worker.py:77-105` [binary_ninja_headless_mcp/cli_verify_worker.py:77-105]()

---

## Results Interpretation and Coverage Ledger

To guarantee thoroughness, the harness maintains a strict requirement dictionary (`REQUIRED_VARIANTS`) defining mandatory variants for tools like `workflow.machine.control`, `plugin.execute`, `il.function`, and `memory.reader_read`. 

```mermaid
graph TD
    A["CLI Invocation cli_verify_worker.py:_execute"] --> B["Execute binja_cli.main binary_ninja_headless_mcp/binja_cli.py"]
    B --> C["JSON-RPC Transport binary_ninja_headless_mcp/SimpleMcpServer"]
    C --> D["Backend Tool Execution binary_ninja_headless_mcp/BinjaBackend"]
    D --> E["Semantic Assertion Evaluation cli_verify.py"]
    E -->|Success| F["Record in Coverage Ledger"]
    E -->|Failure| G["Raise VerificationFailure binary_ninja_headless_mcp/cli_verify.py:150-151"]
    F --> H["Incremental Evidence Output /path/to/evidence"]

    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
    style H fill:#fff,stroke:#000,stroke-width:2px
```
Sources: `binary_ninja_headless_mcp/cli_verify.py:37-147` [binary_ninja_headless_mcp/cli_verify.py:37-147](), `binary_ninja_headless_mcp/cli_verify.py:150-151` [binary_ninja_headless_mcp/cli_verify.py:150-151](), `binary_ninja_headless_mcp/cli_verify_worker.py:25-59` [binary_ninja_headless_mcp/cli_verify_worker.py:25-59]()

---

# Page: Testing, Fuzzing and CI

# Testing, Fuzzing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope
This page provides an overview of the quality infrastructure for `binary-ninja-headless-mcp`, encompassing the mock licensing backend, feature fuzzers, wire-level lifecycle fuzzers, pytest test suites, and GitHub Actions continuous integration workflows. 

As a parent page, this document outlines the high-level architecture of the testing ecosystem. For detailed breakdowns, refer to the child pages:
- [Fake Binary Ninja Backend](#5.1)
- [Feature Fuzzer](#5.2)
- [Lifecycle Fuzzer and Adversarial Tests](#5.3)
- [Test Suite Organization and CI](#5.4)

---

## Quality Infrastructure Overview

The quality ecosystem ensures protocol conformance, robustness against malformed inputs, and license-free execution in headless environments. The system combines unit tests, integration tests against compiled fixtures, a complete mock Binary Ninja API (`fake_binja.py`), automated schema fuzzers, and a GitHub Actions CI runner.

```mermaid
graph TD
    subgraph "CI & Quality Workflow [.github/workflows/ci.yml]"
        CI[("GitHub Actions Job: quality")]
        Ruff[("Ruff Format & Lint")]
        Pytest[("Pytest Test Suite")]
    end

    subgraph "Test Execution Context [tests/conftest.py]"
        RealBackend["BinjaBackend (Real License)"]
        FakeBackend["BinjaBackend (fake_binja.py)"]
        Server["SimpleMcpServer"]
    end

    subgraph "Fuzzing & Adversarial"
        FeatureFuzz["McpFeatureFuzzer"]
        LifecycleFuzz["LifecycleFuzzer / WireClient"]
    end

    CI --> Ruff
    CI --> Pytest
    Pytest --> RealBackend
    Pytest --> FakeBackend
    Pytest --> FeatureFuzz
    Pytest --> LifecycleFuzz
    RealBackend --> Server
    FakeBackend --> Server

    classDef default font-family:monospace;
```
*Sources: [.github/workflows/ci.yml:1-33](), [tests/conftest.py:1-44]()*

---

## 5.1. Fake Binary Ninja Backend
To run tests and headless instances without requiring an active Binary Ninja commercial or personal license, the package includes a mock module architecture. This subsystem emulates core Binary Ninja data structures, views, functions, symbols, and low-level intermediate language (LLIL) objects.

For details, see [Fake Binary Ninja Backend](#5.1).
*Sources: [.github/workflows/ci.yml:10-11]()*

---

## 5.2. Feature Fuzzer
The feature fuzzer exercises the complete tool catalog systematically. Using `McpFeatureFuzzer` alongside `LocalMcpClient` and `FuzzState`, it performs catalog sweeps, generates randomized schema-driven arguments, tests various tool categories, and generates error reports against configurable thresholds.

For details, see [Feature Fuzzer](#5.2).
*Sources: [tests/conftest.py:1-44]()*

---

## 5.3. Lifecycle Fuzzer and Adversarial Tests
Adversarial testing validates state machine resilience, concurrent request handling, race conditions, and session cancellation. `LifecycleFuzzer` and `WireClient` drive state transitions, record execution traces in `trace.jsonl`, and utilize mock modules like `ControlledModule` and `ControlledView` to simulate faults and slow operations.

For details, see [Lifecycle Fuzzer and Adversarial Tests](#5.3).
*Sources: [tests/conftest.py:1-44]()*

---

## 5.4. Test Suite Organization and CI
The test suite resides in the `tests/` directory, leveraging pytest fixtures (such as `sample_binary_path`, `real_backend`, and `real_server`) compiled from source fixtures like `hello.c` and `binja_cli_native.c`. It runs AST-based registry consistency checks, CLI regression checks, and native coverage tests. 

```mermaid
graph TD
    subgraph "Test Suite [tests/]"
        Conftest["conftest.py\n- sample_binary_path()\n- real_backend()\n- real_server()"]
        Fixtures["fixtures/\n- hello.c\n- binja_cli_native.c"]
        Tests["Pytest Execution\n- Registry AST Tests\n- CLI Regression Tests"]
    end

    subgraph "CI Pipeline [.github/workflows/ci.yml]"
        Action["GitHub Actions\n- ubuntu-latest\n- Python 3.11\n- BINJA_NINJA_HEADLESS_MCP_FAKE_BACKEND=1"]
    end

    Action --> Tests
    Conftest --> Tests
    Fixtures --> Conftest

    classDef default font-family:monospace;
```
*Sources: [.github/workflows/ci.yml:1-33](), [tests/conftest.py:1-44]()*

For details, see [Test Suite Organization and CI](#5.4).

---

# Page: Fake Binary Ninja Backend

# 5.1. Fake Binary Ninja Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/cli.py](binary_ninja_headless_mcp/cli.py)
- [binary_ninja_headless_mcp/fake_binja.py](binary_ninja_headless_mcp/fake_binja.py)

</details>



The `fake_binja.py` module provides a mock implementation of the core Binary Ninja API, enabling testing and development of `binary-ninja-headless-mcp` without requiring a Binary Ninja license or installation. This is particularly useful for CI/CD pipelines, local development, and running the `binja_cli` client in a `--fake-backend` mode.

The fake backend mimics essential Binary Ninja objects like `BinaryView`, `Function`, `Symbol`, and `StringRef`, providing just enough functionality to satisfy the expectations of the `BinjaBackend` and the MCP tool handlers.

Sources:
* [binary_ninja_headless_mcp/fake_binja.py:1-130]()

## Implementation Details

The `fake_binja.py` module defines several classes that mirror their real Binary Ninja counterparts:

*   `FakeSymbol`: A dataclass representing a symbol, primarily holding a `full_name`.
*   `FakeFunction`: A dataclass representing a function, with `start` address and `name`. It also includes a `llil` property returning a `SimpleNamespace` to simulate LLIL instructions and a `symbol` property returning a `FakeSymbol`.
*   `FakeStringRef`: A dataclass representing a string reference, with `start` address, `length`, `value`, and `type`.
*   `FakeFile`: A simple class to simulate a file object, tracking its `filename` and `closed` state.
*   `FakeBinaryView`: This is the most comprehensive fake object, mimicking `binaryninja.BinaryView`. It holds a `FakeFile`, basic architecture and view type information, start/end addresses, an entry point, and pre-defined lists of `FakeFunction` and `FakeStringRef` objects. It also includes methods like `update_analysis_and_wait`, `abort_analysis`, `search`, `create_database`, `read`, `get_function_at`, `get_functions_containing`, and `save`.
*   `FakeBinaryNinjaModule`: This class acts as the top-level `binaryninja` module. It provides `__version__`, `core_version`, `get_install_directory`, and a `load` method that returns a `FakeBinaryView`.
*   `make_fake_module()`: A factory function that instantiates and returns a `FakeBinaryNinjaModule`.

Sources:
* [binary_ninja_headless_mcp/fake_binja.py:11-130]()

### `FakeBinaryView` Internals

The `FakeBinaryView` class is central to the fake backend. It initializes with a `filename` and sets up default values for properties like `arch`, `view_type`, `start`, `end`, and `entry_point` [binary_ninja_headless_mcp/fake_binja.py:48-54](). It populates a list of `FakeFunction` objects for "entry" and "main" and `FakeStringRef` objects for "hello" and "world" [binary_ninja_headless_mcp/fake_binja.py:55-62]().

Analysis state is simulated with `analysis_state` and `analysis_is_aborted` attributes [binary_ninja_headless_mcp/fake_binja.py:63-64](). The `workflow` attribute is a `SimpleNamespace` that includes a mock `enable` method for analysis [binary_ninja_headless_mcp/fake_binja.py:65-66]().

Key methods include:
*   `update_analysis_and_wait()` and `update_analysis()`: These methods simply set `analysis_is_aborted` to `False` [binary_ninja_headless_mcp/fake_binja.py:70-75]().
*   `abort_analysis()`: Sets `analysis_is_aborted` to `True` [binary_ninja_headless_mcp/fake_binja.py:77-78]().
*   `search()`: Returns hardcoded results for "hello" and "world" patterns [binary_ninja_headless_mcp/fake_binja.py:79-84]().
*   `create_database()`: Creates a dummy file at the given path [binary_ninja_headless_mcp/fake_binja.py:86-89]().
*   `read()`: Returns a byte string of the requested length if the address is within the fake binary's range [binary_ninja_headless_mcp/fake_binja.py:90-94]().
*   `get_function_at()`: Retrieves a `FakeFunction` by its start address [binary_ninja_headless_mcp/fake_binja.py:95-97]().
*   `get_functions_containing()`: Returns a list of `FakeFunction` objects whose address range contains the given address [binary_ninja_headless_mcp/fake_binja.py:98-100]().
*   `save()`: A no-op method that always returns `True` [binary_ninja_headless_mcp/fake_binja.py:101-104]().

Sources:
* [binary_ninja_headless_mcp/fake_binja.py:47-104]()

### `FakeBinaryNinjaModule` and `make_fake_module`

The `FakeBinaryNinjaModule` class provides static methods to mimic the top-level `binaryninja` module's behavior. It reports a fake version and installation directory [binary_ninja_headless_mcp/fake_binja.py:107-116](). The `load` method is crucial, as it's called by the `BinjaBackend` to open a binary. It returns a new `FakeBinaryView` instance, ignoring analysis options [binary_ninja_headless_mcp/fake_binja.py:117-124]().

The `make_fake_module()` function is the entry point for obtaining the fake Binary Ninja module [binary_ninja_headless_mcp/fake_binja.py:127-130]().

Sources:
* [binary_ninja_headless_mcp/fake_binja.py:106-130]()

## Data Flow and Usage

The fake backend is integrated into the `binja_cli` client via the `load_binja_module` function [binary_ninja_headless_mcp/cli.py:33-45]().

```mermaid
graph TD
    A[CLI Execution] --> B{Check --fake-backend flag or env var};
    B -- Yes --> C[Call make_fake_module()];
    B -- No --> D{Try to import binaryninja};
    C --> E[FakeBinaryNinjaModule instance];
    D -- Success --> F[Real binaryninja module];
    D -- Failure --> G[Raise RuntimeError];
    E --> H[BinjaBackend Initialization];
    F --> H;
    H --> I[SimpleMcpServer Initialization];
    I --> J[Server serves requests];
```
**Diagram 1: Fake Backend Loading Flow**

Sources:
* [binary_ninja_headless_mcp/cli.py:33-45]()
* [binary_ninja_headless_mcp/fake_binja.py:127-130]()

When the `--fake-backend` flag is passed to `binja_cli` or the `BINARY_NINJA_HEADLESS_MCP_FAKE_BACKEND` environment variable is set to "1", the `load_binja_module` function in `cli.py` calls `make_fake_module()` [binary_ninja_headless_mcp/cli.py:33-35](). This returns an instance of `FakeBinaryNinjaModule`, which is then passed to the `BinjaBackend` constructor [binary_ninja_headless_mcp/cli.py:53]().

The `BinjaBackend` then interacts with this fake module as if it were the real Binary Ninja API, allowing the MCP server to operate and respond to requests using the mock data and behavior defined in `fake_binja.py`. This enables testing of the MCP server's logic, tool routing, and data serialization without the overhead or licensing requirements of a full Binary Ninja installation.

Sources:
* [binary_ninja_headless_mcp/cli.py:27-29]()
* [binary_ninja_headless_mcp/cli.py:33-35]()
* [binary_ninja_headless_mcp/cli.py:53]()

```mermaid
classDiagram
    direction BT
    class FakeSymbol {
        +full_name: str
    }
    class FakeFunction {
        +start: int
        +name: str
        +llil: SimpleNamespace
        +symbol: FakeSymbol
    }
    class FakeStringRef {
        +start: int
        +length: int
        +value: str
        +type: str
    }
    class FakeFile {
        +filename: str
        +closed: bool
        +close(): None
    }
    class FakeBinaryView {
        +file: FakeFile
        +arch: Arch
        +view_type: str
        +start: int
        +end: int
        +entry_point: int
        +functions: list~FakeFunction~
        +strings: list~FakeStringRef~
        +analysis_state: str
        +analysis_is_aborted: bool
        +workflow: SimpleNamespace
        +_enable_analysis(): None
        +update_analysis_and_wait(): None
        +update_analysis(): None
        +abort_analysis(): None
        +search(pattern: str, raw: bool, limit: int): list~tuple~
        +create_database(path: str): bool
        +read(address: int, length: int): bytes
        +get_function_at(address: int): FakeFunction | None
        +get_functions_containing(address: int): list~FakeFunction~
        +save(dest: str): bool
    }
    class FakeBinaryNinjaModule {
        +__version__: str
        +core_version(): str
        +get_install_directory(): str
        +load(path: str, update_analysis: bool, options: dict): FakeBinaryView
    }
    FakeBinaryNinjaModule ..> FakeBinaryView : creates
    FakeBinaryView ..> FakeFile : contains
    FakeBinaryView ..> FakeFunction : contains
    FakeBinaryView ..> FakeStringRef : contains
    FakeFunction ..> FakeSymbol : has
```
**Diagram 2: `fake_binja.py` Class Diagram**

Sources:
* [binary_ninja_headless_mcp/fake_binja.py:11-124]()

---

# Page: Feature Fuzzer

# Feature Fuzzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/fuzzer.py](binary_ninja_headless_mcp/fuzzer.py)
- [tests/test_fuzzer.py](tests/test_fuzzer.py)

</details>



## Purpose and Scope

The feature fuzzer provides automated schema-driven testing of the Binary Ninja Headless MCP server. Implemented primarily in `binary_ninja_headless_mcp/fuzzer.py` [binary_ninja_headless_mcp/fuzzer.py:1-211](), it sweeps the complete tool catalog, exercises every available endpoint using randomized arguments derived from JSON schemas, tracks state across dependent calls using `FuzzState`, and evaluates success/failure thresholds to verify server robustness.

Sources: `binary_ninja_headless_mcp/fuzzer.py:1-211`

---

## Architecture and Components

The fuzzer architecture is composed of three primary components that bridge natural language testing intent to concrete code execution paths: `LocalMcpClient` for in-process JSON-RPC dispatch, `FuzzState` for maintaining valid session/binary identifiers, and `McpFeatureFuzzer` for orchestration.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & Test Intent"]
        A["Catalog Sweep"]
        B["Schema-Driven Fuzzing"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        C["McpFeatureFuzzer" / "binary_ninja_headless_mcp/fuzzer.py:190"] --> D["LocalMcpClient" / "binary_ninja_headless_mcp/fuzzer.py:117"]
        D --> E["SimpleMcpServer" / "binary_ninja_headless_mcp/server.py"]
        E --> F["BinjaBackend" / "binary_ninja_headless_mcp/backend.py"]
        C --> G["FuzzState" / "binary_ninja_headless_mcp/fuzzer.py:81"]
    end

    A --> C
    B --> C
    G -.->|Provides valid IDs/Addresses| C

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

### LocalMcpClient
`LocalMcpClient` provides an in-process JSON-RPC communication bridge directly to `SimpleMcpServer` without requiring network sockets or transport serialization overhead [binary_ninja_headless_mcp/fuzzer.py:117-188](). It tracks request IDs, dispatches method calls, handles JSON-RPC errors, and parses MCP tool responses including `structuredContent` and text payloads [binary_ninja_headless_mcp/fuzzer.py:120-188]().

### FuzzState
`FuzzState` acts as a dynamic state repository that accumulates valid identifiers, memory addresses, and entity names discovered during execution [binary_ninja_headless_mcp/fuzzer.py:81-115](). It stores session IDs, task IDs, project paths, database handles, type libraries, function start addresses, variable names, and register names [binary_ninja_headless_mcp/fuzzer.py:85-112](). These populated values are subsequently injected into schema parameters requiring matching types.

Sources: `binary_ninja_headless_mcp/fuzzer.py:81-188`, `tests/test_fuzzer.py:1-45`

---

## Tool Categories and Guardrails

To prevent disruptive side-effects or infinite loops during fuzzing, the fuzzer categorizes tools into specific execution tiers using constant sets defined in `binary_ninja_headless_mcp/fuzzer.py` [binary_ninja_headless_mcp/fuzzer.py:25-68]().

```mermaid
graph TD
    subgraph CodeEntitySpace ["Tool Categorization Guardrails"]
        TC["Tool Catalog Entry"] --> DEFERRED["DEFERRED_TOOLS" / "binary_ninja_headless_mcp/fuzzer.py:38"]
        TC --> HEAVY["HEAVY_RANDOM_TOOLS" / "binary_ninja_headless_mcp/fuzzer.py:44"]
        TC --> EXCLUDED["RANDOM_EXCLUDED_TOOLS" / "binary_ninja_headless_mcp/fuzzer.py:50"]
        TC --> EXTERNAL["EXTERNAL_ACTION_TOOLS" / "binary_ninja_headless_mcp/fuzzer.py:63"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

| Category Constant | Purpose & Behavior | Key Tools Included |
| :--- | :--- | :--- |
| `DEFERRED_TOOLS` | Postponed until late-stage fuzzing to preserve session/project integrity. | `loader.rebase`, `project.close`, `session.close` [binary_ninja_headless_mcp/fuzzer.py:38-42]() |
| `HEAVY_RANDOM_TOOLS` | Costly operations sampled sparingly or handled with specific update guards. | `analysis.update_and_wait`, `baseaddr.detect`, `task.analysis_update` [binary_ninja_headless_mcp/fuzzer.py:44-48]() |
| `RANDOM_EXCLUDED_TOOLS` | Omitted from random fuzzing sweeps to avoid state corruption or external prompts. | `session.open`, `database.create_bndb`, `type_archive.create` [binary_ninja_headless_mcp/fuzzer.py:50-61]() |
| `EXTERNAL_ACTION_TOOLS` | Actions interacting with external repositories or plugins. | `plugin.execute`, `plugin_repo.check_updates` [binary_ninja_headless_mcp/fuzzer.py:63-67]() |

Additionally, parameters matching address heuristics (`ADDRESS_KEYS`) are intelligently populated using discovered `address`, `start`, `end`, or `function_start` items from `FuzzState` [binary_ninja_headless_mcp/fuzzer.py:25-36]().

Sources: `binary_ninja_headless_mcp/fuzzer.py:25-68`

---

## Catalog Sweep and Randomized Schema-Driven Calls

The fuzzer begins its lifecycle by invoking `list_all_tools()` on `LocalMcpClient`, which automatically handles pagination via `tools/list` to retrieve every registered MCP tool definition regardless of catalog size [binary_ninja_headless_mcp/fuzzer.py:149-168](). 

For each discovered tool, `McpFeatureFuzzer` inspects the `inputSchema` property definitions. Depending on whether a field requires an integer, string, boolean, or address, it consults `FuzzState` to supply contextually valid values (e.g., pulling a real function start or register name rather than arbitrary strings) [binary_ninja_headless_mcp/fuzzer.py:72-115]().

Sources: `binary_ninja_headless_mcp/fuzzer.py:149-188`, `tests/test_fuzzer.py:71-100`

---

## Reports and Thresholds

Upon completing the configured fuzzing iterations, the fuzzer compiles comprehensive statistics per tool (`ToolStats`), tracking attempts, successes, errors, and last error messages [binary_ninja_headless_mcp/fuzzer.py:73-78](). 

It supports CLI reporting flags such as `--report-json` and `--min-success-tools` to assert that a minimum number of tools execute successfully during CI verification runs [tests/test_fuzzer.py:9-30](). Test suites leverage these thresholds to guarantee regression coverage across 150+ catalog endpoints [tests/test_fuzzer.py:34-45]().

Sources: `binary_ninja_headless_mcp/fuzzer.py:73-78`, `tests/test_fuzzer.py:9-45`

---

# Page: Lifecycle Fuzzer and Adversarial Tests

# Lifecycle Fuzzer and Adversarial Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/lifecycle_fuzzer.py](binary_ninja_headless_mcp/lifecycle_fuzzer.py)
- [tests/test_adversarial_lifecycle.py](tests/test_adversarial_lifecycle.py)
- [tests/test_analysis_lifecycle.py](tests/test_analysis_lifecycle.py)
- [tests/test_lifecycle_fuzzer.py](tests/test_lifecycle_fuzzer.py)

</details>



This page details the lifecycle fuzzer (`LifecycleFuzzer`), the line-delimited stdio wire client (`WireClient`), incremental trace recording (`trace.jsonl`), and race-condition/cancellation test suites (`tests/test_analysis_lifecycle.py` and `tests/test_adversarial_lifecycle.py`) backed by `ControlledModule` and `ControlledView`.

## Purpose and Scope

The lifecycle and adversarial testing subsystem bridges standard feature validation with deep concurrency checking. It verifies that session state machines, analysis runs, background tasks, thread locks, race conditions, cancellation requests, and clean/unclean process exits behave predictably under stress. 

Sources:
- `binary_ninja_headless_mcp/lifecycle_fuzzer.py` [binary_ninja_headless_mcp/lifecycle_fuzzer.py:1-7]()
- `tests/test_analysis_lifecycle.py` [tests/test_analysis_lifecycle.py:1-16]()
- `tests/test_adversarial_lifecycle.py` [tests/test_adversarial_lifecycle.py:1-15]()

---

## WireClient and Trace Recording

`WireClient` spawns `binary_ninja_headless_mcp` as a subprocess (with optional `--fake-backend` flags), manages communication via line-delimited JSON-RPC, features a watchdog for response timeouts, and writes incremental execution journals to `trace.jsonl` [binary_ninja_headless_mcp/lifecycle_fuzzer.py:30-91]().

```
+-------------------------------------------------------------+
| LifecycleFuzzer / Test Suite                                |
+-------------------------------------------------------------+
         |                                           |
         v calls tool() / call()                     v writes stdout
+-------------------------+                 +-----------------+
| WireClient              | ---> stdin ---> | Subprocess      |
| binary_ninja_headless_mcp                 | (MCP Server)    |
+-------------------------+                 +-----------------+
         |                                           |
         +---> records trace.jsonl                   v stderr.txt
```
*Figure 1: WireClient Subprocess Orchestration and Trace Generation*

Sources:
- `binary_ninja_headless_mcp/lifecycle_fuzzer.py` [binary_ninja_headless_mcp/lifecycle_fuzzer.py:30-116]()

---

## LifecycleFuzzer Architecture

`LifecycleFuzzer` runs randomized, stateful sequences over active sessions, analysis runs, and background tasks. It chooses among actions such as `async`, `sync`, `cancel`, `old_cancel`, `status`, `read`, `search`, `invalid`, `reopen`, `existing`, `close_active`, `overlap`, and `abort` [binary_ninja_headless_mcp/lifecycle_fuzzer.py:118-136]().

```
+---------------------------------------------------------------------------------+
| LifecycleFuzzer State Machine                                                   |
|                                                                                 |
|   +-----------+         open         +---------------+         analyze          |
|   | Initial   | -------------------> | SessionOpen   | ----------------------+  |
|   +-----------+                      +---------------+                       |  |
|         ^                                   |                                |  |
|         | close                             v                                v  |
|   +---------------+                 +---------------+               +-------------+ |
|   | Terminated    | <-------------- | TaskActive    | ------------> | Terminal    | |
|   +---------------+     drain       +---------------+   settle      | completed   | |
|                                                                     | failed/canc | |
|                                                                     +-------------+ |
+---------------------------------------------------------------------------------+
```
*Figure 2: LifecycleFuzzer State Transitions and Task Settlement*

Sources:
- `binary_ninja_headless_mcp/lifecycle_fuzzer.py` [binary_ninja_headless_mcp/lifecycle_fuzzer.py:118-187]()

---

## ControlledModule and ControlledView Harnesses

To test concurrency, ownership races, and cancellation protocols without depending on timing flakiness, the test suite implements mock wrappers `ControlledView` and `ControlledModule` inside `tests/test_analysis_lifecycle.py`. These control thread synchronization primitives (`threading.Event`), allow forcing analysis failures, and intercept analysis abortions [tests/test_analysis_lifecycle.py:18-84]().

| Component | Code Entity | Role in Concurrency Testing |
| :--- | :--- | :--- |
| **Module Mock** | `ControlledModule` [tests/test_analysis_lifecycle.py:65-84]() | Controls view loading flags, tracks loaded views, and injects failure or loading blocks. |
| **View Mock** | `ControlledView` [tests/test_analysis_lifecycle.py:18-64]() | Exposes `started`, `release`, `abort_started`, and `abort_release` events for precise thread synchronization. |
| **Analysis Runner** | `BinjaBackend` [binary_ninja_headless_mcp/backend.py]() | Coordinates backend thread pools, session storage, and task registries under test control. |

Sources:
- `tests/test_analysis_lifecycle.py` [tests/test_analysis_lifecycle.py:18-94]()

---

## Adversarial Regressions and Race Conditions

The adversarial test suite (`tests/test_adversarial_lifecycle.py`) reproduces complex edge cases discovered during independent lifecycle reviews:

- **Grandchild Upload Ownership**: Verifies that when a child view is opened from an existing parent session during active analysis, opening a grandchild session correctly retains the temporary backing file until all dependent sessions close [tests/test_adversarial_lifecycle.py:26-52]().
- **Shutdown Reopen Rejection**: Ensures that if session reopening fails or is rejected midway through server shutdown, parent backing files are preserved and resources do not leak [tests/test_adversarial_lifecycle.py:54-73]().
- **Cancel During Resume**: Tests that cancelling an analysis task during the workflow resume phase correctly registers subsequent abort obligations [tests/test_adversarial_lifecycle.py:75-100]().
- **Native Non-Completion Guarantees**: Confirms that native background executions ending in unexpected states (`HoldState`, aborted, or failed) cannot erroneously report success [tests/test_adversarial_lifecycle.py:116-137]().

Sources:
- `tests/test_adversarial_lifecycle.py` [tests/test_adversarial_lifecycle.py:1-175]()

---

## Summary of Test Invocations

The lifecycle fuzzer and adversarial tests are integrated into standard pytest runs and can be executed directly via script entrypoints:

```python
# Invoking the wire fuzzer programmatically or via CLI test
test_wire_fuzzer_checks_all_lifecycle_actions(tmp_path)
```

Sources:
- `tests/test_lifecycle_fuzzer.py` [tests/test_lifecycle_fuzzer.py:9-32]()
- `tests/test_adversarial_lifecycle.py` [tests/test_adversarial_lifecycle.py:1-24]()

---

# Page: Test Suite Organization and CI

# Test Suite Organization and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [binary_ninja_headless_mcp/fixtures/binja_cli_native.c](binary_ninja_headless_mcp/fixtures/binja_cli_native.c)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/binja_cli_native.c](tests/fixtures/binja_cli_native.c)
- [tests/fixtures/hello.c](tests/fixtures/hello.c)
- [tests/test_cli_backend_regressions.py](tests/test_cli_backend_regressions.py)
- [tests/test_cli_verifier_independent.py](tests/test_cli_verifier_independent.py)
- [tests/test_cli_verify_wire.py](tests/test_cli_verify_wire.py)
- [tests/test_cli_verify_worker.py](tests/test_cli_verify_worker.py)
- [tests/test_native_cli_coverage.py](tests/test_native_cli_coverage.py)
- [tests/test_native_cli_special.py](tests/test_native_cli_special.py)

</details>



## Purpose and Scope

This page documents the test suite organization, fixture architecture, regression tests, verification harnesses, and continuous integration workflow for `binary-ninja-headless-mcp`. The test suite validates protocol compliance, backend state handling, command-line interface (CLI) argument parsing, and full end-to-end native binary inspection under both mocked (fake) and licensed Binary Ninja environments.

Sources: `tests/conftest.py:1-12()`, `tests/test_native_cli_coverage.py:1-10()`

---

## Test Suite Layout and Conftest Fixtures

The test infrastructure resides under the `tests/` directory, structured around unit tests, backend regression tests, CLI verification modules, and shared test fixtures. Pytest manages test execution, configured via `tests/conftest.py` [tests/conftest.py:1-45()].

The shared fixtures provide pre-configured binaries and backend instances:
* `sample_binary_path()`: Dynamically compiles `tests/fixtures/hello.c` into a native executable (`hello`) using available host compilers (`cc`, `gcc`, or `clang`) with `-O0 -g -fno-inline` flags [tests/conftest.py:12-31()].
* `real_backend()`: Initializes a live `BinjaBackend` instance using the licensed `binaryninja` Python module (skipped if unavailable via `pytest.importorskip`), ensuring teardown via `backend.shutdown()` [tests/conftest.py:34-40()].
* `real_server()`: Wraps `real_backend` inside a `SimpleMcpServer` instance [tests/conftest.py:42-45()].

```mermaid
graph TD
    subgraph "Code Entity Space: Conftest & Fixtures"
    A["sample_binary_path()"] --> B["tests/fixtures/hello.c"]
    B --> C{"Compiler Available? cc/gcc/clang"}
    C -->|Yes| D["tests/fixtures/hello"]
    E["real_backend()"] --> F["BinjaBackend(binaryninja)"]
    F --> G["SimpleMcpServer(real_backend)"]
    end
```
*Sources: `tests/conftest.py:1-45()`, `tests/fixtures/hello.c:1-11()`*

---

## Native Fixtures and Binja CLI Coverage

To verify complex reverse engineering operations, the test suite utilizes specialized native C source files (`tests/fixtures/binja_cli_native.c`) containing globals, structs, volatile variables, and structured control flow [tests/fixtures/binja_cli_native.c:1-20()].

Regression suites such as `tests/test_cli_backend_regressions.py` exercise low-level Binary Ninja primitives against these native binaries, covering plugin command executions, type archives (`.bnta`), IL identity translations, and workflow cloning [tests/test_cli_backend_regressions.py:1-170()].

```mermaid
graph TD
    subgraph "Code Entity Space: Native CLI Coverage & Verification"
    H["tests/fixtures/binja_cli_native.c"] --> I["BinjaBackend.open_session()"]
    I --> J["tests/test_cli_backend_regressions.py"]
    J --> K["plugin_execute()"]
    J --> L["type_archive_create()"]
    J --> M["il_translate_identity()"]
    J --> N["workflow_clone()"]
    end
```
*Sources: `tests/fixtures/binja_cli_native.c:1-20()`, `tests/test_cli_backend_regressions.py:1-170()`*

---

## Verification Harnesses and Wire/Worker Testing

The test suite includes dedicated modules for validating CLI behavior, worker isolation, and JSON-RPC wire communication:
* `tests/test_cli_verifier_independent.py`: Performs offline validation of native verification accounting, ledger invariant rules, and timeout handlers [tests/test_cli_verifier_independent.py:1-196()].
* `tests/test_cli_verify_wire.py`: Tests the TCP proxy record-replay engine (`record_proxy`) using an echo server fixture to ensure byte-level preservation of JSON-RPC requests and notifications [tests/test_cli_verify_wire.py:1-111()].
* `tests/test_cli_verify_worker.py`: Exercises `CliWorker` child process lifecycle management, argument capture, signal handling, and error isolation [tests/test_cli_verify_worker.py:1-79()].
* `tests/test_native_cli_coverage.py`: Implements fail-closed ledger checks and opt-in full native verification matrices (`BINJA_CLI_RUN_NATIVE=1`) [tests/test_native_cli_coverage.py:1-126()].
* `tests/test_native_cli_special.py`: Executes opt-in licensed native tests (`BN_CLI_NATIVE_TESTS=1`) for DWARF parsing, separate debug files, and plugin actions [tests/test_native_cli_special.py:1-97()].

Sources: `tests/test_cli_verifier_independent.py:1-196()`, `tests/test_cli_verify_wire.py:1-111()`, `tests/test_cli_verify_worker.py:1-79()`, `tests/test_native_cli_coverage.py:1-126()`, `tests/test_native_cli_special.py:1-97()`

---

## CI Workflow and Automation

Continuous integration runs via GitHub Actions defined in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-33()]. The workflow executes on push and pull requests for the `quality` job on `ubuntu-latest` [.github/workflows/ci.yml:1-10()].

Steps executed in CI:
1. **Checkout**: Uses `actions/checkout@v4` [.github/workflows/ci.yml:13-14()].
2. **Python Setup**: Configures Python 3.11 using `actions/setup-python@v5` [.github/workflows/ci.yml:16-20()].
3. **Tooling Installation**: Upgrades pip and installs `pytest` and `ruff` [.github/workflows/ci.yml:21-25()].
4. **Formatting Check**: Runs `ruff format --check .` [.github/workflows/ci.yml:26-28()].
5. **Linting**: Runs `ruff check .` [.github/workflows/ci.yml:29-31()].
6. **Test Execution**: Runs `pytest` with `BINARY_NINJA_HEADLESS_MCP_FAKE_BACKEND: "1"` set in the environment to execute tests without requiring a Binary Ninja license [.github/workflows/ci.yml:10-12(), 32-33()].

Sources: `.github/workflows/ci.yml:1-33()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binary_ninja_headless_mcp/backend.py](binary_ninja_headless_mcp/backend.py)
- [binary_ninja_headless_mcp/binja_cli.py](binary_ninja_headless_mcp/binja_cli.py)
- [binary_ninja_headless_mcp/lifecycle.py](binary_ninja_headless_mcp/lifecycle.py)
- [binary_ninja_headless_mcp/server.py](binary_ninja_headless_mcp/server.py)

</details>



## Purpose and Scope

This page defines codebase-specific terms, architectural abstractions, data structures, and protocol concepts used across `binary-ninja-headless-mcp`. Each entry specifies its exact role, behavior, and the corresponding code entities and file pointers within the repository.

---

## Architectural & Protocol Terms

### MCP (Model Context Protocol)
The standard JSON-RPC based protocol defined by Anthropic enabling AI agents to interact with external tool servers. In this codebase, it is implemented directly over `stdio` and `tcp` transports without external heavyweight SDK frameworks.
* **Sources:** `README.md:1-3`, `binary_ninja_headless_mcp/server.py:32-35`

### structuredContent
The canonical, full JSON payload returned by tool handlers. It separates rich machine-readable data from the compact summary text (`content[0].text`), preventing context window bloat while preserving full programmatic access for agents.
* **Sources:** `README.md:163-168`, `binary_ninja_headless_mcp/server.py:1-133`

### Transport
The communication channel connecting MCP clients (such as AI agents or `binja_cli`) to the server. The server supports `stdio` (default line-delimited JSON-RPC over standard input/output) and `tcp` (threaded TCP server via `_ThreadingTcpServer`).
* **Sources:** `README.md:20-20`, `binary_ninja_headless_mcp/server.py:25-30`

### Determinism Keys
Environment variables (`BN_DISABLE_USER_SETTINGS`, `BN_DISABLE_USER_PLUGINS`, `BN_DISABLE_REPOSITORY_PLUGINS`) applied when `deterministic=True` is set on a session to prevent local user configurations or third-party plugins from altering analysis outcomes.
* **Sources:** `binary_ninja_headless_mcp/backend.py:24-28`, `binary_ninja_headless_mcp/backend.py:80-82`

### Fake Backend
A mock testing module (`fake_binja.py`) providing simulated `BinaryView`, functions, symbols, and analysis runs. It enables running the entire test suite and CLI verification harness without requiring a licensed Binary Ninja installation.
* **Sources:** `README.md:24-24`, `binary_ninja_headless_mcp/server.py:1-133`

### CliUsageError / RpcError / JsonRpcError
* `CliUsageError`: Raised by `binja_cli` when local command-line argument parsing, flag coercion, or option validation fails.
* `RpcError`: Represents a JSON-RPC error response received from a remote server by the CLI client.
* `JsonRpcError`: Raised internally within the MCP server when handling invalid requests, unknown tools, or server faults.
* **Sources:** `binary_ninja_headless_mcp/server.py:16-23`, `binary_ninja_headless_mcp/binja_cli.py:62-74`

---

## Session & Lifecycle Terms

### Session
A stateful analysis context encapsulating an active Binary Ninja view (`BinaryView`), configuration flags (`read_only`, `deterministic`), temporary file paths, and coordination primitives. Represented by the `SessionRecord` data class.
* **Sources:** `binary_ninja_headless_mcp/backend.py:33-93`, `binary_ninja_headless_mcp/lifecycle.py:43-69`

### Task
An asynchronous background unit of work managed by a `ThreadPoolExecutor` and tracked via a `TaskRecord`. Tasks wrap long-running binary operations and support status queries, result retrieval, and cancellation hooks.
* **Sources:** `binary_ninja_headless_mcp/lifecycle.py:71-82`, `binary_ninja_headless_mcp/lifecycle.py:95-98`

### AnalysisRun
A tracking structure recording the lifecycle state of a background Binary Ninja analysis pass, including whether analysis has started, whether native execution finished, control generation counters, and abort flags.
* **Sources:** `binary_ninja_headless_mcp/lifecycle.py:31-41`, `binary_ninja_headless_mcp/lifecycle.py:54-61`

### Control Generation
An integer generation counter stored on sessions and analysis runs (`control_generation`) used to invalidate stale asynchronous requests or detect concurrent modification races during active analysis or rebase operations.
* **Sources:** `binary_ninja_headless_mcp/lifecycle.py:39-39`, `binary_ninja_headless_mcp/lifecycle.py:55-56`

### Initial Discovery
An initial setup and discovery phase performed when loading a binary view where automatic background analysis or symbol population runs before user-driven inspection tools execute.
* **Sources:** `binary_ninja_headless_mcp/lifecycle.py:40-40`, `binary_ninja_headless_mcp/lifecycle.py:64-64`

### Hold State
A paused analysis state where background analysis tasks are temporarily suspended or throttled via `analysis.set_hold`, preventing background worker threads from consuming resources while an agent performs targeted manual edits or inspections.
* **Sources:** `binary_ninja_headless_mcp/server.py:55-55`, `binary_ninja_headless_mcp/lifecycle.py:84-186`

### Rebase / Exclusive Replacement
The process of safely replacing or reloading a session's underlying `BinaryView` while preventing concurrent tool access. Managed by the `_exclusive_session` context manager, which ensures active operations drain before replacement.
* **Sources:** `binary_ninja_headless_mcp/backend.py:143-169`, `binary_ninja_headless_mcp/lifecycle.py:127-158`

### Auto-Session
The CLI mechanism that automatically initializes and reuses a managed background session across successive `binja_cli` invocations without requiring manual session ID passing.
* **Sources:** `README.md:66-66`, `binary_ninja_headless_mcp/binja_cli.py:1-18`

### Drain Timeout (`CLOSE_DRAIN_TIMEOUT_S`)
The maximum time (defined as `CLOSE_DRAIN_TIMEOUT_S = 30.0` seconds) that session closure waits for active native operations and reader threads to finish before forcefully tearing down the underlying view.
* **Sources:** `binary_ninja_headless_mcp/backend.py:203-205`, `binary_ninja_headless_mcp/lifecycle.py:15-15`

---

## Binary Ninja Domain Terms

### BinaryView / bv
The core Binary Ninja abstraction representing a binary file or memory image (`BinaryView`). It exposes APIs for reading/writing memory, querying sections, segments, symbols, and initiating analysis.
* **Sources:** `binary_ninja_headless_mcp/backend.py:33-205`, `binary_ninja_headless_mcp/lifecycle.py:46-46`

### bn
The imported python `binaryninja` core module reference bound inside `BinjaBackend`, providing direct access to the underlying engine's classes, functions, and enumerations.
* **Sources:** `binary_ninja_headless_mcp/backend.py:36-37`

### IL / LLIL / MLIL / HLIL / SSA
Binary Ninja's Intermediate Language hierarchy used for lifting machine code:
* **LLIL**: Low-Level Intermediate Language (architecture-independent register/stack operations).
* **MLIL**: Medium-Level Intermediate Language (structured control flow and variables).
* **HLIL**: High-Level Intermediate Language (C-like decompilation output).
* **SSA**: Static Single Assignment form applied to IL variants to track variable definitions and use chains.
* **Sources:** `README.md:3-3`, `binary_ninja_headless_mcp/server.py:67-67`

### UIDF
User Interface Database Format / project database concepts related to how Binary Ninja persists analysis states, metadata, and user annotations.
* **Sources:** `binary_ninja_headless_mcp/server.py:1-133`

### BNDB / BNTL / BNTA
File extensions and formats associated with Binary Ninja storage:
* **BNDB**: Binary Ninja Database (saved analysis state).
* **BNTL**: Binary Ninja Type Library.
* **BNTA**: Binary Ninja Type Archive.
* **Sources:** `binary_ninja_headless_mcp/backend.py:40-42`

### Workflow Machine
Binary Ninja's extensible analysis workflow engine allowing customized analysis pipelines, stage manipulation, and activity scheduling via backend wrappers.
* **Sources:** `binary_ninja_headless_mcp/backend.py:44-44`

---

## Diagram: Natural Language Space to Code Entity Space (Lifecycle & Session Concepts)

```mermaid
graph TD
    SessionConcept[""Session (Natural Language)""] --> SessionRecordClass[""SessionRecord (binary_ninja_headless_mcp/lifecycle.py)""]
    TaskConcept[""Task (Natural Language)""] --> TaskRecordClass[""TaskRecord (binary_ninja_headless_mcp/lifecycle.py)""]
    AnalysisRunConcept[""Analysis Run (Natural Language)""] --> AnalysisRunClass[""AnalysisRun (binary_ninja_headless_mcp/lifecycle.py)""]
    RebaseConcept[""Rebase (Natural Language)""] --> ExclusiveSessionFn[""LifecycleMixin._exclusive_session (binary_ninja_headless_mcp/lifecycle.py)""]
    BackendConcept[""Backend Bridge (Natural Language)""] --> BinjaBackendClass[""BinjaBackend (binary_ninja_headless_mcp/backend.py)""]

    SessionRecordClass --> BinjaBackendClass
    AnalysisRunClass --> SessionRecordClass
    TaskRecordClass --> BinjaBackendClass
```
Sources: `binary_ninja_headless_mcp/backend.py:33-46`, `binary_ninja_headless_mcp/lifecycle.py:31-82`, `binary_ninja_headless_mcp/lifecycle.py:127-158`

---

## Diagram: Natural Language Space to Code Entity Space (Error & Protocol Concepts)

```mermaid
graph TD
    ProtocolError[""JSON-RPC Error (Natural Language)""] --> JsonRpcErrorClass[""JsonRpcError (binary_ninja_headless_mcp/server.py)""]
    CliError[""CLI Usage Error (Natural Language)""] --> CliUsageErrorClass[""CliUsageError (binary_ninja_headless_mcp/binja_cli.py)""]
    RemoteRpcError[""Remote Client Rpc Error (Natural Language)""] --> RpcErrorClass[""RpcError (binary_ninja_headless_mcp/binja_cli.py)""]
    ServerDispatch[""Server Dispatch (Natural Language)""] --> SimpleMcpServerClass[""SimpleMcpServer (binary_ninja_headless_mcp/server.py)""]
    CliDispatch[""CLI Dispatch (Natural Language)""] --> BinjaCliModule[""binja_cli.py (binary_ninja_headless_mcp/binja_cli.py)""]

    JsonRpcErrorClass --> SimpleMcpServerClass
    CliUsageErrorClass --> BinjaCliModule
    RpcErrorClass --> BinjaCliModule
```
Sources: `binary_ninja_headless_mcp/server.py:16-23`, `binary_ninja_headless_mcp/server.py:32-35`, `binary_ninja_headless_mcp/binja_cli.py:62-74`