<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/GhidraMCP · page 3 GhidraMCP Java Extension · fetched 2026-11-16 -->

# GhidraMCP Java Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/Module.manifest](extension/Module.manifest)
- [extension/extension.properties](extension/extension.properties)
- [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java](extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java)

</details>



## Purpose and Scope

This section provides an overview of the GhidraMCP Java extension located under `extension/`. The Java extension serves as the core backend bridge, translating incoming HTTP requests from the Python client into operations on Ghidra's internal analysis APIs and program database. It can be executed either as an interactive plugin within the Ghidra GUI or embedded within a headless PyGhidra workflow.

```mermaid
graph TB
    subgraph "Natural Language Space"
        PythonClient[""Python MCP Server Client""]
        InteractiveUser[""Reverse Engineer GUI""]
        HeadlessRunner[""PyGhidra Headless Runner""]
    end
    
    subgraph "Code Entity Space"
        Plugin[""GhidraMCPPlugin<br/>com.lauriewired.GhidraMCPPlugin""]
        Server[""BackendHttpServer<br/>com.lauriewired.ghidramcp.http.BackendHttpServer""]
        GuiProv[""GuiProgramProvider<br/>com.lauriewired.ghidramcp.gui.GuiProgramProvider""]
    end
    
    InteractiveUser -->|"Loads Plugin"| Plugin
    HeadlessRunner -->|"Inits PyGhidra"| Server
    Plugin -->|"Instantiates"| Server
    Plugin -->|"Configures Port"| Plugin
    Server -->|"Queries Program"| GuiProv
    PythonClient -->|"HTTP Loopback"| Server

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:16-52]()
- [extension/extension.properties:1-5]()

---

## Extension Architecture Overview

The Java extension is structured around modular components responsible for network communication, program provider abstractions, and core analysis execution. The entry point registers tool options for configuring the loopback listening port and manages the lifecycle of the HTTP server.

```mermaid
sequenceDiagram
    participant Ghidra as ""Ghidra Framework""
    participant Plugin as ""GhidraMCPPlugin<br/>com.lauriewired.GhidraMCPPlugin""
    participant Server as ""BackendHttpServer<br/>com.lauriewired.ghidramcp.http.BackendHttpServer""
    participant Provider as ""GuiProgramProvider<br/>com.lauriewired.ghidramcp.gui.GuiProgramProvider""

    Ghidra->>Plugin: ""init()""
    activate Plugin
    Plugin->>Plugin: ""options.getInt(PORT_OPTION_NAME, DEFAULT_PORT)""
    Plugin->>Provider: ""new GuiProgramProvider(tool)""
    Provider-->>Plugin: ""provider instance""
    Plugin->>Server: ""new BackendHttpServer(provider)""
    Server-->>Plugin: ""server instance""
    Plugin->>Server: ""start(port)""
    activate Server
    Server-->>Plugin: ""HTTP listener active""
    deactivate Server
    deactivate Plugin

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:39-52]()

---

## 3.1. HTTP Server and Endpoints

The HTTP server component handles incoming requests from the Python client over loopback, parsing query parameters and JSON payloads, routing requests to the appropriate analysis service methods, and serializing responses into standard envelope structures.

For details on `BackendHttpServer`, routing, request parsing, JSON serialization, success/error response envelopes, and the complete set of HTTP endpoints, see [HTTP Server and Endpoints](#3.1).

Sources:
- [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:44-51]()

---

## 3.2. GhidraAnalysisService and Core Model

The core analysis service encapsulates GUI-independent program inspection and modification logic, including listings, decompilation, disassembly, cross-references, memory reads, and database mutations. It manages thread safety, transactions via `WriteExecutor`, data pagination through `Page`, and structured error reporting via `McpException`.

For details on the analysis service, model records, pagination helpers, error codes, and transaction handling, see [GhidraAnalysisService and Core Model](#3.2).

Sources:
- [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1-62]()

---

## 3.3. GUI Plugin and Headless Backend

The extension supports two main execution modes: an interactive GUI plugin (`GhidraMCPPlugin`) using `GuiProgramProvider` to track the active tool window and cursor, and a headless backend (`HeadlessBackend`) used by PyGhidra to analyze binaries without launching the full Swing interface.

For details on plugin lifecycle, tool options, Swing threading, and headless initialization, see [GUI Plugin and Headless Backend](#3.3).

Sources:
- [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:16-62]()
- [extension/extension.properties:1-5]()

---

