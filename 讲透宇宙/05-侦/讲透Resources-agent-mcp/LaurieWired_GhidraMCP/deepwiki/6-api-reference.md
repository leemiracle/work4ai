<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/GhidraMCP · page 6 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java](extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java)
- [src/ghidra_mcp/server.py](src/ghidra_mcp/server.py)

</details>



This page serves as the entry point to the complete interface reference for the two primary layers of the GhidraMCP system: the Java backend's HTTP API and the Python server's Model Context Protocol (MCP) tool interface. These interfaces bridge natural language requests from LLM clients down to concrete Ghidra API operations.

For details, see [HTTP API Reference](#6.1) and [MCP Tool Reference](#6.2).

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:32-72](), [src/ghidra_mcp/server.py:26-38]()

## Interface Layering and Architecture

The GhidraMCP architecture separates protocol handling from reverse-engineering logic by translating high-level MCP tool invocations into HTTP requests destined for the Java backend [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:88-124](), [src/ghidra_mcp/server.py:40-51]().

```mermaid
cluster "Natural Language Space" {
  "LLM Client"
}

cluster "Code Entity Space" {
  "ghidra_mcp/server.py:create_server()"
  "BackendHttpServer.java:BackendHttpServer()"
}

"LLM Client" --> "ghidra_mcp/server.py:create_server()" : "Invokes MCP tool"
"ghidra_mcp/server.py:create_server()" --> "BackendHttpServer.java:BackendHttpServer()" : "HTTP request"
```
*Figure 1: Translating natural language client requests to Java backend code entities.*

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:52-56](), [src/ghidra_mcp/server.py:26-31]()

## HTTP API Reference

The Java backend (`BackendHttpServer`) exposes a loopback-only REST interface over HTTP [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:32-37](). Routes are registered via `registerRoutes()`, mapping GET and POST paths to `GhidraAnalysisService` methods or health metrics [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:88-124]().

```mermaid
cluster "Code Entity Space" {
  "BackendHttpServer.java:registerRoutes()"
  "GhidraAnalysisService.java"
}

"BackendHttpServer.java:registerRoutes()" --> "GhidraAnalysisService.java" : "Delegates analysis"
```
*Figure 2: HTTP routing and service delegation mapping.*

For a comprehensive per-endpoint reference—including methods, paths, parameters, response data shapes, and error codes—see [HTTP API Reference](#6.1).

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:88-124]()

## MCP Tool Reference

The Python MCP server (`ghidra_mcp`) exposes tools defined in `server.py` using `FastMCP` [src/ghidra_mcp/server.py:26-37](). These tools handle argument validation, forward requests to `GhidraBackend`, and translate `BackendError` exceptions into MCP `ToolError` instances [src/ghidra_mcp/server.py:40-45]().

For a complete reference covering signatures, parameters, return types, backend endpoint mappings, and usage examples, see [MCP Tool Reference](#6.2).

Sources: [src/ghidra_mcp/server.py:7-11](), [src/ghidra_mcp/server.py:26-51]()

---

