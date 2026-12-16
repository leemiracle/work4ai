<!-- source: DeepWiki mcp.deepwiki.com · repo dotnet/eShop · page 1 Overview · fetched 2026-11-17 -->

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

