<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssistMCP · page 3 MCP Tools Reference · fetched 2026-11-16 -->

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/ghidrassistmcp/McpTool.java](src/main/java/ghidrassistmcp/McpTool.java)
- [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java](src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java)

</details>



GhidrAssistMCP exposes over 35 built-in tools that allow MCP clients to query and manipulate Ghidra programs. These tools are implemented using a consolidated design pattern where related operations are grouped under a single tool name with a discriminator parameter (e.g., `action` or `format`), reducing the schema complexity for AI models [README.md:108-109]().

## The McpTool Interface

All tools in the system implement the `McpTool` interface, which defines the contract for discovery, execution, and metadata [McpTool.java:14-107]().

### Interface Contract
The interface provides several methods to describe the tool's behavior to the `GhidrAssistMCPBackend` and the connected MCP client:

| Method | Purpose |
| --- | --- |
| `getName()` | Returns the unique string identifier for the tool (e.g., `get_code`) [McpTool.java:19](). |
| `getInputSchema()` | Returns a `JsonSchema` defining the expected arguments [McpTool.java:29](). |
| `execute(...)` | The primary logic entry point. It receives the `Program` context and a `GhidrAssistMCPBackend` reference [McpTool.java:42](). |
| `isReadOnly()` | Returns `true` if the tool does not modify the program database [McpTool.java:54](). |
| `isLongRunning()` | If `true`, the backend dispatches this tool to the `McpTaskManager` for async execution [McpTool.java:92](). |
| `isCacheable()` | If `true`, results are stored in `McpCache` until the program's modification count changes [McpTool.java:104](). |
| `isDestructive()` | Flags tools that perform irreversible deletions or removals [McpTool.java:59](). |

### Tool Execution Flow
The following diagram illustrates how a tool call moves from the Natural Language Space (AI) to the Code Entity Space (Ghidra API).

**Tool Dispatch Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AI Assistant (Client)"] -- "call_tool(name, args)" --> B["GhidrAssistMCPServer"]
    end

    subgraph "Code Entity Space"
        B -- "dispatch" --> C["GhidrAssistMCPBackend"]
        C -- "lookup" --> D["McpTool Instance"]
        D -- "isCacheable?" --> E{"In McpCache?"}
        E -- "Yes" --> F["Return Cached Result"]
        E -- "No" --> G{"isLongRunning?"}
        G -- "Yes" --> H["McpTaskManager (Async)"]
        G -- "No" --> I["execute(arguments, currentProgram)"]
        I -- "Ghidra API" --> J["Program DB"]
        J -- "Result" --> K["CallToolResult"]
    end

    A -.->|Refers to| D
    I -.->|Uses| J
```
**Sources:** [McpTool.java:34-107](), [GhidrAssistMCPBackend.java:230-280]().

## Tool Categories

The 35+ tools are logically grouped into categories. For detailed documentation on specific tools, parameters, and return types, see the respective child pages.

### [Program & Binary Information Tools](#3.1)
Tools for high-level metadata retrieval. Includes `get_binary_info`, `list_binaries`, and memory map queries like `get_segments` and `get_relocations` [README.md:110-116]().
*   **Key Class:** `ProgramInfoTool`, `ListProgramsTool`.
*   **For details, see [Program & Binary Information Tools](#3.1).**

### [Function Analysis Tools](#3.2)
The core of reverse engineering analysis. These tools handle function discovery (`get_functions`), code retrieval (`get_code`), and structural analysis (`get_basic_blocks`, `get_call_graph`) [README.md:117-128]().
*   **Key Class:** `GetCodeTool`, `ListFunctionsTool`, `GetFunctionInfoTool`.
*   **For details, see [Function Analysis Tools](#3.2).**

### [Symbol & Rename Tools](#3.3)
Tools for managing the program's naming convention. This includes `rename_symbol` and `batch_rename`, supporting functions, data, and variables [README.md:151-170]().
*   **Key Class:** `RenameSymbolTool`, `RenameSymbolBatchTool`.
*   **For details, see [Symbol & Rename Tools](#3.3).**

### [Data Type & Structure Tools](#3.4)
Comprehensive tools for manipulating Ghidra's `DataTypeManager`. The `struct` tool is a major consolidated tool for creating and modifying C-style structures [README.md:174-180]().
*   **Key Class:** `StructTool`, `DeleteDataTypeTool`.
*   **For details, see [Data Type & Structure Tools](#3.4).**

### [Cross-Reference & Search Tools](#3.5)
Tools for navigating the relationships between code and data. Includes the consolidated `xrefs` tool and pattern-based searches like `search_strings` and `search_bytes` [README.md:169-173]().
*   **Key Class:** `XrefsTool`, `SearchStringsTool`.
*   **For details, see [Cross-Reference & Search Tools](#3.5).**

### [Annotation & Modification Tools](#3.6)
Tools for adding human-readable context to the database, such as `comments`, `bookmarks`, and high-level `class` modeling [README.md:162-168]().
*   **Key Class:** `CommentsTool`, `ClassTool`, `BookmarksTool`.
*   **For details, see [Annotation & Modification Tools](#3.6).**

### [Async Task Management Tools](#3.7)
Infrastructure tools that allow clients to manage the lifecycle of background operations initiated by `isLongRunning` tools [README.md:17]().
*   **Key Class:** `GetTaskStatusTool`, `CancelTaskTool`.
*   **For details, see [Async Task Management Tools](#3.7).**

## Consolidated Tool Design Pattern

To prevent "tool sprawl," many tools use a discriminator parameter. For example, the `struct` tool handles seven different operations by checking the `action` argument [README.md:174-180]().

**Consolidated Tool Mapping**
```mermaid
graph LR
    subgraph "McpTool: struct"
        ST["StructTool.execute()"]
        ST --> A1["action: 'create'"]
        ST --> A2["action: 'modify'"]
        ST --> A3["action: 'set_field'"]
        ST --> A4["action: 'rename_field'"]
    end

    subgraph "Ghidra API Entities"
        A1 --> G1["StructureDataType"]
        A2 --> G2["DataTypeManager.replaceDataType"]
        A3 --> G3["Structure.replace(index, ...)"]
    end
```
**Sources:** [README.md:174-180](), [DeleteDataTypeTool.java:115-118]().

**Sources:**
* `McpTool` interface definition: [src/main/java/ghidrassistmcp/McpTool.java:14-107]()
* Tool categorization and descriptions: [README.md:106-180]()
* Execution and backend logic: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:230-280]()
* Example destructive tool implementation: [src/main/java/ghidrassistmcp/tools/DeleteDataTypeTool.java:24-143]()

---

