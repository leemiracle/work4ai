<!-- source: DeepWiki mcp.deepwiki.com · repo uvwt/agentdock · page 3 Tool Implementations · fetched 2026-11-16 -->

# Tool Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/acp_tools_test.go](internal/app/acp_tools_test.go)
- [internal/app/runtime.go](internal/app/runtime.go)
- [internal/app/runtime_validation_test.go](internal/app/runtime_validation_test.go)
- [internal/app/specs.go](internal/app/specs.go)
- [internal/mcp/registry.go](internal/mcp/registry.go)
- [internal/mcp/registry_test.go](internal/mcp/registry_test.go)
- [internal/tool/recall/memory.go](internal/tool/recall/memory.go)
- [internal/tool/recall/recall.go](internal/tool/recall/recall.go)

</details>



This page provides a high-level overview of the tool categories exposed to AI agents within the AgentDock environment. The runtime utilizes a hub-and-spoke model where the `app.Runtime` struct coordinates various specialized service packages, each responsible for a specific domain of agent capabilities.

Tools are registered via `ToolSpec` objects which bind descriptions, JSON schemas (contracts), and implementation handlers [internal/app/specs.go:23-33](). The runtime enforces strict input validation against these schemas before dispatching calls to the underlying services [internal/app/runtime.go:208-212]().

### Tool Registry Architecture

The following diagram illustrates how natural language tool requests are bridged to internal code entities through the `Runtime` dispatcher.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_REQ["Agent Tool Call (e.g., 'read_file')"]
        NL_ARGS["JSON Arguments"]
    end

    subgraph "Code Entity Space: internal/app"
        RT["Runtime Struct"]
        VAL["InputValidator"]
        SPEC["ToolSpec Registry"]
        DISP["Call() Method"]
    end

    subgraph "Code Entity Space: internal/tool/*"
        FS["toolfile.Service"]
        CMD["toolcommand.Service"]
        REC["toolrecall.Service"]
        TSK["tooltask.Service"]
    end

    NL_REQ --> DISP
    NL_ARGS --> VAL
    DISP --> SPEC
    VAL -- "Validates" --> DISP
    DISP -- "Dispatches to" --> FS
    DISP -- "Dispatches to" --> CMD
    DISP -- "Dispatches to" --> REC
    DISP -- "Dispatches to" --> TSK
```
**Sources:** [internal/app/runtime.go:34-55](), [internal/app/specs.go:23-33](), [internal/app/runtime_validation_test.go:132-143]()

---

### Tool Categories

#### 3.1 [File System Tools](#3.1)
Handles all interactions with the local filesystem. These tools operate within a bounded abstraction enforced by the `workspace` package to ensure security. Key operations include reading, writing, and atomic patching of files.
*   **Key Tools:** `read_file`, `file_edit`, `list_dir`, `git_apply_patch`.
*   **Implementation:** [internal/app/runtime.go:90]().

#### 3.2 [Command Execution Tools](#3.2)
Provides a managed environment for executing shell commands. It supports both synchronous and asynchronous modes, session persistence, and PTY/ConPTY support for interactive-like output.
*   **Key Tools:** `exec_command`.
*   **Implementation:** [internal/app/runtime.go:89]().

#### 3.3 [Browser Automation Tools](#3.3)
Exposes a headless Chrome instance via the Chrome DevTools Protocol (CDP). It allows agents to navigate the web, interact with DOM elements, and capture visual snapshots.
*   **Key Tools:** `browser_action`, `browser_snapshot`.
*   **Implementation:** [internal/app/runtime.go:93-96]().

#### 3.4 [Recall & Memory Tools](#3.4)
Integrates with the NexusDock backend to provide long-term semantic memory. It supports searching through past interactions, reading/writing "cards" (structured facts), and maintaining the memory index.
*   **Key Tools:** `recall_search`, `recall_read`, `recall_write`, `recall_maintain`.
*   **Implementation:** [internal/tool/recall/recall.go:21-155](), [internal/app/runtime.go:97]().

#### 3.5 [Task Management & Evolution Tools](#3.5)
Manages the lifecycle of complex, multi-step agent tasks. It tracks state transitions and hooks into the evolution system to learn from successful workflows.
*   **Key Tools:** `task_manage`.
*   **Implementation:** [internal/app/runtime.go:99]().

#### 3.6 [Skill Management Tools](#3.6)
Handles the installation and activation of "Skills"—bundles of specialized tools and environment configurations. This includes the bootstrap process for core system skills.
*   **Key Tools:** `skill_package`.
*   **Implementation:** [internal/app/runtime.go:70]().

#### 3.7 [ACP (Agent Control Protocol) Tools](#3.7)
Facilitates communication with sub-agents or specialized process runtimes using a JSON-RPC based protocol. It manages session states, steering, and interaction flows.
*   **Key Tools:** `acp_session`, `acp_prompt`, `acp_interaction`.
*   **Implementation:** [internal/app/runtime.go:100-124](), [internal/app/acp_tools_test.go:12-26]().

#### 3.8 [Media & MCP Management Tools](#3.8)
A collection of utility tools for handling media (images) and dynamically managing external Model Context Protocol (MCP) servers.
*   **Key Tools:** `view_image`, `mcp_manage`, `mcp_tool_call`.
*   **Implementation:** [internal/app/runtime.go:91-92]().

---

### Tool Execution Flow

The `Runtime` serves as the central orchestrator, ensuring that every tool call passes through a standardized pipeline of validation and lifecycle management.

**Tool Execution Pipeline**
```mermaid
sequenceDiagram
    participant A as Agent (MCP Client)
    participant R as app.Runtime
    participant V as toolcontract.InputValidator
    participant S as Tool Service (e.g. toolfile)

    A->>R: Call(ctx, "read_file", args)
    R->>V: validateToolArguments("read_file", args)
    alt Invalid Arguments
        V-->>R: Validation Error
        R-->>A: ToolError (INVALID_ARGUMENT)
    else Valid Arguments
        R->>S: Handler(ctx, runtime, args)
        S-->>R: toolcore.Result
        R-->>A: JSON Result
    end
```
**Sources:** [internal/app/runtime.go:208-220](), [internal/app/runtime_validation_test.go:132-143](), [internal/app/specs.go:127-150]()

---

