<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssistMCP · page 2 Core Architecture · fetched 2026-11-16 -->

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

