<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Agents · page 4 Deployment and Hosting · fetched 2026-11-22 -->

# Deployment and Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/cd-samples.yml](.github/workflows/cd-samples.yml)
- [.github/workflows/pullrequestlabeler-trigger.yml](.github/workflows/pullrequestlabeler-trigger.yml)
- [.github/workflows/pullrequestlabeler.yml](.github/workflows/pullrequestlabeler.yml)
- [samples/dotnet/entra-agent-id-sidecar/.dockerignore](samples/dotnet/entra-agent-id-sidecar/.dockerignore)
- [samples/dotnet/entra-agent-id-sidecar/.gitignore](samples/dotnet/entra-agent-id-sidecar/.gitignore)
- [samples/dotnet/entra-agent-id-sidecar/CallerCard.cs](samples/dotnet/entra-agent-id-sidecar/CallerCard.cs)
- [samples/dotnet/entra-agent-id-sidecar/Dockerfile](samples/dotnet/entra-agent-id-sidecar/Dockerfile)
- [samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs](samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs)
- [samples/dotnet/entra-agent-id-sidecar/Program.cs](samples/dotnet/entra-agent-id-sidecar/Program.cs)

</details>



This document covers the high-level deployment and hosting architecture for Microsoft 365 Agents SDK applications. It provides an overview of hosting runtimes, local development workflows, Azure Bot Service connectivity, CI/CD pipelines, production reference architectures, and observability patterns.

As a parent page, this document outlines the overarching strategy. For comprehensive technical instructions, configuration templates, and step-by-step guides, refer to the child pages:
- For Azure Bot Service configuration, OAuth connections, and provisioning scripts, see [Azure Bot Service Integration](#4.1).
- For dev tunnels, agents playground, and anonymous mode, see [Local Development](#4.2).
- For GitHub Actions sample build workflows and dependabot configurations, see [CI/CD and Build Pipeline](#4.3).
- For production-reference samples, bicep infrastructure, and configuration hardening, see [Production Reference Architecture](#4.4).
- For OpenTelemetry instrumentation patterns and Aspire dashboards, see [Observability and OpenTelemetry](#4.5).

---

## Hosting Options and Local Development

Agents built with the Microsoft 365 Agents SDK can be hosted locally for rapid prototyping or deployed to robust cloud environments such as Azure App Service or container orchestrators. During local development, developers can run agents in anonymous mode (`localhost:3978`) and expose endpoints using dev tunnels for channel testing.

For local runtime setup, environment configuration files (`.env`), and testing tools like the Agents Playground, see [Local Development](#4.2).

```mermaid
graph TB
    subgraph "Natural Language: Local Dev & Hosting"
        A["Local Machine"] --> B["Dev Tunnel"]
        B --> C["Azure Bot Service"]
        C --> D["Cloud Hosting"]
    end
    
    subgraph "Code Entity Space"
        E["MemoryStorage"] -.-> F["AgentApplication"]
        G["EntraAgentIdSidecar.Program"] --> F
        H["cd-samples.yml"] -.-> I["GitHub Actions CI"]
    end
```
Sources: [samples/dotnet/entra-agent-id-sidecar/Program.cs:10-25](), [.github/workflows/cd-samples.yml:1-135]()

---

## Azure Bot Service Integration

Production agents rely on Azure Bot Service to manage channel registrations (such as Microsoft Teams and WebChat) and routing. Connecting an agent to the Bot Service requires proper application registration credentials (`clientId`, `clientSecret`, `tenantId`) and configured OAuth connection settings.

For details on channel registration, Bicep provisioning scripts, and secure connection mapping, see [Azure Bot Service Integration](#4.1).

```mermaid
graph LR
    subgraph "Natural Language: Bot Service"
        SBS["Azure Bot Service"] --> SREG["Bot Registration"]
        SREG --> SCHAN["Channels (Teams/WebChat)"]
    end
    
    subgraph "Code Entity Space"
        CNL["connectionsMap"] --> CFG["AgentApplicationOptions"]
        AUT["AddAgentAuthorization()"] --> PRG["samples/dotnet/entra-agent-id-sidecar/Program.cs"]
    end
```
Sources: [samples/dotnet/entra-agent-id-sidecar/Program.cs:12-16](), [samples/dotnet/entra-agent-id-sidecar/EchoAgent.cs:14-24]()

---

## CI/CD and Build Pipelines

Automated pipelines validate code changes across multiple language implementations (`.NET`, Node.js, and Python). GitHub Actions workflows handle sample compilation, linting, schema validation, pull request labeling, and dependency updates via Dependabot.

For workflow definitions, matrix strategies, and automated testing policies, see [CI/CD and Build Pipeline](#4.3).

```mermaid
graph TB
    subgraph "Natural Language: CI/CD"
        W1["Pull Request"] --> W2["Path Filtering"]
        W2 --> W3["Multi-Language Build"]
    end
    
    subgraph "Code Entity Space"
        GH1[".github/workflows/cd-samples.yml"] --> GH2["build-dotnet"]
        GH1 --> GH3["build-node"]
        GH1 --> GH4["build-python"]
        DEP[".github/dependabot.yml"] --> GHA["github-actions"]
    end
```
Sources: [.github/workflows/cd-samples.yml:15-135](), [.github/dependabot.yml:1-81]()

---

## Production Reference Architecture

Deploying agents to production requires secure infrastructure, versioned storage backends, and hardened configurations. Reference implementations provide production-ready Bicep templates, secure state storage (such as Cosmos DB), and managed identities.

For bicep infrastructure templates, readiness matrices, and configuration hardening guidelines, see [Production Reference Architecture](#4.4).

```mermaid
graph LR
    subgraph "Natural Language: Production"
        P1["Infrastructure as Code"] --> P2["Secret Management"]
        P2 --> P3["Persistent Storage"]
    end
    
    subgraph "Code EntitySpace"
        DOCKER["samples/dotnet/entra-agent-id-sidecar/Dockerfile"] --> APP["ASP.NET Core App"]
        STOR["MemoryStorage"] -.-> PROD["CosmosDbPartitionedStorage"]
    end
```
Sources: [samples/dotnet/entra-agent-id-sidecar/Dockerfile:1-22](), [samples/dotnet/entra-agent-id-sidecar/Program.cs:18-18]()

---

## Observability and OpenTelemetry

Tracing and monitoring agent activities across distributed components is critical for production reliability. The SDK supports OpenTelemetry (OTel) instrumentation patterns, span filtering, and integration with the Aspire dashboard across .NET, Node.js, and Python samples.

For instrumentation code patterns, SDK telemetry signals, and Aspire dashboard integration, see [Observability and OpenTelemetry](#4.5).

```mermaid
graph TB
    subgraph "Natural Language: Telemetry"
        T1["Agent Execution"] --> T2["OpenTelemetry Collector"]
        T2 --> T3["Aspire Dashboard"]
    end
    
    subgraph "Code Entity Space"
        OTEL["otel samples"] --> SDK["TurnContext Activity Tracing"]
        TRC["Span Filtering"] -.-> LOG["Application Insights"]
    end
```
Sources: [.github/dependabot.yml:18-18](), [.github/dependabot.yml:37-37]()

---

