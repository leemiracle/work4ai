<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/jadx-ai-mcp · page 4 Usage Guide · fetched 2026-11-16 -->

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

