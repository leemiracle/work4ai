<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/ida-pro-mcp · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/ida_pro_mcp/ida_mcp/utils.py](src/ida_pro_mcp/ida_mcp/utils.py)
- [src/ida_pro_mcp/idalib_supervisor.py](src/ida_pro_mcp/idalib_supervisor.py)
- [tests/test_idalib_supervisor.py](tests/test_idalib_supervisor.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the `ida-pro-mcp` project. It serves as a technical reference for onboarding engineers to understand the mapping between high-level reverse engineering concepts and their specific implementations in the code.

## Core Concepts & Architecture

### MCP (Model Context Protocol)
A standard protocol that allows AI models (LLMs) to interact with external tools and data sources. In this project, `ida-pro-mcp` acts as an MCP server, exposing IDA Pro's analysis capabilities to clients like Claude, Cursor, or VS Code.
- **Implementation**: Handled via the `zeromcp` library [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:1-25]().
- **Transport**: Supports `stdio` (standard input/output), `HTTP`, and `SSE` (Server-Sent Events) [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:42-71]().

### IDA Pro
A proprietary binary analysis and reverse engineering platform. The codebase interfaces with IDA Pro either via its UI plugin (`ida_mcp.py`) or headlessly via `idalib` [README.md:18-44]().

### idalib
The headless library version of IDA Pro (available in IDA 9.0+). It allows running IDA analysis without a GUI.
- **Implementation**: `idalib_server.py` initializes a session and starts an MCP server [src/ida_pro_mcp/idalib_server.py:171-205]().
- **Session Management**: Managed via `IDASessionManager` which handles multiple binary states for the headless worker [src/ida_pro_mcp/idalib_session_manager.py:46-58]().

### zeromcp
A custom, lightweight implementation of the MCP protocol used within the project to avoid heavy dependencies inside the IDA Python environment.
- **Location**: `src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py` [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:1-20]().

### Supervisor & Worker
In the headless supervisor/worker topology (`idalib-mcp`), the supervisor (`idalib_supervisor.py`) acts as the primary MCP server communicating with clients, while workers (`idalib_server.py`) run as isolated subprocesses handling individual database sessions [src/ida_pro_mcp/idalib_supervisor.py:1-6]().

### Adoption
The mechanism by which the supervisor discovers and incorporates existing GUI or headless IDA Pro instances rather than spawning a new process [src/ida_pro_mcp/idalib_supervisor.py:128-135]().

### Idle TTL
A time-to-live threshold that determines when an idle worker session should be automatically reaped and cleaned up to free system resources [src/ida_pro_mcp/idalib_supervisor.py:80-86]().

### Dual-Process Model & dispatch_proxy
The architecture consists of two primary processes to circumvent IDA Pro's single-threaded nature and Python environment constraints:
1. **Proxy Server**: A standalone process (`server.py`) that communicates with the MCP client and forwards requests to IDA.
2. **IDA Plugin**: A process running inside IDA Pro (`ida_mcp.py`) that executes the actual analysis via IDAPython.
- **dispatch_proxy**: A mechanism in the proxy server that routes incoming MCP tool calls to the appropriate backend (either a running IDA instance or a headless `idalib` session).

### vibe reversing
A colloquial term for LLM-assisted reverse engineering where the researcher uses natural language to guide the tool, focusing on high-level semantics ("vibes") rather than manual instruction-by-instruction analysis [README.md:3-5]().

**Tool Request Data Flow**
```mermaid
graph TD
    Client["MCPClient"] -- "JSON-RPC" --> Proxy["ServerProxy"]
    Proxy -- "HTTP POST" --> IDAPlugin["IdaPlugin"]
    IDAPlugin --> Registry["McpRpcRegistry"]
    Registry --> Sync["idasync"]
    Sync --> IDASDK["IDASDK"]
```
Sources: [src/ida_pro_mcp/ida_mcp/sync.py:162-171](), [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:32-40](), [src/ida_pro_mcp/idalib_server.py:95-109]()

---

## Threading, Synchronization & Execution

### @idasync
A critical decorator used to ensure that IDAPython functions are executed on IDA's main thread. IDA's SDK is generally not thread-safe for write operations.
- **Function**: `idasync` is a wrapper around `sync_wrapper` [src/ida_pro_mcp/ida_mcp/sync.py:162-171]().
- **Mechanism**: Uses `idaapi.execute_sync` with `MFF_WRITE` [src/ida_pro_mcp/ida_mcp/sync.py:146]().

### Main-Thread Pump
The execution queue and pumping mechanism inside IDA that dispatches deferred tasks onto the single-threaded GUI or headless main thread [src/ida_pro_mcp/idalib_server.py:171-205]().

### BSS-safe reads
Memory read operations designed to query uninitialized data sections (.bss) safely without triggering faults or invalid memory exceptions in the IDA database [src/ida_pro_mcp/ida_mcp/utils.py:50-80]().

### Tool Timeout / Profiler-based Timeout
A mechanism used to specify a maximum execution time for a tool. It uses a Python profiler to interrupt long-running IDA operations by raising an exception if the deadline is exceeded.
- **Implementation**: Managed within `sync_wrapper` [src/ida_pro_mcp/ida_mcp/sync.py:162-182]().
- **Mechanism**: Monitors `time.monotonic()` against a deadline. It also triggers `ida_kernwin.set_cancelled()` to interrupt native IDA SDK calls like `find_bytes` [src/ida_pro_mcp/ida_mcp/sync.py:193-200]().

Sources: [src/ida_pro_mcp/ida_mcp/sync.py:146-200](), [src/ida_pro_mcp/idalib_server.py:171-205]()

---

## IDA Pro Domain & Analysis Terms

### EA (Effective Address)
A standard IDA term for a memory address. In the codebase, these are often passed as strings (hex or decimal) and parsed using utility functions [src/ida_pro_mcp/ida_mcp/utils.py:50-70]().

### IDB (IDA Database)
The database file where IDA stores all analysis information, names, comments, and types.
- **Persistence**: Settings like enabled tools are stored in the IDB via netnodes [src/ida_pro_mcp/ida_mcp/http.py:27-49]().

### TIL (Type Information Library)
A binary file containing type definitions (structs, enums, function prototypes).

### UDT (User Defined Type)
Refers to structures or unions defined by the user in the IDB.

### netnode
An IDA SDK concept for persistent storage within the IDB. This project uses netnodes to store plugin configurations like CORS policies and enabled tools.
- **Implementation**: `ida_netnode.netnode` used in `config_json_get` and `config_json_set` [src/ida_pro_mcp/ida_mcp/http.py:28-48]().

### xref (Cross-Reference)
A link between two locations in the IDB (e.g., "Function A calls Function B" or "Instruction X reads Global Y").
- **Query Type**: `XrefQuery` TypedDict [src/ida_pro_mcp/ida_mcp/utils.py:167-179]().

### FLIRT / Lumina
FLIRT (Fast Library Identification and Recognition Technology) and Lumina server technologies for identifying library functions in IDA Pro, recommended to improve LLM accuracy [README.md:153-154]().

### Sigmaker
A tool and module (`api_sigmaker.py`) used to generate robust byte signatures for functions, supporting uniqueness searches and multiple signature formats [README.md:152]().

Sources: [src/ida_pro_mcp/ida_mcp/http.py:27-49](), [src/ida_pro_mcp/ida_mcp/utils.py:50-179]()

---

## API Design & Communication

### JsonRpcRegistry & McpServer
The central registry where MCP tools are registered (`JsonRpcRegistry`), mapping JSON-RPC method names to Python functions, wrapped by `McpServer` for transport handling [src/ida_pro_mcp/ida_mcp/zeromcp/jsonrpc.py:107-115]().

### TypedDict
Used extensively to define the "schema" for MCP tool parameters. This allows the LLM to understand the required and optional arguments for each tool [src/ida_pro_mcp/ida_mcp/utils.py:50-218]().

### Batch APIs
Functions designed to process multiple items in a single request to reduce RPC overhead and synchronization latency (e.g. `RenameBatch`) [src/ida_pro_mcp/ida_mcp/utils.py:137-158]().

### Cursor Pagination
Used in listing tools to handle large databases without overwhelming the LLM's context window via `offset` and `count` parameters [src/ida_pro_mcp/ida_mcp/utils.py:181-187]().

### CORS Policies
Security settings for the HTTP/SSE server to control which origins can connect to the IDA plugin (`unrestricted`, `local`, `direct`) [src/ida_pro_mcp/ida_mcp/http.py:80-91]().

### Profiles
Text files containing lists of enabled tool names to restrict LLM capabilities for specific tasks (e.g., read-only assessment) [profiles/readonly.txt:1-52]().

Sources: [src/ida_pro_mcp/ida_mcp/zeromcp/jsonrpc.py:107-115](), [src/ida_pro_mcp/ida_mcp/utils.py:50-218](), [src/ida_pro_mcp/ida_mcp/http.py:80-91]()

---

## Technical Mapping

**Concept to Code Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Term_Sync["ThreadSafety"]
        Term_Headless["HeadlessIDA"]
        Term_Sessions["SessionManagement"]
        Term_Cancellation["RequestCancellation"]
        Term_Profiles["ToolWhitelisting"]
    end

    subgraph "CodeEntitySpace"
        Entity_Sync["idasync"]
        Entity_Headless["IdalibServer"]
        Entity_Sessions["IDASessionManager"]
        Entity_Cancel["cancel_request"]
        Entity_Profiles["apply_profile"]
    end

    Term_Sync --> Entity_Sync
    Term_Headless --> Entity_Headless
    Term_Sessions --> Entity_Sessions
    Term_Cancellation --> Entity_Cancel
    Term_Profiles --> Entity_Profiles
```
Sources: [src/ida_pro_mcp/ida_mcp/sync.py:162](), [src/ida_pro_mcp/idalib_server.py:171](), [src/ida_pro_mcp/idalib_session_manager.py:46](), [src/ida_pro_mcp/ida_mcp/zeromcp/jsonrpc.py:47](), [src/ida_pro_mcp/ida_mcp/profile.py:21]()

**RPC and HTTP Communication Mapping**
```mermaid
graph LR
    subgraph "ProtocolSpace"
        JSONRPC["JSONRPC20"]
        SSE["ServerSentEvents"]
        CORS["CORS"]
        Types["TypeSafety"]
    end

    subgraph "ImplementationSpace"
        Registry["JsonRpcRegistry"]
        Handler["IdaMcpHttpRequestHandler"]
        McpServer["McpServer"]
        TypedDicts["TypedDict"]
    end

    JSONRPC --> Registry
    SSE --> McpServer
    CORS --> Handler
    Types --> TypedDicts
```
Sources: [src/ida_pro_mcp/ida_mcp/zeromcp/jsonrpc.py:107](), [src/ida_pro_mcp/ida_mcp/http.py:96](), [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:42](), [src/ida_pro_mcp/ida_mcp/utils.py:50]()