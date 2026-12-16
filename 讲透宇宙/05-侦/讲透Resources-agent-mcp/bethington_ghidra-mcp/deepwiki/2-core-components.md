<!-- source: DeepWiki mcp.deepwiki.com · repo bethington/ghidra-mcp · page 2 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.template](.env.template)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/releases/README.md](docs/releases/README.md)
- [pom.xml](pom.xml)
- [src/main/java/com/xebyte/GhidraMCPPlugin.java](src/main/java/com/xebyte/GhidraMCPPlugin.java)
- [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java](src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java)
- [src/main/java/com/xebyte/headless/HeadlessEndpointHandler.java](src/main/java/com/xebyte/headless/HeadlessEndpointHandler.java)
- [src/main/resources/META-INF/MANIFEST.MF](src/main/resources/META-INF/MANIFEST.MF)
- [tests/endpoints.json](tests/endpoints.json)
- [tests/unit/test_bridge_utils.py](tests/unit/test_bridge_utils.py)
- [tests/unit/test_endpoint_catalog.py](tests/unit/test_endpoint_catalog.py)
- [tests/unit/test_mcp_tool_functions.py](tests/unit/test_mcp_tool_functions.py)
- [tests/unit/test_mcp_tools.py](tests/unit/test_mcp_tools.py)

</details>



This document provides an architectural overview of the two main code components in GhidraMCP: the Python MCP bridge that translates AI protocols to HTTP, and the Java plugin that exposes Ghidra's capabilities via REST API. For detailed information about each component's internal implementation, see [Python MCP Bridge](#2.1) and [Java Ghidra Plugin](#2.2). For multi-program functionality, see [Multi-Program Support](#2.3).

## Two-Layer Architecture

GhidraMCP implements a two-layer bridge architecture that separates protocol translation from Ghidra API access. The Python layer handles MCP protocol communication with AI tools, while the Java layer provides Ghidra integration and analysis capabilities.

### System Interaction Diagram

The following diagram bridges the **Natural Language Space** (where AI models operate) to the **Code Entity Space** (where Java services interact with Ghidra's core).

```mermaid
graph TB
    subgraph "Natural Language Space (AI/Users)"
        AI["AI Assistants<br/>(Claude, Codex)"]
        Automation["Automation Engine<br/>(fun-doc/fun_doc.py)"]
    end
    
    subgraph "Protocol Translation Layer - python/bridge_mcp_ghidra/"
        FastMCP["FastMCP('ghidra-mcp')<br/>dispatch.py / registry.py"]
        SchemaLoader["Schema Loader<br/>schema.py / discovery.py"]
        Transport["Transport Layer<br/>transport.py (UDS/TCP)"]
    end
    
    subgraph "Code Entity Space - com.xebyte"
        GhidraMCPPlugin["GhidraMCPPlugin.java<br/>GUI Mode"]
        HeadlessServer["GhidraMCPHeadlessServer.java<br/>Headless Mode"]
        ServiceLayer["Service Layer (com.xebyte.core)<br/>14 Annotated Services"]
        AnnotationScanner["AnnotationScanner.java<br/>@McpTool / @Param Discovery"]
        HTTPServer["HttpServer<br/>127.0.0.1:8089<br/>251 MCP Tools"]
    end
    
    subgraph "Ghidra Core API"
        Program["ghidra.program.model.listing.Program"]
        Decompiler["ghidra.app.decompiler.DecompInterface"]
        TraceRmi["ghidra.debug.rmi.trace<br/>Debugger Subsystem"]
    end
    
    AI -->|"JSON-RPC (MCP)"| FastMCP
    Automation -->|"HTTP REST"| HTTPServer
    
    FastMCP --> SchemaLoader
    SchemaLoader -->|"GET /mcp/schema"| HTTPServer
    FastMCP --> Transport
    Transport -->|"POST/GET"| HTTPServer
    
    HTTPServer --> AnnotationScanner
    AnnotationScanner --> ServiceLayer
    
    GhidraMCPPlugin --> ServiceLayer
    HeadlessServer --> ServiceLayer
    
    ServiceLayer --> Program
    ServiceLayer --> Decompiler
    ServiceLayer --> TraceRmi
```

**Sources:** [CLAUDE.md:53-62](), [src/main/java/com/xebyte/GhidraMCPPlugin.java:57-71](), [src/main/java/com/xebyte/core/AnnotationScanner.java:20-25](), [python/bridge_mcp_ghidra/__init__.py:139-155]()

## Python MCP Bridge Component

The Python bridge (shipped as the `ghidra-mcp-bridge` wheel) acts as a thin multiplexer between the Model Context Protocol and Ghidra's HTTP endpoints. It is now a modular package split across focused modules for configuration, dispatch, and transport.

### Implementation Structure

| Component | Purpose | Key Code Entities |
|-----------|---------|----------------------|
| **FastMCP Framework** | MCP protocol implementation | `FastMCP("ghidra-mcp")` [python/bridge_mcp_ghidra/__init__.py:79]() |
| **Transport Layer** | UDS and TCP request handling | `transport.py` [CLAUDE.md:58]() |
| **Dynamic Registration** | Auto-registers tools from Java | `/mcp/schema` [tests/unit/test_endpoint_catalog.py:7-8]() |
| **Timeout Mgmt** | Endpoint-specific limits | `config.py` [CLAUDE.md:58]() |
| **Static Tools** | Bridge-side logic | `static_tools.py` [CLAUDE.md:58]() |

### Tool Categories

The bridge exposes **251 MCP tools** (v7.0.0), categorized to help AI models navigate the large API surface. The v7.0.0 release consolidated 272 tools into 251 by folding redundant tools into variadic "one-or-many" survivors.

```mermaid
graph LR
    Bridge["bridge-mcp-ghidra<br/>251 MCP Tools"]
    
    Core["Core Ops<br/>check_connection<br/>mcp_health"]
    FuncTools["Function Analysis<br/>decompile_function<br/>analyze_function_completeness"]
    DataTypes["Data Types<br/>create_struct<br/>get_type_size"]
    Xref["Cross-Refs<br/>get_xrefs_to<br/>analyze_call_graph"]
    BatchTools["Batch Ops<br/>batch_set_comments<br/>rename_variables"]
    Emulation["Emulation<br/>emulate_function<br/>analyze_dataflow"]
    
    Bridge --> Core
    Bridge --> FuncTools
    Bridge --> DataTypes
    Bridge --> Xref
    Bridge --> BatchTools
    Bridge --> Emulation
```

**Sources:** [CHANGELOG.md:7-18](), [tests/endpoints.json:4-21](), [README.md:25-31]()

For a deep dive into tool registration, timeout logic, and the Knowledge DB, see [Python MCP Bridge](#2.1).

## Java Ghidra Plugin Component

The Java component provides the core analysis engine. It uses a modular service-oriented architecture in the `com.xebyte.core` package, allowing the same logic to be shared between GUI and Headless modes.

### Modular Service Layer

Logic is encapsulated in 14 specialized service classes. v7.0.0 enforces a strict JSON response contract where all endpoints return structured data rather than prose.

| Service | Responsibility | Code Reference |
|---------|----------------|-----------|
| `FunctionService` | Decompilation, prototypes, renames | [src/main/java/com/xebyte/headless/HeadlessEndpointHandler.java:72]() |
| `DataTypeService` | Struct/Enum/Union CRUD and Hungarian auto-prefixing | [src/main/java/com/xebyte/headless/HeadlessEndpointHandler.java:74]() |
| `AnalysisService` | Completeness scoring, PCode-graph data flow | [src/main/java/com/xebyte/headless/HeadlessEndpointHandler.java:75]() |
| `EmulationService` | P-code emulation and controlled execution | [src/main/java/com/xebyte/headless/HeadlessEndpointHandler.java:80]() |
| `DebuggerService` | TraceRmi wrapping for live debugging (GUI) | [CLAUDE.md:59]() |

**Sources:** [CLAUDE.md:57-61](), [CHANGELOG.md:86-98](), [src/main/java/com/xebyte/headless/HeadlessEndpointHandler.java:51-61]()

### Execution Modes

The system abstracts Ghidra's environment using `ProgramProvider` and `ThreadingStrategy` interfaces.

```mermaid
graph TD
    subgraph "Execution Environments"
        GUI["Ghidra GUI<br/>(GhidraMCPPlugin)"]
        Headless["Headless CLI<br/>(GhidraMCPHeadlessServer)"]
    end

    subgraph "Abstractions"
        PP["ProgramProvider Interface"]
        TS["ThreadingStrategy Interface"]
    end

    subgraph "Shared Services (com.xebyte.core)"
        FS["FunctionService"]
        DTS["DataTypeService"]
        ES["EmulationService"]
    end

    GUI -->|"FrontEndProgramProvider"| PP
    GUI -->|"DirectThreadingStrategy"| TS
    Headless -->|"HeadlessProgramProvider"| PP
    Headless -->|"DirectThreadingStrategy"| TS

    PP --> FS & DTS & ES
    TS --> FS & DTS & ES
```

**Sources:** [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java:97-101](), [src/main/java/com/xebyte/GhidraMCPPlugin.java:67-71]()

For details on service implementation and the annotation-driven endpoint system, see [Java Ghidra Plugin](#2.2).

## Multi-Program Support

GhidraMCP supports simultaneous analysis of multiple binaries and complex project management.

*   **GUI Mode**: Uses `FrontEndProgramProvider` to interact with programs open in the CodeBrowser.
*   **Headless Mode**: Uses `HeadlessProgramProvider` and `GhidraServerManager` to manage programs in a project, including shared Ghidra Server support.
*   **Archive Support**: v5.15.0 added GZF/GAR round-trip endpoints (`/export_program`, `/import_program`, `/archive_project`, `/restore_project`) for headless program and project lifecycle management.

**Sources:** [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java:103-109](), [docs/releases/README.md:64-70](), [CHANGELOG.md:35]()

For more information on program switching and cross-binary workflows, see [Multi-Program Support](#2.3).

---

