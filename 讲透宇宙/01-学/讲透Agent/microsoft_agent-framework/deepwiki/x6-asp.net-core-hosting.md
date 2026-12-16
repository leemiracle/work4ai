<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page ASP.NET Core Hosting · fetched 2026-11-13 -->

# ASP.NET Core Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotnet/samples/04-hosting/af-hosting/README.md](dotnet/samples/04-hosting/af-hosting/README.md)
- [dotnet/samples/05-end-to-end/A2AClientServer/A2AServer/Program.cs](dotnet/samples/05-end-to-end/A2AClientServer/A2AServer/Program.cs)
- [dotnet/samples/05-end-to-end/A2AClientServer/A2AServer/README.md](dotnet/samples/05-end-to-end/A2AClientServer/A2AServer/README.md)
- [dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.AgentHost/Program.cs](dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.AgentHost/Program.cs)
- [dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.Web/OpenAIChatCompletionsAgentClient.cs](dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.Web/OpenAIChatCompletionsAgentClient.cs)
- [dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.Web/OpenAIResponsesAgentClient.cs](dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.Web/OpenAIResponsesAgentClient.cs)
- [dotnet/src/Microsoft.Agents.AI.A2A/Extensions/A2AAIContentExtensions.cs](dotnet/src/Microsoft.Agents.AI.A2A/Extensions/A2AAIContentExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.A2A/Extensions/ChatMessageExtensions.cs](dotnet/src/Microsoft.Agents.AI.A2A/Extensions/ChatMessageExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AAgentHandler.cs](dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AAgentHandler.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AHostingJsonUtilities.cs](dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AHostingJsonUtilities.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2ARunDecisionContext.cs](dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2ARunDecisionContext.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AServerRegistrationOptions.cs](dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AServerRegistrationOptions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AServerServiceCollectionExtensions.cs](dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AServerServiceCollectionExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/AgentRunMode.cs](dotnet/src/Microsoft.Agents.AI.Hosting.A2A/AgentRunMode.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/ArtifactStreamWriter.cs](dotnet/src/Microsoft.Agents.AI.Hosting.A2A/ArtifactStreamWriter.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/Converters/MessageConverter.cs](dotnet/src/Microsoft.Agents.AI.Hosting.A2A/Converters/MessageConverter.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/IsolationKeyScopedTaskStore.cs](dotnet/src/Microsoft.Agents.AI.Hosting.A2A/IsolationKeyScopedTaskStore.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/ChatCompletions/AIAgentChatCompletionsProcessor.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/ChatCompletions/AIAgentChatCompletionsProcessor.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/ChatCompletions/AgentResponseExtensions.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/ChatCompletions/AgentResponseExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/ChatCompletions/Converters/ChatClientAgentRunOptionsConverter.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/ChatCompletions/Converters/ChatClientAgentRunOptionsConverter.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/ChatCompletions/Models/Tool.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/ChatCompletions/Models/Tool.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Conversations/IsolationKeyScopedAgentConversationIndex.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Conversations/IsolationKeyScopedAgentConversationIndex.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Conversations/IsolationKeyScopedConversationStorage.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Conversations/IsolationKeyScopedConversationStorage.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/EndpointRouteBuilderExtensions.ChatCompletions.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/EndpointRouteBuilderExtensions.ChatCompletions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/EndpointRouteBuilderExtensions.Conversations.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/EndpointRouteBuilderExtensions.Conversations.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/EndpointRouteBuilderExtensions.Responses.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/EndpointRouteBuilderExtensions.Responses.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/IsolationKeyResolver.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/IsolationKeyResolver.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/OpenAIChatCompletionRequestInfo.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/OpenAIChatCompletionRequestInfo.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/OpenAIChatCompletionsMapOptions.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/OpenAIChatCompletionsMapOptions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/OpenAIResponseRequestInfo.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/OpenAIResponseRequestInfo.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/OpenAIResponsesMapOptions.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/OpenAIResponsesMapOptions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/AIAgentResponseExecutor.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/AIAgentResponseExecutor.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/Converters/ItemResourceConversions.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/Converters/ItemResourceConversions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/HostedAgentResponseExecutor.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/HostedAgentResponseExecutor.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/IResponseExecutor.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/IResponseExecutor.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/IResponsesService.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/IResponsesService.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/InMemoryResponsesService.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/InMemoryResponsesService.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/OpenAIResponseRequestInfoBuilder.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/OpenAIResponseRequestInfoBuilder.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/ResponseErrorCodes.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/ResponseErrorCodes.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/ResponsesHttpHandler.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/ResponsesHttpHandler.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/ServiceCollectionExtensions.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/ServiceCollectionExtensions.cs)
- [dotnet/tests/Microsoft.Agents.AI.A2A.UnitTests/Extensions/A2AAIContentExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.A2A.UnitTests/Extensions/A2AAIContentExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.A2A.UnitTests/Extensions/ChatMessageExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.A2A.UnitTests/Extensions/ChatMessageExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/A2AAgentHandlerTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/A2AAgentHandlerTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/A2AEndpointRouteBuilderExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/A2AEndpointRouteBuilderExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/A2AServerServiceCollectionExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/A2AServerServiceCollectionExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/AgentRunModeTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/AgentRunModeTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/Converters/MessageConverterTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/Converters/MessageConverterTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/IsolationKeyScopedTaskStoreTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/IsolationKeyScopedTaskStoreTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/ConformanceTestBase.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/ConformanceTestBase.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/ConformanceTraces/ChatCompletions/tools/request.json](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/ConformanceTraces/ChatCompletions/tools/request.json)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/ConformanceTraces/ChatCompletions/tools/response.json](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/ConformanceTraces/ChatCompletions/tools/response.json)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/EndpointRouteBuilderExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/EndpointRouteBuilderExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/InMemoryResponsesServiceStreamingTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/InMemoryResponsesServiceStreamingTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/InMemoryResponsesServiceTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/InMemoryResponsesServiceTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests.csproj](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests.csproj)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIChatCompletionsConformanceTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIChatCompletionsConformanceTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIConversationsIsolationTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIConversationsIsolationTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIHttpApiIntegrationTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIHttpApiIntegrationTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIMapOptionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIMapOptionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIResponseRequestInfoBuilderTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIResponseRequestInfoBuilderTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIResponsesAgentCompatibilityTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIResponsesAgentCompatibilityTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIResponsesAgentResolutionIntegrationTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIResponsesAgentResolutionIntegrationTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIResponsesIntegrationTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIResponsesIntegrationTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIResponsesIsolationTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIResponsesIsolationTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/TestHelpers.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/TestHelpers.cs)
- [python/packages/devui/tests/devui/test_execution.py](python/packages/devui/tests/devui/test_execution.py)

</details>



This page documents the hosting infrastructure for AI agents in ASP.NET Core applications within the Microsoft Agent Framework. It covers core dependency injection (DI) patterns, OpenAI Responses protocol hosting (including `InMemoryResponsesService` and `HostedAgentResponseExecutor`), the **AG-UI** protocol integration, **Agent-to-Agent (A2A)** protocol integration via `Microsoft.Agents.AI.Hosting.A2A.AspNetCore` and `Microsoft.Agents.AI.Hosting.A2A`, and hosting workflows as executable endpoints.

## Overview and Architecture

The Microsoft Agent Framework provides a first-class hosting experience for .NET applications. By leveraging standard ASP.NET Core abstractions like `IServiceCollection` and `IEndpointRouteBuilder`, developers can expose agents as scalable HTTP services supporting multiple interaction protocols (AG-UI, OpenAI Responses API, and A2A).

**Key Hosting Components**:
- **`IHostedAgentBuilder`**: A fluent interface for configuring agents, tools, and session stores within the DI container [dotnet/src/Microsoft.Agents.AI.Hosting/IHostedAgentBuilder.cs:1-25]().
- **OpenAI Responses Hosting**: Maps OpenAI Responses API endpoints to hosted agents via `HostedAgentResponseExecutor`, `AIAgentResponseExecutor`, and `InMemoryResponsesService` [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/HostedAgentResponseExecutor.cs:16-20](), [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/AIAgentResponseExecutor.cs:18-21](), [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/InMemoryResponsesService.cs:20-22]().
- **AG-UI Protocol Integration**: Adapter layer connecting agents to frontends via Server-Sent Events (SSE) using `AGUIEndpointRouteBuilderExtensions.MapAGUIServer` [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/AGUIEndpointRouteBuilderExtensions.cs:33-50]().
- **A2A Protocol Support**: Standardized cross-agent communication via `A2AServerServiceCollectionExtensions` and `A2AAgentHandler` [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AAgentHandler.cs:16-22](), [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AServerServiceCollectionExtensions.cs:16-21]().

Title: "ASP.NET Core Hosting Architecture"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["FrontendOrClientSDK"] -->|"HTTPRequest"| AspNetCore["WebApplicationServer"]
    end

    subgraph "Code_Entity_Space"
        AspNetCore -->|"RouteMapping"| EndpointBuilder["AGUIEndpointRouteBuilderExtensions.MapAGUIServer"]
        EndpointBuilder -->|"ResolveKeyedService"| Agent["AIAgentKeyedService"]
        Agent -->|"ExecuteRun"| Executor["HostedAgentResponseExecutor"]
        Executor -->|"ChatClientDelegation"| ChatClient["IChatClient"]
    end

    style User stroke-dasharray: 5 5
    style AspNetCore stroke-dasharray: 5 5
```

Sources: [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AAgentHandler.cs:16-22](), [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AServerServiceCollectionExtensions.cs:16-21](), [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/AGUIEndpointRouteBuilderExtensions.cs:33-50](), [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/HostedAgentResponseExecutor.cs:16-20](), [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/InMemoryResponsesService.cs:20-22]()

## Dependency Injection, Configuration, and Isolation

Agents are registered using the `AddAIAgent` extension method [dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.AgentHost/Program.cs:56-60](). This creates a keyed service registration, ensuring that multiple agents can coexist in the same application without configuration collisions.

Title: "DI Registration Mapping and Isolation"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ClientRequest["AuthenticatedClientRequest"] -->|"HTTPPOST"| WebHost["WebApplicationBuilder"]
    end

    subgraph "Code_Entity_Space"
        WebHost -->|"RegisterServer"| AddServer["A2AServerServiceCollectionExtensions.AddA2AServer"]
        AddServer -->|"WrapStores"| ScopeStore["IsolationKeyScopedTaskStore"]
        ScopeStore -->|"ResolveKey"| KeyProvider["AgentIsolationKeyProvider"]
    end

    style ClientRequest stroke-dasharray: 5 5
    style WebHost stroke-dasharray: 5 5
```

### Configuring Agents, Tools, and State
The `IHostedAgentBuilder` allows chaining configuration for tools and state:

- **Tool Isolation**: Tools are registered as keyed services using the agent's name, preventing an agent from accidentally using tools intended for another [dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.AgentHost/Program.cs:61-62]().
- **Session Management**: Developers can register an `AgentSessionStore` (e.g., `WithInMemorySessionStore` or `WithAzureBlobSessionStore`) to persist conversation state across requests [dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.AgentHost/Program.cs:68-81]().
- **Multi-User Isolation**: Hosts serving multiple users must register an `AgentIsolationKeyProvider` or configure `IsolationKeyScopedAgentSessionStoreOptions` to scope sessions and tasks by principal [dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.AgentHost/Program.cs:32-50](), [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/IsolationKeyScopedTaskStore.cs:1-30]().

Sources: [dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.AgentHost/Program.cs:13-81](), [dotnet/src/Microsoft.Agents.AI.Hosting/IHostedAgentBuilder.cs:1-25](), [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/IsolationKeyScopedTaskStore.cs:1-30]()

## OpenAI Responses Protocol Hosting

The framework provides ASP.NET Core hosting support for the OpenAI Responses API protocol through `Microsoft.Agents.AI.Hosting.OpenAI`. This allows clients using standard OpenAI Responses SDK clients (`ResponsesClient`) to communicate directly with local `AIAgent` instances [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIResponsesIntegrationTests.cs:23-26]().

### Key Components
- **`HostedAgentResponseExecutor`**: Routes incoming requests to hosted `AIAgent` services based on `agent.name` or `metadata["entity_id"]`. Resolves agents from keyed DI services [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/HostedAgentResponseExecutor.cs:16-20]().
- **`AIAgentResponseExecutor`**: Executes responses locally using a specific `AIAgent` instance [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/AIAgentResponseExecutor.cs:14-18]().
- **`InMemoryResponsesService`**: Provides an in-memory implementation of the responses service supporting thread-safe execution, background processing, caching, and stream event publication [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/InMemoryResponsesService.cs:16-25]().
- **`OpenAIResponsesMapOptions`**: Controls how incoming request settings are mapped to `AgentRunOptions` [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/OpenAIResponsesMapOptions.cs:15-18]().

### Request Mapping and Validation
`HostedAgentResponseExecutor` and `AIAgentResponseExecutor` validate incoming requests via `ValidateRequestAsync`, checking agent presence, session requirements, and run options mapping [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/HostedAgentResponseExecutor.cs:46-118](), [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/AIAgentResponseExecutor.cs:54-69]().

Title: "OpenAI Responses Execution Flow"
```mermaid
sequenceDiagram
    participant Client as "OpenAIResponsesSDKClient"
    participant Endpoint as "ASPNETCoreResponsesEndpoint"
    participant Executor as "HostedAgentResponseExecutor"
    participant Agent as "AIAgentKeyedService"

    Client->>Endpoint: POST /responses (CreateResponse)
    Endpoint->>Executor: ValidateRequestAsync(request)
    Executor->>Executor: Extract agent name from agent.name / metadata["entity_id"]
    Executor->>Agent: Resolve keyed AIAgent service
    Endpoint->>Executor: ExecuteAsync(context, request, history)
    Executor->>Agent: RunStreamingAsync(messages, options)
    Agent-->>Executor: StreamingResponseUpdate
    Executor-->>Endpoint: StreamingResponseEvent (SSE)
    Endpoint-->>Client: Streaming Response / Complete Response
```

Sources: [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/HostedAgentResponseExecutor.cs:1-150](), [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/AIAgentResponseExecutor.cs:1-129](), [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/InMemoryResponsesService.cs:16-131](), [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIResponsesIntegrationTests.cs:23-26]()

## AG-UI Protocol Integration

The AG-UI protocol enables seamless connectivity to web frontends via Server-Sent Events (SSE) using `AGUIEndpointRouteBuilderExtensions` [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/AGUIEndpointRouteBuilderExtensions.cs:24-33]().

- **Endpoint Routing**: `app.MapAGUIServer(AgentName, "/path")` maps the agent to an HTTP endpoint with request-scoped session store resolution [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/AGUIEndpointRouteBuilderExtensions.cs:54-108]().
- **Streaming**: Supports streaming updates via underlying chat response update extensions (`AsAGUIEventStreamAsync`), emitting lifecycle events and output text deltas [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/AGUIEndpointRouteBuilderExtensions.cs:28-32]().
- **Human-in-the-Loop**: Natively supports tool approval mechanisms, allowing servers to pause execution for user approval and resume upon receiving resolution messages [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/ToolCallingTests.cs:1-40]().

Sources: [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/AGUIEndpointRouteBuilderExtensions.cs:24-108](), [dotnet/tests/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.IntegrationTests/ToolCallingTests.cs:1-40]()

## Agent-to-Agent (A2A) Protocol Hosting

The framework supports the A2A protocol in ASP.NET Core via `Microsoft.Agents.AI.Hosting.A2A.AspNetCore` and `Microsoft.Agents.AI.Hosting.A2A`, allowing agents to communicate across service boundaries [dotnet/samples/05-end-to-end/A2AClientServer/A2AServer/Program.cs:3-13]().

- **Server Registration**: Utilizes `A2AServerServiceCollectionExtensions.AddA2AServer` extension methods provided in dependency injection to configure and expose hosted agents over the A2A protocol [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AServerServiceCollectionExtensions.cs:54-61]().
- **Agent Handler**: `A2AAgentHandler` bridges an `AIAgent` to the A2A protocol by translating incoming requests via `MessageConverter` and managing task execution, cancellation, and background response handling [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AAgentHandler.cs:16-75](), [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/Converters/MessageConverter.cs:58-72]().

Title: "A2A ASP.NET Core Hosting Flow"
```mermaid
sequenceDiagram
    participant App as "LocalApplication"
    participant Server as "A2AServer"
    participant Handler as "A2AAgentHandler"
    participant Agent as "AIHostAgent"

    App->>Server: POST /a2a/messages (JSON-RPC / HTTP)
    Server->>Handler: ExecuteAsync(RequestContext, AgentEventQueue, CancellationToken)
    Handler->>Agent: GetOrCreateSessionAsync(contextId)
    Handler->>Agent: RunStreamingAsync(...)
    Agent-->>Handler: ResponseUpdates
    Handler-->>Server: AgentEventQueue / Task Updates
    Server-->>App: A2A Message / Task Response
```

Sources: [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AAgentHandler.cs:16-75](), [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AServerServiceCollectionExtensions.cs:54-86](), [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/Converters/MessageConverter.cs:58-72](), [dotnet/samples/05-end-to-end/A2AClientServer/A2AServer/Program.cs:3-13]()

## Hosting Workflows as Agents in ASP.NET Core

Workflows can be exposed as standard agents, enabling complex multi-agent logic and graph-based pipelines to appear as a single conversational entity within ASP.NET Core applications [dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.AgentHost/Program.cs:134-147]().

- **State Persistence**: Conversations and execution steps can be integrated with `AgentSessionStore` implementations (such as Azure Blob Storage or in-memory stores) to maintain state across requests [dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.AgentHost/Program.cs:64-81]().
- **Hierarchical Composition**: Wrapped workflows can be hosted behind any protocol endpoint (AG-UI, OpenAI Responses, or A2A) interchangeably with standard chat-client-backed agents [dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.AgentHost/Program.cs:115-147](), [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/HostedAgentResponseExecutor.cs:16-20]().

Sources: [dotnet/samples/05-end-to-end/AgentWebChat/AgentWebChat.AgentHost/Program.cs:64-147](), [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/HostedAgentResponseExecutor.cs:16-20]()

---

