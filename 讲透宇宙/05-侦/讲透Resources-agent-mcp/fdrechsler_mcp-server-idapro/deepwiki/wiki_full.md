# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida_remote_server.py](ida_remote_server.py)
- [idaremoteclient.ts](idaremoteclient.ts)
- [image.png](image.png)
- [index.ts](index.ts)

</details>



## Purpose and Scope

This document provides an overview of the IDA Pro MCP Server system, which enables AI assistants to interact with IDA Pro for reverse engineering and binary analysis tasks through the Model Context Protocol (MCP). The system acts as a bridge between AI assistants and IDA Pro's powerful disassembly and analysis capabilities.

For detailed installation instructions, see [Installation and Setup](#2). For component-specific documentation, see [Components](#4). For development information, see [Development](#5).

## System Architecture

The IDA Pro MCP Server implements a three-tier architecture that provides secure, type-safe communication between AI assistants and IDA Pro:

```mermaid
graph TB
    subgraph "AI_Layer" ["AI Assistant Layer"]
        LLM["AI Assistant/LLM"]
    end
    
    subgraph "Node_Environment" ["Node.js Environment"]
        MCP_Server["MCP Server<br/>(IdaServer class)<br/>index.ts"]
        IDA_Client["IDARemoteClient<br/>idaremoteclient.ts"]
        MongoDB["MongoDB<br/>strings database"]
    end
    
    subgraph "IDA_Environment" ["IDA Pro Environment"]
        HTTP_Plugin["RemoteControlHandler<br/>ida_remote_server.py"]
        IDA_Pro["IDA Pro Application"]
    end
    
    LLM -->|"MCP Protocol<br/>CallToolRequestSchema"| MCP_Server
    MCP_Server -->|"Type-safe calls"| IDA_Client
    MCP_Server -->|"Direct MongoDB queries<br/>text search only"| MongoDB
    IDA_Client -->|"HTTP requests<br/>127.0.0.1:9045"| HTTP_Plugin
    HTTP_Plugin -->|"idaapi.execute_sync<br/>Thread-safe execution"| IDA_Pro
```

**System Architecture Diagram**

The architecture ensures security through localhost-only communication ([ida_remote_server.py:28]()) and thread-safe execution of IDA Pro operations ([ida_remote_server.py:155]()).

Sources: [index.ts:174-199](), [idaremoteclient.ts:255-268](), [ida_remote_server.py:27-42]()

## Component Overview

The system consists of three primary components that work together to provide AI assistants with access to IDA Pro's functionality:

| Component | File | Purpose | Key Classes/Functions |
|-----------|------|---------|----------------------|
| **MCP Server** | `index.ts` | Main interface for AI assistants | `IdaServer`, `CallToolRequestSchema` handlers |
| **IDA Remote Client** | `idaremoteclient.ts` | Type-safe HTTP client for IDA Pro | `IDARemoteClient`, interface definitions |
| **IDA Plugin** | `ida_remote_server.py` | HTTP server within IDA Pro | `RemoteControlHandler`, endpoint implementations |

### MCP Server (`IdaServer`)

The `IdaServer` class ([index.ts:174]()) implements the Model Context Protocol server and exposes reverse engineering tools to AI assistants. It handles tool registration ([index.ts:202]()) and request routing ([index.ts:422]()).

### IDA Remote Client (`IDARemoteClient`)

The TypeScript client ([idaremoteclient.ts:255]()) provides type-safe methods for communicating with the IDA Pro plugin, including timeout handling ([idaremoteclient.ts:256-257]()) and error management ([idaremoteclient.ts:575-580]()).

### IDA Remote Control Plugin (`RemoteControlHandler`)

The Python plugin ([ida_remote_server.py:43]()) creates an HTTP server within IDA Pro that safely executes operations using `idaapi.execute_sync` for thread safety ([ida_remote_server.py:155]()).

Sources: [index.ts:174-199](), [idaremoteclient.ts:255-268](), [ida_remote_server.py:43-78]()

## Communication Protocol

The system uses a layered communication protocol that ensures type safety and security:

```mermaid
sequenceDiagram
    participant AI as "AI Assistant"
    participant MCP as "IdaServer<br/>(index.ts)"
    participant Client as "IDARemoteClient<br/>(idaremoteclient.ts)"
    participant Plugin as "RemoteControlHandler<br/>(ida_remote_server.py)"
    participant IDA as "IDA Pro"
    participant DB as "MongoDB<br/>strings collection"
    
    AI->>+MCP: "CallToolRequestSchema<br/>(run_ida_command)"
    
    alt Text Search Tool
        MCP->>+DB: "MongoDB query<br/>newRegex pattern"
        DB-->>-MCP: "String results array"
    else Other Tools
        MCP->>+Client: "executeScript()<br/>searchForImmediateValue()"
        Client->>+Plugin: "HTTP POST/GET<br/>localhost:9045/api/*"
        Plugin->>+IDA: "_execute_in_main_thread()<br/>idaapi.execute_sync()"
        IDA-->>-Plugin: "Analysis results"
        Plugin-->>-Client: "JSON response"
        Client-->>-MCP: "Typed response"
    end
    
    MCP-->>-AI: "MCP tool response"
```

**Communication Flow Diagram**

The protocol ensures all IDA Pro API calls execute on the main thread ([ida_remote_server.py:155]()) and provides specialized handling for text searches via MongoDB ([index.ts:528-551]()).

Sources: [index.ts:422-858](), [idaremoteclient.ts:557-617](), [ida_remote_server.py:155-183]()

## Tool Interface

The MCP server exposes specialized reverse engineering tools to AI assistants through the `CallToolRequestSchema` handler:

```mermaid
graph LR
    subgraph "MCP_Tools" ["MCP Tools (AI Interface)"]
        T1["run_ida_command"]
        T2["search_immediate_value"]
        T3["search_text"]
        T4["search_byte_sequence"]
        T5["get_disassembly"]
        T6["get_functions"]
        T7["get_exports"]
        T8["get_strings"]
        T9["search_in_names"]
        T10["get_xrefs_to"]
        T11["get_xrefs_from"]
    end
    
    subgraph "Implementation_Layer" ["Implementation Layer"]
        I1["executeScript()"]
        I2["searchForImmediateValue()"]
        I3["MongoDB collection.find()"]
        I4["searchForByteSequence()"]
        I5["getDisassembly()"]
        I6["getFunctions()"]
        I7["getExports()"]
        I8["getStrings()"]
        I9["searchInNames()"]
        I10["getXrefsTo()"]
        I11["getXrefsFrom()"]
    end
    
    subgraph "IDA_APIs" ["IDA Pro APIs"]
        A1["exec() with idaapi globals"]
        A2["idautils.Functions()"]
        A3["Direct regex search"]
        A4["idc.find_binary()"]
        A5["idaapi.decode_insn()"]
        A6["idautils.Functions()"]
        A7["idautils.Entries()"]
        A8["idautils.Strings()"]
        A9["idautils.Names()"]
        A10["idautils.XrefsTo()"]
        A11["idautils.XrefsFrom()"]
    end
    
    T1 --> I1 --> A1
    T2 --> I2 --> A2
    T3 --> I3 --> A3
    T4 --> I4 --> A4
    T5 --> I5 --> A5
    T6 --> I6 --> A6
    T7 --> I7 --> A7
    T8 --> I8 --> A8
    T9 --> I9 --> A9
    T10 --> I10 --> A10
    T11 --> I11 --> A11
```

**Tool Implementation Mapping**

Each MCP tool corresponds to specific implementation methods and underlying IDA Pro APIs. The `search_text` tool uses a specialized MongoDB backend for performance ([index.ts:528-551]()).

Sources: [index.ts:202-418](), [idaremoteclient.ts:274-550](), [ida_remote_server.py:185-894]()

## Security Model

The system implements multiple security layers to protect against unauthorized access and ensure safe script execution:

### Network Security
- HTTP server binds only to `DEFAULT_HOST = "127.0.0.1"` ([ida_remote_server.py:28]())
- No remote network access allowed by default
- Request timeout protection ([idaremoteclient.ts:249](), [ida_remote_server.py:47]())

### Script Execution Safety
- All IDA Pro operations use `_execute_in_main_thread()` ([ida_remote_server.py:155]()) 
- Automatic UI prompt suppression ([ida_remote_server.py:290-376]())
- Script size limits (1MB maximum) ([ida_remote_server.py:436]())
- Execution timeout (10 seconds) ([ida_remote_server.py:423-429]())
- Sandboxed execution environment with controlled globals ([ida_remote_server.py:270-278]())

### Thread Safety
The plugin ensures thread-safe execution by routing all IDA API calls through the main thread using `idaapi.execute_sync()` ([ida_remote_server.py:155]()).

Sources: [ida_remote_server.py:27-42](), [ida_remote_server.py:267-521](), [idaremoteclient.ts:244-250]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides comprehensive instructions for installing and configuring the IDA Pro MCP Server system. It covers prerequisites, component installation, configuration, and verification procedures for all three main system components: the IDA Pro Remote Control Plugin, the Node.js MCP Server, and the MongoDB string database.

For general system overview information, see [Overview](#1). For detailed architecture information, see [Architecture](#3). For development and build instructions, see [Development](#5).

## Prerequisites

The IDA Pro MCP Server requires specific software versions and dependencies to function correctly. Ensure all prerequisites are met before proceeding with installation.

### Required Software

| Component | Version Requirement | Purpose |
|-----------|-------------------|---------|
| IDA Pro | 8.3 or later | Binary analysis platform |
| Node.js | 18 or later | JavaScript runtime for MCP server |
| TypeScript | Latest stable | TypeScript compilation |
| MongoDB | 4.0 or later | String database for optimized searches |

### Platform Support

The system supports the following platforms with IDA Pro installation paths:

```mermaid
graph TB
    subgraph "Platform Support"
        WIN["Windows Platform"]
        MAC["macOS Platform"] 
        LIN["Linux Platform"]
    end
    
    subgraph "IDA Pro Plugin Paths"
        WIN_PATH["%PROGRAMFILES%\IDA Pro\plugins"]
        MAC_PATH["/Applications/IDA Pro.app/Contents/MacOS/plugins"]
        LIN_PATH["/opt/idapro/plugins"]
    end
    
    WIN --> WIN_PATH
    MAC --> MAC_PATH
    LIN --> LIN_PATH
    
    subgraph "Required Files"
        PLUGIN["ida_remote_server.py"]
        PLUGIN --> WIN_PATH
        PLUGIN --> MAC_PATH
        PLUGIN --> LIN_PATH
    end
```

Sources: [README.md:54-57]()

## System Architecture Overview

Understanding the installation flow requires knowledge of how components interact during setup and runtime.

```mermaid
sequenceDiagram
    participant USER as "User/Administrator"
    participant FS as "File System"
    participant IDA as "IDA Pro"
    participant NODE as "Node.js Runtime"
    participant MONGO as "MongoDB Instance"
    
    Note over USER,MONGO: Installation Phase
    USER->>FS: "Copy ida_remote_server.py to plugins directory"
    USER->>NODE: "npm install dependencies"
    USER->>NODE: "npm run build (TypeScript compilation)"
    USER->>MONGO: "Setup string database"
    
    Note over USER,MONGO: Runtime Phase
    USER->>IDA: "Start IDA Pro with binary"
    IDA->>IDA: "Auto-load ida_remote_server.py"
    IDA->>IDA: "Start HTTP server on 127.0.0.1:9045"
    USER->>NODE: "Start MCP server via AI assistant config"
    NODE->>IDA: "Connect to HTTP endpoints"
    NODE->>MONGO: "Query string database"
```

Sources: [README.md:13-15](), [README.md:52-93]()

## Component Installation

### 1. IDA Pro Remote Control Plugin Installation

The `ida_remote_server.py` plugin must be installed in IDA Pro's plugins directory to enable HTTP API access.

#### Installation Steps

1. **Locate Plugin File**: The plugin file is `ida_remote_server.py` in the project repository.

2. **Copy to Plugins Directory**: Copy the plugin to the appropriate platform-specific directory:
   - **Windows**: `%PROGRAMFILES%\IDA Pro\plugins`
   - **macOS**: `/Applications/IDA Pro.app/Contents/MacOS/plugins`
   - **Linux**: `/opt/idapro/plugins`

3. **Verify Plugin Loading**: Start IDA Pro and open any binary file. The plugin automatically starts an HTTP server on `127.0.0.1:9045`.

#### Verification Test

```bash
# Test plugin HTTP server availability
curl -X GET http://127.0.0.1:9045/api/info
```

Expected response should contain plugin information indicating successful installation.

Sources: [README.md:52-62]()

### 2. Node.js MCP Server Installation

The MCP server requires Node.js dependencies and TypeScript compilation before use.

#### Installation Commands

```bash
# Clone repository
git clone <repository-url>
cd ida-server

# Install Node.js dependencies
npm install

# Compile TypeScript to JavaScript
npm run build
```

#### Dependency Analysis

The `package.json` file defines critical dependencies:

| Dependency | Purpose |
|------------|---------|
| `@modelcontextprotocol/sdk` | MCP protocol implementation |
| `mongodb` | MongoDB driver for string database |
| `typescript` | TypeScript compiler |
| `zod-to-json-schema` | Schema validation |

```mermaid
graph LR
    subgraph "Build Process"
        SRC["src/index.ts<br/>src/idaremoteclient.ts"]
        TSC["TypeScript Compiler"]
        DIST["dist/index.js<br/>dist/idaremoteclient.js"]
        EXEC["Executable Files"]
    end
    
    SRC --> TSC
    TSC --> DIST
    DIST --> EXEC
    
    subgraph "Dependencies"
        MCP_SDK["@modelcontextprotocol/sdk"]
        MONGO_DRIVER["mongodb"]
        ZOD["zod-to-json-schema"]
    end
    
    MCP_SDK --> TSC
    MONGO_DRIVER --> TSC  
    ZOD --> TSC
```

Sources: [README.md:65-79](), [package.json:8-14](), [package.json:19-21]()

### 3. MongoDB String Database Setup

MongoDB provides optimized string search capabilities for the system.

#### Database Configuration

1. **Install MongoDB**: Install MongoDB 4.0 or later following platform-specific instructions.

2. **Create String Database**: The system uses a dedicated database for storing and searching strings extracted from binaries.

3. **Connection Configuration**: The MCP server connects to MongoDB using standard connection parameters.

#### Database Schema

The string database stores extracted strings with metadata for efficient searching, bypassing IDA Pro's API for improved performance.

Sources: Architecture diagrams showing MongoDB integration for string searches

## Configuration

### AI Assistant MCP Configuration

Configure the MCP server in your AI assistant's settings file:

```json
{
  "mcpServers": {
    "ida-pro": {
      "command": "node",
      "args": ["path/to/ida-server/dist/index.js"],
      "env": {}
    }
  }
}
```

#### Configuration Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `command` | Node.js executable | `"node"` |
| `args` | Path to compiled MCP server | `["dist/index.js"]` |
| `env` | Environment variables | `{}` |

Sources: [README.md:81-92]()

### Security Configuration

The system implements localhost-only access by default for security.

```mermaid
graph TB
    subgraph "Security Boundaries"
        LOCAL["127.0.0.1 (Localhost)"]
        EXTERNAL["External Network"]
    end
    
    subgraph "HTTP Server Configuration"
        DEFAULT_HOST["DEFAULT_HOST = 127.0.0.1"]
        PORT["PORT = 9045"]
    end
    
    subgraph "Access Control"
        ALLOWED["AI Assistant via MCP"]
        BLOCKED["Direct External Access"]
    end
    
    LOCAL --> DEFAULT_HOST
    DEFAULT_HOST --> PORT
    PORT --> ALLOWED
    EXTERNAL --> BLOCKED
    
    ALLOWED --> HTTP_ENDPOINTS["HTTP API Endpoints<br/>/api/execute<br/>/api/functions<br/>/api/strings"]
```

**Security Note**: The `DEFAULT_HOST` variable in `ida_remote_server.py` restricts access to localhost only. Modifying this setting introduces security risks.

Sources: [README.md:310-314]()

## Installation Verification

### Component Status Check

Verify each component is properly installed and functional:

#### 1. IDA Pro Plugin Verification

```bash
# Check if HTTP server is running
curl -X GET http://127.0.0.1:9045/api/info

# Test basic script execution
curl -X POST -H "Content-Type: application/json" \
     -d '{"script":"print(\"Plugin test successful\")"}' \
     http://127.0.0.1:9045/api/execute
```

#### 2. MCP Server Verification

```bash
# Verify compiled output exists
ls -la dist/index.js dist/idaremoteclient.js

# Check Node.js can execute the server
node dist/index.js --help
```

#### 3. Integration Test

Test complete system integration by configuring an AI assistant and executing a simple MCP tool call.

### Troubleshooting Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Plugin not loading | No HTTP server on port 9045 | Verify plugin file in correct directory |
| Build failures | TypeScript compilation errors | Check Node.js version and dependencies |
| Connection refused | Cannot reach IDA HTTP server | Ensure IDA Pro is running with binary loaded |
| Permission errors | File system access denied | Check file permissions and user privileges |

Sources: [README.md:39-44](), [README.md:294-309]()

## Post-Installation Configuration

After successful installation, the system requires runtime configuration for optimal operation:

1. **Binary Analysis Workflow**: Load target binary in IDA Pro to activate the HTTP server
2. **MCP Tool Access**: Configure AI assistant with appropriate tool permissions
3. **Database Population**: Allow initial binary analysis to populate string database

The installation is complete when all three components can communicate successfully and the AI assistant can execute MCP tools against IDA Pro.

Sources: [README.md:94-137]()

---

# Page: Architecture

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

# Page: Components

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

# Page: IDA Pro Remote Control Plugin

# IDA Pro Remote Control Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_remote_server.py](ida_remote_server.py)

</details>



The IDA Pro Remote Control Plugin is a Python plugin that creates an HTTP server within IDA Pro to enable remote programmatic access to IDA's reverse engineering capabilities. This plugin serves as the core interface layer that exposes IDA's analysis functions through REST API endpoints, enabling external clients to interact with IDA databases without direct GUI manipulation.

This document covers the plugin's architecture, API endpoints, security features, and implementation details. For information about the TypeScript client that communicates with this plugin, see [IDA Remote Client](#4.2). For the MCP server that provides the AI interface, see [MCP Server](#4.3).

## Architecture Overview

The plugin implements a three-layer architecture within the IDA Pro process:

```mermaid
graph TB
    subgraph "IDA Pro Process"
        subgraph "HTTP Layer"
            SERVER[RemoteControlServer<br/>localhost:9045]
            HANDLER[RemoteControlHandler<br/>Request Processing]
        end
        
        subgraph "Execution Layer"
            SYNC[idaapi.execute_sync<br/>Thread Coordination]
            IMPL[Implementation Methods<br/>_get_functions_impl<br/>_search_text_impl<br/>_execute_script_impl]
        end
        
        subgraph "IDA API Layer"
            IDAUTILS[idautils module<br/>Functions, Strings, Names]
            IDAAPI[idaapi module<br/>Core Analysis]
            IDC[idc module<br/>Legacy Functions]
        end
    end
    
    EXTERNAL[External HTTP Client] -->|HTTP Requests| SERVER
    SERVER --> HANDLER
    HANDLER -->|"_execute_in_main_thread()"| SYNC
    SYNC --> IMPL
    IMPL --> IDAUTILS
    IMPL --> IDAAPI
    IMPL --> IDC
```

Sources: [ida_remote_server.py:1-45](), [ida_remote_server.py:1258-1306](), [ida_remote_server.py:43-152]()

## Core Classes

The plugin is structured around three main classes that handle different aspects of the remote control functionality:

```mermaid
classDiagram
    class RemoteControlPlugin {
        +flags: PLUGIN_KEEP
        +wanted_name: str
        +wanted_hotkey: str
        +init() bool
        +run(arg) void
        +term() void
    }
    
    class RemoteControlServer {
        -host: str
        -port: int  
        -server: HTTPServer
        -server_thread: Thread
        -running: bool
        +start() bool
        +stop() bool
        +is_running() bool
    }
    
    class RemoteControlHandler {
        +timeout: int
        +do_GET() void
        +do_POST() void
        +_send_json_response() void
        +_execute_in_main_thread() dict
        +_handle_get_functions() void
        +_handle_execute_script() void
    }
    
    RemoteControlPlugin --> RemoteControlServer : creates
    RemoteControlServer --> RemoteControlHandler : uses
```

Sources: [ida_remote_server.py:1308-1401](), [ida_remote_server.py:1258-1306](), [ida_remote_server.py:43-256]()

## HTTP API Endpoints

The plugin exposes a comprehensive REST API with endpoints organized by functionality:

| Method | Endpoint | Handler Function | Purpose |
|--------|----------|------------------|---------|
| GET | `/api/info` | `_handle_info()` | Plugin and IDA information |
| GET | `/api/strings` | `_handle_get_strings()` | Binary string table |
| GET | `/api/exports` | `_handle_get_exports()` | Export table entries |
| GET | `/api/imports` | `_handle_get_imports()` | Import table entries |
| GET | `/api/functions` | `_handle_get_functions()` | Function list |
| GET | `/api/search/immediate` | `_handle_search_immediate()` | Immediate value search |
| GET | `/api/search/text` | `_handle_search_text()` | Text pattern search |
| GET | `/api/search/bytes` | `_handle_search_bytes()` | Byte sequence search |
| GET | `/api/search/names` | `_handle_search_in_names()` | Symbol name search |
| GET | `/api/xrefs/to` | `_handle_get_xrefs_to()` | Cross-references to address |
| GET | `/api/xrefs/from` | `_handle_get_xrefs_from()` | Cross-references from address |
| GET | `/api/disassembly` | `_handle_get_disassembly()` | Disassembly output |
| POST | `/api/execute` | `_handle_execute_script()` | Python script execution |
| POST | `/api/executebypath` | `_handle_execute_by_path()` | Script execution from file |
| POST | `/api/executebody` | `_handle_execute_body()` | Script execution from body |

Sources: [ida_remote_server.py:99-152](), [ida_remote_server.py:135-152](), [ida_remote_server.py:165-181]()

## Thread Safety Implementation

All IDA API operations must execute on IDA's main thread to maintain database consistency. The plugin implements a robust thread coordination mechanism:

```mermaid
sequenceDiagram
    participant HTTP as "HTTP Thread"
    participant HANDLER as "RemoteControlHandler"
    participant SYNC as "execute_sync"
    participant MAIN as "IDA Main Thread"
    participant API as "IDA API"
    
    HTTP->>+HANDLER: "HTTP Request"
    HANDLER->>+SYNC: "_execute_in_main_thread(func, args)"
    Note over SYNC: "Creates result_container{}<br/>Creates execution_done Event"
    SYNC->>+MAIN: "idaapi.execute_sync(sync_wrapper, MFF_READ)"
    MAIN->>+API: "Call IDA functions<br/>(idautils.Functions, etc.)"
    API-->>-MAIN: "Return results"
    MAIN->>SYNC: "Store in result_container<br/>Set execution_done event"
    SYNC-->>-HANDLER: "Return results or timeout"
    HANDLER-->>-HTTP: "JSON Response"
```

The `_execute_in_main_thread()` method implements a 30-second timeout and comprehensive error handling to prevent hanging operations.

Sources: [ida_remote_server.py:1223-1255](), [ida_remote_server.py:38-41](), [ida_remote_server.py:1241]()

## Script Execution Security

The plugin provides Python script execution capabilities with extensive security measures to prevent UI blocking and system damage:

```mermaid
graph TD
    SCRIPT[Python Script Input] --> SIZE_CHECK{"Size < 1MB?"}
    SIZE_CHECK -->|No| ERROR[Size Error]
    SIZE_CHECK -->|Yes| SANDBOX[Execution Sandbox]
    
    subgraph SANDBOX["Script Execution Sandbox"]
        STDOUT[Capture stdout]
        UI_HOOKS[Override UI Functions<br/>ask_yn → auto_yes_no<br/>ask_buttons → auto_buttons]
        BATCH[Enable Batch Mode<br/>Suppress Dialogs]
        TIMEOUT[10 Second Timeout<br/>signal.SIGALRM]
        GLOBALS[Safe Global Scope<br/>idaapi, idautils, idc]
    end
    
    SANDBOX --> EXEC[exec script]
    EXEC --> RESTORE[Restore Original Functions<br/>Cleanup State]
    RESTORE --> RESULT[Return Output + return_value]
```

The sandbox overrides multiple IDA UI functions to automatically respond to prompts, preventing scripts from blocking on user input dialogs.

Sources: [ida_remote_server.py:267-521](), [ida_remote_server.py:349-388](), [ida_remote_server.py:417-432]()

## Plugin Lifecycle

The plugin follows IDA's standard plugin lifecycle with automatic server startup:

```mermaid
stateDiagram-v2
    [*] --> Initializing : PLUGIN_ENTRY()
    Initializing --> Running : init() success
    Initializing --> Failed : init() failure
    
    state Running {
        [*] --> ServerStopped
        ServerStopped --> ServerStarted : AUTO_START=True or run()
        ServerStarted --> ServerStopped : stop() or term()
        
        state ServerStarted {
            [*] --> Listening
            Listening --> Processing : HTTP Request
            Processing --> Listening : Response Sent
        }
    }
    
    Running --> Terminated : term()
    Failed --> [*]
    Terminated --> [*]
```

The plugin uses these configuration constants:

- `DEFAULT_HOST = "127.0.0.1"`: Localhost-only access for security
- `DEFAULT_PORT = 9045`: Default HTTP port
- `AUTO_START = True`: Automatically start server on plugin load
- `PLUGIN_NAME = "IDA Pro Remote Control"`: Display name

Sources: [ida_remote_server.py:27-36](), [ida_remote_server.py:1317-1335](), [ida_remote_server.py:1387-1395]()

## Error Handling and Response Format

All API endpoints return JSON responses with consistent error handling:

```python
# Success Response Format
{
    "success": true,
    "count": 42,
    "data": [...],
    "output": "script output"  # for script execution
}

# Error Response Format  
{
    "error": "Error message",
    "traceback": "..."  # for debugging
}
```

The plugin implements comprehensive exception handling at multiple levels, with timeout protection and resource limits to prevent system instability.

Sources: [ida_remote_server.py:64-82](), [ida_remote_server.py:130-133](), [ida_remote_server.py:446-464]()

---

# Page: IDA Remote Client

# IDA Remote Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idaremoteclient.ts](idaremoteclient.ts)

</details>



## Purpose and Scope

The IDA Remote Client is a TypeScript SDK that provides type-safe communication with the IDA Pro Remote Control Plugin. It serves as the intermediate layer between the MCP Server and the IDA Pro plugin, translating high-level requests into HTTP API calls and providing structured responses with full TypeScript type definitions.

For information about the IDA Pro plugin that this client communicates with, see [IDA Pro Remote Control Plugin](#4.1). For the MCP Server that uses this client, see [MCP Server](#4.3).

## Architecture Overview

The IDA Remote Client operates as a stateless HTTP client, maintaining no persistent connection to the IDA Pro plugin. It communicates exclusively over localhost HTTP to ensure security while providing comprehensive access to IDA Pro's analysis capabilities.

**System Integration Diagram**
```mermaid
graph TB
    subgraph "Node.js Environment"
        MCP["MCP Server<br/>(index.ts)"]
        CLIENT["IDARemoteClient<br/>(idaremoteclient.ts)"]
    end
    
    subgraph "HTTP Layer"
        HTTP["HTTP/1.1<br/>localhost:9045"]
    end
    
    subgraph "IDA Pro Environment"
        PLUGIN["Remote Control Plugin<br/>(ida_remote_server.py)"]
        IDA["IDA Pro Process"]
    end
    
    MCP -->|"instantiates & calls"| CLIENT
    CLIENT -->|"fetch() requests"| HTTP
    HTTP -->|"forwards to"| PLUGIN
    PLUGIN -->|"executes in"| IDA
    
    CLIENT -.->|"timeout control"| TIMEOUT["AbortController<br/>30s default"]
    CLIENT -.->|"type safety"| TYPES["TypeScript Interfaces"]
```

Sources: [idaremoteclient.ts:255-268](), [idaremoteclient.ts:557-581](), [idaremoteclient.ts:589-617]()

## Core Components

### IDARemoteClient Class

The `IDARemoteClient` class serves as the primary interface for all communication with the IDA Pro plugin. It manages connection parameters, request timeouts, and HTTP communication.

**Client Configuration Structure**
```mermaid
graph TB
    subgraph "IDARemoteClient"
        CONSTRUCTOR["constructor(options)"]
        BASEURL["baseUrl: string"]
        TIMEOUT["timeout: number"]
    end
    
    subgraph "IDARemoteClientOptions"
        HOST["host?: string<br/>default: '127.0.0.1'"]
        PORT["port?: number<br/>default: 9045"]
        TIMEOUTOPT["timeout?: number<br/>default: 30000ms"]
    end
    
    CONSTRUCTOR -->|"processes"| HOST
    CONSTRUCTOR -->|"processes"| PORT  
    CONSTRUCTOR -->|"processes"| TIMEOUTOPT
    
    HOST -->|"sets"| BASEURL
    PORT -->|"sets"| BASEURL
    TIMEOUTOPT -->|"sets"| TIMEOUT
```

Sources: [idaremoteclient.ts:243-250](), [idaremoteclient.ts:255-268]()

### Type Definitions

The client provides comprehensive TypeScript interfaces for all API responses, ensuring type safety throughout the communication chain.

| Category | Interfaces | Purpose |
|----------|------------|---------|
| Basic Operations | `InfoResponse`, `ExecuteResponse`, `ErrorResponse` | Server info and script execution |
| String Operations | `StringInfo`, `StringsResponse` | Binary string analysis |
| Search Operations | `ImmediateSearchResult`, `TextSearchResult`, `ByteSequenceSearchResult`, `NameSearchResult` | Various search capabilities |
| Analysis Data | `FunctionInfo`, `ExportInfo`, `ImportInfo`, `XrefInfo` | Binary analysis results |
| Disassembly | `DisassemblyInstruction`, `DisassemblyResponse` | Instruction-level data |

Sources: [idaremoteclient.ts:8-238]()

## API Methods

### Information and Execution

The client provides methods for basic server interaction and Python script execution within IDA Pro.

**Core Information Methods**
```mermaid
graph LR
    subgraph "Information Methods"
        GETINFO["getInfo()"]
        EXECUTE["executeScript(script)"]
        EXECUTEPATH["executeScriptByPath(path)"]
    end
    
    subgraph "HTTP Endpoints"
        INFOEP["/api/info"]
        EXECUTEEP["/api/execute"]
        EXECUTEPATHEP["/api/executeByPath"]
    end
    
    subgraph "Response Types"
        INFORES["InfoResponse"]
        EXECRES["ExecuteResponse"]
    end
    
    GETINFO -->|"GET"| INFOEP
    EXECUTE -->|"POST"| EXECUTEEP
    EXECUTEPATH -->|"POST"| EXECUTEPATHEP
    
    INFOEP -->|"returns"| INFORES
    EXECUTEEP -->|"returns"| EXECRES
    EXECUTEPATHEP -->|"returns"| EXECRES
```

Sources: [idaremoteclient.ts:274-296]()

### Search Operations

The client provides multiple search capabilities for different types of binary analysis tasks.

| Method | Parameters | Purpose |
|--------|------------|---------|
| `searchForImmediateValue()` | value, radix, start/end addresses | Find immediate values in instructions |
| `searchForText()` | text, case sensitivity, address range | Locate text strings |
| `searchForByteSequence()` | byte pattern, address range | Find specific byte sequences |
| `searchInNames()` | pattern, case sensitivity, type filter | Search symbol names |

Sources: [idaremoteclient.ts:336-463]()

### Data Retrieval

Core methods for extracting structured data from the IDA Pro database.

**Data Retrieval Method Mapping**
```mermaid
graph TB
    subgraph "Client Methods"
        GETSTRINGS["getStrings()"]
        GETFUNCTIONS["getFunctions()"]
        GETEXPORTS["getExports()"]
        GETIMPORTS["getImports()"]
    end
    
    subgraph "API Endpoints"
        STRINGSEP["/api/strings"]
        FUNCTIONSEP["/api/functions"]
        EXPORTSEP["/api/exports"]
        IMPORTSEP["/api/imports"]
    end
    
    subgraph "Response Types"
        STRINGSRES["StringsResponse"]
        FUNCTIONSRES["FunctionsResponse"]
        EXPORTSRES["ExportsResponse"]
        IMPORTSRES["ImportsResponse"]
    end
    
    GETSTRINGS -->|"GET"| STRINGSEP
    GETFUNCTIONS -->|"GET"| FUNCTIONSEP
    GETEXPORTS -->|"GET"| EXPORTSEP
    GETIMPORTS -->|"GET"| IMPORTSEP
    
    STRINGSEP --> STRINGSRES
    FUNCTIONSEP --> FUNCTIONSRES
    EXPORTSEP --> EXPORTSRES
    IMPORTSEP --> IMPORTSRES
```

Sources: [idaremoteclient.ts:302-327]()

### Cross-References and Disassembly

Advanced analysis methods for understanding code relationships and instruction details.

| Method | Purpose | Options |
|--------|---------|---------|
| `getXrefsTo(address)` | Find references pointing to an address | type filter (code/data/all) |
| `getXrefsFrom(address)` | Find references originating from an address | type filter (code/data/all) |
| `getDisassembly(start)` | Get disassembled instructions | end address or count limit |

Sources: [idaremoteclient.ts:472-550]()

## Configuration and Options

The client accepts configuration through the `IDARemoteClientOptions` interface, providing flexibility for different deployment scenarios.

**Configuration Parameters**
```mermaid
graph TB
    subgraph "Default Configuration"
        DEFHOST["host: '127.0.0.1'"]
        DEFPORT["port: 9045"]
        DEFTIMEOUT["timeout: 30000ms"]
    end
    
    subgraph "Security Constraints"
        LOCALHOST["Localhost Only<br/>Security Boundary"]
        NOAUTH["No Authentication<br/>Relies on Network Isolation"]
    end
    
    subgraph "Runtime Behavior"
        BASEURL["baseUrl Construction<br/>http://{host}:{port}/api"]
        TIMEOUT_CTRL["AbortController<br/>Request Cancellation"]
    end
    
    DEFHOST -->|"enforces"| LOCALHOST
    DEFPORT -->|"standard port"| LOCALHOST
    DEFTIMEOUT -->|"configures"| TIMEOUT_CTRL
    
    DEFHOST -->|"builds"| BASEURL
    DEFPORT -->|"builds"| BASEURL
```

Sources: [idaremoteclient.ts:243-268]()

## Error Handling

The client implements comprehensive error handling with timeout support and structured error responses.

**Error Handling Flow**
```mermaid
graph TB
    subgraph "Request Lifecycle"
        START["Request Start"]
        CONTROLLER["AbortController.signal"]
        FETCH["fetch() call"]
        TIMEOUT["setTimeout() callback"]
    end
    
    subgraph "Error Conditions"
        TIMEOUTERR["Request Timeout<br/>AbortError"]
        HTTPERR["HTTP Error<br/>!response.ok"]
        NETWORKERR["Network Error<br/>Connection Failed"]
    end
    
    subgraph "Error Processing"
        ERRORRES["ErrorResponse.error"]
        CUSTOMMSG["Custom Error Message"]
        THROW["throw Error()"]
    end
    
    START --> CONTROLLER
    START --> TIMEOUT
    CONTROLLER --> FETCH
    
    TIMEOUT -->|"after timeout ms"| TIMEOUTERR
    FETCH -->|"HTTP >= 400"| HTTPERR
    FETCH -->|"network failure"| NETWORKERR
    
    TIMEOUTERR --> CUSTOMMSG
    HTTPERR --> ERRORRES
    NETWORKERR --> CUSTOMMSG
    
    CUSTOMMSG --> THROW
    ERRORRES --> THROW
```

Sources: [idaremoteclient.ts:558-580](), [idaremoteclient.ts:590-616]()

## Request Flow

The client uses a standardized request pattern for both GET and POST operations, with consistent timeout handling and response processing.

**HTTP Request Pattern**
```mermaid
sequenceDiagram
    participant Client as "IDARemoteClient"
    participant Controller as "AbortController"
    participant Fetch as "fetch() API"
    participant Plugin as "IDA Plugin Server"
    
    Client->>Controller: new AbortController()
    Client->>Client: setTimeout(abort, timeout)
    Client->>Fetch: fetch(url, {signal})
    Fetch->>Plugin: HTTP Request
    
    alt Success Response
        Plugin-->>Fetch: HTTP 200 + JSON
        Fetch-->>Client: Response object
        Client->>Client: clearTimeout()
        Client->>Client: response.json()
    else HTTP Error
        Plugin-->>Fetch: HTTP 4xx/5xx + ErrorResponse
        Fetch-->>Client: Error response
        Client->>Client: throw Error(errorData.error)
    else Timeout
        Controller->>Fetch: AbortSignal
        Fetch-->>Client: AbortError
        Client->>Client: throw Error("timeout message")
    end
```

Sources: [idaremoteclient.ts:557-581](), [idaremoteclient.ts:589-617]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.ts](index.ts)

</details>



This document covers the Model Context Protocol (MCP) server implementation that provides AI assistants with access to IDA Pro reverse engineering capabilities. The MCP Server acts as the primary interface layer, translating standardized MCP tool requests into appropriate calls to either the IDA Remote Client or directly to MongoDB for optimized string searches.

For information about the underlying IDA Pro integration, see [IDA Pro Remote Control Plugin](#4.1). For details about the HTTP client communication layer, see [IDA Remote Client](#4.2).

## Overview

The MCP Server is implemented in the `IdaServer` class in [index.ts:174-867]() and serves as the main entry point for AI assistant interactions. It exposes a comprehensive set of tools that enable reverse engineering tasks through the standardized MCP protocol, handling request validation, routing, and response formatting.

### Core Architecture

```mermaid
graph TB
    subgraph "MCP Protocol Layer"
        AI["AI Assistant"]
        McpReq["MCP Tool Requests"]
        McpResp["MCP Tool Responses"]
    end
    
    subgraph "IdaServer Class (index.ts)"
        Server["Server<br/>(MCP SDK)"]
        ToolHandlers["Tool Request Handlers<br/>lines 422-858"]
        Validation["Request Validation<br/>lines 89-172"]
    end
    
    subgraph "Backend Services"
        IDAClient["IDARemoteClient<br/>ida instance"]
        MongoDB["MongoDB<br/>strings database"]
    end
    
    AI --> McpReq
    McpReq --> Server
    Server --> ToolHandlers
    ToolHandlers --> Validation
    
    ToolHandlers --> IDAClient
    ToolHandlers --> MongoDB
    
    IDAClient --> ToolHandlers
    MongoDB --> ToolHandlers
    
    ToolHandlers --> Server
    Server --> McpResp
    McpResp --> AI
```

Sources: [index.ts:1-870]()

## Tool Interface Definitions

The MCP Server exposes 11 distinct tools, each with typed interfaces and JSON schemas for request validation. These tools provide comprehensive access to IDA Pro's analysis capabilities.

### Tool Categories

| Category | Tools | Purpose |
|----------|-------|---------|
| Script Execution | `run_ida_command`, `run_ida_command_filebased` | Execute IDAPython scripts |
| Search Operations | `search_immediate_value`, `search_text`, `search_byte_sequence`, `search_in_names` | Find specific data patterns |
| Analysis Retrieval | `get_functions`, `get_exports`, `get_strings` | Extract structural information |
| Cross-Reference Analysis | `get_xrefs_to`, `get_xrefs_from` | Analyze code relationships |
| Disassembly | `get_disassembly` | Retrieve disassembled code |

### Interface Type System

```mermaid
graph LR
    subgraph "TypeScript Interfaces"
        RunIdaDirectCommandArgs["RunIdaDirectCommandArgs<br/>script: string"]
        SearchImmediateValueArgs["SearchImmediateValueArgs<br/>value: string|number<br/>radix?: number"]
        SearchTextArgs["SearchTextArgs<br/>text: string<br/>caseSensitive?: boolean"]
        GetDisassemblyArgs["GetDisassemblyArgs<br/>startAddress: string|number<br/>endAddress?: string|number"]
        GetXrefsToArgs["GetXrefsToArgs<br/>address: string|number<br/>type?: string"]
    end
    
    subgraph "Validation Functions"
        isValidRunIdaArgs["isValidRunIdaArgs()<br/>lines 89-95"]
        isValidSearchImmediateValueArgs["isValidSearchImmediateValueArgs()<br/>lines 97-103"]
        isValidSearchTextArgs["isValidSearchTextArgs()<br/>lines 105-111"]
        isValidGetDisassemblyArgs["isValidGetDisassemblyArgs()<br/>lines 121-127"]
        isValidGetXrefsToArgs["isValidGetXrefsToArgs()<br/>lines 137-143"]
    end
    
    RunIdaDirectCommandArgs --> isValidRunIdaArgs
    SearchImmediateValueArgs --> isValidSearchImmediateValueArgs
    SearchTextArgs --> isValidSearchTextArgs
    GetDisassemblyArgs --> isValidGetDisassemblyArgs
    GetXrefsToArgs --> isValidGetXrefsToArgs
```

Sources: [index.ts:27-88](), [index.ts:89-172]()

## Request Handling Architecture

The MCP Server implements a centralized request handler using a switch statement that routes tool requests to appropriate processing logic. Each tool follows a consistent pattern of validation, execution, and response formatting.

### Tool Request Flow

```mermaid
sequenceDiagram
    participant Client as "AI Assistant"
    participant Handler as "CallToolRequestSchema Handler<br/>lines 422-858"
    participant Validator as "Request Validators<br/>isValid*Args functions"
    participant Backend as "IDARemoteClient | MongoDB"
    
    Client->>+Handler: "Tool Request (MCP)"
    Handler->>Handler: "switch(request.params.name)"
    
    alt "Validation Phase"
        Handler->>+Validator: "isValid*Args(request.params.arguments)"
        Validator-->>-Handler: "boolean | McpError"
    end
    
    alt "Execution Phase"
        Handler->>+Backend: "ida.method() | db.collection.find()"
        Backend-->>-Handler: "Result | Error"
    end
    
    alt "Response Formatting"
        Handler->>Handler: "Format as MCP Content"
        Handler-->>-Client: "MCP Tool Response"
    end
```

Sources: [index.ts:422-858]()

### Tool-to-Method Mapping

```mermaid
graph TB
    subgraph "MCP Tools"
        RunIdaCommand["run_ida_command"]
        SearchImmediate["search_immediate_value"]
        SearchText["search_text"]
        SearchBytes["search_byte_sequence"]
        GetDisasm["get_disassembly"]
        GetFunctions["get_functions"]
        GetExports["get_exports"]
        GetStrings["get_strings"]
        SearchNames["search_in_names"]
        GetXrefsTo["get_xrefs_to"]
        GetXrefsFrom["get_xrefs_from"]
    end
    
    subgraph "Backend Methods"
        ExecuteScript["ida.executeScript()"]
        SearchImmediateValue["ida.searchForImmediateValue()"]
        MongoFind["collection.find({TEXT: newRegex})"]
        SearchByteSequence["ida.searchForByteSequence()"]
        GetDisassembly["ida.getDisassembly()"]
        GetFunctionsList["ida.getFunctions()"]
        GetExportsList["ida.getExports()"]
        GetStringsList["ida.getStrings()"]
        SearchInNames["ida.searchInNames()"]
        GetXrefsToAddr["ida.getXrefsTo()"]
        GetXrefsFromAddr["ida.getXrefsFrom()"]
    end
    
    RunIdaCommand --> ExecuteScript
    SearchImmediate --> SearchImmediateValue
    SearchText --> MongoFind
    SearchBytes --> SearchByteSequence
    GetDisasm --> GetDisassembly
    GetFunctions --> GetFunctionsList
    GetExports --> GetExportsList
    GetStrings --> GetStringsList
    SearchNames --> SearchInNames
    GetXrefsTo --> GetXrefsToAddr
    GetXrefsFrom --> GetXrefsFromAddr
```

Sources: [index.ts:425-471](), [index.ts:472-508](), [index.ts:510-564](), [index.ts:565-600](), [index.ts:602-645](), [index.ts:647-677](), [index.ts:679-709](), [index.ts:711-741](), [index.ts:743-778](), [index.ts:780-814](), [index.ts:816-850]()

## Integration Points

The MCP Server integrates with two primary backend services, each serving different purposes in the reverse engineering workflow.

### IDARemoteClient Integration

Most tools delegate to the `IDARemoteClient` instance created at [index.ts:16](). This client handles HTTP communication with the IDA Pro plugin and provides typed method interfaces.

```typescript
const ida = new IDARemoteClient();
```

### MongoDB String Search Optimization

The `search_text` tool implements a special optimization by bypassing the IDA Remote Client and querying MongoDB directly for string searches:

```mermaid
graph LR
    subgraph "String Search Architecture"
        SearchTextTool["search_text tool<br/>lines 510-564"]
        MongoClient["MongoClient<br/>lines 18-24"]
        StringsDB["strings database<br/>strings collection"]
        RegexSearch["new RegExp(text, 'i')<br/>line 531"]
    end
    
    SearchTextTool --> MongoClient
    MongoClient --> StringsDB
    SearchTextTool --> RegexSearch
    RegexSearch --> StringsDB
```

Sources: [index.ts:18-24](), [index.ts:528-543]()

## Error Handling and Server Lifecycle

The MCP Server implements comprehensive error handling and proper lifecycle management for reliable operation.

### Error Handling Strategy

| Error Type | Handling Approach | Implementation |
|------------|------------------|----------------|
| Invalid Parameters | `McpError` with `ErrorCode.InvalidParams` | Validation functions [index.ts:89-172]() |
| Backend Errors | Wrapped in MCP error response | Try-catch blocks in each tool handler |
| Unknown Tools | `McpError` with `ErrorCode.MethodNotFound` | Default case [index.ts:852-856]() |
| Server Errors | Console error logging | Error handler [index.ts:194]() |

### Server Lifecycle Management

```mermaid
graph TB
    subgraph "Server Initialization"
        Constructor["IdaServer constructor<br/>lines 177-199"]
        SetupHandlers["setupToolHandlers()<br/>lines 201-859"]
        ServerConfig["MCP Server config<br/>name: 'ida-pro-server'<br/>version: '1.0.0'"]
    end
    
    subgraph "Runtime"
        StdioTransport["StdioServerTransport<br/>line 863"]
        ServerConnect["server.connect(transport)<br/>line 864"]
        ErrorHandler["server.onerror handler<br/>line 194"]
    end
    
    subgraph "Shutdown"
        SigintHandler["SIGINT handler<br/>lines 195-198"]
        ServerClose["server.close()<br/>line 196"]
        ProcessExit["process.exit(0)<br/>line 197"]
    end
    
    Constructor --> SetupHandlers
    Constructor --> ServerConfig
    SetupHandlers --> StdioTransport
    StdioTransport --> ServerConnect
    ServerConnect --> ErrorHandler
    ErrorHandler --> SigintHandler
    SigintHandler --> ServerClose
    ServerClose --> ProcessExit
```

Sources: [index.ts:177-199](), [index.ts:861-866](), [index.ts:869-870]()

The server runs as a stdio-based MCP server, making it suitable for integration with AI assistant frameworks that communicate over standard input/output streams. The `run()` method [index.ts:861-866]() establishes the transport connection and starts the server process.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides information for developers wanting to build, modify, or contribute to the IDA Pro MCP Server system. It covers the build process, project structure, dependencies, and development workflow for the Node.js/TypeScript components of the system.

For information about the IDA Pro plugin component, see [IDA Pro Remote Control Plugin](#4.1). For overall system architecture, see [Architecture](#3).

## Prerequisites and Dependencies

The development environment requires Node.js 18+ and supports ES2022 module syntax. The project uses TypeScript for type safety and modern JavaScript features.

### Core Dependencies

The system relies on several key runtime dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `@modelcontextprotocol/sdk` | * | MCP protocol implementation |
| `mongodb` | ^6.15.0 | Database connectivity for string storage |
| `diff` | ^5.1.0 | Code comparison utilities |
| `glob` | ^10.3.10 | File pattern matching |
| `minimatch` | ^10.0.1 | Pattern matching utilities |
| `zod-to-json-schema` | ^3.23.5 | Schema validation |

### Development Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `typescript` | ^5.3.3 | TypeScript compiler |
| `@types/node` | ^22 | Node.js type definitions |
| `@types/diff` | ^5.0.9 | Type definitions for diff |
| `@types/minimatch` | ^5.1.2 | Type definitions for minimatch |
| `shx` | ^0.3.4 | Cross-platform shell commands |

**Dependency Analysis**
```mermaid
graph TB
    subgraph "Runtime Core"
        MCP["@modelcontextprotocol/sdk"]
        MONGO["mongodb"]
        DIFF["diff"]
    end
    
    subgraph "Utility Libraries"
        GLOB["glob"]
        MATCH["minimatch"]
        ZOD["zod-to-json-schema"]
    end
    
    subgraph "Build Tools"
        TSC["typescript"]
        SHX["shx"]
    end
    
    subgraph "Type Definitions"
        NODE_TYPES["@types/node"]
        DIFF_TYPES["@types/diff"]
        MATCH_TYPES["@types/minimatch"]
    end
    
    MCP --> |"Protocol Communication"| APP[ida-server]
    MONGO --> |"String Database"| APP
    DIFF --> |"Code Analysis"| APP
    GLOB --> |"File Operations"| APP
    MATCH --> |"Pattern Matching"| APP
    ZOD --> |"Schema Validation"| APP
    
    TSC --> |"Compilation"| BUILD[Build Process]
    SHX --> |"Cross-platform Scripts"| BUILD
    
    NODE_TYPES --> TSC
    DIFF_TYPES --> TSC
    MATCH_TYPES --> TSC
```

Sources: [package.json:8-28]()

## Project Structure

The project follows a standard TypeScript Node.js structure with clear separation between source code, build artifacts, and configuration.

### Directory Layout

```
ida-server/
├── src/                    # TypeScript source files
├── dist/                   # Compiled JavaScript output
├── node_modules/           # Dependencies
├── package.json            # Project configuration
├── package-lock.json       # Dependency lockfile
├── tsconfig.json          # TypeScript configuration
├── .gitignore             # Git ignore rules
└── LICENSE                # MIT license
```

**File Organization**
```mermaid
graph LR
    subgraph "Source Files"
        SRC["src/"]
        INDEX["src/index.ts"]
        CLIENT["src/idaremoteclient.ts"]
    end
    
    subgraph "Build Output"
        DIST["dist/"]
        INDEX_JS["dist/index.js"]
        CLIENT_JS["dist/idaremoteclient.js"]
    end
    
    subgraph "Configuration"
        PKG["package.json"]
        TS_CONFIG["tsconfig.json"]
        LOCK["package-lock.json"]
    end
    
    subgraph "Build Process"
        TSC_CMD["tsc"]
        CHMOD["shx chmod +x"]
    end
    
    INDEX --> |"tsc compiles"| INDEX_JS
    CLIENT --> |"tsc compiles"| CLIENT_JS
    TS_CONFIG --> |"configures"| TSC_CMD
    PKG --> |"defines scripts"| TSC_CMD
    
    INDEX_JS --> |"make executable"| CHMOD
    CLIENT_JS --> |"make executable"| CHMOD
```

Sources: [package.json:16-18](), [tsconfig.json:11-12](), [.gitignore:1-4]()

## Build Process

The build process transforms TypeScript source files into executable JavaScript modules with proper permissions.

### Build Configuration

The TypeScript compiler is configured for modern Node.js environments:

| Setting | Value | Purpose |
|---------|-------|---------|
| `target` | ES2022 | Modern JavaScript features |
| `module` | Node16 | Node.js ESM support |
| `moduleResolution` | Node16 | Node.js module resolution |
| `outDir` | ./dist | Compiled output directory |
| `rootDir` | . | Source root directory |

### Build Pipeline

**Build Command Flow**
```mermaid
sequenceDiagram
    participant DEV as Developer
    participant NPM as npm run build
    participant TSC as TypeScript Compiler
    participant SHX as shx chmod
    participant DIST as dist/ directory
    
    DEV->>NPM: "npm run build"
    NPM->>TSC: "tsc"
    
    Note over TSC: Reads tsconfig.json<br/>target: ES2022<br/>module: Node16
    
    TSC->>TSC: Compile src/**/*.ts
    TSC->>DIST: Generate .js files
    
    NPM->>SHX: "shx chmod +x dist/*.js"
    SHX->>DIST: Set executable permissions
    
    Note over DIST: Ready for execution
```

### Build Command

The build process is defined in a single npm script:

```json
"scripts": {
  "build": "tsc && shx chmod +x dist/*.js"
}
```

This command:
1. Runs `tsc` to compile TypeScript files from `src/` to `dist/`
2. Uses `shx chmod +x` to make all generated JavaScript files executable

Sources: [package.json:19-21](), [tsconfig.json:2-12]()

## Development Workflow

### Local Development Setup

1. **Install Dependencies**
   ```bash
   npm install
   ```

2. **Build the Project**
   ```bash
   npm run build
   ```

3. **Development Files**
   - Main MCP server: `src/index.ts`
   - IDA client: `src/idaremoteclient.ts`
   - Build output: `dist/`

### Module System

The project uses ES modules (`"type": "module"`) with Node16 module resolution for modern JavaScript compatibility.

**Module Configuration**
```mermaid
graph TB
    subgraph "Package Configuration"
        TYPE["type: module"]
        PKG_JSON["package.json"]
    end
    
    subgraph "TypeScript Config"
        MODULE["module: Node16"]
        RESOLUTION["moduleResolution: Node16"]
        TARGET["target: ES2022"]
    end
    
    subgraph "Source Files"
        INDEX_TS["src/index.ts"]
        CLIENT_TS["src/idaremoteclient.ts"]
    end
    
    subgraph "Build Output"
        INDEX_ESM["dist/index.js (ESM)"]
        CLIENT_ESM["dist/idaremoteclient.js (ESM)"]
    end
    
    TYPE --> |"enables"| INDEX_ESM
    TYPE --> |"enables"| CLIENT_ESM
    MODULE --> |"configures"| INDEX_ESM
    RESOLUTION --> |"configures"| CLIENT_ESM
    
    INDEX_TS --> |"compiles to"| INDEX_ESM
    CLIENT_TS --> |"compiles to"| CLIENT_ESM
```

Sources: [package.json:4](), [tsconfig.json:4-5]()

## Configuration

### TypeScript Configuration

The `tsconfig.json` provides strict type checking and modern JavaScript output:

| Configuration | Setting | Impact |
|---------------|---------|---------|
| `strict` | true | Full type safety |
| `esModuleInterop` | true | CommonJS compatibility |
| `skipLibCheck` | true | Faster builds |
| `forceConsistentCasingInFileNames` | true | Cross-platform compatibility |
| `resolveJsonModule` | true | JSON import support |

### File Inclusion Rules

The TypeScript compiler processes:
- All files in `src/**/*`
- All `.ts` files in the root directory
- Excludes `node_modules`

**Compilation Scope**
```mermaid
graph LR
    subgraph "Included Files"
        SRC_ALL["src/**/*"]
        ROOT_TS["./**/*.ts"]
        TEST_CJS["test.cjs"]
    end
    
    subgraph "Excluded Files"
        NODE_MODS["node_modules"]
    end
    
    subgraph "TypeScript Compiler"
        TSC["tsc"]
    end
    
    SRC_ALL --> TSC
    ROOT_TS --> TSC
    TEST_CJS --> TSC
    
    NODE_MODS -.-> |"excluded"| TSC
    
    TSC --> |"outputs to"| DIST_OUT["dist/"]
```

### Git Configuration

The project excludes build artifacts and dependencies from version control:

- `node_modules/` - Dependencies
- `dist/` - Build output
- `logs/` - Runtime logs

Sources: [tsconfig.json:2-20](), [.gitignore:1-4]()