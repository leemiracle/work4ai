# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcenter/catalog/definitions/imagedefinition.yaml](.devcenter/catalog/definitions/imagedefinition.yaml)
- [Directory.Build.props](Directory.Build.props)
- [README.md](README.md)
- [global.json](global.json)
- [src/Catalog.API/Catalog.API.csproj](src/Catalog.API/Catalog.API.csproj)
- [src/Catalog.API/Extensions/Extensions.cs](src/Catalog.API/Extensions/Extensions.cs)
- [src/Catalog.API/Services/CatalogAI.cs](src/Catalog.API/Services/CatalogAI.cs)
- [src/WebApp/Extensions/Extensions.cs](src/WebApp/Extensions/Extensions.cs)
- [src/WebApp/WebApp.csproj](src/WebApp/WebApp.csproj)
- [src/eShop.AppHost/Extensions.cs](src/eShop.AppHost/Extensions.cs)
- [src/eShop.AppHost/Program.cs](src/eShop.AppHost/Program.cs)
- [src/eShop.AppHost/eShop.AppHost.csproj](src/eShop.AppHost/eShop.AppHost.csproj)
- [tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj](tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj)
- [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj](tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj)

</details>



This document provides a comprehensive overview of the eShop Reference Application, a .NET-based e-commerce platform that demonstrates modern microservices architecture patterns using .NET Aspire. The purpose of this document is to introduce the application's architecture, technology stack, and key components to developers and architects looking to understand or contribute to the codebase.

For detailed information about specific services and their implementations, see [Backend Services](#3). For client application details, see [Frontend Applications](#4). For setup and deployment guidance, see [DevOps & Deployment](#7).

## Application Purpose and Scope

The eShop Reference Application is a production-ready e-commerce platform implementing the "AdventureWorks" fictional business scenario. It serves as a comprehensive reference implementation showcasing:

- **Microservices Architecture**: Distributed services with clear boundaries and responsibilities.
- **Cloud-Native Patterns**: Container orchestration, service discovery, and resilient communication.
- **Modern .NET Stack**: Built on .NET 10 with the latest patterns and practices [global.json:1-6]().
- **AI Integration**: Semantic search and chatbot capabilities using vector embeddings [src/Catalog.API/Services/CatalogAI.cs:7-76]().
- **Cross-Platform Clients**: Web, mobile, and hybrid application experiences.

Sources: [README.md:1-3](), [README.md:136-138](), [global.json:1-6](), [src/Catalog.API/Services/CatalogAI.cs:7-76]()

## High-Level Architecture

The application follows a distributed microservices architecture orchestrated by .NET Aspire. The `eShop.AppHost` project serves as the central orchestrator, managing service dependencies, configuration, and infrastructure components [src/eShop.AppHost/Program.cs:3-103]().

### System Architecture Overview

```mermaid
graph TB
    subgraph "Orchestration"
        [eShop.AppHost] --> [Aspire.AppHost.Sdk]
    end
    
    subgraph "Client Applications"
        [WebApp]
        [ClientApp]
        [HybridApp]
        [WebhookClient]
    end
    
    subgraph "Backend Services"
        [Catalog.API]
        [Basket.API]
        [Ordering.API]
        [Identity.API]
        [Webhooks.API]
        [OrderProcessor]
        [PaymentProcessor]
        [mobile-bff]
    end
    
    subgraph "Infrastructure Resources"
        ["postgres"]
        ["redis"]
        ["eventbus"]
    end
    
    [eShop.AppHost] --> [WebApp]
    [eShop.AppHost] --> [Catalog.API]
    [eShop.AppHost] --> [Basket.API]
    [eShop.AppHost] --> [Ordering.API]
    [eShop.AppHost] --> [Identity.API]
    [eShop.AppHost] --> [Webhooks.API]
    [eShop.AppHost] --> [OrderProcessor]
    [eShop.AppHost] --> [PaymentProcessor]
    [eShop.AppHost] --> [mobile-bff]
    
    [WebApp] --> [Catalog.API]
    [WebApp] --> [Basket.API]
    [WebApp] --> [Ordering.API]
    [WebApp] --> [Identity.API]
    [WebApp] --> ["eventbus"]
    
    [Catalog.API] --> ["postgres"]
    [Ordering.API] --> ["postgres"]
    [Identity.API] --> ["postgres"]
    [Webhooks.API] --> ["postgres"]
    [Basket.API] --> ["redis"]
    
    [Catalog.API] --> ["eventbus"]
    [Ordering.API] --> ["eventbus"]
    [OrderProcessor] --> ["eventbus"]
    [PaymentProcessor] --> ["eventbus"]
```

Sources: [src/eShop.AppHost/Program.cs:3-103](), [src/eShop.AppHost/eShop.AppHost.csproj:20-30]()

### Service Dependencies and Communication

```mermaid
graph LR
    subgraph "Service Entities"
        [WebApp]
        [Catalog.API]
        [Basket.API]
        [Ordering.API]
        [Identity.API]
    end
    
    subgraph "Communication Mechanisms"
        [AddHttpClient]
        [AddGrpcClient]
        [AddRabbitMqEventBus]
        [AddOpenIdConnect]
    end
    
    subgraph "Data Storage"
        ["catalogdb"]
        ["orderingdb"]
        ["identitydb"]
        ["redis"]
    end
    
    [WebApp] -.-> [AddHttpClient] --> [Catalog.API]
    [WebApp] -.-> [AddGrpcClient] --> [Basket.API]
    [WebApp] -.-> [AddHttpClient] --> [Ordering.API]
    [WebApp] -.-> [AddOpenIdConnect] --> [Identity.API]
    
    [Catalog.API] --> ["catalogdb"]
    [Ordering.API] --> ["orderingdb"]
    [Identity.API] --> ["identitydb"]
    [Basket.API] --> ["redis"]
    
    [Catalog.API] -.-> [AddRabbitMqEventBus] --> ["eventbus"]
    [Ordering.API] -.-> [AddRabbitMqEventBus] --> ["eventbus"]
    [WebApp] -.-> [AddRabbitMqEventBus] --> ["eventbus"]
```

Sources: [src/WebApp/Extensions/Extensions.cs:30-41](), [src/eShop.AppHost/Program.cs:15-18](), [src/Catalog.API/Extensions/Extensions.cs:31-33]()

## Technology Stack

The application leverages a modern .NET technology stack with cloud-native and AI capabilities:

### Core Framework and Orchestration

| Technology | Version | Purpose |
|------------|---------|---------|
| .NET | 10.0 | Core runtime and framework [global.json:1-6]() |
| .NET Aspire | 13.2.0 | Cloud-native orchestration [src/eShop.AppHost/eShop.AppHost.csproj:1]() |
| ASP.NET Core | 10.0 | Web API and Blazor Server hosting |

### Data Storage and Caching

| Technology | Version | Purpose |
|------------|---------|---------|
| PostgreSQL | Latest | Primary database using `ankane/pgvector` image [src/eShop.AppHost/Program.cs:11-12]() |
| Redis | Latest | Distributed caching for `Basket.API` [src/eShop.AppHost/Program.cs:31]() |
| Pgvector | Latest | Vector database support for AI embeddings [src/Catalog.API/Catalog.API.csproj:35-36]() |

### Messaging and Communication

| Technology | Version | Purpose |
|------------|---------|---------|
| RabbitMQ | Latest | Asynchronous event-driven messaging via `eventbus` [src/eShop.AppHost/Program.cs:8-9]() |
| gRPC | - | Inter-service communication for `Basket.BasketClient` [src/WebApp/Extensions/Extensions.cs:31]() |
| YARP | - | Reverse proxy for `mobile-bff` [src/eShop.AppHost/Program.cs:60-62]() |

### AI and Machine Learning

| Technology | Provider | Purpose |
|------------|----------|---------|
| OpenAI | Azure/OpenAI | Chat and embedding models [src/eShop.AppHost/Extensions.cs:52-159]() |
| Ollama | Local LLM | Local chat and embedding support [src/eShop.AppHost/Extensions.cs:164-181]() |
| Microsoft.Extensions.AI | Standard | Unified AI abstractions [src/WebApp/Extensions/Extensions.cs:8]() |

Sources: [global.json:1-6](), [src/eShop.AppHost/eShop.AppHost.csproj:1](), [src/eShop.AppHost/Program.cs:7-18](), [src/Catalog.API/Catalog.API.csproj:33-37](), [src/WebApp/Extensions/Extensions.cs:8-41]()

## Key Components Overview

### AppHost Orchestration

The `eShop.AppHost` project serves as the central orchestration point using .NET Aspire. It manages:

- **Service Registration**: Microservices and infrastructure components [src/eShop.AppHost/Program.cs:23-56]().
- **Dependency Management**: Startup ordering using `.WaitFor()` [src/eShop.AppHost/Program.cs:32,42,49]().
- **Configuration**: Connection strings and environment variables [src/eShop.AppHost/Program.cs:89-101]().

Sources: [src/eShop.AppHost/Program.cs:7-101]()

### Service Architecture Patterns

The application implements several key architectural patterns:

- **Domain-Driven Design**: Services organized around business domains like `Catalog.API`, `Basket.API`, and `Ordering.API`.
- **Event-Driven Architecture**: Cross-service coordination via `AddRabbitMqEventBus` and integration event subscriptions [src/WebApp/Extensions/Extensions.cs:43-51]().
- **API Gateway Pattern**: A `mobile-bff` using YARP to route and transform requests for mobile clients [src/eShop.AppHost/Program.cs:60-62]().
- **AI-Powered Catalog**: Semantic search using `ICatalogAI` and `pgvector` for product embeddings [src/Catalog.API/Services/CatalogAI.cs:7-76]().

Sources: [src/WebApp/Extensions/Extensions.cs:43-51](), [src/eShop.AppHost/Program.cs:60-62](), [src/Catalog.API/Services/CatalogAI.cs:7-76]()

## Getting Started

For details, see [Getting Started](#1.3).

### Prerequisites

The application requires the following components for local development:

- **Docker Desktop**: For infrastructure containers [README.md:19]().
- **.NET 10 SDK**: Core development framework [global.json:3]().
- **Visual Studio 2022 17.10+** or **Visual Studio Code** [README.md:22,58]().
- **.NET Aspire SDK**: For orchestration [README.md:25]().

### Running the Application

1. **Clone the repository**: `https://github.com/dotnet/eshop` [README.md:18]().
2. **Run via Visual Studio**: Open `eShop.Web.slnf` and run `eShop.AppHost` [README.md:68-71]().
3. **Run via CLI**: Execute `dotnet run --project src/eShop.AppHost/eShop.AppHost.csproj` [README.md:74-76]().
4. **Access Aspire Dashboard**: Navigate to the provided URL (e.g., `http://localhost:19888`) for monitoring [README.md:79]().

Sources: [README.md:16-82](), [global.json:3]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Directory.Build.props](Directory.Build.props)
- [Directory.Build.targets](Directory.Build.targets)
- [src/Catalog.API/Catalog.API.csproj](src/Catalog.API/Catalog.API.csproj)
- [src/Catalog.API/Extensions/Extensions.cs](src/Catalog.API/Extensions/Extensions.cs)
- [src/Catalog.API/Services/CatalogAI.cs](src/Catalog.API/Services/CatalogAI.cs)
- [src/EventBusRabbitMQ/RabbitMQEventBus.cs](src/EventBusRabbitMQ/RabbitMQEventBus.cs)
- [src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs](src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs)
- [src/WebApp/Extensions/Extensions.cs](src/WebApp/Extensions/Extensions.cs)
- [src/WebApp/WebApp.csproj](src/WebApp/WebApp.csproj)
- [src/eShop.AppHost/Extensions.cs](src/eShop.AppHost/Extensions.cs)
- [src/eShop.AppHost/Program.cs](src/eShop.AppHost/Program.cs)
- [src/eShop.AppHost/eShop.AppHost.csproj](src/eShop.AppHost/eShop.AppHost.csproj)
- [tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj](tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj)
- [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj](tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj)

</details>



## Purpose and Scope

This document explains the distributed microservices architecture of the eShop reference application, detailing how services are organized, orchestrated, and communicate with each other. It covers the role of .NET Aspire in managing service dependencies, the event-driven communication patterns using RabbitMQ, and service discovery mechanisms.

For information about specific backend services, see [Backend Services](#3). For frontend applications, see [Frontend Applications](#4). For deployment and infrastructure setup, see [DevOps & Deployment](#7).

---

## Aspire-First Architecture Model

eShop is built as an **Aspire-first** application where the `eShop.AppHost` project serves as the central orchestrator for the entire distributed system. Unlike traditional microservices architectures that rely on external orchestrators like Kubernetes manifests or Docker Compose files, eShop uses .NET Aspire's `DistributedApplication` API to define the complete application topology in C# code.

**Sources:** [src/eShop.AppHost/Program.cs:1-114](), [src/eShop.AppHost/eShop.AppHost.csproj:1-32]()

### Application Topology Definition

```mermaid
graph TB
    AppHost["eShop.AppHost<br/>(DistributedApplication)"]
    
    subgraph Infrastructure["Infrastructure Resources"]
        Postgres["postgres<br/>(PostgreSQL + pgvector)"]
        Redis["redis<br/>(Redis Cache)"]
        RabbitMQ["eventbus<br/>(RabbitMQ)"]
        
        CatalogDb["catalogdb"]
        IdentityDb["identitydb"]
        OrderDb["orderingdb"]
        WebhooksDb["webhooksdb"]
    end
    
    subgraph Services["Backend Services"]
        IdentityAPI["identity-api<br/>(Projects.Identity_API)"]
        CatalogAPI["catalog-api<br/>(Projects.Catalog_API)"]
        BasketAPI["basket-api<br/>(Projects.Basket_API)"]
        OrderingAPI["ordering-api<br/>(Projects.Ordering_API)"]
        WebhooksAPI["webhooks-api<br/>(Projects.Webhooks_API)"]
    end
    
    subgraph Workers["Background Workers"]
        OrderProc["order-processor<br/>(Projects.OrderProcessor)"]
        PaymentProc["payment-processor<br/>(Projects.PaymentProcessor)"]
    end
    
    subgraph BFF["Backend for Frontend"]
        MobileBFF["mobile-bff<br/>(YARP Gateway)"]
    end
    
    subgraph Apps["Client Applications"]
        WebApp["webapp<br/>(Projects.WebApp)"]
        WebhooksClient["webhooksclient<br/>(Projects.WebhookClient)"]
    end
    
    AppHost -.->|"AddProject"| IdentityAPI
    AppHost -.->|"AddProject"| CatalogAPI
    AppHost -.->|"AddProject"| BasketAPI
    AppHost -.->|"AddProject"| OrderingAPI
    AppHost -.->|"AddProject"| WebhooksAPI
    AppHost -.->|"AddProject"| OrderProc
    AppHost -.->|"AddProject"| PaymentProc
    AppHost -.->|"AddProject"| WebApp
    AppHost -.->|"AddProject"| WebhooksClient
    AppHost -.->|"AddYarp"| MobileBFF
    
    AppHost -.->|"AddPostgres"| Postgres
    AppHost -.->|"AddRedis"| Redis
    AppHost -.->|"AddRabbitMQ"| RabbitMQ
    
    Postgres -->|"AddDatabase"| CatalogDb
    Postgres -->|"AddDatabase"| IdentityDb
    Postgres -->|"AddDatabase"| OrderDb
    Postgres -->|"AddDatabase"| WebhooksDb
    
    IdentityAPI -->|"WithReference"| IdentityDb
    CatalogAPI -->|"WithReference"| CatalogDb
    OrderingAPI -->|"WithReference"| OrderDb
    WebhooksAPI -->|"WithReference"| WebhooksDb
    
    BasketAPI -->|"WithReference"| Redis
    
    CatalogAPI -->|"WithReference"| RabbitMQ
    BasketAPI -->|"WithReference"| RabbitMQ
    OrderingAPI -->|"WithReference"| RabbitMQ
    WebhooksAPI -->|"WithReference"| RabbitMQ
    OrderProc -->|"WithReference"| RabbitMQ
    PaymentProc -->|"WithReference"| RabbitMQ
    WebApp -->|"WithReference"| RabbitMQ
    
    OrderProc -->|"WaitFor"| OrderingAPI
```

The `eShop.AppHost` project uses method chaining to declare resources and their relationships. Key patterns include:

- `AddProject<T>()` - Registers a .NET project as a service [src/eShop.AppHost/Program.cs:23]()
- `AddPostgres()` / `AddRedis()` / `AddRabbitMQ()` - Adds infrastructure containers [src/eShop.AppHost/Program.cs:7-13]()
- `WithReference()` - Establishes service dependencies and injects connection strings [src/eShop.AppHost/Program.cs:31-33]()
- `WaitFor()` - Defines startup ordering constraints [src/eShop.AppHost/Program.cs:49]()
- `WithEnvironment()` - Passes configuration values between services [src/eShop.AppHost/Program.cs:93-101]()

**Sources:** [src/eShop.AppHost/Program.cs:3-101](), [src/eShop.AppHost/eShop.AppHost.csproj:1-32]()

---

## Microservices Layer

The application consists of five core microservices, each with isolated data stores and bounded contexts:

| Service | Technology | Database | Port Protocol | Purpose |
|---------|-----------|----------|---------------|---------|
| `identity-api` | Duende IdentityServer | `identitydb` (PostgreSQL) | HTTP/HTTPS | OAuth2/OIDC authentication |
| `catalog-api` | ASP.NET Core Web API | `catalogdb` (PostgreSQL + pgvector) | HTTP/HTTPS | Product catalog, AI semantic search |
| `basket-api` | ASP.NET Core gRPC | `redis` | gRPC | Shopping cart, Redis-backed state |
| `ordering-api` | ASP.NET Core Web API + CQRS | `orderingdb` (PostgreSQL) | HTTP/HTTPS | Order management, domain aggregates |
| `webhooks-api` | ASP.NET Core Web API | `webhooksdb` (PostgreSQL) | HTTP/HTTPS | Webhook subscriptions |

### Service Communication Patterns

```mermaid
graph LR
    subgraph WebApp["WebApp (Blazor Server)"]
        BlazorUI["Blazor Components"]
        CatalogSvc["CatalogService"]
        BasketSvc["BasketService"]
        OrderingSvc["OrderingService"]
    end
    
    subgraph CatalogAPI["catalog-api"]
        CatalogEndpoints["Catalog Endpoints<br/>v1 & v2"]
    end
    
    subgraph BasketAPI["basket-api"]
        BasketGrpc["Basket.BasketClient<br/>(gRPC)"]
    end
    
    subgraph OrderingAPI["ordering-api"]
        OrderingEndpoints["Orders API<br/>v1"]
    end
    
    subgraph IdentityAPI["identity-api"]
        IdentityServer["Duende IdentityServer"]
    end
    
    BlazorUI -->|HTTP| CatalogSvc
    BlazorUI -->|gRPC| BasketSvc
    BlazorUI -->|HTTP| OrderingSvc
    
    CatalogSvc -->|"https+http://catalog-api<br/>AddApiVersion(2.0)"| CatalogEndpoints
    BasketSvc -->|"http://basket-api<br/>AddGrpcClient"| BasketGrpc
    OrderingSvc -->|"https+http://ordering-api<br/>AddApiVersion(1.0)"| OrderingEndpoints
    
    BlazorUI -.->|"OpenID Connect<br/>AddOpenIdConnect"| IdentityServer
    
    CatalogSvc -.->|"AddAuthToken"| IdentityServer
    BasketSvc -.->|"AddAuthToken"| IdentityServer
    OrderingSvc -.->|"AddAuthToken"| IdentityServer
```

The WebApp configures service clients using Aspire's service discovery with special URL schemes:

- `https+http://catalog-api` - Resolves to the Catalog API service via service discovery [src/WebApp/Extensions/Extensions.cs:34]()
- `http://basket-api` - gRPC endpoints use HTTP/2 [src/WebApp/Extensions/Extensions.cs:31]()
- `.AddAuthToken()` - Extension method that attaches OAuth2 bearer tokens to requests [src/WebApp/Extensions/Extensions.cs:32-40]()

**Sources:** [src/WebApp/Extensions/Extensions.cs:30-41](), [src/WebApp/WebApp.csproj:1-34]()

---

## Event-Driven Communication

eShop implements an **event-driven saga pattern** for complex workflows that span multiple microservices. Integration events are published to RabbitMQ and consumed asynchronously to maintain loose coupling.

### RabbitMQ Event Bus Architecture

```mermaid
graph TB
    subgraph Publishers["Event Publishers"]
        OrderingPub["Ordering.API<br/>(OrderStatusChanged events)"]
        CatalogPub["Catalog.API<br/>(ProductPriceChanged events)"]
        PaymentPub["PaymentProcessor<br/>(Payment events)"]
    end
    
    subgraph EventBus["RabbitMQ Event Bus"]
        Exchange["eshop_event_bus<br/>(Direct Exchange)"]
        Queue1["webapp queue"]
        Queue2["catalog-api queue"]
        Queue3["ordering-api queue"]
        Queue4["basket-api queue"]
    end
    
    subgraph Subscribers["Event Subscribers"]
        WebAppSub["WebApp<br/>(OrderStatusNotificationService)"]
        CatalogSub["Catalog.API<br/>(Stock validation)"]
        OrderingSub["Ordering.API<br/>(Status updates)"]
        BasketSub["Basket.API<br/>(Checkout completion)"]
        OrderProcSub["OrderProcessor<br/>(Grace period handling)"]
    end
    
    OrderingPub -->|"PublishAsync"| Exchange
    CatalogPub -->|"PublishAsync"| Exchange
    PaymentPub -->|"PublishAsync"| Exchange
    
    Exchange -->|"routing key"| Queue1
    Exchange -->|"routing key"| Queue2
    Exchange -->|"routing key"| Queue3
    Exchange -->|"routing key"| Queue4
    
    Queue1 -->|"OnMessageReceived"| WebAppSub
    Queue2 -->|"OnMessageReceived"| CatalogSub
    Queue3 -->|"OnMessageReceived"| OrderingSub
    Queue4 -->|"OnMessageReceived"| BasketSub
    Queue4 -->|"OnMessageReceived"| OrderProcSub
```

**Sources:** [src/EventBusRabbitMQ/RabbitMQEventBus.cs:1-111]()

### Event Bus Implementation Details

The `RabbitMQEventBus` class implements the `IEventBus` interface and serves as both a publisher and consumer:

**Key Components:**

- **Exchange Name:** `eshop_event_bus` (Direct exchange) [src/EventBusRabbitMQ/RabbitMQEventBus.cs:20]()
- **Queue Naming:** Each service configures its own queue via `EventBusOptions.SubscriptionClientName` [src/EventBusRabbitMQ/RabbitMQEventBus.cs:25]()
- **Routing:** Events are routed using the event type name as the routing key [src/EventBusRabbitMQ/RabbitMQEventBus.cs:33]()
- **Resilience:** Uses Polly retry policies for publishing [src/EventBusRabbitMQ/RabbitMQEventBus.cs:57]()
- **Distributed Tracing:** Propagates OpenTelemetry context via message headers using `TextMapPropagator` [src/EventBusRabbitMQ/RabbitMQEventBus.cs:23, 86]()

### Event Subscription Configuration

Services register event subscriptions using the `IEventBusBuilder` interface:

```mermaid
graph LR
    subgraph CatalogAPI["Catalog.API Subscriptions"]
        CatExt["Extensions.AddApplicationServices"]
        OrderAwait["OrderStatusChangedTo<br/>AwaitingValidationIntegrationEvent"]
        OrderPaid["OrderStatusChangedTo<br/>PaidIntegrationEvent"]
    end
    
    subgraph WebApp["WebApp Subscriptions"]
        WebExt["Extensions.AddEventBusSubscriptions"]
        OrderAwaitWeb["OrderStatusChangedTo<br/>AwaitingValidationIntegrationEvent"]
        OrderPaidWeb["OrderStatusChangedTo<br/>PaidIntegrationEvent"]
        OrderStockWeb["OrderStatusChangedTo<br/>StockConfirmedIntegrationEvent"]
        OrderShippedWeb["OrderStatusChangedTo<br/>ShippedIntegrationEvent"]
        OrderCancelledWeb["OrderStatusChangedTo<br/>CancelledIntegrationEvent"]
        OrderSubmittedWeb["OrderStatusChangedTo<br/>SubmittedIntegrationEvent"]
    end
    
    CatExt -->|"AddSubscription"| OrderAwait
    CatExt -->|"AddSubscription"| OrderPaid
    
    WebExt -->|"AddSubscription"| OrderAwaitWeb
    WebExt -->|"AddSubscription"| OrderPaidWeb
    WebExt -->|"AddSubscription"| OrderStockWeb
    WebExt -->|"AddSubscription"| OrderShippedWeb
    WebExt -->|"AddSubscription"| OrderCancelledWeb
    WebExt -->|"AddSubscription"| OrderSubmittedWeb
```

The `AddRabbitMqEventBus()` extension method configures:
1. RabbitMQ client connection via Aspire
2. OpenTelemetry tracing with custom `ActivitySource` [src/EventBusRabbitMQ/RabbitMQEventBus.cs:24]()
3. Event bus options from configuration section `"EventBus"`
4. Subscription registration via fluent API

**Sources:** [src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs:17-40](), [src/Catalog.API/Extensions/Extensions.cs:31-33](), [src/WebApp/Extensions/Extensions.cs:43-51]()

---

## Service Discovery and Connection Management

eShop uses .NET Aspire's built-in service discovery to resolve service endpoints at runtime without hardcoded URLs or IP addresses.

### Connection String Resolution

When a service declares a dependency using `WithReference()` in the AppHost, Aspire automatically:

1. Injects connection strings as environment variables
2. Provides service discovery resolution for HTTP/gRPC clients
3. Handles scheme-based routing (e.g., `https+http://` tries HTTPS first, falls back to HTTP)

### HTTP Client Configuration Pattern

```mermaid
graph TB
    WebAppStartup["WebApp.Extensions.<br/>AddApplicationServices"]
    
    HttpClientFactory["IHttpClientFactory"]
    ServiceDiscovery["ServiceDiscovery<br/>(Aspire)"]
    
    CatalogHttpClient["HttpClient for CatalogService"]
    OrderingHttpClient["HttpClient for OrderingService"]
    
    AuthHandler["HttpClientAuthorizationDelegatingHandler<br/>(AddAuthToken)"]
    VersionHandler["ApiVersionHandler<br/>(AddApiVersion)"]
    
    WebAppStartup -->|"AddHttpClient"| HttpClientFactory
    HttpClientFactory -->|"BaseAddress = new('https+http://catalog-api')"| CatalogHttpClient
    HttpClientFactory -->|"BaseAddress = new('https+http://ordering-api')"| OrderingHttpClient
    
    ServiceDiscovery -.->|"resolves at runtime"| CatalogHttpClient
    ServiceDiscovery -.->|"resolves at runtime"| OrderingHttpClient
    
    CatalogHttpClient -->|"pipeline"| VersionHandler
    VersionHandler -->|"pipeline"| AuthHandler
    
    OrderingHttpClient -->|"pipeline"| VersionHandler
    VersionHandler -->|"pipeline"| AuthHandler
```

The delegating handlers form a pipeline where:
- `AddApiVersion(2.0)` injects `api-version=2.0` query parameter [src/WebApp/Extensions/Extensions.cs:35]()
- `AddAuthToken()` attaches OAuth2 bearer tokens to outgoing requests [src/WebApp/Extensions/Extensions.cs:36, 40]()

**Sources:** [src/WebApp/Extensions/Extensions.cs:34-40]()

### gRPC Client Configuration

```mermaid
graph LR
    BasketClient["Basket.BasketClient<br/>(gRPC client)"]
    GrpcChannel["GrpcChannel"]
    ServiceDiscovery["Service Discovery"]
    AuthInterceptor["AuthToken Interceptor"]
    
    BasketClient -->|"Address = http://basket-api"| GrpcChannel
    GrpcChannel -.->|"resolves"| ServiceDiscovery
    BasketClient -->|"AddAuthToken"| AuthInterceptor
```

The `AddGrpcClient<Basket.BasketClient>()` extension configures:
- Service address via Aspire service discovery [src/WebApp/Extensions/Extensions.cs:31]()
- Token propagation for authenticated calls [src/WebApp/Extensions/Extensions.cs:32]()

**Sources:** [src/WebApp/Extensions/Extensions.cs:31-32]()

---

## Infrastructure Services Configuration

The AppHost configures infrastructure services with specific settings optimized for the eShop workload:

### PostgreSQL with pgvector Extension

```mermaid
graph TB
    AppHost["AppHost.AddPostgres('postgres')"]
    
    PostgresContainer["ankane/pgvector:latest<br/>(Docker Container)"]
    
    CatalogDb["catalogdb<br/>(Product catalog + embeddings)"]
    IdentityDb["identitydb<br/>(Users, roles, clients)"]
    OrderDb["orderingdb<br/>(Orders, aggregates)"]
    WebhooksDb["webhooksdb<br/>(Webhook subscriptions)"]
    
    AppHost -->|"WithImage<br/>WithImageTag<br/>WithLifetime(Persistent)"| PostgresContainer
    
    PostgresContainer -->|"AddDatabase"| CatalogDb
    PostgresContainer -->|"AddDatabase"| IdentityDb
    PostgresContainer -->|"AddDatabase"| OrderDb
    PostgresContainer -->|"AddDatabase"| WebhooksDb
```

- **Image:** `ankane/pgvector` provides PostgreSQL with vector similarity search support [src/eShop.AppHost/Program.cs:11-12]()
- **Lifetime:** `ContainerLifetime.Persistent` ensures data survives container restarts [src/eShop.AppHost/Program.cs:13]()
- **Vector Dimensions:** 384-dimensional embeddings for AI semantic search [src/Catalog.API/Services/CatalogAI.cs:9]()

**Sources:** [src/eShop.AppHost/Program.cs:10-18](), [src/Catalog.API/Services/CatalogAI.cs:9]()

### Redis Cache

```mermaid
graph LR
    AppHost["AppHost.AddRedis('redis')"]
    RedisContainer["Redis Container"]
    BasketAPI["basket-api"]
    
    AppHost --> RedisContainer
    RedisContainer -->|"WithParentRelationship"| BasketAPI
```

Redis serves as the backing store for the Basket API's shopping cart data. The `WithParentRelationship()` method creates a logical grouping in the Aspire dashboard. [src/eShop.AppHost/Program.cs:34]()

**Sources:** [src/eShop.AppHost/Program.cs:7, 31-34]()

### RabbitMQ Message Broker

```mermaid
graph TB
    AppHost["AppHost.AddRabbitMQ('eventbus')"]
    RabbitMQContainer["RabbitMQ Container<br/>(Persistent)"]
    
    Services["All Microservices"]
    Workers["Background Workers"]
    WebApp["WebApp"]
    
    AppHost -->|"WithLifetime(Persistent)"| RabbitMQContainer
    
    Services -->|"WithReference<br/>WaitFor"| RabbitMQContainer
    Workers -->|"WithReference<br/>WaitFor"| RabbitMQContainer
    WebApp -->|"WithReference<br/>WaitFor"| RabbitMQContainer
```

The `WaitFor()` ensures services don't start until RabbitMQ is ready, preventing connection failures during startup [src/eShop.AppHost/Program.cs:32, 37, 41, 47, 52, 55, 75]().

**Sources:** [src/eShop.AppHost/Program.cs:8-9, 30-77]()

---

## AI Services Configuration

eShop supports optional AI features powered by either OpenAI/Azure OpenAI or locally-hosted Ollama models.

### AI Provider Configuration

```mermaid
graph TB
    AppHost["AppHost AI Configuration"]
    
    OpenAIFlag{"useOpenAI flag"}
    OllamaFlag{"useOllama flag"}
    
    AzureOpenAI["Azure OpenAI Service"]
    OpenAI["OpenAI API"]
    OllamaContainer["Ollama Container<br/>(llama3.1, all-minilm)"]
    
    CatalogAPI["catalog-api<br/>(IEmbeddingGenerator)"]
    WebApp["webapp<br/>(IChatClient)"]
    
    AppHost --> OpenAIFlag
    AppHost --> OllamaFlag
    
    OpenAIFlag -->|"true"| AzureOpenAI
    OpenAIFlag -->|"true"| OpenAI
    OllamaFlag -->|"true"| OllamaContainer
    
    AzureOpenAI -.->|"text-embedding-3-small"| CatalogAPI
    OpenAI -.->|"text-embedding-3-small"| CatalogAPI
    OllamaContainer -.->|"all-minilm"| CatalogAPI
    
    AzureOpenAI -.->|"gpt-4.1-mini"| WebApp
    OpenAI -.->|"gpt-4.1-mini"| WebApp
    OllamaContainer -.->|"llama3.1"| WebApp
```

The AppHost uses boolean flags to conditionally configure AI providers:

```csharp
bool useOpenAI = false;  // Line 80
if (useOpenAI) {
    builder.AddOpenAI(catalogApi, webApp, OpenAITarget.OpenAI);
}

bool useOllama = false;  // Line 86
if (useOllama) {
    builder.AddOllama(catalogApi, webApp);
}
```

Services detect AI availability at runtime:
- **Catalog API:** Checks for `IEmbeddingGenerator<string, Embedding<float>>` registration or Ollama availability [src/Catalog.API/Extensions/Extensions.cs:38-47]()
- **WebApp:** Conditionally registers `IChatClient` based on configuration [src/WebApp/Extensions/Extensions.cs:94-109]()

**Sources:** [src/eShop.AppHost/Program.cs:80-90](), [src/eShop.AppHost/Extensions.cs:52-183](), [src/Catalog.API/Extensions/Extensions.cs:38-50](), [src/WebApp/Extensions/Extensions.cs:94-109]()

---

## Cyclic Dependencies and Callback URLs

eShop handles cyclic service dependencies through environment variable injection. The Identity API needs to know the callback URLs of all client applications for OAuth2 redirect flows, creating a circular reference:

```mermaid
graph TB
    IdentityAPI["identity-api"]
    WebApp["webapp"]
    WebhooksClient["webhooksclient"]
    BasketAPI["basket-api"]
    OrderingAPI["ordering-api"]
    WebhooksAPI["webhooks-api"]
    
    WebApp -.->|"OpenID Connect<br/>Authority"| IdentityAPI
    WebhooksClient -.->|"OpenID Connect<br/>Authority"| IdentityAPI
    BasketAPI -.->|"Token validation"| IdentityAPI
    OrderingAPI -.->|"Token validation"| IdentityAPI
    WebhooksAPI -.->|"Token validation"| IdentityAPI
    
    IdentityAPI -->|"WithEnvironment<br/>(WebAppClient)"| WebApp
    IdentityAPI -->|"WithEnvironment<br/>(WebhooksWebClient)"| WebhooksClient
    IdentityAPI -->|"WithEnvironment<br/>(BasketApiClient)"| BasketAPI
    IdentityAPI -->|"WithEnvironment<br/>(OrderingApiClient)"| OrderingAPI
    IdentityAPI -->|"WithEnvironment<br/>(WebhooksApiClient)"| WebhooksAPI
```

The AppHost resolves this by:

1. Declaring all services first
2. Using `GetEndpoint()` to get endpoint references [src/eShop.AppHost/Program.cs:28]()
3. Injecting client URLs as environment variables into Identity API [src/eShop.AppHost/Program.cs:97-101]()
4. Self-referencing via `GetEndpoint()` for callback URLs [src/eShop.AppHost/Program.cs:93-94]()

**Sources:** [src/eShop.AppHost/Program.cs:90-101]()

---

## Launch Profile Selection

The AppHost supports both HTTP and HTTPS endpoints with automatic selection:

```mermaid
graph TB
    EnvCheck{"ESHOP_USE_HTTP_ENDPOINTS<br/>environment variable"}
    
    HttpProfile["launchProfileName = 'http'"]
    HttpsProfile["launchProfileName = 'https'"]
    
    IdentityEndpoint["identity-api endpoint"]
    WebAppEndpoint["webapp endpoint"]
    
    EnvCheck -->|"= 1"| HttpProfile
    EnvCheck -->|"!= 1"| HttpsProfile
    
    HttpProfile -->|"AddProject(launchProfileName)"| IdentityEndpoint
    HttpsProfile -->|"AddProject(launchProfileName)"| IdentityEndpoint
    
    HttpProfile -->|"AddProject(launchProfileName)"| WebAppEndpoint
    HttpsProfile -->|"AddProject(launchProfileName)"| WebAppEndpoint
```

This mechanism is primarily used for Playwright E2E tests which require HTTP endpoints to avoid certificate complexity in CI environments [src/eShop.AppHost/Program.cs:106-115]().

**Sources:** [src/eShop.AppHost/Program.cs:20, 106-115]()

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcenter/catalog/definitions/imagedefinition.yaml](.devcenter/catalog/definitions/imagedefinition.yaml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [Directory.Packages.props](Directory.Packages.props)
- [README.md](README.md)
- [global.json](global.json)
- [nuget.config](nuget.config)
- [src/Basket.API/Extensions/Extensions.cs](src/Basket.API/Extensions/Extensions.cs)
- [src/Catalog.API/appsettings.json](src/Catalog.API/appsettings.json)
- [src/ClientApp/ClientApp.csproj](src/ClientApp/ClientApp.csproj)
- [src/ClientApp/ViewModels/OrderDetailViewModel.cs](src/ClientApp/ViewModels/OrderDetailViewModel.cs)
- [src/HybridApp/Components/Routes.razor](src/HybridApp/Components/Routes.razor)
- [src/HybridApp/HybridApp.csproj](src/HybridApp/HybridApp.csproj)
- [src/WebApp/Components/Chatbot/ChatState.cs](src/WebApp/Components/Chatbot/ChatState.cs)
- [src/WebApp/Components/Chatbot/Chatbot.razor](src/WebApp/Components/Chatbot/Chatbot.razor)
- [src/WebApp/appsettings.json](src/WebApp/appsettings.json)
- [src/Webhooks.API/Extensions/Extensions.cs](src/Webhooks.API/Extensions/Extensions.cs)
- [src/eShop.ServiceDefaults/Extensions.cs](src/eShop.ServiceDefaults/Extensions.cs)
- [src/eShop.ServiceDefaults/HttpClientExtensions.cs](src/eShop.ServiceDefaults/HttpClientExtensions.cs)
- [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj](tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj)

</details>



## Purpose and Scope

This document details the complete technology stack used in the eShop reference application, including framework versions, core libraries, infrastructure components, and tooling. It provides a comprehensive inventory of the technologies, their versions, and their roles within the system architecture.

For information about how these components are orchestrated and deployed, see [Application Host & Orchestration](#3.1). For development environment setup instructions, see [Development Environment Setup](#7.1).

---

## Technology Stack Overview

The eShop application is built on a modern .NET stack with microservices architecture. The following diagram shows the major technology categories and their specific implementations:

```mermaid
graph TB
    subgraph PlatformFoundation ["Platform Foundation"]
        Runtime["<b>.NET 10.0</b><br/>Runtime Platform"]
        Aspire["<b>.NET Aspire 13.2.0</b><br/>Application Orchestration"]
    end
    
    subgraph FrontendStack ["Frontend Stack"]
        Blazor["<b>Blazor Server</b><br/>ASP.NET Core 10.0.5"]
        MAUI["<b>.NET MAUI 9.0</b><br/>Cross-Platform Native"]
        BlazorHybrid["<b>Blazor Hybrid</b><br/>WebView Integration"]
    end
    
    subgraph BackendStack ["Backend Stack"]
        AspNetCore["<b>ASP.NET Core 10.0.5</b><br/>Web APIs"]
        gRPC["<b>gRPC 2.76.0</b><br/>Service Communication"]
        EFCore["<b>Entity Framework Core 10.0.5</b><br/>ORM"]
        MediatR["<b>MediatR 13.0.0</b><br/>CQRS Pattern"]
    end
    
    subgraph DataLayer ["Data Layer"]
        PostgreSQL["<b>PostgreSQL</b><br/>Npgsql 10.0.1"]
        Pgvector["<b>pgvector 0.3.2</b><br/>Vector Embeddings"]
        Redis["<b>Redis</b><br/>StackExchange.Redis"]
    end
    
    subgraph Infrastructure ["Infrastructure"]
        RabbitMQ["<b>RabbitMQ</b><br/>Message Broker"]
        YARP["<b>YARP</b><br/>Reverse Proxy"]
        IdentityServer["<b>Duende IdentityServer 7.3.2</b><br/>OAuth2/OIDC"]
    end
    
    subgraph AIServices ["AI Services"]
        OpenAI["<b>Azure OpenAI</b><br/>GPT & Embeddings"]
        Ollama["<b>Ollama</b><br/>Local LLM"]
    end
    
    subgraph Observability ["Observability"]
        OpenTelemetry["<b>OpenTelemetry 1.15.0</b><br/>Distributed Tracing"]
        HealthChecks["<b>AspNetCore.HealthChecks</b><br/>Health Monitoring"]
    end
    
    Runtime --> Aspire
    Runtime --> AspNetCore
    Runtime --> MAUI
    Aspire --> PostgreSQL
    Aspire --> Redis
    Aspire --> RabbitMQ
    AspNetCore --> EFCore
    AspNetCore --> gRPC
    EFCore --> PostgreSQL
    PostgreSQL --> Pgvector
```

**Sources:** [Directory.Packages.props:1-97]()

---

## Core Platform

### .NET 10.0 Runtime

The application targets **.NET 10.0** across all projects, leveraging the latest runtime features and performance improvements.

| Component | Version | Purpose |
|-----------|---------|---------|
| Target Framework | `net10.0` | Runtime platform for all services |
| ASP.NET Core | `10.0.5` | Web framework and APIs |
| Microsoft.Extensions | `10.4.0` | Configuration, DI, Logging |

**Sources:** [Directory.Packages.props:5-6](), [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:4](), [global.json:3]()

### .NET Aspire Orchestration

**.NET Aspire 13.2.0** provides the application orchestration layer, managing service dependencies, configuration, and local development infrastructure.

```mermaid
graph LR
    AppHost["eShop.AppHost<br/>(Aspire Orchestrator)"]
    
    subgraph AspireComponents ["Aspire Components"]
        AspirePostgres["Aspire.Hosting.PostgreSQL<br/>13.2.0"]
        AspireRedis["Aspire.Hosting.Redis<br/>13.2.0"]
        AspireRabbitMQ["Aspire.Hosting.RabbitMQ<br/>13.2.0"]
        AspireYARP["Aspire.Hosting.Yarp<br/>13.2.0"]
        AspireOpenAI["Aspire.Azure.AI.OpenAI<br/>13.2.0-preview"]
    end
    
    subgraph ClientIntegration ["Client Integration"]
        AspireNpgsql["Aspire.Npgsql<br/>13.2.0"]
        AspireEFCore["Aspire.Npgsql.EntityFrameworkCore<br/>13.2.0"]
        AspireRedisClient["Aspire.StackExchange.Redis<br/>13.2.0"]
        AspireRabbitClient["Aspire.RabbitMQ.Client<br/>13.2.0"]
    end
    
    AppHost --> AspirePostgres
    AppHost --> AspireRedis
    AppHost --> AspireRabbitMQ
    AppHost --> AspireYARP
    AppHost --> AspireOpenAI
    
    AspirePostgres -.->|"provisions"| AspireNpgsql
    AspireRedis -.->|"provisions"| AspireRedisClient
    AspireRabbitMQ -.->|"provisions"| AspireRabbitClient
```

**Sources:** [Directory.Packages.props:7-8,15-24]()

---

## Frontend Technologies

### Blazor Server

The **WebApp** uses **Blazor Server** with ASP.NET Core 10.0.5 for server-side rendering with SignalR-based interactivity. The chatbot implementation utilizes `InteractiveServerRenderMode` to provide a real-time AI chat experience.

| Package | Version | Purpose |
|---------|---------|---------|
| Microsoft.AspNetCore.Components.Web | 10.0.5 | Blazor component framework |
| Microsoft.AspNetCore.Components.QuickGrid | 10.0.5 | Data grid component |

**Sources:** [Directory.Packages.props:33-34](), [src/WebApp/Components/Chatbot/Chatbot.razor:1]()

### .NET MAUI Cross-Platform

**.NET MAUI** enables native mobile and desktop applications across multiple platforms:

```mermaid
graph TB
    MAUI["<b>.NET MAUI 9.0</b>"]
    
    subgraph TargetPlatforms ["Target Platforms"]
        Android["<b>Android</b><br/>net10.0-android<br/>Min SDK: 21.0"]
        iOS["<b>iOS</b><br/>net10.0-ios<br/>Min Version: 15.0"]
        MacCatalyst["<b>MacCatalyst</b><br/>net10.0-maccatalyst<br/>Min Version: 15.0"]
        Windows["<b>Windows</b><br/>net10.0-windows10.0.19041.0<br/>Min Version: 10.0.17763.0"]
    end
    
    MAUI --> Android
    MAUI --> iOS
    MAUI --> MacCatalyst
    MAUI --> Windows
```

**Platform-Specific Configuration:**

- **ClientApp (Native MAUI):** Full native UI implementation
  - Targets: `net10.0-android`, `net10.0-ios`, `net10.0-maccatalyst`, `net10.0-windows`
  - Package: `Microsoft.Maui.Controls 9.0.30`
  
- **HybridApp (MAUI + Blazor):** Blazor components hosted in MAUI WebView
  - Targets: `net10.0-android`, `net10.0-ios`, `net10.0-maccatalyst`, `net10.0-windows`
  - Package: `Microsoft.AspNetCore.Components.WebView.Maui 9.0.30`

**Sources:** [src/ClientApp/ClientApp.csproj:4-41](), [src/HybridApp/HybridApp.csproj:4-45]()

---

## Backend Technologies

### ASP.NET Core Web APIs

All backend microservices use **ASP.NET Core 10.0.5** with minimal APIs and versioned endpoints.

```mermaid
graph TB
    subgraph APITechnologies ["API Technologies"]
        MinimalAPI["<b>Minimal APIs</b><br/>ASP.NET Core 10.0.5"]
        ApiVersioning["<b>Asp.Versioning 10.0.0-preview</b><br/>API Version Management"]
        OpenAPI["<b>Microsoft.AspNetCore.OpenApi 10.0.5</b><br/>API Documentation"]
        Scalar["<b>Scalar.AspNetCore 2.8.6</b><br/>API Explorer UI"]
    end
    
    subgraph APIServices ["API Services"]
        CatalogAPI["Catalog.API"]
        BasketAPI["Basket.API"]
        OrderingAPI["Ordering.API"]
        IdentityAPI["Identity.API"]
    end
    
    MinimalAPI --> CatalogAPI
    MinimalAPI --> BasketAPI
    MinimalAPI --> OrderingAPI
    MinimalAPI --> IdentityAPI
    
    ApiVersioning -.->|"v1, v2"| CatalogAPI
    OpenAPI -.-> Scalar
```

**Key Packages:**

| Package | Version | Purpose |
|---------|---------|---------|
| Asp.Versioning.Http | 10.0.0-preview.2 | HTTP API versioning |
| Asp.Versioning.Http.Client | 10.0.0-preview.2 | Client-side version handling |
| Asp.Versioning.Mvc.ApiExplorer | 10.0.0-preview.2 | Version metadata for OpenAPI |
| Microsoft.AspNetCore.OpenApi | 10.0.5 | OpenAPI document generation |
| Scalar.AspNetCore | 2.8.6 | Interactive API documentation |

**Sources:** [Directory.Packages.props:11,26-29,38,93]()

### gRPC Service Communication

**gRPC 2.76.0** provides high-performance, contract-first communication between services.

| Package | Version | Purpose |
|---------|---------|---------|
| Grpc.AspNetCore | 2.76.0 | Server-side gRPC support |
| Grpc.Net.ClientFactory | 2.76.0 | HTTP/2-based gRPC clients |
| Grpc.Tools | 2.78.0 | Protocol buffer compiler |
| Google.Protobuf | 3.33.5 | Protocol buffer runtime |

**Usage Example:** The Basket API exposes gRPC services defined in `.proto` files:

- [src/ClientApp/ClientApp.csproj:81-84]() - ClientApp includes `basket.proto` for gRPC client generation

**Sources:** [Directory.Packages.props:9,81-83,88]()

### CQRS with MediatR

**MediatR 13.0.0** implements the Command Query Responsibility Segregation (CQRS) pattern, primarily in the Ordering API.

| Package | Version | Purpose |
|---------|---------|---------|
| MediatR | 13.0.0 | In-process messaging for CQRS |
| FluentValidation | 12.0.0 | Command/query validation |
| FluentValidation.DependencyInjectionExtensions | 12.0.0 | DI integration |

**Sources:** [Directory.Packages.props:86-87,95]()

---

## Data Persistence

### PostgreSQL Database

**PostgreSQL** with **Npgsql 10.0.1** serves as the primary relational database for Catalog, Ordering, Identity, and Webhooks services.

```mermaid
graph LR
    subgraph PostgreSQLStack ["PostgreSQL Stack"]
        Npgsql["<b>Npgsql 10.0.1</b><br/>PostgreSQL Driver"]
        EFCoreNpgsql["<b>Npgsql.EntityFrameworkCore<br/>.PostgreSQL 10.0.1</b><br/>EF Core Provider"]
        EFCore["<b>Entity Framework Core 10.0.5</b><br/>ORM"]
        Migrations["<b>EF Core Migrations</b><br/>Schema Management"]
    end
    
    subgraph ServicesUsingPostgreSQL ["Services Using PostgreSQL"]
        CatalogDB["Catalog.API<br/>Product Catalog"]
        OrderingDB["Ordering.API<br/>Orders & Domain Entities"]
        IdentityDB["Identity.API<br/>Users & Tokens"]
        WebhooksDB["Webhooks.API<br/>Subscriptions"]
    end
    
    EFCore --> EFCoreNpgsql
    EFCoreNpgsql --> Npgsql
    
    CatalogDB --> EFCore
    OrderingDB --> EFCore
    IdentityDB --> EFCore
    WebhooksDB --> EFCore
```

**Entity Framework Core Tools:**

| Package | Version | Purpose |
|---------|---------|---------|
| Npgsql.EntityFrameworkCore.PostgreSQL | 10.0.1 | PostgreSQL EF Core provider |
| Microsoft.EntityFrameworkCore.Tools | 10.0.5 | Migration commands |
| Aspire.Npgsql.EntityFrameworkCore.PostgreSQL | 13.2.0 | Aspire integration |

**Sources:** [Directory.Packages.props:21,45-46]()

### Vector Embeddings with pgvector

**pgvector** extends PostgreSQL with vector similarity search capabilities for AI-powered semantic search in the Catalog service.

| Package | Version | Purpose |
|---------|---------|---------|
| Pgvector | 0.3.2 | PostgreSQL vector data type |
| Pgvector.EntityFrameworkCore | 0.3.0 | EF Core integration for vectors |

**Sources:** [Directory.Packages.props:50-51]()

### Redis Cache

**Redis** via **StackExchange.Redis** provides in-memory caching and session storage for the Basket API.

| Package | Version | Purpose |
|---------|---------|---------|
| Aspire.StackExchange.Redis | 13.2.0 | Redis client with Aspire integration |

**Sources:** [Directory.Packages.props:23]()

---

## Messaging & Integration

### RabbitMQ Event Bus

**RabbitMQ** implements the event bus for asynchronous, event-driven communication between microservices.

```mermaid
graph TB
    subgraph RabbitMQIntegration ["RabbitMQ Integration"]
        AspireRabbit["Aspire.RabbitMQ.Client 13.2.0"]
        EventBus["EventBusRabbitMQ<br/>Shared Library"]
    end
    
    subgraph EventPublishers ["Event Publishers"]
        CatalogPub["Catalog.API<br/>ProductPriceChangedIntegrationEvent"]
        OrderingPub["Ordering.API<br/>OrderStatus Events"]
        BasketPub["Basket.API<br/>OrderStartedIntegrationEvent"]
    end
    
    subgraph EventSubscribers ["Event Subscribers"]
        OrderingSub["Ordering.API<br/>Stock Events"]
        CatalogSub["Catalog.API<br/>Order Events"]
        OrderProcessor["OrderProcessor Worker<br/>Payment Events"]
        PaymentProcessor["PaymentProcessor Worker<br/>Order Events"]
    end
    
    EventBus --> AspireRabbit
    
    CatalogPub --> EventBus
    OrderingPub --> EventBus
    BasketPub --> EventBus
    
    EventBus --> OrderingSub
    EventBus --> CatalogSub
    EventBus --> OrderProcessor
    EventBus --> PaymentProcessor
```

**Sources:** [Directory.Packages.props:22]()

---

## Authentication & Security

### Duende IdentityServer

**Duende IdentityServer 7.3.2** provides OAuth 2.0 and OpenID Connect authentication server functionality.

```mermaid
graph TB
    subgraph IdentityStack ["Identity Stack"]
        DuendeIS["<b>Duende.IdentityServer 7.3.2</b><br/>OAuth2/OIDC Server"]
        DuendeASPID["<b>Duende.IdentityServer.AspNetIdentity 7.3.2</b><br/>ASP.NET Identity Integration"]
        DuendeEF["<b>Duende.IdentityServer.EntityFramework 7.3.2</b><br/>Persistence Layer"]
        AspNetIdentity["<b>ASP.NET Core Identity 10.0.5</b><br/>User Management"]
    end
    
    subgraph ClientAuthentication ["Client Authentication"]
        WebApp["WebApp<br/>OpenID Connect"]
        MobileApps["Mobile Apps<br/>IdentityModel.OidcClient 6.0.0"]
        APIs["Backend APIs<br/>JWT Bearer Tokens"]
    end
    
    DuendeIS --> DuendeASPID
    DuendeIS --> DuendeEF
    DuendeASPID --> AspNetIdentity
    
    WebApp -.->|"Authentication"| DuendeIS
    MobileApps -.->|"Authentication"| DuendeIS
    APIs -.->|"Token Validation"| DuendeIS
```

**IdentityServer Packages:**

| Package | Version | Purpose |
|---------|---------|---------|
| Duende.IdentityServer | 7.3.2 | Core IdentityServer functionality |
| Duende.IdentityServer.AspNetIdentity | 7.3.2 | ASP.NET Identity integration |
| Duende.IdentityServer.EntityFramework | 7.3.2 | EF Core stores for configuration |

**Sources:** [Directory.Packages.props:10,73-77]()

---

## AI & Machine Learning Integration

### OpenAI Integration

The application supports both **Azure OpenAI** and **OpenAI API** via the `Microsoft.Extensions.AI` abstractions.

```mermaid
graph TB
    subgraph AIServiceIntegration ["AI Service Integration"]
        AspireOpenAI["Aspire.Azure.AI.OpenAI<br/>13.2.0-preview"]
        ChatClient["IChatClient<br/>Microsoft.Extensions.AI"]
    end
    
    subgraph AIProviders ["AI Providers"]
        AzureOpenAI["Azure OpenAI Service"]
        OpenAI["OpenAI API"]
        Ollama["Ollama Local LLM"]
    end
    
    subgraph AIFeatures ["AI-Enabled Features"]
        Chatbot["WebApp Chatbot<br/>ChatState.cs"]
        SemanticSearch["Catalog Semantic Search<br/>pgvector"]
    end
    
    AspireOpenAI --> ChatClient
    ChatClient -.-> AzureOpenAI
    ChatClient -.-> OpenAI
    ChatClient -.-> Ollama
    
    Chatbot --> ChatClient
```

**Chatbot Capabilities:**
The `ChatState` class implements function calling (tools) for:
- `GetUserInfo`: Retrieves user profile from claims [src/WebApp/Components/Chatbot/ChatState.cs:97-115]()
- `SearchCatalog`: Performs semantic search on products [src/WebApp/Components/Chatbot/ChatState.cs:117-134]()
- `AddToCart`: Adds items to the shopping basket [src/WebApp/Components/Chatbot/ChatState.cs:136-153]()
- `GetCartContents`: Lists items in the current basket [src/WebApp/Components/Chatbot/ChatState.cs:155-167]()

**Sources:** [Directory.Packages.props:24](), [src/WebApp/Components/Chatbot/ChatState.cs:39-48]()

---

## Observability & Monitoring

### OpenTelemetry

**OpenTelemetry 1.15.0** provides distributed tracing, metrics, and logging. The `eShop.ServiceDefaults` library centralizes this configuration.

| Package | Version | Purpose |
|---------|---------|---------|
| OpenTelemetry.Extensions.Hosting | 1.15.0 | Hosting integration |
| OpenTelemetry.Instrumentation.AspNetCore | 1.15.0 | ASP.NET Core instrumentation |
| OpenTelemetry.Instrumentation.Http | 1.15.0 | HttpClient instrumentation |
| OpenTelemetry.Exporter.OpenTelemetryProtocol | 1.15.0 | OTLP exporter |

**Instrumentation:**
The application configures meters and tracers for AI operations using the `Experimental.Microsoft.Extensions.AI` source [src/eShop.ServiceDefaults/Extensions.cs:64,77]().

**Sources:** [Directory.Packages.props:66-71](), [src/eShop.ServiceDefaults/Extensions.cs:50-83]()

---

## Package Version Management

### Centralized Package Management

All NuGet package versions are managed centrally via `Directory.Packages.props` [Directory.Packages.props:1-97]().

**Version Variables:**

| Variable | Version |
|----------|---------|
| `DotnetPackagesVersion` | 10.0.5 |
| `MicrosoftExtensionsVersion` | 10.4.0 |
| `AspireVersion` | 13.2.0 |
| `GrpcVersion` | 2.76.0 |
| `DuendeVersion` | 7.3.1 |
| `ApiVersioningVersion` | 10.0.0-preview.2 |

**Sources:** [Directory.Packages.props:5-11]()

---

## Technology Version Summary

| Technology | Version |
|------------|---------|
| .NET | 10.0.100 |
| ASP.NET Core | 10.0.5 |
| .NET Aspire | 13.2.0 |
| Entity Framework Core | 10.0.5 |
| PostgreSQL (Npgsql) | 10.0.1 |
| .NET MAUI | 9.0.40 |
| gRPC | 2.76.0 |
| Duende IdentityServer | 7.3.2 |
| OpenTelemetry | 1.15.0 |
| MSTest | 4.0.2 |

**Sources:** [Directory.Packages.props:1-97](), [global.json:3]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/configuration.vs.winget](.config/configuration.vs.winget)
- [.config/configuration.vsCode.winget](.config/configuration.vsCode.winget)
- [.devcenter/catalog/definitions/imagedefinition.yaml](.devcenter/catalog/definitions/imagedefinition.yaml)
- [README.md](README.md)
- [global.json](global.json)
- [src/eShop.AppHost/appsettings.json](src/eShop.AppHost/appsettings.json)

</details>



This document provides step-by-step instructions for setting up the eShop reference application locally and deploying it to Azure. It covers prerequisites, development environment configuration, running the application using .NET Aspire orchestration, and deployment options.

For detailed information about the overall system architecture, see [Architecture Overview](#1.1). For comprehensive deployment strategies and CI/CD configuration, see [CI/CD Pipelines](#7.2).

## Prerequisites

The eShop application requires specific tools and runtime environments to function properly. This version of the application is built on **.NET 10** and uses **.NET Aspire** for orchestration.

### Required Components

| Component | Version | Purpose |
|-----------|---------|---------|
| .NET SDK | 10.0.100+ | Runtime and compilation [global.json:1-6]() |
| Docker Desktop | Latest | Container orchestration for infrastructure [README.md:19-19]() |
| Visual Studio 2022 | 17.10+ (Windows) | IDE with Aspire support [README.md:22-22]() |
| Visual Studio Code | Latest (Optional) | Cross-platform development [README.md:58-58]() |

### Platform-Specific Setup

#### Windows Development Environment

```mermaid
flowchart TD
    Start["Development Setup"] --> VSChoice{"Choose IDE"}
    VSChoice --> VS["Visual Studio 2022"]
    VSChoice --> VSCode["Visual Studio Code"]
    VSChoice --> CLI["Command Line Only"]
    
    VS --> VSWorkloads["Install Workloads:<br/>• ASP.NET and web development<br/>• .NET Aspire SDK<br/>• .NET MAUI (optional)"]
    VSCode --> VSCodeExt["Install Extensions:<br/>• C# Dev Kit<br/>• .NET MAUI (optional)"]
    CLI --> DotNetSDK["Install .NET 10 SDK"]
    
    VSWorkloads --> Docker["Install Docker Desktop"]
    VSCodeExt --> Docker
    DotNetSDK --> Docker
    
    Docker --> AutoSetup{"Automated Setup?"}
    AutoSetup --> WinGet["PowerShell WinGet Configuration"]
    AutoSetup --> Manual["Manual Installation"]
    
    WinGet --> WinGetVS["vside.dsc.yaml<br/>Visual Studio setup"]
    WinGet --> WinGetCode["vscode.dsc.yaml<br/>VS Code setup"]
    
    WinGetVS --> Ready["Environment Ready"]
    WinGetCode --> Ready
    Manual --> Ready
```

The automated setup uses Desired State Configuration (DSC) files for streamlined environment preparation:
* **Visual Studio Setup**: Uses [.config/configuration.vs.winget]() which installs `Microsoft.VisualStudio.Workload.NetWeb`, `Microsoft.VisualStudio.Workload.NetCrossPlat`, and the `aspire` component [.config/configuration.vs.winget:115-115]().
* **VS Code Setup**: Uses [.config/configuration.vsCode.winget]() which installs the C# Dev Kit (`ms-dotnettools.csdevkit`) and Docker extensions [.config/configuration.vsCode.winget:154-168]().

**Sources:** [README.md:21-60](), [.config/configuration.vs.winget:115-115](), [.config/configuration.vsCode.winget:154-168](), [global.json:1-6]()

#### Cross-Platform Development

For macOS, Linux, and Windows without Visual Studio, the setup process focuses on .NET SDK installation and optional tooling.

```mermaid
flowchart LR
    CrossPlatform["Cross-Platform Setup"] --> DotNetInstall["Install .NET 10 SDK"]
    DotNetInstall --> DockerInstall["Install Docker Desktop"]
    DockerInstall --> Optional["Optional Components"]
    
    Optional --> VSCodeInstall["Visual Studio Code<br/>+ C# Dev Kit"]
    Optional --> MAUIWorkload["MAUI Workload<br/>dotnet workload install maui"]
    Optional --> RosettaNote["macOS Apple Silicon:<br/>Rosetta 2 for grpc-tools"]
    
    VSCodeInstall --> DevReady["Development Ready"]
    MAUIWorkload --> DevReady
    RosettaNote --> DevReady
```

**Sources:** [README.md:42-62](), [global.json:1-6]()

## Local Development Setup

### Solution Structure and Startup Configuration

The eShop solution uses a filtered solution file approach for different development scenarios:

```mermaid
flowchart TD
    Repository["eShop Repository"] --> SolutionFiles["Solution Files"]
    SolutionFiles --> FullSolution["eShop.sln<br/>Complete solution"]
    SolutionFiles --> WebFilter["eShop.Web.slnf<br/>Web-focused filter"]
    
    WebFilter --> StartupProject["eShop.AppHost.csproj<br/>Startup Project"]
    StartupProject --> AspireOrchestration["Aspire Orchestration"]
    
    AspireOrchestration --> Services["Orchestrated Services"]
    Services --> CatalogAPI["Catalog.API"]
    Services --> BasketAPI["Basket.API"] 
    Services --> OrderingAPI["Ordering.API"]
    Services --> IdentityAPI["Identity.API"]
    Services --> WebApp["WebApp (Blazor)"]
    Services --> Infrastructure["Infrastructure<br/>• PostgreSQL<br/>• Redis<br/>• RabbitMQ"]
```

**Sources:** [README.md:68-71]()

### Running the Application

#### Visual Studio Execution

When using Visual Studio 2022, the application startup follows this sequence:

1. Open `eShop.Web.slnf` solution filter [README.md:69-69]().
2. Ensure `eShop.AppHost.csproj` is set as the startup project [README.md:70-70]().
3. Execute with **Ctrl+F5** (run without debugging) to launch the Aspire dashboard [README.md:71-71]().

#### Command Line Execution

For command-line development, use the `dotnet run` command targeting the `AppHost` project:

```bash
dotnet run --project src/eShop.AppHost/eShop.AppHost.csproj
```

The application will display the Aspire dashboard URL in the console output:
```
Login to the dashboard at: http://localhost:19888/login?t=uniquelogincodeforyou
```

**Sources:** [README.md:68-82]()

## Application Startup Process

The following diagram illustrates how the `eShop.AppHost` orchestrates the complete application stack:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant AppHost as "eShop.AppHost"
    participant Docker as "Docker Desktop"
    participant Services as "Microservices"
    participant Dashboard as "Aspire Dashboard"
    
    Dev->>AppHost: "dotnet run --project eShop.AppHost.csproj"
    AppHost->>Docker: "Start infrastructure containers"
    Docker-->>AppHost: "PostgreSQL, Redis, RabbitMQ ready"
    
    AppHost->>Services: "Start Catalog.API"
    AppHost->>Services: "Start Basket.API"
    AppHost->>Services: "Start Ordering.API"
    AppHost->>Services: "Start Identity.API"
    AppHost->>Services: "Start WebApp"
    
    Services-->>AppHost: "Services healthy"
    AppHost->>Dashboard: "Initialize dashboard"
    Dashboard-->>Dev: "Dashboard URL with login token"
    
    Note over Dev,Dashboard: "Access application through Aspire dashboard"
```

**Sources:** [README.md:74-82]()

## AI Integration Configuration

### Azure OpenAI Setup

The eShop application includes AI-powered features that can integrate with Azure OpenAI services. Configuration requires updates to the AppHost project:

#### Connection String Configuration

Add the Azure OpenAI connection details to [src/eShop.AppHost/appsettings.json]():

```json
{
  "ConnectionStrings": {
    "OpenAi": "Endpoint=xxx;Key=xxx;"
  }
}
```

#### Program Configuration

Enable OpenAI integration in `eShop.AppHost`'s `Program.cs` by setting the `useOpenAI` flag to `true` [README.md:94-98]().

The AI integration supports multiple providers including Azure OpenAI, OpenAI API, and local Ollama models for semantic search and chatbot functionality.

**Sources:** [README.md:84-100](), [src/eShop.AppHost/appsettings.json:9-11]()

## Azure Deployment

### Azure Developer CLI Integration

The eShop application supports streamlined Azure deployment using Azure Developer CLI (`azd`):

```mermaid
flowchart TD
    AzdSetup["Azure Developer CLI Setup"] --> AzdAuth["azd auth login"]
    AzdAuth --> AzdInit["azd init"]
    
    AzdInit --> ProjectDetection["Detect .NET Aspire Project"]
    ProjectDetection --> ServiceSelection["Select Internet-exposed Services<br/>(webapp recommended)"]
    ServiceSelection --> EnvironmentNaming["Name Environment"]
    
    EnvironmentNaming --> AzdUp["azd up"]
    AzdUp --> AzureProvisioning["Provision Azure Resources"]
    AzureProvisioning --> Deployment["Deploy Application"]
    Deployment --> WebappURL["Receive Webapp URL"]
    
    WebappURL --> Updates["Subsequent Updates:<br/>azd up for redeployment"]
```

#### Deployment Commands

1. **Authentication**: `azd auth login` [README.md:109-109]()
2. **Initialization**: `azd init` (select "Use code in the current directory") [README.md:112-116]()
3. **Deployment**: `azd up` (provisions and deploys) [README.md:122-122]()

The deployment process automatically detects the .NET Aspire configuration and provisions appropriate Azure resources for the microservices architecture.

**Sources:** [README.md:102-131]()

## Development Workflow

### HTTPS Certificate Setup

The application requires HTTPS development certificates for secure communication between services:

```bash
dotnet dev-certs https --trust
```

Close all browser tabs after certificate installation to ensure proper certificate recognition [README.md:82-82]().

### Docker Requirements

Docker Desktop must be running before starting the application, as the infrastructure services (PostgreSQL, Redis, RabbitMQ) operate within containers orchestrated by the AppHost [README.md:65-67]().

**Sources:** [README.md:65-82]()

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Aspire dashboard not accessible | Verify Docker Desktop is running [README.md:65-67]() |
| HTTPS certificate errors | Run `dotnet dev-certs https --trust` [README.md:82-82]() |
| Service startup failures | Check Docker container logs in Aspire dashboard |
| Port conflicts | Restart Docker Desktop and application |

For advanced deployment scenarios and production configurations, refer to the [eShop on Azure repository](https://github.com/Azure-Samples/eShopOnAzure) which provides Azure-optimized deployment templates [README.md:140-143]().

**Sources:** [README.md:65-143]()

---

# Page: Application Structure

# Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [Directory.Build.props](Directory.Build.props)
- [Directory.Packages.props](Directory.Packages.props)
- [eShop.Web.slnf](eShop.Web.slnf)
- [eShop.slnx](eShop.slnx)
- [src/Catalog.API/Catalog.API.csproj](src/Catalog.API/Catalog.API.csproj)
- [src/Catalog.API/Extensions/Extensions.cs](src/Catalog.API/Extensions/Extensions.cs)
- [src/Catalog.API/Services/CatalogAI.cs](src/Catalog.API/Services/CatalogAI.cs)
- [src/ClientApp/ClientApp.csproj](src/ClientApp/ClientApp.csproj)
- [src/ClientApp/ViewModels/OrderDetailViewModel.cs](src/ClientApp/ViewModels/OrderDetailViewModel.cs)
- [src/HybridApp/Components/Routes.razor](src/HybridApp/Components/Routes.razor)
- [src/HybridApp/HybridApp.csproj](src/HybridApp/HybridApp.csproj)
- [src/WebApp/Extensions/Extensions.cs](src/WebApp/Extensions/Extensions.cs)
- [src/WebApp/WebApp.csproj](src/WebApp/WebApp.csproj)
- [src/eShop.AppHost/Extensions.cs](src/eShop.AppHost/Extensions.cs)
- [src/eShop.AppHost/Program.cs](src/eShop.AppHost/Program.cs)
- [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj](tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj)

</details>



## Purpose and Scope

This page explains the overall organization of the eShop codebase, including the physical directory structure, project categories, dependency relationships, and common patterns used across projects. This document provides a structural overview of how the code is organized on disk and in the solution.

For detailed information about:
- Solution file structure and project groupings, see [Solution Organization](#2.1)
- Centralized package version management, see [Centralized Package Management](#2.2)
- The shared infrastructure library, see [Service Defaults Library](#2.3)
- The .NET Aspire orchestration configuration, see [Application Host & Orchestration](#3.1)

## High-Level Directory Structure

The eShop repository follows a standard .NET solution structure with clear separation between source code, tests, and configuration:

```
eShop/
├── src/                          # Source projects
│   ├── eShop.AppHost/           # Aspire orchestration host
│   ├── Catalog.API/             # Catalog microservice
│   ├── Basket.API/              # Basket microservice
│   ├── Ordering.API/            # Ordering microservice
│   ├── Identity.API/            # Identity microservice
│   ├── Webhooks.API/            # Webhooks microservice
│   ├── mobile-bff/              # Mobile Backend-for-Frontend
│   ├── OrderProcessor/          # Order processing worker
│   ├── PaymentProcessor/        # Payment processing worker
│   ├── WebApp/                  # Blazor Server web application
│   ├── ClientApp/               # .NET MAUI native mobile app
│   ├── HybridApp/               # MAUI + Blazor hybrid app
│   ├── WebAppComponents/        # Shared Blazor components
│   ├── eShop.ServiceDefaults/   # Shared infrastructure library
│   └── EventBusRabbitMQ/        # Event bus implementation
├── tests/                        # Test projects
│   ├── Basket.UnitTests/
│   ├── Ordering.UnitTests/
│   ├── Ordering.FunctionalTests/
│   ├── Catalog.FunctionalTests/
│   └── ClientApp.UnitTests/
├── Directory.Packages.props      # Central package management
├── Directory.Build.props         # Global MSBuild properties
├── eShop.Web.slnf               # Solution filter for web projects
└── eShop.slnx                    # Main solution file (XML format)
```

**Sources:** [eShop.slnx:1-100](), [Directory.Packages.props:1-97](), [Directory.Build.props:1-21]()

## Project Categories

The eShop codebase organizes projects into distinct functional categories:

```mermaid
graph TB
    subgraph Orchestration["Orchestration Layer"]
        AppHost["eShop.AppHost<br/>(Project Type: Aspire.AppHost.Sdk)"]
    end
    
    subgraph Backend["Backend Services"]
        CatalogAPI["Catalog.API<br/>(ASP.NET Core Web API)"]
        BasketAPI["Basket.API<br/>(ASP.NET Core Web API)"]
        OrderingAPI["Ordering.API<br/>(ASP.NET Core Web API)"]
        IdentityAPI["Identity.API<br/>(ASP.NET Core Web API)"]
        WebhooksAPI["Webhooks.API<br/>(ASP.NET Core Web API)"]
        MobileBFF["mobile-bff<br/>(YARP Proxy)"]
    end
    
    subgraph Workers["Background Workers"]
        OrderProc["OrderProcessor<br/>(Worker Service)"]
        PaymentProc["PaymentProcessor<br/>(Worker Service)"]
    end
    
    subgraph Frontend["Frontend Applications"]
        WebApp["WebApp<br/>(Blazor Server)"]
        ClientApp["ClientApp<br/>(MAUI Multi-Target)"]
        HybridApp["HybridApp<br/>(MAUI + Blazor Hybrid)"]
    end
    
    subgraph Shared["Shared Libraries"]
        ServiceDefaults["eShop.ServiceDefaults<br/>(Class Library)"]
        EventBus["EventBusRabbitMQ<br/>(Class Library)"]
        Components["WebAppComponents<br/>(Razor Class Library)"]
    end
    
    subgraph Tests["Test Projects"]
        UnitTests["*.UnitTests<br/>(MSTest Projects)"]
        FuncTests["*.FunctionalTests<br/>(MSTest + WebApplicationFactory)"]
    end
    
    AppHost -.->|"orchestrates"| Backend
    AppHost -.->|"orchestrates"| Workers
    AppHost -.->|"orchestrates"| Frontend
    
    Backend -->|"uses"| ServiceDefaults
    Backend -->|"uses"| EventBus
    Workers -->|"uses"| ServiceDefaults
    Workers -->|"uses"| EventBus
    WebApp -->|"uses"| ServiceDefaults
    WebApp -->|"uses"| Components
    HybridApp -->|"uses"| Components
    
    Tests -.->|"tests"| Backend
    Tests -.->|"tests"| Frontend
```

**Sources:** [src/eShop.AppHost/Program.cs:23-77](), [src/Catalog.API/Catalog.API.csproj:39-43](), [src/WebApp/WebApp.csproj:13-17]()

## Project Dependencies and Relationships

The following diagram illustrates how major projects reference each other and their shared dependencies as defined in their project files:

```mermaid
graph TB
    subgraph src["src/ Directory"]
        direction TB
        
        subgraph apis["Backend APIs"]
            CatalogAPI["Catalog.API"]
            BasketAPI["Basket.API"]
            OrderingAPI["Ordering.API"]
            IdentityAPI["Identity.API"]
            WebhooksAPI["Webhooks.API"]
        end
        
        subgraph clients["Client Applications"]
            WebApp["WebApp"]
            ClientApp["ClientApp"]
            HybridApp["HybridApp"]
        end
        
        subgraph shared["Shared Libraries"]
            ServiceDefaults["eShop.ServiceDefaults"]
            EventBusRabbitMQ["EventBusRabbitMQ"]
            WebAppComponents["WebAppComponents"]
        end
        
        AppHost["eShop.AppHost"]
    end
    
    CatalogAPI -->|"ProjectReference"| ServiceDefaults
    CatalogAPI -->|"ProjectReference"| EventBusRabbitMQ
    
    WebApp -->|"ProjectReference"| ServiceDefaults
    WebApp -->|"ProjectReference"| EventBusRabbitMQ
    WebApp -->|"ProjectReference"| WebAppComponents
    
    HybridApp -->|"ProjectReference"| WebAppComponents
    
    AppHost -->|"WithReference"| CatalogAPI
    AppHost -->|"WithReference"| BasketAPI
    AppHost -->|"WithReference"| OrderingAPI
    AppHost -->|"WithReference"| IdentityAPI
    AppHost -->|"WithReference"| WebApp
```

**Sources:** [src/Catalog.API/Catalog.API.csproj:39-43](), [src/WebApp/WebApp.csproj:13-17](), [src/HybridApp/HybridApp.csproj:73-75](), [src/eShop.AppHost/Program.cs:23-77]()

## Framework Targets and Multi-Targeting

The eShop solution targets .NET 10 across all projects, with multi-targeting used for cross-platform mobile applications:

### Standard Backend Projects

All backend services and shared libraries target a single framework:

| Project Type | Target Framework | Example Projects |
|-------------|------------------|------------------|
| ASP.NET Core APIs | `net10.0` | Catalog.API, Basket.API, Ordering.API, Identity.API, Webhooks.API |
| Worker Services | `net10.0` | OrderProcessor, PaymentProcessor |
| Class Libraries | `net10.0` | eShop.ServiceDefaults, EventBusRabbitMQ |
| Blazor Server | `net10.0` | WebApp |
| Razor Class Library | `net10.0` | WebAppComponents |

**Sources:** [src/Catalog.API/Catalog.API.csproj:4](), [src/WebApp/WebApp.csproj:4](), [Directory.Packages.props:5]()

### Multi-Targeted Mobile Projects

The mobile applications use multi-targeting to support multiple platforms from a single codebase:

```mermaid
graph LR
    subgraph ClientApp["ClientApp Project"]
        direction TB
        CA_Android["net10.0-android"]
        CA_iOS["net10.0-ios"]
        CA_MacCatalyst["net10.0-maccatalyst"]
        CA_Windows["net10.0-windows10.0.19041.0"]
        CA_Library["net10.0<br/>(Library Target)"]
    end
    
    subgraph HybridApp["HybridApp Project"]
        direction TB
        HA_Android["net10.0-android"]
        HA_iOS["net10.0-ios"]
        HA_MacCatalyst["net10.0-maccatalyst"]
        HA_Windows["net10.0-windows10.0.19041.0"]
    end
    
    ClientApp -->|"ManagePackageVersionsCentrally: false"| Note1["Independent package versions"]
    HybridApp -->|"ManagePackageVersionsCentrally: false"| Note1
```

The `ClientApp` project targets five frameworks:
- `net10.0-android` - Android applications
- `net10.0-ios` - iOS applications
- `net10.0-maccatalyst` - macOS via Mac Catalyst
- `net10.0-windows10.0.19041.0` - Windows applications
- `net10.0` - Class library target for unit testing

**Sources:** [src/ClientApp/ClientApp.csproj:4-5](), [src/HybridApp/HybridApp.csproj:4-5]()

## Package Management Patterns

The solution uses two distinct package management approaches:

### Centralized Package Management (Default)

Most projects in the solution use centralized package version management through `Directory.Packages.props`:

```xml
<PropertyGroup>
  <ManagePackageVersionsCentrally>true</ManagePackageVersionsCentrally>
  <CentralPackageTransitivePinningEnabled>true</CentralPackageTransitivePinningEnabled>
</PropertyGroup>
```

Version variables are defined at the top level, including:
- `DotnetPackagesVersion`: 10.0.5 [Directory.Packages.props:5]()
- `MicrosoftExtensionsVersion`: 10.4.0 [Directory.Packages.props:6]()
- `AspireVersion`: 13.2.0 [Directory.Packages.props:7]()
- `GrpcVersion`: 2.76.0 [Directory.Packages.props:9]()
- `DuendeVersion`: 7.3.1 [Directory.Packages.props:10]()

**Sources:** [Directory.Packages.props:1-12]()

### Independent Package Management (MAUI Projects)

The mobile MAUI projects opt out of centralized management:

```xml
<ManagePackageVersionsCentrally>false</ManagePackageVersionsCentrally>
```

This is specified in:
- [src/ClientApp/ClientApp.csproj:22]()
- [src/HybridApp/HybridApp.csproj:23]()
- [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:10]()

These projects manage their package versions independently because they require specific MAUI package versions (e.g., `9.0.30` or `9.0.40`) that may differ from the rest of the solution.

**Sources:** [src/ClientApp/ClientApp.csproj:71-73](), [src/HybridApp/HybridApp.csproj:66-68](), [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:15-18]()

## Project Type Categories

### SDK-Style Project Types

Each project uses an appropriate MSBuild SDK based on its purpose:

| SDK | Usage | Example Projects |
|-----|-------|------------------|
| `Microsoft.NET.Sdk` | Standard .NET class libraries | eShop.ServiceDefaults, EventBusRabbitMQ |
| `Microsoft.NET.Sdk.Web` | ASP.NET Core web applications and APIs | Catalog.API, WebApp |
| `Microsoft.NET.Sdk.Razor` | Razor component libraries and hybrid apps | WebAppComponents, HybridApp |
| `MSTest.Sdk` | MSTest test projects | ClientApp.UnitTests |
| `Aspire.AppHost.Sdk` | .NET Aspire orchestration | eShop.AppHost |

**Sources:** [src/Catalog.API/Catalog.API.csproj:1](), [src/HybridApp/HybridApp.csproj:1](), [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:1]()

### Common Project Properties

Global MSBuild properties are defined in `Directory.Build.props` to ensure consistency:

```xml
<PropertyGroup>
  <TreatWarningsAsErrors>true</TreatWarningsAsErrors>
  <ImplicitUsings>enable</ImplicitUsings>
  <UseArtifactsOutput>true</UseArtifactsOutput>
</PropertyGroup>
```

**Sources:** [Directory.Build.props:5-12]()

## Dependency Update Management

The solution uses Dependabot for automated dependency updates. Package groups are organized by technology stack to ensure related packages (like `OpenTelemetry.*` or `Microsoft.AspNetCore.*`) are updated together in a single pull request.

**Sources:** [.github/dependabot.yml:1-63]()

## Test Project Organization

Test projects are located in the `tests/` directory and use MSTest.

| Test Project | Project Under Test | Test Type |
|-------------|-------------------|-----------|
| `ClientApp.UnitTests` | ClientApp | MAUI application unit tests |
| `Catalog.FunctionalTests` | Catalog.API | Integration tests with WebApplicationFactory |
| `Ordering.FunctionalTests` | Ordering.API | Integration tests with WebApplicationFactory |

**Sources:** [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:22](), [src/Catalog.API/Catalog.API.csproj:50]()

## Solution Filters

The solution provides filtered views for different development scenarios, such as `eShop.Web.slnf`, which excludes MAUI native applications to allow developers to focus on the web and backend stack with a smaller project subset.

**Sources:** [eShop.Web.slnf:1-50]()

---

# Page: Solution Organization

# Solution Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eShop.Web.slnf](eShop.Web.slnf)
- [eShop.slnx](eShop.slnx)
- [src/Ordering.API/GlobalUsings.cs](src/Ordering.API/GlobalUsings.cs)
- [src/Ordering.API/Infrastructure/OrderingContextSeed.cs](src/Ordering.API/Infrastructure/OrderingContextSeed.cs)
- [src/Ordering.API/Ordering.API.csproj](src/Ordering.API/Ordering.API.csproj)
- [src/Ordering.Domain/AggregatesModel/BuyerAggregate/CardType.cs](src/Ordering.Domain/AggregatesModel/BuyerAggregate/CardType.cs)
- [src/Ordering.Infrastructure/EntityConfigurations/CardTypeEntityTypeConfiguration.cs](src/Ordering.Infrastructure/EntityConfigurations/CardTypeEntityTypeConfiguration.cs)
- [src/WebhookClient/WebhookClient.csproj](src/WebhookClient/WebhookClient.csproj)
- [src/Webhooks.API/Webhooks.API.csproj](src/Webhooks.API/Webhooks.API.csproj)
- [src/eShop.AppHost/eShop.AppHost.csproj](src/eShop.AppHost/eShop.AppHost.csproj)
- [tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj](tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj)
- [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj](tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj)

</details>



The eShop solution is organized into a clear hierarchical structure that separates source code, tests, and configuration files. This organization supports the microservices architecture and makes it easy to navigate between different components of the system.

## Repository Structure

The repository follows a standard .NET solution layout with two primary directories:

- **src/**: Contains all application source code projects [eShop.slnx:2-22]()
- **tests/**: Contains test projects for validation and quality assurance [eShop.slnx:23-29]()

**High-Level Directory Structure**

```mermaid
graph TB
    Root["eShop Repository Root"]
    Root --> SrcDir["src/"]
    Root --> TestsDir["tests/"]
    Root --> ConfigFiles["Configuration Files"]
    
    SrcDir --> AppHost["eShop.AppHost/"]
    SrcDir --> ServiceDefaults["eShop.ServiceDefaults/"]
    SrcDir --> Microservices["Microservices/"]
    SrcDir --> ClientApps["Client Applications/"]
    SrcDir --> SharedLibs["Shared Libraries/"]
    
    TestsDir --> UnitTests["Unit Tests/"]
    TestsDir --> FunctionalTests["Functional Tests/"]
    
    ConfigFiles --> DirectoryPackages["Directory.Packages.props"]
    ConfigFiles --> EditorConfig[".editorconfig"]
    ConfigFiles --> NuGetConfig["NuGet.config"]
```

Sources: [eShop.slnx:1-36]()

## Solution Files

The solution includes several configuration files at the root level to manage dependencies and development standards:

| File | Purpose | Key Features |
|------|---------|--------------|
| `eShop.slnx` | Main solution file | Uses the new XML-based solution format to list all projects [eShop.slnx:1-36]() |
| `eShop.Web.slnf` | Solution filter file | A subset of 21 projects specifically for web-focused development [eShop.Web.slnf:1-27]() |
| `Directory.Packages.props` | Central package management | Manages NuGet package versions centrally across the solution [eShop.slnx:32-32]() |
| `.editorconfig` | Code style configuration | Defines formatting and style rules for consistency [eShop.slnx:31-31]() |
| `NuGet.config` | NuGet package sources | Configures package feed locations [eShop.slnx:33-33]() |

Sources: [eShop.slnx:1-36](), [eShop.Web.slnf:1-27]()

## Project Organization

The eShop solution contains multiple projects organized by functional purpose within the `/src/` folder.

### Orchestration Project

**eShop.AppHost** - .NET Aspire Orchestration

The `eShop.AppHost` project serves as the entry point for the entire application. It uses .NET Aspire to orchestrate microservices and infrastructure.

```mermaid
graph LR
    AppHost["src/eShop.AppHost/eShop.AppHost.csproj"]
    AppHost --> Basket["Basket.API"]
    AppHost --> Catalog["Catalog.API"]
    AppHost --> Identity["Identity.API"]
    AppHost --> Ordering["Ordering.API"]
    AppHost --> WebApp["WebApp"]
    
    AppHost --> Redis["Aspire.Hosting.Redis"]
    AppHost --> Postgres["Aspire.Hosting.PostgreSQL"]
    AppHost --> RabbitMQ["Aspire.Hosting.RabbitMQ"]
```

The AppHost references all primary service projects to manage their lifecycle and environment configuration.

Sources: [src/eShop.AppHost/eShop.AppHost.csproj:11-30]()

### Shared Libraries

Shared libraries provide common infrastructure and abstractions used across multiple microservices:

| Project | Purpose |
|---------|---------|
| `eShop.ServiceDefaults` | Standardizes OpenTelemetry, health checks, and service discovery [src/Ordering.API/Ordering.API.csproj:21-21]() |
| `EventBus` | Defines the core `IEventBus` interface and event abstractions [src/Ordering.API/GlobalUsings.cs:7-9]() |
| `EventBusRabbitMQ` | RabbitMQ-based implementation of the event bus [src/Ordering.API/Ordering.API.csproj:19-19]() |
| `IntegrationEventLogEF` | Transactional outbox pattern implementation using EF Core [src/Ordering.API/Ordering.API.csproj:20-20]() |

Sources: [src/Ordering.API/Ordering.API.csproj:19-24](), [src/Ordering.API/GlobalUsings.cs:7-10]()

### Microservices and DDD Layers

Microservices are located in the `src/` directory. While some services are contained in a single project (e.g., `Basket.API`), others like `Ordering` follow a Domain-Driven Design (DDD) structure:

**Ordering Service Internal Organization**

```mermaid
graph TB
    subgraph "Ordering Microservice (DDD)"
        API["src/Ordering.API/"]
        Domain["src/Ordering.Domain/"]
        Infra["src/Ordering.Infrastructure/"]
    end
    
    API --> Domain
    API --> Infra
    Infra --> Domain
    
    API -.->|Uses| MediatR["MediatR (Commands/Queries)"]
    Domain --> Aggregates["Aggregates (Order, Buyer)"]
    Infra --> Context["OrderingContext (EF Core)"]
```

- **Ordering.Domain**: Contains aggregates like `CardType` [src/Ordering.Domain/AggregatesModel/BuyerAggregate/CardType.cs:3-7]() and domain logic.
- **Ordering.Infrastructure**: Contains data persistence logic, such as `CardTypeEntityTypeConfiguration` [src/Ordering.Infrastructure/EntityConfigurations/CardTypeEntityTypeConfiguration.cs:3-17]() and the `OrderingContext`.
- **Ordering.API**: The entry point that uses `MediatR` [src/Ordering.API/GlobalUsings.cs:4-4]() and handles integration events [src/Ordering.API/GlobalUsings.cs:13-15]().

Sources: [src/Ordering.API/Ordering.API.csproj:22-23](), [src/Ordering.API/GlobalUsings.cs:1-30]()

### Client Applications

The solution includes multiple frontend projects targeting different platforms:

- **WebApp**: A Blazor-based web application [src/eShop.AppHost/eShop.AppHost.csproj:28-28]().
- **WebAppComponents**: Shared Razor components used across web and hybrid apps [eShop.slnx:19-19]().
- **ClientApp**: A .NET MAUI native application [eShop.slnx:21-21]().
- **HybridApp**: A .NET MAUI app using Blazor Hybrid [eShop.slnx:20-20]().
- **WebhookClient**: A specialized client for testing webhook integrations [src/WebhookClient/WebhookClient.csproj:1-17]().

Sources: [eShop.slnx:16-21](), [src/eShop.AppHost/eShop.AppHost.csproj:28-29]()

## Test Projects

The `tests/` directory is organized to mirror the `src/` directory, providing different levels of testing:

| Project | Type | Target |
|---------|------|--------|
| `Ordering.UnitTests` | Unit | Domain logic and handlers [eShop.slnx:27-27]() |
| `Ordering.FunctionalTests` | Functional | API endpoints using `TestHost` [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:14-14]() |
| `Catalog.FunctionalTests` | Functional | Catalog API integration [tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj:1-22]() |

Functional tests are built using `Aspire.AppHost.Sdk` to facilitate testing within the orchestrated environment [tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj:1-1]().

Sources: [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:1-23](), [tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj:1-22]()

---

# Page: Centralized Package Management

# Centralized Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/markdownlint-problem-matcher.json](.github/workflows/markdownlint-problem-matcher.json)
- [.github/workflows/markdownlint.yml](.github/workflows/markdownlint.yml)
- [.markdownlint.json](.markdownlint.json)
- [.markdownlintignore](.markdownlintignore)
- [Directory.Packages.props](Directory.Packages.props)
- [src/ClientApp/ClientApp.csproj](src/ClientApp/ClientApp.csproj)
- [src/ClientApp/ViewModels/OrderDetailViewModel.cs](src/ClientApp/ViewModels/OrderDetailViewModel.cs)
- [src/HybridApp/Components/Routes.razor](src/HybridApp/Components/Routes.razor)
- [src/HybridApp/HybridApp.csproj](src/HybridApp/HybridApp.csproj)
- [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj](tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj)

</details>



## Purpose and Scope

This document describes the centralized NuGet package version management system used in the eShop codebase. The system uses MSBuild's Central Package Management (CPM) feature to maintain consistent package versions across all projects in the solution through a single `Directory.Packages.props` file located at the repository root.

For information about other build and configuration concerns, see:
- Application structure and project organization: [Solution Organization](#2.1)
- Service configuration patterns: [Configuration Management](#5.5)
- CI/CD integration for package updates: [CI/CD Pipelines](#7.2)

## Central Package Management Overview

Central Package Management is an MSBuild feature that consolidates all NuGet package version definitions into a single file at the solution root. Instead of specifying versions in individual project files, projects reference packages without versions, and the central `Directory.Packages.props` file dictates which version is used.

### Key Benefits

| Benefit | Description |
|---------|-------------|
| **Consistency** | All projects use the same version of shared dependencies |
| **Maintainability** | Update package versions in one location instead of across dozens of project files |
| **Dependency Management** | Easily identify and update related packages that should version together |
| **Transitive Pinning** | Control transitive dependency versions through `CentralPackageTransitivePinningEnabled` |

**Centralized Version Resolution Flow**
```mermaid
graph TB
    subgraph "Solution Root"
        DPP["Directory.Packages.props<br/>(Central Version Management)"]
    end
    
    subgraph "Project Files"
        WebApp["WebApp.csproj<br/>PackageReference without Version"]
        CatalogAPI["Catalog.API.csproj<br/>PackageReference without Version"]
        OrderingAPI["Ordering.API.csproj<br/>PackageReference without Version"]
        BasketAPI["Basket.API.csproj<br/>PackageReference without Version"]
    end
    
    subgraph "Opt-Out Projects"
        ClientApp["ClientApp.csproj<br/>ManagePackageVersionsCentrally=false"]
        HybridApp["HybridApp.csproj<br/>ManagePackageVersionsCentrally=false"]
    end
    
    DPP -->|"provides versions"| WebApp
    DPP -->|"provides versions"| CatalogAPI
    DPP -->|"provides versions"| OrderingAPI
    DPP -->|"provides versions"| BasketAPI
    
    DPP -.->|"ignored by"| ClientApp
    DPP -.->|"ignored by"| HybridApp
```

**Sources:** [Directory.Packages.props:1-97](), [src/ClientApp/ClientApp.csproj:22](), [src/HybridApp/HybridApp.csproj:23]()

## Directory.Packages.props Structure

The `Directory.Packages.props` file is located at the repository root and contains two main sections: property definitions for version variables and package version declarations.

### Core Configuration Properties

The file begins with MSBuild property definitions that enable CPM and define version variables for major package groups:

[Directory.Packages.props:2-12]()

| Property | Value | Purpose |
|----------|-------|---------|
| `ManagePackageVersionsCentrally` | `true` | Enables Central Package Management for the solution |
| `CentralPackageTransitivePinningEnabled` | `true` | Allows controlling transitive dependency versions |
| `DotnetPackagesVersion` | `10.0.5` | Version for core .NET and ASP.NET packages |
| `MicrosoftExtensionsVersion` | `10.4.0` | Version for Microsoft.Extensions.* packages |
| `AspireVersion` | `13.2.0` | Version for stable Aspire packages |
| `AspireUnstablePackagesVersion` | `13.2.0-preview.1.26170.3` | Version for preview Aspire packages |
| `GrpcVersion` | `2.76.0` | Version for gRPC packages |
| `DuendeVersion` | `7.3.1` | Version for Duende IdentityServer packages |
| `ApiVersioningVersion` | `10.0.0-preview.2` | Version for API versioning packages |

### Package Version Declarations

Package versions are declared using `<PackageVersion>` elements within an `<ItemGroup>`. Each declaration specifies a package ID and its version, which is often referenced from a version variable:

**Variable-to-Package Mapping**
```mermaid
graph LR
    subgraph "Version Variables"
        AspireVersion["$(AspireVersion)<br/>13.2.0"]
        GrpcVersion["$(GrpcVersion)<br/>2.76.0"]
        DotnetPackagesVersion["$(DotnetPackagesVersion)<br/>10.0.5"]
    end
    
    subgraph "Package Declarations"
        AspireHosting["Aspire.Hosting.PostgreSQL<br/>Version=$(AspireVersion)"]
        AspireNpgsql["Aspire.Npgsql<br/>Version=$(AspireVersion)"]
        GrpcAspNetCore["Grpc.AspNetCore<br/>Version=$(GrpcVersion)"]
        GrpcClientFactory["Grpc.Net.ClientFactory<br/>Version=$(GrpcVersion)"]
        AuthJwtBearer["Microsoft.AspNetCore.Authentication.JwtBearer<br/>Version=$(DotnetPackagesVersion)"]
    end
    
    AspireVersion -->|"used by"| AspireHosting
    AspireVersion -->|"used by"| AspireNpgsql
    GrpcVersion -->|"used by"| GrpcAspNetCore
    GrpcVersion -->|"used by"| GrpcClientFactory
    DotnetPackagesVersion -->|"used by"| AuthJwtBearer
```

**Sources:** [Directory.Packages.props:13-96]()

## Version Grouping Strategy

The eShop repository organizes related packages into logical groups that version together. This strategy ensures compatibility between tightly coupled packages and simplifies update management.

### Major Package Groups

**Logical Dependency Grouping**
```mermaid
graph TB
    subgraph "Aspire Packages"
        AspireVar["AspireVersion<br/>13.2.0"]
        AspireUnstableVar["AspireUnstablePackagesVersion<br/>13.2.0-preview.1.26170.3"]
        
        AspireHostingPg["Aspire.Hosting.PostgreSQL"]
        AspireHostingRabbit["Aspire.Hosting.RabbitMQ"]
        AspireHostingRedis["Aspire.Hosting.Redis"]
        AspireHostingYarp["Aspire.Hosting.Yarp"]
        AspireNpgsql["Aspire.Npgsql"]
        AspireNpgsqlEF["Aspire.Npgsql.EntityFrameworkCore.PostgreSQL"]
        
        AspireAzureOpenAI["Aspire.Azure.AI.OpenAI"]
    end
    
    subgraph "ASP.NET Core Packages"
        DotnetVar["DotnetPackagesVersion<br/>10.0.5"]
        
        AuthJwt["Microsoft.AspNetCore.Authentication.JwtBearer"]
        AuthOIDC["Microsoft.AspNetCore.Authentication.OpenIdConnect"]
        ComponentsQuickGrid["Microsoft.AspNetCore.Components.QuickGrid"]
        IdentityEF["Microsoft.AspNetCore.Identity.EntityFrameworkCore"]
    end
    
    subgraph "gRPC Packages"
        GrpcVar["GrpcVersion<br/>2.76.0"]
        
        GrpcAspNetCore["Grpc.AspNetCore"]
        GrpcClientFactory["Grpc.Net.ClientFactory"]
    end
    
    subgraph "Duende IdentityServer"
        DuendeIS["Duende.IdentityServer<br/>7.3.2"]
        DuendeISAspNet["Duende.IdentityServer.AspNetIdentity<br/>7.3.2"]
        DuendeISEF["Duende.IdentityServer.EntityFramework<br/>7.3.2"]
    end
    
    subgraph "API Versioning"
        ApiVerVar["ApiVersioningVersion<br/>10.0.0-preview.2"]
        
        ApiVerHttp["Asp.Versioning.Http"]
        ApiVerClient["Asp.Versioning.Http.Client"]
        ApiVerExplorer["Asp.Versioning.Mvc.ApiExplorer"]
    end
    
    subgraph "OpenTelemetry"
        OtelExporter["OpenTelemetry.Exporter.OpenTelemetryProtocol<br/>1.15.0"]
        OtelHosting["OpenTelemetry.Extensions.Hosting<br/>1.15.0"]
        OtelAspNetCore["OpenTelemetry.Instrumentation.AspNetCore<br/>1.15.0"]
        OtelGrpc["OpenTelemetry.Instrumentation.GrpcNetClient<br/>1.15.0-beta.1"]
    end
    
    AspireVar --> AspireHostingPg
    AspireVar --> AspireHostingRabbit
    AspireVar --> AspireHostingRedis
    AspireVar --> AspireHostingYarp
    AspireVar --> AspireNpgsql
    AspireVar --> AspireNpgsqlEF
    
    AspireUnstableVar --> AspireAzureOpenAI
    
    DotnetVar --> AuthJwt
    DotnetVar --> AuthOIDC
    DotnetVar --> ComponentsQuickGrid
    DotnetVar --> IdentityEF
    
    GrpcVar --> GrpcAspNetCore
    GrpcVar --> GrpcClientFactory
    
    ApiVerVar --> ApiVerHttp
    ApiVerVar --> ApiVerClient
    ApiVerVar --> ApiVerExplorer
```

### Package Group Organization

The `Directory.Packages.props` file includes inline comments to document package groupings:

[Directory.Packages.props:14-96]()

| Group | Comment Line | Description |
|-------|--------------|-------------|
| **Aspire** | Line 14 | Packages versioned with `$(AspireVersion)` or `$(AspireUnstablePackagesVersion)` |
| **API Versioning** | Line 25 | Packages versioned with `$(ApiVersioningVersion)` |
| **ASP.NET** | Line 30 | Core ASP.NET packages versioned with `$(DotnetPackagesVersion)` |
| **Entity Framework** | Line 44 | EF Core and Npgsql provider packages |
| **Runtime** | Line 52 | Microsoft.Extensions core abstractions |
| **dotnet/extensions** | Line 56 | Packages from the dotnet/extensions repo (Resilience, Service Discovery) |
| **Xabaril** | Line 60 | Health check packages |
| **AI** | Line 62 | Community toolkit packages for Ollama |
| **OpenTelemetry** | Line 65 | Observability packages (mostly v1.15.0) |
| **IdentityServer** | Line 72 | Duende IdentityServer suite (v7.3.2) |
| **gRPC** | Line 80 | gRPC implementation packages |
| **Miscellaneous** | Line 84 | Utility libraries like Dapper, MediatR, and FluentValidation |

**Sources:** [Directory.Packages.props:13-96]()

## Projects Opting Out of Central Package Management

Specific projects in the eShop solution explicitly opt out of CPM by setting `ManagePackageVersionsCentrally` to `false`. This is typically done for client-side applications with unique platform constraints.

### ClientApp (MAUI Native)

[src/ClientApp/ClientApp.csproj:22]()

The `ClientApp` project is a .NET MAUI application targeting Android, iOS, macOS, and Windows. It manages its own package versions to align with the MAUI SDK:

```xml
<PropertyGroup>
  <ManagePackageVersionsCentrally>false</ManagePackageVersionsCentrally>
</PropertyGroup>

<ItemGroup>
  <PackageReference Include="Google.Protobuf" Version="3.29.3" />
  <PackageReference Include="Grpc.Net.Client" Version="2.67.0" />
  <PackageReference Include="Microsoft.Maui.Controls" Version="9.0.30" />
</ItemGroup>
```

**Rationale:** MAUI projects require specific version alignment with the MAUI workload (9.0.30) which may differ from the server-side .NET 10.0 packages used in the rest of the solution.

### HybridApp (MAUI + Blazor Hybrid)

[src/HybridApp/HybridApp.csproj:23]()

The `HybridApp` project similarly opts out to maintain MAUI compatibility:

```xml
<PropertyGroup>
  <ManagePackageVersionsCentrally>false</ManagePackageVersionsCentrally>
</PropertyGroup>

<ItemGroup>
  <PackageReference Include="Microsoft.AspNetCore.Components.WebView.Maui" Version="9.0.30" />
  <PackageReference Include="Microsoft.Maui.Controls" Version="9.0.30" />
</ItemGroup>
```

### ClientApp.UnitTests

[tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:10]()

The unit test project for `ClientApp` also opts out:

```xml
<PropertyGroup>
  <ManagePackageVersionsCentrally>false</ManagePackageVersionsCentrally>
</PropertyGroup>

<ItemGroup>
  <PackageReference Include="Microsoft.Maui.Controls" Version="9.0.40" />
</ItemGroup>
```

**Sources:** [src/ClientApp/ClientApp.csproj:22](), [src/HybridApp/HybridApp.csproj:23](), [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:10]()

## Dependabot Integration

The eShop repository uses GitHub Dependabot to automatically detect and propose updates for NuGet packages. Dependabot is configured to work with the centralized package management system through grouped update rules.

### Dependabot Configuration

The `.github/dependabot.yml` file defines update rules for NuGet packages:

[.github/dependabot.yml:7-62]()

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `package-ecosystem` | `nuget` | Monitor NuGet packages |
| `directory` | `/` | Scan from repository root (finds Directory.Packages.props) |
| `schedule.interval` | `weekly` | Check for updates weekly |
| `open-pull-requests-limit` | `15` | Maximum concurrent PRs |

### Package Grouping Strategy

Dependabot groups related packages together so that updates are applied atomically. This prevents version mismatches between interdependent packages:

**Dependabot Automation Flow**
```mermaid
graph TB
    subgraph "Dependabot Groups"
        AspireGroup["Aspire Group<br/>Aspire.*<br/>Microsoft.Extensions.ServiceDiscovery.*"]
        AspNetCoreGroup["AspNetCore Group<br/>Microsoft.AspNetCore.*"]
        MicrosoftExtensionsGroup["MicrosoftExtensions Group<br/>Microsoft.Extensions.*"]
        EFGroup["EntityFrameworkCore Group<br/>Microsoft.EntityFrameworkCore.*"]
        GrpcGroup["Grpc Group<br/>Grpc.*"]
        DuendeGroup["Duende Group<br/>Duende.*"]
    end
    
    subgraph "Pull Requests"
        PR1["PR: Update Aspire packages<br/>- Aspire.Hosting.PostgreSQL<br/>- Aspire.Npgsql"]
        PR2["PR: Update AspNetCore packages<br/>- Microsoft.AspNetCore.Authentication.JwtBearer"]
    end
    
    AspireGroup -->|"creates"| PR1
    AspNetCoreGroup -->|"creates"| PR2
```

**Sources:** [.github/dependabot.yml:1-62](), [Directory.Packages.props:1-97]()

## Managing Package Versions

### Adding a New Package

To add a new NuGet package to the solution:

1. **Determine the appropriate version:** Check if the package should use an existing version variable (e.g., `$(AspireVersion)` for Aspire packages).
2. **Add to Directory.Packages.props:** Insert a `<PackageVersion>` element in the appropriate group section.
3. **Reference in project files:** Add `<PackageReference>` elements without versions to projects that need the package.

### Transitive Package Pinning

The `CentralPackageTransitivePinningEnabled` property in [Directory.Packages.props:4]() enables control over transitive (indirect) dependency versions. This feature allows the central package file to specify versions for packages that aren't directly referenced by any project but are brought in as dependencies of referenced packages.

**Sources:** [Directory.Packages.props:1-12]()

---

# Page: Service Defaults Library

# Service Defaults Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.spectral.yml](.spectral.yml)
- [nuget.config](nuget.config)
- [src/Basket.API/Extensions/Extensions.cs](src/Basket.API/Extensions/Extensions.cs)
- [src/Catalog.API/Catalog.API.http](src/Catalog.API/Catalog.API.http)
- [src/Catalog.API/Model/PaginationRequest.cs](src/Catalog.API/Model/PaginationRequest.cs)
- [src/Catalog.API/Program.cs](src/Catalog.API/Program.cs)
- [src/Catalog.API/appsettings.json](src/Catalog.API/appsettings.json)
- [src/ClientApp/MauiProgram.cs](src/ClientApp/MauiProgram.cs)
- [src/ClientApp/Platforms/Android/AndroidManifest.xml](src/ClientApp/Platforms/Android/AndroidManifest.xml)
- [src/ClientApp/Platforms/Android/Resources/xml/network_security_config.xml](src/ClientApp/Platforms/Android/Resources/xml/network_security_config.xml)
- [src/ClientApp/Platforms/Android/WebAuthenticationCallbackActivity.cs](src/ClientApp/Platforms/Android/WebAuthenticationCallbackActivity.cs)
- [src/ClientApp/Services/Identity/IdentityService.cs](src/ClientApp/Services/Identity/IdentityService.cs)
- [src/ClientApp/Services/RequestProvider/RequestProvider.cs](src/ClientApp/Services/RequestProvider/RequestProvider.cs)
- [src/ClientApp/ViewModels/SettingsViewModel.cs](src/ClientApp/ViewModels/SettingsViewModel.cs)
- [src/ClientApp/Views/CatalogItemView.xaml](src/ClientApp/Views/CatalogItemView.xaml)
- [src/Ordering.API/Program.cs](src/Ordering.API/Program.cs)
- [src/WebApp/Components/Chatbot/ChatState.cs](src/WebApp/Components/Chatbot/ChatState.cs)
- [src/WebApp/Components/Chatbot/Chatbot.razor](src/WebApp/Components/Chatbot/Chatbot.razor)
- [src/WebApp/appsettings.json](src/WebApp/appsettings.json)
- [src/Webhooks.API/Extensions/Extensions.cs](src/Webhooks.API/Extensions/Extensions.cs)
- [src/Webhooks.API/Program.cs](src/Webhooks.API/Program.cs)
- [src/eShop.ServiceDefaults/AuthenticationExtensions.cs](src/eShop.ServiceDefaults/AuthenticationExtensions.cs)
- [src/eShop.ServiceDefaults/Extensions.cs](src/eShop.ServiceDefaults/Extensions.cs)
- [src/eShop.ServiceDefaults/HttpClientExtensions.cs](src/eShop.ServiceDefaults/HttpClientExtensions.cs)
- [src/eShop.ServiceDefaults/OpenApi.Extensions.cs](src/eShop.ServiceDefaults/OpenApi.Extensions.cs)
- [src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs](src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs)
- [src/eShop.ServiceDefaults/eShop.ServiceDefaults.csproj](src/eShop.ServiceDefaults/eShop.ServiceDefaults.csproj)

</details>



## Purpose and Scope

The **eShop.ServiceDefaults** library is a shared infrastructure library that provides standardized configuration for cross-cutting concerns across all services in the eShop application. It encapsulates common setup for OpenTelemetry observability, health checks, HTTP client resilience, service discovery, and authentication token propagation.

This page documents the infrastructure capabilities provided by the Service Defaults library. For information about how services are orchestrated using these defaults, see [Application Host & Orchestration](#3.1). For authentication mechanisms, see [Authentication & Authorization](#5.3). For OpenAPI configuration details, see [OpenAPI & API Versioning](#5.4).

---

## Overview

The Service Defaults library serves as a foundation layer that each service in the eShop application calls during startup to ensure consistent infrastructure behavior. Rather than each service individually configuring OpenTelemetry, health checks, and HTTP clients, they invoke a single method (`AddServiceDefaults()`) that applies all standard configurations.

The library is structured around extension methods on `IHostApplicationBuilder` and `WebApplication` that encapsulate complex configuration patterns into simple, reusable calls.

**Core Capabilities:**
- OpenTelemetry configuration for distributed tracing, metrics, and structured logging.
- Health check endpoints for liveness and readiness probes.
- HTTP client configuration with resilience (Polly) and service discovery.
- OpenAPI documentation with API versioning support and Scalar UI integration.
- Authentication token propagation across service boundaries.

Sources: [src/eShop.ServiceDefaults/Extensions.cs:1-129](), [src/eShop.ServiceDefaults/eShop.ServiceDefaults.csproj:1-28]()

---

## Primary Extension Methods

```mermaid
graph TB
    subgraph "Service Startup"
        Builder["IHostApplicationBuilder<br/>(builder)"]
        App["WebApplication<br/>(app)"]
    end
    
    subgraph "Service Defaults Methods"
        AddServiceDefaults["AddServiceDefaults()"]
        AddBasicServiceDefaults["AddBasicServiceDefaults()"]
        ConfigureOTel["ConfigureOpenTelemetry()"]
        AddHealthChecks["AddDefaultHealthChecks()"]
        MapEndpoints["MapDefaultEndpoints()"]
        AddOpenApi["AddDefaultOpenApi()"]
        UseOpenApi["UseDefaultOpenApi()"]
    end
    
    subgraph "Configured Subsystems"
        ServiceDiscovery["Service Discovery"]
        HttpClientDefaults["HttpClient Defaults<br/>+ Resilience<br/>+ Service Discovery"]
        OTelLogging["OpenTelemetry Logging"]
        OTelMetrics["OpenTelemetry Metrics"]
        OTelTracing["OpenTelemetry Tracing"]
        HealthLive["Health Check: /alive"]
        HealthReady["Health Check: /health"]
        OpenApiDocs["OpenAPI Documents"]
        ScalarUI["Scalar API UI"]
    end
    
    Builder --> AddServiceDefaults
    AddServiceDefaults --> AddBasicServiceDefaults
    AddServiceDefaults --> ServiceDiscovery
    AddServiceDefaults --> HttpClientDefaults
    
    AddBasicServiceDefaults --> AddHealthChecks
    AddBasicServiceDefaults --> ConfigureOTel
    
    ConfigureOTel --> OTelLogging
    ConfigureOTel --> OTelMetrics
    ConfigureOTel --> OTelTracing
    
    AddHealthChecks --> HealthLive
    
    App --> MapEndpoints
    MapEndpoints --> HealthLive
    MapEndpoints --> HealthReady
    
    Builder --> AddOpenApi
    AddOpenApi --> OpenApiDocs
    
    App --> UseOpenApi
    UseOpenApi --> OpenApiDocs
    UseOpenApi --> ScalarUI
```

**Diagram: Service Defaults Extension Method Hierarchy**

The library provides two primary entry points during service startup:

| Method | Phase | Purpose |
|--------|-------|---------|
| `AddServiceDefaults()` | Builder Configuration | Configures all infrastructure services including observability, resilience, and discovery [src/eShop.ServiceDefaults/Extensions.cs:16-32]() |
| `MapDefaultEndpoints()` | Application Pipeline | Exposes health check endpoints during development [src/eShop.ServiceDefaults/Extensions.cs:108-128]() |
| `AddDefaultOpenApi()` | Builder Configuration | Configures OpenAPI document generation with versioning [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:47-86]() |
| `UseDefaultOpenApi()` | Application Pipeline | Maps OpenAPI endpoints and Scalar UI [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:14-45]() |

Sources: [src/eShop.ServiceDefaults/Extensions.cs:16-128](), [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:14-86]()

---

## OpenTelemetry Configuration

The `ConfigureOpenTelemetry()` method establishes a comprehensive observability strategy using OpenTelemetry for logs, metrics, and distributed traces.

```mermaid
graph LR
    subgraph "OpenTelemetry Setup"
        ConfigureOTel["ConfigureOpenTelemetry()"]
    end
    
    subgraph "Logging Configuration"
        AddOTelLogging["logging.AddOpenTelemetry()"]
        IncludeFormatted["IncludeFormattedMessage = true"]
        IncludeScopes["IncludeScopes = true"]
    end
    
    subgraph "Metrics Configuration"
        MetricsBuilder["WithMetrics()"]
        AspNetCoreMetrics["AddAspNetCoreInstrumentation()"]
        HttpClientMetrics["AddHttpClientInstrumentation()"]
        RuntimeMetrics["AddRuntimeInstrumentation()"]
        AIMeter["AddMeter('Experimental.Microsoft.Extensions.AI')"]
    end
    
    subgraph "Tracing Configuration"
        TracingBuilder["WithTracing()"]
        AlwaysOnSampler["SetSampler(AlwaysOnSampler)<br/>(Development Only)"]
        AspNetCoreTracing["AddAspNetCoreInstrumentation()"]
        GrpcTracing["AddGrpcClientInstrumentation()"]
        HttpClientTracing["AddHttpClientInstrumentation()"]
        AISource["AddSource('Experimental.Microsoft.Extensions.AI')"]
    end
    
    subgraph "Exporters"
        OtlpExporter["OTLP Exporter<br/>(if OTEL_EXPORTER_OTLP_ENDPOINT set)"]
    end
    
    ConfigureOTel --> AddOTelLogging
    AddOTelLogging --> IncludeFormatted
    AddOTelLogging --> IncludeScopes
    
    ConfigureOTel --> MetricsBuilder
    MetricsBuilder --> AspNetCoreMetrics
    MetricsBuilder --> HttpClientMetrics
    MetricsBuilder --> RuntimeMetrics
    MetricsBuilder --> AIMeter
    
    ConfigureOTel --> TracingBuilder
    TracingBuilder --> AlwaysOnSampler
    TracingBuilder --> AspNetCoreTracing
    TracingBuilder --> GrpcTracing
    TracingBuilder --> HttpClientTracing
    TracingBuilder --> AISource
    
    AddOTelLogging --> OtlpExporter
    MetricsBuilder --> OtlpExporter
    TracingBuilder --> OtlpExporter
```

**Diagram: OpenTelemetry Configuration Pipeline**

### Logging

Structured logging is configured to include formatted messages and scopes, enabling rich contextual information in log entries.

Sources: [src/eShop.ServiceDefaults/Extensions.cs:52-56]()

### Metrics

The following metric sources are automatically instrumented:
- **ASP.NET Core**: Request rates, durations, status codes.
- **HttpClient**: Outbound HTTP request metrics.
- **Runtime**: .NET runtime performance counters (GC, thread pool, etc.).
- **AI**: Experimental AI service metrics from `Experimental.Microsoft.Extensions.AI` [src/eShop.ServiceDefaults/Extensions.cs:64]().

Sources: [src/eShop.ServiceDefaults/Extensions.cs:58-65]()

### Tracing

Distributed tracing captures:
- **ASP.NET Core**: Inbound HTTP requests and middleware pipeline.
- **gRPC**: gRPC client calls via `AddGrpcClientInstrumentation()` [src/eShop.ServiceDefaults/Extensions.cs:75]().
- **HttpClient**: Outbound HTTP requests.
- **AI Services**: AI service invocations via `AddSource("Experimental.Microsoft.Extensions.AI")` [src/eShop.ServiceDefaults/Extensions.cs:77]().

In development environments, `AlwaysOnSampler` ensures all traces are captured.

Sources: [src/eShop.ServiceDefaults/Extensions.cs:66-78]()

### OTLP Export

If the `OTEL_EXPORTER_OTLP_ENDPOINT` environment variable is set, telemetry data is exported using the OpenTelemetry Protocol (OTLP) to a collector.

Sources: [src/eShop.ServiceDefaults/Extensions.cs:85-96]()

---

## Health Check Configuration

Health checks enable orchestrators to monitor service health and availability.

### Default Health Checks

The `AddDefaultHealthChecks()` method registers a baseline "self" health check tagged with `"live"`, which always returns healthy to indicate the process is responsive.

Sources: [src/eShop.ServiceDefaults/Extensions.cs:99-106]()

### Health Check Endpoints

The `MapDefaultEndpoints()` method exposes two endpoints in development:

| Endpoint | Purpose | Predicate |
|----------|---------|-----------|
| `/health` | Readiness probe - all health checks must pass | None (all checks) |
| `/alive` | Liveness probe - only checks tagged `"live"` | `r.Tags.Contains("live")` |

Sources: [src/eShop.ServiceDefaults/Extensions.cs:108-128]()

---

## HTTP Client Configuration

The `AddServiceDefaults()` method configures default behavior for all HTTP clients registered via dependency injection.

```mermaid
graph TB
    subgraph "HTTP Client Configuration"
        ConfigureDefaults["ConfigureHttpClientDefaults()"]
    end
    
    subgraph "Applied Handlers"
        ResilienceHandler["AddStandardResilienceHandler()<br/>(Polly)"]
        ServiceDiscoveryHandler["AddServiceDiscovery()"]
    end
    
    subgraph "Resilience Patterns"
        Retry["Retry with Exponential Backoff"]
        CircuitBreaker["Circuit Breaker"]
        Timeout["Request Timeout"]
        RateLimiter["Rate Limiting"]
    end
    
    subgraph "Service Discovery"
        NameResolution["Resolves service names<br/>to actual endpoints"]
        AspireIntegration["Integrates with<br/>.NET Aspire orchestration"]
    end
    
    ConfigureDefaults --> ResilienceHandler
    ConfigureDefaults --> ServiceDiscoveryHandler
    
    ResilienceHandler --> Retry
    ResilienceHandler --> CircuitBreaker
    ResilienceHandler --> Timeout
    ResilienceHandler --> RateLimiter
    
    ServiceDiscoveryHandler --> NameResolution
    ServiceDiscoveryHandler --> AspireIntegration
```

**Diagram: HTTP Client Default Configuration Chain**

### Standard Resilience Handler

The `AddStandardResilienceHandler()` extension (from `Microsoft.Extensions.Http.Resilience`) applies a suite of Polly-based resilience policies including retries, circuit breakers, and timeouts.

Sources: [src/eShop.ServiceDefaults/Extensions.cs:25](), [src/eShop.ServiceDefaults/eShop.ServiceDefaults.csproj:19]()

### Service Discovery

The `AddServiceDiscovery()` extension enables services to reference each other by logical name (e.g., `"catalog-api"`) rather than hardcoded URLs.

Sources: [src/eShop.ServiceDefaults/Extensions.cs:20-28]()

---

## OpenAPI and API Documentation

The Service Defaults library provides standardized OpenAPI configuration for services that expose REST APIs.

### Configuration Flow

```mermaid
graph TB
    subgraph "Builder Phase"
        AddDefaultOpenApi["AddDefaultOpenApi()"]
        CheckOpenApiSection["Check 'OpenApi' config section"]
        CheckIdentitySection["Check 'Identity' config section"]
        AddApiVersioning["Configure API Versioning"]
        AddOpenApiPerVersion["AddOpenApi('v1')<br/>AddOpenApi('v2')"]
    end
    
    subgraph "Document Transformers"
        ApplyApiVersionInfo["ApplyApiVersionInfo()"]
        ApplyAuthChecks["ApplyAuthorizationChecks()"]
        ApplySecurityScheme["ApplySecuritySchemeDefinitions()"]
        ApplyDeprecated["ApplyOperationDeprecatedStatus()"]
        ApplyVersionDesc["ApplyApiVersionDescription()"]
    end
    
    subgraph "Application Phase"
        UseDefaultOpenApi["UseDefaultOpenApi()"]
        MapOpenApi["MapOpenApi()"]
        MapScalarUI["MapScalarApiReference()"]
        RedirectRoot["GET / → /scalar/v1"]
    end
    
    AddDefaultOpenApi --> CheckOpenApiSection
    CheckOpenApiSection -->|exists| CheckIdentitySection
    CheckIdentitySection --> AddApiVersioning
    AddApiVersioning --> AddOpenApiPerVersion
    
    AddOpenApiPerVersion --> ApplyApiVersionInfo
    AddOpenApiPerVersion --> ApplyAuthChecks
    AddOpenApiPerVersion --> ApplySecurityScheme
    AddOpenApiPerVersion --> ApplyDeprecated
    AddOpenApiPerVersion --> ApplyVersionDesc
    
    UseDefaultOpenApi --> MapOpenApi
    UseDefaultOpenApi -->|Development| MapScalarUI
    UseDefaultOpenApi -->|Development| RedirectRoot
```

**Diagram: OpenAPI Configuration and Pipeline**

### API Versioning Support

The `AddDefaultOpenApi()` method generates separate OpenAPI documents for each API version. It uses `options.GroupNameFormat = "'v'VVV"` to format versions as `v1`, `v2`, etc. [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:70]().

Each version's document is configured with:
- **Version Info**: Extracts title and description from the `OpenApi` configuration section [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:77]().
- **Authorization Checks**: Adds 401/403 responses to protected endpoints via `ApplyAuthorizationChecks()` [src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs:108-136]().
- **Security Schemes**: Configures OAuth2 implicit flow using `SecuritySchemeDefinitionsTransformer` [src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs:167-206]().
- **Deprecation Status**: Marks operations as deprecated if they have the `ObsoleteAttribute` [src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs:138-149]().

Sources: [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:47-86](), [src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs:16-206]()

### Scalar UI Integration

In development environments, the library maps the Scalar API documentation UI. It automatically detects all API versions and adds them to the Scalar interface [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:36-40](). The root path (`/`) redirects to the Scalar UI for the latest version [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:41]().

Sources: [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:26-42]()

---

## Typical Service Integration

Most services in eShop follow this pattern in their `Program.cs`:

```csharp
var builder = WebApplication.CreateBuilder(args);

// Apply all service defaults
builder.AddServiceDefaults();

// Add API versioning
var withApiVersioning = builder.Services.AddApiVersioning(options =>
{
    options.ReportApiVersions = true;
});

// Add OpenAPI with versioning support
builder.AddDefaultOpenApi(withApiVersioning);

var app = builder.Build();

// Map health check endpoints
app.MapDefaultEndpoints();

// Map OpenAPI and Scalar UI
app.UseDefaultOpenApi();

app.Run();
```

This pattern is visible in services like `Catalog.API` [src/Catalog.API/Program.cs:1-24]().

Sources: [src/Catalog.API/Program.cs:1-24](), [src/eShop.ServiceDefaults/Extensions.cs:16-32](), [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:14-86]()

---

# Page: Backend Services

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Directory.Build.props](Directory.Build.props)
- [src/Catalog.API/Catalog.API.csproj](src/Catalog.API/Catalog.API.csproj)
- [src/Catalog.API/Extensions/Extensions.cs](src/Catalog.API/Extensions/Extensions.cs)
- [src/Catalog.API/Services/CatalogAI.cs](src/Catalog.API/Services/CatalogAI.cs)
- [src/WebApp/Extensions/Extensions.cs](src/WebApp/Extensions/Extensions.cs)
- [src/WebApp/WebApp.csproj](src/WebApp/WebApp.csproj)
- [src/eShop.AppHost/Extensions.cs](src/eShop.AppHost/Extensions.cs)
- [src/eShop.AppHost/Program.cs](src/eShop.AppHost/Program.cs)
- [src/eShop.AppHost/eShop.AppHost.csproj](src/eShop.AppHost/eShop.AppHost.csproj)
- [tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj](tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj)
- [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj](tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj)

</details>



This document covers the backend microservices architecture of the eShop reference application, including the .NET Aspire orchestrator, individual API services, background processors, and infrastructure components. The backend services form the core business logic layer that serves both web and mobile client applications.

For information about frontend applications that consume these services, see [Frontend Applications](#4). For cross-cutting concerns like authentication and messaging, see [Cross-Cutting Concerns](#5).

## Architecture Overview

The eShop backend is built using a microservices architecture orchestrated by .NET Aspire. The system consists of API services, background processors, and shared infrastructure components that communicate through HTTP, gRPC, and asynchronous messaging.

### Service Topology

```mermaid
graph TB
    subgraph "Orchestration"
        AppHost["eShop.AppHost<br/>DistributedApplication"]
    end
    
    subgraph "API Services"
        CatalogAPI["Catalog.API<br/>Product Management + AI"]
        BasketAPI["Basket.API<br/>gRPC Shopping Cart"]
        OrderingAPI["Ordering.API<br/>Order Management"]
        IdentityAPI["Identity.API<br/>Duende IdentityServer"]
        WebhooksAPI["Webhooks.API<br/>Event Notifications"]
    end
    
    subgraph "Background Services"
        OrderProcessor["OrderProcessor<br/>Order Processing Worker"]
        PaymentProcessor["PaymentProcessor<br/>Payment Processing Worker"]
    end
    
    subgraph "Infrastructure"
        Redis["redis<br/>StackExchange.Redis"]
        RabbitMQ["eventbus<br/>RabbitMQ"]
        PostgreSQL["postgres<br/>ankane/pgvector"]
        MobileBFF["mobile-bff<br/>YARP Proxy"]
    end
    
    subgraph "Databases"
        CatalogDB["catalogdb<br/>PostgreSQL + pgvector"]
        IdentityDB["identitydb<br/>PostgreSQL"]
        OrderingDB["orderingdb<br/>PostgreSQL"]
        WebhooksDB["webhooksdb<br/>PostgreSQL"]
    end
    
    AppHost --> CatalogAPI
    AppHost --> BasketAPI
    AppHost --> OrderingAPI
    AppHost --> IdentityAPI
    AppHost --> WebhooksAPI
    AppHost --> OrderProcessor
    AppHost --> PaymentProcessor
    AppHost --> MobileBFF
    
    BasketAPI --> Redis
    CatalogAPI --> CatalogDB
    IdentityAPI --> IdentityDB
    OrderingAPI --> OrderingDB
    WebhooksAPI --> WebhooksDB
    
    CatalogAPI --> RabbitMQ
    OrderingAPI --> RabbitMQ
    WebhooksAPI --> RabbitMQ
    OrderProcessor --> RabbitMQ
    PaymentProcessor --> RabbitMQ
    
    MobileBFF --> CatalogAPI
    MobileBFF --> OrderingAPI
    MobileBFF --> IdentityAPI
```

Sources: [src/eShop.AppHost/Program.cs:3-101]()

### Service Dependencies and Startup Order

```mermaid
graph TD
    PostgreSQL["postgres<br/>ankane/pgvector:latest"]
    Redis["redis<br/>Redis Container"]
    RabbitMQ["eventbus<br/>RabbitMQ Container"]
    
    IdentityAPI["identity-api<br/>Identity.API Project"]
    CatalogAPI["catalog-api<br/>Catalog.API Project"]
    BasketAPI["basket-api<br/>Basket.API Project"]
    OrderingAPI["ordering-api<br/>Ordering.API Project"]
    WebhooksAPI["webhooks-api<br/>Webhooks.API Project"]
    
    OrderProcessor["order-processor<br/>OrderProcessor Project"]
    PaymentProcessor["payment-processor<br/>PaymentProcessor Project"]
    MobileBFF["mobile-bff<br/>YARP Resource"]
    
    PostgreSQL --> IdentityAPI
    PostgreSQL --> CatalogAPI
    PostgreSQL --> OrderingAPI
    PostgreSQL --> WebhooksAPI
    
    Redis --> BasketAPI
    RabbitMQ --> BasketAPI
    RabbitMQ --> CatalogAPI
    RabbitMQ --> OrderingAPI
    RabbitMQ --> WebhooksAPI
    RabbitMQ --> OrderProcessor
    RabbitMQ --> PaymentProcessor
    
    IdentityAPI --> BasketAPI
    IdentityAPI --> OrderingAPI
    IdentityAPI --> WebhooksAPI
    OrderingAPI --> OrderProcessor
    
    CatalogAPI --> MobileBFF
    OrderingAPI --> MobileBFF
    IdentityAPI --> MobileBFF
```

Sources: [src/eShop.AppHost/Program.cs:7-61]()

## Infrastructure Components

### Database Architecture

The application uses PostgreSQL with the `pgvector` extension for AI-powered vector storage and multiple service-specific databases:

| Database | Purpose | Special Features |
|----------|---------|------------------|
| `catalogdb` | Product catalog data | `pgvector` for embeddings [src/Catalog.API/Extensions/Extensions.cs:15-21]() |
| `identitydb` | User accounts and authentication | Duende IdentityServer storage |
| `orderingdb` | Order management | Domain-driven design entities |
| `webhooksdb` | Webhook subscriptions | Event notification tracking |

Sources: [src/eShop.AppHost/Program.cs:10-18]()

### Message Broker Configuration

RabbitMQ serves as the event bus for asynchronous inter-service communication:

```mermaid
graph LR
    subgraph "Event Publishers"
        CatalogAPI["Catalog.API"]
        OrderingAPI["Ordering.API"]
        OrderProcessor["OrderProcessor"]
        PaymentProcessor["PaymentProcessor"]
    end
    
    subgraph "Message Infrastructure"
        EventBus["EventBus Abstraction"]
        RabbitMQImpl["EventBusRabbitMQ Implementation"]
        RabbitMQBroker["eventbus<br/>RabbitMQ Container"]
    end
    
    subgraph "Event Subscribers"
        WebApp["WebApp"]
        CatalogSub["Catalog.API Subscribers"]
        WebhooksAPI["Webhooks.API"]
    end
    
    CatalogAPI --> EventBus
    OrderingAPI --> EventBus
    OrderProcessor --> EventBus
    PaymentProcessor --> EventBus
    
    EventBus --> RabbitMQImpl
    RabbitMQImpl --> RabbitMQBroker
    
    RabbitMQBroker --> WebApp
    RabbitMQBroker --> CatalogSub
    RabbitMQBroker --> WebhooksAPI
```

Sources: [src/eShop.AppHost/Program.cs:8-9](), [src/WebApp/Extensions/Extensions.cs:17-18](), [src/Catalog.API/Extensions/Extensions.cs:31-33]()

### Caching Layer

Redis provides distributed caching primarily for the Basket API:

- **Service**: `basket-api` 
- **Storage**: Shopping cart data with user session management
- **Configuration**: `Aspire.Hosting.Redis` integration in the AppHost.

Sources: [src/eShop.AppHost/Program.cs:7](), [src/eShop.AppHost/Program.cs:30-34]()

## Core API Services

### Service Communication Patterns

```mermaid
graph TB
    subgraph "Client Communication"
        WebApp["WebApp<br/>Blazor Server"]
        MobileClients["Mobile Clients<br/>MAUI Apps"]
    end
    
    subgraph "API Gateway Layer"
        MobileBFF["mobile-bff<br/>YARP Proxy"]
    end
    
    subgraph "Authentication"
        IdentityAPI["Identity.API<br/>Duende IdentityServer"]
    end
    
    subgraph "Business APIs"
        CatalogAPI["Catalog.API<br/>HTTP + AI Services"]
        BasketAPI["Basket.API<br/>gRPC Interface"]
        OrderingAPI["Ordering.API<br/>HTTP + Domain Events"]
        WebhooksAPI["Webhooks.API<br/>HTTP Notifications"]
    end
    
    WebApp --> CatalogAPI
    WebApp --> BasketAPI
    WebApp --> OrderingAPI
    WebApp --> IdentityAPI
    
    MobileClients --> MobileBFF
    MobileBFF --> CatalogAPI
    MobileBFF --> OrderingAPI
    MobileBFF --> IdentityAPI
    
    CatalogAPI --> IdentityAPI
    BasketAPI --> IdentityAPI
    OrderingAPI --> IdentityAPI
    WebhooksAPI --> IdentityAPI
```

Sources: [src/WebApp/Extensions/Extensions.cs:31-40](), [src/eShop.AppHost/Program.cs:23-101]()

### API Versioning Strategy

Services use consistent versioning through the `Asp.Versioning.Http` package. Clients specify versions during service registration:

| Service | Client-Requested Version | Reference |
|---------|-------------------|----------------|
| Catalog API | 2.0 | [src/WebApp/Extensions/Extensions.cs:35]() |
| Ordering API | 1.0 | [src/WebApp/Extensions/Extensions.cs:39]() |

### Authentication Flow

The system uses OpenID Connect with Duende IdentityServer. The `WebApp` is configured with `openid`, `profile`, `orders`, and `basket` scopes.

```mermaid
sequenceDiagram
    participant Client as "Client App"
    participant Identity as "Identity.API<br/>Duende IdentityServer"
    participant API as "Protected API"
    
    Client->>Identity: "1. Authorization Request<br/>OpenID Connect"
    Identity->>Client: "2. Authorization Code"
    Client->>Identity: "3. Token Exchange<br/>client_id: webapp<br/>client_secret: secret"
    Identity->>Client: "4. Access Token + ID Token"
    Client->>API: "5. API Request<br/>Authorization: Bearer {token}"
    API->>Identity: "6. Token Validation"
    Identity->>API: "7. Token Valid"
    API->>Client: "8. API Response"
```

Sources: [src/WebApp/Extensions/Extensions.cs:66-87](), [src/eShop.AppHost/Program.cs:97-101]()

## Background Services Architecture

Background workers handle asynchronous processing by subscribing to integration events via the RabbitMQ event bus.

```mermaid
graph TD
    subgraph "Message Processing"
        RabbitMQ["eventbus<br/>RabbitMQ"]
    end
    
    subgraph "Background Workers"
        OrderProcessor["OrderProcessor<br/>BackgroundService"]
        PaymentProcessor["PaymentProcessor<br/>BackgroundService"]
    end
    
    subgraph "Data Access"
        OrderingDB["orderingdb<br/>PostgreSQL"]
    end
    
    subgraph "Integration Events"
        OrderEvents["Order Status Events<br/>Integration Events"]
        PaymentEvents["Payment Events<br/>Integration Events"]
    end
    
    RabbitMQ --> OrderProcessor
    RabbitMQ --> PaymentProcessor
    
    OrderProcessor --> OrderingDB
    OrderProcessor --> OrderEvents
    PaymentProcessor --> PaymentEvents
    
    OrderEvents --> RabbitMQ
    PaymentEvents --> RabbitMQ
```

Sources: [src/eShop.AppHost/Program.cs:46-52]()

## AI Integration Architecture

The eShop supports both OpenAI and Ollama for semantic search (embeddings) and chat capabilities.

### Embedding and Chat Services

```mermaid
graph TB
    subgraph "AI Providers"
        Ollama["Ollama<br/>Local LLM"]
        OpenAI["OpenAI<br/>Cloud API"]
        AzureOpenAI["Azure OpenAI<br/>Enterprise"]
    end
    
    subgraph "AI Services"
        CatalogAI["CatalogAI<br/>ICatalogAI"]
        EmbeddingGen["IEmbeddingGenerator<br/>Microsoft.Extensions.AI"]
        ChatClient["ChatClient<br/>Microsoft.Extensions.AI"]
    end
    
    subgraph "Data Storage"
        PgVector["catalogdb<br/>PostgreSQL + pgvector<br/>384-dimension embeddings"]
    end
    
    subgraph "Applications"
        CatalogAPI["Catalog.API<br/>Semantic Search"]
        WebApp["WebApp<br/>AI Chatbot"]
    end
    
    Ollama --> EmbeddingGen
    OpenAI --> EmbeddingGen
    AzureOpenAI --> EmbeddingGen
    
    Ollama --> ChatClient
    OpenAI --> ChatClient
    AzureOpenAI --> ChatClient
    
    EmbeddingGen --> CatalogAI
    CatalogAI --> PgVector
    
    CatalogAPI --> CatalogAI
    WebApp --> ChatClient
```

Sources: [src/Catalog.API/Services/CatalogAI.cs:7-76](), [src/Catalog.API/Extensions/Extensions.cs:38-49](), [src/WebApp/Extensions/Extensions.cs:94-109](), [src/eShop.AppHost/Extensions.cs:52-181]()

## Service Configuration

### Service Discovery

All services use .NET Aspire's service discovery. Service references are resolved by name in the `HttpClient` and `GrpcClient` registrations:

- `"http://basket-api"` → [src/WebApp/Extensions/Extensions.cs:31]()
- `"https+http://catalog-api"` → [src/WebApp/Extensions/Extensions.cs:34]()
- `"https+http://ordering-api"` → [src/WebApp/Extensions/Extensions.cs:38]()

### Forwarded Headers
The `AppHost` automatically configures `ASPNETCORE_FORWARDEDHEADERS_ENABLED` for all project resources to ensure correct URI generation behind proxies.

Sources: [src/eShop.AppHost/Extensions.cs:22-47]()

---

# Page: Application Host & Orchestration

# Application Host & Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Directory.Build.props](Directory.Build.props)
- [src/Catalog.API/Catalog.API.csproj](src/Catalog.API/Catalog.API.csproj)
- [src/Catalog.API/Extensions/Extensions.cs](src/Catalog.API/Extensions/Extensions.cs)
- [src/Catalog.API/Services/CatalogAI.cs](src/Catalog.API/Services/CatalogAI.cs)
- [src/WebApp/Extensions/Extensions.cs](src/WebApp/Extensions/Extensions.cs)
- [src/WebApp/WebApp.csproj](src/WebApp/WebApp.csproj)
- [src/eShop.AppHost/Extensions.cs](src/eShop.AppHost/Extensions.cs)
- [src/eShop.AppHost/Program.cs](src/eShop.AppHost/Program.cs)
- [src/eShop.AppHost/appsettings.json](src/eShop.AppHost/appsettings.json)
- [src/eShop.AppHost/eShop.AppHost.csproj](src/eShop.AppHost/eShop.AppHost.csproj)
- [tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj](tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj)
- [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj](tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj)

</details>



This document describes the `eShop.AppHost` project and its role in orchestrating the eShop distributed application using .NET Aspire. The AppHost is the entry point that configures infrastructure resources, defines service dependencies, manages service discovery, and coordinates the startup of all microservices, frontend applications, and background workers.

## Overview

The `eShop.AppHost` project uses the **Aspire.AppHost.Sdk** to provide declarative orchestration of the entire eShop application. It acts as the composition root where all application components are registered, configured with their dependencies, and made discoverable to each other.

**Sources:** [src/eShop.AppHost/Program.cs:1-116](), [src/eShop.AppHost/eShop.AppHost.csproj:1-32]()

### Key Responsibilities

| Responsibility | Description |
|---------------|-------------|
| **Infrastructure Provisioning** | Configures PostgreSQL, Redis, and RabbitMQ containers with appropriate settings |
| **Service Registration** | Registers all microservices, frontend apps, and background workers as distributed application resources |
| **Dependency Management** | Establishes explicit dependencies using `WithReference()` and `WaitFor()` to ensure proper startup order |
| **Service Discovery** | Provides automatic service discovery through named references (e.g., `http://basket-api`) |
| **Configuration Distribution** | Distributes connection strings and environment variables to dependent services |
| **Endpoint Management** | Controls HTTP/HTTPS endpoints and external accessibility |
| **Optional Feature Activation** | Conditionally enables AI features (OpenAI/Ollama) based on configuration flags |

**Sources:** [src/eShop.AppHost/Program.cs:3-103]()

## Project Structure

The project is structured as a standard .NET 10 console application utilizing the Aspire SDK.

**Sources:** [src/eShop.AppHost/eShop.AppHost.csproj:1-9]()

### Project Dependencies

The AppHost project references all components that need to be orchestrated:

```
Aspire Hosting Packages:
├── Aspire.Hosting.RabbitMQ
├── Aspire.Hosting.Redis
├── Aspire.Hosting.PostgreSQL
├── Aspire.Hosting.Azure.CognitiveServices
├── Aspire.Hosting.Yarp
└── CommunityToolkit.Aspire.Hosting.Ollama

Project References:
├── Basket.API
├── Catalog.API
├── Identity.API
├── Ordering.API
├── OrderProcessor
├── PaymentProcessor
├── Webhooks.API
├── WebApp
└── WebhookClient
```

**Sources:** [src/eShop.AppHost/eShop.AppHost.csproj:11-30]()

## Infrastructure Resource Configuration

### Resource Topology

```mermaid
graph TB
    subgraph "Infrastructure Resources"
        postgres["postgres<br/>(PostgreSQL Container)<br/>ankane/pgvector:latest"]
        redis["redis<br/>(Redis Container)"]
        rabbitmq["eventbus<br/>(RabbitMQ Container)<br/>Persistent"]
    end
    
    subgraph "PostgreSQL Databases"
        catalogdb["catalogdb"]
        identitydb["identitydb"]
        orderingdb["orderingdb"]
        webhooksdb["webhooksdb"]
    end
    
    postgres --> catalogdb
    postgres --> identitydb
    postgres --> orderingdb
    postgres --> webhooksdb
```

**Sources:** [src/eShop.AppHost/Program.cs:7-18]()

### PostgreSQL Configuration

The AppHost provisions a single PostgreSQL container with the `pgvector` extension for AI-powered semantic search capabilities:

```csharp
var postgres = builder.AddPostgres("postgres")
    .WithImage("ankane/pgvector")
    .WithImageTag("latest")
    .WithLifetime(ContainerLifetime.Persistent);
```

Four separate databases are created from this instance:

| Database Name | Used By | Purpose |
|--------------|---------|---------|
| `catalogdb` | Catalog.API | Product catalog and vector embeddings |
| `identitydb` | Identity.API | User accounts and client configurations |
| `orderingdb` | Ordering.API, OrderProcessor | Order aggregates and domain events |
| `webhooksdb` | Webhooks.API | Webhook subscriptions and event log |

**Sources:** [src/eShop.AppHost/Program.cs:10-18]()

### Redis Configuration

Redis is provisioned as a simple cache and basket storage:

```csharp
var redis = builder.AddRedis("redis");
```

The `basketApi` resource establishes a parent-child relationship with Redis to indicate ownership in the dashboard:

```csharp
redis.WithParentRelationship(basketApi);
```

**Sources:** [src/eShop.AppHost/Program.cs:7](), [src/eShop.AppHost/Program.cs:34]()

### RabbitMQ Configuration

RabbitMQ serves as the event bus for integration events between microservices:

```csharp
var rabbitMq = builder.AddRabbitMQ("eventbus")
    .WithLifetime(ContainerLifetime.Persistent);
```

**Sources:** [src/eShop.AppHost/Program.cs:8-9]()

## Service Orchestration

### Service Registration and Dependencies

```mermaid
graph TB
    subgraph "Identity Service"
        identityApi["identity-api<br/>(Projects.Identity_API)"]
    end
    
    subgraph "Core Services"
        catalogApi["catalog-api<br/>(Projects.Catalog_API)"]
        basketApi["basket-api<br/>(Projects.Basket_API)"]
        orderingApi["ordering-api<br/>(Projects.Ordering_API)"]
        webhooksApi["webhooks-api<br/>(Projects.Webhooks_API)"]
    end
    
    subgraph "Background Workers"
        orderProcessor["order-processor<br/>(Projects.OrderProcessor)"]
        paymentProcessor["payment-processor<br/>(Projects.PaymentProcessor)"]
    end
    
    subgraph "Frontend"
        webApp["webapp<br/>(Projects.WebApp)"]
        webhookClient["webhooksclient<br/>(Projects.WebhookClient)"]
    end
    
    basketApi -- "WithReference" --> redis
    basketApi -- "WithReference" --> rabbitMq
    catalogApi -- "WithReference" --> catalogDb
    orderingApi -- "WithReference" --> orderDb
    orderProcessor -- "WaitFor" --> orderingApi
```

**Sources:** [src/eShop.AppHost/Program.cs:23-77]()

### Identity Service as Foundation

The Identity API is registered first as other services depend on it for authentication:

```csharp
var identityApi = builder.AddProject<Projects.Identity_API>("identity-api", launchProfileName)
    .WithExternalHttpEndpoints()
    .WithReference(identityDb)
    .WithHttpHealthCheck("/health");

var identityEndpoint = identityApi.GetEndpoint(launchProfileName);
```

The `identityEndpoint` reference is propagated to dependent services via environment variables:

```csharp
basketApi.WithEnvironment("Identity__Url", identityEndpoint);
orderingApi.WithEnvironment("Identity__Url", identityEndpoint);
webhooksApi.WithEnvironment("Identity__Url", identityEndpoint);
```

**Sources:** [src/eShop.AppHost/Program.cs:23-57]()

### Service Reference Patterns

#### WithReference Pattern
Used to inject connection strings and service discovery information. This makes resources like `redis` and `eventbus` available to the consuming service.

**Sources:** [src/eShop.AppHost/Program.cs:31-32]()

#### WaitFor Pattern
Used to ensure dependent resources are ready before starting. For example, the OrderProcessor waits for the Ordering API because the latter handles EF migrations:

```csharp
builder.AddProject<Projects.OrderProcessor>("order-processor")
    .WithReference(rabbitMq).WaitFor(rabbitMq)
    .WithReference(orderDb)
    .WaitFor(orderingApi); 
```

**Sources:** [src/eShop.AppHost/Program.cs:46-49]()

### Service Discovery Addressing

Services reference each other using named addresses that Aspire resolves automatically:

| Client Type | Address Format | Example |
|-------------|----------------|---------|
| gRPC Client | `http://service-name` | `http://basket-api` |
| HTTP Client | `https+http://service-name` | `https+http://catalog-api` |

**Sources:** [src/WebApp/Extensions/Extensions.cs:31-40]()

## Launch Profiles and Endpoint Configuration

The AppHost determines whether to use HTTP or HTTPS endpoints based on an environment variable, primarily for CI/CD compatibility:

```csharp
var launchProfileName = ShouldUseHttpForEndpoints() ? "http" : "https";

static bool ShouldUseHttpForEndpoints()
{
    const string EnvVarName = "ESHOP_USE_HTTP_ENDPOINTS";
    var envValue = Environment.GetEnvironmentVariable(EnvVarName);
    return int.TryParse(envValue, out int result) && result == 1;
}
```

**Sources:** [src/eShop.AppHost/Program.cs:20](), [src/eShop.AppHost/Program.cs:108-115]()

## Forwarded Headers Configuration

The AppHost globally enables forwarded headers for all project resources using an eventing subscriber:

```csharp
builder.AddForwardedHeaders();
```

This ensures that `ASPNETCORE_FORWARDEDHEADERS_ENABLED` is set to `true` for all project resources before they start.

**Sources:** [src/eShop.AppHost/Program.cs:5](), [src/eShop.AppHost/Extensions.cs:22-47]()

## AI Integration Configuration

The AppHost supports two AI backends (OpenAI and Ollama) that can be conditionally enabled for semantic search and the chatbot.

### OpenAI Configuration

The `AddOpenAI` extension method supports multiple deployment scenarios defined by the `OpenAITarget` enum.

| Target | Description |
|--------|-------------|
| `OpenAI` | Public OpenAI API requiring an API key |
| `AzureOpenAI` | Provisions new Azure OpenAI resources and deployments |
| `AzureOpenAIExisting` | Uses existing Azure OpenAI with Managed Identity |

**Sources:** [src/eShop.AppHost/Extensions.cs:9-15](), [src/eShop.AppHost/Extensions.cs:52-159]()

### Ollama Configuration

Ollama is configured as a local container resource with GPU support:

```csharp
var ollama = builder.AddOllama("ollama")
    .WithDataVolume()
    .WithGPUSupport()
    .WithOpenWebUI();
var embeddings = ollama.AddModel("embedding", "all-minilm");
var chat = ollama.AddModel("chat", "llama3.1");
```

**Sources:** [src/eShop.AppHost/Extensions.cs:164-181]()

## Mobile Backend for Frontend (BFF)

The Mobile BFF is implemented using YARP to aggregate backend APIs for mobile clients:

```csharp
builder.AddYarp("mobile-bff")
    .WithExternalHttpEndpoints()
    .ConfigureMobileBffRoutes(catalogApi, orderingApi, identityApi);
```

It applies path transformations, such as removing prefixes like `/catalog-api` before forwarding to the backend microservice.

**Sources:** [src/eShop.AppHost/Program.cs:60-62](), [src/eShop.AppHost/Extensions.cs:185-250]()

## Callback URL Configuration

The Identity API requires the callback URLs of all client applications to be registered for OIDC flows. The AppHost handles this by injecting the client endpoints into the Identity API's environment:

```csharp
identityApi.WithEnvironment("BasketApiClient", basketApi.GetEndpoint("http"))
           .WithEnvironment("OrderingApiClient", orderingApi.GetEndpoint("http"))
           .WithEnvironment("WebhooksApiClient", webHooksApi.GetEndpoint("http"))
           .WithEnvironment("WebhooksWebClient", webhooksClient.GetEndpoint(launchProfileName))
           .WithEnvironment("WebAppClient", webApp.GetEndpoint(launchProfileName));
```

**Sources:** [src/eShop.AppHost/Program.cs:97-101]()

## Summary of Orchestration Logic

```mermaid
sequenceDiagram
    participant AppHost as eShop.AppHost
    participant Infra as Infrastructure (DB/Bus)
    participant Identity as Identity.API
    participant Backend as Backend APIs
    participant Frontend as WebApp / MobileBFF

    AppHost->>Infra: Start Postgres, Redis, RabbitMQ
    AppHost->>Identity: Start Identity API (with identitydb)
    AppHost->>Backend: Start Catalog, Basket, Ordering (wait for Identity/Bus)
    AppHost->>Backend: Run EF Migrations (Ordering API)
    AppHost->>AppHost: Configure YARP Routes
    AppHost->>Frontend: Start WebApp & MobileBFF
```

**Sources:** [src/eShop.AppHost/Program.cs:3-103]()

---

# Page: Catalog API

# Catalog API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Catalog.API/Apis/CatalogApi.cs](src/Catalog.API/Apis/CatalogApi.cs)
- [src/Catalog.API/Catalog.API.json](src/Catalog.API/Catalog.API.json)
- [src/Catalog.API/Catalog.API_v2.json](src/Catalog.API/Catalog.API_v2.json)
- [src/Catalog.API/CatalogOptions.cs](src/Catalog.API/CatalogOptions.cs)
- [src/Catalog.API/Extensions/HostEnvironmentExtensions.cs](src/Catalog.API/Extensions/HostEnvironmentExtensions.cs)
- [src/Catalog.API/Infrastructure/CatalogContextSeed.cs](src/Catalog.API/Infrastructure/CatalogContextSeed.cs)
- [src/Catalog.API/Infrastructure/EntityConfigurations/CatalogItemEntityTypeConfiguration.cs](src/Catalog.API/Infrastructure/EntityConfigurations/CatalogItemEntityTypeConfiguration.cs)
- [src/Catalog.API/Infrastructure/Migrations/20231009153249_Initial.Designer.cs](src/Catalog.API/Infrastructure/Migrations/20231009153249_Initial.Designer.cs)
- [src/Catalog.API/Infrastructure/Migrations/20231009153249_Initial.cs](src/Catalog.API/Infrastructure/Migrations/20231009153249_Initial.cs)
- [src/Catalog.API/Infrastructure/Migrations/20231018163051_RemoveHiLoAndIndexCatalogName.Designer.cs](src/Catalog.API/Infrastructure/Migrations/20231018163051_RemoveHiLoAndIndexCatalogName.Designer.cs)
- [src/Catalog.API/Infrastructure/Migrations/20231026091140_Outbox.Designer.cs](src/Catalog.API/Infrastructure/Migrations/20231026091140_Outbox.Designer.cs)
- [src/Catalog.API/Infrastructure/Migrations/CatalogContextModelSnapshot.cs](src/Catalog.API/Infrastructure/Migrations/CatalogContextModelSnapshot.cs)
- [src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs](src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs)
- [src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToPaidIntegrationEventHandler.cs](src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToPaidIntegrationEventHandler.cs)
- [src/Catalog.API/Model/CatalogBrand.cs](src/Catalog.API/Model/CatalogBrand.cs)
- [src/Catalog.API/Model/CatalogItem.cs](src/Catalog.API/Model/CatalogItem.cs)
- [src/Catalog.API/Model/CatalogServices.cs](src/Catalog.API/Model/CatalogServices.cs)
- [src/Catalog.API/Model/CatalogType.cs](src/Catalog.API/Model/CatalogType.cs)
- [src/Catalog.API/Services/ICatalogAI.cs](src/Catalog.API/Services/ICatalogAI.cs)
- [src/Catalog.API/Setup/catalog.json](src/Catalog.API/Setup/catalog.json)
- [tests/Catalog.FunctionalTests/CatalogApiTests.cs](tests/Catalog.FunctionalTests/CatalogApiTests.cs)

</details>



The Catalog API is a data-driven microservice that manages the product catalog for the eShop application. It provides comprehensive CRUD operations for catalog items, brands, and types, along with advanced AI-powered semantic search capabilities using vector embeddings. The service handles product inventory management and integrates with the event bus system for coordinating stock operations across the application.

For information about AI integration patterns used across services, see [AI Integration](#5.2). For event-driven communication patterns, see [Event Bus & Messaging](#5.1).

## Architecture Overview

The Catalog API follows a layered architecture with clear separation between API endpoints, business logic, data access, and external integrations.

Title: Catalog API Architecture
```mermaid
graph TB
    subgraph "API Layer"
        CatalogApi["CatalogApi<br/>Minimal API Endpoints"]
        ApiVersioning["API Versioning<br/>v1.0 & v2.0"]
    end
    
    subgraph "Business Logic"
        CatalogServices["CatalogServices<br/>Service Dependencies"]
        CatalogItem["CatalogItem<br/>Domain Model"]
        StockManagement["Stock Management<br/>Domain Logic"]
    end
    
    subgraph "Data Layer" 
        CatalogContext["CatalogContext<br/>EF Core DbContext"]
        PostgreSQLDB[("PostgreSQL<br/>+ pgvector")]
    end
    
    subgraph "AI Services"
        ICatalogAI["ICatalogAI<br/>AI Service Interface"]
        VectorEmbeddings["Vector Embeddings<br/>384-dimension"]
    end
    
    subgraph "Integration"
        EventHandlers["Integration Event Handlers<br/>Stock Validation & Updates"]
        RabbitMQ[("RabbitMQ<br/>Event Bus")]
    end
    
    CatalogApi --> ApiVersioning
    CatalogApi --> CatalogServices
    CatalogServices --> CatalogContext
    CatalogServices --> ICatalogAI
    CatalogContext --> PostgreSQLDB
    ICatalogAI --> VectorEmbeddings
    VectorEmbeddings --> PostgreSQLDB
    EventHandlers --> CatalogContext
    EventHandlers --> RabbitMQ
```
Sources: [src/Catalog.API/Apis/CatalogApi.cs:10-113](), [src/Catalog.API/Model/CatalogItem.cs:7-106](), [src/Catalog.API/Services/ICatalogAI.cs:5-18]()

## API Endpoints and Versioning

The Catalog API implements versioned endpoints using ASP.NET Core API Versioning, supporting both v1.0 and v2.0 with different endpoint patterns for backward compatibility. The versioning is configured in `MapCatalogApi` using `NewVersionedApi` [src/Catalog.API/Apis/CatalogApi.cs:15-18]().

### Endpoint Structure

| Category | V1 Endpoint | V2 Endpoint | Purpose |
|----------|-------------|-------------|---------|
| Items | `GET /api/catalog/items` | `GET /api/catalog/items?name=&type=&brand=` | List items with filtering [src/Catalog.API/Apis/CatalogApi.cs:21-30]() |
| Search | `GET /api/catalog/items/by/{name}` | `GET /api/catalog/items?name={name}` | Search by name [src/Catalog.API/Apis/CatalogApi.cs:41-45]() |
| AI Search | `GET /api/catalog/items/withsemanticrelevance/{text}` | `GET /api/catalog/items/withsemanticrelevance?text={text}` | Semantic search [src/Catalog.API/Apis/CatalogApi.cs:53-64]() |
| Update | `PUT /api/catalog/items` | `PUT /api/catalog/items/{id}` | Update item [src/Catalog.API/Apis/CatalogApi.cs:93-102]() |

Title: API Routing and Versioning Flow
```mermaid
graph LR
    subgraph "Version 1.0 Routes"
        V1Items["GetAllItemsV1"]
        V1Search["GetItemsByName"]
        V1AI["GetItemsBySemanticRelevanceV1"]
        V1Update["UpdateItemV1"]
    end
    
    subgraph "Version 2.0 Routes"
        V2Items["GetAllItems"]
        V2Search["Combined in GetAllItems"]
        V2AI["GetItemsBySemanticRelevance"]
        V2Update["UpdateItem"]
    end
    
    subgraph "Shared Routes (v1 & v2)"
        SharedGet["GetItemById"]
        SharedBatch["GetItemsByIds"]
        SharedPic["GetItemPictureById"]
        SharedBrands["context.CatalogBrands"]
        SharedTypes["context.CatalogTypes"]
        SharedCreate["CreateItem"]
        SharedDelete["DeleteItemById"]
    end
```
Sources: [src/Catalog.API/Apis/CatalogApi.cs:15-113](), [tests/Catalog.FunctionalTests/CatalogApiTests.cs:26-45]()

## Data Model and Domain Logic

The Catalog API centers around three primary entities that model the product catalog domain. Data is seeded from `catalog.json` during initialization [src/Catalog.API/Infrastructure/CatalogContextSeed.cs:25-27]().

### Core Entities

Title: Catalog Domain Entity Space
```mermaid
erDiagram
    "CatalogItem" {
        int Id
        string Name
        string Description
        decimal Price
        string PictureFileName
        int CatalogTypeId
        int CatalogBrandId
        int AvailableStock
        int RestockThreshold
        int MaxStockThreshold
        bool OnReorder
        Vector Embedding
    }
    
    "CatalogBrand" {
        int Id
        string Brand
    }
    
    "CatalogType" {
        int Id
    }
    
    "CatalogItem" }o--|| "CatalogBrand" : "belongs to"
    "CatalogItem" }o--|| "CatalogType" : "categorized as"
```
Sources: [src/Catalog.API/Model/CatalogItem.cs:7-47](), [src/Catalog.API/Model/CatalogBrand.cs:5-15](), [src/Catalog.API/Model/CatalogType.cs:5-15]()

### Stock Management Domain Logic

The `CatalogItem` class contains encapsulated domain logic for inventory control:

- **`RemoveStock(int quantityDesired)`**: Validates that units desired are greater than zero and handles partial stock removal if total desired is unavailable [src/Catalog.API/Model/CatalogItem.cs:62-79]().
- **`AddStock(int quantity)`**: Increments stock while ensuring the total does not exceed `MaxStockThreshold`. It also resets the `OnReorder` flag [src/Catalog.API/Model/CatalogItem.cs:86-105]().

## AI-Powered Semantic Search

The Catalog API uses `pgvector` for vector similarity searches. Embeddings are generated for product descriptions and stored in the `Embedding` property [src/Catalog.API/Model/CatalogItem.cs:38-40]().

### AI Service Architecture

Title: Semantic Search Request Pipeline
```mermaid
sequenceDiagram
    participant C as Client
    participant API as CatalogApi.GetItemsBySemanticRelevance
    participant AI as ICatalogAI.GetEmbeddingAsync
    participant DB as PostgreSQL (pgvector)

    C->>API: GET /items/withsemanticrelevance?text=hiking
    API->>AI: Convert text to Vector
    AI-->>API: Vector(384)
    API->>DB: Query CatalogItems OrderBy(c.Embedding.L2Distance(vector))
    DB-->>API: List<CatalogItem>
    API-->>C: PaginatedItems<CatalogItem>
```
Sources: [src/Catalog.API/Apis/CatalogApi.cs:237-289](), [src/Catalog.API/Services/ICatalogAI.cs:5-18](), [src/Catalog.API/Infrastructure/CatalogContextSeed.cs:61-69]()

## Integration Event Handling

The Catalog API maintains data consistency across the eShop system by responding to events from the Ordering and Payment services.

### Event Handlers

1. **`OrderStatusChangedToAwaitingValidationIntegrationEventHandler`**:
   - Triggered when an order is placed.
   - Iterates through `OrderStockItems` to verify `AvailableStock` [src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs:15-25]().
   - Publishes `OrderStockConfirmedIntegrationEvent` or `OrderStockRejectedIntegrationEvent` [src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs:27-32]().

2. **`OrderStatusChangedToPaidIntegrationEventHandler`**:
   - Triggered when payment is successful.
   - Calls `CatalogItem.RemoveStock` to permanently decrement inventory [src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToPaidIntegrationEventHandler.cs:13-18]().

Sources: [src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs:3-34](), [src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToPaidIntegrationEventHandler.cs:3-22]()

## Configuration and Dependencies

The Catalog API uses `CatalogOptions` for service-specific settings.

| Setting | Purpose | File Reference |
|---------|---------|----------------|
| `UseCustomizationData` | If true, uses custom seed data | [src/Catalog.API/CatalogOptions.cs:6]() |
| `PicBaseUrl` | Base URL for constructing image links | [src/Catalog.API/CatalogOptions.cs:5]() |

Sources: [src/Catalog.API/CatalogOptions.cs:3-7](), [src/Catalog.API/Infrastructure/CatalogContextSeed.cs:7-12]()

---

# Page: Basket API

# Basket API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [nuget.config](nuget.config)
- [src/Basket.API/Extensions/Extensions.cs](src/Basket.API/Extensions/Extensions.cs)
- [src/Basket.API/IntegrationEvents/Events/OrderStartedIntegrationEvent.cs](src/Basket.API/IntegrationEvents/Events/OrderStartedIntegrationEvent.cs)
- [src/Basket.API/Repositories/RedisBasketRepository.cs](src/Basket.API/Repositories/RedisBasketRepository.cs)
- [src/Catalog.API/IntegrationEvents/CatalogIntegrationEventService.cs](src/Catalog.API/IntegrationEvents/CatalogIntegrationEventService.cs)
- [src/Catalog.API/IntegrationEvents/Events/ConfirmedOrderStockItem.cs](src/Catalog.API/IntegrationEvents/Events/ConfirmedOrderStockItem.cs)
- [src/Catalog.API/IntegrationEvents/Events/OrderStatusChangedToAwaitingValidationIntegrationEvent.cs](src/Catalog.API/IntegrationEvents/Events/OrderStatusChangedToAwaitingValidationIntegrationEvent.cs)
- [src/Catalog.API/IntegrationEvents/Events/OrderStatusChangedToPaidIntegrationEvent.cs](src/Catalog.API/IntegrationEvents/Events/OrderStatusChangedToPaidIntegrationEvent.cs)
- [src/Catalog.API/IntegrationEvents/Events/OrderStockConfirmedIntegrationEvent.cs](src/Catalog.API/IntegrationEvents/Events/OrderStockConfirmedIntegrationEvent.cs)
- [src/Catalog.API/IntegrationEvents/Events/OrderStockItem.cs](src/Catalog.API/IntegrationEvents/Events/OrderStockItem.cs)
- [src/Catalog.API/IntegrationEvents/Events/OrderStockRejectedIntegrationEvent.cs](src/Catalog.API/IntegrationEvents/Events/OrderStockRejectedIntegrationEvent.cs)
- [src/Catalog.API/IntegrationEvents/Events/ProductPriceChangedIntegrationEvent.cs](src/Catalog.API/IntegrationEvents/Events/ProductPriceChangedIntegrationEvent.cs)
- [src/Catalog.API/appsettings.json](src/Catalog.API/appsettings.json)
- [src/WebApp/Components/Chatbot/ChatState.cs](src/WebApp/Components/Chatbot/ChatState.cs)
- [src/WebApp/Components/Chatbot/Chatbot.razor](src/WebApp/Components/Chatbot/Chatbot.razor)
- [src/WebApp/appsettings.json](src/WebApp/appsettings.json)
- [src/Webhooks.API/Extensions/Extensions.cs](src/Webhooks.API/Extensions/Extensions.cs)
- [src/eShop.ServiceDefaults/Extensions.cs](src/eShop.ServiceDefaults/Extensions.cs)
- [src/eShop.ServiceDefaults/HttpClientExtensions.cs](src/eShop.ServiceDefaults/HttpClientExtensions.cs)

</details>



## Overview

The Basket API is a microservice that manages shopping cart state using Redis for storage and gRPC for communication. It stores basket items keyed by user ID and handles basket operations (get, update, delete). The service participates in the order workflow by subscribing to `OrderStartedIntegrationEvent` to clear baskets after checkout.

The API is orchestrated by the `eShop.AppHost` [src/eShop.AppHost/Program.cs:29-33]() and consumed by the `WebApp` [src/WebApp/Services/BasketState.cs:9-13]() and mobile clients via gRPC.

**Key Responsibilities:**
- Store and retrieve basket items in Redis keyed by buyer ID [src/Basket.API/Repositories/RedisBasketRepository.cs:13-17]().
- Expose gRPC service endpoints for basket operations.
- Clear baskets when orders are submitted via integration events [src/Basket.API/IntegrationEvents/EventHandling/OrderStartedIntegrationEventHandler.cs:1]().
- Authenticate requests using JWT tokens from Identity API [src/Basket.API/Extensions/Extensions.cs:12]().

Sources: [src/Basket.API/Extensions/Extensions.cs:1-28](), [src/eShop.AppHost/Program.cs:29-33](), [src/Basket.API/Repositories/RedisBasketRepository.cs:6-49]()

## Project Structure and Dependencies

The `Basket.API` project is a minimal ASP.NET Core application focused on gRPC service hosting and Redis integration.

### Key Dependencies

| Package/Project | Purpose |
|-----------------|---------|
| `Aspire.StackExchange.Redis` | Redis client integration via .NET Aspire [src/Basket.API/Extensions/Extensions.cs:14]() |
| `Grpc.AspNetCore` | gRPC server implementation |
| `Google.Protobuf` | Protocol buffer serialization |
| `eShop.ServiceDefaults` | Shared infrastructure (OpenTelemetry, health checks) [src/eShop.ServiceDefaults/Extensions.cs:16-32]() |
| `EventBusRabbitMQ` | RabbitMQ integration for integration events [src/Basket.API/Extensions/Extensions.cs:18]() |

### System Context Diagram

This diagram bridges the natural language concepts to the specific code entities used for basket management.

```mermaid
graph TB
    subgraph "Clients"
        WebApp["WebApp<br/>(Basket.BasketClient gRPC)"]
        ClientApp["ClientApp<br/>(MAUI Native)"]
    end
    
    subgraph "Basket.API Service"
        GrpcService["BasketService.BasketServiceBase"]
        Repository["IBasketRepository<br/>RedisBasketRepository"]
        EventHandler["OrderStartedIntegrationEventHandler"]
    end
    
    subgraph "Infrastructure"
        Redis[("Redis<br/>resource name: redis")]
        RabbitMQ["RabbitMQ<br/>resource name: eventbus"]
    end
    
    subgraph "Identity"
        IdentityAPI["Identity.API<br/>(JWT token validation)"]
    end
    
    WebApp -->|"gRPC calls"| GrpcService
    ClientApp -->|"gRPC calls"| GrpcService
    GrpcService --> Repository
    Repository -->|"GET/SET/DEL"| Redis
    RabbitMQ -->|"OrderStartedIntegrationEvent"| EventHandler
    EventHandler --> Repository
    GrpcService -->|"validates JWT"| IdentityAPI
```

Sources: [src/Basket.API/Extensions/Extensions.cs:10-21](), [src/Basket.API/Repositories/RedisBasketRepository.cs:6-8](), [src/eShop.AppHost/Program.cs:29-33]()

## Service Configuration

The Basket API's service configuration is defined in `src/Basket.API/Extensions/Extensions.cs` in the `AddApplicationServices` extension method.

### Configuration Breakdown

```mermaid
graph TB
    subgraph "Extensions.AddApplicationServices"
        AuthConfig["AddDefaultAuthentication()<br/>(JWT validation)"]
        RedisConfig["AddRedisClient('redis')"]
        RepoConfig["AddSingleton<IBasketRepository,<br/>RedisBasketRepository>()"]
        EventBusConfig["AddRabbitMqEventBus('eventbus')"]
        EventSub["AddSubscription<br/>OrderStartedIntegrationEvent>"]
        JsonConfig["ConfigureJsonOptions<br/>(IntegrationEventContext)"]
    end
    
    subgraph "Infrastructure References"
        RedisResource["Redis resource<br/>(from AppHost)"]
        RabbitMQResource["RabbitMQ resource<br/>(from AppHost)"]
        IdentityAPI["Identity API<br/>(JWT issuer)"]
    end
    
    AuthConfig --> IdentityAPI
    RedisConfig --> RedisResource
    EventBusConfig --> RabbitMQResource
    EventSub --> EventBusConfig
    JsonConfig --> EventBusConfig
```

**Authentication:**
`AddDefaultAuthentication()` configures JWT bearer token validation using the Identity API as the authority [src/Basket.API/Extensions/Extensions.cs:12]().

**Event Bus:**
The service subscribes to `OrderStartedIntegrationEvent` to clear the basket after a customer completes checkout [src/Basket.API/Extensions/Extensions.cs:18-20]():

```csharp
builder.AddRabbitMqEventBus("eventbus")
       .AddSubscription<OrderStartedIntegrationEvent, OrderStartedIntegrationEventHandler>()
       .ConfigureJsonOptions(options => options.TypeInfoResolverChain.Add(IntegrationEventContext.Default));
```

The `IntegrationEventContext` provides JSON serialization configuration for the event type using source generation [src/Basket.API/Extensions/Extensions.cs:24-28]().

Sources: [src/Basket.API/Extensions/Extensions.cs:10-21](), [src/Basket.API/Extensions/Extensions.cs:24-28]()

## Redis Storage Implementation

The Basket API uses Redis for shopping cart persistence through the `IBasketRepository` abstraction.

### Repository Pattern

```mermaid
graph TB
    subgraph "Service Layer"
        BasketGrpcService["BasketService gRPC Implementation"]
    end
    
    subgraph "Repository Layer"
        IBasketRepository["IBasketRepository<br/>(interface)"]
        RedisBasketRepository["RedisBasketRepository<br/>(implementation)"]
    end
    
    subgraph "Infrastructure"
        RedisClient["IConnectionMultiplexer<br/>(StackExchange.Redis)"]
        RedisServer[("Redis Container<br/>resource: redis")]
    end
    
    BasketGrpcService -->|"DI injection"| IBasketRepository
    IBasketRepository -.->|"implements"| RedisBasketRepository
    RedisBasketRepository --> RedisClient
    RedisClient -->|"GET/SET/DEL"| RedisServer
```

**Key Implementation Details:**
- **Key Prefixing**: Baskets are stored with a `/basket/` prefix followed by the `userId` [src/Basket.API/Repositories/RedisBasketRepository.cs:13-16]().
- **Serialization**: Uses `System.Text.Json` source generation via `BasketSerializationContext` for high-performance JSON processing [src/Basket.API/Repositories/RedisBasketRepository.cs:51-56]().
- **Operations**:
    - `GetBasketAsync`: Retrieves the basket using `StringGetLeaseAsync` for efficient memory usage [src/Basket.API/Repositories/RedisBasketRepository.cs:23-32]().
    - `UpdateBasketAsync`: Serializes the `CustomerBasket` and persists it using `StringSetAsync` [src/Basket.API/Repositories/RedisBasketRepository.cs:34-48]().
    - `DeleteBasketAsync`: Removes the key from Redis [src/Basket.API/Repositories/RedisBasketRepository.cs:18-21]().

Sources: [src/Basket.API/Repositories/RedisBasketRepository.cs:6-56](), [src/Basket.API/Extensions/Extensions.cs:14-16]()

## AppHost Orchestration

The Basket API is configured in the `eShop.AppHost` project, which manages its lifecycle and dependencies.

```csharp
var basketApi = builder.AddProject<Projects.Basket_API>("basket-api")
    .WithReference(redis)
    .WithReference(rabbitMq).WaitFor(rabbitMq)
    .WithEnvironment("Identity__Url", identityEndpoint);
redis.WithParentRelationship(basketApi);
```

**Resource Dependencies:**
- **redis**: The Redis instance used for storage [src/eShop.AppHost/Program.cs:30]().
- **rabbitMq**: The message broker for integration events [src/eShop.AppHost/Program.cs:31]().
- **identity-api**: Used for JWT token validation [src/eShop.AppHost/Program.cs:32]().

Sources: [src/eShop.AppHost/Program.cs:29-33]()

## AI Integration (Chatbot)

The Basket API is indirectly consumed by the eShop AI Chatbot via the `WebApp`'s `BasketState`.

### Chatbot Data Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Chat as "Chatbot.razor"
    participant State as "ChatState.cs"
    participant BState as "BasketState.cs"
    participant BAPI as "Basket.API (gRPC)"
    
    User->>Chat: "Add this to my cart"
    Chat->>State: AddToCart(itemId)
    State->>BState: AddAsync(catalogItem)
    BState->>BAPI: UpdateBasket(CustomerBasket)
    BAPI-->>BState: Success
    BState-->>State: Success
    State-->>Chat: "Item added to shopping cart."
```

The `ChatState` class defines tools for the AI model, including `AddToCart` and `GetCartContents` [src/WebApp/Components/Chatbot/ChatState.cs:41-48](). These tools call into the `IBasketState` service which communicates with the Basket API [src/WebApp/Components/Chatbot/ChatState.cs:136-167]().

Sources: [src/WebApp/Components/Chatbot/ChatState.cs:19-48](), [src/WebApp/Components/Chatbot/ChatState.cs:136-167](), [src/WebApp/Components/Chatbot/Chatbot.razor:9]()

---

# Page: Ordering API

# Ordering API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Basket.API/Basket.API.csproj](src/Basket.API/Basket.API.csproj)
- [src/EventBus/EventBus.csproj](src/EventBus/EventBus.csproj)
- [src/EventBusRabbitMQ/EventBusRabbitMQ.csproj](src/EventBusRabbitMQ/EventBusRabbitMQ.csproj)
- [src/IntegrationEventLogEF/IntegrationEventLogEF.csproj](src/IntegrationEventLogEF/IntegrationEventLogEF.csproj)
- [src/Ordering.API/Application/Commands/CancelOrderCommand.cs](src/Ordering.API/Application/Commands/CancelOrderCommand.cs)
- [src/Ordering.API/Application/Commands/CreateOrderDraftCommand.cs](src/Ordering.API/Application/Commands/CreateOrderDraftCommand.cs)
- [src/Ordering.API/Application/Commands/CreateOrderDraftCommandHandler.cs](src/Ordering.API/Application/Commands/CreateOrderDraftCommandHandler.cs)
- [src/Ordering.API/Application/Commands/SetAwaitingValidationOrderStatusCommand.cs](src/Ordering.API/Application/Commands/SetAwaitingValidationOrderStatusCommand.cs)
- [src/Ordering.API/Application/Commands/SetPaidOrderStatusCommand.cs](src/Ordering.API/Application/Commands/SetPaidOrderStatusCommand.cs)
- [src/Ordering.API/Application/Commands/SetStockConfirmedOrderStatusCommand.cs](src/Ordering.API/Application/Commands/SetStockConfirmedOrderStatusCommand.cs)
- [src/Ordering.API/Application/Commands/SetStockRejectedOrderStatusCommand.cs](src/Ordering.API/Application/Commands/SetStockRejectedOrderStatusCommand.cs)
- [src/Ordering.API/Application/Commands/ShipOrderCommand.cs](src/Ordering.API/Application/Commands/ShipOrderCommand.cs)
- [src/Ordering.API/Application/DomainEventHandlers/OrderCancelledDomainEventHandler.cs](src/Ordering.API/Application/DomainEventHandlers/OrderCancelledDomainEventHandler.cs)
- [src/Ordering.API/Application/DomainEventHandlers/OrderShippedDomainEventHandler.cs](src/Ordering.API/Application/DomainEventHandlers/OrderShippedDomainEventHandler.cs)
- [src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToAwaitingValidationDomainEventHandler.cs](src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToAwaitingValidationDomainEventHandler.cs)
- [src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToPaidDomainEventHandler.cs](src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToPaidDomainEventHandler.cs)
- [src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToStockConfirmedDomainEventHandler.cs](src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToStockConfirmedDomainEventHandler.cs)
- [src/Ordering.API/Application/DomainEventHandlers/UpdateOrderWhenBuyerAndPaymentMethodVerifiedDomainEventHandler.cs](src/Ordering.API/Application/DomainEventHandlers/UpdateOrderWhenBuyerAndPaymentMethodVerifiedDomainEventHandler.cs)
- [src/Ordering.API/Application/Queries/OrderQueries.cs](src/Ordering.API/Application/Queries/OrderQueries.cs)
- [src/Ordering.API/Application/Queries/OrderViewModel.cs](src/Ordering.API/Application/Queries/OrderViewModel.cs)
- [src/Ordering.API/Extensions/Extensions.cs](src/Ordering.API/Extensions/Extensions.cs)
- [src/Ordering.API/GlobalUsings.cs](src/Ordering.API/GlobalUsings.cs)
- [src/Ordering.API/Infrastructure/OrderingContextSeed.cs](src/Ordering.API/Infrastructure/OrderingContextSeed.cs)
- [src/Ordering.API/Ordering.API.csproj](src/Ordering.API/Ordering.API.csproj)
- [src/Ordering.Domain/AggregatesModel/BuyerAggregate/CardType.cs](src/Ordering.Domain/AggregatesModel/BuyerAggregate/CardType.cs)
- [src/Ordering.Domain/AggregatesModel/OrderAggregate/Order.cs](src/Ordering.Domain/AggregatesModel/OrderAggregate/Order.cs)
- [src/Ordering.Domain/AggregatesModel/OrderAggregate/OrderItem.cs](src/Ordering.Domain/AggregatesModel/OrderAggregate/OrderItem.cs)
- [src/Ordering.Infrastructure/EntityConfigurations/CardTypeEntityTypeConfiguration.cs](src/Ordering.Infrastructure/EntityConfigurations/CardTypeEntityTypeConfiguration.cs)
- [src/Ordering.Infrastructure/EntityConfigurations/OrderEntityTypeConfiguration.cs](src/Ordering.Infrastructure/EntityConfigurations/OrderEntityTypeConfiguration.cs)
- [src/Ordering.Infrastructure/OrderingContext.cs](src/Ordering.Infrastructure/OrderingContext.cs)
- [src/WebhookClient/WebhookClient.csproj](src/WebhookClient/WebhookClient.csproj)
- [src/Webhooks.API/Webhooks.API.csproj](src/Webhooks.API/Webhooks.API.csproj)

</details>



## Overview

The Ordering API is a microservice within the eShop application responsible for managing the entire order lifecycle. This service handles order creation, status updates, and integrates with other services through an event-driven architecture. It implements domain-driven design (DDD) with CQRS patterns using MediatR for command/query separation, FluentValidation for input validation, and an asynchronous saga-based workflow for order processing.

The API uses PostgreSQL for data persistence and integrates with a RabbitMQ event bus for asynchronous communication. It utilizes the Integration Event Log pattern to ensure atomicity between domain state changes and event publishing.

Sources: [src/Ordering.API/GlobalUsings.cs:1-31](), [src/Ordering.API/Extensions/Extensions.cs:5-51]()

## Application Architecture & CQRS

The service is built on a Clean Architecture foundation, separating the API layer, Application logic, Domain model, and Infrastructure.

### CQRS and MediatR Integration

The Ordering API strictly separates read and write operations. Write operations are handled via MediatR Commands, while read operations use a dedicated Query layer that bypasses the domain model for performance.

```mermaid
graph TB
    subgraph "Application Layer (Ordering.API)"
        Commands["Commands<br/>CreateOrderCommand<br/>CancelOrderCommand<br/>ShipOrderCommand"]
        Queries["Queries<br/>OrderQueries<br/>GetOrderAsync<br/>GetOrdersFromUserAsync"]
        Handlers["Command Handlers<br/>CreateOrderCommandHandler<br/>CancelOrderCommandHandler"]
        Behaviors["MediatR Behaviors<br/>LoggingBehavior<br/>ValidatorBehavior<br/>TransactionBehavior"]
    end
    
    subgraph "Domain Layer (Ordering.Domain)"
        Aggregates["Aggregates<br/>Order (Root)<br/>Buyer (Root)<br/>OrderItem"]
        DomainEvents["Domain Events<br/>OrderStartedDomainEvent<br/>OrderStatusChangedDomainEvent"]
    end
    
    subgraph "Infrastructure Layer (Ordering.Infrastructure)"
        OrderingContext["OrderingContext<br/>(EF Core)"]
        Repositories["Repositories<br/>OrderRepository<br/>BuyerRepository"]
        EventLog["IntegrationEventLogService"]
    end
    
    Commands --> Behaviors
    Behaviors --> Handlers
    Handlers --> Aggregates
    Aggregates --> DomainEvents
    Handlers --> Repositories
    Repositories --> OrderingContext
    
    Queries --> OrderingContext
    OrderingContext --> EventLog
```

### Dependency Injection and Pipeline Behaviors
In `Extensions.cs`, the service registers MediatR and configures a pipeline of behaviors that wrap every command execution:
*   `LoggingBehavior`: Provides structured logging for all requests. [src/Ordering.API/Extensions/Extensions.cs:39-39]()
*   `ValidatorBehavior`: Executes FluentValidation rules before the handler runs. [src/Ordering.API/Extensions/Extensions.cs:40-40]()
*   `TransactionBehavior`: Ensures that the command handler and any domain event handlers run within a single database transaction. [src/Ordering.API/Extensions/Extensions.cs:41-41]()

Sources: [src/Ordering.API/Extensions/Extensions.cs:35-51](), [src/Ordering.Infrastructure/OrderingContext.cs:47-62]()

## Domain Model (DDD Patterns)

The domain layer is the heart of the service, implementing complex business rules through Aggregates, Value Objects, and Domain Events.

### Order Aggregate
The `Order` class is an `IAggregateRoot`. It encapsulates its state and ensures consistency by controlling access to its children (like `OrderItem`).

```mermaid
classDiagram
    class "Order" {
        +int Id
        +DateTime OrderDate
        +Address Address
        +int? BuyerId
        +OrderStatus OrderStatus
        +string Description
        +IReadOnlyCollection~OrderItem~ OrderItems
        +AddOrderItem(productId, name, price, discount, url, units)
        +SetAwaitingValidationStatus()
        +SetStockConfirmedStatus()
        +SetPaidStatus()
        +SetShippedStatus()
        +SetCancelledStatus()
    }
    
    class "OrderItem" {
        +int ProductId
        +string ProductName
        +decimal UnitPrice
        +decimal Discount
        +int Units
    }
    
    class "Address" {
        +string Street
        +string City
        +string State
        +string Country
        +string ZipCode
    }
    
    Order "1" *-- "many" OrderItem : contains
    Order *-- "1" Address : value object
```

### Key Domain Logic
*   **Encapsulation**: `OrderItems` are stored in a private `List<OrderItem>` and exposed as `IReadOnlyCollection`. Items can only be added via `AddOrderItem()`, which handles logic for merging duplicate products and applying discounts. [src/Ordering.Domain/AggregatesModel/OrderAggregate/Order.cs:28-33](), [src/Ordering.Domain/AggregatesModel/OrderAggregate/Order.cs:71-91]()
*   **Status Transitions**: The `Order` entity contains methods like `SetPaidStatus()` and `SetShippedStatus()` which validate the current state before allowing a transition, throwing a `OrderingDomainException` if the transition is invalid. [src/Ordering.Domain/AggregatesModel/OrderAggregate/Order.cs:119-141](), [src/Ordering.Domain/AggregatesModel/OrderAggregate/Order.cs:180-183]()

Sources: [src/Ordering.Domain/AggregatesModel/OrderAggregate/Order.cs:5-186](), [src/Ordering.Infrastructure/OrderingContext.cs:10-16]()

## Saga-Based Event Handling

The Ordering API acts as the orchestrator for the order fulfillment saga. It listens for integration events from other services (Catalog, Payment) and updates the order state accordingly.

### Event Subscriptions
The service subscribes to several critical integration events in `Extensions.AddEventBusSubscriptions`:
*   `GracePeriodConfirmedIntegrationEvent`: Triggers the transition to "Awaiting Validation". [src/Ordering.API/Extensions/Extensions.cs:55-55]()
*   `OrderStockConfirmedIntegrationEvent`: Confirms items are available in the Catalog. [src/Ordering.API/Extensions/Extensions.cs:56-56]()
*   `OrderStockRejectedIntegrationEvent`: Handles out-of-stock scenarios. [src/Ordering.API/Extensions/Extensions.cs:57-57]()
*   `OrderPaymentSucceededIntegrationEvent`: Finalizes the payment phase. [src/Ordering.API/Extensions/Extensions.cs:59-59]()

### Integration Event Log Pattern
To ensure "Exactly-once" processing and atomicity, the service uses an `IIntegrationEventLogService`. When `OrderingContext.SaveEntitiesAsync` is called, it:
1.  Dispatches all Domain Events via MediatR. [src/Ordering.Infrastructure/OrderingContext.cs:55-55]()
2.  Saves changes to the `OrderingContext` (Orders, Buyers, etc.). [src/Ordering.Infrastructure/OrderingContext.cs:59-59]()
3.  Saves the Integration Events to a log table within the same transaction. [src/Ordering.Infrastructure/OrderingContext.cs:44-44]()

Sources: [src/Ordering.API/Extensions/Extensions.cs:53-60](), [src/Ordering.Infrastructure/OrderingContext.cs:47-62]()

## Data Access and Queries

### Persistence with EF Core
The `OrderingContext` manages the persistence for the `ordering` schema. It uses `modelBuilder.UseIntegrationEventLogs()` to include the event log tables in the same database. [src/Ordering.Infrastructure/OrderingContext.cs:35-45]()

### Fast-Track Queries
For the UI, the service uses `OrderQueries` which directly project data from the `OrderingContext` into DTOs like `OrderSummary` and `Orderitem` (View Models). This avoids the overhead of loading full domain aggregates for simple display purposes.

| Query Method | Return Type | Purpose |
|--------------|-------------|---------|
| `GetOrderAsync(id)` | `Task<Order>` | Detailed order view including address and items. [src/Ordering.API/Application/Queries/OrderQueries.cs:6-35]() |
| `GetOrdersFromUserAsync(userId)` | `Task<IEnumerable<OrderSummary>>` | List of orders for the user dashboard. [src/Ordering.API/Application/Queries/OrderQueries.cs:37-49]() |
| `GetCardTypesAsync()` | `Task<IEnumerable<CardType>>` | Reference data for payment selection. [src/Ordering.API/Application/Queries/OrderQueries.cs:51-52]() |

Sources: [src/Ordering.API/Application/Queries/OrderQueries.cs:3-53](), [src/Ordering.API/Application/Queries/OrderViewModel.cs:3-38]()

## Infrastructure and Configuration

### Database Seeding
The `OrderingContextSeed` class populates the database with essential reference data, specifically the supported `CardType` entities (Amex, Visa, MasterCard), ensuring the system is functional immediately after migration.

Sources: [src/Ordering.API/Infrastructure/OrderingContextSeed.cs:5-25]()

### Service Registration
The `AddApplicationServices` extension method centralizes the registration of:
*   **Database**: Npgsql with the `orderingdb` connection string. [src/Ordering.API/Extensions/Extensions.cs:15-18]()
*   **Repositories**: Scoped instances of `IOrderRepository` and `IBuyerRepository`. [src/Ordering.API/Extensions/Extensions.cs:48-49]()
*   **Messaging**: RabbitMQ Event Bus with specific subscriptions. [src/Ordering.API/Extensions/Extensions.cs:28-29]()

Sources: [src/Ordering.API/Extensions/Extensions.cs:5-51]()

---

# Page: Identity API

# Identity API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Basket.API/appsettings.json](src/Basket.API/appsettings.json)
- [src/ClientApp/Services/Identity/IdentityMockService.cs](src/ClientApp/Services/Identity/IdentityMockService.cs)
- [src/ClientApp/Services/Order/OrderMockService.cs](src/ClientApp/Services/Order/OrderMockService.cs)
- [src/Identity.API/Configuration/Config.cs](src/Identity.API/Configuration/Config.cs)
- [src/Identity.API/Identity.API.csproj](src/Identity.API/Identity.API.csproj)
- [src/Identity.API/UsersSeed.cs](src/Identity.API/UsersSeed.cs)
- [src/Identity.API/Views/Shared/_Layout.cshtml](src/Identity.API/Views/Shared/_Layout.cshtml)
- [src/Identity.API/appsettings.json](src/Identity.API/appsettings.json)
- [src/Identity.API/wwwroot/css/site.css](src/Identity.API/wwwroot/css/site.css)
- [src/Ordering.API/Apis/OrdersApi.cs](src/Ordering.API/Apis/OrdersApi.cs)
- [src/Ordering.API/appsettings.json](src/Ordering.API/appsettings.json)
- [src/WebApp/Components/App.razor](src/WebApp/Components/App.razor)
- [src/WebApp/Components/Layout/CartMenu.razor](src/WebApp/Components/Layout/CartMenu.razor)
- [src/WebApp/Components/Layout/FooterBar.razor](src/WebApp/Components/Layout/FooterBar.razor)
- [src/WebApp/Components/Layout/HeaderBar.razor](src/WebApp/Components/Layout/HeaderBar.razor)
- [src/WebApp/Components/Layout/UserMenu.razor](src/WebApp/Components/Layout/UserMenu.razor)
- [src/WebhookClient/appsettings.json](src/WebhookClient/appsettings.json)
- [tests/Basket.UnitTests/Basket.UnitTests.csproj](tests/Basket.UnitTests/Basket.UnitTests.csproj)
- [tests/Ordering.UnitTests/Domain/BuyerAggregateTest.cs](tests/Ordering.UnitTests/Domain/BuyerAggregateTest.cs)
- [tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs](tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs)
- [tests/Ordering.UnitTests/Ordering.UnitTests.csproj](tests/Ordering.UnitTests/Ordering.UnitTests.csproj)

</details>



## Purpose and Scope

The Identity API is a dedicated microservice that provides centralized authentication and authorization services for the eShop application using Duende IdentityServer. It implements OAuth 2.0 and OpenID Connect protocols to secure access to all backend APIs and client applications.

This service acts as the OAuth 2.0 authorization server, issuing access tokens and handling user authentication for all clients (WebApp, webhooks client, and mobile BFF) and resource servers (Basket API, Ordering API, Webhooks API). It utilizes ASP.NET Core Identity for user management and Entity Framework Core for data persistence.

**Sources:** [src/Identity.API/Identity.API.csproj:9-14](), [src/eShop.AppHost/Program.cs:23-99](), [src/Identity.API/UsersSeed.cs:4-6]()

## Architecture Overview

The Identity API serves as the central authentication authority in the eShop microservices architecture, providing token-based security for all services and clients.

### System Integration

```mermaid
graph TB
    subgraph "Client Applications"
        WebApp["WebApp<br/>(Blazor Server)"]
        MobileApp["Mobile Apps<br/>(MAUI)"]
        HybridApp["Hybrid App<br/>(MAUI + Razor)"]
    end
    
    subgraph "Identity Service"
        IdentityAPI["Identity.API<br/>(Duende IdentityServer)"]
        IdentityDB[("identitydb<br/>(PostgreSQL)")]
        IdentityViews["MVC Views<br/>(Login/Consent UI)"]
    end
    
    subgraph "Backend APIs"
        CatalogAPI["Catalog.API"]
        BasketAPI["Basket.API"]
        OrderingAPI["Ordering.API"]
        WebhooksAPI["Webhooks.API"]
    end
    
    subgraph "Infrastructure"
        MobileBFF["Mobile BFF<br/>(YARP)"]
        AppHost["AppHost<br/>(.NET Aspire)"]
    end
    
    WebApp -->|"OAuth2/OIDC"| IdentityAPI
    MobileApp -->|"OAuth2/OIDC"| MobileBFF
    HybridApp -->|"OAuth2/OIDC"| MobileBFF
    MobileBFF -->|"OAuth2/OIDC"| IdentityAPI
    
    IdentityAPI --> IdentityDB
    IdentityAPI --> IdentityViews
    
    WebApp -->|"Bearer Token"| CatalogAPI
    WebApp -->|"Bearer Token"| BasketAPI
    WebApp -->|"Bearer Token"| OrderingAPI
    WebApp -->|"Bearer Token"| WebhooksAPI
    
    MobileBFF -->|"Bearer Token"| CatalogAPI
    MobileBFF -->|"Bearer Token"| BasketAPI
    MobileBFF -->|"Bearer Token"| OrderingAPI
    
    AppHost -.-> IdentityAPI
    AppHost -.-> IdentityDB
```

**Sources:** [src/Identity.API/Identity.API.csproj:1-57](), [src/Identity.API/appsettings.json:29-34]()

## Core Components

The Identity API is built on several key technologies that work together to provide comprehensive identity management.

### Identity API Implementation Structure

The following diagram maps natural language components to the specific code entities and data structures used in the Identity service.

```mermaid
graph TB
    subgraph "Code Entity Space"
        ApplicationUser["ApplicationUser<br/>(User Entity)"]
        ApplicationDbContext["ApplicationDbContext<br/>(EF Context)"]
        UsersSeed["UsersSeed<br/>(IDbSeeder)"]
        Config["Config.cs<br/>(IdentityServer Config)"]
    end
    
    subgraph "Data Storage (PostgreSQL)"
        AspNetUsers["AspNetUsers Table"]
        PersistedGrants["PersistedGrants Table"]
        Clients["Clients Table"]
    end
    
    subgraph "Logic Flow"
        SeedAsync["SeedAsync()"]
        FindByNameAsync["FindByNameAsync()"]
        CreateAsync["CreateAsync()"]
    end

    UsersSeed --> SeedAsync
    SeedAsync --> FindByNameAsync
    SeedAsync --> CreateAsync
    CreateAsync --> ApplicationUser
    ApplicationUser --> AspNetUsers
    ApplicationDbContext --> PersistedGrants
    Config --> Clients
```

**Sources:** [src/Identity.API/UsersSeed.cs:4-8](), [src/Identity.API/UsersSeed.cs:33-38](), [src/Identity.API/Identity.API.csproj:9-13]()

### Package Dependencies

| Package | Purpose |
|---------|---------|
| `Duende.IdentityServer` | Core IdentityServer functionality [src/Identity.API/Identity.API.csproj:12]() |
| `Duende.IdentityServer.AspNetIdentity` | Integration with ASP.NET Core Identity [src/Identity.API/Identity.API.csproj:9]() |
| `Duende.IdentityServer.EntityFramework` | Entity Framework data stores [src/Identity.API/Identity.API.csproj:10]() |
| `Microsoft.AspNetCore.Identity.EntityFrameworkCore` | ASP.NET Identity with EF Core [src/Identity.API/Identity.API.csproj:13]() |
| `Aspire.Npgsql.EntityFrameworkCore.PostgreSQL` | PostgreSQL integration via .NET Aspire [src/Identity.API/Identity.API.csproj:19]() |

## User Management and Seeding

The service uses a custom seeder to populate the database with default users for testing and development.

### Seeded Users

The `UsersSeed` class implements `IDbSeeder<ApplicationDbContext>` to create initial accounts if they do not exist.

| Username | Email | Role/Attributes |
|----------|-------|-----------------|
| `alice` | `AliceSmith@email.com` | Includes card info (XXXXXXXXXXXX1881), address (Redmond, WA) |
| `bob` | `BobSmith@email.com` | Includes card info (XXXXXXXXXXXX1881), address (Redmond, WA) |

**Key Functions:**
- `SeedAsync(ApplicationDbContext context)`: Main entry point for database seeding [src/Identity.API/UsersSeed.cs:6]().
- `userManager.CreateAsync(user, password)`: Persists new users using ASP.NET Core Identity [src/Identity.API/UsersSeed.cs:33]().

**Sources:** [src/Identity.API/UsersSeed.cs:4-96]()

## User Interface Components

The Identity API provides a complete MVC-based user interface for authentication workflows.

### View Structure

```mermaid
graph TB
    subgraph "Identity UI (MVC)"
        Login["Login.cshtml"]
        Logout["Logout.cshtml"]
        Consent["Consent/Index.cshtml"]
        Device["Device/UserCodeCapture.cshtml"]
        Layout["Shared/_Layout.cshtml"]
    end
    
    subgraph "Resources"
        CSS["site.css"]
        Banner["banner.png"]
        Logo["logo-header.svg"]
    end
    
    Login --> Layout
    Logout --> Layout
    Consent --> Layout
    Layout --> CSS
    Layout --> Banner
    Layout --> Logo
```

**Sources:** [src/Identity.API/Identity.API.csproj:24-42](), [src/Identity.API/Views/Shared/_Layout.cshtml:16-28]()

## Aspire Orchestration

The Identity API is orchestrated by the `eShop.AppHost` using .NET Aspire, which manages its configuration, dependencies, and client callback URLs.

### Client Callback URL Configuration

The Identity API requires callback URLs for all OAuth 2.0 clients. The AppHost provides these through environment variables to handle the cyclic dependency where the Identity server must know the client's URL, and the client must know the Identity server's URL.

| Environment Variable | Purpose |
|---------------------|---------|
| `BasketApiClient` | API resource server callback [src/eShop.AppHost/Program.cs:95]() |
| `OrderingApiClient` | API resource server callback [src/eShop.AppHost/Program.cs:96]() |
| `WebhooksApiClient` | API resource server callback [src/eShop.AppHost/Program.cs:97]() |
| `WebAppClient` | Web client redirect URI [src/eShop.AppHost/Program.cs:99]() |

**Sources:** [src/eShop.AppHost/Program.cs:23-99]()

## Development Configuration

### Signing Key Management

For development environments, the Identity API uses a temporary signing key stored in `tempkey.jwk`. This file is included in the build output but should never be used in production environments.

**Sources:** [src/Identity.API/Identity.API.csproj:49-51]()

### Shared Extensions

The Identity API integrates common functionality through linked source files:

| Extension | Purpose |
|-----------|---------|
| `MigrateDbContextExtensions.cs` | Database migration and seeding utilities [src/Identity.API/Identity.API.csproj:54]() |
| `ActivityExtensions.cs` | OpenTelemetry activity helpers for observability [src/Identity.API/Identity.API.csproj:55]() |

## Service Integration and Token Propagation

### Client-Side Identity Service

Clients like the MAUI application use abstractions to interact with the Identity API. In testing or mock scenarios, an `IdentityMockService` is used to simulate authentication.

- `SignInAsync()`: Simulates user login [src/ClientApp/Services/Identity/IdentityMockService.cs:9]().
- `GetAuthTokenAsync()`: Returns a mock GUID as a bearer token [src/ClientApp/Services/Identity/IdentityMockService.cs:49]().
- `GetUserInfoAsync()`: Returns a hardcoded `UserInfo` object with mock address and credit card data [src/ClientApp/Services/Identity/IdentityMockService.cs:21-47]().

### Resource Server Authorization

Backend services like the Ordering API validate tokens issued by the Identity API. The audience and scopes are defined in the configuration.

- **Audience**: `orders` [src/Ordering.API/appsettings.json:30]()
- **Scopes**: `orders` ("Ordering API") [src/Ordering.API/appsettings.json:32]()

The `OrdersApi` retrieves the user identity from the claims-based identity service:
- `services.IdentityService.GetUserIdentity()`: Extracts the sub (Subject) claim from the incoming token to filter orders by user [src/Ordering.API/Apis/OrdersApi.cs:95]().

**Sources:** [src/Ordering.API/Apis/OrdersApi.cs:93-98](), [src/Ordering.API/appsettings.json:29-34]()

---

# Page: Webhooks API

# Webhooks API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [nuget.config](nuget.config)
- [src/Basket.API/Extensions/Extensions.cs](src/Basket.API/Extensions/Extensions.cs)
- [src/Catalog.API/appsettings.json](src/Catalog.API/appsettings.json)
- [src/WebApp/Components/Chatbot/ChatState.cs](src/WebApp/Components/Chatbot/ChatState.cs)
- [src/WebApp/Components/Chatbot/Chatbot.razor](src/WebApp/Components/Chatbot/Chatbot.razor)
- [src/WebApp/appsettings.json](src/WebApp/appsettings.json)
- [src/Webhooks.API/Extensions/Extensions.cs](src/Webhooks.API/Extensions/Extensions.cs)
- [src/Webhooks.API/IntegrationEvents/OrderStatusChangedToPaidIntegrationEvent.cs](src/Webhooks.API/IntegrationEvents/OrderStatusChangedToPaidIntegrationEvent.cs)
- [src/Webhooks.API/IntegrationEvents/OrderStatusChangedToShippedIntegrationEvent.cs](src/Webhooks.API/IntegrationEvents/OrderStatusChangedToShippedIntegrationEvent.cs)
- [src/Webhooks.API/IntegrationEvents/ProductPriceChangedIntegrationEvent.cs](src/Webhooks.API/IntegrationEvents/ProductPriceChangedIntegrationEvent.cs)
- [src/eShop.ServiceDefaults/Extensions.cs](src/eShop.ServiceDefaults/Extensions.cs)
- [src/eShop.ServiceDefaults/HttpClientExtensions.cs](src/eShop.ServiceDefaults/HttpClientExtensions.cs)

</details>



## Purpose and Scope

The Webhooks API is a microservice responsible for managing webhook subscriptions and delivering event notifications to external systems. It listens for integration events from the eShop event bus and sends HTTP callbacks to registered webhook endpoints when subscribed events occur.

This document covers the Webhooks API's architecture, event subscriptions, data storage, and core services. For information about the event bus infrastructure and integration event patterns, see [Event Bus & Messaging](#5.1). For authentication mechanisms, see [Authentication & Authorization](#5.3).

---

## Service Architecture

The Webhooks API operates as a lightweight notification gateway that bridges the internal event bus with external webhook consumers. It provides REST endpoints for managing webhook subscriptions and background processing for event delivery.

### System Dependencies

```mermaid
graph TB
    subgraph "Webhooks.API"
        WebhooksAPI["Webhooks.API<br/>ASP.NET Core"]
        WebhooksRetriever["WebhooksRetriever<br/>Subscription Management"]
        WebhooksSender["WebhooksSender<br/>HTTP Delivery"]
        GrantUrlTester["GrantUrlTesterService<br/>URL Validation"]
        EventHandlers["Integration Event Handlers"]
    end
    
    subgraph "Infrastructure"
        PostgreSQL[("webhooksdb<br/>PostgreSQL")]
        RabbitMQ["eventbus<br/>RabbitMQ"]
        ServiceDefaults["eShop.ServiceDefaults"]
    end
    
    subgraph "Integration Events"
        ProductPriceChanged["ProductPriceChangedIntegrationEvent"]
        OrderShipped["OrderStatusChangedToShippedIntegrationEvent"]
        OrderPaid["OrderStatusChangedToPaidIntegrationEvent"]
    end
    
    subgraph "External Systems"
        WebhookConsumer["External Webhook Endpoints"]
    end
    
    WebhooksAPI -->|"uses"| WebhooksRetriever
    WebhooksAPI -->|"uses"| WebhooksSender
    WebhooksAPI -->|"uses"| GrantUrlTester
    WebhooksAPI -->|"uses"| EventHandlers
    
    WebhooksRetriever -->|"queries"| PostgreSQL
    WebhooksSender -->|"HTTP POST"| WebhookConsumer
    GrantUrlTester -->|"validates"| WebhookConsumer
    
    EventHandlers -->|"subscribes via"| RabbitMQ
    
    RabbitMQ -->|"publishes"| ProductPriceChanged
    RabbitMQ -->|"publishes"| OrderShipped
    RabbitMQ -->|"publishes"| OrderPaid
    
    ProductPriceChanged -->|"triggers"| EventHandlers
    OrderShipped -->|"triggers"| EventHandlers
    OrderPaid -->|"triggers"| EventHandlers
    
    EventHandlers -->|"retrieves subscriptions"| WebhooksRetriever
    EventHandlers -->|"sends notifications"| WebhooksSender
    
    WebhooksAPI -.->|"uses"| ServiceDefaults
    WebhooksAPI -->|"stores in"| PostgreSQL
```

**Sources:** [src/Webhooks.API/Extensions/Extensions.cs:1-25]()

---

## Service Configuration

The Webhooks API registers its services through the `AddApplicationServices` extension method, which configures all necessary dependencies for webhook management and event processing.

### Service Registration

| Service Interface | Implementation | Purpose |
|------------------|----------------|---------|
| `IGrantUrlTesterService` | `GrantUrlTesterService` | Validates webhook URLs before subscription [src/Webhooks.API/Extensions/Extensions.cs:14]() |
| `IWebhooksRetriever` | `WebhooksRetriever` | Queries webhook subscriptions from database [src/Webhooks.API/Extensions/Extensions.cs:15]() |
| `IWebhooksSender` | `IWebhooksSender` | Sends HTTP POST requests to webhook endpoints [src/Webhooks.API/Extensions/Extensions.cs:16]() |

### Infrastructure Configuration

```mermaid
graph LR
    subgraph "Configuration Flow"
        Builder["IHostApplicationBuilder"]
        Auth["AddDefaultAuthentication"]
        EventBus["AddRabbitMqEventBus"]
        Database["AddNpgsqlDbContext"]
        Migration["AddMigration"]
        Services["Service Registration"]
    end
    
    Builder -->|"1"| Auth
    Auth -->|"2"| EventBus
    EventBus -->|"3"| Database
    Database -->|"4"| Migration
    Migration -->|"5"| Services
    
    EventBus -->|"configures"| Subscriptions["Event Subscriptions"]
    Database -->|"configures"| Context["WebhooksContext"]
```

The configuration follows this sequence:

1. **Authentication**: OAuth2/OIDC integration via `AddDefaultAuthentication()` [src/Webhooks.API/Extensions/Extensions.cs:5]()
2. **Event Bus**: RabbitMQ connection with subscription registration [src/Webhooks.API/Extensions/Extensions.cs:7-8]()
3. **Database**: PostgreSQL context for webhook storage named `webhooksdb` [src/Webhooks.API/Extensions/Extensions.cs:10]()
4. **Migrations**: Automatic database schema management [src/Webhooks.API/Extensions/Extensions.cs:12]()
5. **Services**: Core webhook processing services [src/Webhooks.API/Extensions/Extensions.cs:14-16]()

**Sources:** [src/Webhooks.API/Extensions/Extensions.cs:1-17]()

---

## Data Storage

### WebhooksContext

The `WebhooksContext` is an Entity Framework Core DbContext that manages webhook subscription data in PostgreSQL. The database connection is configured with the connection string name `"webhooksdb"`.

```mermaid
erDiagram
    "WebhooksContext" ||--o{ "WebhookSubscription" : manages
    "WebhookSubscription" {
        guid Id PK
        string Url
        string EventType
        string Token
        datetime CreatedDate
        string UserId
    }
```

The database schema stores:
- **Webhook subscriptions**: URLs, event types, authentication tokens, and subscriber information.
- **Migration logic**: Managed via `builder.Services.AddMigration<WebhooksContext>()` [src/Webhooks.API/Extensions/Extensions.cs:12]().

**Sources:** [src/Webhooks.API/Extensions/Extensions.cs:10-12]()

---

## Integration Event Subscriptions

The Webhooks API subscribes to three integration events from the RabbitMQ event bus. When these events are published by other microservices, the Webhooks API receives them and notifies all registered webhook endpoints.

### Event Subscription Flow

```mermaid
sequenceDiagram
    participant Catalog as Catalog.API
    participant Ordering as Ordering.API
    participant EventBus as RabbitMQ
    participant Webhooks as Webhooks.API
    participant Retriever as WebhooksRetriever
    participant Sender as WebhooksSender
    participant External as External Webhook

    Note over Catalog,Ordering: Events Published
    Catalog->>EventBus: ProductPriceChangedIntegrationEvent
    Ordering->>EventBus: OrderStatusChangedToShippedIntegrationEvent
    Ordering->>EventBus: OrderStatusChangedToPaidIntegrationEvent
    
    EventBus->>Webhooks: Deliver Event
    Webhooks->>Retriever: GetSubscriptions(eventType)
    Retriever-->>Webhooks: List of Webhooks
    
    loop For each subscription
        Webhooks->>Sender: SendWebhookNotification(webhook, eventData)
        Sender->>External: HTTP POST with event payload
        External-->>Sender: HTTP Response
        Sender-->>Webhooks: Delivery Result
    end
```

### Subscribed Events

| Event Type | Source Service | Handler Class | Trigger Condition |
|-----------|---------------|---------------|-------------------|
| `ProductPriceChangedIntegrationEvent` | Catalog.API | `ProductPriceChangedIntegrationEventHandler` | Product price updated in catalog [src/Webhooks.API/IntegrationEvents/ProductPriceChangedIntegrationEvent.cs:3]() |
| `OrderStatusChangedToShippedIntegrationEvent` | Ordering.API | `OrderStatusChangedToShippedIntegrationEventHandler` | Order marked as shipped [src/Webhooks.API/IntegrationEvents/OrderStatusChangedToShippedIntegrationEvent.cs:3]() |
| `OrderStatusChangedToPaidIntegrationEvent` | Ordering.API | `OrderStatusChangedToPaidIntegrationEventHandler` | Order payment confirmed [src/Webhooks.API/IntegrationEvents/OrderStatusChangedToPaidIntegrationEvent.cs:3]() |

Each event subscription is registered in the `AddEventBusSubscriptions` method [src/Webhooks.API/Extensions/Extensions.cs:19-24](), mapping integration events to their respective handler classes.

**Sources:** [src/Webhooks.API/Extensions/Extensions.cs:19-24](), [src/Webhooks.API/IntegrationEvents/ProductPriceChangedIntegrationEvent.cs:3](), [src/Webhooks.API/IntegrationEvents/OrderStatusChangedToShippedIntegrationEvent.cs:3](), [src/Webhooks.API/IntegrationEvents/OrderStatusChangedToPaidIntegrationEvent.cs:3]()

---

## Core Services

### IGrantUrlTesterService

The `GrantUrlTesterService` validates webhook URLs before allowing subscription creation. This service ensures the webhook endpoint is accessible and confirms the endpoint accepts eShop webhook payloads.

### IWebhooksRetriever

The `WebhooksRetriever` service manages webhook subscription queries from the database, returning all webhooks subscribed to a specific event or user.

### IWebhooksSender

The `WebhooksSender` service handles HTTP delivery of webhook notifications, performing HTTP POST delivery and including subscriber tokens in requests.

**Sources:** [src/Webhooks.API/Extensions/Extensions.cs:14-16]()

---

## Authentication and Authorization

The Webhooks API implements authentication through the `AddDefaultAuthentication()` extension method [src/Webhooks.API/Extensions/Extensions.cs:5](), which integrates with the Identity.API service for OAuth2/OIDC token validation.

### Authentication Configuration

```mermaid
graph LR
    Client["API Client"]
    IdentityAPI["Identity.API<br/>Token Issuer"]
    WebhooksAPI["Webhooks.API"]
    
    Client -->|"1. Authenticate"| IdentityAPI
    IdentityAPI -->|"2. JWT Access Token"| Client
    Client -->|"3. Authorization: Bearer token"| WebhooksAPI
    WebhooksAPI -->|"4. Validate token"| IdentityAPI
    IdentityAPI -->|"5. Token valid"| WebhooksAPI
    WebhooksAPI -->|"6. Process request"| WebhooksAPI
```

**Sources:** [src/Webhooks.API/Extensions/Extensions.cs:5]()

---

## Integration with Service Defaults

The Webhooks API leverages the shared `eShop.ServiceDefaults` library for cross-cutting concerns:

### Inherited Capabilities

| Feature | Description |
|---------|-------------|
| **OpenTelemetry** | Distributed tracing and metrics for monitoring [src/eShop.ServiceDefaults/Extensions.cs:50-83]() |
| **Health Checks** | `/health` and `/alive` endpoints for container orchestration [src/eShop.ServiceDefaults/Extensions.cs:99-105]() |
| **HTTP Resilience** | Polly-based retry policies for outbound calls [src/eShop.ServiceDefaults/Extensions.cs:22-29]() |
| **Service Discovery** | Automatic discovery of infrastructure resources [src/eShop.ServiceDefaults/Extensions.cs:20]() |

**Sources:** [src/Webhooks.API/Extensions/Extensions.cs:1-25](), [src/eShop.ServiceDefaults/Extensions.cs:16-48]()

---

## Observability

The Webhooks API automatically exports telemetry data through OpenTelemetry, providing visibility into event consumption and HTTP delivery. It includes a specific meter for AI-related experiments if applicable [src/eShop.ServiceDefaults/Extensions.cs:64]().

**Sources:** [src/eShop.ServiceDefaults/Extensions.cs:50-97]()

---

# Page: Mobile BFF (Backend for Frontend)

# Mobile BFF (Backend for Frontend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Directory.Build.props](Directory.Build.props)
- [src/Catalog.API/Catalog.API.csproj](src/Catalog.API/Catalog.API.csproj)
- [src/Catalog.API/Extensions/Extensions.cs](src/Catalog.API/Extensions/Extensions.cs)
- [src/Catalog.API/Services/CatalogAI.cs](src/Catalog.API/Services/CatalogAI.cs)
- [src/WebApp/Extensions/Extensions.cs](src/WebApp/Extensions/Extensions.cs)
- [src/WebApp/WebApp.csproj](src/WebApp/WebApp.csproj)
- [src/eShop.AppHost/Extensions.cs](src/eShop.AppHost/Extensions.cs)
- [src/eShop.AppHost/Program.cs](src/eShop.AppHost/Program.cs)
- [src/eShop.AppHost/eShop.AppHost.csproj](src/eShop.AppHost/eShop.AppHost.csproj)
- [tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj](tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj)
- [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj](tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj)

</details>



## Purpose and Scope

The Mobile BFF (Backend for Frontend) is a reverse proxy service that aggregates and routes requests from mobile clients to backend microservices. It uses YARP (Yet Another Reverse Proxy) to provide a unified API gateway specifically tailored for mobile applications, handling path transformations, API versioning, and service routing without requiring mobile clients to know about the internal microservices architecture.

For information about the backend microservices that the Mobile BFF routes to, see [Catalog API](#3.2), [Ordering API](#3.4), and [Identity API](#3.5). For information about mobile client applications that consume this BFF, see [Hybrid Application (MAUI + Blazor)](#4.3) and [Mobile Client Application (MAUI)](#4.2).

## Architecture Overview

The Mobile BFF acts as a single entry point for mobile clients, abstracting away the complexity of multiple backend services. It is configured and orchestrated by .NET Aspire in the `AppHost` project.

**Mobile BFF Architecture**

```mermaid
graph TB
    subgraph "Mobile Clients"
        HybridApp["HybridApp<br/>(MAUI + Blazor)"]
        ClientApp["ClientApp<br/>(.NET MAUI)"]
    end
    
    subgraph "Aspire AppHost"
        AppHost["eShop.AppHost<br/>Program.cs"]
        Extensions["Extensions.cs<br/>ConfigureMobileBffRoutes()"]
    end
    
    subgraph "Mobile BFF"
        YarpProxy["YARP Reverse Proxy<br/>'mobile-bff'"]
        Routes["Route Configuration<br/>Catalog, Ordering, Identity"]
        Transforms["Path Transformations<br/>Prefix Removal"]
    end
    
    subgraph "Backend Services"
        CatalogAPI["catalog-api<br/>Catalog.API"]
        OrderingAPI["ordering-api<br/>Ordering.API"]
        IdentityAPI["identity-api<br/>Identity.API"]
    end
    
    HybridApp -->|HTTP/REST| YarpProxy
    ClientApp -->|HTTP/REST| YarpProxy
    
    AppHost -->|configures| YarpProxy
    Extensions -->|defines routes| Routes
    
    YarpProxy -->|uses| Routes
    YarpProxy -->|applies| Transforms
    
    Routes -->|/catalog-api/*| CatalogAPI
    Routes -->|/api/orders/*| OrderingAPI
    Routes -->|/identity/*| IdentityAPI
    
    Transforms -->|removes /catalog-api| CatalogAPI
    Transforms -->|removes /identity| IdentityAPI
```

Sources: [src/eShop.AppHost/Program.cs:60-62](), [src/eShop.AppHost/Extensions.cs:185-250]()

## YARP Configuration in AppHost

The Mobile BFF is added to the Aspire application model using the `AddYarp` extension method. It is configured with external HTTP endpoints to make it accessible outside the orchestrated environment.

**AppHost Registration**

The Mobile BFF is registered in [src/eShop.AppHost/Program.cs:60-62]():

```csharp
// Reverse proxies
builder.AddYarp("mobile-bff")
    .WithExternalHttpEndpoints()
    .ConfigureMobileBffRoutes(catalogApi, orderingApi, identityApi);
```

The `AddYarp` method creates a `YarpResource` named `"mobile-bff"` that can be discovered by clients. The `WithExternalHttpEndpoints()` method ensures the proxy is accessible from outside the local development environment. The `ConfigureMobileBffRoutes` extension method applies the specific route configuration.

**Package Dependencies**

The AppHost project includes the YARP hosting package [src/eShop.AppHost/eShop.AppHost.csproj:16]():

```xml
<PackageReference Include="Aspire.Hosting.Yarp" />
```

Sources: [src/eShop.AppHost/Program.cs:60-62](), [src/eShop.AppHost/eShop.AppHost.csproj:16]()

## Route Configuration

The route configuration is implemented in the `ConfigureMobileBffRoutes` extension method in `eShop.AppHost.Extensions`, which defines how incoming requests are mapped to backend services.

**ConfigureMobileBffRoutes Extension Method**

```mermaid
graph LR
    subgraph "Route Configuration Method"
        Method["Extensions.ConfigureMobileBffRoutes()"]
        Clusters["YarpResource.AddCluster()"]
        Routes["YarpResource.AddRoute()"]
        QueryParams["WithMatchRouteQueryParameter()"]
        PathTransforms["WithTransformPathRemovePrefix()"]
    end
    
    subgraph "Backend Service References"
        CatalogRef["catalogApi<br/>IResourceBuilder&lt;ProjectResource&gt;"]
        OrderingRef["orderingApi<br/>IResourceBuilder&lt;ProjectResource&gt;"]
        IdentityRef["identityApi<br/>IResourceBuilder&lt;ProjectResource&gt;"]
    end
    
    Method --> Clusters
    Clusters --> Routes
    Routes --> QueryParams
    Routes --> PathTransforms
    
    CatalogRef --> Clusters
    OrderingRef --> Clusters
    IdentityRef --> Clusters
```

The method signature is defined at [src/eShop.AppHost/Extensions.cs:185-189]():

```csharp
public static IResourceBuilder<YarpResource> ConfigureMobileBffRoutes(
    this IResourceBuilder<YarpResource> builder,
    IResourceBuilder<ProjectResource> catalogApi,
    IResourceBuilder<ProjectResource> orderingApi,
    IResourceBuilder<ProjectResource> identityApi)
```

Sources: [src/eShop.AppHost/Extensions.cs:185-189]()

## Catalog API Routes

The Mobile BFF defines multiple routes for the Catalog API, each handling different catalog operations with appropriate path transformations and API version constraints.

**Catalog Routes Configuration**

| Route Pattern | API Versions | Transformation | Purpose |
|--------------|--------------|----------------|---------|
| `/catalog-api/api/catalog/items` | 1.0, 1, 2.0 | Remove `/catalog-api` | List catalog items |
| `/catalog-api/api/catalog/items/by` | 1.0, 1, 2.0 | Remove `/catalog-api` | Get items by IDs |
| `/catalog-api/api/catalog/items/{id}` | 1.0, 1, 2.0 | Remove `/catalog-api` | Get item by ID |
| `/catalog-api/api/catalog/items/by/{name}` | 1.0, 1 | Remove `/catalog-api` | Get items by name (v1 only) |
| `/catalog-api/api/catalog/items/withsemanticrelevance/{text}` | 1.0, 1 | Remove `/catalog-api` | Semantic search (v1, path param) |
| `/catalog-api/api/catalog/items/withsemanticrelevance` | 2.0 | Remove `/catalog-api` | Semantic search (v2, query param) |
| `/catalog-api/api/catalog/catalogTypes` | 1.0, 1, 2.0 | Remove `/catalog-api` | Get catalog types |
| `/catalog-api/api/catalog/catalogBrands` | 1.0, 1, 2.0 | Remove `/catalog-api` | Get catalog brands |
| `/catalog-api/api/catalog/items/{id}/pic` | 1.0, 1, 2.0 | Remove `/catalog-api` | Get product image |
| `/api/catalog/{*any}` | 1.0, 1, 2.0 | None | Catch-all for catalog routes |

**Route Configuration Details**

Example route configuration for catalog items [src/eShop.AppHost/Extensions.cs:194-196]():

```csharp
yarp.AddRoute("/catalog-api/api/catalog/items", catalogCluster)
    .WithMatchRouteQueryParameter([new() { Name = "api-version", Values = ["1.0", "1", "2.0"], Mode = QueryParameterMatchMode.Exact }])
    .WithTransformPathRemovePrefix("/catalog-api");
```

The catalog cluster is created from the `catalogApi` project reference [src/eShop.AppHost/Extensions.cs:192]():

```csharp
var catalogCluster = yarp.AddCluster(catalogApi);
```

**Request Flow Example**

```mermaid
sequenceDiagram
    participant Client as "Mobile Client"
    participant BFF as "mobile-bff<br/>(YARP)"
    participant Catalog as "catalog-api"
    
    Client->>BFF: GET /catalog-api/api/catalog/items?api-version=2.0
    Note over BFF: Match route pattern<br/>Check api-version parameter
    Note over BFF: Remove /catalog-api prefix
    BFF->>Catalog: GET /api/catalog/items?api-version=2.0
    Catalog-->>BFF: 200 OK + Catalog Items
    BFF-->>Client: 200 OK + Catalog Items
```

Sources: [src/eShop.AppHost/Extensions.cs:192-240]()

## Ordering and Identity Routes

In addition to Catalog routes, the Mobile BFF configures routes for the Ordering API and Identity API with simpler patterns.

**Ordering API Routes**

The Ordering routes use a catch-all pattern [src/eShop.AppHost/Extensions.cs:242-244]():

```csharp
// Ordering routes
yarp.AddRoute("/api/orders/{*any}", orderingApi.GetEndpoint("http"))
    .WithMatchRouteQueryParameter([new() { Name = "api-version", Values = ["1.0", "1"], Mode = QueryParameterMatchMode.Exact }]);
```

This route matches any path under `/api/orders/` and forwards it directly to the `ordering-api` service without path transformation. Only API version 1.0 is supported.

**Identity API Routes**

The Identity routes also use a catch-all pattern with path transformation [src/eShop.AppHost/Extensions.cs:246-248]():

```csharp
// Identity routes
yarp.AddRoute("/identity/{*any}", identityApi.GetEndpoint("http"))
    .WithTransformPathRemovePrefix("/identity");
```

This route matches any path under `/identity/` and removes the `/identity` prefix before forwarding to the `identity-api` service. This allows mobile clients to call identity endpoints through the BFF.

**Complete Route Mapping**

```mermaid
graph TB
    subgraph "Mobile BFF Routes"
        CatalogRoute["/catalog-api/*"]
        OrderRoute["/api/orders/*"]
        IdentityRoute["/identity/*"]
    end
    
    subgraph "Path Transformations"
        CatalogTransform["Remove /catalog-api"]
        OrderTransform["No transformation"]
        IdentityTransform["Remove /identity"]
    end
    
    subgraph "Backend Services"
        CatalogAPI["catalog-api<br/>/api/catalog/*"]
        OrderingAPI["ordering-api<br/>/api/orders/*"]
        IdentityAPI["identity-api<br/>/*"]
    end
    
    CatalogRoute --> CatalogTransform
    OrderRoute --> OrderTransform
    IdentityRoute --> IdentityTransform
    
    CatalogTransform --> CatalogAPI
    OrderTransform --> OrderingAPI
    IdentityTransform --> IdentityAPI
```

Sources: [src/eShop.AppHost/Extensions.cs:242-248]()

## API Version Support

The Mobile BFF enforces API versioning through query parameter matching. All routes require an `api-version` query parameter with specific allowed values.

**API Version Configuration**

The version matching is configured using `WithMatchRouteQueryParameter` [src/eShop.AppHost/Extensions.cs:195]():

```csharp
.WithMatchRouteQueryParameter([new() { Name = "api-version", Values = ["1.0", "1", "2.0"], Mode = QueryParameterMatchMode.Exact }])
```

**Supported Versions by API**

| API | Supported Versions | Notes |
|-----|-------------------|-------|
| Catalog API | 1.0, 1, 2.0 | Most routes support all versions |
| Catalog API (legacy) | 1.0, 1 | Some v1-only routes for backward compatibility |
| Ordering API | 1.0, 1 | Only v1 supported |
| Identity API | Not versioned | No version parameter required in BFF config |

**Version Matching Behavior**

The `QueryParameterMatchMode.Exact` setting means:
- The request must include the `api-version` query parameter.
- The value must exactly match one of the allowed values.
- Requests without the parameter or with unsupported values are not matched to the route.

Sources: [src/eShop.AppHost/Extensions.cs:195-244]()

## Comparison with WebApp Direct Access

The Mobile BFF provides a different access pattern compared to the `WebApp`, which communicates directly with backend services using .NET Aspire service discovery.

**WebApp Direct Service Access**

The WebApp registers HTTP clients directly to backend services in its extension methods [src/WebApp/Extensions/Extensions.cs:31-40]():

```csharp
builder.Services.AddGrpcClient<Basket.BasketClient>(o => o.Address = new("http://basket-api"))
    .AddAuthToken();

builder.Services.AddHttpClient<CatalogService>(o => o.BaseAddress = new("https+http://catalog-api"))
    .AddApiVersion(2.0)
    .AddAuthToken();

builder.Services.AddHttpClient<OrderingService>(o => o.BaseAddress = new("https+http://ordering-api"))
    .AddApiVersion(1.0)
    .AddAuthToken();
```

The WebApp uses service discovery to resolve `"catalog-api"` and `"ordering-api"` addresses directly.

**Architecture Comparison**

```mermaid
graph TB
    subgraph "WebApp Pattern"
        WebApp["WebApp<br/>(Blazor Server)"]
        ServiceDiscovery1["Service Discovery"]
        CatalogDirect["catalog-api"]
        OrderingDirect["ordering-api"]
        
        WebApp -->|service name| ServiceDiscovery1
        ServiceDiscovery1 -->|resolved endpoint| CatalogDirect
        ServiceDiscovery1 -->|resolved endpoint| OrderingDirect
    end
    
    subgraph "Mobile BFF Pattern"
        MobileClient["Mobile Client<br/>(MAUI)"]
        MobileBFF["mobile-bff<br/>(YARP)"]
        ServiceDiscovery2["Service Discovery"]
        CatalogProxied["catalog-api"]
        OrderingProxied["ordering-api"]
        
        MobileClient -->|single endpoint| MobileBFF
        MobileBFF -->|service name| ServiceDiscovery2
        ServiceDiscovery2 -->|resolved endpoint| CatalogProxied
        ServiceDiscovery2 -->|resolved endpoint| OrderingProxied
    end
```

**Key Differences**

| Aspect | WebApp | Mobile BFF |
|--------|--------|-----------|
| Service Discovery | Client-side (via `HttpClient` + Service Discovery) | Server-side (via YARP in AppHost) |
| API Versioning | `AddApiVersion()` extension | `WithMatchRouteQueryParameter()` |
| Path Structure | Direct backend paths | Transformed paths (e.g., `/catalog-api` prefix) |
| Client Complexity | Higher (manages multiple service URLs) | Lower (single BFF URL) |

Sources: [src/WebApp/Extensions/Extensions.cs:31-40](), [src/eShop.AppHost/Extensions.cs:185-250]()

## Service Dependencies

The Mobile BFF depends on the YARP hosting package and service discovery capabilities provided by .NET Aspire.

**NuGet Package Dependencies**

From [src/eShop.AppHost/eShop.AppHost.csproj:11-18]():

```xml
<ItemGroup>
    <PackageReference Include="Aspire.Hosting.RabbitMQ" />
    <PackageReference Include="Aspire.Hosting.Redis" />
    <PackageReference Include="Aspire.Hosting.PostgreSQL" />
    <PackageReference Include="Aspire.Hosting.Azure.CognitiveServices" />
    <PackageReference Include="Aspire.Hosting.Yarp" />
</ItemGroup>
```

The `Aspire.Hosting.Yarp` package provides the `YarpResource` and configuration extensions.

**Runtime Dependencies**

The Mobile BFF leverages Aspire's service discovery to dynamically resolve the backend service endpoints at runtime, allowing the proxy to route requests to the correct instances without hardcoded URLs.

Sources: [src/eShop.AppHost/eShop.AppHost.csproj:11-18](), [src/eShop.AppHost/Extensions.cs:185-250]()

---

# Page: Background Workers

# Background Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/acr-build/queue-all.ps1](build/acr-build/queue-all.ps1)
- [build/multiarch-manifests/create-manifests.ps1](build/multiarch-manifests/create-manifests.ps1)
- [src/OrderProcessor/BackgroundTaskOptions.cs](src/OrderProcessor/BackgroundTaskOptions.cs)
- [src/OrderProcessor/Events/GracePeriodConfirmedIntegrationEvent.cs](src/OrderProcessor/Events/GracePeriodConfirmedIntegrationEvent.cs)
- [src/OrderProcessor/GlobalUsings.cs](src/OrderProcessor/GlobalUsings.cs)
- [src/OrderProcessor/OrderProcessor.csproj](src/OrderProcessor/OrderProcessor.csproj)
- [src/OrderProcessor/Program.cs](src/OrderProcessor/Program.cs)
- [src/OrderProcessor/Properties/launchSettings.json](src/OrderProcessor/Properties/launchSettings.json)
- [src/OrderProcessor/Services/GracePeriodManagerService.cs](src/OrderProcessor/Services/GracePeriodManagerService.cs)
- [src/Ordering.API/Application/DomainEventHandlers/ValidateOrAddBuyerAggregateWhenOrderStartedDomainEventHandler.cs](src/Ordering.API/Application/DomainEventHandlers/ValidateOrAddBuyerAggregateWhenOrderStartedDomainEventHandler.cs)
- [src/Ordering.API/Application/IntegrationEvents/Events/OrderStatusChangedToAwaitingValidationIntegrationEvent.cs](src/Ordering.API/Application/IntegrationEvents/Events/OrderStatusChangedToAwaitingValidationIntegrationEvent.cs)
- [src/Ordering.API/Application/IntegrationEvents/Events/OrderStatusChangedToCancelledIntegrationEvent.cs](src/Ordering.API/Application/IntegrationEvents/Events/OrderStatusChangedToCancelledIntegrationEvent.cs)
- [src/Ordering.API/Application/IntegrationEvents/Events/OrderStatusChangedToPaidIntegrationEvent.cs](src/Ordering.API/Application/IntegrationEvents/Events/OrderStatusChangedToPaidIntegrationEvent.cs)
- [src/Ordering.API/Application/IntegrationEvents/Events/OrderStatusChangedToShippedIntegrationEvent.cs](src/Ordering.API/Application/IntegrationEvents/Events/OrderStatusChangedToShippedIntegrationEvent.cs)
- [src/PaymentProcessor/PaymentProcessor.csproj](src/PaymentProcessor/PaymentProcessor.csproj)

</details>



## Purpose and Scope

This document describes the background worker services in the eShop application that handle asynchronous order and payment processing workflows. These services operate as long-running workers that consume integration events from RabbitMQ and perform business logic outside of the synchronous request/response cycle.

The eShop application utilizes background workers to manage order lifecycles—specifically the "grace period" before an order is processed—and to simulate external payment provider interactions.

For information about the event bus infrastructure and messaging patterns, see **5.1 Event Bus & Messaging**. For details about the order processing domain logic, see **3.4 Ordering API**.

## Overview

The eShop application includes two primary background worker services:

| Worker Service | Purpose | Key Components |
|---|---|---|
| **OrderProcessor** | Manages the order "Grace Period" by polling the database and publishing confirmation events. | `GracePeriodManagerService`, `GracePeriodConfirmedIntegrationEvent` |
| **PaymentProcessor** | Simulates payment processing for submitted orders. | `OrderPaymentSucceededIntegrationEvent`, `OrderPaymentFailedIntegrationEvent` |

Both workers are implemented as .NET hosted services that start automatically when the application launches and maintain persistent connections to the RabbitMQ event bus for asynchronous message consumption and publication.

**Sources:** [src/OrderProcessor/OrderProcessor.csproj:1-17](), [src/PaymentProcessor/PaymentProcessor.csproj:1-12](), [src/OrderProcessor/Services/GracePeriodManagerService.cs:8-12]()

## Worker Architecture

The following diagram illustrates how the background workers integrate with the Aspire orchestration and the RabbitMQ event bus.

```mermaid
graph TB
    subgraph "Worker Infrastructure"
        AppHost["eShop.AppHost<br/>.NET Aspire Orchestrator"]
        ServiceDefaults["eShop.ServiceDefaults<br/>Observability + Health Checks"]
        EventBusLib["EventBusRabbitMQ<br/>IHostedService Implementation"]
    end
    
    subgraph "Worker Services"
        OrderProc["OrderProcessor<br/>Worker Service"]
        PaymentProc["PaymentProcessor<br/>Worker Service"]
    end
    
    subgraph "Event Bus Infrastructure"
        RabbitMQ["RabbitMQ<br/>Exchange: eshop_event_bus"]
        Queue1["Queue: OrderProcessor"]
        Queue2["Queue: PaymentProcessor"]
    end
    
    subgraph "OrderProcessor Logic"
        GracePeriodService["GracePeriodManagerService<br/>BackgroundService"]
        DB[("PostgreSQL<br/>ordering.orders")]
    end
    
    AppHost -.->|"orchestrates"| OrderProc
    AppHost -.->|"orchestrates"| PaymentProc
    
    OrderProc -->|"references"| ServiceDefaults
    OrderProc -->|"references"| EventBusLib
    PaymentProc -->|"references"| ServiceDefaults
    PaymentProc -->|"references"| EventBusLib
    
    OrderProc -->|"runs"| GracePeriodService
    GracePeriodService -->|"polls"| DB
    GracePeriodService -->|"publishes"| RabbitMQ
    
    RabbitMQ -->|"delivers"| Queue1
    RabbitMQ -->|"delivers"| Queue2
```

**Sources:** [src/OrderProcessor/OrderProcessor.csproj:14-15](), [src/OrderProcessor/Services/GracePeriodManagerService.cs:8-13](), [src/OrderProcessor/Program.cs:1-10]()

## OrderProcessor Worker

The `OrderProcessor` is a specialized worker service responsible for identifying orders that have completed their "Grace Period" (a configurable window allowing users to cancel or modify orders before they are finalized).

### Project Structure

The OrderProcessor is implemented as a .NET Worker Service project using the `Microsoft.NET.Sdk.Worker` SDK [src/OrderProcessor/OrderProcessor.csproj:1](). It includes `Aspire.Npgsql` for direct database access to check order statuses [src/OrderProcessor/OrderProcessor.csproj:10]().

### GracePeriodManagerService

The core logic resides in `GracePeriodManagerService`, which inherits from `BackgroundService` [src/OrderProcessor/Services/GracePeriodManagerService.cs:8-12]().

**Workflow:**
1. **Execution Loop**: The service runs a continuous loop in `ExecuteAsync`, delayed by `CheckUpdateTime` seconds [src/OrderProcessor/Services/GracePeriodManagerService.cs:16-36]().
2. **Database Polling**: It queries the `ordering.orders` table for orders where `OrderStatus = 'Submitted'` and the elapsed time since `OrderDate` exceeds the `GracePeriodTime` [src/OrderProcessor/Services/GracePeriodManagerService.cs:63-85]().
3. **Event Publication**: For each identified order, it publishes a `GracePeriodConfirmedIntegrationEvent` to the event bus [src/OrderProcessor/Services/GracePeriodManagerService.cs:51-60]().

### Configuration Options

The worker uses `BackgroundTaskOptions` for its behavior:

| Option | Purpose | File Reference |
|---|---|---|
| `GracePeriodTime` | Minutes an order stays in 'Submitted' state before processing. | [src/OrderProcessor/BackgroundTaskOptions.cs:5]() |
| `CheckUpdateTime` | Frequency (seconds) the worker polls the database. | [src/OrderProcessor/BackgroundTaskOptions.cs:7]() |

**Sources:** [src/OrderProcessor/Services/GracePeriodManagerService.cs:18](), [src/OrderProcessor/Services/GracePeriodManagerService.cs:74](), [src/OrderProcessor/BackgroundTaskOptions.cs:1-9]()

## PaymentProcessor Worker

The `PaymentProcessor` is implemented using the `Microsoft.NET.Sdk.Web` SDK [src/PaymentProcessor/PaymentProcessor.csproj:1](). Its primary role is to listen for orders ready for payment and simulate the interaction with a payment gateway.

### Event Integration

While the `PaymentProcessor` code is minimal, it interacts with the system by consuming integration events from the `Ordering.API`.

| Event Type | Source | Resulting Action |
|---|---|---|
| `OrderStatusChangedToSubmittedIntegrationEvent` | `Ordering.API` | Triggers payment simulation. |
| `OrderPaymentSucceededIntegrationEvent` | `PaymentProcessor` | Published if simulation succeeds. |
| `OrderPaymentFailedIntegrationEvent` | `PaymentProcessor` | Published if simulation fails. |

**Sources:** [src/Ordering.API/Application/DomainEventHandlers/ValidateOrAddBuyerAggregateWhenOrderStartedDomainEventHandler.cs:50-51](), [src/PaymentProcessor/PaymentProcessor.csproj:9]()

## Event Data Flow

The following diagram maps the "Natural Language" flow of order transitions to the specific "Code Entities" (Integration Events) used by the background workers and Ordering API.

```mermaid
sequenceDiagram
    participant O_API as "Ordering.API"
    participant DB as "Postgres (ordering.orders)"
    participant OP as "OrderProcessor<br/>(GracePeriodManagerService)"
    participant EB as "EventBus<br/>(RabbitMQ)"
    participant PP as "PaymentProcessor"

    O_API->>DB: Insert Order (Status: Submitted)
    Note over OP: ExecuteAsync loop
    OP->>DB: SELECT Id WHERE Status='Submitted' AND Age > GracePeriod
    DB-->>OP: List of OrderIds
    OP->>EB: Publish GracePeriodConfirmedIntegrationEvent
    EB->>O_API: Consume GracePeriodConfirmedIntegrationEvent
    O_API->>EB: Publish OrderStatusChangedToAwaitingValidationIntegrationEvent
    Note over PP: Payment Simulation Logic
    PP->>EB: Publish OrderPaymentSucceededIntegrationEvent
    EB->>O_API: Consume OrderPaymentSucceededIntegrationEvent
    O_API->>EB: Publish OrderStatusChangedToPaidIntegrationEvent
```

**Sources:** [src/OrderProcessor/Services/GracePeriodManagerService.cs:33-60](), [src/OrderProcessor/Events/GracePeriodConfirmedIntegrationEvent.cs:5-12](), [src/Ordering.API/Application/IntegrationEvents/Events/OrderStatusChangedToPaidIntegrationEvent.cs:3-10](), [src/Ordering.API/Application/IntegrationEvents/Events/OrderStatusChangedToAwaitingValidationIntegrationEvent.cs:3-10]()

## Common Worker Infrastructure

### Service Defaults
Both workers utilize `builder.AddBasicServiceDefaults()` [src/OrderProcessor/Program.cs:3](). This ensures they have:
- **Health Checks**: Mapped to `/health` and `/alive` [src/OrderProcessor/Program.cs:8]().
- **OpenTelemetry**: Integrated tracing for database calls and event bus operations.

### Multi-Architecture Support
The background workers are included in the eShop's multi-architecture build scripts, ensuring they can be deployed as Linux or Windows containers [build/multiarch-manifests/create-manifests.ps1:15]().

**Sources:** [src/OrderProcessor/Program.cs:3-8](), [build/multiarch-manifests/create-manifests.ps1:15]()

---

# Page: Frontend Applications

# Frontend Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/pr-validation-maui.yml](.github/workflows/pr-validation-maui.yml)
- [.github/workflows/pr-validation.yml](.github/workflows/pr-validation.yml)
- [Directory.Packages.props](Directory.Packages.props)
- [src/ClientApp/ClientApp.csproj](src/ClientApp/ClientApp.csproj)
- [src/ClientApp/ViewModels/OrderDetailViewModel.cs](src/ClientApp/ViewModels/OrderDetailViewModel.cs)
- [src/HybridApp/Components/Routes.razor](src/HybridApp/Components/Routes.razor)
- [src/HybridApp/HybridApp.csproj](src/HybridApp/HybridApp.csproj)
- [src/WebApp/GlobalUsings.cs](src/WebApp/GlobalUsings.cs)
- [src/WebApp/Program.cs](src/WebApp/Program.cs)
- [src/eShop.AppHost/Properties/launchSettings.json](src/eShop.AppHost/Properties/launchSettings.json)
- [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj](tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj)

</details>



This document covers the client-side applications that provide user interfaces for the eShop reference application. The frontend applications include a Blazor Server web application, a .NET MAUI cross-platform mobile application, and a hybrid MAUI application that combines native controls with Razor components.

For information about the backend services that these applications consume, see [Backend Services](#3). For details about the API orchestration and service discovery, see [Application Host & Orchestration](#3.1).

## Frontend Application Architecture

The eShop reference application provides multiple frontend options to demonstrate different .NET UI technologies and deployment scenarios.

```mermaid
graph TB
    subgraph "Frontend Applications"
        WebApp["WebApp<br/>Blazor Server<br/>Interactive UI"]
        ClientApp["ClientApp<br/>.NET MAUI<br/>Cross-Platform Mobile"]
        HybridApp["HybridApp<br/>MAUI + Razor Components<br/>Hybrid Mobile"]
    end
    
    subgraph "Service Layer"
        MobileBFF["mobile-bff<br/>YARP Backend for Frontend"]
        CatalogAPI["catalog-api"]
        BasketAPI["basket-api"]
        OrderingAPI["ordering-api"]
        IdentityAPI["identity-api"]
    end
    
    subgraph "Infrastructure"
        AppHost["eShop.AppHost<br/>Aspire Orchestration"]
    end
    
    WebApp --> CatalogAPI
    WebApp --> BasketAPI
    WebApp --> OrderingAPI
    WebApp --> IdentityAPI
    
    ClientApp --> MobileBFF
    HybridApp --> MobileBFF
    
    MobileBFF --> CatalogAPI
    MobileBFF --> BasketAPI
    MobileBFF --> OrderingAPI
    MobileBFF --> IdentityAPI
    
    AppHost --> WebApp
    AppHost --> MobileBFF
    AppHost --> CatalogAPI
    AppHost --> BasketAPI
    AppHost --> OrderingAPI
    AppHost --> IdentityAPI
```

Sources: [src/WebApp/Program.cs:1-35](), [src/ClientApp/ClientApp.csproj:1-110](), [src/HybridApp/HybridApp.csproj:1-87](), [src/WebApp/Program.cs:32-32]()

## Technology Stack Overview

Each frontend application uses different .NET technologies optimized for their target platforms and scenarios, all managed via centralized package versions.

```mermaid
graph LR
    subgraph "WebApp Technology Stack"
        BlazorServer["Blazor Server"]
        RazorComponents["Razor Components"]
        AspNetCore["ASP.NET Core 10.0"]
    end
    
    subgraph "ClientApp Technology Stack"
        MAUI["MAUI net10.0"]
        CommunityToolkit["CommunityToolkit.Maui"]
        MVVM["CommunityToolkit.Mvvm"]
        GRPC["Grpc.Net.Client"]
        OIDC["IdentityModel.OidcClient"]
    end
    
    subgraph "HybridApp Technology Stack"
        MAUIHybrid["MAUI net10.0"]
        RazorSDK["Microsoft.NET.Sdk.Razor"]
        WebView["Microsoft.AspNetCore.Components.WebView.Maui"]
        WebAppComponents["WebAppComponents"]
    end
    
    subgraph "Shared Infrastructure"
        ServiceDefaults["eShop.ServiceDefaults"]
        CentralPkg["Directory.Packages.props"]
        Telemetry["OpenTelemetry"]
    end
    
    BlazorServer --> ServiceDefaults
    MAUI --> CentralPkg
    MAUIHybrid --> WebAppComponents
    WebAppComponents --> ServiceDefaults
```

Sources: [src/WebApp/Program.cs:1-35](), [src/ClientApp/ClientApp.csproj:63-78](), [src/HybridApp/HybridApp.csproj:65-71](), [Directory.Packages.props:1-12]()

## Web Application (Blazor Server)

The `WebApp` project provides the primary web interface using Blazor Server architecture with interactive server-side rendering. For details, see [Web Application](#4.1).

### Program Configuration

The web application startup is configured in [src/WebApp/Program.cs:1-35]():

| Configuration Step | Purpose |
|-------------------|---------|
| `builder.AddServiceDefaults()` | Adds shared service defaults including health checks and telemetry [src/WebApp/Program.cs:6-6]() |
| `AddRazorComponents().AddInteractiveServerComponents()` | Configures Blazor Server with interactive components [src/WebApp/Program.cs:8-8]() |
| `AddApplicationServices()` | Registers application-specific services [src/WebApp/Program.cs:10-10]() |
| `MapRazorComponents<App>().AddInteractiveServerRenderMode()` | Maps Razor components with server render mode [src/WebApp/Program.cs:30-30]() |
| `MapForwarder("/product-images/{id}", ...)` | Proxies product images from `catalog-api` [src/WebApp/Program.cs:32-32]() |

Sources: [src/WebApp/Program.cs:1-35](), [src/WebApp/GlobalUsings.cs:1-4]()

## Mobile Client Application (.NET MAUI)

The `ClientApp` project is a cross-platform mobile application built with .NET MAUI, targeting Android, iOS, macOS Catalyst, and Windows platforms. For details, see [Mobile Client Application (MAUI)](#4.2).

### Platform Support

The application targets multiple platforms as defined in [src/ClientApp/ClientApp.csproj:4-5]():

| Platform | Target Framework | Minimum Version |
|----------|------------------|-----------------|
| Android | `net10.0-android` | API 21.0 [src/ClientApp/ClientApp.csproj:37-37]() |
| iOS | `net10.0-ios` | 15.0 [src/ClientApp/ClientApp.csproj:35-35]() |
| macOS Catalyst | `net10.0-maccatalyst` | 15.0 [src/ClientApp/ClientApp.csproj:36-36]() |
| Windows | `net10.0-windows10.0.19041.0` | 10.0.17763.0 [src/ClientApp/ClientApp.csproj:38-38]() |

### Technology Dependencies

The mobile application uses several key packages for functionality:

- **MVVM**: `CommunityToolkit.Mvvm` [src/ClientApp/ClientApp.csproj:77-77]() for ViewModels like `OrderDetailViewModel`.
- **gRPC**: `Grpc.Net.Client` [src/ClientApp/ClientApp.csproj:65-65]() for communication with the Basket service.
- **Protobuf**: Generates gRPC clients from `basket.proto` [src/ClientApp/ClientApp.csproj:81-84]().

Sources: [src/ClientApp/ClientApp.csproj:1-110](), [src/ClientApp/ViewModels/OrderDetailViewModel.cs]()

## Hybrid Application (MAUI + Razor)

The `HybridApp` project combines .NET MAUI native capabilities with Razor components rendered in a WebView. For details, see [Hybrid Application (MAUI + Blazor)](#4.3).

### Hybrid Architecture

The hybrid application uses the Razor SDK and includes the `Microsoft.AspNetCore.Components.WebView.Maui` package [src/HybridApp/HybridApp.csproj:1-66](). It routes navigation through a Blazor `Router` that targets the `MauiProgram` assembly [src/HybridApp/Components/Routes.razor:1-12]().

### Component Sharing

The hybrid app references the shared `WebAppComponents` project [src/HybridApp/HybridApp.csproj:74-74](), allowing it to reuse UI logic and Razor components defined for the web application. For details, see [Shared UI Components](#4.4).

Sources: [src/HybridApp/HybridApp.csproj:1-87](), [src/HybridApp/Components/Routes.razor:1-12]()

## Testing Strategy

The frontend applications include comprehensive unit and end-to-end testing.

### Client Application Unit Tests

The `ClientApp.UnitTests` project [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:1-24]() provides:
- **Framework**: Uses `MSTest.Sdk` [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:1-1]().
- **MAUI Support**: Enabled via `<UseMaui>true</UseMaui>` [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:8-8]().
- **CI**: Validated on Windows runners via GitHub Actions [ .github/workflows/pr-validation-maui.yml:21-42]().

### End-to-End Testing

Playwright is used for E2E testing of the web interface [.github/workflows/playwright.yml:1-51]().
- **Browser**: Chromium [.github/workflows/playwright.yml:38-38]().
- **Security**: Installs .NET HTTPS Development Certificates for local trust [.github/workflows/playwright.yml:32-36]().

Sources: [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:1-24](), [.github/workflows/playwright.yml:1-51](), [.github/workflows/pr-validation-maui.yml:1-42]()

## Cross-Platform Considerations

### Dependency Management

The applications use `Directory.Packages.props` for centralized versioning of shared libraries like `Aspire` (13.2.0) and `Microsoft.Extensions` (10.4.0) [Directory.Packages.props:1-12](). Dependabot is configured to group these updates weekly [.github/dependabot.yml:1-62]().

### Resource Management

All frontend applications include platform-specific resources:
- **App Icons**: SVG-based with foreground overlays [src/ClientApp/ClientApp.csproj:47-47](), [src/HybridApp/HybridApp.csproj:49-49]().
- **Splash Screens**: Configured with specific background colors and base sizes [src/ClientApp/ClientApp.csproj:50-53](), [src/HybridApp/HybridApp.csproj:52-52]().

Sources: [Directory.Packages.props:1-98](), [.github/dependabot.yml:1-62](), [src/ClientApp/ClientApp.csproj:45-61](), [src/HybridApp/HybridApp.csproj:47-63]()

---

# Page: Web Application

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/pr-validation-maui.yml](.github/workflows/pr-validation-maui.yml)
- [.github/workflows/pr-validation.yml](.github/workflows/pr-validation.yml)
- [src/WebApp/Components/Layout/FooterBar.razor.css](src/WebApp/Components/Layout/FooterBar.razor.css)
- [src/WebApp/Components/Layout/HeaderBar.razor.css](src/WebApp/Components/Layout/HeaderBar.razor.css)
- [src/WebApp/Components/Pages/Cart/CartPage.razor](src/WebApp/Components/Pages/Cart/CartPage.razor)
- [src/WebApp/Components/Pages/Cart/CartPage.razor.css](src/WebApp/Components/Pages/Cart/CartPage.razor.css)
- [src/WebApp/Components/Pages/Catalog/Catalog.razor.css](src/WebApp/Components/Pages/Catalog/Catalog.razor.css)
- [src/WebApp/Components/Pages/Checkout/Checkout.razor](src/WebApp/Components/Pages/Checkout/Checkout.razor)
- [src/WebApp/Components/Pages/Checkout/Checkout.razor.css](src/WebApp/Components/Pages/Checkout/Checkout.razor.css)
- [src/WebApp/Components/Pages/Item/ItemPage.razor](src/WebApp/Components/Pages/Item/ItemPage.razor)
- [src/WebApp/Components/Pages/Item/ItemPage.razor.css](src/WebApp/Components/Pages/Item/ItemPage.razor.css)
- [src/WebApp/Components/Pages/User/Orders.razor.css](src/WebApp/Components/Pages/User/Orders.razor.css)
- [src/WebApp/GlobalUsings.cs](src/WebApp/GlobalUsings.cs)
- [src/WebApp/Program.cs](src/WebApp/Program.cs)
- [src/WebApp/Services/BasketCheckoutInfo.cs](src/WebApp/Services/BasketCheckoutInfo.cs)
- [src/WebApp/Services/BasketState.cs](src/WebApp/Services/BasketState.cs)
- [src/WebApp/Services/IBasketState.cs](src/WebApp/Services/IBasketState.cs)
- [src/WebApp/wwwroot/css/app.css](src/WebApp/wwwroot/css/app.css)
- [src/WebApp/wwwroot/fonts/open-sans-v36-latin-300.woff2](src/WebApp/wwwroot/fonts/open-sans-v36-latin-300.woff2)
- [src/WebApp/wwwroot/fonts/open-sans-v36-latin-300italic.woff2](src/WebApp/wwwroot/fonts/open-sans-v36-latin-300italic.woff2)
- [src/WebApp/wwwroot/fonts/open-sans-v36-latin-500.woff2](src/WebApp/wwwroot/fonts/open-sans-v36-latin-500.woff2)
- [src/WebApp/wwwroot/fonts/open-sans-v36-latin-500italic.woff2](src/WebApp/wwwroot/fonts/open-sans-v36-latin-500italic.woff2)
- [src/WebApp/wwwroot/fonts/open-sans-v36-latin-600.woff2](src/WebApp/wwwroot/fonts/open-sans-v36-latin-600.woff2)
- [src/WebApp/wwwroot/fonts/open-sans-v36-latin-600italic.woff2](src/WebApp/wwwroot/fonts/open-sans-v36-latin-600italic.woff2)
- [src/WebApp/wwwroot/fonts/open-sans-v36-latin-700.woff2](src/WebApp/wwwroot/fonts/open-sans-v36-latin-700.woff2)
- [src/WebApp/wwwroot/fonts/open-sans-v36-latin-700italic.woff2](src/WebApp/wwwroot/fonts/open-sans-v36-latin-700italic.woff2)
- [src/WebApp/wwwroot/fonts/open-sans-v36-latin-800.woff2](src/WebApp/wwwroot/fonts/open-sans-v36-latin-800.woff2)
- [src/WebApp/wwwroot/fonts/open-sans-v36-latin-800italic.woff2](src/WebApp/wwwroot/fonts/open-sans-v36-latin-800italic.woff2)
- [src/WebAppComponents/Catalog/CatalogListItem.razor](src/WebAppComponents/Catalog/CatalogListItem.razor)
- [src/WebAppComponents/Catalog/CatalogListItem.razor.css](src/WebAppComponents/Catalog/CatalogListItem.razor.css)
- [src/WebAppComponents/Catalog/CatalogSearch.razor](src/WebAppComponents/Catalog/CatalogSearch.razor)
- [src/WebAppComponents/Catalog/CatalogSearch.razor.css](src/WebAppComponents/Catalog/CatalogSearch.razor.css)
- [src/WebAppComponents/Services/ICatalogService.cs](src/WebAppComponents/Services/ICatalogService.cs)
- [src/eShop.AppHost/Properties/launchSettings.json](src/eShop.AppHost/Properties/launchSettings.json)

</details>



The Web Application is the primary user-facing frontend of the eShop reference implementation, built as a Blazor Server application that provides the complete e-commerce shopping experience. This application serves as the main web interface for browsing products, managing shopping carts, and completing orders.

For information about mobile client applications, see [Mobile Client Application (MAUI)](#4.2). For details about the hybrid application approach, see [Hybrid Application (MAUI + Blazor)](#4.3).

## Application Architecture

The Web Application follows a Blazor Server architecture with server-side rendering and real-time UI updates via SignalR. It integrates with multiple backend microservices to provide a cohesive shopping experience.

### Component to Backend Mapping

```mermaid
graph TD
    subgraph "WebApp (Blazor Server)"
        ProgramCS["Program.cs"]
        AppComponent["App.razor"]
        Pages["Razor Components"]
        BasketState["BasketState.cs"]
    end
    
    subgraph "Backend Services"
        CatalogAPI["catalog-api"]
        BasketAPI["basket-api"]
        OrderingAPI["ordering-api"]
        IdentityAPI["identity-api"]
    end
    
    ProgramCS --> AppComponent
    AppComponent --> Pages
    Pages --> BasketState
    
    BasketState -- "HTTP/gRPC" --> CatalogAPI
    BasketState -- "gRPC" --> BasketAPI
    BasketState -- "HTTP" --> OrderingAPI
    Pages -- "OIDC" --> IdentityAPI
    
    subgraph "Infrastructure"
        Forwarder["YARP Forwarder"]
    end
    
    ProgramCS --> Forwarder
    Forwarder -- "/product-images/{id}" --> CatalogAPI
```

Sources: [src/WebApp/Program.cs:1-35](), [src/WebApp/Services/BasketState.cs:9-13](), [src/WebApp/Program.cs:32-32]()

## Startup Configuration

The application startup is configured in `Program.cs` using the standard ASP.NET Core hosting model with .NET Aspire service defaults and Blazor Server components.

### Service Registration

```mermaid
graph LR
    subgraph "Service Registration Flow"
        Builder["WebApplicationBuilder"]
        ServiceDefaults["AddServiceDefaults()"]
        RazorComponents["AddRazorComponents()"]
        AppServices["AddApplicationServices()"]
        InteractiveServer["AddInteractiveServerComponents()"]
    end
    
    Builder --> ServiceDefaults
    ServiceDefaults --> RazorComponents
    RazorComponents --> InteractiveServer
    Builder --> AppServices
```

The application registers services in the following order:
- Service defaults from the shared `eShop.ServiceDefaults` package.
- Razor Components with Interactive Server Components support.
- Application-specific services via `AddApplicationServices()` extension method.

Sources: [src/WebApp/Program.cs:6-10]()

### Request Pipeline Configuration

The HTTP request pipeline includes standard middleware for production readiness:

| Middleware | Purpose | Development Only |
|------------|---------|------------------|
| Exception Handler | Global error handling | No |
| HSTS | HTTP Strict Transport Security | No |
| Antiforgery | CSRF protection | No |
| HTTPS Redirection | Force HTTPS | No |
| Static Files | Serve static content | No |
| Blazor Server | Handle Blazor components | No |

The application also configures a forwarder for product images to the `catalog-api` service: `app.MapForwarder("/product-images/{id}", "https+http://catalog-api", "/api/catalog/items/{id}/pic")`.

Sources: [src/WebApp/Program.cs:16-33]()

## Basket State Management

The `BasketState` class provides centralized state management for shopping cart operations with caching and change notification capabilities. It coordinates data between the `BasketService` (managing the persistent cart) and the `CatalogService` (fetching product details).

### Core Operations

The basket state supports the following operations:

| Operation | Method | Description |
|-----------|---------|-------------|
| Get Items | `GetBasketItemsAsync()` | Retrieves current basket items with local caching in `_cachedBasket`. |
| Add Item | `AddAsync(CatalogItem)` | Adds item or increments quantity, then invalidates cache. |
| Update Quantity | `SetQuantityAsync(int, int)` | Sets specific quantity for a product or removes it if quantity is 0. |
| Checkout | `CheckoutAsync(BasketCheckoutInfo)` | Maps basket items to a `CreateOrderRequest` and calls `OrderingService`. |
| Delete | `DeleteBasketAsync()` | Removes all items from the basket service. |

Sources: [src/WebApp/Services/BasketState.cs:18-109](), [src/WebApp/Services/BasketState.cs:117-149]()

### Change Notification System

```mermaid
graph LR
    subgraph "BasketState Change Notification"
        Component["Razor Component"]
        BasketStateInstance["BasketState.cs"]
        Subscription["BasketStateChangedSubscription"]
        NotifyMethod["NotifyChangeSubscribersAsync()"]
    end
    
    Component -- "NotifyOnChange(callback)" --> BasketStateInstance
    BasketStateInstance -- "Creates" --> Subscription
    BasketStateInstance -- "Add/SetQuantity" --> NotifyMethod
    NotifyMethod -- "Invokes" --> Subscription
    Subscription -- "Triggers" --> Component
```

Components can subscribe to basket changes using `NotifyOnChange(EventCallback)` and receive automatic updates when the basket state changes, ensuring the UI remains synchronized across different components (e.g., the cart badge in the header and the cart page).

Sources: [src/WebApp/Services/BasketState.cs:26-31](), [src/WebApp/Services/BasketState.cs:151-156]()

## Checkout Process

The checkout functionality is implemented through the `Checkout.razor` component and the `BasketState.CheckoutAsync()` method.

### Checkout Data Flow

```mermaid
sequenceDiagram
    participant User
    participant CheckoutRazor as "Checkout.razor"
    participant BasketStateService as "BasketState.cs"
    participant OrderingService as "OrderingService.cs"
    
    User->>CheckoutRazor: Submit "checkout" form
    CheckoutRazor->>BasketStateService: CheckoutAsync(Info)
    BasketStateService->>BasketStateService: FetchBasketItemsAsync()
    BasketStateService->>OrderingService: CreateOrder(CreateOrderRequest)
    BasketStateService->>BasketStateService: DeleteBasketAsync()
    BasketStateService->>CheckoutRazor: Complete
    CheckoutRazor->>User: Navigate to "user/orders"
```

The `Checkout.razor` component uses `[SupplyParameterFromForm]` to bind the `BasketCheckoutInfo` object. It pre-populates shipping details from user claims if available via `PopulateFormWithDefaultInfo()`.

Sources: [src/WebApp/Components/Pages/Checkout/Checkout.razor:68-116](), [src/WebApp/Components/Pages/Checkout/Checkout.razor:85-99](), [src/WebApp/Services/BasketState.cs:78-109]()

### Checkout Information Model

The `BasketCheckoutInfo` class contains the required fields for order processing:

| Field Category | Fields | Validation |
|----------------|--------|------------|
| Shipping Address | Street, City, State, Country, ZipCode | `[Required]` |
| Payment Info | CardNumber, CardHolderName, CardExpiration, CardSecurityNumber | Bound to UI |
| Order Metadata | RequestId, CardTypeId, Buyer | Internal/Calculated |

Sources: [src/WebApp/Services/BasketCheckoutInfo.cs:5-34]()

## Authentication Integration

The Web Application integrates with the Identity API for user authentication and authorization using the `AuthenticationStateProvider`.

The application extracts user information from JWT claims for:
- **Buyer identification**: `await authenticationStateProvider.GetBuyerIdAsync()` used in `BasketState.CheckoutAsync`.
- **Username**: `await authenticationStateProvider.GetUserNameAsync()`.
- **Pre-populated address**: Extracted in `Checkout.razor` via `HttpContext.User.Claims`.

Sources: [src/WebApp/Services/BasketState.cs:85-86](), [src/WebApp/Components/Pages/Checkout/Checkout.razor:97-98]()

## Component Architecture

The Web Application uses a component-based architecture with Blazor Server components that support interactive server-side rendering.

### Key Interactive Components

| Component | File Path | Interaction Mode |
|-----------|-----------|------------------|
| Catalog Page | `src/WebApp/Components/Pages/Catalog/Catalog.razor` | Browsing and filtering products |
| Item Page | `src/WebApp/Components/Pages/Item/ItemPage.razor` | Product details and "Add to cart" |
| Cart Page | `src/WebApp/Components/Pages/Cart/CartPage.razor` | Quantity updates and removal |
| Checkout | `src/WebApp/Components/Pages/Checkout/Checkout.razor` | Form submission and validation |

The application is configured to use Interactive Server render mode globally: `app.MapRazorComponents<App>().AddInteractiveServerRenderMode()`.

Sources: [src/WebApp/Program.cs:30](), [src/WebApp/Components/Pages/Item/ItemPage.razor:21-46](), [src/WebApp/Components/Pages/Cart/CartPage.razor:42-53]()

## Global Configuration

The application uses global using statements to simplify imports across the codebase:

| Namespace | Purpose |
|-----------|---------|
| `eShop.WebApp.Components` | Root Blazor components |
| `eShop.WebApp.Services` | State and API service abstractions |
| `eShop.ServiceDefaults` | Shared Aspire service defaults |

Sources: [src/WebApp/GlobalUsings.cs:1-4]()

---

# Page: Mobile Client Application (MAUI)

# Mobile Client Application (MAUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [Directory.Packages.props](Directory.Packages.props)
- [src/ClientApp/ClientApp.csproj](src/ClientApp/ClientApp.csproj)
- [src/ClientApp/MauiProgram.cs](src/ClientApp/MauiProgram.cs)
- [src/ClientApp/Platforms/Android/AndroidManifest.xml](src/ClientApp/Platforms/Android/AndroidManifest.xml)
- [src/ClientApp/Platforms/Android/Resources/xml/network_security_config.xml](src/ClientApp/Platforms/Android/Resources/xml/network_security_config.xml)
- [src/ClientApp/Platforms/Android/WebAuthenticationCallbackActivity.cs](src/ClientApp/Platforms/Android/WebAuthenticationCallbackActivity.cs)
- [src/ClientApp/Resources/Styles/Styles.xaml](src/ClientApp/Resources/Styles/Styles.xaml)
- [src/ClientApp/Services/Catalog/CatalogService.cs](src/ClientApp/Services/Catalog/CatalogService.cs)
- [src/ClientApp/Services/FixUri/FixUriService.cs](src/ClientApp/Services/FixUri/FixUriService.cs)
- [src/ClientApp/Services/Identity/IdentityService.cs](src/ClientApp/Services/Identity/IdentityService.cs)
- [src/ClientApp/Services/Order/OrderService.cs](src/ClientApp/Services/Order/OrderService.cs)
- [src/ClientApp/Services/RequestProvider/RequestProvider.cs](src/ClientApp/Services/RequestProvider/RequestProvider.cs)
- [src/ClientApp/ViewModels/OrderDetailViewModel.cs](src/ClientApp/ViewModels/OrderDetailViewModel.cs)
- [src/ClientApp/ViewModels/SettingsViewModel.cs](src/ClientApp/ViewModels/SettingsViewModel.cs)
- [src/ClientApp/Views/BasketView.xaml](src/ClientApp/Views/BasketView.xaml)
- [src/ClientApp/Views/CatalogItemView.xaml](src/ClientApp/Views/CatalogItemView.xaml)
- [src/ClientApp/Views/CatalogView.xaml](src/ClientApp/Views/CatalogView.xaml)
- [src/ClientApp/Views/LoginView.xaml](src/ClientApp/Views/LoginView.xaml)
- [src/ClientApp/Views/ProfileView.xaml](src/ClientApp/Views/ProfileView.xaml)
- [src/ClientApp/Views/Templates/BasketItemTemplate.xaml](src/ClientApp/Views/Templates/BasketItemTemplate.xaml)
- [src/ClientApp/Views/Templates/ProductTemplate.xaml](src/ClientApp/Views/Templates/ProductTemplate.xaml)
- [src/HybridApp/Components/Routes.razor](src/HybridApp/Components/Routes.razor)
- [src/HybridApp/HybridApp.csproj](src/HybridApp/HybridApp.csproj)
- [src/HybridApp/Services/CatalogService.cs](src/HybridApp/Services/CatalogService.cs)
- [src/eShop.ServiceDefaults/AuthenticationExtensions.cs](src/eShop.ServiceDefaults/AuthenticationExtensions.cs)
- [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj](tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj)

</details>



This document covers the .NET MAUI cross-platform mobile application that provides native mobile access to the eShop platform. The application is implemented as a traditional MAUI app with XAML-based UI and communicates with backend services through the Mobile BFF (Backend for Frontend) pattern.

For information about the hybrid MAUI application that combines native controls with Razor components, see [Hybrid Application (MAUI + Blazor)](4.3). For details about the shared UI components used across mobile applications, see [Shared UI Components](4.4).

## Architecture Overview

The mobile client application follows a layered architecture with MVVM pattern, service abstractions, and direct integration with backend microservices through a Mobile BFF.

### Mobile Client Architecture

```mermaid
graph TB
    subgraph "MobileApplicationLayer"
        Views["XAML Views<br/>CatalogView.xaml<br/>ContentPageBase"]
        ViewModels["ViewModels<br/>CatalogViewModel<br/>CommunityToolkit.Mvvm"]
        Models["Models<br/>CatalogItem<br/>Order<br/>BasketItem"]
    end
    
    subgraph "ServiceLayer"
        CatalogService["CatalogService<br/>ICatalogService"]
        OrderService["OrderService<br/>IOrderService"] 
        BasketService["Basket Service<br/>gRPC Client"]
        IdentityService["IdentityService<br/>OIDC Authentication"]
        RequestProvider["RequestProvider<br/>IRequestProvider"]
        FixUriService["FixUriService<br/>IFixUriService"]
        SettingsService["SettingsService<br/>ISettingsService"]
    end
    
    subgraph "CommunicationLayer"
        MobileBFF["Mobile BFF<br/>YARP Proxy"]
        gRPCClient["gRPC Client<br/>basket.proto"]
        HttpClient["HTTP Client<br/>REST API Calls"]
    end
    
    subgraph "BackendServices"
        CatalogAPI["Catalog API"]
        OrderingAPI["Ordering API"]
        BasketAPI["Basket API"]
        IdentityAPI["Identity API"]
    end
    
    Views --> ViewModels
    ViewModels --> CatalogService
    ViewModels --> OrderService
    ViewModels --> BasketService
    ViewModels --> IdentityService
    
    CatalogService --> RequestProvider
    OrderService --> RequestProvider
    CatalogService --> FixUriService
    CatalogService --> SettingsService
    
    RequestProvider --> HttpClient
    BasketService --> gRPCClient
    
    HttpClient --> MobileBFF
    gRPCClient --> MobileBFF
    
    MobileBFF --> CatalogAPI
    MobileBFF --> OrderingAPI
    MobileBFF --> BasketAPI
    MobileBFF --> IdentityAPI
```

Sources: [src/ClientApp/ClientApp.csproj:1-109](), [src/ClientApp/Services/Catalog/CatalogService.cs:9-84](), [src/ClientApp/Services/Order/OrderService.cs:11-128](), [src/ClientApp/Views/CatalogView.xaml:2-12]()

## Project Configuration

The mobile client is configured as a multi-platform .NET MAUI application targeting Android, iOS, MacCatalyst, and Windows.

### Platform Support Matrix

| Platform | Target Framework | Minimum OS Version |
|----------|------------------|-------------------|
| Android | `net10.0-android` | API 21.0 (Android 5.0) |
| iOS | `net10.0-ios` | 15.0 |
| MacCatalyst | `net10.0-maccatalyst` | 15.0 |
| Windows | `net10.0-windows10.0.19041.0` | 10.0.17763.0 |

Sources: [src/ClientApp/ClientApp.csproj:4-40]()

### Key Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `Microsoft.Maui.Controls` | 9.0.30 | Core MAUI framework |
| `Grpc.Net.Client` | 2.67.0 | gRPC communication with Basket API |
| `IdentityModel.OidcClient` | 6.0.0 | OpenID Connect authentication |
| `CommunityToolkit.Maui` | 9.1.1 | Additional MAUI controls |
| `CommunityToolkit.Mvvm` | 8.3.2 | MVVM framework support |

Sources: [src/ClientApp/ClientApp.csproj:64-77]()

### Application Identity Configuration

The application defines unique identifiers and display properties across platforms.

| Property | Value |
|----------|-------|
| Application Title | `AdventureWorks` |
| Application ID | `com.companyname.eshop` |
| Windows App ID | `9a85b8a9-4da5-4a12-8e7f-43c05ab266d6` |
| Display Version | `1.0` |

Sources: [src/ClientApp/ClientApp.csproj:26-34]()

## Service Integration

The mobile client communicates with backend services through well-defined service abstractions that handle HTTP requests, gRPC calls, and data transformation.

### Catalog Service Integration

The `CatalogService` provides access to product catalog functionality through RESTful API calls to the Mobile BFF using `api-version=2.0`.

```mermaid
graph TB
    subgraph "CatalogServiceMethods"
        GetCatalogAsync["GetCatalogAsync()"]
        FilterAsync["FilterAsync(brandId, typeId)"]
        GetCatalogItemAsync["GetCatalogItemAsync(id)"]
    end
    
    subgraph "RequestConstruction"
        UriHelper["UriHelper.CombineUri"]
        Settings["ISettingsService.GatewayCatalogEndpointBase"]
        FixUri["IFixUriService.FixCatalogItemPictureUri"]
    end
    
    subgraph "Network"
        RequestProvider["IRequestProvider.GetAsync"]
    end
    
    GetCatalogAsync --> UriHelper
    FilterAsync --> UriHelper
    GetCatalogItemAsync --> UriHelper
    
    UriHelper --> Settings
    UriHelper --> RequestProvider
    RequestProvider --> FixUri
```

Sources: [src/ClientApp/Services/Catalog/CatalogService.cs:11-65]()

### Order Management Integration

The `OrderService` handles order lifecycle management with authentication-protected endpoints.

| Method | Endpoint | Authentication | Purpose |
|--------|----------|----------------|---------|
| `CreateOrderAsync` | `api/orders?api-version=1.0` | Required | Post new order |
| `GetOrdersAsync` | `api/orders?api-version=1.0` | Required | Get all user orders |
| `GetOrderAsync` | `api/orders/{id}?api-version=1.0` | Required | Get order details |
| `CancelOrderAsync` | `api/orders/cancel?api-version=1.0` | Required | Cancel an existing order |

Sources: [src/ClientApp/Services/Order/OrderService.cs:13-110]()

## Authentication Integration

The mobile client uses OpenID Connect for authentication through the `IdentityService`, enabling secure access to protected backend services.

### Authentication Flow

```mermaid
sequenceDiagram
    participant App as "Mobile Client"
    participant IS as "IdentityService"
    participant BFF as "Mobile BFF"
    participant IdentityAPI as "Identity API"
    
    App->>IS: Request Login
    IS->>IdentityAPI: OidcClient.LoginAsync()
    IdentityAPI-->>IS: IdentityToken / AccessToken
    IS-->>App: AuthenticationResult
    
    Note over App, IdentityAPI: Authenticated Request
    
    App->>IS: GetAuthTokenAsync()
    IS-->>App: Bearer Token
    App->>BFF: HTTP GET /api/orders (Authorization: Bearer)
```

Sources: [src/ClientApp/Services/Order/OrderService.cs:30-40](), [src/ClientApp/ClientApp.csproj:70-76]()

## gRPC Integration

The mobile client uses gRPC for high-performance communication with the Basket API, utilizing code generation from protobuf definitions.

### Basket Service gRPC Configuration

The `ClientApp` project includes a `Protobuf` item group that triggers the `Grpc.Tools` generator for the basket service.

- **Proto File**: `Services\Basket\Protos\basket.proto` [src/ClientApp/ClientApp.csproj:81]()
- **Generator**: `MSBuild:Compile` [src/ClientApp/ClientApp.csproj:82]()
- **Service Type**: `Client` [src/ClientApp/ClientApp.csproj:81]()

Sources: [src/ClientApp/ClientApp.csproj:81-84]()

## Image URI Resolution

The `FixUriService` handles dynamic image URI resolution to ensure proper image loading across different deployment environments, particularly when dealing with containerized service IPs.

| Method | Resolution Strategy |
|--------------|-------------------|
| `FixCatalogItemPictureUri` | Constructs URI using `GatewayCatalogEndpointBase` and `api/catalog/items/{id}/pic` [src/ClientApp/Services/FixUri/FixUriService.cs:36]() |
| `FixBasketItemPictureUri` | Uses `IpRegex` to replace service IP in `PictureUrl` with `IdentityEndpointBase` IP [src/ClientApp/Services/FixUri/FixUriService.cs:59-67]() |
| `FixCampaignItemPictureUri` | Replaces service IP in `PictureUri` with local IP from `IdentityEndpointBase` [src/ClientApp/Services/FixUri/FixUriService.cs:90-98]() |

Sources: [src/ClientApp/Services/FixUri/FixUriService.cs:16-108]()

## UI and Templates

The application uses XAML for defining its UI, leveraging DataTemplates for repeating elements like catalog products and basket items.

- **CatalogView**: Uses a `CollectionView` with a `ProductTemplate` [src/ClientApp/Views/CatalogView.xaml:68-110]().
- **BasketItemTemplate**: Implements a `SwipeView` allowing users to delete items from their basket [src/ClientApp/Views/Templates/BasketItemTemplate.xaml:2-42]().
- **Styles**: Centralized in `Resources/Styles/Styles.xaml`, defining shared font sizes and `FontImageSource` icons like `BasketIcon` and `FilterIcon` [src/ClientApp/Resources/Styles/Styles.xaml:67-100]().

Sources: [src/ClientApp/Views/CatalogView.xaml:105-109](), [src/ClientApp/Views/Templates/BasketItemTemplate.xaml:34-42](), [src/ClientApp/Resources/Styles/Styles.xaml:14-25]()

## Platform-Specific Configuration

The mobile client includes platform-specific configurations for proper deployment and security.

### Platform Build Properties

| Platform | Configuration |
|----------|---------------|
| **Android** | Supports `android-arm64` runtime [src/ClientApp/ClientApp.csproj:87](). |
| **MacCatalyst** | Uses `Entitlements.Debug.plist` or `Entitlements.Release.plist` with Hardened Runtime enabled in Release [src/ClientApp/ClientApp.csproj:96-103](). |
| **iOS** | Configured with `Platforms\iOS\Entitlements.plist` [src/ClientApp/ClientApp.csproj:106](). |

Sources: [src/ClientApp/ClientApp.csproj:86-107]()

## Testing Support

The mobile client includes unit testing infrastructure using MSTest.

### Test Project Configuration

The test project `ClientApp.UnitTests` is configured as a MAUI executable project to support testing components that rely on the MAUI runtime.

- **Framework**: `net10.0` [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:4]()
- **MAUI Enabled**: `true` [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:8]()
- **References**: Project reference to `src/ClientApp/ClientApp.csproj` [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:22]()

Sources: [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:1-24]()

---

# Page: Hybrid Application (MAUI + Blazor)

# Hybrid Application (MAUI + Blazor)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [Directory.Packages.props](Directory.Packages.props)
- [src/ClientApp/ClientApp.csproj](src/ClientApp/ClientApp.csproj)
- [src/ClientApp/ViewModels/OrderDetailViewModel.cs](src/ClientApp/ViewModels/OrderDetailViewModel.cs)
- [src/HybridApp/Components/Pages/Catalog/Catalog.razor](src/HybridApp/Components/Pages/Catalog/Catalog.razor)
- [src/HybridApp/Components/Pages/Catalog/CatalogSearch.razor](src/HybridApp/Components/Pages/Catalog/CatalogSearch.razor)
- [src/HybridApp/Components/Pages/Catalog/CatalogSearch.razor.css](src/HybridApp/Components/Pages/Catalog/CatalogSearch.razor.css)
- [src/HybridApp/Components/Pages/Item/ItemPage.razor](src/HybridApp/Components/Pages/Item/ItemPage.razor)
- [src/HybridApp/Components/Routes.razor](src/HybridApp/Components/Routes.razor)
- [src/HybridApp/HybridApp.csproj](src/HybridApp/HybridApp.csproj)
- [src/HybridApp/MauiProgram.cs](src/HybridApp/MauiProgram.cs)
- [src/HybridApp/Services/CatalogJsonContext.cs](src/HybridApp/Services/CatalogJsonContext.cs)
- [src/HybridApp/Services/ProductImageUrlProvider.cs](src/HybridApp/Services/ProductImageUrlProvider.cs)
- [src/WebApp/Services/ProductImageUrlProvider.cs](src/WebApp/Services/ProductImageUrlProvider.cs)
- [src/WebAppComponents/Services/CatalogService.cs](src/WebAppComponents/Services/CatalogService.cs)
- [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj](tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj)

</details>



This document covers the **HybridApp**, a mobile application that combines .NET MAUI native shell capabilities with Blazor Razor components hosted inside a `BlazorWebView`. This hybrid approach enables the reuse of UI components from the [Web Application](4.1) while maintaining a native installation footprint and access to platform-specific APIs.

## Purpose and Architecture

The HybridApp serves as a bridge between the web and mobile ecosystems. It leverages the `Microsoft.NET.Sdk.Razor` SDK [src/HybridApp/HybridApp.csproj:1-1]() to compile Razor components directly into the mobile binary. Unlike the [Mobile Client Application](4.2), which uses native XAML controls and gRPC, the HybridApp primarily uses the same Blazor components as the web frontend and communicates with the backend via the **Mobile BFF** using standard HTTP [src/HybridApp/MauiProgram.cs:9-9]().

### Component and Service Flow
The following diagram illustrates how the HybridApp bridges the native MAUI environment with the Blazor rendering engine and backend services.

**HybridApp System Architecture**
```mermaid
graph TD
    subgraph "Native_Shell [MAUI]"
        MAUI_APP["App.xaml"]
        MAUI_PROG["MauiProgram.cs"]
        B_WEBVIEW["BlazorWebView Control"]
    end

    subgraph "Blazor_Context [HybridApp/WebAppComponents]"
        ROUTES["Routes.razor"]
        PAGES["ItemPage.razor"]
        SHARED_UI["WebAppComponents Library"]
    end

    subgraph "Data_Layer"
        C_SVC["CatalogService (HTTP)"]
        IMG_PROV["ProductImageUrlProvider"]
        BFF["Mobile BFF (YARP Proxy)"]
    end

    MAUI_PROG -- "Configures" --> B_WEBVIEW
    B_WEBVIEW -- "Hosts" --> ROUTES
    ROUTES -- "Resolves" --> PAGES
    PAGES -- "Uses" --> SHARED_UI
    PAGES -- "Calls" --> C_SVC
    C_SVC -- "Requests" --> BFF
    IMG_PROV -- "Resolves URLs via" --> MAUI_PROG
```
Sources: [src/HybridApp/MauiProgram.cs:12-34](), [src/HybridApp/Components/Routes.razor:1-12](), [src/HybridApp/Components/Pages/Item/ItemPage.razor:1-6](), [src/HybridApp/Services/ProductImageUrlProvider.cs:5-9]()

## Project Configuration

The project is configured for multi-platform support, targeting Android, iOS, MacCatalyst, and Windows [src/HybridApp/HybridApp.csproj:4-5]().

| Property | Value | Purpose |
|----------|-------|---------|
| `UseMaui` | `true` | Enables the MAUI workload for native integration [src/HybridApp/HybridApp.csproj:18-18]() |
| `SingleProject` | `true` | Simplifies multi-platform resource management [src/HybridApp/HybridApp.csproj:19-19]() |
| `ApplicationId` | `com.companyname.eshop.hybridapp` | Unique identifier for app stores [src/HybridApp/HybridApp.csproj:32-32]() |
| `ManagePackageVersionsCentrally` | `false` | MAUI projects in this solution manage versions locally [src/HybridApp/HybridApp.csproj:23-23]() |

### Platform Support Matrix
| Platform | Min Version | Target Framework |
|----------|-------------|------------------|
| Android | 24.0 (Nougat) | `net10.0-android` |
| iOS | 15.0 | `net10.0-ios` |
| MacCatalyst | 15.0 | `net10.0-maccatalyst` |
| Windows | 10.0.17763.0 | `net10.0-windows10.0.19041.0` |

Sources: [src/HybridApp/HybridApp.csproj:4-5](), [src/HybridApp/HybridApp.csproj:39-43]()

## Application Startup and Dependency Injection

The `MauiProgram` class initializes the application. It configures the `BlazorWebView` and registers services required for the Blazor components to function in a mobile context.

### Service Registration
The application identifies the backend host based on the platform. For Android emulators, it uses the loopback alias `10.0.2.2`, while other platforms use `localhost` [src/HybridApp/MauiProgram.cs:9-9]().

**Key Startup Actions:**
1.  **Blazor Hosting**: Calls `AddMauiBlazorWebView()` to enable the `BlazorWebView` control [src/HybridApp/MauiProgram.cs:22-22]().
2.  **Developer Tools**: Enables `AddBlazorWebViewDeveloperTools()` in `#if DEBUG` mode to allow inspection of the web content [src/HybridApp/MauiProgram.cs:25-25]().
3.  **HttpClient**: Configures `CatalogService` with the `MobileBffHost` [src/HybridApp/MauiProgram.cs:30-30]().
4.  **Image Provider**: Injects a platform-specific `IProductImageUrlProvider` [src/HybridApp/MauiProgram.cs:31-31]().

Sources: [src/HybridApp/MauiProgram.cs:6-35]()

## Hybrid Data Flow: Native to Web

The application uses `WebAppComponents` for its UI but must provide native-compatible implementations for certain services.

### Image Resolution Logic
While the standard `WebApp` resolves images relative to its own domain [src/WebApp/Services/ProductImageUrlProvider.cs:8-8](), the `HybridApp` must point to the absolute URL of the Mobile BFF to fetch assets.

**Product Image Provider Implementation**
```mermaid
classDiagram
    class IProductImageUrlProvider {
        <<interface>>
        +GetProductImageUrl(int productId) string
    }
    class Hybrid_ProductImageUrlProvider {
        +GetProductImageUrl(int productId) string
    }
    class WebApp_ProductImageUrlProvider {
        +GetProductImageUrl(int productId) string
    }

    IProductImageUrlProvider <|.. Hybrid_ProductImageUrlProvider
    IProductImageUrlProvider <|.. WebApp_ProductImageUrlProvider

    Hybrid_ProductImageUrlProvider ..> MauiProgram : Uses MobileBffHost
```
Sources: [src/HybridApp/Services/ProductImageUrlProvider.cs:5-9](), [src/WebApp/Services/ProductImageUrlProvider.cs:5-9](), [src/HybridApp/MauiProgram.cs:9-9]()

### Component Interaction: ItemPage.razor
The `ItemPage.razor` demonstrates how shared components interact with mobile-registered services. It injects the `CatalogService` (configured in `MauiProgram`) and the `IProductImageUrlProvider` to render product details [src/HybridApp/Components/Pages/Item/ItemPage.razor:3-6]().

```csharp
protected override async Task OnInitializedAsync()
{
    try
    {
        // Fetches data via the HTTP CatalogService pointing to the Mobile BFF
        item = await CatalogService.GetCatalogItem(ItemId);
    }
    catch (HttpRequestException ex) when (ex.StatusCode == HttpStatusCode.NotFound)
    {
        notFound = true;
    }
}
```
Sources: [src/HybridApp/Components/Pages/Item/ItemPage.razor:52-65]()

## Comparison: Hybrid vs. Native Client

The eShop solution provides two mobile options. The HybridApp is optimized for UI consistency with the web, whereas the `ClientApp` is optimized for native performance and gRPC communication.

| Feature | HybridApp | ClientApp |
|---------|-----------|-----------|
| **UI Engine** | Blazor (HTML/CSS) | MAUI (XAML) |
| **Project SDK** | `Microsoft.NET.Sdk.Razor` | `Microsoft.NET.Sdk` |
| **Communication** | REST / JSON | gRPC / Protobuf |
| **Shared Code** | Razor Components | Models & ViewModels |
| **BFF Target** | `Mobile.Bff` (YARP) | `Mobile.Bff` (gRPC Endpoints) |

Sources: [src/HybridApp/HybridApp.csproj:1-1](), [src/ClientApp/ClientApp.csproj:1-1](), [src/ClientApp/ClientApp.csproj:64-69](), [src/HybridApp/MauiProgram.cs:30-30]()

---

# Page: Shared UI Components

# Shared UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HybridApp/Components/Pages/Catalog/Catalog.razor](src/HybridApp/Components/Pages/Catalog/Catalog.razor)
- [src/HybridApp/Components/Pages/Catalog/CatalogSearch.razor](src/HybridApp/Components/Pages/Catalog/CatalogSearch.razor)
- [src/HybridApp/Components/Pages/Catalog/CatalogSearch.razor.css](src/HybridApp/Components/Pages/Catalog/CatalogSearch.razor.css)
- [src/HybridApp/Components/Pages/Item/ItemPage.razor](src/HybridApp/Components/Pages/Item/ItemPage.razor)
- [src/HybridApp/MauiProgram.cs](src/HybridApp/MauiProgram.cs)
- [src/HybridApp/Services/ProductImageUrlProvider.cs](src/HybridApp/Services/ProductImageUrlProvider.cs)
- [src/WebApp/Components/Chatbot/MessageProcessor.cs](src/WebApp/Components/Chatbot/MessageProcessor.cs)
- [src/WebApp/Services/ProductImageUrlProvider.cs](src/WebApp/Services/ProductImageUrlProvider.cs)
- [src/WebAppComponents/Catalog/CatalogItem.cs](src/WebAppComponents/Catalog/CatalogItem.cs)
- [src/WebAppComponents/Services/CatalogService.cs](src/WebAppComponents/Services/CatalogService.cs)
- [src/WebAppComponents/Services/IProductImageUrlProvider.cs](src/WebAppComponents/Services/IProductImageUrlProvider.cs)
- [src/WebAppComponents/WebAppComponents.csproj](src/WebAppComponents/WebAppComponents.csproj)

</details>



## Purpose and Scope

The **WebAppComponents** library provides shared Blazor components and service abstractions that are reusable across multiple client applications in the eShop system. This library enables code sharing between the Blazor Server-based [Web Application](#4.1) and the [Hybrid Application (MAUI + Blazor)](#4.3) (MAUI + Blazor Hybrid), allowing both applications to leverage common UI logic and service contracts while maintaining platform-specific implementations.

The project is configured as a Razor Class Library targeting `.NET 10.0` [src/WebAppComponents/WebAppComponents.csproj:1-8](). It includes support for the `browser` platform to ensure compatibility with Blazor WebAssembly and Blazor Hybrid scenarios [src/WebAppComponents/WebAppComponents.csproj:11-13]().

---

## Library Architecture

The WebAppComponents library follows a **service abstraction pattern** where interfaces define contracts for common operations, while consuming applications provide concrete implementations tailored to their specific hosting environments and API requirements.

```mermaid
graph TB
    subgraph WebAppComponents["WebAppComponents Library"]
        ICatalogService["ICatalogService<br/>(Interface)"]
        IProductImageUrlProvider["IProductImageUrlProvider<br/>(Interface)"]
        BaseCatalogService["CatalogService<br/>(Base Implementation)"]
        CatalogModels["Catalog Models<br/>CatalogItem, CatalogBrand, etc."]
    end
    
    subgraph WebApp["WebApp (Blazor Server)"]
        WebAppCatalogService["CatalogService<br/>(WebAppComponents)"]
        WebAppImageProvider["ProductImageUrlProvider<br/>(WebApp)"]
    end
    
    subgraph HybridApp["HybridApp (MAUI + Blazor)"]
        HybridCatalogService["CatalogService<br/>(HybridApp)"]
        HybridImageProvider["ProductImageUrlProvider<br/>(HybridApp)"]
    end
    
    ICatalogService -.->|"implements"| BaseCatalogService
    ICatalogService -.->|"implements"| HybridCatalogService
    IProductImageUrlProvider -.->|"implements"| WebAppImageProvider
    IProductImageUrlProvider -.->|"implements"| HybridImageProvider
    
    BaseCatalogService -->|"used by"| WebAppCatalogService
    
    CatalogModels -->|"referenced by"| WebApp
    CatalogModels -->|"referenced by"| HybridApp
```

**Sources:** [src/WebAppComponents/Services/CatalogService.cs:7-8](), [src/WebApp/Services/ProductImageUrlProvider.cs:5](), [src/HybridApp/Services/ProductImageUrlProvider.cs:5](), [src/WebAppComponents/WebAppComponents.csproj:1-19]()

---

## Service Abstractions

### ICatalogService Interface

The `ICatalogService` interface (and its base implementation in `WebAppComponents`) defines the contract for catalog operations, providing methods to retrieve products, brands, and types from the Catalog API:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `GetCatalogItem(int id)` | `Task<CatalogItem?>` | Retrieve a single catalog item by ID [src/WebAppComponents/Services/CatalogService.cs:11]() |
| `GetCatalogItems(int pageIndex, int pageSize, int? brand, int? type)` | `Task<CatalogResult>` | Retrieve paginated catalog items with optional filtering [src/WebAppComponents/Services/CatalogService.cs:17]() |
| `GetCatalogItems(IEnumerable<int> ids)` | `Task<List<CatalogItem>>` | Retrieve multiple catalog items by IDs [src/WebAppComponents/Services/CatalogService.cs:24]() |
| `GetCatalogItemsWithSemanticRelevance(int page, int take, string text)` | `Task<CatalogResult>` | Perform semantic search using AI embeddings [src/WebAppComponents/Services/CatalogService.cs:31]() |
| `GetBrands()` | `Task<IEnumerable<CatalogBrand>>` | Retrieve all catalog brands [src/WebAppComponents/Services/CatalogService.cs:38]() |
| `GetTypes()` | `Task<IEnumerable<CatalogItemType>>` | Retrieve all catalog types [src/WebAppComponents/Services/CatalogService.cs:45]() |

### IProductImageUrlProvider Interface

The `IProductImageUrlProvider` interface abstracts image URL generation, allowing different applications to construct product image URLs according to their routing and hosting requirements. It provides a default implementation for `CatalogItem` objects that calls the integer-based overload [src/WebAppComponents/Services/IProductImageUrlProvider.cs:7-11]().

**Sources:** [src/WebAppComponents/Services/CatalogService.cs:7-50](), [src/WebAppComponents/Services/IProductImageUrlProvider.cs:1-12]()

---

## Implementation Strategies

### WebApp Implementation

The WebApp's `CatalogService` implementation communicates directly with backend services. It uses a base URL of `api/catalog/` and relies on the injected `HttpClient` to handle service discovery [src/WebAppComponents/Services/CatalogService.cs:7-10]().

The WebApp `ProductImageUrlProvider` returns relative paths handled by the server-side middleware:
- Format: `product-images/{productId}?api-version=2.0` [src/WebApp/Services/ProductImageUrlProvider.cs:7-8]()

**Sources:** [src/WebAppComponents/Services/CatalogService.cs:7-15](), [src/WebApp/Services/ProductImageUrlProvider.cs:5-9]()

### HybridApp Implementation

The HybridApp requires a different strategy because it runs on mobile devices and must communicate through the Mobile BFF (Backend for Frontend).

```mermaid
graph LR
    subgraph HybridAppSpace["HybridApp (MAUI)"]
        ItemPage["ItemPage.razor"]
        HybridProvider["ProductImageUrlProvider"]
        MauiProgram["MauiProgram.MobileBffHost"]
    end
    
    subgraph Network["Network"]
        BFF["Mobile BFF Host"]
    end
    
    ItemPage -->|"calls"| HybridProvider
    HybridProvider -->|"reads"| MauiProgram
    HybridProvider -->|"returns"| URL["{BffHost}/api/catalog/items/{id}/pic?api-version=2.0"]
```

**Key implementation details:**
- **Base URL:** The `MobileBffHost` is determined based on the platform: `http://10.0.2.2:11632/` for Android emulators and `http://localhost:11632/` for other platforms [src/HybridApp/MauiProgram.cs:9]().
- **Image URLs:** The `ProductImageUrlProvider` in HybridApp constructs full absolute URLs pointing to the BFF's catalog picture endpoint: `{MobileBffHost}api/catalog/items/{productId}/pic?api-version=2.0` [src/HybridApp/Services/ProductImageUrlProvider.cs:7-8]().

**Sources:** [src/HybridApp/MauiProgram.cs:7-10](), [src/HybridApp/Services/ProductImageUrlProvider.cs:5-9](), [src/HybridApp/Components/Pages/Item/ItemPage.razor:15]()

---

## Shared Data Models

The library defines the core domain records used across the UI layer for catalog data representation. These are defined in `eShop.WebAppComponents.Catalog` [src/WebAppComponents/Catalog/CatalogItem.cs:1]().

| Record | Properties |
|--------|------------|
| `CatalogItem` | `Id`, `Name`, `Description`, `Price`, `PictureUrl`, `CatalogBrandId`, `CatalogBrand`, `CatalogTypeId`, `CatalogType` [src/WebAppComponents/Catalog/CatalogItem.cs:3-12]() |
| `CatalogResult` | `PageIndex`, `PageSize`, `Count`, `Data` (List of `CatalogItem`) [src/WebAppComponents/Catalog/CatalogItem.cs:14]() |
| `CatalogBrand` | `Id`, `Brand` [src/WebAppComponents/Catalog/CatalogItem.cs:15]() |
| `CatalogItemType` | `Id`, `Type` [src/WebAppComponents/Catalog/CatalogItem.cs:16]() |

**Sources:** [src/WebAppComponents/Catalog/CatalogItem.cs:1-16]()

---

## Component Integration Example

### ItemPage.razor (HybridApp)

The `ItemPage.razor` demonstrates how shared components and services are utilized. It injects the `CatalogService` and `IProductImageUrlProvider` to render product details [src/HybridApp/Components/Pages/Item/ItemPage.razor:3-6]().

**Data Flow in ItemPage:**
1. The `ItemId` is received as a route parameter [src/HybridApp/Components/Pages/Item/ItemPage.razor:46-47]().
2. In `OnInitializedAsync`, the component calls `CatalogService.GetCatalogItem(ItemId)` [src/HybridApp/Components/Pages/Item/ItemPage.razor:52-57]().
3. If successful, the UI renders the image using `ProductImages.GetProductImageUrl(item.Id)` [src/HybridApp/Components/Pages/Item/ItemPage.razor:15]().
4. If a `404 Not Found` occurs, it sets the `notFound` flag to display an error message [src/HybridApp/Components/Pages/Item/ItemPage.razor:60-64]().

**Sources:** [src/HybridApp/Components/Pages/Item/ItemPage.razor:1-65]()

---

## Service Registration

Applications register their specific implementations in their respective entry points.

**HybridApp Registration (`MauiProgram.cs`):**
- `CatalogService` is registered with the `MobileBffHost` [src/HybridApp/MauiProgram.cs:30]().
- `IProductImageUrlProvider` is registered as a singleton using the HybridApp's `ProductImageUrlProvider` [src/HybridApp/MauiProgram.cs:31]().

**Sources:** [src/HybridApp/MauiProgram.cs:29-32]()

---

## Chatbot UI Utilities

The library also contains UI utilities such as the `MessageProcessor` used by the Chatbot. It includes logic to parse Markdown-style image syntax and convert them into HTML `<img>` tags using regular expressions [src/WebApp/Components/Chatbot/MessageProcessor.cs:10-34]().

**Sources:** [src/WebApp/Components/Chatbot/MessageProcessor.cs:8-35]()

---

# Page: Cross-Cutting Concerns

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

# Page: Event Bus & Messaging

# Event Bus & Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Directory.Build.targets](Directory.Build.targets)
- [src/Basket.API/Basket.API.csproj](src/Basket.API/Basket.API.csproj)
- [src/Basket.API/IntegrationEvents/Events/OrderStartedIntegrationEvent.cs](src/Basket.API/IntegrationEvents/Events/OrderStartedIntegrationEvent.cs)
- [src/Catalog.API/IntegrationEvents/CatalogIntegrationEventService.cs](src/Catalog.API/IntegrationEvents/CatalogIntegrationEventService.cs)
- [src/Catalog.API/IntegrationEvents/Events/ConfirmedOrderStockItem.cs](src/Catalog.API/IntegrationEvents/Events/ConfirmedOrderStockItem.cs)
- [src/Catalog.API/IntegrationEvents/Events/OrderStatusChangedToAwaitingValidationIntegrationEvent.cs](src/Catalog.API/IntegrationEvents/Events/OrderStatusChangedToAwaitingValidationIntegrationEvent.cs)
- [src/Catalog.API/IntegrationEvents/Events/OrderStatusChangedToPaidIntegrationEvent.cs](src/Catalog.API/IntegrationEvents/Events/OrderStatusChangedToPaidIntegrationEvent.cs)
- [src/Catalog.API/IntegrationEvents/Events/OrderStockConfirmedIntegrationEvent.cs](src/Catalog.API/IntegrationEvents/Events/OrderStockConfirmedIntegrationEvent.cs)
- [src/Catalog.API/IntegrationEvents/Events/OrderStockItem.cs](src/Catalog.API/IntegrationEvents/Events/OrderStockItem.cs)
- [src/Catalog.API/IntegrationEvents/Events/OrderStockRejectedIntegrationEvent.cs](src/Catalog.API/IntegrationEvents/Events/OrderStockRejectedIntegrationEvent.cs)
- [src/Catalog.API/IntegrationEvents/Events/ProductPriceChangedIntegrationEvent.cs](src/Catalog.API/IntegrationEvents/Events/ProductPriceChangedIntegrationEvent.cs)
- [src/EventBus/Abstractions/EventBusSubscriptionInfo.cs](src/EventBus/Abstractions/EventBusSubscriptionInfo.cs)
- [src/EventBus/EventBus.csproj](src/EventBus/EventBus.csproj)
- [src/EventBus/Extensions/EventBusBuilderExtensions.cs](src/EventBus/Extensions/EventBusBuilderExtensions.cs)
- [src/EventBusRabbitMQ/EventBusRabbitMQ.csproj](src/EventBusRabbitMQ/EventBusRabbitMQ.csproj)
- [src/EventBusRabbitMQ/RabbitMQEventBus.cs](src/EventBusRabbitMQ/RabbitMQEventBus.cs)
- [src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs](src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs)
- [src/IntegrationEventLogEF/IntegrationEventLogEF.csproj](src/IntegrationEventLogEF/IntegrationEventLogEF.csproj)
- [src/Ordering.API/Extensions/Extensions.cs](src/Ordering.API/Extensions/Extensions.cs)
- [src/Shared/MigrateDbContextExtensions.cs](src/Shared/MigrateDbContextExtensions.cs)

</details>



This document describes the RabbitMQ-based event bus implementation used throughout the eShop application for asynchronous, event-driven communication between microservices. The event bus enables loosely-coupled integration through the publish-subscribe pattern, with built-in support for OpenTelemetry distributed tracing and resilience patterns.

For information about specific service implementations that use the event bus, see [Backend Services](#3). For details on saga-based order processing workflows, see the event-driven communication diagram in [Architecture Overview](#1.1).

## Architecture Overview

The eShop event bus provides an abstraction over RabbitMQ for reliable asynchronous messaging between services. Each microservice can publish integration events to notify other services of domain events, and subscribe to events from other services to react to changes.

### Event Bus System Diagram

```mermaid
graph TB
    subgraph "Event Publishers"
        CatalogAPI["Catalog.API"]
        OrderingAPI["Ordering.API"]
        BasketAPI["Basket.API"]
        PaymentProc["PaymentProcessor"]
        OrderProc["OrderProcessor"]
    end
    
    subgraph "RabbitMQ Infrastructure"
        Exchange["eshop_event_bus<br/>(Direct Exchange)"]
        QueueCatalog["Queue: catalog-api"]
        QueueOrdering["Queue: ordering-api"]
        QueueBasket["Queue: basket-api"]
        QueueWebApp["Queue: webapp"]
        QueueWebhooks["Queue: webhooks-api"]
    end
    
    subgraph "Event Subscribers"
        CatalogSub["Catalog.API<br/>Event Handlers"]
        OrderingSub["Ordering.API<br/>Event Handlers"]
        BasketSub["Basket.API<br/>Event Handlers"]
        WebAppSub["WebApp<br/>Event Handlers"]
        WebhooksSub["Webhooks.API<br/>Event Handlers"]
    end
    
    subgraph "EventBusRabbitMQ Library"
        RabbitMQEventBus["RabbitMQEventBus"]
        IEventBus["IEventBus Interface"]
        EventBusOptions["EventBusOptions"]
        RabbitMQTelemetry["RabbitMQTelemetry"]
    end
    
    CatalogAPI -->|"PublishAsync()"| RabbitMQEventBus
    OrderingAPI -->|"PublishAsync()"| RabbitMQEventBus
    BasketAPI -->|"PublishAsync()"| RabbitMQEventBus
    PaymentProc -->|"PublishAsync()"| RabbitMQEventBus
    OrderProc -->|"PublishAsync()"| RabbitMQEventBus
    
    RabbitMQEventBus -->|"BasicPublishAsync()"| Exchange
    
    Exchange -->|"routing key"| QueueCatalog
    Exchange -->|"routing key"| QueueOrdering
    Exchange -->|"routing key"| QueueBasket
    Exchange -->|"routing key"| QueueWebApp
    Exchange -->|"routing key"| QueueWebhooks
    
    QueueCatalog -->|"OnMessageReceived()"| CatalogSub
    QueueOrdering -->|"OnMessageReceived()"| OrderingSub
    QueueBasket -->|"OnMessageReceived()"| BasketSub
    QueueWebApp -->|"OnMessageReceived()"| WebAppSub
    QueueWebhooks -->|"OnMessageReceived()"| WebhooksSub
    
    RabbitMQEventBus -.->|"uses"| IEventBus
    RabbitMQEventBus -.->|"uses"| EventBusOptions
    RabbitMQEventBus -.->|"traces with"| RabbitMQTelemetry
```

**Sources:** [src/EventBusRabbitMQ/RabbitMQEventBus.cs:13-18](), [src/EventBusRabbitMQ/RabbitMQEventBus.cs:31-111]()

### Event Bus Project Structure

| Project | Purpose | Key Components |
|---------|---------|----------------|
| **EventBus** | Core abstractions and interfaces | `IntegrationEvent`, `IEventBus`, `IIntegrationEventHandler` |
| **EventBusRabbitMQ** | RabbitMQ-specific implementation | `RabbitMQEventBus`, `RabbitMQTelemetry`, `EventBusOptions` |
| **IntegrationEventLogEF** | Event log persistence for outbox pattern | `IntegrationEventLogService`, `IntegrationEventLogContext` |

**Sources:** [src/EventBus/EventBus.csproj:1-13](), [src/EventBusRabbitMQ/EventBusRabbitMQ.csproj:1-22](), [src/IntegrationEventLogEF/IntegrationEventLogEF.csproj:1-16]()

## RabbitMQ Event Bus Implementation

The `RabbitMQEventBus` class implements the `IEventBus` interface and provides the core messaging functionality. It runs as a hosted service (`IHostedService`) that maintains a persistent connection to RabbitMQ and handles both publishing and consuming messages.

### Core Components

```mermaid
graph LR
    subgraph "RabbitMQEventBus Class"
        PublishAsync["PublishAsync()<br/>Publish events"]
        OnMessageReceived["OnMessageReceived()<br/>Handle incoming events"]
        ProcessEvent["ProcessEvent()<br/>Route to handlers"]
        StartAsync["StartAsync()<br/>IHostedService"]
    end
    
    subgraph "Dependencies"
        IConnection["IConnection<br/>(_rabbitMQConnection)"]
        IChannel["IChannel<br/>(_consumerChannel)"]
        ResiliencePipeline["ResiliencePipeline<br/>(Polly)"]
        TextMapPropagator["TextMapPropagator<br/>(OpenTelemetry)"]
        ActivitySource["ActivitySource<br/>(RabbitMQTelemetry)"]
        EventBusSubInfo["EventBusSubscriptionInfo<br/>(event type mappings)"]
    end
    
    PublishAsync -->|"uses"| ResiliencePipeline
    PublishAsync -->|"creates"| IChannel
    PublishAsync -->|"injects context"| TextMapPropagator
    PublishAsync -->|"starts activity"| ActivitySource
    
    OnMessageReceived -->|"extracts context"| TextMapPropagator
    OnMessageReceived -->|"starts activity"| ActivitySource
    OnMessageReceived -->|"calls"| ProcessEvent
    
    ProcessEvent -->|"resolves handlers from"| EventBusSubInfo
    
    StartAsync -->|"creates"| IConnection
    StartAsync -->|"creates"| IChannel
```

**Sources:** [src/EventBusRabbitMQ/RabbitMQEventBus.cs:13-30](), [src/EventBusRabbitMQ/RabbitMQEventBus.cs:31-111](), [src/EventBusRabbitMQ/RabbitMQEventBus.cs:132-208]()

### Key Implementation Details

The `RabbitMQEventBus` class constructor accepts several dependencies:

- `ILogger<RabbitMQEventBus>` - for logging operations [src/EventBusRabbitMQ/RabbitMQEventBus.cs:14]()
- `IServiceProvider` - for resolving event handlers [src/EventBusRabbitMQ/RabbitMQEventBus.cs:15]()
- `IOptions<EventBusOptions>` - configuration options (retry count, queue name) [src/EventBusRabbitMQ/RabbitMQEventBus.cs:16]()
- `IOptions<EventBusSubscriptionInfo>` - subscription metadata (event types, handlers) [src/EventBusRabbitMQ/RabbitMQEventBus.cs:17]()
- `RabbitMQTelemetry` - OpenTelemetry integration [src/EventBusRabbitMQ/RabbitMQEventBus.cs:18]()

**Constants:**
- Exchange name: `"eshop_event_bus"` [src/EventBusRabbitMQ/RabbitMQEventBus.cs:20]()
- Exchange type: `"direct"` [src/EventBusRabbitMQ/RabbitMQEventBus.cs:49]()
- Delivery mode: `DeliveryModes.Persistent` [src/EventBusRabbitMQ/RabbitMQEventBus.cs:77]()

**Sources:** [src/EventBusRabbitMQ/RabbitMQEventBus.cs:13-28]()

## Integration Event Pattern

Integration events represent domain events that have crossed service boundaries. All integration events inherit from the `IntegrationEvent` base class and are serialized as JSON for transmission over RabbitMQ.

### Event Naming Convention

Events follow the naming pattern: `{Entity}{Action}IntegrationEvent`. The event name (class name) is used as the RabbitMQ routing key.

**Examples:**
- `OrderStartedIntegrationEvent` [src/Basket.API/IntegrationEvents/Events/OrderStartedIntegrationEvent.cs:6]()
- `OrderStockConfirmedIntegrationEvent` [src/Catalog.API/IntegrationEvents/Events/OrderStockConfirmedIntegrationEvent.cs:1]()
- `OrderStockRejectedIntegrationEvent` [src/Catalog.API/IntegrationEvents/Events/OrderStockRejectedIntegrationEvent.cs:1]()
- `ProductPriceChangedIntegrationEvent` [src/Catalog.API/IntegrationEvents/Events/ProductPriceChangedIntegrationEvent.cs:1]()

**Sources:** [src/EventBusRabbitMQ/RabbitMQEventBus.cs:33](), [src/Basket.API/IntegrationEvents/Events/OrderStartedIntegrationEvent.cs:6]()

### Integration Event Base Class

Integration events are JSON serialized using `JsonSerializer` with options configured in `EventBusSubscriptionInfo.JsonSerializerOptions`. The `EventBusSubscriptionInfo` maintains a dictionary of event type names to `Type` objects for deserialization.

**Sources:** [src/EventBus/Abstractions/EventBusSubscriptionInfo.cs:8-10](), [src/EventBus/Extensions/EventBusBuilderExtensions.cs:29-36]()

## Publishing Events

### Publishing Flow

```mermaid
sequenceDiagram
    participant Service as "Microservice"
    participant EventBus as "RabbitMQEventBus"
    participant Pipeline as "ResiliencePipeline"
    participant Activity as "ActivitySource"
    participant Propagator as "TextMapPropagator"
    participant Channel as "IChannel"
    participant Exchange as "RabbitMQ Exchange"
    
    Service->>EventBus: PublishAsync(integrationEvent)
    EventBus->>Channel: CreateChannelAsync()
    Channel-->>EventBus: channel
    EventBus->>Channel: ExchangeDeclareAsync("eshop_event_bus", "direct")
    EventBus->>Pipeline: Execute(async lambda)
    Pipeline->>Activity: StartActivity(routingKey + " publish")
    Activity-->>Pipeline: activity
    Pipeline->>Propagator: Inject(context, properties, callback)
    Note over Propagator: Injects trace context<br/>into message headers
    Pipeline->>Channel: BasicPublishAsync(exchange, routingKey, properties, body)
    Channel->>Exchange: Publish message
    Pipeline-->>EventBus: Success
    EventBus-->>Service: Task completed
```

**Sources:** [src/EventBusRabbitMQ/RabbitMQEventBus.cs:31-111]()

### Publishing Implementation

The `PublishAsync` method performs the following operations:

1. **Routing Key Determination**: Uses the event type name as the routing key [src/EventBusRabbitMQ/RabbitMQEventBus.cs:33]()
2. **Channel Creation**: Creates a new channel for publishing [src/EventBusRabbitMQ/RabbitMQEventBus.cs:40]()
3. **Exchange Declaration**: Ensures the exchange exists [src/EventBusRabbitMQ/RabbitMQEventBus.cs:47-49]()
4. **Serialization**: Serializes the event to JSON [src/EventBusRabbitMQ/RabbitMQEventBus.cs:51]()
5. **Activity Creation**: Starts an OpenTelemetry activity [src/EventBusRabbitMQ/RabbitMQEventBus.cs:59]()
6. **Trace Context Injection**: Injects trace context into message headers [src/EventBusRabbitMQ/RabbitMQEventBus.cs:86]()
7. **Resilient Publishing**: Uses Polly pipeline for retry logic [src/EventBusRabbitMQ/RabbitMQEventBus.cs:57-110]()
8. **Message Properties**: Sets delivery mode to persistent [src/EventBusRabbitMQ/RabbitMQEventBus.cs:75-78]()

**Sources:** [src/EventBusRabbitMQ/RabbitMQEventBus.cs:31-111]()

## Subscribing to Events

### Subscription Registration

Services register event subscriptions during application startup using the `AddEventBusSubscriptions` extension method. This registers handlers as keyed services in the DI container.

```mermaid
graph TB
    subgraph "Ordering.API Subscriptions"
        OrderingExt["AddEventBusSubscriptions()<br/>Extensions.cs"]
        Sub1["GracePeriodConfirmed"]
        Sub2["OrderStockConfirmed"]
        Sub3["OrderStockRejected"]
        Sub4["OrderPaymentFailed"]
        Sub5["OrderPaymentSucceeded"]
    end
    
    subgraph "EventBusRabbitMQ"
        EventBusBuilder["IEventBusBuilder"]
        AddSub["AddSubscription<TEvent, THandler>()"]
        EventBusSubInfo["EventBusSubscriptionInfo<br/>(stores mappings)"]
    end
    
    OrderingExt -->|"registers"| Sub1
    OrderingExt -->|"registers"| Sub2
    OrderingExt -->|"registers"| Sub3
    OrderingExt -->|"registers"| Sub4
    OrderingExt -->|"registers"| Sub5
    
    OrderingExt -->|"uses"| EventBusBuilder
    EventBusBuilder -->|"calls"| AddSub
    AddSub -->|"updates"| EventBusSubInfo
    AddSub -->|"registers Keyed Service"| DI["IServiceCollection"]
```

**Ordering.API Event Subscriptions:**

[src/Ordering.API/Extensions/Extensions.cs:53-60]() demonstrates the subscription pattern:

```csharp
private static void AddEventBusSubscriptions(this IEventBusBuilder eventBus)
{
    eventBus.AddSubscription<GracePeriodConfirmedIntegrationEvent, GracePeriodConfirmedIntegrationEventHandler>();
    eventBus.AddSubscription<OrderStockConfirmedIntegrationEvent, OrderStockConfirmedIntegrationEventHandler>();
    eventBus.AddSubscription<OrderStockRejectedIntegrationEvent, OrderStockRejectedIntegrationEventHandler>();
    eventBus.AddSubscription<OrderPaymentFailedIntegrationEvent, OrderPaymentFailedIntegrationEventHandler>();
    eventBus.AddSubscription<OrderPaymentSucceededIntegrationEvent, OrderPaymentSucceededIntegrationEventHandler>();
}
```

**Sources:** [src/Ordering.API/Extensions/Extensions.cs:53-60](), [src/EventBus/Extensions/EventBusBuilderExtensions.cs:20-39]()

### Event Consumption Flow

The `OnMessageReceived` method handles incoming RabbitMQ messages, extracting trace context and routing to the appropriate handlers.

```mermaid
sequenceDiagram
    participant RabbitMQ as "RabbitMQ Queue"
    participant Consumer as "AsyncEventingBasicConsumer"
    participant EventBus as "RabbitMQEventBus"
    participant Propagator as "TextMapPropagator"
    participant Activity as "ActivitySource"
    participant SP as "IServiceProvider"
    participant Handler as "IIntegrationEventHandler"
    participant Channel as "IChannel"
    
    RabbitMQ->>Consumer: Message delivered
    Consumer->>EventBus: OnMessageReceived(eventArgs)
    EventBus->>Propagator: Extract(headers)
    Propagator-->>EventBus: parentContext
    EventBus->>Activity: StartActivity(routingKey + " receive", parentContext)
    Activity-->>EventBus: activity
    EventBus->>EventBus: ProcessEvent(eventName, message)
    EventBus->>SP: CreateAsyncScope()
    SP-->>EventBus: scope
    EventBus->>EventBus: Deserialize(message, eventType)
    EventBus->>SP: GetKeyedServices<IIntegrationEventHandler>(eventType)
    SP-->>EventBus: handlers[]
    loop For each handler
        EventBus->>Handler: Handle(integrationEvent)
        Handler-->>EventBus: Task completed
    end
    EventBus->>Channel: BasicAckAsync(deliveryTag)
    Channel-->>EventBus: Acknowledged
```

**Sources:** [src/EventBusRabbitMQ/RabbitMQEventBus.cs:132-208]()

## OpenTelemetry & Distributed Tracing

The event bus includes comprehensive OpenTelemetry integration for distributed tracing.

### Trace Context Propagation

The `RabbitMQEventBus` uses `TextMapPropagator` to inject trace context into RabbitMQ headers during publishing [src/EventBusRabbitMQ/RabbitMQEventBus.cs:86]() and extract it during consumption [src/EventBusRabbitMQ/RabbitMQEventBus.cs:145]().

### OpenTelemetry Activity Tags

The event bus sets semantic convention tags on activities:

| Tag | Value | Description |
|-----|-------|-------------|
| `messaging.system` | `"rabbitmq"` | Messaging system identifier [src/EventBusRabbitMQ/RabbitMQEventBus.cs:119]() |
| `messaging.destination_kind` | `"queue"` | Destination type [src/EventBusRabbitMQ/RabbitMQEventBus.cs:120]() |
| `messaging.operation` | `"publish"` or `"receive"` | Operation type [src/EventBusRabbitMQ/RabbitMQEventBus.cs:121]() |
| `messaging.destination.name` | Routing key | Event name [src/EventBusRabbitMQ/RabbitMQEventBus.cs:122]() |
| `messaging.rabbitmq.routing_key` | Routing key | RabbitMQ-specific tag [src/EventBusRabbitMQ/RabbitMQEventBus.cs:123]() |

**Sources:** [src/EventBusRabbitMQ/RabbitMQEventBus.cs:113-125]()

## Resilience & Retry Logic

The event bus uses Polly for resilience when publishing messages.

### Retry Strategy Implementation

[src/EventBusRabbitMQ/RabbitMQEventBus.cs:302-320]() implements the resilience pipeline:

- **Retryable Exceptions**: `BrokerUnreachableException`, `SocketException` [src/EventBusRabbitMQ/RabbitMQEventBus.cs:306-307]()
- **Max Retry Attempts**: Configured via `EventBusOptions.RetryCount` [src/EventBusRabbitMQ/RabbitMQEventBus.cs:305]()
- **Backoff Strategy**: Exponential - `Math.Pow(2, attempt)` seconds [src/EventBusRabbitMQ/RabbitMQEventBus.cs:309]()

**Sources:** [src/EventBusRabbitMQ/RabbitMQEventBus.cs:302-320]()

## Configuration

### Service Registration

Services register the RabbitMQ event bus using the `AddRabbitMqEventBus` extension method:

[src/Ordering.API/Extensions/Extensions.cs:28-29]() shows typical registration:

```csharp
builder.AddRabbitMqEventBus("eventbus")
       .AddEventBusSubscriptions();
```

The extension method configures OpenTelemetry, options, and the `RabbitMQEventBus` as a singleton hosted service [src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs:17-40]().

### Configuration Schema

The event bus is configured via the `EventBus` section in configuration [src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs:15]():

```json
{
  "EventBus": {
    "SubscriptionClientName": "ordering-api",
    "RetryCount": 10
  }
}
```

**Sources:** [src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs:8-15](), [src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs:31]()

## Saga Orchestration Pattern

The Ordering microservice uses integration events to coordinate complex workflows across services.

### Outbox Pattern and Integration Event Log

To ensure atomicity between database updates and event publishing, the `Ordering.API` uses an integration event log:

- `IIntegrationEventLogService` is registered to manage the log [src/Ordering.API/Extensions/Extensions.cs:24]().
- `OrderingIntegrationEventService` coordinates the saving of events in the same transaction as domain changes [src/Ordering.API/Extensions/Extensions.cs:26]().

### Database Migrations

Database migrations for services like Ordering are handled via a hosted service:

[src/Ordering.API/Extensions/Extensions.cs:21]() uses the `AddMigration` extension to register the `OrderingContext` for automatic migration and seeding during startup.

**Sources:** [src/Ordering.API/Extensions/Extensions.cs:21-26](), [src/Shared/MigrateDbContextExtensions.cs:10-21]()

---

# Page: AI Integration

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Directory.Build.props](Directory.Build.props)
- [nuget.config](nuget.config)
- [src/Basket.API/Extensions/Extensions.cs](src/Basket.API/Extensions/Extensions.cs)
- [src/Catalog.API/Catalog.API.csproj](src/Catalog.API/Catalog.API.csproj)
- [src/Catalog.API/Extensions/Extensions.cs](src/Catalog.API/Extensions/Extensions.cs)
- [src/Catalog.API/Services/CatalogAI.cs](src/Catalog.API/Services/CatalogAI.cs)
- [src/Catalog.API/appsettings.json](src/Catalog.API/appsettings.json)
- [src/WebApp/Components/Chatbot/ChatState.cs](src/WebApp/Components/Chatbot/ChatState.cs)
- [src/WebApp/Components/Chatbot/Chatbot.razor](src/WebApp/Components/Chatbot/Chatbot.razor)
- [src/WebApp/Components/Chatbot/Chatbot.razor.css](src/WebApp/Components/Chatbot/Chatbot.razor.css)
- [src/WebApp/Components/Chatbot/ShowChatbotButton.razor.css](src/WebApp/Components/Chatbot/ShowChatbotButton.razor.css)
- [src/WebApp/Extensions/Extensions.cs](src/WebApp/Extensions/Extensions.cs)
- [src/WebApp/WebApp.csproj](src/WebApp/WebApp.csproj)
- [src/WebApp/appsettings.json](src/WebApp/appsettings.json)
- [src/WebApp/wwwroot/chat.png](src/WebApp/wwwroot/chat.png)
- [src/Webhooks.API/Extensions/Extensions.cs](src/Webhooks.API/Extensions/Extensions.cs)
- [src/eShop.AppHost/Extensions.cs](src/eShop.AppHost/Extensions.cs)
- [src/eShop.AppHost/Program.cs](src/eShop.AppHost/Program.cs)
- [src/eShop.ServiceDefaults/Extensions.cs](src/eShop.ServiceDefaults/Extensions.cs)
- [src/eShop.ServiceDefaults/HttpClientExtensions.cs](src/eShop.ServiceDefaults/HttpClientExtensions.cs)

</details>



This document describes the AI-powered features integrated throughout the eShop reference application, including the conversational chatbot interface and semantic search capabilities. The AI integration leverages the `Microsoft.Extensions.AI` library to provide customers with intelligent assistance for product discovery, shopping cart management, and order inquiries.

For authentication and authorization patterns used by AI services, see [Authentication & Authorization](#5.3). For the catalog service that provides product data to AI features, see [Catalog API](#3.2).

## Purpose and Scope

The AI integration in eShop provides:
- **Conversational Chatbot**: An AI-powered customer service agent that helps users discover products, manage their shopping cart, and access account information.
- **Semantic Search**: Vector-based product search capabilities using embeddings stored in PostgreSQL with the `pgvector` extension.
- **Multi-Provider Support**: Flexible configuration supporting Ollama (local), OpenAI, and Azure OpenAI services via .NET Aspire.
- **Tool Integration**: AI functions that interact directly with business services for cart management and product search using C# function calling.

## AI Architecture Overview

The following diagram illustrates how the natural language interaction in the UI bridges to the backend code entities and AI providers.

```mermaid
graph TB
    subgraph "Natural Language Space (UI)"
        ChatbotRazor["Chatbot.razor<br/>InteractiveServer"]
        UserMsg["User Message<br/>'Find me a red tent'"]
    end
    
    subgraph "Code Entity Space (WebApp)"
        ChatState["ChatState.cs<br/>(Orchestrator)"]
        IChatClient["IChatClient<br/>(Microsoft.Extensions.AI)"]
        
        subgraph "Tools (Function Calling)"
            SearchCatalog["SearchCatalog()<br/>(AIFunction)"]
            AddToCart["AddToCart()<br/>(AIFunction)"]
            GetUserInfo["GetUserInfo()<br/>(AIFunction)"]
        end
    end
    
    subgraph "AI Provider Space"
        Ollama["Ollama API<br/>(llama3.1)"]
        OpenAI["OpenAI/Azure OpenAI<br/>(gpt-4o-mini)"]
    end

    subgraph "Backend Services"
        CatalogAPI["Catalog.API<br/>(ICatalogAI)"]
        PgVector["PostgreSQL<br/>(ankane/pgvector)"]
    end
    
    ChatbotRazor -- "AddUserMessageAsync" --> ChatState
    ChatState -- "GetResponseAsync" --> IChatClient
    IChatClient -- "REST/gRPC" --> Ollama
    IChatClient -- "REST" --> OpenAI
    
    ChatState -- "Tool Call" --> SearchCatalog
    SearchCatalog -- "GetCatalogItemsWithSemanticRelevance" --> CatalogAPI
    CatalogAPI -- "Vector Search" --> PgVector
```

**Sources:** [src/WebApp/Components/Chatbot/ChatState.cs:9-48](), [src/WebApp/Components/Chatbot/Chatbot.razor:1-13](), [src/eShop.AppHost/Program.cs:10-13]()

## Core AI Components

### ChatState Orchestrator

The `ChatState` class serves as the primary orchestrator for AI interactions, managing conversation flow and coordinating with business services. It is initialized in the `Chatbot.razor` component [src/WebApp/Components/Chatbot/Chatbot.razor:60-60]().

| Component | Purpose | Key Dependencies |
|-----------|---------|------------------|
| `ChatState` | AI conversation orchestrator | `IChatClient`, `ICatalogService`, `IBasketState` |
| `Messages` | Conversation history storage | `IList<ChatMessage>` |
| `ChatOptions` | AI function tool configuration | `AIFunctionFactory` |

The system initializes with a predefined system prompt that establishes the AI's role as an AdventureWorks customer service agent [src/WebApp/Components/Chatbot/ChatState.cs:52-60]().

### AI Function Tools (Function Calling)

The chatbot uses specialized C# methods registered as tools. The LLM decides when to invoke these based on user intent.

| Function | Code Entity | Purpose |
|----------|-------------|---------|
| `GetUserInfo` | `ChatState.GetUserInfo()` | Extracts user claims (name, address) from `ClaimsPrincipal` [src/WebApp/Components/Chatbot/ChatState.cs:97-115]() |
| `SearchCatalog` | `ChatState.SearchCatalog()` | Invokes semantic search via `CatalogService` [src/WebApp/Components/Chatbot/ChatState.cs:118-134]() |
| `AddToCart` | `ChatState.AddToCart()` | Adds items to `IBasketState` [src/WebApp/Components/Chatbot/ChatState.cs:137-153]() |
| `GetCartContents` | `ChatState.GetCartContents()` | Retrieves items from the Redis-backed basket [src/WebApp/Components/Chatbot/ChatState.cs:156-167]() |

**Sources:** [src/WebApp/Components/Chatbot/ChatState.cs:39-48]()

## AI Provider Configuration

The application uses .NET Aspire to orchestrate AI resources. Configuration is determined in `eShop.AppHost`.

### Aspire Orchestration
In `Program.cs`, developers can toggle between OpenAI and Ollama:
- **OpenAI**: Configured via `builder.AddOpenAI(...)` which sets up `chatModel` and `textEmbeddingModel` connection strings [src/eShop.AppHost/Extensions.cs:52-159]().
- **Ollama**: Configured via `builder.AddOllama(...)` which pulls the `llama3.1` (chat) and `all-minilm` (embedding) models [src/eShop.AppHost/Extensions.cs:164-181]().

### Service Registration
The `WebApp` registers AI services in `Extensions.cs`:
- It checks `OllamaEnabled` or the `chatModel` connection string [src/WebApp/Extensions/Extensions.cs:97-106]().
- It enables automatic function calling using `chatClientBuilder.UseFunctionInvocation()` [src/WebApp/Extensions/Extensions.cs:108-108]().

**Sources:** [src/eShop.AppHost/Program.cs:79-90](), [src/WebApp/Extensions/Extensions.cs:94-109]()

## Semantic Search & Vector Embeddings

The `Catalog.API` implements semantic search by converting product descriptions into vectors and performing similarity searches in PostgreSQL.

### Embedding Generation
The `CatalogAI` class handles the transformation of text to vectors:
- It uses `IEmbeddingGenerator<string, Embedding<float>>` [src/Catalog.API/Services/CatalogAI.cs:10-10]().
- It truncates or fits vectors to a fixed dimension (e.g., 384 for Ollama's `all-minilm`) [src/Catalog.API/Services/CatalogAI.cs:9-9]().
- Catalog items are stringified as `"{Name} {Description}"` before embedding [src/Catalog.API/Services/CatalogAI.cs:75-75]().

### Data Flow: Semantic Search
```mermaid
graph LR
    subgraph "Catalog.API Logic"
        API["ICatalogAI.GetEmbeddingAsync(text)"]
        EF["CatalogContext (EF Core)"]
    end

    subgraph "Database Layer"
        PG["PostgreSQL"]
        VectorExt["pgvector extension"]
    end

    API -- "Generate Vector" --> EF
    EF -- "ORDER BY <=> (Cosine Distance)" --> PG
    PG -- "Top N Results" --> API
```

**Sources:** [src/Catalog.API/Services/CatalogAI.cs:55-73](), [src/Catalog.API/Extensions/Extensions.cs:15-21]()

## Telemetry and Monitoring

AI operations are integrated into the system's OpenTelemetry dashboard:
- **OpenAI Tracing**: Enabled via `RuntimeHostConfigurationOption` in `Directory.Build.props` [Directory.Build.props:17-19]().
- **Logging**: `ChatState` logs the model ID being used at startup [src/WebApp/Components/Chatbot/ChatState.cs:33-36]().

## Error Handling

The system manages AI-specific failures gracefully:
- **Missing Configuration**: If no AI client is registered, the UI displays a prompt to configure OpenAI/Ollama [src/WebApp/Components/Chatbot/Chatbot.razor:28-31]().
- **Inference Errors**: Caught in `AddUserMessageAsync`, displaying a generic apology to the user while logging the specific exception [src/WebApp/Components/Chatbot/ChatState.cs:84-91]().
- **Auth Failures**: `AddToCart` specifically catches `RpcException` with `Unauthenticated` status to prompt the user to log in [src/WebApp/Components/Chatbot/ChatState.cs:145-148]().

**Sources:** [src/WebApp/Components/Chatbot/Chatbot.razor:56-66](), [src/WebApp/Components/Chatbot/ChatState.cs:78-91]()

---

# Page: Authentication & Authorization

# Authentication & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [nuget.config](nuget.config)
- [src/Basket.API/Extensions/Extensions.cs](src/Basket.API/Extensions/Extensions.cs)
- [src/Catalog.API/appsettings.json](src/Catalog.API/appsettings.json)
- [src/ClientApp/MauiProgram.cs](src/ClientApp/MauiProgram.cs)
- [src/ClientApp/Platforms/Android/AndroidManifest.xml](src/ClientApp/Platforms/Android/AndroidManifest.xml)
- [src/ClientApp/Platforms/Android/Resources/xml/network_security_config.xml](src/ClientApp/Platforms/Android/Resources/xml/network_security_config.xml)
- [src/ClientApp/Platforms/Android/WebAuthenticationCallbackActivity.cs](src/ClientApp/Platforms/Android/WebAuthenticationCallbackActivity.cs)
- [src/ClientApp/Services/Identity/IdentityMockService.cs](src/ClientApp/Services/Identity/IdentityMockService.cs)
- [src/ClientApp/Services/Identity/IdentityService.cs](src/ClientApp/Services/Identity/IdentityService.cs)
- [src/ClientApp/Services/Order/OrderMockService.cs](src/ClientApp/Services/Order/OrderMockService.cs)
- [src/ClientApp/Services/RequestProvider/RequestProvider.cs](src/ClientApp/Services/RequestProvider/RequestProvider.cs)
- [src/ClientApp/ViewModels/SettingsViewModel.cs](src/ClientApp/ViewModels/SettingsViewModel.cs)
- [src/ClientApp/Views/CatalogItemView.xaml](src/ClientApp/Views/CatalogItemView.xaml)
- [src/Identity.API/UsersSeed.cs](src/Identity.API/UsersSeed.cs)
- [src/Ordering.API/Apis/OrdersApi.cs](src/Ordering.API/Apis/OrdersApi.cs)
- [src/WebApp/Components/Chatbot/ChatState.cs](src/WebApp/Components/Chatbot/ChatState.cs)
- [src/WebApp/Components/Chatbot/Chatbot.razor](src/WebApp/Components/Chatbot/Chatbot.razor)
- [src/WebApp/Components/Pages/User/LogIn.razor](src/WebApp/Components/Pages/User/LogIn.razor)
- [src/WebApp/appsettings.json](src/WebApp/appsettings.json)
- [src/Webhooks.API/Extensions/Extensions.cs](src/Webhooks.API/Extensions/Extensions.cs)
- [src/eShop.ServiceDefaults/AuthenticationExtensions.cs](src/eShop.ServiceDefaults/AuthenticationExtensions.cs)
- [src/eShop.ServiceDefaults/Extensions.cs](src/eShop.ServiceDefaults/Extensions.cs)
- [src/eShop.ServiceDefaults/HttpClientExtensions.cs](src/eShop.ServiceDefaults/HttpClientExtensions.cs)

</details>



## Purpose and Scope

This document describes the authentication and authorization patterns used throughout the eShop application. It covers OpenID Connect (OIDC) authentication with Duende IdentityServer, token propagation between services via `HttpClientAuthorizationDelegatingHandler`, session management, and claim-based authorization within the Blazor WebApp and MAUI ClientApp.

For information about the Identity API service itself and user management, see [Identity API](#3.5).

---

## Authentication Architecture Overview

The eShop application uses a centralized authentication model based on OpenID Connect (OIDC) and OAuth2 protocols, implemented using Duende IdentityServer in the `Identity.API` project.

### System Authentication Flow

```mermaid
graph TB
    User["User/Browser"]
    WebApp["WebApp (Blazor Server)"]
    IdentityAPI["Identity.API (Duende IdentityServer)"]
    BasketAPI["Basket.API"]
    CatalogAPI["Catalog.API"]
    OrderingAPI["Ordering.API"]
    
    User -->|"1. Navigate to protected resource"| WebApp
    WebApp -->|"2. Redirect to /connect/authorize"| IdentityAPI
    IdentityAPI -->|"3. Login page"| User
    User -->|"4. Enter credentials"| IdentityAPI
    IdentityAPI -->|"5. Authorization code"| WebApp
    WebApp -->|"6. Exchange code for tokens"| IdentityAPI
    IdentityAPI -->|"7. access_token + id_token"| WebApp
    WebApp -->|"8. Store tokens in cookie"| User
    
    WebApp -->|"Bearer token"| BasketAPI
    WebApp -->|"Bearer token"| OrderingAPI
    WebApp -->|"No auth required"| CatalogAPI
    
    style IdentityAPI stroke-dasharray: 5 5
```

**Sources:** [src/Identity.API/UsersSeed.cs:4-97](), [src/WebApp/appsettings.json:12]()

### Key Components

| Component | Role | Implementation |
|-----------|------|----------------|
| `Identity.API` | Authentication server | Duende IdentityServer with ASP.NET Core Identity |
| `WebApp` | Relying party (client) | Blazor Server with OIDC middleware |
| `HttpClientAuthorizationDelegatingHandler` | Token propagation | Attaches Bearer tokens to outgoing HTTP requests |
| `IdentityService` (ClientApp) | MAUI Auth Client | Uses `IdentityModel.OidcClient` for native auth |

**Sources:** [src/ClientApp/Services/Identity/IdentityService.cs:9-153](), [src/eShop.ServiceDefaults/AuthenticationExtensions.cs:1-20]()

---

## WebApp Authentication Configuration

The WebApp uses cookie authentication and OpenID Connect. The configuration is established in the `AddDefaultAuthentication` extension method provided by the service defaults.

### Blazor Authentication Integration

The WebApp integrates authentication with Blazor Server using interactive server rendering. The `AuthenticationStateProvider` is used to access user data within Razor components.

```mermaid
graph LR
    subgraph "WebApp Code Entities"
        ASP["AuthenticationStateProvider"]
        CS["ChatState"]
        CB["Chatbot.razor"]
    end
    
    CB -- "GetAuthenticationStateAsync" --> ASP
    ASP -- "ClaimsPrincipal" --> CB
    CB -- "Initialize" --> CS
    CS -- "Extract Claims" --> UserInfo["GetUserInfo()"]
```

**Sources:** [src/WebApp/Components/Chatbot/Chatbot.razor:10-60](), [src/WebApp/Components/Chatbot/ChatState.cs:19-31]()

In `Chatbot.razor`, the authentication state is retrieved during initialization:
- `AuthenticationState auth = await AuthenticationStateProvider.GetAuthenticationStateAsync();` [src/WebApp/Components/Chatbot/Chatbot.razor:59]()
- The `auth.User` (a `ClaimsPrincipal`) is passed to the `ChatState` constructor [src/WebApp/Components/Chatbot/Chatbot.razor:60]().

---

## Mobile Client Authentication (MAUI)

The MAUI `ClientApp` implements native authentication using the `IdentityService`.

### Native Auth Flow

The `IdentityService` manages the OIDC lifecycle for the mobile application:

1.  **Sign In**: Uses `OidcClient.LoginAsync` to initiate the browser-based flow [src/ClientApp/Services/Identity/IdentityService.cs:22-43]().
2.  **Token Storage**: Tokens (Access, ID, and Refresh) are stored via `ISettingsService` [src/ClientApp/Services/Identity/IdentityService.cs:31-40]().
3.  **Token Refresh**: The `GetAuthTokenAsync` method automatically refreshes the access token if it is within 5 minutes of expiration [src/ClientApp/Services/Identity/IdentityService.cs:98-131]().

### Configuration in ClientApp

The `OidcClientOptions` are configured with specific scopes for eShop services:
- `Scope = "openid profile basket orders offline_access"` [src/ClientApp/Services/Identity/IdentityService.cs:140]().

**Sources:** [src/ClientApp/Services/Identity/IdentityService.cs:133-152](), [src/ClientApp/ViewModels/SettingsViewModel.cs:129-140]()

---

## Token Propagation

The eShop application uses a delegating handler pattern to automatically propagate authentication tokens from clients to backend APIs.

### HttpClientAuthorizationDelegatingHandler

This handler is responsible for attaching Bearer tokens to outgoing HTTP requests. It is typically registered in the `HttpClient` pipeline.

1.  **Token Retrieval**: Accesses the current security context to find the `access_token`.
2.  **Header Injection**: Adds the `Authorization: Bearer {token}` header to the `HttpRequestMessage`.

**Sources:** [src/eShop.ServiceDefaults/HttpClientExtensions.cs:1-50]()

### Usage in Backend Services

Backend services like `Basket.API` and `Ordering.API` are configured to require authentication.

- **Basket.API**: Adds default authentication in `AddApplicationServices` [src/Basket.API/Extensions/Extensions.cs:12]().
- **Ordering.API**: Uses the `IdentityService` to identify the user for queries like `GetOrdersByUserAsync` [src/Ordering.API/Apis/OrdersApi.cs:93-98]().

---

## Claims and Authorization

The eShop uses claims-based authorization to personalize the experience and secure endpoints.

### User Claim Extraction

The `ChatState` class demonstrates how claims are extracted from the `ClaimsPrincipal` to provide context to the AI model:

| Claim Type | Mapping in `GetUserInfo` |
| :--- | :--- |
| `name` | Name |
| `last_name` | LastName |
| `address_street` | Street |
| `address_city` | City |
| `email` | Email |

**Sources:** [src/WebApp/Components/Chatbot/ChatState.cs:97-115]()

### Claim-Based Logic in Ordering

In `OrdersApi.cs`, the user's identity is extracted to filter data:
- `var userId = services.IdentityService.GetUserIdentity();` [src/Ordering.API/Apis/OrdersApi.cs:95]()
- This `userId` is then used to query orders specific to that user [src/Ordering.API/Apis/OrdersApi.cs:96]().

---

## Data Seeding and Development

For development and testing, the `Identity.API` seeds default users via `UsersSeed`.

| Username | Email | Password | Role/Notes |
| :--- | :--- | :--- | :--- |
| `alice` | AliceSmith@email.com | Pass123$ | Default test user with address in Redmond [src/Identity.API/UsersSeed.cs:8-31]() |
| `bob` | BobSmith@email.com | Pass123$ | Default test user [src/Identity.API/UsersSeed.cs:53-76]() |

**Sources:** [src/Identity.API/UsersSeed.cs:1-98]()

---

## Authentication Flow Summary

### Native Mobile Request Flow

```mermaid
sequenceDiagram
    participant UI as SettingsViewModel
    participant IS as IdentityService
    participant OIDC as OidcClient
    participant API as Ordering.API
    
    UI->>IS: GetAuthTokenAsync()
    IS->>IS: Check token expiration
    alt Token Expired
        IS->>OIDC: RefreshTokenAsync(refreshToken)
        OIDC-->>IS: New Tokens
        IS->>IS: Save New Tokens
    end
    IS-->>UI: accessToken
    UI->>API: GET /api/orders (Authorization: Bearer accessToken)
```

**Sources:** [src/ClientApp/Services/Identity/IdentityService.cs:98-131](), [src/Ordering.API/Apis/OrdersApi.cs:13-17]()

---

# Page: OpenAPI & API Versioning

# OpenAPI & API Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.spectral.yml](.spectral.yml)
- [src/Catalog.API/Catalog.API.http](src/Catalog.API/Catalog.API.http)
- [src/Catalog.API/Model/PaginationRequest.cs](src/Catalog.API/Model/PaginationRequest.cs)
- [src/Catalog.API/Program.cs](src/Catalog.API/Program.cs)
- [src/Ordering.API/Program.cs](src/Ordering.API/Program.cs)
- [src/Webhooks.API/Program.cs](src/Webhooks.API/Program.cs)
- [src/eShop.ServiceDefaults/OpenApi.Extensions.cs](src/eShop.ServiceDefaults/OpenApi.Extensions.cs)
- [src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs](src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs)
- [src/eShop.ServiceDefaults/eShop.ServiceDefaults.csproj](src/eShop.ServiceDefaults/eShop.ServiceDefaults.csproj)

</details>



This document describes the OpenAPI documentation system and API versioning strategy in the eShop reference application. It covers how API documentation is automatically generated, how multiple API versions coexist, security scheme definitions, and the interactive Scalar UI explorer.

For information about Authentication and Authorization mechanisms, see page [5.3]().

## Overview

The eShop application uses OpenAPI 3.1 to automatically generate interactive API documentation. The system supports side-by-side API versioning (v1 and v2), allowing clients to consume different API versions concurrently while the system evolves. OpenAPI configuration is centralized in the `eShop.ServiceDefaults` project via extension methods and applied consistently across all microservices.

API versioning enables backward compatibility as APIs evolve. For example, the Catalog API exposes both v1 and v2 endpoints with different URL patterns and parameter structures.

### OpenAPI Configuration Flow

```mermaid
graph TD
    subgraph "eShop.ServiceDefaults"
        AddDefaultOpenApi["AddDefaultOpenApi()"]
        UseDefaultOpenApi["UseDefaultOpenApi()"]
        AddOpenApi["apiVersioning.AddOpenApi()"]
        
        AddDefaultOpenApi --> AddOpenApi
        
        AddOpenApi --> ApplyApiVersionInfo["ApplyApiVersionInfo()"]
        AddOpenApi --> ApplySecuritySchemeDefinitions["ApplySecuritySchemeDefinitions()"]
        AddOpenApi --> ApplyAuthorizationChecks["ApplyAuthorizationChecks()"]
        
        UseDefaultOpenApi --> MapOpenApi["app.MapOpenApi().WithDocumentPerVersion()"]
        UseDefaultOpenApi --> MapScalarApiReference["app.MapScalarApiReference()"]
    end

    subgraph "Catalog.API/Program.cs"
        ProgramCs["var withApiVersioning = builder.Services.AddApiVersioning()"]
        BuilderAddDefaultOpenApi["builder.AddDefaultOpenApi(withApiVersioning)"]
        AppUseDefaultOpenApi["app.UseDefaultOpenApi()"]
        
        ProgramCs --> BuilderAddDefaultOpenApi
        BuilderAddDefaultOpenApi --> AddDefaultOpenApi
        AppUseDefaultOpenApi --> UseDefaultOpenApi
    end
    
    subgraph "Generated Endpoints"
        MapOpenApi --> OpenApiV1["/openapi/v1.json"]
        MapOpenApi --> OpenApiV2["/openapi/v2.json"]
        MapScalarApiReference --> ScalarUI["/scalar/v1"]
    end
```

Sources: [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:14-86](), [src/Catalog.API/Program.cs:7-23]()

## Configuration Components

The OpenAPI implementation in eShop consists of several key components:

1. **Extension Methods** - Centralized configuration in ServiceDefaults.
2. **API Versioning Integration** - Version-specific documentation for API endpoints using `Asp.Versioning`.
3. **Scalar UI** - An interactive API reference for exploring endpoints in development.
4. **Security Definitions** - OAuth2 integration for authorized API access.
5. **Document and Operation Transformers** - Customizing OpenAPI documents and operations.

### Extension Methods

OpenAPI configuration is implemented through extension methods in `eShop.ServiceDefaults`:

| Method | File | Purpose |
|--------|------|---------|
| `AddDefaultOpenApi()` | `OpenApi.Extensions.cs` | Registers OpenAPI services and configures `AddOpenApi` with transformers. |
| `UseDefaultOpenApi()` | `OpenApi.Extensions.cs` | Configures middleware to serve OpenAPI docs and Scalar UI. |
| `ApplyApiVersionInfo()` | `OpenApiOptionsExtensions.cs` | Adds version, title, and description to the OpenAPI document. |
| `ApplySecuritySchemeDefinitions()` | `OpenApiOptionsExtensions.cs` | Adds OAuth2 security scheme to the document components. |
| `ApplyAuthorizationChecks()` | `OpenApiOptionsExtensions.cs` | Adds 401/403 responses and security requirements to protected operations. |
| `ApplyOperationDeprecatedStatus()` | `OpenApiOptionsExtensions.cs` | Marks operations as deprecated if they have the `[Obsolete]` attribute. |
| `ApplyApiVersionDescription()` | `OpenApiOptionsExtensions.cs` | Configures the `api-version` parameter example and default values. |

Sources: [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:14-86](), [src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs:16-165]()

## Service Registration

To add OpenAPI support to a service, you need to make two calls in your `Program.cs` file:

1. **Service Registration**: Call `AddDefaultOpenApi()` during service configuration, passing the `IApiVersioningBuilder`.
2. **Middleware Registration**: Call `UseDefaultOpenApi()` after building the application.

Example from Catalog API:
[src/Catalog.API/Program.cs:7-23]()

```csharp
var withApiVersioning = builder.Services.AddApiVersioning(options =>
{
    options.ReportApiVersions = true;
});

builder.AddDefaultOpenApi(withApiVersioning);

var app = builder.Build();
// ...
app.UseDefaultOpenApi();
```

## API Versioning Strategy

eShop uses the `Asp.Versioning` library to implement side-by-side API versioning. Each API version has independent routes and OpenAPI documentation. The version is specified via the query string parameter `api-version`.

### Version Configuration

The `AddDefaultOpenApi` method configures the API Explorer to use the `vVVV` group name format (e.g., "v1", "v2").

Sources: [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:68-72]()

### Catalog API Versioning

The Catalog API supports both v1 and v2. The implementation details for specific routes are documented in the Catalog API section (3.2), but the versioning is enforced at the endpoint mapping level.

| Endpoint | V1 Route Example | V2 Route Example |
|----------|------------------|------------------|
| List Items | `/api/catalog/items?api-version=1.0` | `/api/catalog/items?api-version=2.0` |
| Get Spec | `/openapi/v1.json` | `/openapi/v2.json` |

Sources: [src/Catalog.API/Catalog.API.http:4-32]()

## Security Scheme Definition

OpenAPI documents include OAuth2 security scheme definitions. The `SecuritySchemeDefinitionsTransformer` class reads configuration from the "Identity" section and adds security definitions to each OpenAPI document.

### Security Scheme Configuration

```mermaid
graph TD
    subgraph "appsettings.json"
        IdentityConfig["Identity:Url"]
        ScopesConfig["Identity:Scopes"]
    end
    
    subgraph "SecuritySchemeDefinitionsTransformer"
        TransformAsync["TransformAsync()"]
        ReadConfig["Read Identity configuration"]
        CreateScheme["Create OpenApiSecurityScheme (OAuth2)"]
        AddToDocument["document.Components.SecuritySchemes.Add('oauth2', scheme)"]
        
        TransformAsync --> ReadConfig
        ReadConfig --> CreateScheme
        CreateScheme --> AddToDocument
    end
    
    subgraph "Generated OpenAPI Document"
        ComponentsSecuritySchemes["components/securitySchemes/oauth2"]
        ImplicitFlow["flows/implicit"]
        AuthUrl["authorizationUrl: {identityUrl}/connect/authorize"]
        
        ComponentsSecuritySchemes --> ImplicitFlow
        ImplicitFlow --> AuthUrl
    end
    
    IdentityConfig --> ReadConfig
    ScopesConfig --> ReadConfig
    AddToDocument --> ComponentsSecuritySchemes
```

Sources: [src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs:167-192]()

The security scheme currently uses the OAuth2 Implicit flow. When an endpoint has `IAuthorizeData` (e.g., `[Authorize]`) metadata, the `ApplyAuthorizationChecks` transformer adds 401/403 responses and links the operation to the "oauth2" security requirement.

Sources: [src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs:110-134]()

## OpenAPI Transformers

The system uses transformers to customize the generated OpenAPI documents. Transformers are registered in `AddDefaultOpenApi` and execute during document generation:

| Transformer Method | Transformer Type | Purpose |
|-------------------|------------------|---------|
| `ApplyApiVersionInfo` | Document | Sets `document.Info.Version`, `Title`, and `Description` (including sunset policies). |
| `ApplySecuritySchemeDefinitions` | Document | Adds the OAuth2 security scheme to `Components`. |
| `ApplyAuthorizationChecks` | Operation | Adds 401/403 responses and security requirements to authorized endpoints. |
| `ApplyOperationDeprecatedStatus` | Operation | Sets `operation.Deprecated` based on `ObsoleteAttribute`. |
| `ApplyApiVersionDescription` | Operation | Configures the `api-version` parameter example value. |

Sources: [src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs:16-165]()

## Scalar UI - Interactive API Explorer

In development environments, eShop serves an interactive API explorer using Scalar UI.

### Scalar Configuration

The `UseDefaultOpenApi` method maps the Scalar API reference. It iterates through all discovered API versions and adds them to the Scalar UI.

Sources: [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:26-42]()

```csharp
if (app.Environment.IsDevelopment())
{
    var descriptions = app.DescribeApiVersions();
    var defaultDocument = descriptions.Count > 0 ? descriptions[^1].GroupName : "v1";

    app.MapScalarApiReference(options =>
    {
        options.DefaultFonts = false;
        foreach (var description in descriptions)
        {
            options.AddDocument(description.GroupName, description.GroupName, isDefault: description.GroupName == defaultDocument);
        }
    });
    app.MapGet("/", () => Results.Redirect($"/scalar/{defaultDocument}")).ExcludeFromDescription();
}
```

This configuration ensures that navigating to the root URL of a microservice in development redirects the user to the Scalar documentation for the latest API version.

Sources: [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:31-41]()

## Implementation Workflow

The following diagram illustrates how OpenAPI and Versioning are initialized in a service:

```mermaid
sequenceDiagram
    participant Program as "Program.cs"
    participant Versioning as "Asp.Versioning"
    participant Extensions as "OpenApi.Extensions"
    participant Transformers as "OpenApiOptionsExtensions"
    
    Program->>Versioning: AddApiVersioning()
    Program->>Extensions: AddDefaultOpenApi(apiVersioning)
    Extensions->>Versioning: AddApiExplorer(GroupNameFormat = 'v'VVV)
    Extensions->>Versioning: AddOpenApi(options)
    
    Note over Extensions, Transformers: Registering Transformers
    Extensions->>Transformers: ApplyApiVersionInfo()
    Extensions->>Transformers: ApplySecuritySchemeDefinitions()
    Extensions->>Transformers: ApplyAuthorizationChecks()
    
    Program->>Program: builder.Build()
    Program->>Extensions: UseDefaultOpenApi()
    Extensions->>Program: MapOpenApi().WithDocumentPerVersion()
    Extensions->>Program: MapScalarApiReference()
```

Sources: [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:14-86](), [src/Catalog.API/Program.cs:7-23]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [nuget.config](nuget.config)
- [src/Basket.API/Extensions/Extensions.cs](src/Basket.API/Extensions/Extensions.cs)
- [src/Basket.API/appsettings.json](src/Basket.API/appsettings.json)
- [src/Catalog.API/appsettings.json](src/Catalog.API/appsettings.json)
- [src/Identity.API/Configuration/Config.cs](src/Identity.API/Configuration/Config.cs)
- [src/Identity.API/appsettings.json](src/Identity.API/appsettings.json)
- [src/Ordering.API/appsettings.json](src/Ordering.API/appsettings.json)
- [src/WebApp/Components/Chatbot/ChatState.cs](src/WebApp/Components/Chatbot/ChatState.cs)
- [src/WebApp/Components/Chatbot/Chatbot.razor](src/WebApp/Components/Chatbot/Chatbot.razor)
- [src/WebApp/appsettings.json](src/WebApp/appsettings.json)
- [src/WebhookClient/appsettings.json](src/WebhookClient/appsettings.json)
- [src/Webhooks.API/Extensions/Extensions.cs](src/Webhooks.API/Extensions/Extensions.cs)
- [src/eShop.AppHost/appsettings.json](src/eShop.AppHost/appsettings.json)
- [src/eShop.ServiceDefaults/Extensions.cs](src/eShop.ServiceDefaults/Extensions.cs)
- [src/eShop.ServiceDefaults/HttpClientExtensions.cs](src/eShop.ServiceDefaults/HttpClientExtensions.cs)

</details>



## Purpose and Scope

This document describes the configuration management strategy in the eShop application, including the structure of `appsettings.json` files, connection string management, EventBus subscription configuration, and how .NET Aspire orchestrates configuration across services. This covers configuration patterns, service-specific settings, and environment-specific overrides.

For authentication and authorization configuration, see [Authentication & Authorization](#5.3). For the Aspire orchestration and service registration, see [Application Host & Orchestration](#3.1). For API documentation configuration, see [OpenAPI & API Versioning](#5.4).

## Configuration Architecture

The eShop application uses a multi-layered configuration system that combines standard ASP.NET Core configuration with .NET Aspire orchestration:

```mermaid
graph TB
    subgraph "Configuration Sources"
        AppSettings["appsettings.json<br/>(each service)"]
        EnvSettings["appsettings.{Environment}.json"]
        EnvVars["Environment Variables"]
        AspireConfig["Aspire Service Discovery"]
        UserSecrets["User Secrets<br/>(Development)"]
    end
    
    subgraph "Aspire AppHost"
        AppHost["eShop.AppHost/Program.cs"]
        ResourceConfig["AddPostgres<br/>AddRedis<br/>AddRabbitMQ"]
    end
    
    subgraph "Service Configuration"
        CatalogAPI["Catalog.API"]
        OrderingAPI["Ordering.API"]
        BasketAPI["Basket.API"]
        WebApp["WebApp"]
        IdentityAPI["Identity.API"]
    end
    
    subgraph "Configuration Binding"
        OptionsPattern["IOptions<T><br/>IConfiguration"]
        ConnectionStrings["ConnectionStrings"]
        EventBusConfig["EventBus Settings"]
    end
    
    AppSettings -->|base| OptionsPattern
    EnvSettings -->|override| OptionsPattern
    EnvVars -->|override| OptionsPattern
    UserSecrets -->|dev override| OptionsPattern
    
    AppHost -->|orchestrates| ResourceConfig
    ResourceConfig -->|injects| ConnectionStrings
    AspireConfig -->|service discovery| ConnectionStrings
    
    OptionsPattern -->|binds to| CatalogAPI
    OptionsPattern -->|binds to| OrderingAPI
    OptionsPattern -->|binds to| BasketAPI
    OptionsPattern -->|binds to| WebApp
    OptionsPattern -->|binds to| IdentityAPI
    
    ConnectionStrings -->|configures| CatalogAPI
    ConnectionStrings -->|configures| OrderingAPI
    ConnectionStrings -->|configures| BasketAPI
    EventBusConfig -->|configures| CatalogAPI
    EventBusConfig -->|configures| OrderingAPI
```

**Sources:** [src/WebApp/appsettings.json:1-13](), [src/Catalog.API/appsettings.json:1-27](), [src/eShop.AppHost/appsettings.json:1-12]()

## Configuration File Structure

Each service in the eShop application maintains its own `appsettings.json` file with a consistent structure:

### Standard Configuration Sections

| Section | Purpose | Example Services |
|---------|---------|------------------|
| `Logging` | Log level configuration for different namespaces | All services |
| `AllowedHosts` | HTTP Host header validation | WebApp, Ordering.API |
| `ConnectionStrings` | Database and infrastructure connections | Catalog.API, Ordering.API, AppHost |
| `EventBus` | RabbitMQ subscription configuration | All event-driven services |
| `OpenApi` | API documentation metadata | Catalog.API, Ordering.API, Basket.API |
| Service-specific options | Feature flags and service settings | `CatalogOptions`, `SessionCookieLifetimeMinutes` |

### Catalog.API Configuration

The Catalog.API demonstrates the typical configuration structure:

```mermaid
graph LR
    subgraph "Catalog.API/appsettings.json"
        Logging["Logging<br/>LogLevel settings"]
        OpenApi["OpenApi<br/>Document metadata<br/>Title, Description, Version"]
        ConnectionStrings["ConnectionStrings<br/>EventBus: amqp://localhost"]
        EventBus["EventBus<br/>SubscriptionClientName: Catalog"]
        CatalogOptions["CatalogOptions<br/>UseCustomizationData: false"]
    end
    
    Logging -->|configures| ILogger
    OpenApi -->|configures| SwaggerGen
    ConnectionStrings -->|provides| RabbitMQConnection
    EventBus -->|configures| EventBusSubscriptions
    CatalogOptions -->|binds to| CatalogOptionsClass
```

**Sources:** [src/Catalog.API/appsettings.json:1-27]()

## Logging Configuration

All services use a consistent logging configuration pattern:

```mermaid
graph TB
    subgraph "Logging Configuration"
        DefaultLevel["Default: Information"]
        AspNetCoreLevel["Microsoft.AspNetCore: Warning"]
    end
    
    subgraph "Applied To"
        AppLogs["Application Logs"]
        FrameworkLogs["Framework Logs"]
    end
    
    DefaultLevel -->|applies to| AppLogs
    AspNetCoreLevel -->|applies to| FrameworkLogs
    
    subgraph "OpenTelemetry Integration"
        ServiceDefaults["ServiceDefaults.Extensions"]
        OTELExporter["OTLP Exporter"]
    end
    
    AppLogs -->|forwarded to| ServiceDefaults
    FrameworkLogs -->|forwarded to| ServiceDefaults
    ServiceDefaults -->|exports| OTELExporter
```

The `Logging` section in [src/Catalog.API/appsettings.json:2-7]() and [src/WebApp/appsettings.json:2-7]() sets `Default` to `Information` and `Microsoft.AspNetCore` to `Warning`, reducing noise from framework components while capturing application-level events.

**Sources:** [src/Catalog.API/appsettings.json:2-7](), [src/WebApp/appsettings.json:2-7](), [src/eShop.ServiceDefaults/Extensions.cs:52-56]()

## Connection String Management

Connection strings are managed through a combination of `appsettings.json` and Aspire orchestration:

### EventBus Connection String

The `ConnectionStrings:EventBus` setting in [src/Catalog.API/appsettings.json:18-20]() specifies the RabbitMQ connection:

```json
"ConnectionStrings": {
  "EventBus": "amqp://localhost"
}
```

This local development default is overridden by Aspire in the AppHost, which injects the actual RabbitMQ connection string based on the orchestrated container.

### Database and AI Connection Strings

Database connections (PostgreSQL for Catalog, Ordering, Identity, Webhooks; Redis for Basket) and AI service endpoints (OpenAI) are orchestrated by Aspire.

```mermaid
graph TB
    subgraph "AppHost Resource Registration"
        PostgresResource["builder.AddPostgres('postgres')"]
        RedisResource["builder.AddRedis('redis')"]
        RabbitResource["builder.AddRabbitMQ('eventbus')"]
        OpenAIResource["builder.AddAzureOpenAI('openai')"]
    end
    
    subgraph "Service References"
        CatalogDB["catalogApi.WithReference(postgres)"]
        OrderingDB["orderingApi.WithReference(postgres)"]
        BasketRedis["basketApi.WithReference(redis)"]
        CatalogEventBus["catalogApi.WithReference(eventbus)"]
        WebAppAI["webApp.WithReference(openai)"]
    end
    
    PostgresResource -->|injects connection string| CatalogDB
    PostgresResource -->|injects connection string| OrderingDB
    RedisResource -->|injects connection string| BasketRedis
    RabbitResource -->|injects connection string| CatalogEventBus
    OpenAIResource -->|injects endpoint/key| WebAppAI
    
    subgraph "Runtime Configuration"
        EnvVarInjection["Environment Variable Injection"]
        ServiceDiscovery["Service Discovery URLs"]
    end
    
    CatalogDB -->|runtime| EnvVarInjection
    OrderingDB -->|runtime| EnvVarInjection
    BasketRedis -->|runtime| ServiceDiscovery
```

**Sources:** [src/Catalog.API/appsettings.json:18-20](), [src/eShop.AppHost/appsettings.json:9-11]()

## EventBus Subscription Configuration

Each service that participates in event-driven communication must configure a unique `SubscriptionClientName` in the `EventBus` section:

### Subscription Client Names

| Service | SubscriptionClientName | Purpose |
|---------|------------------------|---------|
| Catalog.API | `Catalog` | Receives order-related events |
| Ordering.API | `Ordering` | Publishes and receives order lifecycle events |
| Basket.API | (implicitly configured) | Receives order started events |
| WebApp | `Ordering.webapp` | Receives order status change events for UI updates |
| Webhooks.API | `Webhooks` | Receives events to trigger webhook notifications |

Example from Catalog.API [src/Catalog.API/appsettings.json:21-23]():

```json
"EventBus": {
  "SubscriptionClientName": "Catalog"
}
```

Example from WebApp [src/WebApp/appsettings.json:9-11]():

```json
"EventBus": {
  "SubscriptionClientName": "Ordering.webapp"
}
```

These client names become RabbitMQ queue names, ensuring each service receives its own copy of relevant events. Services like Basket.API register subscriptions programmatically in code [src/Basket.API/Extensions/Extensions.cs:18-20]().

**Sources:** [src/Catalog.API/appsettings.json:21-23](), [src/WebApp/appsettings.json:9-11](), [src/Ordering.API/appsettings.json:26-28](), [src/Basket.API/Extensions/Extensions.cs:18-20]()

## OpenAPI Configuration

Services exposing HTTP APIs include OpenAPI metadata in their configuration:

```mermaid
graph TB
    subgraph "OpenAPI Configuration Schema"
        EndpointName["OpenApi.Endpoint.Name"]
        DocumentTitle["OpenApi.Document.Title"]
        DocumentDesc["OpenApi.Document.Description"]
        DocumentVersion["OpenApi.Document.Version"]
    end
    
    subgraph "Catalog.API OpenAPI Config"
        CatalogName["Catalog.API V1"]
        CatalogTitle["eShop - Catalog HTTP API"]
        CatalogDesc["Data-Driven/CRUD microservice"]
        CatalogVersion["v1"]
    end
    
    EndpointName -->|value| CatalogName
    DocumentTitle -->|value| CatalogTitle
    DocumentDesc -->|value| CatalogDesc
    DocumentVersion -->|value| CatalogVersion
    
    subgraph "Runtime Usage"
        SwaggerGen["AddOpenApi extension"]
        ScalarUI["MapScalarApiReference"]
    end
    
    CatalogTitle -->|configures| SwaggerGen
    CatalogDesc -->|configures| SwaggerGen
    CatalogVersion -->|configures| SwaggerGen
    SwaggerGen -->|generates| ScalarUI
```

The configuration at [src/Catalog.API/appsettings.json:8-17]() provides:
- `Endpoint.Name`: Display name for the API endpoint
- `Document.Title`: Title in the OpenAPI specification
- `Document.Description`: Description of the API's purpose
- `Document.Version`: API version (supports versioning strategy)

**Sources:** [src/Catalog.API/appsettings.json:8-17](), [src/Ordering.API/appsettings.json:9-22]()

## Service-Specific Configuration Options

### CatalogOptions

The `CatalogOptions` section in [src/Catalog.API/appsettings.json:24-26]() controls feature flags:

```json
"CatalogOptions": {
  "UseCustomizationData": false
}
```

The `UseCustomizationData` flag determines whether to seed the catalog database with sample customization data during startup.

### Identity and Auth Configuration

The Identity API uses settings for token lifetimes [src/Identity.API/appsettings.json:10-11]() and defines client configurations programmatically, often reading callback URLs from `IConfiguration` [src/Identity.API/Configuration/Config.cs:54-57]().

### WebApp AI Configuration

The Chatbot component in the WebApp checks for the presence of an `IChatClient` in the service provider. If missing, it displays a configuration warning [src/WebApp/Components/Chatbot/Chatbot.razor:28-31]().

**Sources:** [src/Catalog.API/appsettings.json:24-26](), [src/WebApp/appsettings.json:12](), [src/Identity.API/appsettings.json:10-11](), [src/WebApp/Components/Chatbot/Chatbot.razor:56-65]()

## Configuration Binding Patterns

Services use the ASP.NET Core Options pattern to bind configuration to strongly-typed classes. Additionally, shared libraries like `eShop.ServiceDefaults` provide extension methods to configure common concerns like OpenTelemetry and Service Discovery.

```mermaid
graph LR
    subgraph "Configuration Source"
        AppSettings["appsettings.json<br/>CatalogOptions section"]
    end
    
    subgraph "Options Class"
        CatalogOptionsClass["CatalogOptions.cs<br/>UseCustomizationData property"]
    end
    
    subgraph "Dependency Injection"
        ConfigureServices["builder.Services.Configure<CatalogOptions>"]
        IOptions["IOptions<CatalogOptions>"]
    end
    
    subgraph "Usage in Services"
        CatalogService["CatalogService constructor<br/>IOptions<CatalogOptions> options"]
        FeatureCheck["if options.Value.UseCustomizationData"]
    end
    
    AppSettings -->|reads| ConfigureServices
    ConfigureServices -->|registers| IOptions
    IOptions -->|injected into| CatalogService
    CatalogService -->|accesses| FeatureCheck
```

**Sources:** [src/Catalog.API/appsettings.json:24-26](), [src/eShop.ServiceDefaults/Extensions.cs:16-32]()

## Aspire-Managed Configuration

.NET Aspire in the AppHost project manages infrastructure configuration centrally. It handles the injection of connection strings and OTLP endpoints for OpenTelemetry [src/eShop.ServiceDefaults/Extensions.cs:87-94]().

**Sources:** [src/eShop.ServiceDefaults/Extensions.cs:87-94](), [src/eShop.AppHost/appsettings.json:9-11]()

## Environment-Specific Configuration

The configuration system supports environment-specific overrides. For instance, OpenTelemetry tracing uses an `AlwaysOnSampler` only when `builder.Environment.IsDevelopment()` is true [src/eShop.ServiceDefaults/Extensions.cs:68-72]().

**Sources:** [src/eShop.ServiceDefaults/Extensions.cs:68-72](), [src/eShop.ServiceDefaults/Extensions.cs:115-125]()

## Configuration Security Considerations

Sensitive configuration such as AI API keys or database passwords should never be committed to source control. The `.gitignore` file explicitly excludes `.env` files and user-specific configuration [src/.gitignore:7-12]().

**Sources:** [src/.gitignore:7-12](), [src/eShop.AppHost/appsettings.json:10]()

## Configuration Validation

The application uses various mechanisms to ensure configuration is valid at runtime:
- **Health Checks**: `AddDefaultHealthChecks` registers a "self" check [src/eShop.ServiceDefaults/Extensions.cs:99-106]().
- **AI Check**: The `Chatbot.razor` component validates the availability of `IChatClient` [src/WebApp/Components/Chatbot/Chatbot.razor:56-65]().
- **Service Discovery**: The `AddServiceDefaults` method configures HTTP clients to use service discovery by default [src/eShop.ServiceDefaults/Extensions.cs:22-29]().

**Sources:** [src/eShop.ServiceDefaults/Extensions.cs:99-106](), [src/WebApp/Components/Chatbot/Chatbot.razor:56-65](), [src/eShop.ServiceDefaults/Extensions.cs:22-29]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Directory.Build.props](tests/Directory.Build.props)
- [tests/README.md](tests/README.md)

</details>



## Purpose and Scope

This document provides an overview of the comprehensive testing strategy implemented in the eShop reference application. The testing approach consists of three distinct layers: unit tests for isolated domain logic validation, functional tests for API integration testing using .NET Aspire orchestration, and end-to-end tests using Playwright for complete user flow validation.

The testing strategy ensures system reliability through:
- **Unit Testing** - Isolated testing of domain aggregates, business rules, and service logic (see [Unit Testing](#6.1))
- **Functional Testing** - API endpoint validation with real infrastructure dependencies orchestrated by .NET Aspire (see [Functional Testing](#6.2))
- **End-to-End Testing** - Browser-based testing of complete user workflows using Playwright (see [End-to-End Testing](#6.3))

For information about the overall application architecture, see [Architecture Overview](#1.1). For details about specific microservices being tested, see [Backend Services](#3).

## Testing Architecture Overview

The eShop application implements a three-tier testing strategy that validates the system at different levels of granularity. Each tier uses specialized testing infrastructure appropriate to its scope, from isolated unit tests to full end-to-end browser automation.

### Multi-Tier Testing Architecture

```mermaid
graph TB
    subgraph "TestExecution"
        DevLocal["Local Development<br/>dotnet test"]
        GHCI["GitHub Actions CI<br/>ubuntu-latest / windows-latest"]
    end
    
    subgraph "TestLayers"
        UnitTests["Unit Tests<br/>MSTest Framework<br/>NSubstitute Mocking"]
        FunctionalTests["Functional Tests<br/>Aspire.AppHost.Sdk<br/>WebApplicationFactory"]
        E2ETests["End-to-End Tests<br/>Playwright<br/>Chromium Browser"]
    end
    
    subgraph "TestInfrastructure"
        MSTestRunner["Microsoft.Testing.Platform<br/>MSTest.Sdk"]
        AspireTestHost["Aspire Test Orchestration<br/>PostgreSQL Resources<br/>Identity.API Dependencies"]
        PlaywrightInfra["Playwright Infrastructure<br/>HTTPS Dev Certificates<br/>eShop.AppHost"]
    end
    
    subgraph "TargetSystems"
        DomainLogic["Domain Aggregates<br/>OrderAggregate<br/>BuyerAggregate"]
        APIs["API Endpoints<br/>Ordering.API<br/>Catalog.API<br/>Basket.API"]
        FullApp["Complete Application<br/>WebApp<br/>User Workflows"]
    end
    
    DevLocal --> UnitTests
    DevLocal --> FunctionalTests
    DevLocal --> E2ETests
    GHCI --> UnitTests
    GHCI --> FunctionalTests
    GHCI --> E2ETests
    
    UnitTests --> MSTestRunner
    FunctionalTests --> AspireTestHost
    E2ETests --> PlaywrightInfra
    
    UnitTests --> DomainLogic
    FunctionalTests --> APIs
    E2ETests --> FullApp
```

**Testing Philosophy**
- **Fast Feedback**: Unit tests execute in milliseconds without external dependencies.
- **Integration Validation**: Functional tests validate APIs with real infrastructure instances (PostgreSQL, Redis) orchestrated by Aspire.
- **User Experience**: End-to-end tests verify complete workflows from the user's perspective.

Sources: [tests/README.md:1-5](), [tests/Directory.Build.props:1-13]()

## Test Project Organization

The eShop solution includes dedicated test projects for each testing tier, organized under the `tests/` directory. The project configuration is standardized via `Directory.Build.props`.

### Test Framework Configuration

The solution utilizes the modern `Microsoft.Testing.Platform` runner for both MSTest and xUnit based tests.

```mermaid
graph TD
    subgraph "tests/Directory.Build.props"
        MSTestSettings["MSTestAnalysisMode: Recommended"]
        XUnitSettings["UseMicrosoftTestingPlatformRunner: true"]
    end

    subgraph "UnitTests"
        OrderingUnit["Ordering.UnitTests"]
        BasketUnit["Basket.UnitTests"]
    end

    subgraph "FunctionalTests"
        OrderingFunc["Ordering.FunctionalTests"]
        CatalogFunc["Catalog.FunctionalTests"]
    end

    MSTestSettings --> UnitTests
    XUnitSettings --> FunctionalTests
```

**Key Infrastructure Differences**
- **Unit Tests**: Focus on isolated logic validation.
- **Functional Tests**: Leverage the Aspire host to spin up test containers; require Docker as a pre-requisite [tests/README.md:5-5]().
- **Runner**: Uses `Microsoft.Testing.Platform` for a unified execution experience [tests/Directory.Build.props:10-10]().

Sources: [tests/Directory.Build.props:1-13](), [tests/README.md:1-5]()

## Unit Testing Overview

Unit tests validate isolated domain logic, business rules, and service behavior without external dependencies. Tests use the MSTest framework with `MSTestAnalysisMode` set to `Recommended` for high code quality [tests/Directory.Build.props:5-5]().

**Key Unit Test Focus Areas**
- **Domain Logic**: Validating aggregates like `Order` and `Buyer`.
- **Mocking**: Using NSubstitute to isolate components from their dependencies.
- **Performance**: Tests execute in-memory and provide immediate feedback.

For detailed information about unit testing patterns and specific test implementations, see [Unit Testing](#6.1).

Sources: [tests/Directory.Build.props:3-6]()

## Functional Testing Overview

Functional tests validate API endpoints and service integrations using real infrastructure components. These tests leverage the Aspire host to provision required resources such as databases.

**Key Functional Test Characteristics**
- **Container Orchestration**: Uses .NET Aspire to spin up real instances of PostgreSQL, Redis, or RabbitMQ.
- **Infrastructure Requirements**: Requires Docker to be running on the host machine [tests/README.md:5-5]().
- **Runner**: Configured to use the Microsoft Testing Platform runner [tests/Directory.Build.props:10-10]().

Functional tests provide confidence that APIs work correctly with real infrastructure, bridging the gap between unit tests and full end-to-end testing.

For detailed information about functional testing infrastructure and the `WebApplicationFactory` pattern, see [Functional Testing](#6.2).

Sources: [tests/README.md:1-5](), [tests/Directory.Build.props:8-11]()

## End-to-End Testing Overview

End-to-end tests validate complete user workflows using Playwright browser automation. These tests run against the full eShop application, testing the system from the user's perspective through a real browser.

**E2E Test Workflow**
- **Browser Automation**: Uses Playwright to simulate user interactions in Chromium.
- **Environment**: Requires a fully orchestrated environment, typically including the `eShop.AppHost`.
- **Validation**: Verifies that frontend components (Blazor/MAUI) correctly communicate with backend microservices.

For detailed information about Playwright test setup and test scenarios, see [End-to-End Testing](#6.3).

Sources: [tests/README.md:3-3]()

---

# Page: Unit Testing

# Unit Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Identity.API/Identity.API.csproj](src/Identity.API/Identity.API.csproj)
- [tests/Basket.UnitTests/Basket.UnitTests.csproj](tests/Basket.UnitTests/Basket.UnitTests.csproj)
- [tests/Basket.UnitTests/BasketServiceTests.cs](tests/Basket.UnitTests/BasketServiceTests.cs)
- [tests/Basket.UnitTests/GlobalUsings.cs](tests/Basket.UnitTests/GlobalUsings.cs)
- [tests/ClientApp.UnitTests/GlobalUsings.cs](tests/ClientApp.UnitTests/GlobalUsings.cs)
- [tests/ClientApp.UnitTests/Services/BasketServiceTests.cs](tests/ClientApp.UnitTests/Services/BasketServiceTests.cs)
- [tests/ClientApp.UnitTests/Services/CatalogServiceTests.cs](tests/ClientApp.UnitTests/Services/CatalogServiceTests.cs)
- [tests/ClientApp.UnitTests/Services/OrdersServiceTests.cs](tests/ClientApp.UnitTests/Services/OrdersServiceTests.cs)
- [tests/ClientApp.UnitTests/ViewModels/CatalogViewModelTests.cs](tests/ClientApp.UnitTests/ViewModels/CatalogViewModelTests.cs)
- [tests/ClientApp.UnitTests/ViewModels/MockViewModelTests.cs](tests/ClientApp.UnitTests/ViewModels/MockViewModelTests.cs)
- [tests/Ordering.UnitTests/Application/IdentifiedCommandHandlerTest.cs](tests/Ordering.UnitTests/Application/IdentifiedCommandHandlerTest.cs)
- [tests/Ordering.UnitTests/Application/NewOrderCommandHandlerTest.cs](tests/Ordering.UnitTests/Application/NewOrderCommandHandlerTest.cs)
- [tests/Ordering.UnitTests/Application/OrdersWebApiTest.cs](tests/Ordering.UnitTests/Application/OrdersWebApiTest.cs)
- [tests/Ordering.UnitTests/Application/SetStockRejectedOrderStatusCommandTest.cs](tests/Ordering.UnitTests/Application/SetStockRejectedOrderStatusCommandTest.cs)
- [tests/Ordering.UnitTests/Domain/BuyerAggregateTest.cs](tests/Ordering.UnitTests/Domain/BuyerAggregateTest.cs)
- [tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs](tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs)
- [tests/Ordering.UnitTests/Domain/SeedWork/ValueObjectTests.cs](tests/Ordering.UnitTests/Domain/SeedWork/ValueObjectTests.cs)
- [tests/Ordering.UnitTests/GlobalUsings.cs](tests/Ordering.UnitTests/GlobalUsings.cs)
- [tests/Ordering.UnitTests/Ordering.UnitTests.csproj](tests/Ordering.UnitTests/Ordering.UnitTests.csproj)

</details>



## Purpose and Scope

This document covers the unit testing strategy and implementation in the eShop reference application. Unit testing focuses on testing individual components, domain entities, application services, and API endpoints in isolation using mocking frameworks. For integration testing that validates cross-service communication and end-to-end scenarios, see page 6.2.

The unit testing approach in eShop emphasizes testing domain logic, application command handlers, API service behavior, and business rule validation across the microservices architecture.

## Testing Architecture Overview

The eShop application implements a comprehensive unit testing strategy across multiple microservices, with dedicated test projects for each major component.

```mermaid
graph TB
    subgraph "Test Projects"
        ClientAppTests["ClientApp.UnitTests<br/>MAUI App Testing"]
        BasketTests["Basket.UnitTests<br/>Basket API Testing"]
        OrderingTests["Ordering.UnitTests<br/>Ordering Domain & API Testing"]
    end
    
    subgraph "Source Projects"
        ClientApp["ClientApp<br/>MAUI Application"]
        BasketAPI["Basket.API<br/>gRPC Service"]
        OrderingAPI["Ordering.API<br/>HTTP API"]
        OrderingDomain["Ordering.Domain<br/>Domain Models"]
        OrderingInfra["Ordering.Infrastructure<br/>Data Access"]
    end
    
    subgraph "Testing Frameworks"
        MSTest["MSTest.TestFramework<br/>Test Runner"]
        NSubstitute["NSubstitute<br/>Mocking Framework"]
        TestSDK["Microsoft.NET.Test.Sdk<br/>Test Infrastructure"]
    end
    
    ClientAppTests --> ClientApp
    BasketTests --> BasketAPI
    OrderingTests --> OrderingAPI
    OrderingTests --> OrderingDomain
    OrderingTests --> OrderingInfra
    
    ClientAppTests --> MSTest
    BasketTests --> MSTest
    OrderingTests --> MSTest
    
    BasketTests --> NSubstitute
    OrderingTests --> NSubstitute
    
    ClientAppTests --> TestSDK
    BasketTests --> TestSDK
    OrderingTests --> TestSDK
```

**Sources:** [tests/Basket.UnitTests/Basket.UnitTests.csproj:1-25](), [tests/Ordering.UnitTests/Ordering.UnitTests.csproj:1-25]()

## Test Project Structure

Each microservice has a corresponding unit test project that follows a consistent structure and naming convention.

| Test Project | Target Components | Test Framework | Mocking |
|--------------|------------------|----------------|---------|
| `ClientApp.UnitTests` | MAUI mobile application | MSTest | Mock Classes |
| `Basket.UnitTests` | Basket API gRPC services | MSTest | NSubstitute |
| `Ordering.UnitTests` | Ordering API, Domain, Infrastructure | MSTest | NSubstitute |

### Project Dependencies

```mermaid
graph LR
    subgraph "Ordering.UnitTests"
        OrderingTestProj["Ordering.UnitTests.csproj"]
    end
    
    subgraph "Source References"
        OrderingAPI["Ordering.API"]
        OrderingDomain["Ordering.Domain"] 
        OrderingInfra["Ordering.Infrastructure"]
    end
    
    subgraph "Test Dependencies"
        MSTestSDK["MSTest.Sdk"]
        NSubstituteLib["NSubstitute"]
        NSubstituteAnalyzers["NSubstitute.Analyzers.CSharp"]
    end
    
    OrderingTestProj --> OrderingAPI
    OrderingTestProj --> OrderingDomain
    OrderingTestProj --> OrderingInfra
    OrderingTestProj --> MSTestSDK
    OrderingTestProj --> NSubstituteLib
    OrderingTestProj --> NSubstituteAnalyzers
```

**Sources:** [tests/Ordering.UnitTests/Ordering.UnitTests.csproj:12-23](), [tests/Basket.UnitTests/Basket.UnitTests.csproj:11-23]()

## Testing Frameworks and Tools

### MSTest Framework

All unit test projects use MSTest as the primary testing framework, provided through the `MSTest.Sdk` project SDK [tests/Basket.UnitTests/Basket.UnitTests.csproj:1](). This SDK approach automatically includes the test framework, adapter, and runner.

- **Project SDK:** `MSTest.Sdk` [tests/Ordering.UnitTests/Ordering.UnitTests.csproj:1]()
- **Target Framework:** `net10.0` [tests/Ordering.UnitTests/Ordering.UnitTests.csproj:4]()
- **Output Type:** `Exe` [tests/Ordering.UnitTests/Ordering.UnitTests.csproj:8]()
- **Parallelization:** Configured at the assembly level in some projects (e.g., `[assembly: Parallelize(Workers = 0, Scope = ExecutionScope.MethodLevel)]`) [tests/ClientApp.UnitTests/GlobalUsings.cs:10]().

### NSubstitute Mocking

NSubstitute is used for creating mock objects and testing in isolation, particularly in the `Ordering` and `Basket` services.

```csharp
// Example from OrdersWebApiTest.cs
_mediatorMock = Substitute.For<IMediator>();
_orderQueriesMock = Substitute.For<IOrderQueries>();
```

**Sources:** [tests/Ordering.UnitTests/Application/OrdersWebApiTest.cs:18-19]()

### NSubstitute Configuration

NSubstitute is configured with analyzer support for compile-time validation:

```xml
<PackageReference Include="NSubstitute" />
<PackageReference Include="NSubstitute.Analyzers.CSharp">
  <PrivateAssets>all</PrivateAssets>
  <IncludeAssets>runtime; build; native; contentfiles; analyzers; buildtransitive</IncludeAssets>
</PackageReference>
```

**Sources:** [tests/Ordering.UnitTests/Ordering.UnitTests.csproj:12-16]()

## Testing Patterns and Practices

### Arrange-Act-Assert Pattern

Tests consistently follow the AAA pattern for clear test structure:

```csharp
[TestMethod]
public async Task Get_order_success()
{
    // Arrange
    var fakeOrderId = 123;
    var fakeDynamicResult = new Order();
    _orderQueriesMock.GetOrderAsync(Arg.Any<int>())
        .Returns(Task.FromResult(fakeDynamicResult));

    // Act
    var orderServices = new OrderServices(_mediatorMock, _orderQueriesMock, _identityServiceMock, _loggerMock);
    var result = await OrdersApi.GetOrderAsync(fakeOrderId, orderServices);

    // Assert
    Assert.IsInstanceOfType<Ok<Order>>(result.Result);
    Assert.AreSame(fakeDynamicResult, ((Ok<Order>)result.Result).Value);
}
```

**Sources:** [tests/Ordering.UnitTests/Application/OrdersWebApiTest.cs:106-121]()

### Test Naming Conventions

Test methods use descriptive names that clearly indicate the scenario and expected outcome:

- `Cancel_order_with_requestId_success()` [tests/Ordering.UnitTests/Application/OrdersWebApiTest.cs:25]()
- `Invalid_number_of_units()` [tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs:31]()
- `CheckValidationFailsWhenPropertiesAreEmptyTest()` [tests/ClientApp.UnitTests/ViewModels/MockViewModelTests.cs:15]()

## Domain Entity Testing

### Order Aggregate Testing

The `OrderAggregateTest` class validates domain business rules and entity behavior for the `Order` aggregate [tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs:7-8]().

**Title: Order Aggregate Test Coverage**
```mermaid
graph TD
    subgraph "OrderAggregateTest Methods"
        CreateOrderItem["Create_order_item_success()<br/>Tests OrderItem constructor"]
        InvalidUnits["Invalid_number_of_units()<br/>Tests units &lt; 0 throws"]
        InvalidDiscount["Invalid_total_of_order_item_lower_than_discount_applied()<br/>Tests discount &gt; total throws"]
        InvalidDiscountSetting["Invalid_discount_setting()<br/>Tests SetNewDiscount validation"]
        InvalidUnitsSetting["Invalid_units_setting()<br/>Tests AddUnits validation"]
        SumTwoItems["when_add_two_times_on_the_same_item_then_the_total_of_order_should_be_the_sum_of_the_two_items()<br/>Tests GetTotal calculation"]
        AddNewOrderEvent["Add_new_Order_raises_new_event()<br/>Tests OrderStartedDomainEvent"]
        AddEventExplicitly["Add_event_Order_explicitly_raises_new_event()<br/>Tests AddDomainEvent method"]
    end
    
    subgraph "Tested Domain Entities"
        OrderItem["OrderItem entity"]
        Order["Order aggregate"]
    end
    
    CreateOrderItem --> OrderItem
    InvalidUnits --> OrderItem
    InvalidDiscount --> OrderItem
    InvalidDiscountSetting --> OrderItem
    InvalidUnitsSetting --> OrderItem
    SumTwoItems --> Order
    AddNewOrderEvent --> Order
    AddEventExplicitly --> Order
```

**Key Test Categories:**
1. **Validation Logic:** Ensures `OrderingDomainException` is thrown for invalid states like negative units [tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs:42]() or excessive discounts [tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs:57]().
2. **Calculations:** Verifies `GetTotal()` accurately reflects item sums [tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs:105]().
3. **Domain Events:** Confirms that creating or modifying an order populates the `DomainEvents` collection [tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs:128]().

**Sources:** [tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs:12-152]()

### Buyer Aggregate Testing

The `BuyerAggregateTest` class validates buyer entity creation and payment method management [tests/Ordering.UnitTests/Domain/BuyerAggregateTest.cs:4]().

**Key Test Scenarios:**
- **Buyer Creation:** Ensures `ArgumentNullException` is thrown if identity is empty [tests/Ordering.UnitTests/Domain/BuyerAggregateTest.cs:31]().
- **Payment Validation:** Tests that expired cards throw `OrderingDomainException` [tests/Ordering.UnitTests/Domain/BuyerAggregateTest.cs:87]().
- **Equality:** Tests `IsEqualTo` logic for payment methods [tests/Ordering.UnitTests/Domain/BuyerAggregateTest.cs:103]().

**Sources:** [tests/Ordering.UnitTests/Domain/BuyerAggregateTest.cs:1-130]()

## Application Layer Testing

Application tests validate command handlers and API endpoints using `OrderServices` as a dependency aggregator [tests/Ordering.UnitTests/Application/OrdersWebApiTest.cs:32]().

**Title: Ordering API Test Mapping**
```mermaid
graph TB
    subgraph "OrdersWebApiTest"
        TestCancel["Cancel_order_with_requestId_success"]
        TestShip["Ship_order_with_requestId_success"]
        TestGetOrders["Get_orders_success"]
    end

    subgraph "Ordering.API"
        OrdersApi["OrdersApi (Static Class)"]
        CancelOrderAsync["CancelOrderAsync"]
        ShipOrderAsync["ShipOrderAsync"]
        GetOrdersByUserAsync["GetOrdersByUserAsync"]
    end

    TestCancel -- calls --> CancelOrderAsync
    TestShip -- calls --> ShipOrderAsync
    TestGetOrders -- calls --> GetOrdersByUserAsync
```

**Key Testing Patterns:**
- **Command Serialization:** `SetStockRejectedOrderStatusCommandTest` verifies that commands can be serialized and deserialized via `JsonSerializer` without data loss [tests/Ordering.UnitTests/Application/SetStockRejectedOrderStatusCommandTest.cs:15-19]().
- **Result Type Assertion:** Tests assert the specific `IResult` returned by Minimal APIs, such as `Ok`, `BadRequest<string>`, or `NotFound` [tests/Ordering.UnitTests/Application/OrdersWebApiTest.cs:36, 51, 138]().

**Sources:** [tests/Ordering.UnitTests/Application/OrdersWebApiTest.cs:24-155](), [tests/Ordering.UnitTests/Application/SetStockRejectedOrderStatusCommandTest.cs:6-30]()

## Client Application Testing

The `ClientApp.UnitTests` project focuses on testing ViewModels and Services for the MAUI application using manual mock implementations (e.g., `MockNavigationService`, `BasketMockService`).

**Title: ClientApp ViewModel Testing**
```mermaid
graph LR
    subgraph "Unit Tests"
        CatalogVMTests["CatalogViewModelTests"]
        MockVMTests["MockViewModelTests"]
    end

    subgraph "ViewModels"
        CatalogViewModel["CatalogViewModel"]
        MockViewModel["MockViewModel"]
    end

    subgraph "Mock Services"
        MockNav["MockNavigationService"]
        AppEnv["AppEnvironmentService"]
    end

    CatalogVMTests -- tests --> CatalogViewModel
    MockVMTests -- tests --> MockViewModel
    CatalogViewModel -- uses --> MockNav
    CatalogViewModel -- uses --> AppEnv
```

**Key Patterns:**
- **Initialization Testing:** Verifies that properties like `Products` and `Brands` are populated after calling `InitializeAsync()` [tests/ClientApp.UnitTests/ViewModels/CatalogViewModelTests.cs:92-105]().
- **Validation Testing:** `MockViewModelTests` verify that validation logic correctly identifies empty properties and populates error collections [tests/ClientApp.UnitTests/ViewModels/MockViewModelTests.cs:20-28]().
- **Property Change Notification:** Ensures that setting property values raises the `PropertyChanged` event [tests/ClientApp.UnitTests/ViewModels/MockViewModelTests.cs:89-98]().

**Sources:** [tests/ClientApp.UnitTests/ViewModels/CatalogViewModelTests.cs:7-148](), [tests/ClientApp.UnitTests/ViewModels/MockViewModelTests.cs:6-118](), [tests/ClientApp.UnitTests/Services/CatalogServiceTests.cs:4-32]()

## Test Organization

### File Structure Convention

```
tests/
├── Basket.UnitTests/
│   ├── Basket.UnitTests.csproj
│   ├── BasketServiceTests.cs
│   └── GlobalUsings.cs
├── ClientApp.UnitTests/
│   ├── ViewModels/
│   │   ├── CatalogViewModelTests.cs
│   │   └── MockViewModelTests.cs
│   ├── Services/
│   │   ├── CatalogServiceTests.cs
│   │   └── OrdersServiceTests.cs
│   └── GlobalUsings.cs
└── Ordering.UnitTests/
    ├── Application/
    │   ├── OrdersWebApiTest.cs
    │   └── SetStockRejectedOrderStatusCommandTest.cs
    ├── Domain/
    │   ├── BuyerAggregateTest.cs
    │   └── OrderAggregateTest.cs
    └── Ordering.UnitTests.csproj
```

**Sources:** [tests/Basket.UnitTests/Basket.UnitTests.csproj:1-25](), [tests/Ordering.UnitTests/Ordering.UnitTests.csproj:1-25](), [tests/ClientApp.UnitTests/GlobalUsings.cs:1-11]()

---

# Page: Functional Testing

# Functional Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/eShop.AppHost/eShop.AppHost.csproj](src/eShop.AppHost/eShop.AppHost.csproj)
- [tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj](tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj)
- [tests/Catalog.FunctionalTests/CatalogApiFixture.cs](tests/Catalog.FunctionalTests/CatalogApiFixture.cs)
- [tests/Catalog.FunctionalTests/GlobalUsings.cs](tests/Catalog.FunctionalTests/GlobalUsings.cs)
- [tests/Ordering.FunctionalTests/GlobalUsings.cs](tests/Ordering.FunctionalTests/GlobalUsings.cs)
- [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj](tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj)
- [tests/Ordering.FunctionalTests/OrderingApiFixture.cs](tests/Ordering.FunctionalTests/OrderingApiFixture.cs)
- [tests/Ordering.FunctionalTests/OrderingApiTests.cs](tests/Ordering.FunctionalTests/OrderingApiTests.cs)

</details>



## Purpose and Scope

This document covers the functional testing approach in the eShop application, which tests individual microservice APIs with their real infrastructure dependencies (databases, dependent services) in an isolated test environment. Functional tests validate HTTP endpoints, database interactions, and service integrations without deploying the full distributed system.

For domain logic testing without external dependencies, see [Unit Testing](6.1). For full application E2E testing with browser automation, see [End-to-End Testing](6.3).

## Overview

The eShop functional testing strategy uses `WebApplicationFactory` to host APIs in-memory while provisioning real infrastructure dependencies through **.NET Aspire's test orchestration**. This approach enables integration testing of HTTP endpoints, database operations, and inter-service communication in a controlled, isolated environment.

Key characteristics:
- Tests execute against in-memory hosted APIs using `WebApplicationFactory<Program>` [tests/Catalog.FunctionalTests/CatalogApiFixture.cs:10-10]() [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:9-9]().
- Real PostgreSQL databases are provisioned per test run using Aspire hosting [tests/Catalog.FunctionalTests/CatalogApiFixture.cs:21-23]() [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:23-24]().
- Tests validate HTTP endpoints, request/response handling, and database persistence [tests/Ordering.FunctionalTests/OrderingApiTests.cs:27-36]().
- Dependent services (e.g., `Identity.API`) are started as part of the test environment [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:25-25]().
- Tests run in CI/CD pipelines on Linux runners without Docker Desktop.

**Sources:** [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:1-25](), [tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj:1-22](), [tests/Ordering.FunctionalTests/OrderingApiTests.cs:1-40]()

## Test Project Architecture

### Project Configuration

Functional test projects use the `Aspire.AppHost.Sdk` to leverage Aspire's hosting infrastructure for test orchestration:

Title: Functional Test Project Structure
```mermaid
graph TB
    subgraph "Test Project Structure"
        TestProj["Ordering.FunctionalTests.csproj<br/>Aspire.AppHost.Sdk"]
        TestClass["OrderingApiTests.cs<br/>xunit test class"]
        TestFixture["OrderingApiFixture.cs<br/>WebApplicationFactory + IAsyncLifetime"]
    end
    
    subgraph "Dependencies"
        AspireHosting["Aspire.Hosting.PostgreSQL"]
        MvcTesting["Microsoft.AspNetCore.Mvc.Testing"]
        TestHost["Microsoft.AspNetCore.TestHost"]
        Xunit["xunit.v3.mtp-v2"]
    end
    
    subgraph "API Under Test"
        OrderingAPI["Ordering.API.csproj<br/>IsAspireProjectResource=false"]
        OrderingDomain["Ordering.Domain.csproj"]
        OrderingInfra["Ordering.Infrastructure.csproj"]
    end
    
    subgraph "Dependent Services"
        IdentityAPI["Identity.API.csproj<br/>Aspire Project Resource"]
    end
    
    TestProj --> AspireHosting
    TestProj --> MvcTesting
    TestProj --> TestHost
    TestProj --> Xunit
    
    TestProj --> OrderingAPI
    TestProj --> OrderingDomain
    TestProj --> OrderingInfra
    TestProj --> IdentityAPI
    
    TestFixture --> TestClass
```

Project properties:
- `Sdk="Aspire.AppHost.Sdk/13.2.0"` enables Aspire hosting capabilities [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:1-1]().
- `OutputType=Exe` makes the test project executable for Aspire orchestration [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:7-7]().
- `IsPublishable=false` and `IsPackable=false` exclude from deployment [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:5-6]().
- `IsAspireProjectResource="false"` on API projects prevents double-hosting [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:19-19]().

**Sources:** [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:1-25](), [tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj:1-22]()

### Test Dependencies

| Package | Purpose |
|---------|---------|
| `Aspire.Hosting.PostgreSQL` | Provisions PostgreSQL server resources for tests [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:12-12]() |
| `Microsoft.AspNetCore.Mvc.Testing` | Provides `WebApplicationFactory` for in-memory API hosting [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:13-13]() |
| `Microsoft.AspNetCore.TestHost` | In-memory test server infrastructure [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:14-14]() |
| `xunit.v3.mtp-v2` | Test framework with Microsoft Testing Platform support [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:15-15]() |
| `Asp.Versioning.Http.Client` | API version handling in HTTP requests [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:11-11]() |

**Sources:** [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:10-16]()

## Test Fixture Pattern

### Fixture Architecture

The test fixture pattern implements `WebApplicationFactory<Program>` and `IAsyncLifetime` to manage test environment lifecycle:

Title: Test Fixture Lifecycle and Orchestration
```mermaid
graph TB
    subgraph "Test Fixture Lifecycle"
        Constructor["OrderingApiFixture()<br/>constructor"]
        Initialize["InitializeAsync()<br/>IAsyncLifetime"]
        CreateHost["CreateHost()<br/>override"]
        TestExecution["Test execution"]
        Dispose["DisposeAsync()<br/>cleanup"]
    end
    
    subgraph "Aspire Orchestration"
        AppBuilder["DistributedApplication.CreateBuilder()"]
        PostgresResource["IResourceBuilder&lt;PostgresServerResource&gt;<br/>OrderingDB"]
        IdentityDBResource["IResourceBuilder&lt;PostgresServerResource&gt;<br/>IdentityDB"]
        IdentityAPIResource["IResourceBuilder&lt;ProjectResource&gt;<br/>identity-api"]
        AppHost["IHost _app"]
    end
    
    subgraph "Test API Host"
        HostBuilder["IHostBuilder"]
        ConfigOverride["ConfigureHostConfiguration()<br/>inject connection strings"]
        ServiceOverride["ConfigureServices()<br/>inject middleware"]
        WebAppFactory["WebApplicationFactory&lt;Program&gt;"]
    end
    
    Constructor --> AppBuilder
    AppBuilder --> PostgresResource
    AppBuilder --> IdentityDBResource
    AppBuilder --> IdentityAPIResource
    AppBuilder --> AppHost
    
    Initialize --> AppHost
    AppHost --> |"StartAsync()"| PostgresResource
    PostgresResource --> |"GetConnectionStringAsync()"| ConfigOverride
    
    CreateHost --> HostBuilder
    HostBuilder --> ConfigOverride
    HostBuilder --> ServiceOverride
    ConfigOverride --> WebAppFactory
    
    WebAppFactory --> TestExecution
    TestExecution --> Dispose
```

**Sources:** [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:9-77](), [tests/Catalog.FunctionalTests/CatalogApiFixture.cs:10-58]()

### OrderingApiFixture Implementation

The `OrderingApiFixture` demonstrates the complete fixture pattern for testing the Ordering API:

#### Constructor - Define Infrastructure

[tests/Ordering.FunctionalTests/OrderingApiFixture.cs:19-27]() defines the test infrastructure:

- Creates `DistributedApplicationOptions` with `DisableDashboard = true` for headless operation [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:21-21]().
- Adds PostgreSQL server resources for `OrderingDB` and `IdentityDB` [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:23-24]().
- Adds the `Identity.API` project as a dependent service with database reference [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:25-25]().
- Builds the Aspire host without starting it [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:26-26]().

#### InitializeAsync - Start Infrastructure

[tests/Ordering.FunctionalTests/OrderingApiFixture.cs:60-64]() starts the infrastructure asynchronously:

- Calls `_app.StartAsync()` to provision PostgreSQL containers [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:62-62]().
- Retrieves connection string from `Postgres.Resource.GetConnectionStringAsync()` [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:63-63]().
- Connection strings are stored for injection into the API host.

#### CreateHost - Configure API Under Test

[tests/Ordering.FunctionalTests/OrderingApiFixture.cs:29-44]() configures the in-memory API host:

- Overrides `ConnectionStrings:OrderingDB` with the provisioned PostgreSQL connection string [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:35-35]().
- Configures `Identity:Url` to point to the running Identity.API endpoint [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:36-36]().
- Injects `AutoAuthorizeStartupFilter` to bypass authentication in tests [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:41-41]().

#### DisposeAsync - Cleanup

[tests/Ordering.FunctionalTests/OrderingApiFixture.cs:46-58]() ensures proper cleanup:

- Disposes the `WebApplicationFactory` base class [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:48-48]().
- Stops and disposes the Aspire host [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:49-56]().

**Sources:** [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:9-77]()

### CatalogApiFixture Implementation

The `CatalogApiFixture` shows a simpler fixture for services without complex dependencies:

Title: Catalog Test Infrastructure
```mermaid
graph LR
    subgraph "Catalog Test Infrastructure"
        Fixture["CatalogApiFixture"]
        PostgresVector["PostgreSQL with pgvector<br/>ankane/pgvector:latest"]
        CatalogAPI["Catalog.API<br/>in-memory host"]
    end
    
    Fixture --> |"AddPostgres('CatalogDB')<br/>WithImage/WithImageTag"| PostgresVector
    PostgresVector --> |"connection string"| CatalogAPI
```

Key differences from `OrderingApiFixture`:
- No dependent services required (no `Identity.API`).
- Uses custom PostgreSQL image with pgvector extension: `ankane/pgvector` with tag `latest` [tests/Catalog.FunctionalTests/CatalogApiFixture.cs:21-23]().

**Sources:** [tests/Catalog.FunctionalTests/CatalogApiFixture.cs:17-38]()

## Writing Functional Tests

### Test Class Structure

Test classes use xunit with the `IClassFixture<T>` pattern to share fixture instances across tests:

Title: Functional Test Execution Model
```mermaid
graph TB
    subgraph "Test Class Lifecycle"
        TestClass["OrderingApiTests<br/>IClassFixture&lt;OrderingApiFixture&gt;"]
        Constructor["Constructor(OrderingApiFixture fixture)"]
        TestMethod1["[Fact] GetAllStoredOrdersWorks()"]
        TestMethod2["[Fact] AddNewOrder()"]
    end
    
    subgraph "Test Infrastructure"
        Fixture["OrderingApiFixture<br/>shared instance"]
        HttpClient["HttpClient<br/>with ApiVersionHandler"]
    end
    
    subgraph "API Under Test"
        OrderingAPI["Ordering.API<br/>in-memory host"]
        PostgresDB["PostgreSQL<br/>OrderingDB"]
    end
    
    Fixture --> Constructor
    Constructor --> |"CreateDefaultClient()"| HttpClient
    
    TestMethod1 --> HttpClient
    TestMethod2 --> HttpClient
    
    HttpClient --> |"HTTP requests"| OrderingAPI
    OrderingAPI --> |"persistence"| PostgresDB
```

**Sources:** [tests/Ordering.FunctionalTests/OrderingApiTests.cs:13-24]()

### Test Execution Flow

A typical functional test follows this pattern:

1. **Arrange**: Prepare request data (JSON serialization, headers).
2. **Act**: Execute HTTP request via `HttpClient`.
3. **Assert**: Validate response status codes and content.

Example test execution for creating a new order:

[tests/Ordering.FunctionalTests/OrderingApiTests.cs:136-160]() demonstrates:
- Creating `BasketItem` with test data [tests/Ordering.FunctionalTests/OrderingApiTests.cs:139-148]().
- Building `CreateOrderRequest` with payment and address information [tests/Ordering.FunctionalTests/OrderingApiTests.cs:150-150]().
- Adding `x-requestid` header with unique GUID [tests/Ordering.FunctionalTests/OrderingApiTests.cs:153-153]().
- Posting to `api/orders` endpoint [tests/Ordering.FunctionalTests/OrderingApiTests.cs:155-155]().
- Asserting `HttpStatusCode.OK` response [tests/Ordering.FunctionalTests/OrderingApiTests.cs:159-159]().

### API Versioning in Tests

Tests handle API versioning using `ApiVersionHandler`:

[tests/Ordering.FunctionalTests/OrderingApiTests.cs:20-23]() configures:
- `QueryStringApiVersionWriter` to append version to query string.
- `ApiVersion(1.0)` as the default version.
- `_webApplicationFactory.CreateDefaultClient(handler)` to wrap the client.

**Sources:** [tests/Ordering.FunctionalTests/OrderingApiTests.cs:13-24]()

## Test Scenarios

### Ordering API Test Coverage

The `OrderingApiTests` class validates various order management operations:

| Test | Endpoint | Purpose | Expected Result |
|------|----------|---------|-----------------|
| `GetAllStoredOrdersWorks` | `GET api/orders` | Retrieve all orders | 200 OK [tests/Ordering.FunctionalTests/OrderingApiTests.cs:35-35]() |
| `CancelWithEmptyGuidFails` | `PUT /api/orders/cancel` | Validate request ID | 400 BadRequest [tests/Ordering.FunctionalTests/OrderingApiTests.cs:50-50]() |
| `CancelNonExistentOrderFails` | `PUT api/orders/cancel` | Cancel missing order | 500 InternalServerError [tests/Ordering.FunctionalTests/OrderingApiTests.cs:65-65]() |
| `ShipWithEmptyGuidFails` | `PUT api/orders/ship` | Validate request ID | 400 BadRequest [tests/Ordering.FunctionalTests/OrderingApiTests.cs:80-80]() |
| `GetAllOrdersCardType` | `GET api/orders/cardtypes` | Retrieve card types | 200 OK [tests/Ordering.FunctionalTests/OrderingApiTests.cs:106-106]() |
| `GetStoredOrdersWithOrderId` | `GET api/orders/1` | Get specific order | 404 NotFound [tests/Ordering.FunctionalTests/OrderingApiTests.cs:117-117]() |
| `AddNewOrder` | `POST api/orders` | Create valid order | 200 OK [tests/Ordering.FunctionalTests/OrderingApiTests.cs:159-159]() |

**Sources:** [tests/Ordering.FunctionalTests/OrderingApiTests.cs:26-186]()

## Authentication Bypass for Testing

### AutoAuthorizeMiddleware Pattern

Functional tests bypass authentication using custom middleware to simplify test scenarios:

Title: Test Middleware Pipeline
```mermaid
graph LR
    subgraph "Test Middleware Pipeline"
        Request["HTTP Request"]
        AutoAuthZ["AutoAuthorizeMiddleware<br/>inject claims"]
        AuthMiddleware["Authentication Middleware<br/>bypassed"]
        APIEndpoint["API Endpoint<br/>[Authorize] attribute"]
    end
    
    Request --> AutoAuthZ
    AutoAuthZ --> |"authenticated ClaimsPrincipal"| AuthMiddleware
    AuthMiddleware --> APIEndpoint
```

The `AutoAuthorizeStartupFilter` implementation [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:66-76]():
- Implements `IStartupFilter` to inject middleware early in the pipeline [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:66-66]().
- Adds `AutoAuthorizeMiddleware` before the next configuration [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:72-72]().

This approach allows tests to run without requiring a valid JWT token from `Identity.API` for simple endpoint validation.

**Sources:** [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:39-42](), [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:66-76]()

## Database Testing Strategy

### In-Memory PostgreSQL Provisioning

Aspire's hosting infrastructure provisions real PostgreSQL containers for each test run:

Title: Database Provisioning Flow
```mermaid
graph TB
    subgraph "Test Initialization"
        TestStart["Test Run Started"]
        AspireBuilder["DistributedApplication.CreateBuilder()"]
        AddPostgres["AddPostgres('OrderingDB')"]
    end
    
    subgraph "Container Orchestration"
        DockerRuntime["Docker Runtime"]
        PostgresContainer["PostgreSQL Container"]
        DatabaseInit["Database Initialization"]
    end
    
    subgraph "Test Execution"
        ConnectionString["Connection String<br/>from Postgres.Resource"]
        APIHost["API Host<br/>with configured connection"]
        TestCases["Test Methods"]
    end
    
    TestStart --> AspireBuilder
    AspireBuilder --> AddPostgres
    AddPostgres --> DockerRuntime
    DockerRuntime --> PostgresContainer
    PostgresContainer --> DatabaseInit
    DatabaseInit --> ConnectionString
    ConnectionString --> APIHost
    APIHost --> TestCases
```

**Sources:** [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:23-24](), [tests/Catalog.FunctionalTests/CatalogApiFixture.cs:21-24]()

### PostgreSQL with pgvector Extension

The Catalog API tests require PostgreSQL with pgvector for vector embeddings:

[tests/Catalog.FunctionalTests/CatalogApiFixture.cs:21-23]() specifies:
- `.WithImage("ankane/pgvector")` uses a custom image for vector support.
- `.WithImageTag("latest")` ensures latest pgvector features.

**Sources:** [tests/Catalog.FunctionalTests/CatalogApiFixture.cs:21-23]()

### Database Isolation

Each test run receives an isolated database instance:
- Containers are created at test initialization [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:62-62]().
- Connection strings are unique per test run [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:63-63]().
- Database state does not persist between test runs as containers are disposed [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:46-58]().

## Comparison with Other Testing Approaches

| Aspect | Unit Tests | Functional Tests | E2E Tests |
|--------|----------|------------------|----------|
| **Scope** | Individual classes/methods | Single API with dependencies | Full application |
| **Dependencies** | Mocked/Substituted | Real databases (Aspire) | All services deployed |
| **Execution** | Fast, In-process | Medium, In-memory host | Slow, Browser automation |
| **Infrastructure** | None | Docker (for DBs) | Full Orchestration |

**Sources:** Based on [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj](), [src/eShop.AppHost/eShop.AppHost.csproj]() and project structure.

## Best Practices

### Fixture Reuse

- Share fixtures across test classes using `IClassFixture<T>` [tests/Ordering.FunctionalTests/OrderingApiTests.cs:13-13]().
- Initialize infrastructure once per test class.
- Dispose fixtures properly to release container resources [tests/Ordering.FunctionalTests/OrderingApiFixture.cs:46-58]().

### Request ID Handling

Always include `x-requestid` header for operations that might be idempotent:

[tests/Ordering.FunctionalTests/OrderingApiTests.cs:44-45]() shows adding the header:
```csharp
Headers = { { "x-requestid", Guid.Empty.ToString() } }
```

**Sources:** [tests/Ordering.FunctionalTests/OrderingApiTests.cs:44-45](), [tests/Ordering.FunctionalTests/OrderingApiTests.cs:59-59](), [tests/Ordering.FunctionalTests/OrderingApiTests.cs:153-153]()

---

# Page: End-to-End Testing

# End-to-End Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/pr-validation-maui.yml](.github/workflows/pr-validation-maui.yml)
- [.github/workflows/pr-validation.yml](.github/workflows/pr-validation.yml)
- [e2e/AddItemTest.spec.ts](e2e/AddItemTest.spec.ts)
- [e2e/BrowseItemTest.spec.ts](e2e/BrowseItemTest.spec.ts)
- [e2e/RemoveItemTest.spec.ts](e2e/RemoveItemTest.spec.ts)
- [e2e/login.setup.ts](e2e/login.setup.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [playwright.config.ts](playwright.config.ts)
- [src/WebApp/GlobalUsings.cs](src/WebApp/GlobalUsings.cs)
- [src/WebApp/Program.cs](src/WebApp/Program.cs)
- [src/eShop.AppHost/Properties/launchSettings.json](src/eShop.AppHost/Properties/launchSettings.json)

</details>



## Purpose and Scope

This document covers the end-to-end (E2E) testing strategy for the eShop application using Playwright for browser automation. E2E tests validate complete user workflows through the web application, simulating real user interactions across multiple services and components.

These tests differ from Functional Testing which focuses on individual API services in isolation. E2E tests exercise the entire application stack including the Blazor web UI, authentication flows, API integrations, and data persistence.

**Sources:** [.github/workflows/playwright.yml:1-51](), [playwright.config.ts:1-96]()

## Test Architecture Overview

The E2E testing infrastructure uses Playwright to automate browser interactions against a fully deployed instance of the eShop application orchestrated by .NET Aspire.

### System Interaction Diagram

```mermaid
graph TB
    subgraph "Test Execution Environment"
        PlaywrightTests["Playwright Test Suite<br/>(playwright.config.ts)"]
        ChromiumBrowser["Chromium Browser<br/>Headless Mode"]
        TestConfig["Environment Variables<br/>ESHOP_USE_HTTP_ENDPOINTS<br/>USERNAME1, PASSWORD"]
    end
    
    subgraph "Application Under Test"
        AppHost["eShop.AppHost<br/>(eShop.AppHost.csproj)"]
        WebApp["WebApp<br/>(eShop.WebApp.csproj)"]
        CatalogAPI["Catalog.API"]
        BasketAPI["Basket.API"]
        OrderingAPI["Ordering.API"]
        IdentityAPI["Identity.API"]
    end
    
    subgraph "Infrastructure"
        PostgreSQL[("PostgreSQL Databases")]
        Redis[("Redis Cache")]
        RabbitMQ["RabbitMQ Message Bus"]
        HTTPSCerts["HTTPS Dev Certificates<br/>dotnet dev-certs https"]
    end
    
    PlaywrightTests -->|"configures"| TestConfig
    PlaywrightTests -->|"automates"| ChromiumBrowser
    ChromiumBrowser -->|"navigates to"| WebApp
    
    TestConfig -.->|"provides credentials"| PlaywrightTests
    
    WebApp -->|"calls"| CatalogAPI
    WebApp -->|"calls"| BasketAPI
    WebApp -->|"calls"| OrderingAPI
    WebApp -->|"authenticates via"| IdentityAPI
    
    AppHost -.->|"orchestrates"| WebApp
    AppHost -.->|"orchestrates"| CatalogAPI
    AppHost -.->|"orchestrates"| BasketAPI
    AppHost -.->|"orchestrates"| OrderingAPI
    AppHost -.->|"orchestrates"| IdentityAPI
    
    AppHost -.->|"provisions"| PostgreSQL
    AppHost -.->|"provisions"| Redis
    AppHost -.->|"provisions"| RabbitMQ
    
    HTTPSCerts -.->|"enables"| WebApp
    
    CatalogAPI -->|"stores"| PostgreSQL
    OrderingAPI -->|"stores"| PostgreSQL
    BasketAPI -->|"stores"| Redis
```

**Sources:** [.github/workflows/playwright.yml:1-51](), [src/eShop.AppHost/Properties/launchSettings.json:1-18](), [playwright.config.ts:87-94]()

## Playwright Framework

eShop uses Playwright as its E2E testing framework, providing cross-browser automation capabilities. The tests use the Chromium browser engine in the CI environment.

### Framework Features

| Feature | Implementation |
|---------|---------------|
| **Browser Engine** | Chromium (configured in `playwright.config.ts`) |
| **Execution Mode** | Headless browser automation (default in CI) |
| **Language** | JavaScript/TypeScript |
| **Test Runner** | Playwright Test Runner |
| **Reporting** | HTML report generated to `playwright-report/` |
| **Parallelism** | Enabled via `fullyParallel: true` |

**Sources:** [playwright.config.ts:10-21](), [package.json:12-16]()

### Package Management

Playwright dependencies are managed through npm:

- `npm ci` - Clean install of dependencies [package.json:12-16]().
- `npx playwright install chromium` - Install browser binaries [.github/workflows/playwright.yml:38]().
- `npx playwright test` - Execute test suite [.github/workflows/playwright.yml:40]().

## Test Environment Configuration

### Application Hosting

E2E tests run against the full eShop application launched via the `eShop.AppHost` orchestration project. The `playwright.config.ts` file defines a `webServer` command that starts the Aspire host before running tests.

| Setting | Value |
|---------|----------|
| **Command** | `dotnet run --project src/eShop.AppHost/eShop.AppHost.csproj` |
| **Base URL** | `http://localhost:5045` |
| **Launch Settings** | `https://localhost:19888` (HTTPS), `http://localhost:18848` (HTTP) |

**Sources:** [playwright.config.ts:87-94](), [src/eShop.AppHost/Properties/launchSettings.json:8-13]()

### Authentication and State

The test suite handles authentication by persisting storage state to bypass repeated logins:

1. **Setup Project**: A `setup` project in `playwright.config.ts` runs `login.setup.ts`.
2. **Login Script**: `e2e/login.setup.ts` uses `USERNAME1` and `PASSWORD` environment variables to log into the `Identity.API` through the `WebApp` UI.
3. **Storage State**: Authentication tokens and cookies are saved to `playwright/.auth/user.json`.
4. **Authenticated Tests**: Tests like `AddItemTest.spec.ts` depend on the `setup` project and use the saved storage state.

**Sources:** [playwright.config.ts:5-45](), [e2e/login.setup.ts:1-21]()

### Environment Variables

Tests are configured using environment variables:

| Variable | Purpose |
|----------|---------|
| `ESHOP_USE_HTTP_ENDPOINTS` | Set to `1` to allow non-HTTPS communication in CI. |
| `USERNAME1` | The username for the test account (e.g., `bob`). |
| `PASSWORD` | The password for the test account (e.g., `Pass123$`). |

**Sources:** [.github/workflows/playwright.yml:42-44](), [e2e/login.setup.ts:5-6]()

### HTTPS Certificate Setup

E2E tests require HTTPS development certificates for the Blazor `WebApp` and `Identity.API`. In the CI pipeline, certificates are managed using:

1. `dotnet dev-certs https --clean`
2. `dotnet dev-certs https --trust`

**Sources:** [.github/workflows/playwright.yml:32-36]()

## Test Execution Flow

### End-to-End Sequence

```mermaid
sequenceDiagram
    participant CI as "GitHub Actions Runner"
    participant Setup as "Playwright Setup"
    participant AppHost as "eShop.AppHost"
    participant Browser as "Chromium"
    participant WebApp as "WebApp (Blazor)"
    participant Identity as "Identity.API"
    
    CI->>CI: dotnet dev-certs https --trust
    CI->>Setup: npx playwright test
    Setup->>AppHost: dotnet run (src/eShop.AppHost)
    activate AppHost
    AppHost->>WebApp: Start Service
    AppHost->>Identity: Start Service
    
    Setup->>Browser: Launch login.setup.ts
    Browser->>WebApp: Navigate to /
    Browser->>WebApp: Click 'Sign in'
    WebApp->>Identity: Redirect to Login
    Browser->>Identity: Enter bob/Pass123$
    Identity-->>Browser: Auth Cookie/Token
    Browser->>Setup: Save playwright/.auth/user.json
    
    Setup->>Browser: Launch AddItemTest.spec.ts
    Browser->>WebApp: Use user.json state
    Browser->>WebApp: Click 'Adventurer GPS Watch'
    Browser->>WebApp: Click 'Add to shopping bag'
    Browser->>WebApp: Assert "Total" visible
    
    deactivate AppHost
```

**Sources:** [playwright.config.ts:33-49](), [e2e/login.setup.ts:8-20](), [e2e/AddItemTest.spec.ts:3-16]()

## CI/CD Integration

### GitHub Actions Workflow

E2E tests execute automatically via the `playwright.yml` workflow.

#### Trigger Configuration

The workflow triggers on:
- **Push events** to the `main` branch.
- **Pull request events** targeting the `main` branch.

It excludes paths that do not affect the web stack, such as `src/ClientApp/**` (MAUI).

**Sources:** [.github/workflows/playwright.yml:2-16]()

### Artifact Retention

Test reports are automatically uploaded as GitHub Actions artifacts:

- **Artifact Name:** `playwright-report`
- **Source Path:** `playwright-report/`
- **Retention:** 30 days
- **Condition:** Always uploaded (`if: always()`), allowing debugging of failed runs.

**Sources:** [.github/workflows/playwright.yml:45-50]()

## Implemented Test Scenarios

The codebase includes several critical path tests located in the `e2e/` directory:

| Test File | Scenario | Logic |
|-----------|----------|-------|
| `BrowseItemTest.spec.ts` | Anonymous Browsing | Navigates to home, clicks a product, and verifies the product detail page heading. |
| `AddItemTest.spec.ts` | Cart Operations | (Authenticated) Adds "Adventurer GPS Watch" to the bag and verifies the quantity in the shopping bag view. |
| `RemoveItemTest.spec.ts` | Cart Operations | (Authenticated) Verifies removal of items from the shopping bag. |
| `login.setup.ts` | Authentication | Performs the login flow and exports the session state. |

**Sources:** [e2e/BrowseItemTest.spec.ts:3-13](), [e2e/AddItemTest.spec.ts:3-16](), [e2e/login.setup.ts:8-20](), [playwright.config.ts:40]()

## Local Development Workflow

### Running Tests Locally

To execute the E2E suite on a developer machine:

1. **Install Dependencies**:
   ```bash
   npm ci
   npx playwright install chromium
   ```
2. **Setup Environment**:
   Ensure a `.env` file exists or set environment variables for `USERNAME1` and `PASSWORD`.
3. **Execute**:
   ```bash
   npx playwright test
   ```

**Sources:** [playwright.config.ts:2](), [package.json:12-16]()

---

# Page: DevOps & Deployment

# DevOps & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/tsaoptions.json](.config/tsaoptions.json)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/pr-validation-maui.yml](.github/workflows/pr-validation-maui.yml)
- [.github/workflows/pr-validation.yml](.github/workflows/pr-validation.yml)
- [ci.yml](ci.yml)
- [src/WebApp/GlobalUsings.cs](src/WebApp/GlobalUsings.cs)
- [src/WebApp/Program.cs](src/WebApp/Program.cs)
- [src/eShop.AppHost/Properties/launchSettings.json](src/eShop.AppHost/Properties/launchSettings.json)

</details>



This document provides an overview of the development workflows, continuous integration/continuous deployment (CI/CD) pipelines, and deployment strategies for the eShop reference application. It covers the local development experience orchestrated by .NET Aspire, the automated testing and validation performed through GitHub Actions, and the deployment of the application to Azure using Azure Developer CLI (`azd`).

For detailed setup instructions, see [Development Environment Setup](#7.1). For comprehensive CI/CD pipeline documentation, see [CI/CD Pipelines](#7.2). For Azure deployment procedures, see [Azure Deployment](#7.3).

---

## Overview

The eShop application follows a modern DevOps approach that emphasizes:

- **Local-first development** - .NET Aspire orchestrates all services and infrastructure locally with minimal configuration.
- **Automated validation** - Multiple GitHub Actions workflows validate code quality and end-to-end functionality on every pull request.
- **Cloud-native deployment** - Azure Developer CLI provides a streamlined deployment experience to Azure Container Apps.
- **Observability-first** - OpenTelemetry integration provides comprehensive monitoring from development through production.

The development-to-deployment pipeline is designed to maintain consistency across environments while minimizing friction for developers.

---

## Local Development Workflow

The eShop application uses .NET Aspire as the central orchestration platform for local development. This eliminates the need for complex Docker Compose configurations or manual service management.

### Starting the Application

The application can be started in multiple ways:

**Visual Studio (Windows):**
1. Open `eShop.Web.slnf` solution filter.
2. Ensure `eShop.AppHost.csproj` is the startup project.
3. Press F5 (debug) or Ctrl-F5 (run without debugging).

**Command Line (All Platforms):**
```bash
dotnet run --project src/eShop.AppHost/eShop.AppHost.csproj
```

The console output displays the Aspire Dashboard URL, which is configured in the launch settings [src/eShop.AppHost/Properties/launchSettings.json:8-13]().

### Launch Configuration

The `eShop.AppHost` project uses the following launch configuration:

| Setting | Value | Purpose |
|---------|-------|---------|
| `applicationUrl` | `https://localhost:19888` | Aspire Dashboard HTTPS endpoint [src/eShop.AppHost/Properties/launchSettings.json:8]() |
| `DOTNET_DASHBOARD_OTLP_ENDPOINT_URL` | `https://localhost:18076` | OpenTelemetry Protocol endpoint for telemetry ingestion [src/eShop.AppHost/Properties/launchSettings.json:12]() |
| `DOTNET_RESOURCE_SERVICE_ENDPOINT_URL` | `https://localhost:19076` | Resource management endpoint [src/eShop.AppHost/Properties/launchSettings.json:13]() |
| `ASPNETCORE_ENVIRONMENT` | `Development` | ASP.NET Core environment [src/eShop.AppHost/Properties/launchSettings.json:10]() |

**Sources:** [src/eShop.AppHost/Properties/launchSettings.json:1-17]()

---

## Continuous Integration & Validation

The eShop project uses GitHub Actions to automate validation on every pull request and push to the main branch. The CI system is split into specialized workflows to optimize build times.

### PR Validation Workflow

The primary validation workflow (`pr-validation.yml`) validates the core web services on `ubuntu-latest`. It builds the solution filter `eShop.Web.slnf` [.github/workflows/pr-validation.yml:27]() and runs the associated tests [.github/workflows/pr-validation.yml:29]().

**Sources:** [.github/workflows/pr-validation.yml:1-29]()

### Playwright E2E Tests Workflow

The end-to-end testing workflow (`playwright.yml`) validates complete user flows using browser automation.

**Key configuration:**
- **Runner:** `ubuntu-latest` [.github/workflows/playwright.yml:20]()
- **Browser:** Chromium [.github/workflows/playwright.yml:38]()
- **HTTPS Setup:** Installs and trusts .NET developer certificates [.github/workflows/playwright.yml:35-36]()
- **Environment:** Sets `ESHOP_USE_HTTP_ENDPOINTS: 1` for the test run [.github/workflows/playwright.yml:42]()

**Sources:** [.github/workflows/playwright.yml:1-50]()

### MAUI Validation Workflow

The MAUI-specific workflow (`pr-validation-maui.yml`) runs on `windows-latest` to validate the mobile client application [.github/workflows/pr-validation-maui.yml:21](). It installs necessary workloads for Android, iOS, and MacCatalyst [.github/workflows/pr-validation-maui.yml:33-36]() before building `src/ClientApp/ClientApp.csproj` [.github/workflows/pr-validation-maui.yml:39]().

**Sources:** [.github/workflows/pr-validation-maui.yml:1-42]()

### Workflow Traceability

The following diagram bridges the CI/CD pipeline logic to the specific project entities and workflows.

**CI/CD Pipeline to Project Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions"
        W_PR["pr-validation.yml"]
        W_PW["playwright.yml"]
        W_MAUI["pr-validation-maui.yml"]
    end

    subgraph "Code Entities"
        SLNF["eShop.Web.slnf"]
        CSPROJ_MAUI["ClientApp.csproj"]
        CSPROJ_TESTS["ClientApp.UnitTests.csproj"]
    end

    W_PR -->|Builds| SLNF
    W_MAUI -->|Builds| CSPROJ_MAUI
    W_MAUI -->|Tests| CSPROJ_TESTS
    W_PW -->|Validates| SLNF
```
**Sources:** [.github/workflows/pr-validation.yml:27](), [.github/workflows/pr-validation-maui.yml:39-42](), [.github/workflows/playwright.yml:1-10]()

---

## Azure Deployment

The eShop application is designed for deployment to Azure using the Azure Developer CLI (`azd`), which integrates with .NET Aspire to provision infrastructure and deploy services.

### Azure Developer CLI Workflow

The deployment process typically involves:
1. `azd auth login`: Authenticate with Azure.
2. `azd init`: Initialize the project and detect the Aspire manifest.
3. `azd up`: Provision Azure resources (Container Apps, PostgreSQL, Redis) and deploy the application.

### Infrastructure Orchestration

The deployment maps local Aspire resources to Azure-native services:
- **Services** map to **Azure Container Apps**.
- **PostgreSQL** resources map to **Azure Database for PostgreSQL flexible server**.
- **Redis** resources map to **Azure Cache for Redis**.

**Deployment and Resource Mapping**
```mermaid
graph TD
    subgraph "Aspire AppHost"
        AH["eShop.AppHost"]
        SD["AddServiceDefaults()"]
    end

    subgraph "Azure Resources (azd up)"
        ACA["Azure Container Apps"]
        APG["Azure Database for PostgreSQL"]
        AR["Azure Cache for Redis"]
        AI["Application Insights"]
    end

    AH -->|Orchestrates| ACA
    SD -->|Configures| AI
    AH -->|Provisions| APG
    AH -->|Provisions| AR
```
**Sources:** [src/WebApp/Program.cs:6](), [src/eShop.AppHost/Properties/launchSettings.json:1-17]()

---

## Summary

The eShop DevOps & Deployment strategy emphasizes consistency from local development to cloud production.

1. **Local Setup:** Uses .NET Aspire and WinGet for automated environment configuration. For details, see [Development Environment Setup](#7.1).
2. **CI/CD:** Specialized GitHub Actions workflows for Web, E2E (Playwright), and MAUI. For details, see [CI/CD Pipelines](#7.2).
3. **Azure:** Native deployment to Azure Container Apps via `azd`. For details, see [Azure Deployment](#7.3).

**Sources:** [.github/workflows/pr-validation.yml:1-29](), [.github/workflows/playwright.yml:1-50](), [.github/workflows/pr-validation-maui.yml:1-42](), [src/eShop.AppHost/Properties/launchSettings.json:1-17]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/configuration.vs.winget](.config/configuration.vs.winget)
- [.config/configuration.vsCode.winget](.config/configuration.vsCode.winget)
- [.devcenter/catalog/definitions/imagedefinition.yaml](.devcenter/catalog/definitions/imagedefinition.yaml)
- [README.md](README.md)
- [global.json](global.json)

</details>



This document details the development environment setup requirements and configuration steps needed to build and run the eShop reference application locally. It covers prerequisites, platform-specific installation procedures, and initial configuration for development across Windows, macOS, and Linux environments.

For information about CI/CD pipeline configuration and automated deployments, see [CI/CD Pipelines](#7.2). For details about the overall solution structure, see [Solution Organization](#2.1).

## Prerequisites Overview

The eShop application requires several core components to be installed and configured before development can begin. This version of eShop is based on .NET 10 [global.json:3-3](). The following diagram illustrates the dependency hierarchy for setting up a complete development environment:

### Environment Dependency Graph
```mermaid
graph TD
    subgraph "Core Requirements"
        DotNet10["dotnet 10 SDK"]
        Docker["Docker Desktop"]
        Git["Git"]
    end
    
    subgraph "IDE Options"
        VS2022["Visual Studio 2022 17.10+"]
        VSCode["Visual Studio Code"]
        DevHome["Dev Home"]
    end
    
    subgraph "Required Workloads"
        AspNetWeb["ASP.NET and web development"]
        AspireSDK[".NET Aspire SDK"]
        MauiWorkload[".NET MAUI workload (Optional)"]
    end
    
    subgraph "Automated Setup Tools"
        WinGetVS[".config/configuration.vs.winget"]
        WinGetVSCode[".config/configuration.vsCode.winget"]
        WinGetModule["Microsoft.WinGet.Configuration"]
    end
    
    DotNet10 --> VS2022
    DotNet10 --> VSCode
    Docker --> VS2022
    Docker --> VSCode
    Git --> VS2022
    Git --> VSCode
    
    VS2022 --> AspNetWeb
    VS2022 --> AspireSDK
    VS2022 --> MauiWorkload
    
    VSCode --> MauiWorkload
    
    WinGetModule --> WinGetVS
    WinGetModule --> WinGetVSCode
    WinGetVS --> VS2022
    WinGetVSCode --> VSCode
    
    DevHome --> WinGetVS
```

**Sources:** [README.md:11-26](), [global.json:1-6](), [.config/configuration.vs.winget:51-117](), [.config/configuration.vsCode.winget:51-182]()

## Platform-Specific Setup Procedures

### Windows with Visual Studio

The most comprehensive development experience is available on Windows using Visual Studio 2022. This setup provides full debugging capabilities, integrated Aspire dashboard, and MAUI development support.

#### Manual Installation

1. **Install Visual Studio 2022** (version 17.10 or newer) [README.md:22-22]().
2. **Select Workloads**:
   - `ASP.NET and web development` workload [README.md:24-24]().
   - `.NET Aspire SDK` component in `Individual components` [README.md:25-25]().
   - Optional: `.NET Multi-platform App UI development` for mobile client development [README.md:26-26]().
3. **Install Docker Desktop** and ensure it's running before launching the application [README.md:19-19]().

#### Automated Installation via WinGet

The repository includes WinGet configuration files to automate environment setup [README.md:30-36](). These files use Desired State Configuration (DSC) to install the SDK, IDE, and necessary workloads.

**Visual Studio Configuration (`.config/configuration.vs.winget`):**
- **SDK**: `Microsoft.DotNet.SDK.Preview` [.config/configuration.vs.winget:63-63]().
- **IDE**: `Microsoft.VisualStudio.2022.Community.Preview` [.config/configuration.vs.winget:102-102]().
- **Components**: `Microsoft.VisualStudio.Workload.NetWeb`, `Microsoft.VisualStudio.Workload.NetCrossPlat`, and `aspire` [.config/configuration.vs.winget:115-115]().

**Command to execute:**
```powershell
install-Module -Name Microsoft.WinGet.Configuration -AllowPrerelease -AcceptLicense -Force
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
get-WinGetConfiguration -file .\.configurations\vside.dsc.yaml | Invoke-WinGetConfiguration -AcceptConfigurationAgreements
```

**Sources:** [README.md:21-41](), [.config/configuration.vs.winget:1-117]()

### Cross-Platform Setup (macOS, Linux, Windows without Visual Studio)

For development environments that don't use Visual Studio, the setup focuses on the .NET 10 SDK and optional tooling.

#### Core Requirements

1. **Install .NET 10 SDK** (specified as `10.0.100` in [global.json:3-3]()).
2. **Install Docker Desktop** and ensure it's running [README.md:19-19]().
3. **Optional: Install Visual Studio Code** with **C# Dev Kit** [README.md:58-58]().
4. **Optional: Install .NET MAUI Workload** for mobile development [README.md:59-59]().

#### Automated Visual Studio Code Setup

The repository provides a WinGet configuration specifically for VS Code environments [README.md:49-54]().

**VS Code Configuration (`.config/configuration.vsCode.winget`):**
- **Extensions**:
    - `ms-azuretools.azure-dev` (Azure Developer CLI) [.config/configuration.vsCode.winget:115-115]().
    - `ms-dotnettools.csdevkit` (C# Dev Kit) [.config/configuration.vsCode.winget:167-167]().
    - `ms-dotnettools.dotnet-maui` (.NET MAUI) [.config/configuration.vsCode.winget:180-180]().
    - `ms-azuretools.vscode-docker` (Docker) [.config/configuration.vsCode.winget:154-154]().

**Sources:** [README.md:42-62](), [.config/configuration.vsCode.winget:1-182]()

## Running the Application

The eShop application uses .NET Aspire for orchestration, which requires specific startup procedures.

### Solution Execution Logic
```mermaid
graph LR
    subgraph "Startup Options"
        VSStartup["Visual Studio (Ctrl+F5)"]
        TerminalStartup["dotnet run"]
    end
    
    subgraph "Solution Entities"
        WebSlnf["eShop.Web.slnf"]
        AppHost["src/eShop.AppHost/eShop.AppHost.csproj"]
    end
    
    subgraph "Runtime Requirements"
        DockerRunning["Docker Desktop Engine"]
        HttpsCerts["ASP.NET Core HTTPS Certs"]
    end
    
    subgraph "Entry Points"
        AspireDashboard["Aspire Dashboard (Port 19888)"]
        WebApp["WebApp (Blazor)"]
    end
    
    VSStartup --> WebSlnf
    WebSlnf --> AppHost
    TerminalStartup --> AppHost
    
    DockerRunning --> AppHost
    HttpsCerts --> AppHost
    
    AppHost --> AspireDashboard
    AspireDashboard --> WebApp
```

### Visual Studio Startup

1. Open `eShop.Web.slnf` in Visual Studio [README.md:69-69]().
2. Ensure `eShop.AppHost.csproj` is the startup project [README.md:70-70]().
3. Hit **Ctrl-F5** to launch Aspire [README.md:71-71]().

### Terminal Startup

Execute the following command from the repository root [README.md:75-75]():

```powershell
dotnet run --project src/eShop.AppHost/eShop.AppHost.csproj
```

Monitor the console output for the login URL to the Aspire dashboard (e.g., `http://localhost:19888/login?t=...`) [README.md:79-79]().

**Sources:** [README.md:63-83]()

## AI Services Configuration

The eShop application includes AI-powered features like semantic search.

### Azure OpenAI Setup

To use Azure OpenAI, update `src/eShop.AppHost/appsettings.json` with your credentials [README.md:86-92]():

```json
"ConnectionStrings": {
  "OpenAi": "Endpoint=xxx;Key=xxx;"
}
```

In `src/eShop.AppHost/Program.cs`, set the toggle to `true` [README.md:94-98]():
```csharp
bool useOpenAI = true;
```

**Sources:** [README.md:84-101]()

## Azure Deployment Setup

The application supports deployment via the **Azure Developer CLI (azd)** [README.md:102-106]().

1. **Login**: `azd auth login` [README.md:109-109]().
2. **Initialize**: `azd init` from the repo root [README.md:111-112]().
3. **Provision & Deploy**: `azd up` [README.md:123-123]().

**Sources:** [README.md:102-131]()

## Development Environment Verification

| Step | Verification Action | Expected Result |
|------|---------------------|-----------------|
| 1 | `dotnet --version` | Should return `10.0.100` or later [global.json:3-3](). |
| 2 | Docker Desktop | Engine is running and "Containers" tab is accessible [README.md:66-66](). |
| 3 | HTTPS Certs | `dotnet dev-certs https --trust` has been run [README.md:82-82](). |
| 4 | Aspire Dashboard | Accessing the terminal-provided URL shows all services (Catalog, Basket, etc.) as "Running" [README.md:77-79](). |

**Sources:** [README.md:63-83](), [global.json:1-6]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/tsaoptions.json](.config/tsaoptions.json)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/markdownlint-problem-matcher.json](.github/workflows/markdownlint-problem-matcher.json)
- [.github/workflows/markdownlint.yml](.github/workflows/markdownlint.yml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/pr-validation-maui.yml](.github/workflows/pr-validation-maui.yml)
- [.github/workflows/pr-validation.yml](.github/workflows/pr-validation.yml)
- [.markdownlint.json](.markdownlint.json)
- [.markdownlintignore](.markdownlintignore)
- [Directory.Packages.props](Directory.Packages.props)
- [ci.yml](ci.yml)
- [src/ClientApp/ClientApp.csproj](src/ClientApp/ClientApp.csproj)
- [src/ClientApp/ViewModels/OrderDetailViewModel.cs](src/ClientApp/ViewModels/OrderDetailViewModel.cs)
- [src/HybridApp/Components/Routes.razor](src/HybridApp/Components/Routes.razor)
- [src/HybridApp/HybridApp.csproj](src/HybridApp/HybridApp.csproj)
- [src/WebApp/GlobalUsings.cs](src/WebApp/GlobalUsings.cs)
- [src/WebApp/Program.cs](src/WebApp/Program.cs)
- [src/eShop.AppHost/Properties/launchSettings.json](src/eShop.AppHost/Properties/launchSettings.json)
- [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj](tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj)

</details>



This document describes the Continuous Integration (CI) and Continuous Deployment (CD) pipelines implemented for the eShop reference application. It covers the GitHub Actions workflows used for automated testing, dependency management, and the deployment processes for hosting the application in Azure.

## 1. CI/CD Overview

The eShop application uses automated CI/CD pipelines to validate code changes, run tests, and maintain dependency health. These pipelines ensure code quality across a diverse stack including .NET microservices, Blazor web frontends, and .NET MAUI mobile applications.

```mermaid
graph TB
    subgraph "Development"
        Dev["Developer Workstation"] --> |"git push"| GitHub["GitHub Repository"]
    end
    
    subgraph "Continuous Integration (GitHub Actions)"
        GitHub --> |"Web/API PR"| PRValidation["pr-validation.yml"]
        GitHub --> |"Push to main"| E2ETests["playwright.yml"]
        GitHub --> |"Mobile PR"| MAUIValidation["pr-validation-maui.yml"]
        GitHub --> |"Docs PR"| MDLint["markdownlint.yml"]
        
        PRValidation --> UnitTests["dotnet test (Web.slnf)"]
        E2ETests --> PlaywrightTests["npx playwright test"]
        MAUIValidation --> MobileTests["dotnet test (ClientApp)"]
    end

    subgraph "Dependency Management"
        Dependabot["Dependabot"] --> |"Weekly Scan"| DirectoryProps["Directory.Packages.props"]
    end
    
    subgraph "Continuous Deployment"
        GitHub --> |"Azure Developer CLI"| AzureDeploy["azd up"]
        AzureDeploy --> AzureResources["Azure Container Apps / Postgres / Redis"]
    end
```

Sources: [.github/workflows/pr-validation.yml:1-20](), [.github/workflows/playwright.yml:1-16](), [.github/workflows/pr-validation-maui.yml:1-18](), [.github/dependabot.yml:1-13]()

## 2. GitHub Actions Workflows

### 2.1 Web and Service Validation
The `pr-validation.yml` workflow focuses on the backend services and the Blazor web application. To optimize performance, it utilizes a solution filter `eShop.Web.slnf` to build and test only the web-related projects, excluding mobile-specific code.

*   **Runner**: `ubuntu-latest` [.github/workflows/pr-validation.yml:21]()
*   **Key Command**: `dotnet test --solution eShop.Web.slnf` [.github/workflows/pr-validation.yml:28-29]()
*   **Exclusions**: Ignores changes in `src/ClientApp/**` and `tests/ClientApp.UnitTests/**` [.github/workflows/pr-validation.yml:7-8]()

### 2.2 End-to-End Testing (Playwright)
The `playwright.yml` workflow executes browser-based automation against the integrated system. It targets the `main` branch to ensure that the core user flows remain functional.

*   **Environment Setup**: Installs .NET 10.0.x (preview), Node.js, and Chromium [.github/workflows/playwright.yml:23-38]()
*   **Certificate Management**: Configures .NET HTTPS development certificates to allow secure local communication during the test run [.github/workflows/playwright.yml:32-36]()
*   **Execution**: Runs `npx playwright test` with environment variables for test credentials (e.g., `USERNAME1: bob`) [.github/workflows/playwright.yml:40-44]()

### 2.3 Mobile (MAUI) Validation
The `pr-validation-maui.yml` workflow is specialized for the .NET MAUI client applications. Because MAUI requires specific platform SDKs, this workflow runs on a Windows runner.

```mermaid
sequenceDiagram
    participant G as GitHub Action
    participant W as Windows Runner
    participant D as .NET CLI
    
    G->>W: Initialize Job
    W->>D: dotnet workload update
    W->>D: dotnet workload install android ios maccatalyst maui
    W->>D: dotnet build src/ClientApp/ClientApp.csproj
    W->>D: dotnet test tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj
    D-->>G: Test Results
```

Sources: [.github/workflows/pr-validation-maui.yml:21-42]()

## 3. Automated Dependency Management

eShop uses Central Package Management (CPM) via `Directory.Packages.props` to maintain consistent versions across the entire solution [.Directory.Packages.props:3](). Dependabot is configured to update these versions automatically.

### 3.1 Dependabot Configuration
The `.github/dependabot.yml` file groups updates to reduce PR noise. This ensures that related packages (like all Aspire or all EntityFrameworkCore packages) are updated together.

| Group Name | Patterns |
| :--- | :--- |
| **Aspire** | `Aspire.*`, `Microsoft.Extensions.ServiceDiscovery.*` |
| **EntityFrameworkCore** | `Microsoft.EntityFrameworkCore.*` |
| **OpenTelemetry** | `OpenTelemetry.*` |
| **Identity** | `Duende.*` |

Sources: [.github/dependabot.yml:14-61]()

### 3.2 Central Package Management (CPM)
The `Directory.Packages.props` file serves as the single source of truth for package versions. For example:
*   **Aspire Components**: Versioned via `$(AspireVersion)` (e.g., `13.2.0`) [.Directory.Packages.props:7, 15-23]()
*   **Runtime/ASP.NET**: Versioned via `$(DotnetPackagesVersion)` (e.g., `10.0.5`) [.Directory.Packages.props:5, 31-41]()

## 4. Azure Pipeline Integration
In addition to GitHub Actions, the repository contains a `ci.yml` configuration for Azure Pipelines, typically used for internal Microsoft validation. It uses the `1ES.Unofficial.PipelineTemplate.yml` and includes security compliance steps like `policheck` and `tsa` [.ci.yml:20-26]().

*   **Pool**: `NetCore1ESPool-Svc-Internal` on `windows` [.ci.yml:28-30]()
*   **Build**: Compiles `eShop.Web.slnf` using the `UseDotNet@2` task [.ci.yml:41-44]()

## 5. Deployment Automation with azd

The application is optimized for the Azure Developer CLI (`azd`). The deployment flow leverages the `eShop.AppHost` project to orchestrate resource provisioning.

```mermaid
graph TD
    subgraph "Azure Developer CLI (azd) Workflow"
        A[azd auth login] --> B[azd init]
        B --> C[azd up]
        C --> D{Provisioning}
        D --> E[PostgreSQL with pgvector]
        D --> F[Redis Cache]
        D --> G[RabbitMQ]
        C --> H{Deployment}
        H --> I[Container Apps]
    end
```

### 5.1 Service Mapping
During `azd up`, the system maps project references in the AppHost to Azure Container Apps. For example, the `WebApp` project defined in `src/WebApp/Program.cs` is exposed as the primary entry point for the user [.src/WebApp/Program.cs:4-12]().

## 6. Summary of CI/CD Scope

| Scope | Workflow File | Primary Tool | Runner OS |
| :--- | :--- | :--- | :--- |
| **Backend/Web** | `pr-validation.yml` | `dotnet test` | Ubuntu |
| **Mobile (MAUI)** | `pr-validation-maui.yml` | `dotnet workload` | Windows |
| **E2E Testing** | `playwright.yml` | `playwright` | Ubuntu |
| **Documentation** | `markdownlint.yml` | `markdownlint-cli` | Ubuntu |
| **Dependencies** | `dependabot.yml` | GitHub Dependabot | N/A |

Sources: [.github/workflows/pr-validation.yml](), [.github/workflows/pr-validation-maui.yml](), [.github/workflows/playwright.yml](), [.github/workflows/markdownlint.yml]()

---

# Page: Azure Deployment

# Azure Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcenter/catalog/definitions/imagedefinition.yaml](.devcenter/catalog/definitions/imagedefinition.yaml)
- [README.md](README.md)
- [es-metadata.yml](es-metadata.yml)
- [global.json](global.json)
- [src/eShop.AppHost/eShop.AppHost.csproj](src/eShop.AppHost/eShop.AppHost.csproj)
- [tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj](tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj)
- [tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj](tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj)

</details>



## Purpose and Scope

This document describes the process of deploying the eShop application to Azure using the Azure Developer CLI (`azd`). It covers the initialization workflow, resource provisioning via .NET Aspire orchestration, service deployment to Azure Container Apps, and redeployment strategies. This guide focuses on the technical implementation of the `azd` workflow as it pertains to the `eShop.AppHost` project.

---

## Overview

The eShop application leverages the Azure Developer CLI (`azd`) to bridge the gap between local development with .NET Aspire and cloud-scale deployment. The `azd` toolchain automatically inspects the .NET Aspire project structure defined in `src/eShop.AppHost/eShop.AppHost.csproj` [src/eShop.AppHost/eShop.AppHost.csproj:1-32]() and maps the orchestrated resources to native Azure services.

---

## Deployment Workflow

### Prerequisites

Before deploying, the environment must be configured with the following tools:

| Requirement | Purpose |
|------------|---------|
| Azure Developer CLI (`azd`) | Orchestrates the deployment process and manages Azure environments [README.md:106-106]() |
| Azure Subscription | Target for resource provisioning and billing |
| Docker Desktop | Required for containerizing microservices during the build phase [README.md:19-19]() |
| .NET 10 SDK | Required to build the solution and run the AppHost [global.json:1-6]() |

**Sources:** [README.md:102-106](), [global.json:1-6]()

---

### Deployment Process Diagram

The following diagram illustrates the data flow from the local developer environment to the deployed Azure infrastructure, mapping Aspire resource names to their cloud counterparts.

```mermaid
graph TB
    subgraph "Local Environment"
        Dev["Developer"]
        AzdCLI["azd CLI"]
        AppHost["eShop.AppHost.csproj"]
    end
    
    subgraph "Azure Developer CLI Commands"
        Auth["azd auth login"]
        Init["azd init"]
        Up["azd up"]
    end
    
    subgraph "Azure Resource Group"
        subgraph "Managed Infrastructure"
            ACA["Azure Container Apps Environment"]
            ACR["Azure Container Registry"]
            AI["Application Insights"]
        end
        
        subgraph "Provisioned Services"
            CatalogDB["catalogdb<br/>(PostgreSQL Flexible)"]
            OrderingDB["orderingdb<br/>(PostgreSQL Flexible)"]
            IdentityDB["identitydb<br/>(PostgreSQL Flexible)"]
            BasketCache["basketcache<br/>(Azure Cache for Redis)"]
            EventBus["eventbus<br/>(Azure Service Bus)"]
        end
        
        subgraph "Microservice Containers"
            WebApp["webapp"]
            CatalogAPI["catalog-api"]
            BasketAPI["basket-api"]
            OrderingAPI["ordering-api"]
            IdentityAPI["identity-api"]
            Processors["Order/Payment Processors"]
        end
    end
    
    Dev --> Auth
    Dev --> Init
    Dev --> Up
    
    Init --> AzdCLI
    Up --> AzdCLI
    
    AzdCLI -->|"Inspects Dependencies"| AppHost
    
    Up -->|"1. Provision"| ACA
    Up -->|"1. Provision"| ProvisionedServices
    Up -->|"2. Build & Push"| ACR
    Up -->|"3. Deploy"| MicroserviceContainers
    
    CatalogAPI --> CatalogDB
    OrderingAPI --> OrderingDB
    IdentityAPI --> IdentityDB
    BasketAPI --> BasketCache
    CatalogAPI & OrderingAPI & Processors --> EventBus
    MicroserviceContainers --> AI
```

**Sources:** [README.md:102-130](), [src/eShop.AppHost/eShop.AppHost.csproj:11-30]()

---

## Step-by-Step Deployment

### 1. Authentication
The first step is establishing a secure session with Azure:
```sh
azd auth login
```
**Sources:** [README.md:108-109]()

### 2. Initialization
Running `azd init` in the root of the repository initializes the project for Azure deployment. During this process, `azd` detects the .NET Aspire project and prompts for configuration:
- **Code Detection**: Select `Use code in the current directory`.
- **Project Type**: Confirm `.NET (Aspire)`.
- **Service Exposure**: Select `webapp` to be exposed to the internet.
- **Environment Name**: Provide a unique identifier for the environment.

**Sources:** [README.md:111-119]()

### 3. Provisioning and Deployment
The `azd up` command combines infrastructure provisioning and code deployment:
```sh
azd up
```
This command performs the following technical tasks:
1. **Bicep Generation**: Generates Azure Resource Manager templates based on the `AppHost` resource definitions (e.g., `Aspire.Hosting.PostgreSQL` [src/eShop.AppHost/eShop.AppHost.csproj:14-14]()).
2. **Infrastructure Provisioning**: Creates the Resource Group and services like PostgreSQL Flexible Server and Azure Service Bus.
3. **Container Packaging**: Packages each project referenced in `AppHost` (e.g., `Catalog.API.csproj` [src/eShop.AppHost/eShop.AppHost.csproj:22-22]()) into Docker images.
4. **Deployment**: Pushes images to ACR and updates the Azure Container Apps.

**Sources:** [README.md:121-130](), [src/eShop.AppHost/eShop.AppHost.csproj:11-30]()

---

## Azure Resource Mapping

The .NET Aspire components in `eShop.AppHost` are mapped to Azure-native services by the Azure Developer CLI:

| Aspire Package / Resource | Azure Service | File Reference |
|---------------------------|---------------|----------------|
| `Aspire.Hosting.PostgreSQL` | Azure Database for PostgreSQL Flexible Server | [src/eShop.AppHost/eShop.AppHost.csproj:14-14]() |
| `Aspire.Hosting.Redis` | Azure Cache for Redis | [src/eShop.AppHost/eShop.AppHost.csproj:13-13]() |
| `Aspire.Hosting.RabbitMQ` | Azure Service Bus (Standard/Premium) | [src/eShop.AppHost/eShop.AppHost.csproj:12-12]() |
| `Aspire.Hosting.Azure.CognitiveServices` | Azure OpenAI Service | [src/eShop.AppHost/eShop.AppHost.csproj:15-15]() |
| `Aspire.Hosting.Yarp` | Azure Container Apps Ingress | [src/eShop.AppHost/eShop.AppHost.csproj:16-16]() |

**Sources:** [src/eShop.AppHost/eShop.AppHost.csproj:11-18]()

---

## Service Communication and Exposure

In a deployed Azure environment, services communicate over an internal virtual network within the Azure Container Apps Environment. Only the `webapp` is typically configured with an external ingress.

```mermaid
graph LR
    subgraph "Public Internet"
        Client["Web Browser"]
    end

    subgraph "Azure Container Apps Environment (VNET)"
        WebApp["WebApp (Public Ingress)"]
        CatalogAPI["Catalog.API (Internal)"]
        OrderingAPI["Ordering.API (Internal)"]
        IdentityAPI["Identity.API (Internal)"]
        
        WebApp -->|"gRPC / HTTP"| CatalogAPI
        WebApp -->|"HTTP"| IdentityAPI
        WebApp -->|"HTTP"| OrderingAPI
    end

    subgraph "Azure Managed Services"
        PG["PostgreSQL Flexible Server"]
        Redis["Azure Cache for Redis"]
        
        CatalogAPI --> PG
        OrderingAPI --> PG
        IdentityAPI --> PG
        CatalogAPI --> Redis
    end
```

**Sources:** [README.md:118-119](), [src/eShop.AppHost/eShop.AppHost.csproj:21-30]()

---

## Redeployment and Updates

After initial deployment, updates to the application code or infrastructure configuration are handled via the same `azd up` command.

- **Incremental Updates**: `azd` detects changes in the source code for microservices (e.g., `Basket.API` [src/eShop.AppHost/eShop.AppHost.csproj:21-21]()) and only rebuilds and redeploys the affected containers.
- **Zero-Downtime**: Azure Container Apps performs rolling updates by default, ensuring the new revision is healthy before shifting traffic.
- **Environment Management**: Users can manage multiple environments (e.g., `dev`, `prod`) using `azd env` commands to maintain isolation.

**Sources:** [README.md:128-128]()

---

## Troubleshooting and Logs

- **Deployment URL**: At the end of `azd up`, the CLI outputs the public URL for the `webapp`. [README.md:127-127]()
- **Azure Portal**: All resources are grouped under a single Resource Group named after the environment.
- **Logs**: Application logs are streamed to Azure Application Insights. Developers can use `azd logs` to view container logs directly from the terminal.

**Sources:** [README.md:127-130]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [.spectral.yml](.spectral.yml)
- [Directory.Build.targets](Directory.Build.targets)
- [Directory.Packages.props](Directory.Packages.props)
- [nuget.config](nuget.config)
- [src/Basket.API/Extensions/Extensions.cs](src/Basket.API/Extensions/Extensions.cs)
- [src/Catalog.API/Apis/CatalogApi.cs](src/Catalog.API/Apis/CatalogApi.cs)
- [src/Catalog.API/Catalog.API.http](src/Catalog.API/Catalog.API.http)
- [src/Catalog.API/Catalog.API.json](src/Catalog.API/Catalog.API.json)
- [src/Catalog.API/Catalog.API_v2.json](src/Catalog.API/Catalog.API_v2.json)
- [src/Catalog.API/Model/CatalogItem.cs](src/Catalog.API/Model/CatalogItem.cs)
- [src/Catalog.API/Model/PaginationRequest.cs](src/Catalog.API/Model/PaginationRequest.cs)
- [src/Catalog.API/Program.cs](src/Catalog.API/Program.cs)
- [src/Catalog.API/appsettings.json](src/Catalog.API/appsettings.json)
- [src/ClientApp/ClientApp.csproj](src/ClientApp/ClientApp.csproj)
- [src/ClientApp/ViewModels/OrderDetailViewModel.cs](src/ClientApp/ViewModels/OrderDetailViewModel.cs)
- [src/EventBusRabbitMQ/RabbitMQEventBus.cs](src/EventBusRabbitMQ/RabbitMQEventBus.cs)
- [src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs](src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs)
- [src/HybridApp/Components/Routes.razor](src/HybridApp/Components/Routes.razor)
- [src/HybridApp/HybridApp.csproj](src/HybridApp/HybridApp.csproj)
- [src/Identity.API/Identity.API.csproj](src/Identity.API/Identity.API.csproj)
- [src/Ordering.API/Application/Commands/CreateOrderDraftCommandHandler.cs](src/Ordering.API/Application/Commands/CreateOrderDraftCommandHandler.cs)
- [src/Ordering.API/Application/DomainEventHandlers/OrderCancelledDomainEventHandler.cs](src/Ordering.API/Application/DomainEventHandlers/OrderCancelledDomainEventHandler.cs)
- [src/Ordering.API/Application/DomainEventHandlers/OrderShippedDomainEventHandler.cs](src/Ordering.API/Application/DomainEventHandlers/OrderShippedDomainEventHandler.cs)
- [src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToAwaitingValidationDomainEventHandler.cs](src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToAwaitingValidationDomainEventHandler.cs)
- [src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToPaidDomainEventHandler.cs](src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToPaidDomainEventHandler.cs)
- [src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToStockConfirmedDomainEventHandler.cs](src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToStockConfirmedDomainEventHandler.cs)
- [src/Ordering.API/Application/DomainEventHandlers/UpdateOrderWhenBuyerAndPaymentMethodVerifiedDomainEventHandler.cs](src/Ordering.API/Application/DomainEventHandlers/UpdateOrderWhenBuyerAndPaymentMethodVerifiedDomainEventHandler.cs)
- [src/Ordering.API/Program.cs](src/Ordering.API/Program.cs)
- [src/Ordering.Domain/AggregatesModel/OrderAggregate/Order.cs](src/Ordering.Domain/AggregatesModel/OrderAggregate/Order.cs)
- [src/Ordering.Domain/AggregatesModel/OrderAggregate/OrderItem.cs](src/Ordering.Domain/AggregatesModel/OrderAggregate/OrderItem.cs)
- [src/Ordering.Infrastructure/EntityConfigurations/OrderEntityTypeConfiguration.cs](src/Ordering.Infrastructure/EntityConfigurations/OrderEntityTypeConfiguration.cs)
- [src/WebApp/Components/Chatbot/ChatState.cs](src/WebApp/Components/Chatbot/ChatState.cs)
- [src/WebApp/Components/Chatbot/Chatbot.razor](src/WebApp/Components/Chatbot/Chatbot.razor)
- [src/WebApp/appsettings.json](src/WebApp/appsettings.json)
- [src/Webhooks.API/Extensions/Extensions.cs](src/Webhooks.API/Extensions/Extensions.cs)
- [src/Webhooks.API/Program.cs](src/Webhooks.API/Program.cs)
- [src/eShop.ServiceDefaults/Extensions.cs](src/eShop.ServiceDefaults/Extensions.cs)
- [src/eShop.ServiceDefaults/HttpClientExtensions.cs](src/eShop.ServiceDefaults/HttpClientExtensions.cs)
- [src/eShop.ServiceDefaults/OpenApi.Extensions.cs](src/eShop.ServiceDefaults/OpenApi.Extensions.cs)
- [src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs](src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs)
- [src/eShop.ServiceDefaults/eShop.ServiceDefaults.csproj](src/eShop.ServiceDefaults/eShop.ServiceDefaults.csproj)
- [tests/Basket.UnitTests/Basket.UnitTests.csproj](tests/Basket.UnitTests/Basket.UnitTests.csproj)
- [tests/Catalog.FunctionalTests/CatalogApiTests.cs](tests/Catalog.FunctionalTests/CatalogApiTests.cs)
- [tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj](tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj)
- [tests/Ordering.UnitTests/Domain/BuyerAggregateTest.cs](tests/Ordering.UnitTests/Domain/BuyerAggregateTest.cs)
- [tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs](tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs)
- [tests/Ordering.UnitTests/Ordering.UnitTests.csproj](tests/Ordering.UnitTests/Ordering.UnitTests.csproj)

</details>



This glossary defines codebase-specific terms, architectural patterns, and domain concepts utilized within the eShop reference application. It serves as a technical reference for onboarding engineers to map natural language concepts to specific code entities and implementations.

## Core Architectural Terms

### .NET Aspire
The orchestration framework used to manage the distributed application's lifecycle, service discovery, and resource provisioning. The central orchestration logic is defined in the `AppHost` project.
*   **Sources:** [Directory.Packages.props:7-8](), [Directory.Packages.props:15-24]()

### Service Defaults
A shared library (`eShop.ServiceDefaults`) that provides consistent configurations for all microservices, including OpenTelemetry, health checks, and HTTP resilience.
*   **Key Class:** `Extensions` in `src/eShop.ServiceDefaults/Extensions.cs`
*   **Sources:** [src/eShop.ServiceDefaults/Extensions.cs:12-14]()

### Semantic Relevance (AI Search)
A search pattern that uses vector embeddings to find catalog items based on meaning rather than exact keyword matches. This is implemented using `pgvector` in the Catalog API.
*   **Implementation:** `GetItemsBySemanticRelevance` in `src/Catalog.API/Apis/CatalogApi.cs`.
*   **Sources:** [src/Catalog.API/Apis/CatalogApi.cs:60-64](), [Directory.Packages.props:50-51]()

---

## Domain & Code Entities

### Catalog Item
The primary entity representing a product in the store. It includes metadata like name, description, price, and a reference to its `CatalogType` and `CatalogBrand`.
*   **Code Pointer:** `eShop.Catalog.API.Model.CatalogItem`
*   **Sources:** [src/Catalog.API/Model/CatalogItem.cs:1-10](), [src/Catalog.API/Apis/CatalogApi.cs:134-156]()

### Integration Event
A cross-service message used to maintain eventual consistency across microservices. These are published to the `RabbitMQEventBus`.
*   **Base Class:** `IntegrationEvent`
*   **Transport:** `RabbitMQEventBus`
*   **Sources:** [src/EventBusRabbitMQ/RabbitMQEventBus.cs:31-33]()

### ChatState
A scoped state manager for the Blazor-based AI chatbot. It manages the conversation history and handles "Function Calling" (Tools) to interact with the Catalog and Basket services.
*   **Code Pointer:** `eShop.WebApp.Chatbot.ChatState`
*   **Sources:** [src/WebApp/Components/Chatbot/ChatState.cs:9-49]()

---

## Technical Patterns

### API Versioning
The application uses `Asp.Versioning` to support multiple versions of HTTP endpoints (e.g., `v1` and `v2`) simultaneously within the same service.
*   **Implementation:** `vApi.MapGroup("api/catalog").HasApiVersion(1, 0)`
*   **Sources:** [src/Catalog.API/Apis/CatalogApi.cs:15-18](), [Directory.Packages.props:11]()

### Semantic Mapping: API to Implementation

The following diagram bridges the high-level API concepts to the specific code-level versioning and documentation entities.

**Diagram: API Versioning and Documentation Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        CA["CatalogApi.cs"]
        V1["v1 Group (HasApiVersion 1.0)"]
        V2["v2 Group (HasApiVersion 2.0)"]
        EXT["OpenApi.Extensions.cs"]
        SCA["MapScalarApiReference"]
    end

    subgraph "Natural Language / User Space"
        REQ["Client Request"]
        DOC["API Documentation (Scalar)"]
    end

    REQ -- "api-version=2.0" --> V2
    REQ -- "api-version=1.0" --> V1
    V1 -- "GetAllItemsV1" --> CA
    V2 -- "GetAllItems" --> CA
    
    CA -- "DescribeApiVersions()" --> EXT
    EXT -- "options.AddDocument" --> SCA
    SCA -- "renders" --> DOC
```
*   **Sources:** [src/Catalog.API/Apis/CatalogApi.cs:15-30](), [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:28-41]()

---

## Infrastructure & Messaging

### Event Bus (RabbitMQ)
The asynchronous messaging backbone. It uses an exchange named `eshop_event_bus` and direct routing based on the event type name.
*   **Key Function:** `PublishAsync`
*   **Sources:** [src/EventBusRabbitMQ/RabbitMQEventBus.cs:20-33]()

### OpenTelemetry Propagation
The process of injecting and extracting trace headers into RabbitMQ messages to ensure distributed tracing spans across service boundaries.
*   **Key Class:** `TextMapPropagator`
*   **Sources:** [src/EventBusRabbitMQ/RabbitMQEventBus.cs:23-24](), [src/EventBusRabbitMQ/RabbitMQEventBus.cs:86-88]()

**Diagram: Distributed Event Flow**
```mermaid
sequenceDiagram
    participant P as "Publisher (e.g. Ordering.API)"
    participant R as "RabbitMQ (eshop_event_bus)"
    participant C as "Subscriber (e.g. Catalog.API)"

    Note over P: RabbitMQEventBus.PublishAsync(@event)
    P->>P: _propagator.Inject(context, properties)
    P->>R: BasicPublishAsync(routingKey: @event.GetType().Name)
    R->>C: OnMessageReceived(eventArgs)
    Note over C: _propagator.Extract(eventArgs.BasicProperties)
    C->>C: ProcessEvent(eventName, message)
```
*   **Sources:** [src/EventBusRabbitMQ/RabbitMQEventBus.cs:31-55](), [src/EventBusRabbitMQ/RabbitMQEventBus.cs:132-154]()

---

## Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **BFF** | Backend for Frontend. A pattern where a dedicated service aggregates data for a specific UI. | `src/Mobile.Bff.Shopping` |
| **MAUI** | Multi-platform App UI. Used for the native mobile client. | `src/ClientApp/ClientApp.csproj` |
| **Scalar** | The tool used for interactive API documentation (replacement for Swagger UI). | `src/eShop.ServiceDefaults/OpenApi.Extensions.cs` |
| **Saga** | A pattern for managing long-running transactions across microservices. | `src/Ordering.API/Application/Sagas` |
| **pgvector** | PostgreSQL extension for storing and querying vector embeddings. | `Directory.Packages.props:50-51` |

*   **Sources:** [src/ClientApp/ClientApp.csproj:18](), [src/eShop.ServiceDefaults/OpenApi.Extensions.cs:31](), [Directory.Packages.props:50-51]()