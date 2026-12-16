<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Containerized Deployment · fetched 2026-11-13 -->

# Containerized Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotnet/eng/MSBuild/Shared.props](dotnet/eng/MSBuild/Shared.props)
- [dotnet/samples/04-hosting/FoundryHostedAgents/responses/Hosted-AzureSearchRag/.env.example](dotnet/samples/04-hosting/FoundryHostedAgents/responses/Hosted-AzureSearchRag/.env.example)
- [dotnet/samples/04-hosting/FoundryHostedAgents/responses/Hosted-AzureSearchRag/HostedAzureSearchRag.csproj](dotnet/samples/04-hosting/FoundryHostedAgents/responses/Hosted-AzureSearchRag/HostedAzureSearchRag.csproj)
- [dotnet/samples/04-hosting/FoundryHostedAgents/responses/Hosted-AzureSearchRag/Program.cs](dotnet/samples/04-hosting/FoundryHostedAgents/responses/Hosted-AzureSearchRag/Program.cs)
- [dotnet/samples/04-hosting/FoundryHostedAgents/responses/Hosted_Shared_Contributor_Setup/Hosted_Shared_Contributor_Setup.csproj](dotnet/samples/04-hosting/FoundryHostedAgents/responses/Hosted_Shared_Contributor_Setup/Hosted_Shared_Contributor_Setup.csproj)
- [dotnet/samples/05-end-to-end/AGUIClientServer/AGUIDojoServer/ChatClientAgentFactory.cs](dotnet/samples/05-end-to-end/AGUIClientServer/AGUIDojoServer/ChatClientAgentFactory.cs)
- [dotnet/samples/05-end-to-end/AGUIClientServer/AGUIDojoServer/Program.cs](dotnet/samples/05-end-to-end/AGUIClientServer/AGUIDojoServer/Program.cs)
- [dotnet/samples/05-end-to-end/AGUIClientServer/AGUIServer/AGUIServer.csproj](dotnet/samples/05-end-to-end/AGUIClientServer/AGUIServer/AGUIServer.csproj)
- [dotnet/samples/05-end-to-end/AGUIClientServer/AGUIServer/Program.cs](dotnet/samples/05-end-to-end/AGUIClientServer/AGUIServer/Program.cs)
- [dotnet/samples/05-end-to-end/AGUIClientServer/README.md](dotnet/samples/05-end-to-end/AGUIClientServer/README.md)
- [dotnet/src/Microsoft.Agents.AI.DevUI/Microsoft.Agents.AI.DevUI.csproj](dotnet/src/Microsoft.Agents.AI.DevUI/Microsoft.Agents.AI.DevUI.csproj)
- [dotnet/src/Microsoft.Agents.AI.Foundry.Hosting/HostedStoredOutputCompatibility.cs](dotnet/src/Microsoft.Agents.AI.Foundry.Hosting/HostedStoredOutputCompatibility.cs)
- [dotnet/src/Microsoft.Agents.AI.Foundry.Hosting/StoredOutputProbeChatClient.cs](dotnet/src/Microsoft.Agents.AI.Foundry.Hosting/StoredOutputProbeChatClient.cs)
- [dotnet/src/Microsoft.Agents.AI.Foundry.Hosting/VolatileChatHistoryProvider.cs](dotnet/src/Microsoft.Agents.AI.Foundry.Hosting/VolatileChatHistoryProvider.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/AGUIEndpointRouteBuilderExtensions.cs](dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/AGUIEndpointRouteBuilderExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.csproj](dotnet/src/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore/Microsoft.Agents.AI.Hosting.AGUI.AspNetCore.csproj)
- [dotnet/src/Microsoft.Agents.AI.Mem0/Microsoft.Agents.AI.Mem0.csproj](dotnet/src/Microsoft.Agents.AI.Mem0/Microsoft.Agents.AI.Mem0.csproj)
- [dotnet/src/Shared/HostedAgents/HostedAgentResolution.cs](dotnet/src/Shared/HostedAgents/HostedAgentResolution.cs)
- [dotnet/src/Shared/IntegrationTests/README.md](dotnet/src/Shared/IntegrationTests/README.md)
- [dotnet/src/Shared/IntegrationTests/TestSettings.cs](dotnet/src/Shared/IntegrationTests/TestSettings.cs)
- [dotnet/tests/AgentConformance.IntegrationTests/Support/Constants.cs](dotnet/tests/AgentConformance.IntegrationTests/Support/Constants.cs)
- [dotnet/tests/AgentConformance.IntegrationTests/Support/TestConfiguration.cs](dotnet/tests/AgentConformance.IntegrationTests/Support/TestConfiguration.cs)
- [dotnet/tests/Foundry.Hosting.IntegrationTests.TestContainer/Foundry.Hosting.IntegrationTests.TestContainer.csproj](dotnet/tests/Foundry.Hosting.IntegrationTests.TestContainer/Foundry.Hosting.IntegrationTests.TestContainer.csproj)
- [dotnet/tests/Foundry.Hosting.IntegrationTests.TestContainer/Program.cs](dotnet/tests/Foundry.Hosting.IntegrationTests.TestContainer/Program.cs)
- [dotnet/tests/Foundry.Hosting.IntegrationTests/AzureSearchToolAnnotationsHostedAgentTests.cs](dotnet/tests/Foundry.Hosting.IntegrationTests/AzureSearchToolAnnotationsHostedAgentTests.cs)
- [dotnet/tests/Foundry.Hosting.IntegrationTests/Fixtures/AzureSearchToolAnnotationsHostedAgentFixture.cs](dotnet/tests/Foundry.Hosting.IntegrationTests/Fixtures/AzureSearchToolAnnotationsHostedAgentFixture.cs)
- [dotnet/tests/Foundry.Hosting.IntegrationTests/Fixtures/HostedAgentFixture.cs](dotnet/tests/Foundry.Hosting.IntegrationTests/Fixtures/HostedAgentFixture.cs)
- [dotnet/tests/Foundry.Hosting.IntegrationTests/Fixtures/WebSearchAnnotationsHostedAgentFixture.cs](dotnet/tests/Foundry.Hosting.IntegrationTests/Fixtures/WebSearchAnnotationsHostedAgentFixture.cs)
- [dotnet/tests/Foundry.Hosting.IntegrationTests/Foundry.Hosting.IntegrationTests.csproj](dotnet/tests/Foundry.Hosting.IntegrationTests/Foundry.Hosting.IntegrationTests.csproj)
- [dotnet/tests/Foundry.Hosting.IntegrationTests/README.md](dotnet/tests/Foundry.Hosting.IntegrationTests/README.md)
- [dotnet/tests/Foundry.Hosting.IntegrationTests/WebSearchAnnotationsHostedAgentTests.cs](dotnet/tests/Foundry.Hosting.IntegrationTests/WebSearchAnnotationsHostedAgentTests.cs)
- [dotnet/tests/Foundry.Hosting.IntegrationTests/scripts/it-bootstrap-agents.ps1](dotnet/tests/Foundry.Hosting.IntegrationTests/scripts/it-bootstrap-agents.ps1)
- [dotnet/tests/Foundry.Hosting.IntegrationTests/scripts/it-build-image.ps1](dotnet/tests/Foundry.Hosting.IntegrationTests/scripts/it-build-image.ps1)
- [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/AgentFrameworkResponseHandlerTelemetryTests.cs](dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/AgentFrameworkResponseHandlerTelemetryTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/AgentFrameworkResponseHandlerTests.cs](dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/AgentFrameworkResponseHandlerTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/AgentFrameworkResponseHandlerWorkflowTests.cs](dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/AgentFrameworkResponseHandlerWorkflowTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/HostedStoredOutputHealthCheckTests.cs](dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/HostedStoredOutputHealthCheckTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/ServiceCollectionExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/ServiceCollectionExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/WorkflowTestAgents.cs](dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/WorkflowTestAgents.cs)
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
- [dotnet/tests/Microsoft.Agents.AI.Workflows.UnitTests/TestEchoAgent.cs](dotnet/tests/Microsoft.Agents.AI.Workflows.UnitTests/TestEchoAgent.cs)

</details>



## Purpose and Scope
This document explains how to deploy Microsoft Agent Framework applications as Docker containers, focusing on multi-stage build patterns, .NET runtime integration, and orchestration via **.NET Aspire**. It also covers cloud-native hosting patterns for **Azure AI Foundry Hosted Agents** using `AgentFrameworkResponseHandler` [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/AgentFrameworkResponseHandlerTests.cs:40-41](), protocol handling via the Azure AI Responses Server SDK [dotnet/tests/Foundry.Hosting.IntegrationTests.TestContainer/Program.cs:60-61](), and session persistence using container-compatible storage mechanisms.

Sources: [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/AgentFrameworkResponseHandlerTests.cs:40-41](), [dotnet/tests/Foundry.Hosting.IntegrationTests.TestContainer/Program.cs:60-61]()

---

## Container Architecture and Scenario Wiring
The framework's containerization strategy uses Docker multi-stage builds to minimize container image size while providing a complete runtime environment. The framework integrates with **.NET Aspire** to manage distributed dependencies and orchestrate microservices. Test containers (such as the integration test container in `Foundry.Hosting.IntegrationTests.TestContainer`) select agent behavior dynamically at startup using environment variables like `IT_SCENARIO` [dotnet/tests/Foundry.Hosting.IntegrationTests.TestContainer/Program.cs:18-26]().

The following diagram bridges the **Natural Language Space** (deployment intent, configuration variables) to the **Code Entity Space** (runtime entry points and factory methods):

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language & Deployment Specification Space"]
        UserIntent["Deploy Agent Scenario<br/>(e.g., happy-path, tool-calling, resilient-workflow)"]
        EnvVar["Environment Variable<br/>(IT_SCENARIO=happy-path)"]
    end

    subgraph CodeEntitySpace["Code Entity Space (.NET Runtime)"]
        ProgramEntry["Program.cs<br/>Application Entry Point"]
        ScenarioSwitch["Scenario Switch<br/>(Program.cs:34-55)"]
        AgentFactory["Factory Methods<br/>(CreateHappyPathAgent / CreateToolCallingAgent)"]
        AgentInstance["Agent Instance<br/>(AIAgent)"]
    end

    UserIntent --> EnvVar
    EnvVar --> ProgramEntry
    ProgramEntry --> ScenarioSwitch
    ScenarioSwitch --> AgentFactory
    AgentFactory --> AgentInstance
```
Title: Container Architecture and Scenario Wiring Bridge

Sources: [dotnet/tests/Foundry.Hosting.IntegrationTests.TestContainer/Program.cs:18-26](), [dotnet/tests/Foundry.Hosting.IntegrationTests.TestContainer/Program.cs:34-55]()

---

## Azure AI Foundry Hosted Agents & Protocol Bridging
A specialized containerization pattern is used for **Azure AI Foundry Hosted Agents**. These agents are packaged as containers and hosted within the Azure AI Foundry infrastructure, communicating via the `responses` protocol v2.0 [dotnet/tests/Foundry.Hosting.IntegrationTests/scripts/it-bootstrap-agents.ps1:100-101]().

### Implementation Architecture
The bridging between the Azure AI Responses Server SDK and agent-framework `AIAgent` instances is performed by `AgentFrameworkResponseHandler` [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/AgentFrameworkResponseHandlerTests.cs:40-41](). Registration helpers wire up the service collection, health checks, and listen ports [dotnet/tests/Foundry.Hosting.IntegrationTests.TestContainer/Program.cs:60-61]().

| Code Entity | Role |
|-----------|------|
| `AgentFrameworkResponseHandler` | Bridges Azure AI Responses Server SDK with `AIAgent` instances [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/AgentFrameworkResponseHandlerTests.cs:40-41](). |
| `AgentHost` | Registers the response handler, health checks, and session stores on the host builder [dotnet/tests/Foundry.Hosting.IntegrationTests.TestContainer/Program.cs:59-64](). |
| `HostedSessionIsolationKeyProvider` | Resolves per-user identity (e.g., `x-agent-user-id`) to ensure secure session isolation [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/AgentFrameworkResponseHandlerTests.cs:37-37](). |

Sources: [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/AgentFrameworkResponseHandlerTests.cs:37-41](), [dotnet/tests/Foundry.Hosting.IntegrationTests.TestContainer/Program.cs:59-64]()

### Data Flow: Natural Language to Code Entity (Foundry Hosted Agent Bridge)
The following diagram bridges Natural Language requests to the underlying code entities processing hosted agent responses:

```mermaid
sequenceDiagram
    participant NLUser as "Natural Language User / Client"
    participant Gateway as "Foundry Responses Gateway"
    participant Handler as "AgentFrameworkResponseHandler (AgentFrameworkResponseHandler.cs)"
    participant Isolation as "HostedSessionIsolationKeyProvider"
    participant Agent as "AIAgent (AIAgent.cs)"

    NLUser->>Gateway: Natural Language Prompt / Inference Request
    Gateway->>Handler: CreateAsync(CreateResponse request, ResponseContext context)
    Handler->>Isolation: GetKeysAsync(context, request)
    Isolation-->>Handler: Resolved User / Session Context Keys
    Handler->>Agent: RunAsync / RunStreamingAsync
    Agent-->>Handler: AgentResponseUpdate Stream
    Handler-->>Gateway: ResponseStreamEvent Stream
    Gateway-->>NLUser: Streamed Natural Language Response
```
Title: Foundry Hosted Agent Request Processing Flow

Sources: [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/AgentFrameworkResponseHandlerTests.cs:40-41](), [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/AgentFrameworkResponseHandlerTests.cs:49-54]()

---

## Session Persistence and Storage in Containers
In containerized environments, container root filesystems are ephemeral or read-only. The framework provides specialized session stores to persist runtime state (such as workflow checkpoints, pending external requests, and port states) across HTTP requests and process restarts.

- **Session Stores**: Designed for Foundry hosted containers where `HOME` is set, storing serialized session checkpoints under persistent volumes or local fallback directories.
- **Atomic Operations**: State updates and checkpoints are written using robust file I/O patterns to prevent partial reads by concurrent requests.

Sources: [dotnet/tests/Foundry.Hosting.IntegrationTests.TestContainer/Program.cs:34-55]()

---

## Multi-User Isolation and Security in Containerized Environments
When hosting agents in shared containers serving multiple users, session isolation is critical to prevent cross-user data leaks and unauthorized state access.

- **Isolation Key Providers**: Extract tenant and user identifiers from request headers (such as `x-agent-user-id`) [dotnet/tests/Foundry.Hosting.IntegrationTests/README.md:49-52]().
- **Validation**: Resumed sessions are validated against live request headers to detect tampering or cross-user leakage, ensuring that session context remains strictly scoped to the authenticated principal.

Sources: [dotnet/tests/Foundry.Hosting.IntegrationTests/README.md:49-52]()

---

## .NET Aspire Orchestration and DevUI Aggregation
For distributed agent applications, **.NET Aspire** provides orchestration, health checks, telemetry export, and developer tooling.

- **DevUI Aggregator**: Hosts an in-process reverse proxy that aggregates DevUI entities from multiple agent backends, serving frontend assets from embedded resources and routing API calls.
- **Security Controls**: Requests are validated for loopback hosting (`localhost` or loopback IP addresses), browser-origin correctness, and optional shared bearer tokens.

Sources: [dotnet/samples/05-end-to-end/AGUIClientServer/AGUIServer/Program.cs:14-99]()

---

