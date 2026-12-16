<!-- source: DeepWiki mcp.deepwiki.com · repo dotnet/eShop · page 3 Backend Services · fetched 2026-11-17 -->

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

