<!-- source: DeepWiki mcp.deepwiki.com · repo dotnet/eShop · page 8 Glossary · fetched 2026-11-17 -->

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