<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · page 11 Advanced Topics · fetched 2026-11-13 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/unreleased/Fixed-20261005-153000.yaml](.changes/unreleased/Fixed-20261005-153000.yaml)
- [core/agent_tool_context.go](core/agent_tool_context.go)
- [core/integration/llm_object_tools_test.go](core/integration/llm_object_tools_test.go)
- [core/integration/llm_test.go](core/integration/llm_test.go)
- [core/integration/mcp_test.go](core/integration/mcp_test.go)
- [core/integration/testdata/workspaces/mcp-greeting/.dagger/modules/test/main.go](core/integration/testdata/workspaces/mcp-greeting/.dagger/modules/test/main.go)
- [core/integration/testdata/workspaces/workspace-addressable-args/.dagger/modules/runner/main.dang](core/integration/testdata/workspaces/workspace-addressable-args/.dagger/modules/runner/main.dang)
- [core/integration/testdata/workspaces/workspace-tool-return/.dagger/modules/swapper/main.dang](core/integration/testdata/workspaces/workspace-tool-return/.dagger/modules/swapper/main.dang)
- [core/llm.go](core/llm.go)
- [core/llm_continuation_test.go](core/llm_continuation_test.go)
- [core/llm_object_tools.go](core/llm_object_tools.go)
- [core/llm_object_tools_test.go](core/llm_object_tools_test.go)
- [core/mcp.go](core/mcp.go)
- [core/mcp_batch_test.go](core/mcp_batch_test.go)
- [core/mcp_media_test.go](core/mcp_media_test.go)
- [core/mcp_test.go](core/mcp_test.go)
- [core/mcpserver.go](core/mcpserver.go)
- [core/mcpserver_media_test.go](core/mcpserver_media_test.go)
- [core/schema/git_agent_address_test.go](core/schema/git_agent_address_test.go)
- [core/schema/llm.go](core/schema/llm.go)
- [core/trace_logs.go](core/trace_logs.go)
- [internal/cmd/dagger/mcp.go](internal/cmd/dagger/mcp.go)

</details>



This page documents advanced features and patterns in Dagger that extend beyond core functionality. These topics cover observability infrastructure, native LLM integration and tooling for AI-powered workflows, cloud-based remote execution, the Workspace system, and Kubernetes deployment via Helm.

## Observability and Telemetry

Dagger includes comprehensive observability infrastructure based on OpenTelemetry. The telemetry system captures traces, logs, and metrics throughout the execution pipeline, from client requests through module execution to container operations.

### Telemetry Architecture

The telemetry system uses a publisher-subscriber pattern to route telemetry data from the engine to clients. The `PubSub` type in the engine server manages these streams [engine/server/session.go:101](), routing them to client-specific SQLite databases managed by `clientdb.DB` [engine/server/server.go:154]().

**Telemetry Flow Diagram**

```mermaid
graph TB
    subgraph "EngineServer [engine/server/server.go]"
        TelemetryPubSub["PubSub"]
        TracesHandler["TracesHandler"]
        LogsHandler["LogsHandler"]
        MetricsHandler["MetricsHandler"]
    end
    
    subgraph "StorageLayer [engine/clientdb]"
        ClientDB["clientdb.DB"]
        DBS["clientdb.DBs"]
    end
    
    subgraph "ClientInterface [engine/client]"
        SSE["TracesSubscribeHandler"]
        TUI["idtuiFrontend"]
    end
    
    TracesHandler --> ClientDB
    LogsHandler --> ClientDB
    MetricsHandler --> ClientDB
    
    DBS --> ClientDB
    ClientDB --> SSE
    SSE --> TUI
```
Sources: [engine/server/session.go:101](), [engine/server/server.go:128-154](), [engine/client/client.go:34-40]()

For details, see [Observability and Telemetry](#11.1).

## LLM Integration and Tooling

Dagger provides native support for Large Language Models (LLMs), allowing them to interact with Dagger modules as tools via the Model Context Protocol (MCP).

### Native LLM Support and MCP

The `LLM` object in Dagger manages model state, history, and the tool-calling environment [core/llm.go:96-121](). Dagger supports multiple providers including Anthropic, OpenAI, Google, Meta, and Mistral [core/llm.go:46-54](). Dagger implements the MCP standard via `core.MCP` to expose environments and bound objects as callable tools [core/mcp.go:87-102]().

**LLM to Code Entity Space**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Prompt["UserPrompt"]
        ToolCall["ToolCallRequest"]
    end

    subgraph "CodeEntitySpace"
        LLMObj["core.LLM"]
        MCPObj["core.MCP"]
        LLMTool["core.LLMTool"]
    end

    Prompt --> LLMObj
    LLMObj --> MCPObj
    MCPObj --> LLMTool
```
Sources: [core/llm.go:96-121](), [core/mcp.go:42-75](), [core/mcp.go:87-102]()

For details, see [LLM Integration and Tooling](#11.2).

## Cloud and Remote Execution

Dagger Cloud enhances the local engine by providing remote caching and execution capabilities. It supports offloading execution to cloud-hosted Dagger Engines and sharing artifact caches across teams and CI environments.

- **Cloud Cache**: Artifacts are stored remotely to speed up builds across different environments [engine/client/client.go:76-81]().
- **Remote Engine**: Execution can be offloaded to cloud-hosted Dagger Engines using `RunnerHost` [engine/client/client.go:100]().

For details, see [Cloud and Remote Execution](#11.3).

## Workspace System

The Workspace system manages the configuration and state of a Dagger project, separating project-level settings (`dagger.toml`) from module-level code configuration (`dagger-module.toml`).

### Workspace Architecture

The `Workspace` object represents a detected boundary in the filesystem [core/workspace.go:40-73](). The engine uses workspace detection to locate project roots and load configured modules [engine/server/session_workspaces.go:87-121]().

**Workspace and Configuration Relationship**

```mermaid
graph TD
    subgraph "Filesystem"
        GitRoot["GitRoot"]
        DaggerConfig["dagger.toml"]
        ModuleSrc["dagger-module.toml"]
    end

    subgraph "DaggerCore"
        Workspace["core.Workspace"]
        MCP["core.MCP"]
    end

    GitRoot --> Workspace
    DaggerConfig --> Workspace
    Workspace --> ModuleSrc
    MCP --> Workspace
```
Sources: [core/workspace.go:40-73](), [engine/server/session_workspaces.go:87-121](), [core/mcp.go:95]()

For details, see [Workspace System](#11.4).

## Helm Deployment

Dagger can be deployed to Kubernetes clusters using a dedicated Helm chart. This supports various engine modes (DaemonSet vs. StatefulSet) and integrates with Dagger Cloud via secrets for caching and telemetry.

For details, see [Helm Deployment](#11.5).

## Child Pages
- [Observability and Telemetry](#11.1)
- [LLM Integration and Tooling](#11.2)
- [Cloud and Remote Execution](#11.3)
- [Workspace System](#11.4)
- [Helm Deployment](#11.5)

---

