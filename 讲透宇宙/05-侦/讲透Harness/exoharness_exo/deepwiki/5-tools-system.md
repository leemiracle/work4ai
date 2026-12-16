<!-- source: DeepWiki mcp.deepwiki.com · repo exoharness/exo · page 5 Tools System · fetched 2026-11-13 -->

# Tools System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/executor/src/agent_sandbox.rs](crates/executor/src/agent_sandbox.rs)
- [crates/executor/src/conversation_sandbox.rs](crates/executor/src/conversation_sandbox.rs)
- [crates/executor/src/harness_tool.rs](crates/executor/src/harness_tool.rs)
- [crates/executor/src/local_sandbox.rs](crates/executor/src/local_sandbox.rs)

</details>



The exo tool system provides an extensible framework for model-callable functions. Tools allow an agent to interact with the external world—running shell commands, managing sandboxes, searching the web, or even modifying its own capabilities at runtime.

Tools are an **executor-level concept**. While the `exoharness` substrate records tool activity in the event log for durability, the executor is responsible for defining, registering, and executing them [crates/executor/src/harness_tool.rs:70-85]().

## Tool Taxonomy

Tools in exo are categorized by their source and trust level. The registry is typically resolved during the turn lifecycle, allowing for dynamic updates to the agent's capabilities.

| Category | Source | Description |
| :--- | :--- | :--- |
| **Built-in** | `exo` core | Essential tools shipped with the harness (e.g., `shell`, `list_conversation_events`) [crates/executor/src/harness_tool.rs:121-175](). |
| **Library** | User/Developer | Pre-written modules loaded by the harness at startup via profiles or manifest-based installs. |
| **Agent-Created** | The Agent | Tools written by the agent itself at runtime via `install_agent_tool`. |

For details on core implementations, see [Built-in and Library Tools](#5.1).
For details on self-evolving agents, see [Agent-Created Tools](#5.2).

## Tool Definition and Registration

A tool is defined by a contract (often `ToolDefinition` in the TypeScript guest or handled via the `ToolRuntime` trait in Rust) containing a JSON Schema for parameters and an execution handler.

### The Tool Runtime
In the Rust executor, the `ToolRuntime` trait defines how tools are prepared and executed [crates/executor/src/harness_tool.rs:59-86](). The `ExoToolRuntime` implementation specifically handles the routing of tool calls to their respective internal handlers [crates/executor/src/harness_tool.rs:89-186]().

### Execution Flow
Tool handlers run in the **harness (host) process**, not inside the sandbox. To perform work within the isolated environment, a tool must use the harness API to start sandbox processes or interact with the filesystem [crates/executor/src/harness_tool.rs:122-124]().

**Tool Execution Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space (Model)"
        A["Model Output"] -- "JSON Tool Call" --> B["ToolRequest"]
    end

    subgraph "Code Entity Space (Executor)"
        B -- "execute()" --> C["ExoToolRuntime"]
        C -- "match function_name" --> D["execute_exo_shell_tool"]
        D -- "ensure_sandbox" --> E["ensure_conversation_sandbox"]
    end

    subgraph "Sandbox / External"
        E -- "RunInSandboxRequest" --> F["SandboxProcess"]
    end

    F -- "Output" --> G["ToolResult"]
    G -- "EventData::ToolResult" --> H["Event Log"]
```
Sources: [crates/executor/src/harness_tool.rs:112-124](), [crates/executor/src/conversation_sandbox.rs:46-53](), [crates/executor/src/harness_tool.rs:22-27]()

## Event Log and Artifact Flow

Tool interactions are strictly recorded as events in the `exoharness`. This ensures that the model's reasoning and the resulting data are preserved for "time travel" and debugging.

1.  **`ToolRequest`**: Encapsulates the model's intent, including the function name and arguments [crates/executor/src/harness_tool.rs:25]().
2.  **`ToolResult`**: Captured after execution. If results are large, they are stored as **Artifacts** to prevent prompt bloat [crates/executor/src/harness_tool.rs:25-26]().
3.  **Sandbox Integration**: Tools like `shell` automatically ensure a sandbox exists before execution [crates/executor/src/harness_tool.rs:90-110]().

### Sandbox Scoping
Tools can operate in different sandbox scopes. The `effective_sandbox_scope` determines if a tool uses a sandbox tied to the specific `Conversation` or a persistent one tied to the `Agent` [crates/executor/src/harness_tool.rs:101-108](). Agent-scoped sandboxes use a durable `AgentSandboxRecord` stored as an artifact to persist across restarts [crates/executor/src/agent_sandbox.rs:25-35]().

## Exo-Specific Modules

The canonical exo harness composes several specialized tool modules to provide a full agentic environment:
*   **Sandbox Tools**: Managing lifecycle and attachments [crates/executor/src/conversation_sandbox.rs:171-186]().
*   **Scheduler Tools**: Managing background tasks via `SchedulerStore` [crates/executor/src/harness_tool.rs:125-155]().
*   **Adapter Tools**: Interacting with external platforms like Slack or Discord via `AdapterStore` [crates/executor/src/harness_tool.rs:156-186]().

For details on these modules, see [Exo-Specific Tool Modules](#5.3).

## Skills Subsystem

Beyond individual tools, exo supports "Skills"—reusable packages of logic and prompts often backed by markdown files (`SKILL.md`). This system allows agents to share complex capabilities in a format compatible with other agent frameworks.

For details, see [Skills System](#5.4).

## Security and Secrets

Tools never receive raw secrets. Instead, the system uses a policy layer where sensitive values are resolved only at the point of execution. The harness manages `SecretId` and `SecretMetadata` to ensure that raw credentials never appear in model prompts or plaintext event logs.

**Tool Security Architecture**
```mermaid
graph LR
    subgraph "Secure Storage"
        S[("Secret Store")]
    end

    subgraph "Harness / Executor"
        T["ExoToolRuntime"] -- "execute()" --> H["Tool Handler"]
        H -- "resolve" --> S
        H -- "Authorized Action" --> E["External API"]
    end

    subgraph "Model Space"
        M["Model"] -- "ToolRequest(SecretId)" --> T
    end
```
Sources: [crates/executor/src/harness_tool.rs:38-42](), [crates/executor/src/local_sandbox.rs:16-17]()

---
**Child Pages:**
*   [Built-in and Library Tools](#5.1)
*   [Agent-Created Tools](#5.2)
*   [Exo-Specific Tool Modules](#5.3)
*   [Skills System](#5.4)

---

