<!-- source: DeepWiki mcp.deepwiki.com · repo spectral-mcp/spectral · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [cli/commands/auth/analyze.py](cli/commands/auth/analyze.py)
- [cli/commands/auth/login.py](cli/commands/auth/login.py)
- [cli/commands/capture/_mitmproxy.py](cli/commands/capture/_mitmproxy.py)
- [cli/commands/capture/_wireguard.py](cli/commands/capture/_wireguard.py)
- [cli/commands/capture/discover.py](cli/commands/capture/discover.py)
- [cli/commands/capture/proxy.py](cli/commands/capture/proxy.py)
- [cli/commands/mcp/request.py](cli/commands/mcp/request.py)
- [cli/commands/mcp/server.py](cli/commands/mcp/server.py)
- [cli/formats/capture_bundle.py](cli/formats/capture_bundle.py)
- [cli/formats/mcp_tool.py](cli/formats/mcp_tool.py)
- [extension/background/network.js](extension/background/network.js)
- [pyproject.toml](pyproject.toml)
- [tests/capture/test_proxy.py](tests/capture/test_proxy.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/formats/test_mcp_tool.py](tests/formats/test_mcp_tool.py)
- [tests/helpers/test_llm.py](tests/helpers/test_llm.py)
- [tests/helpers/test_prompt.py](tests/helpers/test_prompt.py)
- [tests/helpers/test_schemas.py](tests/helpers/test_schemas.py)
- [tests/mcp/test_request.py](tests/mcp/test_request.py)
- [tests/mcp/test_server.py](tests/mcp/test_server.py)
- [uv.lock](uv.lock)

</details>



This glossary defines the technical terms, abbreviations, and domain concepts specific to the Spectral codebase. It provides pointers to the primary implementation files and data models for each concept.

## Core Concepts

### Capture Bundle
The primary data container for all traffic and metadata recorded during a session. It is stored as a managed directory containing a `manifest.json` and associated binary trace files.
*   **Implementation**: `CaptureBundle` class [cli/commands/capture/types.py:19-19]()
*   **Model**: `CaptureManifest` [cli/formats/capture_bundle.py:22-22]()
*   **Storage**: Handled via `write_bundle_bytes` and `load_bundle_bytes` [cli/commands/capture/loader.py:23-23]()

### Trace
A single HTTP request/response pair captured by the system. Traces include metadata (timestamps, status codes) and raw body content.
*   **Model**: `TraceMeta` [cli/formats/capture_bundle.py:72-72]() and `Trace` [cli/commands/capture/types.py:19-19]()
*   **Conversion**: `flow_to_trace` converts mitmproxy flows to Spectral traces [cli/commands/capture/_mitmproxy.py:18-18]()

### App Name / App Package
Spectral distinguishes between the technical identifier (e.g., Android package name `com.example.app`) and the storage-safe app name used in the CLI (e.g., `com-example-app`).
*   **Normalization**: `_package_to_app_name` [cli/commands/capture/proxy.py:81-87]()
*   **Validation**: `APP_NAME_RE` pattern `[a-z0-9]+(-[a-z0-9]+)*` [cli/commands/capture/proxy.py:85-85]()

### Managed Storage
The centralized directory structure where Spectral stores all app data, typically located at `~/.local/share/spectral/`.
*   **Base Path**: `SPECTRAL_HOME` [CLAUDE.md:16-16]()
*   **Helpers**: `ensure_app`, `write_tools`, `list_apps` [cli/helpers/storage.py:1-1]()

---

## Authentication Framework

### Auth Script
A generated Python script (`auth_acquire.py`) containing `acquire_token()` and optionally `refresh_token()` functions. It is produced by the LLM to automate the retrieval of credentials.
*   **Generation**: `analyze` command in `cli/commands/auth/analyze.py` [cli/commands/auth/analyze.py:37-42]()
*   **Execution**: `call_auth_module_source` [cli/commands/auth/analyze.py:167-169]()

### Token State
The persisted JSON representation of an active session, including headers, cookies, and body parameters required for authorized requests.
*   **Model**: `TokenState` [cli/formats/mcp_tool.py:78-86]()
*   **Storage**: `token.json` [cli/helpers/storage.py:1-1]()

### Auth Cascade
The runtime logic in the MCP server that checks if a tool requires authentication and automatically injects the stored `TokenState` into the HTTP request.
*   **Logic**: `_handle_call` in `cli/commands/mcp/server.py` [cli/commands/mcp/server.py:41-65]()

---

## Analysis & MCP

### Tool Definition
A Pydantic model representing a business capability discovered during analysis. It maps LLM-provided parameters to a specific HTTP request template.
*   **Model**: `ToolDefinition` [cli/formats/mcp_tool.py:22-31]()
*   **Validation**: `validate_param_refs` ensures all template markers like `{param}` or `$param` exist in the parameter schema [cli/formats/mcp_tool.py:33-59]()

### Tool Request Template
A DSL (Domain Specific Language) used within `ToolDefinition` to describe how to construct an HTTP call using `$param` markers for JSON body/query values and `{param}` for URL path segments.
*   **Model**: `ToolRequest` [cli/formats/mcp_tool.py:11-20]()
*   **Resolution**: `build_request` [cli/commands/mcp/request.py:10-10]()

### MCP Registry
An in-memory mapping within the MCP server that associates namespaced tool names (e.g., `app_tool`) with their definitions.
*   **Implementation**: `_registry` [cli/commands/mcp/server.py:16-16]()
*   **Builder**: `_build_registry` [cli/commands/mcp/server.py:19-28]()

---

## Technical Infrastructure

### LLM Conversation
A stateful wrapper around `pydantic-ai` that manages message history, system prompts, and tool calls for the LLM.
*   **Class**: `Conversation` [cli/helpers/llm/conversation.py:1-1]()
*   **Methods**: `ask_text` [cli/helpers/llm/conversation.py:57-61](), `ask_json` [cli/helpers/llm/conversation.py:93-97]()

### MITM Addon
A `mitmproxy` plugin that intercepts live traffic to convert it into Spectral traces.
*   **Implementation**: `CaptureAddon` [cli/commands/capture/proxy.py:94-101]()
*   **GQL Injection**: `inject_typename_into_flow` [cli/commands/capture/proxy.py:110-110]()

---

## System Architecture Diagrams

### From Natural Language to Code: The Capture Pipeline
This diagram maps the conceptual capture process to the specific classes and functions responsible for the data flow.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User uses App/Browser"]
        Traffic["HTTPS Traffic"]
    end

    subgraph "Code Entity Space (Capture)"
        Proxy["mitmproxy.run_mitmproxy"]
        Addon["CaptureAddon"]
        FPoller["ForegroundAppPoller"]
        FtoT["flow_to_trace"]
        CBundle["CaptureBundle"]
        Storage["cli/helpers/storage.py"]
    end

    UserAction --> Traffic
    Traffic --> Proxy
    Proxy -- "Events" --> Addon
    FPoller -- "Package Name" --> Addon
    Addon -- "Flow Object" --> FtoT
    FtoT -- "Trace Object" --> Addon
    Addon -- "Group by App" --> CBundle
    CBundle -- "Save to disk" --> Storage
```
Sources: [cli/commands/capture/proxy.py:94-131](), [cli/commands/capture/_mitmproxy.py:18-18](), [cli/commands/capture/proxy.py:50-57]()

### From Discovery to Execution: The MCP Tool Lifecycle
This diagram bridges the gap between the LLM-generated analysis and the runtime execution of tools by an AI agent.

```mermaid
graph LR
    subgraph "Analysis Phase"
        Analyze["spectral mcp analyze"]
        Conv["llm.Conversation"]
        TDef["ToolDefinition"]
    end

    subgraph "Runtime Phase (MCP Server)"
        MCPServer["cli/commands/mcp/server.py"]
        Registry["_registry"]
        BReq["build_request"]
        Reqs["python-requests"]
    end

    Analyze --> Conv
    Conv -- "JSON Schema" --> TDef
    TDef -- "write_tools()" --> Registry
    Registry -- "handle_call_tool" --> BReq
    BReq -- "Method/URL/Body" --> Reqs
```
Sources: [cli/commands/mcp/server.py:19-28](), [cli/commands/mcp/server.py:41-86](), [cli/formats/mcp_tool.py:22-59]()

---

## Key Terms Table

| Term | Code Reference | Description |
| :--- | :--- | :--- |
| **AppProvider** | `AppProvider` [cli/commands/capture/proxy.py:78-78]() | Strategy for determining which app is currently generating traffic (Fixed or ADB polling). |
| **Timeline** | `Timeline` [cli/formats/capture_bundle.py:24-24]() | An ordered sequence of `TimelineEvent` objects (traces, UI clicks, etc.). |
| **WireGuard Mode** | `run_mitmproxy(mode="wireguard")` [cli/commands/capture/proxy.py:202-209]() | A capture mode that sets up a local VPN to intercept traffic from non-proxy-aware apps. |
| **Debug Session** | `init_debug` [cli/helpers/llm/_debug.py:1-1]() | A system that logs every LLM prompt and response to a timestamped directory for inspection. |
| **Auth Fix Loop** | `_validate_function` [cli/commands/auth/analyze.py:118-125]() | A retry mechanism that feeds auth script errors back to the LLM for self-correction. |

Sources: [cli/commands/capture/proxy.py:1-210](), [cli/commands/mcp/server.py:1-188](), [cli/formats/mcp_tool.py:1-86](), [cli/commands/auth/analyze.py:1-193]()