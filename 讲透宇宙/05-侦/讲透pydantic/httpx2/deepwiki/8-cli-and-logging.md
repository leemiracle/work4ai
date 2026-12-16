<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/httpx2 · page 8 CLI and Logging · fetched 2026-11-25 -->

# CLI and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [docs/advanced/extensions.md](docs/advanced/extensions.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/logging.md](docs/logging.md)
- [src/httpcore2/httpcore2/_models.py](src/httpcore2/httpcore2/_models.py)
- [src/httpx2/httpx2/_main.py](src/httpx2/httpx2/_main.py)
- [tests/httpx2/models/test_headers.py](tests/httpx2/models/test_headers.py)

</details>



The `httpx2` project provides a comprehensive suite for both interacting with web services via a terminal and observing the internal mechanics of the networking stack. This functionality is split between a high-level Command-Line Interface (CLI) and a granular tracing/logging subsystem that spans both `httpx2` and `httpcore2`.

### Command-Line Interface

The `httpx2` CLI is a "next generation" HTTP client tool that allows users to perform requests directly from the terminal [src/httpx2/httpx2/_main.py:29-33](). It is built using `click` and utilizes `rich` and `pygments` to provide syntax-highlighted output for headers and response bodies [src/httpx2/httpx2/_main.py:8-15]().

The CLI supports a wide array of HTTP features, including:
*   **Request Configuration**: Custom methods, query parameters, headers, and cookies [src/httpx2/httpx2/_main.py:39-60]().
*   **Body Content**: Support for raw content, form data, multipart files, and JSON [src/httpx2/httpx2/_main.py:48-54]().
*   **Security and Networking**: SSL verification toggles, HTTP/2 support, and proxy configuration [src/httpx2/httpx2/_main.py:69-82]().
*   **Output Management**: Verbose mode for inspecting the request/response lifecycle and a download flag for saving binary data to files [src/httpx2/httpx2/_main.py:84-88]().

For details, see [Command-Line Interface](#8.1).

### Logging and Tracing

`httpx2` leverages Python's standard `logging` module to provide visibility into its operations. Logging is tiered between the high-level `httpx2` logger, which tracks request/response summaries, and the low-level `httpcore2` logger, which tracks connection-level events [docs/logging.md:33-42]().

The `httpcore2` layer implements a specialized tracing hook system via the `"trace"` extension. This allows the library to emit detailed events such as `connection.connect_tcp.started`, `http11.send_request_headers.started`, and `start_tls.complete` [docs/logging.md:23-39](), [docs/advanced/extensions.md:48-63](). These events can be captured by the CLI's `trace` callback to provide real-time feedback on connection establishment and protocol handshakes [src/httpx2/httpx2/_main.py:193-195]().

For details, see [Logging and Tracing](#8.2).

### System Overview: CLI to Trace Lifecycle

The following diagram illustrates how a CLI command triggers internal tracing events that are then formatted back to the user.

**CLI Trace Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Command"["'httpx2 --verbose'"]
    end

    subgraph "Code Entity Space"
        CLI_Main["httpx2._main:main"]
        Trace_Func["httpx2._main:trace"]
        HTTPX_Client["httpx2._client:Client"]
        Core_Extensions["httpcore2._models:Extensions"]
        
        CLI_Main -->|"instantiates"| HTTPX_Client
        CLI_Main -->|"registers"| Trace_Func
        HTTPX_Client -->|"passes extensions['trace']"| Core_Extensions
        Core_Extensions -->|"calls back"| Trace_Func
        Trace_Func -->|"renders via"| Rich["rich.console:Console"]
    end

    "User Command" -.-> CLI_Main
```
Sources: [src/httpx2/httpx2/_main.py:193-200](), [docs/logging.md:23-39](), [docs/advanced/extensions.md:35-48](), [src/httpcore2/httpcore2/_models.py:19]()

### Component Relationships

The CLI and Logging systems bridge the gap between user interaction and low-level protocol events.

| Component | Responsibility | Primary Entity |
| :--- | :--- | :--- |
| **CLI Entrypoint** | Argument parsing and execution flow. | `httpx2._main:main` [src/httpx2/httpx2/_main.py:8-21]() |
| **Response Rendering** | Syntax highlighting and JSON formatting. | `httpx2._main:print_response` [src/httpx2/httpx2/_main.py:152-169]() |
| **High-level Logging** | INFO/DEBUG logs for HTTP transactions. | `httpx2` logger [docs/logging.md:33-33]() |
| **Network Tracing** | Granular events for TCP/TLS/HTTP states. | `httpcore2` logger / `trace` hooks [docs/logging.md:23-39](), [docs/advanced/extensions.md:35-98]() |

**CLI Component Interaction**
```mermaid
sequenceDiagram
    participant User
    participant CLI as "httpx2._main:main"
    participant Client as "httpx2._client:Client"
    participant Trace as "httpcore2:Tracing"

    User->>CLI: httpx2 https://example.com --verbose
    CLI->>Client: .get(url, extensions={'trace': trace})
    Client->>Trace: Execute Network Operation
    Trace-->>CLI: callback: connection.connect_tcp.started
    CLI->>User: Display "[trace] connection.connect_tcp.started"
    Trace-->>Client: Connection established
    Client-->>CLI: Response object
    CLI->>User: Print Highlighted Response
```
Sources: [src/httpx2/httpx2/_main.py:193-210](), [docs/logging.md:1-42](), [docs/advanced/extensions.md:35-48]()

---
- [Command-Line Interface](#8.1) — Documents the httpx2 CLI (httpx2._main:main): all flags (--method, --json, --content, --verbose, --follow-redirects, --auth, --download), the trace callback for verbose connection output, and syntax-highlighted response rendering via rich/pygments.
- [Logging and Tracing](#8.2) — Covers the httpcore2 _trace.py extension hook, the trace event names (connection.connect_tcp.started, http11.send_request_headers, etc.), how to configure Python logging for httpx2 and httpcore2, and Logfire/OpenTelemetry observability.

---

