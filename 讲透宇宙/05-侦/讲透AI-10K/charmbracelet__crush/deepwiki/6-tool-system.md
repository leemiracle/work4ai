<!-- source: DeepWiki mcp.deepwiki.com · repo charmbracelet/crush · page 6 Tool System · fetched 2026-11-19 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/empty_media.go](internal/agent/empty_media.go)
- [internal/agent/empty_media_test.go](internal/agent/empty_media_test.go)
- [internal/agent/tools/context_test.go](internal/agent/tools/context_test.go)
- [internal/agent/tools/download.go](internal/agent/tools/download.go)
- [internal/agent/tools/edit.go](internal/agent/tools/edit.go)
- [internal/agent/tools/fetch.go](internal/agent/tools/fetch.go)
- [internal/agent/tools/fetch_test.go](internal/agent/tools/fetch_test.go)
- [internal/agent/tools/glob_test.go](internal/agent/tools/glob_test.go)
- [internal/agent/tools/ls.go](internal/agent/tools/ls.go)
- [internal/agent/tools/mcp/empty_media_test.go](internal/agent/tools/mcp/empty_media_test.go)
- [internal/agent/tools/multiedit.go](internal/agent/tools/multiedit.go)
- [internal/agent/tools/multiedit_test.go](internal/agent/tools/multiedit_test.go)
- [internal/agent/tools/rg.go](internal/agent/tools/rg.go)
- [internal/agent/tools/sourcegraph.go](internal/agent/tools/sourcegraph.go)
- [internal/agent/tools/tools.go](internal/agent/tools/tools.go)
- [internal/agent/tools/view.go](internal/agent/tools/view.go)
- [internal/agent/tools/view_test.go](internal/agent/tools/view_test.go)
- [internal/agent/tools/write.go](internal/agent/tools/write.go)
- [internal/agent/tools/write_permission_test.go](internal/agent/tools/write_permission_test.go)
- [internal/filepathext/filepath.go](internal/filepathext/filepath.go)
- [internal/filepathext/filepath_test.go](internal/filepathext/filepath_test.go)

</details>



## Purpose and Scope

The Tool System provides the mechanism by which AI agents interact with code, files, shell commands, and external services. Tools are structured functions that agents can invoke during conversation turns, enabling autonomous code editing, diagnostics retrieval, web scraping, and other operations. This page covers the core tool architecture, registration lifecycle, execution model, and permission integration. 

For specific tool implementations, see the child pages:
- [Shell Tool](#6.1)
- [File System Tools](#6.2)
- [Search Tools](#6.3)
- [LSP Integration](#6.4)
- [MCP Integration](#6.5)
- [Network Tools](#6.6)
- [Agent Tool](#6.7)
- [Task Management Tool](#6.8)
- [Question Tool](#6.9)
- [Diagnostic Tools](#6.10)

Sources: [internal/agent/tools/tools.go:1-70]()

---

## Core Architecture

Tools in Crush implement the `fantasy.AgentTool` interface from the Fantasy AI framework [internal/agent/tools/edit.go:63-64](). The coordinator (`internal/agent/coordinator.go`) is responsible for building and filtering tools based on agent configuration, while `SessionAgent` instances receive tools during initialization and invoke them when the LLM requests tool use.

```mermaid
graph TB
    subgraph "Code Entity Space: Tool Construction"
        Coordinator["coordinator.buildTools"]
        AgentCfg["config.Agent"]
        NewBashTool["NewBashTool"]
        NewEditTool["NewEditTool"]
        NewViewTool["NewViewTool"]
    end

    subgraph "Code Entity Space: Framework Interface"
        AgentTool["fantasy.AgentTool"]
        Info["Info"]
        Execute["Execute"]
    end

    subgraph "Code Entity Space: Services & Context"
        Permissions["permission.Service"]
        LSPManager["lsp.Manager"]
        FileTracker["filetracker.Service"]
        CtxKeys["SessionIDContextKey"]
    end

    Coordinator --> AgentCfg
    Coordinator --> NewBashTool
    Coordinator --> NewEditTool
    Coordinator --> NewViewTool
    NewBashTool --> Permissions
    NewEditTool --> LSPManager
    NewEditTool --> FileTracker
    
    NewBashTool --> AgentTool
    NewEditTool --> AgentTool
    NewViewTool --> AgentTool

    AgentTool --> Info
    AgentTool --> Execute
    Execute --> CtxKeys
    Execute --> Permissions
```
*Figure 1: Bridging natural language concept of tool orchestration to code entities like `coordinator.buildTools`, `fantasy.AgentTool`, and `permission.Service`.*

Sources: [internal/agent/coordinator.go:401-491](), [internal/agent/tools/tools.go:14-29](), [internal/agent/tools/edit.go:57-104]()

---

## Tool Registration Lifecycle

Tool registration occurs during coordinator initialization and can be updated dynamically via model management methods. The coordinator maintains separate tool sets for different agent types, integrating native tools alongside dynamically discovered Model Context Protocol (MCP) tools (`[internal/agent/tools/mcp-tools.go:23-38]()`).

```mermaid
sequenceDiagram
    participant App
    participant Coordinator as "coordinator"
    participant Builder as "buildTools"
    participant Constructors as "ToolConstructors"
    participant Agent as "SessionAgent"

    App->>Coordinator: "NewCoordinator"
    Coordinator->>Builder: "buildAgent"
    Builder->>Builder: "buildTools"
    Builder->>Constructors: "NewBashTool / NewEditTool / NewViewTool"
    Builder->>Builder: "Filter by AllowedTools"
    Builder->>Builder: "Append GetMCPTools"
    Builder-->>Coordinator: "[]fantasy.AgentTool"
    Coordinator->>Agent: "SetTools"
```
*Figure 2: Tool registration sequence showing how `buildTools` instantiates and filters tool instances before assignment to the session agent.*

Sources: [internal/agent/coordinator.go:77-116](), [internal/agent/coordinator.go:401-491](), [internal/agent/tools/mcp-tools.go:23-38]()

---

## Tool Execution Model & Context Propagation

Tools execute in response to LLM tool call requests during the agent streaming loop. The agent handles tool calls through Fantasy's callback system, updating persistence stores with tool call records and results. Tools receive contextual information through Go's `context.Context` mechanism (`SessionIDContextKey`, `MessageIDContextKey`, `SupportsImagesContextKey`, `ModelNameContextKey`, `ChannelContextKey`) defined in `[internal/agent/tools/tools.go:14-33]()`.

```mermaid
graph LR
    subgraph "Code Entity Space: Execution Flow"
        Run["sessionAgent.Run"]
        PrepareStep["PrepareStep"]
        Ctx["context.Context"]
        Execute["AgentTool.Execute"]
    end

    subgraph "Code Entity Space: Context Helpers"
        GetSession["GetSessionFromContext"]
        GetMsg["GetMessageFromContext"]
        GetImg["GetSupportsImagesFromContext"]
        GetModel["GetModelNameFromContext"]
        GetChannel["GetChannelFromContext"]
    end

    Run --> PrepareStep
    PrepareStep --> Ctx
    Ctx --> Execute
    Execute --> GetSession
    Execute --> GetMsg
    Execute --> GetImg
    Execute --> GetModel
    Execute --> GetChannel
```
*Figure 3: Context propagation from session runner to tool execution via helper getters.*

Sources: [internal/agent/agent.go:227-305](), [internal/agent/tools/tools.go:14-62]()

---

## Permission Integration

Tools that perform potentially dangerous operations integrate with the permission system via `permission.Service` (`[internal/permission/permission.go]()`). When a tool requires authorization, it calls `permissions.Request()`. If the user denies the request via the UI, the tool returns a standard denied response (`[internal/agent/tools/tools.go:80-84]()`).

```mermaid
graph TD
    Request["permission.Service.Request"]
    Skip["Skip Mode Active?"]
    Allowlist["Tool Allowed?"]
    Hook["Hook Approved?"]
    Session["Session Auto-Approved?"]
    Prompt["Publish PermissionRequest to UI"]

    Request --> Skip
    Skip -- "Yes" --> Grant["Granted = true"]
    Skip -- "No" --> Allowlist
    Allowlist -- "Yes" --> Grant
    Allowlist -- "No" --> Hook
    Hook -- "Yes" --> Grant
    Hook -- "No" --> Session
    Session -- "Yes" --> Grant
    Session -- "No" --> Prompt
```
*Figure 4: Permission evaluation flow in `permission.Service`.*

Sources: [internal/permission/permission.go:181-242](), [internal/agent/tools/tools.go:78-84]()

---

## Summary of Tool Categories

For detailed information on each tool subsystem, refer to the respective child pages:
- **Shell Tool**: Bash execution, background jobs, POSIX emulation (`[internal/agent/tools/bash.go]()`, see [Shell Tool](#6.1))
- **File System Tools**: View, write, edit, multiedit, download (`[internal/agent/tools/edit.go]()`, see [File System Tools](#6.2))
- **Search Tools**: Glob, grep, ripgrep (`[internal/agent/tools/rg.go]()`, see [Search Tools](#6.3))
- **LSP Integration**: Diagnostics, references, symbols, definition (`[internal/agent/tools/lsp.go]()`, see [LSP Integration](#6.4))
- **MCP Integration**: Model Context Protocol servers and resources (`[internal/agent/tools/mcp/tools.go]()`, see [MCP Integration](#6.5))
- **Network Tools**: HTTP fetch, web fetch, web search (`[internal/agent/tools/fetch.md.tpl]()`, see [Network Tools](#6.6))
- **Agent Tool**: Sub-agent spawning and agentic fetch (`[internal/agent/tools/agent.go]()`, see [Agent Tool](#6.7))
- **Task Management Tool**: Todo list tracking (`[internal/agent/tools/todos.go]()`, see [Task Management Tool](#6.8))
- **Question Tool**: Interactive question forms (`[internal/agent/tools/question.go]()`, see [Question Tool](#6.9))
- **Diagnostic Tools**: `crush_info` and `crush_logs` (`[internal/agent/tools/info.go]()`, see [Diagnostic Tools](#6.10))

Sources: [internal/agent/coordinator.go:401-491](), [internal/agent/tools/tools.go:1-119]()

---

