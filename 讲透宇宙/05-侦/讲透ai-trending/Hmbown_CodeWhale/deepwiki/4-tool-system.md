<!-- source: DeepWiki mcp.deepwiki.com · repo Hmbown/CodeWhale · page 4 Tool System · fetched 2026-11-19 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/config/src/setup_state.rs](crates/config/src/setup_state.rs)
- [crates/tui/src/core/engine/tool_setup.rs](crates/tui/src/core/engine/tool_setup.rs)
- [crates/tui/src/tools/mod.rs](crates/tui/src/tools/mod.rs)
- [crates/tui/src/tools/registry.rs](crates/tui/src/tools/registry.rs)
- [crates/tui/src/tools/workflow_trigger.rs](crates/tui/src/tools/workflow_trigger.rs)
- [crates/tui/src/tui/setup/operate.rs](crates/tui/src/tui/setup/operate.rs)

</details>



The CodeWhale Tool System is a high-level orchestration layer that enables LLMs to interact with the host file system, execute shell commands, perform web searches, and manage sub-agents. It is designed around a central **Tool Registry** that enforces **Execution Policies**, manages **Sandboxing**, and provides a stable interface for both built-in capabilities and external extensions via the **Model Context Protocol (MCP)**.

The system prioritizes **byte-stability** in the tool catalog to maximize the efficiency of the LLM's KV prefix cache [crates/tui/src/tools/registry.rs:33-36]().

### Tool Registry Architecture

The `ToolRegistry` is the central authority for tool management. It stores tool definitions (implementing the `ToolSpec` trait), handles lookups by name, and executes tools within a provided `ToolContext` [crates/tui/src/tools/registry.rs:29-32](). The registry also implements a `large_output_router` to prevent context window overflow by synthesizing previews of massive outputs [crates/tui/src/tools/registry.rs:147-150]().

**Tool Execution and Output Routing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / LLM Intent"]
    end

    subgraph "Code Entity Space: codewhale-tui"
        TR["ToolRegistry"]
        TS["ToolSpec (Trait)"]
        TCX["ToolContext"]
        T_Exec["execute_full_with_context"]
        
        TR -- "holds" --> TS
        T_Exec -- "uses" --> TCX
        T_Exec -- "calls" --> TS
    end

    subgraph "Output Routing"
        LOR["LargeOutputRouter"]
        WV["WorkshopVars"]
    end

    UserPrompt --> T_Exec
    T_Exec -- "if output > threshold" --> LOR
    LOR -- "store raw" --> WV
    LOR -- "return preview" --> T_Exec
```
Sources: [crates/tui/src/tools/registry.rs:29-48](), [crates/tui/src/tools/registry.rs:130-141](), [crates/tui/src/tools/registry.rs:147-160]()

### Tool Categories & Lifecycle

Tools are organized into functional modules and re-exported through a central module [crates/tui/src/tools/mod.rs:11-67]().

*   **Built-in Tools:** Core capabilities including file operations (`read_file`, `write_file`, `edit_file`, `apply_patch`), search (`grep_files`, `file_search`), and execution (`exec_shell`) [crates/tui/src/tools/mod.rs:11-49]().
*   **Specialized Tools:** Includes `git`, `github`, `image_ocr`, `web_search`, and `rlm` (Recursive Language Model) sessions [crates/tui/src/tools/mod.rs:26-44]().
*   **State Management:** Tools like `goal`, `todo`, `plan`, and `tasks` allow the agent to track progress and manage long-running objectives [crates/tui/src/tools/mod.rs:29-57]().

For a complete list of tools, see [Built-in Tools Reference](#4.1).

### Execution & Approval Model

CodeWhale employs a multi-layered safety model to gate tool execution. The `ToolContext` carries environment-specific state, including a `large_output_router` for handling massive data returns [crates/tui/src/tools/registry.rs:147-150]().

| Feature | Description |
| :--- | :--- |
| **ApprovalRequirement** | Tools can be marked as `Suggest` or `Required` for user intervention [crates/tui/src/tools/registry.rs:24-25](). |
| **Sandbox Policies** | `AppMode` variants (Plan, Agent, YOLO) apply different `ShellPolicy` constraints [crates/tui/src/core/engine/tool_setup.rs:15-19](). |
| **Shell Policy** | Shell access is explicitly gated. Plan mode uses restricted surfaces, while Agent/YOLO use broader permissions if enabled [crates/tui/src/core/engine/tool_setup.rs:40-49](). |
| **Large Output Routing** | If a tool result exceeds a threshold, the system stores the raw output in `workshop_vars` and returns a synthesis to the LLM [crates/tui/src/tools/registry.rs:147-180](). |

For details on safety and user intervention, see [Execution Policy & Approval System](#4.2) and [Sandbox & Security](#4.3).

### Tool Setup by Mode

The `Engine` dynamically configures the `ToolRegistry` using a `ToolRegistryBuilder` based on the current `AppMode` [crates/tui/src/core/engine/tool_setup.rs:34-39](). This ensures that sensitive tools like `exec_shell` or file-writing tools are gated according to the user's selected operational mode.

**Mode-Based Registry Composition**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserIntent["User Intent / Goal"]
    end

    subgraph "Code Entity Space: Engine Setup"
        Engine["Engine"]
        Mode["AppMode"]
        TRB["ToolRegistryBuilder"]
        Registry["ToolRegistry"]

        Engine -- "builds" --> TRB
        TRB -- "configures by" --> Mode
        TRB -- "produces" --> Registry
    end

    subgraph "Registry Composition"
        Plan["with_read_only_file_tools<br/>with_search_tools<br/>with_git_tools<br/>with_todo_tool"]
        Agent["with_agent_runtime_surface<br/>with_patch_tools<br/>with_vision_tools<br/>with_web_tools"]
    end

    UserIntent -- "drives" --> Mode
    Mode -- "AppMode::Plan" --> Plan
    Mode -- "AppMode::Agent" --> Agent
    Plan --> TRB
    Agent --> TRB
```
Sources: [crates/tui/src/core/engine/tool_setup.rs:34-49](), [crates/tui/src/core/engine/tool_setup.rs:51-75]()

### Workflow Admission & Triggering
CodeWhale includes heuristics to decide when a task should be promoted from a single-agent turn to a multi-agent **Workflow** or **Fleet** orchestration [crates/tui/src/tools/workflow_trigger.rs:1-7](). The `evaluate_operate_admission` logic determines if a request is a `LocalOneStep` or if it `RequiresOrchestration` based on signals like `distinct_file_scopes` and `context_tokens` [crates/tui/src/tools/workflow_trigger.rs:79-88]().

For more on sub-agents and orchestration, see [Sub-Agent Orchestration](#5.1).

### Related Pages
*   [Built-in Tools Reference](#4.1) — Detailed documentation for every native tool.
*   [Execution Policy & Approval System](#4.2) — How CodeWhale gates risky commands.
*   [Sandbox & Security](#4.3) — OS-level isolation (Seatbelt, Landlock, Seccomp).
*   [MCP (Model Context Protocol)](#4.4) — Connecting external tool servers.

---

