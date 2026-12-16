<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/kimi-cli · page 6 Tool System · fetched 2026-11-19 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/soul/toolset.py](src/kimi_cli/soul/toolset.py)
- [tests/core/test_kimisoul_repeat.py](tests/core/test_kimisoul_repeat.py)
- [tests/core/test_toolset.py](tests/core/test_toolset.py)

</details>



The purpose of this page is to provide a comprehensive, high-level overview of the tool architecture, built-in tool categories, and extensibility mechanisms in the Kimi Code CLI codebase. The tool system is the extensible framework that enables the AI agent to interact with files, execute commands, search the web, delegate to subagents, and integrate with external services. 

As a PARENT page, this document summarizes core concepts and links to dedicated child pages for deep technical details.

- [Tool Architecture and Execution](#6.1) — Document `KimiToolset`, `CallableTool2` interface, tool registration, `ToolReturnValue` types, and the execution pipeline with approval gating
- [File System Tools](#6.2) — Detail `ReadFile`, `ReadMediaFile`, `WriteFile`, `StrReplaceFile`, `Glob`, `Grep` tools with their parameters, validation, and safety constraints
- [Shell and System Tools](#6.3) — Cover `Shell` tool for command execution, environment management, approval requirements, and background task tools (`TaskList`, `TaskOutput`, `TaskStop`)
- [Web Tools](#6.4) — Document `SearchWeb` and `FetchURL` tools, integration with Moonshot Search service, OAuth configuration
- [Planning and Meta-Cognitive Tools](#6.5) — Explain `SetTodoList`, `EnterPlanMode`, `ExitPlanMode`, `Think` tool, and how Plan Mode restricts tool usage
- [Agent Coordination Tools](#6.6) — Document the unified `Agent` tool, `AskUserQuestion` tool, how they interact with `LaborMarket`, and subagent lifecycle
- [MCP Integration](#6.7) — Cover MCP tool loading, `kimi mcp` commands, OAuth authentication for MCP servers, HTTP and stdio transports
- [Plugin System](#6.8) — Document the plugin system for extending the agent with custom tools via `plugin.json` manifests, installation, tool definition format, and `kimi plugin` commands
- [Hooks System](#6.9) — Document the Hooks lifecycle system, hook event types, `config.toml` hook config, `HookEngine`, `WireHookHandle`, and use cases

---

## Tool Architecture

The tool system is built around the `KimiToolset` class [src/kimi_cli/soul/toolset.py:207-208](), which implements the `Toolset` protocol from the `kosong` library [src/kimi_cli/soul/toolset.py:15-23](). Tools are represented as either `CallableTool` or `CallableTool2` instances [src/kimi_cli/soul/toolset.py:106]().

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `KimiToolset` | Class | Central registry for all tools; manages discovery, registration, deduplication, and execution [src/kimi_cli/soul/toolset.py:207-221](). |
| `CallableTool2[Params]` | Generic Interface | Base interface for tools where `Params` is a Pydantic model and `__call__` returns a `ToolReturnValue` [src/kimi_cli/soul/toolset.py:106](), [tests/core/test_toolset.py:10-12](). |
| `ToolReturnValue` | Type Alias | The result of a tool execution, representing the data returned to the LLM [src/kimi_cli/soul/toolset.py:210](). |
| `current_tool_call` | `ContextVar` | Thread-safe storage for the `ToolCall` metadata of the tool currently being executed [src/kimi_cli/soul/toolset.py:59](). |
| `HookEngine` | Class | Manages lifecycle hooks like `PreToolUse` and `PostToolUse` [src/kimi_cli/soul/toolset.py:34](). |

### Code-to-Logic Mapping

The following diagram bridges high-level tool concepts to specific code entities within the `kimi-cli` architecture.

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        KTS_KimiToolset["KimiToolset (src/kimi_cli/soul/toolset.py)"] -- "registers" --> CT2_CallableTool2["CallableTool2 (kosong.tooling)"]
        KTS_KimiToolset -- "triggers" --> HE_HookEngine["HookEngine (src/kimi_cli/hooks/engine.py)"]
        TS_TestToolset["test_toolset.py (tests/core/test_toolset.py)"] -- "tests" --> KTS_KimiToolset
        TR_RepeatTest["test_kimisoul_repeat.py (tests/core/test_kimisoul_repeat.py)"] -- "tests" --> KTS_KimiToolset
    end

    subgraph "Natural_Language_Space"
        REG_Tool_Registration["Tool Registration"]
        EXEC_Tool_Execution["Tool Execution"]
        SAFE_Safety_Hooks["Safety Hooks"]
        STATE_Agent_Context["Agent Context"]
    end

    REG_Tool_Registration -.-> KTS_KimiToolset
    EXEC_Tool_Execution -.-> CT2_CallableTool2
    SAFE_Safety_Hooks -.-> HE_HookEngine
    STATE_Agent_Context -.-> KTS_KimiToolset
```

Sources: [src/kimi_cli/soul/toolset.py:15-106](), [tests/core/test_toolset.py:1-20]()

---

## Tool Execution Pipeline

When the LLM generates tool calls, they are processed by `KimiToolset`. The pipeline ensures that arguments are valid, hooks are executed, and results are properly formatted for the agent's context.

1.  **Context Setup**: Sets the `current_tool_call` context variable to allow tools to access their own call metadata [src/kimi_cli/soul/toolset.py:59](), [src/kimi_cli/soul/toolset.py:93-98]().
2.  **Deduplication**: Checks if the exact same tool call was already made in the current step to share results [tests/core/test_toolset.py:200-236](). This includes canonicalizing JSON arguments to treat semantically identical calls (e.g., different key order) as duplicates [src/kimi_cli/soul/toolset.py:175-181](), [src/kimi_cli/soul/toolset.py:184-193]().
3.  **Safety Reminders**: If a tool is called repeatedly with identical parameters across turns, the system appends a `<system-reminder>` to the result [src/kimi_cli/soul/toolset.py:116-150]().
4.  **Infinite Loop Protection**: The system will force stop a turn after 12 consecutive identical tool calls to prevent resource exhaustion [src/kimi_cli/soul/toolset.py:156](), [tests/core/test_kimisoul_repeat.py:125-150]().
5.  **Pre-Use Hooks**: Triggers the `PreToolUse` event via the `HookEngine` [src/kimi_cli/soul/toolset.py:34]().
6.  **Execution**: Calls the tool's implementation (usually `await tool(params)`).
7.  **Post-Use Hooks**: Triggers `PostToolUse` (on success) or `PostToolUseFailure` (on exception).

For details on the execution pipeline and approval gating, see [Tool Architecture and Execution](#6.1).

Sources: [src/kimi_cli/soul/toolset.py:34-193](), [tests/core/test_toolset.py:200-236](), [tests/core/test_kimisoul_repeat.py:125-150]()

---

## Built-in Tool Categories

The system provides a rich set of built-in tools organized by functional area:

| Category | Primary Tools | Description |
|----------|---------------|-------------|
| **File System** | `ReadFile`, `WriteFile`, `StrReplaceFile`, `Glob`, `Grep` | Low-level file manipulation and searching. |
| **System** | `Shell`, `TaskList`, `TaskOutput`, `TaskStop` | Execution of arbitrary shell commands and background task management. |
| **Web** | `SearchWeb`, `FetchURL` | External information retrieval via Moonshot Search and Fetch services. |
| **Meta-Cognitive** | `Think`, `SetTodoList` | Planning, reasoning, and internal state management. |
| **Coordination** | `Agent`, `AskUserQuestion` | Delegation of work to sub-agents via the Labor Market and direct user interaction. |

For detailed parameters, safety constraints, and category-specific behavior, refer to:
- [File System Tools](#6.2)
- [Shell and System Tools](#6.3)
- [Web Tools](#6.4)
- [Planning and Meta-Cognitive Tools](#6.5)
- [Agent Coordination Tools](#6.6)

Sources: [src/kimi_cli/soul/toolset.py:207-221]()

---

## Extensibility and Integration

Kimi CLI is designed to be extended through multiple external and internal mechanisms:

- **MCP Integration**: Load tools from any server implementing the Model Context Protocol. `KimiToolset` manages MCP server snapshots and status [src/kimi_cli/soul/toolset.py:40-41](). For details, see [MCP Integration](#6.7).
- **Plugin System**: Add custom tools via `plugin.json` manifests without modifying the core codebase. For details, see [Plugin System](#6.8).
- **Hooks System**: Intercept tool lifecycle events for logging, formatting, or security checks [src/kimi_cli/soul/toolset.py:34](). For details, see [Hooks System](#6.9).

Sources: [src/kimi_cli/soul/toolset.py:34-48]()

---

