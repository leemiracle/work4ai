<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/GhidraMCP · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java](extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java](extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java)
- [src/ghidra_mcp/server.py](src/ghidra_mcp/server.py)
- [tests/test_headless_integration.py](tests/test_headless_integration.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural components, classes, interfaces, and environment concepts utilized across the GhidraMCP project. Each entry provides technical context, implementation roles, and direct code pointers to facilitate navigation between natural language architecture descriptions and concrete code entities.

---

## 1. Protocol and Framework Terms

### MCP (Model Context Protocol)
An open standard protocol developed for securely connecting AI models to external data sources and execution tools. In GhidraMCP, the protocol defines the schema under which LLM clients discover and invoke reverse-engineering capabilities.
* Sources: `README.md:11-12()`

### FastMCP
A high-level Python framework provided by the `mcp` library that simplifies defining tools, managing server lifecycles, and handling transport serialization. It is instantiated in `create_server` to host the `ghidra-mcp` tool registry [src/ghidra_mcp/server.py:7-37]().
* Sources: `src/ghidra_mcp/server.py:7-37()`

### ToolError
A specific exception class imported from `mcp.server.fastmcp.exceptions` that is raised by MCP tool handlers when an operation fails (e.g., invalid addresses or missing functions). When raised, FastMCP translates it into a structured error response for the LLM client [tests/test_headless_integration.py:16()]().
* Sources: `tests/test_headless_integration.py:16()`, `src/ghidra_mcp/server.py:8-44()`

---

## 2. Python Client and Transport Architecture

### GhidraBackend
The client interface responsible for routing HTTP requests from the Python MCP server tier to the Java backend server running inside Ghidra [src/ghidra_mcp/server.py:10-42]().
* Sources: `src/ghidra_mcp/server.py:10-42()`

### DeferredBackend
A concrete implementation of the backend client that manages connection retries and startup delays, allowing the MCP server to start before the Ghidra analysis session or HTTP plugin is fully initialized [tests/test_headless_integration.py:35-39]().
* Sources: `tests/test_headless_integration.py:35-39()`

### BackendError
A custom Python exception raised by backend client calls when the Java HTTP server returns an error envelope, HTTP failure status, or execution fault [src/ghidra_mcp/server.py:10-44]().
* Sources: `src/ghidra_mcp/server.py:10-44()`

### Transports (stdio / streamable-http / sse)
The communication channels supported by `ghidra-mcp`. `stdio` communicates via standard input/output streams for local IDE integrations; `streamable-http` exposes modern HTTP endpoints; and `sse` represents legacy server-sent events [README.md:74-86]().
* Sources: `README.md:74-86()`

---

## 3. Java Server and Extension Components

### GhidraMCPPlugin
The primary Ghidra plugin lifecycle class that registers the extension within the Ghidra GUI workspace and coordinates server initialization [README.md:38]().
* Sources: `README.md:38()`

### BackendHttpServer
The embedded Java HTTP server component residing within the extension that handles incoming REST requests, parses parameters, performs JSON serialization, and returns standardized success/error envelopes.

### ProgramProvider
A core Java interface that abstracts how backend requests acquire the target `Program`, determine execution mode capabilities (such as `gui_context`), and execute write operations [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:14-41]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:14-41()`

### GuiProgramProvider
A concrete implementation of `ProgramProvider` tied to an active Ghidra GUI workspace, managing Swing thread synchronization and tracking the user's current cursor and selection address.

### HeadlessBackend / HeadlessProgramProvider
The headless execution infrastructure that enables Ghidra analysis and RPC execution via `PyGhidra` without launching graphical user interface windows [README.md:107-112]().
* Sources: `README.md:107-112()`

---

## 4. Core Analysis and Execution Abstractions

### GhidraAnalysisService
A GUI-independent core service class that implements listings, decompilation, disassembly, cross-reference queries, memory reads, and function mutations against a supplied `Program` [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:43-80]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:43-80()`

### WriteExecutor
A functional interface nested inside `GhidraAnalysisService` that enforces thread-safe execution of program-modifying actions on the required background or Swing thread [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:62-64]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:62-64()`

### McpException
A structured exception class used by the Java backend to raise specific error codes (such as `BAD_ADDRESS` or `FUNCTION_NOT_FOUND`) that are propagated across the HTTP boundary [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:28]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:28()`, `tests/test_headless_integration.py:145-147()`

### Page
A generic pagination helper class used in listings to encapsulate result lists, offsets, limits, and pagination metadata (`has_more`) [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:118-126]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:118-126()`

### Model records
Immutable Java record data structures defined under `com.lauriewired.ghidramcp.core.Model` that represent serialized domain objects such as `ProgramInfo`, `FunctionRef`, `Segment`, and `SymbolRef` [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:11]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:11()`

---

## 5. Build, Packaging, and Environment Concepts

### PyGhidra
A Python bridge library that embeds Ghidra's Java environment into Python processes, enabling headless binary loading, analysis, and script automation [README.md:107-108]().
* Sources: `README.md:107-108()`

### GHIDRA_INSTALL_DIR
An environment variable that points to the root directory of a valid Ghidra 12.1.4 installation, required by both Gradle builds and headless Python execution [README.md:27, 108, 117]().
* Sources: `README.md:27, 108, 117()`

### buildExtension
A custom Gradle task invoked via the Ghidra distribution's gradle wrapper to compile the Java extension and package its distribution bundle (`GhidraMCP.zip`) [README.md:118-121]().
* Sources: `README.md:118-121()`

### uv / uvx
A modern, high-performance Python package installer and runner utilized to execute `ghidra-mcp` directly from Git repositories or local checkouts without manual virtual environment provisioning [README.md:28, 56, 111]().
* Sources: `README.md:28, 56, 111()`

---

## 6. Domain and Reverse Engineering Concepts

### Program
Ghidra's core data structure representing an analyzed binary database, enclosing its memory layout, symbol tables, function manager, data types, and properties [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:8]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:8()`

### Decompilation
The process of transforming low-level processor p-code or assembly instructions into structured C pseudocode using Ghidra's integrated decompiler engine [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:15-16]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:15-16()`

### Xrefs (Cross-references)
Pointers tracking relationships between memory addresses, indicating where specific functions, instructions, or data references are utilized or referenced across the binary.

### Segments
Contiguous memory blocks representing distinct regions of a loaded binary (e.g., `.text`, `.data`, `.bss`) possessing associated access permissions and sizes [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:154-161]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:154-161()`

### gui_context capability
An optional capability string (`gui_context`) negotiated during health checks that dictates whether GUI-specific tools (such as retrieving the active cursor location) are exposed by the server [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:16-17] [src/ghidra_mcp/server.py:12-38]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:16-17()`, `src/ghidra_mcp/server.py:12-38()`

---

## 7. Architecture to Code Entity Mapping

To bridge natural language descriptions with concrete code entities across the codebase, the following diagrams illustrate how abstract concepts map to actual classes and functions.

Diagram Title: "Component Mapping from Conceptual Space to Code Entities"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MCPFramework"] --> B["PythonServerClient"]
        B --> C["JavaBackendServer"]
        C --> D["AnalysisEngine"]
    end

    subgraph "CodeEntitySpace"
        A --> E["FastMCP_in_server.py"]
        B --> F["GhidraBackend_in_backend.py"]
        C --> G["BackendHttpServer_in_Java"]
        D --> H["GhidraAnalysisService_in_GhidraAnalysisService.java"]
        H --> I["ProgramProvider_in_ProgramProvider.java"]
    end
```
* Sources: `src/ghidra_mcp/server.py:7-42()`, `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:43-80()`, `extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:14-41()`

Diagram Title: "Execution Flow Mapping for Tool Calls"
```mermaid
graph LR
    subgraph "RequestSpace"
        R["LLMToolCall"] --> S["create_server_Function"]
    end

    subgraph "ExecutionSpace"
        S --> T["ToolError_Handling"]
        S --> U["GhidraAnalysisService_getProgramInfo"]
        U --> V["WriteExecutor_runWrite"]
    end
```
* Sources: `src/ghidra_mcp/server.py:26-44()`, `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:62-112()`