<!-- source: DeepWiki mcp.deepwiki.com · repo uvwt/agentdock · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-installer.yml](.github/workflows/windows-installer.yml)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cmd/agentdock/main.go](cmd/agentdock/main.go)
- [desktop/windows/control-panel/App.xaml.cs](desktop/windows/control-panel/App.xaml.cs)
- [desktop/windows/control-panel/MainWindow.xaml](desktop/windows/control-panel/MainWindow.xaml)
- [desktop/windows/control-panel/MainWindow.xaml.cs](desktop/windows/control-panel/MainWindow.xaml.cs)
- [desktop/windows/control-panel/Models/RuntimeModels.cs](desktop/windows/control-panel/Models/RuntimeModels.cs)
- [desktop/windows/control-panel/Services/RuntimeService.cs](desktop/windows/control-panel/Services/RuntimeService.cs)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/acp/manager_test.go](internal/acp/manager_test.go)
- [internal/acp/process.go](internal/acp/process.go)
- [internal/acp/process_initialize_test.go](internal/acp/process_initialize_test.go)
- [internal/acp/sessions.go](internal/acp/sessions.go)
- [internal/app/evolution.go](internal/app/evolution.go)
- [internal/app/mcp_apps.go](internal/app/mcp_apps.go)
- [internal/app/specs.go](internal/app/specs.go)
- [internal/auth/oauth.go](internal/auth/oauth.go)
- [internal/auth/oauth_test.go](internal/auth/oauth_test.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/config_test.go](internal/config/config_test.go)
- [internal/evolution/client.go](internal/evolution/client.go)
- [internal/evolution/service.go](internal/evolution/service.go)
- [internal/evolution/service_test.go](internal/evolution/service_test.go)
- [internal/evolution/types.go](internal/evolution/types.go)
- [internal/httpx/oauth_flow_test.go](internal/httpx/oauth_flow_test.go)
- [internal/httpx/runtime_api.go](internal/httpx/runtime_api.go)
- [internal/httpx/server.go](internal/httpx/server.go)
- [internal/httpx/server_test.go](internal/httpx/server_test.go)
- [internal/mcp/apps.go](internal/mcp/apps.go)
- [internal/mcp/apps_test.go](internal/mcp/apps_test.go)
- [internal/mcp/registry.go](internal/mcp/registry.go)
- [internal/mcp/registry_test.go](internal/mcp/registry_test.go)
- [internal/mcp/server.go](internal/mcp/server.go)
- [internal/mcp/server_test.go](internal/mcp/server_test.go)
- [internal/nexusbridge/client.go](internal/nexusbridge/client.go)
- [internal/nexusbridge/client_test.go](internal/nexusbridge/client_test.go)
- [internal/process/process_unix.go](internal/process/process_unix.go)
- [internal/publicartifacts/store.go](internal/publicartifacts/store.go)
- [internal/publicartifacts/store_test.go](internal/publicartifacts/store_test.go)
- [internal/taskstate/evolution.go](internal/taskstate/evolution.go)
- [internal/taskstate/store.go](internal/taskstate/store.go)
- [internal/taskstate/store_test.go](internal/taskstate/store_test.go)
- [internal/taskstate/template.go](internal/taskstate/template.go)
- [internal/tool/acp/actions.go](internal/tool/acp/actions.go)
- [internal/tool/command/close.go](internal/tool/command/close.go)
- [internal/tool/command/command.go](internal/tool/command/command.go)
- [internal/tool/command/session/runner.go](internal/tool/command/session/runner.go)
- [internal/tool/command/session/session.go](internal/tool/command/session/session.go)
- [internal/tool/command/session/session_test.go](internal/tool/command/session/session_test.go)
- [internal/tool/command/session/session_windows_test.go](internal/tool/command/session/session_windows_test.go)
- [internal/tool/recall/memory.go](internal/tool/recall/memory.go)
- [internal/tool/recall/recall.go](internal/tool/recall/recall.go)
- [internal/tool/task/service.go](internal/tool/task/service.go)
- [packaging/windows/AgentDock.iss](packaging/windows/AgentDock.iss)
- [packaging/windows/includes/code.iss](packaging/windows/includes/code.iss)
- [scripts/install/install.ps1](scripts/install/install.ps1)
- [scripts/install/launch-windows-process.ps1](scripts/install/launch-windows-process.ps1)
- [scripts/test/test-install-windows.ps1](scripts/test/test-install-windows.ps1)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used within the AgentDock codebase. It serves as a reference for onboarding engineers to understand the mapping between natural language requirements and code entities.

## Core System Concepts

### ACP (Agent Control Protocol)
A protocol allowing AgentDock to host local coding-agent adapters (e.g., for Claude or Codex). It manages agent lifecycles and permission prompts.
*   **Code Pointers:**
    *   `internal/acp/manager.go` (Manager implementation)
    *   `internal/acp/process.go` (JSON-RPC process handling)
    *   `internal/acp/sessions.go` (Session state management)
*   **Relevant Tools:** `acp_session`, `acp_prompt`, `acp_interaction`.

### AgentDock Home (`AgentDockHome`)
The primary directory for internal state, configuration, and session data. Defaults to `~/.agentdock`.
*   **Implementation:** Initialized and normalized in `internal/config/config.go` [internal/config/config.go:153-155]().
*   **Security:** Enforced as a private directory via `securepath.EnsurePrivate` [internal/config/config.go:181-183]().

### MCP (Model Context Protocol)
The primary communication layer used to expose AgentDock tools to AI clients (like ChatGPT or Claude).
*   **Implementation:** Uses the `github.com/modelcontextprotocol/go-sdk/mcp` package [internal/mcp/server.go:15]().
*   **Server Entity:** `mcp.Server` handles tool registration and transport [internal/mcp/server.go:21-26]().

### NexusDock
A remote coordination service that AgentDock can pair with for multi-device synchronization and long-term memory.
*   **Code Pointers:** `internal/nexusbridge/client.go` handles the WebSocket connection.
*   **Availability:** Certain tools (e.g., `recall_search`, `private_note_manage`) are only available when `NexusEndpoint` is configured [internal/app/specs.go:152](), [internal/mcp/registry_test.go:160-176]().

---

## Code Entity Mapping

The following diagrams bridge the gap between high-level concepts and the specific Go structs and functions that implement them.

### Diagram 1: Tool Registration & Execution Flow
This diagram shows how a `ToolSpec` defined in the codebase becomes an executable tool in the MCP server.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Tool Requirement"]
        B["Tool Capability"]
    end

    subgraph "Code Entity Space (internal/app)"
        C["ToolSpec struct"]
        D["ToolHandler func"]
        E["ToolDefinition struct"]
    end

    subgraph "Protocol Space (internal/mcp)"
        F["mcp.Server.registerTool()"]
        G["mcpsdk.Tool"]
    end

    A --> C
    B --> D
    C -- "definition(cfg)" --> E
    D -- "Bound to" --> C
    E -- "Passed to" --> F
    F -- "Wraps into" --> G
```
**Sources:** [internal/app/specs.go:23-53](), [internal/mcp/server.go:117-143]()

### Diagram 2: Configuration Lifecycle
How environment variables are transformed into a validated system state.

```mermaid
graph LR
    subgraph "Environment Space"
        ENV["AGENTDOCK_* Env Vars"]
    end

    subgraph "Logic Space (internal/config)"
        FE["FromEnv()"]
        CONF["Config struct"]
        NORM["Normalize()"]
        VAL["ValidateAuth()"]
    end

    ENV --> FE
    FE --> CONF
    CONF --> NORM
    NORM --> VAL
    VAL -- "Ready" --> Runtime["app.NewRuntime(cfg)"]
```
**Sources:** [internal/config/config.go:62-143](), [internal/config/config.go:145-208]()

---

## Technical Terms & Definitions

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Artifact** | A file generated or published by a tool for public/remote access. | `internal/publicartifacts/store.go` |
| **Bearer Token** | A static string used for HTTP Authorization when OAuth is disabled. | `internal/config/config.go:37` |
| **CDP** | Chrome DevTools Protocol, used for browser automation. | `internal/config/config.go:47` |
| **Contract Hash** | A SHA256 hash of all tool definitions to ensure client/server sync. | `internal/mcp/server.go:80-86` |
| **Destructive Hint**| A safety annotation indicating a tool can modify or delete data. | `internal/app/specs.go:38` |
| **EnvStore** | Per-skill environment variable isolation mechanism. | `internal/app/specs.go:186-187` |
| **MCP App** | A rich UI resource (HTML/JS) served via MCP for interactive widgets. | `internal/mcp/apps.go:14-20` |
| **Recall** | The subsystem responsible for long-term memory and card storage. | `internal/tool/recall/recall.go` |
| **Runtime** | The central hub managing tool dispatch and lifecycle. | `internal/app/runtime.go` (referenced in [internal/mcp/server.go:22]()) |
| **Skill** | A packaged set of tools or extensions for AgentDock. | `internal/app/specs.go:185-208` |
| **ToolSpec** | The internal registry entry for a tool, including its handler and schema. | `internal/app/specs.go:23-33` |

---

## Data Flow: Tool Call Dispatch

When an AI agent calls a tool, the request flows through several layers of validation and transformation:

1.  **Transport Layer:** `mcpsdk.StreamableHTTPHandler` receives the request [internal/mcp/server.go:44]().
2.  **Protocol Layer:** `mcp.Server.callTool` unmarshals arguments and logs the start [internal/mcp/server.go:145-154]().
3.  **Application Layer:** `app.Runtime.Call` validates the input against the JSON schema and dispatches to the `ToolHandler` [internal/mcp/server.go:155]().
4.  **Result Envelope:** The handler's output is wrapped in a `toolEnvelope` which handles structured content and image conversion [internal/mcp/server.go:162](), [internal/mcp/server_test.go:130-148]().

**Sources:**
*   `internal/mcp/server.go`
*   `internal/app/specs.go`
*   `internal/config/config.go`
*   `internal/httpx/server.go`