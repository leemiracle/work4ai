<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssistMCP · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.gradle](build.gradle)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java](src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java](src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java](src/main/java/ghidrassistmcp/GhidrAssistMCPProvider.java)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java](src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java)
- [src/main/java/ghidrassistmcp/McpTool.java](src/main/java/ghidrassistmcp/McpTool.java)
- [src/main/java/ghidrassistmcp/cache/CacheEntry.java](src/main/java/ghidrassistmcp/cache/CacheEntry.java)
- [src/main/java/ghidrassistmcp/cache/McpCache.java](src/main/java/ghidrassistmcp/cache/McpCache.java)
- [src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java](src/main/java/ghidrassistmcp/prompts/AnalyzeFunctionPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/DocumentFunctionPrompt.java](src/main/java/ghidrassistmcp/prompts/DocumentFunctionPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java](src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/McpPrompt.java](src/main/java/ghidrassistmcp/prompts/McpPrompt.java)
- [src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java](src/main/java/ghidrassistmcp/prompts/McpPromptRegistry.java)
- [src/main/java/ghidrassistmcp/resources/McpResource.java](src/main/java/ghidrassistmcp/resources/McpResource.java)
- [src/main/java/ghidrassistmcp/tasks/McpTask.java](src/main/java/ghidrassistmcp/tasks/McpTask.java)
- [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java](src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java)
- [src/main/java/ghidrassistmcp/tools/StructTool.java](src/main/java/ghidrassistmcp/tools/StructTool.java)

</details>



This glossary defines the technical terms, architecture components, and domain-specific concepts used throughout the GhidrAssistMCP codebase. It serves as a reference for onboarding engineers to understand the mapping between Model Context Protocol (MCP) primitives and Ghidra's internal APIs.

## Architecture & Coordination

### GhidrAssistMCPManager
A singleton coordinator that manages the lifecycle of the MCP server across multiple Ghidra `CodeBrowser` windows. It ensures that only one server instance runs on a specific port regardless of how many Ghidra tools are open.
*   **Key Responsibility**: Tracking `activeTool` and `activePlugin` to provide context hints to the AI.
*   **Implementation**: [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:25-47]()
*   **Lifecycle**: Starts the server on the first tool registration and stops it when the last tool is closed. [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:93-114]()

### GhidrAssistMCPBackend
The central orchestration engine that implements `McpBackend`. it holds the registry of all available tools, resources, and prompts.
*   **Key Responsibility**: Executing tool calls, managing the result cache, and dispatching async tasks.
*   **Implementation**: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:73-85]()
*   **Data Flow**: Receives requests from the `GhidrAssistMCPServer`, resolves the target `Program`, and invokes the corresponding `McpTool`. [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:214-250]()

### GhidrAssistMCPServer
The transport layer that embeds a Jetty server to expose MCP endpoints via HTTP.
*   **Transports**: Supports **SSE** (Server-Sent Events) and **Streamable HTTP**. [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:81-94]()
*   **Endpoints**: Default SSE at `/sse` and Streamable at `/mcp/*`. [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:134-141]()

### Diagram: System Component Mapping
This diagram bridges the Natural Language concepts to the specific Java classes and Ghidra entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MCP Client (e.g. Claude)"]
        B["Ghidra UI Context"]
        C["Background Analysis"]
    end

    subgraph "Code Entity Space"
        A -->|HTTP/SSE| D["GhidrAssistMCPServer"]
        D -->|Delegates to| E["GhidrAssistMCPBackend"]
        E -->|Lookups| F["McpCache"]
        E -->|Submits to| G["McpTaskManager"]
        B -->|Focus Events| H["GhidrAssistMCPManager"]
        H -->|Updates| E
        E -->|Queries| I["Ghidra Program/Listing"]
    end

    D["GhidrAssistMCPServer"]
    E["GhidrAssistMCPBackend"]
    F["McpCache"]
    G["McpTaskManager"]
    H["GhidrAssistMCPManager"]
    I["ghidra.program.model.listing.Program"]
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:35-52](), [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:73-85](), [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:25-47]()

---

## MCP Primitives

### McpTool
An interface representing a functional capability exposed to the AI.
*   **Consolidated Tools**: A design pattern where multiple related Ghidra operations are bundled into one MCP tool using an `action` parameter (e.g., the `struct` tool). [src/main/java/ghidrassistmcp/tools/StructTool.java:63-140]()
*   **Annotations**: Tools define flags like `isReadOnly`, `isLongRunning`, and `isCacheable`. [src/main/java/ghidrassistmcp/McpTool.java:54-105]()

### McpResource
Static or semi-static data entities exposed via URIs (e.g., `ghidra://program/BinaryName/functions`).
*   **Implementation**: `McpResource` and `McpResourceRegistry`. [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:90-91]()

### McpPrompt
Pre-defined templates that guide the AI in performing specific reverse engineering workflows.
*   **Examples**: `IdentifyVulnerabilityPrompt`, `DocumentFunctionPrompt`. [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:94-96]()
*   **Logic**: Prompts pull current decompiler or function metadata to build a rich user message. [src/main/java/ghidrassistmcp/prompts/IdentifyVulnerabilityPrompt.java:57-76]()

---

## Internal Subsystems

### McpCache
A result caching system that maps `(ToolName + Arguments + ProgramName)` to a `CallToolResult`.
*   **Invalidation**: Entries are invalidated if the program's `modificationNumber` changes. [src/main/java/ghidrassistmcp/cache/CacheEntry.java:85-98]()
*   **Destructive Operations**: Tools marked `isDestructive` (like `delete_data_type`) trigger a full cache clear upon execution. [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:127-129]()

### McpTaskManager
Manages the lifecycle of long-running tasks.
*   **Async Execution**: When `isLongRunning` is true and async is enabled in the UI, the backend returns a `taskId` immediately. [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:235-245]()
*   **Retention**: Tasks are typically retained for 1 hour for polling via `get_task_status`.

### Diagram: Tool Execution Pipeline
Mapping the flow from an MCP Request to Ghidra API execution.

```mermaid
sequenceDiagram
    participant C as MCP Client
    participant S as GhidrAssistMCPServer
    participant B as GhidrAssistMCPBackend
    participant T as McpTool (e.g. StructTool)
    participant G as Ghidra API

    C->>S: POST /sse/message (call_tool: "struct")
    S->>B: callTool("struct", params)
    B->>B: resolveProgram(params.program_name)
    B->>B: checkCache(tool, params)
    alt is Cache Hit
        B-->>S: Return Cached Result
    else is Cache Miss
        B->>T: execute(params, program)
        T->>G: startTransaction("Structure Operation")
        G-->>T: Transaction ID
        T->>G: dtm.createStructure(...)
        G-->>T: Success
        T->>G: endTransaction(true)
        T-->>B: McpSchema.CallToolResult
        B->>B: updateCache()
        B-->>S: Result
    end
    S-->>C: JSON-RPC Response
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:108-113](), [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:214-250](), [src/main/java/ghidrassistmcp/tools/StructTool.java:140-180]()

---

## Domain Concepts

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Active Context** | The specific Ghidra `Program` and `Address` currently focused in the UI, used to provide "hints" to the AI. | [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:180-195]() |
| **Modification Number** | A counter in Ghidra's `Program` object that increments on every database change. Used for cache validation. | [src/main/java/ghidrassistmcp/cache/CacheEntry.java:53-55]() |
| **Consolidated Tool** | A single `McpTool` implementation that handles multiple logical actions to keep the AI's tool list manageable. | [src/main/java/ghidrassistmcp/tools/StructTool.java:63-64]() |
| **SSE** | Server-Sent Events; the primary unidirectional push mechanism for MCP server-to-client communication. | [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:81-87]() |
| **Program Resolution** | The logic that determines which open binary to operate on based on the `program_name` parameter or UI focus. | [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:310-330]() |

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPManager.java:180-195](), [src/main/java/ghidrassistmcp/cache/CacheEntry.java:53-55](), [src/main/java/ghidrassistmcp/tools/StructTool.java:63-64](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:81-87]()