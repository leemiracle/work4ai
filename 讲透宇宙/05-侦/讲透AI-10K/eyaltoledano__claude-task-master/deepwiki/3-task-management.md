<!-- source: DeepWiki mcp.deepwiki.com · repo eyaltoledano/claude-task-master · page 3 Task Management · fetched 2026-11-19 -->

# Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/capabilities/task-structure.mdx](apps/docs/capabilities/task-structure.mdx)
- [apps/mcp/src/shared/utils.ts](apps/mcp/src/shared/utils.ts)
- [bin/task-master.js](bin/task-master.js)
- [mcp-server/src/core/task-master-core.js](mcp-server/src/core/task-master-core.js)
- [mcp-server/src/tools/index.js](mcp-server/src/tools/index.js)
- [packages/tm-bridge/src/update-bridge.ts](packages/tm-bridge/src/update-bridge.ts)
- [packages/tm-core/src/common/types/index.ts](packages/tm-core/src/common/types/index.ts)
- [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts](packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts)
- [packages/tm-core/src/modules/tasks/entities/task.entity.spec.ts](packages/tm-core/src/modules/tasks/entities/task.entity.spec.ts)
- [packages/tm-core/tests/integration/storage/task-metadata-extraction.test.ts](packages/tm-core/tests/integration/storage/task-metadata-extraction.test.ts)
- [scripts/modules/commands.js](scripts/modules/commands.js)
- [scripts/modules/task-manager.js](scripts/modules/task-manager.js)
- [scripts/modules/ui.js](scripts/modules/ui.js)

</details>



Task Master provides a comprehensive task management system for breaking down, tracking, and executing development work. Tasks are stored either locally in `.taskmaster/tasks.json` (Solo mode) or in Supabase (Team mode via Hamster). The system exposes task operations through three primary interfaces: CLI commands (`task-master`), MCP tools (for AI agents), and the VS Code extension.

The task management layer is implemented in [scripts/modules/task-manager.js]() and consists of core functions like `addTask`, `updateTaskById`, `expandTask`, and `analyzeTaskComplexity`. These functions are exposed through:

- **CLI**: [scripts/modules/commands.js]() registers commands that call task manager functions. [bin/task-master.js:24-27]()
- **MCP**: [mcp-server/src/core/task-master-core.js]() exports direct function wrappers that adapt task manager functions for the Model Context Protocol. [mcp-server/src/core/task-master-core.js:46-80]()
- **Bridge**: `@tm/bridge` package provides transparent storage abstraction, routing to file or API storage based on authentication state. [packages/tm-bridge/src/update-bridge.ts:43-69]()

This page provides an overview of the task management architecture. For detailed information on specific topics, see:

- [Task Structure and Tagged Lists](#3.1) — Task data model, tagged list system, and `state.json`.
- [Task Operations](#3.2) — CRUD operations (add, update, remove, set-status).
- [PRD Parsing](#3.3) — Generating tasks from Product Requirement Documents using AI.
- [Task Expansion and Subtasks](#3.4) — Breaking tasks into subtasks with AI assistance.
- [Complexity Analysis](#3.5) — Scoring task complexity and generating expansion recommendations.
- [Dependency Management](#3.6) — Task dependencies, validation, and automatic fixing.
- [Loop System](#3.7) — Automated task execution workflows and presets.
- [Hamster Integration](#3.8) — Team collaboration via Hamster cloud platform.
- [Autopilot and TDD Workflow](#3.9) — AI agent orchestration and TDD phases.

## Core Architecture

The task management system is organized into entry points, core operations, and storage/services.

### Component Architecture

**Task Management System Layers**

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["runCLI()<br/>commands.js"]
        MCPServer["FastMCP Server<br/>mcp-server/src/index.js"]
    end
    
    subgraph "Command Registration"
        CLICommands["CLI Commands<br/>parse-prd, add-task, update-task, expand, etc."]
        MCPTools["MCP Tools<br/>registerTaskMasterTools()"]
        DirectFunctions["Direct Functions<br/>updateTaskByIdDirect, addTaskDirect, etc."]
    end
    
    subgraph "Core Task Manager"
        AddTask["addTask()<br/>add-task.js"]
        UpdateTaskById["updateTaskById()<br/>update-task-by-id.js"]
        UpdateTasks["updateTasks()<br/>update-tasks.js"]
        UpdateSubtaskById["updateSubtaskById()<br/>update-subtask-by-id.js"]
        ExpandTask["expandTask()<br/>expand-task.js"]
        AnalyzeComplexity["analyzeTaskComplexity()<br/>analyze-task-complexity.js"]
        ParsePRD["parsePRD()<br/>parse-prd/index.js"]
    end
    
    subgraph "Storage Bridge"
        TryUpdateRemote["tryUpdateViaRemote()<br/>@tm/bridge"]
        FileOps["FileOperations<br/>@tm/core"]
    end
    
    subgraph "Storage Backends"
        TasksFile[".taskmaster/tasks.json<br/>FileStorage"]
        SupabaseAPI["Supabase API<br/>Remote Storage"]
    end
    
    CLI --> CLICommands
    MCPServer --> MCPTools
    CLICommands --> AddTask
    CLICommands --> UpdateTaskById
    MCPTools --> DirectFunctions
    DirectFunctions --> AddTask
    DirectFunctions --> UpdateTaskById
    
    AddTask --> TryUpdateRemote
    UpdateTaskById --> TryUpdateRemote
    
    TryUpdateRemote -->|"Authenticated"| SupabaseAPI
    TryUpdateRemote -->|"Local"| FileOps
    
    FileOps --> TasksFile
```

**Sources:**
- [scripts/modules/commands.js:25-64]()
- [mcp-server/src/core/task-master-core.js:83-117]()
- [scripts/modules/task-manager.js:37-65]()
- [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:33-44]()

### Core Task Manager Functions

The task manager exports core functions from [scripts/modules/task-manager.js]():

| Function | Implementation File | Purpose |
| :--- | :--- | :--- |
| `parsePRD` | `parse-prd/index.js` | Generate tasks from Product Requirement Document |
| `addTask` | `add-task.js` | Create new task with AI or manual data |
| `updateTaskById` | `update-task-by-id.js` | Update single task by ID |
| `updateTasks` | `update-tasks.js` | Bulk update tasks from starting ID |
| `updateSubtaskById` | `update-subtask-by-id.js` | Append information to subtask |
| `expandTask` | `expand-task.js` | Break task into subtasks |
| `analyzeTaskComplexity` | `analyze-task-complexity.js` | Score complexity and recommend expansion |
| `setTaskStatus` | `set-task-status.js` | Update task status (pending/in-progress/done) |
| `removeTask` | `remove-task.js` | Delete task or subtask |
| `moveTask` | `move-task.js` | Move tasks between tags or lists |

**Sources:**
- [scripts/modules/task-manager.js:37-65]()
- [scripts/modules/commands.js:25-46]()

## Dual Execution Model

Task operations are accessible through both CLI (for human developers) and MCP (for AI agents), with both interfaces converging at the same core functions.

### CLI vs MCP Execution Flow

**CLI and MCP Paths to Core Functions**

```mermaid
graph TB
    subgraph "CLI Path"
        CLIUser["Developer runs CLI"]
        CLICommand["runCLI()<br/>commands.js"]
        CLIContext["initTaskMaster()"]
    end
    
    subgraph "MCP Path"
        MCPAgent["AI Agent calls tool"]
        MCPTool["registerTaskMasterTools()<br/>tools/index.js"]
        DirectFunc["updateTaskByIdDirect()<br/>task-master-core.js"]
    end
    
    subgraph "Shared Core"
        UpdateTaskById["updateTaskById()<br/>task-manager.js"]
        Bridge["tryUpdateViaRemote()<br/>@tm/bridge"]
        Storage["FileStorage / API"]
    end
    
    CLIUser --> CLICommand
    CLICommand --> CLIContext
    CLIContext --> UpdateTaskById
    
    MCPAgent --> MCPTool
    MCPTool --> DirectFunc
    DirectFunc --> UpdateTaskById
    
    UpdateTaskById --> Bridge
    Bridge --> Storage
```

**Sources:**
- [bin/task-master.js:24-27]()
- [mcp-server/src/tools/index.js:40-185]()
- [mcp-server/src/core/task-master-core.js:46-80]()

## Storage Abstraction

Task data is persisted through a dual-storage architecture that transparently handles file-based (Solo mode) and API-based (Team mode) storage via a bridge layer.

### Storage Bridge Pattern

The bridge layer in `@tm/bridge` checks authentication state and routes operations to the appropriate backend. For example, `tryUpdateViaRemote` delegates to Hamster if API storage is detected. [packages/tm-bridge/src/update-bridge.ts:43-69]()

### File Storage Format

Local file storage is managed by the `FileStorage` class in `@tm/core`. It uses `FileOperations`, `FormatHandler`, and `PathResolver` to maintain a `tasks.json` file. [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:33-44]()

**Task Fields in `tasks.json`:**
Tasks follow a specific schema designed for both human readability and AI context. [apps/docs/capabilities/task-structure.mdx:7-22]()

| Field | Description | Example |
| :--- | :--- | :--- |
| `id` | Unique identifier (numeric or alphanumeric) | `1` or `HAM-1` |
| `title` | Brief descriptive title | `"Initialize Repo"` |
| `status` | Current state | `"pending"`, `"done"`, `"in-progress"` |
| `dependencies`| Prerequisite task IDs | `["1", "2"]` |
| `metadata` | User-defined custom data | `{"githubIssue": 42}` |

**Sources:**
- [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:124-155]()
- [apps/docs/capabilities/task-structure.mdx:7-22]()
- [packages/tm-core/src/common/types/index.ts:131-166]()

## AI-Powered Workflows

Task Master integrates AI directly into the management lifecycle to reduce manual overhead.

### Key AI Features

- **PRD Parsing**: Uses `parsePRD` to transform requirements into a structured task list. [scripts/modules/task-manager.js:38]()
- **Task Expansion**: The `expandTask` function generates subtasks based on implementation details. [scripts/modules/task-manager.js:45]()
- **Complexity Analysis**: `analyzeTaskComplexity` scores tasks (1-10) and recommends subtask counts. [scripts/modules/task-manager.js:52]()
- **Research Mode**: Leverages web-enabled models for fresh information during updates or research tasks. [scripts/modules/task-manager.js:61]()

**Sources:**
- [scripts/modules/task-manager.js:37-65]()
- [apps/docs/capabilities/task-structure.mdx:197-212]()

## Status Management

Tasks follow a defined lifecycle with status values defined in `@tm/core`. [packages/tm-core/src/common/types/index.ts:20-28]()

- **Pending**: Initial state.
- **In-Progress**: Active development.
- **Blocked**: Waiting on dependencies. [scripts/modules/dependency-manager.js]()
- **Done / Completed**: Task is finished.
- **Review**: Awaiting verification.

**Sources:**
- [packages/tm-core/src/common/types/index.ts:20-28]()
- [scripts/modules/ui.js:20]()

---

**Sources:**
- [scripts/modules/commands.js]()
- [scripts/modules/task-manager.js]()
- [mcp-server/src/core/task-master-core.js]()
- [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts]()
- [apps/docs/capabilities/task-structure.mdx]()
- [packages/tm-bridge/src/update-bridge.ts]()

---

