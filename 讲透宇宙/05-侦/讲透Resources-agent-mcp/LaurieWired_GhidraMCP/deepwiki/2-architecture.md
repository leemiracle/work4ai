<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/GhidraMCP · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java](extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java)
- [src/ghidra_mcp/backend.py](src/ghidra_mcp/backend.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the GhidraMCP architecture, detailing the overall layering from MCP clients down to the core Ghidra API. GhidraMCP enables Large Language Models (LLMs) to perform autonomous binary analysis and reverse engineering by translating MCP tool calls into backend operations [README.md:12-15](). 

As a parent page, this section summarizes the system layers and core operating paradigms. For detailed explorations of individual subsystems, refer to the child pages linked below.

Sources: [README.md:12-15]()

---

## Overall System Layering

The GhidraMCP architecture spans multiple distinct execution boundaries, mapping natural language agent interactions into precise code entity invocations across a Python-to-Java bridge.

### Diagram: System Architecture Layers
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        LLM["LLM Agent Client"]
    end
    
    subgraph MCPClientLayer["MCP Client Layer"]
        Client["MCP Protocol Client"]
    end
    
    subgraph PythonServerLayer["Python Server Layer (src/ghidra_mcp/)"]
        FastMCP["server.py / FastMCP"]
        BackendClient["backend.py:GhidraBackend"]
    end
    
    subgraph JavaBackendLayer["Java Backend Layer (extension/)"]
        HTTPServer["BackendHttpServer.java"]
        AnalysisService["GhidraAnalysisService.java"]
    end
    
    subgraph GhidraAPISpace["Ghidra API Space"]
        GhidraCore["Ghidra SRE Core APIs"]
    end
    
    LLM -->|"Natural Language Prompt"| Client
    Client -->|"MCP Protocol Request"| FastMCP
    FastMCP -->|"Python Tool Handler"| BackendClient
    BackendClient -->|"Loopback HTTP POST/GET"| HTTPServer
    HTTPServer --> AnalysisService
    AnalysisService --> GhidraCore
```
Sources: [README.md:12-67](), [src/ghidra_mcp/backend.py:27-55](), [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:32-57]()

---

## 2.1. Component Interaction

A request originates from an LLM prompt, flows through the MCP protocol into Python tool handlers (`server.py`), and is dispatched via an HTTP client (`backend.py`) using structured JSON envelopes (`BackendHttpServer.java`). The Java backend processes requests against the active program via `GhidraAnalysisService` and returns serialized results or standard error codes.

For detailed end-to-end tracing of tool calls, protocol envelopes, and error propagation, see [Component Interaction](#2.1).

Sources: [src/ghidra_mcp/backend.py:54-95](), [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:88-124]()

---

## 2.2. GUI Mode vs Headless Mode

GhidraMCP supports dual operating modes. In **GUI Mode**, the Java plugin (`GhidraPlugin`) attaches to an active Ghidra user session via `GuiProgramProvider`, exposing live project state and UI context. In **Headless Mode**, `ghidra-mcp` boots Ghidra in-process using `PyGhidra` and loads the extension JAR without requiring a graphical interface.

### Diagram: Tool Execution Dataflow (Natural Language to Code Entities)
```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        Prompt["User Prompt: 'Decompile main'"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        Tool["server.py:@mcp.tool()"]
        Client["backend.py:GhidraBackend"]
        Route["BackendHttpServer.java:registerRoutes()"]
        Service["GhidraAnalysisService.java:decompileByName()"]
    end
    
    Prompt --> Tool
    Tool --> Client
    Client --> Route
    Route --> Service
```
Sources: [README.md:107-114](), [src/ghidra_mcp/backend.py:27-55](), [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:88-124]()

For a deeper comparison of program provider abstractions, capabilities negotiation (`/health`, `gui_context`), and execution trade-offs, see [GUI Mode vs Headless Mode](#2.2).

Sources: [README.md:107-114](), [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:138-157]()

---

## 2.3. Integration with LLMs

LLM agents interface with GhidraMCP through standardized tool definitions and prompt conventions. The Python MCP server supports multiple transport mechanisms (`stdio`, `streamable-http`, and legacy `sse`) to accommodate various client environments like VS Code, Claude Code, and Claude Desktop. Pagination and structured outputs ensure LLMs can handle large binary codebases efficiently.

For complete details on transport configurations, prompting strategies, and pagination workflows, see [Integration with LLMs](#2.3).

Sources: [README.md:48-78]()

---

