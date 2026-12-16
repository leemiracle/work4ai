<!-- source: DeepWiki mcp.deepwiki.com · repo Sylius/Sylius · page 3 API System · fetched 2026-11-17 -->

# API System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UPGRADE-API-2.0.md](UPGRADE-API-2.0.md)
- [config/packages/security.yaml](config/packages/security.yaml)
- [phpstan-baseline.neon](phpstan-baseline.neon)
- [phpstan.neon.dist](phpstan.neon.dist)
- [src/Sylius/Behat/Client/ApiPlatformSecurityClient.php](src/Sylius/Behat/Client/ApiPlatformSecurityClient.php)
- [src/Sylius/Bundle/ApiBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/ApiBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/ApiBundle/DependencyInjection/SyliusApiExtension.php](src/Sylius/Bundle/ApiBundle/DependencyInjection/SyliusApiExtension.php)
- [src/Sylius/Bundle/ApiBundle/EventSubscriber/KernelRequestEventSubscriber.php](src/Sylius/Bundle/ApiBundle/EventSubscriber/KernelRequestEventSubscriber.php)
- [src/Sylius/Bundle/ApiBundle/Provider/PathPrefixProvider.php](src/Sylius/Bundle/ApiBundle/Provider/PathPrefixProvider.php)
- [src/Sylius/Bundle/ApiBundle/Provider/PathPrefixProviderInterface.php](src/Sylius/Bundle/ApiBundle/Provider/PathPrefixProviderInterface.php)
- [src/Sylius/Bundle/ApiBundle/Provider/PathPrefixes.php](src/Sylius/Bundle/ApiBundle/Provider/PathPrefixes.php)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/CatalogPromotion.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/CatalogPromotion.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/CatalogPromotionAction.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/CatalogPromotionAction.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/CatalogPromotionScope.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/CatalogPromotionScope.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/CatalogPromotionTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/CatalogPromotionTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml](src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/routing.yml](src/Sylius/Bundle/ApiBundle/Resources/config/routing.yml)
- [src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/AdminUser/PersistProcessor.php](src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/AdminUser/PersistProcessor.php)
- [src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/AdminUser/RemoveProcessor.php](src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/AdminUser/RemoveProcessor.php)
- [src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/AvatarImage/PersistProcessor.php](src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/AvatarImage/PersistProcessor.php)
- [src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Channel/RemoveProcessor.php](src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Channel/RemoveProcessor.php)
- [src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Country/PersistProcessor.php](src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Country/PersistProcessor.php)
- [src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Locale/RemoveProcessor.php](src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Locale/RemoveProcessor.php)
- [src/Sylius/Bundle/ApiBundle/StateProcessor/Shop/Address/PersistProcessor.php](src/Sylius/Bundle/ApiBundle/StateProcessor/Shop/Address/PersistProcessor.php)
- [src/Sylius/Bundle/ApiBundle/StateProvider/Shop/Order/Payment/PaymentMethod/CollectionProvider.php](src/Sylius/Bundle/ApiBundle/StateProvider/Shop/Order/Payment/PaymentMethod/CollectionProvider.php)
- [src/Sylius/Bundle/ApiBundle/fixtures/.gitignore](src/Sylius/Bundle/ApiBundle/fixtures/.gitignore)

</details>



## Purpose and Scope

The API System provides a REST API for headless e-commerce operations in Sylius. Built on **API Platform 4.1+**, it exposes products, carts, orders, customers, and other e-commerce entities through standardized REST endpoints. This system enables mobile applications, single-page applications, and third-party integrations to interact with Sylius as a backend-only service, bypassing the traditional server-rendered UI.

The API is divided into two primary sections: **Shop API** for customer-facing operations and **Admin API** for administrative management. It relies heavily on a Command/Query Responsibility Segregation (CQRS) pattern for write operations.

**Sources:** [src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml:12-19](), [src/Sylius/Bundle/ApiBundle/DependencyInjection/SyliusApiExtension.php:58-66](), [src/Sylius/Bundle/ApiBundle/Resources/config/routing.yml:4-22]()

---

## Architecture Overview

The API system follows a layered architecture that separates concerns between presentation (REST API), application logic (command handlers), and domain logic (components). It integrates tightly with Symfony Messenger for asynchronous and synchronous command processing.

### API Platform Integration Architecture

```mermaid
graph TB
    subgraph "Client Applications"
        MobileApp["Mobile App"]
        SPA["Single Page App"]
        ThirdParty["Integrations"]
    end
    
    subgraph "SyliusApiBundle [src/Sylius/Bundle/ApiBundle]"
        APIResources["API Resources<br/>(XML/Attribute Mapping)"]
        Serializers["Serializers/Normalizers<br/>(JSON transformation)"]
        StateProviders["State Providers<br/>(Data Retrieval)"]
        StateProcessors["State Processors<br/>(Data Persistence)"]
    end
    
    subgraph "Infrastructure Layer"
        APCore["API Platform 4.1+"]
        JWT["Lexik JWT Auth"]
        Messenger["Symfony Messenger<br/>(sylius.command_bus)"]
    end
    
    subgraph "Domain Layer [src/Sylius/Component/Core]"
        Entities["Core Entities<br/>(Order, Product)"]
        CommandHandlers["Command Handlers<br/>(PickupCartHandler)"]
    end
    
    MobileApp -->|HTTP JSON-LD| APCore
    SPA -->|HTTP JSON-LD| APCore
    
    APCore --> JWT
    APCore --> APIResources
    
    APIResources --> StateProviders
    APIResources --> StateProcessors
    
    StateProviders --> Entities
    StateProcessors --> Messenger
    
    Messenger --> CommandHandlers
    CommandHandlers --> Entities
```

**Key Components:**

| Component | Identifier/Path | Purpose |
|-----------|--------------|---------|
| **API Path Prefixes** | `sylius.security.api_route` | Defines base routes like `/api/v2/shop` and `/api/v2/admin` [src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml:12-17]() |
| **State Processors** | `Sylius\Bundle\ApiBundle\StateProcessor` | Replaced DataPersisters in API Platform 3/4 to handle write operations [UPGRADE-API-2.0.md:19-23]() |
| **State Providers** | `Sylius\Bundle\ApiBundle\StateProvider` | Replaced DataProviders to handle resource retrieval [UPGRADE-API-2.0.md:19-23]() |
| **Command Bus** | `sylius.command_bus` | The primary bus for executing API write operations [src/Sylius/Bundle/ApiBundle/Resources/config/services.php:41]() |

For details on the underlying framework integration, see [API Platform Integration](#3.1).

**Sources:** [src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml:30-39](), [src/Sylius/Bundle/ApiBundle/Provider/PathPrefixProvider.php:16-37](), [UPGRADE-API-2.0.md:19-30]()

---

## Command-Driven API Operations (CQRS)

Sylius API uses a CQRS approach where "State Processors" dispatch commands to a command bus instead of directly persisting entities. This ensures that complex business logic (like cart recalculation or inventory hold) is handled consistently by dedicated handlers.

### Write Operation Flow

```mermaid
graph LR
    subgraph "Request [HTTP POST/PATCH]"
        Payload["JSON Payload"]
    end

    subgraph "Sylius\Bundle\ApiBundle\StateProcessor"
        Processor["PersistProcessor"]
    end

    subgraph "sylius.command_bus"
        Command["Command DTO<br/>(e.g. PickupCart)"]
        Handler["CommandHandler<br/>(e.g. PickupCartHandler)"]
    end

    subgraph "Domain"
        Order["Order Entity"]
    end

    Payload --> Processor
    Processor -->|Dispatches| Command
    Command --> Handler
    Handler -->|Modifies| Order
```

**Key Command Handlers:**
- **Cart:** `PickupCartHandler`, `AddItemToCartHandler`
- **Checkout:** `ChooseShippingMethodHandler`, `CompleteOrderHandler`
- **Account:** `RegisterShopUserHandler`, `ChangeShopUserPasswordHandler`

For details on how these commands are routed and handled, see [Command Handlers and CQRS](#3.2).

**Sources:** [src/Sylius/Bundle/ApiBundle/Resources/config/routing.yml:9-22](), [UPGRADE-API-2.0.md:31-111](), [src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Country/PersistProcessor.php:25-47]()

---

## API Resources and Serialization

The API exposes the domain model through specialized serialization groups. Sylius 2.0+ enforces a `sylius:` prefix for all API serialization groups to avoid conflicts.

- **Normalization:** Custom normalizers (like `ProductNormalizer`) add computed data such as default variant details or localized attributes.
- **Context Builders:** Builders like `ChannelCodeAwareContextBuilder` inject environmental context (current channel, locale) into the serialization process.

For details on resource mapping and JSON transformations, see [API Resources and Serialization](#3.3).

**Sources:** [UPGRADE-API-2.0.md:11-17](), [UPGRADE-API-2.0.md:25-30](), [src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml:77-83]()

---

## API Validation System

The API uses a combination of Symfony Constraints and API-specific validators. These are triggered during the deserialization and processing phase.

- **Status Codes:** Sylius maps specific domain exceptions (e.g., `NotEnoughUnitsOnHandException`) to appropriate HTTP status codes (e.g., `422 Unprocessable Entity`) via API Platform configuration.
- **Constraints:** API-specific constraints ensure that operations like "Complete Order" only occur when the cart is in a valid state.

For details on validation rules and error handling, see [API Validators and Constraints](#3.4).

**Sources:** [src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml:46-76](), [src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Country/PersistProcessor.php:41-43]()

---

## Authentication and Security

API security is handled via **JWT (JSON Web Tokens)**. There are distinct firewalls and user providers for the Admin and Shop sections.

- **Firewalls:** `api_admin` and `api_shop` handle stateless authentication.
- **Token Endpoints:** 
    - Admin: `/api/v2/admin/administrators/token` [src/Sylius/Bundle/ApiBundle/Resources/config/routing.yml:9-11]()
    - Shop: `/api/v2/shop/customers/token` [src/Sylius/Bundle/ApiBundle/Resources/config/routing.yml:19-21]()

**Sources:** [config/packages/security.yaml:46-73](), [src/Sylius/Behat/Client/ApiPlatformSecurityClient.php:36-45](), [src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml:85-90]()

---

