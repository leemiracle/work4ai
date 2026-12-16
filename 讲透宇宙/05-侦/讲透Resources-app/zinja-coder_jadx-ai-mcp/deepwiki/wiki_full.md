# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.md](docs/index.md)

</details>



JADX-AI-MCP is an AI-powered Android reverse engineering toolkit that bridges the [JADX decompiler](https://github.com/skylot/jadx) with Large Language Models (LLMs) through the [Model Context Protocol (MCP)](https://modelcontextprotocol.io). It enables a "Decompile → Context-Aware Code Review → AI Recommendations" workflow, allowing security researchers and reverse engineers to analyze APKs with the assistance of models like Claude in real-time. [README.md:116-121](), [docs/index.md:3-12]()

## System Components

The system is a distributed architecture consisting of two primary components that synchronize the "Code Entity Space" of a decompiled APK with the "Natural Language Space" of an AI assistant: [README.md:162-168](), [docs/index.md:7-12]()

1.  **JADX-AI-MCP Plugin (Java)**: A plugin for the JADX-GUI that runs an internal HTTP server (typically on port 8650). It uses the JADX API to extract class structures, method source code, and resources, exposing them via JSON routes. [docs/index.md:9-9](), [docs/index.md:48-51]()
2.  **JADX-MCP-Server (Python)**: A standalone server built on the `FastMCP` framework. It translates incoming MCP tool calls from an LLM client into specific HTTP requests directed at the JADX plugin. [docs/index.md:10-10](), [docs/index.md:43-46]()

### Component Interaction Diagram

The following diagram maps the high-level system names to the specific code entities and protocols used for communication.

**Bridging Natural Language to Code Entities**
```mermaid
graph TB
    subgraph "Natural Language Space (User/LLM)"
        User["User"] -- "Natural Language" --> LLMClient["LLM Client (Claude Desktop/Cherry Studio)"]
    end

    subgraph "MCP Bridge (Python)"
        LLMClient -- "JSON-RPC (MCP Protocol)" --> FastMCP["FastMCP Framework (jadx_mcp_server.py)"]
        FastMCP -- "Tool: get_class_source" --> HTTPClient["httpx.AsyncClient"]
    end

    subgraph "Code Entity Space (Java/JADX)"
        HTTPClient -- "HTTP GET /class/source" --> Javalin["Javalin Server (JadxServer)"]
        Javalin --> RouteHandlers["Route Handlers (ClassRoutes.java)"]
        RouteHandlers --> JADXAPI["JADX Wrapper (JadxWrapper.java)"]
        JADXAPI --> APKData["Decompiled APK (Java/Smali/Resources)"]
    end
```
Sources: [README.md:124-134](), [docs/index.md:38-63](), [docs/index.md:70-75]()

## Key Capabilities

JADX-AI-MCP enhances standard reverse engineering by providing the LLM with "eyes" into the decompiled project. [docs/index.md:16-33]()

### 1. Advanced Analysis
*   **Cross-Reference (Xref) Tracking**: The AI can follow call graphs to see where a specific method or field is used across the entire codebase. [docs/index.md:18-18]()
*   **Resource Inspection**: Access to `AndroidManifest.xml`, `strings.xml`, and layout files to understand app permissions and entry points. [docs/index.md:19-19]()
*   **Smali Analysis**: Direct access to low-level bytecode for cases where Java decompilation is incomplete or obfuscated. [docs/index.md:20-20]()

### 2. Security & Refactoring
*   **Vulnerability Detection**: Automated SAST (Static Application Security Testing) to find insecure API usage or hardcoded secrets. [docs/index.md:23-26]()
*   **Intelligent Refactoring**: The AI can suggest and execute renames for obfuscated classes, methods, and variables (e.g., renaming `class a` to `class NetworkManager`). [docs/index.md:29-29]()

### 3. Debugging Support
*   **Runtime Context**: During active JADX debugging sessions, the AI can inspect variable values and analyze stack traces. [docs/index.md:30-30]()

## Data Flow: Tool Invocation

When an LLM decides to use a tool (e.g., `get_class_source`), the request flows through multiple layers of abstraction.

**Tool Execution Sequence**
```mermaid
sequenceDiagram
    participant LLM as "LLM (Claude)"
    participant Server as "jadx-mcp-server (Python)"
    participant Plugin as "JADX-AI-MCP (Java)"
    participant JADX as "JADX Core Engine"

    LLM->>Server: call_tool("get_class_source", {"class_name": "com.app.MainActivity"})
    Note over Server: Translates to HTTP request
    Server->>Plugin: GET http://localhost:8650/class/source?cls=com.app.MainActivity
    Plugin->>JADX: getDecompiledClass("com.app.MainActivity")
    JADX-->>Plugin: Java Source Code String
    Plugin-->>Server: JSON { "status": "success", "source": "..." }
    Server-->>LLM: MCP Tool Result (Source Code)
    Note over LLM: Analyzes code and responds to User
```
Sources: [README.md:124-134](), [docs/index.md:38-63]()

## Core MCP Tools

The system exposes a wide array of tools to the LLM. These are categorized by their function within the reverse engineering lifecycle. [README.md:177-185](), [docs/index.md:128-159]()

| Category | Key Tools | Purpose |
| :--- | :--- | :--- |
| **Class Analysis** | `get_class_source`, `get_methods_of_class` | Retrieve code and structure of Java classes. |
| **Search** | `search_classes_by_keyword`, `search_code` | Find specific logic or strings across the APK. |
| **Resources** | `get_manifest`, `get_strings` | Inspect Android metadata and static resources. |
| **Xrefs** | `get_class_xrefs`, `get_method_xrefs` | Map relationships and dependencies between entities. |
| **Refactoring** | `rename_class`, `rename_method` | Improve code readability by deobfuscating names. |
| **Debug** | `get_debug_variables`, `get_stack_trace` | Analyze state during a live debugging session. |

Sources: [README.md:181-187](), [docs/index.md:130-159]()

## Technical Requirements

| Component | Requirement | Role |
| :--- | :--- | :--- |
| **Java** | 11+ | Runs the JADX-GUI and the Plugin. [README.md:12](), [docs/index.md:83-83]() |
| **Python** | 3.10+ | Runs the MCP Server bridge. [README.md:13](), [docs/index.md:84-84]() |
| **JADX** | 1.5.1+ | The underlying decompilation engine. [docs/index.md:85-85]() |
| **UV** | Latest | Recommended Python package manager for the server. [docs/index.md:86-86]() |

Sources: [README.md:12-13](), [docs/index.md:81-86]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [pom.xml](pom.xml)

</details>



This document provides a detailed overview of the JADX-AI-MCP system architecture, explaining the core components, their interactions, data flow, threading model, and security model. It focuses on the technical structure that enables AI-powered Android code analysis through the integration of JADX GUI with LLMs via the Model Context Protocol (MCP).

## 1. High-Level Design

The system follows a **3-Tier Architecture** designed to bridge the gap between static analysis tools and Large Language Models:

1.  **Presentation Tier**: LLM Clients (e.g., Claude Desktop, Cherry Studio, or custom MCP clients).
2.  **Application Tier**: **JADX MCP Server** (Python), acting as a protocol translator between MCP (JSON-RPC) and the plugin's internal HTTP API.
3.  **Data Tier**: **JADX-AI-MCP Plugin** (Java) integrated into JADX GUI, providing direct access to the `JadxWrapper` and decompiled `JavaClass` entities.

### System Component Diagram
The following diagram bridges the "Natural Language Space" (LLM) to "Code Entity Space" (JADX Internal Classes).

```mermaid
graph TD
    subgraph "Presentation (LLM Space)"
        Claude["Claude LLM / MCP Client"]
    end

    subgraph "Application (Bridge Space)"
        MCPServer["JADX MCP Server (Python)"]
        FastMCP["FastMCP Library"]
        HttpxClient["httpx.AsyncClient"]
    end

    subgraph "Data (Code Entity Space)"
        Javalin["Javalin Server (Jetty)"]
        Plugin["JadxAIMCP Plugin Class"]
        JadxWrapper["jadx.api.JadxDecompiler / JadxWrapper"]
        MainWindow["jadx.gui.ui.MainWindow"]
        
        subgraph "Internal Entities"
            JavaClass["jadx.api.JavaClass"]
            JavaMethod["jadx.api.JavaMethod"]
            ResourceFile["jadx.api.ResourceFile"]
        end
    end

    Claude <-- "JSON-RPC (stdio/SSE)" --> FastMCP
    FastMCP --- MCPServer
    MCPServer -- "HTTP GET/POST" --> HttpxClient
    HttpxClient -- "127.0.0.1:8650" --> Javalin
    Javalin --> Plugin
    Plugin --> MainWindow
    Plugin --> JadxWrapper
    JadxWrapper --> JavaClass
    JavaClass --> JavaMethod
    JadxWrapper --> ResourceFile
```

Sources: [docs/architecture.md:5-31](), [src/main/java/jadx/gui/plugins/JadxAIMCP.java:32-59](), [pom.xml:30-41]()

## 2. Component Interaction Flow

The interaction follows a strict request-response lifecycle. Note that the Python server transforms MCP tool calls into specific HTTP routes handled by the Java plugin.

### Sequence Diagram: MCP Tool Invocation

```mermaid
sequenceDiagram
    participant LLM as LLM Client
    participant PY as JADX MCP Server (Python)
    participant JV as JadxAIMCP Plugin (Java)
    participant JX as JADX Core / GUI

    LLM->>PY: JSON-RPC: call_tool("get_class_source", {"class": "com.util.Auth"})
    PY->>JV: HTTP GET /class-source?class=com.util.Auth
    JV->>JX: JadxWrapper.searchJavaClass("com.util.Auth")
    JX-->>JV: JavaClass Instance
    JV->>JX: SwingUtilities.invokeAndWait(javaClass::getCode)
    JX-->>JV: "public class Auth { ... }"
    JV-->>PY: HTTP 200 OK (JSON Source)
    PY-->>LLM: MCP Tool Result (Text Content)
```

Sources: [README.md:124-134](), [docs/architecture.md:47-56](), [src/main/java/jadx/gui/plugins/JadxAIMCP.java:101-150]()

## 3. Threading and Concurrency Model

The system operates across two distinct process environments with different threading requirements:

### Python Server (AsyncIO)
- **Event Loop**: Uses `asyncio` for non-blocking I/O, allowing it to handle multiple MCP tool calls or resource requests concurrently [docs/architecture.md:37-40]().
- **Transport**: Supports both `stdio` (standard input/output) and HTTP SSE (Server-Sent Events) for MCP communication [README.md:162-170]().

### Java Plugin (Multi-threaded & EDT)
- **HTTP Server**: Uses **Javalin** (built on Jetty), which utilizes a thread pool for handling incoming requests [pom.xml:30-35](), [docs/architecture.md:43-44]().
- **UI Safety**: **CRITICAL.** Because JADX is a Swing application, any call that interacts with the UI or triggers decompilation (like `javaClass.getCode()`) must be executed on the **Event Dispatch Thread (EDT)** to avoid `ConcurrentModificationException` [docs/architecture.md:45-56]().
- **Pattern**: The plugin uses `SwingUtilities.invokeAndWait` or `invokeLater` within its route handlers to safely fetch data from the JADX core [docs/architecture.md:52-56]().

Sources: [docs/architecture.md:35-56](), [pom.xml:30-35]()

## 4. Security Model

The system is designed for local reverse engineering environments and prioritizes isolation:

- **Network Binding**: The Javalin server in the plugin binds strictly to `127.0.0.1` [docs/architecture.md:75-76]().
- **Proxy Isolation**: The Python `httpx` client is configured with `trust_env=False` to prevent system-level proxies from intercepting internal traffic between the server and the plugin [docs/architecture.md:84-85]().
- **Stream Integrity**: When using `stdio` transport, the Python server redirects all application logs and banners to `stderr`, reserving `stdout` exclusively for JSON-RPC messages to prevent protocol corruption [docs/architecture.md:85-86]().
- **Input Validation**: Refactoring operations (like renaming) validate inputs against Java naming rules to prevent code injection [docs/architecture.md:81-82]().

Sources: [docs/architecture.md:72-86]()

## 5. Performance and State Management

### Pagination Strategy
Large APKs can contain tens of thousands of classes, which would overwhelm LLM context windows and cause network timeouts.
- **Offset/Count**: List-based endpoints (like `/all-classes`) implement pagination using `offset` and `count` parameters [docs/architecture.md:91-101]().
- **Default Page Size**: 100 items [docs/architecture.md:99]().

### State Management
- **Persistent State**: The plugin stores configuration (like the HTTP port) in the `Java Preferences` node `com.zin.jadxaimcp` [docs/architecture.md:62-64]().
- **Transient State**: The Python server is largely stateless; project context is maintained by the active JADX GUI session [docs/architecture.md:66-68]().

Sources: [docs/architecture.md:60-70](), [docs/architecture.md:91-101]()

## 6. Major Components (Child Pages)

For detailed information on specific subsystems, refer to the following pages:

*   **[JADX-AI-MCP Plugin](#2.1)**: Details on the Java implementation, Javalin routes, and JADX API integration.
*   **[JADX MCP Server](#2.2)**: Details on the Python FastMCP implementation and CLI configurations.
*   **[Model Context Protocol (MCP)](#2.3)**: Deep dive into the JSON-RPC schema and specific tools available to the LLM.

Sources: [README.md:116-122](), [README.md:166-170]()

---

# Page: JADX-AI-MCP Plugin

# JADX-AI-MCP Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java](src/main/java/com/zin/jadxaimcp/JadxAIMCP.java)
- [src/main/java/com/zin/jadxaimcp/server/PluginServer.java](src/main/java/com/zin/jadxaimcp/server/PluginServer.java)
- [src/main/java/com/zin/jadxaimcp/ui/PluginMenu.java](src/main/java/com/zin/jadxaimcp/ui/PluginMenu.java)
- [src/main/java/com/zin/jadxaimcp/utils/JadxAIMCPBanner.java](src/main/java/com/zin/jadxaimcp/utils/JadxAIMCPBanner.java)
- [src/main/resources/META-INF/services/jadx.api.plugins.JadxPlugin](src/main/resources/META-INF/services/jadx.api.plugins.JadxPlugin)

</details>



The JADX-AI-MCP Plugin is the core Java component that integrates directly into the JADX GUI. It exposes an HTTP API that allows the [JADX MCP Server](2.2) to programmatically query decompiled code, perform refactoring, and retrieve UI state. It handles the lifecycle of the embedded server, manages user configuration via the JADX menu, and bridges the "Natural Language Space" of LLM tools to the "Code Entity Space" of JADX API objects.

## 1. Internal Architecture

The plugin is built as a standard `JadxPlugin` that initializes an embedded [Javalin](https://javalin.io/) HTTP server. It uses a singleton-like pattern to manage the active instance and ensures that only one server runs at a time, even across plugin reloads.

### 1.1 Lifecycle Management
The plugin implements a sophisticated "Delayed Initialization" strategy to ensure the HTTP server only starts once JADX has fully loaded the APK/DEX content.

- **Singleton Pattern**: The `activeInstance` static field tracks the current plugin state to prevent leaked threads or port conflicts during JADX "Reset Code Cache" operations [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:37-73]().
- **Delayed Startup**: Uses a `ScheduledExecutorService` (named `JADX-AI-MCP-Startup`) to poll `isJadxFullyLoaded()` every second [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:122-144]().
- **Fallback Mechanism**: A 30-second timeout forces the server to start if JADX loading state remains ambiguous [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:146-152]().
- **Port Persistence**: Uses Java `Preferences` to store and retrieve the user-configured port (default `8650`) [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:32-41]().

### 1.2 Cross-Classloader Socket Management
To solve issues where JADX reloads plugins (invalidating classloaders while leaving sockets open), the `PluginServer` stores the underlying `ServerSocketChannel` in JVM-wide System properties under the key `jadx-ai-mcp-server-channel` [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:14-15](). This allows a new instance of the plugin to forcefully close the socket held by a previous, now-unreachable classloader [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:120-138]().

Sources: [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:29-152](), [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:12-138]().

## 2. UI Integration via PluginMenu

The `PluginMenu` class integrates the MCP controls into the JADX GUI menu bar. It dynamically finds or creates a "Plugins" menu and appends the "JADX AI MCP Server" submenu [src/main/java/com/zin/jadxaimcp/ui/PluginMenu.java:120-139]().

**Key UI Actions:**
- **Configure Port**: Launches a `JOptionPane` to update `currentPort` [src/main/java/com/zin/jadxaimcp/ui/PluginMenu.java:156-177]().
- **Restart Server**: Triggers `plugin.restartServer()`, which spawns a daemon thread to stop the server, wait for port release, and restart [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:182-208]().
- **Server Status**: Displays a diagnostic dialog showing the port, running state, and total classes loaded [src/main/java/com/zin/jadxaimcp/ui/PluginMenu.java:184-205]().

Sources: [src/main/java/com/zin/jadxaimcp/ui/PluginMenu.java:40-180](), [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:182-208]().

## 3. Data Flow: From HTTP to JADX Entities

The `PluginServer` acts as a router, delegating requests to specific Route Controller classes. These controllers bridge the gap between HTTP parameters and JADX's internal representation of code.

### 3.1 Entity Mapping Diagram
This diagram shows how the plugin maps incoming HTTP requests to JADX internal API objects.

| HTTP Route | Controller Class | JADX Entity Accessed |
| :--- | :--- | :--- |
| `/class/source` | `ClassRoutes` | `jadx.api.JavaClass` |
| `/method/info` | `MethodRoutes` | `jadx.api.JavaMethod` |
| `/xref/callers` | `XrefsRoutes` | `jadx.api.data.ICodeRename` |
| `/refactor/rename` | `RefactoringRoutes` | `jadx.gui.JadxWrapper` |

```mermaid
graph LR
    subgraph "HTTP Request Space"
        REQ["GET /class/source?class=com.foo.Bar"]
    end

    subgraph "Plugin Controller Layer"
        CR["ClassRoutes.handleGetSource()"]
        PU["PaginationUtils.paginate()"]
    end

    subgraph "JADX Code Entity Space"
        JW["JadxWrapper"]
        JC["JavaClass (com.foo.Bar)"]
        JCM["JavaMethod"]
    end

    REQ --> CR
    CR --> JW
    JW --> JC
    JC --> JCM
    CR -.-> PU
```
Sources: [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:157-200](), [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:1-50]().

### 3.2 Request Lifecycle
When a request arrives at the `PluginServer`, the following flow occurs:

1. **Routing**: Javalin matches the path to a registered handler in `registerRoutes()` [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:157-200]().
2. **Context Access**: The handler uses the `MainWindow` reference to access the `JadxWrapper` [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:26-30]().
3. **Pagination**: For large code outputs, `PaginationUtils` is used to split the source code into chunks suitable for LLM context windows [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:29]().
4. **Serialization**: The resulting JADX entities are converted to JSON and returned to the MCP Server.

```mermaid
sequenceDiagram
    participant MCPS as "JADX MCP Server"
    participant PS as "PluginServer (Javalin)"
    participant RT as "Route Controller (e.g. ClassRoutes)"
    participant JXW as "JadxWrapper / MainWindow"

    MCPS->>PS: GET /class/source?class=...
    PS->>RT: handleGetSource(ctx)
    RT->>JXW: getDecompiler().searchClass(name)
    JXW-->>RT: JavaClass Object
    RT->>RT: javaClass.getCode()
    RT-->>PS: JSON Response
    PS-->>MCPS: HTTP 200 OK
```
Sources: [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:45-68](), [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:157-200]().

## 4. HTTP API Endpoint Groups

The plugin categorizes its functionality into several route controllers, each specializing in a specific area of the JADX API:

- **GeneralRoutes**: Health checks and server metadata [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:169]().
- **ClassRoutes**: Fetching class lists, source code, and Smali disassembly [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:172-177]().
- **MethodRoutes**: Searching for methods and extracting method-level code [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:180-182]().
- **ResourceRoutes**: Accessing `AndroidManifest.xml` and other APK resources [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:185-188]().
- **RefactoringRoutes**: Renaming classes, methods, and fields programmatically [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:191-193]().
- **XrefsRoutes**: Finding usages (callers) of methods or fields [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:199-200]().

Sources: [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:157-200]().

---

# Page: JADX MCP Server

# JADX MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/java-api.md](docs/java-api.md)
- [docs/python-api.md](docs/python-api.md)

</details>



The JADX MCP Server is a Python-based middleware component that serves as the critical bridge between the **JADX-AI-MCP Plugin** (Java) and **Model Context Protocol (MCP)** clients like Claude Desktop. It translates high-level LLM tool invocations into specific HTTP requests targeting the JADX GUI's internal state.

## 1. Role and Functionality

The server functions as a "protocol translator." While the JADX plugin exposes a raw HTTP API, the Python server wraps these endpoints into formal MCP Tool definitions. This allows an LLM to "discover" capabilities like `get_class_source` or `search_method_by_name` and execute them autonomously to gather context during a reverse engineering session.

### Technical Data Flow
The following diagram illustrates how a natural language request from a user is transformed into code-level actions within the JADX environment.

**Bridge: Natural Language to Code Entity Space**
```mermaid
sequenceDiagram
    participant LLM as "Claude LLM (MCP Client)"
    participant Srv as "jadx_mcp_server.py"
    participant Conf as "src.server.config"
    participant Plug as "PluginServer (Java)"
    participant Routes as "Route Handlers (Java)"

    Note over LLM, Routes: User asks: "Explain the logic in MainActivity"
    LLM->>Srv: Call tool: get_class_source(class_name="MainActivity")
    Srv->>Conf: get_from_jadx("class-source", {"class_name": "..."})
    Conf->>Plug: HTTP GET /class-source?class_name=MainActivity
    Plug->>Routes: ClassRoutes::getClassSource(ctx)
    Routes-->>Plug: JSON { "source": "public class MainActivity..." }
    Plug-->>Conf: 200 OK (JSON Payload)
    Conf-->>Srv: Parsed Dictionary
    Srv-->>LLM: MCP Tool Result (Source Code)
    Note over LLM: LLM processes Java source and explains to user
```
Sources: [README.md:124-134](), [jadx_mcp_server.py:11-16](), [docs/java-api.md:89-101]()

## 2. Implementation Details

### 2.1 Server Core (`jadx_mcp_server.py`)
The server is built using the `FastMCP` framework. It initializes the MCP server instance, registers all available tools, and manages the lifecycle of the connection.

*   **Initialization**: The `main()` function parses CLI arguments and performs a `health_ping()` to ensure the JADX plugin is running before accepting MCP connections [jadx_mcp_server.py:42-73]().
*   **Tool Registration**: Tools are registered using the `@mcp.tool()` decorator, which automatically generates the JSON-RPC schema required by the MCP protocol [jadx_mcp_server.py:221-224]().

### 2.2 Configuration and Transport (`src.server.config`)
The `config` module manages the state of the connection to the Java plugin.

*   **Network Binding**: By default, it connects to `127.0.0.1:8650` [src.server.config:84-87]().
*   **Proxy Isolation**: The `get_from_jadx` function explicitly sets `trust_env=False` in the `httpx.AsyncClient`. This prevents system-wide proxies (like corporate VPNs or Fiddler) from intercepting local traffic between the Python server and the Java plugin [src.server.config:143-145]().
*   **Transport Modes**:
    *   **stdio**: The default mode for Claude Desktop. Communication happens over standard input/output streams [jadx_mcp_server.py:72]().
    *   **HTTP Stream**: Enabled via `--http`. This allows remote LLM clients (like Cherry Studio or LM Studio) to connect over a network interface [jadx_mcp_server.py:69-70]().

Sources: [docs/python-api.md:5-73](), [docs/python-api.md:77-152]()

## 3. CLI Configuration Flags

The server provides several flags to customize its behavior and network footprint:

| Flag | Description | Default |
| :--- | :--- | :--- |
| `--http` | Switches transport from `stdio` to `streamable-http` | `False` |
| `--host` | Interface to bind for HTTP mode | `127.0.0.1` |
| `--port` | Port for the MCP server itself | `8651` |
| `--jadx-host` | The IP address where JADX GUI is running | `127.0.0.1` |
| `--jadx-port` | The port configured in JADX-AI-MCP Plugin settings | `8650` |

Sources: [docs/python-api.md:20-27]()

## 4. Pagination Logic (`src.PaginationUtils`)

To prevent the LLM context window from being overwhelmed by large APKs (which can have thousands of classes), the server implements a robust pagination system.

**Pagination Data Flow**
```mermaid
graph LR
    subgraph "Python Server Space"
        Tool["MCP Tool (e.g. get_all_classes)"]
        PagUtil["PaginationUtils.get_paginated_data"]
    end

    subgraph "Java Plugin Space"
        JavaPag["PaginationUtils (Java)"]
        JadxIndex["JADX Search Index"]
    end

    Tool --> PagUtil
    PagUtil -- "offset=100&limit=50" --> JavaPag
    JavaPag --> JadxIndex
    JadxIndex -- "Raw List" --> JavaPag
    JavaPag -- "JSON {items: [], total: 1000}" --> PagUtil
    PagUtil -- "JSON-RPC Tool Result" --> Tool
```

*   **Validation**: The Python `validate_pagination_params` function clamps offsets and counts to prevent memory exhaustion (Max Page Size: 10,000) [src.PaginationUtils:175-182]().
*   **Response Format**: Returns a standardized `paginated-list` type containing metadata like `has_more`, `next_offset`, and `total` items available [src.PaginationUtils:223-237]().

Sources: [docs/python-api.md:166-243](), [docs/java-api.md:166-191]()

## 5. Summary of Key Tools

The server exposes the following high-level tools to the LLM:

| Tool | Implementation Source | Purpose |
| :--- | :--- | :--- |
| `fetch_current_class` | `ClassRoutes::getClassSource` | Context-aware analysis of the active editor tab. |
| `get_class_source` | `ClassRoutes::getClassSource` | Deep dive into specific logic. |
| `search_classes_by_keyword` | `SearchRoutes::searchClasses` | Discovery of logic based on strings/keywords. |
| `get_xrefs_to_method` | `XrefsRoutes::getXrefsToMethod` | Impact analysis and call-graph tracing. |
| `rename_class` | `RefactoringRoutes::renameClass` | Deobfuscation and code cleanup. |

Sources: [README.md:181-205](), [docs/java-api.md:72-162]()

---

# Page: Model Context Protocol (MCP)

# Model Context Protocol (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)

</details>



## Purpose and Scope

The Model Context Protocol (MCP) is the open standard that enables Large Language Models (LLMs) like Claude to interact with decompiled Android code in the JADX-AI-MCP system. This page documents the MCP implementation, the specific tools exposed to AI agents, and the JSON-RPC communication lifecycle between the LLM client, the Python server, and the Java plugin.

Sources: [README.md:3-5](), [README.md:116-121]()

## Protocol Overview

MCP is a multi-layered protocol that bridges the gap between the "Natural Language Space" of an LLM and the "Code Entity Space" of a decompiler. In this architecture, the protocol facilitates a 3-tier communication flow:

1.  **LLM Client**: (e.g., Claude Desktop) Initiates requests via JSON-RPC 2.0.
2.  **MCP Server**: A Python process using `FastMCP` that translates JSON-RPC calls into HTTP requests.
3.  **JADX Plugin**: A Java-based `Javalin` server that executes actions against the JADX Core/GUI and returns raw code data.

Sources: [docs/architecture.md:7-11](), [docs/architecture.md:128-136]()

### JSON-RPC Communication Lifecycle

The following diagram illustrates the lifecycle of a single tool invocation, such as `get_class_source`.

```mermaid
sequenceDiagram
    participant LLM as "LLM Client (Claude)"
    participant PY as "JADX MCP Server (Python)"
    participant JV as "JADX AI MCP Plugin (Java)"
    participant JX as "JADX Core/GUI"

    Note over LLM, JX: JSON-RPC 2.0 over Stdio/HTTP
    LLM->>PY: call_tool("get_class_source", {"class_name": "com.ui.Main"})
    
    Note over PY, JV: Internal HTTP REST API
    PY->>JV: GET /class-source?class=com.ui.Main
    
    Note over JV, JX: JADX API / EDT Thread
    JV->>JX: jadxWrapper.searchClass("com.ui.Main")
    JX-->>JV: JavaClass object
    JV->>JV: javaClass.getCode()
    
    JV-->>PY: HTTP 200 OK { "content": "..." }
    PY-->>LLM: JSON-RPC Response { "content": [...] }
```

Sources: [README.md:124-134](), [docs/architecture.md:42-56]()

## Bridging Natural Language to Code Entities

The system maps abstract AI requests to concrete Java objects within the JADX environment.

### Entity Mapping Diagram

This diagram shows how system components correlate with specific code symbols and classes in the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Explain this class'"]
    end

    subgraph "MCP Tool Layer (Python)"
        Tool_Fcc["fetch_current_class()"]
        Tool_Gcs["get_class_source()"]
    end

    subgraph "Plugin Route Layer (Java)"
        Route_CC["/current-class"]
        Route_CS["/class-source"]
    end

    subgraph "JADX Entity Space"
        J_Plugin["JadxAIMCP"]
        J_Handler["CurrentClassHandler"]
        J_Core["JavaClass"]
    end

    UserIntent --> Tool_Fcc
    Tool_Fcc --> Route_CC
    Route_CC --> J_Handler
    J_Handler --> J_Core
```

Sources: [docs/architecture.md:13-31](), [README.md:179-200]()

## MCP Tools and Capabilities

Tools are the primary mechanism for AI interaction. Each tool is defined in the Python server and maps to a specific `Javalin` route in the Java plugin.

### Tool Definitions

| MCP Tool Name | Implementation Logic | Target Plugin Route |
| :--- | :--- | :--- |
| `fetch_current_class` | Gets source of the currently active tab in JADX GUI | `/current-class` |
| `get_all_classes` | Returns a paginated list of all classes in the APK | `/all-classes` |
| `get_class_source` | Retrieves full decompiled Java source for a specific class | `/class-source` |
| `get_method_by_name` | Extracts a specific method's body from a class | `/method-by-name` |
| `search_classes` | Searches for classes matching a keyword | `/search-class` |
| `get_smali_of_class` | Returns the Smali (intermediate) representation | `/smali-of-class` |
| `get_manifest` | Retrieves the decoded `AndroidManifest.xml` | `/manifest` |

Sources: [README.md:179-200](), [docs/architecture.md:108-114]()

## Data Flow and Constraints

### Pagination Strategy
Because Android APKs often contain thousands of classes, the MCP protocol implementation utilizes a pagination strategy to prevent LLM context overflow and network timeouts.

*   **Default Page Size**: 100 items.
*   **Parameters**: `offset` and `count` are passed from the MCP tool to the Java plugin.
*   **Implementation**: Managed by `PaginationUtils` in the Java plugin to slice lists of `JavaClass` or `JavaMethod` objects.

Sources: [docs/architecture.md:91-101]()

### Threading and Safety
A critical aspect of the MCP-to-JADX bridge is the threading model. While the MCP Server is asynchronous (`asyncio`), the JADX Plugin must interact with the **Event Dispatch Thread (EDT)** for any operation involving the GUI state (like `fetch_current_class`).

```mermaid
graph LR
    subgraph "Async Loop (Python)"
        A["httpx.AsyncClient"]
    end
    subgraph "Worker Thread (Java/Jetty)"
        B["Route Handler"]
    end
    subgraph "UI Thread (Java/EDT)"
        C["JADX GUI Access"]
    end

    A -- "HTTP Request" --> B
    B -- "SwingUtilities.invokeAndWait" --> C
    C -- "Code Data" --> B
    B -- "JSON Response" --> A
```

Sources: [docs/architecture.md:35-56]()

## Security and Transport

The MCP communication lifecycle adheres to specific security constraints:
*   **Localhost Binding**: The internal HTTP API used by MCP binds strictly to `127.0.0.1` to prevent remote exploitation.
*   **Stdio Isolation**: When running in `stdio` mode, the Python server redirects all non-protocol output (logs, banners) to `stderr` to ensure `stdout` remains a pure JSON-RPC stream.
*   **Proxy Bypass**: The Python server disables environment proxies (`trust_env=False`) to ensure local traffic to the JADX plugin is never routed through external corporate proxies.

Sources: [docs/architecture.md:72-87]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.md](docs/examples.md)
- [docs/installation.md](docs/installation.md)
- [docs/license.md](docs/license.md)
- [docs/requirements.txt](docs/requirements.txt)

</details>



This document provides comprehensive instructions for installing and configuring the JADX-AI-MCP system. The system enhances the JADX decompiler with AI-powered analysis capabilities through the Model Context Protocol (MCP).

For details on the underlying architecture, see [System Architecture](#2).

## System Components Overview

The JADX-AI-MCP system consists of a Java-based plugin for JADX and a Python-based MCP server. These components communicate over HTTP to bridge the decompiler with an LLM client.

### Natural Language to Code Mapping
The following diagram illustrates how user-facing installation concepts map to specific code entities and configurations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Install Plugin'"] 
        B["'Configure MCP Server'"]
        C["'Connect LLM'"]
    end

    subgraph "Code Entity Space"
        A1["JadxAIMCPPlugin.java"]
        A2["HttpServer.java"]
        B1["jadx_mcp_server.py"]
        B2["FastMCP Instance"]
        C1["claude_desktop_config.json"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
```
Sources: [src/main/java/com/github/zinjacoder/jadx_ai_mcp/JadxAIMCPPlugin.java:1-30](), [src/main/java/com/github/zinjacoder/jadx_ai_mcp/server/HttpServer.java:1-20](), [docs/installation.md:136-149]()

## Prerequisites

Ensure your environment meets these requirements before proceeding:

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| **Java**    | 11+             | Required for JADX and the Java plugin [docs/installation.md:10]() |
| **Python**  | 3.10+           | Required for the MCP Python server [docs/installation.md:11]() |
| **JADX**    | 1.5.1+ (r2333+) | Base decompiler [docs/installation.md:12]() |
| **uv**      | Latest          | Recommended Python package manager [docs/installation.md:82]() |

Sources: [docs/installation.md:7-12](), [docs/installation.md:80-90]()

## Installation Workflow

The setup process involves two primary stages: installing the JADX plugin and configuring the MCP server to talk to your LLM client (e.g., Claude Desktop).

```mermaid
sequenceDiagram
    participant User
    participant JADX as "JADX GUI"
    participant MCPS as "JADX MCP Server"
    participant LLM as "LLM Client (Claude)"

    Note over User, LLM: 1. Plugin Setup
    User->>JADX: Install jadx-ai-mcp.jar
    JADX->>JADX: Start HttpServer (Port 8650)

    Note over User, LLM: 2. Server Setup
    User->>MCPS: Install dependencies (uv)
    User->>LLM: Update config with server path

    Note over User, LLM: 3. Verification
    LLM->>MCPS: Initialize via stdio/HTTP
    MCPS->>JADX: Health Check (GET /)
```
Sources: [docs/installation.md:224-229](), [docs/installation.md:136-149]()

### 1. Plugin Installation
The plugin exposes JADX's internal state via a REST API. You can install it via the JADX command line, the GUI plugin manager, or by building from source.

*   **One-Line Install:** `jadx plugins --install "github:zinja-coder:jadx-ai-mcp"` [docs/installation.md:34]()
*   **Manual Install:** Download the `.jar` and use **Plugins → Install Plugin** in JADX GUI [docs/installation.md:47-48]().

For detailed steps, see [Plugin Installation](#3.1).

### 2. MCP Server Setup
The Python server (`jadx_mcp_server.py`) acts as the bridge. It translates MCP tool calls from the LLM into HTTP requests for the JADX plugin.

*   **Dependency Management:** It is highly recommended to use the `uv` package manager for a fast and isolated setup [docs/installation.md:82-90]().
*   **Running the Server:** The server can run in `stdio` mode (default for local LLM clients) or `--http` mode for remote access [docs/installation.md:233-245]().

For detailed configuration (including `uv` setup and CLI flags), see [Server Setup](#3.2).

### 3. LLM Client Configuration
To use the tools, you must register the MCP server with an LLM client.

*   **Claude Desktop:** Requires editing `claude_desktop_config.json` to point to your `uv` executable and the `jadx_mcp_server.py` script [docs/installation.md:136-149]().
*   **Other Clients:** Supports Cherry Studio and LM Studio via similar configuration patterns [docs/installation.md:180-214]().

## Network Configuration Reference

The system utilizes two distinct communication channels. Understanding these is critical for remote or containerized setups.

| Connection | Protocol | Default Port | Controlled By |
|------------|----------|--------------|---------------|
| **LLM ↔ MCP Server** | stdio or HTTP | `8651` | `--port` [docs/installation.md:235]() |
| **MCP Server ↔ JADX** | HTTP | `8650` | `--jadx-port` [docs/installation.md:237]() |

### Remote Access
If JADX is running on a different machine than the MCP server, use the `--jadx-host` flag [docs/installation.md:276](). If the MCP server needs to be accessible over the network, use `--host 0.0.0.0` [docs/installation.md:257]().

> [!DANGER]
> Binding to `0.0.0.0` exposes the server without authentication. Ensure you are on a trusted network [docs/installation.md:263-268]().

Sources: [docs/installation.md:219-238](), [docs/installation.md:253-268]()

---

# Page: Plugin Installation

# Plugin Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/installation.md](docs/installation.md)

</details>



This document provides detailed instructions for installing the JADX-AI-MCP plugin into the JADX GUI decompiler. The plugin acts as the bridge between the JADX decompilation engine and the Model Context Protocol (MCP) ecosystem.

## Prerequisites

Before installation, verify your environment meets the following requirements:

- **Java**: Version 11 or higher [docs/installation.md:10-10]()
- **Python**: Version 3.10 or higher (required for the companion server) [docs/installation.md:11-11]()
- **JADX**: Version 1.5.1 or higher (r2333+) [docs/installation.md:12-12]()

Sources: [docs/installation.md:7-13]()

## Installation Methods

### Method 1: One-Line Installation (Recommended)

The most efficient way to install the plugin is using the JADX command-line interface. This method automatically handles downloading the latest release from GitHub.

```bash
jadx plugins --install "github:zinja-coder:jadx-ai-mcp"
```

Sources: [docs/installation.md:29-37]()

### Method 2: Manual Installation via JADX-GUI

If you prefer a graphical interface or need to install a specific version:

1. Download the `jadx-ai-mcp-<version>.jar` from the [GitHub Releases](https://github.com/zinja-coder/jadx-ai-mcp/releases) page [docs/installation.md:41-43]().
2. Launch **JADX-GUI**.
3. Navigate to **Plugins** -> **Install Plugin** [docs/installation.md:47-47]().
4. Select the downloaded `.jar` file [docs/installation.md:48-48]().
5. **Restart** JADX-GUI to initialize the plugin [docs/installation.md:49-49]().

Sources: [docs/installation.md:39-51]()

### Method 3: Build from Source

For developers wishing to modify the plugin or use the latest unreleased changes:

1. Clone the repository: `git clone https://github.com/zinja-coder/jadx-ai-mcp.git` [docs/installation.md:57-57]().
2. Ensure you have the JADX dependency in your local Maven repository. This is required because the plugin depends on `io.github.skylot:jadx-all` [CONTRIBUTING.md:19-31]().
3. Run the build command:
   ```bash
   ./gradlew build
   ```
4. The resulting JAR file will be located in `build/libs/` [docs/installation.md:63-63]().
5. Install this JAR using the steps in **Method 2**.

Sources: [docs/installation.md:53-65](), [CONTRIBUTING.md:19-34]()

## Implementation Detail: Plugin Lifecycle

When the JAR is loaded, JADX identifies the plugin via the metadata. The plugin initializes an internal HTTP server (defaulting to port `8650`) to expose JADX data to the MCP server.

### Data Flow: Installation to Runtime

The following diagram maps the transition from the installation artifacts to the live code entities within JADX.

**Plugin Loading and Entity Mapping**
```mermaid
graph TD
    subgraph "Filesystem Space"
        JAR["jadx-ai-mcp.jar"]
    end

    subgraph "JADX Process Space"
        PluginLoader["jadx.core.plugins.PluginLoader"]
        PluginContext["jadx.api.plugins.JadxPluginContext"]
    end

    subgraph "Code Entity Space (Plugin)"
        MainClass["JadxAIMCPPlugin"]
        HTTPServer["JadxHttpServer"]
        PluginMenu["PluginMenu (UI)"]
    end

    JAR -- "Loaded by" --> PluginLoader
    PluginLoader -- "Instantiates" --> MainClass
    MainClass -- "Registers with" --> PluginContext
    MainClass -- "Starts" --> HTTPServer
    MainClass -- "Adds to GUI" --> PluginMenu
```
Sources: [docs/installation.md:43-49](), [docs/installation.md:224-228]()

## Verification

To confirm the plugin is active:
1. Open JADX-GUI.
2. Look for the **AI MCP** menu item or the hammer icon in the toolbar.
3. Check the logs or the plugin settings to ensure the HTTP server started on the expected port (default `8650`).

**Component Connectivity Overview**
This diagram shows how the installed plugin (`JadxAIMCPPlugin`) bridges the gap between the decompiler and the AI client.

```mermaid
sequenceDiagram
    participant LLM as "LLM Client (Claude)"
    participant PyServer as "jadx_mcp_server.py"
    participant Plugin as "JadxAIMCPPlugin (Java)"
    participant JADX as "JADX Core Engine"

    Note over Plugin, JADX: Installed via .jar
    PyServer->>Plugin: HTTP Request (Port 8650)
    Plugin->>JADX: Query Decompiled Code
    JADX-->>Plugin: Returns Code/AST
    Plugin-->>PyServer: JSON Response
    PyServer-->>LLM: MCP Tool Result
```
Sources: [docs/installation.md:224-237]()

## Next Steps
Once the plugin is installed, proceed to **[3.2 Server Setup](Server-Setup)** to configure the Python bridge required for LLM communication.

Sources: [docs/installation.md:67-67]()

---

# Page: Server Setup

# Server Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.md](docs/examples.md)
- [docs/installation.md](docs/installation.md)
- [docs/license.md](docs/license.md)
- [docs/requirements.txt](docs/requirements.txt)

</details>



This document provides detailed instructions for setting up and configuring the JADX MCP Server. This Python-based component serves as the bridge between the JADX-AI-MCP Java plugin and Model Context Protocol (MCP) clients like Claude Desktop, Cherry Studio, or LM Studio.

For instructions on installing the JADX-AI-MCP plugin itself, see [Plugin Installation](3.1).

## Server Architecture and Data Flow

The JADX MCP Server (`jadx_mcp_server.py`) acts as a protocol translator. It receives JSON-RPC requests from an LLM client via the MCP protocol and translates them into HTTP REST calls targeting the JADX-AI-MCP plugin's internal web server.

### Component Interaction Diagram
```mermaid
graph TD
    subgraph "Client Space (LLM)"
        Claude["Claude Desktop / Cherry Studio"]
    end

    subgraph "Bridge Space (Python)"
        Server["jadx_mcp_server.py"]
        FastMCP["FastMCP Framework"]
        HTTPX["httpx.AsyncClient"]
    end
    
    subgraph "Code Entity Space (Java Plugin)"
        JadxServer["Javalin Server (Port 8650)"]
        Routes["Route Handlers (e.g., ClassRoutes)"]
    end
    
    Claude <--> |"MCP (stdio/HTTP)"| FastMCP
    FastMCP --> Server
    Server --> |"Async Request"| HTTPX
    HTTPX <--> |"REST API"| JadxServer
    JadxServer --> Routes
```
Sources: [docs/installation.md:224-229](), [docs/license.md:33-35]()

## Prerequisites

- **Python**: Version 3.10 or higher. [docs/installation.md:11-11]()
- **UV Package Manager**: Highly recommended for dependency management and execution. [docs/installation.md:80-82]()
- **JADX**: Version 1.5.1+ (r2333+) with the `jadx-ai-mcp` plugin installed. [docs/installation.md:12-12]()

## Installation Procedure

### 1. Install UV Package Manager
UV is used to handle the server's dependencies (`httpx`, `fastmcp`) efficiently.
- **Linux/macOS**: `curl -LsSf https://astral.sh/uv/install.sh | sh` [docs/installation.md:85-86]()
- **Windows**: `powershell -c "irm https://astral.sh/uv/install.ps1 | iex"` [docs/installation.md:88-89]()

### 2. Obtain Server Files
Download and extract the `jadx-mcp-server.zip` from the latest release. [docs/installation.md:72-77]()

### 3. Verify Setup
Run the help command to ensure the environment is ready:
```bash
uv run jadx_mcp_server.py --help
```
Sources: [docs/installation.md:98-99]()

## LLM Client Configuration

The server supports multiple transport modes, primarily `stdio` (standard input/output) for local desktop clients and `HTTP` for remote or web-based clients.

### Claude Desktop (Recommended)
Add the server to your `claude_desktop_config.json`.
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json` [docs/installation.md:128-128]()
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json` [docs/installation.md:132-132]()

**Configuration Snippet:**
```json
{
  "mcpServers": {
    "jadx-mcp-server": {
      "command": "/path/to/uv",
      "args": [
        "--directory",
        "/path/to/jadx-mcp-server/",
        "run",
        "jadx_mcp_server.py"
      ]
    }
  }
}
```
Sources: [docs/installation.md:136-150]()

### Cherry Studio & LM Studio
Both clients support the `stdio` type. Use `uv` as the command and provide the absolute path to the server directory and script in the arguments. [docs/installation.md:180-215]()

## Networking and Remote Access

The server manages two distinct network connections:
1. **Client Connection**: Between the LLM and the MCP Server.
2. **Plugin Connection**: Between the MCP Server and the JADX Plugin.

### CLI Configuration Flags
| Flag | Default | Description |
|------|---------|-------------|
| `--http` | Off | Switches transport from `stdio` to HTTP stream. [docs/installation.md:233-233]() |
| `--host` | `127.0.0.1` | Bind address for LLM clients. [docs/installation.md:234-234]() |
| `--port` | `8651` | Port for LLM clients. [docs/installation.md:235-235]() |
| `--jadx-host` | `127.0.0.1` | IP of the machine running JADX-GUI. [docs/installation.md:236-236]() |
| `--jadx-port` | `8650` | Port of the JADX-AI-MCP plugin. [docs/installation.md:237-237]() |

### Protocol Translation Mapping
The following diagram maps high-level MCP tool requests to the internal plugin routes they trigger.

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Srv as "jadx_mcp_server.py"
    participant Plug as "JADX Plugin (Java)"

    LLM->>Srv: Call "get_class_source(class_name)"
    Srv->>Plug: HTTP GET /class/source?className=...
    Note right of Plug: ClassRoutes.java
    Plug-->>Srv: 200 OK (Source Code)
    Srv-->>LLM: MCP Result (String)

    LLM->>Srv: Call "search_method_by_name(name)"
    Srv->>Plug: HTTP GET /search/method?methodName=...
    Note right of Plug: SearchRoutes.java
    Plug-->>Srv: 200 OK (JSON List)
    Srv-->>LLM: MCP Result (Formatted List)
```
Sources: [docs/examples.md:52-57](), [docs/examples.md:112-113]()

## Security Warning: Remote Binding
When using `--host 0.0.0.0`, the server binds to all interfaces without authentication or TLS.
- **Risk**: Anyone on the network can read decompiled code or trigger refactors via the MCP tools. [docs/installation.md:265-267]()
- **Mitigation**: Use SSH tunneling or bind only to trusted internal interfaces (e.g., Docker bridge). [docs/installation.md:268-268]()

Sources: [docs/installation.md:263-268]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.md](docs/examples.md)
- [docs/license.md](docs/license.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/user-guide.md](docs/user-guide.md)

</details>



This guide provides a comprehensive overview of how to leverage the JADX-AI-MCP system to enhance Android reverse engineering workflows. By bridging the gap between the JADX decompiler and Large Language Models (LLMs) like Claude, the system allows for natural language interaction with decompiled Java code, Smali, and Android resources.

## System Workflow Overview

The JADX-AI-MCP system operates by exposing JADX internal data structures through a local HTTP API, which is then consumed by an MCP Server and presented as "tools" to an AI client.

### Natural Language to Code Entity Mapping
The following diagram illustrates how natural language intents are mapped to specific code entities and operations within the `jadx-gui` environment.

**Diagram: Intent to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        I1["'Analyze this class'"]
        I2["'Find where this is used'"]
        I3["'Rename this obfuscated variable'"]
        I4["'Check permissions'"]
    end

    subgraph "Code Entity Space (System Symbols)"
        E1["ClassNode / get_class_source"]
        E2["XRef / get_xrefs_to_method"]
        E3["Rename / rename_variable"]
        E4["Resource / get_android_manifest"]
    end

    I1 --> E1
    I2 --> E2
    I3 --> E3
    I4 --> E4

    E1 --- R1["com.github.zinja.mcp.routes.ClassRoutes"]
    E2 --- R2["com.github.zinja.mcp.routes.XrefRoutes"]
    E3 --- R3["com.github.zinja.mcp.routes.RefactorRoutes"]
    E4 --- R4["com.github.zinja.mcp.routes.ResourceRoutes"]
```
Sources: [docs/user-guide.md:27-41](), [docs/user-guide.md:143-160](), [docs/user-guide.md:178-202]()

## Core Operational Areas

The system's capabilities are divided into several functional areas, each accessible via natural language prompts in an MCP-compatible LLM client (e.g., Claude Desktop, Cherry Studio).

### 1. Class and Code Analysis
Users can fetch the source code of the currently active editor tab in JADX or request any class by its fully qualified name. The AI can perform Static Application Security Testing (SAST), summarize logic, or identify obfuscation patterns.
*   **Key Tools:** `fetch_current_class`, `get_class_source`, `get_smali_of_class`.
*   For details, see [Basic Usage](#4.1).

### 2. Global Search and Navigation
The system supports scoped searching across the entire APK, including code, comments, and string literals. This is essential for locating hardcoded secrets or API endpoints.
*   **Key Tools:** `search_classes_by_keyword`, `search_method_by_name`.
*   For details, see [Basic Usage](#4.1).

### 3. Resource and Manifest Inspection
Beyond Java code, the system can extract and analyze the `AndroidManifest.xml`, `strings.xml`, and layout files to identify over-privileged components or exposed activities.
*   **Key Tools:** `get_android_manifest`, `list_resources`, `get_strings_xml`.
*   For details, see [Basic Usage](#4.1).

### 4. Cross-Reference (Xref) Tracking
One of the most powerful features is the ability to trace data flow and call graphs. Users can ask the AI to find all callers of a specific method or all locations where a sensitive field (like an `API_KEY`) is accessed.
*   **Key Tools:** `get_xrefs_to_method`, `get_xrefs_to_class`, `get_xrefs_to_field`.
*   For details, see [Basic Usage](#4.1).

### 5. AI-Assisted Refactoring
The AI can suggest and execute renaming operations for classes, methods, variables, and packages. This is particularly useful for deobfuscating minified code (e.g., renaming `a.b.c.a()` to `NetworkManager.fetchConfig()`).
*   **Key Tools:** `rename_class`, `rename_method`, `rename_variable`.
*   For details, see [Advanced Features](#4.2).

## Advanced Workflows

For complex reverse engineering tasks, the system supports multi-step workflows where the AI chains multiple tool calls together.

**Diagram: Multi-Step Security Audit Workflow**
```mermaid
sequenceDiagram
    participant AI as "Claude (LLM)"
    participant Srv as "JADX MCP Server"
    participant Plg as "JADX-AI-MCP Plugin"

    Note over AI: User: "Audit Auth Flow"
    AI->>Srv: get_android_manifest()
    Srv->>Plg: GET /resources/manifest
    Plg-->>AI: Manifest XML (Found LoginActivity)
    
    AI->>Srv: get_class_source("com.app.LoginActivity")
    Srv->>Plg: GET /class/source?name=...
    Plg-->>AI: Java Source (Found encrypt() call)
    
    AI->>Srv: search_method_by_name("encrypt")
    Srv->>Plg: GET /search/method?name=encrypt
    Plg-->>AI: List of Crypto Classes
    
    Note over AI: AI generates final report
```
Sources: [docs/examples.md:17-68](), [docs/user-guide.md:251-262]()

### Specialized Scenarios
*   **Malware Analysis:** Identifying C2 communication patterns and unpacking logic.
*   **Large APK Pagination:** Strategies for handling thousands of classes without hitting LLM context limits using `offset` and `count` parameters in `PaginationUtils`.
*   **Runtime Debugging:** Inspecting stack frames and variables if the JADX debugger is active.
*   For details, see [Advanced Features](#4.2).

## Next Steps
- **[Basic Usage](#4.1)**: Learn the fundamental commands and how to interact with the JADX-GUI.
- **[Advanced Features](#4.2)**: Master complex deobfuscation and security auditing techniques.

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.md](docs/examples.md)
- [docs/license.md](docs/license.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/user-guide.md](docs/user-guide.md)

</details>



This guide covers the fundamental operations and workflows for using JADX-AI-MCP to analyze Android applications with AI assistance. It details the core functionalities including class analysis, code search, resource inspection, cross-reference (Xref) analysis, and refactoring.

## Starting JADX-AI-MCP

To begin using JADX-AI-MCP:

1. **Launch JADX-GUI** with an APK loaded [docs/user-guide.md:9]().
2. **Start your LLM client** (Claude Desktop, Cherry Studio, or LM Studio) [docs/user-guide.md:10]().
3. **Verify connection** - Look for the hammer icon (🔨) in your LLM client to ensure MCP tools are registered [docs/user-guide.md:11]().

## Basic Workflow

The standard reverse engineering workflow integrates AI at every stage of the decompilation process.

### Workflow Diagram

```mermaid
graph LR
    subgraph "JADX-GUI Space"
        A["Load APK"] --> B["Select Class/Resource"]
    end
    subgraph "AI Space"
        B --> C["Ask AI (Prompt)"]
        C --> D["Review Results"]
    end
    D --> E{More Analysis?}
    E -->|Yes| B
    E -->|No| F["Export/Save"]
```

Sources: [docs/user-guide.md:15-23]()

## Core Operations

### 1. Class Analysis
The system allows for both contextual analysis (based on what you are looking at) and targeted analysis of specific components.

*   **Fetching Current Class:** Select any class in the JADX tree and ask the AI to "Fetch the currently selected class" [docs/user-guide.md:34](). The plugin captures the `JadxNode` currently in focus and sends the decompiled source to the LLM [docs/user-guide.md:38-39]().
*   **Targeted Retrieval:** You can request specific classes by their fully qualified name (e.g., `com.example.app.MainActivity`) [docs/user-guide.md:46]().

### 2. Code Search
JADX-AI-MCP provides powerful search capabilities that go beyond simple text matching by leveraging JADX's internal indices.

*   **Method Search:** Find all occurrences of a method name (e.g., "encrypt") across the entire application [docs/user-guide.md:59]().
*   **Scoped Search:** Limit searches to specific areas such as `code`, `comments`, `strings`, or specific packages [docs/user-guide.md:80-89]().
*   **Pagination:** For large APKs, results can be paginated using `offset` and `count` parameters to prevent LLM context overflow [docs/user-guide.md:95]().

### 3. Resource Analysis
The plugin exposes the Android resource system to the AI, enabling manifest and string analysis.

*   **Manifest Audit:** The AI can fetch `AndroidManifest.xml` to identify dangerous permissions, exported components, and intent filters [docs/user-guide.md:103-110]().
*   **String Extraction:** Useful for finding hardcoded API keys or endpoints within `strings.xml` [docs/user-guide.md:125-131]().

### 4. Cross-Reference (Xref) Analysis
Xrefs are critical for understanding data flow and reachability.

*   **Class/Method/Field Xrefs:** You can ask the AI to find all call sites for a specific method or all read/write operations for a sensitive field (e.g., `API_KEY`) [docs/user-guide.md:148-170]().

### 5. Refactoring
The AI can actively modify the JADX project state to aid readability.

*   **Renaming:** You can prompt the AI to rename obfuscated classes (e.g., `a.b.c`), methods, or local variables [docs/user-guide.md:183-201]().
*   **Batch Renaming:** Renaming a package will automatically propagate changes to all classes within that package [docs/user-guide.md:210-213]().

## System Interaction Flow

The following diagram bridges the **Natural Language Space** (User Prompts) to the **Code Entity Space** (Plugin Routes and JADX Internal Objects).

```mermaid
sequenceDiagram
    participant User as "User (Natural Language)"
    participant MCP as "JADX MCP Server (Python)"
    participant Plugin as "JADX-AI-MCP (Java Plugin)"
    participant JADX as "JADX Core Engine"

    User->>MCP: "Find where 'encrypt' is called"
    Note over MCP: Maps to tool 'search_method_by_name'
    MCP->>Plugin: HTTP GET /search-method?name=encrypt
    Note over Plugin: Handled by Routes.searchMethod
    Plugin->>JADX: jadxWrapper.searchMethods("encrypt")
    JADX-->>Plugin: List<JavaMethod>
    Plugin-->>MCP: JSON Result (Signatures + ClassNames)
    MCP-->>User: "Found 3 call sites in CryptoHelper.class"
```

Sources: [docs/user-guide.md:59-65](), [docs/examples.md:52-58]()

## Mapping Tasks to MCP Tools

This diagram associates high-level reverse engineering tasks with the specific code entities and routes defined in the system.

```mermaid
graph TD
    subgraph "Natural Language Tasks"
        T1["Analyze Security"]
        T2["Deobfuscate App"]
        T3["Trace Data Flow"]
    end

    subgraph "Code Entity Space (Routes/Tools)"
        R1["/current-class"]
        R2["/rename-class"]
        R3["/xrefs-method"]
        R4["/manifest"]
    end

    subgraph "JADX Internals"
        J1["JadxWrapper.java"]
        J2["JavaClass.getSource()"]
        J3["AliasIndex"]
    end

    T1 --> R1
    T1 --> R4
    T2 --> R2
    T3 --> R3

    R1 --> J2
    R2 --> J3
    R3 --> J1
```

Sources: [docs/user-guide.md:37-41](), [docs/user-guide.md:143-177](), [docs/user-guide.md:178-214]()

## Summary of Common Tasks

| Category | Example Prompt | Key MCP Tool / Route |
| :--- | :--- | :--- |
| **Discovery** | "List all classes in the com.app.network package" | `get_all_classes` |
| **Security** | "Check AndroidManifest.xml for exported activities" | `get_android_manifest` |
| **Analysis** | "Explain the logic of method 'a' in class 'b'" | `get_method_by_name` |
| **Xrefs** | "Who calls the 'sendData' method?" | `get_xrefs_to_method` |
| **Refactoring** | "Rename this class to 'NetworkInterceptor'" | `rename_class` |

Sources: [docs/user-guide.md:27-214](), [docs/examples.md:15-141]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.md](docs/examples.md)
- [docs/license.md](docs/license.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/user-guide.md](docs/user-guide.md)
- [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java)

</details>



This page documents the advanced capabilities and techniques for using JADX-AI-MCP for sophisticated Android application analysis. While basic operations cover fundamental tasks, this section explores specialized security workflows, deobfuscation strategies, malware analysis, and the integration of debugging support.

## Security Analysis Workflows

JADX-AI-MCP enables automated Static Application Security Testing (SAST) by combining manifest analysis with deep code inspection.

### Vulnerability Scanning Strategy
A comprehensive audit typically follows a multi-stage pipeline:
1.  **Manifest Audit**: Identify dangerous permissions and exported components [docs/user-guide.md:100-111]().
2.  **Secret Hunting**: Search for keywords like "password", "key", or "secret" across all strings and code [docs/user-guide.md:69-77]().
3.  **Crypto Validation**: Locate encryption routines (e.g., searching for "encrypt" or "Cipher") and analyze the implementation for weak algorithms like DES [docs/examples.md:51-58]().
4.  **Insecure Communication**: Search for "http://" strings or WebView implementations that disable SSL validation [docs/user-guide.md:78-89]().

### Data Flow Analysis
Analysts can trace sensitive data from "sources" to "sinks" using Cross-References (Xrefs):
*   **Field Xrefs**: Use `get_xrefs_to_field` to identify where API keys or credentials are read or written [docs/user-guide.md:167-177]().
*   **Method Xrefs**: Use `get_xrefs_to_method` to find call sites for sensitive operations like `encryptData` [docs/user-guide.md:158-166]().

Sources: [docs/user-guide.md:253-272](), [docs/examples.md:17-87]()

## Deobfuscation Strategies

Handling minified code (e.g., ProGuard/R8) is a core strength of the AI integration. The system allows for iterative renaming to restore legibility.

### Pattern Recognition
The AI can identify obfuscation types by analyzing class naming conventions (e.g., single-letter packages like `a.b.c`) [docs/examples.md:161-164](). By examining the `onCreate` or `initializeApp` logic in the `MainActivity`, the AI suggests descriptive names for obfuscated entities [docs/examples.md:173-181]().

### Systematic Refactoring
The plugin provides specific routes for renaming entities which propagate changes throughout the JADX project:
*   **Class Renaming**: `rename_class` [docs/user-guide.md:180-190]().
*   **Method Renaming**: `rename_method` [docs/user-guide.md:191-196]().
*   **Variable Renaming**: `rename_variable` for local cleanup [docs/user-guide.md:197-206]().

Sources: [docs/user-guide.md:178-214](), [docs/examples.md:144-210]()

## Malware Analysis

When analyzing malicious APKs, the system focuses on identifying "stealth" behaviors.

### Native Library (JNI) Analysis
Malware often hides logic in native `.so` files. JADX-AI-MCP helps bridge the gap:
1.  Search for `System.loadLibrary` to find the library name [docs/examples.md:244-248]().
2.  Identify `native` method declarations and their signatures [docs/examples.md:230-240]().
3.  Extract Smali code for low-level analysis of JNI function mappings [docs/examples.md:241-243]().

### Anti-Analysis Detection
The AI can be prompted to look for anti-debugging checks or signature validation logic often found in `NativeLib.initialize` or static blocks [docs/examples.md:262-266]().

Sources: [docs/examples.md:213-269]()

## Large APK Pagination Strategies

Analyzing massive applications requires memory-efficient data retrieval to avoid LLM context window overflows.

### Batch Processing
Instead of fetching all classes at once, the `PaginationUtils` (referenced via API parameters) supports `offset` and `count` parameters [docs/user-guide.md:92-96]().
*   **Step 1**: Get total class count.
*   **Step 2**: Fetch classes in batches (e.g., 50 at a time) [docs/user-guide.md:300-306]().
*   **Step 3**: Filter for high-risk packages (e.g., `com.example.network`) [docs/user-guide.md:308-316]().

Sources: [docs/user-guide.md:90-97](), [docs/user-guide.md:298-317]()

## Debugging Support

The `DebugRoutes` class exposes the state of the JADX debugger to the AI, enabling runtime analysis.

### Runtime Context Extraction
When a breakpoint is hit, the AI can access:
*   **Stack Frames**: Retrieved via `handleGetStackFrames` by accessing the `stackFrameList` UI component [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:44-63]().
*   **Thread State**: Retrieved via `handleGetThreads` which inspects the `threadBox` [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:76-100]().
*   **Variables**: The `handleGetVariables` method extracts data from `regTreeNode` (registers) and `thisTreeNode` (instance variables) [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:112-134]().

### Implementation Detail: Reflection Access
Because JADX GUI components are often private, `DebugRoutes` uses Java Reflection to access the underlying data models:
1.  It retrieves the `JDebuggerPanel` from the `MainWindow` [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:150-168]().
2.  It uses `getDeclaredField` and `setAccessible(true)` to extract Swing components like `JList` or `JComboBox` [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:49-52]().

**Diagram: Debugging Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["'Get current variables'"]
    end

    subgraph "Code Entity Space (DebugRoutes.java)"
        DR["DebugRoutes.handleGetVariables()"]
        GP["getDebuggerPanel()"]
        RTN["regTreeNode (Field)"]
        TTN["thisTreeNode (Field)"]
        ETD["extractTreeNodeData()"]
    end

    subgraph "JADX GUI Components"
        MW["MainWindow"]
        JDP["JDebuggerPanel"]
        IDC["IDebugController"]
    end

    NL --> DR
    DR --> GP
    GP --> MW
    MW --> JDP
    JDP --> IDC
    IDC -- "isSuspended()" --> DR
    DR --> RTN
    DR --> TTN
    RTN --> ETD
    TTN --> ETD
    ETD --> NL
```

Sources: [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:1-182](), [docs/user-guide.md:215-248]()

## System Integration Diagram

This diagram maps the high-level analysis goals to the specific code entities responsible for fulfilling them.

**Diagram: Feature Mapping**

```mermaid
graph LR
    subgraph "Analysis Goals"
        SEC["Security Audit"]
        DEO["Deobfuscation"]
        DEB["Live Debugging"]
    end

    subgraph "Code Entities (Routes)"
        direction TB
        XR["XrefsRoutes"]
        RR["RefactorRoutes"]
        DR["DebugRoutes"]
        SR["SearchRoutes"]
        CR["ClassRoutes"]
    end

    SEC --> XR
    SEC --> SR
    SEC --> CR
    
    DEO --> RR
    DEO --> CR
    
    DEB --> DR
```

Sources: [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:24](), [docs/user-guide.md:25-248]()

---

# Page: HTTP API Reference

# HTTP API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference.md](docs/api-reference.md)
- [src/main/java/com/zin/jadxaimcp/server/PluginServer.java](src/main/java/com/zin/jadxaimcp/server/PluginServer.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/GeneralRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/GeneralRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/MethodRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/MethodRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/XrefsRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/XrefsRoutes.java)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the HTTP API exposed by the JADX-AI-MCP plugin. The API is implemented using the **Javalin** framework and serves as the bridge between the JADX GUI environment and the Python-based MCP Server. It enables AI-powered analysis by exposing decompilation data, resource information, refactoring capabilities, and debugger state.

For information about the overall system architecture, see [System Architecture](#2).

## API Overview

The `PluginServer` class initializes and manages the lifecycle of the HTTP server [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:12-30](). It registers multiple route controllers that handle specific domains of functionality [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:157-167]().

```mermaid
graph TD
    subgraph "JadxAIMCP Plugin (Java)"
        Server["PluginServer (Javalin)"]
        Server --> ClassR["ClassRoutes"]
        Server --> MethodR["MethodRoutes"]
        Server --> ResR["ResourceRoutes"]
        Server --> RefacR["RefactoringRoutes"]
        Server --> DebugR["DebugRoutes"]
        Server --> XrefR["XrefsRoutes"]
        Server --> GenR["GeneralRoutes"]
    end

    subgraph "Data Flow"
        ClassR --> JadxWrapper["JadxWrapper (API)"]
        RefacR --> MainWindow["MainWindow (Events)"]
        DebugR --> JDebuggerPanel["JDebuggerPanel (Reflection)"]
    end
```
**HTTP API Route Controller Architecture**

Sources: [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:157-170](), [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:77-80]()

### Base Information
- **Default Port**: 8650 (configurable) [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:26-30]()
- **Format**: All responses are JSON.
- **Pagination**: Large lists (classes, strings, xrefs) use `PaginationUtils` to handle `offset` and `count` parameters [src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java:1-10]().

## General & Health Endpoints

### GET /health
Used by the Python server to verify the plugin's status.
- **Handler**: `GeneralRoutes.handleHealth` [src/main/java/com/zin/jadxaimcp/server/routes/GeneralRoutes.java:39-53]()
- **Response**: Returns `status` ("Running") and the current `url`.

## Class & Code Navigation

These routes are managed by `ClassRoutes` [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:43-47]().

| Endpoint | Description | Key Parameters |
|----------|-------------|----------------|
| `/current-class` | Returns code of the active tab in JADX GUI [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:98-113](). | None |
| `/all-classes` | Lists all classes with pagination [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:127-144](). | `offset`, `count` |
| `/class-source` | Fetches Java source for a specific class [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:181-210](). | `class` (FQCN) |
| `/search-classes` | Keyword search in code, names, or comments [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:312-360](). | `search_term`, `search_in` |

Sources: [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:43-360]()

## Method & Cross-Reference (Xrefs) Endpoints

Managed by `MethodRoutes` and `XrefsRoutes`.

### Method Search
- **GET /method-by-name**: Returns source code for a method [src/main/java/com/zin/jadxaimcp/server/routes/MethodRoutes.java:49-92]().
- **GET /search-method**: Finds classes containing a specific method name [src/main/java/com/zin/jadxaimcp/server/routes/MethodRoutes.java:107-124]().

### Cross-References
`XrefsRoutes` uses the JADX internal `ClassNode` and `MethodNode` to find usage sites.

| Endpoint | Description | Source |
|----------|-------------|--------|
| `/xrefs-to-class` | Find callers of any method/constructor in a class. | [src/main/java/com/zin/jadxaimcp/server/routes/XrefsRoutes.java:60-131]() |
| `/xrefs-to-method` | Find specific call sites for a method, including overrides. | [src/main/java/com/zin/jadxaimcp/server/routes/XrefsRoutes.java:153-195]() |

Sources: [src/main/java/com/zin/jadxaimcp/server/routes/XrefsRoutes.java:29-195]()

## Resource Endpoints

Managed by `ResourceRoutes` [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java:39-47]().

- **GET /manifest**: Returns the decompiled `AndroidManifest.xml` [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java:59-72]().
- **GET /strings**: Extracts all entries from `res/values/strings.xml`, supporting both standalone files and `resources.arsc` archives [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java:87-123]().
- **GET /get-resource-file**: Fetches the content of a specific resource by filename [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java:141-175]().

Sources: [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java:39-175]()

## Refactoring Endpoints

Managed by `RefactoringRoutes`. These endpoints trigger JADX internal events to update the UI and code cache.

```mermaid
sequenceDiagram
    participant API as "RefactoringRoutes"
    participant JADX as "JadxWrapper"
    participant Events as "MainWindow.events()"
    
    API->>JADX: Find JavaClass/JavaMethod
    API->>API: Create NodeRenamedByUser Event
    API->>Events: send(event)
    Note right of Events: Triggers global rename & UI refresh
```
**Refactoring Data Flow**

Sources: [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:47-67](), [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:107-121]()

- **POST /rename-class**: Renames a class [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:47-74]().
- **POST /rename-method**: Renames a method [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:89-128]().
- **POST /rename-variable**: Renames a local variable within a specific method scope using `SSAVar` and `VarNode` [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:181-220]().

Sources: [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:27-220]()

## Debugger Endpoints

Managed by `DebugRoutes`. These routes use reflection to access the `JDebuggerPanel` internal state when the debugger is suspended [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:150-168]().

- **GET /debug/stack-frames**: Retrieves the current thread's call stack from `stackFrameList` [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:44-63]().
- **GET /debug/threads**: Lists all active threads and identifies the selected one from `threadBox` [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:76-100]().
- **GET /debug/variables**: Extracts local registers and the `this` object using `regTreeNode` and `thisTreeNode` [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:112-134]().

Sources: [src/main/java/com/zin/jadxaimcp/server/routes/DebugRoutes.java:24-168]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/java-api.md](docs/java-api.md)
- [docs/python-api.md](docs/python-api.md)
- [pom.xml](pom.xml)

</details>



This guide provides comprehensive information for developers who want to extend, modify, or contribute to the JADX-AI-MCP system. It covers development environment setup, building from source, understanding the project structure, and best practices for extending the plugin functionality.

For installation and usage instructions, see [Installation and Setup](#3) and [Usage Guide](#4). For API reference documentation, see [HTTP API Reference](#5).

## Prerequisites

Before beginning development on JADX-AI-MCP, ensure you have the following:

- **Java 11+**: Required for the `jadx-ai-mcp` Java plugin [CONTRIBUTING.md:72]().
- **Python 3.10+**: Required for the `jadx-mcp-server` [CONTRIBUTING.md:74]().
- **Maven 3.6+**: For building the Java project [pom.xml:1-3]().
- **UV Package Manager**: Recommended for managing the Python environment [docs/python-api.md:33]().
- **JADX "All" JAR**: You must have a local copy of `jadx-all` (e.g., version 1.5.3) to install as a Maven dependency [pom.xml:20-24]().

Sources: [pom.xml:11-12](), [CONTRIBUTING.md:70-75](), [docs/python-api.md:33]()

## Setting Up the Development Environment

### 1. Clone the Repositories
The system is split into the Java plugin and the Python MCP server.
```bash
git clone https://github.com/zinja-coder/jadx-ai-mcp.git
git clone https://github.com/zinja-coder/jadx-mcp-server.git
```
Sources: [CONTRIBUTING.md:12-14]()

### 2. Install JADX Dependency
Since `jadx-all` is not in Maven Central, you must install it to your local `.m2` repository manually:
```bash
mvn install:install-file -Dfile=path/to/jadx-1.5.3-all.jar \
                         -DgroupId=io.github.skylot \
                         -DartifactId=jadx-all \
                         -Dversion=1.5.3 \
                         -Dpackaging=jar
```
Sources: [CONTRIBUTING.md:19-31](), [pom.xml:20-24]()

## System Architecture: Code-to-Logic Mapping

The following diagrams bridge the "Natural Language" requirements of an AI agent to the specific "Code Entities" in the codebase.

### Bridge: AI Tool Request to Java Execution
This diagram shows how a request for class source code flows from the Python MCP tool to the Java Route handler.

```mermaid
graph TD
    subgraph "Python: jadx-mcp-server"
        T["@mcp.tool: get_class_source"] -- "calls" --> G["config.get_from_jadx"]
    end

    subgraph "Java: jadx-ai-mcp"
        G -- "HTTP GET /class-source" --> PS["PluginServer"]
        PS -- "routes to" --> CR["ClassRoutes::getClassSource"]
        CR -- "interacts with" --> JW["JadxWrapper"]
        JW -- "returns" --> JC["JavaClass.getCode()"]
    end
```
Sources: [docs/java-api.md:62](), [docs/java-api.md:89-101](), [docs/python-api.md:131-162](), [docs/java-api.md:232-236]()

### Bridge: Plugin Lifecycle and UI
This diagram maps the internal Java classes responsible for initializing the system and the UI within JADX.

```mermaid
graph LR
    subgraph "Lifecycle: com.zin.jadxaimcp"
        J["JadxAIMCP (Main)"] -- "implements" --> JP["JadxPlugin"]
        J -- "initializes" --> PM["PluginMenu (UI)"]
        J -- "starts" --> S["ScheduledExecutorService"]
        S -- "triggers" --> PS["PluginServer (Javalin)"]
    end

    subgraph "State & Data"
        PS -- "uses" --> PU["PaginationUtils"]
        J -- "persists" --> PREF["Java Preferences API"]
    end
```
Sources: [docs/java-api.md:9-28](), [docs/java-api.md:33-41](), [docs/java-api.md:47-51](), [docs/java-api.md:166-178]()

## Building from Source

For a deep dive into the build process, including dependency shading and relocation strategies, see **[Building from Source](#6.1)**.

### High-Level Build Process
1. **Compilation**: Uses `maven-compiler-plugin` targeting Java 11 [pom.xml:45-53]().
2. **Shading**: Uses `maven-shade-plugin` to bundle dependencies like `javalin`, `gson`, and `jackson` [pom.xml:68-76]().
3. **Relocation**: Dependencies are moved to `com.zin.jadxaimcp.deps.*` to prevent classpath conflicts with JADX or other plugins [pom.xml:85-102]().
4. **Exclusion**: The `jadx-all` artifact is explicitly excluded from the final JAR to keep the plugin lightweight [pom.xml:78-83]().

Sources: [pom.xml:43-106]()

## Project Structure

For a detailed breakdown of the package layout and instructions on how to add new routes or tools, see **[Project Structure](#6.2)**.

### Java Plugin Layout
- `com.zin.jadxaimcp`: Core plugin logic and server lifecycle [docs/java-api.md:9-51]().
- `com.zin.jadxaimcp.routes`: HTTP endpoint definitions (Class, Search, Xrefs, Refactoring) [docs/java-api.md:70-162]().
- `com.zin.jadxaimcp.utils`: Helper classes like `PaginationUtils` [docs/java-api.md:166-178]().

### Python Server Layout
- `jadx_mcp_server.py`: Main entry point and tool registration [docs/python-api.md:5-73]().
- `src.server.config`: Connection management and health checks [docs/python-api.md:77-162]().
- `src.PaginationUtils`: Python implementation of the pagination framework [docs/python-api.md:166-240]().

Sources: [docs/java-api.md:1-249](), [docs/python-api.md:1-240]()

## Contributing Guidelines

- **Atomic Commits**: Keep changes focused and small [CONTRIBUTING.md:40]().
- **Backward Compatibility**: Maintain existing API behavior where possible [CONTRIBUTING.md:68]().
- **Documentation**: Update the relevant `.md` files in `docs/` if you change tool behavior or add endpoints [CONTRIBUTING.md:44]().
- **Pull Requests**: Open an issue for large features before submitting code [CONTRIBUTING.md:80]().

Sources: [CONTRIBUTING.md:1-83]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pom.xml](pom.xml)

</details>



This document provides detailed instructions for building the JADX-AI-MCP plugin and server from source code. It covers the prerequisites, Maven configuration for the Java plugin (including the local JAR installation strategy), and the Python environment requirements for the MCP server.

## Prerequisites

Before building the system, ensure your environment meets the following version requirements:

*   **Java Plugin (`jadx-ai-mcp`)**: Java 11+ and Maven 3.6+. [pom.xml:11-12](), [CONTRIBUTING.md:72]()
*   **Python Server (`jadx-mcp-server`)**: Python 3.10+. [CONTRIBUTING.md:74]()

## 1. Building the Java Plugin

The JADX-AI-MCP plugin is a Maven-based project. Because it interacts deeply with JADX internals, it requires the `jadx-all` library as a dependency.

### Maven Dependency Setup (jadx-all)

The plugin depends on `io.github.skylot:jadx-all` version `1.5.3`. [pom.xml:21-23](). Since this "all-in-one" JAR is often not available in central Maven repositories, you must manually install it into your local Maven repository (`~/.m2/repository`) before building.

Use the following command to register the JADX JAR:

```bash
mvn install:install-file -Dfile=path/to/jadx-1.5.3-all.jar \
                         -DgroupId=io.github.skylot \
                         -DartifactId=jadx-all \
                         -Dversion=1.5.3 \
                         -Dpackaging=jar
```
Sources: [CONTRIBUTING.md:19-31]()

### Build Configuration and Shading

The build process uses the `maven-shade-plugin` to create an "uber-JAR". This is critical for JADX plugins to ensure that all third-party libraries (like Javalin and Jackson) are bundled with the plugin while avoiding classloader conflicts with JADX itself.

#### Dependency Relocation Strategy
To prevent "Jar Hell" or classpath collisions, dependencies are relocated (shaded) from their original packages to a private namespace under `com.zin.jadxaimcp.deps.*`. [pom.xml:85-102]().

| Original Pattern | Shaded Pattern | Purpose |
| :--- | :--- | :--- |
| `com.google.gson` | `com.zin.jadxaimcp.deps.gson` | JSON Parsing [pom.xml:86-89]() |
| `io.javalin` | `com.zin.jadxaimcp.deps.javalin` | HTTP Server [pom.xml:90-93]() |
| `com.fasterxml.jackson.core` | `com.zin.jadxaimcp.deps.com.fasterxml.jackson.core` | Data Binding [pom.xml:98-101]() |

**Note:** The `jadx-all` artifact is explicitly excluded from the shaded JAR because it is provided by the JADX runtime environment. [pom.xml:78-83]()

### Execution
Run the standard Maven package lifecycle:
```bash
mvn clean package
```
The resulting artifact will be located at `target/jadx-ai-mcp-6.2.0.jar`. [pom.xml:7-8]()

## 2. System Build Data Flow

The following diagram illustrates how source code and external dependencies converge into the final plugin artifact.

**Plugin Construction Flow**
```mermaid
graph TD
    subgraph "Local Environment"
        JADX_JAR["jadx-1.5.3-all.jar"]
        MVN_REPO["Local .m2 Repository"]
    end

    subgraph "Source Code"
        JAVA_SRC["Java Source Files"]
        POM_XML["pom.xml"]
    end

    subgraph "External Dependencies"
        JAVALIN["Javalin 6.7.0"]
        GSON["Gson 2.10.1"]
        JACKSON["Jackson 2.17.2"]
    end

    JADX_JAR -- "mvn install:install-file" --> MVN_REPO
    MVN_REPO -- "Provided Scope" --> SHADE["maven-shade-plugin"]
    
    JAVA_SRC -- "Compile" --> SHADE
    JAVALIN -- "Relocate & Bundle" --> SHADE
    GSON -- "Relocate & Bundle" --> SHADE
    JACKSON -- "Relocate & Bundle" --> SHADE

    SHADE -- "Output" --> FINAL_JAR["jadx-ai-mcp-6.2.0.jar"]

    style JADX_JAR stroke-dasharray: 5 5
```
Sources: [pom.xml:18-41](), [pom.xml:68-106](), [CONTRIBUTING.md:19-31]()

## 3. Building the Python Server

The Python component `jadx-mcp-server` acts as the bridge between the LLM and the Java plugin. It requires Python 3.10+. [CONTRIBUTING.md:74]().

### Environment Setup
1. **Clone**: `git clone https://github.com/zinja-coder/jadx-mcp-server.git` [CONTRIBUTING.md:14]()
2. **Install Dependencies**: It is recommended to use `uv` or `pip` to install the requirements.
3. **Configuration**: The server is typically executed via `uvx` or as a module.

**Bridge Architecture: Natural Language to Code**
This diagram shows how the build components enable the translation of Natural Language (NL) queries into JADX API calls.

```mermaid
sequenceDiagram
    participant LLM as "LLM (Claude/GPT)"
    participant PY as "jadx-mcp-server (Python)"
    participant PL as "jadx-ai-mcp (Java Plugin)"
    participant JADX as "Jadx-Core Engine"

    Note over LLM, JADX: Natural Language Space to Code Entity Space

    LLM->>PY: Call Tool: "get_class_code(className='com.app.Auth')"
    PY->>PL: HTTP GET /class/code?class=com.app.Auth
    PL->>JADX: jadx.api.JavaClass.getCode()
    JADX-->>PL: Decompiled String
    PL-->>PY: JSON Response { "code": "..." }
    PY-->>LLM: MCP Tool Result
```
Sources: [CONTRIBUTING.md:70-77](), [pom.xml:30-35]()

## 4. Troubleshooting the Build

*   **Compilation Error: `package jadx.api does not exist`**: This indicates the `jadx-all` JAR was not installed correctly in the local Maven repository or the version in `pom.xml` does not match the installed version. [CONTRIBUTING.md:19-31]()
*   **Java Version Mismatch**: Ensure `JAVA_HOME` points to JDK 11. The `maven-compiler-plugin` is strictly configured for version 11. [pom.xml:45-53]()
*   **Shading Conflicts**: If adding new dependencies, ensure they are added to the `<relocations>` section in `pom.xml` to avoid runtime `ClassNotFoundException` or `NoSuchMethodError` within the JADX environment. [pom.xml:84-102]()

Sources: [pom.xml:10-14](), [pom.xml:43-107](), [CONTRIBUTING.md:1-83]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/java-api.md](docs/java-api.md)
- [docs/python-api.md](docs/python-api.md)
- [src/main/java/com/zin/jadxaimcp/server/routes/MethodRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/MethodRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/XrefsRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/XrefsRoutes.java)
- [src/main/java/com/zin/jadxaimcp/utils/JadxAIMCPPluginError.java](src/main/java/com/zin/jadxaimcp/utils/JadxAIMCPPluginError.java)
- [src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java](src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java)

</details>



This page details the internal organization of the JADX-AI-MCP codebase. It covers the package layout of the Java plugin, the structure of the Python MCP server, and the utility frameworks that facilitate communication and data handling between components.

## Java Plugin Architecture

The Java plugin is organized into a modular package structure under `com.zin.jadxaimcp`. It leverages the **Javalin** framework to expose JADX's internal state via a REST API.

### Package Layout

| Package | Role | Key Classes |
|:---|:---|:---|
| `com.zin.jadxaimcp` | Core plugin lifecycle and server management | `JadxAIMCP`, `PluginServer` |
| `com.zin.jadxaimcp.server.routes` | HTTP endpoint logic and JADX API interaction | `ClassRoutes`, `MethodRoutes`, `ResourceRoutes`, `XrefsRoutes`, `RefactoringRoutes` |
| `com.zin.jadxaimcp.ui` | JADX GUI components and menu integration | `PluginMenu` |
| `com.zin.jadxaimcp.utils` | Cross-cutting concerns: pagination, error handling, and helpers | `PaginationUtils`, `JadxAIMCPPluginError` |

Sources: [docs/java-api.md:9-13](), [docs/java-api.md:47-49](), [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java:1-39]()

### Component Interaction (Java)

The following diagram maps the logical flow from an incoming HTTP request to the JADX API calls.

```mermaid
graph TD
    subgraph "Natural Language / MCP Space"
        UserIntent["User: 'Show me the manifest'"]
        MCPTool["MCP Tool: get_manifest"]
    end

    subgraph "Code Entity Space (Java Plugin)"
        Javalin["PluginServer (Javalin)"]
        ResRoute["ResourceRoutes::handleManifest"]
        JadxWrap["JadxWrapper / MainWindow"]
        ResFile["jadx.api.ResourceFile"]
        
        Javalin -- "GET /manifest" --> ResRoute
        ResRoute -- "getWrapper()" --> JadxWrap
        JadxWrap -- "getResources()" --> ResFile
        ResFile -- "loadContent()" --> ResRoute
        ResRoute -- "ctx.json()" --> Javalin
    end

    MCPTool -- "HTTP Request" --> Javalin
```

Sources: [docs/java-api.md:59-65](), [src/main/java/com/zin/jadxaimcp/server/routes/ResourceRoutes.java:59-72]()

## Python Server Structure

The Python component acts as the bridge between the Model Context Protocol (MCP) and the Java plugin's HTTP API. It is structured to handle configuration, tool registration, and communication robustly.

### Module Organization

*   **`jadx_mcp_server.py`**: The main entry point. It initializes the `FastMCP` instance, parses CLI arguments (like `--http`, `--jadx-port`), and performs a health check on startup. [docs/python-api.md:5-16]()
*   **`src.server.config`**: Manages global settings such as `JADX_HOST` and `JADX_PORT`. It provides `get_from_jadx`, an async helper that uses `httpx` to query the Java plugin while bypassing system proxies (`trust_env=False`). [docs/python-api.md:77-110](), [docs/python-api.md:143-145]()
*   **`src.server.tools`**: Contains the implementation of MCP tools that wrap the HTTP calls. [docs/java-api.md:214-218]()

### MCP Tool Mapping

The Python server maps high-level AI tools to specific Java route handlers:

| MCP Tool (Python) | Plugin Endpoint (Java) | Java Handler Method |
|:---|:---|:---|
| `get_manifest` | `/manifest` | `ResourceRoutes.handleManifest` |
| `search_method` | `/search-method` | `MethodRoutes.handleSearchMethod` |
| `get_xrefs_to_class` | `/xrefs-to-class` | `XrefsRoutes.handleXrefsToClass` |
| `rename_class` | `/rename-class` | `RefactoringRoutes.renameClass` |

Sources: [docs/java-api.md:197-227](), [src/main/java/com/zin/jadxaimcp/server/routes/MethodRoutes.java:107-124](), [src/main/java/com/zin/jadxaimcp/server/routes/XrefsRoutes.java:60-131]()

## Key Utility Frameworks

### Pagination System (`PaginationUtils`)
To prevent the LLM context from being overwhelmed by large APKs, a unified pagination system is implemented in both Java and Python.

*   **Java Implementation**: `PaginationUtils` parses `offset` and `limit` parameters. It calculates bounds, transforms items (e.g., converting `JavaClass` objects to Strings), and returns metadata including `total_pages` and `has_more`. [src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java:69-96]()
*   **Python Implementation**: The Python `PaginationUtils` provides `get_paginated_data`, which standardizes the response format for the LLM, including `next_offset` for sequential browsing. [docs/python-api.md:205-238]()

### Error Handling (`JadxAIMCPPluginError`)
This utility ensures that JADX-side exceptions are properly communicated back to the LLM client.
*   **`handleError(ctx, message, exception, logger)`**: Logs a full stack trace and returns an HTTP 500 with a JSON error body. [src/main/java/com/zin/jadxaimcp/utils/JadxAIMCPPluginError.java:26-29]()
*   **`handleError(ctx, status, message, logger)`**: Used for functional errors like 404 (Resource Not Found) or 400 (Bad Request). [src/main/java/com/zin/jadxaimcp/utils/JadxAIMCPPluginError.java:46-49]()

## Extending the Project

Adding a new capability requires a three-tier implementation:

```mermaid
sequenceDiagram
    participant J as JADX Core API
    participant R as Java Route (ResourceRoutes.java)
    participant P as Python Config (config.py)
    participant T as MCP Tool (jadx_mcp_server.py)

    Note over R: 1. Create Handler
    R->>J: Query JADX Data
    J-->>R: Return Java Objects
    Note over R: 2. Register Route in PluginServer.java
    
    Note over P: 3. Call via get_from_jadx()
    Note over T: 4. Define @mcp.tool()
    T->>P: Request endpoint
    P->>R: HTTP GET
    R-->>P: JSON Response
    P-->>T: Parsed Dict
```

Sources: [docs/java-api.md:197-227]()

---

# Page: Community and Contributing

# Community and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [docs/contributing.md](docs/contributing.md)

</details>



This page provides high-level guidelines for participating in the JADX-AI-MCP community and contributing to the project. It outlines the expectations for interaction, the technical workflow for contributions, and how to report security vulnerabilities.

## Community Overview

The JADX-AI-MCP project is a collaborative effort to enhance Android reverse engineering through the Model Context Protocol (MCP). We welcome contributions that improve the Java plugin `jadx-ai-mcp` or the Python server `jadx-mcp-server` [CONTRIBUTING.md:1-3]().

```mermaid
graph TD
    subgraph "Natural Language Space (Community)"
        USER["Community Member"]
        COC["Code of Conduct"]
        REP["Issue Reporter"]
    end

    subgraph "Code Entity Space (Project Repositories)"
        PLUGIN["jadx-ai-mcp (Java)"]
        SERVER["jadx-mcp-server (Python)"]
        DOCS["/docs/contributing.md"]
    end

    USER -- "Follows" --> COC
    REP -- "Opens Issue in" --> PLUGIN
    REP -- "Opens Issue in" --> SERVER
    USER -- "Reads Guidelines" --> DOCS
```

Sources: [CONTRIBUTING.md:1-15](), [docs/contributing.md:1-5]()

## Code of Conduct

We as members, contributors, and leaders pledge to make participation in our community a harassment-free experience for everyone [CODE_OF_CONDUCT.md:4-11](). We expect participants to demonstrate empathy, use welcoming language, and accept constructive feedback [CODE_OF_CONDUCT.md:18-27].

**Key Standards:**
*   **Enforcement**: Community leaders are responsible for clarifying and enforcing standards of acceptable behavior [CODE_OF_CONDUCT.md:40-45]().
*   **Consequences**: Actions for violations range from private correction to permanent bans [CODE_OF_CONDUCT.md:75-115]().

For details, see [Code of Conduct](#7.1).

Sources: [CODE_OF_CONDUCT.md:1-135]()

## How to Contribute

We welcome contributions that improve functionality, performance, or documentation [CONTRIBUTING.md:3](). The development process requires specific environments for each component:
*   **Java Plugin**: Requires JDK 11+ and Gradle [docs/contributing.md:8-10]().
*   **Python Server**: Requires Python 3.10+ and the `uv` package manager [docs/contributing.md:9-33]().

### Contribution Workflow

1.  **Fork and Clone**: Fork the target repository and create a feature branch [CONTRIBUTING.md:7-17]().
2.  **Development**: Follow coding styles (Google Java Style for the plugin, PEP 8/Black for the server) [docs/contributing.md:60-72]().
3.  **Testing**: Run `./gradlew test` for Java changes and `pytest tests/` for Python changes [docs/contributing.md:44-51]().
4.  **Submission**: Submit a Pull Request with atomic, meaningful commits [CONTRIBUTING.md:40-58]().

```mermaid
graph LR
    subgraph "Contribution Process"
        FORK["Fork/Clone"]
        DEV["Coding & Style"]
        TEST["Testing (Gradle/Pytest)"]
        PR["Pull Request"]
    end

    subgraph "Code Standards"
        JSTYLE["Google Java Style"]
        PSTYLE["PEP 8 / Black"]
    end

    FORK --> DEV
    DEV --> JSTYLE
    DEV --> PSTYLE
    JSTYLE --> TEST
    PSTYLE --> TEST
    TEST --> PR
```

For details, see [How to Contribute](#7.2).

Sources: [CONTRIBUTING.md:5-70](), [docs/contributing.md:1-72]()

## Security Policy

Security is a priority for the JADX-AI-MCP project. We request that vulnerabilities be reported responsibly through GitHub Security Advisories rather than public issues [SECURITY.md:3-6]().

*   **Reporting**: Open a new security advisory at `https://github.com/zinja-coder/jadx-ai/security/advisories` [SECURITY.md:5]().
*   **Response**: Maintainers aim to respond within 3 working days [SECURITY.md:6]().
*   **Mitigation**: Confirmed vulnerabilities will be addressed in the next release [SECURITY.md:7]().

Sources: [SECURITY.md:1-7]()

## Communication

For large features or significant architectural changes, please open an issue first to discuss the proposal with the maintainers [CONTRIBUTING.md:78-80](). This ensures alignment with the project roadmap before significant effort is invested.

Sources: [CONTRIBUTING.md:78-82]()

---

# Page: Code of Conduct

# Code of Conduct

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [SECURITY.md](SECURITY.md)
- [docs/contributing.md](docs/contributing.md)

</details>



## Purpose and Scope

This document outlines the Code of Conduct for the JADX-AI-MCP project community. It establishes expected behaviors for all participants—including contributors, maintainers, and users—to create a respectful, inclusive, and productive environment. For information about contributing to the project, see [How to Contribute](#7.2). For security-related concerns and reporting procedures, see [Security](#8).

## Overview

The JADX-AI-MCP project adopts the Contributor Covenant Code of Conduct (version 2.1) to govern all community interactions. This standard ensures that the community remains welcoming and harassment-free for everyone.

```mermaid
graph TD
    subgraph "JADX-AI-MCP Community Governance"
        CoC["Code of Conduct"]
        ContribGuidelines["docs/contributing.md"]
        SecPolicy["SECURITY.md"]
    end
    
    subgraph "Community Spaces"
        GithubRepo["GitHub Repository"]
        Issues["Issue Tracker"]
        PullRequests["Pull Requests"]
        Discussions["Discussions"]
    end
    
    CoC --> GithubRepo
    CoC --> Issues
    CoC --> PullRequests
    CoC --> Discussions
    
    subgraph "Project Members"
        Contributors["Contributors"]
        Maintainers["Community Leaders"]
        Users["Users"]
    end
    
    GithubRepo --- Project
    
    subgraph "Project Components"
        Project["JADX-AI-MCP Project"]
        JADXPlugin["jadx-ai-mcp plugin"]
        MCPServer["jadx-mcp-server"]
    end
```

**Diagram: Code of Conduct Scope in JADX-AI-MCP Project Ecosystem**

Sources: [CODE_OF_CONDUCT.md:52-58](), [docs/contributing.md:1-3]()

## Our Pledge

The community pledges to make participation in the JADX-AI-MCP project a harassment-free experience for everyone, regardless of personal characteristics including but not limited to age, disability, ethnicity, gender identity, experience level, education, socio-economic status, nationality, appearance, race, religion, or sexual identity and orientation.

The project is committed to fostering an open, welcoming, diverse, inclusive, and healthy community.

Sources: [CODE_OF_CONDUCT.md:4-14]()

## Community Standards

### Positive Behaviors

The following behaviors contribute to a positive community environment:

- Demonstrating empathy and kindness toward other people [CODE_OF_CONDUCT.md:21-21]()
- Respecting differing opinions, viewpoints, and experiences [CODE_OF_CONDUCT.md:22-22]()
- Giving and gracefully accepting constructive feedback [CODE_OF_CONDUCT.md:23-23]()
- Accepting responsibility and apologizing to those affected by mistakes [CODE_OF_CONDUCT.md:24-25]()
- Focusing on what is best for the overall community [CODE_OF_CONDUCT.md:26-27]()

### Unacceptable Behaviors

The following behaviors are strictly prohibited:

- Use of sexualized language or imagery, and sexual advances [CODE_OF_CONDUCT.md:31-32]()
- Trolling, insulting/derogatory comments, and personal or political attacks [CODE_OF_CONDUCT.md:33-33]()
- Public or private harassment [CODE_OF_CONDUCT.md:34-34]()
- Publishing others' private information (e.g., physical or email addresses) without permission [CODE_OF_CONDUCT.md:35-36]()
- Conduct which could reasonably be considered inappropriate in a professional setting [CODE_OF_CONDUCT.md:37-38]()

Sources: [CODE_OF_CONDUCT.md:16-38]()

## Enforcement Process

Community leaders are responsible for clarifying and enforcing standards of acceptable behavior [CODE_OF_CONDUCT.md:42-45](). They have the right to remove or reject comments, commits, code, and wiki edits that are not aligned with this Code of Conduct [CODE_OF_CONDUCT.md:47-50]().

```mermaid
flowchart TD
    subgraph "Code of Conduct Enforcement Process"
        Report["Report Violation to Leaders"]
        Review["Leaders Review & Investigate"]
        
        subgraph "Impact Assessment"
            Decision["Determine Community Impact"]
        end
        
        subgraph "Consequences (Ladder)"
            Correction["1. Correction: Written Warning"]
            Warning["2. Warning: Interaction Restriction"]
            TempBan["3. Temporary Ban: Communication Suspension"]
            PermBan["4. Permanent Ban: Full Removal"]
        end
    end
    
    Report --> Review
    Review --> Decision
    Decision --> Correction
    Decision --> Warning
    Decision --> TempBan
    Decision --> PermBan
```

**Diagram: Code of Conduct Enforcement Workflow**

Sources: [CODE_OF_CONDUCT.md:60-114]()

### Reporting Violations

Instances of abusive, harassing, or otherwise unacceptable behavior should be reported to the community leaders responsible for enforcement [CODE_OF_CONDUCT.md:62-64](). All complaints will be reviewed and investigated promptly and fairly [CODE_OF_CONDUCT.md:65-65](). Leaders are obligated to respect the privacy and security of the reporter [CODE_OF_CONDUCT.md:67-68]().

### Enforcement Guidelines

The project follows a graduated enforcement approach:

| Level | Community Impact | Consequence |
|-------|------------------|-------------|
| **1. Correction** | Inappropriate language or unprofessional behavior | Private, written warning; explanation of violation; possible public apology request [CODE_OF_CONDUCT.md:75-82]() |
| **2. Warning** | Single incident or series of actions | Warning with consequences for continued behavior; interaction restriction for specified period [CODE_OF_CONDUCT.md:84-94]() |
| **3. Temporary Ban** | Serious violation or sustained inappropriate behavior | Temporary ban from interaction or public communication for a specified period [CODE_OF_CONDUCT.md:96-105]() |
| **4. Permanent Ban** | Pattern of violation or aggression toward classes of individuals | Permanent ban from any sort of public interaction within the community [CODE_OF_CONDUCT.md:107-114]() |

Sources: [CODE_OF_CONDUCT.md:70-114]()

## Scope of Application

The Code of Conduct applies within all community spaces and when an individual is officially representing the community in public spaces [CODE_OF_CONDUCT.md:54-55]().

```mermaid
graph TD
    subgraph "Code of Conduct Application Scope"
        CommunitySpaces["Community Spaces"]
        OfficialRepresentation["Official Representation"]
    end
    
    CommunitySpaces --> Repo["GitHub: jadx-ai-mcp"]
    CommunitySpaces --> ServerCode["Python: jadx-mcp-server"]
    CommunitySpaces --> Documentation["Wiki & Markdown Docs"]
    
    OfficialRepresentation --> Email["Official Project Email"]
    OfficialRepresentation --> Social["Official Social Media Accounts"]
    OfficialRepresentation --> Event["Appointed Representative at Events"]
```

**Diagram: Scope of Code of Conduct Application**

Sources: [CODE_OF_CONDUCT.md:52-58]()

## Attribution

This Code of Conduct is adapted from the [Contributor Covenant](https://www.contributor-covenant.org), version 2.1. Community Impact Guidelines were inspired by [Mozilla's code of conduct enforcement ladder](https://github.com/mozilla/diversity).

Sources: [CODE_OF_CONDUCT.md:116-133]()

---

# Page: How to Contribute

# How to Contribute

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation_template.md](.github/ISSUE_TEMPLATE/documentation_template.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/contributing.md](docs/contributing.md)

</details>



This document outlines the technical process for contributing to the JADX-AI-MCP project. It covers the lifecycle of bug reports, feature requests, and code contributions, including specific requirements for atomic commits, backward compatibility, and development standards for both the Java plugin and Python server.

## Contribution Workflow

The project follows a standard fork-and-pull model. Contributors are encouraged to discuss large features via issues before implementation to ensure alignment with the system architecture.

### Development Lifecycle

```mermaid
graph TD
    Start["Issue Discovery"] --> Fork["Fork & Clone Repo"]
    Fork --> Branch["Create Feature Branch"]
    Branch --> Env["Setup Environment<br/>(JDK 11+ / Python 3.10+)"]
    Env --> Impl["Implementation<br/>(Atomic Commits)"]
    Impl --> Test["Testing<br/>(Unit & Manual)"]
    Test --> PR["Submit Pull Request"]
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main"]

    subgraph "Local Setup"
    Env
    Impl
    Test
    end
```
Sources: `CONTRIBUTING.md:5-18`(), `CONTRIBUTING.md:70-76`(), `docs/contributing.md:5-11`()

## Technical Requirements

### Java Plugin Development (jadx-ai-mcp)
The Java component requires JDK 11 or higher. A critical step for local development is installing the `jadx-all` dependency into your local Maven repository, as the plugin depends on JADX internal APIs not always available in public Maven centrals.

**Local Maven Setup:**
```bash
mvn install:install-file -Dfile=lib/jadx-1.5.1-all.jar \
                         -DgroupId=io.github.skylot \
                         -DartifactId=jadx-all \
                         -Dversion=1.5.1 \
                         -Dpackaging=jar
```
Sources: `CONTRIBUTING.md:19-34`(), `docs/contributing.md:8`()

### Python Server Development (jadx-mcp-server)
The server requires Python 3.10+. It is recommended to use `uv` for environment management and install the package in editable mode to test changes in real-time.

**Server Setup:**
```bash
uv venv
source .venv/bin/activate
uv pip install -e .
```
Sources: `docs/contributing.md:27-38`()

## Coding Standards

Contributors must adhere to the following language-specific standards to ensure maintainability and compatibility.

### Standards Table
| Category | Java (Plugin) | Python (Server) |
| :--- | :--- | :--- |
| **Style Guide** | Google Java Style | PEP 8 (Black formatted) |
| **Indentation** | 4 spaces | 4 spaces |
| **Tooling** | Gradle / Maven | UV / Pytest |
| **Type Safety** | `@Nullable` / `@NonNull` | Required Type Hints |
| **Documentation** | Javadoc | Google Style Docstrings |

Sources: `docs/contributing.md:60-72`()

### Atomic Commits and Compatibility
*   **Atomic Commits:** Commits should be small, meaningful, and focused on a single logical change [CONTRIBUTING.md:40-40]().
*   **Backward Compatibility:** Changes should not break existing HTTP API endpoints or MCP tool definitions unless a major version bump is planned [CONTRIBUTING.md:68-68]().
*   **Threading:** Java contributions must respect JADX threading rules, specifically distinguishing between the Event Dispatch Thread (EDT) for UI and Background Workers for decompilation [docs/contributing.md:66-66]().

## Submitting Issues

The project uses structured templates to ensure all necessary technical context is captured.

### Bug Reports
Bug reports must include environment specifics to assist in reproduction across different JADX versions.
*   **Required Fields:** JADX Version, Plugin Version, OS, Java Version, and reproduction steps [`.github/ISSUE_TEMPLATE/bug_report.md:12-22`]().
*   **Evidence:** Logs and sample APKs (with sensitive data removed) are highly encouraged [`.github/ISSUE_TEMPLATE/bug_report.md:32-36`]().

### Feature Requests
Requests should focus on the "Use Case" to justify the addition of new tools or UI elements [`.github/ISSUE_TEMPLATE/feature_request.md:12-14`](). Contributors are encouraged to provide "Proposed Solutions" including diagrams or mockups [`.github/ISSUE_TEMPLATE/feature_request.md:15-17`]().

## Testing Standards

No contribution will be merged without verified testing.

### Testing Matrix
| Component | Command | Purpose |
| :--- | :--- | :--- |
| **Java Plugin** | `./gradlew test` | Validates route handling and JADX API integration [docs/contributing.md:45-47]() |
| **Python Server** | `pytest tests/` | Validates MCP protocol compliance and tool logic [docs/contributing.md:49-51]() |
| **Integration** | Manual | Verify end-to-end flow using `mcp-inspector` or Claude Desktop [docs/contributing.md:53-56]() |

### Pull Request Checklist
Before submitting a PR, ensure the following items from the `PULL_REQUEST_TEMPLATE.md` are met:
1.  Code follows project style [`.github/PULL_REQUEST_TEMPLATE.md:22-22`]().
2.  New tests are added for new features [`.github/PULL_REQUEST_TEMPLATE.md:23-23`]().
3.  Documentation (including this wiki if necessary) is updated [`.github/PULL_REQUEST_TEMPLATE.md:24-24`]().
4.  Branch is rebased on the latest `main` [`.github/PULL_REQUEST_TEMPLATE.md:26-26`]().

## Code Entity Mapping

This diagram bridges the gap between contribution concepts and the actual codebase entities.

```mermaid
symbolic-link-diagram
    subgraph "Natural Language Concepts"
        BR["Bug Report"]
        FR["Feature Request"]
        CC["Code Contribution"]
    end

    subgraph "Code Entity Space"
        JPlugin["jadx-ai-mcp (Java)"]
        PServer["jadx-mcp-server (Python)"]
        
        subgraph "Java Entities"
            JRoutes["com.ZInja.jadx.ai.mcp.server.routes"]
            JUI["com.ZInja.jadx.ai.mcp.ui"]
        end
        
        subgraph "Python Entities"
            PTools["jadx_mcp_server.tools"]
            PServerMain["jadx_mcp_server.server"]
        end
    end

    BR -.-> JRoutes : "Often involves fixing"
    FR -.-> PTools : "Often involves adding"
    CC --> JPlugin : "Target repository"
    CC --> PServer : "Target repository"
```
Sources: `docs/contributing.md:13-38`(), `CONTRIBUTING.md:1-14`()

### Data Flow for New Tool Contribution
When adding a new capability (e.g., a new search tool), the data flow typically spans both repositories:

```mermaid
sequenceDiagram
    participant LLM as "LLM (Claude)"
    participant PyServer as "Python MCP Server"
    participant JPlugin as "Java Plugin (HTTP API)"

    Note over LLM, JPlugin: Contribution Path
    LLM->>PyServer: Call new tool (defined in jadx_mcp_server/tools)
    PyServer->>JPlugin: Request data from new route (defined in com.ZInja.jadx.ai.mcp.server.routes)
    JPlugin->>JPlugin: Access JADX Internal API
    JPlugin-->>PyServer: Return JSON response
    PyServer-->>LLM: Return tool result
```
Sources: `CONTRIBUTING.md:76-76`(), `docs/contributing.md:53-56`()

---

# Page: Security

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [SECURITY.md](SECURITY.md)
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [docs/architecture.md](docs/architecture.md)

</details>



This document outlines the security considerations, potential vulnerabilities, and architectural security controls for the JADX-AI-MCP system. It covers security aspects across the 3-tier architecture, focusing on network isolation, input validation, and the process for reporting vulnerabilities.

## 1. Security Overview

The JADX-AI-MCP system operates as a bridge between a local reverse engineering tool (JADX) and AI models. The security model relies on **Localhost Isolation** and **Process Separation**.

### 1.1 High-Level Security Boundaries

```mermaid
graph TD
    subgraph "External World (Public Internet)"
        LLM_Provider["Claude API / LLM Endpoint"]
    end

    subgraph "Host Machine (Local Environment)"
        subgraph "User Space"
            LLM_Client["LLM Client (Claude Desktop/Cherry Studio)"]
        end

        subgraph "MCP Tier (Python)"
            MCPServer["JADX MCP Server (Python)"]
            FastMCP["FastMCP Framework"]
        end

        subgraph "Data Tier (Java/JADX)"
            Javalin["Javalin Internal API (Port 8650)"]
            JADX_Core["JADX Core Engine"]
            APK["Target APK (Data)"]
        end
    end

    LLM_Client <--> |"stdio / JSON-RPC"| MCPServer
    MCPServer <--> |"HTTP (127.0.0.1 ONLY)"| Javalin
    MCPServer -.-> |"HTTPS (TLS 1.3)"| LLM_Provider
    Javalin <--> JADX_Core
    JADX_Core <--> APK

    style LLM_Provider stroke-dasharray: 5 5
```

Sources: [docs/architecture.md:7-31](), [docs/architecture.md:72-76]()

---

## 2. Network Security Controls

The system implements several layers of network isolation to prevent unauthorized remote access to the decompiled code.

### 2.1 Localhost Binding
The JADX-AI-MCP Java plugin initializes an embedded Javalin server that binds **strictly** to `127.0.0.1` [docs/architecture.md:75-76](). This ensures that the internal API endpoints (which lack authentication) are not exposed to the local area network (LAN) or the public internet.

### 2.2 Proxy Isolation
To prevent sensitive decompilation data from being intercepted by corporate proxies or accidentally routed externally, the Python MCP server configures its HTTP client (`httpx.AsyncClient`) with `trust_env=False` [docs/architecture.md:84-84](). This bypasses OS-level HTTP/HTTPS proxy settings for internal communication between the MCP server and the JADX plugin.

### 2.3 Stdio Integrity
When operating in `stdio` transport mode, the Python server strictly separates communication channels:
- **`stdout`**: Reserved exclusively for JSON-RPC messages [docs/architecture.md:85-86]().
- **`stderr`**: Used for all logging, application banners, and error reporting to prevent protocol corruption or injection of log data into the LLM's command stream [docs/architecture.md:85-86]().

Sources: [docs/architecture.md:74-86]()

---

## 3. Input Validation and Mitigation

The system handles untrusted data from both the APK being analyzed and the LLM generating refactoring suggestions.

| Threat Vector | Mitigation Strategy | Implementation Detail |
| :--- | :--- | :--- |
| **Path Traversal** | Resource Path Validation | Resource paths requested via the API are validated against the APK root to prevent access to the host filesystem [docs/architecture.md:79-79](). |
| **Code Injection** | Java Identifier Validation | Refactoring inputs (new class/method names) are validated against Java naming rules before being applied to the JADX AST [docs/architecture.md:81-81](). |
| **SQL Injection** | Not Applicable | The system does not use a SQL database; state is managed via Java Preferences and JADX Core memory [docs/architecture.md:80-80](). |
| **UI Thread Safety** | EDT Synchronization | To prevent `ConcurrentModificationException` or UI hangs during API-driven data access, the plugin uses `SwingUtilities.invokeLater` for all JADX GUI interactions [docs/architecture.md:45-56](). |

Sources: [docs/architecture.md:42-56](), [docs/architecture.md:78-82]()

---

## 4. Vulnerability Reporting Process

The project maintains a formal policy for security disclosures.

### 4.1 Reporting Mechanism
Vulnerabilities should be reported via **GitHub Security Advisories** rather than public issues.
- **URL**: [https://github.com/zinja-coder/jadx-ai/security/advisories](https://github.com/zinja-coder/jadx-ai/security/advisories) [SECURITY.md:5-5]()
- **Required Info**: Reproduction steps, affected versions, and potential mitigations [SECURITY.md:5-5]().

### 4.2 Response SLA
The maintainers commit to the following timeline:
1.  **Initial Response**: Within 3 working days [SECURITY.md:5-5]().
2.  **Mitigation**: If confirmed, a fix will be applied in the next scheduled release [SECURITY.md:5-5]().

Sources: [SECURITY.md:1-5]()

---

## 5. Data Handling and Privacy

The system processes potentially sensitive intellectual property (decompiled code).

### 5.1 External Data Flow
When a user interacts with an LLM (e.g., Claude), the code snippets retrieved by the MCP tools are sent to the LLM provider's servers. 
- **Encryption**: Communication with the LLM provider is handled by the LLM client (e.g., Claude Desktop) via HTTPS.
- **Retention**: Data retention depends on the LLM provider's Terms of Service.

### 5.2 Persistence
- **Plugin State**: Port configurations are stored in the `Java Preferences` node `com.zin.jadxaimcp` [docs/architecture.md:63-63]().
- **Server State**: The Python server is stateless; configurations are passed via CLI flags at runtime and not persisted to disk by the server itself [docs/architecture.md:66-68]().

Sources: [docs/architecture.md:60-70]()

---

## 6. Security Architecture Mapping

This diagram maps security concepts to specific code components and boundaries.

```mermaid
flowchart LR
    subgraph "External"
        LLM["LLM Provider"]
    end

    subgraph "Python_Process [MCPServer]"
        Client["httpx.AsyncClient (trust_env=False)"]
        Transport["Stdio (stdout/stderr separation)"]
    end

    subgraph "Java_Process [Javalin]"
        Auth["(Implicit) Localhost Only"]
        Validation["Input Validation (Refactoring/Paths)"]
        EDT["EDT Thread Marshalling"]
    end

    LLM <--- TLS ---> Client
    Client <--- Loopback ---> Auth
    Transport <--- JSON-RPC ---> Client
    Validation --- EDT
    EDT --- JADX["JADX Core"]

    linkStyle 1 stroke:#ff0000,stroke-width:2px;
```

Sources: [docs/architecture.md:37-56](), [docs/architecture.md:74-86]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)

</details>



This page provides technical solutions for common issues encountered when deploying and using the JADX-AI-MCP system. It covers diagnostic procedures for the Java plugin, the Python MCP server, and the integration with LLM clients like Claude Desktop.

## 🔍 Diagnostic Checklist

Before performing deep technical debugging, verify the following environmental prerequisites:

1.  **JADX Version**: Must be 1.5.1 or higher. Verify with `jadx --version` [docs/troubleshooting.md:9-9]().
2.  **Plugin Installation**: Ensure `jadx-ai-mcp.jar` exists in the `~/.jadx/plugins/` directory [docs/troubleshooting.md:10-10]().
3.  **Active Context**: The plugin requires an active project. Confirm an APK or DEX file is loaded in JADX-GUI [docs/troubleshooting.md:13-13](), [docs/troubleshooting.md:88-89]().
4.  **Port Alignment**: The `--jadx-port` flag used by the Python server must match the port configured in the JADX Plugin settings (default: 8650) [docs/troubleshooting.md:12-12]().

---

## Connection and Network Errors

Connectivity issues typically arise from port conflicts or incorrect binding addresses between the Python MCP server and the Java HTTP server hosted by the plugin.

### "Connection Refused" (Errno 111)
This occurs when the Python server (the client in this context) attempts to connect to the JADX plugin's HTTP server but finds no listener.

**Data Flow Diagnostic:**
The Python server uses `httpx` to communicate with the plugin's `JadxHttpServer`.

| Component | Status Check | Action |
| :--- | :--- | :--- |
| **JADX Plugin** | Plugins -> JADX-AI-MCP -> Status | Verify it says "Running on port 8650" [docs/troubleshooting.md:27-27](). |
| **Python Server** | CLI Arguments | Use `--jadx-host` if JADX is on a different machine [docs/troubleshooting.md:34-34](). |

### "Port Already in Use" (BindException)
This happens when the `JadxHttpServer` inside the JADX plugin cannot bind to its configured port because another process is using it.

**Resolution Steps:**
1. Identify the conflicting process: `lsof -i :8650` [docs/troubleshooting.md:43-43]().
2. Terminate the process: `kill -9 <PID>` [docs/troubleshooting.md:47-47]().
3. Alternatively, modify the port in the JADX Plugin UI and restart the server [docs/troubleshooting.md:49-49]().

### Connection Lifecycle Diagram
This diagram maps the connection lifecycle to specific code entities and error states.

**Connection Flow and Error Mapping**
```mermaid
sequenceDiagram
    participant LLM as "LLM Client (Claude)"
    participant PyServer as "jadx_mcp_server.py"
    participant Plugin as "JadxHttpServer (Java)"

    Note over PyServer, Plugin: Connection Initialization
    PyServer->>Plugin: HTTP GET /health
    alt Success
        Plugin-->>PyServer: 200 OK (Status: Running)
    else Connection Refused
        Note right of PyServer: httpx.ConnectError [docs/troubleshooting.md:20]
    else Port Conflict
        Note right of Plugin: BindException [docs/troubleshooting.md:38]
    end

    Note over LLM, PyServer: Tool Execution
    LLM->>PyServer: JSON-RPC Call (e.g., list_classes)
    PyServer->>Plugin: HTTP POST /class/list
    alt No APK Loaded
        Plugin-->>PyServer: 400 Bad Request (NO_APK_LOADED)
        PyServer-->>LLM: Error: NO_APK_LOADED [docs/troubleshooting.md:86]
    end
```
**Sources:** [docs/troubleshooting.md:19-50](), [docs/troubleshooting.md:85-90]()

---

## Python Server and Environment Issues

The Python server relies on the `fastmcp` framework and specific environment configurations.

### ModuleNotFound: 'fastmcp'
This indicates the execution environment lacks the required dependencies.
*   **Solution**: Use the `uv` package manager to ensure a consistent virtual environment: `uv pip install -r requirements.txt` [docs/troubleshooting.md:58-62]().

### Python Version Mismatch
The server utilizes modern Python features (type hinting, async/await). Ensure Python 3.10+ is used [docs/troubleshooting.md:68-71]().

### Tool Execution Failures
If a tool fails during execution:
1.  **Check Console Tracebacks**: The Python server logs detailed stack traces for failed requests [docs/troubleshooting.md:109-109]().
2.  **Pagination Limits**: Large APKs may cause timeouts. Reduce the `count` parameter in tool calls to utilize `PaginationUtils` logic effectively [docs/troubleshooting.md:110-110]().

---

## Plugin Integration Issues

### Plugin Not Appearing in JADX Menu
If the "JADX-AI-MCP" entry is missing from the Plugins menu:
*   **Cause**: Incompatible JADX version or a corrupt JAR file [docs/troubleshooting.md:78-78]().
*   **Fix**: Clear the plugin cache by deleting `~/.jadx/plugins/jadx-ai-mcp*` and reinstalling [docs/troubleshooting.md:82-83]().

### Verification Workflow
To verify a healthy installation, follow this sequence:
1.  Load a test APK (e.g., [Damn-Vulnerable-Android-Components](https://github.com/zinja-coder/Damn-Vulnerable-Android-Components/releases)) [TROUBLESHOOTING.md:8-8]().
2.  Check the JADX Log Viewer for exceptions during plugin initialization [TROUBLESHOOTING.md:9-9]().
3.  Manually run the server to check connectivity: `uv run jadx_mcp_server.py --jadx-port 8650` [TROUBLESHOOTING.md:18-18]().

---

## LLM Client Configuration (Claude Desktop)

When using Claude Desktop, configuration errors often prevent tools from appearing in the interface.

### Missing Tools in Claude
*   **Pathing**: Claude requires **absolute paths** for the Python executable and the script path in its `config.json` [docs/troubleshooting.md:100-100]().
*   **JSON Syntax**: Validate the configuration file using `jq` or a similar tool: `cat config.json | jq .` [docs/troubleshooting.md:99-99]().
*   **Logs**: Check client-side logs for MCP connection errors:
    *   **macOS**: `~/Library/Logs/Claude/` [docs/troubleshooting.md:102-102]()
    *   **Linux**: `~/.config/Claude/logs/` [docs/troubleshooting.md:103-103]()

### Diagnostic Mapping: Client to Code
This diagram shows how client-side configuration relates to the backend code entities.

**Configuration Mapping**
```mermaid
graph TD
    subgraph "Claude Config (config.json)"
        C1["mcpServers"] --> C2["jadx-server"]
        C2 --> C3["command: 'uv'"]
        C2 --> C4["args: ['run', '/ABS_PATH/jadx_mcp_server.py']"]
    end

    subgraph "Python Server Entity Space"
        P1["jadx_mcp_server.py"]
        P2["FastMCP Instance"]
        P3["Tool Definitions (@mcp.tool)"]
    end

    subgraph "Java Plugin Entity Space"
        J1["JadxHttpServer"]
        J2["Route Handlers (ClassRoutes, XrefRoutes)"]
        J3["JadxWrapper (JADX API Access)"]
    end

    C4 -.->|Invokes| P1
    P1 --> P2
    P2 --> P3
    P3 -->|HTTP Requests| J1
    J1 --> J2
    J2 --> J3
```
**Sources:** [docs/troubleshooting.md:95-104](), [TROUBLESHOOTING.md:16-18]()

## Summary of Diagnostic Commands

| Issue | Command |
| :--- | :--- |
| **Check Port Usage** | `lsof -i :8650` |
| **Verify Python Deps** | `uv pip install -r requirements.txt` |
| **Validate Claude Config** | `jq . ~/Library/Application\ Support/Claude/claude_desktop_config.json` |
| **Manual Server Test** | `uv run jadx_mcp_server.py --jadx-port 8650` |

**Sources:** [docs/troubleshooting.md:43-71](), [docs/troubleshooting.md:99-99](), [TROUBLESHOOTING.md:18-18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pom.xml](pom.xml)
- [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java](src/main/java/com/zin/jadxaimcp/JadxAIMCP.java)
- [src/main/java/com/zin/jadxaimcp/server/PluginServer.java](src/main/java/com/zin/jadxaimcp/server/PluginServer.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/GeneralRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/GeneralRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java)
- [src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java](src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used within the JADX-AI-MCP project. It serves as a reference for onboarding engineers to understand how high-level reverse engineering concepts map to specific implementation details in the Java and Python components.

## Core System Concepts

### Model Context Protocol (MCP)
The **Model Context Protocol** is an open standard that enables LLMs (like Claude) to interact with external tools and data sources. In this project, the MCP serves as the communication layer between the AI and the JADX decompiler.
*   **MCP Server**: A Python-based intermediary that implements the MCP protocol and translates LLM tool calls into HTTP requests for the JADX plugin [README.md:166-168]().
*   **MCP Tool**: A specific capability exposed to the LLM (e.g., `get_class_source`). Each tool corresponds to a specific HTTP route in the plugin [README.md:177-186]().

### JADX-AI-MCP Plugin
The Java-based component that runs inside the JADX GUI. it acts as an HTTP server, exposing JADX's internal APIs (like `JadxWrapper` and `MainWindow`) to the MCP Server [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:29-30]().

### Delayed Initialization
A lifecycle management strategy used by the plugin to ensure it only starts its HTTP server after JADX has fully loaded the APK and decompiled the initial classes. This prevents the server from returning empty data to the LLM during the initial JADX load [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:122-153]().

---

## Technical Terms & Implementation Details

### Node Renaming (Refactoring)
The process of renaming obfuscated classes, methods, or fields. The plugin achieves this by sending a `NodeRenamedByUser` event to the JADX event bus.
*   **Code Pointer**: `RefactoringRoutes` handles these requests [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:27-33]().
*   **Mechanism**: Uses `mainWindow.events().send(event)` to update the JADX UI and internal decompiler state [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:62-62]().

### Pagination Logic
To handle large APKs with thousands of classes, the system implements a custom pagination strategy to avoid hitting LLM context limits or causing HTTP timeouts.
*   **Offset**: The starting index for a data subset [src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java:129-131]().
*   **Limit**: The maximum number of items to return in a single request (Default: 100, Max: 10,000) [src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java:22-23]().
*   **Implementation**: `PaginationUtils` calculates boundaries and transforms `JavaClass` or `JavaMethod` lists into JSON-friendly maps [src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java:69-74]().

### Cross-ClassLoader Cleanup
A specialized mechanism to prevent "Address already in use" errors when the plugin is reloaded (e.g., during development or after a JADX "Reset Code Cache" action).
*   **Mechanism**: The plugin stores the underlying `ServerSocketChannel` in the JVM-wide `System.getProperties()` [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:106-108]().
*   **Cleanup**: On restart, the new plugin instance retrieves this channel and closes it directly at the OS level [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:120-138]().

---

## Mapping: Natural Language to Code Entities

The following diagrams bridge the gap between human-readable reverse engineering tasks and the specific code entities that handle them.

### Diagram 1: Analysis Request Flow
This diagram shows how a natural language request from a user is routed through the system components to the specific Java classes responsible for the data.

```mermaid
graph TD
    User["'Analyze the current class'"] -- "Natural Language" --> LLM["Claude / LLM Client"]
    LLM -- "Call fetch_current_class()" --> MCPServer["JADX MCP Server (Python)"]
    MCPServer -- "GET /current-class" --> Javalin["Javalin (PluginServer)"]
    
    subgraph "JADX AI MCP Plugin (Java)"
        Javalin --> CR["ClassRoutes.java"]
        CR --> MW["MainWindow (JADX API)"]
        MW --> Tab["getSelectedTabTitle()"]
        MW --> Code["extractTextFromCurrentTab()"]
    end
    
    Tab --> Result["Source Code Content"]
    Code --> Result
    Result -- "JSON Response" --> MCPServer
```
**Sources:** [README.md:124-134](), [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:98-113](), [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:161-161]()

### Diagram 2: Refactoring Entity Mapping
This diagram maps the high-level concept of "Renaming" to the internal JADX event system used by the plugin.

```mermaid
graph LR
    subgraph "MCP Tool Space"
        T1["rename_class"]
        T2["rename_method"]
        T3["rename_field"]
    end

    subgraph "Code Implementation (RefactoringRoutes.java)"
        T1 --> H1["handleRenameClass()"]
        T2 --> H2["handleRenameMethod()"]
        T3 --> H3["handleRenameField()"]
    end

    subgraph "JADX Core Space"
        H1 & H2 & H3 --> Event["NodeRenamedByUser"]
        Event --> Bus["mainWindow.events()"]
        Bus --> UI["JADX GUI Refresh"]
    end
```
**Sources:** [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:47-74](), [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:89-128](), [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:143-167]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **JadxWrapper** | The primary entry point for accessing decompiled code and resources programmatically. | [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:129-130]() |
| **Shading** | The process of bundling dependencies (like Javalin or Gson) into the plugin JAR while renaming their packages to avoid conflicts with JADX's own versions. | [pom.xml:68-106]() |
| **PluginMenu** | The UI component that adds the "AI MCP" menu to the JADX top bar, allowing users to configure the port or restart the server. | [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:87-88]() |
| **SearchLocation** | An Enum defining where a keyword search should occur (Class Name, Method Name, Code, or Comments). | [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:52-59]() |
| **JVM_SERVER_KEY** | A unique string key used to store the server socket in System properties for cross-classloader persistence. | [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:15-15]() |

**Sources:** [pom.xml:68-106](), [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:87-88](), [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:52-59](), [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:15-15]()