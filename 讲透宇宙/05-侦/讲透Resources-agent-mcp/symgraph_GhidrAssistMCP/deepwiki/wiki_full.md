# Page: GhidrAssistMCP Overview

# GhidrAssistMCP Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Module.manifest](Module.manifest)
- [README.md](README.md)
- [extension.properties](extension.properties)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java](src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java)
- [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java](src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java)

</details>



GhidrAssistMCP is a Ghidra extension that implements a **Model Context Protocol (MCP)** server [README.md:11-11](). It bridges the gap between Ghidra's reverse engineering platform and AI-powered analysis tools, allowing external assistants to interact with Ghidra's analysis capabilities through a standardized API [README.md:5-7]().

The system is designed to support both interactive GUI-based workflows and automated headless analysis, providing over 35 built-in tools for binary inspection, function analysis, and program modification [README.md:13-13]().

## Key Capabilities

*   **Standardized Connectivity**: Implements the official MCP SDK with support for both SSE (Server-Sent Events) and Streamable HTTP transports [README.md:11-12]().
*   **Context Awareness**: Automatically tracks active windows, programs, and cursor locations to provide "context hints" to AI clients [README.md:19-20]().
*   **Multi-Program Support**: Allows clients to query and modify multiple open binaries simultaneously using the `program_name` parameter [README.md:18-18]().
*   **Performance Optimization**: Features an intelligent result caching system (`McpCache`) and an asynchronous task manager (`McpTaskManager`) for long-running operations [README.md:16-17]().
*   **Comprehensive Toolset**: Includes tools for decompiler/disassembly retrieval, cross-reference analysis, structure manipulation, and symbol renaming [README.md:108-171]().

## High-Level Architecture

GhidrAssistMCP follows a layered architecture that separates Ghidra's internal event system from the MCP transport layer. 

### Logical System Flow
The following diagram illustrates how a request from a "Natural Language Space" (an AI Client) moves into the "Code Entity Space" (Ghidra's internal objects).

**System Request Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (AI Client)"
        A["AI Assistant / MCP Client"]
    end

    subgraph "GhidrAssistMCP Transport Layer"
        B["GhidrAssistMCPServer (Jetty)"]
        C["SSE / HTTP Servlets"]
    end

    subgraph "Core Orchestration (Code Entity Space)"
        D["GhidrAssistMCPBackend"]
        E["McpTool Implementation (e.g., GetCodeTool)"]
        F["McpTaskManager"]
        G["McpCache"]
    end

    subgraph "Ghidra Core"
        H["Program (Listing/DataTypeManager)"]
        I["Decompiler / Disassembler"]
    end

    A -->|"JSON-RPC (Tool Call)"| B
    B --> C
    C -->|"dispatch"| D
    D -->|"check"| G
    D -->|"execute"| E
    D -.->|"async dispatch"| F
    E -->|"query/modify"| H
    E -->|"request"| I
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:73-146](), [README.md:5-23]()

## Major Subsystems

### Integration & Coordination
The system is managed by a singleton coordinator, `GhidrAssistMCPManager`, which tracks active `CodeBrowser` windows and handles the lifecycle of the MCP server [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:71-72](). Individual Ghidra windows are integrated via the `GhidrAssistMCPPlugin` layer.

For details on the plugin lifecycle and manager coordination, see **Core Architecture (Section 2)**.

### Tool Orchestration
The `GhidrAssistMCPBackend` acts as the central registry for all capabilities. It manages:
*   **Tools**: Functional units like `GetCodeTool` [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:124-124]() or `StructTool` [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:121-121]().
*   **Resources**: Static data providers such as `ProgramInfoResource` [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:91-91]().
*   **Prompts**: Pre-built analysis workflows like `IdentifyVulnerabilityPrompt` [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:95-95]().

### Transport Layer
The `GhidrAssistMCPServer` uses an embedded Jetty instance to expose the MCP API. It supports two primary transport mechanisms to ensure compatibility with various AI clients.

For details on connecting your client, see [Connecting an MCP Client (#1.2)]().

## Data & Entity Mapping
This diagram shows how internal code entities map to the concepts exposed to the AI via the MCP protocol.

**Entity Mapping Diagram**
```mermaid
classDiagram
    class AI_Client_View {
        +tool: get_code
        +tool: struct
        +resource: ghidra://program/info
    }

    class GhidrAssistMCPBackend {
        +Map tools
        +McpCache cache
        +McpTaskManager taskManager
    }

    class McpTool_Entities {
        +GetCodeTool
        +StructTool
        +RenameSymbolTool
    }

    class Ghidra_Internal_Entities {
        +Program currentProgram
        +DataTypeManager dtm
        +Function function
    }

    AI_Client_View --> GhidrAssistMCPBackend : "MCP JSON-RPC"
    GhidrAssistMCPBackend --> McpTool_Entities : "Delegates to"
    McpTool_Entities --> Ghidra_Internal_Entities : "Interacts with"
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:75-83](), [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:86-118]()

## Next Steps

*   To install the extension and start the server, see [Getting Started & Installation (#1.1)]().
*   To learn how to point your AI assistant (like Claude Desktop or GhidrAssist) at the server, see [Connecting an MCP Client (#1.2)]().
*   For a deep dive into the internal components, see **Core Architecture (Section 2)**.

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [build.gradle](build.gradle)
- [extension.properties](extension.properties)
- [ghidra_scripts/GAMCPStartServerScript.java](ghidra_scripts/GAMCPStartServerScript.java)
- [ghidra_scripts/README.txt](ghidra_scripts/README.txt)

</details>



This page provides a technical guide for building, installing, and configuring the GhidrAssistMCP extension. It covers the Gradle-based build system, environment variable requirements, OS-specific installation paths, and the initial setup process within Ghidra.

## Build Environment Requirements

GhidrAssistMCP is built using Gradle and requires a valid Ghidra installation to provide the necessary SDK libraries and build scripts.

### Essential Environment Variables
The build system relies on `GHIDRA_INSTALL_DIR` to locate the Ghidra core and the `buildExtension.gradle` logic provided by the Ghidra distribution [build.gradle:20-38]().

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `GHIDRA_INSTALL_DIR` | Absolute path to the Ghidra installation folder. | `/home/user/ghidra_11.x_PUBLIC` |
| `GHIDRA_USER_EXTENSIONS_DIR` | (Optional) Path where the extension is extracted for the current user. | OS-specific (see below) |
| `GHIDRA_EXTENSIONS_DROP_DIR` | (Optional) Path where the `.zip` is copied for Ghidra's internal manager. | `<GHIDRA_INSTALL_DIR>/Extensions/Ghidra` |

**Sources:** [build.gradle:6-18](), [build.gradle:21-31](), [build.gradle:78-86](), [build.gradle:117-127]()

---

## Build and Installation Tasks

The project uses a standard Ghidra extension structure with additional convenience tasks for local development.

### Gradle Task Workflow

The following diagram illustrates the flow from source code to an installed Ghidra extension.

**Extension Build and Deployment Flow**
```mermaid
graph TD
    subgraph "Build_Process" [Build Process]
        A["gradle buildExtension"] --> B["dist/GhidrAssistMCP.zip"]
    end

    subgraph "Installation_Tasks" [Installation Tasks]
        B --> C["copyExtensionZip"]
        B --> D["extractExtension"]
        
        C --> E["ghidraInstallExtensionsZipDir"]
        D --> F["ghidraUserExtensionsDir"]
        
        G["gradle installExtension"] --> C
        G --> D
    end

    subgraph "Cleanup_Tasks" [Cleanup Tasks]
        H["gradle uninstallExtension"] --> I["cleanExtractedExtension"]
        H --> J["cleanCopiedExtensionZips"]
    end
```
**Sources:** [build.gradle:33-38](), [build.gradle:146-178]()

### Task Reference
*   `buildExtension`: Standard Ghidra task that compiles Java code and packages resources into a `.zip` file in the `dist/` directory [build.gradle:64]().
*   `copyExtensionZip`: Copies the built zip to the Ghidra installation's extension "drop" folder [build.gradle:146-154]().
*   `extractExtension`: Unzips the extension directly into the user's Ghidra configuration directory, making it available upon the next Ghidra restart [build.gradle:156-166]().
*   `installExtension`: A composite task that runs both `copyExtensionZip` and `extractExtension` [build.gradle:168-172]().
*   `uninstallExtension`: Removes both the zip file and the extracted folder from the system [build.gradle:174-178]().

---

## OS-Specific Installation Paths

When using the `installExtension` task, the plugin determines the target directory based on the host operating system and the Ghidra version strings (`DISTRO_PREFIX` and `RELEASE_NAME`) [build.gradle:88-105]().

| OS | Target Path |
| :--- | :--- |
| **Windows** | `%APPDATA%\ghidra\ghidra_<version>\Extensions\GhidrAssistMCP` |
| **macOS** | `~/Library/ghidra/ghidra_<version>/Extensions/GhidrAssistMCP` |
| **Linux** | `~/.config/ghidra/ghidra_<version>/Extensions/GhidrAssistMCP` |

**Sources:** [build.gradle:88-105]()

---

## First-Run Setup

Once the extension is installed, it must be enabled within the Ghidra tool.

### Enabling the Plugin
1.  Launch Ghidra and open a tool (e.g., CodeBrowser).
2.  Navigate to `File` -> `Configure...`.
3.  Under the `Experimental` (or `GhidrAssistMCP`) category, check the box for `GhidrAssistMCPPlugin`.
4.  The plugin will initialize the `GhidrAssistMCPManager` and start the embedded Jetty server on the default port (typically 8080) [build.gradle:49-51]().

### Headless Server Setup
For server-side or CI/CD environments, the extension provides a script to run the MCP server without the Ghidra GUI.

*   **Script:** `GAMCPStartServerScript.java` [ghidra_scripts/GAMCPStartServerScript.java:1-4]()
*   **Usage:** This script can be invoked via Ghidra's `analyzeHeadless` utility. It delegates to the `ghidrassistmcp.scripts.GAMCPStartServerScript` class within the compiled extension.

### Dependencies
The extension bundles several critical libraries required for the Model Context Protocol (MCP) and transport layer:
*   `io.modelcontextprotocol.sdk:mcp:0.17.1`: Core MCP protocol implementation [build.gradle:47]().
*   `org.eclipse.jetty:jetty-server:11.0.20`: Embedded HTTP/Servlet container [build.gradle:50-51]().
*   `com.fasterxml.jackson.core:jackson-databind:2.18.3`: JSON serialization for MCP messages [build.gradle:54-56]().

**Sources:** [build.gradle:45-57](), [ghidra_scripts/GAMCPStartServerScript.java:1-4]()

---

# Page: Connecting an MCP Client

# Connecting an MCP Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java](src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java)
- [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java](src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java)

</details>



This page describes how to connect an AI assistant or Model Context Protocol (MCP) client to the GhidrAssistMCP server. It covers the available transport mechanisms, the network configuration, and the data flow between the client and the Ghidra backend.

## Transport Mechanisms

GhidrAssistMCP implements two distinct HTTP-based transport mechanisms to ensure compatibility with a wide range of MCP clients [README.md:12](). Both transports are served by an embedded Jetty server [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:39-60]().

### 1. Server-Sent Events (SSE)
The SSE transport is the standard for web-based and many desktop MCP clients. It uses a persistent connection for server-to-client notifications and a separate POST endpoint for client-to-server messages [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:81-86]().

*   **Connection URL**: `http://<host>:<port>/sse`
*   **Message URL**: `http://<host>:<port>/message`

### 2. Streamable HTTP
The Streamable HTTP transport provides a bidirectional streaming interface over a single endpoint [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:88-93]().

*   **Endpoint**: `http://<host>:<port>/mcp/`

### Connection Architecture

The following diagram illustrates the relationship between the external MCP Client, the `GhidrAssistMCPServer` transport layer, and the `GhidrAssistMCPBackend`.

**MCP Transport and Routing**
```mermaid
graph TD
    subgraph "External Space"
        Client["MCP Client (e.g. Claude Desktop, GhidrAssist)"]
    end

    subgraph "GhidrAssistMCPServer (Jetty)"
        SSE["/sse (HttpServletSseServerTransportProvider)"]
        MSG["/message (POST)"]
        Stream["/mcp/* (HttpServletStreamableServerTransportProvider)"]
    end

    subgraph "Logic Layer"
        Backend["GhidrAssistMCPBackend"]
        Tools["McpTool Registry"]
        Resources["McpResourceRegistry"]
    end

    Client -- "GET (EventSource)" --> SSE
    Client -- "POST (JSON)" --> MSG
    Client -- "POST (Stream)" --> Stream
    
    SSE --> Backend
    MSG --> Backend
    Stream --> Backend
    
    Backend --> Tools
    Backend --> Resources
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:73-152](), [README.md:11-12]()

---

## Configuration Settings

The server's network behavior is configured via the GhidrAssistMCP Control Panel within Ghidra [README.md:89-95](). These settings are persisted across sessions.

| Setting | Default Value | Description |
| :--- | :--- | :--- |
| **Host** | `localhost` | The interface the server binds to. Use `0.0.0.0` to allow remote connections. |
| **Port** | `8080` | The TCP port for the Jetty server. |
| **Enabled** | `False` | Global toggle to start or stop the MCP server. |

### Implementation Detail: Server Lifecycle
The `GhidrAssistMCPServer` is managed by the `GhidrAssistMCPManager`. The manager starts the server when the first Ghidra tool (e.g., CodeBrowser) is activated and stops it when the last tool is closed, provided the "Enabled" setting is active [README.md:19]().

Sources: [README.md:89-104](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:40-52]()

---

## Data Flow and Request Handling

When a client sends a `callTool` request, the `GhidrAssistMCPServer` uses an `ObjectMapper` configured to ignore unknown properties to deserialize the JSON [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:75-77](). The request is then routed to the `GhidrAssistMCPBackend`.

### Request Execution Pipeline

1.  **Servlet Reception**: The request hits either the SSE message endpoint or the Streamable endpoint [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:134-143]().
2.  **Tool Mapping**: The server identifies the correct `toolHandler` based on the `toolName` in the request [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:106-118]().
3.  **Backend Dispatch**: The `toolHandler` calls `backend.callTool(toolName, params)` [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:112]().
4.  **Response**: The result is serialized back to the client.

**Tool Execution Sequence**
```mermaid
sequenceDiagram
    participant C as MCP Client
    participant S as GhidrAssistMCPServer
    participant B as GhidrAssistMCPBackend
    participant T as McpTool (e.g. DeleteDataTypeTool)

    C->>S: POST /message (callTool: "delete_data_type")
    S->>B: callTool("delete_data_type", params)
    B->>T: execute(params, currentProgram)
    Note over T: Start Ghidra Transaction
    T->>T: dtm.remove(target)
    Note over T: End Ghidra Transaction
    T-->>B: McpSchema.CallToolResult
    B-->>S: JSON Result
    S-->>C: 200 OK / SSE Event
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:108-113](), [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:58-143]()

---

## Connecting Common Clients

### Claude Desktop
To connect Claude Desktop, add the following to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "ghidra": {
      "command": "curl",
      "args": ["-s", "http://localhost:8080/sse"]
    }
  }
}
```
*Note: While many clients use stdio, GhidrAssistMCP is a network-first server. Use an SSE-compatible client or a bridge.*

### GhidrAssist
GhidrAssist supports GhidrAssistMCP natively. Simply point the GhidrAssist connection settings to the URL: `http://localhost:8080/sse` [README.md:27]().

Sources: [README.md:25-27](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:150-151]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java](src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java](src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java](src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java)
- [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java](src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java)

</details>



This page provides a high-level overview of the GhidrAssistMCP architectural layers. The system is designed to bridge Ghidra's internal Java API with the Model Context Protocol (MCP) over standard web transports, allowing AI assistants to perform complex reverse engineering tasks.

The architecture follows a strictly layered approach: **Plugin → Manager → Backend → Server**.

## High-Level Component Interaction

The system coordinates between multiple Ghidra windows (CodeBrowser instances) and a single MCP server instance. This is achieved through a singleton coordination pattern that ensures only one server runs regardless of how many programs are open.

### System Layer Overview

| Layer | Primary Class | Responsibility |
| :--- | :--- | :--- |
| **Ghidra Integration** | `GhidrAssistMCPPlugin` | Hooks into Ghidra's lifecycle; tracks UI focus, current address, and function context. |
| **Coordination** | `GhidrAssistMCPManager` | Singleton that manages the server lifecycle and aggregates programs across all open windows. |
| **Orchestration** | `GhidrAssistMCPBackend` | Manages tool registration, result caching, async task scheduling, and resource/prompt registries. |
| **Transport** | `GhidrAssistMCPServer` | Embedded Jetty server providing SSE and Streamable HTTP endpoints for MCP clients. |

```mermaid
graph TD
    subgraph "Ghidra Environment"
        P1["GhidrAssistMCPPlugin (Window 1)"]
        P2["GhidrAssistMCPPlugin (Window 2)"]
    end

    subgraph "Singleton Core"
        M["GhidrAssistMCPManager"]
        B["GhidrAssistMCPBackend"]
    end

    subgraph "MCP Infrastructure"
        S["GhidrAssistMCPServer"]
        T["McpTaskManager"]
        C["McpCache"]
    end

    P1 -->|registerTool| M
    P2 -->|registerTool| M
    M --> B
    B --> S
    B --> T
    B --> C
    S <-->|"HTTP/SSE (Port 8080)"| Client["AI Assistant / MCP Client"]
```
**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:16-24](), [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:70-73](), [README.md:18-20]()

---

## Architectural Layers

### [GhidrAssistMCPPlugin — Ghidra Integration Layer](#2.1)
The `GhidrAssistMCPPlugin` is a standard Ghidra `ProgramPlugin`. Its primary role is to act as the entry point for each Ghidra window. It monitors `ProgramLocation` changes and `Program` activation events to provide "active context" hints to the AI, such as the current function or address the user is looking at.
*   **Key File:** `GhidrAssistMCPPlugin.java`
*   **For details, see [GhidrAssistMCPPlugin — Ghidra Integration Layer](#2.1)**

### [GhidrAssistMCPManager — Singleton Coordinator](#2.2)
The `GhidrAssistMCPManager` is a singleton that ensures resource efficiency. It tracks all `PluginTool` instances currently registered [GhidrAssistMCPManager.java:35](). It handles the server's lifecycle: starting the `GhidrAssistMCPServer` when the first tool registers [GhidrAssistMCPManager.java:94-105]() and stopping it when the last tool is disposed [GhidrAssistMCPManager.java:137-140](). It also provides a unified view of all open programs via `getAllOpenPrograms()` [GhidrAssistMCPManager.java:156-174]().
*   **Key File:** `GhidrAssistMCPManager.java`
*   **For details, see [GhidrAssistMCPManager — Singleton Coordinator](#2.2)**

### [GhidrAssistMCPBackend — Tool Orchestration](#2.3)
The `GhidrAssistMCPBackend` implements the business logic of the MCP server. It maintains a registry of `McpTool`, `McpResource`, and `McpPrompt` implementations [GhidrAssistMCPBackend.java:75-83](). When a tool is called, the backend handles program resolution (mapping `program_name` to a Ghidra `Program` object), checks the `McpCache` for existing results, and decides whether to run the tool synchronously or via the `McpTaskManager` for long-running operations.
*   **Key File:** `GhidrAssistMCPBackend.java`
*   **For details, see [GhidrAssistMCPBackend — Tool Orchestration](#2.3)**

### [GhidrAssistMCPServer — HTTP Transport Layer](#2.4)
The `GhidrAssistMCPServer` uses the official MCP Java SDK to expose the backend functionality. It manages an embedded Jetty server that supports both Server-Sent Events (SSE) and a custom "Streamable HTTP" transport for maximum client compatibility [README.md:11-12](). It maps the high-level tool schemas to JSON for the MCP protocol.
*   **Key File:** `GhidrAssistMCPServer.java`
*   **For details, see [GhidrAssistMCPServer — HTTP Transport Layer](#2.4)**

---

## Bridge: Natural Language to Code Entities

The following diagrams illustrate how the abstract concepts in the "Natural Language Space" (how a user or AI describes an action) map to specific "Code Entity Space" objects and methods within the GhidrAssistMCP architecture.

### Tool Execution Flow
This diagram shows how a request for code (e.g., "Decompile this function") traverses the system.

```mermaid
sequenceDiagram
    participant C as MCP Client
    participant S as GhidrAssistMCPServer
    participant B as GhidrAssistMCPBackend
    participant T as GetCodeTool
    participant G as Ghidra API

    Note over C, G: Natural Language: "Get decompiler output for main"
    C->>S: POST /callTool { "name": "get_code", "arguments": {...} }
    S->>B: callTool("get_code", args)
    B->>B: resolveProgram(args.program_name)
    B->>T: execute(args, program)
    T->>G: DecompileFunctionTask.run()
    G-->>T: DecompileResults
    T-->>B: CallToolResult (JSON)
    B-->>S: Result
    S-->>C: 200 OK + Content
```
**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:124](), [src/main/java/ghidrassistmcp/tools/GetCodeTool.java]()

### Multi-Program Context Resolution
This diagram shows how the system maps a requested `program_name` to the correct internal Ghidra `Program` object across multiple windows.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["Request: 'list_functions' for 'crackme.exe'"]
    end

    subgraph "Code Entity Space"
        M["GhidrAssistMCPManager"]
        B["GhidrAssistMCPBackend"]
        PT1["PluginTool (Window 1)"]
        PT2["PluginTool (Window 2)"]
        Prog1["Program: crackme.exe"]
        Prog2["Program: libnative.so"]
    end

    Req --> B
    B -->|findProgramByName| M
    M -->|getAllOpenPrograms| PT1
    M -->|getAllOpenPrograms| PT2
    PT1 -->|getService| Prog1
    PT2 -->|getService| Prog2
    M -->|Return| Prog1
```
**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:156-174](), [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:214-230]()

---

## Additional Core Features

### Headless Mode
The architecture allows for running the MCP server without a GUI. This is handled by the `GhidrAssistMCPHeadlessServer` singleton, which bypasses the `Plugin` and `Manager` layers to interact directly with Ghidra's `analyzeHeadless` environment.
*   **For details, see [Headless Mode](#2.5)**

### Persistence and UI
Configuration such as the server port, host, and enabled tool list are persisted via Ghidra's `Preferences` and `Options` systems [GhidrAssistMCPProvider.java:38-43](). The `GhidrAssistMCPProvider` provides a Swing-based UI for real-time monitoring of MCP traffic [GhidrAssistMCPProvider.java:177-185]().
*   **For details, see [UI Provider (GhidrAssistMCPProvider)](#5.3)**

---

# Page: GhidrAssistMCPPlugin — Ghidra Integration Layer

# GhidrAssistMCPPlugin — Ghidra Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java](src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java](src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java](src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java)

</details>



The `GhidrAssistMCPPlugin` serves as the primary entry point for the Ghidra integration. It is a subclass of `ProgramPlugin` that bridges the Ghidra application environment with the Model Context Protocol (MCP) infrastructure. Its primary responsibilities include managing the plugin lifecycle, tracking UI context (current address and function), and registering the local tool instance with the global `GhidrAssistMCPManager` [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:34-41]().

## Lifecycle Management

The plugin follows the standard Ghidra `Plugin` lifecycle, but coordinates with a singleton manager to ensure that only one MCP server runs even if multiple Ghidra `CodeBrowser` windows are open [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:17-24]().

### Initialization (`init`)
When the plugin is initialized, it performs the following steps:
1.  **UI Registration**: It creates and adds a `GhidrAssistMCPProvider` to the Ghidra `PluginTool` [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:62-65]().
2.  **Manager Registration**: It registers the current `PluginTool` and its provider with the `GhidrAssistMCPManager` [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:80]().
3.  **Ownership Determination**: The first plugin instance to register becomes the "Server Owner" [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:80-83](). This owner's provider is used by the manager to log global server events and manage shared settings [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:94-105]().

### Disposal (`dispose`)
Upon closing the plugin or the Ghidra tool:
1.  **UI Cleanup**: The provider is removed from the tool [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:154]().
2.  **Unregistration**: The plugin unregisters its tool from the manager [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:164]().
3.  **Server Shutdown**: If this was the last registered tool, the `GhidrAssistMCPManager` automatically stops the MCP server and cleans up the backend [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:137-150]().

**Sources:**
- [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:56-91]()
- [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:149-168]()
- [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:79-114]()
- [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:122-150]()

## Context Tracking and UI Integration

The plugin monitors the user's activity within the Ghidra UI to provide "active context" to MCP tools. This allows an AI assistant to know which function or address the user is currently looking at without the user needing to provide that information explicitly.

### Program and Location Awareness
-   **`programActivated`**: When a program is opened or focused in the tool, the plugin notifies the manager to update the `activeTool` [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:104-110](). It also informs the backend to refresh program-specific state [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:112-115]().
-   **`locationChanged`**: Every time the cursor moves in the listing or decompiler, the plugin updates its internal `currentLocation1` [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:122-124](). It also marks itself as the `activePlugin` in the manager, ensuring that context-sensitive MCP tools (like `get_current_address`) query the correct window [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:127-129]().

### Data Flow: UI Context to MCP
The following diagram illustrates how a user action in the Ghidra UI propagates through the plugin to become available for MCP tool execution.

**UI Context Propagation Diagram**
```mermaid
graph TD
    subgraph "Ghidra UI Space"
        A["User Cursor Movement"] --> B["Ghidra Event System"]
    end

    subgraph "Code Entity Space (GhidrAssistMCPPlugin)"
        B --> C["locationChanged(ProgramLocation loc)"]
        C --> D["this.currentLocation1 = loc"]
        D --> E["GhidrAssistMCPManager.setActivePlugin(this)"]
    end

    subgraph "Code Entity Space (Context Tools)"
        F["GetCurrentAddressTool.execute()"] --> G["GhidrAssistMCPManager.getActivePlugin()"]
        G --> H["GhidrAssistMCPPlugin.getCurrentAddress()"]
        H --> I["Return Address to LLM"]
    end

    E -.-> G
```
**Sources:**
- [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:122-134]()
- [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:248-251]()
- [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:208-210]()

## Multi-Window Coordination

Because Ghidra users often work with multiple `CodeBrowser` windows, the plugin utilizes the `GhidrAssistMCPManager` to resolve ambiguity when an MCP request arrives.

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Active Tool** | `manager.setActiveTool(tool)` | Tracked via `programActivated` to determine which window is primary [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:109](). |
| **Program Resolution** | `getCurrentProgram()` | Uses the `ProgramManager` service of the specific tool instance to ensure the correct sub-program is returned in multi-program tabs [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:205-216](). |
| **Program Search** | `findProgramByName(name)` | Iterates through all programs open in the current tool to find matches for MCP tool arguments [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:237-246](). |

### Plugin-Manager Interaction
The relationship between the plugin instances and the singleton manager is central to the system's stability.

**Plugin Registration Flow**
```mermaid
sequenceDiagram
    participant P as GhidrAssistMCPPlugin
    participant M as GhidrAssistMCPManager
    participant B as GhidrAssistMCPBackend
    participant S as GhidrAssistMCPServer

    P->>M: getInstance()
    P->>M: registerTool(tool, provider)
    alt is first tool
        M->>M: loadSettings(tool)
        M->>B: addEventListener(provider)
        M->>S: startServer()
        M-->>P: return isServerOwner = true
    else is subsequent tool
        M-->>P: return isServerOwner = false
    end
    P->>M: setActiveTool(tool)
```
**Sources:**
- [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:56-91]()
- [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:79-114]()

## Technical Details

### Location and Function Retrieval
The plugin provides helper methods that translate the raw `ProgramLocation` into higher-level Ghidra objects for the MCP tools:
- **`getCurrentAddress()`**: Returns the `Address` from the `currentLocation1` object [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:248-251]().
- **`getCurrentFunction()`**: Uses the `FunctionManager` to look up the function containing the current address [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:257-266]().

### Configuration Delegation
UI changes made in the `GhidrAssistMCPProvider` (such as changing the server port or enabling/disabling specific tools) are passed through the plugin to the manager via `applyConfiguration` [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:97-101](). This ensures that configuration changes are applied globally to the shared server and backend [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:216-241]().

**Sources:**
- [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:248-266]()
- [src/main/java/ghidrassistmcp/GhidrAssistMCPPlugin.java:97-101]()
- [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:216-241]()

---

# Page: GhidrAssistMCPManager — Singleton Coordinator

# GhidrAssistMCPManager — Singleton Coordinator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java](src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java](src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java)

</details>



The `GhidrAssistMCPManager` serves as the central coordination hub for the GhidrAssistMCP extension. In a standard Ghidra environment, multiple `CodeBrowser` windows or tool instances may be open simultaneously. The manager ensures that only a single Model Context Protocol (MCP) server is active, providing a unified interface to all open programs while maintaining awareness of which window currently has user focus.

## Singleton Architecture and Lifecycle

The manager is implemented as a thread-safe singleton using the double-checked locking pattern [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:60-69](). It acts as the bridge between the Ghidra UI components (`GhidrAssistMCPPlugin`) and the underlying MCP infrastructure (`GhidrAssistMCPBackend` and `GhidrAssistMCPServer`).

### Server Lifecycle Management
The manager automates the lifecycle of the Jetty-based MCP server based on tool registration:
*   **Start on First Registration:** When the first `PluginTool` registers via `registerTool`, the manager loads persisted settings, initializes the backend, and starts the server [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:93-105]().
*   **Stop on Last Unregistration:** When the last tool is removed via `unregisterTool`, the manager stops the server and cleans up the singleton instance to allow for a fresh restart if needed [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:137-149]().

### Multi-Window Coordination
The manager maintains a `CopyOnWriteArrayList` of all registered `PluginTool` instances [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:35](). This allows the MCP server to provide a global view of the Ghidra session:
*   **Global Program Access:** The `getAllOpenPrograms()` method iterates through all registered tools to aggregate every open `Program` object across all windows [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:156-174]().
*   **Active Tool Tracking:** The manager tracks the "active" tool (the one most recently focused by the user) via `setActiveTool` [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:180-195](). This is critical for tools that rely on "current" context, such as `get_current_address`.

**Diagram: Manager Coordination Logic**
"GhidrAssistMCPManager Coordination"
```mermaid
graph TD
    subgraph "Ghidra Tool Space"
        T1["PluginTool (Window 1)"]
        T2["PluginTool (Window 2)"]
    end

    subgraph "Singleton Manager"
        M["GhidrAssistMCPManager"]
        RT["registeredTools List"]
        AT["activeTool Reference"]
    end

    subgraph "Backend & Server"
        B["GhidrAssistMCPBackend"]
        S["GhidrAssistMCPServer"]
    end

    T1 -- "registerTool()" --> M
    T2 -- "registerTool()" --> M
    M -- "1st Tool: startServer()" --> S
    M -- "setActiveTool()" --> AT
    M -- "getAllOpenPrograms()" --> RT
    B -- "getManager()" --> M
    S -- "dispatch" --> B
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:25-55](), [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:79-114](), [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:156-174]()

## Program Resolution and Priority

When an MCP client requests an operation on a specific program, the manager provides the necessary context to resolve that program name to a `Program` object. The `GhidrAssistMCPBackend` uses the manager's state to determine which program should be the target of a tool execution.

### Priority Queue for Program Resolution
The resolution logic follows a specific priority order to handle ambiguity when multiple programs are open:
1.  **Explicit Name:** If the tool argument `program_name` is provided, the manager searches all open programs for a match.
2.  **Active Context:** If no name is provided, the manager looks at the `activeTool` to see if it has a `currentProgram` [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:186-193]().
3.  **Fallback:** If no tool is active, it defaults to the first program found in the registered tools list.

**Diagram: Program Resolution Flow**
"Program Resolution Logic"
```mermaid
flowchart TD
    Start(["MCP Tool Request"]) --> NameCheck{"'program_name' provided?"}
    NameCheck -- "Yes" --> SearchAll["GhidrAssistMCPManager.getAllOpenPrograms()"]
    SearchAll --> Match["Find Match by Name"]
    
    NameCheck -- "No" --> ActiveCheck{"activeTool exists?"}
    ActiveCheck -- "Yes" --> GetActive["activeTool.getService(ProgramManager.class)"]
    GetActive --> CurrentP["pm.getCurrentProgram()"]
    
    ActiveCheck -- "No" --> FirstFound["Return first program from registeredTools"]
    
    Match --> Final(["Target Program Object"])
    CurrentP --> Final
    FirstFound --> Final
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:156-174](), [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:180-195]()

## Configuration Persistence

The manager handles the persistence of server settings using the Ghidra `Preferences` API. This ensures that the server host, port, and enabled status persist across Ghidra sessions.

### Settings Management
*   **Loading:** Settings are loaded from `Preferences` during the first tool registration [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:98]().
*   **Storage:** The `saveSettings` method stores values for `Server Host`, `Server Port`, and `Server Enabled` [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:227-240]().
*   **Dynamic Update:** When settings are updated via the `GhidrAssistMCPProvider` UI, the manager triggers a server restart if the host or port has changed [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:252-273]().

| Setting Key | Default Value | Description |
| :--- | :--- | :--- |
| `Server Host` | `localhost` | The interface the Jetty server binds to. |
| `Server Port` | `8080` | The TCP port for the MCP server. |
| `Server Enabled` | `true` | Global toggle for the MCP server lifecycle. |
| `Async Execution Enabled` | `true` | Whether long-running tools return a task ID. |

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:44-46](), [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:227-240](), [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:38-49]()

## Key Implementation Details

### Active Plugin Context
In addition to tracking the `PluginTool`, the manager tracks the `activePlugin` instance [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:41](). This is used to retrieve fine-grained UI context:
*   **Current Address:** Via `activePlugin.getCurrentAddress()`.
*   **Current Function:** Via `activePlugin.getCurrentFunction()`.

This allows the MCP server to answer queries like "what function am I looking at right now?" across multiple windows.

### Thread Safety
Because Ghidra is a multi-threaded Swing application and the MCP server handles concurrent HTTP requests, the manager uses several synchronization mechanisms:
*   `CopyOnWriteArrayList` for the tool registry to allow safe iteration during server dispatch [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:35]().
*   `synchronized` methods for registration, unregistration, and active tool updates to prevent race conditions during window focus changes [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:79](), [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:122](), [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:180]().

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:35-41](), [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:198-212]()

---

# Page: GhidrAssistMCPBackend — Tool Orchestration

# GhidrAssistMCPBackend — Tool Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java](src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java)
- [src/main/java/ghidrassistmcp/McpBackend.java](src/main/java/ghidrassistmcp/McpBackend.java)
- [src/main/java/ghidrassistmcp/McpEventListener.java](src/main/java/ghidrassistmcp/McpEventListener.java)
- [src/main/java/ghidrassistmcp/McpTool.java](src/main/java/ghidrassistmcp/McpTool.java)

</details>



The `GhidrAssistMCPBackend` serves as the central engine of the GhidrAssistMCP extension. It manages the lifecycle of MCP tools, resources, and prompts, providing a unified interface for the HTTP transport layer to interact with Ghidra's internal program database. It is responsible for program resolution across multiple windows, result caching, and managing asynchronous task execution for long-running analysis.

### Core Responsibilities and Components

The backend implements the `McpBackend` interface [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:73-73]()] and coordinates several specialized subsystems:

*   **Tool Registry**: A `ConcurrentHashMap` storing all registered `McpTool` implementations [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:75-75]()].
*   **McpTaskManager**: Handles background execution of tools flagged as `isLongRunning` [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:87-87]()].
*   **McpCache**: An LRU-style cache that stores results for tools flagged as `isCacheable`, invalidated automatically when the target program is modified [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:98-98]()].
*   **Resource & Prompt Registries**: Manages static data providers (Resources) and pre-defined analysis workflows (Prompts) [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:81-82]()].

### Tool Execution Pipeline

When a client calls a tool via the `callTool` method, the backend follows a strict pipeline to resolve the target program, check for cached results, and determine the execution mode (Sync vs. Async).

#### Execution Flow Diagram
The following diagram illustrates the transition from a Natural Language request (via the MCP Client) to the execution of code within the Ghidra `Program` space.

**Title: callTool Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (MCP Client)"
        A["Client Request"] -- "toolName, arguments" --> B["GhidrAssistMCPServer"]
    end

    subgraph "Tool Orchestration (GhidrAssistMCPBackend)"
        B -- "callTool()" --> C{"Resolve Program"}
        C -- "program_name arg" --> D["GhidrAssistMCPManager"]
        D -- "getProgramByName()" --> E["Program Entity"]
        
        E --> F{"Check McpCache"}
        F -- "Hit" --> G["Return Cached Result"]
        F -- "Miss" --> H{"isLongRunning?"}
        
        H -- "Yes && asyncEnabled" --> I["McpTaskManager.submit()"]
        I --> J["Return taskId"]
        
        H -- "No" --> K["McpTool.execute()"]
        K --> L["Update Cache if isCacheable"]
        L --> M["Return McpSchema.CallToolResult"]
    end

    subgraph "Code Entity Space (Ghidra)"
        K -- "Read/Write" --> E
        E -- "DB Transaction" --> N["Program Database"]
    end
```
**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:73-146](), [src/main/java/ghidrassistmcp/McpTool.java:14-45]()

### Schema Augmentation and Program Resolution

A unique feature of the backend is the automatic augmentation of tool schemas. Every tool registered with the backend has its `JsonSchema` modified to include an optional `program_name` parameter [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:232-250]()].

1.  **Schema Injection**: When `getAvailableTools()` is called, the backend iterates through the `tools` map and injects `program_name` into the properties of each tool's input schema.
2.  **Resolution Logic**: During `callTool`, the backend uses the `program_name` argument to find the specific `Program` instance via the `GhidrAssistMCPManager`. If no name is provided, it defaults to the currently active program in the user's UI [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:310-325]()].

### Tool Metadata and Execution Modes

Tools are defined by the `McpTool` interface, which includes several boolean flags that dictate how the backend treats the execution [[src/main/java/ghidrassistmcp/McpTool.java:14-107]()]:

| Flag | Description | Backend Behavior |
| :--- | :--- | :--- |
| `isReadOnly` | Tool does not modify the DB [[src/main/java/ghidrassistmcp/McpTool.java:54-56]()]. | Used for UI hints and safety checks. |
| `isDestructive`| Tool performs irreversible changes [[src/main/java/ghidrassistmcp/McpTool.java:63-65]()]. | Backend clears the `McpCache` for the program after execution [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:365-370]()]. |
| `isLongRunning`| Tool may take significant time [[src/main/java/ghidrassistmcp/McpTool.java:92-94]()]. | If `asyncExecutionEnabled`, the backend wraps the tool in an `McpTask` and returns a `taskId` [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:345-355]()]. |
| `isCacheable` | Results are stable until DB change [[src/main/java/ghidrassistmcp/McpTool.java:104-106]()]. | Backend checks `McpCache` before execution and stores the result after [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:330-340]()]. |

**Sources:** [src/main/java/ghidrassistmcp/McpTool.java:47-107](), [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:300-380]()

### Event Propagation and Logging

The backend maintains a list of `McpEventListener` objects [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:77-77]()]. This allows UI components, such as the `GhidrAssistMCPProvider` log tab, to receive real-time updates on:
*   Tool requests and their raw arguments [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:305-308]()].
*   Tool responses or error messages [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:375-378]()].
*   Session events (e.g., client connection/disconnection) [[src/main/java/ghidrassistmcp/McpEventListener.java:30-30]()].

### Resource and Prompt Registries

The backend initializes and manages the `McpResourceRegistry` and `McpPromptRegistry` [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:81-82]()]. 

**Title: Resource and Prompt Architecture**
```mermaid
graph LR
    subgraph "Registry Layer"
        R["McpResourceRegistry"]
        P["McpPromptRegistry"]
    end

    subgraph "Implementation Layer"
        R -- "registers" --> R1["ProgramInfoResource"]
        R -- "registers" --> R2["FunctionListResource"]
        R -- "registers" --> R3["ImportsResource"]
        
        P -- "registers" --> P1["AnalyzeFunctionPrompt"]
        P -- "registers" --> P2["IdentifyVulnerabilityPrompt"]
        P -- "registers" --> P3["DocumentFunctionPrompt"]
    end

    subgraph "Data Source"
        R1 & R2 & R3 -- "Queries" --> G["Ghidra Program"]
        P1 & P2 & P3 -- "Templates" --> G
    end
```
**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:89-96](), [src/main/java/ghidrassistmcp/resources/McpResourceRegistry.java:1-20](), [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java:1-20]()

### Key Methods

*   `registerTool(McpTool tool)`: Adds a tool to the internal map and enables it by default [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:149-154]()].
*   `callTool(String toolName, Map<String, Object> arguments)`: The primary entry point for tool execution, handling program resolution, caching, and async dispatch [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:300-385]()].
*   `getAvailableTools()`: Returns the list of tools with augmented schemas for the MCP `tools/list` capability [[src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:215-260]()].

**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:149-385]()

---

# Page: GhidrAssistMCPServer — HTTP Transport Layer

# GhidrAssistMCPServer — HTTP Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java](src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java)

</details>



The `GhidrAssistMCPServer` class provides the external communication interface for the GhidrAssistMCP extension. It embeds an Eclipse Jetty server to expose the Model Context Protocol (MCP) over HTTP, supporting both Server-Sent Events (SSE) and Streamable HTTP transport mechanisms. This layer is responsible for translating incoming JSON-RPC requests from MCP clients into internal tool calls executed by the backend.

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:31-35]()

## Embedded Jetty Configuration

The server is initialized using an embedded Jetty instance that binds to a specific host and port, typically configured via the Ghidra UI or environment variables.

### Servlet and Endpoint Mapping
The server utilizes a `ServletContextHandler` to manage MCP-specific servlets. It maps three primary paths to handle the different phases of the MCP lifecycle:

| Endpoint | Transport Provider | Description |
| :--- | :--- | :--- |
| `/sse` | `HttpServletSseServerTransportProvider` | The initial SSE connection endpoint for clients. |
| `/message` | `HttpServletSseServerTransportProvider` | The endpoint where clients POST JSON-RPC messages after establishing an SSE connection. |
| `/mcp/*` | `HttpServletStreamableServerTransportProvider` | A unified endpoint for streamable HTTP transport. |

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:59-93](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:133-143]()

### JSON Mapping
To ensure compatibility with various MCP clients that may send non-standard or additional JSON fields, the server configures a custom `ObjectMapper`. It specifically disables `FAIL_ON_UNKNOWN_PROPERTIES` to prevent crashes when encountering unexpected schema extensions.

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:75-77]()

## MCP Registration & Data Flow

The `GhidrAssistMCPServer` acts as a bridge between the MCP SDK and the `McpBackend`. It registers all available tools, resources, and prompts provided by the backend during the `start()` sequence.

### Tool Registration Pattern
For every tool schema retrieved from `backend.getAvailableTools()`, the server creates a `BiFunction` handler. This handler captures the tool name and delegates the actual execution to `backend.callTool(toolName, params)`.

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:106-118]()

### Request Lifecycle Diagram
This diagram illustrates how a request flows from the "Natural Language Space" (the AI Client) through the HTTP transport into the "Code Entity Space" (the Ghidra logic).

**Title: MCP Request Flow and Component Mapping**
```mermaid
sequenceDiagram
    participant C as "MCP Client (Claude/Cursor)"
    box "GhidrAssistMCPServer (Transport Layer)"
        participant S as "GhidrAssistMCPServer"
        participant J as "Jetty / ServletContextHandler"
        participant T as "HttpServletSseServerTransportProvider"
    end
    box "Backend Layer"
        participant B as "GhidrAssistMCPBackend"
    end

    C->>J: POST /message {method: "tools/call", params: {name: "get_code", ...}}
    J->>T: handle(request)
    T->>S: toolHandler(exchange, callToolRequest)
    Note over S, B: [GhidrAssistMCPServer.java:108-113]
    S->>B: callTool("get_code", params)
    B-->>S: McpSchema.CallToolResult
    S-->>T: return result
    T-->>C: HTTP 200 (JSON-RPC Response)
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:108-113](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:133-141]()

## Resource and Prompt Registration

The server specifically checks if the provided `McpBackend` is an instance of `GhidrAssistMCPBackend` to enable extended MCP features like Resources and Prompts.

### MCP Resources
Resources are registered by iterating through the `McpResourceRegistry`. Each resource is exposed via a URI template (e.g., `ghidra://program/{program_name}/functions`). The server configures a resource handler that resolves the program context and retrieves the content through the backend.

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:166-184]()

### MCP Prompts
Prompts are registered via the `McpPromptRegistry`. The server maps these to the `prompts/get` and `prompts/list` MCP methods. When a client requests a prompt, the server-side handler invokes `backend.generatePrompt()`.

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:197-211]()

## Component Architecture

The following diagram maps the high-level system names to the specific classes and methods responsible for the HTTP transport layer.

**Title: Transport Layer Code Entity Mapping**
```mermaid
graph TD
    subgraph "Transport Layer Entities"
        Jetty["Jetty Server [org.eclipse.jetty.server.Server]"]
        SSE["SSE Transport [HttpServletSseServerTransportProvider]"]
        Stream["Streamable Transport [HttpServletStreamableServerTransportProvider]"]
        Mapper["JSON Mapper [JacksonMcpJsonMapper]"]
    end

    subgraph "Server Logic [GhidrAssistMCPServer.java]"
        Start["start()"]
        RegTools["registerResources()"]
        RegPrompts["registerPrompts()"]
    end

    subgraph "Backend Interface"
        CallTool["McpBackend.callTool()"]
        GetTools["McpBackend.getAvailableTools()"]
    end

    Start --> Jetty
    Start --> SSE
    Start --> Stream
    Start --> Mapper
    
    Start --> GetTools
    RegTools --> CallTool
    RegPrompts --> CallTool
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:54-65](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:81-93](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:106-118]()

## Lifecycle and Error Handling

*   **Startup**: The server is started via the `start()` method, which is typically invoked by the `GhidrAssistMCPManager` when the first Ghidra tool is opened or when the user manually enables the server.
*   **Shutdown**: The `stop()` method gracefully shuts down the Jetty server, ensuring all active HTTP connections are closed.
*   **Logging**: The server uses Ghidra's `Msg.info()` and `Msg.error()` utilities to log lifecycle events, such as port binding and client connection details. It also propagates events to the `GhidrAssistMCPProvider` if a UI provider is attached, allowing users to see real-time traffic in the Ghidra GUI.

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:54-56](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:214-224](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:145-152]()

---

# Page: Headless Mode

# Headless Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ghidra_scripts/GAMCPStartServerScript.java](ghidra_scripts/GAMCPStartServerScript.java)
- [ghidra_scripts/README.txt](ghidra_scripts/README.txt)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java](src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java)
- [src/main/java/ghidrassistmcp/scripts/GAMCPStartServerScript.java](src/main/java/ghidrassistmcp/scripts/GAMCPStartServerScript.java)

</details>



Headless Mode allows GhidrAssistMCP to operate without the Ghidra Graphical User Interface (GUI). This is specifically designed for integration with Ghidra's `analyzeHeadless` utility, enabling automated analysis pipelines or remote Model Context Protocol (MCP) interactions where a display is not available. In this mode, the server bypasses the standard `GhidrAssistMCPManager` (which relies on `PluginTool` and UI context) and instead uses a direct program reference provided by a Ghidra script.

### Headless Architecture Overview

The headless infrastructure is centered around the `GhidrAssistMCPHeadlessServer` singleton, which coordinates the lifecycle of the MCP server in a non-GUI environment.

#### Data Flow: Headless Initialization
The following diagram illustrates the transition from a command-line `analyzeHeadless` execution to a running MCP server.

**Headless Server Startup Flow**
```mermaid
graph TD
    subgraph "Ghidra Process (Headless)"
        A["analyzeHeadless Command"] --> B["GAMCPStartServerScript.run()"]
        B --> C["GhidrAssistMCPHeadlessServer.getInstance()"]
        C --> D["GhidrAssistMCPHeadlessServer.start(Program, host, port)"]
        D --> E["new HeadlessBackend(Program)"]
        E --> F["new GhidrAssistMCPServer(host, port, HeadlessBackend)"]
        F --> G["GhidrAssistMCPServer.start()"]
    end
    
    subgraph "MCP Client Space"
        H["External MCP Client"] -- "HTTP/SSE" --> G
    end
```
Sources: [src/main/java/ghidrassistmcp/scripts/GAMCPStartServerScript.java:16-56](), [src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java:48-68]()

---

### Key Components

#### 1. GhidrAssistMCPHeadlessServer
This class is a singleton manager specifically for headless operations [src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java:18-20](). It manages the `GhidrAssistMCPServer` instance and ensures that the backend has a valid reference to the `Program` currently being analyzed by the headless script.

*   **Singleton Access**: Uses a double-checked locking pattern via `getInstance()` [src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java:30-39]().
*   **Program Management**: Unlike the GUI mode which tracks active windows, the headless server holds a `volatile` reference to the program via `HeadlessBackend` [src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java:113-114]().
*   **Lifecycle**: The `start()` method initializes the `HeadlessBackend` and the Jetty-based `GhidrAssistMCPServer` [src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java:48-68]().

#### 2. HeadlessBackend (Inner Class)
`HeadlessBackend` is a private static inner class that extends `GhidrAssistMCPBackend` [src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java:111-144](). It overrides the program resolution logic to return the program provided by the headless script instead of querying the `GhidrAssistMCPManager`.

| Method | Implementation Detail |
| :--- | :--- |
| `getCurrentProgram()` | Returns the `currentProgram` reference passed during script execution [src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java:132-135](). |
| `getAllOpenPrograms()` | Returns a singleton list containing only the `currentProgram` [src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java:137-143](). |
| `setProgram(Program)` | Updates the reference and triggers `onProgramActivated`/`onProgramDeactivated` to refresh tool states [src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java:122-130](). |

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java:111-144]()

#### 3. GAMCPStartServerScript
This is the entry point for users. It is a `GhidraScript` that can be invoked via the `-preScript` argument in `analyzeHeadless` [src/main/java/ghidrassistmcp/scripts/GAMCPStartServerScript.java:16-56]().

*   **Argument Parsing**: Supports `host=...` and `port=...` arguments [src/main/java/ghidrassistmcp/scripts/GAMCPStartServerScript.java:28-42]().
*   **Delegation**: The script in the `ghidra_scripts` directory is a thin wrapper that delegates to the compiled class in the extension JAR [ghidra_scripts/GAMCPStartServerScript.java:1-4]().

---

### Code Entity Space Mapping

The following diagram bridges the high-level headless concepts to the specific classes and methods responsible for execution.

**Headless Execution Entity Map**
```mermaid
classDiagram
    class "analyzeHeadless" as AH {
        <<System Utility>>
    }
    class GAMCPStartServerScript {
        +run()
    }
    class GhidrAssistMCPHeadlessServer {
        -GhidrAssistMCPServer server
        -HeadlessBackend headlessBackend
        +getInstance()
        +start(Program, host, port)
        +setProgram(Program)
    }
    class HeadlessBackend {
        -Program currentProgram
        +getCurrentProgram()
        +onProgramActivated(Program)
    }
    class GhidrAssistMCPServer {
        +start()
        +stop()
    }

    AH ..> GAMCPStartServerScript : executes
    GAMCPStartServerScript --> GhidrAssistMCPHeadlessServer : calls getInstance/start
    GhidrAssistMCPHeadlessServer *-- HeadlessBackend : manages
    GhidrAssistMCPHeadlessServer *-- GhidrAssistMCPServer : manages
    HeadlessBackend --|> GhidrAssistMCPBackend : extends
```
Sources: [src/main/java/ghidrassistmcp/scripts/GAMCPStartServerScript.java:16-56](), [src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java:18-144]()

---

### Usage in analyzeHeadless

To run the MCP server in headless mode, use the following command structure:

```bash
analyzeHeadless <project_path> <project_name> \
    -process <binary_name> \
    -preScript GAMCPStartServerScript.java host=0.0.0.0 port=8080 \
    -postScript YourAnalysisScript.java
```

1.  **-preScript**: The `GAMCPStartServerScript` starts the server before other analysis occurs [src/main/java/ghidrassistmcp/scripts/GAMCPStartServerScript.java:13]().
2.  **Server Persistence**: The server continues to run as long as the Ghidra process is alive. If multiple binaries are processed in one command, the script updates the program reference in the existing server instance [src/main/java/ghidrassistmcp/scripts/GAMCPStartServerScript.java:46-50]().
3.  **Concurrency**: Tool calls made via the MCP server are executed against the `Program` object currently held by the `HeadlessBackend` [src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java:132-135]().

Sources: [src/main/java/ghidrassistmcp/scripts/GAMCPStartServerScript.java:9-15](), [src/main/java/ghidrassistmcp/GhidrAssistMCPHeadlessServer.java:49-55]()

---

# Page: MCP Tools Reference

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/ghidrassistmcp/McpTool.java](src/main/java/ghidrassistmcp/McpTool.java)
- [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java](src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java)

</details>



GhidrAssistMCP exposes over 35 built-in tools that allow MCP clients to query and manipulate Ghidra programs. These tools are implemented using a consolidated design pattern where related operations are grouped under a single tool name with a discriminator parameter (e.g., `action` or `format`), reducing the schema complexity for AI models [README.md:108-109]().

## The McpTool Interface

All tools in the system implement the `McpTool` interface, which defines the contract for discovery, execution, and metadata [McpTool.java:14-107]().

### Interface Contract
The interface provides several methods to describe the tool's behavior to the `GhidrAssistMCPBackend` and the connected MCP client:

| Method | Purpose |
| --- | --- |
| `getName()` | Returns the unique string identifier for the tool (e.g., `get_code`) [McpTool.java:19](). |
| `getInputSchema()` | Returns a `JsonSchema` defining the expected arguments [McpTool.java:29](). |
| `execute(...)` | The primary logic entry point. It receives the `Program` context and a `GhidrAssistMCPBackend` reference [McpTool.java:42](). |
| `isReadOnly()` | Returns `true` if the tool does not modify the program database [McpTool.java:54](). |
| `isLongRunning()` | If `true`, the backend dispatches this tool to the `McpTaskManager` for async execution [McpTool.java:92](). |
| `isCacheable()` | If `true`, results are stored in `McpCache` until the program's modification count changes [McpTool.java:104](). |
| `isDestructive()` | Flags tools that perform irreversible deletions or removals [McpTool.java:59](). |

### Tool Execution Flow
The following diagram illustrates how a tool call moves from the Natural Language Space (AI) to the Code Entity Space (Ghidra API).

**Tool Dispatch Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AI Assistant (Client)"] -- "call_tool(name, args)" --> B["GhidrAssistMCPServer"]
    end

    subgraph "Code Entity Space"
        B -- "dispatch" --> C["GhidrAssistMCPBackend"]
        C -- "lookup" --> D["McpTool Instance"]
        D -- "isCacheable?" --> E{"In McpCache?"}
        E -- "Yes" --> F["Return Cached Result"]
        E -- "No" --> G{"isLongRunning?"}
        G -- "Yes" --> H["McpTaskManager (Async)"]
        G -- "No" --> I["execute(arguments, currentProgram)"]
        I -- "Ghidra API" --> J["Program DB"]
        J -- "Result" --> K["CallToolResult"]
    end

    A -.->|Refers to| D
    I -.->|Uses| J
```
**Sources:** [McpTool.java:34-107](), [GhidrAssistMCPBackend.java:230-280]().

## Tool Categories

The 35+ tools are logically grouped into categories. For detailed documentation on specific tools, parameters, and return types, see the respective child pages.

### [Program & Binary Information Tools](#3.1)
Tools for high-level metadata retrieval. Includes `get_binary_info`, `list_binaries`, and memory map queries like `get_segments` and `get_relocations` [README.md:110-116]().
*   **Key Class:** `ProgramInfoTool`, `ListProgramsTool`.
*   **For details, see [Program & Binary Information Tools](#3.1).**

### [Function Analysis Tools](#3.2)
The core of reverse engineering analysis. These tools handle function discovery (`get_functions`), code retrieval (`get_code`), and structural analysis (`get_basic_blocks`, `get_call_graph`) [README.md:117-128]().
*   **Key Class:** `GetCodeTool`, `ListFunctionsTool`, `GetFunctionInfoTool`.
*   **For details, see [Function Analysis Tools](#3.2).**

### [Symbol & Rename Tools](#3.3)
Tools for managing the program's naming convention. This includes `rename_symbol` and `batch_rename`, supporting functions, data, and variables [README.md:151-170]().
*   **Key Class:** `RenameSymbolTool`, `RenameSymbolBatchTool`.
*   **For details, see [Symbol & Rename Tools](#3.3).**

### [Data Type & Structure Tools](#3.4)
Comprehensive tools for manipulating Ghidra's `DataTypeManager`. The `struct` tool is a major consolidated tool for creating and modifying C-style structures [README.md:174-180]().
*   **Key Class:** `StructTool`, `DeleteDataTypeTool`.
*   **For details, see [Data Type & Structure Tools](#3.4).**

### [Cross-Reference & Search Tools](#3.5)
Tools for navigating the relationships between code and data. Includes the consolidated `xrefs` tool and pattern-based searches like `search_strings` and `search_bytes` [README.md:169-173]().
*   **Key Class:** `XrefsTool`, `SearchStringsTool`.
*   **For details, see [Cross-Reference & Search Tools](#3.5).**

### [Annotation & Modification Tools](#3.6)
Tools for adding human-readable context to the database, such as `comments`, `bookmarks`, and high-level `class` modeling [README.md:162-168]().
*   **Key Class:** `CommentsTool`, `ClassTool`, `BookmarksTool`.
*   **For details, see [Annotation & Modification Tools](#3.6).**

### [Async Task Management Tools](#3.7)
Infrastructure tools that allow clients to manage the lifecycle of background operations initiated by `isLongRunning` tools [README.md:17]().
*   **Key Class:** `GetTaskStatusTool`, `CancelTaskTool`.
*   **For details, see [Async Task Management Tools](#3.7).**

## Consolidated Tool Design Pattern

To prevent "tool sprawl," many tools use a discriminator parameter. For example, the `struct` tool handles seven different operations by checking the `action` argument [README.md:174-180]().

**Consolidated Tool Mapping**
```mermaid
graph LR
    subgraph "McpTool: struct"
        ST["StructTool.execute()"]
        ST --> A1["action: 'create'"]
        ST --> A2["action: 'modify'"]
        ST --> A3["action: 'set_field'"]
        ST --> A4["action: 'rename_field'"]
    end

    subgraph "Ghidra API Entities"
        A1 --> G1["StructureDataType"]
        A2 --> G2["DataTypeManager.replaceDataType"]
        A3 --> G3["Structure.replace(index, ...)"]
    end
```
**Sources:** [README.md:174-180](), [DeleteDataTypeTool.java:115-118]().

**Sources:**
* `McpTool` interface definition: [src/main/java/ghidrassistmcp/McpTool.java:14-107]()
* Tool categorization and descriptions: [README.md:106-180]()
* Execution and backend logic: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:230-280]()
* Example destructive tool implementation: [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:24-143]()

---

# Page: Program & Binary Information Tools

# Program & Binary Information Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/tools/CommentsTool.java](src/main/java/ghidrassistmcp/tools/CommentsTool.java)
- [src/main/java/ghidrassistmcp/tools/CreateDataVarTool.java](src/main/java/ghidrassistmcp/tools/CreateDataVarTool.java)
- [src/main/java/ghidrassistmcp/tools/GetEntryPointsTool.java](src/main/java/ghidrassistmcp/tools/GetEntryPointsTool.java)
- [src/main/java/ghidrassistmcp/tools/GetFunctionInfoTool.java](src/main/java/ghidrassistmcp/tools/GetFunctionInfoTool.java)
- [src/main/java/ghidrassistmcp/tools/GetFunctionStackLayoutTool.java](src/main/java/ghidrassistmcp/tools/GetFunctionStackLayoutTool.java)
- [src/main/java/ghidrassistmcp/tools/GetHexdumpTool.java](src/main/java/ghidrassistmcp/tools/GetHexdumpTool.java)
- [src/main/java/ghidrassistmcp/tools/ListDataTool.java](src/main/java/ghidrassistmcp/tools/ListDataTool.java)
- [src/main/java/ghidrassistmcp/tools/ListExportsTool.java](src/main/java/ghidrassistmcp/tools/ListExportsTool.java)
- [src/main/java/ghidrassistmcp/tools/ListFunctionsTool.java](src/main/java/ghidrassistmcp/tools/ListFunctionsTool.java)
- [src/main/java/ghidrassistmcp/tools/ListImportsTool.java](src/main/java/ghidrassistmcp/tools/ListImportsTool.java)
- [src/main/java/ghidrassistmcp/tools/ListNamespacesTool.java](src/main/java/ghidrassistmcp/tools/ListNamespacesTool.java)
- [src/main/java/ghidrassistmcp/tools/ListProgramsTool.java](src/main/java/ghidrassistmcp/tools/ListProgramsTool.java)
- [src/main/java/ghidrassistmcp/tools/ListRelocationsTool.java](src/main/java/ghidrassistmcp/tools/ListRelocationsTool.java)
- [src/main/java/ghidrassistmcp/tools/ListSegmentsTool.java](src/main/java/ghidrassistmcp/tools/ListSegmentsTool.java)
- [src/main/java/ghidrassistmcp/tools/ProgramInfoTool.java](src/main/java/ghidrassistmcp/tools/ProgramInfoTool.java)

</details>



This section documents the suite of tools designed to query top-level metadata and raw binary data from a Ghidra program. These tools provide the foundational context required for an AI assistant to understand the target environment, including memory layout, symbols, and binary formats.

## Overview of Binary Information Tools

The Program & Binary Information tools serve as the entry point for most analysis workflows. They allow the MCP client to discover which programs are open, inspect their header information (image base, language, etc.), and map out the memory space through segments and sections.

### Natural Language to Code Entity Mapping: Discovery

The following diagram illustrates how natural language requests for program discovery and metadata map to specific tool implementations and Ghidra API entities.

**Discovery Tool Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_LIST["'What binaries are open?'"]
        NL_INFO["'Tell me about this file'"]
        NL_MEM["'Show me the memory layout'"]
    end

    subgraph "Code Entity Space (GhidrAssistMCP)"
        TOOL_LIST["ListProgramsTool"]
        TOOL_INFO["ProgramInfoTool"]
        TOOL_SEG["ListSegmentsTool"]
        
        M_LIST["list_binaries"]
        M_INFO["get_binary_info"]
        M_SEG["get_segments"]
    end

    subgraph "Ghidra API Space"
        G_PROG["ghidra.program.model.listing.Program"]
        G_MEM["ghidra.program.model.mem.MemoryBlock"]
    end

    NL_LIST --> M_LIST
    NL_INFO --> M_INFO
    NL_MEM --> M_SEG

    M_LIST --> TOOL_LIST
    M_INFO --> TOOL_INFO
    M_SEG --> TOOL_SEG

    TOOL_LIST --> G_PROG
    TOOL_INFO --> G_PROG
    TOOL_SEG --> G_MEM
```
**Sources:** [src/main/java/ghidrassistmcp/tools/ListProgramsTool.java:19-24](), [src/main/java/ghidrassistmcp/tools/ProgramInfoTool.java:16-21](), [src/main/java/ghidrassistmcp/tools/ListSegmentsTool.java:17-22]()

---

## Tool Reference

### list_binaries (ListProgramsTool)
Lists all programs currently open in the Ghidra tool. This tool is unique because it requires access to the `GhidrAssistMCPBackend` to iterate over all managed program contexts, rather than just the "current" one.

*   **Implementation:** Overrides `execute(Map, Program, GhidrAssistMCPBackend)` to access the full program list [src/main/java/ghidrassistmcp/tools/ListProgramsTool.java:52-61]().
*   **Output:** Returns program names, executable paths, formats (e.g., ELF, PE), and language IDs [src/main/java/ghidrassistmcp/tools/ListProgramsTool.java:81-84](). It explicitly flags the `[ACTIVE]` program to help the LLM maintain context [src/main/java/ghidrassistmcp/tools/ListProgramsTool.java:74-79]().

### get_binary_info (ProgramInfoTool)
Provides high-level metadata for a specific program.

*   **Data Points:** Returns the Language Description, Address Space name, Image Base, Min/Max Addresses, and total Function Count [src/main/java/ghidrassistmcp/tools/ProgramInfoTool.java:47-59]().
*   **Usage:** Typically called immediately after a program is selected to establish the architectural bounds of the analysis.

### get_segments (ListSegmentsTool)
Queries the Ghidra `Memory` model to list all defined memory blocks (segments/sections).

*   **Data Points:** Block name, start/end addresses, size, and permissions (R, W, X) [src/main/java/ghidrassistmcp/tools/ListSegmentsTool.java:66-80]().
*   **Pagination:** Supports `offset` and `limit` parameters to handle binaries with numerous sections [src/main/java/ghidrassistmcp/tools/ListSegmentsTool.java:33-36]().

### get_imports (ListImportsTool) & get_exports (ListExportsTool)
These tools iterate through the `SymbolTable` to identify external dependencies and public entry points.

*   **Imports:** Filters for symbols where `symbol.isExternal()` is true and the type is `FUNCTION` or `LABEL` [src/main/java/ghidrassistmcp/tools/ListImportsTool.java:76-79](). It attempts to resolve the parent library name (e.g., `kernel32.dll`) [src/main/java/ghidrassistmcp/tools/ListImportsTool.java:93-96]().
*   **Exports:** Filters for symbols where `symbol.isGlobal()` is true and `symbol.isExternal()` is false [src/main/java/ghidrassistmcp/tools/ListExportsTool.java:72-74]().

### get_relocations (ListRelocationsTool)
Extracts entries from the `RelocationTable`. This is critical for understanding how the binary interacts with absolute addresses and dynamic linking.

*   **Output:** Returns a Markdown table containing Address, Type, Symbol Name, and the raw relocation values [src/main/java/ghidrassistmcp/tools/ListRelocationsTool.java:79-116]().

### get_data_at (GetHexdumpTool)
Provides a traditional hex+ASCII view of memory. This is essential for inspecting data structures, strings, or unaligned blobs that lack formal Ghidra data types.

*   **Constraints:** Limits the maximum request size to 65,536 bytes to prevent LLM context overflow or server performance degradation [src/main/java/ghidrassistmcp/tools/GetHexdumpTool.java:91-95]().
*   **Implementation:** Reads bytes line-by-line (16 bytes per line) from `Memory`, handling `MemoryAccessException` by substituting unreadable bytes with nulls to maintain alignment in the output [src/main/java/ghidrassistmcp/tools/GetHexdumpTool.java:143-168]().

---

## Data Flow: Hexdump Generation

The following diagram details the internal logic of the `GetHexdumpTool`, showing how it interacts with the Ghidra `Memory` and `Address` subsystems.

**Hexdump Execution Flow**
```mermaid
sequenceDiagram
    participant C as MCP Client
    participant T as GetHexdumpTool
    participant P as Program (Ghidra)
    participant M as Memory (Ghidra)

    C->>T: execute(address, len)
    T->>P: getAddressFactory().getAddress(address)
    P-->>T: Address object
    T->>T: validate length (max 64k)
    
    loop Every 16 Bytes
        T->>M: getByte(currentAddr)
        M-->>T: byte value
        T->>T: formatHexdumpLine()
    end
    
    T-->>C: CallToolResult (Markdown Hexdump)
```
**Sources:** [src/main/java/ghidrassistmcp/tools/GetHexdumpTool.java:46-128](), [src/main/java/ghidrassistmcp/tools/GetHexdumpTool.java:134-171]()

---

## Tool Capabilities Matrix

| Tool Name | Class | Cacheable | Read-Only | Primary API |
| :--- | :--- | :--- | :--- | :--- |
| `list_binaries` | `ListProgramsTool` | No | Yes | `GhidrAssistMCPBackend` |
| `get_binary_info` | `ProgramInfoTool` | No | Yes | `Program` |
| `get_segments` | `ListSegmentsTool` | No | Yes | `Memory` |
| `get_imports` | `ListImportsTool` | Yes | Yes | `SymbolTable` |
| `get_exports` | `ListExportsTool` | No | Yes | `SymbolTable` |
| `get_relocations` | `ListRelocationsTool` | Yes | Yes | `RelocationTable` |
| `get_data_at` | `GetHexdumpTool` | No | Yes | `Memory` |

**Sources:** [src/main/java/ghidrassistmcp/tools/ListImportsTool.java:22-24](), [src/main/java/ghidrassistmcp/tools/ListRelocationsTool.java:22-24](), [src/main/java/ghidrassistmcp/tools/GetHexdumpTool.java:20-27]()

---

## Technical Implementation Details

### Pagination Pattern
Most "List" tools (Imports, Exports, Relocations, Segments) implement a standard pagination pattern using `offset` and `limit` arguments. This is handled manually by iterating through the Ghidra iterators and skipping `offset` elements before starting to collect results up to the `limit` [src/main/java/ghidrassistmcp/tools/ListImportsTool.java:83-91](), [src/main/java/ghidrassistmcp/tools/ListRelocationsTool.java:89-93]().

### Address Parsing
Tools that accept memory locations as input (like `get_data_at`) use the `AddressFactory` of the `currentProgram` to convert string arguments into `Address` objects. This ensures that tool calls are compatible with the specific address space (e.g., RAM vs. I/O) of the binary being analyzed [src/main/java/ghidrassistmcp/tools/GetHexdumpTool.java:103-115]().

### Multi-Program Support
In `ListProgramsTool`, the tool identifies the `activeProgram` by comparing programs in the backend list against `backend.getCurrentProgram()`. This allows the LLM to understand which program is currently "in focus" in the Ghidra UI [src/main/java/ghidrassistmcp/tools/ListProgramsTool.java:74-79]().

**Sources:**
- `src/main/java/ghidrassistmcp/tools/GetHexdumpTool.java`
- `src/main/java/ghidrassistmcp/tools/ListProgramsTool.java`
- `src/main/java/ghidrassistmcp/tools/ListImportsTool.java`
- `src/main/java/ghidrassistmcp/tools/ListSegmentsTool.java`
- `src/main/java/ghidrassistmcp/tools/ProgramInfoTool.java`
- `src/main/java/ghidrassistmcp/tools/ListRelocationsTool.java`
- `src/main/java/ghidrassistmcp/tools/ListExportsTool.java`

---

# Page: Function Analysis Tools

# Function Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/ghidrassistmcp/tools/CommentsTool.java](src/main/java/ghidrassistmcp/tools/CommentsTool.java)
- [src/main/java/ghidrassistmcp/tools/CreateDataVarTool.java](src/main/java/ghidrassistmcp/tools/CreateDataVarTool.java)
- [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java](src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java)
- [src/main/java/ghidrassistmcp/tools/GetBasicBlocksTool.java](src/main/java/ghidrassistmcp/tools/GetBasicBlocksTool.java)
- [src/main/java/ghidrassistmcp/tools/GetCallGraphTool.java](src/main/java/ghidrassistmcp/tools/GetCallGraphTool.java)
- [src/main/java/ghidrassistmcp/tools/GetCodeTool.java](src/main/java/ghidrassistmcp/tools/GetCodeTool.java)
- [src/main/java/ghidrassistmcp/tools/GetCurrentAddressTool.java](src/main/java/ghidrassistmcp/tools/GetCurrentAddressTool.java)
- [src/main/java/ghidrassistmcp/tools/GetCurrentFunctionTool.java](src/main/java/ghidrassistmcp/tools/GetCurrentFunctionTool.java)
- [src/main/java/ghidrassistmcp/tools/GetEntryPointsTool.java](src/main/java/ghidrassistmcp/tools/GetEntryPointsTool.java)
- [src/main/java/ghidrassistmcp/tools/GetFunctionInfoTool.java](src/main/java/ghidrassistmcp/tools/GetFunctionInfoTool.java)
- [src/main/java/ghidrassistmcp/tools/GetFunctionStackLayoutTool.java](src/main/java/ghidrassistmcp/tools/GetFunctionStackLayoutTool.java)
- [src/main/java/ghidrassistmcp/tools/GetFunctionStatisticsTool.java](src/main/java/ghidrassistmcp/tools/GetFunctionStatisticsTool.java)
- [src/main/java/ghidrassistmcp/tools/ListFunctionsTool.java](src/main/java/ghidrassistmcp/tools/ListFunctionsTool.java)
- [src/main/java/ghidrassistmcp/tools/ListImportsTool.java](src/main/java/ghidrassistmcp/tools/ListImportsTool.java)
- [src/main/java/ghidrassistmcp/tools/SearchFunctionsByNameTool.java](src/main/java/ghidrassistmcp/tools/SearchFunctionsByNameTool.java)

</details>



Function analysis tools provide the core capabilities for inspecting, decompiling, and navigating code within a Ghidra program. These tools bridge the gap between high-level function metadata and low-level implementation details like P-Code or stack layouts.

## Tool Orchestration and Data Flow

The function analysis tools follow a consistent pattern: they resolve a `Function` object from a provided identifier (name or address) using the Ghidra `FunctionManager`, and then extract specific attributes or generate code representations.

### From Natural Language to Code Entities

The following diagram illustrates how an MCP client's request for function information is mapped to specific Ghidra API entities through the tool layer.

**Figure 1: Function Resolution and Analysis Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (MCP Client)"
        A["'Show me the code for main'"] -- "call_tool(get_code, {function: 'main'})" --> B["MCP Request"]
    end

    subgraph "Tool Logic Space (GhidrAssistMCP)"
        B --> C["GetCodeTool.execute()"]
        C --> D["findFunction(program, 'main')"]
        D -- "Lookup" --> E["Ghidra FunctionManager"]
        E -- "Return" --> F["ghidra.program.model.listing.Function"]
        F --> G["DecompInterface.decompileFunction()"]
        G --> H["DecompileResults"]
    end

    subgraph "Code Entity Space (Ghidra API)"
        H --> I["results.getDecompiledFunction().getC()"]
        I --> J["String (C-Code)"]
    end

    J -- "McpSchema.CallToolResult" --> A
```
Sources: [src/main/java/ghidrassistmcp/tools/GetCodeTool.java:109-171](), [src/main/java/ghidrassistmcp/tools/ListFunctionsTool.java:94-109]()

## Core Discovery Tools

### get_functions (ListFunctionsTool)
This tool is the primary entry point for exploring the function list. It supports pattern-based filtering and pagination to handle binaries with thousands of functions without overwhelming the LLM context window.

*   **Implementation**: It uses `program.getFunctionManager().getFunctions(true)` to iterate through functions. [src/main/java/ghidrassistmcp/tools/ListFunctionsTool.java:94-94]()
*   **Filtering**: Matches are performed against the function name using the `pattern` argument. [src/main/java/ghidrassistmcp/tools/ListFunctionsTool.java:101-108]()
*   **Pagination**: Uses `offset` and `limit` to slice the matching list. [src/main/java/ghidrassistmcp/tools/ListFunctionsTool.java:115-121]()

### get_function_info (GetFunctionInfoTool)
Provides a high-level summary of a function's metadata, including its entry point, body range, parameter count, return type, and full signature. [src/main/java/ghidrassistmcp/tools/GetFunctionInfoTool.java:68-75]()

### get_function_statistics (GetFunctionStatisticsTool)
Generates an aggregate report of the program's function composition. It calculates metrics such as the ratio of named vs. auto-generated functions, thunk counts, and average function size. [src/main/java/ghidrassistmcp/tools/GetFunctionStatisticsTool.java:33-48]()

Sources: [src/main/java/ghidrassistmcp/tools/ListFunctionsTool.java:21-48](), [src/main/java/ghidrassistmcp/tools/GetFunctionInfoTool.java:16-38](), [src/main/java/ghidrassistmcp/tools/GetFunctionStatisticsTool.java:11-30]()

## Code Retrieval and Representation

### get_code (GetCodeTool)
A consolidated tool that provides three distinct representations of a function's logic based on the `format` parameter.

| Format | Implementation Detail | Source |
| :--- | :--- | :--- |
| `decompiler` | Uses `DecompInterface` to generate C-like pseudo-code. | [src/main/java/ghidrassistmcp/tools/GetCodeTool.java:134-172]() |
| `disassembly` | Uses `InstructionIterator` over the function body. | [src/main/java/ghidrassistmcp/tools/GetCodeTool.java:177-183]() |
| `pcode` | Extracts `PcodeOp` from `HighFunction` (AST) or raw instructions. | [src/main/java/ghidrassistmcp/tools/GetCodeTool.java:32-75]() |

**Figure 2: GetCodeTool Internal Dispatch**
```mermaid
graph TD
    subgraph "GetCodeTool.execute()"
        Input["arguments: {format, function}"] --> Dispatch{"Format?"}
        Dispatch -- "decompiler" --> Decomp["getDecompiledCode()"]
        Dispatch -- "disassembly" --> Disasm["getDisassemblyCode()"]
        Dispatch -- "pcode" --> Pcode["getPcodeRepresentation()"]
    end

    subgraph "Ghidra Services"
        Decomp --> DI["DecompInterface"]
        Disasm --> LU["Listing.getInstructions()"]
        Pcode --> HF["HighFunction / PcodeOpAST"]
    end
```
Sources: [src/main/java/ghidrassistmcp/tools/GetCodeTool.java:117-128]()

## Structural Analysis Tools

### get_call_graph (GetCallGraphTool)
Retrieves the relationship between functions. It can traverse both directions (callers and callees) up to a depth of 5.

*   **Recursion Handling**: Uses a `Set<String> visited` to track entry points and prevent infinite loops in recursive call chains. [src/main/java/ghidrassistmcp/tools/GetCallGraphTool.java:130-135]()
*   **Depth Control**: Capped at 5 to prevent excessive output. [src/main/java/ghidrassistmcp/tools/GetCallGraphTool.java:75-76]()

### get_function_stack_layout (GetFunctionStackLayoutTool)
Inspects the `StackFrame` of a function to list local variables and their offsets.

*   **Implementation**: Calls `function.getStackFrame()` and iterates through `getStackVariables()`. [src/main/java/ghidrassistmcp/tools/GetFunctionStackLayoutTool.java:48-59]()
*   **Output**: Returns frame size, return address offset, and a formatted table of variables with offsets and types. [src/main/java/ghidrassistmcp/tools/GetFunctionStackLayoutTool.java:54-71]()

### get_basic_blocks (GetBasicBlocksTool)
Provides the Control Flow Graph (CFG) structure for a function. This tool identifies block boundaries and the edges (jumps/calls) between them.

Sources: [src/main/java/ghidrassistmcp/tools/GetCallGraphTool.java:19-59](), [src/main/java/ghidrassistmcp/tools/GetFunctionStackLayoutTool.java:14-30](), [README.md:127-127]()

## Context and Navigation Tools

These tools allow the MCP client to synchronize with the user's current view in the Ghidra UI.

*   **get_current_function**: Returns the function containing the current cursor position in the active Ghidra window. [README.md:125-125]()
*   **get_current_address**: Returns the exact address of the cursor. [README.md:149-149]()
*   **get_entry_points**: Lists all external entry points defined in the program's symbol table. [src/main/java/ghidrassistmcp/tools/GetEntryPointsTool.java:39-41]()

Sources: [src/main/java/ghidrassistmcp/tools/GetEntryPointsTool.java:14-30](), [README.md:125-149]()

---

# Page: Symbol & Rename Tools

# Symbol & Rename Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java](src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java)
- [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java](src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java)

</details>



The Symbol & Rename tools provide a comprehensive suite for modifying identifiers within a Ghidra program database. These tools handle the complexities of namespace resolution, decompiler-specific variable tracking (`HighSymbol`), and batch processing to ensure consistency during large-scale refactoring.

## Overview of Rename Operations

The renaming subsystem is primarily consolidated into two high-level tools: `rename_symbol` for individual operations and `batch_rename` for multiple simultaneous changes. Both tools utilize a shared internal logic class, `RenameSymbolCore`, to perform the actual database mutations [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:107-117]().

### Supported Target Types
The tools categorize renames into three primary types:
1.  **Function**: Renames a function and optionally moves it into a different namespace using C++ style qualifiers (e.g., `Namespace::SubName::Function`) [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:68-69]().
2.  **Data**: Renames a label or data defined at a specific memory address [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:68-69]().
3.  **Variable**: Renames a local variable or parameter within a function's scope, requiring decompiler synchronization [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:68-69]().

**Sources:** [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:35-84](), [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java:43-87]()

---

## Core Rename Logic (RenameSymbolCore)

The `RenameSymbolCore` class serves as the engine for all symbol modifications. It abstracts the underlying Ghidra API calls and ensures that operations are performed within the appropriate transaction context.

### Tool Data Flow: From MCP Request to Ghidra DB

The following diagram illustrates how a natural language request to "rename a function" is processed through the MCP tool layer into the Ghidra database.

**Diagram: Rename Request Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MCP Client Request"] -- "JSON: {target_type: 'function', identifier: 'old_func', new_name: 'new_func'}" --> B["RenameSymbolTool"]
    end

    subgraph "Code Entity Space"
        B -- "execute()" --> C["RenameSymbolCore.renameOne"]
        C -- "Target: function" --> D["RenameSymbolCore.renameFunction"]
        
        subgraph "Ghidra Database Operations"
            D -- "findFunction" --> E["ghidra.program.model.listing.Function"]
            D -- "Namespace Resolution" --> F["ghidra.program.model.symbol.Namespace"]
            F -- "setName / setParent" --> G["ghidra.program.model.symbol.Symbol"]
        end
    end
```
**Sources:** [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:87-99](), [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:123-159]()

### Namespace and C++ Resolution
When renaming functions, `RenameSymbolCore` supports hierarchical namespaces. If the `new_name` contains `::`, the tool automatically:
1.  Parses the string into segments [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:234-245]().
2.  Traverses the `SymbolTable` to find or create the necessary `Namespace` objects [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:250-265]().
3.  Moves the function symbol into the final resolved namespace [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:270-285]().

**Sources:** [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:214-300]()

---

## Variable Renaming & Decompiler Integration

Renaming local variables is more complex than global symbols because it requires interaction with the Ghidra Decompiler's `HighSymbol` structures.

### HighSymbol Handling
To rename a variable, the tool must:
1.  Invoke the `DecompInterface` to generate a `HighFunction` for the target function [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:445-460]().
2.  Iterate through the `LocalSymbolMap` to find a `HighSymbol` matching the provided `variable_name` [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:470-485]().
3.  Use `HighFunctionDBUtil.updateDBVariable` to commit the name change to the database [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:490-505]().

### SwingEDT Requirements
Because the Decompiler is not thread-safe and often interacts with UI components, variable renames must be executed on the Swing Event Dispatch Thread (EDT). The tool uses `SwingUtilities.invokeAndWait` to ensure the decompiler task runs in the correct thread context while blocking the MCP tool execution until completion [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:420-435]().

**Sources:** [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:411-515]()

---

## Batch Rename Tool (RenameSymbolBatchTool)

The `batch_rename` tool allows for efficient bulk updates. It is specifically optimized for variable renaming to avoid the "renumbering" issue (where renaming one variable causes the decompiler to shift the IDs of others).

### Execution Strategy
1.  **Grouping**: Variable renames are grouped by function [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java:115-116]().
2.  **Single-Pass Decompilation**: For each function, the tool performs a single decompiler pass and applies all requested variable changes to that function's `HighSymbol` map at once [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java:171-180]().
3.  **Partial Success Reporting**: The tool returns a JSON array where each entry contains the success status and error message for a specific item in the batch [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java:111-122]().

**Diagram: Batch Variable Rename Flow**
```mermaid
graph LR
    subgraph "Input Batch"
        R1["Rename Var 'a' in Func1"]
        R2["Rename Var 'b' in Func1"]
        R3["Rename Var 'x' in Func2"]
    end

    subgraph "RenameSymbolBatchTool Logic"
        R1 & R2 --> G1["Group: Func1"]
        R3 --> G2["Group: Func2"]
        
        G1 -- "Single Decompile" --> P1["Apply All to Func1"]
        G2 -- "Single Decompile" --> P2["Apply All to Func2"]
    end

    subgraph "Results"
        P1 --> RES1["Result Index 0: Success"]
        P1 --> RES2["Result Index 1: Success"]
        P2 --> RES3["Result Index 2: Failure (Not Found)"]
    end
```
**Sources:** [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java:91-185](), [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:189-210]()

---

## Summary of MCP Tools

| Tool Name | Class | Purpose | Key Arguments |
| :--- | :--- | :--- | :--- |
| `rename_symbol` | `RenameSymbolTool` | Rename a single entity | `target_type`, `identifier`, `new_name` |
| `batch_rename` | `RenameSymbolBatchTool` | Perform multiple renames | `renames` (array of objects) |

### Implementation Details
*   **Idempotency**: Both tools are marked as idempotent (`isIdempotent() == true`), meaning repeating the same rename operation with the same parameters will not result in an error or different state if the name is already set [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:47-49](), [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java:37-40]().
*   **Destructive**: These tools are not read-only (`isReadOnly() == false`) as they modify the Ghidra Program Database [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:42-44](), [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java:32-34]().

**Sources:** [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:39-60](), [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java:27-50]()

---

# Page: Data Type & Structure Tools

# Data Type & Structure Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/ghidrassistmcp/tools/CommentsTool.java](src/main/java/ghidrassistmcp/tools/CommentsTool.java)
- [src/main/java/ghidrassistmcp/tools/CreateDataVarTool.java](src/main/java/ghidrassistmcp/tools/CreateDataVarTool.java)
- [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java](src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java)
- [src/main/java/ghidrassistmcp/tools/GetDataTypeTool.java](src/main/java/ghidrassistmcp/tools/GetDataTypeTool.java)
- [src/main/java/ghidrassistmcp/tools/GetEntryPointsTool.java](src/main/java/ghidrassistmcp/tools/GetEntryPointsTool.java)
- [src/main/java/ghidrassistmcp/tools/GetFunctionStackLayoutTool.java](src/main/java/ghidrassistmcp/tools/GetFunctionStackLayoutTool.java)
- [src/main/java/ghidrassistmcp/tools/ListDataTypesTool.java](src/main/java/ghidrassistmcp/tools/ListDataTypesTool.java)
- [src/main/java/ghidrassistmcp/tools/SetDataTypeTool.java](src/main/java/ghidrassistmcp/tools/SetDataTypeTool.java)
- [src/main/java/ghidrassistmcp/tools/SetFunctionPrototypeTool.java](src/main/java/ghidrassistmcp/tools/SetFunctionPrototypeTool.java)
- [src/main/java/ghidrassistmcp/tools/StructTool.java](src/main/java/ghidrassistmcp/tools/StructTool.java)
- [src/main/java/ghidrassistmcp/tools/TypesTool.java](src/main/java/ghidrassistmcp/tools/TypesTool.java)
- [src/main/java/ghidrassistmcp/tools/VariablesTool.java](src/main/java/ghidrassistmcp/tools/VariablesTool.java)

</details>



The Data Type and Structure tools provide a comprehensive suite for inspecting, creating, and modifying data definitions within the Ghidra program database. These tools bridge the gap between high-level C-style definitions and the underlying Ghidra `DataTypeManager` (DTM) and `Listing` models.

## Tool Overview

The tools are primarily consolidated into two main interfaces: `struct` (for complex aggregate types) and `types` (for general type management).

| Tool | Class | Description |
| :--- | :--- | :--- |
| `struct` | `StructTool` | High-level structure manipulation (C-parser integration, field xrefs, auto-creation). |
| `types` | `TypesTool` | General operations: list, get, set, create (struct/enum/typedef), and delete. |
| `variables` | `VariablesTool` | Local variable and function signature management. |
| `create_data_var` | `CreateDataVarTool` | Instantiates a data type at a specific memory address. |

**Sources:** [src/main/java/ghidrassistmcp/tools/StructTool.java:63-63](), [src/main/java/ghidrassistmcp/tools/TypesTool.java:30-30](), [src/main/java/ghidrassistmcp/tools/VariablesTool.java:33-33](), [src/main/java/ghidrassistmcp/tools/CreateDataVarTool.java:14-14]()

## Natural Language to Code Entity Space

The following diagram maps natural language requests from an AI assistant to the specific Java classes and Ghidra API components that handle them.

### Type Resolution Flow
"Find the definition of `MyStruct`" → `TypesTool` → `DataTypeManager.getDataType()`
"Change the local variable `v1` to `int`" → `VariablesTool` → `HighFunctionDBUtil.updateDBVariable()`

### Structural Modification Diagram
Title: Structure Modification Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_REQ["'Create a struct named Foo with an int and a char'"]
    end

    subgraph "Code Entity Space (GhidrAssistMCP)"
        TOOL["StructTool (execute)"]
        CPARSER["Ghidra CParser"]
        SNAP["StructureSnapshot"]
    end

    subgraph "Ghidra Core"
        DTM["DataTypeManager"]
        STRUCT["StructureDataType"]
    end

    NL_REQ -->|JSON arguments| TOOL
    TOOL -->|c_definition| CPARSER
    CPARSER -->|Parsed Types| SNAP
    SNAP -->|Transaction| DTM
    DTM -->|Persistence| STRUCT
```
**Sources:** [src/main/java/ghidrassistmcp/tools/StructTool.java:171-179](), [src/main/java/ghidrassistmcp/tools/StructTool.java:81-89](), [src/main/java/ghidrassistmcp/tools/TypesTool.java:71-86]()

## StructTool: Advanced Structure Management

`StructTool` is a complex tool that manages `Structure` types through several specialized actions. It is marked as `isLongRunning()` because actions like `auto_create` and `field_xrefs` require decompilation of multiple functions.

### Key Actions
*   **create/modify**: Uses the Ghidra `CParser` to convert C-style strings into Ghidra `DataType` objects [src/main/java/ghidrassistmcp/tools/StructTool.java:171-179]().
*   **auto_create**: Leverages `FillOutStructureHelper` to automatically infer structure fields based on pointer offsets used in decompiled code.
*   **field_xrefs**: Scans the decompiler's `ClangToken` tree to find where specific structure fields are accessed (READ/WRITE) across the entire program [src/main/java/ghidrassistmcp/tools/StructTool.java:94-110]().

### Snapshot Pattern
To ensure atomicity during complex modifications, `StructTool` uses a `StructureSnapshot` [src/main/java/ghidrassistmcp/tools/StructTool.java:81-89](). It captures the state of a structure before applying changes, allowing the tool to calculate differences or merge new fields without corrupting the existing `DataTypeManager` state during a transaction.

**Sources:** [src/main/java/ghidrassistmcp/tools/StructTool.java:65-89](), [src/main/java/ghidrassistmcp/tools/StructTool.java:124-127]()

## TypesTool: General Type Operations

`TypesTool` serves as the primary CRUD interface for the Ghidra `DataTypeManager`.

### Transaction Management
All destructive operations (create, delete, set) are wrapped in Ghidra transactions. For example, the `delete` action starts a transaction, attempts to remove the type from the DTM, and clears the `GhidrAssistMCPBackend` cache upon success.

```java
int txId = currentProgram.startTransaction("Delete Data Type");
try {
    boolean removed = dtm.remove(target);
    if (removed && backend != null) {
        backend.clearCache();
    }
    // ...
} finally {
    currentProgram.endTransaction(txId, committed);
}
```
**Sources:** [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:115-142](), [src/main/java/ghidrassistmcp/tools/TypesTool.java:83-83]()

### Type Resolution Logic
When a user provides a type name without a category, the tools follow a specific resolution priority:
1.  Exact match in the specified category (if provided) [src/main/java/ghidrassistmcp/tools/GetDataTypeTool.java:77-80]().
2.  Absolute path lookup (e.g., `/winnt.h/HWND`) [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:180-186]().
3.  Global search across all categories in the program's DTM [src/main/java/ghidrassistmcp/tools/GetDataTypeTool.java:88-97]().

**Sources:** [src/main/java/ghidrassistmcp/tools/GetDataTypeTool.java:73-97](), [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:165-195]()

## Variable & Prototype Management

The `VariablesTool` handles the "High" (Decompiler) and "Low" (Listing) variable representations.

### Retyping and Renaming
Retyping local variables requires interaction with the `HighFunction` and `HighSymbol` objects returned by the decompiler. Changes are persisted back to the database using `HighFunctionDBUtil.updateDBVariable()` [src/main/java/ghidrassistmcp/tools/VariablesTool.java:24-27]().

### Function Prototypes
The `set_prototype` action uses `ApplyFunctionSignatureCmd` to parse a C-style signature and apply it to a function at a specific address. This operation is performed on the Swing Event Dispatch Thread (EDT) using `SwingUtilities.invokeAndWait()` to ensure UI synchronization [src/main/java/ghidrassistmcp/tools/SetFunctionPrototypeTool.java:131-132]().

**Sources:** [src/main/java/ghidrassistmcp/tools/VariablesTool.java:113-120](), [src/main/java/ghidrassistmcp/tools/SetFunctionPrototypeTool.java:117-140]()

## Data Flow: create_data_var

The `create_data_var` tool implements the instantiation of a type into memory.

Title: Data Variable Creation Flow
```mermaid
graph LR
    subgraph "Input"
        ADDR["Address String"]
        TYPE["Type Name"]
    end

    subgraph "Processing (CreateDataVarTool)"
        PARSE["AddressFactory.getAddress()"]
        LOOKUP["DTM.getDataType()"]
        CLEAR["Listing.clearCodeUnits()"]
        CREATE["Listing.createData()"]
    end

    subgraph "Database Impact"
        DB_DATA["Defined Data Unit"]
        DB_SYM["Label (Optional)"]
    end

    ADDR --> PARSE
    TYPE --> LOOKUP
    PARSE --> CLEAR
    LOOKUP --> CREATE
    CLEAR --> CREATE
    CREATE --> DB_DATA
    CREATE --> DB_SYM
```
**Sources:** [src/main/java/ghidrassistmcp/tools/CreateDataVarTool.java:40-82](), [src/main/java/ghidrassistmcp/tools/SetDataTypeTool.java:107-122]()

---

# Page: Cross-Reference & Search Tools

# Cross-Reference & Search Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/tools/ListDataTool.java](src/main/java/ghidrassistmcp/tools/ListDataTool.java)
- [src/main/java/ghidrassistmcp/tools/ListExportsTool.java](src/main/java/ghidrassistmcp/tools/ListExportsTool.java)
- [src/main/java/ghidrassistmcp/tools/ListNamespacesTool.java](src/main/java/ghidrassistmcp/tools/ListNamespacesTool.java)
- [src/main/java/ghidrassistmcp/tools/ListSegmentsTool.java](src/main/java/ghidrassistmcp/tools/ListSegmentsTool.java)
- [src/main/java/ghidrassistmcp/tools/ListStringsTool.java](src/main/java/ghidrassistmcp/tools/ListStringsTool.java)
- [src/main/java/ghidrassistmcp/tools/ProgramInfoTool.java](src/main/java/ghidrassistmcp/tools/ProgramInfoTool.java)
- [src/main/java/ghidrassistmcp/tools/SearchBytesTool.java](src/main/java/ghidrassistmcp/tools/SearchBytesTool.java)
- [src/main/java/ghidrassistmcp/tools/SearchStringsTool.java](src/main/java/ghidrassistmcp/tools/SearchStringsTool.java)
- [src/main/java/ghidrassistmcp/tools/XrefsTool.java](src/main/java/ghidrassistmcp/tools/XrefsTool.java)

</details>



The Cross-Reference and Search tools provide the capability to navigate the program's relational structure and locate specific data or code patterns. These tools bridge the gap between isolated code entities by exposing how they interact (xrefs), where they reside (namespaces/segments), and what literal data they contain (strings/bytes).

## Cross-Reference Analysis (XrefsTool)

The `XrefsTool` is a consolidated tool that handles all reference-related queries, replacing the need for separate `xrefs_to`, `xrefs_from`, and `function_xrefs` implementations [src/main/java/ghidrassistmcp/tools/XrefsTool.java:22-25](). It supports both address-based lookups and high-level function call-graph traversal.

### Call Graph Traversal
When the `include_calls` parameter is set to `true`, the tool performs a recursive search of callers and callees up to a maximum depth of 5 [src/main/java/ghidrassistmcp/tools/XrefsTool.java:114-123](). This is particularly useful for mapping out the impact of a specific function within the larger binary.

### Implementation Logic
1.  **Input Resolution**: The tool accepts either an `address` string or a `function` name [src/main/java/ghidrassistmcp/tools/XrefsTool.java:108-112]().
2.  **Directionality**: Users can specify `to`, `from`, or `both` to filter the type of references returned [src/main/java/ghidrassistmcp/tools/XrefsTool.java:99-105]().
3.  **Reference Retrieval**:
    *   For addresses, it uses `program.getReferenceManager().getReferencesTo(address)` [src/main/java/ghidrassistmcp/tools/XrefsTool.java:161-161]().
    *   For functions, it identifies the entry point and retrieves references to that specific address [src/main/java/ghidrassistmcp/tools/XrefsTool.java:208-212]().

### Data Flow: Natural Language to Reference Space
This diagram illustrates how a natural language request for "who calls this function" is translated into Ghidra API calls.

**Xrefs Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Request: 'Find callers of main'"] -- "JSON Arguments" --> B["XrefsTool.execute()"]
    end

    subgraph "Code Entity Space"
        B -- "function: 'main'" --> C["FunctionManager.getFunctions()"]
        C -- "Function Object" --> D["Function.getEntryPoint()"]
        D -- "Address" --> E["ReferenceManager.getReferencesTo()"]
        E -- "ReferenceIterator" --> F["Reference.getFromAddress()"]
    end

    subgraph "Result Space"
        F -- "Address List" --> G["McpSchema.CallToolResult"]
    end
```
Sources: [src/main/java/ghidrassistmcp/tools/XrefsTool.java:80-134](), [src/main/java/ghidrassistmcp/tools/XrefsTool.java:159-178]()

---

## String & Data Discovery

### ListStringsTool (`get_strings`)
This tool iterates through all defined data in the program to identify string literals. It applies a `min_length` filter (defaulting to 4) and supports an optional `filter` string for substring matching [src/main/java/ghidrassistmcp/tools/ListStringsTool.java:56-59]().
*   **Implementation**: It uses `currentProgram.getListing().getDefinedData(true)` to get a `DataIterator` [src/main/java/ghidrassistmcp/tools/ListStringsTool.java:84-84]().
*   **Extraction**: It parses Ghidra's default value representation (e.g., stripping quotes from `"Hello World"`) via `extractStringText` [src/main/java/ghidrassistmcp/tools/ListStringsTool.java:150-162]().

### SearchStringsTool (`search_strings`)
Unlike `get_strings`, which lists strings based on location/length, `search_strings` is optimized for pattern matching. It supports case-insensitive searches and returns the address and content of matching strings [src/main/java/ghidrassistmcp/tools/SearchStringsTool.java:18-31]().

### ListDataTool (`get_data_vars`)
This tool provides a broader view of the program's data, listing all defined data elements regardless of whether they are strings. It can be filtered by `data_type_filter` (e.g., "pointer" or "undefined4") [src/main/java/ghidrassistmcp/tools/ListDataTool.java:27-38]().

**Data Discovery Mapping**
```mermaid
graph LR
    subgraph "MCP Tool Layer"
        T1["ListStringsTool"]
        T2["SearchStringsTool"]
        T3["ListDataTool"]
    end

    subgraph "Ghidra API Layer"
        API1["Listing.getDefinedData()"]
        API2["Data.hasStringValue()"]
        API3["Data.getDataType()"]
    end

    T1 --> API1
    T1 --> API2
    T2 --> API1
    T3 --> API1
    T3 --> API3
```
Sources: [src/main/java/ghidrassistmcp/tools/ListStringsTool.java:84-93](), [src/main/java/ghidrassistmcp/tools/ListDataTool.java:69-79]()

---

## Binary Pattern & Structure Tools

### SearchBytesTool (`search_bytes`)
The `SearchBytesTool` allows for low-level memory scanning using hex patterns and wildcards (`??` or `**`) [src/main/java/ghidrassistmcp/tools/SearchBytesTool.java:27-29]().
*   **Pattern Parsing**: The `parsePattern` method converts a hex string into two byte arrays: the `searchBytes` and a `searchMask` where wildcards are represented by `0x00` in the mask [src/main/java/ghidrassistmcp/tools/SearchBytesTool.java:135-168]().
*   **Execution**: It calls `memory.findBytes(addr, endAddr, searchBytes, searchMask, ...)` to perform the actual search [src/main/java/ghidrassistmcp/tools/SearchBytesTool.java:96-96]().

### ListNamespacesTool (`get_namespaces`)
Lists all user-defined namespaces in the program. It iterates through the symbol table to find unique `Namespace` objects that are not the global namespace [src/main/java/ghidrassistmcp/tools/ListNamespacesTool.java:63-73](). It also provides a count of symbols contained within each namespace [src/main/java/ghidrassistmcp/tools/ListNamespacesTool.java:98-107]().

### ListSegmentsTool (`get_segments`)
Provides a high-level view of the program's memory layout by listing all `MemoryBlock` objects [src/main/java/ghidrassistmcp/tools/ListSegmentsTool.java:61-61](). It reports the start/end addresses, size, and permissions (R, W, X) for each segment [src/main/java/ghidrassistmcp/tools/ListSegmentsTool.java:69-80]().

---

## Tool Summary Table

| Tool Name | Class | Key Parameters | Purpose |
| :--- | :--- | :--- | :--- |
| `xrefs` | `XrefsTool` | `address`, `function`, `direction`, `depth` | Find references to/from code or data. |
| `get_strings` | `ListStringsTool` | `min_length`, `filter`, `limit` | List all strings found in the binary. |
| `search_strings`| `SearchStringsTool` | `pattern`, `case_sensitive` | Search for specific string content. |
| `search_bytes` | `SearchBytesTool` | `pattern` (hex + `??`) | Scan memory for byte patterns. |
| `get_data_vars` | `ListDataTool` | `data_type_filter` | List defined data elements/variables. |
| `get_namespaces`| `ListNamespacesTool`| `offset`, `limit` | List code/symbol namespaces. |
| `get_segments` | `ListSegmentsTool` | `offset`, `limit` | List memory blocks and permissions. |
| `get_exports` | `ListExportsTool` | `offset`, `limit` | List global symbols and functions. |

Sources: [src/main/java/ghidrassistmcp/tools/XrefsTool.java:44-76](), [src/main/java/ghidrassistmcp/tools/ListStringsTool.java:36-45](), [src/main/java/ghidrassistmcp/tools/SearchBytesTool.java:32-39](), [src/main/java/ghidrassistmcp/tools/ListNamespacesTool.java:32-38](), [src/main/java/ghidrassistmcp/tools/ListSegmentsTool.java:30-38](), [src/main/java/ghidrassistmcp/tools/ListExportsTool.java:32-39]()

---

# Page: Annotation & Modification Tools

# Annotation & Modification Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/ghidrassistmcp/tools/BookmarksTool.java](src/main/java/ghidrassistmcp/tools/BookmarksTool.java)
- [src/main/java/ghidrassistmcp/tools/ClassTool.java](src/main/java/ghidrassistmcp/tools/ClassTool.java)
- [src/main/java/ghidrassistmcp/tools/CommentsTool.java](src/main/java/ghidrassistmcp/tools/CommentsTool.java)
- [src/main/java/ghidrassistmcp/tools/CreateDataVarTool.java](src/main/java/ghidrassistmcp/tools/CreateDataVarTool.java)
- [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java](src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java)
- [src/main/java/ghidrassistmcp/tools/GetEntryPointsTool.java](src/main/java/ghidrassistmcp/tools/GetEntryPointsTool.java)
- [src/main/java/ghidrassistmcp/tools/GetFunctionStackLayoutTool.java](src/main/java/ghidrassistmcp/tools/GetFunctionStackLayoutTool.java)
- [src/main/java/ghidrassistmcp/tools/SetCommentTool.java](src/main/java/ghidrassistmcp/tools/SetCommentTool.java)
- [src/main/java/ghidrassistmcp/tools/SetLocalVariableTypeTool.java](src/main/java/ghidrassistmcp/tools/SetLocalVariableTypeTool.java)

</details>



The **Annotation & Modification Tools** subsystem provides the Model Context Protocol (MCP) interface for enriching the Ghidra program database with human-readable metadata and structural organization. These tools allow AI assistants to create, retrieve, and manage comments, bookmarks, and C++ class structures within the binary analysis context.

## Overview of Annotation Tools

The tools in this category bridge the gap between raw binary analysis and high-level understanding by allowing persistent annotations. They are primarily implemented in the `ghidrassistmcp.tools` package and interact directly with Ghidra's `Listing`, `BookmarkManager`, and `SymbolTable` [src/main/java/ghidrassistmcp/tools/CommentsTool.java:10-17](), [src/main/java/ghidrassistmcp/tools/BookmarksTool.java:10-14]().

### Natural Language to Code Entity Mapping (Annotations)

This diagram illustrates how natural language requests for annotations are routed to specific Ghidra API entities.

**Annotation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_REQ["'Add a note about this logic'"]
        NL_REQ_2["'What does this function do?'"]
    end

    subgraph "MCP Tool Layer"
        CT["CommentsTool (comments)"]
        BT["BookmarksTool (bookmarks)"]
    end

    subgraph "Ghidra Code Entity Space"
        CU["CodeUnit (Disassembly)"]
        FUNC["Function (Decompiler)"]
        BM["Bookmark (Navigation)"]
    end

    NL_REQ --> BT
    NL_REQ_2 --> CT
    CT -- "setComment()" --> FUNC
    CT -- "setComment(type, text)" --> CU
    BT -- "setBookmark(addr, type, cat, comm)" --> BM
```
Sources: [src/main/java/ghidrassistmcp/tools/CommentsTool.java:23-43](), [src/main/java/ghidrassistmcp/tools/BookmarksTool.java:21-42]()

---

## Comment Management

### CommentsTool
The `CommentsTool` is a consolidated tool that manages all types of Ghidra comments. It replaces the legacy `SetCommentTool` by providing a unified interface for `get`, `set`, `list`, and `remove` actions [src/main/java/ghidrassistmcp/tools/CommentsTool.java:20-23]().

*   **Supported Comment Types**: `eol` (End of Line), `pre` (Pre-comment), `post` (Post-comment), `plate` (Plate comment), and `repeatable` [src/main/java/ghidrassistmcp/tools/CommentsTool.java:66-71]().
*   **Function vs. Address**: The tool intelligently handles function-level comments (which appear in the Decompiler) and address-level comments (which appear in the Disassembly) [src/main/java/ghidrassistmcp/tools/CommentsTool.java:107-109]().

| Action | Target | Description |
| :--- | :--- | :--- |
| `get` | `address` or `function_name` | Retrieves a specific comment [src/main/java/ghidrassistmcp/tools/CommentsTool.java:107-148](). |
| `set` | `address` or `function_name` | Sets or updates a comment within a transaction [src/main/java/ghidrassistmcp/tools/CommentsTool.java:150-205](). |
| `list` | `function_name` | Iterates through all `CodeUnit` objects in a function to find comments [src/main/java/ghidrassistmcp/tools/CommentsTool.java:207-251](). |
| `remove` | `address` | Clears a specific comment type at an address [src/main/java/ghidrassistmcp/tools/CommentsTool.java:253-294](). |

Sources: [src/main/java/ghidrassistmcp/tools/CommentsTool.java:46-74](), [src/main/java/ghidrassistmcp/tools/CommentsTool.java:77-105]()

---

## Bookmarks Management

### BookmarksTool
The `BookmarksTool` allows users to manage Ghidra bookmarks, which are used for navigation and marking points of interest [src/main/java/ghidrassistmcp/tools/BookmarksTool.java:21-42]().

*   **Actions**: `list`, `set`, and `remove` [src/main/java/ghidrassistmcp/tools/BookmarksTool.java:51]().
*   **Implementation**: It uses the `BookmarkManager` from the current `Program` [src/main/java/ghidrassistmcp/tools/BookmarksTool.java:89]().
*   **Transactions**: Adding (`set`) or deleting (`remove`) bookmarks are wrapped in Ghidra transactions to ensure database integrity [src/main/java/ghidrassistmcp/tools/BookmarksTool.java:194-201]().

Sources: [src/main/java/ghidrassistmcp/tools/BookmarksTool.java:45-71](), [src/main/java/ghidrassistmcp/tools/BookmarksTool.java:74-106]()

---

## C++ Class & Object Orientation Tools

The `ClassTool` and related utilities provide a high-level view of C++ constructs discovered during analysis. They consolidate class discovery, member inspection, and vtable analysis [src/main/java/ghidrassistmcp/tools/ClassTool.java:33-39]().

### Natural Language to Code Entity Mapping (OOP)

This diagram shows how OOP-related requests map to Ghidra's symbol and namespace hierarchy.

**Class Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ_LIST["'List all classes'"]
        REQ_INFO["'Show me the vtable for ClassA'"]
    end

    subgraph "MCP Tool Layer"
        CLT["ClassTool (classes)"]
    end

    subgraph "Ghidra Code Entity Space"
        NS["Namespace (SymbolType.CLASS)"]
        SYM["SymbolTable"]
        VT["VTable (Data/Function Pointers)"]
        METH["Function (within Namespace)"]
    end

    REQ_LIST --> CLT
    REQ_INFO --> CLT
    CLT -- "getSymbols(SymbolType.CLASS)" --> SYM
    SYM --> NS
    CLT -- "findMethods()" --> METH
    CLT -- "analyzeVTable()" --> VT
```
Sources: [src/main/java/ghidrassistmcp/tools/ClassTool.java:184-187](), [src/main/java/ghidrassistmcp/tools/ClassTool.java:197-228](), [src/main/java/ghidrassistmcp/tools/ClassTool.java:250-320]()

### ClassTool Implementation Details
The `ClassTool` uses a discriminator `action` parameter to switch between listing and detailed inspection [src/main/java/ghidrassistmcp/tools/ClassTool.java:152-156]().

1.  **`list` Action**: Iterates through the `SymbolTable` looking for symbols of type `SymbolType.CLASS` [src/main/java/ghidrassistmcp/tools/ClassTool.java:206-215](). It supports pattern filtering and pagination via `offset` and `limit` [src/main/java/ghidrassistmcp/tools/ClassTool.java:160-161]().
2.  **`get_info` Action**: Performs deep analysis of a specific class namespace [src/main/java/ghidrassistmcp/tools/ClassTool.java:250-265]().
    *   **Method Discovery**: Identifies functions belonging to the class namespace [src/main/java/ghidrassistmcp/tools/ClassTool.java:340-360]().
    *   **VTable Analysis**: Attempts to locate virtual function tables by searching for symbols containing "vtable" or identifying pointers to function arrays [src/main/java/ghidrassistmcp/tools/ClassTool.java:370-420]().
    *   **Member Categorization**: Uses `ClassMemberInfo` to track whether a member is a method, field, vtable, or static member [src/main/java/ghidrassistmcp/tools/ClassTool.java:45-52]().

Sources: [src/main/java/ghidrassistmcp/tools/ClassTool.java:167-193](), [src/main/java/ghidrassistmcp/tools/ClassTool.java:33-39]()

---

## Tool Summary Table

| Tool Name | Class | Read-Only | Long-Running | Description |
| :--- | :--- | :--- | :--- | :--- |
| `comments` | `CommentsTool` | No | No | Consolidated get/set/list/remove for comments. [src/main/java/ghidrassistmcp/tools/CommentsTool.java:23-43]() |
| `bookmarks` | `BookmarksTool` | No | No | Manage bookmarks (list, set, remove). [src/main/java/ghidrassistmcp/tools/BookmarksTool.java:21-42]() |
| `classes` | `ClassTool` | Yes | Yes | List classes or get detailed class info (methods, vtables). [src/main/java/ghidrassistmcp/tools/ClassTool.java:40-147]() |
| `create_data_var` | `CreateDataVarTool` | No | No | Define a data variable (e.g., struct, int) at an address. [src/main/java/ghidrassistmcp/tools/CreateDataVarTool.java:14-26]() |
| `set_local_variable_type` | `SetLocalVariableTypeTool` | No | No | Sets the type of a local variable within a function. [src/main/java/ghidrassistmcp/tools/SetLocalVariableTypeTool.java:26-46]() |

Sources: [src/main/java/ghidrassistmcp/tools/CommentsTool.java:23-43](), [src/main/java/ghidrassistmcp/tools/BookmarksTool.java:21-42](), [src/main/java/ghidrassistmcp/tools/ClassTool.java:125-132](), [src/main/java/ghidrassistmcp/tools/CreateDataVarTool.java:17-26](), [src/main/java/ghidrassistmcp/tools/SetLocalVariableTypeTool.java:29-46]()

---

# Page: Async Task Management Tools

# Async Task Management Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/tasks/McpTask.java](src/main/java/ghidrassistmcp/tasks/McpTask.java)
- [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java](src/main/java/ghidrassistmcp/tasks/McpTaskManager.java)
- [src/main/java/ghidrassistmcp/tools/CancelTaskTool.java](src/main/java/ghidrassistmcp/tools/CancelTaskTool.java)
- [src/main/java/ghidrassistmcp/tools/GetTaskStatusTool.java](src/main/java/ghidrassistmcp/tools/GetTaskStatusTool.java)
- [src/main/java/ghidrassistmcp/tools/ListTasksTool.java](src/main/java/ghidrassistmcp/tools/ListTasksTool.java)

</details>



This page documents the tools and infrastructure used to manage long-running asynchronous operations within GhidrAssistMCP. When a tool is flagged as long-running, the system transitions from a synchronous execution model to an asynchronous lifecycle involving task IDs, polling, and lifecycle management.

## Overview of Async Lifecycle

Tools that implement `McpTool` can be marked as long-running via the `isLongRunning()` flag. When such a tool is invoked, the `GhidrAssistMCPBackend` submits the execution to the `McpTaskManager` [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:63-91](). Instead of the final tool result, the client immediately receives a `taskId`. The client must then use the management tools described below to monitor progress or retrieve the final output.

### Task States
An asynchronous task moves through several states defined in `McpTask.Status` [src/main/java/ghidrassistmcp/tasks/McpTask.java:20-26]():
*   **PENDING**: The task is queued in the thread pool but has not started execution.
*   **RUNNING**: The task is currently being processed by a worker thread.
*   **COMPLETED**: The task finished successfully and the result is available.
*   **FAILED**: An exception occurred during execution.
*   **CANCELLED**: The task was manually terminated via `CancelTaskTool`.

### Data Flow: Async Execution

The following diagram illustrates the interaction between the MCP Client, the Backend, and the Task Management components.

**Async Task Lifecycle and Tool Association**
```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Backend as "GhidrAssistMCPBackend"
    participant Manager as "McpTaskManager"
    participant Task as "McpTask (Entity)"

    Client->>Backend: callTool(long_running_tool)
    Backend->>Manager: submitTask(toolName, args, executor)
    Manager->>Task: new McpTask(UUID)
    Manager-->>Backend: taskId
    Backend-->>Client: Return taskId
    
    Note over Manager, Task: Execution in Background Thread
    
    loop Polling
        Client->>Backend: callTool(get_task_status, taskId)
        Backend->>Manager: getTask(taskId)
        Manager-->>Backend: McpTask Status/Result
        Backend-->>Client: Status Summary or Final Result
    end
```
Sources: [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:63-91](), [src/main/java/ghidrassistmcp/tasks/McpTask.java:15-51](), [src/main/java/ghidrassistmcp/tools/GetTaskStatusTool.java:47-79]()

---

## Task Management Tools

GhidrAssistMCP provides three primary tools for managing the lifecycle of background tasks.

### 1. get_task_status (GetTaskStatusTool)
This tool is the primary mechanism for polling. It requires a `task_id` and returns either a status summary or the actual tool result if execution has finished.

*   **Implementation**: `GetTaskStatusTool` [src/main/java/ghidrassistmcp/tools/GetTaskStatusTool.java:18]()
*   **Behavior**: 
    *   If the task is in `COMPLETED` state, it returns the stored `McpSchema.CallToolResult` [src/main/java/ghidrassistmcp/tools/GetTaskStatusTool.java:71-73]().
    *   If the task is in any other state, it returns a text summary including progress percentage and messages [src/main/java/ghidrassistmcp/tools/GetTaskStatusTool.java:76-78]().

### 2. cancel_task (CancelTaskTool)
Allows a client to terminate a `PENDING` or `RUNNING` task.

*   **Implementation**: `CancelTaskTool` [src/main/java/ghidrassistmcp/tools/CancelTaskTool.java:17]()
*   **Behavior**: 
    *   It retrieves the `Future<?>` associated with the task from `McpTaskManager` and calls `future.cancel(true)` [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:162-165]().
    *   The task state is transitioned to `CANCELLED` [src/main/java/ghidrassistmcp/tasks/McpTask.java:150-156]().
    *   Tasks already in a terminal state (`COMPLETED`, `FAILED`) cannot be cancelled [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:158-160]().

### 3. list_tasks (ListTasksTool)
Provides a directory of all tasks currently managed by the system, with optional filtering.

*   **Implementation**: `ListTasksTool` [src/main/java/ghidrassistmcp/tools/ListTasksTool.java:18]()
*   **Parameters**: Accepts an optional `status` filter (e.g., "RUNNING", "FAILED") [src/main/java/ghidrassistmcp/tools/ListTasksTool.java:31-41]().
*   **Output**: Returns a summary of task counts by state and a detailed list of individual task metadata [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:188-203]().

Sources: [src/main/java/ghidrassistmcp/tools/GetTaskStatusTool.java:1-80](), [src/main/java/ghidrassistmcp/tools/CancelTaskTool.java:1-79](), [src/main/java/ghidrassistmcp/tools/ListTasksTool.java:1-98]()

---

## Infrastructure: McpTaskManager

The `McpTaskManager` coordinates the execution and storage of async tasks.

### Thread Pool Configuration
The manager uses a fixed thread pool to prevent resource exhaustion.
*   **Default Size**: 4 threads [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:28]().
*   **Thread Naming**: Threads are named `MCP-Task-[ID]` and marked as daemon threads to ensure they do not prevent JVM shutdown [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:46-51]().

### Task Retention and Cleanup
To prevent memory leaks, the manager implements a retention policy:
*   **Retention Period**: Tasks are kept for 1 hour [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:29]().
*   **Cleanup Trigger**: The `cleanupOldTasks()` method is called every time a new task is submitted [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:66]().
*   **Logic**: Any task that reached a terminal state more than one hour ago is removed from the internal maps [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:220-230]().

### Class Relationship Diagram

This diagram maps the logical task management components to their specific Java classes and internal storage structures.

**Task Management Internal Structure**
```mermaid
classDiagram
    class GhidrAssistMCPBackend {
        +getTaskManager() McpTaskManager
    }
    class McpTaskManager {
        -Map tasks
        -Map taskFutures
        -ExecutorService executor
        +submitTask() McpTask
        +getTask() McpTask
        +cancelTask() boolean
        -cleanupOldTasks()
    }
    class McpTask {
        -String taskId
        -Status status
        -Instant createdAt
        -McpSchema.CallToolResult result
        +markStarted()
        +markCompleted()
        +toSummary() String
    }
    class Status {
        <<enumeration>>
        PENDING
        RUNNING
        COMPLETED
        FAILED
        CANCELLED
    }

    GhidrAssistMCPBackend --> McpTaskManager : "owns"
    McpTaskManager "1" *-- "many" McpTask : "tracks in ConcurrentHashMap"
    McpTask o-- Status : "state"
```
Sources: [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:26-53](), [src/main/java/ghidrassistmcp/tasks/McpTask.java:15-39](), [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:1-100]() (inferred context)

---

## Summary of Management Tools Schema

| Tool Name | Key Arguments | Purpose |
| :--- | :--- | :--- |
| `get_task_status` | `task_id` (String) | Poll for results or progress. Returns result if `COMPLETED`. |
| `cancel_task` | `task_id` (String) | Stop a `RUNNING` or `PENDING` task. |
| `list_tasks` | `status` (Enum, optional) | Debug/Audit tool to see all background operations. |

Sources: [src/main/java/ghidrassistmcp/tools/GetTaskStatusTool.java:31-37](), [src/main/java/ghidrassistmcp/tools/CancelTaskTool.java:35-41](), [src/main/java/ghidrassistmcp/tools/ListTasksTool.java:31-41]()

---

# Page: MCP Resources & Prompts

# MCP Resources & Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java](src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java](src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java)

</details>



This section provides an overview of the two non-tool primitives in the Model Context Protocol (MCP) supported by GhidrAssistMCP: **Resources** and **Prompts**. While Tools allow an AI to perform actions or mutate the program, Resources provide a way to expose static or structured data, and Prompts offer pre-configured analysis workflows that inject relevant program context into the LLM's conversation.

## Overview of Non-Tool Primitives

GhidrAssistMCP implements the MCP specification's support for data retrieval and templated interaction through the `McpResource` and `McpPrompt` interfaces. These are managed by the `GhidrAssistMCPBackend` [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:81-82]().

### Resource vs. Prompt vs. Tool

| Feature | MCP Tool | MCP Resource | MCP Prompt |
| :--- | :--- | :--- | :--- |
| **Purpose** | Execute actions/queries | Provide static/computed data | Pre-built LLM workflows |
| **Interaction** | Function call with arguments | URI-based lookup | Template selection |
| **State** | Can be destructive/mutating | Read-only | Context-injecting |
| **Addressing** | Tool Name (e.g., `get_code`) | URI (e.g., `ghidra://program/...`) | Prompt Name |

## MCP Resources

Resources in GhidrAssistMCP follow a standardized URI scheme to allow LLMs to "read" specific parts of a Ghidra program as if they were files or web pages. The primary URI scheme used is `ghidra://program/{name}/{resource_type}`.

The `McpResourceRegistry` handles the registration and resolution of these URIs [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:90-91](). Built-in resources include high-level metadata such as:
*   **Program Info**: General binary metadata.
*   **Function Lists**: A manifest of all functions in the program.
*   **Imports/Exports**: External dependencies and public symbols.
*   **Strings & Segments**: Memory layout and embedded string data.

For technical details on URI pattern matching and the `McpResource` interface, see **[MCP Resources](#4.1)**.

## MCP Prompts

Prompts are reusable templates that help the AI assistant perform complex reverse engineering tasks. Instead of the user manually copying and pasting code, a Prompt automatically gathers the necessary context (like the current function's decompiler output or cross-references) and formats it into a structured request for the LLM.

The `McpPromptRegistry` manages these templates [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:94-95](). Standard workflows include:
*   **Analyze Function**: General purpose analysis of logic.
*   **Identify Vulnerability**: Security-focused audit of a function.
*   **Trace Data Flow**: Tracking how data moves through the binary.

For details on how prompts receive program context and the list of available templates, see **[MCP Prompts](#4.2)**.

## System Interaction Diagram

The following diagram illustrates how the `GhidrAssistMCPBackend` bridges the gap between the Natural Language Space (MCP Client) and the Code Entity Space (Ghidra Program) using Resources and Prompts.

### Context Resolution Architecture
```mermaid
graph TD
    subgraph "Natural Language Space (MCP Client)"
        A["LLM / AI Assistant"]
        B["Resource URI (ghidra://...)"]
        C["Prompt Selection"]
    end

    subgraph "GhidrAssistMCP System"
        D["GhidrAssistMCPServer"]
        E["GhidrAssistMCPBackend"]
        F["McpResourceRegistry"]
        G["McpPromptRegistry"]
    end

    subgraph "Code Entity Space (Ghidra)"
        H["Program (Listing/Decompiler)"]
        I["Function (Address/Name)"]
        J["Symbol Table"]
    end

    A -->|GET Resource| B
    B --> D
    D --> E
    E --> F
    F -->|Resolve URI| H

    A -->|USE Prompt| C
    C --> D
    D --> E
    E --> G
    G -->|Inject Context| I
    G -->|Query Symbols| J
```
**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:81-95](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:120-125]()

## Registration Logic

Both primitives are registered during the initialization of the `GhidrAssistMCPBackend`. The server then exposes these capabilities to the client during the MCP `initialize` handshake.

### Component Mapping
```mermaid
classDiagram
    class GhidrAssistMCPBackend {
        -McpResourceRegistry resourceRegistry
        -McpPromptRegistry promptRegistry
        +registerBuiltinResources()
        +registerBuiltinPrompts()
    }
    class McpResource {
        <<interface>>
        +getUriPattern()
        +readContent(Program, Map)
    }
    class McpPrompt {
        <<interface>>
        +getName()
        +generatePrompt(Program, Map)
    }
    GhidrAssistMCPBackend *-- McpResource : manages
    GhidrAssistMCPBackend *-- McpPrompt : manages
```
**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:81-96](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:120-125]()

### Related Pages
*   **[MCP Resources](#4.1)**: Deep dive into the resource system, MIME types, and URI templates.
*   **[MCP Prompts](#4.2)**: Detailed catalog of analysis workflows and context injection strategies.

---

# Page: MCP Resources

# MCP Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/prompts/CompareFunctionsPrompt.java](src/main/java/ghidrassistmcp/prompts/CompareFunctionsPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/ReverseEngineerStructPrompt.java](src/main/java/ghidrassistmcp/prompts/ReverseEngineerStructPrompt.java)
- [src/main/java/ghidrassistmcp/resources/ExportsResource.java](src/main/java/ghidrassistmcp/resources/ExportsResource.java)
- [src/main/java/ghidrassistmcp/resources/FunctionListResource.java](src/main/java/ghidrassistmcp/resources/FunctionListResource.java)
- [src/main/java/ghidrassistmcp/resources/ImportsResource.java](src/main/java/ghidrassistmcp/resources/ImportsResource.java)
- [src/main/java/ghidrassistmcp/resources/McpResource.java](src/main/java/ghidrassistmcp/resources/McpResource.java)
- [src/main/java/ghidrassistmcp/resources/McpResourceRegistry.java](src/main/java/ghidrassistmcp/resources/McpResourceRegistry.java)
- [src/main/java/ghidrassistmcp/resources/ProgramInfoResource.java](src/main/java/ghidrassistmcp/resources/ProgramInfoResource.java)
- [src/main/java/ghidrassistmcp/resources/SegmentsResource.java](src/main/java/ghidrassistmcp/resources/SegmentsResource.java)
- [src/main/java/ghidrassistmcp/resources/StringsResource.java](src/main/java/ghidrassistmcp/resources/StringsResource.java)

</details>



The Model Context Protocol (MCP) Resources subsystem provides a mechanism for exposing static or semi-static data from Ghidra programs to AI models via a URI-based addressing scheme. Unlike **Tools**, which are designed for active analysis and modification, **Resources** represent data "at rest" within the Ghidra database, such as symbol tables, memory maps, and metadata.

## The McpResource Interface

All resources in GhidrassistMCP implement the `McpResource` interface [src/main/java/ghidrassistmcp/resources/McpResource.java:11-11](). This interface defines the contract for URI pattern matching, metadata reporting, and content retrieval.

| Method | Purpose |
| :--- | :--- |
| `getUriPattern()` | Returns the template URI (e.g., `ghidra://program/{name}/info`) [src/main/java/ghidrassistmcp/resources/McpResource.java:16-16](). |
| `canHandle(String uri)` | Determines if the resource implementation can process a specific URI instance [src/main/java/ghidrassistmcp/resources/McpResource.java:48-48](). |
| `extractParams(String uri)` | Parses variables (like `{name}`) from the URI into a Map [src/main/java/ghidrassistmcp/resources/McpResource.java:56-56](). |
| `readContent(Program, Map)` | Executes the Ghidra API calls to fetch data and return it as a string [src/main/java/ghidrassistmcp/resources/McpResource.java:40-40](). |
| `getMimeType()` | Returns the content type, typically `application/json` [src/main/java/ghidrassistmcp/resources/McpResource.java:31-31](). |

**Sources:** [src/main/java/ghidrassistmcp/resources/McpResource.java:1-57]()

## Resource Registry and Resolution

The `McpResourceRegistry` manages the lifecycle and lookup of all available resources. It uses a `ConcurrentHashMap` to store registered `McpResource` instances by name [src/main/java/ghidrassistmcp/resources/McpResourceRegistry.java:19-19]().

### Data Flow: Resource Retrieval
When an MCP client requests a resource via URI, the following flow occurs:

Title: MCP Resource Resolution Flow
```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Registry as "McpResourceRegistry"
    participant Res as "McpResource (e.g. ImportsResource)"
    participant Program as "Ghidra Program"

    Client->>Registry: readResource("ghidra://program/win32.exe/imports", program)
    Registry->>Res: canHandle("ghidra://program/win32.exe/imports")
    Note over Res: Matches URI_PATTERN
    Res-->>Registry: true
    Registry->>Res: extractParams(uri)
    Res-->>Registry: {name: "win32.exe"}
    Registry->>Res: readContent(program, params)
    Res->>Program: getSymbolTable().getSymbolIterator()
    Program-->>Res: SymbolIterator
    Res-->>Registry: JSON String (Import Table)
    Registry-->>Client: Resource Content
```

**Sources:** [src/main/java/ghidrassistmcp/resources/McpResourceRegistry.java:49-74](), [src/main/java/ghidrassistmcp/resources/ImportsResource.java:48-61]()

## Built-in Resources

GhidrassistMCP includes six built-in resources that provide a comprehensive view of a binary's structure. All built-in resources currently use the `application/json` MIME type [src/main/java/ghidrassistmcp/resources/ProgramInfoResource.java:41-41]().

### 1. ProgramInfoResource
Provides high-level metadata about the binary, including architecture, compiler specs, and analysis statistics.
*   **URI Pattern:** `ghidra://program/{name}/info` [src/main/java/ghidrassistmcp/resources/ProgramInfoResource.java:26-26]()
*   **Key Data:** Language ID, processor, endianness, memory range, and modification number [src/main/java/ghidrassistmcp/resources/ProgramInfoResource.java:67-103]().

### 2. FunctionListResource
Exposes a complete list of all functions identified in the program.
*   **URI Pattern:** `ghidra://program/{name}/functions` [src/main/java/ghidrassistmcp/resources/FunctionListResource.java:28-28]()
*   **Key Data:** Function names, entry point addresses, prototypes, thunk status, and parameter counts [src/main/java/ghidrassistmcp/resources/FunctionListResource.java:75-89]().

### 3. ImportsResource
Details the external symbols and libraries the program depends on.
*   **URI Pattern:** `ghidra://program/{name}/imports` [src/main/java/ghidrassistmcp/resources/ImportsResource.java:29-29]()
*   **Key Data:** Symbol name, address, type (Function/Label), and parent library (namespace) [src/main/java/ghidrassistmcp/resources/ImportsResource.java:80-96]().

### 4. ExportsResource
Lists symbols that the program makes available to other modules.
*   **URI Pattern:** `ghidra://program/{name}/exports` [src/main/java/ghidrassistmcp/resources/ExportsResource.java:29-29]()
*   **Key Data:** Global symbols marked as external entry points, including signatures [src/main/java/ghidrassistmcp/resources/ExportsResource.java:76-93]().

### 5. StringsResource
Aggregates all defined data that has a string representation.
*   **URI Pattern:** `ghidra://program/{name}/strings` [src/main/java/ghidrassistmcp/resources/StringsResource.java:29-29]()
*   **Key Data:** Address, string value, length, and data type [src/main/java/ghidrassistmcp/resources/StringsResource.java:85-92]().
*   **Filter:** Only includes strings with a length of 4 or greater [src/main/java/ghidrassistmcp/resources/StringsResource.java:83-83]().

### 6. SegmentsResource
Exposes the memory map of the program.
*   **URI Pattern:** `ghidra://program/{name}/segments` [src/main/java/ghidrassistmcp/resources/SegmentsResource.java:21-21]()
*   **Key Data:** Block name, start/end addresses, size, and permissions (rwx) [src/main/java/ghidrassistmcp/resources/SegmentsResource.java:56-71]().

**Sources:** [src/main/java/ghidrassistmcp/resources/ProgramInfoResource.java](), [src/main/java/ghidrassistmcp/resources/FunctionListResource.java](), [src/main/java/ghidrassistmcp/resources/ImportsResource.java](), [src/main/java/ghidrassistmcp/resources/ExportsResource.java](), [src/main/java/ghidrassistmcp/resources/StringsResource.java](), [src/main/java/ghidrassistmcp/resources/SegmentsResource.java]()

## Implementation Details

### URI Pattern Matching
Each resource uses a static `Pattern` for regex matching and a string template for MCP capability discovery. For example, the `SegmentsResource` uses:
*   **Regex:** `ghidra://program/([^/]+)/segments` [src/main/java/ghidrassistmcp/resources/SegmentsResource.java:17-17]()
*   **Template:** `ghidra://program/{name}/segments` [src/main/java/ghidrassistmcp/resources/SegmentsResource.java:21-21]()

### Data Extraction and JSON Mapping
Resources use the Jackson `ObjectMapper` to build structured responses. The `readContent` method typically follows this pattern:
1.  Validate the `Program` object [src/main/java/ghidrassistmcp/resources/SegmentsResource.java:45-45]().
2.  Iterate over Ghidra model entities (e.g., `MemoryBlock` via `program.getMemory().getBlocks()`) [src/main/java/ghidrassistmcp/resources/SegmentsResource.java:54-54]().
3.  Populate `ObjectNode` or `ArrayNode` objects [src/main/java/ghidrassistmcp/resources/SegmentsResource.java:51-55]().
4.  Return a pretty-printed JSON string [src/main/java/ghidrassistmcp/resources/SegmentsResource.java:78-78]().

Title: Entity Mapping in SegmentsResource
```mermaid
graph TD
    subgraph "Ghidra Code Entity Space"
        MB["MemoryBlock"]
        M["Memory"]
        P["Program"]
    end

    subgraph "Natural Language / MCP Space"
        SR["SegmentsResource"]
        JSON["JSON Output"]
        URI["ghidra://program/{name}/segments"]
    end

    P -- "getMemory()" --> M
    M -- "getBlocks()" --> MB
    MB -- "isRead()/isWrite()" --> SR
    SR -- "readContent()" --> JSON
    URI -- "canHandle()" --> SR
```

**Sources:** [src/main/java/ghidrassistmcp/resources/SegmentsResource.java:44-82](), [src/main/java/ghidrassistmcp/resources/McpResource.java:40-40]()

## Resources vs. Tools

While both provide information to the AI, they serve different architectural roles:

| Feature | McpResource | McpTool |
| :--- | :--- | :--- |
| **Addressing** | URI-based (`ghidra://...`) | Verb-based (`get_code`) |
| **Arguments** | Path parameters only | Full JSON Schema |
| **MIME Type** | Fixed (e.g., `application/json`) | Text (Console output) |
| **Caching** | Typically handled by MCP client | Handled by `McpCache` |
| **Intent** | Broad data dump/table | Specific targeted query |

**Sources:** [src/main/java/ghidrassistmcp/resources/McpResource.java:11-57](), [src/main/java/ghidrassistmcp/resources/McpResourceRegistry.java:65-74]()

---

# Page: MCP Prompts

# MCP Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/cache/CacheEntry.java](src/main/java/ghidrassistmcp/cache/CacheEntry.java)
- [src/main/java/ghidrassistmcp/cache/McpCache.java](src/main/java/ghidrassistmcp/cache/McpCache.java)
- [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java](src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/CompareFunctionsPrompt.java](src/main/java/ghidrassistmcp/prompts/CompareFunctionsPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/DocumentFunctionPrompt.java](src/main/java/ghidrassistmcp/prompts/DocumentFunctionPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java](src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/McpPrompt.java](src/main/java/ghidrassistmcp/prompts/McpPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java](src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java)
- [src/main/java/ghidrassistmcp/prompts/ReverseEngineerStructPrompt.java](src/main/java/ghidrassistmcp/prompts/ReverseEngineerStructPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/TraceDataFlowPrompt.java](src/main/java/ghidrassistmcp/prompts/TraceDataFlowPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/TraceNetworkDataPrompt.java](src/main/java/ghidrassistmcp/prompts/TraceNetworkDataPrompt.java)
- [src/main/java/ghidrassistmcp/resources/SegmentsResource.java](src/main/java/ghidrassistmcp/resources/SegmentsResource.java)

</details>



MCP Prompts provide pre-built analysis workflows that orchestrate multiple tool calls and inject Ghidra-specific program context into a structured conversation with an AI assistant. Unlike tools, which are atomic operations, prompts are high-level templates designed to guide an LLM through complex reverse engineering tasks such as vulnerability research, data flow tracing, or structure recovery.

## Architecture Overview

The prompt subsystem follows a registry pattern where individual prompt templates implement a common interface. The `GhidrAssistMCPBackend` registers these prompts into an `McpPromptRegistry`, which the `GhidrAssistMCPServer` then exposes via the standard MCP `prompts/list` and `prompts/get` endpoints.

### Key Components

*   **`McpPrompt`**: The core interface defining how a prompt describes its arguments and generates its message content [src/main/java/ghidrassistmcp/prompts/McpPrompt.java:15-40]().
*   **`McpPromptRegistry`**: A thread-safe container that manages the lifecycle of prompts and handles their execution [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java:18-20]().
*   **Context Injection**: Prompts receive a `ghidra.program.model.listing.Program` object during generation, allowing them to pull real-time data (decompilation, signatures, cross-references) directly into the prompt text [src/main/java/ghidrassistmcp/prompts/McpPrompt.java:39]().

### Prompt Execution Flow

The following diagram illustrates how a request for a prompt moves from the Natural Language Space (the AI Client) into the Code Entity Space (Ghidra's Program Database).

**Prompt Context Generation Flow**
```mermaid
sequenceDiagram
    participant Client as "MCP Client (LLM)"
    participant Server as "GhidrAssistMCPServer"
    participant Registry as "McpPromptRegistry"
    participant Prompt as "AnalyzeFunctionPrompt"
    participant Program as "Ghidra Program DB"

    Client->>Server: prompts/get (name="analyze_function", args={function_name: "main"})
    Server->>Registry: executePrompt("analyze_function", args, currentProgram)
    Registry->>Prompt: generatePrompt(args, currentProgram)
    
    Note over Prompt, Program: Context Enrichment
    Prompt->>Program: findFunction("main")
    Prompt->>Program: getDecompiledCode()
    Prompt->>Program: getXrefs()
    
    Prompt-->>Registry: McpSchema.GetPromptResult (Markdown + Context)
    Registry-->>Server: GetPromptResult
    Server-->>Client: Prompt Content (Role: USER)
```
Sources: [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java:57-71](), [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java:44-132]()

---

## Built-in Prompt Templates

GhidrAssistMCP includes several specialized prompts designed for common reverse engineering workflows.

### 1. Analyze Function (`analyze_function`)
Performs a comprehensive inspection of a specific function. It automatically pulls the function signature, calling convention, decompiled C code, and a list of both callers and callees [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java:23-29]().

*   **Arguments**: `function_name` (Required) [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java:35-39]().
*   **Context**: Injects `DecompileResults` and `FunctionManager` data [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java:156-168]().

### 2. Identify Vulnerability (`identify_vulnerability`)
Focuses the LLM on security-critical patterns. It scans for "dangerous" function calls (e.g., `strcpy`, `memcpy`, `system`) and provides a checklist of vulnerability categories like buffer overflows and use-after-free [src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java:23-29]().

*   **Logic**: Uses a hardcoded list of dangerous sinks to highlight areas of interest in the generated prompt [src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java:135-150]().

### 3. Reverse Engineer Struct (`reverse_engineer_struct`)
Guides the assistant through recovering a C structure definition by analyzing memory access patterns at a specific address [src/main/java/ghidrassistmcp/prompts/ReverseEngineerStructPrompt.java:12-15]().

*   **Workflow**: Instructs the LLM to use `get_data_at`, `xrefs`, and `get_code` to determine field offsets and types [src/main/java/ghidrassistmcp/prompts/ReverseEngineerStructPrompt.java:32-46]().

### 4. Compare Functions (`compare_functions`)
Takes two function identifiers and generates a side-by-side comparison. This is particularly useful for identifying patches or differences in duplicated logic [src/main/java/ghidrassistmcp/prompts/CompareFunctionsPrompt.java:16-19]().

*   **Implementation**: Opens a `DecompInterface` for both functions and appends their decompiled source to the prompt context [src/main/java/ghidrassistmcp/prompts/CompareFunctionsPrompt.java:97-107]().

### 5. Trace Network Data (`trace_network_data`)
A specialized prompt for protocol analysis. It searches the program for POSIX and Winsock network APIs (e.g., `send`, `recv`, `WSARecv`) and maps out their call stacks [src/main/java/ghidrassistmcp/prompts/TraceNetworkDataPrompt.java:79-87]().

*   **API Coverage**: Includes comprehensive lists for both POSIX [src/main/java/ghidrassistmcp/prompts/TraceNetworkDataPrompt.java:33-47]() and Winsock [src/main/java/ghidrassistmcp/prompts/TraceNetworkDataPrompt.java:50-68]().

---

## Data Flow and Context Enrichment

Prompts bridge the gap between the LLM's general knowledge and the specific binary being analyzed. The following diagram shows how the `TraceDataFlowPrompt` maps Ghidra's internal symbols and references to a structured analysis request.

**Mapping Code Entities to Analysis Prompts**
```mermaid
graph TD
    subgraph "Ghidra Code Entity Space"
        F["Function (main)"]
        P["Parameter (char* buf)"]
        X["Reference (XREF to memcpy)"]
        D["Decompiled C Code"]
    end

    subgraph "Prompt Logic (TraceDataFlowPrompt)"
        find["findFunction()"]
        get_p["getParameters()"]
        get_d["decompileFunction()"]
    end

    subgraph "Natural Language Space (LLM)"
        M["# Data Flow Analysis Request"]
        S["## Data Sources (Parameters)"]
        C["## Decompiled Code"]
    end

    F --> find
    P --> get_p
    D --> get_d
    
    find --> M
    get_p --> S
    get_d --> C
```
Sources: [src/main/java/ghidrassistmcp/prompts/TraceDataFlowPrompt.java:72-111](), [src/main/java/ghidrassistmcp/prompts/TraceDataFlowPrompt.java:170-182]()

### Summary Table: Built-in Prompts

| Prompt Name | Primary Use Case | Key Arguments |
| :--- | :--- | :--- |
| `analyze_function` | General RE of a function's logic | `function_name` |
| `identify_vulnerability` | Bug hunting and security auditing | `function_name` |
| `document_function` | Generating Doxygen/Markdown docs | `function_name`, `format` |
| `reverse_engineer_struct` | Recovering C types from offsets | `address` |
| `compare_functions` | Diffing two similar functions | `func1`, `func2` |
| `trace_data_flow` | Taint analysis and variable tracking | `function_name`, `variable` |
| `trace_network_data` | Protocol and packet structure RE | `direction`, `api` |

Sources: [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java:23](), [src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java:24](), [src/main/java/ghidrassistmcp/prompts/DocumentFunctionPrompt.java:24](), [src/main/java/ghidrassistmcp/prompts/ReverseEngineerStructPrompt.java:12](), [src/main/java/ghidrassistmcp/prompts/CompareFunctionsPrompt.java:16](), [src/main/java/ghidrassistmcp/prompts/TraceDataFlowPrompt.java:23](), [src/main/java/ghidrassistmcp/prompts/TraceNetworkDataPrompt.java:80]()

---

## Implementation Details

### Registry Management
The `McpPromptRegistry` uses a `ConcurrentHashMap` to store prompts by name [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java:20](). This allows the server to dynamically query available prompts without blocking the UI thread.

### Program Resolution
When `executePrompt` is called, the registry passes the current `Program` object (resolved by the `GhidrAssistMCPManager`) to the prompt's `generatePrompt` method [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java:57-71](). If no program is active, prompts are designed to degrade gracefully, providing a template with instructions for the user to provide details manually [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java:109-111]().

### Prompt Output Structure
Every prompt returns an `McpSchema.GetPromptResult`, which contains a list of `PromptMessage` objects. These are typically assigned the `Role.USER` to represent the instructions being sent to the LLM [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java:123-132]().

Sources: [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java:1-80](), [src/main/java/ghidrassistmcp/prompts/McpPrompt.java:1-40]()

---

# Page: Internal Subsystems

# Internal Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java](src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java)

</details>



The execution of MCP tools and the maintenance of the server state are supported by three primary internal subsystems. These components handle the lifecycle of long-running requests, the optimization of repetitive queries, and the graphical interface for user configuration and monitoring.

### Subsystem Interconnectivity

The `GhidrAssistMCPBackend` acts as the central coordinator for these subsystems. When a tool call is received, the backend interacts with the `McpCache` to check for existing results, dispatches execution to the `McpTaskManager` if asynchronous processing is required, and notifies the `GhidrAssistMCPProvider` to update the real-time log.

**Subsystem Relationship Diagram**
```mermaid
graph TD
    subgraph "GhidrAssistMCPBackend [Code Entity Space]"
        BE["GhidrAssistMCPBackend"]
    end

    subgraph "Internal Subsystems"
        Cache["McpCache (Caching)"]
        TM["McpTaskManager (Async Tasks)"]
        UI["GhidrAssistMCPProvider (UI)"]
    end

    BE -->| "check/put results" | Cache
    BE -->| "submit(McpTask)" | TM
    BE -->| "fireEvent(McpEvent)" | UI

    TM -->| "update status" | BE
    UI -->| "update configuration" | BE
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:73-99]()

---

### Result Caching (McpCache)

The `McpCache` provides a high-performance storage layer for tool execution results. It is designed to minimize redundant processing, especially for expensive operations like decompilation or cross-reference analysis.

- **Invalidation Strategy**: The cache utilizes Ghidra's program modification numbers to detect when a program has changed. If the modification count increases, cached entries for that specific program are considered stale.
- **Key Generation**: Cache keys are derived from a combination of the tool name, the provided arguments, and the specific program context.
- **Lifecycle**: Includes TTL (Time-To-Live) expiry and LRU (Least Recently Used) eviction to manage memory consumption.

For details, see [Result Caching (McpCache)](#5.1).

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:98-99](), [src/main/java/ghidrassistmcp/cache/McpCache.java:1-50]()

---

### Async Task Execution (McpTaskManager)

To prevent blocking the MCP server's HTTP transport threads during intensive analysis, the `McpTaskManager` handles asynchronous execution.

- **Task Lifecycle**: Managed via the `McpTask` class, which transitions through `PENDING`, `RUNNING`, `COMPLETED`, `FAILED`, and `CANCELLED` states.
- **Worker Pool**: Uses a dedicated thread pool to execute tools that are marked as `isLongRunning()`.
- **Retention**: Task results and metadata are retained for a configurable period (defaulting to 1 hour) to allow clients to poll for completion using `get_task_status`.

For details, see [Async Task Execution (McpTaskManager)](#5.2).

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:87](), [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:1-40]()

---

### UI Provider (GhidrAssistMCPProvider)

The `GhidrAssistMCPProvider` is the primary Ghidra `ComponentProvider` that integrates the MCP server into the Ghidra GUI. It provides visibility into the system's internal state and allows for runtime adjustments.

- **Configuration Tab**: Allows users to toggle the server state, change ports, and enable/disable specific tools (e.g., disabling destructive tools like `rename_symbol`).
- **Log Tab**: Displays a real-time feed of MCP traffic, including tool calls, resource requests, and errors.
- **Thread Safety**: Ensures all UI updates are dispatched via `SwingUtilities.invokeLater` to maintain compatibility with Ghidra's Swing-based architecture.

For details, see [UI Provider (GhidrAssistMCPProvider)](#5.3).

**Subsystem to Code Mapping**
```mermaid
classDiagram
    class GhidrAssistMCPBackend {
        -McpCache cache
        -McpTaskManager taskManager
        +callTool(name, args)
    }
    class McpCache {
        -Map cacheMap
        +get(McpCacheKey)
        +put(McpCacheKey, result)
    }
    class McpTaskManager {
        -ExecutorService executor
        -Map tasks
        +submit(McpTask)
    }
    class GhidrAssistMCPProvider {
        -GhidrAssistMCPBackend backend
        +updateLog(McpEvent)
    }

    GhidrAssistMCPBackend *-- McpCache : manages
    GhidrAssistMCPBackend *-- McpTaskManager : manages
    GhidrAssistMCPBackend o-- GhidrAssistMCPProvider : reports to
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:73-83]()

---

# Page: Result Caching (McpCache)

# Result Caching (McpCache)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java](src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java)
- [src/main/java/ghidrassistmcp/cache/CacheEntry.java](src/main/java/ghidrassistmcp/cache/CacheEntry.java)
- [src/main/java/ghidrassistmcp/cache/McpCache.java](src/main/java/ghidrassistmcp/cache/McpCache.java)
- [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java](src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/DocumentFunctionPrompt.java](src/main/java/ghidrassistmcp/prompts/DocumentFunctionPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java](src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/McpPrompt.java](src/main/java/ghidrassistmcp/prompts/McpPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java](src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java)

</details>



The `McpCache` subsystem provides a high-performance result caching layer for MCP tool executions. It is designed to minimize redundant decompiler and analysis overhead by storing the results of idempotent tool calls. The cache is context-aware, automatically invalidating entries when the underlying Ghidra program is modified or when a different program is accessed.

## Architecture and Key Classes

The caching system is composed of two primary classes located in the `ghidrassistmcp.cache` package:

*   **`McpCache`**: The central manager that handles key generation, entry storage, TTL (Time-To-Live) enforcement, and eviction policies [src/main/java/ghidrassistmcp/cache/McpCache.java:20-210]().
*   **`CacheEntry`**: A data container representing a single cached tool result, along with the metadata required to validate its freshness against the current Ghidra state [src/main/java/ghidrassistmcp/cache/CacheEntry.java:13-112]().

### Caching Data Flow

The following diagram illustrates how a tool request flows through the `GhidrAssistMCPBackend` and interacts with the `McpCache`.

**Tool Execution and Cache Lookup Flow**
```mermaid
graph TD
    subgraph "GhidrAssistMCPBackend"
        A["callTool(name, args)"] --> B{"isCacheable?"}
        B -- "Yes" --> C["McpCache.generateKey(...)"]
        C --> D["McpCache.get(key, program)"]
        D -- "Hit (Valid)" --> E["Return Cached Result"]
        D -- "Miss/Stale" --> F["Execute McpTool.execute()"]
        F --> G["McpCache.put(key, result, program)"]
        G --> H["Return Fresh Result"]
        B -- "No" --> F
    end

    subgraph "McpCache Validation"
        D --> D1["Check TTL (5m)"]
        D1 --> D2["Check Program Name"]
        D2 --> D3["Check Modification Number"]
    end
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:98](), [src/main/java/ghidrassistmcp/cache/McpCache.java:76-109](), [src/main/java/ghidrassistmcp/cache/CacheEntry.java:85-98]()

## Key Generation

To ensure that results are only reused when the exact same context is present, `McpCache` generates a unique key based on three components:
1.  **Tool Name**: The unique identifier of the MCP tool (e.g., `get_code`).
2.  **Arguments**: A serialized JSON representation of the tool's input arguments. The arguments are hashed to create a consistent string representation [src/main/java/ghidrassistmcp/cache/McpCache.java:53-67]().
3.  **Program Name**: The name of the Ghidra program currently being analyzed [src/main/java/ghidrassistmcp/cache/McpCache.java:56-56]().

## Invalidation Logic

The cache employs several strategies to ensure data integrity, primarily relying on Ghidra's internal state tracking.

### Program Modification-Number-Based Invalidation
Every `CacheEntry` stores the `programModificationNumber` at the time the tool was executed [src/main/java/ghidrassistmcp/cache/CacheEntry.java:30-30](). When a result is requested, the cache compares this stored number with the current `program.getModificationNumber()` [src/main/java/ghidrassistmcp/cache/McpCache.java:86-86](). If the numbers differ, the entry is considered stale and is evicted immediately [src/main/java/ghidrassistmcp/cache/CacheEntry.java:93-95]().

### TTL Expiry and LRU Eviction
*   **TTL**: By default, entries have a maximum age of 5 minutes (`DEFAULT_MAX_AGE_MS = 300,000`) [src/main/java/ghidrassistmcp/cache/McpCache.java:23-23]().
*   **LRU-style Eviction**: The cache has a capacity of 1,000 entries [src/main/java/ghidrassistmcp/cache/McpCache.java:22-22](). When the limit is reached, the system performs a "bulk eviction" of the oldest 10% of entries based on their creation timestamp [src/main/java/ghidrassistmcp/cache/McpCache.java:164-182]().

### Destructive Operation Invalidation
When the `GhidrAssistMCPBackend` executes a tool marked as `isDestructive()`, it may trigger a manual invalidation of the cache to ensure that subsequent reads reflect the modifications [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:83-83](). The backend also supports `invalidateProgram(programName)` to clear all entries associated with a specific binary [src/main/java/ghidrassistmcp/cache/McpCache.java:135-149]().

## Cache Statistics

The `McpCache` tracks performance metrics via `AtomicLong` counters to provide insights into the system's efficiency [src/main/java/ghidrassistmcp/cache/McpCache.java:30-32]().

| Metric | Description |
| :--- | :--- |
| `hitCount` | Number of times a valid result was returned from cache. |
| `missCount` | Number of times a key was not found or was found but stale. |
| `evictionCount` | Total number of entries removed due to size, expiry, or invalidation. |
| `hitRate` | Percentage of requests satisfied by the cache (`hits / (hits + misses)`). |

Sources: [src/main/java/ghidrassistmcp/cache/McpCache.java:187-195]()

## Implementation Details

**Class Interaction Diagram**
```mermaid
classDiagram
    class GhidrAssistMCPBackend {
        -McpCache cache
        +callTool(String name, Map args)
    }
    class McpCache {
        -Map~String, CacheEntry~ cache
        -int maxEntries
        -long maxAgeMs
        +get(String key, Program program)
        +put(String key, CallToolResult result, Program program)
        +generateKey(String tool, Map args, String prog)
        -evictOldest()
    }
    class CacheEntry {
        -CallToolResult result
        -long programModificationNumber
        -String programName
        -Instant createdAt
        +isValid(String progName, long modNum)
        +getAgeMillis()
    }

    GhidrAssistMCPBackend --> McpCache : uses
    McpCache "1" *-- "many" CacheEntry : contains
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:83](), [src/main/java/ghidrassistmcp/cache/McpCache.java:25](), [src/main/java/ghidrassistmcp/cache/CacheEntry.java:15-20]()

---

# Page: Async Task Execution (McpTaskManager)

# Async Task Execution (McpTaskManager)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java](src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java)
- [src/main/java/ghidrassistmcp/tasks/McpTask.java](src/main/java/ghidrassistmcp/tasks/McpTask.java)
- [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java](src/main/java/ghidrassistmcp/tasks/McpTaskManager.java)

</details>



The `McpTaskManager` provides an asynchronous execution framework for Model Context Protocol (MCP) tools within Ghidra. It allows long-running analysis or modification tasks to execute in background threads, preventing the blocking of the MCP transport layer and providing clients with mechanisms to poll for status, retrieve results, or cancel operations.

## Architecture and Threading

The task management system is built around a fixed-size thread pool. By default, it initializes with 4 threads [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:28-28](). These threads are named with the prefix `MCP-Task-` and are set as daemon threads to ensure they do not prevent JVM shutdown [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:46-51]().

### McpTaskManager Components
- **Task Registry**: A `ConcurrentHashMap` storing `McpTask` objects keyed by their unique `taskId` [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:31-31]().
- **Future Registry**: A `ConcurrentHashMap` storing `Future` objects to allow for the cancellation of running threads [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:32-32]().
- **ExecutorService**: A fixed thread pool that handles the actual execution of submitted tasks [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:33-33]().

### Task Execution Flow: Code to Entity Mapping

The following diagram illustrates how the `GhidrAssistMCPBackend` interacts with the `McpTaskManager` to transition a tool execution from a synchronous request to an asynchronous task.

**Tool Submission to Task Management**
```mermaid
graph TD
    subgraph "GhidrAssistMCPBackend Space"
        A["callTool(name, args)"] --> B{"asyncExecutionEnabled?"}
        B -- "Yes" --> C{"tool.isLongRunning()?"}
        C -- "Yes" --> D["taskManager.submitTask(...)"]
    end

    subgraph "McpTaskManager Space"
        D --> E["new McpTask(toolName, arguments)"]
        E --> F["UUID.randomUUID()"]
        F --> G["tasks.put(taskId, task)"]
        G --> H["executor.submit(Runnable)"]
        H --> I["taskFutures.put(taskId, Future)"]
    end

    subgraph "Worker Thread"
        H -.-> J["task.markStarted()"]
        J --> K["taskExecutor.get()"]
        K --> L["task.markCompleted(result)"]
        K -- "Exception" --> M["task.markFailed(error)"]
    end
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:79-80](), [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:63-91](), [src/main/java/ghidrassistmcp/tasks/McpTask.java:43-51]()

## McpTask Lifecycle

An `McpTask` moves through several states defined in the `McpTask.Status` enum [src/main/java/ghidrassistmcp/tasks/McpTask.java:20-26](). Transitions are synchronized to ensure thread safety when multiple components (like the task manager and the worker thread) update the state.

| State | Description | Terminal? |
| :--- | :--- | :--- |
| `PENDING` | Task is created and queued in the executor, but no thread has picked it up yet. | No |
| `RUNNING` | A worker thread has started executing the tool logic. | No |
| `COMPLETED` | The tool finished successfully and the `CallToolResult` is available. | **Yes** |
| `FAILED` | An exception occurred during execution; an error message is stored. | **Yes** |
| `CANCELLED` | The task was manually terminated via `cancelTask`. | **Yes** |

**State Transition Logic**
```mermaid
stateDiagram-v2
    [*] --> PENDING : "McpTask constructor"
    PENDING --> RUNNING : "markStarted()"
    RUNNING --> COMPLETED : "markCompleted(result)"
    RUNNING --> FAILED : "markFailed(error)"
    PENDING --> CANCELLED : "markCancelled()"
    RUNNING --> CANCELLED : "markCancelled() / future.cancel(true)"
    COMPLETED --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```
Sources: [src/main/java/ghidrassistmcp/tasks/McpTask.java:20-26](), [src/main/java/ghidrassistmcp/tasks/McpTask.java:104-156]()

## Backend Dispatch Logic

The `GhidrAssistMCPBackend` decides whether to execute a tool synchronously or asynchronously based on global settings and tool-specific metadata.

1.  **Global Toggle**: `asyncExecutionEnabled` must be true (configurable via the UI Provider) [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:79-79]().
2.  **Tool Metadata**: The tool must return `true` for `isLongRunning()` [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:132-143]().
3.  **Submission**: If both conditions are met, the backend calls `taskManager.submitTask`. It immediately returns a `CallToolResult` containing the `taskId`, instructing the MCP client to poll for the result [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:63-64]().

## Retention and Cleanup

To prevent memory leaks from accumulated task results, the `McpTaskManager` implements a 1-hour retention policy [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:29-29]().

- **Trigger**: Every time `submitTask` is called, it first invokes `cleanupOldTasks()` [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:65-66]().
- **Logic**: The manager identifies tasks where `completedAt` is more than 1 hour in the past or where `createdAt` is more than 1 hour old for non-terminal tasks [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:214-232]().
- **Action**: Expired tasks are removed from both the `tasks` and `taskFutures` maps [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:234-237]().

## Management Tools

The system provides three built-in tools for clients to interact with the task manager [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:141-143]():

1.  **`get_task_status` (GetTaskStatusTool)**: Takes a `taskId` and returns the current status, progress percentage, and progress message [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:103-109](). If the task is terminal, it returns the final result [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:114-147]().
2.  **`cancel_task` (CancelTaskTool)**: Attempts to interrupt the worker thread and marks the task as `CANCELLED` [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:152-170]().
3.  **`list_tasks` (ListTasksTool)**: Returns a summary of all tracked tasks, including counts of pending, running, and completed operations [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:188-210]().

Sources: [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:103-210](), [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:141-143]()

---

# Page: UI Provider (GhidrAssistMCPProvider)

# UI Provider (GhidrAssistMCPProvider)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java](src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java](src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java)
- [src/main/java/ghidrassistmcp/McpEventListener.java](src/main/java/ghidrassistmcp/McpEventListener.java)

</details>



The `GhidrAssistMCPProvider` is the primary user interface component for GhidrAssistMCP within the Ghidra environment. It provides a centralized dashboard for configuring the MCP server, toggling individual tools, and monitoring real-time communication between MCP clients and the Ghidra backend [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:30-32]().

## Purpose and Scope

As a subclass of `ComponentProvider`, the UI is integrated into the Ghidra docking system [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:32-32](). It serves three main roles:
1.  **Configuration Management**: Managing server network settings (host/port) and execution modes (sync/async) [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:37-50]().
2.  **Tool Governance**: Providing a granular interface to enable or disable specific MCP tools [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:60-63]().
3.  **Observability**: Implementing the `McpEventListener` interface to display live traffic logs of tool requests and responses [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:32-32]().

## UI Components and Layout

The provider is organized into two primary tabs: **Configuration** and **Log** [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:88-98]().

### Configuration Tab
The configuration panel allows users to modify the operational parameters of the MCP server.

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Host Field** | `hostField` | Sets the binding address for the Jetty server (default: `localhost`) [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:114-115](). |
| **Port Spinner** | `portSpinner` | Sets the TCP port for the MCP server (default: `8080`) [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:121-122](). |
| **Enable Checkbox** | `enabledCheckBox` | Global toggle to start or stop the MCP server [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:126-127](). |
| **Async Checkbox** | `asyncEnabledCheckBox` | Toggles whether long-running tools return a Task ID or block until completion [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:131-133](). |
| **Tools Table** | `toolsTable` | A `JTable` containing all registered `McpTool` instances with per-tool enable/disable checkboxes [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:141-155](). |

### Log Tab
The log tab provides a `JTextArea` that acts as a real-time console for MCP events [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:181-184](). It captures:
*   **Tool Requests**: Displays incoming tool names and parameters [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:256-259]().
*   **Tool Responses**: Displays outgoing results (truncated if necessary) [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:264-267]().
*   **Session Events**: Server start/stop events and client connections [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:272-275]().

**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:88-184](), [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:256-275]()

## Thread Safety and Event Handling

Because MCP tool execution occurs on background threads (Jetty worker threads or the `McpTaskManager` pool), all UI updates must be marshaled back to the Swing Event Dispatch Thread (EDT).

The provider uses `SwingUtilities.invokeLater` within its logging methods to ensure thread-safe updates to the `logTextArea` [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:278-285]().

### UI Interaction Logic
The following diagram illustrates how the UI Provider interacts with the Singleton Manager and the Backend to handle events and configuration changes.

**UI Data Flow and Threading**
```mermaid
sequenceDiagram
    participant B as GhidrAssistMCPBackend
    participant P as GhidrAssistMCPProvider
    participant EDT as Swing Event Dispatch Thread
    participant M as GhidrAssistMCPManager

    Note over B, P: McpEventListener Interface
    B->>P: onToolRequest("get_code", "{...}")
    activate P
    P->>EDT: SwingUtilities.invokeLater()
    deactivate P
    EDT->>P: update logTextArea
    
    Note over P, M: Configuration Change
    P->>P: SaveConfigurationListener.actionPerformed()
    P->>M: setServerHost(host)
    P->>M: setServerPort(port)
    P->>M: setServerEnabled(bool)
    P->>M: restartServer()
    M->>M: stopServer()
    M->>M: startServer()
```
**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:278-285](), [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:214-230](), [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:229-245]()

## Configuration Persistence

Configuration is persisted using two Ghidra mechanisms:
1.  **Ghidra Preferences**: Global settings like host, port, and enabled status are saved via `Preferences.setProperty` and `Preferences.save` [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:266-285]().
2.  **Tool-Specific Settings**: Individual tool enabled/disabled states are stored with a `Tool.` prefix in the preferences [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:43-43]().

### Configuration Syncing
When the "Save Configuration" button is clicked:
1.  The `SaveConfigurationListener` retrieves values from the UI components [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:214-220]().
2.  It updates the `GhidrAssistMCPManager` singleton with the new host, port, and server status [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:221-224]().
3.  The Manager triggers a `restartServer()` if the network configuration has changed or the server was toggled [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:229-245]().
4.  Tool enabled states are updated in the `GhidrAssistMCPBackend` via `setToolEnabled()` [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:232-237]().

**Entity Mapping: UI to Code**
```mermaid
graph TD
    subgraph "UI Component Space"
        H[hostField]
        PS[portSpinner]
        ECB[enabledCheckBox]
        TT[toolsTable]
    end

    subgraph "Code Logic Space (GhidrAssistMCPManager)"
        CH["currentHost (String)"]
        CP["currentPort (int)"]
        SE["serverEnabled (boolean)"]
        RS["restartServer()"]
    end

    subgraph "Backend Space (GhidrAssistMCPBackend)"
        TE["setToolEnabled(name, bool)"]
    end

    H -->|val| CH
    PS -->|val| CP
    ECB -->|val| SE
    SE --> RS
    TT -->|row data| TE
```
**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:102-175](), [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:44-46](), [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:229-245]()

## Key Functions

### `onBackendReady()`
This method is called by the `GhidrAssistMCPManager` once the backend is initialized and the first tool is registered [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:102-103](). It populates the `toolsTable` with the actual tools available in the backend [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:246-254]().

### `logSession(String message)`
A convenience method that formats session events with a timestamp and appends them to the log tab [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:272-276]().

### `addFocusListener()`
Registers a listener that detects when the provider window gains focus. This is used to ensure the UI stays synchronized with the active tool context in multi-window Ghidra environments [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:85-86]().

**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:246-254](), [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java:272-276](), [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:100-103]()

---

# Page: Extending GhidrAssistMCP

# Extending GhidrAssistMCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/ghidrassistmcp/McpBackend.java](src/main/java/ghidrassistmcp/McpBackend.java)
- [src/main/java/ghidrassistmcp/McpTool.java](src/main/java/ghidrassistmcp/McpTool.java)
- [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java](src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java)
- [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java](src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java)
- [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java](src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java)
- [src/main/java/ghidrassistmcp/tools/StructTool.java](src/main/java/ghidrassistmcp/tools/StructTool.java)

</details>



This page provides a high-level guide for developers looking to extend GhidrAssistMCP with new analysis capabilities. The architecture is designed to be modular, allowing for the addition of new tools, static resources, and pre-configured analysis prompts by implementing specific interfaces and registering them with the central backend.

### Extension Points Overview

GhidrAssistMCP can be extended in three primary ways:

1.  **MCP Tools**: Dynamic functions that an AI can call to query or modify the Ghidra database.
2.  **MCP Resources**: Static or semi-static data providers (e.g., a full list of strings or program metadata) accessible via URIs.
3.  **MCP Prompts**: Pre-defined templates that guide the AI through specific reverse engineering workflows.

The following diagram illustrates how a developer-defined `McpTool` bridges the gap between the Natural Language Space (the LLM's request) and the Code Entity Space (Ghidra's API).

**Tool Execution Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        A["LLM Request"] -- "JSON Arguments" --> B["McpTool.execute()"]
    end

    subgraph "GhidrAssistMCP Framework"
        B -- "currentProgram" --> C["Ghidra API"]
        B -- "backend.getActivePlugin()" --> D["UI Context"]
    end

    subgraph "Code Entity Space (Ghidra)"
        C --> E["ghidra.program.model.listing.Program"]
        C --> F["ghidra.app.decompiler.DecompInterface"]
        D --> G["ghidra.program.model.address.Address"]
    end

    style B stroke-width:4px
```
Sources: [src/main/java/ghidrassistmcp/McpTool.java:14-45](), [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:318-350]()

---

### Implementing a New McpTool

To add a new capability, you must implement the `McpTool` interface [src/main/java/ghidrassistmcp/McpTool.java:14-107](). This interface defines the tool's metadata, its input schema (using JSON Schema), and its execution logic.

Key requirements for tool implementation include:
*   **Schema Definition**: Providing a clear `McpSchema.JsonSchema` so the LLM knows what parameters to provide [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:62-84]().
*   **Transaction Management**: If your tool modifies the program (e.g., renaming a symbol), you must wrap the logic in a Ghidra transaction [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:115-142]().
*   **Thread Safety**: Operations involving the Decompiler or UI state may require specific handling or execution on the Swing Event Dispatch Thread (EDT) [src/main/java/ghidrassistmcp/tools/StructTool.java:15-16]().
*   **Consolidated Pattern**: To keep the API clean, related operations should be grouped into a single tool using an `action` or `target_type` parameter [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:36-39]().

For a step-by-step walkthrough, see **[Implementing a New McpTool](#6.1)**.

Sources: [src/main/java/ghidrassistmcp/McpTool.java:14-107](), [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:36-84](), [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:115-142]()

---

### Adding Resources and Prompts

Beyond tools, you can expose data and workflows through Resources and Prompts.

*   **McpResource**: Used for exposing large datasets that don't fit well in a tool response, such as a full list of imports or exports. They are identified by URIs (e.g., `ghidra://program/{name}/imports`).
*   **McpPrompt**: Used to provide the AI with "shortcuts" for complex tasks, such as "Analyze this function for vulnerabilities." Prompts can take arguments and dynamically inject program context into the message sent to the LLM.

**Resource and Prompt Registration Flow**
```mermaid
graph LR
    subgraph "Developer Implementation"
        R["McpResource"] 
        P["McpPrompt"]
    end

    subgraph "GhidrAssistMCPBackend"
        B["ResourceRegistry"]
        C["PromptRegistry"]
    end

    subgraph "MCP SDK / Server"
        S["GhidrAssistMCPServer"]
    end

    R --> B
    P --> C
    B --> S
    C --> S
```
Sources: [README.md:14-15](), [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:70-110]()

For details on implementing these primitives, see **[Adding Resources and Prompts](#6.2)**.

---

### Key Patterns and Safety

When extending the codebase, adhere to these architectural patterns:

| Pattern | Description | File Reference |
| :--- | :--- | :--- |
| **Read-Only vs Destructive** | Tools must explicitly declare if they modify the program via `isReadOnly()` and `isDestructive()`. | [src/main/java/ghidrassistmcp/McpTool.java:49-66]() |
| **Async Execution** | Long-running operations (like full-program decompilation) should return `true` for `isLongRunning()` to avoid blocking the MCP server. | [src/main/java/ghidrassistmcp/McpTool.java:87-94]() |
| **Cacheability** | Pure functions that query the database should be marked `isCacheable()` to improve performance. | [src/main/java/ghidrassistmcp/McpTool.java:98-106]() |
| **Batching** | For high-frequency operations like renaming many variables, use a batch implementation to minimize decompilation overhead. | [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java:27-50]() |

Sources: [src/main/java/ghidrassistmcp/McpTool.java:47-107](), [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java:27-50]()

---

# Page: Implementing a New McpTool

# Implementing a New McpTool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java](src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java)
- [src/main/java/ghidrassistmcp/McpTool.java](src/main/java/ghidrassistmcp/McpTool.java)
- [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java](src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java)

</details>



This page provides a technical walkthrough for extending GhidrAssistMCP by implementing the `McpTool` interface. New tools allow the MCP server to expose additional Ghidra functionalities to AI assistants and other MCP clients.

## The McpTool Interface

All tools in GhidrAssistMCP must implement the `McpTool` interface [src/main/java/ghidrassistmcp/McpTool.java:14-14](). This interface defines the contract for tool metadata, input validation via JSON Schema, and execution logic.

### Core Metadata and Schema
A tool must define its identity and expected inputs:
*   **`getName()`**: Returns the unique string identifier used by MCP clients to invoke the tool [src/main/java/ghidrassistmcp/McpTool.java:19-19]().
*   **`getDescription()`**: Provides a natural language explanation of what the tool does, which helps the LLM decide when to call it [src/main/java/ghidrassistmcp/McpTool.java:24-24]().
*   **`getInputSchema()`**: Returns an `McpSchema.JsonSchema` object defining the required and optional parameters [src/main/java/ghidrassistmcp/McpTool.java:29-29]().

### Execution Logic
The primary execution entry point is `execute(Map<String, Object> arguments, Program currentProgram, GhidrAssistMCPBackend backend)` [src/main/java/ghidrassistmcp/McpTool.java:42-45]().
*   **`arguments`**: A map of parameters provided by the MCP client, validated against your schema.
*   **`currentProgram`**: The Ghidra `Program` object currently in focus or specified by the `program_name` parameter.
*   **`backend`**: A reference to the `GhidrAssistMCPBackend`, allowing access to global state, the `McpCache`, or the `McpTaskManager`.

## Tool Lifecycle and Configuration Flags

The interface includes several default methods that control how the `GhidrAssistMCPBackend` handles the tool's execution and performance.

| Flag | Purpose | Default |
| :--- | :--- | :--- |
| `isReadOnly()` | True if the tool only queries data without modifying the program [src/main/java/ghidrassistmcp/McpTool.java:54-56](). | `true` |
| `isDestructive()` | True if the tool deletes data or performs irreversible changes [src/main/java/ghidrassistmcp/McpTool.java:63-65](). | `false` |
| `isLongRunning()` | If true, the backend will wrap the execution in an `McpTask` and return a `taskId` to the client immediately [src/main/java/ghidrassistmcp/McpTool.java:92-94](). | `false` |
| `isCacheable()` | If true, results are stored in `McpCache` and reused if the program modification count hasn't changed [src/main/java/ghidrassistmcp/McpTool.java:104-106](). | `false` |

**Sources:** [src/main/java/ghidrassistmcp/McpTool.java:47-107]()

## Implementation Walkthrough

### 1. Define the Tool Class
Implement `McpTool` and override the necessary flags. For example, a tool that deletes data should set `isReadOnly` to `false` and `isDestructive` to `true` [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:24-34]().

### 2. Define the Input Schema
Use `McpSchema.JsonSchema` to define parameters. Use `Map.of` for properties and `List.of` for required fields [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:48-55]().

### 3. Implement execute() with Transactions
If your tool modifies the Ghidra database, you **must** wrap the logic in a Ghidra transaction.
1. Start the transaction: `currentProgram.startTransaction("Description")` [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:115-115]().
2. Use a `try-finally` block to ensure the transaction ends.
3. Call `currentProgram.endTransaction(txId, committed)` [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:141-141]().

### 4. Manage the Cache
If the tool is destructive or modifies state, call `backend.clearCache()` to ensure subsequent AI queries don't receive stale data [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:127-129]().

### Data Flow: Client Request to Ghidra Execution
The following diagram illustrates how a tool call moves from the Natural Language/Network space into the Ghidra Code space.

**Tool Execution Sequence**
```mermaid
sequenceDiagram
    participant Client as "MCP Client (LLM)"
    participant Server as "GhidrAssistMCPServer"
    participant Backend as "GhidrAssistMCPBackend"
    participant Tool as "YourNewMcpTool"
    participant Ghidra as "Ghidra Program DB"

    Client->>Server: "call_tool(name='your_tool', args={...})"
    Server->>Backend: "callTool('your_tool', args)"
    Backend->>Backend: "Resolve Program (currentProgram)"
    Backend->>Tool: "execute(args, currentProgram, backend)"
    
    Note over Tool, Ghidra: If !isReadOnly()
    Tool->>Ghidra: "startTransaction()"
    Tool->>Ghidra: "Perform API Actions (e.g. dtm.remove())"
    Tool->>Ghidra: "endTransaction(committed)"
    
    Tool-->>Backend: "McpSchema.CallToolResult"
    Backend-->>Server: "JSON Response"
    Server-->>Client: "Tool Result Text/JSON"
```
**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:185-220](), [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:115-141]()

## Registration

Once the class is implemented, it must be registered in the `GhidrAssistMCPBackend` constructor to be visible to the MCP server.

1. Open `GhidrAssistMCPBackend.java`.
2. Locate the constructor [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:85-146]().
3. Add a call to `registerTool(new YourNewMcpTool())` [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:133-138]().

## Architectural Mapping: Interface to Implementation

This diagram maps the abstract requirements of the `McpTool` interface to the concrete implementation patterns found in the codebase.

**Interface to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Rename this function'"]
        LLM["AI Assistant (LLM)"]
    end

    subgraph "McpTool Interface (Code Space)"
        Name["getName(): 'rename_symbol'"]
        Desc["getDescription(): 'Rename a symbol...'"]
        Schema["getInputSchema(): JsonSchema"]
        Exec["execute(): CallToolResult"]
    end

    subgraph "Ghidra API Space"
        Tx["Program.startTransaction()"]
        SymTable["SymbolTable.addSymbol()"]
        DTM["DataTypeManager.remove()"]
    end

    LLM -->|Matches| Desc
    LLM -->|Provides Args for| Schema
    UserIntent --> LLM
    Schema -->|Validated by| Exec
    Exec -->|Triggers| Tx
    Tx -->|Protects| SymTable
    Tx -->|Protects| DTM
```
**Sources:** [src/main/java/ghidrassistmcp/McpTool.java:14-45](), [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:1-50](), [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:115-125]()

## Best Practices

*   **Consolidation**: Avoid creating many small tools. If tools share a similar domain (e.g., different types of comments), use a single tool with an `action` parameter [src/main/java/ghidrassistmcp/tools/CommentsTool.java:1-20]().
*   **Error Handling**: Return errors as text content within the `CallToolResult` rather than throwing exceptions, so the LLM can understand what went wrong [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:64-68]().
*   **Threading**: Tools are executed on the MCP server's thread pool. If you need to interact with Ghidra UI components, use `SwingUtilities.invokeLater`. However, most database operations via `Program` are thread-safe if wrapped in transactions.
*   **Context**: Use `backend.getActivePlugin()` to access the current address or function if the user didn't provide them as arguments [src/main/java/ghidrassistmcp/McpTool.java:39-41]().

**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:100-144](), [src/main/java/ghidrassistmcp/McpTool.java:36-45]()

---

# Page: Adding Resources and Prompts

# Adding Resources and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java](src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java)
- [src/main/java/ghidrassistmcp/cache/CacheEntry.java](src/main/java/ghidrassistmcp/cache/CacheEntry.java)
- [src/main/java/ghidrassistmcp/cache/McpCache.java](src/main/java/ghidrassistmcp/cache/McpCache.java)
- [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java](src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/DocumentFunctionPrompt.java](src/main/java/ghidrassistmcp/prompts/DocumentFunctionPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java](src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/McpPrompt.java](src/main/java/ghidrassistmcp/prompts/McpPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java](src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java)
- [src/main/java/ghidrassistmcp/resources/McpResource.java](src/main/java/ghidrassistmcp/resources/McpResource.java)
- [src/main/java/ghidrassistmcp/resources/McpResourceRegistry.java](src/main/java/ghidrassistmcp/resources/McpResourceRegistry.java)

</details>



This page provides a technical guide for extending GhidrAssistMCP with new **Resources** and **Prompts**. While Tools are designed for active interrogation and modification of the Ghidra database, Resources provide a way to expose static or semi-static data via URIs, and Prompts provide pre-configured analysis workflows that inject Ghidra context into the LLM's conversation.

## MCP Resources

Resources in GhidrAssistMCP allow clients to fetch specific program data using a URI-based addressing scheme. All resources are managed by the `McpResourceRegistry` [src/main/java/ghidrassistmcp/resources/McpResourceRegistry.java:18-19]().

### Implementation: The McpResource Interface

To add a new resource, you must implement the `McpResource` interface [src/main/java/ghidrassistmcp/resources/McpResource.java:11-57]().

| Method | Description |
| :--- | :--- |
| `getUriPattern()` | Returns the URI template, e.g., `ghidra://program/{name}/info` [src/main/java/ghidrassistmcp/resources/McpResource.java:16](). |
| `canHandle(String uri)` | Logic to determine if a requested URI matches this resource [src/main/java/ghidrassistmcp/resources/McpResource.java:48](). |
| `extractParams(String uri)` | Parses the URI to extract variables (like `{name}`) into a Map [src/main/java/ghidrassistmcp/resources/McpResource.java:56](). |
| `readContent(Program program, Map params)` | The core logic that queries the Ghidra `Program` and returns a String [src/main/java/ghidrassistmcp/resources/McpResource.java:40](). |
| `getMimeType()` | Returns the content type (usually `text/plain` or `application/json`) [src/main/java/ghidrassistmcp/resources/McpResource.java:31](). |

### Resource Data Flow

The following diagram illustrates how a URI request from an MCP client is resolved to Ghidra program data.

**Resource Resolution Flow**
```mermaid
graph TD
    subgraph "MCP Client Space"
        A["Client Request: ghidra://program/win32.exe/info"]
    end

    subgraph "GhidrAssistMCPServer (Transport)"
        B["Jetty Servlet"] --> C["McpServer Handler"]
    end

    subgraph "GhidrAssistMCPBackend (Logic)"
        C --> D["McpResourceRegistry.readResource(uri)"]
        D --> E["McpResource.canHandle(uri)"]
        E --> F["McpResource.extractParams(uri)"]
        F --> G["McpResource.readContent(Program, params)"]
    end

    subgraph "Ghidra Code Entity Space"
        G --> H["ghidra.program.model.listing.Program"]
        H --> I["Program.getListing()"]
        H --> J["Program.getFunctionManager()"]
    end

    G -- "String Content" --> C
    C -- "McpSchema.ResourceContent" --> A
```
**Sources:** [src/main/java/ghidrassistmcp/resources/McpResourceRegistry.java:49-74](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:121-125]()

---

## MCP Prompts

Prompts are templates that guide the AI's behavior by providing structured instructions and relevant Ghidra context. Unlike tools, which return raw data, prompts return a list of `PromptMessage` objects to be included in the LLM's context window.

### Implementation: The McpPrompt Interface

To add a new prompt, implement the `McpPrompt` interface [src/main/java/ghidrassistmcp/prompts/McpPrompt.java:15-40]().

*   **`getArguments()`**: Defines the parameters the client must provide (e.g., `function_name`) using `McpSchema.PromptArgument` [src/main/java/ghidrassistmcp/prompts/McpPrompt.java:30]().
*   **`generatePrompt(Map arguments, Program program)`**: The primary logic. It uses the arguments to find code entities in the `Program`, extracts relevant context (like decompilation), and builds a `GetPromptResult` [src/main/java/ghidrassistmcp/prompts/McpPrompt.java:39]().

### Example: AnalyzeFunctionPrompt
The `AnalyzeFunctionPrompt` demonstrates how to bridge the gap between a user-provided name and Ghidra's internal objects:
1.  **Resolution**: It calls `findFunction` to resolve a string name or address to a `ghidra.program.model.listing.Function` [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java:135-154]().
2.  **Context Extraction**: It uses `DecompInterface` to get the C representation of the function [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java:156-168]().
3.  **Message Construction**: It bundles metadata (calling convention, parameters, xrefs) into a Markdown-formatted message for the LLM [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java:57-132]().

**Prompt Context Injection Diagram**
```mermaid
graph LR
    subgraph "Natural Language Space"
        U["User: 'Analyze this function'"]
        P["Prompt: analyze_function"]
        Arg["Argument: 'main'"]
    end

    subgraph "Ghidra Code Entity Space"
        FM["ghidra.program.model.listing.FunctionManager"]
        F["ghidra.program.model.listing.Function"]
        DI["ghidra.app.decompiler.DecompInterface"]
    end

    P --> Arg
    Arg -- "lookup" --> FM
    FM --> F
    F -- "decompile" --> DI
    DI -- "C Code" --> Result["McpSchema.GetPromptResult"]
    Result -- "Context Window" --> U
```
**Sources:** [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java:44-133](), [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java:57-71]()

---

## Registration Process

For the server to expose new resources or prompts, they must be registered in the `GhidrAssistMCPBackend`.

### 1. Registering Resources
Resources are added to the `McpResourceRegistry` during backend initialization.
*   **Location**: `GhidrAssistMCPBackend` constructor.
*   **Mechanism**: `resourceRegistry.registerResource(new MyNewResource())` [src/main/java/ghidrassistmcp/resources/McpResourceRegistry.java:24-28]().

### 2. Registering Prompts
Prompts are added to the `McpPromptRegistry`.
*   **Location**: `GhidrAssistMCPBackend` constructor.
*   **Mechanism**: `promptRegistry.registerPrompt(new MyNewPrompt())` [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java:25-28]().

### 3. Server Exposure
The `GhidrAssistMCPServer` automatically detects these registrations during the `start()` sequence. It iterates through the registries and binds them to the MCP transport:

```java
// Logic inside GhidrAssistMCPServer.java
if (backend instanceof GhidrAssistMCPBackend) {
    GhidrAssistMCPBackend ghidraBackend = (GhidrAssistMCPBackend) backend;
    registerResources(sseServerBuilder, streamableServerBuilder, ghidraBackend);
    registerPrompts(sseServerBuilder, streamableServerBuilder, ghidraBackend);
}
```
**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:121-125](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:213-241](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:243-268]()

## Summary of Key Classes

| Class | Role |
| :--- | :--- |
| `McpResourceRegistry` | Stores and retrieves `McpResource` instances by URI [src/main/java/ghidrassistmcp/resources/McpResourceRegistry.java:18](). |
| `McpPromptRegistry` | Stores and executes `McpPrompt` instances by name [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java:18](). |
| `AnalyzeFunctionPrompt` | Example prompt for comprehensive function analysis [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java:20](). |
| `IdentifyVulnerabilityPrompt` | Example prompt for security-focused analysis [src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java:20](). |
| `DocumentFunctionPrompt` | Example prompt for generating Doxygen/Markdown docs [src/main/java/ghidrassistmcp/prompts/DocumentFunctionPrompt.java:20](). |

**Sources:** [src/main/java/ghidrassistmcp/resources/McpResourceRegistry.java:1-83](), [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java:1-80](), [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java:1-169]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.gradle](build.gradle)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java](src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java](src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java](src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java](src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java)
- [src/main/java/ghidrassistmcp/McpTool.java](src/main/java/ghidrassistmcp/McpTool.java)
- [src/main/java/ghidrassistmcp/cache/CacheEntry.java](src/main/java/ghidrassistmcp/cache/CacheEntry.java)
- [src/main/java/ghidrassistmcp/cache/McpCache.java](src/main/java/ghidrassistmcp/cache/McpCache.java)
- [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java](src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/DocumentFunctionPrompt.java](src/main/java/ghidrassistmcp/prompts/DocumentFunctionPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java](src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/McpPrompt.java](src/main/java/ghidrassistmcp/prompts/McpPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java](src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java)
- [src/main/java/ghidrassistmcp/resources/McpResource.java](src/main/java/ghidrassistmcp/resources/McpResource.java)
- [src/main/java/ghidrassistmcp/tasks/McpTask.java](src/main/java/ghidrassistmcp/tasks/McpTask.java)
- [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java](src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java)
- [src/main/java/ghidrassistmcp/tools/StructTool.java](src/main/java/ghidrassistmcp/tools/StructTool.java)

</details>



This glossary defines the technical terms, architecture components, and domain-specific concepts used throughout the GhidrAssistMCP codebase. It serves as a reference for onboarding engineers to understand the mapping between Model Context Protocol (MCP) primitives and Ghidra's internal APIs.

## Architecture & Coordination

### GhidrAssistMCPManager
A singleton coordinator that manages the lifecycle of the MCP server across multiple Ghidra `CodeBrowser` windows. It ensures that only one server instance runs on a specific port regardless of how many Ghidra tools are open.
*   **Key Responsibility**: Tracking `activeTool` and `activePlugin` to provide context hints to the AI.
*   **Implementation**: [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:25-47]()
*   **Lifecycle**: Starts the server on the first tool registration and stops it when the last tool is closed. [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:93-114]()

### GhidrAssistMCPBackend
The central orchestration engine that implements `McpBackend`. it holds the registry of all available tools, resources, and prompts.
*   **Key Responsibility**: Executing tool calls, managing the result cache, and dispatching async tasks.
*   **Implementation**: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:73-85]()
*   **Data Flow**: Receives requests from the `GhidrAssistMCPServer`, resolves the target `Program`, and invokes the corresponding `McpTool`. [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:214-250]()

### GhidrAssistMCPServer
The transport layer that embeds a Jetty server to expose MCP endpoints via HTTP.
*   **Transports**: Supports **SSE** (Server-Sent Events) and **Streamable HTTP**. [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:81-94]()
*   **Endpoints**: Default SSE at `/sse` and Streamable at `/mcp/*`. [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:134-141]()

### Diagram: System Component Mapping
This diagram bridges the Natural Language concepts to the specific Java classes and Ghidra entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MCP Client (e.g. Claude)"]
        B["Ghidra UI Context"]
        C["Background Analysis"]
    end

    subgraph "Code Entity Space"
        A -->|HTTP/SSE| D["GhidrAssistMCPServer"]
        D -->|Delegates to| E["GhidrAssistMCPBackend"]
        E -->|Lookups| F["McpCache"]
        E -->|Submits to| G["McpTaskManager"]
        B -->|Focus Events| H["GhidrAssistMCPManager"]
        H -->|Updates| E
        E -->|Queries| I["Ghidra Program/Listing"]
    end

    D["GhidrAssistMCPServer"]
    E["GhidrAssistMCPBackend"]
    F["McpCache"]
    G["McpTaskManager"]
    H["GhidrAssistMCPManager"]
    I["ghidra.program.model.listing.Program"]
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:35-52](), [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:73-85](), [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:25-47]()

---

## MCP Primitives

### McpTool
An interface representing a functional capability exposed to the AI.
*   **Consolidated Tools**: A design pattern where multiple related Ghidra operations are bundled into one MCP tool using an `action` parameter (e.g., the `struct` tool). [src/main/java/ghidrassistmcp/tools/StructTool.java:63-140]()
*   **Annotations**: Tools define flags like `isReadOnly`, `isLongRunning`, and `isCacheable`. [src/main/java/ghidrassistmcp/McpTool.java:54-105]()

### McpResource
Static or semi-static data entities exposed via URIs (e.g., `ghidra://program/BinaryName/functions`).
*   **Implementation**: `McpResource` and `McpResourceRegistry`. [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:90-91]()

### McpPrompt
Pre-defined templates that guide the AI in performing specific reverse engineering workflows.
*   **Examples**: `IdentifyVulnerabilityPrompt`, `DocumentFunctionPrompt`. [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:94-96]()
*   **Logic**: Prompts pull current decompiler or function metadata to build a rich user message. [src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java:57-76]()

---

## Internal Subsystems

### McpCache
A result caching system that maps `(ToolName + Arguments + ProgramName)` to a `CallToolResult`.
*   **Invalidation**: Entries are invalidated if the program's `modificationNumber` changes. [src/main/java/ghidrassistmcp/cache/CacheEntry.java:85-98]()
*   **Destructive Operations**: Tools marked `isDestructive` (like `delete_data_type`) trigger a full cache clear upon execution. [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:127-129]()

### McpTaskManager
Manages the lifecycle of long-running tasks.
*   **Async Execution**: When `isLongRunning` is true and async is enabled in the UI, the backend returns a `taskId` immediately. [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:235-245]()
*   **Retention**: Tasks are typically retained for 1 hour for polling via `get_task_status`.

### Diagram: Tool Execution Pipeline
Mapping the flow from an MCP Request to Ghidra API execution.

```mermaid
sequenceDiagram
    participant C as MCP Client
    participant S as GhidrAssistMCPServer
    participant B as GhidrAssistMCPBackend
    participant T as McpTool (e.g. StructTool)
    participant G as Ghidra API

    C->>S: POST /sse/message (call_tool: "struct")
    S->>B: callTool("struct", params)
    B->>B: resolveProgram(params.program_name)
    B->>B: checkCache(tool, params)
    alt is Cache Hit
        B-->>S: Return Cached Result
    else is Cache Miss
        B->>T: execute(params, program)
        T->>G: startTransaction("Structure Operation")
        G-->>T: Transaction ID
        T->>G: dtm.createStructure(...)
        G-->>T: Success
        T->>G: endTransaction(true)
        T-->>B: McpSchema.CallToolResult
        B->>B: updateCache()
        B-->>S: Result
    end
    S-->>C: JSON-RPC Response
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:108-113](), [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:214-250](), [src/main/java/ghidrassistmcp/tools/StructTool.java:140-180]()

---

## Domain Concepts

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Active Context** | The specific Ghidra `Program` and `Address` currently focused in the UI, used to provide "hints" to the AI. | [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:180-195]() |
| **Modification Number** | A counter in Ghidra's `Program` object that increments on every database change. Used for cache validation. | [src/main/java/ghidrassistmcp/cache/CacheEntry.java:53-55]() |
| **Consolidated Tool** | A single `McpTool` implementation that handles multiple logical actions to keep the AI's tool list manageable. | [src/main/java/ghidrassistmcp/tools/StructTool.java:63-64]() |
| **SSE** | Server-Sent Events; the primary unidirectional push mechanism for MCP server-to-client communication. | [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:81-87]() |
| **Program Resolution** | The logic that determines which open binary to operate on based on the `program_name` parameter or UI focus. | [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:310-330]() |

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:180-195](), [src/main/java/ghidrassistmcp/cache/CacheEntry.java:53-55](), [src/main/java/ghidrassistmcp/tools/StructTool.java:63-64](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:81-87]()