<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 7 Tool, Trigger and Plugin Ecosystem · fetched 2026-11-13 -->

# Tool, Trigger and Plugin Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/controllers/console/workspace/tool_providers.py](api/controllers/console/workspace/tool_providers.py)
- [api/core/mcp/client/sse_client.py](api/core/mcp/client/sse_client.py)
- [api/core/mcp/client/streamable_client.py](api/core/mcp/client/streamable_client.py)
- [api/core/mcp/mcp_client.py](api/core/mcp/mcp_client.py)
- [api/core/mcp/session/base_session.py](api/core/mcp/session/base_session.py)
- [api/core/mcp/session/client_session.py](api/core/mcp/session/client_session.py)
- [api/core/tools/__base/tool_provider.py](api/core/tools/__base/tool_provider.py)
- [api/core/tools/entities/api_entities.py](api/core/tools/entities/api_entities.py)
- [api/core/tools/mcp_tool/provider.py](api/core/tools/mcp_tool/provider.py)
- [api/core/tools/mcp_tool/tool.py](api/core/tools/mcp_tool/tool.py)
- [api/core/tools/tool_manager.py](api/core/tools/tool_manager.py)
- [api/core/workflow/human_input_adapter.py](api/core/workflow/human_input_adapter.py)
- [api/services/tools/api_tools_manage_service.py](api/services/tools/api_tools_manage_service.py)
- [api/services/tools/builtin_tools_manage_service.py](api/services/tools/builtin_tools_manage_service.py)
- [api/services/tools/mcp_tools_manage_service.py](api/services/tools/mcp_tools_manage_service.py)
- [api/services/tools/tools_transform_service.py](api/services/tools/tools_transform_service.py)
- [api/services/tools/workflow_tools_manage_service.py](api/services/tools/workflow_tools_manage_service.py)
- [api/tests/tool_fixtures.py](api/tests/tool_fixtures.py)
- [api/tests/unit_tests/controllers/console/workspace/test_tool_providers.py](api/tests/unit_tests/controllers/console/workspace/test_tool_providers.py)
- [api/tests/unit_tests/core/tools/test_tool_manager.py](api/tests/unit_tests/core/tools/test_tool_manager.py)
- [api/tests/unit_tests/core/workflow/test_human_input_adapter.py](api/tests/unit_tests/core/workflow/test_human_input_adapter.py)
- [api/tests/unit_tests/services/tools/test_builtin_tools_manage_service.py](api/tests/unit_tests/services/tools/test_builtin_tools_manage_service.py)
- [api/tests/unit_tests/services/tools/test_tools_transform_service.py](api/tests/unit_tests/services/tools/test_tools_transform_service.py)

</details>



## Purpose and Scope

This page maps Dify’s tool, trigger, and plugin ecosystem at a high level. It introduces the provider categories and their relationship to management and execution code, while leaving implementation details to the child pages. The tool manager imports controllers for built-in, API, workflow, MCP, and plugin providers, and the workspace controller exposes management services for several of these categories [api/core/tools/tool_manager.py:24-53](), [api/controllers/console/workspace/tool_providers.py:75-82]().

For details, see:
- [Tool Provider Types and Architecture](#7.1) — `ToolManager`, provider controllers, tool engine, and provider types.
- [Built-in and API Tool Integration](#7.2) — Built-in and custom API tools, credentials, transformations, and runtime creation.
- [MCP Protocol Integration](#7.3) — MCP clients, transports, server endpoints, and authentication.
- [Plugin Daemon and Execution Environment](#7.4) — Plugin execution, installation, isolation, marketplace integration, and migration.
- [Trigger Providers, Subscriptions and Webhooks](#7.5) — Trigger services, OAuth credentials, webhooks, scheduled triggers, and workflow trigger logs.

**Sources:** [api/core/tools/tool_manager.py:24-53](), [api/controllers/console/workspace/tool_providers.py:75-82]()

## Provider Categories and Code Map

`ToolManager` is the central lookup point for provider controllers. It keeps a cache of hard-coded built-in providers and can resolve a provider through `PluginToolManager` when it is not in that cache [api/core/tools/tool_manager.py:104-110](), [api/core/tools/tool_manager.py:117-154](), [api/core/tools/tool_manager.py:157-183](). The manager imports controller and tool classes for built-in, API, workflow, MCP, and plugin providers [api/core/tools/tool_manager.py:24-53](). The workspace controller also defines provider list types including `builtin`, `api`, `workflow`, and `mcp` [api/controllers/console/workspace/tool_providers.py:98-100]().

**Diagram: Provider names mapped to `ToolManager` code entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        BuiltIn["Built-in tools"]
        ApiTools["API tools"]
        WorkflowTools["Workflow tools"]
        McpTools["MCP tools"]
        PluginTools["Plugin tools"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Manager["ToolManager"]
        BuiltinController["BuiltinToolProviderController"]
        ApiController["ApiToolProviderController"]
        WorkflowController["WorkflowToolProviderController"]
        McpController["MCPToolProviderController"]
        PluginController["PluginToolProviderController"]
        PluginManager["PluginToolManager"]
    end

    BuiltIn --> Manager
    ApiTools --> Manager
    WorkflowTools --> Manager
    McpTools --> Manager
    PluginTools --> Manager
    Manager --> BuiltinController
    Manager --> ApiController
    Manager --> WorkflowController
    Manager --> McpController
    Manager --> PluginController
    PluginController --> PluginManager
```

**Sources:** [api/core/tools/tool_manager.py:24-53](), [api/core/tools/tool_manager.py:104-110](), [api/core/tools/tool_manager.py:157-183]()

## Management and Execution at a Glance

Workspace tool-provider management connects console requests to category-specific services, including `BuiltinToolManageService`, `ApiToolManageService`, `MCPToolManageService`, and `WorkflowToolManageService` [api/controllers/console/workspace/tool_providers.py:75-82](). `ToolTransformService` adapts provider and tool data for API-facing entities; its provider icon handling distinguishes built-in, API, workflow, MCP, and plugin categories [api/services/tools/tools_transform_service.py:40-71]().

**Diagram: Console management and MCP invocation mapped to code entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Console["Workspace tool-provider management"]
        RemoteServer["Remote MCP server"]
        AppInvocation["Tool invocation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        WorkspaceController["controllers/console/workspace/tool_providers.py"]
        BuiltinService["BuiltinToolManageService"]
        ApiService["ApiToolManageService"]
        WorkflowService["WorkflowToolManageService"]
        McpService["MCPToolManageService"]
        TransformService["ToolTransformService"]
        McpTool["MCPTool._invoke"]
        AuthClient["MCPClientWithAuthRetry"]
    end

    Console --> WorkspaceController
    WorkspaceController --> BuiltinService
    WorkspaceController --> ApiService
    WorkspaceController --> WorkflowService
    WorkspaceController --> McpService
    BuiltinService --> TransformService
    ApiService --> TransformService
    WorkflowService --> TransformService
    McpService --> TransformService
    AppInvocation --> McpTool
    McpTool --> AuthClient
    AuthClient --> RemoteServer
```

**Sources:** [api/controllers/console/workspace/tool_providers.py:75-82](), [api/services/tools/tools_transform_service.py:40-71](), [api/core/tools/mcp_tool/tool.py:57-96](), [api/services/tools/mcp_tools_manage_service.py:79-87]()

## 7.1. Tool Provider Types and Architecture

The tool layer has a shared manager and provider-controller pattern: `ToolManager` imports the provider-specific controller classes and exposes provider lookup methods [api/core/tools/tool_manager.py:24-53](), [api/core/tools/tool_manager.py:117-154](). For the provider taxonomy, controller interface, tool engine, and provider-specific files, see [Tool Provider Types and Architecture](#7.1).

**Sources:** [api/core/tools/tool_manager.py:24-53](), [api/core/tools/tool_manager.py:104-154]()

## 7.2. Built-in and API Tool Integration

Built-in tools and API tools have separate management services. `BuiltinToolManageService` resolves built-in providers and lists their tools; `ApiToolManageService` parses API schemas into tool bundles and manages API providers [api/services/tools/builtin_tools_manage_service.py:44-45](), [api/services/tools/builtin_tools_manage_service.py:91-113](), [api/services/tools/api_tools_manage_service.py:60-70](). For credentials, runtime creation, and transformations, see [Built-in and API Tool Integration](#7.2).

**Sources:** [api/services/tools/builtin_tools_manage_service.py:44-45](), [api/services/tools/builtin_tools_manage_service.py:91-113](), [api/services/tools/api_tools_manage_service.py:60-70]()

## 7.3. MCP Protocol Integration

MCP has provider management and tool invocation components. `MCPToolManageService` looks up persisted providers using tenant-scoped identifiers, while `MCPTool._invoke` delegates remote invocation and converts MCP content into Dify tool messages [api/services/tools/mcp_tools_manage_service.py:79-87](), [api/core/tools/mcp_tool/tool.py:57-108](). For client transports, server endpoints, and authentication flows, see [MCP Protocol Integration](#7.3).

**Sources:** [api/services/tools/mcp_tools_manage_service.py:79-87](), [api/services/tools/mcp_tools_manage_service.py:110-127](), [api/core/tools/mcp_tool/tool.py:82-108]()

## 7.4. Plugin Daemon and Execution Environment

Plugin-backed providers participate in tool lookup through `PluginToolManager`. When a provider is not found among the hard-coded providers, `ToolManager.get_builtin_provider` attempts plugin-provider lookup [api/core/tools/tool_manager.py:132-154](). For daemon behavior, installation, isolation, marketplace integration, and migration, see [Plugin Daemon and Execution Environment](#7.4).

**Sources:** [api/core/tools/tool_manager.py:132-154](), [api/core/tools/tool_manager.py:157-183]()

## 7.5. Trigger Providers, Subscriptions and Webhooks

Trigger management is a related integration area, separate from the tool-provider lookup path. The workspace tool-provider controller imports trigger-related implementation details only indirectly through the broader application; the files provided here do not show trigger service behavior. For trigger providers, subscriptions, OAuth handling, webhook endpoints, scheduled triggers, and workflow trigger logs, see [Trigger Providers, Subscriptions and Webhooks](#7.5).

**Sources:** [api/controllers/console/workspace/tool_providers.py:75-82]()

---

