<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/ida-mcp · page 6 Glossary · fetched 2026-11-16 -->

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