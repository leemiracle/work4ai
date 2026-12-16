<!-- source: DeepWiki mcp.deepwiki.com · repo eyaltoledano/claude-task-master · page 6 VS Code Extension · fetched 2026-11-19 -->

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [apps/cli/CHANGELOG.md](apps/cli/CHANGELOG.md)
- [apps/docs/CHANGELOG.md](apps/docs/CHANGELOG.md)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/extension/CHANGELOG.md](apps/extension/CHANGELOG.md)
- [apps/extension/package.json](apps/extension/package.json)
- [apps/extension/src/components/TaskDetails/TaskMetadataSidebar.tsx](apps/extension/src/components/TaskDetails/TaskMetadataSidebar.tsx)
- [apps/extension/src/components/TaskDetailsView.tsx](apps/extension/src/components/TaskDetailsView.tsx)
- [apps/extension/src/services/webview-manager.ts](apps/extension/src/services/webview-manager.ts)
- [apps/mcp/CHANGELOG.md](apps/mcp/CHANGELOG.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/ai-sdk-provider-grok-cli/CHANGELOG.md](packages/ai-sdk-provider-grok-cli/CHANGELOG.md)
- [packages/build-config/CHANGELOG.md](packages/build-config/CHANGELOG.md)
- [packages/claude-code-plugin/CHANGELOG.md](packages/claude-code-plugin/CHANGELOG.md)
- [packages/claude-code-plugin/package.json](packages/claude-code-plugin/package.json)
- [packages/tm-core/CHANGELOG.md](packages/tm-core/CHANGELOG.md)

</details>



The TaskMaster VS Code Extension provides a visual Kanban board interface for managing TaskMaster tasks directly within VS Code. It communicates with the TaskMaster MCP server to provide real-time task visualization, drag-and-drop status updates, tag switching, and integration with Claude Code for AI-assisted task execution.

For information about the MCP server that powers this extension, see [MCP Server](#5). For details about command-line task management, see [CLI Reference](#4).

---

## Architecture Overview

The extension follows a three-layer architecture: the VS Code extension host, a React-based webview, and an MCP client that communicates with the TaskMaster MCP server.

### Extension Components

```mermaid
graph TB
    subgraph "VS Code Extension Host"
        ExtHost["Extension<br/>dist/extension.js"]
        MCPClient["MCP Client<br/>@modelcontextprotocol/sdk"]
        Config["Configuration Manager"]
        Commands["Command Handlers<br/>tm.showKanbanBoard<br/>tm.checkConnection<br/>tm.reconnect<br/>tm.openSettings"]
    end
    
    subgraph "Webview UI (React)"
        WebviewPanel["Webview Panel"]
        KanbanBoard["Kanban Board Component"]
        TaskCards["Task Card Components"]
        DnDKit["@dnd-kit/core<br/>Drag & Drop"]
        RadixUI["Radix UI Components"]
        ReactQuery["@tanstack/react-query<br/>Data Fetching"]
    end
    
    subgraph "MCP Server Process"
        MCPServer["MCP Server<br/>task-master-ai binary"]
        TaskStorage["Task Storage<br/>FileStorage or ApiStorage"]
    end
    
    subgraph "Task Data"
        TasksJSON["tasks.json"]
        SupabaseAPI["Supabase API"]
    end
    
    ExtHost --> Config
    ExtHost --> Commands
    ExtHost --> MCPClient
    ExtHost --> WebviewPanel
    
    WebviewPanel --> KanbanBoard
    KanbanBoard --> TaskCards
    KanbanBoard --> DnDKit
    KanbanBoard --> RadixUI
    KanbanBoard --> ReactQuery
    
    MCPClient -->|stdio/http| MCPServer
    
    MCPServer --> TaskStorage
    TaskStorage -->|Solo Mode| TasksJSON
    TaskStorage -->|Team Mode| SupabaseAPI
    
    WebviewPanel <-->|postMessage| ExtHost
    ReactQuery -->|via postMessage| MCPClient
```

**Sources:** [apps/extension/package.json:1-284]()

---

## Activation and Entry Points

The extension activates automatically when VS Code starts or when a workspace containing a `.taskmaster/` directory is opened.

### Activation Events

| Event | Description |
|-------|-------------|
| `onStartupFinished` | Activates after VS Code startup completes |
| `workspaceContains:.taskmaster/**` | Activates when workspace has TaskMaster configuration |

The extension's main entry point is `dist/extension.js`, which is built from TypeScript source files using esbuild.

**Sources:** [apps/extension/package.json:13-14]()

---

## MCP Client Connection

The extension uses the `@modelcontextprotocol/sdk` to establish a connection with the TaskMaster MCP server. The connection can be configured to use either a bundled server or a remote/custom server installation.

### Connection Configuration

```mermaid
graph TB
    ExtensionHost["Extension Host"]
    
    subgraph "Configuration (settings.json)"
        Command["taskmaster.mcp.command<br/>default: 'node'"]
        Args["taskmaster.mcp.args<br/>default: []"]
        CWD["taskmaster.mcp.cwd<br/>workspace root"]
        Env["taskmaster.mcp.env<br/>environment variables"]
    end
    
    subgraph "Connection Parameters"
        Timeout["taskmaster.mcp.timeout<br/>default: 30000ms"]
        MaxReconnect["taskmaster.mcp.maxReconnectAttempts<br/>default: 5"]
        Backoff["taskmaster.mcp.reconnectBackoffMs<br/>default: 1000ms"]
        MaxBackoff["taskmaster.mcp.maxBackoffMs<br/>default: 30000ms"]
        HealthCheck["taskmaster.mcp.healthCheckIntervalMs<br/>default: 15000ms"]
        RequestTimeout["taskmaster.mcp.requestTimeoutMs<br/>default: 300000ms"]
    end
    
    MCPClient["MCP Client<br/>StdioClientTransport"]
    MCPServer["MCP Server Process<br/>task-master-ai or custom"]
    
    Command --> MCPClient
    Args --> MCPClient
    CWD --> MCPClient
    Env --> MCPClient
    
    Timeout --> MCPClient
    MaxReconnect --> MCPClient
    Backoff --> MCPClient
    MaxBackoff --> MCPClient
    HealthCheck --> MCPClient
    RequestTimeout --> MCPClient
    
    ExtensionHost --> MCPClient
    MCPClient -->|stdio| MCPServer
```

### Connection Modes

**Bundled Server (Default):**
- `taskmaster.mcp.command`: `"node"`
- `taskmaster.mcp.args`: `[]` (uses bundled `dist/mcp-server.js`)

**Remote/NPX Server:**
- `taskmaster.mcp.command`: `"npx"`
- `taskmaster.mcp.args`: `["task-master-ai"]`

**Custom Installation:**
- `taskmaster.mcp.command`: `"node"`
- `taskmaster.mcp.args`: `["/path/to/custom/mcp-server.js"]`

**Sources:** [apps/extension/package.json:65-127]()

---

## Webview UI Architecture

The extension uses a VS Code webview to render an interactive React-based Kanban board. The webview communicates with the extension host via the `postMessage` API.

### UI Component Stack

```mermaid
graph TB
    subgraph "React Application"
        App["App Component"]
        QueryProvider["QueryClientProvider<br/>@tanstack/react-query"]
        KanbanView["Kanban Board View"]
        
        subgraph "Board Components"
            TagSelector["Tag Selector"]
            StatusColumns["Status Columns<br/>pending, in-progress<br/>blocked, done"]
            TaskCard["Task Card Component"]
        end
        
        subgraph "Task Details"
            TaskPanel["Task Details Panel"]
            SubtasksList["Subtasks List"]
            ComplexityBadge["Complexity Badge"]
            DependencyGraph["Dependency Indicators"]
            MetadataSidebar["TaskMetadataSidebar"]
        end
        
        subgraph "Drag & Drop"
            DndContext["DndContext<br/>@dnd-kit/core"]
            Draggable["Draggable Task Cards"]
            Droppable["Droppable Status Columns"]
        end
    end
    
    subgraph "UI Components"
        RadixDropdown["Radix Dropdown Menu"]
        RadixCollapsible["Radix Collapsible"]
        RadixScrollArea["Radix Scroll Area"]
        RadixLabel["Radix Label"]
        RadixSeparator["Radix Separator"]
    end
    
    subgraph "Styling"
        TailwindCSS["Tailwind CSS<br/>dist/index.css"]
        CVA["class-variance-authority"]
        CLSX["clsx & tailwind-merge"]
    end
    
    App --> QueryProvider
    QueryProvider --> KanbanView
    KanbanView --> TagSelector
    KanbanView --> StatusColumns
    StatusColumns --> TaskCard
    TaskCard --> TaskPanel
    TaskPanel --> SubtasksList
    TaskPanel --> ComplexityBadge
    TaskPanel --> DependencyGraph
    TaskPanel --> MetadataSidebar
    
    KanbanView --> DndContext
    DndContext --> Draggable
    DndContext --> Droppable
    
    TaskCard --> RadixDropdown
    TaskPanel --> RadixCollapsible
    KanbanView --> RadixScrollArea
    TaskCard --> RadixLabel
    TaskPanel --> RadixSeparator
    
    App --> TailwindCSS
    TaskCard --> CVA
    TaskCard --> CLSX
```

**Sources:** [apps/extension/package.json:242-275](), [apps/extension/src/components/TaskDetails/TaskMetadataSidebar.tsx:1-50]()

---

## Configuration Settings

The extension exposes comprehensive configuration settings organized into four categories: MCP connection, UI preferences, performance tuning, and debugging.

### Configuration Schema

| Category | Setting | Type | Default | Description |
|----------|---------|------|---------|-------------|
| **MCP Connection** | `taskmaster.mcp.command` | string | `"node"` | Command to execute MCP server |
| | `taskmaster.mcp.args` | array | `[]` | Arguments for MCP server |
| | `taskmaster.mcp.cwd` | string | workspace root | Working directory for server |
| | `taskmaster.mcp.env` | object | `{}` | Environment variables |
| | `taskmaster.mcp.timeout` | number | `30000` | Connection timeout (ms) |
| | `taskmaster.mcp.maxReconnectAttempts` | number | `5` | Max reconnection attempts |
| | `taskmaster.mcp.reconnectBackoffMs` | number | `1000` | Initial backoff delay (ms) |
| | `taskmaster.mcp.maxBackoffMs` | number | `30000` | Max backoff delay (ms) |
| | `taskmaster.mcp.healthCheckIntervalMs` | number | `15000` | Health check interval (ms) |
| | `taskmaster.mcp.requestTimeoutMs` | number | `300000` | Request timeout (5 min) |
| **UI Settings** | `taskmaster.ui.autoRefresh` | boolean | `true` | Auto-refresh tasks |
| | `taskmaster.ui.refreshIntervalMs` | number | `10000` | Refresh interval (ms) |
| | `taskmaster.ui.theme` | enum | `"auto"` | Theme: auto/light/dark |
| | `taskmaster.ui.showCompletedTasks` | boolean | `true` | Show completed tasks |
| | `taskmaster.ui.taskDisplayLimit` | number | `100` | Max tasks to display |
| | `taskmaster.ui.showPriority` | boolean | `true` | Show priority indicators |
| | `taskmaster.ui.showTaskIds` | boolean | `true` | Show task IDs |
| **Performance** | `taskmaster.performance.maxConcurrentRequests` | number | `5` | Max concurrent MCP requests |
| | `taskmaster.performance.requestTimeoutMs` | number | `30000` | Request timeout (ms) |
| | `taskmaster.performance.cacheTasksMs` | number | `5000` | Task cache duration (ms) |
| | `taskmaster.performance.lazyLoadThreshold` | number | `50` | Lazy loading threshold |
| **Debug** | `taskmaster.debug.enableLogging` | boolean | `true` | Enable debug logging |
| | `taskmaster.debug.logLevel` | enum | `"info"` | Log level: error/warn/info/debug |
| | `taskmaster.debug.enableConnectionMetrics` | boolean | `true` | Enable connection metrics |
| | `taskmaster.debug.saveEventLogs` | boolean | `false` | Save event logs to files |
| | `taskmaster.debug.maxEventLogSize` | number | `1000` | Max events in memory |

For details on optimizing these values, see [Extension Configuration](#6.2).

**Sources:** [apps/extension/package.json:62-224]()

---

## Commands and Views

The extension contributes commands to the VS Code command palette and a custom view to the activity bar.

### Activity Bar View

```mermaid
graph LR
    ActivityBar["VS Code Activity Bar"]
    TMContainer["TaskMaster Container<br/>id: taskmaster"]
    WelcomeView["Welcome View<br/>id: taskmaster.welcome<br/>type: webview"]
    
    ActivityBar --> TMContainer
    TMContainer --> WelcomeView
    
    ShowBoardBtn["Show Board Button<br/>$(checklist) icon"]
    
    WelcomeView --> ShowBoardBtn
```

The extension adds a TaskMaster icon to the VS Code activity bar. Clicking it opens the `taskmaster.welcome` webview, which displays the Kanban board.

**Sources:** [apps/extension/package.json:16-32]()

### Available Commands

| Command ID | Title | Description |
|------------|-------|-------------|
| `tm.showKanbanBoard` | TaskMaster: Show Board | Opens the Kanban board view |
| `tm.checkConnection` | TaskMaster: Check Connection | Verifies MCP server connection |
| `tm.reconnect` | TaskMaster: Reconnect | Manually reconnects to MCP server |
| `tm.openSettings` | TaskMaster: Open Settings | Opens TaskMaster settings |

**Sources:** [apps/extension/package.json:34-51]()

---

## Task Operations

The extension communicates with the MCP server to perform task operations. All operations flow through the MCP client and are handled by the server's MCP tools.

### Core Task Operations

- **Fetching Tasks:** Uses `get_tasks` to retrieve tasks for the current tag.
- **Updating Status:** Uses `update_task` with the `status` parameter, triggered by drag-and-drop.
- **Metadata Management:** Tasks now support a `metadata` field for storing custom JSON data (e.g., GitHub issue IDs), which is preserved during AI operations.
- **Subtask Management:** Detailed view allows updating subtasks via `update_subtask`.

For a full list of UI capabilities, see [Extension Features](#6.1).

**Sources:** [CHANGELOG.md:24-38](), [apps/extension/src/components/TaskDetailsView.tsx:1-100]()

---

## Claude Code Integration

The extension provides a "Start Task" button that integrates with Claude Code for AI-assisted task implementation.

### Start Task Flow

```mermaid
sequenceDiagram
    participant User
    participant TaskPanel as Task Detail Panel
    participant ExtHost as Extension Host
    participant Terminal as VS Code Terminal
    participant ClaudeCode as Claude Code CLI
    
    User->>TaskPanel: Click "Start Task" button
    TaskPanel->>ExtHost: Send startTask message
    ExtHost->>ExtHost: Create terminal
    ExtHost->>Terminal: terminal.show()
    ExtHost->>Terminal: terminal.sendText(claude -p ...)
    Terminal->>ClaudeCode: Execute claude -p [task details]
    ClaudeCode->>ClaudeCode: Load task context
    ClaudeCode->>ClaudeCode: Start interactive session
    ClaudeCode-->>User: Ready to implement task
```

**Features:**
- Seamless transition from viewing tasks to implementation.
- Automatically opens a VS Code terminal and executes `claude -p` with task context.
- Includes a "Start Build" button in the task properties panel for triggering project builds.

**Sources:** [apps/extension/CHANGELOG.md:77-82]()

---

## Performance Optimizations

The extension implements several performance optimizations for handling large task lists.

| Feature | Configuration | Description |
|---------|---------------|-------------|
| **Request Concurrency** | `taskmaster.performance.maxConcurrentRequests` | Limits simultaneous MCP requests (default: 5) |
| **Task Caching** | `taskmaster.performance.cacheTasksMs` | Cache task data to reduce server calls (default: 5s) |
| **Lazy Loading** | `taskmaster.performance.lazyLoadThreshold` | Enables virtualization above threshold (default: 50 tasks) |

**Sources:** [apps/extension/package.json:168-195]()

---

## Build System

The extension uses `esbuild` for bundling JavaScript and Tailwind CSS for styling.

| Script | Command | Description |
|--------|---------|-------------|
| `build` | `npm run build:js && npm run build:css` | Full production build |
| `watch` | `npm run watch:js & npm run watch:css` | Watch mode for development |
| `typecheck` | `tsc --noEmit` | Type checking without emit |

**Sources:** [apps/extension/package.json:227-240]()

---

