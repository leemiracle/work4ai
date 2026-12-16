<!-- source: DeepWiki mcp.deepwiki.com · repo eyaltoledano/claude-task-master · page 4 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/src/commands/list.command.spec.ts](apps/cli/src/commands/list.command.spec.ts)
- [apps/cli/src/commands/list.command.ts](apps/cli/src/commands/list.command.ts)
- [apps/cli/src/commands/tags.command.ts](apps/cli/src/commands/tags.command.ts)
- [apps/cli/src/ui/display/tables.ts](apps/cli/src/ui/display/tables.ts)
- [apps/cli/tests/integration/commands/loop.command.test.ts](apps/cli/tests/integration/commands/loop.command.test.ts)
- [apps/cli/tests/unit/commands/show.command.spec.ts](apps/cli/tests/unit/commands/show.command.spec.ts)
- [bin/task-master.js](bin/task-master.js)
- [mcp-server/src/core/task-master-core.js](mcp-server/src/core/task-master-core.js)
- [mcp-server/src/tools/index.js](mcp-server/src/tools/index.js)
- [scripts/modules/commands.js](scripts/modules/commands.js)
- [scripts/modules/task-manager.js](scripts/modules/task-manager.js)
- [scripts/modules/ui.js](scripts/modules/ui.js)

</details>



This page provides a complete reference for the Task Master command-line interface (`task-master` or `tm`). It documents all available commands, their options, arguments, and usage patterns. For information about the MCP Server interface (recommended for AI agent integration), see [MCP Server](#5). For VS Code extension usage, see [VS Code Extension](#6).

The CLI is implemented across several modules, with the primary entry point in `bin/task-master.js` [bin/task-master.js:1-28]() calling the main execution logic in `scripts/modules/commands.js` [scripts/modules/commands.js:1-240]().

## CLI Architecture

The Task Master CLI follows a layered architecture where presentation logic is separated from business logic. Modern commands are being migrated to TypeScript in `apps/cli/src/commands/`, while legacy commands reside in `scripts/modules/`.

Title: CLI Architecture and Entity Mapping
```mermaid
graph TB
    subgraph "CLI Presentation Layer"
        Bin["bin/task-master.js<br/>(Entry Point)"]
        CmdJS["scripts/modules/commands.js<br/>(Command Router)"]
        
        subgraph "Modern TS Commands"
            ListCmd["ListTasksCommand<br/>apps/cli/src/commands/list.command.ts"]
            ShowCmd["ShowCommand<br/>apps/cli/src/commands/show.command.ts"]
            TagsCmd["TagsCommand<br/>apps/cli/src/commands/tags.command.ts"]
        end
        
        subgraph "Legacy JS Commands"
            ParsePRD["parsePRD()<br/>scripts/modules/task-manager.js"]
            Expand["expandTask()<br/>scripts/modules/task-manager.js"]
            Research["performResearch()<br/>scripts/modules/task-manager.js"]
        end
    end
    
    subgraph "Core Logic Space"
        TmCore["TmCore Instance<br/>@tm/core"]
        TaskMgr["task-manager.js<br/>(Task Operations)"]
        DepMgr["dependency-manager.js<br/>(Graph Logic)"]
    end
    
    subgraph "Data Entity Space"
        TaskFile["tasks.json<br/>(Local Storage)"]
        StateFile["state.json<br/>(Active Tag)"]
        APIStorage["API Storage<br/>(Hamster/Supabase)"]
    end
    
    Bin --> CmdJS
    CmdJS --> ListCmd
    CmdJS --> ShowCmd
    CmdJS --> TagsCmd
    CmdJS --> ParsePRD
    
    ListCmd --> TmCore
    ParsePRD --> TaskMgr
    TaskMgr --> TaskFile
    TaskMgr --> APIStorage
    TagsCmd --> StateFile
```

**Sources:** [bin/task-master.js:24-27](), [scripts/modules/commands.js:1-100](), [apps/cli/src/commands/list.command.ts:84-149](), [scripts/modules/task-manager.js:1-65]()

## Command Execution Flow

All commands follow a consistent execution pattern with initialization, validation, and storage detection.

Title: CLI Command Execution Lifecycle
```mermaid
sequenceDiagram
    participant User
    participant CLI as commands.js
    participant Core as TmCore (@tm/core)
    participant Storage as StorageFactory
    participant Provider as AIProvider

    User->>CLI: tm <command> --options
    CLI->>Core: createTmCore(projectPath)
    Core->>Storage: detectStorageType()
    Storage-->>Core: returns 'file' or 'api'
    
    Note over CLI,Core: Validation Phase
    
    alt is AI-Powered Command
        CLI->>Provider: requestAIInference()
        Provider-->>CLI: returns structured JSON
    end
    
    CLI->>Core: persistChanges()
    Core->>Storage: writeData()
    Storage-->>User: Display Formatted Output (Table/JSON)
```

**Sources:** [scripts/modules/commands.js:14-46](), [apps/cli/src/commands/list.command.ts:154-184](), [mcp-server/src/core/task-master-core.js:46-80]()

## Global Options and Patterns

### Common Options

The following options are generally available across commands:

| Option | Description | Default |
|--------|-------------|---------|
| `--tag <tag>` | Specify tag/brief context [apps/cli/src/commands/list.command.ts:102]() | Active tag |
| `--format <format>` | Output format: `text`, `json`, `compact` [apps/cli/src/commands/list.command.ts:105-108]() | `text` |
| `--json` | Shorthand for `--format json` [apps/cli/src/commands/list.command.ts:109]() | `false` |
| `--project <path>` | Project root directory (auto-detected) [apps/cli/src/commands/list.command.ts:117-120]() | Current Dir |
| `--silent` | Suppress output for programmatic usage [apps/cli/src/commands/list.command.ts:115-116]() | `false` |

### Storage and Tag Context

The system resolves context based on whether it's in "Solo" (file) or "Team" (API) mode.
*   **File Storage:** Uses `.taskmaster/state.json` to track the active tag [scripts/modules/ui.js:119-123]().
*   **API Storage:** Uses `AuthManager` context to track the active Hamster brief [scripts/modules/ui.js:87-98]().

## Command Reference by Category

### 4.1 Project Initialization Commands
Commands for setting up new Task Master projects and configuring AI models.

*   `init`: Initializes the `.taskmaster` directory and configuration [scripts/init.js:1-158]().
*   `models`: Manages AI provider configuration. Supports `--setup` for interactive wizards and `--set-main` to define the primary LLM [scripts/modules/task-manager/models.js:50-55]().

For details, see [Project Initialization Commands](#4.1).

### 4.2 Task Viewing Commands
Commands for inspecting the task list and individual task details.

*   `list` (alias `ls`): Displays tasks with filtering options like `--ready` (dependencies satisfied) or `--blocking` [apps/cli/src/commands/list.command.ts:88-130]().
*   `show`: Displays detailed metadata for a specific task ID [apps/cli/tests/unit/commands/show.command.spec.ts:38-40]().
*   `next`: Recommends the most logical next task based on priority and dependency status [scripts/modules/task-manager.js:12]().

For details, see [Task Viewing Commands](#4.2).

### 4.3 Task Modification Commands
Direct manipulation of the task graph.

*   `add-task`: Adds a new top-level task [scripts/modules/task-manager.js:7]().
*   `update-task`: Modifies title, description, or priority of an existing task [scripts/modules/task-manager.js:31]().
*   `set-status`: Changes the state (e.g., `pending` to `in-progress`) [scripts/modules/task-manager.js:27]().
*   `move-task`: Moves tasks between different tags or briefs [scripts/modules/task-manager.js:16]().

For details, see [Task Modification Commands](#4.3).

### 4.4 AI-Powered Commands
Commands that utilize LLMs to generate or transform content.

*   `parse-prd`: Transforms a Product Requirement Document into a structured task list [scripts/modules/task-manager.js:17]().
*   `expand`: Automatically generates subtasks for a complex task [scripts/modules/task-manager.js:11]().
*   `analyze-complexity`: Scores tasks based on difficulty and provides expansion hints [scripts/modules/task-manager.js:8]().
*   `research`: Performs web-enabled research to provide technical context for tasks [scripts/modules/task-manager.js:20]().

For details, see [AI-Powered Commands](#4.4).

### 4.5 Tag Management Commands
Organization and context switching.

*   `tags list`: Lists all available tags and their task counts [apps/cli/src/commands/tags.command.ts:103-120]().
*   `tags use`: Switches the active context to the specified tag [apps/cli/src/commands/tags.command.ts:151-168]().
*   `tags add`: Creates a new context, optionally copying from an existing one [apps/cli/src/commands/tags.command.ts:125-146]().

For details, see [Tag Management Commands](#4.5).

### 4.6 Authentication and Context Commands
Used for Team Mode and Hamster integration.

*   `auth login`: Authenticates with the Hamster cloud platform [scripts/modules/commands.js:73]().
*   `context brief`: Selects the active project brief in API mode [scripts/modules/commands.js:164-192]().
*   `export`: Pushes local tasks to a cloud brief or exports to other formats [apps/cli/src/commands/export.command.ts]().

For details, see [Authentication and Context Commands](#4.6).

### 4.8 Loop Command
Automated execution of tasks using AI agents.

*   `loop`: Runs a continuous cycle of task execution using `claude-code`.
*   Supports `--iterations` to limit the run, `--sandbox` for safe execution, and `--tag` to focus on specific feature sets [apps/cli/tests/integration/commands/loop.command.test.ts:126-170]().

For details, see [Loop Command](#4.8).

### 4.9 Rules and IDE Setup Commands
Integrates Task Master with developer environments.

*   `rules`: Configures IDE-specific instructions (e.g., `.cursorrules`) based on the current project context [scripts/modules/commands.js:136-157]().

For details, see [Rules and IDE Setup Commands](#4.9).

## Output Formats

The CLI provides two primary ways to view data:

1.  **Table View:** Uses `cli-table3` to render a responsive terminal table [apps/cli/src/ui/display/tables.ts:110-115](). It dynamically calculates column widths based on the terminal size [apps/cli/src/ui/display/tables.ts:62-73]().
2.  **JSON View:** Provides raw data for integration with other tools. Enabled via the `--json` flag [apps/cli/tests/unit/commands/show.command.spec.ts:72-96]().

**Sources:** [apps/cli/src/ui/display/tables.ts:1-221](), [apps/cli/tests/unit/commands/list.command.spec.ts:77-100]()

---

