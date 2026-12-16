<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssistMCP · page 6 Extending GhidrAssistMCP · fetched 2026-11-16 -->

# Extending GhidrAssistMCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/ghidrassistmcp/McpBackend.java](src/main/java/ghidrassistmcp/McpBackend.java)
- [src/main/java/ghidrassistmcp/McpTool.java](src/main/java/ghidrassistmcp/McpTool.java)
- [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java](src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java)
- [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java](src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java)
- [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java](src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java)
- [src/main/java/ghidrassistmcp/tools/StructTool.java](src/main/java/ghidrassistmcp/tools/StructTool.java)

</details>



This page provides a high-level guide for developers looking to extend GhidrAssistMCP with new analysis capabilities. The architecture is designed to be modular, allowing for the addition of new tools, static resources, and pre-configured analysis prompts by implementing specific interfaces and registering them with the central backend.

### Extension Points Overview

GhidrAssistMCP can be extended in three primary ways:

1.  **MCP Tools**: Dynamic functions that an AI can call to query or modify the Ghidra database.
2.  **MCP Resources**: Static or semi-static data providers (e.g., a full list of strings or program metadata) accessible via URIs.
3.  **MCP Prompts**: Pre-defined templates that guide the AI through specific reverse engineering workflows.

The following diagram illustrates how a developer-defined `McpTool` bridges the gap between the Natural Language Space (the LLM's request) and the Code Entity Space (Ghidra's API).

**Tool Execution Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        A["LLM Request"] -- "JSON Arguments" --> B["McpTool.execute()"]
    end

    subgraph "GhidrAssistMCP Framework"
        B -- "currentProgram" --> C["Ghidra API"]
        B -- "backend.getActivePlugin()" --> D["UI Context"]
    end

    subgraph "Code Entity Space (Ghidra)"
        C --> E["ghidra.program.model.listing.Program"]
        C --> F["ghidra.app.decompiler.DecompInterface"]
        D --> G["ghidra.program.model.address.Address"]
    end

    style B stroke-width:4px
```
Sources: [src/main/java/ghidrassistmcp/McpTool.java:14-45](), [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:318-350]()

---

### Implementing a New McpTool

To add a new capability, you must implement the `McpTool` interface [src/main/java/ghidrassistmcp/McpTool.java:14-107](). This interface defines the tool's metadata, its input schema (using JSON Schema), and its execution logic.

Key requirements for tool implementation include:
*   **Schema Definition**: Providing a clear `McpSchema.JsonSchema` so the LLM knows what parameters to provide [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:62-84]().
*   **Transaction Management**: If your tool modifies the program (e.g., renaming a symbol), you must wrap the logic in a Ghidra transaction [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:115-142]().
*   **Thread Safety**: Operations involving the Decompiler or UI state may require specific handling or execution on the Swing Event Dispatch Thread (EDT) [src/main/java/ghidrassistmcp/tools/StructTool.java:15-16]().
*   **Consolidated Pattern**: To keep the API clean, related operations should be grouped into a single tool using an `action` or `target_type` parameter [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:36-39]().

For a step-by-step walkthrough, see **[Implementing a New McpTool](#6.1)**.

Sources: [src/main/java/ghidrassistmcp/McpTool.java:14-107](), [src/main/java/ghidrassistmcp/tools/RenameSymbolTool.java:36-84](), [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:115-142]()

---

### Adding Resources and Prompts

Beyond tools, you can expose data and workflows through Resources and Prompts.

*   **McpResource**: Used for exposing large datasets that don't fit well in a tool response, such as a full list of imports or exports. They are identified by URIs (e.g., `ghidra://program/{name}/imports`).
*   **McpPrompt**: Used to provide the AI with "shortcuts" for complex tasks, such as "Analyze this function for vulnerabilities." Prompts can take arguments and dynamically inject program context into the message sent to the LLM.

**Resource and Prompt Registration Flow**
```mermaid
graph LR
    subgraph "Developer Implementation"
        R["McpResource"] 
        P["McpPrompt"]
    end

    subgraph "GhidrAssistMCPBackend"
        B["ResourceRegistry"]
        C["PromptRegistry"]
    end

    subgraph "MCP SDK / Server"
        S["GhidrAssistMCPServer"]
    end

    R --> B
    P --> C
    B --> S
    C --> S
```
Sources: [README.md:14-15](), [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:70-110]()

For details on implementing these primitives, see **[Adding Resources and Prompts](#6.2)**.

---

### Key Patterns and Safety

When extending the codebase, adhere to these architectural patterns:

| Pattern | Description | File Reference |
| :--- | :--- | :--- |
| **Read-Only vs Destructive** | Tools must explicitly declare if they modify the program via `isReadOnly()` and `isDestructive()`. | [src/main/java/ghidrassistmcp/McpTool.java:49-66]() |
| **Async Execution** | Long-running operations (like full-program decompilation) should return `true` for `isLongRunning()` to avoid blocking the MCP server. | [src/main/java/ghidrassistmcp/McpTool.java:87-94]() |
| **Cacheability** | Pure functions that query the database should be marked `isCacheable()` to improve performance. | [src/main/java/ghidrassistmcp/McpTool.java:98-106]() |
| **Batching** | For high-frequency operations like renaming many variables, use a batch implementation to minimize decompilation overhead. | [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java:27-50]() |

Sources: [src/main/java/ghidrassistmcp/McpTool.java:47-107](), [src/main/java/ghidrassistmcp/tools/RenameSymbolBatchTool.java:27-50]()

---

