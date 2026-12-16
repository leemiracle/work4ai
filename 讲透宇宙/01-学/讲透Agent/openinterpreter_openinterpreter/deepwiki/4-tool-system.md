<!-- source: DeepWiki mcp.deepwiki.com · repo openinterpreter/openinterpreter · page 4 Tool System · fetched 2026-11-13 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/core/src/tools/code_mode/execute_handler.rs](codex-rs/core/src/tools/code_mode/execute_handler.rs)
- [codex-rs/core/src/tools/code_mode/mod.rs](codex-rs/core/src/tools/code_mode/mod.rs)
- [codex-rs/core/src/tools/code_mode/wait_handler.rs](codex-rs/core/src/tools/code_mode/wait_handler.rs)
- [codex-rs/core/src/tools/context.rs](codex-rs/core/src/tools/context.rs)
- [codex-rs/core/src/tools/context_tests.rs](codex-rs/core/src/tools/context_tests.rs)
- [codex-rs/core/src/tools/events.rs](codex-rs/core/src/tools/events.rs)
- [codex-rs/core/src/tools/handlers/apply_patch.rs](codex-rs/core/src/tools/handlers/apply_patch.rs)
- [codex-rs/core/src/tools/handlers/dynamic.rs](codex-rs/core/src/tools/handlers/dynamic.rs)
- [codex-rs/core/src/tools/handlers/mcp.rs](codex-rs/core/src/tools/handlers/mcp.rs)
- [codex-rs/core/src/tools/handlers/mod.rs](codex-rs/core/src/tools/handlers/mod.rs)
- [codex-rs/core/src/tools/handlers/shell.rs](codex-rs/core/src/tools/handlers/shell.rs)
- [codex-rs/core/src/tools/handlers/shell/shell_command.rs](codex-rs/core/src/tools/handlers/shell/shell_command.rs)
- [codex-rs/core/src/tools/handlers/unified_exec.rs](codex-rs/core/src/tools/handlers/unified_exec.rs)
- [codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs](codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs)
- [codex-rs/core/src/tools/handlers/unified_exec/write_stdin.rs](codex-rs/core/src/tools/handlers/unified_exec/write_stdin.rs)
- [codex-rs/core/src/tools/handlers/unified_exec_tests.rs](codex-rs/core/src/tools/handlers/unified_exec_tests.rs)
- [codex-rs/core/src/tools/parallel.rs](codex-rs/core/src/tools/parallel.rs)
- [codex-rs/core/src/tools/registry.rs](codex-rs/core/src/tools/registry.rs)
- [codex-rs/core/src/tools/registry_tests.rs](codex-rs/core/src/tools/registry_tests.rs)
- [codex-rs/core/src/tools/router.rs](codex-rs/core/src/tools/router.rs)
- [codex-rs/core/src/tools/router_tests.rs](codex-rs/core/src/tools/router_tests.rs)
- [codex-rs/core/src/tools/spec_plan.rs](codex-rs/core/src/tools/spec_plan.rs)
- [codex-rs/core/src/tools/spec_plan_tests.rs](codex-rs/core/src/tools/spec_plan_tests.rs)
- [codex-rs/core/src/unified_exec/mod.rs](codex-rs/core/src/unified_exec/mod.rs)
- [codex-rs/core/src/unified_exec/mod_tests.rs](codex-rs/core/src/unified_exec/mod_tests.rs)
- [codex-rs/core/src/unified_exec/process_manager.rs](codex-rs/core/src/unified_exec/process_manager.rs)
- [codex-rs/core/src/unified_exec/process_manager_tests.rs](codex-rs/core/src/unified_exec/process_manager_tests.rs)
- [codex-rs/core/tests/suite/code_mode.rs](codex-rs/core/tests/suite/code_mode.rs)
- [codex-rs/core/tests/suite/unified_exec.rs](codex-rs/core/tests/suite/unified_exec.rs)

</details>



The Open Interpreter tool system is a highly modular framework for defining, discovering, and executing capabilities that the AI agent can use to interact with the local or remote environment. It bridges the gap between the LLM's natural language tool calls and actual code execution, handling permissions, sandboxing, and parallel execution.

## Overview

The system is centered around the `ToolRegistry`, which aggregates tools from multiple sources: built-in Rust handlers, Model Context Protocol (MCP) servers, and dynamic skills. When an agent generates a tool call, the `ToolRouter` dispatches the request to the appropriate `ToolHandler`.

### Tool Execution Flow

The following diagram illustrates the lifecycle of a tool call from the LLM's response to the final output returned to the conversation history.

**LLM Tool Call to Execution Pipeline**
```mermaid
graph TD
    LLM["LLM Natural Language Space"] -- "JSON Tool Call" --> Router["ToolRouter"]
    Router -- "Dispatch" --> Registry["ToolRegistry"]
    
    subgraph "Code Entity Space (codex-rs/core)"
        Registry -- "Lookup" --> Handler["ToolHandler Trait"]
        Handler -- "Pre-use Hook" --> Hooks["Hooks Engine"]
        Handler -- "Execute" --> Runtime["Tool Runtime (Shell/MCP/Exec)"]
        Runtime -- "Approval Check" --> Guardian["Guardian / ExecPolicy"]
        Guardian -- "Allowed" --> OS["System/Process Execution"]
    end
    
    OS -- "Result" --> Handler
    Handler -- "Post-use Hook" --> Hooks
    Handler -- "Format" --> LLM
```
Sources: [codex-rs/core/src/tools/router.rs:1-20](), [codex-rs/core/src/tools/registry.rs:1-50]()

## Tool Registry and Dispatch

The `ToolRegistry` is the central authority for all tools available to a session. It is built using the `ToolRegistryBuilder` and configured via `ToolsConfig`. The `ToolRouter` is responsible for receiving tool calls from the model and dispatching them to the correct `CoreToolRuntime` implementation [codex-rs/core/src/tools/router.rs:165-168]().

*   **ToolRegistryBuilder**: Orchestrates the assembly of tool specifications and handlers [codex-rs/core/src/tools/spec_plan.rs:108-112]().
*   **CoreToolRuntime Trait**: Defines the interface for locally executed tools, including `matches_kind`, `waits_for_runtime_cancellation`, `telemetry_tags`, and hook payload generation [codex-rs/core/src/tools/registry.rs:48-145]().
*   **Parallel Execution**: The system supports `parallel tool calls`, allowing the agent to execute multiple independent tools (e.g., reading three files at once) simultaneously [codex-rs/core/src/tools/router.rs:100-104]().

For details, see [Tool Registry and Dispatch](#4.1).

## Shell, Exec, and Apply-Patch Tools

The core of Open Interpreter's power lies in its ability to execute code. This is handled by a suite of specialized execution tools:

*   **UnifiedExec**: Manages interactive processes through the `UnifiedExecProcessManager`. It supports TTY allocation, persistent sessions, and real-time output streaming [codex-rs/core/src/unified_exec/mod.rs:136-145](). The `ExecCommandHandler` handles the `tools.exec_command` tool call, orchestrating the execution via `UnifiedExecProcessManager` [codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs:1-20]().
*   **Shell Tool**: Provides traditional command execution using the user's default shell (Zsh, Bash, PowerShell, etc.) via the `ShellCommandHandler` [codex-rs/core/src/tools/handlers/shell/shell_command.rs:1-20](). The `shell_command_backend_for_features` function determines the appropriate shell backend based on enabled features [codex-rs/core/src/tools/spec_plan.rs:94]().
*   **Apply-Patch**: A high-performance tool for editing files using unified diffs, reducing the need to rewrite entire files. The `ApplyPatchHandler` processes `apply_patch` tool calls, optionally intercepting them from shell commands [codex-rs/core/src/tools/handlers/apply_patch.rs:61-69]().

**Execution System Mapping**
```mermaid
graph LR
    subgraph "Natural Language Tools"
        T1["'shell'"]
        T2["'exec_command'"]
        T3["'apply_patch'"]
        T4["'write_stdin'"]
    end

    subgraph "Rust Code Entities"
        H1["ShellCommandHandler"]
        H2["ExecCommandHandler"]
        H3["ApplyPatchHandler"]
        H4["WriteStdinHandler"]
    end

    subgraph "Runtime Layers"
        R1["ShellRuntimeBackend"]
        R2["UnifiedExecProcessManager"]
        R3["codex_apply_patch::StreamingPatchParser"]
        R4["UnifiedExecProcessManager"]
    end

    T1 --> H1 --> R1
    T2 --> H2 --> R2
    T3 --> H3 --> R3
    T4 --> H4 --> R4
```
Sources: [codex-rs/core/src/tools/handlers/shell.rs:34-35](), [codex-rs/core/src/tools/handlers/unified_exec.rs:23-25](), [codex-rs/core/src/tools/handlers/apply_patch.rs:61-69](), [codex-rs/core/src/unified_exec/mod.rs:136-145]()

For details, see [Shell, Exec, and Apply-Patch Tools](#4.2).

## MCP Tool Integration

Open Interpreter acts as an **MCP Client**, allowing it to connect to any server implementing the Model Context Protocol.

*   **Discovery**: MCP tools are discovered and converted into standard tool specifications using `mcp_tool_to_responses_api_tool` [codex-rs/core/src/tools/handlers/mcp.rs:1-20]().
*   **Namespacing**: To avoid collisions, MCP tools are typically namespaced (e.g., `mcp__server_name__tool_name`) [codex-rs/core/src/tools/spec_plan.rs:152-154]().
*   **Resources**: In addition to tools, the system supports MCP Resources for reading structured data from external servers, handled by `ListMcpResourceTemplatesHandler`, `ListMcpResourcesHandler`, and `ReadMcpResourceHandler` [codex-rs/core/src/tools/handlers/mcp_resource.rs:1-20]().

For details, see [MCP Tool Integration](#4.3).

## Skills, Plugins, and Hooks

The system is extensible beyond hard-coded Rust handlers:

*   **Skills**: Reusable snippets of logic (often Python or Shell) discovered in the `SKILL.md` or dedicated directories.
*   **Plugin Manager**: Allows users to install third-party toolsets from a marketplace, managing trust and permissions.
*   **Hooks Engine**: Provides `PreToolUse` and `PostToolUse` events, enabling features like automatic logging, syntax checking, or implicit skill invocation. The `CoreToolRuntime` trait defines methods for generating `PreToolUsePayload` and `PostToolUsePayload` [codex-rs/core/src/tools/registry.rs:103-139]().

For details, see [Skills, Plugins, and Hooks](#4.4).

## Summary Table of Tool Handlers

| Handler Name | Purpose | File Pointer |
| :--- | :--- | :--- |
| `ExecCommandHandler` | Interactive PTY processes | [codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs:1-20]() |
| `ShellCommandHandler` | Standard shell execution | [codex-rs/core/src/tools/handlers/shell/shell_command.rs:1-20]() |
| `ApplyPatchHandler` | Efficient file editing | [codex-rs/core/src/tools/handlers/apply_patch.rs:61-69]() |
| `McpHandler` | External MCP server tools | [codex-rs/core/src/tools/handlers/mcp.rs:1-20]() |
| `SpawnAgentHandler` | Multi-agent orchestration (V1) | [codex-rs/core/src/tools/handlers/multi_agents/spawn.rs:1-20]() |
| `SpawnAgentHandlerV2` | Multi-agent orchestration (V2) | [codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs:1-20]() |
| `WriteStdinHandler` | Write input to a running process | [codex-rs/core/src/tools/handlers/unified_exec/write_stdin.rs:1-20]()
| `DynamicToolHandler` | Handles dynamically registered tools | [codex-rs/core/src/tools/handlers/dynamic.rs:1-20]()

Sources: [codex-rs/core/src/tools/spec_plan.rs:8-56]()

---

