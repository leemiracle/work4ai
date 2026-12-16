<!-- source: DeepWiki mcp.deepwiki.com · repo uvwt/agentdock · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/acp_tools_test.go](internal/app/acp_tools_test.go)
- [internal/app/agentdock_context.go](internal/app/agentdock_context.go)
- [internal/app/agentdock_context_test.go](internal/app/agentdock_context_test.go)
- [internal/app/runtime.go](internal/app/runtime.go)
- [internal/app/runtime_validation_test.go](internal/app/runtime_validation_test.go)
- [internal/app/specs.go](internal/app/specs.go)
- [internal/mcp/registry.go](internal/mcp/registry.go)
- [internal/mcp/registry_test.go](internal/mcp/registry_test.go)
- [internal/tool/recall/memory.go](internal/tool/recall/memory.go)
- [internal/tool/recall/recall.go](internal/tool/recall/recall.go)

</details>



The AgentDock architecture follows a **hub-and-spoke model** centered around a unified `Runtime`. It coordinates multiple specialized tool services, handles strict JSON schema validation, and exposes capabilities to AI agents through the **Model Context Protocol (MCP)**.

### The Runtime Hub

The `app.Runtime` struct is the central orchestrator of the system [internal/app/runtime.go:34-55](). It is responsible for the lifecycle of all subsystems, including file operations, command execution, browser automation, and remote NexusDock integration.

#### Initialization & Lifecycle
When `NewRuntime` is called, it initializes the following core components:
*   **Workspace Management**: Enforces path boundaries via `workspace.Workspace` [internal/app/runtime.go:62-65]().
*   **Environment Isolation**: Manages per-skill environment variables using `envstore` [internal/app/runtime.go:66-69]().
*   **Tool Services**: Instantiates internal services like `toolcommand.Service`, `toolfile.Service`, and `toolbrowser.Service` [internal/app/runtime.go:89-99]().
*   **Protocol Gateways**: Initializes the `acp.Manager` for Agent Control Protocol and `mcpclient.Manager` for dynamic MCP server consumption [internal/app/runtime.go:74-77, 110-123]().

#### Runtime Component Wiring
The following diagram illustrates how the `Runtime` bridges Natural Language Space (AI Tool Calls) to the Code Entity Space (Internal Services).

**Runtime Hub-and-Spoke Overview**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AI Agent (LLM)"]
    end

    subgraph "Protocol Layer"
        B["mcp.Server"]
        C["httpx.Serve"]
    end

    subgraph "Code Entity Space: app.Runtime"
        RT["app.Runtime"]
        TS["toolSpecs Registry"]
        VAL["InputValidator"]
        
        RT --> TS
        RT --> VAL
        
        subgraph "Internal Services"
            S1["toolfile.Service"]
            S2["toolcommand.Service"]
            S3["toolbrowser.Service"]
            S4["toolrecall.Service"]
            S5["toolskill.Service"]
        end
        
        RT --> S1
        RT --> S2
        RT --> S3
        RT --> S4
        RT --> S5
    end

    A -- "JSON-RPC (Tool Call)" --> B
    B -- "Call()" --> RT
    RT -- "Dispatch" --> S1
```
**Sources:** [internal/app/runtime.go:34-126](), [internal/app/specs.go:23-33](), [internal/mcp/registry.go:1-5]()

---

### Tool Registration System

AgentDock uses a declarative `ToolSpec` registry to define tools. This system decouples the tool's interface (JSON Schema) from its implementation (Handler).

*   **ToolSpec**: The source of truth for a tool, containing its `Name`, `Description`, `Contract` (Schemas), and `Handler` [internal/app/specs.go:23-33]().
*   **ToolDefinition**: The protocol-facing representation generated from a `ToolSpec`, including `UIBinding` for interactive resources [internal/app/specs.go:43-53]().
*   **ToolAnnotations**: Metadata hints for the AI, such as `ReadOnlyHint` or `DestructiveHint`, to guide safe execution [internal/app/specs.go:35-41]().

#### Execution Pipeline
1.  **Validation**: Every call to `Runtime.Call` first passes through a `toolcontract.InputValidator` compiled from the tool's JSON schema [internal/app/runtime.go:208-212](), [internal/app/specs.go:128-150]().
2.  **Dispatch**: The `Runtime` locates the `ToolHandler` associated with the tool name.
3.  **Execution**: The handler executes, typically delegating to one of the internal services (e.g., `toolfile`).
4.  **Result**: The tool returns a `toolcore.Result` (a `map[string]any`) which is then sent back through the protocol layer [internal/app/runtime.go:214-222]().

**Tool Execution Sequence**
```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant MCP as mcp.Server
    participant RT as app.Runtime
    participant VAL as toolcontract.InputValidator
    participant SVC as Internal Service (e.g. toolfile)

    Agent->>MCP: Call("read_file", {path: "..."})
    MCP->>RT: Call(ctx, "read_file", args)
    RT->>VAL: validateToolArguments("read_file", args)
    Note over VAL: Enforces strict JSON Schema
    VAL-->>RT: OK
    RT->>SVC: files.Read(ctx, args)
    SVC-->>RT: toolcore.Result
    RT-->>MCP: Result
    MCP-->>Agent: JSON-RPC Response
```
**Sources:** [internal/app/runtime.go:208-223](), [internal/app/specs.go:128-150](), [internal/app/runtime_validation_test.go:12-19]()

---

### Core Capabilities & Subsystems

The architecture is partitioned into several specialized areas, detailed in the child pages:

| Subsystem | Responsibility | Details |
| :--- | :--- | :--- |
| **Runtime & Registry** | Central dispatch, schema validation, and tool lifecycle. | [Runtime & Tool Registry](#2.1) |
| **Protocol Layer** | Implementation of the Model Context Protocol (MCP) for transport. | [MCP Server & Protocol Layer](#2.2) |
| **HTTP & Auth** | Serving the API, handling OAuth2 PKCE flows, and security middleware. | [HTTP Server, Auth & OAuth](#2.3) |
| **Interactive UI** | Bridging tools to rich HTML/Template-based interactive resources. | [MCP Apps & UI Resources](#2.4) |

#### Structured Context (`agentdock_context`)
A unique feature of the architecture is the `agentdock_context` tool. Instead of a flat prompt, it provides a structured index of the environment, including available `Skills`, `DynamicMCP` servers, and `Recall` (memory) items [internal/app/agentdock_context.go:15-36](). This serves as the "bootstrap" for the AI agent to understand its current capabilities and constraints [internal/app/agentdock_context.go:95-104]().

**Sources:** [internal/app/agentdock_context.go:15-104](), [internal/app/runtime.go:84-99]()

---

