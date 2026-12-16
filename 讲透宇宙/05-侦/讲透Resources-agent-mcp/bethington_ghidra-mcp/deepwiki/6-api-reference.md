<!-- source: DeepWiki mcp.deepwiki.com · repo bethington/ghidra-mcp · page 6 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.template](.env.template)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/prompts/TOOL_USAGE_GUIDE.md](docs/prompts/TOOL_USAGE_GUIDE.md)
- [docs/releases/README.md](docs/releases/README.md)
- [pom.xml](pom.xml)
- [src/main/java/com/xebyte/GhidraMCPPlugin.java](src/main/java/com/xebyte/GhidraMCPPlugin.java)
- [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java](src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java)
- [src/main/java/com/xebyte/headless/HeadlessEndpointHandler.java](src/main/java/com/xebyte/headless/HeadlessEndpointHandler.java)
- [src/main/resources/META-INF/MANIFEST.MF](src/main/resources/META-INF/MANIFEST.MF)
- [src/test/java/com/xebyte/offline/FunctionTagEndpointsOfflineTest.java](src/test/java/com/xebyte/offline/FunctionTagEndpointsOfflineTest.java)
- [tests/endpoints.json](tests/endpoints.json)
- [tests/unit/test_bridge_utils.py](tests/unit/test_bridge_utils.py)
- [tests/unit/test_endpoint_catalog.py](tests/unit/test_endpoint_catalog.py)
- [tests/unit/test_mcp_tool_functions.py](tests/unit/test_mcp_tool_functions.py)
- [tests/unit/test_mcp_tools.py](tests/unit/test_mcp_tools.py)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the GhidraMCP API, which exposes Ghidra's reverse engineering capabilities through **251 MCP tools** [tests/endpoints.json:4]() and over **177 REST endpoints** [src/main/java/com/xebyte/GhidraMCPPlugin.java:119](). The API enables programmatic access to binary analysis, decompilation, symbol management, cross-references, data type operations, P-code emulation, and documentation workflows.

Starting with version 7.0.0, the API underwent a major consolidation (272 → 251 tools) to unify single and batch operations into "one-or-many" survivors [CHANGELOG.md:9-12](). Additionally, the system now enforces a strict JSON response contract across all endpoints [CHANGELOG.md:86-88]().

This page covers the API architecture, transport mechanisms, and organizational structure. For detailed endpoint documentation by category, see:

- [Core Operations](#6.1) — Connectivity, metadata, and the dynamic `/mcp/schema`.
- [Function Analysis Endpoints](#6.2) — Decompilation, call graphs, and completeness scoring.
- [Data Type Management](#6.3) — Structs, enums, and C-style type resolution.
- [Memory and Symbols](#6.4) — Memory layout, imports, and consolidated symbol management.
- [Batch Operations](#6.5) — High-performance variadic patterns and transaction semantics.
- [Cross-Binary Tools](#6.6) — Normalized function hashing and documentation propagation.
- [Script and Program Management](#6.7) — Script execution and multi-program lifecycle.

## API Architecture

The GhidraMCP API operates as a three-layer bridge between AI tools and Ghidra's analysis engine, utilizing annotation-driven discovery to minimize manual configuration.

### Three-Layer Architecture

```mermaid
graph LR
    subgraph "Layer 1: AI Clients"
        "Claude"["Claude AI<br/>MCP Client"]
        "IDE"["IDEs & Automation<br/>MCP Protocol"]
    end
    
    subgraph "Layer 2: Python MCP Bridge"
        "FastMCP"["FastMCP Framework<br/>bridge_mcp_ghidra/"]
        "DynamicReg"["Dynamic Tool Registration<br/>via /mcp/schema"]
        "Transport"["Transport Layer<br/>UDS or TCP"]
    end
    
    subgraph "Layer 3: Java Ghidra Plugin"
        "HTTPServer"["HttpServer :8089<br/>GhidraMCPPlugin"]
        "ServiceLayer"["Service Layer<br/>com.xebyte.core.*"]
        "Scanner"["AnnotationScanner<br/>@McpTool / @Param"]
    end
    
    subgraph "Ghidra Core"
        "Program"["Program<br/>Listing API"]
        "Decompiler"["DecompInterface<br/>Decompilation"]
        "DataTypeMgr"["DataTypeManager<br/>Type System"]
    end
    
    "Claude" -->|"JSON-RPC"| "FastMCP"
    "IDE" -->|"MCP Protocol"| "FastMCP"
    "FastMCP" -->|"251 MCP Tools"| "Transport"
    "Transport" -->|"HTTP POST/GET"| "HTTPServer"
    
    "HTTPServer" --> "Scanner"
    "Scanner" --> "ServiceLayer"
    "ServiceLayer" --> "Program"
    
    "Program" --> "Decompiler"
    "Program" --> "DataTypeMgr"
```
Sources: [CLAUDE.md:53-62](), [src/main/java/com/xebyte/GhidraMCPPlugin.java:168-175](), [src/main/java/com/xebyte/core/AnnotationScanner.java:20-40]()

### Component Details

| Component | Location | Purpose |
|-----------|----------|---------|
| **Python MCP Bridge** | `python/bridge_mcp_ghidra/` | Translates MCP protocol to HTTP; performs dynamic tool registration from `/mcp/schema` [CLAUDE.md:58](). |
| **Annotation Scanner** | `AnnotationScanner.java` | Discovers `@McpTool` methods via reflection to generate tool schemas [src/main/java/com/xebyte/core/AnnotationScanner.java:20-40](). |
| **Java HTTP Server** | `GhidraMCPPlugin.java` | Embedded server (port 8089) handling REST requests in GUI mode [src/main/java/com/xebyte/GhidraMCPPlugin.java:173](). |
| **Headless Server** | `GhidraMCPHeadlessServer.java` | Standalone server for Docker/CI deployments without GUI [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java:44-50](). |
| **Service Layer** | `com.xebyte.core/` | Specialized services (e.g., `FunctionService`, `DataTypeService`) containing RE logic [src/main/java/com/xebyte/headless/HeadlessEndpointHandler.java:51-61](). |

Sources: [CLAUDE.md:57-61](), [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java:55-61](), [src/main/java/com/xebyte/headless/HeadlessEndpointHandler.java:68-81]()

## Transport and Security

### MCP Protocol Transports

The Python bridge supports two primary transport mechanisms [CLAUDE.md:58]():
1.  **UDS (Unix Domain Sockets)**: Preferred for local instances to reduce latency.
2.  **TCP (HTTP)**: Used for remote or containerized deployments.

### Authentication
The system supports token-based authentication via the `GHIDRA_MCP_AUTH_TOKEN` environment variable [CHANGELOG.md:56](). When set, the bridge includes this token in all requests to the Java backend, which is validated by the `SecurityConfig` layer [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java:24]().

### Response Contract
As of v7.0.0, **every tool returns JSON** [CHANGELOG.md:86](). List-shaped tools return a named plural key (e.g., `"functions"`) along with `count` and `total` metadata [CHANGELOG.md:96](). Errors are consistently returned as `{"error": "message"}` [CHANGELOG.md:97]().

Sources: [CHANGELOG.md:86-110](), [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java:134-137]()

## API Surface Summary

### Endpoint and Tool Counts

| Category | Tools | Purpose |
|----------|-------|---------|
| **Core/Utility** | ~20 | Connectivity, versioning, health, and metadata [tests/endpoints.json:19-21](). |
| **Analysis** | ~45 | P-code emulation, data flow, and completeness scoring [tests/endpoints.json:14-20](). |
| **Function** | ~50 | Decompilation, disassembly, and variable management [tests/endpoints.json:26-33](). |
| **Data Types** | ~30 | Struct/Union/Enum creation and field analysis [tests/endpoints.json:13](). |
| **Symbols/Memory**| ~40 | Labels, imports, exports, and memory block management [tests/endpoints.json:8-12](). |
| **Program/Project**| ~25 | Multi-program switching and project lifecycle [tests/endpoints.json:15-16](). |

Sources: [tests/endpoints.json:1-21](), [src/main/java/com/xebyte/GhidraMCPPlugin.java:119]()

### Dynamic Registration Mapping

The bridge dynamically maps Java methods to MCP tools using the `/mcp/schema` endpoint.

```mermaid
graph LR
    subgraph "Java Service (com.xebyte.core.FunctionService)"
        "Method"["@McpTool decompile_function<br/>@Param functions"]
    end
    
    subgraph "Bridge (python/bridge_mcp_ghidra/)"
        "Schema"["fetch /mcp/schema"]
        "Handler"["Dynamic Tool Dispatcher"]
    end
    
    "Method" -->|"Reflection"| "Schema"
    "Schema" -->|"Startup Sync"| "Handler"
    "Handler" -->|"FastMCP"| "Claude"["Claude AI Tool"]
```
Sources: [CLAUDE.md:58](), [src/main/java/com/xebyte/core/AnnotationScanner.java:20-60](), [tests/unit/test_endpoint_catalog.py:47-55]()

## Naming and Request Patterns

### Tool Consolidation (v7.0.0)

The API utilizes a "variadic" pattern where a single endpoint handles both single items and bulk collections [CHANGELOG.md:28-30]().

| Removed Tool | Consolidated Survivor | New Parameter Pattern |
|--------------|-----------------------|-----------------------|
| `batch_decompile` | `decompile_function` | `functions="addr1,addr2"` [CHANGELOG.md:37]() |
| `batch_create_labels` | `create_label` | `labels=[{address, name}]` [CHANGELOG.md:35]() |
| `rename_variable` | `rename_variables` | `variable_renames=[...]` [CHANGELOG.md:39]() |
| `set_plate_comment` | `set_comment` | `type="plate"` [CHANGELOG.md:20-21]() |

Sources: [CHANGELOG.md:9-64](), [tests/endpoints.json:22-45]()

### Program Scope and Multi-Tenancy

- **Program Parameter**: Most program-scoped tools accept an optional `program` parameter (name or index) to target specific open binaries [tests/endpoints.json:31]().
- **Multi-Program Support**: The `FrontEndProgramProvider` (GUI) and `HeadlessProgramProvider` (Headless) abstractions manage access to multiple open programs [src/main/java/com/xebyte/GhidraMCPPlugin.java:67](), [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java:62]().

Sources: [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java:97-101](), [src/main/java/com/xebyte/headless/HeadlessEndpointHandler.java:104-106]()

---

For detailed endpoint documentation, see the category-specific pages: [Core Operations](#6.1), [Function Analysis Endpoints](#6.2), [Data Type Management](#6.3), [Memory and Symbols](#6.4), [Batch Operations](#6.5), [Cross-Binary Tools](#6.6), and [Script and Program Management](#6.7).

---

