<!-- source: DeepWiki mcp.deepwiki.com · repo dotnet/eShop · page 5 Cross-Cutting Concerns · fetched 2026-11-17 -->

# Cross-Cutting Concerns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Directory.Build.targets](Directory.Build.targets)
- [nuget.config](nuget.config)
- [src/Basket.API/Extensions/Extensions.cs](src/Basket.API/Extensions/Extensions.cs)
- [src/Catalog.API/appsettings.json](src/Catalog.API/appsettings.json)
- [src/EventBusRabbitMQ/RabbitMQEventBus.cs](src/EventBusRabbitMQ/RabbitMQEventBus.cs)
- [src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs](src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs)
- [src/WebApp/Components/Chatbot/ChatState.cs](src/WebApp/Components/Chatbot/ChatState.cs)
- [src/WebApp/Components/Chatbot/Chatbot.razor](src/WebApp/Components/Chatbot/Chatbot.razor)
- [src/WebApp/appsettings.json](src/WebApp/appsettings.json)
- [src/Webhooks.API/Extensions/Extensions.cs](src/Webhooks.API/Extensions/Extensions.cs)
- [src/eShop.ServiceDefaults/Extensions.cs](src/eShop.ServiceDefaults/Extensions.cs)
- [src/eShop.ServiceDefaults/HttpClientExtensions.cs](src/eShop.ServiceDefaults/HttpClientExtensions.cs)

</details>



This page provides an overview of the shared components, patterns, and infrastructure that span multiple microservices in the eShop reference application. Cross-cutting concerns ensure consistency and reduce duplication across services.

## Detailed Documentation

For detailed information on specific cross-cutting concerns, see:
- [Event Bus & Messaging](#5.1) — RabbitMQ-based integration events and resilience patterns.
- [AI Integration](#5.2) — OpenAI/Ollama integration and semantic search.
- [Authentication & Authorization](#5.3) — OpenID Connect and token propagation.
- [OpenAPI & API Versioning](#5.4) — API documentation and versioning strategy.
- [Configuration Management](#5.5) — Management of settings and connection strings.

## Overview

Cross-cutting concerns in eShop are functionality that applies across multiple services. The implementation centers around the `eShop.ServiceDefaults` project and extension methods that services invoke during startup.

### Architecture Overview

The following diagram illustrates how shared libraries and infrastructure components bridge the various microservices.

**System Cross-Cutting Integration**
```mermaid
graph TB
    subgraph "Microservices"
        CatalogAPI["Catalog.API"]
        BasketAPI["Basket.API"]
        OrderingAPI["Ordering.API"]
        WebApp["WebApp"]
    end
    
    subgraph "eShop.ServiceDefaults"
        AddServiceDefaults["AddServiceDefaults()"]
        ConfigureOpenTelemetry["ConfigureOpenTelemetry()"]
    end
    
    subgraph "EventBusRabbitMQ"
        RabbitMQEventBus["RabbitMQEventBus.cs"]
        IEventBus["IEventBus"]
    end
    
    subgraph "Infrastructure"
        RabbitMQ["RabbitMQ (eventbus)"]
        PostgreSQL["PostgreSQL (catalogdb)"]
        Redis["Redis (redis)"]
        IdentityAPI["Identity.API"]
        AI["Microsoft.Extensions.AI"]
    end
    
    CatalogAPI --> AddServiceDefaults
    BasketAPI --> AddServiceDefaults
    OrderingAPI --> AddServiceDefaults
    WebApp --> AddServiceDefaults
    
    CatalogAPI --> RabbitMQEventBus
    CatalogAPI --> PostgreSQL
    BasketAPI --> Redis
    WebApp --> IdentityAPI
    WebApp --> AI
    RabbitMQEventBus --> RabbitMQ
```
Sources: [src/eShop.ServiceDefaults/Extensions.cs:16-32](), [src/Catalog.API/appsettings.json:18-23](), [src/WebApp/Components/Chatbot/ChatState.cs:9-48](), [src/EventBusRabbitMQ/RabbitMQEventBus.cs:13-19]()

## Service Defaults Library

The `eShop.ServiceDefaults` project provides standardized configuration for all microservices. Each service references this project and calls `builder.AddServiceDefaults()` in its `Program.cs`.

### Provided Functionality

The `AddServiceDefaults()` extension method configures:

| Feature | Implementation | Code Reference |
|---------|----------------|----------------|
| **OpenTelemetry** | Logs, metrics, and distributed tracing | [src/eShop.ServiceDefaults/Extensions.cs:50-83]() |
| **Health Checks** | `/health` and `/alive` endpoints | [src/eShop.ServiceDefaults/Extensions.cs:99-105]() |
| **Service Discovery** | `AddServiceDiscovery()` for service resolution | [src/eShop.ServiceDefaults/Extensions.cs:20-20]() |
| **HTTP Resilience** | `AddStandardResilienceHandler()` via Polly | [src/eShop.ServiceDefaults/Extensions.cs:25-25]() |

All microservices in eShop invoke this method, ensuring consistent observability and reliability patterns.

Sources: [src/eShop.ServiceDefaults/Extensions.cs:16-48]()

## Event Bus & Messaging

See [Event Bus & Messaging](#5.1) for detailed documentation.

### Quick Overview

Services use the `EventBusRabbitMQ` library for asynchronous communication. The `RabbitMQEventBus` handles the complexities of connection management and message serialization.

**Event Bus Logic Flow**
```mermaid
sequenceDiagram
    participant S as Service (Publisher)
    participant EB as RabbitMQEventBus
    participant R as RabbitMQ
    participant P as ResiliencePipeline (Polly)

    S->>EB: PublishAsync(IntegrationEvent)
    EB->>EB: SerializeMessage(@event)
    EB->>P: Execute()
    P->>R: BasicPublishAsync(ExchangeName, RoutingKey)
    R-->>EB: Ack
    EB-->>S: Task Complete
```

Key components include:
- **IEventBus**: The core interface for publishing events [src/EventBusRabbitMQ/RabbitMQEventBus.cs:18-18]().
- **IntegrationEvent**: The base class for all messages exchanged via the bus.
- **Resilience**: A Polly pipeline is used to handle retries during publication [src/EventBusRabbitMQ/RabbitMQEventBus.cs:22-22]().
- **OpenTelemetry**: Trace context is injected into RabbitMQ headers to maintain distributed traces across service boundaries [src/EventBusRabbitMQ/RabbitMQEventBus.cs:80-87]().

Sources: [src/EventBusRabbitMQ/RabbitMQEventBus.cs:31-111](), [src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs:17-40]()

## AI Integration

See [AI Integration](#5.2) for detailed documentation.

### Quick Overview

eShop integrates AI capabilities primarily through the `Microsoft.Extensions.AI` abstractions. This allows the application to switch between providers like OpenAI and Ollama with minimal code changes.

- **Chatbot**: Implemented in `Chatbot.razor` using a `ChatState` class to manage conversation history and tool calling [src/WebApp/Components/Chatbot/ChatState.cs:9-65]().
- **Function Calling**: The AI can interact with system services (Catalog, Basket) by invoking local C# methods defined as tools [src/WebApp/Components/Chatbot/ChatState.cs:41-47]().
- **Semantic Search**: The Catalog API uses vector embeddings to provide search results based on meaning rather than just keywords [src/WebApp/Components/Chatbot/ChatState.cs:118-134]().

Sources: [src/WebApp/Components/Chatbot/Chatbot.razor:54-66](), [src/WebApp/Components/Chatbot/ChatState.cs:118-134]()

## Authentication & Authorization

See [Authentication & Authorization](#5.3) for detailed documentation.

### Quick Overview

eShop uses a centralized Identity service based on Duende IdentityServer. 

- **Token Propagation**: Services use `AddAuthToken()` to ensure that the bearer token from the current user session is forwarded in downstream HTTP or gRPC calls.
- **Claims-Based Access**: The `ChatState` class demonstrates accessing user information (name, address) from the `ClaimsPrincipal` to personalize AI interactions [src/WebApp/Components/Chatbot/ChatState.cs:97-115]().

Sources: [src/WebApp/Components/Chatbot/ChatState.cs:19-31](), [src/Basket.API/Extensions/Extensions.cs:12-12]()

## Configuration & Environment

See [Configuration Management](#5.5) for detailed documentation.

eShop uses standard .NET configuration patterns, heavily augmented by .NET Aspire for resource orchestration.

- **Connection Strings**: Managed centrally and injected into services (e.g., `eventbus` connection for RabbitMQ) [src/Catalog.API/appsettings.json:18-20]().
- **Subscription Names**: Each service defines its own `SubscriptionClientName` to ensure unique queues in RabbitMQ [src/Catalog.API/appsettings.json:21-23]().
- **Centralized Versioning**: NuGet package versions are managed in `Directory.Packages.props` to ensure consistency across the entire solution.

Sources: [src/Catalog.API/appsettings.json:1-27](), [src/WebApp/appsettings.json:9-11]()

## Summary

Cross-cutting concerns in eShop provide a foundation for consistent implementation across microservices. By centralizing these concerns in `ServiceDefaults` and shared libraries like `EventBusRabbitMQ`, the application maintains high observability and resilience while allowing individual services to focus on business logic.

The implementation follows modern cloud-native patterns:
1. **Observability**: Integrated OpenTelemetry for traces and metrics.
2. **Resilience**: Standardized Polly policies for HTTP and messaging.
3. **Consistency**: Shared health checks and service discovery patterns.
4. **Extensibility**: Abstractions for AI and Messaging that allow for swappable providers.

---

