<!-- source: DeepWiki mcp.deepwiki.com · repo fdrechsler/mcp-server-idapro · page 4 Components · fetched 2026-11-16 -->

# Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida_remote_server.py](ida_remote_server.py)
- [idaremoteclient.ts](idaremoteclient.ts)
- [index.ts](index.ts)

</details>



This document provides a detailed overview of the main system components that make up the IDA Pro MCP Server system and their responsibilities. Each component operates in a different runtime environment and serves a specific role in enabling AI assistants to interact with IDA Pro for reverse engineering tasks.

For information about the overall system architecture and communication patterns, see [Architecture](#3). For development setup and build processes, see [Development](#5).

## Component Overview

The system consists of three primary components that work together to bridge AI assistants with IDA Pro:

```mermaid
graph TB
    subgraph "Node.js Runtime"
        MCP["IdaServer<br/>(index.ts)"]
        CLIENT["IDARemoteClient<br/>(idaremoteclient.ts)"]
    end
    
    subgraph "IDA Pro Runtime"
        PLUGIN["RemoteControlHandler<br/>(ida_remote_server.py)"]
        IDA["IDA Pro Application"]
    end
    
    subgraph "External Data"
        MONGO[("MongoDB<br/>strings collection")]
    end
    
    MCP -->|"HTTP Requests"| CLIENT
    CLIENT -->|"fetch() calls<br/>port 9045"| PLUGIN
    PLUGIN -->|"idaapi.execute_sync()"| IDA
    MCP -->|"Direct Query<br/>search_text"| MONGO
    
    MCP -.->|"MCP Protocol"| AI["AI Assistant"]
```

**Component Communication Flow**
- AI assistants communicate with `IdaServer` via MCP Protocol
- `IdaServer` delegates most operations to `IDARemoteClient`
- `IDARemoteClient` makes HTTP requests to `RemoteControlHandler`
- `RemoteControlHandler` executes operations in IDA Pro's main thread
- String searches bypass the HTTP layer and query MongoDB directly

Sources: [index.ts:174-199](), [idaremoteclient.ts:255-268](), [ida_remote_server.py:43-51]()

## IDA Pro Remote Control Plugin

The `RemoteControlHandler` class in `ida_remote_server.py` serves as the core HTTP server running inside IDA Pro. It provides thread-safe access to IDA Pro's analysis capabilities through a REST API.

```mermaid
graph TB
    subgraph "RemoteControlHandler"
        SERVER["HTTPServer<br/>DEFAULT_HOST:DEFAULT_PORT"]
        HANDLER["RemoteControlHandler<br/>BaseHTTPRequestHandler"]
        EXEC["_execute_in_main_thread()"]
        IMPL["*_impl() methods"]
    end
    
    subgraph "IDA Pro APIs"
        IDAAPI["idaapi module"]
        IDAUTILS["idautils module"] 
        IDC["idc module"]
        FUNCS["ida_funcs module"]
        BYTES["ida_bytes module"]
    end
    
    SERVER -->|"processes requests"| HANDLER
    HANDLER -->|"thread synchronization"| EXEC
    EXEC -->|"calls implementation"| IMPL
    IMPL -->|"accesses IDA APIs"| IDAAPI
    IMPL -->|"iterates data"| IDAUTILS
    IMPL -->|"disassembly operations"| IDC
    IMPL -->|"function analysis"| FUNCS
    IMPL -->|"binary data access"| BYTES
```

**Key Endpoints and Implementation Methods**

| HTTP Endpoint | Method | Implementation |
|---------------|--------|----------------|
| `GET /api/info` | `_handle_info()` | `_get_info_impl()` |
| `GET /api/strings` | `_handle_get_strings()` | `_get_strings_impl()` |
| `GET /api/functions` | `_handle_get_functions()` | `_get_functions_impl()` |
| `GET /api/exports` | `_handle_get_exports()` | `_get_exports_impl()` |
| `POST /api/execute` | `_handle_execute_script()` | `_execute_script_impl()` |
| `GET /api/search/immediate` | `_handle_search_immediate()` | `_search_immediate_impl()` |

**Thread Safety Mechanism**

The plugin ensures all IDA Pro API calls execute on the main thread using `idaapi.execute_sync()`:

```mermaid
sequenceDiagram
    participant HTTP as "HTTP Thread"
    participant MAIN as "IDA Main Thread"
    participant API as "IDA API"
    
    HTTP->>+MAIN: "_execute_in_main_thread(func, *args)"
    MAIN->>+API: "idaapi.execute_sync(lambda: func(*args), MFF_READ)"
    API-->>-MAIN: "result"
    MAIN-->>-HTTP: "result"
```

**Security Features**

- **Localhost Binding**: Server binds only to `127.0.0.1` ([ida_remote_server.py:28]())
- **Script Sandboxing**: Automatic dialog suppression and UI hook management ([ida_remote_server.py:290-348]())
- **Timeout Protection**: 10-second script execution timeout ([ida_remote_server.py:423-432]())
- **Size Limits**: 1MB limits on script size and output ([ida_remote_server.py:436-437](), [ida_remote_server.py:448]())

Sources: [ida_remote_server.py:43-78](), [ida_remote_server.py:267-521](), [ida_remote_server.py:28-32]()

## IDA Remote Client

The `IDARemoteClient` class provides a type-safe TypeScript interface for communicating with the IDA Pro plugin. It handles HTTP communication, request formatting, and response parsing.

```mermaid
graph TB
    subgraph "IDARemoteClient Class"
        CONSTRUCTOR["constructor(options)"]
        METHODS["Public Methods"]
        PRIVATE["Private HTTP Methods"]
    end
    
    subgraph "Type System"
        INTERFACES["Response Interfaces"]
        ARGS["Argument Interfaces"]
    end
    
    subgraph "HTTP Layer"
        GET["get<T>(endpoint)"]
        POST["post<T>(endpoint, data)"]
        FETCH["fetch() with AbortController"]
    end
    
    CONSTRUCTOR -->|"configures baseUrl"| METHODS
    METHODS -->|"validates parameters"| PRIVATE
    PRIVATE -->|"makes HTTP calls"| FETCH
    INTERFACES -->|"type safety"| METHODS
    ARGS -->|"parameter validation"| METHODS
```

**Core Method Categories**

| Category | Methods | Return Types |
|----------|---------|--------------|
| **Binary Analysis** | `getStrings()`, `getFunctions()`, `getExports()` | `StringsResponse`, `FunctionsResponse`, `ExportsResponse` |
| **Search Operations** | `searchForText()`, `searchForImmediateValue()`, `searchForByteSequence()` | `TextSearchResponse`, `ImmediateSearchResponse`, `ByteSequenceSearchResponse` |
| **Code Analysis** | `getDisassembly()`, `getXrefsTo()`, `getXrefsFrom()` | `DisassemblyResponse`, `XrefsResponse` |
| **Script Execution** | `executeScript()`, `executeScriptByPath()` | `ExecuteResponse` |

**HTTP Configuration and Error Handling**

The client implements robust HTTP handling with timeout and error management:

```mermaid
flowchart TD
    REQUEST["HTTP Request"] --> TIMEOUT["AbortController.signal"]
    TIMEOUT --> RESPONSE{"Response OK?"}
    RESPONSE -->|"Yes"| JSON["Parse JSON"]
    RESPONSE -->|"No"| ERROR["Parse Error Response"]
    JSON --> SUCCESS["Return Typed Result"]
    ERROR --> THROW["Throw Error"]
    TIMEOUT -.->|"Timeout"| ABORT["AbortError"]
```

**Type Safety Implementation**

Each method returns strongly-typed interfaces that correspond to the plugin's JSON responses:

- `StringInfo` interface matches plugin's string data structure ([idaremoteclient.ts:38-43]())
- `FunctionInfo` interface provides type safety for function data ([idaremoteclient.ts:216-223]())
- `XrefInfo` interface ensures cross-reference data integrity ([idaremoteclient.ts:133-145]())

Sources: [idaremoteclient.ts:255-268](), [idaremoteclient.ts:557-581](), [idaremoteclient.ts:589-617]()

## MCP Server

The `IdaServer` class implements the Model Context Protocol server that exposes IDA Pro functionality as tools for AI assistants. It coordinates between the MCP protocol and the IDA remote client.

```mermaid
graph TB
    subgraph "IdaServer Class"
        CONSTRUCTOR["constructor()"]
        SETUP["setupToolHandlers()"]
        SERVER["@modelcontextprotocol/sdk Server"]
    end
    
    subgraph "Tool Handlers"
        LIST["ListToolsRequestSchema"]
        CALL["CallToolRequestSchema"]
        VALIDATORS["isValid*Args() functions"]
    end
    
    subgraph "External Integrations"
        IDA_CLIENT["IDARemoteClient instance"]
        MONGO_CLIENT["MongoClient instance"]
    end
    
    CONSTRUCTOR -->|"creates server instance"| SERVER
    CONSTRUCTOR -->|"registers handlers"| SETUP
    SETUP -->|"defines tools"| LIST
    SETUP -->|"handles tool calls"| CALL
    CALL -->|"validates arguments"| VALIDATORS
    CALL -->|"delegates to client"| IDA_CLIENT
    CALL -->|"string search optimization"| MONGO_CLIENT
```

**Tool Registration and Validation**

The server defines 11 tools with comprehensive input validation:

| Tool Name | Validator Function | Primary Handler |
|-----------|-------------------|-----------------|
| `run_ida_command` | `isValidRunIdaArgs()` | `ida.executeScript()` |
| `search_text` | `isValidSearchTextArgs()` | Direct MongoDB query |
| `get_functions` | `isValidGetFunctionsArgs()` | `ida.getFunctions()` |
| `search_immediate_value` | `isValidSearchImmediateValueArgs()` | `ida.searchForImmediateValue()` |
| `get_disassembly` | `isValidGetDisassemblyArgs()` | `ida.getDisassembly()` |

**MongoDB Integration for String Search**

The `search_text` tool bypasses the HTTP layer and queries MongoDB directly for performance:

```mermaid
sequenceDiagram
    participant AI as "AI Assistant"
    participant MCP as "IdaServer"
    participant MONGO as "MongoDB"
    participant COLLECTION as "strings collection"
    
    AI->>+MCP: "search_text tool call"
    MCP->>+MONGO: "client.connect()"
    MONGO->>+COLLECTION: "collection.find({TEXT: regex})"
    COLLECTION-->>-MONGO: "result array"
    MONGO-->>-MCP: "formatted results"
    MCP-->>-AI: "MCP tool response"
```

**Error Handling and Response Formatting**

All tool responses follow a consistent pattern with error handling:

```mermaid
flowchart TD
    TOOL_CALL["Tool Call"] --> VALIDATE{"Validate Args?"}
    VALIDATE -->|"No"| MCP_ERROR["McpError(InvalidParams)"]
    VALIDATE -->|"Yes"| EXECUTE["Execute Operation"]
    EXECUTE --> SUCCESS{"Success?"}
    SUCCESS -->|"Yes"| FORMAT["Format Response"]
    SUCCESS -->|"No"| ERROR_RESPONSE["Error Response"]
    FORMAT --> CONTENT["content: [{ type: 'text', text: ... }]"]
    ERROR_RESPONSE --> IS_ERROR["isError: true"]
```

Sources: [index.ts:174-199](), [index.ts:201-418](), [index.ts:422-858](), [index.ts:518-552]()

## Component Integration Points

The three components integrate through well-defined interfaces and protocols:

```mermaid
graph LR
    subgraph "Integration Protocols"
        MCP_PROTO["MCP Protocol<br/>JSON-RPC over stdio"]
        HTTP_API["HTTP REST API<br/>JSON responses"]
        MONGO_PROTO["MongoDB Wire Protocol<br/>BSON queries"]
    end
    
    subgraph "Data Formats"
        MCP_TOOLS["Tool Definitions<br/>JSON Schema"]
        HTTP_JSON["HTTP JSON<br/>Response Types"]
        MONGO_DOCS["MongoDB Documents<br/>{TEXT, MEMORY_ADDR}"]
    end
    
    MCP_PROTO -.-> MCP_TOOLS
    HTTP_API -.-> HTTP_JSON
    MONGO_PROTO -.-> MONGO_DOCS
```

**Configuration Constants**

Key configuration values that coordinate component behavior:

| Component | Constant | Value | Purpose |
|-----------|----------|-------|---------|
| Plugin | `DEFAULT_HOST` | `"127.0.0.1"` | Security binding |
| Plugin | `DEFAULT_PORT` | `9045` | HTTP server port |
| Client | `timeout` | `30000` | Request timeout (ms) |
| MCP Server | `dbName` | `"strings"` | MongoDB database |

**Error Propagation Chain**

Errors flow through the component stack with appropriate transformations:

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant PLUGIN as "Plugin"
    participant CLIENT as "Client"
    participant MCP as "MCP Server"
    participant AI as "AI Assistant"
    
    IDA->>PLUGIN: "IDAPython Exception"
    PLUGIN->>CLIENT: "HTTP 500 + JSON error"
    CLIENT->>MCP: "Thrown Error"
    MCP->>AI: "MCP Error Response"
```

Sources: [ida_remote_server.py:28-32](), [idaremoteclient.ts:244-250](), [index.ts:18-25]()

---

