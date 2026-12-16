<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · page 6 Commands and Tools Reference · fetched 2026-11-19 -->

# Commands and Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developers/development/npm.md](docs/developers/development/npm.md)
- [docs/developers/tools/_meta.ts](docs/developers/tools/_meta.ts)
- [docs/developers/tools/introduction.md](docs/developers/tools/introduction.md)
- [docs/developers/tools/monitor.md](docs/developers/tools/monitor.md)
- [docs/users/features/_meta.ts](docs/users/features/_meta.ts)
- [docs/users/features/arena.md](docs/users/features/arena.md)
- [docs/users/features/commands.md](docs/users/features/commands.md)
- [packages/core/src/core/monitor-startup-errors.test.ts](packages/core/src/core/monitor-startup-errors.test.ts)
- [packages/core/src/tools/monitor.runtime.test.ts](packages/core/src/tools/monitor.runtime.test.ts)

</details>



This section serves as the reference hub for all user-facing commands and agent-invocable tools in `qwen-code`. It covers two distinct interaction pathways:
1. **User-issued commands** — Actions typed directly into the terminal session by the human operator, including slash commands (`/help`, `/auth`, etc.), `@`-path file references, and shell mode invocations.
2. **Agent-invocable tools** — Functions called autonomously by the LLM during task execution, including file system manipulators, the terminal shell runner, web search, memory services, and external MCP tools.

This page provides a high-level architectural overview and orientation. Detailed reference material is maintained in the following child pages:
- For complete slash command syntax and configuration details, see [Slash Command Reference](#6.1).
- For `@` file reference syntax, path resolution rules, and ignore filters, see [At Commands and File References](#6.2).
- For shell integration usage, background execution, working directories, and safety allowlists, see [Shell Integration](#6.3).
- For built-in agent tools (`edit`, `write_file`, `read_file`, `monitor`, etc.), see [Core Tools Reference](#6.4).
- For MCP server integration and extension-provided commands, see [MCP Tools and Extension Commands](#6.5).

---

## Command and Tool Taxonomy

The system bridges user input and agent intent to concrete code entities across the CLI and core packages. The following diagram illustrates how user-facing entry points map to their underlying code implementations.

**Diagram: Command and Tool Entry Points**

```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        slash["Slash Commands\n/help, /auth, /model"]
        at["@ File References\n@./path/to/file"]
        shellmode["Shell Mode\n! prefix or shell toggle"]
        prompt["Natural Language Prompt\n(free text)"]
    end

    subgraph "Code Entity Space (packages/cli)"
        scp["useSlashCommandProcessor\n(packages/cli/src/ui/hooks/slashCommandProcessor.ts)"]
        cs["CommandService\n(packages/cli/src/services/CommandService.ts)"]
        bil["BuiltinCommandLoader\n(packages/cli/src/services/BuiltinCommandLoader.ts)"]
    end

    subgraph "Code Entity Space (packages/core)"
        tr["ToolRegistry\n(packages/core/src/tools/tool-registry.ts)"]
        sched["CoreToolScheduler\n(packages/core/src/core/coreToolScheduler.ts)"]
    end

    subgraph "Built-in Tools (packages/core/src/tools/)"
        edit["EditTool"]
        write["WriteFileTool"]
        read["ReadFileTool / ReadManyFilesTool"]
        glob["GlobTool"]
        grep["GrepTool"]
        shell["ShellTool"]
        monitor["MonitorTool"]
    end

    subgraph "External Tool Sources"
        mcp["DiscoveredMCPTool\n(McpClientManager)"]
        ext["Extension Commands\n(ICommandLoader)"]
    end

    slash --> scp
    scp --> cs
    cs --> bil
    prompt --> tr
    tr --> sched
    cs --> ext
    bil --> ext
    sched --> edit
    sched --> write
    sched --> read
    sched --> glob
    sched --> grep
    sched --> shell
    sched --> monitor
    sched --> mcp
```

Sources: [packages/cli/src/ui/hooks/slashCommandProcessor.ts:213-230](), [packages/cli/src/services/CommandService.ts:25-54](), [packages/cli/src/services/BuiltinCommandLoader.ts:86-110](), [packages/cli/src/ui/commands/types.ts:32-119]()

---

## Interaction Models

`qwen-code` distinguishes between user-driven session configuration and LLM-driven execution. Commands are managed via command loaders and services, while tools are centralized in the tool registry.

| Model | Initiated by | Examples | Routing Entity |
| :--- | :--- | :--- | :--- |
| **User Commands** | The human user | `/clear`, `/model`, `/auth` | `useSlashCommandProcessor`, `CommandService` |
| **Agent Tool Calls** | The LLM (Agent) | `edit`, `read_file`, `monitor` | `CoreToolScheduler` via `ToolRegistry` |

User commands allow direct control of session state, while agent tool calls execute filesystem or environment actions. For detailed syntax and usage, see [Slash Command Reference](#6.1) and [Core Tools Reference](#6.4).

Sources: [packages/cli/src/services/CommandService.ts:25-54](), [packages/cli/src/services/BuiltinCommandLoader.ts:86-110]()

---

## Slash Commands Summary

Slash commands execute locally without invoking the LLM. They are loaded via implementations of `ICommandLoader` and processed through `CommandService` [packages/cli/src/services/CommandService.ts:25-54](). 

| Command | Description |
| :--- | :--- |
| `/help` | List available commands and descriptions |
| `/auth` | Open model provider authentication dialog |
| `/model` | Switch active LLM provider and model |
| `/clear` | Clear conversation history and reset session |
| `/compress` | Trigger chat history summarization |
| `/stats` | Display token usage and session metrics |
| `/ide` | Manage IDE companion connection status |
| `/mcp` | List or refresh MCP server connections |
| `/quit` | Exit the session |

For complete documentation on every slash command (`/init`, `/summary`, `/restore`, `/diff`, `/theme`, `/language`, `/insight`, `/btw`, etc.), consult [Slash Command Reference](#6.1).

Sources: [packages/cli/src/services/BuiltinCommandLoader.ts:110-165](), [packages/cli/src/ui/hooks/slashCommandProcessor.ts:213-230](), [docs/users/features/commands.md:13-35]()

---

## At Commands and File References

The `@` prefix allows users to explicitly inject file or directory context into prompts. Path tokens of the form `@<path>` are parsed and resolved relative to the workspace root before prompt transmission.

- **Workspace Boundaries**: Paths are validated against active workspace roots.
- **Ignore Rules**: Automatically filters files matching `.gitignore` and `.qwenignore`.
- **Recursion**: Directory references expand recursively up to safety limits.

For details on parsing (`handleAtCommand`) and injection workflows, see [At Commands and File References](#6.2).

Sources: [docs/users/features/commands.md:10-10]()

---

## Core Agent Tools Summary

Built-in tools implement the `DeclarativeTool` and `ToolInvocation` interfaces and register with the `ToolRegistry`. The mapping from model intent and prompt execution to concrete tool classes is structured as follows.

**Diagram: Tool Execution and Code Entity Mapping**

```mermaid
graph TD
    subgraph "Model Request Space (LLM Function Calling)"
        modelReq["LLM Tool Call Request\n(json function arguments)"]
        userPrompt["User Prompt\n(natural language instruction)"]
    end

    subgraph "Code Entity Space (packages/core/src/core/)"
        sched["CoreToolScheduler\n(coreToolScheduler.ts)"]
        approval["ApprovalMode / PermissionGate\n(approval-mode.ts)"]
    end

    subgraph "Code Entity Space (packages/core/src/tools/)"
        registry["ToolRegistry\n(tool-registry.ts)"]
        decl["DeclarativeTool\n(base tool interface)"]
        edit["EditTool\n(edit.ts)"]
        shell["ShellTool\n(shell.ts)"]
        monitor["MonitorTool\n(monitor.ts)"]
    end

    userPrompt --> sched
    modelReq --> sched
    sched --> registry
    registry --> decl
    decl --> edit
    decl --> shell
    decl --> monitor
    sched --> approval
```

Sources: [packages/core/src/tools/tool-registry.ts:1-50](), [packages/core/src/core/coreToolScheduler.ts:1-60](), [packages/core/src/config/approval-mode.ts:1-17]()

| Tool Name | Primary Purpose | Confirmation Required |
| :--- | :--- | :--- |
| `edit` | Targeted diff-based file editing | Yes |
| `write_file` | Create or overwrite files | Yes |
| `read_file` | Read single file content | No |
| `read_many_files` | Batch read multiple files | No |
| `glob` | List files matching patterns | No |
| `grep` | Regex content searching | No |
| `shell` | Execute terminal commands | Configurable |
| `monitor` | Stream long-running command output | Configurable |

For deep dives into parameters, path validation, and workspace restrictions for each tool, see [Core Tools Reference](#6.4).

---

## Confirmation and Approval Model

Tools that modify workspace state are subject to safety validation governed by `ApprovalMode`:
- **`yolo`**: Automatically executes all requested tool calls.
- **`auto-edit`**: Auto-approves file edits while prompting for risky execution calls.
- **`default`**: Requires explicit user confirmation for edits and shell executions.
- **`plan`**: Restricts the agent to read-only analysis and structured plan generation.

For details on the confirmation bus, rule parsing, and non-interactive schedulers, see [Tool Execution and Scheduling](#4.5.4).

Sources: [packages/cli/src/ui/types.ts:48-55](), [packages/cli/src/ui/commands/types.ts:124-128]()

---

## MCP and Extension Tools

External Model Context Protocol (MCP) servers expose tools dynamically via `McpClientManager`. These appear in the session as `DiscoveredMCPTool` instances alongside built-in tools. Extension-provided commands are loaded via `ICommandLoader` implementations with namespace collision resolution.

For instructions on configuring servers (`/mcp list`, `/mcp auth`, `/mcp refresh`) and handling extension conflicts, see [MCP Tools and Extension Commands](#6.5).

Sources: [packages/cli/src/services/CommandService.ts:77-90](), [packages/cli/src/ui/hooks/slashCommandProcessor.ts:57-61]()

---

