<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Azure Functions Integration · fetched 2026-11-13 -->

# Azure Functions Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotnet/eng/MSBuild/Shared.props](dotnet/eng/MSBuild/Shared.props)
- [dotnet/samples/05-end-to-end/AGUIClientServer/AGUIDojoServer/ChatClientAgentFactory.cs](dotnet/samples/05-end-to-end/AGUIClientServer/AGUIDojoServer/ChatClientAgentFactory.cs)
- [dotnet/samples/05-end-to-end/AGUIClientServer/AGUIDojoServer/Program.cs](dotnet/samples/05-end-to-end/AGUIClientServer/AGUIDojoServer/Program.cs)
- [dotnet/samples/05-end-to-end/AGUIClientServer/AGUIServer/AGUIServer.csproj](dotnet/samples/05-end-to-end/AGUIClientServer/AGUIServer/AGUIServer.csproj)
- [dotnet/samples/05-end-to-end/AGUIClientServer/AGUIServer/Program.cs](dotnet/samples/05-end-to-end/AGUIClientServer/AGUIServer/Program.cs)
- [dotnet/samples/05-end-to-end/AGUIClientServer/README.md](dotnet/samples/05-end-to-end/AGUIClientServer/README.md)
- [dotnet/src/Microsoft.Agents.AI.DevUI/Microsoft.Agents.AI.DevUI.csproj](dotnet/src/Microsoft.Agents.AI.DevUI/Microsoft.Agents.AI.DevUI.csproj)
- [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/AGUIEndpointRouteBuilderExtensions.cs](dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/AGUIEndpointRouteBuilderExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.csproj](dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.csproj)
- [dotnet/src/Microsoft.Agents.AI.Hosting/AIHostAgent.cs](dotnet/src/Microsoft.Agents.AI.Hosting/AIHostAgent.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting/AgentHostingServiceCollectionExtensions.cs](dotnet/src/Microsoft.Agents.AI.Hosting/AgentHostingServiceCollectionExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting/HostApplicationBuilderAgentExtensions.cs](dotnet/src/Microsoft.Agents.AI.Hosting/HostApplicationBuilderAgentExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting/HostApplicationBuilderWorkflowExtensions.cs](dotnet/src/Microsoft.Agents.AI.Hosting/HostApplicationBuilderWorkflowExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting/HostedAgentBuilder.cs](dotnet/src/Microsoft.Agents.AI.Hosting/HostedAgentBuilder.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting/HostedAgentBuilderExtensions.cs](dotnet/src/Microsoft.Agents.AI.Hosting/HostedAgentBuilderExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting/HostedWorkflowBuilderExtensions.cs](dotnet/src/Microsoft.Agents.AI.Hosting/HostedWorkflowBuilderExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting/IHostedAgentBuilder.cs](dotnet/src/Microsoft.Agents.AI.Hosting/IHostedAgentBuilder.cs)
- [dotnet/src/Microsoft.Agents.AI.Mem0/Microsoft.Agents.AI.Mem0.csproj](dotnet/src/Microsoft.Agents.AI.Mem0/Microsoft.Agents.AI.Mem0.csproj)
- [dotnet/src/Shared/HostedAgents/HostedAgentResolution.cs](dotnet/src/Shared/HostedAgents/HostedAgentResolution.cs)
- [dotnet/src/Shared/IntegrationTests/README.md](dotnet/src/Shared/IntegrationTests/README.md)
- [dotnet/tests/AgentConformance.IntegrationTests/Support/Constants.cs](dotnet/tests/AgentConformance.IntegrationTests/Support/Constants.cs)
- [dotnet/tests/AgentConformance.IntegrationTests/Support/TestConfiguration.cs](dotnet/tests/AgentConformance.IntegrationTests/Support/TestConfiguration.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/BasicStreamingTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/BasicStreamingTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/ForwardedPropertiesTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/ForwardedPropertiesTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests.csproj](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests.csproj)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/SessionPersistenceTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/SessionPersistenceTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/SharedStateTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/SharedStateTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/ToolCallingTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/ToolCallingTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests/AGUIEndpointRouteBuilderExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests/AGUIEndpointRouteBuilderExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests/AGUIRequestScopedAgentTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests/AGUIRequestScopedAgentTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests.csproj](dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.UnitTests.csproj)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/AgentHostingServiceCollectionExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/AgentHostingServiceCollectionExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.UnitTests/AgentHostingServiceCollectionExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.UnitTests/AgentHostingServiceCollectionExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.UnitTests/HostApplicationBuilderAgentExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.UnitTests/HostApplicationBuilderAgentExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.UnitTests/HostApplicationBuilderWorkflowExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.UnitTests/HostApplicationBuilderWorkflowExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.UnitTests/HostedAgentBuilderToolsExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.UnitTests/HostedAgentBuilderToolsExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Workflows.UnitTests/TestEchoAgent.cs](dotnet/tests/Microsoft.Agents.AI.Workflows.UnitTests/TestEchoAgent.cs)

</details>



This page details hosting agents and workflows on Azure Functions using `Microsoft.Agents.AI.Hosting` and specialized integration packages [dotnet/src/Microsoft.Agents.AI.Hosting/AgentHostingServiceCollectionExtensions.cs:25-35](). The framework provides patterns for HTTP-triggered agents, durable orchestrations with workflow persistence, and Model Context Protocol (MCP) hosting [dotnet/src/Microsoft.Agents.AI.Hosting/HostApplicationBuilderWorkflowExtensions.cs:29-50]().

Sources: [dotnet/src/Microsoft.Agents.AI.Hosting/AgentHostingServiceCollectionExtensions.cs:25-35](), [dotnet/src/Microsoft.Agents.AI.Hosting/HostApplicationBuilderWorkflowExtensions.cs:29-50]()

## Overview

Azure Functions provides a serverless compute platform for running agents with automatic scaling and consumption-based billing. The Agent Framework supports two primary deployment models:

1. **HTTP-Triggered Agents**: Direct agent invocations via HTTP endpoints using standard Function triggers [dotnet/src/Microsoft.Agents.AI.Hosting/AgentHostingServiceCollectionExtensions.cs:25-35]().
2. **Durable Orchestrations**: Multi-agent workflows with checkpoint persistence and state management using Durable Task Framework [dotnet/src/Microsoft.Agents.AI.Hosting/HostApplicationBuilderWorkflowExtensions.cs:29-50]().

The integration includes specialized support for long-running workflows, human-in-the-loop (HITL) interactions, and hosting agents as keyed services within the dependency injection (DI) container [dotnet/src/Microsoft.Agents.AI.Hosting/AgentHostingServiceCollectionExtensions.cs:107-115]().

Sources: [dotnet/src/Microsoft.Agents.AI.Hosting/AgentHostingServiceCollectionExtensions.cs:1-120](), [dotnet/src/Microsoft.Agents.AI.Hosting/HostApplicationBuilderWorkflowExtensions.cs:1-51]()

## Package Architecture

### Core Hosting Packages

The Azure Functions integration relies on specialized hosting and task management packages:

| Package | Purpose |
| :--- | :--- |
| `Microsoft.Agents.AI.Hosting` | Base hosting abstractions and `IHostedAgentBuilder` for DI registration [dotnet/src/Microsoft.Agents.AI.Hosting/Microsoft.Agents.AI.Hosting.csproj:1-30]() |
| `Microsoft.Agents.AI.Hosting.AzureStorage` | Provides Azure Blob Storage implementation for `AgentSessionStore` [dotnet/src/Microsoft.Agents.AI.Hosting.AzureStorage/Microsoft.Agents.AI.Hosting.AzureStorage.csproj:1-20]() |
| `Microsoft.Agents.AI.Workflows.Declarative.Mcp` | Provides MCP server integration for declarative workflows and handlers like `DefaultMcpToolHandler` [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/DefaultMcpToolHandler.cs:35-55]() |

Sources: [dotnet/src/Microsoft.Agents.AI.Hosting/Microsoft.Agents.AI.Hosting.csproj:1-47](), [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/DefaultMcpToolHandler.cs:35-90]()

### Hosting Entity Mapping

Diagram: Hosting Entity Mapping

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language / Configuration"]
        AgentName["AgentName"] --> KeyedService["KeyedService"]
        Instructions["Instructions"] --> ChatClientAgent["ChatClientAgent"]
    end
    
    subgraph CodeEntitySpace ["Code Entities"]
        KeyedService --> |"resolved by"| AddAIAgent["AgentHostingServiceCollectionExtensions.AddAIAgent"]
        AddAIAgent --> |"creates"| ChatClientAgentInst["ChatClientAgent"]
        ChatClientAgentInst --> |"uses"| IChatClient["IChatClient"]
        ChatClientAgentInst --> |"manages"| AITool["AITool"]
    end
    
    subgraph HostingSpace ["Hosting Infrastructure"]
        IHostedAgentBuilder["IHostedAgentBuilder"] --> |"configures"| WithAITool["HostedAgentBuilderExtensions.WithAITool"]
        HostedSessionStore["HostedSessionStore"] --> AgentSessionStore["AgentSessionStore"]
    end
```

Sources: [dotnet/src/Microsoft.Agents.AI.Hosting/AgentHostingServiceCollectionExtensions.cs:25-35](), [dotnet/src/Microsoft.Agents.AI.Hosting/HostedAgentBuilderExtensions.cs:63-92](), [dotnet/src/Microsoft.Agents.AI.Hosting/HostedAgentBuilderExtensions.cs:43-45]()

## Durable Workflow Integration

The integration allows workflows to be registered as keyed services, enabling stateful execution within host environments like Azure Functions [dotnet/src/Microsoft.Agents.AI.Hosting/HostApplicationBuilderWorkflowExtensions.cs:29-47]().

### Workflow Registration

Workflows are registered using a unique name and a factory delegate [dotnet/src/Microsoft.Agents.AI.Hosting/HostApplicationBuilderWorkflowExtensions.cs:29-33]().

- **Keyed Registration**: Workflows are added as `KeyedService` using the workflow name as the key [dotnet/src/Microsoft.Agents.AI.Hosting/HostApplicationBuilderWorkflowExtensions.cs:35-40]().
- **Workflow as Agent**: A registered workflow can be exposed as an `AIAgent` using the `AddAsAIAgent` extension [dotnet/src/Microsoft.Agents.AI.Hosting/HostedWorkflowBuilderExtensions.cs:34-47]().
- **Validation**: The framework ensures the workflow name returned by the factory matches the registration key [dotnet/src/Microsoft.Agents.AI.Hosting/HostApplicationBuilderWorkflowExtensions.cs:41-44]().

Diagram: Workflow Hosting Mapping

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Workflow Configuration"]
        WorkflowName["WorkflowName"] --> KeyedWorkflow["KeyedWorkflow"]
    end
    
    subgraph CodeEntitySpace ["Workflow Code Entities"]
        KeyedWorkflow --> |"registered by"| AddWorkflow["HostApplicationBuilderWorkflowExtensions.AddWorkflow"]
        AddWorkflow --> |"creates"| WorkflowInst["Workflow"]
        WorkflowInst --> |"exposed as agent"| AddAsAIAgent["HostedWorkflowBuilderExtensions.AddAsAIAgent"]
    end
```

Sources: [dotnet/src/Microsoft.Agents.AI.Hosting/HostApplicationBuilderWorkflowExtensions.cs:29-50](), [dotnet/src/Microsoft.Agents.AI.Hosting/HostedWorkflowBuilderExtensions.cs:20-48]()

## Model Context Protocol (MCP) Hosting

Model Context Protocol integration allows agents and workflows running in Azure Functions to discover and invoke tools hosted on remote MCP servers.

### Default MCP Tool Handler

The `DefaultMcpToolHandler` class implements `IMcpToolHandler` using the MCP C# SDK to handle dynamic tool discovery (`tools/list`) and invocation [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/DefaultMcpToolHandler.cs:35-45]().

- **Per-Server Authentication**: Supports an optional `httpClientProvider` callback that returns a pre-configured `HttpClient` for each server [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/DefaultMcpToolHandler.cs:47-78]().
- **Session Caching**: When no custom client provider is supplied, MCP client sessions are cached by server URL, label, connection name, and header hashes [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/DefaultMcpToolHandler.cs:48-51]().

Diagram: MCP Tool Invocation Flow

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Tool Request"]
        ToolName["ToolName"] --> InvokeToolAsync["DefaultMcpToolHandler.InvokeToolAsync"]
    end

    subgraph CodeEntitySpace ["MCP Execution"]
        InvokeToolAsync --> CreateClientAsync["DefaultMcpToolHandler.CreateClientAsync"]
        CreateClientAsync --> ClientConnection["ClientConnection"]
        ClientConnection --> McpClient["McpClient"]
    end
```

Sources: [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/DefaultMcpToolHandler.cs:35-135]()

## Request and Response Flow

Diagram: Request Processing for Hosted Agents

```mermaid
sequenceDiagram
    participant Host as "Host (e.g. Azure Function)"
    participant DI as "Dependency Injection"
    participant Agent as "ChatClientAgent"
    participant Store as "AgentSessionStore"

    Host->>DI: GetRequiredKeyedService<AIAgent>("agent-name")
    DI-->>Agent: Instance (resolved with IChatClient & AITools)
    Host->>Agent: RunAsync(session, message)
    Agent->>Store: GetSessionAsync(sessionId)
    Store-->>Agent: AgentSession (loaded)
    Agent->>Agent: Process message with ChatClient
    Agent->>Store: SaveSessionAsync(session)
    Agent-->>Host: Response
```

Sources: [dotnet/src/Microsoft.Agents.AI.Hosting/AgentHostingServiceCollectionExtensions.cs:25-78](), [dotnet/src/Microsoft.Agents.AI.Hosting/HostedAgentBuilderExtensions.cs:63-90]()

---

