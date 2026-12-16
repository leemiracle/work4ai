<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssistMCP · page 1 GhidrAssistMCP Overview · fetched 2026-11-16 -->

# GhidrAssistMCP Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Module.manifest](Module.manifest)
- [README.md](README.md)
- [extension.properties](extension.properties)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java](src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java)
- [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java](src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java)

</details>



GhidrAssistMCP is a Ghidra extension that implements a **Model Context Protocol (MCP)** server [README.md:11-11](). It bridges the gap between Ghidra's reverse engineering platform and AI-powered analysis tools, allowing external assistants to interact with Ghidra's analysis capabilities through a standardized API [README.md:5-7]().

The system is designed to support both interactive GUI-based workflows and automated headless analysis, providing over 35 built-in tools for binary inspection, function analysis, and program modification [README.md:13-13]().

## Key Capabilities

*   **Standardized Connectivity**: Implements the official MCP SDK with support for both SSE (Server-Sent Events) and Streamable HTTP transports [README.md:11-12]().
*   **Context Awareness**: Automatically tracks active windows, programs, and cursor locations to provide "context hints" to AI clients [README.md:19-20]().
*   **Multi-Program Support**: Allows clients to query and modify multiple open binaries simultaneously using the `program_name` parameter [README.md:18-18]().
*   **Performance Optimization**: Features an intelligent result caching system (`McpCache`) and an asynchronous task manager (`McpTaskManager`) for long-running operations [README.md:16-17]().
*   **Comprehensive Toolset**: Includes tools for decompiler/disassembly retrieval, cross-reference analysis, structure manipulation, and symbol renaming [README.md:108-171]().

## High-Level Architecture

GhidrAssistMCP follows a layered architecture that separates Ghidra's internal event system from the MCP transport layer. 

### Logical System Flow
The following diagram illustrates how a request from a "Natural Language Space" (an AI Client) moves into the "Code Entity Space" (Ghidra's internal objects).

**System Request Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (AI Client)"
        A["AI Assistant / MCP Client"]
    end

    subgraph "GhidrAssistMCP Transport Layer"
        B["GhidrAssistMCPServer (Jetty)"]
        C["SSE / HTTP Servlets"]
    end

    subgraph "Core Orchestration (Code Entity Space)"
        D["GhidrAssistMCPBackend"]
        E["McpTool Implementation (e.g., GetCodeTool)"]
        F["McpTaskManager"]
        G["McpCache"]
    end

    subgraph "Ghidra Core"
        H["Program (Listing/DataTypeManager)"]
        I["Decompiler / Disassembler"]
    end

    A -->|"JSON-RPC (Tool Call)"| B
    B --> C
    C -->|"dispatch"| D
    D -->|"check"| G
    D -->|"execute"| E
    D -.->|"async dispatch"| F
    E -->|"query/modify"| H
    E -->|"request"| I
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:73-146](), [README.md:5-23]()

## Major Subsystems

### Integration & Coordination
The system is managed by a singleton coordinator, `GhidrAssistMCPManager`, which tracks active `CodeBrowser` windows and handles the lifecycle of the MCP server [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:71-72](). Individual Ghidra windows are integrated via the `GhidrAssistMCPPlugin` layer.

For details on the plugin lifecycle and manager coordination, see **Core Architecture (Section 2)**.

### Tool Orchestration
The `GhidrAssistMCPBackend` acts as the central registry for all capabilities. It manages:
*   **Tools**: Functional units like `GetCodeTool` [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:124-124]() or `StructTool` [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:121-121]().
*   **Resources**: Static data providers such as `ProgramInfoResource` [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:91-91]().
*   **Prompts**: Pre-built analysis workflows like `IdentifyVulnerabilityPrompt` [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:95-95]().

### Transport Layer
The `GhidrAssistMCPServer` uses an embedded Jetty instance to expose the MCP API. It supports two primary transport mechanisms to ensure compatibility with various AI clients.

For details on connecting your client, see [Connecting an MCP Client (#1.2)]().

## Data & Entity Mapping
This diagram shows how internal code entities map to the concepts exposed to the AI via the MCP protocol.

**Entity Mapping Diagram**
```mermaid
classDiagram
    class AI_Client_View {
        +tool: get_code
        +tool: struct
        +resource: ghidra://program/info
    }

    class GhidrAssistMCPBackend {
        +Map tools
        +McpCache cache
        +McpTaskManager taskManager
    }

    class McpTool_Entities {
        +GetCodeTool
        +StructTool
        +RenameSymbolTool
    }

    class Ghidra_Internal_Entities {
        +Program currentProgram
        +DataTypeManager dtm
        +Function function
    }

    AI_Client_View --> GhidrAssistMCPBackend : "MCP JSON-RPC"
    GhidrAssistMCPBackend --> McpTool_Entities : "Delegates to"
    McpTool_Entities --> Ghidra_Internal_Entities : "Interacts with"
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:75-83](), [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:86-118]()

## Next Steps

*   To install the extension and start the server, see [Getting Started & Installation (#1.1)]().
*   To learn how to point your AI assistant (like Claude Desktop or GhidrAssist) at the server, see [Connecting an MCP Client (#1.2)]().
*   For a deep dive into the internal components, see **Core Architecture (Section 2)**.

---

