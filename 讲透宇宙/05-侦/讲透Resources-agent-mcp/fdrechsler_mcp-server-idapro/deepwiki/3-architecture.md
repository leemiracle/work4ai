<!-- source: DeepWiki mcp.deepwiki.com · repo fdrechsler/mcp-server-idapro · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida_remote_server.py](ida_remote_server.py)
- [idaremoteclient.ts](idaremoteclient.ts)
- [index.ts](index.ts)

</details>



This document describes the technical architecture of the IDA Pro MCP Server system, which enables AI assistants to remotely control and analyze binaries through IDA Pro. The architecture implements a secure three-tier design that bridges the Model Context Protocol (MCP) with IDA Pro's internal APIs while maintaining thread safety and security isolation.

For information about individual components, see [Components](#4). For installation and configuration details, see [Installation and Setup](#2).

## System Overview

The IDA Pro MCP Server implements a layered architecture that separates concerns between AI interface, communication protocols, and reverse engineering operations. The system consists of three primary tiers executing in different runtime environments.

```mermaid
graph TB
    subgraph "AI_Environment" ["AI Assistant Environment"]
        LLM["AI Assistant/LLM"]
    end
    
    subgraph "NodeJS_Environment" ["Node.js Runtime Environment"]
        MCP_Server["MCP Server<br/>(IdaServer class)"]
        IDAClient["IDARemoteClient"]
        MongoDB["MongoDB<br/>(strings collection)"]
    end
    
    subgraph "IDA_Environment" ["IDA Pro Runtime Environment"]
        Plugin["RemoteControlHandler<br/>(ida_remote_server.py)"]
        IDA_Core["IDA Pro Core<br/>(idaapi, idautils)"]
    end
    
    LLM -->|"MCP Protocol<br/>(stdio transport)"| MCP_Server
    MCP_Server -->|"TypeScript client calls"| IDAClient
    MCP_Server -->|"Direct MongoDB queries<br/>(text search only)"| MongoDB
    IDAClient -->|"HTTP/JSON API<br/>(127.0.0.1:9045)"| Plugin
    Plugin -->|"Thread-safe execution<br/>(execute_sync)"| IDA_Core
    
    style MCP_Server fill:#f9f9f9
    style IDAClient fill:#f9f9f9
    style Plugin fill:#f5f5f5
```

**System Architecture Overview**
The three-tier design isolates AI interface logic, network communication, and IDA Pro integration into separate processes with defined communication protocols.

Sources: [index.ts:1-870](), [idaremoteclient.ts:1-659](), [ida_remote_server.py:1-1569]()

## Communication Protocol Stack

The system implements multiple protocol layers to ensure type safety and proper error handling across process boundaries.

```mermaid
sequenceDiagram
    participant AI as "AI Assistant"
    participant MCP as "IdaServer<br/>(index.ts)"
    participant Client as "IDARemoteClient<br/>(idaremoteclient.ts)"
    participant HTTP as "RemoteControlHandler<br/>(ida_remote_server.py)"
    participant IDA as "IDA Pro APIs<br/>(idaapi.*)"
    participant Mongo as "MongoDB<br/>(strings collection)"
    
    AI->>+MCP: "CallToolRequest<br/>(MCP protocol)"
    
    alt "String Search Operation"
        MCP->>+Mongo: "find({TEXT: regex})"
        Mongo-->>-MCP: "Document array"
    else "Other Operations"
        MCP->>+Client: "HTTP client method call"
        Client->>+HTTP: "GET/POST /api/*<br/>(JSON payload)"
        HTTP->>+IDA: "_execute_in_main_thread<br/>(idaapi.execute_sync)"
        IDA-->>-HTTP: "Analysis results"
        HTTP-->>-Client: "JSON response"
        Client-->>-MCP: "Typed response object"
    end
    
    MCP-->>-AI: "CallToolResponse<br/>(formatted text)"
```

**Protocol Communication Flow**
Request processing flows through multiple protocol layers with type-safe transformations at each boundary.

The communication stack implements several key protocols:

- **MCP Layer**: Uses `CallToolRequestSchema` and `CallToolResponseSchema` for AI assistant communication
- **HTTP Layer**: RESTful JSON API with endpoints like `/api/execute`, `/api/functions`, `/api/search/*`
- **IDA Integration Layer**: Thread-safe execution using `idaapi.execute_sync` with `MFF_WRITE` flags

Sources: [index.ts:422-858](), [idaremoteclient.ts:557-617](), [ida_remote_server.py:153-521]()

## Security and Isolation Model

The architecture implements multiple security layers to prevent unauthorized access and ensure safe script execution within IDA Pro.

```mermaid
graph TB
    subgraph "Network_Security" ["Network Security Boundary"]
        DEFAULT_HOST["DEFAULT_HOST = '127.0.0.1'<br/>(localhost only)"]
        HTTP_Server["HTTPServer<br/>(port 9045)"]
    end
    
    subgraph "Execution_Security" ["Script Execution Security"]
        Sandbox["Script execution sandbox"]
        UI_Override["UI prompt auto-response<br/>(ask_yn, ask_buttons)"]
        Timeout["Script timeout<br/>(10 seconds)"]
        Size_Limit["Script size limit<br/>(1MB maximum)"]
    end
    
    subgraph "Thread_Safety" ["Thread Safety Mechanism"]
        Main_Thread["IDA Main Thread"]
        HTTP_Thread["HTTP Server Thread"]
        execute_sync["idaapi.execute_sync<br/>(MFF_WRITE)"]
    end
    
    DEFAULT_HOST --> HTTP_Server
    HTTP_Server --> Sandbox
    Sandbox --> UI_Override
    Sandbox --> Timeout
    Sandbox --> Size_Limit
    
    HTTP_Thread --> execute_sync
    execute_sync --> Main_Thread
    
    style DEFAULT_HOST fill:#ffeeee
    style Sandbox fill:#eeffee
    style execute_sync fill:#eeeeff
```

**Security and Thread Safety Architecture**
Multiple isolation mechanisms ensure safe execution while maintaining IDA Pro's internal thread safety requirements.

Key security mechanisms include:

- **Network Isolation**: `DEFAULT_HOST = "127.0.0.1"` restricts access to localhost only
- **Script Sandboxing**: Override of UI functions like `idaapi.ask_yn` and `idaapi.ask_buttons` to prevent blocking prompts
- **Resource Limits**: 1MB script size limit and 10-second execution timeout
- **Thread Safety**: All IDA API calls execute via `idaapi.execute_sync` on the main thread

Sources: [ida_remote_server.py:28-32](), [ida_remote_server.py:267-521](), [ida_remote_server.py:43-47]()

## Tool-to-API Mapping

The MCP tools exposed to AI assistants map to specific HTTP endpoints and underlying IDA Pro APIs through a structured routing system.

| MCP Tool | HTTP Endpoint | IDA Pro APIs | Special Handling |
|----------|---------------|--------------|------------------|
| `run_ida_command` | `POST /api/execute` | `exec()` with `idaapi.*` globals | Script sandboxing |
| `search_text` | Direct MongoDB | `Collection.find()` | Bypasses IDA Pro |
| `search_immediate_value` | `GET /api/search/immediate` | `idautils.Functions()`, `idaapi.decode_insn()` | Instruction analysis |
| `search_byte_sequence` | `GET /api/search/bytes` | `idc.find_binary()` | Binary pattern matching |
| `get_disassembly` | `GET /api/disassembly` | `idc.generate_disasm_line()` | Address range processing |
| `get_functions` | `GET /api/functions` | `idautils.Functions()`, `ida_funcs.get_func()` | Function enumeration |
| `get_exports` | `GET /api/exports` | `idautils.Entries()` | Export table parsing |
| `get_strings` | `GET /api/strings` | `idautils.Strings()` | String extraction |
| `search_in_names` | `GET /api/search/names` | `idautils.Names()`, `ida_name.get_ea_name()` | Symbol table search |
| `get_xrefs_to` | `GET /api/xrefs/to` | `idautils.XrefsTo()` | Cross-reference analysis |
| `get_xrefs_from` | `GET /api/xrefs/from` | `idautils.XrefsFrom()` | Cross-reference analysis |

**MCP Tool to IDA API Mapping**
Each MCP tool corresponds to specific IDA Pro APIs with specialized processing logic.

The mapping implements type-safe argument validation through functions like `isValidSearchTextArgs` and `isValidGetFunctionsArgs` before forwarding requests to the appropriate handlers.

Sources: [index.ts:202-417](), [index.ts:89-172](), [ida_remote_server.py:99-151]()

## Data Flow and Persistence

The system implements a hybrid data access pattern with most operations flowing through IDA Pro's APIs while string searches utilize direct MongoDB access for performance optimization.

```mermaid
graph LR
    subgraph "MCP_Tools" ["MCP Tool Layer"]
        search_text["search_text"]
        get_functions["get_functions"]
        run_ida_command["run_ida_command"]
        other_tools["other tools..."]
    end
    
    subgraph "Data_Sources" ["Data Source Layer"]
        MongoDB_strings["MongoDB strings collection<br/>{TEXT: string, MEMORY_ADDR: string}"]
        IDA_Database["IDA Pro Database<br/>(current binary analysis)"]
    end
    
    subgraph "Processing_Layer" ["Processing Logic"]
        MongoDB_Query["collection.find({TEXT: newRegex})"]
        HTTP_Endpoints["HTTP API endpoints<br/>(/api/functions, /api/execute, etc.)"]
        IDA_APIs["IDA Pro APIs<br/>(idautils.*, ida_funcs.*, etc.)"]
    end
    
    search_text --> MongoDB_Query
    MongoDB_Query --> MongoDB_strings
    
    get_functions --> HTTP_Endpoints
    run_ida_command --> HTTP_Endpoints
    other_tools --> HTTP_Endpoints
    
    HTTP_Endpoints --> IDA_APIs
    IDA_APIs --> IDA_Database
    
    style MongoDB_strings fill:#fff3e0
    style MongoDB_Query fill:#fff3e0
    style IDA_Database fill:#f3e5f5
```

**Data Flow Architecture**
String searches bypass IDA Pro for performance while other operations utilize IDA's comprehensive analysis APIs.

The MongoDB integration specifically handles text search operations:

```typescript
let newRegex = new RegExp(text, "i");
collection = db.collection("strings");
let res = await collection.find({
    "TEXT": newRegex
})
```

This optimization avoids the overhead of IDA Pro's string enumeration for simple text matching operations.

Sources: [index.ts:528-551](), [index.ts:18-25](), [ida_remote_server.py:527-548]()

## Error Handling and Response Processing

The architecture implements comprehensive error handling across all communication layers with structured error propagation and recovery mechanisms.

```mermaid
graph TB
    subgraph "Error_Sources" ["Error Sources"]
        MCP_Validation["MCP argument validation<br/>(isValid*Args functions)"]
        HTTP_Errors["HTTP communication errors<br/>(timeout, connection)"]
        IDA_Execution["IDA script execution errors<br/>(Python exceptions)"]
        MongoDB_Errors["MongoDB connection errors"]
    end
    
    subgraph "Error_Handling" ["Error Handling Mechanisms"]
        McpError["McpError<br/>(ErrorCode.InvalidParams)"]
        HTTP_Timeout["AbortController<br/>(30 second timeout)"]
        Script_Sandbox["Exception capture<br/>(traceback.format_exc)"]
        Connection_Retry["Connection error handling"]
    end
    
    subgraph "Error_Responses" ["Error Response Format"]
        MCP_Response["CallToolResponse<br/>{isError: true}"]
        HTTP_Response["JSON error response<br/>{error: string}"]
        Script_Output["Script execution result<br/>{error: string}"]
    end
    
    MCP_Validation --> McpError
    HTTP_Errors --> HTTP_Timeout
    IDA_Execution --> Script_Sandbox
    MongoDB_Errors --> Connection_Retry
    
    McpError --> MCP_Response
    HTTP_Timeout --> HTTP_Response
    Script_Sandbox --> Script_Output
    Connection_Retry --> MCP_Response
    
    style MCP_Response fill:#ffeeee
    style HTTP_Response fill:#ffeeee
    style Script_Output fill:#ffeeee
```

**Error Handling Flow**
Structured error handling ensures graceful degradation and informative error messages across all system layers.

Error handling includes:

- **Argument Validation**: Type guards like `isValidRunIdaArgs` validate input parameters before processing
- **Network Timeouts**: `AbortController` with configurable timeouts prevents hanging requests
- **Script Safety**: Exception capture with `traceback.format_exc()` provides detailed error information
- **Resource Cleanup**: `finally` blocks ensure proper restoration of IDA Pro state after script execution

Sources: [index.ts:426-431](), [idaremoteclient.ts:575-580](), [ida_remote_server.py:474-477](), [ida_remote_server.py:478-521]()

---

