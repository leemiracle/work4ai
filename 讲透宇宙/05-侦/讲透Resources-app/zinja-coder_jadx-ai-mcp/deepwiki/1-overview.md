<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/jadx-ai-mcp · page 1 Overview · fetched 2026-11-16 -->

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

