<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/jadx-ai-mcp · page 2 System Architecture · fetched 2026-11-16 -->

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

