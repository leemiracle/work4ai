<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssistMCP · page 5 Internal Subsystems · fetched 2026-11-16 -->

# Internal Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java](src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java)

</details>



The execution of MCP tools and the maintenance of the server state are supported by three primary internal subsystems. These components handle the lifecycle of long-running requests, the optimization of repetitive queries, and the graphical interface for user configuration and monitoring.

### Subsystem Interconnectivity

The `GhidrAssistMCPBackend` acts as the central coordinator for these subsystems. When a tool call is received, the backend interacts with the `McpCache` to check for existing results, dispatches execution to the `McpTaskManager` if asynchronous processing is required, and notifies the `GhidrAssistMCPProvider` to update the real-time log.

**Subsystem Relationship Diagram**
```mermaid
graph TD
    subgraph "GhidrAssistMCPBackend [Code Entity Space]"
        BE["GhidrAssistMCPBackend"]
    end

    subgraph "Internal Subsystems"
        Cache["McpCache (Caching)"]
        TM["McpTaskManager (Async Tasks)"]
        UI["GhidrAssistMCPProvider (UI)"]
    end

    BE -->| "check/put results" | Cache
    BE -->| "submit(McpTask)" | TM
    BE -->| "fireEvent(McpEvent)" | UI

    TM -->| "update status" | BE
    UI -->| "update configuration" | BE
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:73-99]()

---

### Result Caching (McpCache)

The `McpCache` provides a high-performance storage layer for tool execution results. It is designed to minimize redundant processing, especially for expensive operations like decompilation or cross-reference analysis.

- **Invalidation Strategy**: The cache utilizes Ghidra's program modification numbers to detect when a program has changed. If the modification count increases, cached entries for that specific program are considered stale.
- **Key Generation**: Cache keys are derived from a combination of the tool name, the provided arguments, and the specific program context.
- **Lifecycle**: Includes TTL (Time-To-Live) expiry and LRU (Least Recently Used) eviction to manage memory consumption.

For details, see [Result Caching (McpCache)](#5.1).

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:98-99](), [src/main/java/ghidrassistmcp/cache/McpCache.java:1-50]()

---

### Async Task Execution (McpTaskManager)

To prevent blocking the MCP server's HTTP transport threads during intensive analysis, the `McpTaskManager` handles asynchronous execution.

- **Task Lifecycle**: Managed via the `McpTask` class, which transitions through `PENDING`, `RUNNING`, `COMPLETED`, `FAILED`, and `CANCELLED` states.
- **Worker Pool**: Uses a dedicated thread pool to execute tools that are marked as `isLongRunning()`.
- **Retention**: Task results and metadata are retained for a configurable period (defaulting to 1 hour) to allow clients to poll for completion using `get_task_status`.

For details, see [Async Task Execution (McpTaskManager)](#5.2).

Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:87](), [src/main/java/ghidrassistmcp/tasks/McpTaskManager.java:1-40]()

---

### UI Provider (GhidrAssistMCPProvider)

The `GhidrAssistMCPProvider` is the primary Ghidra `ComponentProvider` that integrates the MCP server into the Ghidra GUI. It provides visibility into the system's internal state and allows for runtime adjustments.

- **Configuration Tab**: Allows users to toggle the server state, change ports, and enable/disable specific tools (e.g., disabling destructive tools like `rename_symbol`).
- **Log Tab**: Displays a real-time feed of MCP traffic, including tool calls, resource requests, and errors.
- **Thread Safety**: Ensures all UI updates are dispatched via `SwingUtilities.invokeLater` to maintain compatibility with Ghidra's Swing-based architecture.

For details, see [UI Provider (GhidrAssistMCPProvider)](#5.3).

**Subsystem to Code Mapping**
```mermaid
classDiagram
    class GhidrAssistMCPBackend {
        -McpCache cache
        -McpTaskManager taskManager
        +callTool(name, args)
    }
    class McpCache {
        -Map cacheMap
        +get(McpCacheKey)
        +put(McpCacheKey, result)
    }
    class McpTaskManager {
        -ExecutorService executor
        -Map tasks
        +submit(McpTask)
    }
    class GhidrAssistMCPProvider {
        -GhidrAssistMCPBackend backend
        +updateLog(McpEvent)
    }

    GhidrAssistMCPBackend *-- McpCache : manages
    GhidrAssistMCPBackend *-- McpTaskManager : manages
    GhidrAssistMCPBackend o-- GhidrAssistMCPProvider : reports to
```
Sources: [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:73-83]()

---

