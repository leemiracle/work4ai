<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page A2A Implementation · fetched 2026-11-19 -->

# A2A Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/IResponsesService.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/Responses/IResponsesService.cs)
- [dotnet/tests/Microsoft.Agents.AI.A2A.UnitTests/Extensions/A2AAIContentExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.A2A.UnitTests/Extensions/A2AAIContentExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.A2A.UnitTests/Extensions/ChatMessageExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.A2A.UnitTests/Extensions/ChatMessageExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/A2AAgentHandlerTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/A2AAgentHandlerTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/A2AEndpointRouteBuilderExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/A2AEndpointRouteBuilderExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/A2AServerServiceCollectionExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/A2AServerServiceCollectionExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/AgentRunModeTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/AgentRunModeTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/Converters/MessageConverterTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/Converters/MessageConverterTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/IsolationKeyScopedTaskStoreTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.A2A.UnitTests/IsolationKeyScopedTaskStoreTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/EndpointRouteBuilderExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/EndpointRouteBuilderExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIHttpApiIntegrationTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIHttpApiIntegrationTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIResponsesAgentResolutionIntegrationTests.cs](dotnet/tests/Microsoft.Agents.AI.Hosting.OpenAI.UnitTests/OpenAIResponsesAgentResolutionIntegrationTests.cs)
- [python/packages/hosting-a2a/AGENTS.md](python/packages/hosting-a2a/AGENTS.md)
- [python/packages/hosting-a2a/README.md](python/packages/hosting-a2a/README.md)
- [python/packages/hosting-a2a/agent_framework_hosting_a2a/__init__.py](python/packages/hosting-a2a/agent_framework_hosting_a2a/__init__.py)
- [python/packages/hosting-a2a/agent_framework_hosting_a2a/_adapters.py](python/packages/hosting-a2a/agent_framework_hosting_a2a/_adapters.py)
- [python/packages/hosting-a2a/agent_framework_hosting_a2a/_conversion.py](python/packages/hosting-a2a/agent_framework_hosting_a2a/_conversion.py)
- [python/packages/hosting-a2a/tests/hosting_a2a/test_adapters.py](python/packages/hosting-a2a/tests/hosting_a2a/test_adapters.py)
- [python/packages/hosting-a2a/tests/hosting_a2a/test_conversion.py](python/packages/hosting-a2a/tests/hosting_a2a/test_conversion.py)
- [python/samples/04-hosting/a2a/README.md](python/samples/04-hosting/a2a/README.md)
- [python/samples/04-hosting/a2a/a2a_server.http](python/samples/04-hosting/a2a/a2a_server.http)
- [python/samples/04-hosting/a2a/a2a_server.py](python/samples/04-hosting/a2a/a2a_server.py)
- [python/samples/04-hosting/a2a/agent_framework_to_a2a.py](python/samples/04-hosting/a2a/agent_framework_to_a2a.py)
- [python/samples/04-hosting/a2a/invoice_data.py](python/samples/04-hosting/a2a/invoice_data.py)
- [python/samples/04-hosting/a2a/requirements.txt](python/samples/04-hosting/a2a/requirements.txt)

</details>



## Purpose and Scope

This document details the implementation of Agent-to-Agent (A2A) communication within both the .NET and Python environments of the Microsoft Agent Framework. It explains how to host framework agents as A2A-compliant servers using ASP.NET Core and Starlette/FastAPI, manage the task execution lifecycle, handle session persistence, and translate between native framework run objects and protocol-level A2A messages.

Sources: [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/Microsoft.Agents.AI.Hosting.A2A.csproj:1-10](), [python/samples/04-hosting/a2a/README.md:3-9]()

## Package Architecture

### .NET Packages

The .NET A2A ecosystem is modularized across core protocol support, hosting integrations, and ASP.NET Core extension wrappers:

| Package | Purpose |
|---------|---------|
| `Microsoft.Agents.AI.A2A` | Core client and session protocol primitives for communicating with remote A2A agents. |
| `Microsoft.Agents.AI.Hosting.A2A` | Hosting integration providing `A2AAgentHandler`, `A2AServer`, and task storage mapping for `AIAgent`. |
| `Microsoft.Agents.AI.Hosting.A2A.AspNetCore` | ASP.NET Core routing extensions (`MapA2AHttpJson`, `MapA2AJsonRpc`) to expose agents over HTTP. |

Sources: [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/Microsoft.Agents.AI.Hosting.A2A.csproj:1-25]()

### Python Packages

The Python implementation separates raw execution logic, protocol definitions, and hosting conversion helpers:

| Package | Purpose |
|---------|---------|
| `a2a-sdk` | Underlying protocol implementation (JSON-RPC transport, base types, and request contexts). |
| `agent-framework-hosting-a2a` | Conversion adapters (`AgentA2AAdapter`) bridging native agent execution streams and A2A parts. |

Sources: [python/samples/04-hosting/a2a/README.md:5-9](), [python/samples/04-hosting/a2a/agent_framework_to_a2a.py:24-24]()

Sources for section: [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/Microsoft.Agents.AI.Hosting.A2A.csproj:1-25](), [python/samples/04-hosting/a2a/README.md:3-9]()

## .NET Implementation

### Server Registration and Dependency Injection

In .NET applications, agents are exposed as A2A servers by registering them in the dependency injection container via `A2AServerServiceCollectionExtensions` [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AServerServiceCollectionExtensions.cs:16-21](). The registration binds an agent instance or builder name to an `A2AServer` instance [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AServerServiceCollectionExtensions.cs:79-112]().

Title: ".NET A2A Server Registration Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS["HostAgentService"]
        NT["TaskStoreMapping"]
    end
    
    subgraph "CodeEntitySpace"
        Ext["A2AServerServiceCollectionExtensions"]
        Server["A2AServer"]
        Handler["A2AAgentHandler"]
    end
    
    NS -->|"AddA2AServer()"| Ext
    Ext -->|"registers"| Server
    Server -->|"invokes"| Handler
    NT -->|"ITaskStore"| Server
```
Sources: [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AServerServiceCollectionExtensions.cs:79-112](), [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AAgentHandler.cs:21-30]()

### ASP.NET Core Integration

Once registered in the container, A2A endpoints are mapped in ASP.NET Core via endpoint routing extensions such as `MapA2AHttpJson` and `MapA2AJsonRpc` [dotnet/samples/05-end-to-end/A2AClientServer/A2AServer/Program.cs:67-76]().

```csharp
// Register the policy agent with A2A hosting services
builder.AddA2AServer(policyAgent, options => { ... });

var app = builder.Build();

// Expose the agent through A2A protocol bindings
app.MapA2AHttpJson(policyAgent, "/");
app.MapA2AJsonRpc(policyAgent, "/");
app.MapWellKnownAgentCard(policyAgentCard);
```

Sources: [dotnet/samples/05-end-to-end/A2AClientServer/A2AServer/Program.cs:67-86]()

### Execution Logic and Handler

The `A2AAgentHandler` class bridges incoming `RequestContext` events to the underlying agent [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AAgentHandler.cs:21-30](). It handles message execution, task continuations, cancellation via `CancelAsync`, and streaming updates [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AAgentHandler.cs:49-74]().

Title: ".NET Execution Logic Data Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ReqNL["IncomingAgentRequest"]
        EvtNL["TaskEventDispatch"]
    end

    subgraph "CodeEntitySpace"
        Req["RequestContext"]
        Hnd["A2AAgentHandler"]
        Q["AgentEventQueue"]
        Host["AIHostAgent"]
        Upd["TaskUpdater"]
    end
    
    ReqNL -->|"maps to"| Req
    Req -->|"ExecuteAsync()"| Hnd
    Hnd -->|"GetOrCreateSessionAsync()"| Host
    Hnd -->|"RunAsync()"| Host
    Hnd -->|"TaskUpdater"| Upd
    Upd -->|"Enqueue"| Q
    Q -->|"emits"| EvtNL
```
Sources: [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AAgentHandler.cs:21-74](), [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AAgentHandler.cs:124-128]()

Sources for section: [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AServerServiceCollectionExtensions.cs:79-112](), [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AAgentHandler.cs:21-74](), [dotnet/samples/05-end-to-end/A2AClientServer/A2AServer/Program.cs:67-86]()

## Python Implementation

### A2A Executor

The Python implementation provides custom `AgentExecutor` implementations such as `AppAgentExecutor`, which integrate with `AgentA2AAdapter` and helper functions like `a2a_to_run` and `a2a_from_run` [python/samples/04-hosting/a2a/a2a_server.py:57-125](), [python/samples/04-hosting/a2a/agent_framework_to_a2a.py:33-100](). It orchestrates session retrieval, streaming execution, and status updates via `TaskUpdater` [python/samples/04-hosting/a2a/a2a_server.py:63-116]().

Title: "Python A2A Executor Execution Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NLReq["AgentTaskRequest"]
        NLStrm["StreamingExecution"]
    end
    
    subgraph "CodeEntitySpace"
        Exec["AppAgentExecutor"]
        Adapter["AgentA2AAdapter"]
        Updater["TaskUpdater"]
    end
    
    NLReq -->|"execute()"| Exec
    Exec -->|"a2a_to_run()"| Adapter
    Exec -->|"start_work()"| Updater
    NLStrm -->|"stream()"| Exec
```
Sources: [python/samples/04-hosting/a2a/a2a_server.py:57-125](), [python/samples/04-hosting/a2a/agent_framework_to_a2a.py:33-100]()

### FastAPI and Starlette Hosting

Python agents are typically hosted using Starlette or FastAPI applications [python/samples/04-hosting/a2a/a2a_server.py:26-39](). Custom executors like `AppAgentExecutor` coordinate request decoding, task state management, and JSON-RPC dispatching [python/samples/04-hosting/a2a/a2a_server.py:57-116]().

```python
request_handler = DefaultRequestHandler(
    agent_executor=AppAgentExecutor(adapter),
    task_store=InMemoryTaskStore(),
    agent_card=public_agent_card,
)

server = Starlette(
    routes=[
        *create_agent_card_routes(public_agent_card),
        *create_jsonrpc_routes(request_handler, "/"),
    ],
)
```

Sources: [python/samples/04-hosting/a2a/agent_framework_to_a2a.py:134-145]()

### Session Management

Session persistence across A2A interactions is maintained by mapping protocol identifiers (`context_id` and `tenant`) into framework session keys [python/samples/04-hosting/a2a/a2a_server.py:85-86](). The session object manages chat history and continuation state across multiple turn requests [python/samples/04-hosting/a2a/a2a_server.py:85-115]().

Sources: [python/samples/04-hosting/a2a/a2a_server.py:85-115]()

Sources for section: [python/samples/04-hosting/a2a/a2a_server.py:57-125](), [python/samples/04-hosting/a2a/agent_framework_to_a2a.py:33-145]()

## Implementation Parity Summary

| Feature | .NET Implementation | Python Implementation |
|---------|---------------------|-----------------------|
| **Core Handler** | `A2AAgentHandler` [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AAgentHandler.cs:21-25]() | `AppAgentExecutor` [python/samples/04-hosting/a2a/a2a_server.py:57-61]() |
| **Server Registration** | `AddA2AServer` [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AServerServiceCollectionExtensions.cs:54-61]() | `DefaultRequestHandler` with Starlette [python/samples/04-hosting/a2a/agent_framework_to_a2a.py:134-138]() |
| **Routing / Endpoints** | `MapA2AHttpJson` / `MapA2AJsonRpc` [dotnet/samples/05-end-to-end/A2AClientServer/A2AServer/Program.cs:82-83]() | `create_jsonrpc_routes` [python/samples/04-hosting/a2a/agent_framework_to_a2a.py:143-143]() |
| **Task / Session State** | `AgentSessionStore` / `ITaskStore` | `InMemoryTaskStore` / `AgentState` |

Sources: [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AAgentHandler.cs:21-26](), [dotnet/src/Microsoft.Agents.AI.Hosting.A2A/A2AServerServiceCollectionExtensions.cs:54-61](), [dotnet/samples/05-end-to-end/A2AClientServer/A2AServer/Program.cs:82-83](), [python/samples/04-hosting/a2a/a2a_server.py:57-61](), [python/samples/04-hosting/a2a/agent_framework_to_a2a.py:134-143]()

---

