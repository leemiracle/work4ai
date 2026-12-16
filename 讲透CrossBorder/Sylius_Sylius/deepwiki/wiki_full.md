# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.env.test](.env.test)
- [.env.test_cached](.env.test_cached)
- [.env.test_cached_payum](.env.test_cached_payum)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [CONFLICTS.md](CONFLICTS.md)
- [README.md](README.md)
- [composer.json](composer.json)
- [config/encryption/.gitkeep](config/encryption/.gitkeep)
- [config/encryption/test.key](config/encryption/test.key)
- [src/Sylius/Bundle/AddressingBundle/composer.json](src/Sylius/Bundle/AddressingBundle/composer.json)
- [src/Sylius/Bundle/AdminBundle/composer.json](src/Sylius/Bundle/AdminBundle/composer.json)
- [src/Sylius/Bundle/ApiBundle/composer.json](src/Sylius/Bundle/ApiBundle/composer.json)
- [src/Sylius/Bundle/AttributeBundle/composer.json](src/Sylius/Bundle/AttributeBundle/composer.json)
- [src/Sylius/Bundle/ChannelBundle/composer.json](src/Sylius/Bundle/ChannelBundle/composer.json)
- [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php](src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php)
- [src/Sylius/Bundle/CoreBundle/composer.json](src/Sylius/Bundle/CoreBundle/composer.json)
- [src/Sylius/Bundle/CoreBundle/test/.env](src/Sylius/Bundle/CoreBundle/test/.env)
- [src/Sylius/Bundle/CurrencyBundle/composer.json](src/Sylius/Bundle/CurrencyBundle/composer.json)
- [src/Sylius/Bundle/InventoryBundle/composer.json](src/Sylius/Bundle/InventoryBundle/composer.json)
- [src/Sylius/Bundle/LocaleBundle/composer.json](src/Sylius/Bundle/LocaleBundle/composer.json)
- [src/Sylius/Bundle/MoneyBundle/composer.json](src/Sylius/Bundle/MoneyBundle/composer.json)
- [src/Sylius/Bundle/OrderBundle/composer.json](src/Sylius/Bundle/OrderBundle/composer.json)
- [src/Sylius/Bundle/PaymentBundle/composer.json](src/Sylius/Bundle/PaymentBundle/composer.json)
- [src/Sylius/Bundle/PayumBundle/composer.json](src/Sylius/Bundle/PayumBundle/composer.json)
- [src/Sylius/Bundle/ProductBundle/composer.json](src/Sylius/Bundle/ProductBundle/composer.json)
- [src/Sylius/Bundle/PromotionBundle/composer.json](src/Sylius/Bundle/PromotionBundle/composer.json)
- [src/Sylius/Bundle/ReviewBundle/composer.json](src/Sylius/Bundle/ReviewBundle/composer.json)
- [src/Sylius/Bundle/ShippingBundle/composer.json](src/Sylius/Bundle/ShippingBundle/composer.json)
- [src/Sylius/Bundle/ShopBundle/composer.json](src/Sylius/Bundle/ShopBundle/composer.json)
- [src/Sylius/Bundle/TaxationBundle/composer.json](src/Sylius/Bundle/TaxationBundle/composer.json)
- [src/Sylius/Bundle/TaxonomyBundle/composer.json](src/Sylius/Bundle/TaxonomyBundle/composer.json)
- [src/Sylius/Bundle/UiBundle/composer.json](src/Sylius/Bundle/UiBundle/composer.json)
- [src/Sylius/Bundle/UserBundle/composer.json](src/Sylius/Bundle/UserBundle/composer.json)
- [src/Sylius/Component/Addressing/composer.json](src/Sylius/Component/Addressing/composer.json)
- [src/Sylius/Component/Attribute/composer.json](src/Sylius/Component/Attribute/composer.json)
- [src/Sylius/Component/Channel/composer.json](src/Sylius/Component/Channel/composer.json)
- [src/Sylius/Component/Core/composer.json](src/Sylius/Component/Core/composer.json)
- [src/Sylius/Component/Currency/composer.json](src/Sylius/Component/Currency/composer.json)
- [src/Sylius/Component/Inventory/composer.json](src/Sylius/Component/Inventory/composer.json)
- [src/Sylius/Component/Locale/composer.json](src/Sylius/Component/Locale/composer.json)
- [src/Sylius/Component/Order/composer.json](src/Sylius/Component/Order/composer.json)
- [src/Sylius/Component/Payment/composer.json](src/Sylius/Component/Payment/composer.json)
- [src/Sylius/Component/Product/composer.json](src/Sylius/Component/Product/composer.json)
- [src/Sylius/Component/Promotion/composer.json](src/Sylius/Component/Promotion/composer.json)
- [src/Sylius/Component/Shipping/composer.json](src/Sylius/Component/Shipping/composer.json)
- [src/Sylius/Component/Taxation/composer.json](src/Sylius/Component/Taxation/composer.json)
- [src/Sylius/Component/Taxonomy/composer.json](src/Sylius/Component/Taxonomy/composer.json)
- [src/Sylius/Component/User/composer.json](src/Sylius/Component/User/composer.json)

</details>



## Purpose and Scope

This document provides a high-level introduction to Sylius, an open-source e-commerce framework built on Symfony. It covers the architectural philosophy, core technologies, bundle/component structure, and deployment models. This overview is intended to orient developers who are new to the codebase or need to understand how the major systems fit together.

For detailed information about specific subsystems:
- Architecture details: see [Architecture Overview](#1.1) and [Bundle and Component Pattern](#1.2)
- Core system organization: see [Core System](#2)
- API architecture: see [API System](#3)
- E-commerce features: see [E-commerce Features](#4)
- User interface systems: see [User Interfaces](#5)
- Testing infrastructure: see [Testing Framework](#6)

---

## What is Sylius

Sylius is a full-stack e-commerce framework that provides both traditional server-rendered interfaces (Admin and Shop) and modern REST API capabilities for headless commerce. It follows a behavior-driven development (BDD) approach with comprehensive Behat and PHPUnit test coverage.

**Current Version:** `v2.2.5-dev` (as defined in [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:43]())

**Key Characteristics:**
- **Framework Foundation:** Built on Symfony Framework (6.4 or 7.4) [composer.json:102]()
- **PHP Version:** Requires PHP 8.2+ [composer.json:23]()
- **Deployment Models:** Supports monolithic (traditional UI) and headless (API-first) deployments.
- **Testing Philosophy:** Full-stack BDD with Behat and PHPUnit [README.md:12]().
- **Architecture:** Layered design with clear separation between bundles (Symfony integration) and components (pure business logic).

**Sources:** [composer.json:1-146](), [README.md:1-15](), [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:41-54]()

---

## Core Technologies

Sylius integrates a comprehensive stack of modern PHP technologies:

| Technology | Version | Purpose |
|------------|---------|---------|
| **PHP** | ^8.2 | Runtime environment [composer.json:23]() |
| **Symfony Framework** | ^6.4 \|\| ^7.4 | Application framework [composer.json:102]() |
| **API Platform** | ^4.2.1 | REST API framework [composer.json:34-36]() |
| **Doctrine ORM** | ^2.18 \|\| ^3.5 | Object-relational mapping [composer.json:47]() |
| **Symfony Workflow** | ^6.4 \|\| ^7.4 | State machine implementation [composer.json:138]() |
| **Symfony Messenger** | ^6.4 \|\| ^7.4 | Async message processing [composer.json:108]() |
| **Twig** | ^3.16 | Template engine [composer.json:144]() |
| **Payum** | ^2.6 | Payment gateway abstraction [composer.json:64]() |

**Additional Integration Libraries:**
- `sylius/grid` ^1.13 - Data grid system [composer.json:78]()
- `sylius/resource` ^1.12 - Generic CRUD operations [composer.json:83]()
- `sylius/mailer` ^2.1 - Email management [composer.json:80]()
- `sylius/theme-bundle` ^2.4 - Theming support [composer.json:85]()
- `lexik/jwt-authentication-bundle` ^3.1 - JWT authentication for API [composer.json:59]()

**Sources:** [composer.json:22-146]()

---

## Architecture Philosophy: Bundle-Component Separation

Sylius employs a distinctive architectural pattern that separates **Symfony integration** from **pure business logic**. For a deep dive into this pattern, see [Bundle and Component Pattern](#1.2).

### "Natural Language Space" to "Code Entity Space" Bridge

The following diagram maps high-level domain concepts to their specific implementation packages in the codebase.

```mermaid
graph TB
    subgraph "Application Layer (Symfony Bundles)"
        BundleProduct["SyliusProductBundle<br/>(src/Sylius/Bundle/ProductBundle)"]
        BundleOrder["SyliusOrderBundle<br/>(src/Sylius/Bundle/OrderBundle)"]
        BundleCore["SyliusCoreBundle<br/>(src/Sylius/Bundle/CoreBundle)"]
    end
    
    subgraph "Domain Layer (Pure PHP Components)"
        CompProduct["SyliusProductComponent<br/>(src/Sylius/Component/Product)"]
        CompOrder["SyliusOrderComponent<br/>(src/Sylius/Component/Order)"]
        CompCore["SyliusCoreComponent<br/>(src/Sylius/Component/Core)"]
    end
    
    subgraph "Infrastructure"
        ResourceBundle["SyliusResourceBundle<br/>(src/Sylius/Bundle/ResourceBundle)"]
        ResourceComp["SyliusResourceComponent<br/>(src/Sylius/Component/Resource)"]
    end
    
    BundleProduct -->|"depends on"| CompProduct
    BundleOrder -->|"depends on"| CompOrder
    BundleCore -->|"depends on"| CompCore
    
    BundleProduct -->|"extends"| ResourceBundle
    CompProduct -->|"implements"| ResourceComp
    
    BundleCore -->|"integrates"| BundleProduct
    BundleCore -->|"integrates"| BundleOrder
```

**Diagram: Mapping Domain Concepts to Code Entities**

### Bundle Layer (Symfony Integration)
Located in `src/Sylius/Bundle/`, bundles provide dependency injection, form types, routing, and Doctrine ORM integration. For example, `SyliusCoreBundle` serves as the central orchestrator [src/Sylius/Bundle/CoreBundle/composer.json:4]().

### Component Layer (Business Logic)
Located in `src/Sylius/Component/`, components contain domain models (entities) and framework-agnostic business logic. For example, `Sylius\Component\Core\Model` contains the primary integrated entities [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:101]().

**Sources:** [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:99-102](), [src/Sylius/Bundle/CoreBundle/composer.json:37-60](), [src/Sylius/Component/Core/composer.json:36-54]()

---

## Layered Architecture

Sylius implements a four-layer architecture that separates concerns and enables different deployment scenarios. For details, see [Architecture Overview](#1.1).

```mermaid
graph TB
    subgraph "Presentation Layer"
        API["SyliusApiBundle<br/>(API Platform 4.2)"]
        Admin["SyliusAdminBundle<br/>(Twig/UX)"]
        Shop["SyliusShopBundle<br/>(Twig)"]
    end
    
    subgraph "Application Layer"
        CoreB["SyliusCoreBundle<br/>(Orchestration)"]
        DomainB["Domain Bundles<br/>(Product, Order, Payment, etc.)"]
    end
    
    subgraph "Infrastructure Layer"
        DoctrineORM["Doctrine ORM"]
        SymfonyWorkflow["Symfony Workflow"]
        SyliusGrid["Sylius Grid"]
    end

    API --> CoreB
    Admin --> CoreB
    Shop --> CoreB
    CoreB --> DomainB
    DomainB --> DoctrineORM
    DomainB --> SymfonyWorkflow
    Admin --> SyliusGrid
```

**Diagram: System Layers and Key Components**

### Presentation Layer
- **`SyliusApiBundle`**: REST API powered by API Platform 4.2 [src/Sylius/Bundle/ApiBundle/composer.json:28-29]().
- **`SyliusAdminBundle`**: Administrative management panel [src/Sylius/Bundle/AdminBundle/composer.json:4]().
- **`SyliusShopBundle`**: Customer-facing storefront.
- **`SyliusUiBundle`**: Shared UI components and generic interfaces [src/Sylius/Bundle/UiBundle/composer.json:4]().

### Application & Domain Layer
The `SyliusCoreBundle` integrates all domain-specific bundles like `ProductBundle`, `OrderBundle`, and `PromotionBundle` into a cohesive e-commerce solution [src/Sylius/Bundle/CoreBundle/composer.json:4]().

**Sources:** [src/Sylius/Bundle/ApiBundle/composer.json:1-34](), [src/Sylius/Bundle/AdminBundle/composer.json:1-50](), [src/Sylius/Bundle/CoreBundle/composer.json:37-60]()

---

## Version Information

The current version of the framework is defined in the `SyliusCoreBundle` class.

| Constant | Value | Description |
|----------|-------|-------------|
| `VERSION` | `'2.2.5-DEV'` | Full version string [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:43]() |
| `MAJOR_VERSION` | `'2'` | Major version [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:47]() |
| `MINOR_VERSION` | `'2'` | Minor version [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:49]() |

**Sources:** [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:41-54]()

---

## Deployment Models

Sylius supports two primary deployment architectures:

1.  **Monolithic (Traditional):** Uses `SyliusShopBundle` and `SyliusAdminBundle` for server-side Twig rendering.
2.  **Headless (API-First):** Uses `SyliusApiBundle` as a backend for decoupled frontends (React, Vue, Mobile apps).

Both models rely on the same `SyliusCoreBundle` logic and Doctrine entities.

**Sources:** [src/Sylius/Bundle/ApiBundle/composer.json:2-7](), [src/Sylius/Bundle/AdminBundle/composer.json:2-15](), [README.md:7-10]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFLICTS.md](CONFLICTS.md)
- [composer.json](composer.json)
- [src/Sylius/Bundle/AddressingBundle/composer.json](src/Sylius/Bundle/AddressingBundle/composer.json)
- [src/Sylius/Bundle/AdminBundle/composer.json](src/Sylius/Bundle/AdminBundle/composer.json)
- [src/Sylius/Bundle/ApiBundle/composer.json](src/Sylius/Bundle/ApiBundle/composer.json)
- [src/Sylius/Bundle/AttributeBundle/composer.json](src/Sylius/Bundle/AttributeBundle/composer.json)
- [src/Sylius/Bundle/ChannelBundle/composer.json](src/Sylius/Bundle/ChannelBundle/composer.json)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/ProductReview.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/ProductReview.orm.xml)
- [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php](src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php)
- [src/Sylius/Bundle/CoreBundle/composer.json](src/Sylius/Bundle/CoreBundle/composer.json)
- [src/Sylius/Bundle/CurrencyBundle/composer.json](src/Sylius/Bundle/CurrencyBundle/composer.json)
- [src/Sylius/Bundle/InventoryBundle/composer.json](src/Sylius/Bundle/InventoryBundle/composer.json)
- [src/Sylius/Bundle/LocaleBundle/composer.json](src/Sylius/Bundle/LocaleBundle/composer.json)
- [src/Sylius/Bundle/MoneyBundle/composer.json](src/Sylius/Bundle/MoneyBundle/composer.json)
- [src/Sylius/Bundle/OrderBundle/composer.json](src/Sylius/Bundle/OrderBundle/composer.json)
- [src/Sylius/Bundle/PaymentBundle/composer.json](src/Sylius/Bundle/PaymentBundle/composer.json)
- [src/Sylius/Bundle/PayumBundle/composer.json](src/Sylius/Bundle/PayumBundle/composer.json)
- [src/Sylius/Bundle/ProductBundle/composer.json](src/Sylius/Bundle/ProductBundle/composer.json)
- [src/Sylius/Bundle/PromotionBundle/composer.json](src/Sylius/Bundle/PromotionBundle/composer.json)
- [src/Sylius/Bundle/ReviewBundle/DependencyInjection/Compiler/RegisterReviewFactoryPass.php](src/Sylius/Bundle/ReviewBundle/DependencyInjection/Compiler/RegisterReviewFactoryPass.php)
- [src/Sylius/Bundle/ReviewBundle/DependencyInjection/SyliusReviewExtension.php](src/Sylius/Bundle/ReviewBundle/DependencyInjection/SyliusReviewExtension.php)
- [src/Sylius/Bundle/ReviewBundle/Doctrine/ORM/Subscriber/LoadMetadataSubscriber.php](src/Sylius/Bundle/ReviewBundle/Doctrine/ORM/Subscriber/LoadMetadataSubscriber.php)
- [src/Sylius/Bundle/ReviewBundle/EventListener/ReviewChangeListener.php](src/Sylius/Bundle/ReviewBundle/EventListener/ReviewChangeListener.php)
- [src/Sylius/Bundle/ReviewBundle/Resources/config/integrations/doctrine/orm.php](src/Sylius/Bundle/ReviewBundle/Resources/config/integrations/doctrine/orm.php)
- [src/Sylius/Bundle/ReviewBundle/Resources/config/services.php](src/Sylius/Bundle/ReviewBundle/Resources/config/services.php)
- [src/Sylius/Bundle/ReviewBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/ReviewBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Bundle/ReviewBundle/Updater/AverageRatingUpdater.php](src/Sylius/Bundle/ReviewBundle/Updater/AverageRatingUpdater.php)
- [src/Sylius/Bundle/ReviewBundle/Updater/ReviewableRatingUpdaterInterface.php](src/Sylius/Bundle/ReviewBundle/Updater/ReviewableRatingUpdaterInterface.php)
- [src/Sylius/Bundle/ReviewBundle/composer.json](src/Sylius/Bundle/ReviewBundle/composer.json)
- [src/Sylius/Bundle/ShippingBundle/composer.json](src/Sylius/Bundle/ShippingBundle/composer.json)
- [src/Sylius/Bundle/ShopBundle/composer.json](src/Sylius/Bundle/ShopBundle/composer.json)
- [src/Sylius/Bundle/TaxationBundle/composer.json](src/Sylius/Bundle/TaxationBundle/composer.json)
- [src/Sylius/Bundle/TaxonomyBundle/composer.json](src/Sylius/Bundle/TaxonomyBundle/composer.json)
- [src/Sylius/Bundle/UiBundle/composer.json](src/Sylius/Bundle/UiBundle/composer.json)
- [src/Sylius/Bundle/UserBundle/composer.json](src/Sylius/Bundle/UserBundle/composer.json)
- [src/Sylius/Component/Addressing/composer.json](src/Sylius/Component/Addressing/composer.json)
- [src/Sylius/Component/Attribute/composer.json](src/Sylius/Component/Attribute/composer.json)
- [src/Sylius/Component/Channel/composer.json](src/Sylius/Component/Channel/composer.json)
- [src/Sylius/Component/Core/composer.json](src/Sylius/Component/Core/composer.json)
- [src/Sylius/Component/Currency/composer.json](src/Sylius/Component/Currency/composer.json)
- [src/Sylius/Component/Inventory/composer.json](src/Sylius/Component/Inventory/composer.json)
- [src/Sylius/Component/Locale/composer.json](src/Sylius/Component/Locale/composer.json)
- [src/Sylius/Component/Order/composer.json](src/Sylius/Component/Order/composer.json)
- [src/Sylius/Component/Payment/composer.json](src/Sylius/Component/Payment/composer.json)
- [src/Sylius/Component/Product/composer.json](src/Sylius/Component/Product/composer.json)
- [src/Sylius/Component/Promotion/composer.json](src/Sylius/Component/Promotion/composer.json)
- [src/Sylius/Component/Shipping/composer.json](src/Sylius/Component/Shipping/composer.json)
- [src/Sylius/Component/Taxation/composer.json](src/Sylius/Component/Taxation/composer.json)
- [src/Sylius/Component/Taxonomy/composer.json](src/Sylius/Component/Taxonomy/composer.json)
- [src/Sylius/Component/User/composer.json](src/Sylius/Component/User/composer.json)

</details>



Sylius is a modular, component-based e-commerce framework built on the Symfony framework. It is designed for high flexibility and testability, employing a decoupled architecture where business logic is separated from the framework-specific integration.

## Core Architectural Principles

Sylius follows several key architectural principles:

1.  **Modularity**: The platform is divided into 20+ specialized bundles and components [composer.json:147-180]().
2.  **Domain-Driven Design**: Models and services are organized around business concepts (Product, Order, Payment) [src/Sylius/Bundle/CoreBundle/composer.json:38-60]().
3.  **Resource-Oriented Architecture**: Uses the `SyliusResourceBundle` to provide a consistent CRUD layer for all entities [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:36-37]().
4.  **Layered Architecture**: Clear separation between presentation (API/Admin/Shop), application (Bundles), domain (Components), and infrastructure.
5.  **Command-Query Responsibility Segregation (CQRS)**: Particularly in the `ApiBundle`, where state changes are handled via a command bus [src/Sylius/Bundle/ApiBundle/composer.json:33]().

Sources: [composer.json:1-146](), [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:41-61](), [src/Sylius/Bundle/CoreBundle/composer.json:1-68]()

## Layered Architecture

Sylius's implementation follows a clear layered architecture to ensure separation of concerns.

### Interaction Flow Diagram
This diagram shows how a request flows from the presentation layer down to the infrastructure.

```mermaid
graph TB
    subgraph "Presentation Layer (UI/API)"
        Admin["AdminBundle (Twig/LiveComponents)"]
        Shop["ShopBundle (Twig/Legacy)"]
        API["ApiBundle (API Platform)"]
    end
    
    subgraph "Application Layer (Integration)"
        CoreBundle["CoreBundle (Orchestration)"]
        ResourceBundle["ResourceBundle (CRUD Engine)"]
        GridBundle["GridBundle (Data Tables)"]
    end
    
    subgraph "Domain Layer (Business Logic)"
        Components["Sylius Components (Pure PHP)"]
        StateMachines["State Machine Abstraction"]
    end
    
    subgraph "Infrastructure Layer"
        Doctrine["Doctrine ORM"]
        Messenger["Symfony Messenger"]
        Payum["Payum (Payments)"]
        Flysystem["Flysystem (Storage)"]
    end
    
    Admin --> CoreBundle
    Shop --> CoreBundle
    API --> CoreBundle
    
    CoreBundle --> Components
    CoreBundle --> ResourceBundle
    
    Components --> StateMachines
    ResourceBundle --> Doctrine
    CoreBundle --> Messenger
    CoreBundle --> Payum
    CoreBundle --> Flysystem
```

1.  **Presentation Layer**: User interfaces for different audiences. `AdminBundle` uses modern Symfony UX components like `LiveComponent` [src/Sylius/Bundle/AdminBundle/composer.json:45](). `ApiBundle` leverages API Platform 4.2+ [src/Sylius/Bundle/ApiBundle/composer.json:28-29]().
2.  **Application Layer**: `CoreBundle` integrates all domain-specific bundles into a unified system [src/Sylius/Bundle/CoreBundle/composer.json:4]().
3.  **Domain Layer**: Pure PHP components (e.g., `sylius/product`, `sylius/order`) containing the business rules without framework dependencies [src/Sylius/Component/Core/composer.json:36-54]().
4.  **Infrastructure Layer**: Technical implementations like Doctrine ORM for persistence [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:59](), and Symfony Messenger for async tasks [src/Sylius/Bundle/CoreBundle/composer.json:65]().

Sources: [src/Sylius/Bundle/AdminBundle/composer.json:33-50](), [src/Sylius/Bundle/ApiBundle/composer.json:25-34](), [src/Sylius/Bundle/CoreBundle/composer.json:28-69](), [src/Sylius/Component/Core/composer.json:28-61]()

## Component-Bundle Relationship

Sylius follows a strict "Component and Bundle" pattern. Every e-commerce domain has a Component (Logic) and a corresponding Bundle (Symfony Integration).

### Code Entity Mapping
This diagram maps the conceptual "Product" domain to its specific code entities.

```mermaid
graph LR
    subgraph "sylius/product (Component)"
        Model["Sylius\Component\Product\Model\Product"]
        Interface["Sylius\Component\Product\Model\ProductInterface"]
        Logic["Sylius\Component\Product\Factory\ProductFactory"]
    end
    
    subgraph "sylius/product-bundle (Bundle)"
        Config["DependencyInjection\Configuration"]
        Services["Resources/config/services.xml"]
        Controller["Sylius\Bundle\ResourceBundle\Controller\ResourceController"]
    end
    
    Model -.-> Interface
    Logic -.-> Interface
    Config --> Model : "registers"
    Services --> Logic : "defines service"
    Controller --> Model : "manages via ResourceBundle"
```

-   **Components**: Standalone PHP libraries. For example, `sylius/addressing` provides zone and address logic [src/Sylius/Bundle/AddressingBundle/composer.json:31]().
-   **Bundles**: Symfony-specific integration. `AddressingBundle` provides the configuration and service definitions for the component [src/Sylius/Bundle/AddressingBundle/composer.json:3]().

Sources: [src/Sylius/Bundle/AddressingBundle/composer.json:1-35](), [src/Sylius/Bundle/ProductBundle/composer.json](), [src/Sylius/Component/Product/composer.json]()

## Core System Integration

The `CoreBundle` is the "glue" of the system. It defines the relationships between entities from different bundles that wouldn't know about each other otherwise (e.g., an `Order` knowing about a `Channel`).

### Key Integration Points:
-   **Model Overrides**: `CoreBundle` often provides the concrete implementation of models, such as `ProductReview` which bridges the `Review` and `Product` domains [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/ProductReview.orm.xml]().
-   **Compiler Passes**: Used to register strategies, like tax calculation or URI-based section resolvers [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:82-97]().
-   **Inflector Customization**: Adjusts naming conventions for the resource system, such as pluralizing "taxon" to "taxons" [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:71-79]().

Sources: [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:14-115](), [src/Sylius/Bundle/CoreBundle/composer.json:38-60]()

## State Machine and Workflow

Sylius manages complex lifecycles using state machines. This ensures business rules are enforced regardless of whether a change comes from the Admin UI or the API.

-   **Abstraction**: Sylius uses a state machine abstraction to remain decoupled from specific implementations [src/Sylius/Bundle/CoreBundle/composer.json:57]().
-   **Core Workflows**: The system manages states for Orders, Payments, Shipments, and Catalog Promotions [src/Sylius/Bundle/CoreBundle/composer.json:67]().

Sources: [src/Sylius/Bundle/CoreBundle/composer.json:57,67](), [src/Sylius/Component/Core/composer.json:51]()

## Interface Separation

Sylius provides three distinct interfaces, each optimized for its specific use case:

| Interface | Bundle | Primary Technology |
| :--- | :--- | :--- |
| **Admin** | `AdminBundle` | Symfony UX, Twig, Live Components [src/Sylius/Bundle/AdminBundle/composer.json:43-46]() |
| **Shop** | `ShopBundle` | Twig, Traditional Symfony Forms [src/Sylius/Bundle/ShopBundle/composer.json]() |
| **API** | `ApiBundle` | API Platform, JWT, Messenger [src/Sylius/Bundle/ApiBundle/composer.json:28-33]() |

All interfaces interact with the same domain models defined in the components and integrated by the `CoreBundle` [src/Sylius/Bundle/ApiBundle/composer.json:31]().

Sources: [src/Sylius/Bundle/AdminBundle/composer.json:1-50](), [src/Sylius/Bundle/ApiBundle/composer.json:1-34](), [src/Sylius/Bundle/UiBundle/composer.json:1-47]()

---

# Page: Bundle and Component Pattern

# Bundle and Component Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFLICTS.md](CONFLICTS.md)
- [composer.json](composer.json)
- [config/packages/_sylius.yaml](config/packages/_sylius.yaml)
- [src/Sylius/Bundle/AddressingBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/AddressingBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/AddressingBundle/DependencyInjection/SyliusAddressingExtension.php](src/Sylius/Bundle/AddressingBundle/DependencyInjection/SyliusAddressingExtension.php)
- [src/Sylius/Bundle/AddressingBundle/composer.json](src/Sylius/Bundle/AddressingBundle/composer.json)
- [src/Sylius/Bundle/AdminBundle/composer.json](src/Sylius/Bundle/AdminBundle/composer.json)
- [src/Sylius/Bundle/ApiBundle/composer.json](src/Sylius/Bundle/ApiBundle/composer.json)
- [src/Sylius/Bundle/AttributeBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/AttributeBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/AttributeBundle/composer.json](src/Sylius/Bundle/AttributeBundle/composer.json)
- [src/Sylius/Bundle/ChannelBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/ChannelBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/ChannelBundle/composer.json](src/Sylius/Bundle/ChannelBundle/composer.json)
- [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php](src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php)
- [src/Sylius/Bundle/CoreBundle/composer.json](src/Sylius/Bundle/CoreBundle/composer.json)
- [src/Sylius/Bundle/CurrencyBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/CurrencyBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/CurrencyBundle/composer.json](src/Sylius/Bundle/CurrencyBundle/composer.json)
- [src/Sylius/Bundle/CustomerBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/CustomerBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/InventoryBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/InventoryBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/InventoryBundle/DependencyInjection/SyliusInventoryExtension.php](src/Sylius/Bundle/InventoryBundle/DependencyInjection/SyliusInventoryExtension.php)
- [src/Sylius/Bundle/InventoryBundle/Resources/config/services.php](src/Sylius/Bundle/InventoryBundle/Resources/config/services.php)
- [src/Sylius/Bundle/InventoryBundle/composer.json](src/Sylius/Bundle/InventoryBundle/composer.json)
- [src/Sylius/Bundle/LocaleBundle/composer.json](src/Sylius/Bundle/LocaleBundle/composer.json)
- [src/Sylius/Bundle/MoneyBundle/composer.json](src/Sylius/Bundle/MoneyBundle/composer.json)
- [src/Sylius/Bundle/OrderBundle/composer.json](src/Sylius/Bundle/OrderBundle/composer.json)
- [src/Sylius/Bundle/PaymentBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/PaymentBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/PaymentBundle/DependencyInjection/SyliusPaymentExtension.php](src/Sylius/Bundle/PaymentBundle/DependencyInjection/SyliusPaymentExtension.php)
- [src/Sylius/Bundle/PaymentBundle/Resources/config/app/config.yml](src/Sylius/Bundle/PaymentBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/PaymentBundle/composer.json](src/Sylius/Bundle/PaymentBundle/composer.json)
- [src/Sylius/Bundle/PayumBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/PayumBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/PayumBundle/DependencyInjection/SyliusPayumExtension.php](src/Sylius/Bundle/PayumBundle/DependencyInjection/SyliusPayumExtension.php)
- [src/Sylius/Bundle/PayumBundle/composer.json](src/Sylius/Bundle/PayumBundle/composer.json)
- [src/Sylius/Bundle/ProductBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/ProductBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/ProductBundle/DependencyInjection/SyliusProductExtension.php](src/Sylius/Bundle/ProductBundle/DependencyInjection/SyliusProductExtension.php)
- [src/Sylius/Bundle/ProductBundle/Doctrine/ORM/ProductOptionRepository.php](src/Sylius/Bundle/ProductBundle/Doctrine/ORM/ProductOptionRepository.php)
- [src/Sylius/Bundle/ProductBundle/Form/EventSubscriber/ProductOptionFieldSubscriber.php](src/Sylius/Bundle/ProductBundle/Form/EventSubscriber/ProductOptionFieldSubscriber.php)
- [src/Sylius/Bundle/ProductBundle/Form/Type/ProductType.php](src/Sylius/Bundle/ProductBundle/Form/Type/ProductType.php)
- [src/Sylius/Bundle/ProductBundle/Resources/config/services.php](src/Sylius/Bundle/ProductBundle/Resources/config/services.php)
- [src/Sylius/Bundle/ProductBundle/Resources/config/services/form.php](src/Sylius/Bundle/ProductBundle/Resources/config/services/form.php)
- [src/Sylius/Bundle/ProductBundle/Resources/config/services/integrations/doctrine/orm.php](src/Sylius/Bundle/ProductBundle/Resources/config/services/integrations/doctrine/orm.php)
- [src/Sylius/Bundle/ProductBundle/Resources/config/services/validators.php](src/Sylius/Bundle/ProductBundle/Resources/config/services/validators.php)
- [src/Sylius/Bundle/ProductBundle/SyliusProductBundle.php](src/Sylius/Bundle/ProductBundle/SyliusProductBundle.php)
- [src/Sylius/Bundle/ProductBundle/composer.json](src/Sylius/Bundle/ProductBundle/composer.json)
- [src/Sylius/Bundle/PromotionBundle/composer.json](src/Sylius/Bundle/PromotionBundle/composer.json)
- [src/Sylius/Bundle/ReviewBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/ReviewBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/ReviewBundle/composer.json](src/Sylius/Bundle/ReviewBundle/composer.json)
- [src/Sylius/Bundle/ShippingBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/ShippingBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/ShippingBundle/DependencyInjection/SyliusShippingExtension.php](src/Sylius/Bundle/ShippingBundle/DependencyInjection/SyliusShippingExtension.php)
- [src/Sylius/Bundle/ShippingBundle/composer.json](src/Sylius/Bundle/ShippingBundle/composer.json)
- [src/Sylius/Bundle/ShopBundle/composer.json](src/Sylius/Bundle/ShopBundle/composer.json)
- [src/Sylius/Bundle/TaxationBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/TaxationBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/TaxationBundle/DependencyInjection/SyliusTaxationExtension.php](src/Sylius/Bundle/TaxationBundle/DependencyInjection/SyliusTaxationExtension.php)
- [src/Sylius/Bundle/TaxationBundle/composer.json](src/Sylius/Bundle/TaxationBundle/composer.json)
- [src/Sylius/Bundle/TaxonomyBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/TaxonomyBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/TaxonomyBundle/composer.json](src/Sylius/Bundle/TaxonomyBundle/composer.json)
- [src/Sylius/Bundle/UiBundle/composer.json](src/Sylius/Bundle/UiBundle/composer.json)
- [src/Sylius/Bundle/UserBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/UserBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/UserBundle/composer.json](src/Sylius/Bundle/UserBundle/composer.json)
- [src/Sylius/Component/Addressing/composer.json](src/Sylius/Component/Addressing/composer.json)
- [src/Sylius/Component/Attribute/composer.json](src/Sylius/Component/Attribute/composer.json)
- [src/Sylius/Component/Channel/composer.json](src/Sylius/Component/Channel/composer.json)
- [src/Sylius/Component/Core/composer.json](src/Sylius/Component/Core/composer.json)
- [src/Sylius/Component/Currency/composer.json](src/Sylius/Component/Currency/composer.json)
- [src/Sylius/Component/Inventory/composer.json](src/Sylius/Component/Inventory/composer.json)
- [src/Sylius/Component/Locale/composer.json](src/Sylius/Component/Locale/composer.json)
- [src/Sylius/Component/Order/composer.json](src/Sylius/Component/Order/composer.json)
- [src/Sylius/Component/Payment/composer.json](src/Sylius/Component/Payment/composer.json)
- [src/Sylius/Component/Product/Repository/ProductOptionRepositoryInterface.php](src/Sylius/Component/Product/Repository/ProductOptionRepositoryInterface.php)
- [src/Sylius/Component/Product/composer.json](src/Sylius/Component/Product/composer.json)
- [src/Sylius/Component/Promotion/composer.json](src/Sylius/Component/Promotion/composer.json)
- [src/Sylius/Component/Shipping/composer.json](src/Sylius/Component/Shipping/composer.json)
- [src/Sylius/Component/Taxation/composer.json](src/Sylius/Component/Taxation/composer.json)
- [src/Sylius/Component/Taxonomy/composer.json](src/Sylius/Component/Taxonomy/composer.json)
- [src/Sylius/Component/User/composer.json](src/Sylius/Component/User/composer.json)

</details>



## Purpose and Scope

This document explains the fundamental architectural pattern that Sylius uses to separate business logic from framework integration. Sylius implements a strict separation where **Components** contain framework-agnostic domain logic, and **Bundles** provide Symfony-specific integration. This enables code reusability across different contexts and maintains clean architectural boundaries.

---

## Architectural Overview

### Two-Layer Structure

Sylius organizes its codebase into two parallel hierarchies:

Title: Sylius Domain Layer Separation
```mermaid
graph LR
    subgraph "Domain Layer (Components)"
        AddressingComp["Sylius\Component\Addressing"]
        ProductComp["Sylius\Component\Product"]
        OrderComp["Order"]
        PaymentComp["Payment"]
        CoreComp["Sylius\Component\Core"]
    end
    
    subgraph "Infrastructure Layer (Bundles)"
        AddressingBundle["SyliusAddressingBundle"]
        ProductBundle["SyliusProductBundle"]
        OrderBundle["SyliusOrderBundle"]
        PaymentBundle["SyliusPaymentBundle"]
        CoreBundle["SyliusCoreBundle"]
    end
    
    AddressingBundle -->|"depends on"| AddressingComp
    ProductBundle -->|"depends on"| ProductComp
    OrderBundle -->|"depends on"| OrderComp
    PaymentBundle -->|"depends on"| PaymentComp
    CoreBundle -->|"depends on"| CoreComp
    
    CoreBundle -.->|"orchestrates"| AddressingBundle
    CoreBundle -.->|"orchestrates"| ProductBundle
    CoreBundle -.->|"orchestrates"| OrderBundle
    CoreBundle -.->|"orchestrates"| PaymentBundle
```

**Sources**: [composer.json:148-185](), [src/Sylius/Bundle/CoreBundle/composer.json:38-60]()

### Monorepo Package Organization

The entire Sylius platform is distributed as a monorepo where the root `composer.json` uses the `replace` property to represent the individual components and bundles as separate packages.

| Package Type | Package Name Pattern | Example |
|-------------|---------------------|---------|
| Component | `sylius/{domain}` | `sylius/addressing`, `sylius/product` |
| Bundle | `sylius/{domain}-bundle` | `sylius/addressing-bundle`, `sylius/product-bundle` |
| Core Component | `sylius/core` | Business logic integrator |
| Core Bundle | `sylius/core-bundle` | Symfony integration orchestrator |

**Sources**: [composer.json:148-185]()

---

## Components: Pure Business Logic

### Component Characteristics

Components contain **framework-agnostic PHP code**. They define the models, interfaces, and pure business logic for a specific domain.

Title: Component Internal Structure
```mermaid
graph TB
    Component["Sylius Component"]
    
    subgraph "Code Entity Space"
        Models["Model Classes<br/>(e.g. Product.php)"]
        Interfaces["Domain Interfaces<br/>(e.g. ProductInterface.php)"]
        Factories["Factory Interfaces"]
        Repos["Repository Interfaces"]
    end
    
    subgraph "Domain Logic"
        Calculators["Calculators"]
        Processors["Processors"]
    end
    
    Component --> Models
    Component --> Interfaces
    Component --> Factories
    Component --> Repos
    Component --> Calculators
    Component --> Processors
```

**Sources**: [src/Sylius/Component/Core/composer.json:36-54](), [src/Sylius/Component/Product/composer.json:1-30]() (referenced from composer metadata)

### Example: Core Component

The `sylius/core` component integrates all other domain components into a cohesive e-commerce engine without being tied to a specific framework.

**Key Dependencies**:
- All domain components: `sylius/addressing`, `sylius/product`, `sylius/order`, etc. [src/Sylius/Component/Core/composer.json:36-54]()
- Generic infrastructure: `sylius/resource`, `sylius/registry` [src/Sylius/Component/Core/composer.json:47-48]()
- State machine: `sylius/state-machine-abstraction` [src/Sylius/Component/Core/composer.json:51]()

---

## Bundles: Symfony Integration

### Bundle Responsibilities

Bundles wrap components with Symfony-specific infrastructure, such as Dependency Injection, Forms, and Doctrine ORM mappings.

Title: Bundle to Component Mapping
```mermaid
graph TB
    subgraph "SyliusAddressingBundle"
        Extension["SyliusAddressingExtension"]
        Config["Configuration.php"]
        Services["services.xml"]
    end
    
    subgraph "Sylius\Component\Addressing"
        Model["Address.php"]
        Interface["AddressInterface.php"]
    end
    
    Extension -->|"loads"| Services
    Extension -->|"processes"| Config
    Services -->|"registers"| Model
    Model -->|"implements"| Interface
```

**Sources**: [src/Sylius/Bundle/AddressingBundle/composer.json:31-33](), [src/Sylius/Bundle/AddressingBundle/DependencyInjection/Configuration.php:1-30]() (referenced from file existence)

### Example: CoreBundle

The `SyliusCoreBundle` is the central orchestrator. It extends `AbstractResourceBundle` and registers various compiler passes to integrate the entire system.

**Key Functions**:
- `build(ContainerBuilder $container)`: Registers compiler passes like `RegisterTaxCalculationStrategiesPass` and `TranslatableEntityLocalePass`. [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:82-97]()
- `getModelNamespace()`: Defines where the core domain models are located (`Sylius\Component\Core\Model`). [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:99-102]()
- `boot()`: Configures the Doctrine Inflector for custom pluralization (e.g., "taxon" to "taxons"). [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:63-80]()

---

## Dependency Isolation

### Component Dependency Graph

Domain components are designed to be highly decoupled. They typically depend only on foundation libraries.

**Sources**:
- `sylius/addressing` depends on `sylius/resource`. [src/Sylius/Component/Addressing/composer.json:1-35]()
- `sylius/inventory` depends on `sylius/resource`. [src/Sylius/Bundle/InventoryBundle/composer.json:31]() (bundle-component link)
- `sylius/core` is the only component that depends on all other domain components. [src/Sylius/Component/Core/composer.json:36-54]()

### Bundle Dependency Graph

Bundles follow a similar hierarchy but include Symfony framework dependencies.

**Sources**:
- `sylius/core-bundle` requires nearly all other bundles, including `sylius/product-bundle`, `sylius/order-bundle`, and `sylius/payment-bundle`. [src/Sylius/Bundle/CoreBundle/composer.json:38-60]()
- UI bundles like `sylius/admin-bundle` and `sylius/ui-bundle` depend on `sylius/core-bundle` and Symfony UX components. [src/Sylius/Bundle/AdminBundle/composer.json:37-46](), [src/Sylius/Bundle/UiBundle/composer.json:36-46]()

---

## Benefits of the Pattern

| Benefit | Implementation in Sylius |
|---------|--------------------------|
| **Reusability** | Components can be used in CLI tools or microservices without the overhead of the full Symfony stack. |
| **Framework Independence** | Business rules are defined in `Sylius\Component`, protecting them from framework breaking changes. |
| **Testability** | Domain logic in components is tested using PHPSpec or PHPUnit without requiring a database or kernel. |
| **Scalability** | Developers can replace a specific `SyliusBundle` with a custom implementation while keeping the `SyliusComponent` logic. |

**Sources**: [src/Sylius/Bundle/CoreBundle/composer.json:4-10](), [src/Sylius/Component/Core/composer.json:4-10]()

---

# Page: Core System

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adr/2021_05_06_command_bus_unification.md](adr/2021_05_06_command_bus_unification.md)
- [config/bundles.php](config/bundles.php)
- [src/Sylius/Bundle/AdminBundle/test/config/bundles.php](src/Sylius/Bundle/AdminBundle/test/config/bundles.php)
- [src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php](src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php)
- [src/Sylius/Bundle/ApiBundle/tests/Application/config/bundles.php](src/Sylius/Bundle/ApiBundle/tests/Application/config/bundles.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionApplicatorCriteria.php](src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionApplicatorCriteria.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionPriceCalculator.php](src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionPriceCalculator.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsEntityObserver.php](src/Sylius/Bundle/CoreBundle/Attribute/AsEntityObserver.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemUnitsTaxesApplicator.php](src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemUnitsTaxesApplicator.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemsTaxesApplicator.php](src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemsTaxesApplicator.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsProductVariantMapProvider.php](src/Sylius/Bundle/CoreBundle/Attribute/AsProductVariantMapProvider.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsTaxCalculationStrategy.php](src/Sylius/Bundle/CoreBundle/Attribute/AsTaxCalculationStrategy.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsUriBasedSectionResolver.php](src/Sylius/Bundle/CoreBundle/Attribute/AsUriBasedSectionResolver.php)
- [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php](src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php)
- [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php](src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php)
- [src/Sylius/Bundle/CoreBundle/DependencyInjection/Compiler/CheckStatisticsOrdersTotalsProviderTypePass.php](src/Sylius/Bundle/CoreBundle/DependencyInjection/Compiler/CheckStatisticsOrdersTotalsProviderTypePass.php)
- [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php](src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/CatalogPromotionFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/CatalogPromotionFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionActionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionActionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionScopeExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionScopeExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/ProductAssociationFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/ProductAssociationFixture.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml](src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml)
- [src/Sylius/Bundle/CoreBundle/Validator/Constraints/AllowedImageMimeTypesValidator.php](src/Sylius/Bundle/CoreBundle/Validator/Constraints/AllowedImageMimeTypesValidator.php)
- [src/Sylius/Bundle/CoreBundle/test/config/bundles.php](src/Sylius/Bundle/CoreBundle/test/config/bundles.php)
- [src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml](src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml)
- [symfony.lock](symfony.lock)

</details>



The **Core System** is the central integration layer of Sylius, orchestrating over 20 specialized bundles and components to create a unified e-commerce platform. It serves as the "glue" that connects domain-specific logic (like Orders or Products) with cross-cutting infrastructure concerns such as the service container, async processing, and state machines.

## Purpose and Integration

The Core System bridges the gap between pure business logic and the Symfony framework. It is primarily represented by the `SyliusCoreBundle` and the `Sylius\Component\Core` namespace.

*   **Orchestration**: It manages the dependencies between specialized bundles (e.g., ensuring `TaxationBundle` and `ShippingBundle` work together during checkout).
*   **Infrastructure**: It provides the base configuration for persistence (Doctrine), messaging (Messenger), and file storage (Flysystem).
*   **Cross-cutting Concerns**: It handles platform-wide features like multi-channel support, currency switching, and image uploading.

### System Orchestration Map
The following diagram associates high-level system responsibilities with their corresponding code entities within the Core System.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Integration["Bundle Orchestration"]
        Config["Service Configuration"]
        Async["Async Processing"]
        Flow["Business Workflows"]
    end

    subgraph "Code Entity Space"
        CB["SyliusCoreBundle"]
        CE["SyliusCoreExtension"]
        MB["messenger.yaml"]
        SM["winzou_state_machine.php"]
    end

    Integration -.-> CB
    Config -.-> CE
    Async -.-> MB
    Flow -.-> SM

    CB --> CE
    CE -- "loads" --> [src/Sylius/Bundle/CoreBundle/Resources/config/services.php]
    MB -- "defines" --> CommandBus["sylius.command_bus"]
```
Sources: [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:58-67](), [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:38-41]()

## Core Bundle Infrastructure

The `SyliusCoreBundle` is the primary integration point. Its extension class, `SyliusCoreExtension`, dynamically configures the system based on the provided `driver` (defaulting to Doctrine ORM) and manages the registration of core resources.

### Key Infrastructure Components
*   **Resource Registration**: Automatically registers models like `ChannelPricing`, `ProductImage`, and `TaxonImage` [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php:28-40]().
*   **Persistence**: Configures Doctrine DQL functions for date handling (e.g., `DATE_FORMAT`, `MONTH`, `WEEK`) [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml:49-56]().
*   **File Storage**: Integrates `Flysystem` for media management, defaulting to a local adapter pointing to `%sylius_core.images_dir%` [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml:58-64]().
*   **Image Processing**: Configures `LiipImagineBundle` filters (small, medium, large) for generating product thumbnails [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml:66-94]().

Sources: [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:65-67](), [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php:57-60]()

## Sub-System Overviews

The Core System delegates specific responsibilities to the following sub-systems. Detailed documentation is available in their respective child pages.

### [Bundle System](#2.1)
Sylius is composed of 20+ specialized bundles. The `SyliusCoreBundle` prepends configuration to these bundles (e.g., `sylius_addressing`, `sylius_order`, `sylius_payment`) to ensure they share the same database driver and underlying settings.
*   **For details, see [Bundle System](#2.1)**.
Sources: [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:38-56]()

### [Service Configuration](#2.2)
The system relies heavily on the Symfony Service Container. Core services are defined primarily in PHP and XML files. The system uses **Attributes** for autoconfiguration of specialized services like `AsCatalogPromotionPriceCalculator` or `AsTaxCalculationStrategy`.
*   **For details, see [Service Configuration](#2.2)**.
Sources: [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:157-166]()

### [Event System and Listeners](#2.3)
Sylius uses an event-driven architecture. The Core System listens for domain events to trigger side effects, such as updating image files when a product is saved or recalculating order totals when the cart changes.
*   **For details, see [Event System and Listeners](#2.3)**.
Sources: [src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php:30-35]()

### [Async Processing with Messenger](#2.4)
Async tasks are handled via Symfony Messenger. The Core System defines three primary buses: `sylius.command_bus`, `sylius.query_bus`, and `sylius.event_bus`. It routes heavy operations like catalog promotion application or removal to background transports.
*   **For details, see [Async Processing with Messenger](#2.4)**.
Sources: [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:16-47]()

### [State Machine System](#2.5)
Business logic flows (Checkout, Payment, Shipping) are governed by state machines. The Core System abstracts these transitions, allowing the application to enforce rules (e.g., an order cannot be shipped until it is paid).
*   **For details, see [State Machine System](#2.5)**.
Sources: [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml:14-15]()

## Data Orchestration
The Core System manages the lifecycle of complex e-commerce entities by combining multiple components.

```mermaid
graph LR
    subgraph "Core Entity Orchestration"
        Order["Sylius\Component\Core\Model\Order"]
        Channel["Sylius\Component\Core\Model\Channel"]
        Promotion["Sylius\Component\Core\Model\Promotion"]
    end

    subgraph "Supporting Components"
        Addressing["Addressing (Zones/Provinces)"]
        Taxation["Taxation (Rates/Categories)"]
        Shipping["Shipping (Methods)"]
    end

    Order --> Channel
    Order --> Promotion
    Order -- "uses" --> Addressing
    Order -- "triggers" --> Taxation
    Order -- "requires" --> Shipping
```
Sources: [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml:5-10](), [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:38-56]()

---

# Page: Bundle System

# Bundle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composer-require-checker.json](composer-require-checker.json)
- [config/packages/_sylius.yaml](config/packages/_sylius.yaml)
- [src/Sylius/Bundle/AddressingBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/AddressingBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/AddressingBundle/DependencyInjection/SyliusAddressingExtension.php](src/Sylius/Bundle/AddressingBundle/DependencyInjection/SyliusAddressingExtension.php)
- [src/Sylius/Bundle/AttributeBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/AttributeBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/AttributeBundle/DependencyInjection/SyliusAttributeExtension.php](src/Sylius/Bundle/AttributeBundle/DependencyInjection/SyliusAttributeExtension.php)
- [src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType.php](src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType.php)
- [src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/CheckboxAttributeType.php](src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/CheckboxAttributeType.php)
- [src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/Configuration/SelectAttributeChoicesCollectionType.php](src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/Configuration/SelectAttributeChoicesCollectionType.php)
- [src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/Configuration/SelectAttributeConfigurationType.php](src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/Configuration/SelectAttributeConfigurationType.php)
- [src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/Configuration/SelectAttributeValueTranslationsType.php](src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/Configuration/SelectAttributeValueTranslationsType.php)
- [src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/DateAttributeType.php](src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/DateAttributeType.php)
- [src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/DatetimeAttributeType.php](src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/DatetimeAttributeType.php)
- [src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/IntegerAttributeType.php](src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/IntegerAttributeType.php)
- [src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/PercentAttributeType.php](src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/PercentAttributeType.php)
- [src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/SelectAttributeType.php](src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/SelectAttributeType.php)
- [src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/TextAttributeType.php](src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/TextAttributeType.php)
- [src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/TextareaAttributeType.php](src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeType/TextareaAttributeType.php)
- [src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeValueType.php](src/Sylius/Bundle/AttributeBundle/Form/Type/AttributeValueType.php)
- [src/Sylius/Bundle/AttributeBundle/Resources/config/services.php](src/Sylius/Bundle/AttributeBundle/Resources/config/services.php)
- [src/Sylius/Bundle/AttributeBundle/Resources/config/services/attribute_types.php](src/Sylius/Bundle/AttributeBundle/Resources/config/services/attribute_types.php)
- [src/Sylius/Bundle/AttributeBundle/Resources/views/Types/select.html.twig](src/Sylius/Bundle/AttributeBundle/Resources/views/Types/select.html.twig)
- [src/Sylius/Bundle/ChannelBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/ChannelBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/CoreBundle/Form/Type/Product/ProductReviewType.php](src/Sylius/Bundle/CoreBundle/Form/Type/Product/ProductReviewType.php)
- [src/Sylius/Bundle/CurrencyBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/CurrencyBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/CustomerBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/CustomerBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/InventoryBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/InventoryBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/InventoryBundle/DependencyInjection/SyliusInventoryExtension.php](src/Sylius/Bundle/InventoryBundle/DependencyInjection/SyliusInventoryExtension.php)
- [src/Sylius/Bundle/InventoryBundle/Resources/config/services.php](src/Sylius/Bundle/InventoryBundle/Resources/config/services.php)
- [src/Sylius/Bundle/LocaleBundle/Form/DataTransformer/LocaleToCodeTransformer.php](src/Sylius/Bundle/LocaleBundle/Form/DataTransformer/LocaleToCodeTransformer.php)
- [src/Sylius/Bundle/OrderBundle/Attribute/AsCartContext.php](src/Sylius/Bundle/OrderBundle/Attribute/AsCartContext.php)
- [src/Sylius/Bundle/OrderBundle/Attribute/AsOrderProcessor.php](src/Sylius/Bundle/OrderBundle/Attribute/AsOrderProcessor.php)
- [src/Sylius/Bundle/OrderBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/OrderBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/OrderBundle/DependencyInjection/SyliusOrderExtension.php](src/Sylius/Bundle/OrderBundle/DependencyInjection/SyliusOrderExtension.php)
- [src/Sylius/Bundle/OrderBundle/Resources/config/services.php](src/Sylius/Bundle/OrderBundle/Resources/config/services.php)
- [src/Sylius/Bundle/OrderBundle/Resources/config/services/form.php](src/Sylius/Bundle/OrderBundle/Resources/config/services/form.php)
- [src/Sylius/Bundle/OrderBundle/Resources/config/services/integrations/doctrine/orm.php](src/Sylius/Bundle/OrderBundle/Resources/config/services/integrations/doctrine/orm.php)
- [src/Sylius/Bundle/OrderBundle/Resources/config/services/twig.php](src/Sylius/Bundle/OrderBundle/Resources/config/services/twig.php)
- [src/Sylius/Bundle/PaymentBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/PaymentBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/PaymentBundle/DependencyInjection/SyliusPaymentExtension.php](src/Sylius/Bundle/PaymentBundle/DependencyInjection/SyliusPaymentExtension.php)
- [src/Sylius/Bundle/PaymentBundle/Resources/config/app/config.yml](src/Sylius/Bundle/PaymentBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/PayumBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/PayumBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/PayumBundle/DependencyInjection/SyliusPayumExtension.php](src/Sylius/Bundle/PayumBundle/DependencyInjection/SyliusPayumExtension.php)
- [src/Sylius/Bundle/ProductBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/ProductBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/ProductBundle/DependencyInjection/SyliusProductExtension.php](src/Sylius/Bundle/ProductBundle/DependencyInjection/SyliusProductExtension.php)
- [src/Sylius/Bundle/ProductBundle/Doctrine/ORM/ProductOptionRepository.php](src/Sylius/Bundle/ProductBundle/Doctrine/ORM/ProductOptionRepository.php)
- [src/Sylius/Bundle/ProductBundle/Form/EventSubscriber/ProductOptionFieldSubscriber.php](src/Sylius/Bundle/ProductBundle/Form/EventSubscriber/ProductOptionFieldSubscriber.php)
- [src/Sylius/Bundle/ProductBundle/Form/Type/ProductAssociationTypeChoiceType.php](src/Sylius/Bundle/ProductBundle/Form/Type/ProductAssociationTypeChoiceType.php)
- [src/Sylius/Bundle/ProductBundle/Form/Type/ProductType.php](src/Sylius/Bundle/ProductBundle/Form/Type/ProductType.php)
- [src/Sylius/Bundle/ProductBundle/Resources/config/services.php](src/Sylius/Bundle/ProductBundle/Resources/config/services.php)
- [src/Sylius/Bundle/ProductBundle/Resources/config/services/form.php](src/Sylius/Bundle/ProductBundle/Resources/config/services/form.php)
- [src/Sylius/Bundle/ProductBundle/Resources/config/services/integrations/doctrine/orm.php](src/Sylius/Bundle/ProductBundle/Resources/config/services/integrations/doctrine/orm.php)
- [src/Sylius/Bundle/ProductBundle/Resources/config/services/validators.php](src/Sylius/Bundle/ProductBundle/Resources/config/services/validators.php)
- [src/Sylius/Bundle/ProductBundle/SyliusProductBundle.php](src/Sylius/Bundle/ProductBundle/SyliusProductBundle.php)
- [src/Sylius/Bundle/ReviewBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/ReviewBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/ShippingBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/ShippingBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/ShippingBundle/DependencyInjection/SyliusShippingExtension.php](src/Sylius/Bundle/ShippingBundle/DependencyInjection/SyliusShippingExtension.php)
- [src/Sylius/Bundle/TaxationBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/TaxationBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/TaxationBundle/DependencyInjection/SyliusTaxationExtension.php](src/Sylius/Bundle/TaxationBundle/DependencyInjection/SyliusTaxationExtension.php)
- [src/Sylius/Bundle/TaxonomyBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/TaxonomyBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/UserBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/UserBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Component/Attribute/AttributeType/AttributeTypeInterface.php](src/Sylius/Component/Attribute/AttributeType/AttributeTypeInterface.php)
- [src/Sylius/Component/Attribute/AttributeType/CheckboxAttributeType.php](src/Sylius/Component/Attribute/AttributeType/CheckboxAttributeType.php)
- [src/Sylius/Component/Attribute/AttributeType/DateAttributeType.php](src/Sylius/Component/Attribute/AttributeType/DateAttributeType.php)
- [src/Sylius/Component/Attribute/AttributeType/DatetimeAttributeType.php](src/Sylius/Component/Attribute/AttributeType/DatetimeAttributeType.php)
- [src/Sylius/Component/Attribute/AttributeType/IntegerAttributeType.php](src/Sylius/Component/Attribute/AttributeType/IntegerAttributeType.php)
- [src/Sylius/Component/Attribute/AttributeType/PercentAttributeType.php](src/Sylius/Component/Attribute/AttributeType/PercentAttributeType.php)
- [src/Sylius/Component/Attribute/AttributeType/SelectAttributeType.php](src/Sylius/Component/Attribute/AttributeType/SelectAttributeType.php)
- [src/Sylius/Component/Attribute/AttributeType/TextareaAttributeType.php](src/Sylius/Component/Attribute/AttributeType/TextareaAttributeType.php)
- [src/Sylius/Component/Product/Repository/ProductOptionRepositoryInterface.php](src/Sylius/Component/Product/Repository/ProductOptionRepositoryInterface.php)

</details>



## Purpose and Scope

This document describes Sylius's bundle architecture, which organizes the framework into 20+ specialized Symfony bundles. Each bundle encapsulates a specific domain area (products, orders, payments, etc.) and integrates the corresponding component with Symfony's service container, configuration, and dependency injection systems.

For information about the underlying domain logic, see [Bundle and Component Pattern](#1.2). For service configuration within bundles, see [Service Configuration](#2.2). For the overall architecture context, see [Architecture Overview](#1.1).

---

## Bundle Inventory

Sylius consists of domain-specific bundles organized in a monorepo structure at [src/Sylius/Bundle/](). These bundles are registered in the application configuration to provide specific e-commerce capabilities.

### Domain Bundles

The following table lists the primary domain bundles and their roles in the system:

| Bundle Name | Purpose | Bundle Class |
|------------|---------|--------------|
| **CoreBundle** | Central orchestrator integrating all bundles | `Sylius\Bundle\CoreBundle\SyliusCoreBundle` [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:19]() |
| **ProductBundle** | Product catalog, variants, and attributes | `Sylius\Bundle\ProductBundle\SyliusProductBundle` [src/Sylius/Bundle/ProductBundle/SyliusProductBundle.php:19]() |
| **OrderBundle** | Sales order processing and cart management | `Sylius\Bundle\OrderBundle\SyliusOrderBundle` |
| **PaymentBundle** | Payment method and request management | `Sylius\Bundle\PaymentBundle\SyliusPaymentBundle` |
| **ShippingBundle** | Shipment and shipping method handling | `Sylius\Bundle\ShippingBundle\SyliusShippingBundle` |
| **AddressingBundle** | Address, country, and zone management | `Sylius\Bundle\AddressingBundle\SyliusAddressingBundle` |
| **AttributeBundle** | Generic entity attribute system | `Sylius\Bundle\AttributeBundle\SyliusAttributeBundle` |
| **InventoryBundle** | Stock level and inventory tracking | `Sylius\Bundle\InventoryBundle\SyliusInventoryBundle` |
| **UserBundle** | Authentication and security identity | `Sylius\Bundle\UserBundle\SyliusUserBundle` |

### Presentation and Integration Bundles

| Bundle Name | Purpose | Bundle Class |
|------------|---------|--------------|
| **ApiBundle** | REST API via API Platform 4.1+ | `Sylius\Bundle\ApiBundle\SyliusApiBundle` |
| **AdminBundle** | Administration interface | `Sylius\Bundle\AdminBundle\SyliusAdminBundle` |
| **ShopBundle** | Customer storefront | `Sylius\Bundle\ShopBundle\SyliusShopBundle` |
| **PayumBundle** | Payum gateway integration | `Sylius\Bundle\PayumBundle\SyliusPayumBundle` [src/Sylius/Bundle/PayumBundle/DependencyInjection/SyliusPayumExtension.php:22]() |

**Sources:** [src/Sylius/Bundle/ProductBundle/SyliusProductBundle.php:19-33](), [config/packages/_sylius.yaml:1-6]()

---

## Bundle Configuration and Integration

### ResourceBundle Foundation

Most domain bundles extend `AbstractResourceBundle` [src/Sylius/Bundle/ProductBundle/SyliusProductBundle.php:19](), which provides standardized CRUD operations and repository management. They use a `Configuration` class to define the available resources, models, and forms.

For example, `SyliusProductBundle` defines resources for `product`, `product_variant`, and `product_option` [src/Sylius/Bundle/ProductBundle/DependencyInjection/Configuration.php:95-130]().

### Cross-Bundle Integration (Prepending)

Bundles often interact by "prepending" configuration to other bundles during the container build process. This allows one bundle to configure another without manual YAML entries.

```mermaid
graph TD
    "SyliusProductExtension"["SyliusProductExtension"]
    "SyliusPayumExtension"["SyliusPayumExtension"]
    "SyliusAttributeBundle"["SyliusAttributeBundle"]
    "SyliusPaymentBundle"["SyliusPaymentBundle"]

    "SyliusProductExtension" -- "prependAttribute()" --> "SyliusAttributeBundle"
    "SyliusPayumExtension" -- "prependSyliusPayment()" --> "SyliusPaymentBundle"

    subgraph "Product-Attribute Link"
    "SyliusProductExtension" -.-> |"Sets Product as Attribute Subject"| "ProductAttributeModel"["Sylius\Component\Product\Model\ProductAttribute"]
    end

    subgraph "Payment-Payum Link"
    "SyliusPayumExtension" -.-> |"Registers Payum Gateways"| "PaymentGateways"["sylius_payment.gateways"]
    end
```

**Implementation Details:**
- **Product & Attributes:** `SyliusProductExtension` prepends configuration to `sylius_attribute` to register `Product` as a subject for attributes [src/Sylius/Bundle/ProductBundle/DependencyInjection/SyliusProductExtension.php:72-106]().
- **Payment & Payum:** `SyliusPayumExtension` prepends gateway configurations to `sylius_payment` [src/Sylius/Bundle/PayumBundle/DependencyInjection/SyliusPayumExtension.php:46-69]().

**Sources:** [src/Sylius/Bundle/ProductBundle/DependencyInjection/SyliusProductExtension.php:52-57](), [src/Sylius/Bundle/PayumBundle/DependencyInjection/SyliusPayumExtension.php:41-44]()

---

## Technical Implementation

### Standard Bundle Structure

Each domain bundle follows a strict pattern for Dependency Injection (DI) and configuration:

1.  **Extension Class**: Inherits from `AbstractResourceExtension` [src/Sylius/Bundle/ProductBundle/DependencyInjection/SyliusProductExtension.php:36](). It loads service definitions (PHP or XML) and registers resources [src/Sylius/Bundle/ProductBundle/DependencyInjection/SyliusProductExtension.php:43-47]().
2.  **Configuration Class**: Implements `ConfigurationInterface` to define the configuration tree [src/Sylius/Bundle/OrderBundle/DependencyInjection/Configuration.php:36]().
3.  **Services**: Definitions are typically split into functional areas (e.g., `services.php`, `integrations/doctrine.php`) [src/Sylius/Bundle/ProductBundle/DependencyInjection/SyliusProductExtension.php:41-47]().

### Autoconfiguration and Attributes

Sylius uses PHP 8 attributes to automatically tag services within bundles. This reduces manual XML/YAML configuration.

| Attribute | Purpose | Bundle |
|-----------|---------|--------|
| `AsProductVariantResolver` | Marks a service as a product variant resolver | `ProductBundle` [src/Sylius/Bundle/ProductBundle/DependencyInjection/SyliusProductExtension.php:16]() |
| `AsCartContext` | Marks a service as a cart context | `OrderBundle` [src/Sylius/Bundle/OrderBundle/DependencyInjection/SyliusOrderExtension.php:16]() |
| `AsOrderProcessor` | Marks a service as an order processor | `OrderBundle` [src/Sylius/Bundle/OrderBundle/DependencyInjection/SyliusOrderExtension.php:17]() |

**Sources:** [src/Sylius/Bundle/ProductBundle/DependencyInjection/SyliusProductExtension.php:59-67](), [src/Sylius/Bundle/OrderBundle/DependencyInjection/SyliusOrderExtension.php:43-58]()

---

## Domain Entity Mapping

The following diagram bridges the natural language domain concepts to the specific code entities defined within the Bundle System.

```mermaid
classDiagram
    class "OrderBundle" {
        +OrderInterface model
        +OrderItemInterface item
        +AdjustmentInterface adjustment
    }
    class "ProductBundle" {
        +ProductInterface model
        +ProductVariantInterface variant
        +ProductOptionInterface option
    }
    class "PaymentBundle" {
        +PaymentInterface model
        +PaymentMethodInterface method
        +PaymentRequestInterface request
    }
    class "AddressingBundle" {
        +AddressInterface address
        +CountryInterface country
        +ZoneInterface zone
    }

    "OrderBundle" ..> "Sylius\Component\Order\Model\Order" : defines
    "ProductBundle" ..> "Sylius\Component\Product\Model\Product" : defines
    "PaymentBundle" ..> "Sylius\Component\Payment\Model\Payment" : defines
    "AddressingBundle" ..> "Sylius\Component\Addressing\Model\Address" : defines
```

**Sources:** [src/Sylius/Bundle/OrderBundle/DependencyInjection/Configuration.php:70-71](), [src/Sylius/Bundle/ProductBundle/DependencyInjection/Configuration.php:101-102](), [src/Sylius/Bundle/PaymentBundle/DependencyInjection/Configuration.php:120-121](), [src/Sylius/Bundle/AddressingBundle/DependencyInjection/Configuration.php:88-89]()

---

## Resource Configuration Registry

Bundles register their entities in the `sylius_resource` system. This allows for flexible overriding of models and repositories.

### Example: Product Resource Registration
[src/Sylius/Bundle/ProductBundle/DependencyInjection/Configuration.php:95-108]()
- **Model**: `Sylius\Component\Product\Model\Product`
- **Repository**: `Sylius\Bundle\ProductBundle\Doctrine\ORM\ProductRepository`
- **Factory**: `Sylius\Resource\Factory\TranslatableFactory`
- **Form**: `Sylius\Bundle\ProductBundle\Form\Type\ProductType`

### Example: Order Resource Registration
[src/Sylius/Bundle/OrderBundle/DependencyInjection/Configuration.php:64-77]()
- **Model**: `Sylius\Component\Order\Model\Order`
- **Interface**: `Sylius\Component\Order\Model\OrderInterface`
- **Controller**: `Sylius\Bundle\ResourceBundle\Controller\ResourceController`

**Sources:** [src/Sylius/Bundle/ProductBundle/DependencyInjection/Configuration.php:101-107](), [src/Sylius/Bundle/OrderBundle/DependencyInjection/Configuration.php:70-75]()

---

## Dependencies and Loading

The `CoreBundle` acts as the primary entry point for the application, importing the base configurations for all other bundles.

```mermaid
graph LR
    subgraph "Application Config"
        "sylius.yaml"["config/packages/_sylius.yaml"]
    end

    subgraph "Core Integration"
        "CoreBundle"["@SyliusCoreBundle/Resources/config/app/config.yml"]
    end

    subgraph "Feature Bundles"
        "Payum"["@SyliusPayumBundle"]
        "Shop"["@SyliusShopBundle"]
        "Api"["@SyliusApiBundle"]
        "Admin"["@SyliusAdminBundle"]
    end

    "sylius.yaml" --> "CoreBundle"
    "sylius.yaml" --> "Payum"
    "sylius.yaml" --> "Shop"
    "sylius.yaml" --> "Api"
    "sylius.yaml" --> "Admin"
```

**Sources:** [config/packages/_sylius.yaml:1-6]()

---

# Page: Service Configuration

# Service Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adr/2021_05_06_command_bus_unification.md](adr/2021_05_06_command_bus_unification.md)
- [config/bundles.php](config/bundles.php)
- [src/Sylius/Bundle/AdminBundle/test/config/bundles.php](src/Sylius/Bundle/AdminBundle/test/config/bundles.php)
- [src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php](src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php)
- [src/Sylius/Bundle/ApiBundle/tests/Application/config/bundles.php](src/Sylius/Bundle/ApiBundle/tests/Application/config/bundles.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionApplicatorCriteria.php](src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionApplicatorCriteria.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionPriceCalculator.php](src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionPriceCalculator.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsEntityObserver.php](src/Sylius/Bundle/CoreBundle/Attribute/AsEntityObserver.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemUnitsTaxesApplicator.php](src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemUnitsTaxesApplicator.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemsTaxesApplicator.php](src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemsTaxesApplicator.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsProductVariantMapProvider.php](src/Sylius/Bundle/CoreBundle/Attribute/AsProductVariantMapProvider.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsTaxCalculationStrategy.php](src/Sylius/Bundle/CoreBundle/Attribute/AsTaxCalculationStrategy.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsUriBasedSectionResolver.php](src/Sylius/Bundle/CoreBundle/Attribute/AsUriBasedSectionResolver.php)
- [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php](src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php)
- [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php](src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php)
- [src/Sylius/Bundle/CoreBundle/DependencyInjection/Compiler/CheckStatisticsOrdersTotalsProviderTypePass.php](src/Sylius/Bundle/CoreBundle/DependencyInjection/Compiler/CheckStatisticsOrdersTotalsProviderTypePass.php)
- [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php](src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/CatalogPromotionFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/CatalogPromotionFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionActionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionActionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionScopeExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionScopeExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/ProductAssociationFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/ProductAssociationFixture.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml](src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius.yml](src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius.yml)
- [src/Sylius/Bundle/CoreBundle/Validator/Constraints/AllowedImageMimeTypesValidator.php](src/Sylius/Bundle/CoreBundle/Validator/Constraints/AllowedImageMimeTypesValidator.php)
- [src/Sylius/Bundle/CoreBundle/test/config/bundles.php](src/Sylius/Bundle/CoreBundle/test/config/bundles.php)
- [src/Sylius/Bundle/CurrencyBundle/DependencyInjection/SyliusCurrencyExtension.php](src/Sylius/Bundle/CurrencyBundle/DependencyInjection/SyliusCurrencyExtension.php)
- [src/Sylius/Bundle/CurrencyBundle/Form/Type/CurrencyChoiceType.php](src/Sylius/Bundle/CurrencyBundle/Form/Type/CurrencyChoiceType.php)
- [src/Sylius/Bundle/CurrencyBundle/Resources/config/services.php](src/Sylius/Bundle/CurrencyBundle/Resources/config/services.php)
- [src/Sylius/Bundle/CurrencyBundle/Resources/config/services/form.php](src/Sylius/Bundle/CurrencyBundle/Resources/config/services/form.php)
- [src/Sylius/Bundle/CurrencyBundle/Resources/config/services/integrations/doctrine/orm.php](src/Sylius/Bundle/CurrencyBundle/Resources/config/services/integrations/doctrine/orm.php)
- [src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml](src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml)
- [symfony.lock](symfony.lock)

</details>



## Purpose and Scope

This document explains how Sylius uses Symfony's Dependency Injection (DI) container to configure and manage services throughout the system. It covers PHP and XML service definitions, service tagging patterns, dependency injection strategies, service decoration, autoconfiguration with PHP attributes, and compiler passes.

For information about event-driven architecture and event listeners, see [Event System and Listeners](2.3). For information about async message processing, see [Async Processing with Messenger](2.4).

## Service Container Overview

Sylius leverages Symfony's service container as the central registry for all application services. Each bundle defines its services in configuration files located in `Resources/config/` directories, following Symfony's best practices.

### Bundle Extension Pattern

Every Sylius bundle implements a DependencyInjection Extension class that loads service definitions into the container. The `SyliusCoreExtension` is the primary orchestrator, loading base services and managing integration with other bundles like `SyliusOrderBundle` and `SyliusProductBundle` [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:38-56]().

```mermaid
graph TB
    subgraph "Bundle Initialization"
        Bundle["SyliusCoreBundle"]
        Extension["SyliusCoreExtension"]
        Container["ContainerBuilder"]
    end
    
    subgraph "Service Loading"
        ServicesPHP["services.php"]
        IntegrationsPHP["services/integrations/*.php"]
        TestServicesPHP["test_services.php"]
    end
    
    subgraph "Configuration"
        Config["Configuration"]
        Parameters["Container Parameters"]
    end
    
    Bundle -->|load| Extension
    Extension -->|processConfiguration| Config
    Extension -->|load| ServicesPHP
    Extension -->|load| IntegrationsPHP
    Extension -->|conditional load| TestServicesPHP
    Extension -->|setParameter| Parameters
    ServicesPHP -->|register| Container
```

**Sources:** [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:58-100](), [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php:46-52]()

### Service File Organization

Services are organized hierarchically across multiple files. While older versions relied heavily on XML, the system has transitioned towards PHP-based configuration for better type safety and performance.

| File Path | Purpose |
|-----------|---------|
| `Resources/config/services.php` | Main service definitions for the bundle [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:67]() |
| `Resources/config/services/integrations/*.php` | Driver-specific (e.g., Doctrine ORM) service definitions [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:63]() |
| `Resources/config/app/sylius.yml` | Imports domain-specific configurations for all sub-bundles [src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius.yml:1-19]() |
| `Resources/config/app/config.yml` | Main application-level configuration orchestration [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml:1-18]() |

**Sources:** [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:61-85](), [src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius.yml:1-19]()

## Service Tagging System

Service tags are metadata labels that enable the container to identify services for specific purposes. Tags drive Sylius's extensibility model, allowing developers to plug in new logic by simply tagging a service.

### Core Service Tags

```mermaid
graph TB
    subgraph "Sylius Service Tags"
        CatalogPrice["sylius.catalog_promotion.price_calculator"]
        ApplicatorCriteria["sylius.catalog_promotion.applicator_criteria"]
        EntityObserver["sylius.entity_observer"]
        TaxStrategy["sylius.taxation.calculation_strategy"]
        SectionResolver["sylius.uri_based_section_resolver"]
    end
    
    subgraph "Tag Attributes"
        Priority["priority"]
        Type["type"]
    end
    
    CatalogPrice -->|requires| Type
    CatalogPrice -->|optional| Priority
    TaxStrategy -->|optional| Priority
    SectionResolver -->|optional| Priority
```

**Sources:** [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:150-180]()

### Custom Domain Tags

Sylius defines domain-specific tags for business logic extensibility:

| Tag Name | Purpose | Attributes |
|----------|---------|------------|
| `sylius.catalog_promotion.price_calculator` | Calculates prices for catalog promotions | `type`, `priority` |
| `sylius.catalog_promotion.applicator_criteria` | Filters which promotions apply to a variant | `priority` |
| `sylius.taxation.calculation_strategy` | Defines how taxes are calculated for an order | `priority` |
| `sylius.uri_based_section_resolver` | Resolves the current application section (Admin/Shop) | `priority` |

**Sources:** [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:150-185]()

## Autoconfiguration with PHP Attributes

Sylius uses PHP 8 attributes for autoconfiguration, automatically applying tags and configuration based on class attributes. This reduces the need for manual service tagging in configuration files.

### Attribute-Based Service Registration

```mermaid
graph TB
    subgraph "Autoconfiguration Flow"
        Attribute["PHP Attribute<br/>#[AsCatalogPromotionPriceCalculator]"]
        Class["Service Class"]
        Extension["SyliusCoreExtension<br/>registerAutoconfiguration()"]
        Container["ContainerBuilder"]
        Tag["Service Tag Applied"]
    end
    
    Class -->|decorated with| Attribute
    Extension -->|registers| Attribute
    Container -->|scans| Class
    Container -->|detects| Attribute
    Container -->|applies| Tag
```

**Sources:** [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:148-180]()

### Custom Attributes

Sylius defines custom attributes that correspond to specific service tags:

| Attribute Class | Service Tag |
|-----------------|-------------|
| `AsCatalogPromotionPriceCalculator` | `sylius.catalog_promotion.price_calculator` |
| `AsCatalogPromotionApplicatorCriteria` | `sylius.catalog_promotion.applicator_criteria` |
| `AsTaxCalculationStrategy` | `sylius.taxation.calculation_strategy` |
| `AsEntityObserver` | `sylius.entity_observer` |
| `AsUriBasedSectionResolver` | `sylius.uri_based_section_resolver` |

**Sources:** [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:150-180](), [src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionPriceCalculator.php:17-21]()

### Attribute Registration Implementation

Attributes are registered in the bundle extension's `registerAutoconfiguration()` method using `registerAttributeForAutoconfiguration()` [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:148-150]().

```php
$container->registerAttributeForAutoconfiguration(
    AsCatalogPromotionPriceCalculator::class,
    static function (ChildDefinition $definition, AsCatalogPromotionPriceCalculator $attribute): void {
        $definition->addTag(AsCatalogPromotionPriceCalculator::SERVICE_TAG, [
            'type' => $attribute->getType(),
            'priority' => $attribute->getPriority(),
        ]);
    },
);
```

**Sources:** [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:157-165]()

## Compiler Passes

Compiler passes modify the service container during compilation. They enable advanced service manipulation, such as collecting all services with a specific tag into a registry or validating configuration consistency.

### Validation Compiler Pass

The `CheckStatisticsOrdersTotalsProviderTypePass` ensures that every interval type defined in the configuration has a corresponding provider service registered [src/Sylius/Bundle/CoreBundle/DependencyInjection/Compiler/CheckStatisticsOrdersTotalsProviderTypePass.php:21-25]().

```php
public function process(ContainerBuilder $container): void
{
    $intervalsTypes = $container->getParameter('sylius_core.orders_statistics.intervals_map');
    // ... logic to find tagged 'sylius.statistics.orders_totals_provider' services
    // ... throws InvalidArgumentException if a provider is missing for a configured interval
}
```

**Sources:** [src/Sylius/Bundle/CoreBundle/DependencyInjection/Compiler/CheckStatisticsOrdersTotalsProviderTypePass.php:27-45]()

## Configuration Parameters

Bundle parameters configure behavior across services without hardcoding values. These are typically defined in `Configuration.php` and set in the container by the Extension.

### Parameter Definition

Parameters are set in the extension's `load()` method based on processed configuration:

```php
$container->setParameter('sylius_core.order_token_length', $config['order_token_length']);
$container->setParameter('sylius_core.catalog_promotions.batch_size', $config['catalog_promotions']['batch_size']);
$container->setParameter('sylius_core.allowed_images_mime_types', $config['allowed_images_mime_types']);
```

**Sources:** [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:73-78](), [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php:65-68]()

### Default Parameters

Default values are provided in the `Configuration` tree:

| Parameter | Default Value |
|-----------|---------------|
| `order_token_length` | `64` |
| `catalog_promotions.batch_size` | `100` |
| `allowed_images_mime_types` | `['image/jpeg', 'image/png', 'image/gif', 'image/webp']` |

**Sources:** [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php:66](), [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php:103](), [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php:137]()

## Bus Configuration

Sylius defines multiple message buses as services using Symfony Messenger for command and event handling.

```yaml
framework:
    messenger:
        default_bus: sylius.command_bus
        buses:
            sylius.command_bus:
                middleware:
                    - 'validation'
                    - 'doctrine_transaction'
            sylius.query_bus:
                middleware:
                    - validation
            sylius.event_bus:
                default_middleware: allow_no_handlers
```

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:36-46]()

### Message Routing

Commands and events are routed to specific transports (e.g., `main`, `catalog_promotion_removal`) via configuration:

```yaml
routing:
    'Sylius\Bundle\CoreBundle\CatalogPromotion\Command\RemoveCatalogPromotion': catalog_promotion_removal
    'Sylius\Component\Promotion\Event\CatalogPromotionCreated': main
```

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:28-35]()

---

# Page: Event System and Listeners

# Event System and Listeners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adr/2021_05_06_command_bus_unification.md](adr/2021_05_06_command_bus_unification.md)
- [src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php](src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php)
- [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php](src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php)
- [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php](src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php)
- [src/Sylius/Bundle/CoreBundle/EventListener/ImageUploadListener.php](src/Sylius/Bundle/CoreBundle/EventListener/ImageUploadListener.php)
- [src/Sylius/Bundle/CoreBundle/EventListener/ImagesUploadListener.php](src/Sylius/Bundle/CoreBundle/EventListener/ImagesUploadListener.php)
- [src/Sylius/Bundle/CoreBundle/EventListener/OrderRecalculationListener.php](src/Sylius/Bundle/CoreBundle/EventListener/OrderRecalculationListener.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/CatalogPromotionFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/CatalogPromotionFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionActionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionActionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionScopeExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionScopeExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/ProductAssociationFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/ProductAssociationFixture.php)
- [src/Sylius/Bundle/CoreBundle/Form/Type/ImageType.php](src/Sylius/Bundle/CoreBundle/Form/Type/ImageType.php)
- [src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131407.php](src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131407.php)
- [src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131432.php](src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131432.php)
- [src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131444.php](src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131444.php)
- [src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131504.php](src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131504.php)
- [src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131510.php](src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131510.php)
- [src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131533.php](src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131533.php)
- [src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131539.php](src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131539.php)
- [src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131553.php](src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131553.php)
- [src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131604.php](src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131604.php)
- [src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131614.php](src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131614.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius/sylius_payment.yml](src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius/sylius_payment.yml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Image.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Image.orm.xml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/ProductImage.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/ProductImage.orm.xml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Taxon.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Taxon.orm.xml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/TaxonImage.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/TaxonImage.orm.xml)
- [src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml](src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml)
- [src/Sylius/Component/Core/Model/Image.php](src/Sylius/Component/Core/Model/Image.php)
- [src/Sylius/Component/Core/Model/ImageAwareInterface.php](src/Sylius/Component/Core/Model/ImageAwareInterface.php)
- [src/Sylius/Component/Core/Model/ImageInterface.php](src/Sylius/Component/Core/Model/ImageInterface.php)
- [src/Sylius/Component/Core/Model/ImagesAwareInterface.php](src/Sylius/Component/Core/Model/ImagesAwareInterface.php)
- [src/Sylius/Component/Core/Model/ProductImage.php](src/Sylius/Component/Core/Model/ProductImage.php)
- [src/Sylius/Component/Core/Model/ProductImageInterface.php](src/Sylius/Component/Core/Model/ProductImageInterface.php)
- [src/Sylius/Component/Core/Model/Taxon.php](src/Sylius/Component/Core/Model/Taxon.php)
- [src/Sylius/Component/Core/Model/TaxonImage.php](src/Sylius/Component/Core/Model/TaxonImage.php)
- [src/Sylius/Component/Core/Model/TaxonImageInterface.php](src/Sylius/Component/Core/Model/TaxonImageInterface.php)
- [src/Sylius/Component/Core/Model/TaxonInterface.php](src/Sylius/Component/Core/Model/TaxonInterface.php)

</details>



## Purpose and Scope

This document describes Sylius's event-driven architecture, including the event dispatcher system, synchronous event listeners, event subscribers, and the distinction between domain events and the command/event/query bus system. This page focuses on the **synchronous event processing** layer where listeners react immediately to system events.

For information about **asynchronous message processing** with Symfony Messenger, see [Async Processing with Messenger](2.4). For **state machine transitions** that also emit events, see [State Machine System](2.5).

## Event Architecture Overview

Sylius implements a multi-layered event system that combines Symfony's EventDispatcher with a CQRS-inspired bus architecture. Events originate from three primary sources and flow through different processing pipelines.

### Event Flow Diagram

```mermaid
graph TB
    subgraph "Event Sources"
        DomainEvents["Domain Events<br/>sylius.product.pre_create<br/>sylius.order.post_update<br/>sylius.cart_change"]
        DoctrineEvents["Doctrine ORM Events<br/>onFlush<br/>prePersist<br/>preUpdate<br/>postFlush"]
        APIEvents["API Platform Events<br/>KernelEvents::VIEW<br/>KernelEvents::REQUEST"]
    end
    
    subgraph "Event Dispatcher Layer"
        EventDispatcher["Symfony EventDispatcher<br/>event_dispatcher service"]
        
        KernelListeners["kernel.event_listener<br/>tagged services"]
        KernelSubscribers["kernel.event_subscriber<br/>tagged services"]
        DoctrineListeners["doctrine.event_listener<br/>tagged services"]
    end
    
    subgraph "Synchronous Listeners"
        ImagesUpload["ImagesUploadListener<br/>sylius.listener.images_upload"]
        OrderRecalc["OrderRecalculationListener<br/>sylius.listener.order_recalculation"]
        TaxonDeletion["TaxonDeletionListener<br/>sylius.listener.taxon_deletion"]
        PasswordUpdater["PasswordUpdaterListener<br/>sylius.listener.password_updater"]
        ImagesRemove["ImagesRemoveListener<br/>sylius.listener.images_remove"]
    end
    
    subgraph "Bus System"
        CommandBus["sylius.command_bus<br/>validation + doctrine_transaction"]
        EventBus["sylius.event_bus<br/>allow_no_handlers"]
        QueryBus["sylius.query_bus<br/>validation only"]
    end
    
    DomainEvents --> EventDispatcher
    DoctrineEvents --> EventDispatcher
    APIEvents --> EventDispatcher
    
    EventDispatcher --> KernelListeners
    EventDispatcher --> KernelSubscribers
    EventDispatcher --> DoctrineListeners
    
    KernelListeners --> ImagesUpload
    KernelListeners --> OrderRecalc
    KernelListeners --> TaxonDeletion
    KernelListeners --> PasswordUpdater
    
    DoctrineListeners --> ImagesRemove
    
    EventDispatcher -.trigger.-> CommandBus
    EventDispatcher -.trigger.-> EventBus
```

**Sources:** `src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:36-46`(), `src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php:24-56`()

## Event Sources

### Domain Events

Domain events follow the naming convention `sylius.{entity}.{lifecycle_action}` and are dispatched by Sylius's resource management system when entities are created, updated, or deleted through controllers or services.

| Event Pattern | Description | Example Events |
|---------------|-------------|----------------|
| `sylius.{entity}.pre_create` | Before entity persistence | `sylius.product.pre_create`, `sylius.taxon.pre_create` |
| `sylius.{entity}.post_create` | After entity persistence | `sylius.order.post_create` |
| `sylius.{entity}.pre_update` | Before entity update | `sylius.product.pre_update`, `sylius.admin_user.pre_update` |
| `sylius.{entity}.post_update` | After entity update | `sylius.taxon.post_update` |
| `sylius.{entity}.pre_delete` | Before entity deletion | `sylius.channel.pre_delete`, `sylius.taxon.pre_delete` |
| `sylius.{entity}.post_delete` | After entity deletion | `sylius.taxon.post_delete` |
| `sylius.{entity}.initialize_update` | Before update form handling | `sylius.product_variant.initialize_update` |

**Custom Domain Events:**

- `sylius.cart_change` - Dispatched when cart contents change, triggers order recalculation.
- `sylius.user.pre_password_reset` - Before password reset.
- `sylius.user.pre_password_change` - Before password change.
- `sylius.payment.pre_complete` - Before payment completion.

**Sources:** `src/Sylius/Bundle/CoreBundle/EventListener/OrderRecalculationListener.php:1-20`(), `src/Sylius/Bundle/CoreBundle/EventListener/ImageUploadListener.php:27-35`()

### Doctrine ORM Events

Doctrine events are low-level persistence events that occur during the entity lifecycle within the ORM. Sylius uses these for cross-cutting concerns like timestamping and image handling.

| Event Name | Description | Timing |
|------------|-------------|--------|
| `prePersist` | Before new entity INSERT | Before SQL execution |
| `postPersist` | After new entity INSERT | After SQL execution |
| `preUpdate` | Before entity UPDATE | Before SQL execution |
| `postUpdate` | After entity UPDATE | After SQL execution |
| `onFlush` | During flush operation | During changesets computation |
| `postFlush` | After flush completes | After all SQL executed |

**Sources:** `src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Taxon.orm.xml:21-26`() (Gedmo timestampable), `src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/ProductImage.orm.xml:22-22`() (Gedmo sortable).

### API Platform Events

API Platform emits Symfony Kernel events during API request processing. Sylius hooks into these via event subscribers to bridge the API layer with the domain/bus layer.

```mermaid
graph LR
    Request["HTTP Request"] --> KernelRequest["KernelEvents::REQUEST"]
    KernelRequest --> ViewEvent["KernelEvents::VIEW"]
    ViewEvent --> PostWrite["EventPriorities::POST_WRITE"]
    PostWrite --> Announcer["CatalogPromotionAnnouncerInterface"]
    Announcer --> EventBus["sylius.event_bus"]
```

**Key API Event Subscribers:**
- `CatalogPromotionEventSubscriber`: Dispatches catalog promotion created/updated events at `POST_WRITE` priority. `[src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php:30-35]()`

**Sources:** `src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php:14-56`()

## Synchronous Event Listeners

Synchronous listeners execute immediately within the same request cycle. They are registered with the `kernel.event_listener` or `doctrine.event_listener` tag.

### Image Upload Listeners

The `ImageUploadListener` handles image uploads for models implementing `ImageAwareInterface`.

**Class:** `Sylius\Bundle\CoreBundle\EventListener\ImageUploadListener` `[src/Sylius/Bundle/CoreBundle/EventListener/ImageUploadListener.php:21-21]()`

**Logic:**
```php
public function uploadImage(GenericEvent $event): void
{
    $subject = $event->getSubject();
    Assert::isInstanceOf($subject, ImageAwareInterface::class);

    if (null !== $subject->getImage()) {
        $this->uploader->upload($subject->getImage());
    }
}
```
**Sources:** `src/Sylius/Bundle/CoreBundle/EventListener/ImageUploadListener.php:27-35`()

### Order Recalculation Listener

The `OrderRecalculationListener` ensures that when a cart changes (e.g., items added/removed), the totals are immediately recalculated.

**Event:** `sylius.cart_change`
**Action:** Calls `OrderProcessorInterface::process()`.

**Sources:** `src/Sylius/Bundle/CoreBundle/EventListener/OrderRecalculationListener.php:1-20`()

## Event Subscribers

### CatalogPromotionEventSubscriber

This subscriber bridges API Platform operations with the `CatalogPromotionAnnouncer`.

**Logic Flow:**
1. Listens to `KernelEvents::VIEW` at `POST_WRITE`. `[src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php:30-35]()`
2. If the request method is `POST`, it calls `dispatchCatalogPromotionCreatedEvent`. `[src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php:46-48]()`
3. If the request method is `PUT` or `PATCH`, it calls `dispatchCatalogPromotionUpdatedEvent`. `[src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php:52-54]()`

**Sources:** `src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php:37-55`()

## Command, Event, and Query Buses

Sylius uses Symfony Messenger to manage three distinct buses. These are configured in `messenger.yaml`.

### Bus Configuration

| Bus Name | Middleware | Purpose |
|----------|------------|---------|
| `sylius.command_bus` | `validation`, `doctrine_transaction` | Changing state, exactly one handler. |
| `sylius.query_bus` | `validation` | Fetching data, exactly one handler. |
| `sylius.event_bus` | `allow_no_handlers` | Reacting to changes, zero to many handlers. |

**Sources:** `src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:36-46`()

### Command and Event Routing

Messages are routed to specific transports (e.g., `main`, `catalog_promotion_removal`) based on their class name.

```mermaid
graph LR
    subgraph "Messages"
        ApplyPromo["ApplyCatalogPromotionsOnVariants"]
        RemovePromo["RemoveCatalogPromotion"]
        PromoCreated["CatalogPromotionCreated"]
    end

    subgraph "Transports"
        MainTransport["main<br/>(doctrine://default)"]
        RemovalTransport["catalog_promotion_removal<br/>(queue_name=catalog_promotion_removal)"]
    end

    ApplyPromo --> MainTransport
    RemovePromo --> RemovalTransport
    PromoCreated --> MainTransport
```

**Sources:** `src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:28-35`()

## Entity Lifecycle Integration

Sylius models often integrate with event-driven features like timestamping or image management through Doctrine mapping.

### Taxon Entity Example
The `Taxon` model uses `TimestampableTrait` which is triggered by Doctrine events.

- **Mapping:** `src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Taxon.orm.xml:21-26`()
- **Implementation:** `src/Sylius/Component/Core/Model/Taxon.php:23-25`()

### Product Image Example
Product images use Gedmo sortable listeners to manage the `position` field.

- **Mapping:** `src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/ProductImage.orm.xml:22-41`()
- **Migration:** `src/Sylius/Bundle/CoreBundle/Migrations/Version20241020131533.php:26-56`() (Populating positions for existing images).

## Integration with Fixtures

Sylius fixtures can also be configured to trigger event-driven logic. For example, the `catalog_promotion_processor_executor` listener is attached to the `default` suite to process promotions during data loading.

**Sources:** `src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml:4-8`()

---

# Page: Async Processing with Messenger

# Async Processing with Messenger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adr/2021_05_06_command_bus_unification.md](adr/2021_05_06_command_bus_unification.md)
- [src/Sylius/Behat/Context/Api/EmailContext.php](src/Sylius/Behat/Context/Api/EmailContext.php)
- [src/Sylius/Behat/Context/Setup/CheckoutContext.php](src/Sylius/Behat/Context/Setup/CheckoutContext.php)
- [src/Sylius/Behat/Context/Ui/EmailContext.php](src/Sylius/Behat/Context/Ui/EmailContext.php)
- [src/Sylius/Behat/Page/Shop/Account/RegisterThankYouPage.php](src/Sylius/Behat/Page/Shop/Account/RegisterThankYouPage.php)
- [src/Sylius/Behat/Page/Shop/Account/RegisterThankYouPageInterface.php](src/Sylius/Behat/Page/Shop/Account/RegisterThankYouPageInterface.php)
- [src/Sylius/Bundle/ApiBundle/Command/Account/ChangePaymentMethod.php](src/Sylius/Bundle/ApiBundle/Command/Account/ChangePaymentMethod.php)
- [src/Sylius/Bundle/ApiBundle/Command/Cart/AddItemToCart.php](src/Sylius/Bundle/ApiBundle/Command/Cart/AddItemToCart.php)
- [src/Sylius/Bundle/ApiBundle/Command/Checkout/ChoosePaymentMethod.php](src/Sylius/Bundle/ApiBundle/Command/Checkout/ChoosePaymentMethod.php)
- [src/Sylius/Bundle/ApiBundle/Command/Checkout/ChooseShippingMethod.php](src/Sylius/Bundle/ApiBundle/Command/Checkout/ChooseShippingMethod.php)
- [src/Sylius/Bundle/ApiBundle/Command/Checkout/CompleteOrder.php](src/Sylius/Bundle/ApiBundle/Command/Checkout/CompleteOrder.php)
- [src/Sylius/Bundle/ApiBundle/Command/IriToIdentifierConversionAwareInterface.php](src/Sylius/Bundle/ApiBundle/Command/IriToIdentifierConversionAwareInterface.php)
- [src/Sylius/Bundle/ApiBundle/CommandHandler/Cart/AddItemToCartHandler.php](src/Sylius/Bundle/ApiBundle/CommandHandler/Cart/AddItemToCartHandler.php)
- [src/Sylius/Bundle/ApiBundle/CommandHandler/Checkout/ChoosePaymentMethodHandler.php](src/Sylius/Bundle/ApiBundle/CommandHandler/Checkout/ChoosePaymentMethodHandler.php)
- [src/Sylius/Bundle/ApiBundle/CommandHandler/Checkout/ChooseShippingMethodHandler.php](src/Sylius/Bundle/ApiBundle/CommandHandler/Checkout/ChooseShippingMethodHandler.php)
- [src/Sylius/Bundle/ApiBundle/CommandHandler/Checkout/CompleteOrderHandler.php](src/Sylius/Bundle/ApiBundle/CommandHandler/Checkout/CompleteOrderHandler.php)
- [src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php](src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/Account/ResetPassword.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/Account/ResetPassword.xml)
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/UniqueReviewerEmailValidator.php](src/Sylius/Bundle/ApiBundle/Validator/Constraints/UniqueReviewerEmailValidator.php)
- [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php](src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php)
- [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php](src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/CatalogPromotionFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/CatalogPromotionFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionActionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionActionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionScopeExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionScopeExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/ProductAssociationFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/ProductAssociationFixture.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml)
- [src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml](src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml)

</details>



## Purpose and Scope

This document explains Sylius's integration with Symfony Messenger for asynchronous message processing. It covers the message bus architecture (command, event, and query buses), transport configuration, message routing to different queues, and failure handling mechanisms.

For information about synchronous event listeners, see [Event System and Listeners](2.3). For state machine transitions that may trigger async operations, see [State Machine System](2.5).

## Overview

Sylius uses Symfony Messenger to handle asynchronous processing of expensive or long-running operations. The system provides three distinct message buses (`sylius.command_bus`, `sylius.event_bus`, `sylius.query_bus`) that route messages to different transports based on message type. Critical operations like catalog promotion processing are isolated to dedicated queues to prevent resource contention.

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:36-46]()

## Message Bus Architecture

Sylius implements a multi-bus architecture with different middleware configurations for different message types:

### Bus to Code Entity Mapping

The following diagram maps the logical buses to their configuration and middleware in the codebase.

Title: Message Bus Architecture and Middleware
```mermaid
graph TB
    subgraph "Message Buses [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml]"
        CommandBus["sylius.command_bus<br/>(default_bus)"]
        EventBus["sylius.event_bus"]
        QueryBus["sylius.query_bus"]
    end
    
    subgraph "Middleware Stack"
        ValidationMW["'validation'"]
        TransactionMW["'doctrine_transaction'"]
        AllowNoHandlers["allow_no_handlers"]
    end
    
    subgraph "Transport Layer"
        MainTransport["main"]
        CatalogTransport["catalog_promotion_removal"]
        PaymentTransport["payment_request"]
    end
    
    CommandBus --> ValidationMW
    ValidationMW --> TransactionMW
    TransactionMW --> MainTransport
    
    EventBus --> AllowNoHandlers
    AllowNoHandlers --> MainTransport
    
    QueryBus --> ValidationMW
    
    MainTransport -.-> CatalogTransport
    MainTransport -.-> PaymentTransport
```

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:36-46](), [src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml:21-25]()

### Command Bus Configuration

The `sylius.command_bus` is the default bus configured with validation and transaction middleware:

| Feature | Description |
|---------|-------------|
| **Service ID** | `sylius.command_bus` |
| **Default Bus** | Yes (via `default_bus: sylius.command_bus`) |
| **Middleware** | `validation`, `doctrine_transaction` |
| **Handler Requirement** | Exactly one handler per message |
| **Purpose** | Execute business logic with automatic validation and database transactions |

The command bus automatically validates command objects before execution and wraps handler execution in a Doctrine transaction. If validation fails or the handler throws an exception, the transaction is rolled back.

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:36-41](), [adr/2021_05_06_command_bus_unification.md:8-11]()

### Event Bus Configuration

The `sylius.event_bus` uses `allow_no_handlers` middleware to support optional event listeners:

| Feature | Description |
|---------|-------------|
| **Service ID** | `sylius.event_bus` |
| **Middleware** | `allow_no_handlers` |
| **Handler Requirement** | Zero or more handlers allowed |
| **Purpose** | Dispatch domain events for reactive processing |

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:45-46]()

## Transport Configuration

Sylius configures multiple message transports with environment-based DSN configuration.

### Transport Overview

Title: Transport and Queue Mapping
```mermaid
graph LR
    subgraph "Parameters [messenger.yaml]"
        MainDSN["sylius_messenger_transport_main_dsn"]
        CatalogDSN["sylius_messenger_transport_catalog_promotion_removal_dsn"]
    end
    
    subgraph "Transports [framework.messenger.transports]"
        Main["main"]
        MainFailed["main_failed"]
        Catalog["catalog_promotion_removal"]
        CatalogFailed["catalog_promotion_removal_failed"]
    end
    
    subgraph "Doctrine Queues"
        DefaultQueue["messenger_messages (default)"]
        CatalogQueue["catalog_promotion_removal"]
        MainFailedQueue["main_failed"]
    end
    
    MainDSN --> Main
    CatalogDSN --> Catalog
    
    Main -- "failure_transport" --> MainFailed
    Catalog -- "failure_transport" --> CatalogFailed
    
    Main --> DefaultQueue
    Catalog --> CatalogQueue
    MainFailed --> MainFailedQueue
```

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:4-27]()

### Default DSN Values

| Parameter | Default DSN Value | Queue Name |
|-----------|-------------------|------------|
| `SYLIUS_MESSENGER_TRANSPORT_MAIN_DSN` | `doctrine://default` | `default` |
| `SYLIUS_MESSENGER_TRANSPORT_MAIN_FAILED_DSN` | `doctrine://default?queue_name=main_failed` | `main_failed` |
| `SYLIUS_MESSENGER_TRANSPORT_CATALOG_PROMOTION_REMOVAL_DSN` | `doctrine://default?queue_name=catalog_promotion_removal` | `catalog_promotion_removal` |

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:4-8]()

## Message Routing

Messages are routed to transports based on their class or interface.

### Routing Table

| Message Class / Interface | Transport |
|---------------------------|-----------|
| `ApplyCatalogPromotionsOnVariants` | `main` |
| `DisableCatalogPromotion` | `main` |
| `RemoveCatalogPromotion` | `catalog_promotion_removal` |
| `ApplyLowestPriceOnChannelPricings` | `main` |
| `CatalogPromotionCreated` (Event) | `main` |
| `CatalogPromotionEnded` (Event) | `main` |
| `CatalogPromotionUpdated` (Event) | `main` |
| `PaymentRequestHashAwareInterface` | `payment_request` |

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:28-35](), [src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml:19-20]()

## Implementation Details

### Command Handlers

Handlers are defined as classes and typically use the `#[AsMessageHandler]` attribute. They are responsible for executing the business logic associated with a command.

**Example: AddItemToCartHandler**
The `AddItemToCartHandler` receives an `AddItemToCart` command, fetches the variant and cart, and uses `OrderModifierInterface` to update the order.

**Sources:** [src/Sylius/Bundle/ApiBundle/CommandHandler/Cart/AddItemToCartHandler.php:32-49](), [src/Sylius/Bundle/ApiBundle/Command/Cart/AddItemToCart.php:19-28]()

### Dispatching with Stamps

In complex flows like order completion, messages are often dispatched with specific stamps, such as `DispatchAfterCurrentBusStamp`, to ensure they are only handled after the current transaction successfully commits.

```php
// src/Sylius/Bundle/ApiBundle/CommandHandler/Checkout/CompleteOrderHandler.php:83
$this->eventBus->dispatch(new OrderCompleted($cart->getTokenValue()), [new DispatchAfterCurrentBusStamp()]);
```

**Sources:** [src/Sylius/Bundle/ApiBundle/CommandHandler/Checkout/CompleteOrderHandler.php:83]()

### Catalog Promotion Announcer

The API uses a subscriber to detect changes in catalog promotions and uses an announcer to dispatch the appropriate events.

```php
// src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php:46-55
if ($method === Request::METHOD_POST) {
    $this->catalogPromotionAnnouncer->dispatchCatalogPromotionCreatedEvent($catalogPromotion);
    return;
}

if (in_array($method, [Request::METHOD_PUT, Request::METHOD_PATCH], true)) {
    $this->catalogPromotionAnnouncer->dispatchCatalogPromotionUpdatedEvent($catalogPromotion);
}
```

**Sources:** [src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php:46-55]()

## Delay Stamps

Sylius provides a `DelayStampCalculator` to handle scheduled processing, particularly useful for catalog promotions that have start or end dates.

| Service | Class | Purpose |
|---------|-------|---------|
| `sylius.calculator.delay_stamp` | `DelayStampCalculator` | Calculates the millisecond delay for a `DelayStamp` based on a target `DateTimeInterface`. |

**Sources:** [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php:14-35](), [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php:1-22]()

## Failure Handling

Each primary transport has a designated failure transport. When a message fails after the configured number of retries, it is moved to the failure queue.

- **Main Failure:** `main_failed`
- **Catalog Removal Failure:** `catalog_promotion_removal_failed`

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:20-27]()

---

# Page: State Machine System

# State Machine System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/admin/currency/managing_exchange_rates/adding_exchange_rate.feature](features/admin/currency/managing_exchange_rates/adding_exchange_rate.feature)
- [features/admin/currency/managing_exchange_rates/browsing_exchange_rates.feature](features/admin/currency/managing_exchange_rates/browsing_exchange_rates.feature)
- [features/admin/currency/managing_exchange_rates/deleting_exchange_rate.feature](features/admin/currency/managing_exchange_rates/deleting_exchange_rate.feature)
- [features/admin/currency/managing_exchange_rates/deleting_multiple_exchange_rates.feature](features/admin/currency/managing_exchange_rates/deleting_multiple_exchange_rates.feature)
- [features/admin/currency/managing_exchange_rates/editing_exchange_rate.feature](features/admin/currency/managing_exchange_rates/editing_exchange_rate.feature)
- [features/admin/currency/managing_exchange_rates/exchange_rate_validation.feature](features/admin/currency/managing_exchange_rates/exchange_rate_validation.feature)
- [features/admin/currency/managing_exchange_rates/filtering_exchange_rates_by_currency.feature](features/admin/currency/managing_exchange_rates/filtering_exchange_rates_by_currency.feature)
- [features/admin/currency/managing_exchange_rates/inability_of_adding_exchange_rate_with_same_currency_pair.feature](features/admin/currency/managing_exchange_rates/inability_of_adding_exchange_rate_with_same_currency_pair.feature)
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/exchange_rate.yml](src/Sylius/Bundle/AdminBundle/Resources/config/routing/exchange_rate.yml)
- [src/Sylius/Bundle/CurrencyBundle/Resources/config/validation/Currency.xml](src/Sylius/Bundle/CurrencyBundle/Resources/config/validation/Currency.xml)
- [src/Sylius/Bundle/CurrencyBundle/Resources/config/validation/ExchangeRate.xml](src/Sylius/Bundle/CurrencyBundle/Resources/config/validation/ExchangeRate.xml)
- [src/Sylius/Bundle/CurrencyBundle/Resources/translations/validators.en.yml](src/Sylius/Bundle/CurrencyBundle/Resources/translations/validators.en.yml)
- [src/Sylius/Bundle/ShippingBundle/Resources/config/app/state_machine.yml](src/Sylius/Bundle/ShippingBundle/Resources/config/app/state_machine.yml)
- [src/Sylius/Component/Core/OrderPaymentStates.php](src/Sylius/Component/Core/OrderPaymentStates.php)
- [src/Sylius/Component/Core/OrderPaymentTransitions.php](src/Sylius/Component/Core/OrderPaymentTransitions.php)
- [src/Sylius/Component/Core/OrderShippingTransitions.php](src/Sylius/Component/Core/OrderShippingTransitions.php)
- [src/Sylius/Component/Core/StateResolver/CheckoutStateResolver.php](src/Sylius/Component/Core/StateResolver/CheckoutStateResolver.php)
- [src/Sylius/Component/Core/StateResolver/OrderPaymentStateResolver.php](src/Sylius/Component/Core/StateResolver/OrderPaymentStateResolver.php)
- [src/Sylius/Component/Core/StateResolver/OrderShippingStateResolver.php](src/Sylius/Component/Core/StateResolver/OrderShippingStateResolver.php)
- [src/Sylius/Component/Core/StateResolver/OrderStateResolver.php](src/Sylius/Component/Core/StateResolver/OrderStateResolver.php)
- [src/Sylius/Component/Order/OrderTransitions.php](src/Sylius/Component/Order/OrderTransitions.php)
- [src/Sylius/Component/Payment/PaymentTransitions.php](src/Sylius/Component/Payment/PaymentTransitions.php)
- [src/Sylius/Component/Shipping/ShipmentTransitions.php](src/Sylius/Component/Shipping/ShipmentTransitions.php)

</details>



The State Machine System provides a vendor-agnostic abstraction layer for managing complex entity lifecycles in Sylius. It wraps Symfony Workflow to enforce business rules through explicit state transitions, preventing invalid state combinations and providing clear audit trails. This system governs critical e-commerce processes including order checkout, payment processing, shipment tracking, and catalog promotion management.

## State Machine Abstraction Layer

Sylius uses the `sylius/state-machine-abstraction` package to provide a vendor-agnostic interface over Symfony Workflow. This abstraction enables potential implementation swapping while maintaining a consistent API throughout the codebase.

**Architecture: State Machine Abstraction**

```mermaid
graph TB
    subgraph "Application Code"
        OrderResolver["OrderPaymentStateResolver<br/>resolve(order)"]
        CheckoutResolver["CheckoutStateResolver<br/>resolve(order)"]
        AdminController["Admin Controllers"]
    end
    
    subgraph "Abstraction Layer"
        StateMachineInterface["StateMachineInterface<br/>sylius_abstraction.state_machine"]
        CanMethod["can(subject, graph, transition)"]
        ApplyMethod["apply(subject, graph, transition)"]
        
        StateMachineInterface --> CanMethod
        StateMachineInterface --> ApplyMethod
    end
    
    subgraph "Implementation"
        SymfonyWorkflow["Symfony Workflow<br/>symfony/workflow"]
        WorkflowRegistry["Workflow Registry"]
        
        SymfonyWorkflow --> WorkflowRegistry
    end
    
    OrderResolver --> StateMachineInterface
    CheckoutResolver --> StateMachineInterface
    AdminController --> StateMachineInterface
    
    StateMachineInterface -.implements.-> SymfonyWorkflow
```

**Sources:** [src/Sylius/Component/Core/StateResolver/OrderPaymentStateResolver.php:28-43](), [src/Sylius/Component/Core/StateResolver/CheckoutStateResolver.php:27-51]()

### Core Components

| Component | Description | Service ID |
|-----------|-------------|------------|
| `StateMachineInterface` | Vendor-agnostic interface for applying transitions | `sylius_abstraction.state_machine` |
| `StateResolverInterface` | Logic for determining which transition to apply based on object state | Various implementations |
| Transition Constants | Static class constants defining available transitions | Various `*Transitions` classes |
| Graph Constants | Static class constants identifying state machine graphs | Various `*Transitions::GRAPH` |

**Sources:** [src/Sylius/Component/Core/StateResolver/OrderPaymentStateResolver.php:17-22](), [src/Sylius/Component/Order/StateResolver/StateResolverInterface.php:1-25]()

## State Machine Graphs

Sylius defines separate state machine graphs for different domain concerns. Each graph manages the lifecycle of a specific entity type with its own set of states and transitions.

**Primary State Machine Graphs**

```mermaid
graph TB
    subgraph "Order Domain"
        OrderCheckoutGraph["OrderCheckoutTransitions::GRAPH<br/>'sylius_order_checkout'"]
        OrderGraph["OrderTransitions::GRAPH<br/>'sylius_order'"]
    end
    
    subgraph "Payment Domain"
        PaymentGraph["PaymentTransitions::GRAPH<br/>'sylius_payment'"]
        OrderPaymentGraph["OrderPaymentTransitions::GRAPH<br/>'sylius_order_payment'"]
    end
    
    subgraph "Shipment Domain"
        ShipmentGraph["ShipmentTransitions::GRAPH<br/>'sylius_shipment'"]
        OrderShippingGraph["OrderShippingTransitions::GRAPH<br/>'sylius_order_shipping'"]
    end
    
    OrderCheckoutGraph --> OrderGraph
    OrderGraph --> OrderPaymentGraph
    OrderGraph --> OrderShippingGraph
```

**Sources:** [src/Sylius/Component/Order/OrderTransitions.php:18](), [src/Sylius/Component/Payment/PaymentTransitions.php:18](), [src/Sylius/Component/Shipping/ShipmentTransitions.php:18](), [src/Sylius/Component/Core/OrderPaymentTransitions.php:18](), [src/Sylius/Component/Core/OrderShippingTransitions.php:18]()

## Order Checkout State Machine

The Order Checkout state machine manages the multi-step checkout process from cart to completed order. It enforces the sequential progression through addressing, shipping selection, payment selection, and order completion.

### Checkout State Resolving
The `CheckoutStateResolver` automatically transitions the order if certain steps are not required (e.g., shipping for digital products).

| Logic | Transition | Constant |
|-------|------------|----------|
| Shipping not required | Skip Shipping | `OrderCheckoutTransitions::TRANSITION_SKIP_SHIPPING` |
| Payment not required | Skip Payment | `OrderCheckoutTransitions::TRANSITION_SKIP_PAYMENT` |

**Sources:** [src/Sylius/Component/Core/StateResolver/CheckoutStateResolver.php:38-50]()

## Payment State Machines

Sylius distinguishes between the state of an individual `Payment` and the aggregate `PaymentState` of an `Order`.

### Individual Payment Graph (`sylius_payment`)
Governs the lifecycle of a single payment attempt.

| Transition | Constant | Target State |
|------------|----------|--------------|
| Process | `TRANSITION_PROCESS` | `processing` |
| Complete | `TRANSITION_COMPLETE` | `completed` |
| Fail | `TRANSITION_FAIL` | `failed` |
| Cancel | `TRANSITION_CANCEL` | `cancelled` |
| Refund | `TRANSITION_REFUND` | `refunded` |

**Sources:** [src/Sylius/Component/Payment/PaymentTransitions.php:18-35]()

### Order Payment Graph (`sylius_order_payment`)
Aggregates multiple payments to determine the order's overall payment status. The `OrderPaymentStateResolver` calculates this by summing amounts of payments in specific states.

| Condition | Transition |
|-----------|------------|
| Refunded amount >= Order total | `TRANSITION_REFUND` |
| Completed amount >= Order total | `TRANSITION_PAY` |
| Authorized amount >= Order total | `TRANSITION_AUTHORIZE` |
| Processing amount >= Order total | `TRANSITION_REQUEST_PAYMENT` |

**Sources:** [src/Sylius/Component/Core/StateResolver/OrderPaymentStateResolver.php:45-108]()

## Shipment State Machines

Similar to payments, shipments have individual states and an aggregate order shipping state.

### Individual Shipment Graph (`sylius_shipment`)
| Transition | Constant | Target State |
|------------|----------|--------------|
| Create | `TRANSITION_CREATE` | `ready` |
| Ship | `TRANSITION_SHIP` | `shipped` |
| Cancel | `TRANSITION_CANCEL` | `cancelled` |

**Sources:** [src/Sylius/Component/Shipping/ShipmentTransitions.php:18-25]()

### Order Shipping Graph (`sylius_order_shipping`)
The `OrderShippingStateResolver` updates the order based on its collection of shipments.

| Condition | Transition |
|-----------|------------|
| All shipments are `shipped` | `TRANSITION_SHIP` |
| At least one shipment is `shipped` (but not all) | `TRANSITION_PARTIALLY_SHIP` |

**Sources:** [src/Sylius/Component/Core/StateResolver/OrderShippingStateResolver.php:36-47]()

## Order Lifecycle State Machine

The top-level `OrderTransitions::GRAPH` manages the final fulfillment of the order. An order is typically fulfilled only when both payment and shipping requirements are met.

**Fulfillment Logic in `OrderStateResolver`:**
An order can be transitioned via `TRANSITION_FULFILL` if:
1. The Payment State is `paid` OR `partially_refunded`.
2. The Shipping State is `shipped`.

**Sources:** [src/Sylius/Component/Core/StateResolver/OrderStateResolver.php:35-50](), [src/Sylius/Component/Order/OrderTransitions.php:24]()

## State Machine Usage Patterns

### Resolver Pattern
Instead of manually applying transitions, Sylius often uses "Resolvers" that implement `StateResolverInterface`. These classes inspect the current state of an entity and its components to decide the next valid transition.

```php
public function resolve(BaseOrderInterface $order): void
{
    // ... logic to find $targetTransition ...
    if ($this->stateMachine->can($order, OrderPaymentTransitions::GRAPH, $targetTransition)) {
        $this->stateMachine->apply($order, OrderPaymentTransitions::GRAPH, $targetTransition);
    }
}
```

**Sources:** [src/Sylius/Component/Core/StateResolver/OrderPaymentStateResolver.php:32-43]()

### Summary of Transition Constants

| Domain | Interface | Graph Name |
|--------|-----------|------------|
| Order | `OrderTransitions` | `sylius_order` |
| Checkout | `OrderCheckoutTransitions` | `sylius_order_checkout` |
| Payment | `PaymentTransitions` | `sylius_payment` |
| Order Payment | `OrderPaymentTransitions` | `sylius_order_payment` |
| Shipment | `ShipmentTransitions` | `sylius_shipment` |
| Order Shipping | `OrderShippingTransitions` | `sylius_order_shipping` |

**Sources:** [src/Sylius/Component/Order/OrderTransitions.php:18](), [src/Sylius/Component/Payment/PaymentTransitions.php:18](), [src/Sylius/Component/Shipping/ShipmentTransitions.php:18](), [src/Sylius/Component/Core/OrderPaymentTransitions.php:18](), [src/Sylius/Component/Core/OrderShippingTransitions.php:18]()

---

# Page: API System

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

# Page: API Platform Integration

# API Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/stale.yml](.github/stale.yml)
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
- [src/Sylius/Bundle/OrderBundle/Resources/translations/validators.en.yml](src/Sylius/Bundle/OrderBundle/Resources/translations/validators.en.yml)
- [src/Sylius/Component/Core/Factory/CartItemFactory.php](src/Sylius/Component/Core/Factory/CartItemFactory.php)
- [src/Sylius/Component/Core/Factory/CartItemFactoryInterface.php](src/Sylius/Component/Core/Factory/CartItemFactoryInterface.php)
- [tests/DataFixtures/ORM/resources/cart.yml](tests/DataFixtures/ORM/resources/cart.yml)
- [tests/DataFixtures/ORM/resources/cart_with_items.yml](tests/DataFixtures/ORM/resources/cart_with_items.yml)
- [tests/DataFixtures/ORM/resources/checkout.yml](tests/DataFixtures/ORM/resources/checkout.yml)
- [tests/DataFixtures/ORM/resources/countries.yml](tests/DataFixtures/ORM/resources/countries.yml)
- [tests/DataFixtures/ORM/resources/customers.yml](tests/DataFixtures/ORM/resources/customers.yml)
- [tests/DataFixtures/ORM/resources/exchange_rates.yml](tests/DataFixtures/ORM/resources/exchange_rates.yml)
- [tests/DataFixtures/ORM/resources/order.yml](tests/DataFixtures/ORM/resources/order.yml)
- [tests/DataFixtures/ORM/resources/orders.yml](tests/DataFixtures/ORM/resources/orders.yml)

</details>



## Purpose and Scope

This document explains how Sylius integrates with API Platform 4.1+ to expose a RESTful JSON-LD API for e-commerce operations. The integration provides headless commerce capabilities alongside traditional UI-based interactions. For command handling patterns used by the API, see [Command Handlers and CQRS](#3.2). For API resource configurations and entity exposure, see [API Resources and Serialization](#3.3). For validation rules specific to API operations, see [API Validators and Constraints](#3.4).

The API Platform integration in Sylius enables:
- REST endpoints for shop and admin operations
- JSON-LD hypermedia format with IRI references
- Context-aware serialization (shop vs admin)
- CQRS command handling pipeline
- API-specific validation rules

---

## Architecture Overview

API Platform integration in Sylius centers on the `ApiBundle`, which serves as a bridge between API Platform's REST framework and Sylius's domain logic. The bundle does not replace the core business logic but provides API-specific infrastructure: serialization contexts, validators, command denormalizers, and IRI converters.

### API Platform Integration Points

```mermaid
graph TB
    subgraph "API Platform 4.1+"
        APIPlatform["API Platform Core"]
        IriConverter["api_platform.symfony.iri_converter"]
        ItemNormalizer["api_platform.serializer.normalizer.item"]
        RouterService["api_platform.router"]
    end
    
    subgraph "ApiBundle - API Layer"
        Services["services.xml<br/>Main Service Registry"]
        CommandHandlers["command_handlers.xml"]
        Serializers["serializers.xml"]
        Validators["validator.xml"]
    end
    
    subgraph "Serialization System"
        ProductNormalizer["ProductNormalizer"]
        ProductVariantNormalizer["ProductVariantNormalizer"]
        ShippingMethodNormalizer["ShippingMethodNormalizer"]
        CommandDenormalizer["CommandDenormalizer"]
        AddressDenormalizer["AddressDenormalizer"]
    end
    
    subgraph "Command Handling"
        CommandBus["sylius.command_bus"]
        PickupCartHandler["PickupCartHandler"]
        AddItemToCartHandler["AddItemToCartHandler"]
        UpdateCartHandler["UpdateCartHandler"]
        CompleteOrderHandler["CompleteOrderHandler"]
    end
    
    subgraph "Validation System"
        OrderNotEmptyValidator["OrderNotEmptyValidator"]
        OrderProductEligibilityValidator["OrderProductEligibilityValidator"]
        CheckoutCompletionValidator["CheckoutCompletionValidator"]
        ChosenShippingMethodValidator["ChosenShippingMethodEligibilityValidator"]
    end
    
    subgraph "API Resources"
        OrderXML["Order.xml<br/>Serialization Groups"]
        ProductVariantXML["ProductVariant.xml"]
        AddressXML["Address.xml"]
        ShippingMethodXML["ShippingMethod.xml"]
    end
    
    APIPlatform --> Services
    Services --> Serializers
    Services --> CommandHandlers
    Services --> Validators
    
    Serializers --> ProductNormalizer
    Serializers --> ProductVariantNormalizer
    Serializers --> ShippingMethodNormalizer
    Serializers --> CommandDenormalizer
    Serializers --> AddressDenormalizer
    
    ProductNormalizer --> OrderXML
    ProductVariantNormalizer --> ProductVariantXML
    
    CommandHandlers --> CommandBus
    CommandBus --> PickupCartHandler
    CommandBus --> AddItemToCartHandler
    CommandBus --> UpdateCartHandler
    CommandBus --> CompleteOrderHandler
    
    Validators --> OrderNotEmptyValidator
    Validators --> OrderProductEligibilityValidator
    Validators --> CheckoutCompletionValidator
    Validators --> ChosenShippingMethodValidator
    
    IriConverter --> CommandDenormalizer
    ItemNormalizer --> CommandDenormalizer
    RouterService --> IriConverter
```

**Sources**: 
- [src/Sylius/Bundle/ApiBundle/Resources/config/services.xml:1-84]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:1-228]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:1-180]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:1-245]()

---

## Service Configuration

The ApiBundle registers services through a hierarchical XML configuration system. The main `services.xml` file imports domain-specific service files and defines core API infrastructure components.

### Core API Services

| Service ID | Class | Purpose |
|------------|-------|---------|
| `sylius_api.converter.iri_to_identifier` | `IriToIdentifierConverter` | Converts API Platform IRIs to entity identifiers |
| `sylius_api.mapper.address` | `AddressMapper` | Maps address data between API and domain models |
| `sylius_api.modifier.order_address` | `OrderAddressModifier` | Modifies order addresses during checkout |
| `sylius_api.assigner.order_promotion_code` | `OrderPromotionCodeAssigner` | Assigns promotion coupons to orders |
| `sylius_api.changer.payment_method` | `PaymentMethodChanger` | Changes payment method for orders |

### Service Registration Pattern

```mermaid
graph LR
    subgraph "Main Configuration"
        MainServices["services.xml"]
    end
    
    subgraph "Domain Services"
        CommandHandlers["services/command_handlers.xml"]
        Serializers["services/serializers.xml"]
        Validators["services/validator.xml"]
        EventHandlers["services/event_handlers.xml"]
    end
    
    subgraph "Service Instances"
        IriConverter["IriToIdentifierConverter<br/>sylius_api.converter.iri_to_identifier"]
        AddressMapper["AddressMapper<br/>sylius_api.mapper.address"]
        PaymentChanger["PaymentMethodChanger<br/>sylius_api.changer.payment_method"]
    end
    
    MainServices -->|"imports"| CommandHandlers
    MainServices -->|"imports"| Serializers
    MainServices -->|"imports"| Validators
    MainServices -->|"imports"| EventHandlers
    
    MainServices --> IriConverter
    MainServices --> AddressMapper
    MainServices --> PaymentChanger
    
    IriConverter -->|"depends on"| APIRouter["api_platform.router"]
    IriConverter -->|"depends on"| MetadataFactory["api_platform.metadata.resource.metadata_collection_factory"]
```

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services.xml:14-84]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:14-228]()

### IRI Conversion Infrastructure

The `IriToIdentifierConverter` is central to API Platform integration, converting resource IRIs (e.g., `/api/v2/shop/products/MUG_CODE`) to entity identifiers that domain logic can use.

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services.xml:50-55]()

---

## Serialization System

Sylius uses API Platform's serialization groups to control which entity properties are exposed in different contexts. Groups follow the pattern `sylius:{section}:{resource}:{operation}`, such as `sylius:shop:product:show` or `sylius:admin:order:index`.

### Serialization Group Architecture

```mermaid
graph TB
    subgraph "Shop Context"
        ShopProductShow["sylius:shop:product:show"]
        ShopProductIndex["sylius:shop:product:index"]
        ShopCartShow["sylius:shop:cart:show"]
        ShopOrderShow["sylius:shop:order:account:show"]
    end
    
    subgraph "Admin Context"
        AdminProductShow["sylius:admin:product:show"]
        AdminOrderIndex["sylius:admin:order:index"]
        AdminOrderShow["sylius:admin:order:show"]
    end
    
    subgraph "Entity Serialization Configs"
        OrderXML["Order.xml<br/>Serialization Mapping"]
        ProductVariantXML["ProductVariant.xml"]
        AddressXML["Address.xml"]
        ShippingMethodXML["ShippingMethod.xml"]
        PaymentMethodXML["PaymentMethod.xml"]
    end
    
    subgraph "Custom Normalizers"
        ProductNormalizer["ProductNormalizer<br/>Priority: 64"]
        ProductVariantNormalizer["ProductVariantNormalizer<br/>Priority: 64"]
        ShippingMethodNormalizer["ShippingMethodNormalizer<br/>Priority: 64"]
        ImageNormalizer["ImageNormalizer<br/>Priority: 64"]
    end
    
    ShopProductShow --> OrderXML
    ShopCartShow --> OrderXML
    AdminOrderIndex --> OrderXML
    
    ShopProductShow --> ProductVariantXML
    AdminProductShow --> ProductVariantXML
    
    ShopCartShow --> AddressXML
    AdminOrderShow --> AddressXML
    
    OrderXML --> ProductNormalizer
    ProductVariantXML --> ProductVariantNormalizer
    ShippingMethodXML --> ShippingMethodNormalizer
```

**Example: Order Serialization Groups**

The `Order` entity exposes different properties based on context:

| Property | Shop Cart | Shop Account | Admin Index | Admin Show |
|----------|-----------|--------------|-------------|------------|
| `number` | ✓ | ✓ | ✓ | ✓ |
| `currencyCode` | ✓ | ✗ | ✓ | ✓ |
| `customer` | ✓ | ✗ | ✓ | ✓ |
| `notes` | ✗ | ✗ | ✓ | ✓ |
| `tokenValue` | ✓ | ✓ | ✓ | ✓ |

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml:1-247]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml:1-133]()

### Custom Normalizers

Sylius provides custom normalizers for complex serialization scenarios:

#### ProductNormalizer

Enriches product data with default variant information for shop contexts:

```mermaid
graph LR
    ProductEntity["Product Entity"]
    ProductNormalizer["ProductNormalizer"]
    VariantResolver["ProductVariantResolverInterface"]
    IriConverter["IriConverterInterface"]
    
    ProductEntity --> ProductNormalizer
    ProductNormalizer --> VariantResolver
    ProductNormalizer --> IriConverter
    
    ProductNormalizer --> OutputJSON["JSON Output<br/>+ defaultVariantData"]
```

The normalizer injects `defaultVariantData` containing price, stock status, and IRI for contexts `sylius:shop:product:index` and `sylius:shop:product:show`.

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:39-53]()

#### ProductVariantNormalizer

Calculates dynamic pricing and stock information:

```mermaid
graph LR
    VariantEntity["ProductVariant Entity"]
    VariantNormalizer["ProductVariantNormalizer"]
    PriceCalculator["ProductVariantPriceCalculatorInterface"]
    AvailabilityChecker["AvailabilityCheckerInterface"]
    
    VariantEntity --> VariantNormalizer
    VariantNormalizer --> PriceCalculator
    VariantNormalizer --> AvailabilityChecker
    
    VariantNormalizer --> OutputJSON["JSON Output<br/>+ price<br/>+ originalPrice<br/>+ inStock"]
```

Adds computed properties `price`, `originalPrice`, `lowestPriceBeforeDiscount`, `appliedPromotions`, and `inStock` to variant responses in shop contexts.

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:87-99]()

#### ShippingMethodNormalizer

Calculates shipping costs dynamically based on order context:

```mermaid
graph LR
    ShippingMethodEntity["ShippingMethod Entity"]
    ShippingNormalizer["ShippingMethodNormalizer"]
    OrderRepo["OrderRepositoryInterface"]
    ShipmentRepo["ShipmentRepositoryInterface"]
    Calculator["ShippingCalculatorInterface"]
    
    ShippingMethodEntity --> ShippingNormalizer
    ShippingNormalizer --> OrderRepo
    ShippingNormalizer --> ShipmentRepo
    ShippingNormalizer --> Calculator
    
    ShippingNormalizer --> OutputJSON["JSON Output<br/>+ price"]
```

For `sylius:shop:shipping_method:index` context, adds `price` field calculated for the current order.

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:101-111]()

### Denormalizers

Denormalizers transform incoming JSON data to domain objects:

#### CommandDenormalizer

Converts JSON payloads to command objects for the command bus:

```mermaid
graph LR
    JSONLD["JSON-LD Request"]
    CommandDenormalizer["CommandDenormalizer"]
    ItemNormalizer["api_platform.serializer.normalizer.item"]
    NameConverter["serializer.name_converter.metadata_aware"]
    
    JSONLD --> CommandDenormalizer
    CommandDenormalizer --> ItemNormalizer
    CommandDenormalizer --> NameConverter
    
    CommandDenormalizer --> CommandObject["Command Object<br/>PickupCart<br/>AddItemToCart<br/>UpdateCart"]
```

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:33-37]()

#### CommandArgumentsDenormalizer

Wraps `CommandDenormalizer` to convert IRI strings to entity identifiers:

```mermaid
graph LR
    JSONWithIRIs["JSON with IRIs<br/>productVariant: '/api/v2/shop/product-variants/CODE'"]
    ArgumentsDenormalizer["CommandArgumentsDenormalizer"]
    IriConverter["IriToIdentifierConverter"]
    CommandDenormalizer["CommandDenormalizer"]
    
    JSONWithIRIs --> ArgumentsDenormalizer
    ArgumentsDenormalizer --> IriConverter
    ArgumentsDenormalizer --> CommandDenormalizer
    
    ArgumentsDenormalizer --> Command["Command Object<br/>productVariantCode: 'CODE'"]
```

Priority is set to 128 to execute before standard denormalizers.

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:27-31]()

---

## Validation System

API-specific validators enforce business rules during API operations. Validators are registered as Symfony constraint validators with specific aliases.

### Validator Registration Pattern

```mermaid
graph TB
    subgraph "Validator Configuration"
        ValidatorXML["validator.xml"]
    end
    
    subgraph "Order Validators"
        OrderNotEmpty["OrderNotEmptyValidator<br/>sylius_api_validator_order_not_empty"]
        OrderProductEligibility["OrderProductEligibilityValidator<br/>sylius_api_validator_order_product_eligibility"]
        OrderItemAvailability["OrderItemAvailabilityValidator<br/>sylius_api_validator_order_item_availability"]
        OrderShippingEligibility["OrderShippingMethodEligibilityValidator<br/>sylius_api_validator_order_shipping_method_eligibility"]
    end
    
    subgraph "Checkout Validators"
        CheckoutCompletion["CheckoutCompletionValidator<br/>sylius_api_validator_checkout_completion"]
        ChosenShippingMethod["ChosenShippingMethodEligibilityValidator<br/>sylius_api_validator_chosen_shipping_method_eligibility"]
        ChosenPaymentMethod["ChosenPaymentMethodEligibilityValidator<br/>sylius_api_chosen_payment_method_eligibility"]
    end
    
    subgraph "Cart Validators"
        AddingEligibleVariant["AddingEligibleProductVariantToCartValidator<br/>sylius_api_validator_adding_eligible_product_variant_to_cart"]
        ChangedItemQuantity["ChangedItemQuantityInCartValidator<br/>sylius_api_validator_changed_item_quantity_in_cart"]
        CorrectOrderAddress["CorrectOrderAddressValidator<br/>sylius_api_validator_correct_order_address"]
    end
    
    ValidatorXML --> OrderNotEmpty
    ValidatorXML --> OrderProductEligibility
    ValidatorXML --> OrderItemAvailability
    ValidatorXML --> OrderShippingEligibility
    
    ValidatorXML --> CheckoutCompletion
    ValidatorXML --> ChosenShippingMethod
    ValidatorXML --> ChosenPaymentMethod
    
    ValidatorXML --> AddingEligibleVariant
    ValidatorXML --> ChangedItemQuantity
    ValidatorXML --> CorrectOrderAddress
```

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:19-245]()

### Key Validators

| Validator | Purpose | Dependencies |
|-----------|---------|--------------|
| `OrderNotEmptyValidator` | Ensures order has items before checkout | `OrderRepository` |
| `OrderProductEligibilityValidator` | Validates products can be ordered | `OrderRepository` |
| `OrderItemAvailabilityValidator` | Checks inventory availability | `OrderRepository`, `AvailabilityChecker` |
| `CheckoutCompletionValidator` | Validates order can be completed | `OrderRepository`, `StateMachine` |
| `ChosenShippingMethodEligibilityValidator` | Validates shipping method is eligible | `ShipmentRepository`, `ShippingMethodRepository`, `ShippingMethodsResolver` |
| `ChosenPaymentMethodEligibilityValidator` | Validates payment method is eligible | `PaymentRepository`, `PaymentMethodRepository`, `PaymentMethodsResolver` |
| `AddingEligibleProductVariantToCartValidator` | Validates variant can be added to cart | `ProductVariantRepository`, `OrderRepository`, `AvailabilityChecker` |

### Validation Error Messages

Validators return specific error messages defined in translation files:

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml:1-54]()

Example error messages:
- `"An empty order cannot be processed."` [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml:22]()
- `"The payment method %name% is not available for this order. Please choose another one."` [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml:27]()
- `"The product variant with %productVariantCode% code does not have sufficient stock."` [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml:37]()
- `"Order should be addressed first."` [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml:50]()

---

## API Testing Infrastructure

Sylius provides comprehensive Behat contexts for API testing. Tests use `ApiClientInterface` to make requests and `ResponseCheckerInterface` to validate responses.

### API Test Context Architecture

```mermaid
graph TB
    subgraph "Test Suite Configuration"
        ShopXML["services/contexts/api/shop.xml"]
        TestSuites["behat/suites.yml"]
    end
    
    subgraph "Shop API Contexts"
        CartContext["CartContext"]
        CheckoutContext["CheckoutContext"]
        ProductContext["ProductContext"]
        OrderContext["OrderContext"]
    end
    
    subgraph "Testing Infrastructure"
        ApiClient["ApiClientInterface<br/>sylius.behat.api_platform_client.shop"]
        ResponseChecker["ResponseCheckerInterface"]
        RequestFactory["RequestFactoryInterface"]
        IriConverter["api_platform.iri_converter"]
        SharedStorage["SharedStorageInterface"]
    end
    
    subgraph "API Endpoints Tested"
        ProductsAPI["/api/v2/shop/products"]
        OrdersAPI["/api/v2/shop/orders"]
        ShipmentsAPI["/api/v2/shop/orders/{token}/shipments/{id}"]
        PaymentsAPI["/api/v2/shop/orders/{token}/payments/{id}"]
    end
    
    ShopXML --> CartContext
    ShopXML --> CheckoutContext
    ShopXML --> ProductContext
    ShopXML --> OrderContext
    
    CartContext --> ApiClient
    CheckoutContext --> ApiClient
    ProductContext --> ApiClient
    OrderContext --> ApiClient
    
    CartContext --> ResponseChecker
    CheckoutContext --> ResponseChecker
    
    CartContext --> SharedStorage
    CheckoutContext --> SharedStorage
    
    CheckoutContext --> RequestFactory
    
    ApiClient --> ProductsAPI
    ApiClient --> OrdersAPI
    ApiClient --> ShipmentsAPI
    ApiClient --> PaymentsAPI
```

**Sources**:
- [src/Sylius/Behat/Resources/config/services/contexts/api/shop.xml:1-226]()

### Example: Checkout Flow Testing

The `CheckoutContext` demonstrates API testing patterns:

```mermaid
graph LR
    subgraph "Test Steps"
        PickupCart["pickupCart()"]
        AddItems["iAddProductToCart()"]
        Address["iCompleteAddressingStep()"]
        SelectShipping["iChooseShippingMethod()"]
        SelectPayment["iChoosePaymentMethod()"]
        Complete["iConfirmMyOrder()"]
    end
    
    subgraph "API Requests"
        POST_Pickup["POST /shop/orders"]
        POST_Items["POST /shop/orders/{token}/items"]
        PATCH_Address["PATCH /shop/orders/{token}"]
        PATCH_Shipment["PATCH /shop/orders/{token}/shipments/{id}"]
        PATCH_Payment["PATCH /shop/orders/{token}/payments/{id}"]
        PATCH_Complete["PATCH /shop/orders/{token}/complete"]
    end
    
    subgraph "Response Validation"
        CheckState["checkoutState validation"]
        CheckItems["items array validation"]
        CheckTotals["total/subtotal validation"]
    end
    
    PickupCart --> POST_Pickup
    AddItems --> POST_Items
    Address --> PATCH_Address
    SelectShipping --> PATCH_Shipment
    SelectPayment --> PATCH_Payment
    Complete --> PATCH_Complete
    
    POST_Pickup --> CheckState
    POST_Items --> CheckItems
    PATCH_Complete --> CheckTotals
```

**Sources**:
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:48-1605]()
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php:36-875]()

### Test Context Dependencies

Each context receives dependencies through constructor injection:

**CheckoutContext Dependencies**:
- `ApiClientInterface $client` - Makes HTTP requests
- `ResponseCheckerInterface $responseChecker` - Validates responses
- `OrderRepositoryInterface $orderRepository` - Fetches orders
- `IriConverterInterface $iriConverter` - Converts entities to IRIs
- `SharedStorageInterface $sharedStorage` - Shares data between steps

**Sources**:
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:63-77]()

### Request Factory Pattern

Custom API requests use `RequestFactoryInterface` to build complex requests:

```mermaid
graph LR
    Context["CheckoutContext"]
    RequestFactory["RequestFactoryInterface"]
    CustomRequest["Request Object"]
    Client["ApiClientInterface"]
    
    Context --> RequestFactory
    RequestFactory --> CustomRequest
    CustomRequest --> Client
    
    CustomRequest --> HTTPRequest["HTTP PATCH<br/>/shop/orders/{token}/shipments/{id}"]
```

Example usage for selecting shipping method:

**Sources**:
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:554-564]()

---

## Command Bus Integration

API operations route through the `sylius.command_bus` to execute business logic. Commands are dispatched from API resources using Symfony Messenger.

### Command Handler Registration

```mermaid
graph TB
    subgraph "Command Bus"
        CommandBusService["sylius.command_bus<br/>Symfony Messenger Bus"]
    end
    
    subgraph "Cart Commands"
        PickupCart["PickupCart"]
        AddItemToCart["AddItemToCart"]
        RemoveItemFromCart["RemoveItemFromCart"]
        ChangeItemQuantity["ChangeItemQuantityInCart"]
    end
    
    subgraph "Cart Handlers"
        PickupCartHandler["PickupCartHandler<br/>sylius_api.command_handler.cart.pickup_cart"]
        AddItemHandler["AddItemToCartHandler<br/>sylius_api.command_handler.cart.add_item_to_cart"]
        RemoveItemHandler["RemoveItemFromCartHandler<br/>sylius_api.command_handler.cart.remove_item_from_cart"]
        ChangeQuantityHandler["ChangeItemQuantityInCartHandler<br/>sylius_api.command_handler.cart.change_item_quantity_in_cart"]
    end
    
    subgraph "Checkout Commands"
        UpdateCart["UpdateCart"]
        ChooseShippingMethod["ChooseShippingMethod"]
        ChoosePaymentMethod["ChoosePaymentMethod"]
        CompleteOrder["CompleteOrder"]
    end
    
    subgraph "Checkout Handlers"
        UpdateCartHandler["UpdateCartHandler<br/>sylius_api.command_handler.checkout.update_cart"]
        ChooseShippingHandler["ChooseShippingMethodHandler<br/>sylius_api.command_handler.checkout.choose_shipping_method"]
        ChoosePaymentHandler["ChoosePaymentMethodHandler<br/>sylius_api.command_handler.checkout.choose_payment_method"]
        CompleteOrderHandler["CompleteOrderHandler<br/>sylius_api.command_handler.checkout.complete_order"]
    end
    
    PickupCart --> CommandBusService
    AddItemToCart --> CommandBusService
    RemoveItemFromCart --> CommandBusService
    ChangeItemQuantity --> CommandBusService
    
    UpdateCart --> CommandBusService
    ChooseShippingMethod --> CommandBusService
    ChoosePaymentMethod --> CommandBusService
    CompleteOrder --> CommandBusService
    
    CommandBusService --> PickupCartHandler
    CommandBusService --> AddItemHandler
    CommandBusService --> RemoveItemHandler
    CommandBusService --> ChangeQuantityHandler
    
    CommandBusService --> UpdateCartHandler
    CommandBusService --> ChooseShippingHandler
    CommandBusService --> ChoosePaymentHandler
    CommandBusService --> CompleteOrderHandler
```

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:20-227]()

### Handler Configuration Pattern

Each handler is registered with `messenger.message_handler` tag and `sylius.command_bus` specification:

| Handler Service ID | Class | Dependencies |
|-------------------|-------|--------------|
| `sylius_api.command_handler.cart.pickup_cart` | `PickupCartHandler` | OrderFactory, OrderRepository, ChannelRepository, OrderManager |
| `sylius_api.command_handler.cart.add_item_to_cart` | `AddItemToCartHandler` | OrderRepository, ProductVariantRepository, OrderModifier, OrderItemFactory |
| `sylius_api.command_handler.checkout.update_cart` | `UpdateCartHandler` | OrderRepository, OrderAddressModifier, OrderPromotionCodeAssigner |
| `sylius_api.command_handler.checkout.choose_shipping_method` | `ChooseShippingMethodHandler` | OrderRepository, ShippingMethodRepository, ShipmentRepository, EligibilityChecker, StateMachine |
| `sylius_api.command_handler.checkout.complete_order` | `CompleteOrderHandler` | OrderRepository, StateMachine, CommandBus, EventBus, PromotionsIntegrityChecker |

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:30-93]()

### Command Dispatch Flow

```mermaid
sequenceDiagram
    participant Client
    participant APIResource
    participant CommandDenormalizer
    participant CommandBus
    participant Handler
    participant Repository
    participant Domain
    
    Client->>APIResource: POST /shop/orders/{token}/items
    APIResource->>CommandDenormalizer: Deserialize JSON
    CommandDenormalizer->>CommandBus: AddItemToCart command
    CommandBus->>Handler: AddItemToCartHandler
    Handler->>Repository: Find order by token
    Handler->>Repository: Find variant by code
    Handler->>Domain: OrderModifier->addToOrder()
    Domain-->>Handler: Modified order
    Handler-->>CommandBus: void
    CommandBus-->>APIResource: void
    APIResource-->>Client: 201 Created
```

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:41-48]()

---

## Section-Based Access Control

API endpoints are segregated into shop and admin sections, each with different authentication and authorization requirements.

### Section Resolution

```mermaid
graph TB
    Request["HTTP Request"]
    PathPrefixProvider["PathPrefixProvider<br/>sylius_api.provider.path_prefix"]
    
    ShopSection["shop Section<br/>/api/v2/shop/*"]
    AdminSection["admin Section<br/>/api/v2/admin/*"]
    
    ShopAuth["Shop Authentication<br/>JWT Token"]
    AdminAuth["Admin Authentication<br/>JWT Token + Admin Role"]
    
    Request --> PathPrefixProvider
    
    PathPrefixProvider -->|"URI matches /shop/"| ShopSection
    PathPrefixProvider -->|"URI matches /admin/"| AdminSection
    
    ShopSection --> ShopAuth
    AdminSection --> AdminAuth
    
    ShopAuth --> ShopResources["Shop API Resources<br/>Products<br/>Orders<br/>Cart"]
    AdminAuth --> AdminResources["Admin API Resources<br/>Product Management<br/>Order Management<br/>Configuration"]
```

The `PathPrefixProvider` [src/Sylius/Bundle/ApiBundle/Provider/PathPrefixProvider.php:16-37]() determines the current API section (e.g., `shop` or `admin`) by examining the request URI. This affects:
- Serialization groups (e.g., `sylius:shop:*` vs `sylius:admin:*`)
- Available API resources
- Authorization requirements
- Normalizer behavior

The API routes are defined in [src/Sylius/Bundle/ApiBundle/Resources/config/routing.yml:1-20](), with prefixes like `/api/v2/admin` and `/api/v2/shop` configured in [src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml:14-17]().

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Provider/PathPrefixProvider.php:16-37]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/routing.yml:1-20]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml:14-17]()

---

## Event Listeners

The ApiBundle registers event listeners to handle API-specific concerns like authentication and cart management.

### API Event Listeners

```mermaid
graph LR
    subgraph "Authentication Events"
        LoginSuccess["LoginSuccessEvent"]
        JWTAuthSuccess["lexik_jwt_authentication.on_authentication_success"]
    end
    
    subgraph "API Listeners"
        ApiCartBlamer["ApiCartBlamerListener"]
        AuthSuccess["AuthenticationSuccessListener"]
        AdminAuthSuccess["AdminAuthenticationSuccessListener"]
    end
    
    subgraph "Actions"
        BlameCart["Assign cart to user"]
        AddCustomerIri["Add customer IRI to JWT response"]
        AddAdminIri["Add admin user IRI to JWT response"]
    end
    
    LoginSuccess --> ApiCartBlamer
    JWTAuthSuccess --> AuthSuccess
    JWTAuthSuccess --> AdminAuthSuccess
    
    ApiCartBlamer --> BlameCart
    AuthSuccess --> AddCustomerIri
    AdminAuthSuccess --> AddAdminIri
```

**ApiCartBlamerListener**: When a user logs in, this listener assigns any existing anonymous cart to the authenticated user by dispatching a `BlameCart` command through the command bus.

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services.xml:38-43]()

**AuthenticationSuccessListener**: Enhances JWT authentication success responses with the customer's IRI using `api_platform.symfony.iri_converter`.

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services.xml:45-48]()

---

## Property Extraction and Metadata

API Platform requires property metadata to determine which entity properties to expose. Sylius customizes this with an empty property list extractor for specific scenarios.

### EmptyPropertyListExtractor

```mermaid
graph LR
    APIplatform["API Platform<br/>Property Info System"]
    EmptyExtractor["EmptyPropertyListExtractor<br/>sylius_api.extractor.property_info.empty_property_list"]
    
    APIplatform --> EmptyExtractor
    EmptyExtractor -->|"priority: -2000"| Result["Empty Property List<br/>for specific resources"]
```

This extractor is registered with low priority (-2000) and returns an empty property list, forcing API Platform to rely on serialization groups exclusively for property exposure.

**Sources**:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services.xml:28-30]()

---

## Summary

The API Platform integration in Sylius provides:

1.  **Service Infrastructure**: Core services for IRI conversion, address mapping, and order modification
2.  **Serialization System**: Context-aware serialization with custom normalizers for products, variants, and shipping methods
3.  **Validation Layer**: API-specific validators for cart, checkout, and order operations
4.  **Command Handling**: CQRS pattern with command bus integration for business logic execution
5.  **Testing Framework**: Behat contexts for comprehensive API testing
6.  **Section Isolation**: Separate shop and admin API sections with different serialization and authorization

The architecture ensures clean separation between API concerns (serialization, validation, HTTP) and domain logic (command handlers, repositories, domain services), enabling both headless commerce via API and traditional UI-based usage through the same underlying business logic.

---

# Page: Command Handlers and CQRS

# Command Handlers and CQRS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Sylius/Behat/Context/Api/EmailContext.php](src/Sylius/Behat/Context/Api/EmailContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php](src/Sylius/Behat/Context/Api/Shop/CartContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ChannelContext.php](src/Sylius/Behat/Context/Api/Shop/ChannelContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php](src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CustomerContext.php](src/Sylius/Behat/Context/Api/Shop/CustomerContext.php)
- [src/Sylius/Behat/Context/Api/Shop/HomepageContext.php](src/Sylius/Behat/Context/Api/Shop/HomepageContext.php)
- [src/Sylius/Behat/Context/Api/Shop/OrderContext.php](src/Sylius/Behat/Context/Api/Shop/OrderContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ProductContext.php](src/Sylius/Behat/Context/Api/Shop/ProductContext.php)
- [src/Sylius/Behat/Context/Api/Shop/RegistrationContext.php](src/Sylius/Behat/Context/Api/Shop/RegistrationContext.php)
- [src/Sylius/Behat/Context/Setup/CartContext.php](src/Sylius/Behat/Context/Setup/CartContext.php)
- [src/Sylius/Behat/Context/Setup/CheckoutContext.php](src/Sylius/Behat/Context/Setup/CheckoutContext.php)
- [src/Sylius/Behat/Context/Ui/EmailContext.php](src/Sylius/Behat/Context/Ui/EmailContext.php)
- [src/Sylius/Behat/Page/Shop/Account/RegisterThankYouPage.php](src/Sylius/Behat/Page/Shop/Account/RegisterThankYouPage.php)
- [src/Sylius/Behat/Page/Shop/Account/RegisterThankYouPageInterface.php](src/Sylius/Behat/Page/Shop/Account/RegisterThankYouPageInterface.php)
- [src/Sylius/Bundle/ApiBundle/Command/Account/ChangePaymentMethod.php](src/Sylius/Bundle/ApiBundle/Command/Account/ChangePaymentMethod.php)
- [src/Sylius/Bundle/ApiBundle/Command/Cart/AddItemToCart.php](src/Sylius/Bundle/ApiBundle/Command/Cart/AddItemToCart.php)
- [src/Sylius/Bundle/ApiBundle/Command/Checkout/ChoosePaymentMethod.php](src/Sylius/Bundle/ApiBundle/Command/Checkout/ChoosePaymentMethod.php)
- [src/Sylius/Bundle/ApiBundle/Command/Checkout/ChooseShippingMethod.php](src/Sylius/Bundle/ApiBundle/Command/Checkout/ChooseShippingMethod.php)
- [src/Sylius/Bundle/ApiBundle/Command/Checkout/CompleteOrder.php](src/Sylius/Bundle/ApiBundle/Command/Checkout/CompleteOrder.php)
- [src/Sylius/Bundle/ApiBundle/Command/IriToIdentifierConversionAwareInterface.php](src/Sylius/Bundle/ApiBundle/Command/IriToIdentifierConversionAwareInterface.php)
- [src/Sylius/Bundle/ApiBundle/CommandHandler/Cart/AddItemToCartHandler.php](src/Sylius/Bundle/ApiBundle/CommandHandler/Cart/AddItemToCartHandler.php)
- [src/Sylius/Bundle/ApiBundle/CommandHandler/Checkout/ChoosePaymentMethodHandler.php](src/Sylius/Bundle/ApiBundle/CommandHandler/Checkout/ChoosePaymentMethodHandler.php)
- [src/Sylius/Bundle/ApiBundle/CommandHandler/Checkout/ChooseShippingMethodHandler.php](src/Sylius/Bundle/ApiBundle/CommandHandler/Checkout/ChooseShippingMethodHandler.php)
- [src/Sylius/Bundle/ApiBundle/CommandHandler/Checkout/CompleteOrderHandler.php](src/Sylius/Bundle/ApiBundle/CommandHandler/Checkout/CompleteOrderHandler.php)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ChannelPricing.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ChannelPricing.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/Account/ResetPassword.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/Account/ResetPassword.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/AddProductReview.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/AddProductReview.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Payment.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Payment.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PaymentMethod.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PaymentMethod.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductReview.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductReview.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariantTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariantTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Shipment.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Shipment.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethod.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethod.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethodTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethodTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml](src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml)
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibility.php](src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibility.php)
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibilityValidator.php](src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibilityValidator.php)
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/UniqueReviewerEmailValidator.php](src/Sylius/Bundle/ApiBundle/Validator/Constraints/UniqueReviewerEmailValidator.php)
- [tests/Api/Admin/ProductVariantsTest.php](tests/Api/Admin/ProductVariantsTest.php)
- [tests/Api/DataFixtures/ORM/product/product_review.yaml](tests/Api/DataFixtures/ORM/product/product_review.yaml)

</details>



## Purpose and Scope

This document explains the CQRS-inspired command handling architecture in Sylius's API Bundle. It covers how write operations (cart management, checkout, account operations) are modeled as commands that flow through a command bus to dedicated handlers. For information about the overall API architecture, see [API Platform Integration](#3.1). For async message processing with Symfony Messenger, see [Async Processing with Messenger](#2.4). For validation constraints, see [API Validators and Constraints](#3.4).

---

## Command Bus Architecture

Sylius implements a CQRS-inspired pattern using Symfony Messenger as the underlying transport. The system separates write operations (commands) from reads, with three distinct buses:

- **`sylius.command_bus`** - Handles write operations (cart, checkout, account)
- **`sylius.event_bus`** - Handles domain events
- **`sylius.query_bus`** - Handles read operations (not extensively used)

The command bus provides transaction management and validation middleware, ensuring commands execute atomically and are validated before processing.

### Command Bus Configuration

```mermaid
graph TB
    subgraph "Command Origination"
        APIController[API Platform State Processors]
        EventListeners[Event Listeners]
        TestContexts[Behat Test Contexts]
    end

    subgraph "Command Bus Middleware"
        CommandBus["sylius.command_bus<br/>(Symfony Messenger)"]
        ValidationMiddleware[Validation Middleware]
        TransactionMiddleware[Doctrine Transaction Middleware]
    end

    subgraph "Command Handlers"
        PickupCartHandler[PickupCartHandler]
        AddItemToCartHandler[AddItemToCartHandler]
        ChooseShippingMethodHandler[ChooseShippingMethodHandler]
        CompleteOrderHandler[CompleteOrderHandler]
        OtherHandlers[20+ Other Handlers...]
    end

    subgraph "Side Effects"
        EventBus["sylius.event_bus"]
        OrderProcessor[Order Processor]
        StateMachine[State Machine]
        EmailManager[Email Manager]
    end

    APIController -->|dispatch command| CommandBus
    EventListeners -->|dispatch command| CommandBus
    TestContexts -->|dispatch command| CommandBus

    CommandBus --> ValidationMiddleware
    ValidationMiddleware --> TransactionMiddleware
    TransactionMiddleware --> PickupCartHandler
    TransactionMiddleware --> AddItemToCartHandler
    TransactionMiddleware --> ChooseShippingMethodHandler
    TransactionMiddleware --> CompleteOrderHandler
    TransactionMiddleware --> OtherHandlers

    CompleteOrderHandler --> EventBus
    CompleteOrderHandler --> StateMachine
    AddItemToCartHandler --> OrderProcessor
    CompleteOrderHandler --> EmailManager
```

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:1-228]()
- [src/Sylius/Behat/Context/Setup/CartContext.php:39-56]()

---

## Command Handler Registration

Command handlers are registered as Symfony services with the `messenger.message_handler` tag targeting the `sylius.command_bus`. Each handler is configured with its dependencies through constructor injection.

### Handler Service Definition Pattern

All command handlers follow a consistent registration pattern:

| Component | Configuration |
|-----------|--------------|
| **Service ID** | `sylius_api.command_handler.{domain}.{action}` |
| **Class** | `Sylius\Bundle\ApiBundle\CommandHandler\{Domain}\{Action}Handler` |
| **Tag** | `name="messenger.message_handler" bus="sylius.command_bus"` |
| **Dependencies** | Repositories, Factories, Managers, State Machine, etc. |

Example handler registration:

```xml
<service id="sylius_api.command_handler.cart.add_item_to_cart"
         class="Sylius\Bundle\ApiBundle\CommandHandler\Cart\AddItemToCartHandler">
    <argument type="service" id="sylius.repository.order" />
    <argument type="service" id="sylius.repository.product_variant" />
    <argument type="service" id="sylius.modifier.order" />
    <argument type="service" id="sylius.factory.order_item" />
    <argument type="service" id="sylius.modifier.order_item_quantity" />
    <tag name="messenger.message_handler" bus="sylius.command_bus" />
</service>
```

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:41-48]()

---

## Cart and Checkout Command Flow

The cart and checkout process is orchestrated through a series of commands that progress an order through its lifecycle. Each command represents a discrete business operation.

### Cart Command Sequence Diagram

```mermaid
sequenceDiagram
    participant Client
    participant CommandBus as sylius.command_bus
    participant PickupHandler as PickupCartHandler
    participant AddItemHandler as AddItemToCartHandler
    participant UpdateHandler as UpdateCartHandler
    participant ChooseShippingHandler as ChooseShippingMethodHandler
    participant ChoosePaymentHandler as ChoosePaymentMethodHandler
    participant CompleteHandler as CompleteOrderHandler
    participant OrderRepo as OrderRepository
    participant StateMachine
    
    Client->>CommandBus: PickupCart(channelCode, localeCode)
    CommandBus->>PickupHandler: handle()
    PickupHandler->>OrderRepo: create new Order
    PickupHandler-->>Client: tokenValue
    
    Client->>CommandBus: AddItemToCart(tokenValue, variantCode, qty)
    CommandBus->>AddItemHandler: handle()
    AddItemHandler->>OrderRepo: find order by token
    AddItemHandler->>AddItemHandler: create OrderItem
    AddItemHandler->>AddItemHandler: process order (pricing, promotions)
    AddItemHandler-->>Client: order updated
    
    Client->>CommandBus: UpdateCart(tokenValue, email, address, coupon)
    CommandBus->>UpdateHandler: handle()
    UpdateHandler->>StateMachine: apply transition
    UpdateHandler->>UpdateHandler: set address, coupon
    UpdateHandler-->>Client: order addressed
    
    Client->>CommandBus: ChooseShippingMethod(tokenValue, shipmentId, methodCode)
    CommandBus->>ChooseShippingHandler: handle()
    ChooseShippingHandler->>StateMachine: apply transition
    ChooseShippingHandler-->>Client: shipping selected
    
    Client->>CommandBus: ChoosePaymentMethod(tokenValue, paymentId, methodCode)
    CommandBus->>ChoosePaymentHandler: handle()
    ChoosePaymentHandler->>StateMachine: apply transition
    ChoosePaymentHandler-->>Client: payment selected
    
    Client->>CommandBus: CompleteOrder(tokenValue, notes)
    CommandBus->>CompleteHandler: handle()
    CompleteHandler->>StateMachine: complete checkout
    CompleteHandler->>CompleteHandler: dispatch OrderCompleted event
    CompleteHandler->>CompleteHandler: send confirmation email
    CompleteHandler-->>Client: order completed
```

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:30-93]()
- [src/Sylius/Behat/Context/Setup/CartContext.php:60-237]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:429-444]()

---

## Core Command Categories

### Cart Management Commands

| Command | Handler | Purpose |
|---------|---------|---------|
| `PickupCart` | `PickupCartHandler` | Creates a new shopping cart with a unique token |
| `AddItemToCart` | `AddItemToCartHandler` | Adds a product variant to the cart |
| `RemoveItemFromCart` | `RemoveItemFromCartHandler` | Removes an item from the cart |
| `ChangeItemQuantityInCart` | `ChangeItemQuantityInCartHandler` | Updates item quantity |
| `BlameCart` | `BlameCartHandler` | Associates anonymous cart with logged-in user |
| `InformAboutCartRecalculation` | `InformAboutCartRecalculationHandler` | Notifies about pricing changes |

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:30-58]()
- [src/Sylius/Behat/Context/Setup/CartContext.php:60-237]()

### Checkout Commands

| Command | Handler | Purpose |
|---------|---------|---------|
| `UpdateCart` | `UpdateCartHandler` | Updates email, addresses, coupon code |
| `ChooseShippingMethod` | `ChooseShippingMethodHandler` | Selects shipping method for shipment |
| `ChoosePaymentMethod` | `ChoosePaymentMethodHandler` | Selects payment method for payment |
| `CompleteOrder` | `CompleteOrderHandler` | Finalizes the order and triggers confirmation |
| `ShipShipment` | `ShipShipmentHandler` | Marks shipment as shipped |

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:60-100]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:379-444]()

### Account Commands

| Command | Handler | Purpose |
|---------|---------|---------|
| `RegisterShopUser` | `RegisterShopUserHandler` | Creates new shop user account |
| `ChangeShopUserPassword` | `ChangeShopUserPasswordHandler` | Updates user password |
| `RequestResetPasswordToken` | `RequestResetPasswordTokenHandler` | Initiates password reset |
| `ResetPassword` | `ResetPasswordHandler` | Completes password reset |
| `VerifyShopUser` | `VerifyShopUserHandler` | Verifies email address |
| `ChangePaymentMethod` | `ChangePaymentMethodHandler` | Changes payment method after order |

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:20-28]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:102-194]()

---

## Command Dispatching in Practice

Commands are plain PHP objects (DTOs) dispatched through the command bus. The command bus handles validation, transaction management, and routing to the appropriate handler.

### Example: Adding Item to Cart

From test context showing command structure:

```php
// Command instantiation with named arguments
$this->commandBus->dispatch(new AddItemToCart(
    orderTokenValue: $tokenValue,
    productVariantCode: $productVariant->getCode(),
    quantity: 1,
));
```
[src/Sylius/Behat/Context/Setup/CartContext.php:144-148]()

### Example: Completing Checkout

From test context showing checkout command:

```php
$this->commandBus->dispatch(new CompleteOrder(
    orderTokenValue: $tokenValue,
    notes: $additionalNotes,
));
```
[src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:429-444]()

The command bus returns a `HandledStamp` containing the handler's return value (if any).

**Sources:**
- [src/Sylius/Behat/Context/Setup/CartContext.php:144-148]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:429-444]()

---

## Command Validation Pipeline

Before commands reach their handlers, they pass through validation middleware that checks business rules and constraints. Validators are registered as constraint validators and automatically invoked.

### Validation Architecture

```mermaid
graph TB
    subgraph "Command Validation Flow"
        Command[Command Object]
        CommandBus[Command Bus]
        ValidationMiddleware[Validation Middleware]
        
        Command --> CommandBus
        CommandBus --> ValidationMiddleware
    end
    
    subgraph "Validators"
        OrderNotEmpty["OrderNotEmptyValidator<br/>Check cart not empty"]
        ItemAvailability["OrderItemAvailabilityValidator<br/>Check stock availability"]
        ShippingEligibility["OrderShippingMethodEligibilityValidator<br/>Check shipping method valid"]
        PaymentEligibility["OrderPaymentMethodEligibilityValidator<br/>Check payment method valid"]
        CheckoutCompletion["CheckoutCompletionValidator<br/>Check order completable"]
        AddressCorrect["CorrectOrderAddressValidator<br/>Check address valid"]
    end
    
    subgraph "Command Handlers"
        Handler[Command Handler]
        HandlerLogic[Business Logic Execution]
    end
    
    ValidationMiddleware --> OrderNotEmpty
    ValidationMiddleware --> ItemAvailability
    ValidationMiddleware --> ShippingEligibility
    ValidationMiddleware --> PaymentEligibility
    ValidationMiddleware --> CheckoutCompletion
    ValidationMiddleware --> AddressCorrect
    
    OrderNotEmpty -->|valid| Handler
    ItemAvailability -->|valid| Handler
    ShippingEligibility -->|valid| Handler
    PaymentEligibility -->|valid| Handler
    CheckoutCompletion -->|valid| Handler
    AddressCorrect -->|valid| Handler
    
    Handler --> HandlerLogic
    
    OrderNotEmpty -->|invalid| ValidationError[Validation Exception]
    ItemAvailability -->|invalid| ValidationError
    ShippingEligibility -->|invalid| ValidationError
    PaymentEligibility -->|invalid| ValidationError
    CheckoutCompletion -->|invalid| ValidationError
    AddressCorrect -->|invalid| ValidationError
```

### Key Validators for Commands

| Validator | Applies To | Validation Logic |
|-----------|------------|------------------|
| `OrderNotEmptyValidator` | `CompleteOrder` | Ensures cart has items before completion |
| `OrderItemAvailabilityValidator` | `AddItemToCart`, `ChangeItemQuantityInCart` | Checks product variant stock |
| `OrderShippingMethodEligibilityValidator` | `CompleteOrder` | Validates shipping method for order |
| `OrderPaymentMethodEligibilityValidator` | `CompleteOrder` | Validates payment method for order |
| `ChosenShippingMethodEligibilityValidator` | `ChooseShippingMethod` | Validates shipping method selection |
| `ChosenPaymentMethodEligibilityValidator` | `ChoosePaymentMethod` | Validates payment method selection |
| `CheckoutCompletionValidator` | `CompleteOrder` | Validates all checkout steps completed |
| `CorrectOrderAddressValidator` | `UpdateCart` | Validates address country exists |
| `AddingEligibleProductVariantToCartValidator` | `AddItemToCart` | Validates variant eligible for cart |

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:27-243]()
- [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml:1-54]()

---

## Handler Implementation Pattern

Command handlers follow a consistent implementation pattern with dependency injection, business logic execution, and optional event dispatching.

### Handler Structure Diagram

```mermaid
graph LR
    subgraph "Handler Class Structure"
        Constructor["__construct()<br/>Inject Dependencies"]
        InvokeMethod["__invoke(Command)<br/>Main Handler Method"]
        BusinessLogic["Business Logic<br/>Repository Operations<br/>State Transitions<br/>Domain Logic"]
        EventDispatch["Event Dispatching<br/>sylius.event_bus"]
        
        Constructor --> InvokeMethod
        InvokeMethod --> BusinessLogic
        BusinessLogic --> EventDispatch
    end
    
    subgraph "Dependencies"
        Repositories["Repositories<br/>OrderRepository<br/>ProductVariantRepository<br/>ShippingMethodRepository"]
        Factories["Factories<br/>OrderFactory<br/>OrderItemFactory"]
        Managers["Managers<br/>EntityManager"]
        Services["Services<br/>OrderProcessor<br/>OrderModifier<br/>StateMachine"]
        
        Repositories --> Constructor
        Factories --> Constructor
        Managers --> Constructor
        Services --> Constructor
    end
```

### Example: AddItemToCartHandler Dependencies

The handler requires multiple dependencies to execute its business logic:

- `sylius.repository.order` - Fetch order by token
- `sylius.repository.product_variant` - Fetch product variant by code
- `sylius.modifier.order` - Add item to order
- `sylius.factory.order_item` - Create new order item
- `sylius.modifier.order_item_quantity` - Set item quantity

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:41-48]()

### Example: CompleteOrderHandler Responsibilities

The `CompleteOrderHandler` demonstrates integration with multiple systems:

- `sylius.repository.order` - Fetch order
- `sylius_abstraction.state_machine` - Transition order state
- `sylius.command_bus` - Dispatch follow-up commands
- `sylius.event_bus` - Dispatch domain events
- `sylius.checker.order.promotions_integrity` - Validate promotions still valid

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:86-93]()

---

## Transaction Management

The command bus integrates with Doctrine's transaction management through middleware. Each command executes within a database transaction, ensuring atomicity.

### Transaction Behavior

```mermaid
graph TB
    CommandReceived[Command Received]
    BeginTrans[Begin Transaction]
    Validate[Validate Command]
    ExecuteHandler[Execute Handler]
    CommitTrans[Commit Transaction]
    RollbackTrans[Rollback Transaction]
    Success[Success Response]
    Error[Error Response]
    
    CommandReceived --> BeginTrans
    BeginTrans --> Validate
    
    Validate -->|Valid| ExecuteHandler
    Validate -->|Invalid| RollbackTrans
    
    ExecuteHandler -->|Success| CommitTrans
    ExecuteHandler -->|Exception| RollbackTrans
    
    CommitTrans --> Success
    RollbackTrans --> Error
```

### Implications

- **Atomicity**: All database changes within a handler execute or none do
- **Consistency**: Failed commands don't leave partial state
- **Isolation**: Commands don't see uncommitted changes from other commands
- **Durability**: Committed commands persist to database

Handlers should not manually manage transactions as the middleware handles this automatically.

**Sources:**
- Inferred from Symfony Messenger integration patterns

---

## Async vs Sync Command Processing

While most API commands execute synchronously, some handlers dispatch follow-up commands that may be processed asynchronously via Symfony Messenger transports.

### Command Processing Strategy

| Command Type | Processing | Transport |
|--------------|-----------|-----------|
| Cart Operations | Synchronous | N/A |
| Checkout Operations | Synchronous | N/A |
| Order Confirmation Email | Synchronous | N/A |
| Account Operations | Synchronous | N/A |
| Catalog Promotion Processing | Asynchronous | `main` or `catalog_promotion_removal` |
| Email Sending | Synchronous (immediate dispatch) | N/A |

Note: The command handlers themselves execute synchronously. Async processing occurs when handlers dispatch messages to queues for background processing (e.g., catalog promotion calculations). See [Async Processing with Messenger](#2.4) for details on async message handling.

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:1-228]()

---

## Command-to-Handler Mapping

The following table maps all command handlers in the system:

### Complete Handler Registry

| Handler ID | Class | Domain |
|------------|-------|--------|
| `sylius_api.command_handler.account.register_shop_user` | `RegisterShopUserHandler` | Account |
| `sylius_api.command_handler.cart.pickup_cart` | `PickupCartHandler` | Cart |
| `sylius_api.command_handler.cart.add_item_to_cart` | `AddItemToCartHandler` | Cart |
| `sylius_api.command_handler.cart.remove_item_from_cart` | `RemoveItemFromCartHandler` | Cart |
| `sylius_api.command_handler.cart.inform_about_cart_recalculation` | `InformAboutCartRecalculationHandler` | Cart |
| `sylius_api.command_handler.checkout.update_cart` | `UpdateCartHandler` | Checkout |
| `sylius_api.command_handler.checkout.choose_shipping_method` | `ChooseShippingMethodHandler` | Checkout |
| `sylius_api.command_handler.checkout.choose_payment_method` | `ChoosePaymentMethodHandler` | Checkout |
| `sylius_api.command_handler.checkout.complete_order` | `CompleteOrderHandler` | Checkout |
| `sylius_api.command_handler.checkout.ship_shipment` | `ShipShipmentHandler` | Checkout |
| `sylius_api.command_handler.account.change_payment_method` | `ChangePaymentMethodHandler` | Account |
| `sylius_api.command_handler.cart.change_item_quantity_in_cart` | `ChangeItemQuantityInCartHandler` | Cart |
| `sylius_api.command_handler.catalog.add_product_review` | `AddProductReviewHandler` | Catalog |
| `sylius_api.command_handler.cart.blame_cart` | `BlameCartHandler` | Cart |
| `sylius_api.command_handler.account.change_shop_user_password` | `ChangeShopUserPasswordHandler` | Account |
| `sylius_api.command_handler.account.request_reset_password_token` | `RequestResetPasswordTokenHandler` | Account |
| `sylius_api.command_handler.account.request_shop_user_verification` | `RequestShopUserVerificationHandler` | Account |
| `sylius_api.command_handler.account.reset_password` | `ResetPasswordHandler` | Account |
| `sylius_api.command_handler.account.send_account_registration_email` | `SendAccountRegistrationEmailHandler` | Account |
| `sylius_api.command_handler.account.send_shop_user_verification_email` | `SendShopUserVerificationEmailHandler` | Account |
| `sylius_api.command_handler.checkout.send_order_confirmation` | `SendOrderConfirmationHandler` | Checkout |
| `sylius_api.command_handler.account.send_reset_password_email` | `SendResetPasswordEmailHandler` | Account |
| `sylius_api.command_handler.checkout.send_shipment_confirmation_email` | `SendShipmentConfirmationEmailHandler` | Checkout |
| `sylius_api.command_handler.account.verify_shop_user` | `VerifyShopUserHandler` | Account |
| `sylius_api.command_handler.send_contract_request` | `SendContactRequestHandler` | Contact |
| `sylius_api.command_handler.promotion.generate_promotion_coupon` | `GeneratePromotionCouponHandler` | Promotion |
| `sylius_api.command_handler.customer.remove_shop_user` | `RemoveShopUserHandler` | Customer |
| `sylius_api.command_handler.payment.add_payment_request` | `AddPaymentRequestHandler` | Payment |
| `sylius_api.command_handler.payment.update_payment_request` | `UpdatePaymentRequestHandler` | Payment |

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:19-227]()

---

## Integration with State Machine

Command handlers frequently interact with the state machine abstraction to transition orders, payments, and shipments through their lifecycles. The state machine ensures valid state transitions and prevents invalid operations.

### State Machine Integration Points

```mermaid
graph TB
    subgraph "Checkout Command Handlers"
        UpdateCartHandler[UpdateCartHandler]
        ChooseShippingHandler[ChooseShippingMethodHandler]
        ChoosePaymentHandler[ChoosePaymentMethodHandler]
        CompleteOrderHandler[CompleteOrderHandler]
    end
    
    subgraph "State Machine Abstraction"
        StateMachine["sylius_abstraction.state_machine"]
    end
    
    subgraph "Order State Transitions"
        StateCart["STATE_CART"]
        StateAddressed["STATE_ADDRESSED"]
        StateShippingSelected["STATE_SHIPPING_SELECTED"]
        StatePaymentSelected["STATE_PAYMENT_SELECTED"]
        StateCompleted["STATE_COMPLETED"]
        
        StateCart -->|address| StateAddressed
        StateAddressed -->|select_shipping| StateShippingSelected
        StateShippingSelected -->|select_payment| StatePaymentSelected
        StatePaymentSelected -->|complete| StateCompleted
    end
    
    UpdateCartHandler -->|apply transition| StateMachine
    ChooseShippingHandler -->|apply transition| StateMachine
    ChoosePaymentHandler -->|apply transition| StateMachine
    CompleteOrderHandler -->|apply transition| StateMachine
    
    StateMachine --> StateCart
    StateMachine --> StateAddressed
    StateMachine --> StateShippingSelected
    StateMachine --> StatePaymentSelected
    StateMachine --> StateCompleted
```

Handlers receive `sylius_abstraction.state_machine` as a constructor dependency and invoke it to transition entities. The state machine validates transitions are valid and executes associated callbacks.

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:68-93]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:50-54]()

---

## Error Handling and Validation Messages

When commands fail validation, the system returns structured error responses with localized messages. Validation messages are defined in translation files.

### Common Validation Errors

| Error Key | Message | Triggered By |
|-----------|---------|-------------|
| `sylius.order.not_empty` | "An empty order cannot be processed." | Empty cart at completion |
| `sylius.product_variant.not_sufficient` | "The product variant with %code% code does not have sufficient stock." | Out of stock item |
| `sylius.shipping_method.not_available` | "The shipping method %name% is not available for this order." | Invalid shipping method |
| `sylius.payment_method.not_available` | "The payment method %name% is not available for this order." | Invalid payment method |
| `sylius.shipping_method.shipping_address_not_found` | "Order should be addressed first." | Missing address |
| `sylius.address.without_country` | "The address without country cannot exist" | Missing country code |
| `sylius.country.not_exist` | "The country %countryCode% does not exist." | Invalid country |

Test contexts verify these error messages are returned:

```php
Assert::true($this->responseChecker->isViolationWithMessageInResponse(
    $this->client->getLastResponse(),
    'Order should be addressed first.',
));
```
[src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:518-524]()

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml:1-54]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:518-524]()

---

## Testing Command Handlers

Behat test contexts demonstrate command usage patterns. Tests dispatch commands directly through the command bus and assert on outcomes.

### Test Context Pattern

Test setup contexts use the command bus to prepare application state:

```php
public function pickupCart(?string $tokenValue = 'cart'): string
{
    $tokenValue = $tokenValue ?? $this->generator->generateUriSafeString(10);
    
    $envelope = $this->commandBus->dispatch(new PickupCart(
        channelCode: $this->sharedStorage->get('channel')->getCode(),
        localeCode: null,
    ));
    
    $tokenValue = $envelope->last(HandledStamp::class)->getResult();
    $this->sharedStorage->set('cart_token', $tokenValue);
    
    return $tokenValue;
}
```
[src/Sylius/Behat/Context/Setup/CartContext.php:226-237]()

Test assertion contexts verify command side effects by checking the API responses or database state.

**Sources:**
- [src/Sylius/Behat/Context/Setup/CartContext.php:226-237]()
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php:238-242]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:79-307]()

---

# Page: API Resources and Serialization

# API Resources and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/admin/user/managing_users/changing_shop_user_password.feature](features/admin/user/managing_users/changing_shop_user_password.feature)
- [src/Sylius/Behat/Client/ApiClientInterface.php](src/Sylius/Behat/Client/ApiClientInterface.php)
- [src/Sylius/Behat/Client/ApiPlatformClient.php](src/Sylius/Behat/Client/ApiPlatformClient.php)
- [src/Sylius/Behat/Client/Request.php](src/Sylius/Behat/Client/Request.php)
- [src/Sylius/Behat/Client/RequestInterface.php](src/Sylius/Behat/Client/RequestInterface.php)
- [src/Sylius/Behat/Client/ResponseChecker.php](src/Sylius/Behat/Client/ResponseChecker.php)
- [src/Sylius/Behat/Client/ResponseCheckerInterface.php](src/Sylius/Behat/Client/ResponseCheckerInterface.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingCurrenciesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingCurrenciesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingCustomerGroupsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingCustomerGroupsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingExchangeRatesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingExchangeRatesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingPaymentsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingPaymentsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductImagesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductImagesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductOptionsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductOptionsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductReviewsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductReviewsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShipmentsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShipmentsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShippingCategoriesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShippingCategoriesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShippingMethodsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShippingMethodsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingTaxCategoriesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingTaxCategoriesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingTaxonImagesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingTaxonImagesContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php](src/Sylius/Behat/Context/Api/Shop/CartContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ChannelContext.php](src/Sylius/Behat/Context/Api/Shop/ChannelContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php](src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CurrencyContext.php](src/Sylius/Behat/Context/Api/Shop/CurrencyContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CustomerContext.php](src/Sylius/Behat/Context/Api/Shop/CustomerContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ExchangeRateContext.php](src/Sylius/Behat/Context/Api/Shop/ExchangeRateContext.php)
- [src/Sylius/Behat/Context/Api/Shop/HomepageContext.php](src/Sylius/Behat/Context/Api/Shop/HomepageContext.php)
- [src/Sylius/Behat/Context/Api/Shop/OrderContext.php](src/Sylius/Behat/Context/Api/Shop/OrderContext.php)
- [src/Sylius/Behat/Context/Api/Shop/OrderItemContext.php](src/Sylius/Behat/Context/Api/Shop/OrderItemContext.php)
- [src/Sylius/Behat/Context/Api/Shop/PaymentContext.php](src/Sylius/Behat/Context/Api/Shop/PaymentContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ProductContext.php](src/Sylius/Behat/Context/Api/Shop/ProductContext.php)
- [src/Sylius/Behat/Context/Api/Shop/RegistrationContext.php](src/Sylius/Behat/Context/Api/Shop/RegistrationContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ShipmentContext.php](src/Sylius/Behat/Context/Api/Shop/ShipmentContext.php)
- [src/Sylius/Behat/Context/Setup/CartContext.php](src/Sylius/Behat/Context/Setup/CartContext.php)
- [src/Sylius/Bundle/ApiBundle/OpenApi/Documentation/AdministratorDocumentationModifier.php](src/Sylius/Bundle/ApiBundle/OpenApi/Documentation/AdministratorDocumentationModifier.php)
- [src/Sylius/Bundle/ApiBundle/OpenApi/Documentation/CustomerDocumentationModifier.php](src/Sylius/Bundle/ApiBundle/OpenApi/Documentation/CustomerDocumentationModifier.php)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/Taxon.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/Taxon.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/TaxonTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/TaxonTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/resources/admin/Customer.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/resources/admin/Customer.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ChannelPricing.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ChannelPricing.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/Account/ChangePasswordShopUser.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/Account/ChangePasswordShopUser.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/Account/RegisterShopUser.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/Account/RegisterShopUser.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/AddProductReview.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/AddProductReview.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Currency.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Currency.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Customer.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Customer.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/CustomerGroup.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/CustomerGroup.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ExchangeRate.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ExchangeRate.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Locale.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Locale.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Payment.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Payment.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PaymentMethod.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PaymentMethod.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductReview.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductReview.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariantTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariantTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Shipment.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Shipment.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethod.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethod.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethodTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethodTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShopUser.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShopUser.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Taxon.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Taxon.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonImage.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonImage.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/validation/Customer.xml](src/Sylius/Bundle/ApiBundle/Resources/config/validation/Customer.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml](src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml)
- [src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Customer/PersistProcessor.php](src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Customer/PersistProcessor.php)
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibility.php](src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibility.php)
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibilityValidator.php](src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibilityValidator.php)
- [templates/bundles/ApiPlatformBundle/SwaggerUi/index.html.twig](templates/bundles/ApiPlatformBundle/SwaggerUi/index.html.twig)
- [tests/Api/Admin/ExchangeRatesTest.php](tests/Api/Admin/ExchangeRatesTest.php)
- [tests/Api/Admin/ProductVariantsTest.php](tests/Api/Admin/ProductVariantsTest.php)
- [tests/Api/Admin/TaxonImagesTest.php](tests/Api/Admin/TaxonImagesTest.php)
- [tests/Api/Admin/TaxonsTest.php](tests/Api/Admin/TaxonsTest.php)
- [tests/Api/DataFixtures/ORM/exchange_rate.yaml](tests/Api/DataFixtures/ORM/exchange_rate.yaml)
- [tests/Api/DataFixtures/ORM/locale.yaml](tests/Api/DataFixtures/ORM/locale.yaml)
- [tests/Api/DataFixtures/ORM/product/product_review.yaml](tests/Api/DataFixtures/ORM/product/product_review.yaml)
- [tests/Api/DataFixtures/ORM/taxonomy.yaml](tests/Api/DataFixtures/ORM/taxonomy.yaml)
- [tests/Api/Responses/admin/taxon/post_taxon_response.json](tests/Api/Responses/admin/taxon/post_taxon_response.json)
- [tests/Api/Responses/admin/taxon/put_taxon_response.json](tests/Api/Responses/admin/taxon/put_taxon_response.json)

</details>



## Purpose and Scope

This page documents how Sylius exposes domain entities as REST API resources through serialization configuration and custom transformation logic. It covers the serialization group system, custom normalizers/denormalizers, and how different API contexts (admin vs shop) control data visibility.

For API Platform integration and resource definitions, see [API Platform Integration](#3.1). For command handlers that process API operations, see [Command Handlers and CQRS](#3.2). For API-specific validation, see [API Validators and Constraints](#3.4).

---

## Serialization Groups and Context System

### Group Naming Convention

Sylius uses a hierarchical naming pattern for serialization groups:

```
sylius:{section}:{resource}:{operation}
```

**Components:**
- `section`: `admin` or `shop` (determines access level)
- `resource`: entity name in lowercase (e.g., `order`, `product`, `product_variant`)
- `operation`: REST operation (`index`, `show`, `create`, `update`)

**Examples:**
- `sylius:admin:order:show` - Admin viewing a single order
- `sylius:shop:product:index` - Shop listing products
- `sylius:shop:cart:show` - Shop viewing cart details

### Context-Based Attribute Exposure

Different serialization groups control which entity attributes are exposed in API responses. The same entity can have drastically different representations based on context.

**Diagram: Serialization Group Context Decision Flow**

```mermaid
graph TB
    Request["API Request<br/>/api/v2/{section}/{resource}"]
    
    SectionCheck{Section?}
    Request --> SectionCheck
    
    Admin["Admin Context<br/>sylius:admin:*"]
    Shop["Shop Context<br/>sylius:shop:*"]
    
    SectionCheck -->|/admin/*| Admin
    SectionCheck -->|/shop/*| Shop
    
    OperationCheck{Operation?}
    Admin --> OperationCheck
    Shop --> OperationCheck
    
    Index["index operation<br/>sylius:{section}:{resource}:index"]
    Show["show operation<br/>sylius:{section}:{resource}:show"]
    Create["create operation<br/>sylius:{section}:{resource}:create"]
    Update["update operation<br/>sylius:{section}:{resource}:update"]
    
    OperationCheck -->|GET collection| Index
    OperationCheck -->|GET item| Show
    OperationCheck -->|POST| Create
    OperationCheck -->|PUT/PATCH| Update
    
    Serializer["Symfony Serializer<br/>with group context"]
    
    Index --> Serializer
    Show --> Serializer
    Create --> Serializer
    Update --> Serializer
    
    Entity["Entity with<br/>serialization metadata"]
    Serializer --> Entity
    
    FilterAttributes["Filter attributes<br/>by active groups"]
    Entity --> FilterAttributes
    
    JSONResponse["JSON Response<br/>with filtered data"]
    FilterAttributes --> JSONResponse
```

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml:1-228]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml:1-127]()

---

## Serialization Configuration Files

### XML-Based Metadata

Sylius defines serialization metadata in XML files located at [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/]().

**Order Entity Serialization Example:**

From [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml:18-135]():

```xml
<class name="Sylius\Component\Core\Model\Order">
    <attribute name="id">
        <group>sylius:admin:order:index</group>
        <group>sylius:admin:order:show</group>
    </attribute>
    
    <attribute name="number">
        <group>sylius:admin:order:index</group>
        <group>sylius:admin:order:show</group>
        <group>sylius:shop:cart:show</group>
        <group>sylius:shop:order:account:show</group>
    </attribute>
    
    <attribute name="items">
        <group>sylius:admin:order:index</group>
        <group>sylius:admin:order:show</group>
        <group>sylius:shop:cart:show</group>
        <group>sylius:shop:order:account:show</group>
    </attribute>
</class>
```

### Attribute Visibility by Context

| Attribute | Admin Index | Admin Show | Shop Cart | Shop Order |
|-----------|------------|------------|-----------|------------|
| `id` | ✓ | ✓ | ✗ | ✗ |
| `number` | ✓ | ✓ | ✓ | ✓ |
| `currencyCode` | ✓ | ✓ | ✓ | ✗ |
| `customer` | ✓ | ✓ | ✓ | ✗ |
| `notes` | ✓ | ✓ | ✗ | ✗ |
| `tokenValue` | ✓ | ✓ | ✓ | ✓ |

**ProductVariant Serialization Example:**

From [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml:19-127]():

- `code`: Exposed in all contexts (admin & shop, index & show)
- `translations`: Admin-only (create, update operations)
- `channelPricings`: Admin-only (full CRUD)
- `name`: Shop-only (computed from translations)
- `price`, `originalPrice`, `inStock`: Shop contexts via custom normalizer

**Address Serialization Example:**

From [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml:18-157]():

Address fields are exposed in:
- Admin order management: `sylius:admin:order:index`, `sylius:admin:order:show`
- Shop checkout: `sylius:shop:cart:update`, `sylius:shop:cart:show`
- Customer address book: `sylius:shop:address:index`, `sylius:shop:address:show`

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml:1-228]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml:1-127]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml:1-157]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml:1-113]()

---

## Custom Normalizers and Denormalizers

### Normalizer Service Definitions

Custom normalizers augment or modify serialization behavior. Configured in [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:1-180]().

**Diagram: Normalizer/Denormalizer Pipeline**

```mermaid
graph LR
    subgraph "Denormalization (Input)"
        APIRequest["API Request<br/>JSON payload"]
        
        CommandDenormalizer["CommandArgumentsDenormalizer<br/>priority: 128"]
        APIRequest --> CommandDenormalizer
        
        AddressDenormalizer["AddressDenormalizer<br/>priority: 64"]
        CommandDenormalizer --> AddressDenormalizer
        
        TranslatableDenormalizer["TranslatableDenormalizer<br/>priority: 64"]
        AddressDenormalizer --> TranslatableDenormalizer
        
        ProductDenormalizer["ProductDenormalizer<br/>priority: 64"]
        TranslatableDenormalizer --> ProductDenormalizer
        
        ZoneDenormalizer["ZoneDenormalizer<br/>priority: 64"]
        ProductDenormalizer --> ZoneDenormalizer
        
        Entity["Domain Entity<br/>fully populated"]
        ZoneDenormalizer --> Entity
    end
    
    subgraph "Normalization (Output)"
        EntityOut["Domain Entity<br/>from repository"]
        
        ProductNormalizer["ProductNormalizer<br/>priority: 64"]
        EntityOut --> ProductNormalizer
        
        ProductVariantNormalizer["ProductVariantNormalizer<br/>priority: 64"]
        ProductNormalizer --> ProductVariantNormalizer
        
        ShippingMethodNormalizer["ShippingMethodNormalizer<br/>priority: 64"]
        ProductVariantNormalizer --> ShippingMethodNormalizer
        
        ImageNormalizer["ImageNormalizer<br/>priority: 64"]
        ShippingMethodNormalizer --> ImageNormalizer
        
        CommandNormalizer["CommandNormalizer<br/>priority: 64"]
        ImageNormalizer --> CommandNormalizer
        
        JSONResponse["JSON Response"]
        CommandNormalizer --> JSONResponse
    end
```

### Key Normalizers

**1. ProductNormalizer**

From [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:39-53]():

```xml
<service id="sylius_api.normalizer.product" 
         class="Sylius\Bundle\ApiBundle\Serializer\Normalizer\ProductNormalizer">
    <argument type="service" id="sylius.resolver.product_variant" />
    <argument type="service" id="api_platform.symfony.iri_converter" />
    <argument type="service" id="sylius.section_resolver.uri_based" />
    <argument type="collection">
        <argument>sylius:shop:product:index</argument>
        <argument>sylius:shop:product:show</argument>
    </argument>
    <argument type="service" id="serializer.normalizer.object" />
    <argument type="collection">
        <argument>sylius:shop:product:index:default_variant</argument>
        <argument>sylius:shop:product:show:default_variant</argument>
    </argument>
    <tag name="serializer.normalizer" priority="64" />
</service>
```

**Purpose:** Adds `defaultVariantData` field to shop product responses containing price and availability information from the default variant.

**2. ProductVariantNormalizer**

From [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:87-99]():

```xml
<service id="sylius_api.normalizer.product_variant" 
         class="Sylius\Bundle\ApiBundle\Serializer\Normalizer\ProductVariantNormalizer">
    <argument type="service" id="sylius.calculator.product_variant_price" />
    <argument type="service" id="sylius.checker.inventory.availability" />
    <argument type="service" id="sylius.section_resolver.uri_based" />
    <argument type="service" id="api_platform.symfony.iri_converter" />
    <argument type="collection">
        <argument>sylius:shop:product_variant:index</argument>
        <argument>sylius:shop:product_variant:show</argument>
        <argument>sylius:shop:product:index</argument>
        <argument>sylius:shop:product:show</argument>
    </argument>
    <tag name="serializer.normalizer" priority="64" />
</service>
```

**Purpose:** Computes `price`, `originalPrice`, and `inStock` fields dynamically based on channel context and inventory availability.

**3. ImageNormalizer**

From [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:75-80]():

```xml
<service id="sylius_api.normalizer.image" 
         class="Sylius\Bundle\ApiBundle\Serializer\Normalizer\ImageNormalizer">
    <argument type="service" id="liip_imagine.cache.manager" />
    <argument type="service" id="request_stack" />
    <argument type="string">%sylius_api.default_image_filter%</argument>
    <tag name="serializer.normalizer" priority="64" />
</service>
```

**Purpose:** Transforms image paths into full URLs using Liip Imagine for on-demand image filtering/resizing.

**4. ShippingMethodNormalizer**

From [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:101-111]():

```xml
<service id="sylius_api.normalizer.shipping_method" 
         class="Sylius\Bundle\ApiBundle\Serializer\Normalizer\ShippingMethodNormalizer">
    <argument type="service" id="sylius.section_resolver.uri_based" />
    <argument type="service" id="sylius.repository.order" />
    <argument type="service" id="sylius.repository.shipment" />
    <argument type="service" id="sylius.registry.shipping_calculator" />
    <argument type="service" id="Symfony\Component\HttpFoundation\RequestStack" />
    <argument type="collection">
        <argument>sylius:shop:shipping_method:index</argument>
    </argument>
    <tag name="serializer.normalizer" priority="64" />
</service>
```

**Purpose:** Calculates shipping cost dynamically based on current order/shipment context when listing available shipping methods.

### Key Denormalizers

**1. CommandArgumentsDenormalizer**

From [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:27-31]():

**Purpose:** Converts IRI strings (e.g., `/api/v2/admin/products/MUG_BLUE`) to entity identifiers for command properties, enabling command handlers to work with scalar IDs.

**2. AddressDenormalizer**

From [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:20-25]():

**Purpose:** Ensures address denormalization respects the configured address model interface, preventing type mismatches.

**3. TranslatableDenormalizer**

From [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:127-130]():

**Purpose:** Handles translation arrays in API requests, automatically associating translations with correct locale codes.

**4. ChannelDenormalizer**

From [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:145-149]():

**Purpose:** Initializes embedded `ChannelPriceHistoryConfig` and `ShopBillingData` objects when creating/updating channels.

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:1-180]()

---

## Resource Transformation Flow

**Diagram: Complete API Resource Serialization Flow**

```mermaid
graph TB
    subgraph "API Request"
        HTTPRequest["HTTP Request<br/>GET /api/v2/shop/products/MUG_BLUE"]
        APIController["API Platform<br/>Resource Controller"]
        HTTPRequest --> APIController
    end
    
    subgraph "Resource Resolution"
        ResourceMetadata["API Resource Metadata<br/>ApiResource attribute"]
        Provider["State Provider<br/>Doctrine ORM"]
        
        APIController --> ResourceMetadata
        ResourceMetadata --> Provider
        
        Repository["OrderRepository<br/>ProductRepository<br/>etc."]
        Provider --> Repository
        
        Entity["Domain Entity<br/>Product, Order, etc."]
        Repository --> Entity
    end
    
    subgraph "Serialization Process"
        SerializerEntry["Symfony Serializer<br/>normalize()"]
        Entity --> SerializerEntry
        
        GroupContext["Serialization Context<br/>groups: [sylius:shop:product:show]"]
        SerializerEntry --> GroupContext
        
        NormalizerChain["Normalizer Chain<br/>priority order"]
        GroupContext --> NormalizerChain
        
        CustomNormalizers["Custom Normalizers<br/>ProductNormalizer<br/>ProductVariantNormalizer<br/>ImageNormalizer"]
        ObjectNormalizer["Object Normalizer<br/>base serialization"]
        
        NormalizerChain --> CustomNormalizers
        CustomNormalizers --> ObjectNormalizer
        
        SerializationMetadata["Serialization Metadata<br/>XML configuration"]
        ObjectNormalizer --> SerializationMetadata
        
        AttributeFilter["Filter Attributes<br/>by active groups"]
        SerializationMetadata --> AttributeFilter
        
        NormalizedData["Normalized Array<br/>with computed fields"]
        AttributeFilter --> NormalizedData
    end
    
    subgraph "Response Generation"
        JSONEncoder["JSON Encoder"]
        NormalizedData --> JSONEncoder
        
        HTTPResponse["HTTP Response<br/>200 OK<br/>Content-Type: application/ld+json"]
        JSONEncoder --> HTTPResponse
    end
```

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:1-180]()
- [src/Sylius/Behat/Context/Api/Shop/ProductContext.php:56-68]()

---

## Common Serialization Patterns

### Product with Variants Pattern

When a shop customer views a product, the response includes:
1. Base product information (name, description, slug)
2. `defaultVariantData` object with pricing from the default variant
3. List of variant IRIs for selection

**Example from ProductNormalizer:**

The normalizer adds a `defaultVariantData` nested object containing:
- `price`: Current selling price in channel currency
- `originalPrice`: Price before catalog promotions
- `inStock`: Boolean availability status

This allows the shop frontend to display pricing without fetching the variant separately.

**Test Context Usage:**

From [src/Sylius/Behat/Context/Api/Shop/ProductContext.php:286-294]():

```php
public function iShouldSeeTheProductPrice(int $price): void
{
    /** @var ProductVariantInterface $checkedVariant */
    $checkedVariant = $this->sharedStorage->get('product_variant');
    $variant = $this->fetchItemByIri($this->iriConverter->getIriFromResource($checkedVariant));

    Assert::same($variant['price'], $price);
    Assert::same($variant['code'], $checkedVariant->getCode());
}
```

### Order with Items Pattern

Order serialization includes deeply nested structures:

**Order → OrderItems → ProductVariant → Product**

From [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml:18-96]():

OrderItem exposes:
- `id`: Order item identifier
- `variant`: IRI to product variant
- `quantity`: Quantity ordered
- `unitPrice`: Price per unit
- `originalUnitPrice`: Price before promotions
- `discountedUnitPrice`: Shop-only computed field
- `total`: Line item total
- `subtotal`: Subtotal before adjustments

**Test Context Usage:**

From [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:448-462]():

```php
public function iShouldSeeWithQuantityInMyCart(string $productName, int $quantity): void
{
    $response = $this->shopClient->getLastResponse();
    
    foreach ($this->responseChecker->getValue($response, 'items') as $item) {
        if ($item['productName'] === $productName) {
            Assert::same($item['quantity'], $quantity);
            return;
        }
    }
    
    throw new \InvalidArgumentException(sprintf('Product %s not found', $productName));
}
```

### Address Handling Pattern

Addresses appear in multiple contexts:
1. **Checkout**: `billingAddress` and `shippingAddress` on Order
2. **Customer Address Book**: Standalone Address resources
3. **Admin Order Management**: Full address details

From [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml:25-102]():

Common fields across contexts:
- `firstName`, `lastName`
- `street`, `city`, `postcode`
- `countryCode`
- `provinceCode` / `provinceName`

Admin-only fields:
- `id`: Database identifier

The `AddressDenormalizer` ensures type safety when deserializing address data.

From [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:20-25]():

```xml
<service id="sylius_api.denormalizer.address" 
         class="Sylius\Bundle\ApiBundle\Serializer\Denormalizer\AddressDenormalizer">
    <argument type="service" id="serializer.normalizer.object" />
    <argument type="string">%sylius.model.address.class%</argument>
    <argument type="string">%sylius.model.address.interface%</argument>
    <tag name="serializer.normalizer" priority="64" />
</service>
```

### Image Transformation Pattern

Product and product variant images use the `ImageNormalizer` to generate filtered image URLs via Liip Imagine.

From [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:75-80]():

The normalizer:
1. Receives raw image path from entity
2. Uses `liip_imagine.cache.manager` to generate filtered URL
3. Applies default filter (typically `sylius_shop_product_thumbnail`)
4. Returns full URL accessible by frontend

**Test Context Validation:**

From [src/Sylius/Behat/Context/Api/Shop/ProductContext.php:476-481]():

```php
public function theImageShouldBeOfType(string $type): void
{
    $images = $this->responseChecker->getValue($this->client->getLastResponse(), 'images');
    Assert::same($images[0]['type'], $type);
}
```

### Shipping Method with Calculated Costs

When listing available shipping methods, the `ShippingMethodNormalizer` computes costs based on the current order.

From [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:101-111]():

The normalizer:
1. Retrieves order/shipment from request context
2. Uses `sylius.registry.shipping_calculator` to compute cost
3. Adds calculated `price` field to response
4. Respects calculator configuration (flat rate, per-unit weight, etc.)

**Test Context Usage:**

From [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:789-793]():

```php
public function iShouldSeeShippingMethodWithFee(ShippingMethodInterface $shippingMethod, int $fee): void
{
    Assert::true($this->hasShippingMethodWithFee($shippingMethod, $fee));
}
```

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml:1-228]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml:1-113]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml:1-157]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml:1-127]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:39-111]()
- [src/Sylius/Behat/Context/Api/Shop/ProductContext.php:286-294]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:448-462]()

---

## Serialization Groups by Entity

**Table: Common Entities and Their Serialization Contexts**

| Entity | Admin Index | Admin Show | Shop Index | Shop Show | Cart/Checkout |
|--------|------------|------------|------------|-----------|---------------|
| **Order** | `sylius:admin:order:index` | `sylius:admin:order:show` | `sylius:shop:order:index` | `sylius:shop:order:account:show` | `sylius:shop:cart:show` |
| **Product** | `sylius:admin:product:index` | `sylius:admin:product:show` | `sylius:shop:product:index` | `sylius:shop:product:show` | - |
| **ProductVariant** | `sylius:admin:product_variant:index` | `sylius:admin:product_variant:show` | `sylius:shop:product_variant:index` | `sylius:shop:product_variant:show` | - |
| **OrderItem** | `sylius:admin:order:index`* | `sylius:admin:order:show`* | - | `sylius:shop:order:account:show`* | `sylius:shop:cart:show`* |
| **Address** | `sylius:admin:address:index` | `sylius:admin:address:show` | `sylius:shop:address:index` | `sylius:shop:address:show` | `sylius:shop:cart:show`** |
| **ShippingMethod** | `sylius:admin:shipping_method:index` | `sylius:admin:shipping_method:show` | `sylius:shop:shipping_method:index` | `sylius:shop:shipping_method:show` | - |
| **PaymentMethod** | `sylius:admin:payment_method:index` | `sylius:admin:payment_method:show` | `sylius:shop:payment_method:index` | `sylius:shop:payment_method:show` | - |
| **Shipment** | `sylius:admin:shipment:index` | `sylius:admin:shipment:show` | - | `sylius:shop:order:account:show`* | `sylius:shop:cart:show`* |

\* Embedded within parent resource (Order)
\*\* As `billingAddress` / `shippingAddress` on Order

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml:1-228]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml:1-113]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml:1-127]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml:1-157]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethod.xml:1-125]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PaymentMethod.xml:1-87]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Shipment.xml:1-96]()

---

## Extending Serialization

### Adding Custom Normalizers

To create a custom normalizer:

1. **Implement `NormalizerInterface`** from `Symfony\Component\Serializer\Normalizer`
2. **Define service** in `services/serializers.xml`
3. **Set priority** (64 is standard, 128 for early execution)
4. **Specify supported contexts** if context-specific

Example pattern from existing normalizers:

```xml
<service id="your_bundle.normalizer.custom" 
         class="YourBundle\Serializer\Normalizer\CustomNormalizer">
    <argument type="service" id="dependency.service" />
    <argument type="collection">
        <argument>sylius:shop:resource:show</argument>
    </argument>
    <tag name="serializer.normalizer" priority="64" />
</service>
```

### Adding Serialization Groups

To expose additional fields:

1. **Edit XML file** in `Resources/config/serialization/`
2. **Add `<group>` elements** to attributes
3. **Test visibility** in appropriate API context

Example:

```xml
<attribute name="customField">
    <group>sylius:admin:entity:index</group>
    <group>sylius:admin:entity:show</group>
</attribute>
```

### Denormalizer Priority

Denormalizers execute in priority order (higher first):
- **Priority 128**: `CommandArgumentsDenormalizer` (converts IRIs early)
- **Priority 96**: Locale/channel code key denormalizers
- **Priority 64**: Entity-specific denormalizers
- **Default**: `ObjectNormalizer` (fallback)

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:1-180]()

---

## Testing Serialization

### Behat Test Contexts

API test contexts verify serialization output by asserting on response data.

**Example: Product Price Verification**

From [src/Sylius/Behat/Context/Api/Shop/ProductContext.php:286-308]():

```php
public function iShouldSeeTheProductPrice(int $price): void
{
    $variant = $this->fetchItemByIri($this->iriConverter->getIriFromResource($checkedVariant));
    Assert::same($variant['price'], $price);
}

public function iShouldSeeTheProductOriginalPrice(int $originalPrice): void
{
    $variant = $this->responseChecker->getResponseContent($this->client->getLastResponse());
    Assert::same($variant['originalPrice'], $originalPrice);
}
```

**Example: Order Item Validation**

From [src/Sylius/Behat/Context/Api/Shop/CartContext.php:448-461]():

```php
public function iShouldSeeProductWithUnitPriceInMyCart(string $productName, int $unitPrice): void
{
    $response = $this->shopClient->getLastResponse();
    
    foreach ($this->responseChecker->getValue($response, 'items') as $item) {
        if ($item['productName'] === $productName) {
            Assert::same($item['unitPrice'], $unitPrice);
            return;
        }
    }
    
    throw new \InvalidArgumentException(sprintf('The product %s does not exist', $productName));
}
```

### PHPUnit API Tests

From [tests/Api/Admin/ProductVariantsTest.php:36-49]():

```php
public function it_denies_access_to_a_product_variants_list_for_not_authenticated_user(): void
{
    $this->loadFixturesFromFiles([
        'channel/channel.yaml',
        'tax_category.yaml',
        'shipping_category.yaml',
        'product/product_variant.yaml',
    ]);

    $this->client->request('GET', '/api/v2/admin/product-variants');
    
    $response = $this->client->getResponse();
    $this->assertSame(Response::HTTP_UNAUTHORIZED, $response->getStatusCode());
}
```

Sources:
- [src/Sylius/Behat/Context/Api/Shop/ProductContext.php:286-308]()
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php:448-461]()
- [tests/Api/Admin/ProductVariantsTest.php:36-49]()

---

# Page: API Validators and Constraints

# API Validators and Constraints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Sylius/Behat/Context/Api/Shop/CartContext.php](src/Sylius/Behat/Context/Api/Shop/CartContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ChannelContext.php](src/Sylius/Behat/Context/Api/Shop/ChannelContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php](src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CustomerContext.php](src/Sylius/Behat/Context/Api/Shop/CustomerContext.php)
- [src/Sylius/Behat/Context/Api/Shop/HomepageContext.php](src/Sylius/Behat/Context/Api/Shop/HomepageContext.php)
- [src/Sylius/Behat/Context/Api/Shop/OrderContext.php](src/Sylius/Behat/Context/Api/Shop/OrderContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ProductContext.php](src/Sylius/Behat/Context/Api/Shop/ProductContext.php)
- [src/Sylius/Behat/Context/Api/Shop/RegistrationContext.php](src/Sylius/Behat/Context/Api/Shop/RegistrationContext.php)
- [src/Sylius/Behat/Context/Setup/CartContext.php](src/Sylius/Behat/Context/Setup/CartContext.php)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ChannelPricing.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ChannelPricing.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/AddProductReview.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/AddProductReview.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Payment.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Payment.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PaymentMethod.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PaymentMethod.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductReview.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductReview.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariantTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariantTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Shipment.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Shipment.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethod.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethod.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethodTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethodTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml](src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml)
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibility.php](src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibility.php)
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibilityValidator.php](src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibilityValidator.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/validation/ChannelPricing.xml](src/Sylius/Bundle/CoreBundle/Resources/config/validation/ChannelPricing.xml)
- [src/Sylius/Bundle/CoreBundle/Resources/translations/validators.en.yml](src/Sylius/Bundle/CoreBundle/Resources/translations/validators.en.yml)
- [src/Sylius/Bundle/CoreBundle/Validator/Constraints/ExistingChannelCode.php](src/Sylius/Bundle/CoreBundle/Validator/Constraints/ExistingChannelCode.php)
- [src/Sylius/Bundle/CoreBundle/Validator/Constraints/ExistingChannelCodeValidator.php](src/Sylius/Bundle/CoreBundle/Validator/Constraints/ExistingChannelCodeValidator.php)
- [tests/Api/Admin/ProductVariantsTest.php](tests/Api/Admin/ProductVariantsTest.php)
- [tests/Api/DataFixtures/ORM/product/product_review.yaml](tests/Api/DataFixtures/ORM/product/product_review.yaml)

</details>



## Purpose and Scope

This document covers the validation layer specific to the Sylius API. It explains how API requests are validated using Symfony's validator component, the constraint classes that enforce business rules, and how validation differs between API and UI contexts. For information about form validation in the UI layer, see [Forms and Validation](#5.4). For details on command handling that occurs after validation, see [Command Handlers and CQRS](#3.2).

---

## Validation Architecture

The API validation layer sits between API Platform's request handling and the command bus. When a request is received, API Platform deserializes the data, applies validation constraints, and only dispatches commands if validation passes.

**Validation Request Flow**

```mermaid
graph TD
    APIRequest["API Platform Request<br/>(POST/PATCH/PUT)"]
    Deserializer["CommandDenormalizer<br/>CommandArgumentsDenormalizer"]
    Validator["Symfony Validator"]
    ConstraintValidators["Constraint Validators"]
    CommandBus["sylius.command_bus"]
    ErrorResponse["422 Validation Error Response"]
    SuccessResponse["200/201 Success Response"]
    
    APIRequest --> Deserializer
    Deserializer --> Validator
    Validator --> ConstraintValidators
    ConstraintValidators -->|Valid| CommandBus
    ConstraintValidators -->|Invalid| ErrorResponse
    CommandBus --> SuccessResponse
    
    subgraph "Constraint Validators (Tagged)"
        OrderValidators["Order Validators<br/>OrderNotEmpty<br/>OrderProductEligibility<br/>OrderItemAvailability"]
        CheckoutValidators["Checkout Validators<br/>CheckoutCompletion<br/>ChosenShippingMethodEligibility<br/>ChosenPaymentMethodEligibility"]
        CartValidators["Cart Validators<br/>AddingEligibleProductVariantToCart<br/>ChangedItemQuantityInCart<br/>PlacedOrderCartItemsImmutable"]
        AccountValidators["Account Validators<br/>UniqueShopUserEmail<br/>ShopUserResetPasswordTokenExists<br/>ShopUserVerificationTokenEligibility"]
    end
    
    ConstraintValidators --> OrderValidators
    ConstraintValidators --> CheckoutValidators
    ConstraintValidators --> CartValidators
    ConstraintValidators --> AccountValidators
```

**Sources:** [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:19-244]()

---

## Validator Service Definitions

All API validators are defined as Symfony services with the `validator.constraint_validator` tag. The validators are organized by business domain and injected with repository and checker services they depend on.

**Validator Service Configuration Pattern**

```mermaid
graph LR
    ValidatorService["Constraint Validator Service<br/>(Tagged with alias)"]
    Dependencies["Dependencies<br/>Repositories<br/>Checkers<br/>State Machines"]
    ConstraintClass["Constraint Class"]
    ValidationLogic["validate() Method"]
    
    ValidatorService --> Dependencies
    ValidatorService --> ValidationLogic
    ConstraintClass --> ValidatorService
    
    subgraph "Example: OrderItemAvailabilityValidator"
        Service["sylius_api.validator.order_item_availability"]
        Repo["sylius.repository.order"]
        Checker["sylius.checker.inventory.availability"]
        Tag["validator.constraint_validator<br/>alias: sylius_api_validator_order_item_availability"]
    end
    
    ValidatorService --> Service
    Dependencies --> Repo
    Dependencies --> Checker
    ValidatorService --> Tag
```

| Validator Alias | Service ID | Constraint Class |
|----------------|------------|------------------|
| `sylius_api_validator_order_not_empty` | `sylius_api.validator.order_not_empty` | `OrderNotEmpty` |
| `sylius_api_validator_order_product_eligibility` | `sylius_api.validator.order_product_eligibility` | `OrderProductEligibility` |
| `sylius_api_validator_order_item_availability` | `sylius_api.validator.order_item_availability` | `OrderItemAvailability` |
| `sylius_api_validator_checkout_completion` | `sylius_api.validator.checkout_completion` | `CheckoutCompletion` |
| `sylius_api_validator_chosen_shipping_method_eligibility` | `sylius_api.validator.chosen_shipping_method_eligibility` | `ChosenShippingMethodEligibility` |
| `sylius_api_validator_chosen_payment_method_eligibility` | `sylius_api.validator.chosen_payment_method_eligibility` | `ChosenPaymentMethodEligibility` |

**Sources:** [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:19-244]()

---

## Domain-Organized Validators

Validators are organized by business domain: Cart Operations, Checkout Process, Account Management, and Order State.

**Cart and Order Validators**

```mermaid
graph TB
    subgraph "Cart Operations"
        AddEligible["AddingEligibleProductVariantToCartValidator<br/>Validates product variant availability<br/>before adding to cart"]
        ChangeQuantity["ChangedItemQuantityInCartValidator<br/>Validates inventory for quantity changes"]
        CartImmutable["PlacedOrderCartItemsImmutableValidator<br/>Prevents cart changes after checkout"]
        UpdateEmail["UpdateCartEmailNotAllowedValidator<br/>Restricts email changes for logged-in users"]
    end
    
    subgraph "Order State Validation"
        OrderNotEmpty["OrderNotEmptyValidator<br/>Ensures order has items before processing"]
        ProductEligibility["OrderProductEligibilityValidator<br/>Checks products are enabled"]
        ItemAvailability["OrderItemAvailabilityValidator<br/>Validates stock availability"]
        AddressRequirement["OrderAddressRequirementValidator<br/>Ensures shipping state has address"]
    end
    
    subgraph "Dependencies"
        OrderRepo["sylius.repository.order"]
        VariantRepo["sylius.repository.product_variant"]
        ItemRepo["sylius.repository.order_item"]
        AvailabilityChecker["sylius.checker.inventory.availability"]
        UserContext["sylius_api.context.user.token_based"]
    end
    
    AddEligible --> VariantRepo
    AddEligible --> OrderRepo
    AddEligible --> AvailabilityChecker
    
    ChangeQuantity --> ItemRepo
    ChangeQuantity --> OrderRepo
    ChangeQuantity --> AvailabilityChecker
    
    CartImmutable --> OrderRepo
    UpdateEmail --> OrderRepo
    UpdateEmail --> UserContext
    
    OrderNotEmpty --> OrderRepo
    ProductEligibility --> OrderRepo
    ItemAvailability --> OrderRepo
    ItemAvailability --> AvailabilityChecker
    AddressRequirement --> OrderRepo
```

**Sources:** 
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:27-32]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:79-98]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:204-207]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:229-235]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:237-243]()

---

**Checkout Process Validators**

```mermaid
graph TB
    subgraph "Checkout Validation"
        CheckoutCompletion["CheckoutCompletionValidator<br/>Validates order can transition to 'completed'<br/>using state machine"]
        ChosenShipping["ChosenShippingMethodEligibilityValidator<br/>Validates selected shipping method<br/>is available for order"]
        ChosenPayment["ChosenPaymentMethodEligibilityValidator<br/>Validates selected payment method<br/>is available for order"]
        ShippingEligibility["OrderShippingMethodEligibilityValidator<br/>Checks order qualifies for shipping method"]
        PaymentEligibility["OrderPaymentMethodEligibilityValidator<br/>Checks order qualifies for payment method"]
        CorrectAddress["CorrectOrderAddressValidator<br/>Validates country exists"]
    end
    
    subgraph "Method Selection Flow"
        AddressStep["Address Step<br/>CorrectOrderAddressValidator"]
        ShippingStep["Shipping Step<br/>ChosenShippingMethodEligibility<br/>OrderShippingMethodEligibility"]
        PaymentStep["Payment Step<br/>ChosenPaymentMethodEligibility<br/>OrderPaymentMethodEligibility"]
        CompleteStep["Complete Step<br/>CheckoutCompletionValidator"]
    end
    
    AddressStep --> ShippingStep
    ShippingStep --> PaymentStep
    PaymentStep --> CompleteStep
    
    CorrectAddress -.applies.-> AddressStep
    ChosenShipping -.applies.-> ShippingStep
    ShippingEligibility -.applies.-> ShippingStep
    ChosenPayment -.applies.-> PaymentStep
    PaymentEligibility -.applies.-> PaymentStep
    CheckoutCompletion -.applies.-> CompleteStep
```

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:60-77]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:100-106]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:108-114]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:116-124]()
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibilityValidator.php:1-40]()
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibility.php:1-25]()

---

**Account and Authentication Validators**

```mermaid
graph TB
    subgraph "User Registration & Verification"
        UniqueEmail["UniqueShopUserEmailValidator<br/>Ensures email uniqueness"]
        NotVerified["ShopUserNotVerifiedValidator<br/>Checks user is not verified"]
        VerificationToken["ShopUserVerificationTokenEligibilityValidator<br/>Validates verification token"]
        UniqueReviewer["UniqueReviewerEmailValidator<br/>Checks reviewer email uniqueness"]
    end
    
    subgraph "Password Reset Flow"
        TokenExists["ShopUserResetPasswordTokenExistsValidator<br/>Checks token exists"]
        TokenNotExpired["ShopUserResetPasswordTokenNotExpiredValidator<br/>Validates token TTL"]
        ConfirmPassword["ConfirmResetPasswordValidator<br/>Validates password confirmation"]
        CorrectChange["CorrectChangeShopUserConfirmPasswordValidator<br/>Validates password change"]
    end
    
    subgraph "Admin Authentication"
        AdminToken["AdminResetPasswordTokenNonExpiredValidator<br/>Validates admin token TTL"]
    end
    
    subgraph "Dependencies"
        ShopUserRepo["sylius.repository.shop_user"]
        AdminUserRepo["sylius.repository.admin_user"]
        Canonicalizer["sylius.canonicalizer"]
        UserContext["sylius_api.context.user.token_based"]
    end
    
    UniqueEmail --> Canonicalizer
    UniqueEmail --> ShopUserRepo
    NotVerified --> ShopUserRepo
    VerificationToken --> ShopUserRepo
    UniqueReviewer --> ShopUserRepo
    UniqueReviewer --> UserContext
    
    TokenExists --> ShopUserRepo
    TokenNotExpired --> ShopUserRepo
    
    AdminToken --> AdminUserRepo
```

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:20-24]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:160-179]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:185-189]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:191-195]()

---

**Payment and Shipping Validators**

```mermaid
graph TB
    subgraph "Payment Validation"
        CanChangePayment["CanPaymentMethodBeChangedValidator<br/>Validates payment can be changed<br/>(not for cancelled orders)"]
        PaymentRequest["ChosenPaymentRequestActionEligibilityValidator<br/>Validates payment gateway action"]
    end
    
    subgraph "Shipment Validation"
        AlreadyShipped["ShipmentAlreadyShippedValidator<br/>Prevents re-shipping"]
    end
    
    subgraph "Promotion Validation"
        CouponEligibility["PromotionCouponEligibilityValidator<br/>Validates coupon eligibility<br/>for order"]
    end
    
    subgraph "Dependencies"
        OrderRepo["sylius.repository.order"]
        PaymentRepo["sylius.repository.payment"]
        PaymentMethodRepo["sylius.repository.payment_method"]
        ShipmentRepo["sylius.repository.shipment"]
        CouponRepo["sylius.repository.promotion_coupon"]
        CouponChecker["sylius_api.checker.applied_coupon_eligibility"]
        CommandProvider["sylius.command_provider.payment_request.default"]
    end
    
    CanChangePayment --> OrderRepo
    PaymentRequest --> PaymentMethodRepo
    PaymentRequest --> CommandProvider
    AlreadyShipped --> ShipmentRepo
    CouponEligibility --> CouponRepo
    CouponEligibility --> OrderRepo
    CouponEligibility --> CouponChecker
```

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:126-132]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:145-153]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:155-158]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:197-202]()

---

## Validation Groups

Validation groups allow different validation rules to be applied depending on the operation context. API Platform uses validation groups generators to determine which constraints to apply.

**Validation Groups Architecture**

```mermaid
graph TB
    Operation["API Operation<br/>(Create/Update)"]
    GroupsGenerator["Validation Groups Generator"]
    DefaultGroups["Default Groups<br/>['Default', 'sylius']"]
    ContextGroups["Context-Specific Groups"]
    Constraints["Applied Constraints"]
    
    Operation --> GroupsGenerator
    GroupsGenerator --> DefaultGroups
    GroupsGenerator --> ContextGroups
    DefaultGroups --> Constraints
    ContextGroups --> Constraints
    
    subgraph "Shipping Method Example"
        ShippingGenerator["ShippingMethodConfigurationGroupsGenerator"]
        ShippingGroups["Groups based on calculator type:<br/>flat_rate, per_unit_rate, etc."]
        ShippingConfig["Calculator-specific validation"]
    end
    
    subgraph "Payment Method Example"
        PaymentGenerator["PaymentMethodGroupsGenerator"]
        PaymentGroups["Groups based on gateway:<br/>offline, paypal, stripe, etc."]
        GatewayConfig["Gateway-specific validation"]
    end
    
    GroupsGenerator --> ShippingGenerator
    GroupsGenerator --> PaymentGenerator
    ShippingGenerator --> ShippingGroups
    ShippingGroups --> GatewayConfig
    PaymentGenerator --> PaymentGroups
    PaymentGroups --> GatewayConfig
```

The two main validation groups generators in the API context are:

| Generator | Decorated Service | Purpose |
|-----------|-------------------|---------|
| `sylius_api.validator.groups_generator.shipping_method_configuration` | `sylius.validator.groups_generator.shipping_method_configuration` | Determines validation groups based on shipping calculator type |
| `sylius_api.validator.groups_generator.payment_method` | `sylius.validator.groups_generator.payment_method` | Determines validation groups based on payment gateway type |

**Sources:** [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:209-226]()

---

## Validation Error Messages

Validation errors are translated and returned in the API response with a 422 status code. Messages are defined in YAML translation files.

**Common Validation Messages**

| Translation Key | Message | When Used |
|----------------|---------|-----------|
| `sylius.order.not_empty` | "An empty order cannot be processed." | Order has no items |
| `sylius.product_variant.not_sufficient` | "The product variant with %productVariantCode% code does not have sufficient stock." | Insufficient inventory |
| `sylius.payment_method.not_available` | "The payment method %name% is not available for this order. Please choose another one." | Payment method disabled/unavailable |
| `sylius.shipping_method.not_available` | "The shipping method %name% is not available for this order. Please reselect your shipping method." | Shipping method not eligible |
| `sylius.address.without_country` | "The address without country cannot exist" | Missing country code |

**Example Validation Error Response:**

```json
{
  "@context": "/api/v2/contexts/ConstraintViolationList",
  "@type": "ConstraintViolationList",
  "hydra:title": "An error occurred",
  "hydra:description": "orderTokenValue: An empty order cannot be processed.",
  "violations": [
    {
      "propertyPath": "orderTokenValue",
      "message": "An empty order cannot be processed.",
      "code": null
    }
  ]
}
```

**Sources:** 
- [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml:1-54]()
- [src/Sylius/Bundle/CoreBundle/Resources/translations/validators.en.yml:100-109]()

---

## Testing Validators in Behat

Validators are extensively tested in Behat scenarios using assertion methods that check for specific violation messages.

**Testing Validation Assertions**

```mermaid
graph LR
    BehatStep["Behat Step:<br/>'Then I should be notified that...'"]
    ResponseChecker["ResponseCheckerInterface"]
    ValidationCheck["hasViolationWithMessage()<br/>isViolationWithMessageInResponse()"]
    Response["API Response"]
    Assertion["Assert::true()"]
    
    BehatStep --> ResponseChecker
    ResponseChecker --> ValidationCheck
    ValidationCheck --> Response
    ValidationCheck --> Assertion
    
    subgraph "Example: CheckoutContext"
        Step["iShouldBeNotifiedThatTheOrderShouldBeAddressedFirst()"]
        Check["responseChecker->isViolationWithMessageInResponse()"]
        Message["'Order should be addressed first.'"]
    end
    
    BehatStep --> Step
    ValidationCheck --> Check
    Check --> Message
```

**Example Test Context Methods:**

From `CheckoutContext`:
- `iShouldBeNotifiedThatTheOrderShouldBeAddressedFirst()` [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:517-524]() - Validates "Order should be addressed first" message.
- `iShouldBeNotifiedThatTheShippingMethodIsNotApplicable()` [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:653-667]() - Validates shipping method eligibility message.
- `iShouldBeNotifiedThatThePaymentMethodDoesNotExist()` [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:689-698]() - Validates payment method code existence message.

From `CartContext`:
- `iShouldBeNotifiedThatThereIsNoSufficientStock()` [src/Sylius/Behat/Context/Api/Shop/CartContext.php:276-282]() - Validates insufficient stock message.
- `iShouldBeNotifiedThatTheQuantityMustBeBetweenAnd()` [src/Sylius/Behat/Context/Api/Shop/CartContext.php:296-304]() - Validates quantity range message.

**Sources:**
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:517-698]()
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php:276-304]()

---

## Constraint Validator Implementation Pattern

All constraint validators follow a common pattern:

1. Service definition with `validator.constraint_validator` tag
2. Dependencies injected via constructor (repositories, checkers, etc.)
3. `validate()` method that checks business rules
4. Calls `$context->buildViolation()` to add errors

**Typical Validator Structure:**

```mermaid
graph TB
    ConstraintClass["Constraint Class<br/>(extends Constraint)"]
    ValidatorClass["Validator Class<br/>(implements ConstraintValidatorInterface)"]
    Dependencies["Injected Dependencies<br/>Repositories<br/>Business Logic Checkers"]
    ValidateMethod["validate() Method"]
    BusinessLogic["Business Rule Checks"]
    AddViolation["context->buildViolation()->addViolation()"]
    
    ConstraintClass -->|Associated with| ValidatorClass
    Dependencies --> ValidatorClass
    ValidatorClass --> ValidateMethod
    ValidateMethod --> BusinessLogic
    BusinessLogic -->|Rule Failed| AddViolation
    
    subgraph "Example: OrderNotEmptyValidator"
        OrderRepo["sylius.repository.order"]
        FindOrder["Find order by token"]
        CheckItems["Check order->getItems()->isEmpty()"]
        ViolationMsg["'An empty order cannot be processed.'"]
    end
    
    Dependencies --> OrderRepo
    BusinessLogic --> FindOrder
    FindOrder --> CheckItems
    CheckItems --> ViolationMsg
```

**Sources:** [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:27-32]()

---

## Key Differences from UI Validation

API validation differs from UI form validation in several important ways:

| Aspect | API Validation | UI Validation |
|--------|---------------|---------------|
| **Trigger** | On command deserialization | On form submission |
| **Context** | Command DTOs | Form types |
| **Groups** | Determined by API Platform | Defined in form configuration |
| **Response** | JSON with violation details | Rendered form with errors |
| **Validation Timing** | Before command bus | During form processing |
| **Error Format** | Hydra error format | HTML rendered errors |
| **Business Rules** | Checked via constraint validators | Checked via form validators + constraints |

**Sources:** 
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:1-246]()
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:19-341]()

---

# Page: E-commerce Features

# E-commerce Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFLICTS.md](CONFLICTS.md)
- [composer.json](composer.json)
- [src/Sylius/Bundle/AddressingBundle/composer.json](src/Sylius/Bundle/AddressingBundle/composer.json)
- [src/Sylius/Bundle/AdminBundle/composer.json](src/Sylius/Bundle/AdminBundle/composer.json)
- [src/Sylius/Bundle/ApiBundle/composer.json](src/Sylius/Bundle/ApiBundle/composer.json)
- [src/Sylius/Bundle/AttributeBundle/composer.json](src/Sylius/Bundle/AttributeBundle/composer.json)
- [src/Sylius/Bundle/ChannelBundle/composer.json](src/Sylius/Bundle/ChannelBundle/composer.json)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Order.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Order.orm.xml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/OrderItem.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/OrderItem.orm.xml)
- [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php](src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php)
- [src/Sylius/Bundle/CoreBundle/composer.json](src/Sylius/Bundle/CoreBundle/composer.json)
- [src/Sylius/Bundle/CurrencyBundle/composer.json](src/Sylius/Bundle/CurrencyBundle/composer.json)
- [src/Sylius/Bundle/InventoryBundle/composer.json](src/Sylius/Bundle/InventoryBundle/composer.json)
- [src/Sylius/Bundle/LocaleBundle/composer.json](src/Sylius/Bundle/LocaleBundle/composer.json)
- [src/Sylius/Bundle/MoneyBundle/composer.json](src/Sylius/Bundle/MoneyBundle/composer.json)
- [src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/Adjustment.orm.xml](src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/Adjustment.orm.xml)
- [src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/Order.orm.xml](src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/Order.orm.xml)
- [src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/OrderItem.orm.xml](src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/OrderItem.orm.xml)
- [src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/OrderItemUnit.orm.xml](src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/OrderItemUnit.orm.xml)
- [src/Sylius/Bundle/OrderBundle/composer.json](src/Sylius/Bundle/OrderBundle/composer.json)
- [src/Sylius/Bundle/PaymentBundle/composer.json](src/Sylius/Bundle/PaymentBundle/composer.json)
- [src/Sylius/Bundle/PayumBundle/composer.json](src/Sylius/Bundle/PayumBundle/composer.json)
- [src/Sylius/Bundle/ProductBundle/composer.json](src/Sylius/Bundle/ProductBundle/composer.json)
- [src/Sylius/Bundle/PromotionBundle/composer.json](src/Sylius/Bundle/PromotionBundle/composer.json)
- [src/Sylius/Bundle/ReviewBundle/composer.json](src/Sylius/Bundle/ReviewBundle/composer.json)
- [src/Sylius/Bundle/ShippingBundle/composer.json](src/Sylius/Bundle/ShippingBundle/composer.json)
- [src/Sylius/Bundle/ShopBundle/composer.json](src/Sylius/Bundle/ShopBundle/composer.json)
- [src/Sylius/Bundle/TaxationBundle/composer.json](src/Sylius/Bundle/TaxationBundle/composer.json)
- [src/Sylius/Bundle/TaxonomyBundle/composer.json](src/Sylius/Bundle/TaxonomyBundle/composer.json)
- [src/Sylius/Bundle/UiBundle/composer.json](src/Sylius/Bundle/UiBundle/composer.json)
- [src/Sylius/Bundle/UserBundle/composer.json](src/Sylius/Bundle/UserBundle/composer.json)
- [src/Sylius/Component/Addressing/composer.json](src/Sylius/Component/Addressing/composer.json)
- [src/Sylius/Component/Attribute/composer.json](src/Sylius/Component/Attribute/composer.json)
- [src/Sylius/Component/Channel/composer.json](src/Sylius/Component/Channel/composer.json)
- [src/Sylius/Component/Core/Cart/Context/ShopBasedCartContext.php](src/Sylius/Component/Core/Cart/Context/ShopBasedCartContext.php)
- [src/Sylius/Component/Core/Model/Order.php](src/Sylius/Component/Core/Model/Order.php)
- [src/Sylius/Component/Core/Model/OrderInterface.php](src/Sylius/Component/Core/Model/OrderInterface.php)
- [src/Sylius/Component/Core/Model/OrderItem.php](src/Sylius/Component/Core/Model/OrderItem.php)
- [src/Sylius/Component/Core/Model/OrderItemInterface.php](src/Sylius/Component/Core/Model/OrderItemInterface.php)
- [src/Sylius/Component/Core/composer.json](src/Sylius/Component/Core/composer.json)
- [src/Sylius/Component/Currency/composer.json](src/Sylius/Component/Currency/composer.json)
- [src/Sylius/Component/Inventory/composer.json](src/Sylius/Component/Inventory/composer.json)
- [src/Sylius/Component/Locale/composer.json](src/Sylius/Component/Locale/composer.json)
- [src/Sylius/Component/Order/Model/AdjustableInterface.php](src/Sylius/Component/Order/Model/AdjustableInterface.php)
- [src/Sylius/Component/Order/Model/Adjustment.php](src/Sylius/Component/Order/Model/Adjustment.php)
- [src/Sylius/Component/Order/Model/AdjustmentInterface.php](src/Sylius/Component/Order/Model/AdjustmentInterface.php)
- [src/Sylius/Component/Order/Model/Order.php](src/Sylius/Component/Order/Model/Order.php)
- [src/Sylius/Component/Order/Model/OrderInterface.php](src/Sylius/Component/Order/Model/OrderInterface.php)
- [src/Sylius/Component/Order/Model/OrderItem.php](src/Sylius/Component/Order/Model/OrderItem.php)
- [src/Sylius/Component/Order/Model/OrderItemInterface.php](src/Sylius/Component/Order/Model/OrderItemInterface.php)
- [src/Sylius/Component/Order/Model/OrderItemUnit.php](src/Sylius/Component/Order/Model/OrderItemUnit.php)
- [src/Sylius/Component/Order/Model/OrderItemUnitInterface.php](src/Sylius/Component/Order/Model/OrderItemUnitInterface.php)
- [src/Sylius/Component/Order/composer.json](src/Sylius/Component/Order/composer.json)
- [src/Sylius/Component/Payment/composer.json](src/Sylius/Component/Payment/composer.json)
- [src/Sylius/Component/Product/composer.json](src/Sylius/Component/Product/composer.json)
- [src/Sylius/Component/Promotion/composer.json](src/Sylius/Component/Promotion/composer.json)
- [src/Sylius/Component/Shipping/composer.json](src/Sylius/Component/Shipping/composer.json)
- [src/Sylius/Component/Taxation/composer.json](src/Sylius/Component/Taxation/composer.json)
- [src/Sylius/Component/Taxonomy/composer.json](src/Sylius/Component/Taxonomy/composer.json)
- [src/Sylius/Component/User/composer.json](src/Sylius/Component/User/composer.json)

</details>



This document provides an overview of the domain-specific e-commerce functionalities that Sylius provides. It covers the major business capabilities organized by domain area, including product management, order processing, payments, promotions, shipping, and taxonomy. Each capability is implemented through a dedicated Bundle (Symfony integration) and Component (business logic) pair.

For API-specific implementations of these features, see [API System](#3). For UI-specific implementations, see [User Interfaces](#5). For the integration layer that orchestrates these features, see [Core System](#2).

## E-commerce Domain Architecture

Sylius organizes e-commerce functionality into distinct domain areas, each encapsulated in its own Bundle and Component. The CoreBundle and Core component integrate these domains into a cohesive e-commerce platform.

### Domain Bundle Organization

```mermaid
graph TB
    subgraph "Core Integration"
        CoreBundle["CoreBundle<br/>sylius/core-bundle"]
        CoreComponent["Core Component<br/>sylius/core"]
    end
    
    subgraph "Catalog & Inventory"
        ProductBundle["ProductBundle<br/>sylius/product-bundle"]
        ProductComponent["Product Component<br/>sylius/product"]
        
        AttributeBundle["AttributeBundle<br/>sylius/attribute-bundle"]
        AttributeComponent["Attribute Component<br/>sylius/attribute"]
        
        TaxonomyBundle["TaxonomyBundle<br/>sylius/taxonomy-bundle"]
        TaxonomyComponent["Taxonomy Component<br/>sylius/taxonomy"]
        
        InventoryBundle["InventoryBundle<br/>sylius/inventory-bundle"]
        InventoryComponent["Inventory Component<br/>sylius/inventory"]
        
        ReviewBundle["ReviewBundle<br/>sylius/review-bundle"]
        ReviewComponent["Review Component<br/>sylius/review"]
    end
    
    subgraph "Sales & Orders"
        OrderBundle["OrderBundle<br/>sylius/order-bundle"]
        OrderComponent["Order Component<br/>sylius/order"]
        
        PromotionBundle["PromotionBundle<br/>sylius/promotion-bundle"]
        PromotionComponent["Promotion Component<br/>sylius/promotion"]
        
        PaymentBundle["PaymentBundle<br/>sylius/payment-bundle"]
        PaymentComponent["Payment Component<br/>sylius/payment"]
        
        ShippingBundle["ShippingBundle<br/>sylius/shipping-bundle"]
        ShippingComponent["Shipping Component<br/>sylius/shipping"]
        
        TaxationBundle["TaxationBundle<br/>sylius/taxation-bundle"]
        TaxationComponent["Taxation Component<br/>sylius/taxation"]
    end
    
    subgraph "Infrastructure"
        ChannelBundle["ChannelBundle<br/>sylius/channel-bundle"]
        ChannelComponent["Channel Component<br/>sylius/channel"]
        
        CurrencyBundle["CurrencyBundle<br/>sylius/currency-bundle"]
        CurrencyComponent["Currency Component<br/>sylius/currency"]
        
        LocaleBundle["LocaleBundle<br/>sylius/locale-bundle"]
        LocaleComponent["Locale Component<br/>sylius/locale"]
        
        AddressingBundle["AddressingBundle<br/>sylius/addressing-bundle"]
        AddressingComponent["Addressing Component<br/>sylius/addressing"]
        
        CustomerBundle["CustomerBundle<br/>sylius/customer-bundle"]
        CustomerComponent["Customer Component<br/>sylius/customer"]
        
        UserBundle["UserBundle<br/>sylius/user-bundle"]
        UserComponent["User Component<br/>sylius/user"]
    end
    
    CoreBundle --> ProductBundle
    CoreBundle --> OrderBundle
    CoreBundle --> PaymentBundle
    CoreBundle --> PromotionBundle
    CoreBundle --> ShippingBundle
    CoreBundle --> TaxationBundle
    CoreBundle --> AttributeBundle
    CoreBundle --> TaxonomyBundle
    CoreBundle --> InventoryBundle
    CoreBundle --> ReviewBundle
    CoreBundle --> ChannelBundle
    CoreBundle --> CurrencyBundle
    CoreBundle --> LocaleBundle
    CoreBundle --> AddressingBundle
    CoreBundle --> CustomerBundle
    CoreBundle --> UserBundle
    
    ProductBundle --> ProductComponent
    OrderBundle --> OrderComponent
    PaymentBundle --> PaymentComponent
    PromotionBundle --> PromotionComponent
    ShippingBundle --> ShippingComponent
    TaxationBundle --> TaxationComponent
    AttributeBundle --> AttributeComponent
    TaxonomyBundle --> TaxonomyComponent
    InventoryBundle --> InventoryComponent
    ReviewBundle --> ReviewComponent
    ChannelBundle --> ChannelComponent
    CurrencyBundle --> CurrencyComponent
    LocaleBundle --> LocaleComponent
    AddressingBundle --> AddressingComponent
    CustomerBundle --> CustomerComponent
    UserBundle --> UserComponent
    
    CoreComponent --> ProductComponent
    CoreComponent --> OrderComponent
    CoreComponent --> PaymentComponent
    CoreComponent --> PromotionComponent
    CoreComponent --> ShippingComponent
    CoreComponent --> TaxationComponent
```

**Sources:**
- [src/Sylius/Bundle/CoreBundle/composer.json:1-119]()
- [src/Sylius/Component/Core/composer.json:1-99]()
- [src/Sylius/Bundle/ProductBundle/composer.json:1-82]()
- [src/Sylius/Bundle/OrderBundle/composer.json:1-81]()
- [src/Sylius/Bundle/PaymentBundle/composer.json:1-80]()
- [src/Sylius/Bundle/PromotionBundle/composer.json:1-87]()
- [src/Sylius/Bundle/ShippingBundle/composer.json:1-83]()
- [src/Sylius/Bundle/TaxationBundle/composer.json:1-81]()

## E-commerce Domain Capabilities

Sylius provides comprehensive e-commerce functionality organized into three primary categories: Catalog & Inventory, Sales & Orders, and Infrastructure.

### Catalog & Inventory Domain

This domain manages the product catalog, including products, variants, options, attributes, categories, and stock levels.

| Bundle | Component | Description |
|--------|-----------|-------------|
| `sylius/product-bundle` | `sylius/product` | Product catalog with support for variants, options, and associations |
| `sylius/attribute-bundle` | `sylius/attribute` | Flexible attribute system for product specifications |
| `sylius/taxonomy-bundle` | `sylius/taxonomy` | Hierarchical categorization system (taxons) |
| `sylius/inventory-bundle` | `sylius/inventory` | Stock management and inventory tracking |
| `sylius/review-bundle` | `sylius/review` | Product review and rating system |

**Key Entities:**
- `Sylius\Component\Product\Model\ProductInterface` - Main product entity
- `Sylius\Component\Product\Model\ProductVariantInterface` - Product variant with SKU and pricing
- `Sylius\Component\Product\Model\ProductOptionInterface` - Product options (e.g., size, color)
- `Sylius\Component\Attribute\Model\AttributeInterface` - Product attributes (e.g., weight, material)
- `Sylius\Component\Taxonomy\Model\TaxonInterface` - Category/taxonomy nodes
- `Sylius\Component\Inventory\Model\StockableInterface` - Inventory-tracked items

**Sources:**
- [src/Sylius/Bundle/ProductBundle/composer.json:1-82]()
- [src/Sylius/Component/Product/composer.json:1-75]()
- [src/Sylius/Bundle/AttributeBundle/composer.json:1-83]()
- [src/Sylius/Component/Attribute/composer.json:1-68]()
- [src/Sylius/Bundle/TaxonomyBundle/composer.json:1-80]()
- [src/Sylius/Component/Taxonomy/composer.json:1-68]()
- [src/Sylius/Bundle/InventoryBundle/composer.json:1-80]()
- [src/Sylius/Component/Inventory/composer.json:1-67]()
- [src/Sylius/Bundle/ReviewBundle/composer.json:1-93]()

### Sales & Orders Domain

This domain handles the complete order lifecycle, from cart creation through payment and fulfillment, including promotions and taxation.

| Bundle | Component | Description |
|--------|-----------|-------------|
| `sylius/order-bundle` | `sylius/order` | Order management and shopping cart |
| `sylius/promotion-bundle` | `sylius/promotion` | Order and catalog promotions with rules and actions |
| `sylius/payment-bundle` | `sylius/payment` | Payment processing with state machine workflow |
| `sylius/shipping-bundle` | `sylius/shipping` | Shipping method management and calculation |
| `sylius/taxation-bundle` | `sylius/taxation` | Tax calculation and management |

**Key Entities:**
- `Sylius\Component\Order\Model\OrderInterface` - Order/cart entity
- `Sylius\Component\Order\Model\OrderItemInterface` - Line items in order
- `Sylius\Component\Promotion\Model\PromotionInterface` - Promotion entity
- `Sylius\Component\Promotion\Model\CatalogPromotionInterface` - Catalog-level promotions
- `Sylius\Component\Payment\Model\PaymentInterface` - Payment entity with state machine
- `Sylius\Component\Shipping\Model\ShipmentInterface` - Shipment entity
- `Sylius\Component\Taxation\Model\TaxRateInterface` - Tax rate definition

**Sources:**
- [src/Sylius/Bundle/OrderBundle/composer.json:1-81]()
- [src/Sylius/Component/Order/composer.json:1-68]()
- [src/Sylius/Bundle/PromotionBundle/composer.json:1-87]()
- [src/Sylius/Component/Promotion/composer.json:1-68]()
- [src/Sylius/Bundle/PaymentBundle/composer.json:1-80]()
- [src/Sylius/Component/Payment/composer.json:1-70]()
- [src/Sylius/Bundle/ShippingBundle/composer.json:1-83]()
- [src/Sylius/Component/Shipping/composer.json:1-71]()
- [src/Sylius/Bundle/TaxationBundle/composer.json:1-81]()
- [src/Sylius/Component/Taxation/composer.json:1-70]()

### Infrastructure Domain

This domain provides cross-cutting infrastructure capabilities that support all e-commerce operations, including multi-channel support, internationalization, and customer management.

| Bundle | Component | Description |
|--------|-----------|-------------|
| `sylius/channel-bundle` | `sylius/channel` | Multi-channel support for different storefronts |
| `sylius/currency-bundle` | `sylius/currency` | Multi-currency support and exchange rates |
| `sylius/locale-bundle` | `sylius/locale` | Multi-language localization |
| `sylius/addressing-bundle` | `sylius/addressing` | Address management and zones |
| `sylius/customer-bundle` | `sylius/customer` | Customer data management |
| `sylius/user-bundle` | `sylius/user` | User authentication and authorization |

**Key Entities:**
- `Sylius\Component\Channel\Model\ChannelInterface` - Sales channel (e.g., web store, mobile app)
- `Sylius\Component\Currency\Model\CurrencyInterface` - Currency definition
- `Sylius\Component\Locale\Model\LocaleInterface` - Locale/language definition
- `Sylius\Component\Addressing\Model\AddressInterface` - Customer address
- `Sylius\Component\Addressing\Model\ZoneInterface` - Geographic zone for shipping/tax
- `Sylius\Component\Customer\Model\CustomerInterface` - Customer entity
- `Sylius\Component\User\Model\UserInterface` - User account entity

**Sources:**
- [src/Sylius/Bundle/ChannelBundle/composer.json:1-77]()
- [src/Sylius/Component/Channel/composer.json:1-70]()
- [src/Sylius/Bundle/CurrencyBundle/composer.json:1-78]()
- [src/Sylius/Component/Currency/composer.json:1-67]()
- [src/Sylius/Bundle/LocaleBundle/composer.json:1-79]()
- [src/Sylius/Component/Locale/composer.json:1-69]()
- [src/Sylius/Bundle/AddressingBundle/composer.json:1-86]()
- [src/Sylius/Component/Addressing/composer.json:1-69]()
- [src/Sylius/Bundle/UserBundle/composer.json:1-99]()
- [src/Sylius/Component/User/composer.json:1-80]()

## Domain Relationships and Interactions

The e-commerce domains interact extensively to fulfill business operations. The following diagram shows key relationships between core entities.

### Core Entity Relationships

```mermaid
graph TB
    subgraph "Channel Context"
        Channel["Channel<br/>ChannelInterface"]
        Currency["Currency<br/>CurrencyInterface"]
        Locale["Locale<br/>LocaleInterface"]
        
        Channel -->|"has base currency"| Currency
        Channel -->|"supports locales"| Locale
    end
    
    subgraph "Product Catalog"
        Product["Product<br/>ProductInterface"]
        ProductVariant["Product Variant<br/>ProductVariantInterface"]
        ProductOption["Product Option<br/>ProductOptionInterface"]
        ProductAttribute["Product Attribute<br/>AttributeValueInterface"]
        Taxon["Taxon<br/>TaxonInterface"]
        
        Product -->|"has variants"| ProductVariant
        Product -->|"has options"| ProductOption
        Product -->|"has attributes"| ProductAttribute
        Product -->|"belongs to"| Taxon
        ProductVariant -->|"has option values"| ProductOption
    end
    
    subgraph "Order Processing"
        Order["Order<br/>OrderInterface"]
        OrderItem["Order Item<br/>OrderItemInterface"]
        Customer["Customer<br/>CustomerInterface"]
        Address["Address<br/>AddressInterface"]
        
        Order -->|"has items"| OrderItem
        Order -->|"belongs to"| Customer
        Order -->|"has shipping address"| Address
        Order -->|"has billing address"| Address
        Order -->|"in channel"| Channel
        OrderItem -->|"contains variant"| ProductVariant
    end
    
    subgraph "Promotions"
        Promotion["Promotion<br/>PromotionInterface"]
        CatalogPromotion["Catalog Promotion<br/>CatalogPromotionInterface"]
        
        Order -->|"has promotions"| Promotion
        ProductVariant -->|"affected by"| CatalogPromotion
    end
    
    subgraph "Fulfillment"
        Payment["Payment<br/>PaymentInterface"]
        PaymentMethod["Payment Method<br/>PaymentMethodInterface"]
        Shipment["Shipment<br/>ShipmentInterface"]
        ShippingMethod["Shipping Method<br/>ShippingMethodInterface"]
        
        Order -->|"has payments"| Payment
        Order -->|"has shipments"| Shipment
        Payment -->|"uses method"| PaymentMethod
        Shipment -->|"uses method"| ShippingMethod
        Shipment -->|"contains items"| OrderItem
    end
    
    subgraph "Taxation"
        TaxRate["Tax Rate<br/>TaxRateInterface"]
        Zone["Zone<br/>ZoneInterface"]
        
        Order -->|"calculated for zone"| Zone
        ProductVariant -->|"has tax category"| TaxRate
        ShippingMethod -->|"has tax category"| TaxRate
    end
    
    Channel -->|"defines pricing context"| ProductVariant
    PaymentMethod -->|"available in"| Channel
    ShippingMethod -->|"available in"| Channel
    Promotion -->|"applicable to"| Channel
    CatalogPromotion -->|"applicable to"| Channel
```

**Sources:**
- [src/Sylius/Component/Core/composer.json:28-61]()
- [src/Sylius/Bundle/CoreBundle/composer.json:28-69]()

## Payment Gateway Integration

Sylius integrates with external payment gateways through the Payum library, providing a unified interface for multiple payment providers.

### Payment Integration Architecture

```mermaid
graph LR
    subgraph "Sylius Payment System"
        PaymentBundle["PaymentBundle<br/>sylius/payment-bundle"]
        PaymentComponent["Payment Component<br/>sylius/payment"]
        PaymentStateMachine["Payment State Machine<br/>StateMachineInterface"]
    end
    
    subgraph "Payum Integration"
        PayumBundle["PayumBundle<br/>sylius/payum-bundle"]
        PayumCore["Payum Core<br/>payum/payum-bundle"]
        OfflineGateway["Offline Gateway<br/>payum/offline"]
    end
    
    subgraph "External Gateways"
        Stripe["Stripe"]
        PayPal["PayPal"]
        Other["Other Providers"]
    end
    
    PaymentBundle --> PaymentComponent
    PaymentBundle --> PaymentStateMachine
    
    PayumBundle --> PaymentBundle
    PayumBundle --> PayumCore
    PayumCore --> OfflineGateway
    
    PayumCore -.supports.-> Stripe
    PayumCore -.supports.-> PayPal
    PayumCore -.supports.-> Other
    
    PaymentStateMachine -->|"transitions"| PaymentComponent
```

**Key Components:**
- `sylius/payum-bundle` - Integrates Payum with Sylius payment system
- `payum/payum-bundle` - Core Payum library for payment abstraction
- `payum/offline` - Default offline payment gateway for testing

**Sources:**
- [src/Sylius/Bundle/PayumBundle/composer.json:1-78]()
- [src/Sylius/Bundle/PaymentBundle/composer.json:1-80]()
- [src/Sylius/Component/Payment/composer.json:1-70]()

## Feature Summary by Domain

### Product Management (Section 4.1)

The product management system supports complex product catalogs with variants, options, and attributes. Products can be simple (single SKU) or configurable (multiple variants based on options like size and color). Each variant has independent pricing, inventory, and images. For details, see [Product Management](#4.1).

**Core Capabilities:**
- Product variants with SKU, pricing, and inventory
- Product options (e.g., size, color) with multiple values
- Product attributes (e.g., weight, material, dimensions)
- Product images with multiple types (main, thumbnail, gallery)
- Product associations (related products, upsells, cross-sells)
- Translatable product descriptions and attributes

### Order Management (Section 4.2)

The order management system handles the complete order lifecycle from cart creation through fulfillment and invoicing. Orders progress through state machine transitions that enforce business rules. The core `Order` entity [src/Sylius/Component/Core/Model/Order.php:31]() extends `Sylius\Component\Order\Model\Order` [src/Sylius/Component/Order/Model/Order.php:24]() and includes properties for `customer`, `channel`, `shippingAddress`, `billingAddress`, `payments`, `shipments`, `currencyCode`, `localeCode`, `promotionCoupon`, `checkoutState`, `paymentState`, `shippingState`, `promotions`, `tokenValue`, and `customerIp`. For details, see [Order Management](#4.2).

**Core Capabilities:**
- Shopping cart as mutable order
- Order items with quantity, unit price, and totals
- Order-level adjustments (promotions, shipping, tax)
- Order state machine (cart → new → fulfilled → completed)
- Order recalculation on changes
- Order notes and history tracking

**Sources:**
- [src/Sylius/Component/Core/Model/Order.php:31]()
- [src/Sylius/Component/Order/Model/Order.php:24]()

### Cart and Checkout Flow (Section 4.3)

The checkout process guides customers through a multi-step flow from cart to completed order. Each step validates and captures required information before allowing progression. The `checkoutState` property on the `Order` entity [src/Sylius/Component/Core/Model/Order.php:61]() tracks the progress through states like `OrderCheckoutStates::STATE_CART` [src/Sylius/Component/Core/Model/Order.php:61](). For details, see [Cart and Checkout Flow](#4.3).

**Core Capabilities:**
- Multi-step checkout (addressing → shipping → payment → review)
- Guest checkout or authenticated user checkout
- Address validation and management
- Shipping method selection with calculated costs
- Payment method selection
- Order review and confirmation

**Sources:**
- [src/Sylius/Component/Core/Model/Order.php:61]()

### Promotion System (Section 4.4)

Sylius supports two types of promotions: order-level promotions (applied during checkout) and catalog promotions (applied to product prices). Both use a rule-action architecture for flexibility. The `promotions` collection on the `Order` entity [src/Sylius/Component/Core/Model/Order.php:70]() stores applied promotions. For details, see [Promotion System](#4.4).

**Core Capabilities:**
- Order promotions with coupon codes
- Automatic promotions based on rules
- Promotion rules (cart total, item quantity, product category)
- Promotion actions (fixed discount, percentage discount, free shipping)
- Catalog promotions affecting product pricing
- Promotion priority and exclusivity

**Sources:**
- [src/Sylius/Component/Core/Model/Order.php:70]()

### Channel System (Section 4.5)

Channels represent different sales contexts (e.g., US web store, EU web store, mobile app). Each channel can have independent pricing, locale, currency, and available products. The `channel` property on the `Order` entity [src/Sylius/Component/Core/Model/Order.php:37]() links an order to its specific sales channel. For details, see [Channel System](#4.5).

**Core Capabilities:**
- Multi-channel support for different storefronts
- Channel-specific base currency
- Channel-specific enabled locales
- Channel-specific pricing on product variants
- Channel context resolution from request

**Sources:**
- [src/Sylius/Component/Core/Model/Order.php:37]()

### Payment and Shipping (Section 4.6)

The payment and shipping systems manage fulfillment workflows with state machines. Payment processing integrates with external gateways via Payum. Shipping methods calculate costs based on configurable calculators. The `payments` [src/Sylius/Component/Core/Model/Order.php:46]() and `shipments` [src/Sylius/Component/Core/Model/Order.php:49]() collections on the `Order` entity manage these aspects. The `paymentState` [src/Sylius/Component/Core/Model/Order.php:64]() and `shippingState` [src/Sylius/Component/Core/Model/Order.php:67]() properties track their respective state machine progress. For details, see [Payment and Shipping](#4.6).

**Core Capabilities:**
- Payment state machine (new → processing → completed/failed)
- Multiple payment methods per order
- Shipping method selection and cost calculation
- Shipment tracking
- Tax calculation based on zones and categories
- Integration with Payum for payment gateways

**Sources:**
- [src/Sylius/Component/Core/Model/Order.php:46-49]()
- [src/Sylius/Component/Core/Model/Order.php:64-67]()

### Taxonomy and Categorization (Section 4.7)

The taxonomy system provides hierarchical categorization of products through taxons (taxonomy nodes). Taxons form trees that can represent categories, brands, collections, or any other classification scheme. For details, see [Taxonomy and Categorization](#4.7).

**Core Capabilities:**
- Hierarchical taxon trees
- Multiple taxonomy roots (categories, brands, etc.)
- Product-taxon associations (many-to-many)
- Taxon slug generation for URLs
- Taxon translations for multi-language support
- Nested set for efficient tree queries

**Sources:**
- [src/Sylius/Component/Core/composer.json:28-61]()
- [src/Sylius/Bundle/CoreBundle/composer.json:28-69]()

## Cross-Cutting Infrastructure Features

Several infrastructure features span all e-commerce domains, providing essential capabilities for internationalization, multi-channel support, and money handling.

### Currency and Money Handling

The currency system supports multiple currencies with exchange rates. Money values are stored as integers (minor units) to avoid floating-point precision issues. The `sylius/money-bundle` provides Twig filters and form types for formatting and input. The `currencyCode` property on the `Order` entity [src/Sylius/Component/Core/Model/Order.php:52]() specifies the currency for an order.

**Key Services:**
- `Sylius\Component\Currency\Context\CurrencyContextInterface` - Resolves current currency
- `Sylius\Component\Currency\Converter\CurrencyConverterInterface` - Converts between currencies

**Sources:**
- [src/Sylius/Bundle/MoneyBundle/composer.json:1-78]()
- [src/Sylius/Component/Currency/composer.json:1-67]()
- [src/Sylius/Component/Core/Model/Order.php:52]()

### Locale and Internationalization

The locale system manages available languages and translations. Entities implement `TranslatableInterface` to support multi-language content. The `sylius/locale-bundle` provides locale context resolution and fallback logic. The `localeCode` property on the `Order` entity [src/Sylius/Component/Core/Model/Order.php:55]() indicates the locale of the order.

**Key Services:**
- `Sylius\Component\Locale\Context\LocaleContextInterface` - Resolves current locale
- `Sylius\Component\Resource\Translation\Provider\TranslationLocaleProviderInterface` - Provides available locales

**Sources:**
- [src/Sylius/Bundle/LocaleBundle/composer.json:1-79]()
- [src/Sylius/Component/Locale/composer.json:1-69]()
- [src/Sylius/Component/Core/Model/Order.php:55]()

### Addressing and Zones

The addressing system manages customer addresses and geographic zones. Zones group countries, provinces, or postal codes for shipping and tax calculations. The `shippingAddress` [src/Sylius/Component/Core/Model/Order.php:40]() and `billingAddress` [src/Sylius/Component/Core/Model/Order.php:43]() properties on the `Order` entity store customer address information.

**Key Entities:**
- `Sylius\Component\Addressing\Model\AddressInterface` - Customer address with country, province, postal code
- `Sylius\Component\Addressing\Model\ZoneInterface` - Geographic zone for shipping/tax rules
- `Sylius\Component\Addressing\Model\ZoneMemberInterface` - Zone member (country, province, postal code)

**Sources:**
- [src/Sylius/Bundle/AddressingBundle/composer.json:1-86]()
- [src/Sylius/Component/Addressing/composer.json:1-69]()
- [src/Sylius/Component/Core/Model/Order.php:40-43]()

---

# Page: Product Management

# Product Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Sylius/Behat/Context/Api/Admin/ManagingProductAssociationsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductAssociationsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductAttributesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductAttributesContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ProductAttributeContext.php](src/Sylius/Behat/Context/Api/Shop/ProductAttributeContext.php)
- [src/Sylius/Behat/Context/Setup/ProductAttributeContext.php](src/Sylius/Behat/Context/Setup/ProductAttributeContext.php)
- [src/Sylius/Behat/Context/Setup/ProductTaxonContext.php](src/Sylius/Behat/Context/Setup/ProductTaxonContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingProductAttributesContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingProductAttributesContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/ProductAttributeContext.php](src/Sylius/Behat/Context/Ui/Shop/ProductAttributeContext.php)
- [src/Sylius/Behat/Element/Admin/ProductAttribute/FormElementInterface.php](src/Sylius/Behat/Element/Admin/ProductAttribute/FormElementInterface.php)
- [src/Sylius/Behat/Page/Admin/Product/IndexPerTaxonPage.php](src/Sylius/Behat/Page/Admin/Product/IndexPerTaxonPage.php)
- [src/Sylius/Behat/Page/Admin/Product/IndexPerTaxonPageInterface.php](src/Sylius/Behat/Page/Admin/Product/IndexPerTaxonPageInterface.php)
- [src/Sylius/Bundle/AdminBundle/Resources/config/grids/product.yml](src/Sylius/Bundle/AdminBundle/Resources/config/grids/product.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product.yml](src/Sylius/Bundle/AdminBundle/Resources/config/routing/product.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product_taxon.yml](src/Sylius/Bundle/AdminBundle/Resources/config/routing/product_taxon.yml)
- [src/Sylius/Bundle/ApiBundle/EventSubscriber/AttributeEventSubscriber.php](src/Sylius/Bundle/ApiBundle/EventSubscriber/AttributeEventSubscriber.php)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/ProductAttribute.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/ProductAttribute.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/ProductAttributeTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/ProductAttributeTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductAttribute.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductAttribute.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductAttributeTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductAttributeTranslation.xml)
- [src/Sylius/Bundle/AttributeBundle/Resources/config/doctrine/model/Attribute.orm.xml](src/Sylius/Bundle/AttributeBundle/Resources/config/doctrine/model/Attribute.orm.xml)
- [src/Sylius/Bundle/AttributeBundle/Resources/config/doctrine/model/AttributeValue.orm.xml](src/Sylius/Bundle/AttributeBundle/Resources/config/doctrine/model/AttributeValue.orm.xml)
- [src/Sylius/Bundle/AttributeBundle/Validator/Constraints/AttributeType.php](src/Sylius/Bundle/AttributeBundle/Validator/Constraints/AttributeType.php)
- [src/Sylius/Bundle/CoreBundle/Controller/ProductTaxonController.php](src/Sylius/Bundle/CoreBundle/Controller/ProductTaxonController.php)
- [src/Sylius/Bundle/CoreBundle/Controller/ProductVariantController.php](src/Sylius/Bundle/CoreBundle/Controller/ProductVariantController.php)
- [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php](src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/AddressExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/AddressExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/ProductAssociationExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/ProductAssociationExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Form/Extension/PaymentMethodTypeExtension.php](src/Sylius/Bundle/CoreBundle/Form/Extension/PaymentMethodTypeExtension.php)
- [src/Sylius/Bundle/CoreBundle/Form/Type/ProductTaxonPositionType.php](src/Sylius/Bundle/CoreBundle/Form/Type/ProductTaxonPositionType.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius/sylius_product.yml](src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius/sylius_product.yml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Product.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Product.orm.xml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/ProductVariant.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/ProductVariant.orm.xml)
- [src/Sylius/Bundle/PaymentBundle/Form/Type/PaymentMethodTranslationType.php](src/Sylius/Bundle/PaymentBundle/Form/Type/PaymentMethodTranslationType.php)
- [src/Sylius/Bundle/PaymentBundle/Form/Type/PaymentMethodType.php](src/Sylius/Bundle/PaymentBundle/Form/Type/PaymentMethodType.php)
- [src/Sylius/Bundle/PaymentBundle/Resources/config/doctrine/model/PaymentMethod.orm.xml](src/Sylius/Bundle/PaymentBundle/Resources/config/doctrine/model/PaymentMethod.orm.xml)
- [src/Sylius/Bundle/PaymentBundle/Resources/config/doctrine/model/PaymentMethodTranslation.orm.xml](src/Sylius/Bundle/PaymentBundle/Resources/config/doctrine/model/PaymentMethodTranslation.orm.xml)
- [src/Sylius/Bundle/PaymentBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/PaymentBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Bundle/ProductBundle/Doctrine/ORM/ProductAssociationTypeRepository.php](src/Sylius/Bundle/ProductBundle/Doctrine/ORM/ProductAssociationTypeRepository.php)
- [src/Sylius/Bundle/ProductBundle/Form/Type/ProductVariantType.php](src/Sylius/Bundle/ProductBundle/Form/Type/ProductVariantType.php)
- [src/Sylius/Bundle/ProductBundle/Resources/config/doctrine/model/Product.orm.xml](src/Sylius/Bundle/ProductBundle/Resources/config/doctrine/model/Product.orm.xml)
- [src/Sylius/Bundle/ProductBundle/Resources/config/doctrine/model/ProductVariant.orm.xml](src/Sylius/Bundle/ProductBundle/Resources/config/doctrine/model/ProductVariant.orm.xml)
- [src/Sylius/Bundle/ProductBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/ProductBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Bundle/ShippingBundle/Resources/config/doctrine/model/Shipment.orm.xml](src/Sylius/Bundle/ShippingBundle/Resources/config/doctrine/model/Shipment.orm.xml)
- [src/Sylius/Bundle/ShippingBundle/Resources/config/doctrine/model/ShippingCategory.orm.xml](src/Sylius/Bundle/ShippingBundle/Resources/config/doctrine/model/ShippingCategory.orm.xml)
- [src/Sylius/Bundle/ShippingBundle/Resources/config/doctrine/model/ShippingMethod.orm.xml](src/Sylius/Bundle/ShippingBundle/Resources/config/doctrine/model/ShippingMethod.orm.xml)
- [src/Sylius/Bundle/ShippingBundle/Resources/config/doctrine/model/ShippingMethodTranslation.orm.xml](src/Sylius/Bundle/ShippingBundle/Resources/config/doctrine/model/ShippingMethodTranslation.orm.xml)
- [src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.ca.yml](src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.ca.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/config/grids/product.yml](src/Sylius/Bundle/ShopBundle/Resources/config/grids/product.yml)
- [src/Sylius/Bundle/TaxonomyBundle/Resources/config/doctrine/model/Taxon.orm.xml](src/Sylius/Bundle/TaxonomyBundle/Resources/config/doctrine/model/Taxon.orm.xml)
- [src/Sylius/Bundle/TaxonomyBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/TaxonomyBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Component/Addressing/Checker/CountryProvincesDeletionChecker.php](src/Sylius/Component/Addressing/Checker/CountryProvincesDeletionChecker.php)
- [src/Sylius/Component/Attribute/Model/Attribute.php](src/Sylius/Component/Attribute/Model/Attribute.php)
- [src/Sylius/Component/Attribute/Model/AttributeInterface.php](src/Sylius/Component/Attribute/Model/AttributeInterface.php)
- [src/Sylius/Component/Attribute/Model/AttributeSubjectInterface.php](src/Sylius/Component/Attribute/Model/AttributeSubjectInterface.php)
- [src/Sylius/Component/Attribute/Model/AttributeTranslation.php](src/Sylius/Component/Attribute/Model/AttributeTranslation.php)
- [src/Sylius/Component/Attribute/Model/AttributeTranslationInterface.php](src/Sylius/Component/Attribute/Model/AttributeTranslationInterface.php)
- [src/Sylius/Component/Attribute/Model/AttributeValue.php](src/Sylius/Component/Attribute/Model/AttributeValue.php)
- [src/Sylius/Component/Attribute/Model/AttributeValueInterface.php](src/Sylius/Component/Attribute/Model/AttributeValueInterface.php)
- [src/Sylius/Component/Core/Factory/AddressFactory.php](src/Sylius/Component/Core/Factory/AddressFactory.php)
- [src/Sylius/Component/Core/Factory/AddressFactoryInterface.php](src/Sylius/Component/Core/Factory/AddressFactoryInterface.php)
- [src/Sylius/Component/Core/Model/Product.php](src/Sylius/Component/Core/Model/Product.php)
- [src/Sylius/Component/Core/Model/ProductInterface.php](src/Sylius/Component/Core/Model/ProductInterface.php)
- [src/Sylius/Component/Core/Model/ProductTaxon.php](src/Sylius/Component/Core/Model/ProductTaxon.php)
- [src/Sylius/Component/Core/Model/ProductTaxonsAwareInterface.php](src/Sylius/Component/Core/Model/ProductTaxonsAwareInterface.php)
- [src/Sylius/Component/Core/Model/ProductVariant.php](src/Sylius/Component/Core/Model/ProductVariant.php)
- [src/Sylius/Component/Core/Model/ProductVariantInterface.php](src/Sylius/Component/Core/Model/ProductVariantInterface.php)
- [src/Sylius/Component/Core/Promotion/Filter/ProductFilter.php](src/Sylius/Component/Core/Promotion/Filter/ProductFilter.php)
- [src/Sylius/Component/Core/Repository/ProductRepositoryInterface.php](src/Sylius/Component/Core/Repository/ProductRepositoryInterface.php)
- [src/Sylius/Component/Payment/Model/PaymentMethod.php](src/Sylius/Component/Payment/Model/PaymentMethod.php)
- [src/Sylius/Component/Payment/Model/PaymentMethodInterface.php](src/Sylius/Component/Payment/Model/PaymentMethodInterface.php)
- [src/Sylius/Component/Payment/Model/PaymentMethodTranslation.php](src/Sylius/Component/Payment/Model/PaymentMethodTranslation.php)
- [src/Sylius/Component/Payment/Model/PaymentMethodTranslationInterface.php](src/Sylius/Component/Payment/Model/PaymentMethodTranslationInterface.php)
- [src/Sylius/Component/Product/Model/Product.php](src/Sylius/Component/Product/Model/Product.php)
- [src/Sylius/Component/Product/Model/ProductAssociation.php](src/Sylius/Component/Product/Model/ProductAssociation.php)
- [src/Sylius/Component/Product/Model/ProductAssociationInterface.php](src/Sylius/Component/Product/Model/ProductAssociationInterface.php)
- [src/Sylius/Component/Product/Model/ProductAssociationType.php](src/Sylius/Component/Product/Model/ProductAssociationType.php)
- [src/Sylius/Component/Product/Model/ProductAttribute.php](src/Sylius/Component/Product/Model/ProductAttribute.php)
- [src/Sylius/Component/Product/Model/ProductInterface.php](src/Sylius/Component/Product/Model/ProductInterface.php)
- [src/Sylius/Component/Product/Model/ProductOption.php](src/Sylius/Component/Product/Model/ProductOption.php)
- [src/Sylius/Component/Product/Model/ProductOptionInterface.php](src/Sylius/Component/Product/Model/ProductOptionInterface.php)
- [src/Sylius/Component/Product/Model/ProductOptionValue.php](src/Sylius/Component/Product/Model/ProductOptionValue.php)
- [src/Sylius/Component/Product/Model/ProductTranslation.php](src/Sylius/Component/Product/Model/ProductTranslation.php)
- [src/Sylius/Component/Product/Model/ProductTranslationInterface.php](src/Sylius/Component/Product/Model/ProductTranslationInterface.php)
- [src/Sylius/Component/Product/Model/ProductVariant.php](src/Sylius/Component/Product/Model/ProductVariant.php)
- [src/Sylius/Component/Product/Model/ProductVariantInterface.php](src/Sylius/Component/Product/Model/ProductVariantInterface.php)
- [src/Sylius/Component/Product/Repository/ProductAssociationTypeRepositoryInterface.php](src/Sylius/Component/Product/Repository/ProductAssociationTypeRepositoryInterface.php)
- [src/Sylius/Component/Shipping/Model/ShippingMethod.php](src/Sylius/Component/Shipping/Model/ShippingMethod.php)
- [src/Sylius/Component/Shipping/Model/ShippingMethodInterface.php](src/Sylius/Component/Shipping/Model/ShippingMethodInterface.php)
- [src/Sylius/Component/Shipping/Model/ShippingMethodTranslation.php](src/Sylius/Component/Shipping/Model/ShippingMethodTranslation.php)
- [src/Sylius/Component/Shipping/Model/ShippingMethodTranslationInterface.php](src/Sylius/Component/Shipping/Model/ShippingMethodTranslationInterface.php)
- [src/Sylius/Component/Taxonomy/Factory/TaxonFactory.php](src/Sylius/Component/Taxonomy/Factory/TaxonFactory.php)
- [src/Sylius/Component/Taxonomy/Factory/TaxonFactoryInterface.php](src/Sylius/Component/Taxonomy/Factory/TaxonFactoryInterface.php)
- [src/Sylius/Component/Taxonomy/Generator/TaxonSlugGeneratorInterface.php](src/Sylius/Component/Taxonomy/Generator/TaxonSlugGeneratorInterface.php)
- [src/Sylius/Component/Taxonomy/Model/Taxon.php](src/Sylius/Component/Taxonomy/Model/Taxon.php)
- [src/Sylius/Component/Taxonomy/Model/TaxonInterface.php](src/Sylius/Component/Taxonomy/Model/TaxonInterface.php)
- [src/Sylius/Component/Taxonomy/Model/TaxonTranslation.php](src/Sylius/Component/Taxonomy/Model/TaxonTranslation.php)
- [src/Sylius/Component/Taxonomy/Model/TaxonTranslationInterface.php](src/Sylius/Component/Taxonomy/Model/TaxonTranslationInterface.php)
- [src/Sylius/Component/Taxonomy/Model/TaxonsAwareInterface.php](src/Sylius/Component/Taxonomy/Model/TaxonsAwareInterface.php)
- [src/Sylius/Component/Taxonomy/tests/Factory/TaxonFactoryTest.php](src/Sylius/Component/Taxonomy/tests/Factory/TaxonFactoryTest.php)
- [src/Sylius/Component/Taxonomy/tests/Model/TaxonTest.php](src/Sylius/Component/Taxonomy/tests/Model/TaxonTest.php)
- [src/Sylius/Component/Taxonomy/tests/Model/TaxonTranslationTest.php](src/Sylius/Component/Taxonomy/tests/Model/TaxonTranslationTest.php)
- [tests/Api/Admin/ProductAssociationTypesTest.php](tests/Api/Admin/ProductAssociationTypesTest.php)
- [tests/Api/Admin/ProductAttributesTest.php](tests/Api/Admin/ProductAttributesTest.php)
- [tests/Api/Responses/admin/product_association_type/get_product_association_type_response.json](tests/Api/Responses/admin/product_association_type/get_product_association_type_response.json)
- [tests/Api/Responses/admin/product_association_type/get_product_association_types_response.json](tests/Api/Responses/admin/product_association_type/get_product_association_types_response.json)
- [tests/Api/Responses/admin/product_association_type/post_product_association_type_response.json](tests/Api/Responses/admin/product_association_type/post_product_association_type_response.json)
- [tests/Api/Responses/admin/product_association_type/put_product_association_type_response.json](tests/Api/Responses/admin/product_association_type/put_product_association_type_response.json)
- [tests/Api/Responses/admin/product_association_type/put_product_association_type_with_duplicate_locale_translation_response.json](tests/Api/Responses/admin/product_association_type/put_product_association_type_with_duplicate_locale_translation_response.json)

</details>



This document describes Sylius's product management system, which is a core component of the e-commerce platform. It covers how products are structured, configured, and managed both programmatically and through the admin interface. For information about order management, see [Command Handlers and CQRS](#3.2).

## Product Structure

Sylius implements a flexible product model that supports both simple and configurable products. A simple product has a single variant, while a configurable product can have multiple variants based on options.

```mermaid
classDiagram
    class "ProductInterface" {
        +getCode() string
        +getName() string
        +getSlug() string
        +getDescription() string
        +getVariants() Collection<ProductVariantInterface>
        +getOptions() Collection<ProductOptionInterface>
        +isSimple() bool
        +isConfigurable() bool
        +getImages() Collection<ImageInterface>
        +getAttributes() Collection<AttributeValueInterface>
        +getChannels() Collection<ChannelInterface>
        +getMainTaxon() TaxonInterface
    }
    
    class "ProductVariantInterface" {
        +getCode() string
        +getName() string
        +getProduct() ProductInterface
        +getOptionValues() Collection<ProductOptionValueInterface>
        +getChannelPricings() Collection<ChannelPricingInterface>
        +isTracked() bool
        +getOnHand() int
        +getShippingRequired() bool
        +getWeight() float
        +getWidth() float
        +getHeight() float
        +getDepth() float
        +getTaxCategory() TaxCategoryInterface
        +getShippingCategory() ShippingCategoryInterface
        +getImages() Collection<ProductImageInterface>
    }
    
    class "ProductOptionInterface" {
        +getCode() string
        +getName() string
        +getValues() Collection<ProductOptionValueInterface>
    }
    
    class "ProductOptionValueInterface" {
        +getCode() string
        +getValue() string
        +getOption() ProductOptionInterface
    }
    
    class "TaxonInterface" {
        +getCode() string
        +getName() string
        +getLeft() int
        +getRight() int
        +getRoot() TaxonInterface
    }
    
    class "ProductTaxonInterface" {
        +getProduct() ProductInterface
        +getTaxon() TaxonInterface
        +getPosition() int
    }

    class "AttributeValueInterface" {
        +getAttribute() AttributeInterface
        +getLocaleCode() string
        +getValue() mixed
    }

    class "ImageInterface" {
        +getType() string
        +getPath() string
    }
    
    "ProductInterface" "1" --o "*" "ProductVariantInterface" : has
    "ProductInterface" "*" --o "*" "ProductOptionInterface" : configuredWith
    "ProductVariantInterface" "*" --o "*" "ProductOptionValueInterface" : hasValue
    "ProductInterface" "*" --o "*" "ProductTaxonInterface" : categorizedBy
    "ProductTaxonInterface" --o "ProductInterface" : connects
    "ProductTaxonInterface" --o "TaxonInterface" : connects
    "ProductInterface" "*" --o "*" "AttributeValueInterface" : has
    "ProductInterface" "1" --o "*" "ImageInterface" : has
    "ProductVariantInterface" "1" --o "*" "ImageInterface" : has
```

The `Sylius\Component\Product\Model\Product` class [src/Sylius/Component/Product/Model/Product.php:25-60]() serves as the base for product entities, defining core properties like `id`, `code`, `attributes`, `variants`, and `options`. It also includes `TimestampableTrait` and `ToggleableTrait` for common resource functionalities. The `TranslatableTrait` [src/Sylius/Component/Product/Model/Product.php:28-31]() enables multilingual support for fields like name, slug, and description.

The `Sylius\Component\Core\Model\Product` class [src/Sylius/Component/Core/Model/Product.php:25-55]() extends the base product, adding e-commerce specific features such as `variantSelectionMethod`, `productTaxons`, `channels`, `mainTaxon`, `reviews`, `averageRating`, and `images`.

Sources:
- [src/Sylius/Component/Product/Model/Product.php:25-60]()
- [src/Sylius/Component/Core/Model/Product.php:25-55]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:24-70]()
- [src/Sylius/Component/Core/Model/Product.php:201-210]()
- [src/Sylius/Component/Product/Model/Product.php:137-140]()
- [src/Sylius/Component/Core/Model/Product.php:122-126]()
- [src/Sylius/Component/Core/Model/Product.php:160-164]()
- [src/Sylius/Component/Core/Model/ProductRepositoryInterface.php:31-38]()

### Simple vs Configurable Products

In Sylius, products can be one of two types:

1.  **Simple Products**: A product with a single variant and no options.
2.  **Configurable Products**: A product that can have multiple variants based on options (like size, color).

The creation process for these products is handled by different routes in the admin interface:
- Simple products use the `sylius_admin_product_create_simple` route [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product.yml:13-30]().
- Configurable products use the `sylius_admin_product_create` route [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product.yml:1-11]() (which is the default for `sylius.resource` product).

The `Sylius\Bundle\CoreBundle\Doctrine\ORM\ProductRepository` [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php:34-35]() provides methods for querying products, such as `createListQueryBuilder` [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php:45-62]() for general listings and `createShopListQueryBuilder` [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php:64-139]() for shop-specific listings, which includes filtering by channel and taxon.

Sources:
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product.yml:1-30]()
- [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php:34-35]()
- [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php:45-62]()
- [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php:64-139]()

## Product Variants

Product variants represent the actual sellable items. For a simple product, there's always one variant. For a configurable product, multiple variants can exist based on different option combinations. The `Sylius\Component\Core\Model\ProductVariant` class [src/Sylius/Component/Core/Model/ProductVariant.php:24-70]() extends the base `Sylius\Component\Product\Model\ProductVariant` and adds core e-commerce properties.

```mermaid
flowchart TD
    Product["Product (Sylius\Component\Core\Model\Product)"] --> SimpleProduct["Simple Product\n(1 variant)"]
    Product --> ConfigurableProduct["Configurable Product\n(multiple variants)"]
    
    ConfigurableProduct --> Option1["ProductOption: Size\n(S, M, L, XL)"]
    ConfigurableProduct --> Option2["ProductOption: Color\n(Red, Blue, Green)"]
    
    Option1 -.-> Variants["ProductVariant (Sylius\Component\Core\Model\ProductVariant)\n(combinations of options)"]
    Option2 -.-> Variants
    
    SimpleProduct -.-> SingleVariant["Single ProductVariant\n(no options)"]
```

Each variant can have:
-   A unique code
-   Specific pricing for each channel (`channelPricings` collection) [src/Sylius/Component/Core/Model/ProductVariant.php:57-58](), [src/Sylius/Component/Core/Model/ProductVariant.php:224-227]()
-   Independent inventory tracking (`onHand`, `tracked`) [src/Sylius/Component/Core/Model/ProductVariant.php:33-36]()
-   Different shipping properties (`shippingCategory`, `shippingRequired`, `weight`, `width`, `height`, `depth`) [src/Sylius/Component/Core/Model/ProductVariant.php:38-49](), [src/Sylius/Component/Core/Model/ProductVariant.php:139-142](), [src/Sylius/Component/Core/Model/ProductVariant.php:144-147](), [src/Sylius/Component/Core/Model/ProductVariant.php:150-153](), [src/Sylius/Component/Core/Model/ProductVariant.php:156-159](), [src/Sylius/Component/Core/Model/ProductVariant.php:162-165](), [src/Sylius/Component/Core/Model/ProductVariant.php:264-272]()
-   Tax category (`taxCategory`) [src/Sylius/Component/Core/Model/ProductVariant.php:50-51](), [src/Sylius/Component/Core/Model/ProductVariant.php:214-222]()
-   Images (`images`) [src/Sylius/Component/Core/Model/ProductVariant.php:62-63](), [src/Sylius/Component/Core/Model/ProductVariant.php:280-283]()

Sources:
- [src/Sylius/Component/Core/Model/ProductVariant.php:24-70]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:57-58]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:224-227]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:33-36]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:38-49]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:139-142]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:144-147]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:150-153]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:156-159]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:162-165]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:264-272]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:50-51]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:214-222]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:62-63]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:280-283]()

### Product Options and Option Values

Options are used to define the available choices for configurable products. The `Sylius\Component\Product\Model\ProductOptionInterface` defines the structure for product options, and `Sylius\Component\Product\Model\ProductOptionValueInterface` for their values.

```mermaid
classDiagram
    class "ProductOptionInterface" {
        +code: string
        +name: string
        +position: int
        +translations: Collection
        +values: Collection<ProductOptionValueInterface>
    }
    
    class "ProductOptionValueInterface" {
        +code: string
        +value: string
        +option: ProductOptionInterface
    }
    
    class "ProductVariantInterface" {
        +code: string
        +optionValues: Collection<ProductOptionValueInterface>
        +product: ProductInterface
    }
    
    "ProductOptionInterface" "1" --o "*" "ProductOptionValueInterface" : has
    "ProductVariantInterface" "*" --o "*" "ProductOptionValueInterface" : configuredWith
```

For example, a T-shirt product might have a "Size" option with values "S", "M", "L", and a "Color" option with values "Red", "Blue", "Green".

Sources:
- [src/Sylius/Component/Product/Model/ProductOptionInterface.php]()
- [src/Sylius/Component/Product/Model/ProductOptionValueInterface.php]()

## Product Attributes

Products can have attributes that describe their characteristics. Unlike options, attributes don't create variants but add information to products. The `Sylius\Component\Attribute\Model\Attribute` class defines the attribute type and configuration, while `Sylius\Component\Attribute\Model\AttributeValue` stores the actual value for a product.

Attributes can be:
-   Text (single line or multi-line)
-   Integer
-   Float
-   Boolean
-   Date (`DateAttributeType`) [src/Sylius/Behat/Context/Setup/ProductAttributeContext.php:24]()
-   Datetime (`DatetimeAttributeType`) [src/Sylius/Behat/Context/Setup/ProductAttributeContext.php:25]()
-   Select (`SelectAttributeType`) [src/Sylius/Behat/Context/Setup/ProductAttributeContext.php:26]()
-   Translated (different values for different locales) [src/Sylius/Component/Product/Model/Product.php:145-172]()

The `Sylius\Component\Product\Model\Product::getAttributesByLocale` method [src/Sylius/Component/Product/Model/Product.php:145-172]() allows retrieving attributes for a specific locale, with fallback logic.

Sources:
- [src/Sylius/Component/Attribute/Model/Attribute.php]()
- [src/Sylius/Component/Attribute/Model/AttributeValue.php]()
- [src/Sylius/Behat/Context/Setup/ProductAttributeContext.php:24]()
- [src/Sylius/Behat/Context/Setup/ProductAttributeContext.php:25]()
- [src/Sylius/Behat/Context/Setup/ProductAttributeContext.php:26]()
- [src/Sylius/Component/Product/Model/Product.php:145-172]()

## Product Taxonomy

Products are organized using taxonomies (categories). The `Sylius\Component\Taxonomy\Model\Taxon` class represents categories in a hierarchical structure.

```mermaid
flowchart TD
    RootTaxon["Root Taxon (Sylius\Component\Taxonomy\Model\Taxon)"] --> CategoryA["Category A"]
    RootTaxon --> CategoryB["Category B"]
    
    CategoryA --> SubcategoryA1["Subcategory A1"]
    CategoryA --> SubcategoryA2["Subcategory A2"]
    
    CategoryB --> SubcategoryB1["Subcategory B1"]
    
    Product1["Product 1"] -.-> CategoryA
    Product1 -.-> SubcategoryA1
    
    Product2["Product 2"] -.-> CategoryB
    Product2 -.-> SubcategoryB1
    
    Product3["Product 3"] -.-> SubcategoryA2
```

The relationship between products and taxons is managed through the `Sylius\Component\Core\Model\ProductTaxonInterface`, which also stores the position of a product within a category. The `Sylius\Bundle\CoreBundle\Controller\ProductTaxonController` [src/Sylius/Bundle/CoreBundle/Controller/ProductTaxonController.php:28-29]() handles updating these positions via an AJAX endpoint.

Products can:
-   Belong to multiple taxons (`productTaxons` collection) [src/Sylius/Component/Core/Model/Product.php:31-32](), [src/Sylius/Component/Core/Model/Product.php:85-96]()
-   Have a "main taxon" for primary categorization (`mainTaxon`) [src/Sylius/Component/Core/Model/Product.php:36-37](), [src/Sylius/Component/Core/Model/Product.php:160-164]()
-   Be positioned within a taxon (for sorting) [src/Sylius/Bundle/CoreBundle/Controller/ProductTaxonController.php:30-59]()

Sources:
- [src/Sylius/Component/Taxonomy/Model/Taxon.php]()
- [src/Sylius/Component/Core/Model/ProductTaxonInterface.php]()
- [src/Sylius/Bundle/CoreBundle/Controller/ProductTaxonController.php:28-29]()
- [src/Sylius/Component/Core/Model/Product.php:31-32]()
- [src/Sylius/Component/Core/Model/Product.php:85-96]()
- [src/Sylius/Component/Core/Model/Product.php:36-37]()
- [src/Sylius/Component/Core/Model/Product.php:160-164]()
- [src/Sylius/Bundle/CoreBundle/Controller/ProductTaxonController.php:30-59]()

## Product Pricing and Inventory

### Channel Pricing

Products in Sylius can have different prices for different channels (e.g., web store, mobile app). This is managed by `Sylius\Component\Core\Model\ChannelPricingInterface`.

```mermaid
classDiagram
    class "ChannelPricingInterface" {
        +channelCode: string
        +price: int
        +originalPrice: int?
        +minimumPrice: int
    }
    
    class "ProductVariantInterface" {
        +channelPricings: Collection<ChannelPricingInterface>
        +getChannelPricingForChannel(ChannelInterface channel): ChannelPricingInterface
    }
    
    class "ChannelInterface" {
        +code: string
        +name: string
        +baseCurrency: CurrencyInterface
    }
    
    "ProductVariantInterface" "1" --o "*" "ChannelPricingInterface" : has
    "ChannelPricingInterface" "*" --o "1" "ChannelInterface" : belongsTo
```

Each variant can have:
-   Regular price per channel (`price`)
-   Original price (for showing discounts) (`originalPrice`)
-   Minimum price (for preventing excessive discounting) (`minimumPrice`)

The `Sylius\Component\Core\Model\ProductVariant::getChannelPricingForChannel` method [src/Sylius/Component/Core/Model/ProductVariant.php:229-236]() retrieves the specific pricing for a given channel.

Sources:
- [src/Sylius/Component/Core/Model/ChannelPricingInterface.php]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:229-236]()

### Inventory Management

Sylius provides inventory tracking for product variants through properties on `Sylius\Component\Core\Model\ProductVariant`:

-   Variants can be tracked or untracked (`tracked` boolean) [src/Sylius/Component/Core/Model/ProductVariant.php:36](), [src/Sylius/Component/Core/Model/ProductVariant.php:124-132]()
-   On-hand quantity for tracked variants (`onHand` integer) [src/Sylius/Component/Core/Model/ProductVariant.php:33](), [src/Sylius/Component/Core/Model/ProductVariant.php:115-122]()
-   On-hold quantity (`onHold` integer) [src/Sylius/Component/Core/Model/ProductVariant.php:30](), [src/Sylius/Component/Core/Model/ProductVariant.php:104-112]()
-   Shipping requirements (whether a variant requires shipping) (`shippingRequired` boolean) [src/Sylius/Component/Core/Model/ProductVariant.php:60](), [src/Sylius/Component/Core/Model/ProductVariant.php:264-272]()

Sources:
- [src/Sylius/Component/Core/Model/ProductVariant.php:36]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:124-132]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:33]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:115-122]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:30]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:104-112]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:60]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:264-272]()

## Product Images

Products can have multiple images with different types (e.g., thumbnail, main, gallery). Images are managed through `Sylius\Component\Core\Model\ImageInterface` and associated with products via the `images` collection on `Sylius\Component\Core\Model\Product` [src/Sylius/Component/Core/Model/Product.php:46](). Product variants can also have their own images [src/Sylius/Component/Core/Model/ProductVariant.php:62-63]().

```mermaid
classDiagram
    class "ImageInterface" {
        +getType(): string
        +getPath(): string
        +getFile(): File
        +getOwner(): ProductInterface | ProductVariantInterface
    }
    
    class "ProductInterface" {
        +getImages(): Collection<ImageInterface>
        +getImagesByType(string type): Collection<ImageInterface>
        +addImage(ImageInterface image): void
    }

    class "ProductVariantInterface" {
        +getImages(): Collection<ProductImageInterface>
        +addImage(ProductImageInterface image): void
    }
    
    "ProductInterface" "1" --o "*" "ImageInterface" : has
    "ProductVariantInterface" "1" --o "*" "ImageInterface" : has
```

Images can be:
-   Associated with specific product variants [src/Sylius/Component/Core/Model/ProductVariant.php:62-63]()
-   Assigned types for different display purposes (`getType()`) [src/Sylius/Component/Core/Model/Product.php:206-209]()
-   Positioned for ordering in galleries (defined in ORM mapping) [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Product.orm.xml:64-67]()

Sources:
- [src/Sylius/Component/Core/Model/ImageInterface.php]()
- [src/Sylius/Component/Core/Model/Product.php:46]()
- [src/Sylius/Component/Core/Model/ProductVariant.php:62-63]()
- [src/Sylius/Component/Core/Model/Product.php:206-209]()
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Product.orm.xml:64-67]()

## Administrative Interface

The admin interface provides several tools for managing products. The `sylius_admin_product` grid definition [src/Sylius/Bundle/AdminBundle/Resources/config/grids/product.yml:3-10]() uses the `createListQueryBuilder` method from `Sylius\Bundle\CoreBundle\Doctrine\ORM\ProductRepository` [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php:45-62]() to fetch product data for the listing.

### Creating Products

1.  **Simple Product Creation**:
    -   Basic information (code, name, slug)
    -   Channel availability
    -   Pricing
    -   Shipping settings
    -   Inventory settings
    This uses the `sylius_admin_product_create_simple` route [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product.yml:13-30]().

2.  **Configurable Product Creation**:
    -   Basic information
    -   Options selection
    -   Variant generation
    This uses the `sylius_admin_product_create` route [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product.yml:1-11]().

Sources:
- [src/Sylius/Bundle/AdminBundle/Resources/config/grids/product.yml:3-10]()
- [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php:45-62]()
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product.yml:13-30]()
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product.yml:1-11]()

### Managing Product Variants

For configurable products, the admin interface allows:
-   Creating individual variants.
-   Generating variants from option combinations using the `sylius_admin_product_variant_generate` route [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product.yml:32-49](). This route uses the `Sylius\Bundle\AdminBundle\Form\Type\ProductGenerateVariantsType` form.
-   Pricing and inventory management for each variant.

```mermaid
flowchart TD
    ConfigurableProduct["Configurable Product"] --> VariantCreation["Variant Creation"]
    ConfigurableProduct --> VariantGeneration["Variant Generation (sylius_admin_product_variant_generate)"]
    
    VariantCreation --> ManualVariant["Manual Variant\nConfiguration"]
    VariantGeneration --> AutoVariants["Generate All\nPossible Variants"]
    
    ManualVariant --> SpecifyCode["Specify Code"]
    ManualVariant --> SelectOptions["Select Option Values"]
    ManualVariant --> SetPricing["Set Pricing"]
    ManualVariant --> SetInventory["Set Inventory"]
    
    AutoVariants --> GenerateAllCombinations["Generate All\nOption Combinations"]
    GenerateAllCombinations --> BulkEditPricing["Bulk Edit Pricing"]
```

Sources:
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product.yml:32-49]()
- [src/Sylius/Bundle/AdminBundle/Form/Type/ProductGenerateVariantsType.php]()

### Product Organization

The admin interface allows for:
-   Assigning products to taxons.
-   Setting a main taxon.
-   Positioning products within taxons. The `Sylius\Bundle\CoreBundle\Controller\ProductTaxonController::updateProductTaxonsPositionsAction` [src/Sylius/Bundle/CoreBundle/Controller/ProductTaxonController.php:30-59]() handles the AJAX request for updating product taxon positions.
-   Creating and managing the taxonomy hierarchy.

Sources:
- [src/Sylius/Bundle/CoreBundle/Controller/ProductTaxonController.php:30-59]()
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product_taxon.yml]()

## Shop Interface

The shop interface provides components for:

1.  **Product Listing**:
    -   Displaying products by category. The `sylius_shop_product_index_per_taxon` grid [src/Sylius/Bundle/ShopBundle/Resources/config/grids/product.yml:3-10]() uses `createShopListQueryBuilder` [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php:64-139]() from the product repository to fetch products for a given taxon.
    -   Search and filtering.
    -   Sorting options.

2.  **Product Details**:
    -   Product information and attributes.
    -   Image gallery.
    -   Variant selection.
    -   Pricing (including original price for discounts).
    -   Add to cart functionality.
    -   Inventory status.
    The `Sylius\Bundle\CoreBundle\Doctrine\ORM\ProductRepository::findOneByChannelAndSlug` method [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php:159-185]() is used to retrieve a product by its slug for the shop product page, and it hydrates necessary associations like images, options, and variants.

Sources:
- [src/Sylius/Bundle/ShopBundle/Resources/config/grids/product.yml:3-10]()
- [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php:64-139]()
- [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php:159-185]()

## Summary

Sylius's product management system provides a flexible framework for creating and managing both simple and configurable products. The system supports multi-channel pricing, inventory tracking, categorization through taxonomies, and a feature-rich administrative interface.

The key components include:
-   Product model (`Sylius\Component\Core\Model\Product`)
-   Product variants (`Sylius\Component\Core\Model\ProductVariant`)
-   Options (`Sylius\Component\Product\Model\ProductOption`) and attributes (`Sylius\Component\Attribute\Model\Attribute`)
-   Taxonomies (`Sylius\Component\Taxonomy\Model\Taxon`)
-   Pricing (`Sylius\Component\Core\Model\ChannelPricing`) and inventory management
-   Media management (`Sylius\Component\Core\Model\Image`)

These components work together to create a comprehensive product management system that can handle various e-commerce requirements.

Sources:
- [src/Sylius/Component/Core/Model/Product.php]()
- [src/Sylius/Component/Core/Model/ProductVariant.php]()
- [src/Sylius/Component/Product/Model/ProductOption.php]()
- [src/Sylius/Component/Attribute/Model/Attribute.php]()
- [src/Sylius/Component/Taxonomy/Model/Taxon.php]()
- [src/Sylius/Component/Core/Model/ChannelPricing.php]()
- [src/Sylius/Component/Core/Model/Image.php]()

---

# Page: Order Management

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rector.php](rector.php)
- [src/Sylius/Behat/Context/Domain/CartContext.php](src/Sylius/Behat/Context/Domain/CartContext.php)
- [src/Sylius/Behat/Context/Domain/ManagingOrdersContext.php](src/Sylius/Behat/Context/Domain/ManagingOrdersContext.php)
- [src/Sylius/Behat/Context/Domain/ManagingPaymentsContext.php](src/Sylius/Behat/Context/Domain/ManagingPaymentsContext.php)
- [src/Sylius/Behat/Context/Domain/ManagingPriceHistoryContext.php](src/Sylius/Behat/Context/Domain/ManagingPriceHistoryContext.php)
- [src/Sylius/Behat/Context/Domain/ManagingProductsContext.php](src/Sylius/Behat/Context/Domain/ManagingProductsContext.php)
- [src/Sylius/Behat/Context/Domain/ManagingPromotionCouponsContext.php](src/Sylius/Behat/Context/Domain/ManagingPromotionCouponsContext.php)
- [src/Sylius/Behat/Context/Domain/ManagingPromotionsContext.php](src/Sylius/Behat/Context/Domain/ManagingPromotionsContext.php)
- [src/Sylius/Behat/Context/Domain/ManagingShipmentsContext.php](src/Sylius/Behat/Context/Domain/ManagingShipmentsContext.php)
- [src/Sylius/Behat/Context/Domain/ManagingShippingMethodsContext.php](src/Sylius/Behat/Context/Domain/ManagingShippingMethodsContext.php)
- [src/Sylius/Behat/Context/Domain/NotificationContext.php](src/Sylius/Behat/Context/Domain/NotificationContext.php)
- [src/Sylius/Behat/Context/Domain/SecurityContext.php](src/Sylius/Behat/Context/Domain/SecurityContext.php)
- [src/Sylius/Behat/Context/Setup/OrderContext.php](src/Sylius/Behat/Context/Setup/OrderContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingOrdersContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingOrdersContext.php)
- [src/Sylius/Behat/Page/Admin/Order/ShowPage.php](src/Sylius/Behat/Page/Admin/Order/ShowPage.php)
- [src/Sylius/Behat/Page/Admin/Order/ShowPageInterface.php](src/Sylius/Behat/Page/Admin/Order/ShowPageInterface.php)
- [src/Sylius/Bundle/AdminBundle/Resources/config/grids/order.yml](src/Sylius/Bundle/AdminBundle/Resources/config/grids/order.yml)
- [src/Sylius/Bundle/AdminBundle/Twig/OrderUnitTaxesExtension.php](src/Sylius/Bundle/AdminBundle/Twig/OrderUnitTaxesExtension.php)
- [src/Sylius/Bundle/CoreBundle/Context/CustomerAndChannelBasedCartContext.php](src/Sylius/Bundle/CoreBundle/Context/CustomerAndChannelBasedCartContext.php)
- [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/OrderRepository.php](src/Sylius/Bundle/CoreBundle/Doctrine/ORM/OrderRepository.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Order.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Order.orm.xml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/OrderItem.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/OrderItem.orm.xml)
- [src/Sylius/Bundle/OrderBundle/Doctrine/ORM/OrderRepository.php](src/Sylius/Bundle/OrderBundle/Doctrine/ORM/OrderRepository.php)
- [src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/Adjustment.orm.xml](src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/Adjustment.orm.xml)
- [src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/Order.orm.xml](src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/Order.orm.xml)
- [src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/OrderItem.orm.xml](src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/OrderItem.orm.xml)
- [src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/OrderItemUnit.orm.xml](src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/OrderItemUnit.orm.xml)
- [src/Sylius/Component/Core/Cart/Context/ShopBasedCartContext.php](src/Sylius/Component/Core/Cart/Context/ShopBasedCartContext.php)
- [src/Sylius/Component/Core/Model/Order.php](src/Sylius/Component/Core/Model/Order.php)
- [src/Sylius/Component/Core/Model/OrderInterface.php](src/Sylius/Component/Core/Model/OrderInterface.php)
- [src/Sylius/Component/Core/Model/OrderItem.php](src/Sylius/Component/Core/Model/OrderItem.php)
- [src/Sylius/Component/Core/Model/OrderItemInterface.php](src/Sylius/Component/Core/Model/OrderItemInterface.php)
- [src/Sylius/Component/Core/Repository/OrderRepositoryInterface.php](src/Sylius/Component/Core/Repository/OrderRepositoryInterface.php)
- [src/Sylius/Component/Order/Model/AdjustableInterface.php](src/Sylius/Component/Order/Model/AdjustableInterface.php)
- [src/Sylius/Component/Order/Model/Adjustment.php](src/Sylius/Component/Order/Model/Adjustment.php)
- [src/Sylius/Component/Order/Model/AdjustmentInterface.php](src/Sylius/Component/Order/Model/AdjustmentInterface.php)
- [src/Sylius/Component/Order/Model/Order.php](src/Sylius/Component/Order/Model/Order.php)
- [src/Sylius/Component/Order/Model/OrderInterface.php](src/Sylius/Component/Order/Model/OrderInterface.php)
- [src/Sylius/Component/Order/Model/OrderItem.php](src/Sylius/Component/Order/Model/OrderItem.php)
- [src/Sylius/Component/Order/Model/OrderItemInterface.php](src/Sylius/Component/Order/Model/OrderItemInterface.php)
- [src/Sylius/Component/Order/Model/OrderItemUnit.php](src/Sylius/Component/Order/Model/OrderItemUnit.php)
- [src/Sylius/Component/Order/Model/OrderItemUnitInterface.php](src/Sylius/Component/Order/Model/OrderItemUnitInterface.php)
- [src/Sylius/Component/Order/Repository/OrderRepositoryInterface.php](src/Sylius/Component/Order/Repository/OrderRepositoryInterface.php)

</details>





## Purpose and Scope

This document describes the Order Management system in Sylius, covering the complete lifecycle of an order from cart creation through checkout to fulfillment. It includes the order entity structure, state machines, cart operations, checkout workflow, and administrative order management capabilities.

For information about Cart and Checkout specifically from the customer perspective, see [Cart and Checkout Flow](#4.3). For information about Payment processing, see [Payment and Shipping](#4.6). For information about Channel configuration, see [Channel System](#4.5).

---

## Order Entity Structure

The order entity (`Sylius\Component\Core\Model\Order`) is the central domain object that represents a customer's purchase. It aggregates order items, addresses, shipments, and payments. It extends the base order model by integrating Sylius core domain concepts such as channels, customers, promotions, and stateful checkout, payment, and shipping states.

### Core Order Components

```mermaid
graph TB
    Order["Order<br/>(Sylius\Component\Core\Model\Order)"]
    OrderItem["OrderItem<br/>(Sylius\Component\Core\Model\OrderItem)"]
    Address["Address<br/>(Sylius\Component\Core\Model\Address)"]
    Payment["Payment<br/>(Sylius\Component\Core\Model\Payment)"]
    Shipment["Shipment<br/>(Sylius\Component\Core\Model\Shipment)"]
    Customer["Customer<br/>(Sylius\Component\Core\Model\Customer)"]
    Channel["Channel<br/>(Sylius\Component\Core\Model\Channel)"]
    ProductVariant["ProductVariant<br/>(Sylius\Component\Core\Model\ProductVariant)"]
    
    Order -->|"has many"| OrderItem
    Order -->|"has one (shipping)"| Address
    Order -->|"has one (billing)"| Address
    Order -->|"has many"| Payment
    Order -->|"has many"| Shipment
    Order -->|"belongs to"| Customer
    Order -->|"placed in"| Channel
    OrderItem -->|"contains"| ProductVariant
    OrderItem -->|"belongs to"| Order
```

### Key Order Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `number` | string | Unique order number generated post-checkout completion |
| `tokenValue` | string | Random token for cart and order access |
| `checkoutState` | string | Tracks checkout step state (`cart`, `addressed`, `shipping_selected`, `payment_selected`, `completed`) |
| `state` | string | Overall order fulfillment state (`new`, `fulfilled`, `cancelled`) |
| `paymentState` | string | Payment status (e.g., `awaiting_payment`, `paid`, `refunded`) |
| `shippingState` | string | Shipping status (e.g., `ready`, `shipped`, `returned`) |
| `currencyCode` | string | Currency code used for prices |
| `localeCode` | string | Locale code used during checkout |
| `channel` | Channel | Sales channel where the order was placed |
| `customer` | Customer | Customer who placed the order |
| `items` | Collection of OrderItem | Individual items within the order |
| `payments` | Collection of Payment | Payment records associated with the order |
| `shipments` | Collection of Shipment | Shipping records associated with the order |
| `shippingAddress` | Address | Shipping address associated with the order |
| `billingAddress` | Address | Billing address associated with the order |
| `itemsTotal` | int | Sum of item prices (in smallest currency unit) |
| `total` | int | Final total including shipping, taxes, and adjustments |
| `checkoutCompletedAt` | DateTime | Timestamp when checkout was completed |
| `createdByGuest` | bool | Indicates whether the order was placed by a guest |

### OrderItem Structure

An order item (`Sylius\Component\Core\Model\OrderItem`) associates a specific product variant with quantity, unit price, and adjustments such as discounts and taxes.

| Attribute | Description |
|-----------|-------------|
| `variant` | The product variant being ordered |
| `productName` | Cached product name for historical reference |
| `variantName` | Cached variant name for historical reference |
| `quantity` | Quantity of this variant in the order |
| `unitPrice` | Price per single unit (in smallest currency unit) |
| `total` | Price total for this order item line (quantity × unit price) |
| `taxTotal` | Tax sum associated with this order item including units and adjustments |

**Sources:**  
- [src/Sylius\Component\Core\Model\Order.php:31-181]()  
- [src/Sylius\Component\Core\Model\OrderItem.php:21-155]()  
- [src/Sylius\Bundle\CoreBundle\Resources\config\doctrine\model\Order.orm.xml:8-99]()  
- [src/Sylius\Behat\Context\Setup\OrderContext.php:56-139]()

---

## Order Lifecycle and State Machines

Sylius employs several state machines to model the order lifecycle, ensuring each transition enforces business rules and consistency.

### Order Checkout State Machine

The checkout process is governed by the `sylius_order_checkout` state machine. It models the progression from an empty cart to a finalized order.

```mermaid
stateDiagram-v2
    [*] --> "cart": Order created
    "cart" --> "addressed": TRANSITION_ADDRESS<br/>(UpdateCart command)
    "addressed" --> "shipping_selected": TRANSITION_SELECT_SHIPPING<br/>(ChooseShippingMethod command)
    "shipping_selected" --> "payment_selected": TRANSITION_SELECT_PAYMENT<br/>(ChoosePaymentMethod command)
    "payment_selected" --> "completed": TRANSITION_COMPLETE<br/>(CompleteOrder command)
    "completed" --> [*]
    
    note right of "cart"
        OrderCheckoutStates::STATE_CART
    end note
    
    note right of "addressed"
        OrderCheckoutStates::STATE_ADDRESSED
    end note
    
    note right of "shipping_selected"
        OrderCheckoutStates::STATE_SHIPPING_SELECTED
    end note
    
    note right of "payment_selected"
        OrderCheckoutStates::STATE_PAYMENT_SELECTED
    end note
    
    note right of "completed"
        OrderCheckoutStates::STATE_COMPLETED
    end note
```

| State | Constant | Description |
|-------|----------|-------------|
| Cart | `OrderCheckoutStates::STATE_CART` | Initial cart state |
| Addressed | `OrderCheckoutStates::STATE_ADDRESSED` | Addresses set |
| Shipping Selected | `OrderCheckoutStates::STATE_SHIPPING_SELECTED` | Shipping method selected |
| Payment Selected | `OrderCheckoutStates::STATE_PAYMENT_SELECTED` | Payment method selected |
| Completed | `OrderCheckoutStates::STATE_COMPLETED` | Successful checkout |

### Other State Machines Impacting the Order

- **Order State Machine (`sylius_order`)**: Manages fulfillment states like `new`, `fulfilled`, `cancelled`.
- **Payment State Machine (`sylius_payment`)**: Tracks payment lifecycle states (e.g., `new`, `processing`, `completed`, `failed`).
- **Shipment State Machine (`sylius_shipment`)**: Manages shipment states (e.g., `ready`, `shipped`, `returned`).

Transitions between states are triggered by commands and validated by the state machine system.

**Sources:**  
- [src/Sylius\Behat\Context\Setup\OrderContext.php:56-78]()  
- [src/Sylius\Behat\Context\Api\Shop\CheckoutContext.php:50-54]()  

---

## Cart Operations

The cart is represented as an order in the `cart` checkout state. Cart operations are implemented as commands processed through Symfony Messenger command bus, triggering handlers that manipulate order entities and perform validations.

### Cart Command Flow

```mermaid
graph LR
    Client["API Client / Shop UI"]
    
    PickupCart["PickupCart<br/>Command"]
    AddItem["AddItemToCart<br/>Command"]
    ChangeQty["ChangeItemQuantityInCart<br/>Command"]
    RemoveItem["RemoveItemFromCart<br/>Command"]
    
    PickupHandler["PickupCartHandler"]
    AddItemHandler["AddItemToCartHandler"]
    ChangeQtyHandler["ChangeItemQuantityInCartHandler"]
    RemoveItemHandler["RemoveItemFromCartHandler"]
    
    OrderRepo["sylius.repository.order"]
    OrderFactory["sylius.factory.order"]
    OrderItemFactory["sylius.factory.order_item"]
    OrderModifier["sylius.modifier.order"]
    ItemQuantityModifier["sylius.modifier.order_item_quantity"]
    
    Client -->|"POST /shop/orders"| PickupCart
    Client -->|"POST /orders/{token}/items"| AddItem
    Client -->|"PATCH /order-items/{id}"| ChangeQty
    Client -->|"DELETE /order-items/{id}"| RemoveItem
    
    PickupCart --> PickupHandler
    AddItem --> AddItemHandler
    ChangeQty --> ChangeQtyHandler
    RemoveItem --> RemoveItemHandler
    
    PickupHandler --> OrderFactory
    PickupHandler --> OrderRepo
    AddItemHandler --> OrderItemFactory
    AddItemHandler --> OrderModifier
    ChangeQtyHandler --> ItemQuantityModifier
    ChangeQtyHandler --> OrderProcessor["sylius.order_processing.order_processor"]
    RemoveItemHandler --> OrderModifier
```

### Key Cart Operations

#### Pickup Cart

Creates a new empty cart order for a customer and channel, generating a unique token.

- **Handler:** `PickupCartHandler`
- **Process:** Uses order factory, associates channel and customer, generates token, persists order.

#### Add Item to Cart

Adds a product variant to the current cart with specified quantity.

- **Handler:** `AddItemToCartHandler`
- **Process:** Fetches product variant, creates order item via factory, assigns quantity via modifier, adds item to order with order modifier.

#### Change Item Quantity

Updates quantity for existing order item in the cart.

- **Handler:** `ChangeItemQuantityInCartHandler`
- **Process:** Modifies order item quantity via modifier, recalculates order totals via order processor.

#### Remove Item from Cart

Removes an item from the cart order.

- **Handler:** `RemoveItemFromCartHandler`
- **Process:** Removes order item from order and recalculates totals.

**Sources:**  
- [src/Sylius\Behat\Context\Api\Shop\CartContext.php:38-240]()  
- [src/Sylius\Bundle\ApiBundle\Resources\config\services\command_handlers.xml:1-120]()  

---

## Checkout Flow

Checkout transitions the order through addressing, shipping, payment selection, and completion steps, each enforced by commands and the corresponding state machine transitions.

### Checkout Command Flow

```mermaid
sequenceDiagram
    participant Client
    participant CommandBus as sylius.command_bus
    participant UpdateHandler as UpdateCartHandler
    participant ShippingHandler as ChooseShippingMethodHandler
    participant PaymentHandler as ChoosePaymentMethodHandler
    participant CompleteHandler as CompleteOrderHandler
    participant StateMachine as sylius_abstraction.state_machine
    participant OrderRepo as sylius.repository.order
    
    Note over Client,OrderRepo: Step 1: Address Order
    Client->>CommandBus: UpdateCart command
    CommandBus->>UpdateHandler: handle
    UpdateHandler->>OrderRepo: Find order by token
    UpdateHandler->>StateMachine: apply(TRANSITION_ADDRESS)
    
    Note over Client,OrderRepo: Step 2: Choose Shipping Method
    Client->>CommandBus: ChooseShippingMethod command
    CommandBus->>ShippingHandler: handle
    ShippingHandler->>OrderRepo: Find order by token
    ShippingHandler->>StateMachine: apply(TRANSITION_SELECT_SHIPPING)
    
    Note over Client,OrderRepo: Step 3: Choose Payment Method
    Client->>CommandBus: ChoosePaymentMethod command
    CommandBus->>PaymentHandler: handle
    PaymentHandler->>OrderRepo: Find order by token
    PaymentHandler->>StateMachine: apply(TRANSITION_SELECT_PAYMENT)
    
    Note over Client,OrderRepo: Step 4: Complete Order
    Client->>CommandBus: CompleteOrder command
    CommandBus->>CompleteHandler: handle
    CompleteHandler->>OrderRepo: Find order by token
    CompleteHandler->>StateMachine: apply(TRANSITION_COMPLETE)
    CompleteHandler->>CommandBus: Dispatch SendOrderConfirmation
```

### Step Commands Summary

| Step | Command | Handler | Description |
|-------|---------|---------|-------------|
| Address | `UpdateCart` | `UpdateCartHandler` | Applies billing and shipping addresses, email, and coupon |
| Shipping | `ChooseShippingMethod` | `ChooseShippingMethodHandler` | Sets shipping method for shipment |
| Payment | `ChoosePaymentMethod` | `ChoosePaymentMethodHandler` | Associates payment method with payment |
| Completion | `CompleteOrder` | `CompleteOrderHandler` | Finalizes checkout and transitions order to completed |

**Sources:**  
- [src/Sylius\Behat\Context\Api\Shop\CheckoutContext.php:78-578]()  
- [src/Sylius\Bundle\ApiBundle\Resources\config\services\command_handlers.xml:60-100]()  

---

## Order Management (Admin Interface)

The Sylius Admin interface provides comprehensive order management features, enabling order browsing, detailed inspection, payment and shipment processing, and administrative actions.

### Admin Order Interaction Diagram

```mermaid
graph TB
    AdminUI["Admin UI<br/>(ManagingOrdersContext)"]
    
    IndexPage["IndexPage<br/>Browse Orders (IndexPageInterface)"]
    ShowPage["ShowPage<br/>Order Details (ShowPageInterface)"]
    UpdatePage["UpdatePage<br/>Modify Order (UpdatePageInterface)"]
    
    ViewOps["View Operations"]
    PaymentOps["Payment Actions"]
    ShipmentOps["Shipment Actions"]
    AddressOps["Address Modification"]
    EmailOps["Email Resending"]
    
    ViewDetails["View order summary"]
    ViewCustomer["View customer info"]
    ViewItems["View order items"]
    ViewTotals["View pricing and totals"]
    
    MarkPaid["Mark payment as paid"]
    MarkRefunded["Mark payment as refunded"]
    
    Ship["Ship order"]
    TrackingCode["Specify tracking code"]
    
    ChangeAddress["Change billing/shipping country"]
    
    ResendConfirm["Resend order confirmation email"]
    ResendShipment["Resend shipment confirmation email"]
    
    AdminUI --> IndexPage
    AdminUI --> ShowPage
    AdminUI --> UpdatePage
    
    ShowPage --> ViewOps
    ShowPage --> PaymentOps
    ShowPage --> ShipmentOps
    ShowPage --> EmailOps
    
    ViewOps --> ViewDetails
    ViewOps --> ViewCustomer
    ViewOps --> ViewItems
    ViewOps --> ViewTotals
    
    PaymentOps --> MarkPaid
    PaymentOps --> MarkRefunded
    
    ShipmentOps --> Ship
    ShipmentOps --> TrackingCode
    
    UpdatePage --> AddressOps
    AddressOps --> ChangeAddress
    
    EmailOps --> ResendConfirm
    EmailOps --> ResendShipment
```

### Admin Order Pages and Features

- **Order Index Page** (`IndexPageInterface`): Filter and sort orders by date, channel, shipping method, currency, total amount, products, variants, and customers.
- **Order Show Page** (`ShowPageInterface`): Display detailed order information including customer, addresses, items, payments, shipments, taxes, promotions, and totals.
- **Order Update Page** (`UpdatePageInterface`): Change order addresses and basic information.

### Order Actions

- **Mark Payment as Paid:** Completes the last payment for an order; triggers payment state transition.
- **Mark Payment as Refunded:** Refunds the last payment for an order.
- **Ship Order:** Marks the shipment as shipped; sets tracking code if specified.
- **Resend Confirmation Emails:** Allows re-sending of order or shipment confirmation emails.

**Sources:**  
- [src/Sylius\Behat\Context\Ui\Admin\ManagingOrdersContext.php:35-153]()  
- [src/Sylius\Behat\Page\Admin\Order\ShowPage.php:26-170]()  
- [src/Sylius\Behat\Page\Admin\Order\ShowPageInterface.php:19-134]()  

---

## API Resources and Serialization

The Order entity is exposed through the API Platform with multiple serialization groups to control data revealed in different contexts (admin vs. shop cart vs. completed order for account).

### API Endpoints Overview

| Endpoint | Method | Purpose | Serialization Context |
|----------|--------|---------|-----------------------|
| `/api/v2/admin/orders` | GET | List orders (Admin) | `sylius:admin:order:index` |
| `/api/v2/admin/orders/{id}` | GET | Show order (Admin) | `sylius:admin:order:show` |
| `/api/v2/shop/orders` | POST | Create cart (Pickup) | - |
| `/api/v2/shop/orders/{tokenValue}` | GET | Show cart | `sylius:shop:cart:show` |
| `/api/v2/shop/orders/{tokenValue}` | PATCH | Update cart (Address) | - |
| `/api/v2/shop/orders/{tokenValue}/items` | POST | Add item to cart | - |
| `/api/v2/shop/orders/{tokenValue}/complete` | PATCH | Complete checkout | - |
| `/api/v2/shop/account/orders` | GET | List customer orders | `sylius:shop:order:index` |
| `/api/v2/shop/account/orders/{tokenValue}` | GET | Show completed order | `sylius:shop:order:account:show` |

### Serialization Groups Detail

- **Admin Context (`sylius:admin:order:index`, `sylius:admin:order:show`):** Exposes comprehensive details including all payments, shipments, addresses, customer, promotions, and internal statuses.
- **Shop Cart Context (`sylius:shop:cart:show`):** Shows tokenized cart access, order items, totals, customer info if logged in, and shipment and payment details in a simplified form.
- **Shop Account Context (`sylius:shop:order:index`, `sylius:shop:order:account:show`):** Presents completed orders with appropriate customer visibility and full details.

### Order Item Serialization

Order items expose key fields such as quantity, product and variant names, unit price, discounted price, subtotal, and units for inventory tracking.

**Sources:**  
- [src/Sylius\Bundle\ApiBundle\Resources\config\serialization\Order.xml:1-150]()  
- [src/Sylius\Bundle\ApiBundle\Resources\config\serialization\OrderItem.xml:18-120]()  

---

## Validation and Business Rules

Sylius validates order data and state transitions extensively to maintain business and data integrity.

### Cart Validation

- **Adding Items:**
  - Validator: `AddingEligibleProductVariantToCartValidator`
  - Checks product variant existence, availability in channel, stock presence, and enabled status.

- **Changing Quantity:**
  - Validator: `ChangedItemQuantityInCartValidator`
  - Ensures quantity is valid and stock suffices.
  - Confirm order in cart state.

### Checkout Validation

- **Address Validation (`CorrectOrderAddressValidator`):**
  - Valid country and province.
  - Ensures addresses do not exist without a country.

- **Shipping Method Validation:**
  - Validators: `OrderShippingMethodEligibilityValidator` and `ChosenShippingMethodEligibilityValidator`
  - Verify shipping method existence and applicability.
  - Check shipping address presence.

- **Payment Method Validation:**
  - Validators: `OrderPaymentMethodEligibilityValidator` and `ChosenPaymentMethodEligibilityValidator`
  - Confirm payment method existence, availability, currency support.
  - Restrictions on cancelled orders.

- **Checkout Completion Validation:**
  - Validator: `CheckoutCompletionValidator`
  - Requires non-empty order, all steps completed, and valid state transition.

### Order Business Rules Enforced via Validators

- Ensuring non-empty orders before processing (`OrderNotEmptyValidator`)
- Product availability and eligibility (`OrderProductEligibilityValidator`)
- Inventory availability checked against inventory systems (`OrderItemAvailabilityValidator`)

**Sources:**  
- [src/Sylius\Bundle\ApiBundle\Resources\config\services\validator.xml:20-140]()  
- [src/Sylius\Bundle\ApiBundle\Resources\translations\validators.en.yaml:1-54]()  
- [src/Sylius\Behat\Context\Api\Shop\CartContext.php:296-304]()  

---

## Key Services and Dependencies

### Repositories

- `sylius.repository.order` (`OrderRepositoryInterface`): Core order persistence and query mechanisms.
- `sylius.repository.order_item`: Handles order items.
- `sylius.repository.shipment`: Shipment data operations.
- `sylius.repository.payment`: Payment data operations.

### Factories

- `sylius.factory.order`
- `sylius.factory.order_item`
- `sylius.factory.address`
- `sylius.factory.shipment`
- `sylius.factory.customer`

### Modifiers and Processors

- `sylius.modifier.order`: Add/remove order items, update order structure.
- `sylius.modifier.order_item_quantity`: Update order item quantities.
- `sylius.order_processing.order_processor`: Handles recalculation of totals, taxes, and promotions.

### State Machine

- `sylius_abstraction.state_machine` (`StateMachineInterface`): Manages transitions across order lifecycle, associated payment, and shipment states.

### Message Bus

- `sylius.command_bus`: Dispatches command messages for order operations with transaction and validation logic.

**Sources:**  
- [src/Sylius\Bundle\ApiBundle\Resources\config\services\command_handlers.xml]()  
- [src/Sylius\Behat\Context\Setup\OrderContext.php:56-88]()  
- [src/Sylius\Bundle\CoreBundle\Doctrine\ORM\OrderRepository.php:39-188]()  

---

# Appendix: Mapping Natural Language Concepts to Code Entities

### Order Domain Concepts to Code

```mermaid
graph TD
    OrderConcept[/"Order"/] -->|Mapped to| OrderClass["Sylius\Component\Core\Model\Order"]
    OrderConcept -->|Has Item Entities| OrderItemClass["Sylius\Component\Core\Model\OrderItem"]
    OrderConcept -->|Belongs To| CustomerClass["Sylius\Component\Core\Model\Customer"]
    OrderConcept -->|Placed In| ChannelClass["Sylius\Component\Core\Model\Channel"]
    OrderConcept -->|Has Payment Entities| PaymentClass["Sylius\Component\Core\Model\Payment"]
    OrderConcept -->|Has Addresses| AddressClass["Sylius\Component\Core\Model\Address"]
    OrderConcept -->|Has Shipment Entities| ShipmentClass["Sylius\Component\Core\Model\Shipment"]

    StateMachineConcept["Order Lifecycle State Machine"] -->|Implemented by| CheckoutStateMachine["sylius_order_checkout"]
    StateMachineConcept -->|Interface with| StateMachineInterface["Sylius\Abstraction\StateMachine\StateMachineInterface"]

    AdminManagementConcept["Admin Order Management"] -->|Implemented by UI Context| ManagingOrdersContext["Sylius\Behat\Context\Ui\Admin\ManagingOrdersContext"]
    AdminManagementConcept -->|Uses Pages| AdminShowPage["Sylius\Behat\Page\Admin\Order\ShowPageInterface"]
    AdminManagementConcept -->|Uses Pages| AdminIndexPage["Sylius\Behat\Page\Admin\Order\IndexPageInterface"]

    ValidationConcept["Order Validation"] -->|Validators configured in| ValidatorConfig["API Bundle Validator XML"]
```

### Commands and Handlers Correspondence

```mermaid
graph TD
    Command["Order Command (e.g., AddItemToCart)"] -->|Handled By| Handler["AddItemToCartHandler"]
    Command -->|Dispatched on| CommandBus["sylius.command_bus"]

    Handler -->|Uses| OrderRepository["sylius.repository.order"]
    Handler -->|Creates| FactoryOrderItem["sylius.factory.order_item"]
    Handler -->|Modifies| ModifierOrder["sylius.modifier.order"]
    Handler -->|Dispatches| StateMachineInterface["sylius_abstraction.state_machine"]

    CheckoutCommand["Checkout Commands (UpdateCart, ChooseShippingMethod, CompleteOrder)"] -->|Handled By| CheckoutHandlers["Corresponding Command Handlers in API Bundle"]

    AdminUI["Admin UI"] -->|Calls| ShowPageMethods["ShowPage Interface Methods (shipOrder, completeOrderLastPayment)"]
```

---

**Sources:**  
- [src/Sylius\Component\Core\Model\Order.php]()  
- [src/Sylius\Component\Core\Model\OrderItem.php]()  
- [src/Sylius\Behat\Context\Ui\Admin\ManagingOrdersContext.php]()  
- [src/Sylius\Behat\Page\Admin\Order\ShowPage.php]()  
- [src/Sylius\Bundle\ApiBundle\Resources\config\services\command_handlers.xml]()  
- [src/Sylius\Behat\Context\Setup\OrderContext.php]()  
- [src/Sylius\Behat\Context\Api\Shop\CheckoutContext.php]()  
- [src/Sylius\Bundle\CoreBundle\Doctrine\ORM\OrderRepository.php]()

---

# Page: Cart and Checkout Flow

# Cart and Checkout Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/console](bin/console)
- [public/index.php](public/index.php)
- [src/Kernel.php](src/Kernel.php)
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php](src/Sylius/Behat/Context/Api/Shop/CartContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ChannelContext.php](src/Sylius/Behat/Context/Api/Shop/ChannelContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php](src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CustomerContext.php](src/Sylius/Behat/Context/Api/Shop/CustomerContext.php)
- [src/Sylius/Behat/Context/Api/Shop/HomepageContext.php](src/Sylius/Behat/Context/Api/Shop/HomepageContext.php)
- [src/Sylius/Behat/Context/Api/Shop/OrderContext.php](src/Sylius/Behat/Context/Api/Shop/OrderContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ProductContext.php](src/Sylius/Behat/Context/Api/Shop/ProductContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ProductVariantContext.php](src/Sylius/Behat/Context/Api/Shop/ProductVariantContext.php)
- [src/Sylius/Behat/Context/Api/Shop/RegistrationContext.php](src/Sylius/Behat/Context/Api/Shop/RegistrationContext.php)
- [src/Sylius/Behat/Context/Setup/CartContext.php](src/Sylius/Behat/Context/Setup/CartContext.php)
- [src/Sylius/Behat/Context/Setup/CurrencyContext.php](src/Sylius/Behat/Context/Setup/CurrencyContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/CartContext.php](src/Sylius/Behat/Context/Ui/Shop/CartContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/Checkout/CheckoutAddressingContext.php](src/Sylius/Behat/Context/Ui/Shop/Checkout/CheckoutAddressingContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/Checkout/CheckoutCompleteContext.php](src/Sylius/Behat/Context/Ui/Shop/Checkout/CheckoutCompleteContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/Checkout/CheckoutPaymentContext.php](src/Sylius/Behat/Context/Ui/Shop/Checkout/CheckoutPaymentContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/Checkout/CheckoutShippingContext.php](src/Sylius/Behat/Context/Ui/Shop/Checkout/CheckoutShippingContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/CheckoutContext.php](src/Sylius/Behat/Context/Ui/Shop/CheckoutContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/CurrencyContext.php](src/Sylius/Behat/Context/Ui/Shop/CurrencyContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/ProductContext.php](src/Sylius/Behat/Context/Ui/Shop/ProductContext.php)
- [src/Sylius/Behat/Page/Shop/Cart/SummaryPage.php](src/Sylius/Behat/Page/Shop/Cart/SummaryPage.php)
- [src/Sylius/Behat/Page/Shop/Cart/SummaryPageInterface.php](src/Sylius/Behat/Page/Shop/Cart/SummaryPageInterface.php)
- [src/Sylius/Behat/Page/Shop/Checkout/AddressPage.php](src/Sylius/Behat/Page/Shop/Checkout/AddressPage.php)
- [src/Sylius/Behat/Page/Shop/Checkout/AddressPageInterface.php](src/Sylius/Behat/Page/Shop/Checkout/AddressPageInterface.php)
- [src/Sylius/Behat/Page/Shop/Checkout/CompletePage.php](src/Sylius/Behat/Page/Shop/Checkout/CompletePage.php)
- [src/Sylius/Behat/Page/Shop/Checkout/CompletePageInterface.php](src/Sylius/Behat/Page/Shop/Checkout/CompletePageInterface.php)
- [src/Sylius/Behat/Page/Shop/Checkout/SelectPaymentPage.php](src/Sylius/Behat/Page/Shop/Checkout/SelectPaymentPage.php)
- [src/Sylius/Behat/Page/Shop/Checkout/SelectPaymentPageInterface.php](src/Sylius/Behat/Page/Shop/Checkout/SelectPaymentPageInterface.php)
- [src/Sylius/Behat/Page/Shop/Checkout/SelectShippingPage.php](src/Sylius/Behat/Page/Shop/Checkout/SelectShippingPage.php)
- [src/Sylius/Behat/Page/Shop/Checkout/SelectShippingPageInterface.php](src/Sylius/Behat/Page/Shop/Checkout/SelectShippingPageInterface.php)
- [src/Sylius/Behat/Page/Shop/Product/IndexPage.php](src/Sylius/Behat/Page/Shop/Product/IndexPage.php)
- [src/Sylius/Behat/Page/Shop/Product/IndexPageInterface.php](src/Sylius/Behat/Page/Shop/Product/IndexPageInterface.php)
- [src/Sylius/Behat/Page/Shop/Product/ShowPage.php](src/Sylius/Behat/Page/Shop/Product/ShowPage.php)
- [src/Sylius/Behat/Page/Shop/Product/ShowPageInterface.php](src/Sylius/Behat/Page/Shop/Product/ShowPageInterface.php)
- [src/Sylius/Behat/Service/AutocompleteHelper.php](src/Sylius/Behat/Service/AutocompleteHelper.php)
- [src/Sylius/Behat/Service/DriverHelper.php](src/Sylius/Behat/Service/DriverHelper.php)
- [src/Sylius/Bundle/AdminBundle/test/src/Kernel.php](src/Sylius/Bundle/AdminBundle/test/src/Kernel.php)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ChannelPricing.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ChannelPricing.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/AddProductReview.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/AddProductReview.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Payment.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Payment.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PaymentMethod.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PaymentMethod.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductReview.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductReview.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariantTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariantTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Shipment.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Shipment.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethod.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethod.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethodTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethodTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml](src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml)
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibility.php](src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibility.php)
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibilityValidator.php](src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibilityValidator.php)
- [src/Sylius/Bundle/CoreBundle/Controller/OrderController.php](src/Sylius/Bundle/CoreBundle/Controller/OrderController.php)
- [src/Sylius/Bundle/CoreBundle/Form/Type/Checkout/AddressType.php](src/Sylius/Bundle/CoreBundle/Form/Type/Checkout/AddressType.php)
- [src/Sylius/Bundle/OrderBundle/Controller/OrderController.php](src/Sylius/Bundle/OrderBundle/Controller/OrderController.php)
- [src/Sylius/Bundle/ShopBundle/Resources/config/routing.yml](src/Sylius/Bundle/ShopBundle/Resources/config/routing.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/config/routing/cart.yml](src/Sylius/Bundle/ShopBundle/Resources/config/routing/cart.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/config/routing/checkout.yml](src/Sylius/Bundle/ShopBundle/Resources/config/routing/checkout.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/config/routing/order.yml](src/Sylius/Bundle/ShopBundle/Resources/config/routing/order.yml)
- [tests/Api/Admin/ProductVariantsTest.php](tests/Api/Admin/ProductVariantsTest.php)
- [tests/Api/DataFixtures/ORM/product/product_review.yaml](tests/Api/DataFixtures/ORM/product/product_review.yaml)

</details>



## Purpose and Scope

This document describes the cart and checkout system in Sylius, covering how customers create and manage shopping carts, then progress through a multi-step checkout process to complete their order. The system implements a CQRS-inspired architecture where cart and checkout operations are executed through command handlers, and order state is managed via a state machine.

For information about order management after checkout completion, see [Order Management](#4.2). For promotion system integration with carts, see [Promotion System](#4.4). For payment processing details, see [Payment and Shipping](#4.6).

## Checkout State Machine

The checkout process is governed by a state machine that enforces the sequential progression of an order from cart to completed state. The order must pass through specific states in a defined sequence.

**Checkout State Progression**

```mermaid
stateDiagram-v2
    [*] --> cart: PickupCart
    cart --> addressed: TRANSITION_ADDRESS
    addressed --> shipping_selected: TRANSITION_SELECT_SHIPPING
    addressed --> shipping_skipped: TRANSITION_SKIP_SHIPPING
    shipping_selected --> payment_selected: TRANSITION_SELECT_PAYMENT
    shipping_selected --> payment_skipped: TRANSITION_SKIP_PAYMENT
    shipping_skipped --> payment_selected: TRANSITION_SELECT_PAYMENT
    shipping_skipped --> payment_skipped: TRANSITION_SKIP_PAYMENT
    payment_selected --> completed: TRANSITION_COMPLETE
    payment_skipped --> completed: TRANSITION_COMPLETE
    completed --> [*]
    
    note right of cart
        OrderCheckoutStates::STATE_CART
        Customer can modify items
    end note
    
    note right of addressed
        OrderCheckoutStates::STATE_ADDRESSED
        Address information collected
    end note
    
    note right of shipping_selected
        OrderCheckoutStates::STATE_SHIPPING_SELECTED
        Shipping method chosen
    end note
    
    note right of payment_selected
        OrderCheckoutStates::STATE_PAYMENT_SELECTED
        Payment method chosen
    end note
    
    note right of completed
        OrderCheckoutStates::STATE_COMPLETED
        Order finalized, cart locked
    end note
```

Sources:
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:50-54]()
- [src/Sylius/Component/Core/OrderCheckoutStates.php:20-24]()

## Cart Management Operations

The cart system allows customers to create a cart, add products, modify quantities, and remove items before proceeding to checkout.

**Cart Operation Commands and Handlers**

```mermaid
graph LR
    subgraph "Cart Commands"
        PickupCart["PickupCart<br/>tokenValue, localeCode"]
        AddItemToCart["AddItemToCart<br/>productVariantCode, quantity"]
        ChangeQuantity["ChangeItemQuantityInCart<br/>orderItemId, quantity"]
        RemoveItem["RemoveItemFromCart<br/>orderItemId"]
        BlameCart["BlameCart<br/>shopUserId, orderTokenValue"]
    end
    
    subgraph "Command Handlers"
        PickupHandler["PickupCartHandler<br/>sylius_api.command_handler.cart.pickup_cart"]
        AddItemHandler["AddItemToCartHandler<br/>sylius_api.command_handler.cart.add_item_to_cart"]
        ChangeQtyHandler["ChangeItemQuantityInCartHandler<br/>sylius_api.command_handler.cart.change_item_quantity_in_cart"]
        RemoveHandler["RemoveItemFromCartHandler<br/>sylius_api.command_handler.cart.remove_item_from_cart"]
        BlameHandler["BlameCartHandler<br/>sylius_api.command_handler.cart.blame_cart"]
    end
    
    subgraph "Services"
        OrderFactory["sylius.factory.order"]
        OrderRepository["sylius.repository.order"]
        OrderModifier["sylius.modifier.order"]
        OrderProcessor["sylius.order_processing.order_processor"]
        ProductVariantRepo["sylius.repository.product_variant"]
    end
    
    PickupCart --> PickupHandler
    AddItemToCart --> AddItemHandler
    ChangeQuantity --> ChangeQtyHandler
    RemoveItem --> RemoveHandler
    BlameCart --> BlameHandler
    
    PickupHandler --> OrderFactory
    PickupHandler --> OrderRepository
    
    AddItemHandler --> ProductVariantRepo
    AddItemHandler --> OrderModifier
    AddItemHandler --> OrderRepository
    
    ChangeQtyHandler --> OrderProcessor
    
    RemoveHandler --> OrderModifier
    
    BlameHandler --> OrderRepository
    BlameHandler --> OrderProcessor
```

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:30-58]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:108-128]()

### Cart Pickup

Cart creation is initiated by the `PickupCart` command, which creates a new order entity with a unique token.

**Key Components:**
- **Handler:** `Sylius\Bundle\ApiBundle\CommandHandler\Cart\PickupCartHandler`
- **Command:** `Sylius\Bundle\ApiBundle\Command\Cart\PickupCart`
- **Token Length:** Configured via `sylius_core.order_token_length` parameter

The handler generates a random token using `sylius.random_generator`, creates an order in the `STATE_CART` state, associates it with the specified channel, and persists it to the database.

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:30-39]()
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php:239-250]()

### Adding Items to Cart

Products are added to the cart by specifying a product variant code and quantity.

**Key Components:**
- **Handler:** `Sylius\Bundle\ApiBundle\CommandHandler\Cart\AddItemToCartHandler`
- **Command:** `Sylius\Bundle\ApiBundle\Command\Cart\AddItemToCart`
- **Services Used:**
  - `sylius.repository.order` - Retrieves cart by token
  - `sylius.repository.product_variant` - Resolves product variant
  - `sylius.factory.order_item` - Creates order item entity
  - `sylius.modifier.order` - Adds item to order
  - `sylius.modifier.order_item_quantity` - Sets quantity

The handler validates that the product variant exists, creates an `OrderItem` entity, sets the quantity, and adds it to the order using the order modifier.

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:41-48]()
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php:90-126]()

### Modifying Item Quantity

Customers can change the quantity of items already in their cart.

**Key Components:**
- **Handler:** `Sylius\Bundle\ApiBundle\CommandHandler\Cart\ChangeItemQuantityInCartHandler`
- **Command:** `Sylius\Bundle\ApiBundle\Command\Cart\ChangeItemQuantityInCart`
- **Validator:** `ChangedItemQuantityInCartValidator` - Ensures sufficient stock

The handler retrieves the order item, modifies its quantity using `sylius.modifier.order_item_quantity`, and triggers order recalculation via `sylius.order_processing.order_processor`.

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:108-113]()
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php:207-215]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:90-98]()

### Removing Items

Items can be removed from the cart completely.

**Key Components:**
- **Handler:** `Sylius\Bundle\ApiBundle\CommandHandler\Cart\RemoveItemFromCartHandler`
- **Command:** `Sylius\Bundle\ApiBundle\Command\Cart\RemoveItemFromCart`

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:50-54]()
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php:217-231]()

### Cart Blaming

When an anonymous user logs in, their cart is associated with their user account through cart blaming.

**Key Components:**
- **Handler:** `Sylius\Bundle\ApiBundle\CommandHandler\Cart\BlameCartHandler`
- **Listener:** `Sylius\Bundle\ApiBundle\EventListener\ApiCartBlamerListener`
- **Event:** `Symfony\Component\Security\Http\Event\LoginSuccessEvent`

The `ApiCartBlamerListener` triggers cart blaming on successful login, dispatching a `BlameCart` command that associates the order with the authenticated shop user and reprocesses the order.

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services.xml:38-43]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:123-128]()

## Checkout Process

The checkout process consists of four sequential steps: addressing, shipping selection, payment selection, and order completion. Each step is handled by a dedicated command handler.

**Checkout Command Flow**

```mermaid
sequenceDiagram
    participant Client
    participant CommandBus as sylius.command_bus
    participant UpdateCart as UpdateCartHandler
    participant ChooseShipping as ChooseShippingMethodHandler
    participant ChoosePayment as ChoosePaymentMethodHandler
    participant CompleteOrder as CompleteOrderHandler
    participant StateMachine as sylius_abstraction.state_machine
    participant EventBus as sylius.event_bus
    
    Client->>CommandBus: UpdateCart(address, email, coupon)
    CommandBus->>UpdateCart: handle()
    UpdateCart->>StateMachine: apply(TRANSITION_ADDRESS)
    StateMachine-->>UpdateCart: STATE_ADDRESSED
    UpdateCart-->>Client: Order addressed
    
    Client->>CommandBus: ChooseShippingMethod(shippingMethodCode)
    CommandBus->>ChooseShipping: handle()
    ChooseShipping->>StateMachine: apply(TRANSITION_SELECT_SHIPPING)
    StateMachine-->>ChooseShipping: STATE_SHIPPING_SELECTED
    ChooseShipping-->>Client: Shipping method selected
    
    Client->>CommandBus: ChoosePaymentMethod(paymentMethodCode)
    CommandBus->>ChoosePayment: handle()
    ChoosePayment->>StateMachine: apply(TRANSITION_SELECT_PAYMENT)
    StateMachine-->>ChoosePayment: STATE_PAYMENT_SELECTED
    ChoosePayment-->>Client: Payment method selected
    
    Client->>CommandBus: CompleteOrder(notes)
    CommandBus->>CompleteOrder: handle()
    CompleteOrder->>StateMachine: apply(TRANSITION_COMPLETE)
    StateMachine-->>CompleteOrder: STATE_COMPLETED
    CompleteOrder->>EventBus: dispatch(OrderCompleted)
    EventBus-->>CompleteOrder: handled
    CompleteOrder-->>Client: Order completed
```

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:60-93]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:379-444]()

### Step 1: Addressing

The addressing step collects billing and shipping address information, email for guest customers, and optionally applies promotion coupons.

**Key Components:**
- **Handler:** `Sylius\Bundle\ApiBundle\CommandHandler\Checkout\UpdateCartHandler`
- **Command:** `Sylius\Bundle\ApiBundle\Command\Checkout\UpdateCart`
- **Services:**
  - `sylius_api.modifier.order_address` - Modifies order addresses
  - `sylius_api.assigner.order_promotion_code` - Applies promotion coupons
  - `sylius.resolver.customer` - Resolves or creates customer

**Command Properties:**
- `orderTokenValue` - Cart identifier
- `email` - Customer email (required for guests)
- `billingAddress` - Billing address data
- `shippingAddress` - Optional separate shipping address
- `couponCode` - Optional promotion coupon code

**Validation:**
- `CorrectOrderAddressValidator` - Ensures country exists
- `PromotionCouponEligibilityValidator` - Validates coupon applicability
- Order must not be empty

**State Transition:** `OrderCheckoutTransitions::TRANSITION_ADDRESS` moves the order from `STATE_CART` to `STATE_ADDRESSED`.

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:60-66]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services.xml:66-71]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services.xml:73-77]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:100-106]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:139-384]()

### Step 2: Shipping Method Selection

After addressing, the customer selects a shipping method for each shipment in the order.

**Key Components:**
- **Handler:** `Sylius\Bundle\ApiBundle\CommandHandler\Checkout\ChooseShippingMethodHandler`
- **Command:** `Sylius\Bundle\ApiBundle\Command\Checkout\ChooseShippingMethod`
- **Services:**
  - `sylius.repository.shipment` - Retrieves shipment entity
  - `sylius.repository.shipping_method` - Retrieves shipping method
  - `sylius.checker.shipping_method_eligibility` - Validates eligibility

**Command Properties:**
- `shipmentId` - Identifier of the shipment
- `shippingMethodCode` - Code of the chosen shipping method
- `orderTokenValue` - Cart identifier

**Validation:**
- `ChosenShippingMethodEligibilityValidator` - Ensures the shipping method is available for the shipment
- `OrderShippingMethodEligibilityValidator` - Validates shipping method against order requirements
- Order must be in `STATE_ADDRESSED`

**State Transition:** `OrderCheckoutTransitions::TRANSITION_SELECT_SHIPPING` moves the order to `STATE_SHIPPING_SELECTED`.

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:68-75]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:69-77]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:51-58]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:119-134]()

### Step 3: Payment Method Selection

The customer chooses a payment method for their order.

**Key Components:**
- **Handler:** `Sylius\Bundle\ApiBundle\CommandHandler\Checkout\ChoosePaymentMethodHandler`
- **Command:** `Sylius\Bundle\ApiBundle\Command\Checkout\ChoosePaymentMethod`
- **Services:**
  - `sylius.repository.payment` - Retrieves payment entity
  - `sylius.repository.payment_method` - Retrieves payment method
  - `sylius_api.changer.payment_method` - Changes payment method on payment entity

**Command Properties:**
- `paymentId` - Identifier of the payment
- `paymentMethodCode` - Code of the chosen payment method
- `orderTokenValue` - Cart identifier

**Validation:**
- `ChosenPaymentMethodEligibilityValidator` - Ensures the payment method is available
- `OrderPaymentMethodEligibilityValidator` - Validates payment method against order
- Order must be in shipping selection state

**State Transition:** `OrderCheckoutTransitions::TRANSITION_SELECT_PAYMENT` moves the order to `STATE_PAYMENT_SELECTED`.

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:77-84]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:116-124]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:108-114]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:552-564]()

### Step 4: Order Completion

The final step completes the order, making it immutable and triggering order confirmation.

**Key Components:**
- **Handler:** `Sylius\Bundle\ApiBundle\CommandHandler\Checkout\CompleteOrderHandler`
- **Command:** `Sylius\Bundle\ApiBundle\Command\Checkout\CompleteOrder`
- **Services:**
  - `sylius.command_bus` - Sends order confirmation email
  - `sylius.event_bus` - Dispatches order completion events
  - `sylius.checker.order.promotions_integrity` - Validates promotions still apply

**Command Properties:**
- `orderTokenValue` - Cart identifier
- `notes` - Optional customer notes

**Validation:**
- `CheckoutCompletionValidator` - Ensures order can transition to complete
- `OrderNotEmptyValidator` - Ensures order has items
- `OrderProductEligibilityValidator` - Validates product availability
- `OrderItemAvailabilityValidator` - Checks inventory availability

**State Transition:** `OrderCheckoutTransitions::TRANSITION_COMPLETE` moves the order to `STATE_COMPLETED`.

**Post-Completion:**
- Email command dispatched: `SendOrderConfirmation`
- Order number generated
- Order becomes read-only (no further cart modifications allowed)

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:86-93]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:60-67]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:26-32]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:34-40]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:42-49]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:430-444]()

## Validation Chain

The checkout process includes extensive validation to ensure orders can be processed successfully. Validators are registered in the Symfony validator system and invoked automatically during command handling.

**Checkout Validation Flow**

| Validator | Purpose | Checked At | Services Used |
|-----------|---------|------------|---------------|
| `OrderNotEmptyValidator` | Ensures order has items | Completion | `sylius.repository.order` |
| `OrderProductEligibilityValidator` | Validates products still enabled/available | Completion | `sylius.repository.order` |
| `OrderItemAvailabilityValidator` | Checks inventory stock levels | Completion, Add/Change Item | `sylius.checker.inventory.availability` |
| `CorrectOrderAddressValidator` | Validates country codes exist | Addressing | `sylius.repository.country` |
| `OrderShippingMethodEligibilityValidator` | Ensures shipping method available | Shipping Selection | `sylius.checker.shipping_method_eligibility` |
| `ChosenShippingMethodEligibilityValidator` | Validates specific shipping method | Shipping Selection | `sylius.resolver.shipping_methods` |
| `OrderPaymentMethodEligibilityValidator` | Ensures payment method available | Payment Selection | None (checks order state) |
| `ChosenPaymentMethodEligibilityValidator` | Validates specific payment method | Payment Selection | `sylius.resolver.payment_methods` |
| `CheckoutCompletionValidator` | Validates order can complete | Completion | `sylius_abstraction.state_machine` |
| `PromotionCouponEligibilityValidator` | Validates coupon applicability | Addressing | `sylius_api.checker.applied_coupon_eligibility` |
| `AddingEligibleProductVariantToCartValidator` | Checks variant enabled and in stock | Add to Cart | `sylius.checker.inventory.availability` |
| `ChangedItemQuantityInCartValidator` | Validates quantity against stock | Change Quantity | `sylius.checker.inventory.availability` |

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:26-153]()
- [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml:1-54]()

## API Endpoints

The cart and checkout system is exposed through REST API endpoints provided by API Platform.

**Cart Endpoints**

```mermaid
graph TD
    subgraph "Cart Operations"
        PickupEndpoint["POST /api/v2/shop/orders<br/>PickupCart command"]
        GetCart["GET /api/v2/shop/orders/{tokenValue}<br/>Show cart details"]
        AddItem["POST /api/v2/shop/orders/{tokenValue}/items<br/>AddItemToCart command"]
        ChangeQty["PATCH /api/v2/shop/orders/{tokenValue}/items/{itemId}<br/>ChangeItemQuantityInCart command"]
        RemoveItem["DELETE /api/v2/shop/orders/{tokenValue}/items/{itemId}<br/>RemoveItemFromCart command"]
        DeleteCart["DELETE /api/v2/shop/orders/{tokenValue}<br/>Clear cart"]
    end
    
    subgraph "Checkout Operations"
        UpdateAddress["PATCH /api/v2/shop/orders/{tokenValue}<br/>UpdateCart command"]
        SelectShipping["PATCH /api/v2/shop/orders/{tokenValue}/shipments/{shipmentId}<br/>ChooseShippingMethod command"]
        SelectPayment["PATCH /api/v2/shop/orders/{tokenValue}/payments/{paymentId}<br/>ChoosePaymentMethod command"]
        Complete["PATCH /api/v2/shop/orders/{tokenValue}/complete<br/>CompleteOrder command"]
    end
    
    subgraph "Supporting Endpoints"
        ListShippingMethods["GET /api/v2/shop/shipping-methods<br/>Available for cart"]
        ListPaymentMethods["GET /api/v2/shop/payment-methods<br/>Available for cart"]
    end
```

**Key Serialization Groups:**
- `sylius:shop:cart:show` - Cart and order item details for shop API
- `sylius:shop:order:account:show` - Completed order details in customer account
- `sylius:shop:shipping_method:index` - Shipping methods with calculated prices
- `sylius:shop:payment_method:index` - Available payment methods

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml:1-171]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml:1-108]()
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php:52-258]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:79-578]()

## Order Processing Pipeline

After each cart or checkout operation, the order processing pipeline recalculates prices, taxes, promotions, and shipping costs.

**Order Processing Components:**

| Service ID | Purpose |
|------------|---------|
| `sylius.order_processing.order_processor` | Main processing coordinator |
| `sylius.order_processing.order_prices_recalculator` | Recalculates item prices |
| `sylius.order_processing.order_taxes_processor` | Applies tax rules |
| `sylius.order_processing.order_promotion_processor` | Applies promotions and coupons |
| `sylius.order_processing.order_shipment_processor` | Calculates shipping costs |
| `sylius.order_processing.order_payment_processor` | Creates/updates payment entities |

The order processor is invoked automatically by command handlers after modifying order state, ensuring totals remain accurate throughout the checkout process.

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:111-112]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services.xml:73-76]()

## Serialization and Data Transfer

Order data is serialized differently depending on the context (cart view, completed order, admin view).

**Order Serialization Groups by Context:**

```mermaid
graph LR
    subgraph "Cart Context"
        CartShow["sylius:shop:cart:show"]
        CartFields["tokenValue, items, itemsTotal,<br/>total, currencyCode, checkoutState,<br/>shipments, payments, billingAddress,<br/>shippingAddress, promotionCoupon"]
        CartShow --> CartFields
    end
    
    subgraph "Completed Order Context"
        OrderAccount["sylius:shop:order:account:show"]
        OrderFields["number, checkoutCompletedAt,<br/>shipments, payments, items,<br/>addresses, notes"]
        OrderAccount --> OrderFields
    end
    
    subgraph "Admin Context"
        AdminOrder["sylius:admin:order:show"]
        AdminFields["id, state, paymentState,<br/>shippingState, customer,<br/>all pricing details"]
        AdminOrder --> AdminFields
    end
```

**Key Serializers:**
- `ProductVariantNormalizer` - Adds pricing and stock information to variants in cart
- `ShippingMethodNormalizer` - Calculates shipping costs for available methods
- `AddressDenormalizer` - Handles address deserialization with country code resolution

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml:1-171]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml:1-108]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/serializers.xml:87-111]()

## Guest vs. Authenticated Checkout

Sylius supports both guest and authenticated checkout flows with different constraints.

**Guest Checkout:**
- Email required in addressing step
- Cart identified by token only
- Customer entity created automatically if email doesn't exist
- No access to past order history

**Authenticated Checkout:**
- Email optional (taken from user account)
- Cart associated with user via `BlameCart` on login
- Can use saved addresses
- Access to order history after completion
- Can change payment method for completed orders (specific states only)

**Cart Ownership Validation:**
- Guests cannot access carts belonging to registered customers
- Validated at API level through authorization checks
- Token-based access control for anonymous users

Sources:
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:224-228]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:387-400]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services.xml:38-43]()

## Post-Checkout Operations

After order completion, several operations become available.

**Available Operations:**

| Operation | Handler | When Available |
|-----------|---------|----------------|
| Change Payment Method | `ChangePaymentMethodHandler` | Order not cancelled, payment state allows |
| Resend Order Confirmation | Email system | Anytime after completion |
| View Order Details | API endpoint | Customer owns order |

**Restrictions After Completion:**
- Cart items cannot be added/removed/modified
- Addresses cannot be changed
- Shipping method selection locked
- Only payment method can change (within constraints)

Sources:
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/command_handlers.xml:102-106]()
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/validator.xml:126-132]()
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php:626-636]()

---

# Page: Promotion System

# Promotion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adr/2021_05_06_command_bus_unification.md](adr/2021_05_06_command_bus_unification.md)
- [features/admin/promotion/managing_catalog_promotions/seeing_catalog_promotion_details.feature](features/admin/promotion/managing_catalog_promotions/seeing_catalog_promotion_details.feature)
- [features/admin/promotion/managing_promotions/adding_promotion_in_different_languages.feature](features/admin/promotion/managing_promotions/adding_promotion_in_different_languages.feature)
- [src/Sylius/Behat/Context/Api/Admin/ManagingCatalogPromotionsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingCatalogPromotionsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingPromotionCouponsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingPromotionCouponsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingPromotionsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingPromotionsContext.php)
- [src/Sylius/Behat/Context/Api/Subresources.php](src/Sylius/Behat/Context/Api/Subresources.php)
- [src/Sylius/Behat/Context/Setup/CatalogPromotionContext.php](src/Sylius/Behat/Context/Setup/CatalogPromotionContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingCatalogPromotionsContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingCatalogPromotionsContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingPromotionCouponsContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingPromotionCouponsContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingPromotionsContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingPromotionsContext.php)
- [src/Sylius/Behat/Element/Admin/CatalogPromotion/FormElement.php](src/Sylius/Behat/Element/Admin/CatalogPromotion/FormElement.php)
- [src/Sylius/Behat/Element/Admin/CatalogPromotion/FormElementInterface.php](src/Sylius/Behat/Element/Admin/CatalogPromotion/FormElementInterface.php)
- [src/Sylius/Behat/Element/Admin/Promotion/FormElement.php](src/Sylius/Behat/Element/Admin/Promotion/FormElement.php)
- [src/Sylius/Behat/Element/Admin/Promotion/FormElementInterface.php](src/Sylius/Behat/Element/Admin/Promotion/FormElementInterface.php)
- [src/Sylius/Behat/Page/Admin/CatalogPromotion/CreatePage.php](src/Sylius/Behat/Page/Admin/CatalogPromotion/CreatePage.php)
- [src/Sylius/Behat/Page/Admin/CatalogPromotion/CreatePageInterface.php](src/Sylius/Behat/Page/Admin/CatalogPromotion/CreatePageInterface.php)
- [src/Sylius/Behat/Page/Admin/CatalogPromotion/ShowPage.php](src/Sylius/Behat/Page/Admin/CatalogPromotion/ShowPage.php)
- [src/Sylius/Behat/Page/Admin/CatalogPromotion/ShowPageInterface.php](src/Sylius/Behat/Page/Admin/CatalogPromotion/ShowPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Promotion/CreatePage.php](src/Sylius/Behat/Page/Admin/Promotion/CreatePage.php)
- [src/Sylius/Behat/Page/Admin/Promotion/CreatePageInterface.php](src/Sylius/Behat/Page/Admin/Promotion/CreatePageInterface.php)
- [src/Sylius/Behat/Page/Admin/Promotion/UpdatePage.php](src/Sylius/Behat/Page/Admin/Promotion/UpdatePage.php)
- [src/Sylius/Behat/Page/Admin/Promotion/UpdatePageInterface.php](src/Sylius/Behat/Page/Admin/Promotion/UpdatePageInterface.php)
- [src/Sylius/Behat/Page/Admin/PromotionCoupon/GeneratePage.php](src/Sylius/Behat/Page/Admin/PromotionCoupon/GeneratePage.php)
- [src/Sylius/Behat/Page/Admin/PromotionCoupon/GeneratePageInterface.php](src/Sylius/Behat/Page/Admin/PromotionCoupon/GeneratePageInterface.php)
- [src/Sylius/Behat/Page/Admin/PromotionCoupon/IndexPage.php](src/Sylius/Behat/Page/Admin/PromotionCoupon/IndexPage.php)
- [src/Sylius/Behat/Page/Admin/PromotionCoupon/IndexPageInterface.php](src/Sylius/Behat/Page/Admin/PromotionCoupon/IndexPageInterface.php)
- [src/Sylius/Bundle/ApiBundle/Attribute/PromotionCodeAware.php](src/Sylius/Bundle/ApiBundle/Attribute/PromotionCodeAware.php)
- [src/Sylius/Bundle/ApiBundle/Command/Promotion/GeneratePromotionCoupon.php](src/Sylius/Bundle/ApiBundle/Command/Promotion/GeneratePromotionCoupon.php)
- [src/Sylius/Bundle/ApiBundle/CommandHandler/Promotion/GeneratePromotionCouponHandler.php](src/Sylius/Bundle/ApiBundle/CommandHandler/Promotion/GeneratePromotionCouponHandler.php)
- [src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php](src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php)
- [src/Sylius/Bundle/ApiBundle/Exception/PromotionNotFoundException.php](src/Sylius/Bundle/ApiBundle/Exception/PromotionNotFoundException.php)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/Promotion.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/Promotion.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/PromotionAction.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/PromotionAction.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/PromotionRule.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/PromotionRule.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/PromotionTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/PromotionTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/CatalogPromotion.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/CatalogPromotion.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/CatalogPromotionScope.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/CatalogPromotionScope.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/CatalogPromotionTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/CatalogPromotionTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/Promotion/GeneratePromotionCoupon.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/Promotion/GeneratePromotionCoupon.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Promotion.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Promotion.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PromotionAction.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PromotionAction.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PromotionCoupon.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PromotionCoupon.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PromotionRule.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PromotionRule.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PromotionTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PromotionTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/validation/GeneratePromotionCoupon.xml](src/Sylius/Bundle/ApiBundle/Resources/config/validation/GeneratePromotionCoupon.xml)
- [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php](src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php)
- [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php](src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/CatalogPromotionFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/CatalogPromotionFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionActionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionActionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionScopeExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionScopeExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/ProductAssociationFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/ProductAssociationFixture.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml)
- [src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml](src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml)
- [src/Sylius/Bundle/PromotionBundle/Form/Type/CatalogPromotionType.php](src/Sylius/Bundle/PromotionBundle/Form/Type/CatalogPromotionType.php)
- [src/Sylius/Bundle/PromotionBundle/Form/Type/PromotionTranslationType.php](src/Sylius/Bundle/PromotionBundle/Form/Type/PromotionTranslationType.php)
- [src/Sylius/Bundle/PromotionBundle/Form/Type/PromotionType.php](src/Sylius/Bundle/PromotionBundle/Form/Type/PromotionType.php)
- [src/Sylius/Bundle/PromotionBundle/Resources/config/doctrine/model/Promotion.orm.xml](src/Sylius/Bundle/PromotionBundle/Resources/config/doctrine/model/Promotion.orm.xml)
- [src/Sylius/Bundle/PromotionBundle/Resources/config/doctrine/model/PromotionTranslation.orm.xml](src/Sylius/Bundle/PromotionBundle/Resources/config/doctrine/model/PromotionTranslation.orm.xml)
- [src/Sylius/Bundle/PromotionBundle/Resources/config/validation/CatalogPromotion.xml](src/Sylius/Bundle/PromotionBundle/Resources/config/validation/CatalogPromotion.xml)
- [src/Sylius/Bundle/PromotionBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/PromotionBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Bundle/PromotionBundle/Resources/translations/validators.en.yml](src/Sylius/Bundle/PromotionBundle/Resources/translations/validators.en.yml)
- [src/Sylius/Bundle/PromotionBundle/Validator/PromotionNotCouponBasedValidator.php](src/Sylius/Bundle/PromotionBundle/Validator/PromotionNotCouponBasedValidator.php)
- [src/Sylius/Component/Promotion/Model/Promotion.php](src/Sylius/Component/Promotion/Model/Promotion.php)
- [src/Sylius/Component/Promotion/Model/PromotionInterface.php](src/Sylius/Component/Promotion/Model/PromotionInterface.php)
- [src/Sylius/Component/Promotion/Model/PromotionTranslation.php](src/Sylius/Component/Promotion/Model/PromotionTranslation.php)
- [tests/Api/Admin/CatalogPromotionsTest.php](tests/Api/Admin/CatalogPromotionsTest.php)
- [tests/Api/Admin/PromotionCouponsTest.php](tests/Api/Admin/PromotionCouponsTest.php)
- [tests/Api/Responses/admin/promotion/get_promotion_response.json](tests/Api/Responses/admin/promotion/get_promotion_response.json)

</details>



## Purpose and Scope

The Promotion System in Sylius encompasses two distinct types of promotional functionality:

- **Order-level promotions** (also called cart promotions) which apply discounts to orders during checkout, governed by a set of rules (eligibility criteria) and actions (discount calculations).

- **Catalog promotions** that apply discounts directly on product variant prices by modifying `ChannelPricing` entities according to scopes and actions.

This page documents both systems, detailing their architecture, processing pipelines, rule and action registries, eligibility checking mechanisms, async processing integration, and form handling.

For related information, see the Cart and Checkout Flow [Cart and Checkout Flow](#4.3) and Product Management [Product Management](#4.1).

---

## System Architecture

The promotion system is split into two main subsystems operating independently but integrated with the overall Sylius architecture.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Order Promotions (PromotionBundle)"
        OrderPromotion["Promotion Entity"]
        PromotionRule["PromotionRule Entity"]
        PromotionAction["PromotionAction Entity"]
        PromotionCoupon["PromotionCoupon Entity"]
        
        OrderPromotion -->|has many| PromotionRule
        OrderPromotion -->|has many| PromotionAction
        OrderPromotion -->|has many| PromotionCoupon
        
        RuleRegistry["sylius.registry.promotion.rule_checker<br/>ServiceRegistry"]
        ActionRegistry["sylius.registry.promotion_action<br/>ServiceRegistry"]
        
        PromotionRule -.uses.-> RuleRegistry
        PromotionAction -.uses.-> ActionRegistry
        
        PromotionProcessor["sylius.processor.promotion<br/>PromotionProcessor"]
        ActivePromotionsProvider["sylius.provider.active_promotions<br/>ActivePromotionsProvider"]
        EligibilityChecker["sylius.checker.promotion_eligibility<br/>CompositePromotionEligibilityChecker"]
        PromotionApplicator["sylius.action.applicator.promotion<br/>PromotionApplicator"]
        
        PromotionProcessor -->|provides| ActivePromotionsProvider
        PromotionProcessor -->|checks| EligibilityChecker
        PromotionProcessor -->|applies| PromotionApplicator
        
        PromotionApplicator -->|uses| ActionRegistry
        EligibilityChecker -->|uses| RuleRegistry
    end
    
    subgraph "Catalog Promotions (CoreBundle)"
        CatalogPromotion["CatalogPromotion Entity"]
        CatalogPromotionScope["CatalogPromotionScope Entity"]
        CatalogPromotionAction["CatalogPromotionAction Entity"]
        
        CatalogPromotion -->|has many| CatalogPromotionScope
        CatalogPromotion -->|has many| CatalogPromotionAction
        
        ScopeChecker["InForProductScopeVariantChecker<br/>InForTaxonsScopeVariantChecker<br/>InForVariantsScopeVariantChecker"]
        ActionCalculator["FixedDiscountPriceCalculator<br/>PercentageDiscountPriceCalculator"]
        
        CatalogPromotionScope -.uses.-> ScopeChecker
        CatalogPromotionAction -.uses.-> ActionCalculator
        
        CatalogPromotionAnnouncer["sylius.announcer.catalog_promotion<br/>CatalogPromotionAnnouncerInterface"]
        MessengerBus["sylius.command_bus"]
        
        CatalogPromotionAnnouncer -->|dispatches to| MessengerBus
    end
    
    subgraph "Application Layer"
        Order["Order Entity"]
        OrderItem["OrderItem Entity"]
        Adjustment["Adjustment Entity"]
        
        Order -->|contains| OrderItem
        OrderItem -->|has| Adjustment
        
        ProductVariant["ProductVariant Entity"]
        ChannelPricing["ChannelPricing Entity"]
        
        ProductVariant -->|has| ChannelPricing
    end
    
    PromotionProcessor -->|modifies| Order
    PromotionApplicator -->|creates| Adjustment
    
    CatalogPromotionAction -->|modifies| ChannelPricing
    CatalogPromotionScope -->|filters| ProductVariant
```

**Sources:**  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services.xml:23-84]()  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/promotion.xml:19-146]()

---

## Order-Level Promotions

Order-level promotions (cart promotions) apply discounts during order processing based on a combination of eligibility rules and discount actions.

### Promotion Structure

The main `Promotion` entity possesses:

- A unique **code**.
- A human-readable **name**.
- **Priority** integer for sorting application order.
- An **exclusive** flag to prevent combining with other promotions.
- A **coupon based** flag indicating requirement of coupon codes.
- Collections of **PromotionRule** and **PromotionAction** entities.
- Start and end date for validity periods.

Rules express conditions for applicability; actions define how the order discount is applied.

**Sources:**  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services/forms.xml:74-85]()

### Promotion Processing Pipeline

Promotions are processed as part of order recalculation triggered by cart changes:

```mermaid
graph LR
    OrderProcessor["OrderRecalculationListener<br/>(listens to cart_change event)"]
    
    PromotionProcessor["PromotionProcessor<br/>sylius.processor.promotion"]
    
    ActivePromotionsProvider["ActivePromotionsProvider<br/>sylius.provider.active_promotions"]
    
    PromotionLoop["For each promotion<br/>(ordered by priority)"]
    
    EligibilityChecker["CompositePromotionEligibilityChecker<br/>sylius.checker.promotion_eligibility"]
    
    EligibilityCheckers["DurationEligibilityChecker<br/>UsageLimitEligibilityChecker<br/>CouponEligibilityChecker<br/>RulesEligibilityChecker<br/>ArchivalEligibilityChecker"]
    
    PromotionApplicator["PromotionApplicator<br/>sylius.action.applicator.promotion"]
    
    ActionRegistry["ActionRegistry<br/>sylius.registry.promotion_action"]
    
    ActionCommand["PromotionActionCommand<br/>(FixedDiscount etc.)"]
    
    Adjustments["Creates Adjustments<br/>on OrderItems and Orders"]
    
    OrderProcessor -->|calls| PromotionProcessor
    PromotionProcessor -->|fetches| ActivePromotionsProvider
    ActivePromotionsProvider -->|retrieves| PromotionLoop
    PromotionLoop -->|checks eligibility with| EligibilityChecker
    EligibilityChecker -->|uses| EligibilityCheckers
    EligibilityChecker -->|if eligible| PromotionApplicator
    PromotionApplicator -->|gets actions from| ActionRegistry
    ActionRegistry -->|executes| ActionCommand
    ActionCommand -->|creates| Adjustments
```

Promotions marked as exclusive break the loop after applying, preventing other promotions from applying.

Adjustments are created on order and order units with types `ORDER_PROMOTION` and `ORDER_UNIT_PROMOTION`.

**Sources:**  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services.xml:32-42]()  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/listeners.xml:53-56]()  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services/eligibility_checkers.xml:19-78]()

### Rule Registry and Rule Checkers

Rules are managed by the `sylius.registry.promotion.rule_checker` registry, mapping string types to rule checker services implementing eligibility logic.

Common rule types:

| Rule Type | Class | Configuration Details |
|-----------|-------|-----------------------|
| `customer_group` | `CustomerGroupRuleChecker` | Customer group codes |
| `nth_order` | `NthOrderRuleChecker` | Order position number |
| `has_taxon` | `HasTaxonRuleChecker` | Taxon codes the order items must have |
| `total_of_items_from_taxon` | `TotalOfItemsFromTaxonRuleChecker` | Minimum order total for taxon products per channel |
| `contains_product` | `ContainsProductRuleChecker` | Product codes presence |
| `item_total` | `ItemTotalRuleChecker` | Minimum item total per channel |
| `cart_quantity` | `CartQuantityRuleChecker` | Minimum cart quantity |
| `shipping_country` | `ShippingCountryRuleChecker` | Shipping country codes |

These checkers are used in the composite eligibility checker to validate promotion applicability.

**Sources:**  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services.xml:44-47]()  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/promotion.xml:34-67]()  
- [src/Sylius/Component/Core/Factory/PromotionRuleFactory.php:1-85]()

### Action Registry and Action Commands

Actions are registered in `sylius.registry.promotion_action`, with each action type implementing calculation and adjustment creation.

Key action types:

| Action Type | Class | Description |
|-------------|-------|-------------|
| `order_fixed_discount` | `FixedDiscountPromotionActionCommand` | Fixed discount on order total |
| `order_percentage_discount` | `PercentageDiscountPromotionActionCommand` | Percent discount on order total |
| `unit_fixed_discount` | `UnitFixedDiscountPromotionActionCommand` | Fixed discount per unit with possible filters |
| `unit_percentage_discount` | `UnitPercentageDiscountPromotionActionCommand` | Percentage discount per unit |
| `shipping_percentage_discount` | `ShippingPercentageDiscountPromotionActionCommand` | Percentage discount on shipping cost |

These actions support applying discounts with filters such as price ranges, taxons, or products.

**Sources:**  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services.xml:51-54]()  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/promotion.xml:69-124]()

### Promotion Factories

Factories provide convenient methods to create rules and actions programmatically:

- `PromotionRuleFactory` supports methods such as:
  - `createCartQuantity(int $count)`
  - `createItemTotal(string $channelCode, int $amount)`
  - `createHasTaxon(array $taxons)`
  - `createNthOrder(int $nth)`
  - `createContainsProduct(string $productCode)`

- `PromotionActionFactory` similarly facilitates action creation.

This abstraction helps maintain domain integrity and reduces repetitive setup code.

**Sources:**  
- [src/Sylius/Component/Core/Factory/PromotionRuleFactory.php:1-85]()  
- [src/Sylius/Component/Core/Factory/PromotionRuleFactoryInterface.php:1-35]()  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/promotion.xml:20-28]()

### Promotion Coupons

Promotions can be coupon-based, requiring customers to provide a valid coupon code.

Key concepts:

- `PromotionCoupon` entity represents individual coupon codes linked to a promotion.
- `PromotionCouponGenerator` service (`sylius.generator.promotion_coupon`) enables bulk generation of unique coupons.
- Eligibility checkers validate coupon usage limits, expiration, and per-customer usage.
- Coupons can have usage limits and expiration dates, supporting typical marketing constraints.

**Sources:**  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services.xml:63-73]()  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/promotion.xml:106-111]()  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services/eligibility_checkers.xml:20-30]()

---

## Catalog Promotions

Catalog promotions apply discounts directly to product variant prices before adding to cart, modifying `ChannelPricing` entities. This approach improves performance for large catalogs and enables showing promotional prices in product listings.

### Catalog Promotion Structure

A `CatalogPromotion` entity contains:

- Unique **code** and **name**.
- Start and end date validity.
- A state managed by a state machine (`inactive`, `active`, `processing`, `failed`).
- An **exclusive** flag to limit application conflicts.
- Priority to determine winning promotion in exclusive cases.
- Collections of **CatalogPromotionScope** and **CatalogPromotionAction** entities.

### Catalog Promotion Scopes

Scopes define the set of product variants the promotion applies to.

| Scope Type | Checker Class | Configuration |
|------------|---------------|---------------|
| `for_products` | `InForProductScopeVariantChecker` | Product codes |
| `for_taxons` | `InForTaxonsScopeVariantChecker` | Taxon codes |
| `for_variants` | `InForVariantsScopeVariantChecker` | Variant codes |

These checkers filter product variants eligible for the promotion.

**Sources:**  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:61-65]()  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:194-210]()

### Catalog Promotion Actions

Actions specify how the price adjustments are computed.

| Action Type | Calculator Class | Configuration Details |
|-------------|------------------|----------------------|
| `percentage_discount` | `PercentageDiscountPriceCalculator` | Discount as percentage of price |
| `fixed_discount` | `FixedDiscountPriceCalculator` | Fixed discount amount per channel |

Each action modifies the price in the corresponding `ChannelPricing` entity.

**Sources:**  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:61-62]()  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:181-192]()

### Async Processing Architecture

To handle potentially large numbers of affected product variants efficiently, catalog promotions leverage asynchronous message processing using Symfony Messenger:

```mermaid
graph TB
    APIRequest["API Platform<br/>POST/PUT/PATCH CatalogPromotion"]
    
    CatalogPromotionEventSubscriber["CatalogPromotionEventSubscriber<br/>(Event Subscriber)"]
    
    CatalogPromotionAnnouncer["CatalogPromotionAnnouncer<br/>Interface"]
    
    EventBus["sylius.event_bus"]
    
    MessengerRouting["Messenger Routing"]
    
    MainTransport["main transport<br/>doctrine://default"]
    
    CatalogTransport["catalog_promotion_removal transport<br/>doctrine://default?queue_name=catalog_promotion_removal"]
    
    Handlers["Message Handlers"]
    
    ApplyCatalogPromotionsHandler["ApplyCatalogPromotionsOnVariants Handler"]
    
    DisableCatalogPromotionHandler["DisableCatalogPromotion Handler"]
    
    RemoveCatalogPromotionHandler["RemoveCatalogPromotion Handler"]
    
    ApplyLowestPriceHandler["ApplyLowestPriceOnChannelPricings Handler"]
    
    ChannelPricing["ChannelPricing Entities<br/>(price modifications)"]
    
    APIRequest -->|ViewEvent::POST_WRITE| CatalogPromotionEventSubscriber
    CatalogPromotionEventSubscriber -->|dispatches| CatalogPromotionAnnouncer
    CatalogPromotionAnnouncer -->|Dispatches catalog promotion events| EventBus
    EventBus -->|routes messages| MessengerRouting
    
    MessengerRouting -->|ApplyCatalogPromotionsOnVariants| MainTransport
    MessengerRouting -->|DisableCatalogPromotion| MainTransport
    MessengerRouting -->|RemoveCatalogPromotion| CatalogTransport
    MessengerRouting -->|ApplyLowestPriceOnChannelPricings| MainTransport
    
    MainTransport -->|consumed by| Handlers
    CatalogTransport -->|consumed by| Handlers
    
    Handlers -->|executes| ApplyCatalogPromotionsHandler
    Handlers -->|executes| DisableCatalogPromotionHandler
    Handlers -->|executes| RemoveCatalogPromotionHandler
    Handlers -->|executes| ApplyLowestPriceHandler
    
    ApplyCatalogPromotionsHandler -->|modifies| ChannelPricing
    DisableCatalogPromotionHandler -->|modifies| ChannelPricing
    RemoveCatalogPromotionHandler -->|modifies| ChannelPricing
    ApplyLowestPriceHandler -->|modifies| ChannelPricing
```

This design ensures that catalog promotion application and removal can scale efficiently and not block user requests.

**Sources:**  
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:1-47]()  
- [src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php:1-56]()  
- [src/Sylius/Bundle/ApiBundle/Resources/config/services/event_subscribers.xml:27-30]()

### Messenger Transport Configuration

Catalog promotions use two main transports:

- **main transport** handles general catalog promotion commands (e.g., applying, disabling).
- **catalog_promotion_removal transport** specialized for removal commands.

Failed messages are routed to corresponding failed queues for retry or inspection.

In test environments, these transports are configured for synchronous processing (`sync://`).

**Sources:**  
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:5-31]()  
- [.env:35-38]()  
- [.env.test:12-17]()

### Catalog Promotion State Machine

Catalog promotions follow a state machine with states like:

- **inactive** (default)
- **active**
- **processing** (while being applied asynchronously)
- **failed** (on processing errors)

Transitions help control promotion lifecycle and integration with async handlers.

**Sources:**  
- Referenced in Sylius state machine documentation and promotion-related bundles.

---

## Eligibility Checking

Eligibility for applying promotions ensures that only valid promotions influence orders or product pricing.

### Order Promotion Eligibility

The composite eligibility checker (`CompositePromotionEligibilityChecker`) composes these checks:

- `PromotionDurationEligibilityChecker`: Validates if current time is within promotion start/end.
- `PromotionUsageLimitEligibilityChecker`: Checks global promotion usage limits.
- `PromotionSubjectCouponEligibilityChecker`: Checks coupon validity when promotion is coupon-based.
- `PromotionRulesEligibilityChecker`: Applies all configured rules.
- `PromotionArchivalEligibilityChecker`: Ensures that archived promotions are excluded.
- `PromotionCouponPerCustomerUsageLimitEligibilityChecker`: Checks per-customer coupon usage limits.

**Sources:**  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services/eligibility_checkers.xml:39-76]()  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/promotion.xml:106-111]()

### Catalog Promotion Eligibility

Catalog promotions eligibility is managed by the `EligibleCatalogPromotionsProvider`, which uses criteria checkers tagged with `sylius.catalog_promotion.criteria` to determine applicable promotions for product variants.

**Sources:**  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services.xml:75-83]()

---

## Validation

Validation ensures promotion data integrity in forms and API inputs.

### Order Promotion Validation

Validators include:

- `PromotionSubjectCouponValidator`: Proper coupon application and format.
- `PromotionDateRangeValidator`: Validates start/end dates.
- `CouponGenerationAmountValidator`: Validates coupon generator instructions.
- `PromotionActionGroupValidator` and `PromotionActionTypeValidator`: Validate action configuration groups and types.
- `PromotionRuleGroupValidator` and `PromotionRuleTypeValidator`: Validate rule configuration groups and types.
- `PromotionNotCouponBasedValidator`: Ensures coupons used only on coupon-based promotions.

Error messages and constraints are centralized via translation files and Symfony validator integration.

**Sources:**  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services/validators.xml:20-76]()

### Catalog Promotion Validation

Catalog promotion-specific validators:

- `CatalogPromotionActionGroupValidator` and `CatalogPromotionActionTypeValidator` for actions.
- `CatalogPromotionScopeGroupValidator` and `CatalogPromotionScopeTypeValidator` for scopes.

These ensure the integrity of discounts and scopes applied to channel pricings.

**Sources:**  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services/validators.xml:34-52]()  
- [src/Sylius/Bundle/CoreBundle/Resources/translations/validators.en.yml:19-36]()

---

## Form Types

Form types provide the admin UI components to create and edit promotions.

### Order Promotion Form Types

Main form types:

- `PromotionType` — main promotion form.
- `PromotionActionType` — for configuring discount actions.
- `PromotionRuleType` — for defining eligibility rules.
- `PromotionCouponType` — individual coupon management.
- `PromotionCouponGeneratorInstructionType` — bulk coupon generation.

Support for configuration types specific to rules and actions (e.g., `CustomerGroupConfigurationType`, `ChannelBasedFixedDiscountConfigurationType`) enables structured, channel-aware data entry.

**Sources:**  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services/forms.xml:46-141]()  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:218-245]()

### Catalog Promotion Form Types

Catalog promotion forms include:

- `CatalogPromotionType` — main form.
- `CatalogPromotionScopeType` — to select scopes.
- `CatalogPromotionActionType` — to configure actions.
- `CatalogPromotionTranslationType` — for translations.

Form types for scope and action configurations encapsulate logic for different promotion target types (products, taxons, variants) and discount configurations.

**Sources:**  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services/forms.xml:47-72]()  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:181-210]()

---

## Service Configuration

### Message Bus Configuration

The promotion system integrates with Symfony Messenger using three buses:

- `sylius.command_bus`: Handles commands with validation and database transaction middleware.
- `sylius.event_bus`: Emits promotion domain events, allowing async processing.
- `sylius.query_bus`: For query handling.

**Sources:**  
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:36-46]()  
- [adr/2021_05_06_command_bus_unification.md:1-13]()

### Service Registries

Two main registries manage rules and actions:

- `sylius.registry.promotion.rule_checker` manages rule checkers tagged `sylius.promotion_rule_checker`.
- `sylius.registry.promotion_action` manages action commands tagged `sylius.promotion_action`.

These registries enable extensibility by allowing new rules and actions to be registered and picked up by the promotion processor.

**Sources:**  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services.xml:44-56]()  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/promotion.xml:34-99]()

---

## Integration with Order Processing

Order promotions are triggered during order recalculation by `OrderRecalculationListener`, which listens for the `sylius.cart_change` event and invokes the `PromotionProcessor`. The processor applies all eligible promotions, modifying the order and its items with discount adjustments.

The processor respects promotion exclusivity and priority to determine the final set of adjustments.

**Sources:**  
- [src/Sylius/Bundle/CoreBundle/Resources/config/services/listeners.xml:53-56]()  
- [src/Sylius/Bundle/PromotionBundle/Resources/config/services.xml:32-42]()  

---

# Bridging Natural Language to Code Entities

### Diagram 1: Order Promotions Domain to Code

```mermaid
graph LR
    "Promotion (Order-level)"["Sylius\\Component\\Promotion\\Model\\PromotionInterface"]
    "PromotionRule"["Sylius\\Component\\Promotion\\Model\\PromotionRuleInterface"]
    "PromotionAction"["Sylius\\Component\\Promotion\\Model\\PromotionActionInterface"]
    "PromotionCoupon"["Sylius\\Component\\Promotion\\Model\\PromotionCouponInterface"]
    "PromotionProcessor"["sylius.processor.promotion (PromotionProcessor)"]
    "PromotionApplicator"["sylius.action.applicator.promotion (PromotionApplicator)"]
    "EligibilityChecker"["sylius.checker.promotion_eligibility (CompositePromotionEligibilityChecker)"]
    "RuleRegistry"["sylius.registry.promotion.rule_checker (RuleCheckerRegistry)"]
    "ActionRegistry"["sylius.registry.promotion_action (PromotionActionRegistry)"]

    "Promotion (Order-level)" --> "PromotionRule"
    "Promotion (Order-level)" --> "PromotionAction"
    "Promotion (Order-level)" --> "PromotionCoupon"
    "PromotionProcessor" --> "EligibilityChecker"
    "PromotionProcessor" --> "PromotionApplicator"
    "EligibilityChecker" --> "RuleRegistry"
    "PromotionApplicator" --> "ActionRegistry"
```

### Diagram 2: Catalog Promotions Domain to Code

```mermaid
graph TB
    "CatalogPromotion"["Sylius\\Component\\Core\\Model\\CatalogPromotionInterface"]
    "CatalogPromotionScope"["Sylius\\Component\\Promotion\\Model\\CatalogPromotionScopeInterface"]
    "CatalogPromotionAction"["Sylius\\Component\\Promotion\\Model\\CatalogPromotionActionInterface"]
    "CatalogPromotionAnnouncer"["sylius.announcer.catalog_promotion (CatalogPromotionAnnouncerInterface)"]
    "MessengerBus"["sylius.command_bus (Messenger)"]
    "ScopeCheckers"["InForProductScopeVariantChecker, InForTaxonsScopeVariantChecker, InForVariantsScopeVariantChecker"]
    "ActionCalculators"["FixedDiscountPriceCalculator, PercentageDiscountPriceCalculator"]
    
    "CatalogPromotion" --> "CatalogPromotionScope"
    "CatalogPromotion" --> "CatalogPromotionAction"
    "CatalogPromotionAnnouncer" --> "MessengerBus"
    "CatalogPromotionScope" -.-> "ScopeCheckers"
    "CatalogPromotionAction" -.-> "ActionCalculators"
```

---

# Summary

Sylius's Promotion System supports sophisticated promotional capabilities with two coordinated subsystems: order-level cart promotions based on eligible conditions and discount actions, and catalog promotions that modify product variant prices asynchronously. Both subsystems leverage service registries, eligibility checkers, and validation to provide a flexible, extensible promotion infrastructure deeply integrated into Sylius's order processing, pricing, and API layers.

**Sources Summary:**  
- Sylius Behat contexts and pages for promotions and catalog promotions  
- Sylius CoreBundle and PromotionBundle service and configuration files  
- Messenger configuration files and Messenger bus integrations  
- Promotion and catalog promotion domain models and factories  
- Sylius translations and validation resource files

---

# Page: Channel System

# Channel System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Sylius/Behat/Context/Setup/ChannelContext.php](src/Sylius/Behat/Context/Setup/ChannelContext.php)
- [src/Sylius/Behat/Context/Setup/ShippingContext.php](src/Sylius/Behat/Context/Setup/ShippingContext.php)
- [src/Sylius/Behat/Context/Setup/ZoneContext.php](src/Sylius/Behat/Context/Setup/ZoneContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingChannelsContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingChannelsContext.php)
- [src/Sylius/Behat/Page/Admin/Channel/CreatePage.php](src/Sylius/Behat/Page/Admin/Channel/CreatePage.php)
- [src/Sylius/Behat/Page/Admin/Channel/CreatePageInterface.php](src/Sylius/Behat/Page/Admin/Channel/CreatePageInterface.php)
- [src/Sylius/Behat/Page/Admin/Channel/UpdatePage.php](src/Sylius/Behat/Page/Admin/Channel/UpdatePage.php)
- [src/Sylius/Behat/Page/Admin/Channel/UpdatePageInterface.php](src/Sylius/Behat/Page/Admin/Channel/UpdatePageInterface.php)
- [src/Sylius/Bundle/AdminBundle/templates/channel/form/sections/look_and_feel/theme.html.twig](src/Sylius/Bundle/AdminBundle/templates/channel/form/sections/look_and_feel/theme.html.twig)
- [src/Sylius/Bundle/ApiBundle/ApiPlatform/Routing/ApiLoader.php](src/Sylius/Bundle/ApiBundle/ApiPlatform/Routing/ApiLoader.php)
- [src/Sylius/Bundle/CoreBundle/Form/Extension/ChannelTypeExtension.php](src/Sylius/Bundle/CoreBundle/Form/Extension/ChannelTypeExtension.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Channel.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Channel.orm.xml)
- [src/Sylius/Bundle/CoreBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/CoreBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Bundle/ShopBundle/Form/Extension/ChannelTypeExtension.php](src/Sylius/Bundle/ShopBundle/Form/Extension/ChannelTypeExtension.php)
- [src/Sylius/Bundle/ShopBundle/Form/Type/AddToCartType.php](src/Sylius/Bundle/ShopBundle/Form/Type/AddToCartType.php)
- [src/Sylius/Bundle/ShopBundle/Theme/ChannelBasedThemeContext.php](src/Sylius/Bundle/ShopBundle/Theme/ChannelBasedThemeContext.php)
- [src/Sylius/Component/Core/Factory/ChannelFactory.php](src/Sylius/Component/Core/Factory/ChannelFactory.php)
- [src/Sylius/Component/Core/Model/Channel.php](src/Sylius/Component/Core/Model/Channel.php)
- [src/Sylius/Component/Core/Model/ChannelInterface.php](src/Sylius/Component/Core/Model/ChannelInterface.php)
- [src/Sylius/Component/Core/Test/Services/DefaultChannelFactory.php](src/Sylius/Component/Core/Test/Services/DefaultChannelFactory.php)
- [src/Sylius/Component/Core/Test/Services/DefaultChannelFactoryInterface.php](src/Sylius/Component/Core/Test/Services/DefaultChannelFactoryInterface.php)
- [src/Sylius/Component/Core/Test/Services/DefaultUnitedStatesChannelFactory.php](src/Sylius/Component/Core/Test/Services/DefaultUnitedStatesChannelFactory.php)

</details>



This document describes the Channel System in Sylius, which enables multi-channel e-commerce by allowing a single installation to serve multiple storefronts with different configurations. Each channel can have its own set of locales, currencies, products, pricing, and settings.

For information about locale-specific functionality, see [Internationalization and Localization](#5.6). For currency conversion and exchange rates, see [E-commerce Features](#4).

---

## Purpose and Scope

The Channel System provides infrastructure for operating multiple sales channels (e.g., different stores, markets, or brands) from a single Sylius installation. A channel defines:

- **Available locales and default locale** - which languages customers can use [src/Sylius/Component/Core/Model/Channel.php:43-43](), [src/Sylius/Component/Core/Model/Channel.php:94-102]()
- **Available currencies and base currency** - which currencies are accepted [src/Sylius/Component/Core/Model/Channel.php:39-40](), [src/Sylius/Component/Core/Model/Channel.php:84-92]()
- **Hostname** - domain name for channel identification [src/Sylius/Behat/Context/Setup/ChannelContext.php:123-123]()
- **Operating Countries** - specific countries where the channel operates [src/Sylius/Component/Core/Model/Channel.php:45-45](), [src/Sylius/Component/Core/Model/Channel.php:172-194]()
- **Checkout Configuration** - rules for skipping shipping or payment steps [src/Sylius/Component/Core/Model/Channel.php:58-61](), [src/Sylius/Component/Core/Model/Channel.php:226-244]()
- **Taxation Strategy** - how taxes are calculated for this specific channel [src/Sylius/Component/Core/Model/Channel.php:37-37](), [src/Sylius/Component/Core/Model/Channel.php:114-122]()

**Sources:**
- [src/Sylius/Component/Core/Model/Channel.php:25-75]()
- [src/Sylius/Component/Core/Model/ChannelInterface.php:26-103]()
- [src/Sylius/Behat/Context/Setup/ChannelContext.php:71-127]()

---

## Component and Bundle Architecture

The Channel System follows Sylius's standard Bundle-Component pattern with framework-agnostic business logic in the Component and Symfony integration in the Bundle.

### Component Layer
The `sylius/channel` component provides the base `Channel` model and `ChannelInterface`. In the Core component, this is extended to include e-commerce specific features like currencies, locales, and tax zones [src/Sylius/Component/Core/Model/Channel.php:25-25]().

### Bundle Layer
The `ChannelBundle` provides the infrastructure for managing these resources. The `CoreBundle` extends this by providing complex form extensions [src/Sylius/Bundle/CoreBundle/Form/Extension/ChannelTypeExtension.php:35-35]() and Doctrine ORM mappings [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Channel.orm.xml:19-19]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        Store["'Web Store'"]
        MobileApp["'Mobile App'"]
    end

    subgraph "Code Entity Space (sylius_channel)"
        ChannelEntity["Sylius\Component\Core\Model\Channel"]
        ChannelInterface["Sylius\Component\Core\Model\ChannelInterface"]
        ChannelType["Sylius\Bundle\ChannelBundle\Form\Type\ChannelType"]
        ChannelExtension["Sylius\Bundle\CoreBundle\Form\Extension\ChannelTypeExtension"]
    end

    Store -.->|represented by| ChannelEntity
    MobileApp -.->|represented by| ChannelEntity
    ChannelEntity ---|implements| ChannelInterface
    ChannelType ---|extended by| ChannelExtension
```
**Diagram: Channel Natural Language to Code Mapping**

**Sources:**
- [src/Sylius/Component/Core/Model/Channel.php:25-26]()
- [src/Sylius/Bundle/CoreBundle/Form/Extension/ChannelTypeExtension.php:14-35]()
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Channel.orm.xml:19-19]()

---

## Channel Entity Structure

The `Channel` entity in `Sylius/Component/Core` is the central configuration hub for a storefront. It links together geographical, financial, and behavioral settings.

### Key Configuration Properties

| Property | Code Reference | Description |
|----------|----------------|-------------|
| `baseCurrency` | [src/Sylius/Component/Core/Model/Channel.php:28-28]() | The primary currency used for calculations. |
| `defaultLocale` | [src/Sylius/Component/Core/Model/Channel.php:31-31]() | The fallback language for the storefront. |
| `defaultTaxZone` | [src/Sylius/Component/Core/Model/Channel.php:34-34]() | Default zone used for tax calculation when no address is provided. |
| `taxCalculationStrategy` | [src/Sylius/Component/Core/Model/Channel.php:37-37]() | Strategy identifier (e.g., `order_items_based`). |
| `themeName` | [src/Sylius/Component/Core/Model/Channel.php:49-49]() | The name of the theme applied to this channel. |
| `shopBillingData` | [src/Sylius/Component/Core/Model/Channel.php:69-69]() | Legal billing information of the store owner for this channel. |
| `skippingShippingStepAllowed` | [src/Sylius/Component/Core/Model/Channel.php:58-58]() | UI optimization to skip shipping if only one method exists. |

### Data Flow: Channel Creation
When a channel is created via the `DefaultChannelFactory`, it is initialized with mandatory e-commerce components.

```mermaid
graph LR
    Factory["DefaultChannelFactory::create()"]
    Channel["Channel Object"]
    Currency["Currency (USD)"]
    Locale["Locale (en_US)"]
    Billing["ShopBillingData"]

    Factory -->|1. createNamed| Channel
    Factory -->|2. add/setBase| Currency
    Factory -->|3. add/setDefault| Locale
    Factory -->|4. set| Billing
    Channel -->|5. persist| Repository["ChannelRepository::add()"]
```
**Diagram: Default Channel Initialization Flow**

**Sources:**
- [src/Sylius/Component/Core/Test/Services/DefaultChannelFactory.php:52-78]()
- [src/Sylius/Component/Core/Model/Channel.php:25-75]()
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Channel.orm.xml:19-93]()

---

## Multi-Channel Configuration

### Pricing and Currencies
Channels determine which currencies are available for a customer to switch between [src/Sylius/Component/Core/Model/Channel.php:124-146](). While the `baseCurrency` is used for internal storage and calculation, the `currencies` collection defines the valid storefront options.

### Shipping and Taxation
Channels are associated with:
- **Countries**: Defines where the store operates [src/Sylius/Component/Core/Model/Channel.php:172-194]().
- **Default Tax Zone**: Used by the tax engine to estimate taxes before a customer enters their address [src/Sylius/Component/Core/Model/Channel.php:104-112]().
- **Tax Calculation Strategy**: Allows different channels to use different calculation logic (e.g., `order_items_based`) [src/Sylius/Component/Core/Model/Channel.php:114-122]().

### Checkout Behavior
The Channel model includes flags that modify the checkout experience:
- `skippingShippingStepAllowed`: Skips the shipping selection if only one method is available [src/Sylius/Component/Core/Model/Channel.php:226-234]().
- `skippingPaymentStepAllowed`: Skips the payment selection if only one method is available [src/Sylius/Component/Core/Model/Channel.php:236-244]().
- `shippingAddressInCheckoutRequired`: Determines if a physical shipping address is mandatory [src/Sylius/Component/Core/Model/Channel.php:256-260]().

**Sources:**
- [src/Sylius/Component/Core/Model/Channel.php:104-260]()
- [src/Sylius/Bundle/CoreBundle/Form/Extension/ChannelTypeExtension.php:37-114]()

---

## Administrative Management

Channels are managed via the Admin panel using the `ChannelType` form, which is heavily extended in the `CoreBundle` to include all e-commerce related fields.

### Form Structure
The `ChannelTypeExtension` adds the following fields to the base channel form:
- **Locales & Currencies**: Selection of available and default options [src/Sylius/Bundle/CoreBundle/Form/Extension/ChannelTypeExtension.php:42-56]().
- **Geography**: Operating countries and default tax zone [src/Sylius/Bundle/CoreBundle/Form/Extension/ChannelTypeExtension.php:57-67]().
- **Contact Info**: Email and phone number fields [src/Sylius/Bundle/CoreBundle/Form/Extension/ChannelTypeExtension.php:71-78]().
- **Price History**: Configuration for showing the lowest price of discounted products [src/Sylius/Bundle/CoreBundle/Form/Extension/ChannelTypeExtension.php:108-111]().

### Price History Configuration
The `ChannelPriceHistoryConfig` entity (associated with Channel [src/Sylius/Component/Core/Model/Channel.php:74-74]()) allows administrators to:
- Enable/disable showing the lowest price of discounted products [src/Sylius/Behat/Context/Setup/ChannelContext.php:142-148]().
- Exclude specific taxons from this price history tracking [src/Sylius/Behat/Context/Setup/ChannelContext.php:58-69]().

**Sources:**
- [src/Sylius/Bundle/CoreBundle/Form/Extension/ChannelTypeExtension.php:37-121]()
- [src/Sylius/Behat/Context/Ui/Admin/ManagingChannelsContext.php:55-131]()
- [src/Sylius/Behat/Context/Setup/ChannelContext.php:58-69]()

---

## Technical Implementation Details

### Doctrine Mapping
The `Channel` model is mapped as a `mapped-superclass` in `sylius_channel`. It uses several `many-to-many` tables for its collections:
- `sylius_channel_currencies`: Links channels to `CurrencyInterface` [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Channel.orm.xml:45-58]().
- `sylius_channel_locales`: Links channels to `LocaleInterface` [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Channel.orm.xml:59-68]().
- `sylius_channel_countries`: Links channels to `CountryInterface` [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Channel.orm.xml:69-78]().

### Context and Testing
In testing scenarios, the `ChannelContext` (Behat) is used to set up the environment. It utilizes `DefaultChannelFactory` to quickly generate valid channel states [src/Sylius/Behat/Context/Setup/ChannelContext.php:92-98]().

```mermaid
graph TD
    subgraph "Behat Setup (ChannelContext)"
        Step["'the store operates on a single channel'"]
        Factory["DefaultChannelFactory::create()"]
        Storage["SharedStorage::set('channel', ...)"]
    end

    subgraph "System Under Test"
        Repository["ChannelRepository"]
        DB[("Database (sylius_channel)")]
    end

    Step --> Factory
    Factory --> Repository
    Repository --> DB
    Factory --> Storage
```
**Diagram: Channel Setup in Testing Infrastructure**

**Sources:**
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/Channel.orm.xml:1-94]()
- [src/Sylius/Behat/Context/Setup/ChannelContext.php:33-127]()
- [src/Sylius/Component/Core/Test/Services/DefaultChannelFactory.php:24-78]()

---

# Page: Payment and Shipping

# Payment and Shipping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Sylius/Behat/Context/Ui/Shop/Checkout/RegistrationAfterCheckoutContext.php](src/Sylius/Behat/Context/Ui/Shop/Checkout/RegistrationAfterCheckoutContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/RegistrationContext.php](src/Sylius/Behat/Context/Ui/Shop/RegistrationContext.php)
- [src/Sylius/Behat/Page/Shop/Account/RegisterPage.php](src/Sylius/Behat/Page/Shop/Account/RegisterPage.php)
- [src/Sylius/Behat/Page/Shop/Account/RegisterPageInterface.php](src/Sylius/Behat/Page/Shop/Account/RegisterPageInterface.php)
- [src/Sylius/Behat/Resources/config/services/contexts/api/email.php](src/Sylius/Behat/Resources/config/services/contexts/api/email.php)
- [src/Sylius/Bundle/PayumBundle/Model/PaymentSecurityToken.php](src/Sylius/Bundle/PayumBundle/Model/PaymentSecurityToken.php)
- [src/Sylius/Bundle/ShippingBundle/DependencyInjection/Compiler/RegisterCalculatorsPass.php](src/Sylius/Bundle/ShippingBundle/DependencyInjection/Compiler/RegisterCalculatorsPass.php)
- [src/Sylius/Bundle/ShippingBundle/DependencyInjection/Compiler/RegisterRuleCheckersPass.php](src/Sylius/Bundle/ShippingBundle/DependencyInjection/Compiler/RegisterRuleCheckersPass.php)
- [src/Sylius/Bundle/ShippingBundle/Form/Type/AbstractConfigurableShippingMethodElementType.php](src/Sylius/Bundle/ShippingBundle/Form/Type/AbstractConfigurableShippingMethodElementType.php)
- [src/Sylius/Bundle/ShippingBundle/Form/Type/Calculator/FlatRateConfigurationType.php](src/Sylius/Bundle/ShippingBundle/Form/Type/Calculator/FlatRateConfigurationType.php)
- [src/Sylius/Bundle/ShippingBundle/Form/Type/Calculator/PerUnitRateConfigurationType.php](src/Sylius/Bundle/ShippingBundle/Form/Type/Calculator/PerUnitRateConfigurationType.php)
- [src/Sylius/Bundle/ShippingBundle/Form/Type/Core/AbstractConfigurationCollectionType.php](src/Sylius/Bundle/ShippingBundle/Form/Type/Core/AbstractConfigurationCollectionType.php)
- [src/Sylius/Bundle/ShippingBundle/Form/Type/Rule/TotalWeightGreaterThanOrEqualConfigurationType.php](src/Sylius/Bundle/ShippingBundle/Form/Type/Rule/TotalWeightGreaterThanOrEqualConfigurationType.php)
- [src/Sylius/Bundle/ShippingBundle/Form/Type/Rule/TotalWeightLessThanOrEqualConfigurationType.php](src/Sylius/Bundle/ShippingBundle/Form/Type/Rule/TotalWeightLessThanOrEqualConfigurationType.php)
- [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingCategoryChoiceType.php](src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingCategoryChoiceType.php)
- [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingCategoryType.php](src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingCategoryType.php)
- [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingMethodChoiceType.php](src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingMethodChoiceType.php)
- [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingMethodRuleChoiceType.php](src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingMethodRuleChoiceType.php)
- [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingMethodRuleCollectionType.php](src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingMethodRuleCollectionType.php)
- [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingMethodRuleType.php](src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingMethodRuleType.php)
- [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingMethodType.php](src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingMethodType.php)
- [src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Component/Core/Factory/CustomerAfterCheckoutFactory.php](src/Sylius/Component/Core/Factory/CustomerAfterCheckoutFactory.php)
- [src/Sylius/Component/Core/Factory/CustomerAfterCheckoutFactoryInterface.php](src/Sylius/Component/Core/Factory/CustomerAfterCheckoutFactoryInterface.php)
- [src/Sylius/Component/Core/OrderProcessing/OrderAdjustmentsClearer.php](src/Sylius/Component/Core/OrderProcessing/OrderAdjustmentsClearer.php)
- [src/Sylius/Component/Core/OrderProcessing/OrderPaymentProcessor.php](src/Sylius/Component/Core/OrderProcessing/OrderPaymentProcessor.php)
- [src/Sylius/Component/Core/OrderProcessing/OrderPricesRecalculator.php](src/Sylius/Component/Core/OrderProcessing/OrderPricesRecalculator.php)
- [src/Sylius/Component/Core/OrderProcessing/OrderPromotionProcessor.php](src/Sylius/Component/Core/OrderProcessing/OrderPromotionProcessor.php)
- [src/Sylius/Component/Core/OrderProcessing/OrderShipmentProcessor.php](src/Sylius/Component/Core/OrderProcessing/OrderShipmentProcessor.php)
- [src/Sylius/Component/Core/OrderProcessing/OrderTaxesProcessor.php](src/Sylius/Component/Core/OrderProcessing/OrderTaxesProcessor.php)
- [src/Sylius/Component/Core/OrderProcessing/ShippingChargesProcessor.php](src/Sylius/Component/Core/OrderProcessing/ShippingChargesProcessor.php)
- [src/Sylius/Component/Core/Payment/Exception/NotProvidedOrderPaymentException.php](src/Sylius/Component/Core/Payment/Exception/NotProvidedOrderPaymentException.php)
- [src/Sylius/Component/Core/Payment/Provider/OrderPaymentProvider.php](src/Sylius/Component/Core/Payment/Provider/OrderPaymentProvider.php)
- [src/Sylius/Component/Core/Payment/Provider/OrderPaymentProviderInterface.php](src/Sylius/Component/Core/Payment/Provider/OrderPaymentProviderInterface.php)
- [src/Sylius/Component/Core/Resolver/TaxationAddressResolver.php](src/Sylius/Component/Core/Resolver/TaxationAddressResolver.php)
- [src/Sylius/Component/Core/Resolver/TaxationAddressResolverInterface.php](src/Sylius/Component/Core/Resolver/TaxationAddressResolverInterface.php)
- [src/Sylius/Component/Core/Updater/UnpaidOrdersStateUpdater.php](src/Sylius/Component/Core/Updater/UnpaidOrdersStateUpdater.php)
- [src/Sylius/Component/Promotion/Checker/Eligibility/PromotionDurationEligibilityChecker.php](src/Sylius/Component/Promotion/Checker/Eligibility/PromotionDurationEligibilityChecker.php)
- [src/Sylius/Component/Promotion/Checker/Eligibility/PromotionRulesEligibilityChecker.php](src/Sylius/Component/Promotion/Checker/Eligibility/PromotionRulesEligibilityChecker.php)
- [src/Sylius/Component/Promotion/Checker/Eligibility/PromotionSubjectCouponEligibilityChecker.php](src/Sylius/Component/Promotion/Checker/Eligibility/PromotionSubjectCouponEligibilityChecker.php)
- [src/Sylius/Component/Promotion/Checker/Eligibility/PromotionUsageLimitEligibilityChecker.php](src/Sylius/Component/Promotion/Checker/Eligibility/PromotionUsageLimitEligibilityChecker.php)
- [src/Sylius/Component/Shipping/Calculator/CalculatorInterface.php](src/Sylius/Component/Shipping/Calculator/CalculatorInterface.php)
- [src/Sylius/Component/Shipping/Calculator/DelegatingCalculator.php](src/Sylius/Component/Shipping/Calculator/DelegatingCalculator.php)
- [src/Sylius/Component/Shipping/Calculator/DelegatingCalculatorInterface.php](src/Sylius/Component/Shipping/Calculator/DelegatingCalculatorInterface.php)
- [src/Sylius/Component/Shipping/Calculator/FlatRateCalculator.php](src/Sylius/Component/Shipping/Calculator/FlatRateCalculator.php)
- [src/Sylius/Component/Shipping/Calculator/PerUnitRateCalculator.php](src/Sylius/Component/Shipping/Calculator/PerUnitRateCalculator.php)
- [src/Sylius/Component/Shipping/Resolver/CompositeMethodsResolver.php](src/Sylius/Component/Shipping/Resolver/CompositeMethodsResolver.php)

</details>



This page documents Sylius's payment and shipping systems, which handle payment processing and order fulfillment. It covers payment methods with Payum gateway integration, shipping methods with rate calculation, state machines governing payment and shipment lifecycles, and how these systems integrate with the order checkout flow. For order management details, see [Order Management](#4.2). For the checkout process from a customer perspective, see [Cart and Checkout Flow](#4.3). For tax calculation related to payments and shipping, see the taxation sections below.

## System Architecture

The payment and shipping systems are implemented as separate bundles and components following Sylius's bundle-component pattern. Each provides domain logic (components) and Symfony integration (bundles).

### Bundle and Component Structure

```mermaid
graph TB
    subgraph "Bundles - Symfony Integration"
        PaymentBundle[PaymentBundle<br/>sylius/payment-bundle]
        ShippingBundle[ShippingBundle<br/>sylius/shipping-bundle]
        PayumBundle[PayumBundle<br/>sylius/payum-bundle]
        TaxationBundle[TaxationBundle<br/>sylius/taxation-bundle]
    end
    
    subgraph "Components - Business Logic"
        PaymentComp[Payment Component<br/>sylius/payment]
        ShippingComp[Shipping Component<br/>sylius/shipping]
        TaxationComp[Taxation Component<br/>sylius/taxation]
    end
    
    subgraph "External Integration"
        Payum[Payum Library<br/>payum/payum-bundle]
        PayumOffline[Offline Gateway<br/>payum/offline]
    end
    
    subgraph "Core Integration"
        CoreBundle[CoreBundle]
        OrderBundle[OrderBundle]
    end
    
    PaymentBundle --> PaymentComp
    ShippingBundle --> ShippingComp
    TaxationBundle --> TaxationComp
    
    PayumBundle --> PaymentBundle
    PayumBundle --> Payum
    PayumBundle --> PayumOffline
    
    CoreBundle --> PaymentBundle
    CoreBundle --> ShippingBundle
    CoreBundle --> PayumBundle
    CoreBundle --> TaxationBundle
    
    OrderBundle --> PaymentBundle
    OrderBundle --> ShippingBundle
    
    style PaymentBundle fill:#e8f4f8
    style ShippingBundle fill:#e8f4f8
    style PayumBundle fill:#fff4e6
```

**Sources:**
- [src/Sylius/Bundle/PaymentBundle/composer.json:1-80]()
- [src/Sylius/Bundle/ShippingBundle/composer.json:1-83]()
- [src/Sylius/Bundle/PayumBundle/composer.json:1-78]()
- [src/Sylius/Bundle/CoreBundle/composer.json:52-57]()

## Payment System

### Payment Entities and Methods

| Entity | Purpose | Key Interfaces |
|--------|---------|----------------|
| Payment | Represents a single payment transaction | `PaymentInterface` |
| PaymentMethod | Configuration for payment gateway | `PaymentMethodInterface` |
| PaymentSecurityToken | Stores payment gateway data | `PaymentSecurityTokenInterface` |

Payment methods define how customers can pay for orders. Each payment method is configured with:
- Gateway type (e.g., offline, Stripe, PayPal via Payum)
- Enabled/disabled status
- Instructions or configuration per channel
- Fee calculations

**Sources:**
- [src/Sylius/Component/Payment/composer.json:1-70]()
- [src/Sylius/Behat/Context/Setup/OrderContext.php:42-44]()
- [src/Sylius/Bundle/PayumBundle/Model/PaymentSecurityToken.php:19-20]()

### Payment State Machine

The payment lifecycle is managed through state transitions:

```mermaid
stateDiagram-v2
    [*] --> cart: create
    cart --> new: TRANSITION_CREATE
    new --> processing: TRANSITION_PROCESS
    new --> completed: TRANSITION_COMPLETE
    new --> failed: TRANSITION_FAIL
    new --> cancelled: TRANSITION_CANCEL
    processing --> completed: TRANSITION_COMPLETE
    processing --> failed: TRANSITION_FAIL
    completed --> refunded: TRANSITION_REFUND
    failed --> [*]
    cancelled --> [*]
    refunded --> [*]
    
    note right of new
        PaymentTransitions::GRAPH
        Initial state for new payments
    end note
    
    note right of completed
        Payment successfully processed
        Can be refunded
    end note
```

**Payment State Transitions:**

| Transition | From State | To State | Purpose |
|------------|-----------|----------|---------|
| `TRANSITION_CREATE` | cart | new | Initialize payment |
| `TRANSITION_PROCESS` | new | processing | Begin processing |
| `TRANSITION_COMPLETE` | new, processing | completed | Mark as paid |
| `TRANSITION_FAIL` | new, processing | failed | Payment failed |
| `TRANSITION_CANCEL` | new | cancelled | Cancel payment |
| `TRANSITION_REFUND` | completed | refunded | Refund payment |

**Sources:**
- [src/Sylius/Behat/Context/Setup/OrderContext.php:44]()
- [src/Sylius/Behat/Context/Setup/OrderContext.php:692-697]()
- [src/Sylius/Behat/Context/Setup/OrderContext.php:703-708]()
- [src/Sylius/Behat/Context/Setup/OrderContext.php:799-804]()

### Payum Integration

PayumBundle integrates Payum library for payment gateway support. The `PaymentSecurityToken` class [src/Sylius/Bundle/PayumBundle/Model/PaymentSecurityToken.php:16-94]() is a key component for handling secure payment interactions with Payum.

```mermaid
graph LR
    subgraph "Sylius Payment Layer"
        Payment[Payment Entity]
        PaymentMethod[PaymentMethod Entity]
        PaymentSecurityToken[PaymentSecurityToken Entity]
    end
    
    subgraph "PayumBundle Integration"
        PayumBundle[PayumBundle]
        GatewayFactory[Gateway Factory]
        PaymentRequestHandler[Payment Request Handler]
    end
    
    subgraph "Payum Library"
        PayumCore[Payum Core]
        OfflineGateway["Offline Gateway<br/>(payum/offline)"]
        OtherGateways["Payment Gateways<br/>(Stripe, PayPal, etc.)"]
    end
    
    Payment --> PaymentMethod
    Payment --> PaymentSecurityToken
    PaymentMethod --> GatewayFactory
    PaymentRequestHandler --> PaymentSecurityToken
    
    PayumBundle --> GatewayFactory
    PayumBundle --> PaymentRequestHandler
    
    GatewayFactory --> PayumCore
    PayumCore --> OfflineGateway
    PayumCore --> OtherGateways
```

The offline gateway (`payum/offline`) provides a default implementation for manual payment processing without external gateway integration.

**Sources:**
- [src/Sylius/Bundle/PayumBundle/composer.json:30-40]()
- [src/Sylius/Behat/Resources/config/services/contexts/api/email.php:1-10]()
- [src/Sylius/Bundle/PayumBundle/Model/PaymentSecurityToken.php:16-94]()

### Payment Repository and Factory

Key services for payment management:

| Service | Purpose | Class |
|---------|---------|-------|
| `sylius.repository.payment_method` | Query payment methods | `PaymentMethodRepositoryInterface` |
| `sylius.factory.payment` | Create payment instances | `FactoryInterface<Payment>` |
| `sylius.repository.payment_security_token` | Query payment security tokens | Repository interface |
| `sylius.factory.payment_security_token` | Create payment security tokens | Factory interface |

The `OrderPaymentProcessor` [src/Sylius/Component/Core/OrderProcessing/OrderPaymentProcessor.php:25-83]() is responsible for managing payments on an order, including creating new payments via `OrderPaymentProviderInterface` [src/Sylius/Component/Core/OrderProcessing/OrderPaymentProcessor.php:31]() and removing payments via `OrderPaymentsRemoverInterface` [src/Sylius/Component/Core/OrderProcessing/OrderPaymentProcessor.php:32]().

**Sources:**
- [src/Sylius/Behat/Context/Setup/OrderContext.php:66-67]()
- [src/Sylius/Behat/Resources/config/services/contexts/setup.xml:146-147]()
- [src/Sylius/Behat/Resources/config/services/contexts/setup.xml:345-350]()
- [src/Sylius/Component/Core/OrderProcessing/OrderPaymentProcessor.php:25-83]()
- [src/Sylius/Component/Core/Payment/Provider/OrderPaymentProvider.php:1-40]()
- [src/Sylius/Component/Core/Payment/Provider/OrderPaymentProviderInterface.php:1-20]()

## Shipping System

### Shipping Entities and Methods

| Entity | Purpose | Key Interfaces |
|--------|---------|----------------|
| Shipment | Represents physical delivery | `ShipmentInterface` |
| ShippingMethod | Delivery service configuration | `ShippingMethodInterface` |
| ShippingCategory | Product shipping classification | `ShippingCategoryInterface` |
| ShipmentUnit | Individual items in shipment | `ShipmentUnitInterface` |

Shipping methods define delivery options with:
- Calculator for shipping costs (e.g., flat rate, per-unit, weight-based)
- Zone restrictions (geographical areas)
- Shipping category requirements
- Channel-specific configuration

The `ShippingMethodType` form [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingMethodType.php:32-162]() is used to configure shipping methods in the admin panel, allowing selection of calculators and rules.

**Sources:**
- [src/Sylius/Component/Shipping/composer.json:1-71]()
- [src/Sylius/Behat/Context/Setup/OrderContext.php:31-32]()
- [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingMethodType.php:32-162]()
- [src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.en.yml:31-53]()

### Shipment State Machine

The shipment lifecycle tracks physical delivery:

```mermaid
stateDiagram-v2
    [*] --> cart: create
    cart --> ready: TRANSITION_CREATE
    ready --> shipped: TRANSITION_SHIP
    shipped --> returned: TRANSITION_RETURN
    ready --> cancelled: TRANSITION_CANCEL
    shipped --> [*]
    returned --> [*]
    cancelled --> [*]
    
    note right of ready
        ShipmentTransitions::GRAPH
        Ready for fulfillment
    end note
    
    note right of shipped
        Package dispatched
        Tracking code assigned
    end note
```

**Shipment State Transitions:**

| Transition | From State | To State | Purpose |
|------------|-----------|----------|---------|
| `TRANSITION_CREATE` | cart | ready | Mark ready to ship |
| `TRANSITION_SHIP` | ready | shipped | Mark as shipped |
| `TRANSITION_CANCEL` | ready | cancelled | Cancel shipment |
| `TRANSITION_RETURN` | shipped | returned | Process return |

**Sources:**
- [src/Sylius/Behat/Context/Setup/OrderContext.php:48]()
- [src/Sylius/Behat/Context/Setup/OrderContext.php:738-743]()
- [src/Sylius/Behat/Context/Setup/OrderContext.php:792-797]()
- [src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.en.yml:12-19]()

### Shipping Methods and Calculators

Shipping methods use calculator services to determine costs. The `ShippingMethodChoiceType` [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingMethodChoiceType.php:32-106]() is used in the frontend to display available shipping methods and their calculated costs for a given subject. The `OrderShipmentProcessor` [src/Sylius/Component/Core/OrderProcessing/OrderShipmentProcessor.php:27-112]() is responsible for creating and updating shipments on an order, including assigning a default shipping method and processing shipment units.

```mermaid
graph TB
    subgraph "Shipping Method Configuration"
        ShippingMethod[ShippingMethod]
        Calculator[Calculator Type]
        Configuration[Calculator Config]
    end
    
    subgraph "Calculator Registry"
        Registry[Calculator Registry<br/>sylius.registry]
        FlatRate[Flat Rate Calculator<br/>FlatRateCalculator]
        PerUnit[Per Unit Calculator<br/>PerUnitRateCalculator]
        WeightBased[Weight Based Calculator]
        Custom[Custom Calculators]
    end
    
    subgraph "Calculation Context"
        Shipment[Shipment]
        ShipmentUnits[Shipment Units]
        ProductVariants[Product Variants]
    end
    
    ShippingMethod --> Calculator
    ShippingMethod --> Configuration
    Calculator --> Registry
    
    Registry --> FlatRate
    Registry --> PerUnit
    Registry --> WeightBased
    Registry --> Custom
    
    FlatRate --> Shipment
    PerUnit --> ShipmentUnits
    WeightBased --> ProductVariants
```

The `FlatRateConfigurationType` [src/Sylius/Bundle/ShippingBundle/Form/Type/Calculator/FlatRateConfigurationType.php:21-48]() and `PerUnitRateConfigurationType` [src/Sylius/Bundle/ShippingBundle/Form/Type/Calculator/PerUnitRateConfigurationType.php:1-48]() define the forms for configuring these calculators. The `RegisterCalculatorsPass` [src/Sylius/Bundle/ShippingBundle/DependencyInjection/Compiler/RegisterCalculatorsPass.php:1-35]() registers these calculators with the service container.

**Sources:**
- [src/Sylius/Component/Shipping/composer.json:32-33]()
- [src/Sylius/Bundle/ShippingBundle/composer.json:33-35]()
- [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingMethodChoiceType.php:32-106]()
- [src/Sylius/Component/Core/OrderProcessing/OrderShipmentProcessor.php:27-112]()
- [src/Sylius/Component/Shipping/Calculator/FlatRateCalculator.php:1-35]()
- [src/Sylius/Component/Shipping/Calculator/PerUnitRateCalculator.php:1-35]()
- [src/Sylius/Bundle/ShippingBundle/Form/Type/Calculator/FlatRateConfigurationType.php:21-48]()
- [src/Sylius/Bundle/ShippingBundle/Form/Type/Calculator/PerUnitRateConfigurationType.php:1-48]()
- [src/Sylius/Bundle/ShippingBundle/DependencyInjection/Compiler/RegisterCalculatorsPass.php:1-35]()
- [src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.en.yml:21-27]()

### Tracking Shipments

Shipments support tracking codes for delivery monitoring:

**Admin Operations:**

```php
// Specify tracking code (ShowPage.php:88-91)
$this->getElement('shipment_tracking')->setValue($code);

// Ship order with tracking (ShowPage.php:98-101)
$this->getElement('shipment_ship_button')->press();

// View shipped date (ShowPage.php:389-392)
$this->getElement('shipment_shipped_at_date')->getText();
```

**Sources:**
- [src/Sylius/Behat/Page/Admin/Order/ShowPage.php:88-103]()
- [src/Sylius/Behat/Page/Admin/Order/ShowPage.php:389-392]()
- [src/Sylius/Behat/Context/Ui/Admin/ManagingOrdersContext.php:99-103]()
- [src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.en.yml:20]()

### Shipping Categories

Shipping categories classify products for shipping rules:

| Service | Purpose |
|---------|---------|
| `sylius.factory.shipping_category` | Create categories |
| `sylius.repository.shipping_category` | Query categories |

Categories enable complex shipping scenarios like:
- Restricting certain methods to specific product types
- Different rate calculations per category
- Matching requirements for shipping methods

The `ShippingCategoryType` [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingCategoryType.php:1-30]() and `ShippingCategoryChoiceType` [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingCategoryChoiceType.php:1-30]() are used for managing and selecting shipping categories.

**Sources:**
- [src/Sylius/Behat/Resources/config/services/contexts/setup.xml:284-288]()
- [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingCategoryType.php:1-30]()
- [src/Sylius/Bundle/ShippingBundle/Form/Type/ShippingCategoryChoiceType.php:1-30]()
- [src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.en.yml:28-30]()

## Integration with Order Checkout

### Checkout Flow with Payment and Shipping

The order checkout process integrates payment and shipping selection:

```mermaid
sequenceDiagram
    participant C as Customer
    participant O as Order
    participant SM as State Machine
    participant S as Shipment
    participant P as Payment
    
    C->>O: Add items to cart
    C->>O: Specify address
    O->>SM: TRANSITION_ADDRESS
    SM->>O: State: addressed
    
    C->>S: Select shipping method
    O->>SM: TRANSITION_SELECT_SHIPPING
    SM->>O: State: shipping_selected
    
    C->>P: Select payment method
    O->>SM: TRANSITION_SELECT_PAYMENT
    SM->>O: State: payment_selected
    
    C->>O: Complete checkout
    O->>SM: TRANSITION_COMPLETE
    SM->>O: State: new
    SM->>P: Create payment (cart->new)
    SM->>S: Prepare shipment (cart->ready)
```

**Order Checkout Transitions:**

| Transition | State Change | Creates/Updates |
|------------|--------------|-----------------|
| `TRANSITION_ADDRESS` | cart → addressed | Addresses set |
| `TRANSITION_SELECT_SHIPPING` | addressed → shipping_selected | Shipment with method |
| `TRANSITION_SELECT_PAYMENT` | shipping_selected → payment_selected | Payment with method |
| `TRANSITION_COMPLETE` | payment_selected → new | Finalized order |

**Sources:**
- [src/Sylius/Behat/Context/Setup/OrderContext.php:34-36]()
- [src/Sylius/Behat/Context/Setup/OrderContext.php:256-257]()
- [src/Sylius/Behat/Context/Setup/OrderContext.php:314-319]()
- [src/Sylius/Behat/Context/Setup/OrderContext.php:353-354]()

### Setting Shipping and Payment Methods

Test contexts demonstrate the method selection process:

```php
// Select shipping method (OrderContext.php:316-319)
foreach ($order->getShipments() as $shipment) {
    $shipment->setMethod($shippingMethod);
}
$this->applyTransitionOnOrderCheckout($order, OrderCheckoutTransitions::TRANSITION_SELECT_SHIPPING);

// Select payment method (OrderContext.php:349-354)
foreach ($order->getPayments() as $payment) {
    $payment->setMethod($paymentMethod);
}
$this->applyTransitionOnOrderCheckout($order, OrderCheckoutTransitions::TRANSITION_SELECT_PAYMENT);
$this->applyTransitionOnOrderCheckout($order, OrderCheckoutTransitions::TRANSITION_COMPLETE);
```

**Sources:**
- [src/Sylius/Behat/Context/Setup/OrderContext.php:316-354]()
- [src/Sylius/Behat/Context/Setup/OrderContext.php:968-980]()

### Order State Coordination

Orders coordinate multiple state machines. The `UnpaidOrdersStateUpdater` [src/Sylius/Component/Core/Updater/UnpaidOrdersStateUpdater.php:24-73]() is a crucial service that cancels unpaid orders after a configured expiration period, applying the `OrderTransitions::TRANSITION_CANCEL` transition.

```mermaid
graph TB
    subgraph "Order State Machine"
        OrderCart[Order: cart]
        OrderNew[Order: new]
        OrderFulfilled[Order: fulfilled]
        OrderCancelled[Order: cancelled]
    end
    
    subgraph "Payment State Machine"
        PaymentCart[Payment: cart]
        PaymentNew[Payment: new]
        PaymentCompleted[Payment: completed]
    end
    
    subgraph "Shipment State Machine"
        ShipmentCart[Shipment: cart]
        ShipmentReady[Shipment: ready]
        ShipmentShipped[Shipment: shipped]
    end
    
    OrderCart -->|checkout complete| OrderNew
    OrderNew -->|payment + shipment| OrderFulfilled
    OrderNew -->|unpaid expired| OrderCancelled
    
    PaymentCart -->|order placed| PaymentNew
    PaymentNew -->|payment received| PaymentCompleted
    
    ShipmentCart -->|order placed| ShipmentReady
    ShipmentReady -->|dispatched| ShipmentShipped
    
    OrderNew -.requires.-> PaymentCompleted
    OrderNew -.requires.-> ShipmentShipped
```

**Sources:**
- [src/Sylius/Behat/Context/Setup/OrderContext.php:34-36]()
- [src/Sylius/Behat/Context/Setup/OrderContext.php:41-48]()
- [src/Sylius/Component/Core/Updater/UnpaidOrdersStateUpdater.php:24-73]()
- [src/Sylius/Component/Order/OrderTransitions.php:1-20]()

## Tax Calculations

### Tax on Shipping

Shipping charges can have taxes applied. The `ShippingChargesProcessor` [src/Sylius/Component/Core/OrderProcessing/ShippingChargesProcessor.php:25-65]() calculates shipping charges and adds them as `AdjustmentInterface::SHIPPING_ADJUSTMENT` to the shipment.

| Element | Purpose |
|---------|---------|
| Base shipping charge | Method's calculated rate |
| Shipping tax | Tax applied to shipping |
| Total shipping cost | Base + tax |

**Admin Display:**

```php
// Shipping charge and tax display (ShowPage.php:178-189)
public function hasShippingCharge(string $shippingCharge, string $shippingMethodName): bool
{
    $shipping = $this->getElement('shipping', ['%name%' => $shippingMethodName]);
    return 0 === strcasecmp($shippingCharge, $shipping->find('css', '[data-test-base-value]')->getText());
}

public function hasShippingTax(string $shippingTax, string $shippingMethodName): bool
{
    $shipping = $this->getElement('shipping', ['%name%' => $shippingMethodName]);
    return 0 === strcasecmp($shippingTax, $shipping->find('css', '[data-test-tax-value]')->getText());
}
```

**Sources:**
- [src/Sylius/Behat/Page/Admin/Order/ShowPage.php:178-189]()
- [src/Sylius/Behat/Context/Ui/Admin/ManagingOrdersContext.php:418-430]()
- [src/Sylius/Component/Core/OrderProcessing/ShippingChargesProcessor.php:25-65]()

### Tax on Order Items

Order items have both included and excluded tax. The `OrderTaxesProcessor` [src/Sylius/Component/Core/OrderProcessing/OrderTaxesProcessor.php:31-97]() is responsible for applying taxes to the order, including items and shipments, based on the resolved tax zone and configured tax calculation strategies.

**Tax Calculation Types:**

| Type | Description | Usage |
|------|-------------|-------|
| Included tax | Tax included in price | VAT-style pricing |
| Excluded tax | Tax added to price | Sales tax style |

```php
// Tax extraction for order items (OrderUnitTaxesExtension.php:32-51)
public function getIncludedTax(OrderItemInterface $orderItemUnit): int
{
    return $this->getAmount($orderItemUnit, true);
}

public function getExcludedTax(OrderItemInterface $orderItemUnit): int
{
    return $this->getAmount($orderItemUnit, false);
}

private function getAmount(OrderItemInterface $orderItem, bool $neutral): int
{
    $total = array_reduce(
        $orderItem->getAdjustmentsRecursively(AdjustmentInterface::TAX_ADJUSTMENT)->toArray(),
        static fn (int $total, BaseAdjustmentInterface $adjustment) => 
            $neutral === $adjustment->isNeutral() ? $total + $adjustment->getAmount() : $total,
        0,
    );
    return $total;
}
```

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Twig/OrderUnitTaxesExtension.php:1-52]()
- [src/Sylius/Behat/Page/Admin/Order/ShowPage.php:246-258]()
- [src/Sylius/Component/Core/OrderProcessing/OrderTaxesProcessor.php:31-97]()

### Tax Configuration

Tax calculations use the TaxationBundle. The `TaxationAddressResolver` [src/Sylius/Component/Core/Resolver/TaxationAddressResolver.php:1-35]() is used by the `OrderTaxesProcessor` to determine the address for tax calculation.

| Component | Purpose |
|-----------|---------|
| `sylius/taxation` | Core tax calculation logic |
| `TaxationBundle` | Symfony integration |
| Tax categories | Product classification for tax rules |
| Tax rates | Percentage and zone-based rates |

**Sources:**
- [src/Sylius/Bundle/TaxationBundle/composer.json:1-81]()
- [src/Sylius/Component/Taxation/composer.json:1-70]()
- [src/Sylius/Behat/Resources/config/services/contexts/setup.xml:290-297]()
- [src/Sylius/Component/Core/Resolver/TaxationAddressResolver.php:1-35]()
- [src/Sylius/Component/Core/Resolver/TaxationAddressResolverInterface.php:1-20]()

## Admin Interface Operations

### Payment Operations

Administrators can manage payments through the order show page:

**Complete Payment:**

```php
// Mark payment as completed (ShowPage.php:125-137)
public function canCompleteOrderLastPayment(OrderInterface $order): bool
{
    $lastPayment = $order->getLastPayment();
    return $this->hasElement('payment_complete', ['%paymentId%' => $lastPayment->getId()]);
}

public function completeOrderLastPayment(OrderInterface $order): void
{
    $lastPayment = $order->getLastPayment();
    $this->getElement('payment_complete', ['%paymentId%' => $lastPayment->getId()])->submit();
}
```

**Refund Payment:**

```php
// Refund payment (ShowPage.php:139-144)
public function refundOrderLastPayment(OrderInterface $order): void
{
    $lastPayment = $order->getLastPayment();
    $this->getElement('payment_refund', ['%paymentId%' => $lastPayment->getId()])->submit();
}
```

**Sources:**
- [src/Sylius/Behat/Page/Admin/Order/ShowPage.php:125-144]()
- [src/Sylius/Behat/Context/Ui/Admin/ManagingOrdersContext.php:82-95]()

### Shipment Operations

**Ship Order with Tracking:**

```php
// Specify and ship (ManagingOrdersContext.php:99-112)
public function specifyItsTrackingCodeAs(string $trackingCode): void
{
    $this->showPage->specifyTrackingCode($trackingCode);
    $this->sharedStorage->set('tracking_code', $trackingCode);
}

public function iShipThisOrder(OrderInterface $order): void
{
    $this->showPage->shipOrder($order);
}
```

**Check Shipment State:**

```php
// View shipment status (ShowPage.php:77-85)
public function hasShipmentWithState(string $state): bool
{
    foreach ($this->getElement('shipments')->findAll('css', '[data-test-shipment-state]') as $shipmentState) {
        if (0 === strcasecmp($state, $shipmentState->getText())) {
            return true;
        }
    }
    return false;
}
```

**Sources:**
- [src/Sylius/Behat/Page/Admin/Order/ShowPage.php:66-101]()
- [src/Sylius/Behat/Context/Ui/Admin/ManagingOrdersContext.php:99-112]()

### Order Summary Display

The admin order show page displays payment and shipping details:

**Page Elements:**

| Element | Data Attribute | Content |
|---------|---------------|----------|
| Payments section | `[data-test-payments]` | All payments for order |
| Payment method | `[data-test-payment-method]` | Gateway name |
| Payment state | `[data-test-payment-state]` | Current state |
| Payment amount | `[data-test-payment-amount]` | Total amount |
| Shipments section | `[data-test-shipments]` | All shipments for order |
| Shipment method | `[data-test-shipment-method]` | Delivery service |
| Shipment state | `[data-test-shipment-state]` | Current state |
| Tracking code | `[data-test-shipment-tracking]` | Tracking number |
| Shipping charge | `[data-test-base-value]` | Cost before tax |
| Shipping tax | `[data-test-tax-value]` | Tax on shipping |

**Sources:**
- [src/Sylius/Behat/Page/Admin/Order/ShowPage.php:397-432]()

### Email Notifications

Resend confirmation emails for orders and shipments:

```php
// Order confirmation (ShowPage.php:369-377)
public function resendOrderConfirmationEmail(): void
{
    $this->getElement('resend_order_confirmation_email')->click();
}

// Shipment confirmation (ShowPage.php:379-387)
public function resendShipmentConfirmationEmail(): void
{
    $this->getElement('resend_shipment_confirmation_email')->click();
}
```

**Sources:**
- [src/Sylius/Behat/Page/Admin/Order/ShowPage.php:369-387]()
- [src/Sylius/Behat/Context/Ui/Admin/ManagingOrdersContext.php:222-235]()

## Test Infrastructure

### Setup Contexts

Payment and shipping test setup:

**Payment Context (`sylius.behat.context.setup.payment`):**

```xml
<!-- Setup payment methods (setup.xml:155-164) -->
<service id="sylius.behat.context.setup.payment" class="Sylius\Behat\Context\Setup\PaymentContext">
    <argument type="service" id="sylius.behat.shared_storage" />
    <argument type="service" id="sylius.repository.payment_method" />
    <argument type="service" id="sylius.fixture.example_factory.payment_method" />
    <argument type="service" id="sylius.factory.payment_method_translation" />
    <argument type="service" id="sylius.manager.payment_method" />
    <argument type="collection">
        <argument key="offline">Offline</argument>
    </argument>
</service>
```

**Shipping Context (`sylius.behat.context.setup.shipping`):**

```xml
<!-- Setup shipping methods (setup.xml:275-282) -->
<service id="sylius.behat.context.setup.shipping" class="Sylius\Behat\Context\Setup\ShippingContext">
    <argument type="service" id="sylius.behat.shared_storage" />
    <argument type="service" id="sylius.repository.shipping_method" />
    <argument type="service" id="sylius.repository.zone" />
    <argument type="service" id="sylius.fixture.example_factory.shipping_method" />
    <argument type="service" id="sylius.factory.shipping_method_rule" />
    <argument type="service" id="sylius.manager.shipping_method" />
</service>
```

**Sources:**
- [src/Sylius/Behat/Resources/config/services/contexts/setup.xml:155-164]()
- [src/Sylius/Behat/Resources/config/services/contexts/setup.xml:275-282]()

### Testing Complete Orders

Creating customer accounts during checkout is handled by `CustomerAfterCheckoutFactory` [src/Sylius/Component/Core/Factory/CustomerAfterCheckoutFactory.php:1-35]() and `RegistrationAfterCheckoutContext` [src/Sylius/Behat/Context/Ui/Shop/Checkout/RegistrationAfterCheckoutContext.php:1-35]().

```php
// Complete order creation (OrderContext.php:923-944)
private function checkoutUsing(
    OrderInterface $order,
    ShippingMethodInterface $shippingMethod,
    AddressInterface $address,
    PaymentMethodInterface $paymentMethod,
    bool $completeOrder = true,
): void {
    $order->setShippingAddress($address);
    $order->setBillingAddress(clone $address);
    
    $this->applyTransitionOnOrderCheckout($order, OrderCheckoutTransitions::TRANSITION_ADDRESS);
    
    $this->proceedSelectingShippingAndPaymentMethod($order, $shippingMethod, $paymentMethod);
    if ($completeOrder) {
        $this->completeCheckout($order);
    }
}
```

**Sources:**
- [src/Sylius/Behat/Context/Setup/OrderContext.php:923-944]()
- [src/Sylius/Behat/Context/Setup/OrderContext.php:968-980]()
- [src/Sylius/Component/Core/Factory/CustomerAfterCheckoutFactory.php:1-35]()
- [src/Sylius/Component/Core/Factory/CustomerAfterCheckoutFactoryInterface.php:1-20]()
- [src/Sylius/Behat/Context/Ui/Shop/Checkout/RegistrationAfterCheckoutContext.php:1-35]()
- [src/Sylius/Behat/Context/Ui/Shop/RegistrationContext.php:1-50]()
- [src/Sylius/Behat/Page/Shop/Account/RegisterPage.php:1-35]()
- [src/Sylius/Behat/Page/Shop/Account/RegisterPageInterface.php:1-20]()

---

# Page: Taxonomy and Categorization

# Taxonomy and Categorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/admin/product/managing_products/browsing_products_with_main_taxon_without_name.feature](features/admin/product/managing_products/browsing_products_with_main_taxon_without_name.feature)
- [src/Sylius/Behat/Context/Setup/TaxonomyContext.php](src/Sylius/Behat/Context/Setup/TaxonomyContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php)
- [src/Sylius/Behat/Element/Shop/MenuElement.php](src/Sylius/Behat/Element/Shop/MenuElement.php)
- [src/Sylius/Bundle/AddressingBundle/Form/Type/CountryChoiceType.php](src/Sylius/Bundle/AddressingBundle/Form/Type/CountryChoiceType.php)
- [src/Sylius/Bundle/AddressingBundle/Form/Type/ProvinceChoiceType.php](src/Sylius/Bundle/AddressingBundle/Form/Type/ProvinceChoiceType.php)
- [src/Sylius/Bundle/AddressingBundle/Form/Type/ZoneCodeChoiceType.php](src/Sylius/Bundle/AddressingBundle/Form/Type/ZoneCodeChoiceType.php)
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/taxon.yml](src/Sylius/Bundle/AdminBundle/Resources/config/routing/taxon.yml)
- [src/Sylius/Bundle/LocaleBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/LocaleBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/LocaleBundle/DependencyInjection/SyliusLocaleExtension.php](src/Sylius/Bundle/LocaleBundle/DependencyInjection/SyliusLocaleExtension.php)
- [src/Sylius/Bundle/LocaleBundle/Form/Type/LocaleChoiceType.php](src/Sylius/Bundle/LocaleBundle/Form/Type/LocaleChoiceType.php)
- [src/Sylius/Bundle/LocaleBundle/Form/Type/LocaleType.php](src/Sylius/Bundle/LocaleBundle/Form/Type/LocaleType.php)
- [src/Sylius/Bundle/LocaleBundle/Resources/config/services.php](src/Sylius/Bundle/LocaleBundle/Resources/config/services.php)
- [src/Sylius/Bundle/ShopBundle/Resources/config/routing/account.yml](src/Sylius/Bundle/ShopBundle/Resources/config/routing/account.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/config/routing/product_review.yml](src/Sylius/Bundle/ShopBundle/Resources/config/routing/product_review.yml)
- [src/Sylius/Bundle/TaxonomyBundle/DependencyInjection/SyliusTaxonomyExtension.php](src/Sylius/Bundle/TaxonomyBundle/DependencyInjection/SyliusTaxonomyExtension.php)
- [src/Sylius/Bundle/TaxonomyBundle/Doctrine/ORM/TaxonRepository.php](src/Sylius/Bundle/TaxonomyBundle/Doctrine/ORM/TaxonRepository.php)
- [src/Sylius/Bundle/TaxonomyBundle/Form/Type/TaxonPositionType.php](src/Sylius/Bundle/TaxonomyBundle/Form/Type/TaxonPositionType.php)
- [src/Sylius/Bundle/TaxonomyBundle/Resources/config/services.php](src/Sylius/Bundle/TaxonomyBundle/Resources/config/services.php)
- [src/Sylius/Bundle/TaxonomyBundle/Resources/config/services/form.php](src/Sylius/Bundle/TaxonomyBundle/Resources/config/services/form.php)
- [src/Sylius/Bundle/TaxonomyBundle/Resources/config/services/integrations/doctrine/mongodb-odm.php](src/Sylius/Bundle/TaxonomyBundle/Resources/config/services/integrations/doctrine/mongodb-odm.php)
- [src/Sylius/Bundle/TaxonomyBundle/Resources/config/services/integrations/doctrine/orm.php](src/Sylius/Bundle/TaxonomyBundle/Resources/config/services/integrations/doctrine/orm.php)
- [src/Sylius/Bundle/TaxonomyBundle/Resources/config/services/tree_repository.php](src/Sylius/Bundle/TaxonomyBundle/Resources/config/services/tree_repository.php)
- [src/Sylius/Component/Taxonomy/Repository/TaxonRepositoryInterface.php](src/Sylius/Component/Taxonomy/Repository/TaxonRepositoryInterface.php)

</details>



## Purpose and Scope

This document describes Sylius's taxonomy system, which enables hierarchical product categorization through **taxons**. The taxonomy system provides a tree-structured classification mechanism where products can be organized into categories and subcategories, with support for multiple categorizations, internationalization, and positioning.

For product management features, see [Product Management](#4.1). For channel-specific configuration, see [Channel System](#4.5).

---

## Taxon Entity and Core Concepts

A **taxon** represents a category or classification node in Sylius's product taxonomy. Taxons form a hierarchical tree structure where each taxon can have a parent and multiple children.

### Taxon Properties

| Property | Type | Description |
|----------|------|-------------|
| `code` | string | Unique identifier (max 255 chars) |
| `name` | translatable | Display name per locale |
| `slug` | translatable | URL-friendly identifier per locale |
| `description` | translatable | Category description per locale |
| `enabled` | boolean | Visibility flag |
| `position` | integer | Sort order within parent |
| `parent` | TaxonInterface | Parent taxon (null for root) |
| `children` | Collection | Child taxons |

**Sources:** [src/Sylius/Behat/Context/Setup/TaxonomyContext.php:20-40](), [src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:78-92]()

---

## Hierarchical Taxonomy Structure

```mermaid
graph TB
    subgraph "Taxon Tree Structure"
        Root1["Taxon: 'Clothing'<br/>code: CLOTHING<br/>parent: null"]
        Root2["Taxon: 'Electronics'<br/>code: ELECTRONICS<br/>parent: null"]
        
        Child1["Taxon: 'T-Shirts'<br/>code: TSHIRTS<br/>parent: CLOTHING"]
        Child2["Taxon: 'Jeans'<br/>code: JEANS<br/>parent: CLOTHING"]
        
        Child3["Taxon: 'Laptops'<br/>code: LAPTOPS<br/>parent: ELECTRONICS"]
        Child4["Taxon: 'Phones'<br/>code: PHONES<br/>parent: ELECTRONICS"]
        
        GrandChild1["Taxon: 'Men T-Shirts'<br/>code: MEN_TSHIRTS<br/>parent: TSHIRTS"]
        GrandChild2["Taxon: 'Women T-Shirts'<br/>code: WOMEN_TSHIRTS<br/>parent: TSHIRTS"]
    end
    
    Root1 --> Child1
    Root1 --> Child2
    Root2 --> Child3
    Root2 --> Child4
    Child1 --> GrandChild1
    Child1 --> GrandChild2
    
    subgraph "Code Representation"
        TaxonEntity["TaxonInterface"]
        ParentField["parent: ?TaxonInterface"]
        ChildrenField["children: Collection<TaxonInterface>"]
        
        TaxonEntity --> ParentField
        TaxonEntity --> ChildrenField
    end
```

### Creating Taxon Hierarchies

Root taxons are created without a parent. Child taxons reference their parent:

- **Root taxon creation:** [src/Sylius/Behat/Context/Setup/TaxonomyContext.php:42-54]()
- **Child taxon creation:** [src/Sylius/Behat/Context/Setup/TaxonomyContext.php:114-127]()

**Sources:** [src/Sylius/Behat/Context/Setup/TaxonomyContext.php:30-40](), [src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:139-154]()

---

## Product-Taxon Association Model

```mermaid
graph LR
    subgraph "Entity Relationships"
        Product["ProductInterface<br/>code, name, etc."]
        ProductTaxon["ProductTaxonInterface<br/>position, taxon, product"]
        Taxon["TaxonInterface<br/>code, name, slug"]
        
        Product -->|"productTaxons<br/>Collection"| ProductTaxon
        ProductTaxon -->|"taxon<br/>ManyToOne"| Taxon
        ProductTaxon -->|"product<br/>ManyToOne"| Product
        
        Product -.->|"mainTaxon<br/>ManyToOne"| Taxon
    end
    
    subgraph "Code Components"
        ProductTaxonFactory["FactoryInterface<br/>createProductTaxon"]
        ProductTaxonContext["ProductTaxonContext<br/>itBelongsTo()"]
        TaxonomyFormElement["TaxonomyFormElementInterface<br/>chooseMainTaxon()"]
    end
    
    ProductTaxonFactory --> ProductTaxon
    ProductTaxonContext --> ProductTaxon
    TaxonomyFormElement --> Product
```

### Product-Taxon Relationships

Products relate to taxons through the `ProductTaxon` join entity, which includes:
- **position**: Integer value determining product order within the taxon
- **taxon**: Reference to the taxon (category)
- **product**: Reference to the product

Additionally, each product has a single **main taxon**, which is the primary category for the product.

**Key Behaviors:**
- Products can belong to multiple taxons simultaneously
- Each product-taxon association has an independent position value
- The main taxon determines primary categorization for navigation and display
- Deleting a taxon that is a product's main taxon clears the main taxon reference

**Sources:** [src/Sylius/Behat/Context/Setup/ProductContext.php:102-127](), [src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:260-267]()

### ProductTaxon Factory Pattern

Creating a product-taxon association programmatically:

[src/Sylius/Behat/Context/Setup/ProductContext.php:129-143]()

**Sources:** [src/Sylius/Behat/Context/Setup/ProductContext.php:62-76]()

---

## Admin Management Workflow

```mermaid
graph TB
    subgraph "Taxon Management Routes"
        IndexRoute["sylius_admin_taxon_index<br/>/taxons/<br/>Redirects to create"]
        CreateRoute["sylius_admin_taxon_create<br/>/taxons/new<br/>GET, POST"]
        CreateForParentRoute["sylius_admin_taxon_create_for_parent<br/>/taxons/new/{id}<br/>GET, POST"]
        UpdateRoute["sylius_admin_taxon_update<br/>/taxons/{id}/edit<br/>GET, PUT"]
        DeleteRoute["sylius_admin_taxon_delete<br/>/taxons/{id}<br/>DELETE"]
    end
    
    subgraph "Form Processing"
        TaxonType["Sylius\\Bundle\\AdminBundle\\Form\\Type\\TaxonType"]
        FormElement["FormElementInterface<br/>specifyCode(), nameIt(), slugIt()"]
        ImageFormElement["ImageFormElementInterface<br/>attachImage(), removeImageWithType()"]
    end
    
    subgraph "UI Components"
        CreatePage["CreatePageInterface<br/>open(), create()"]
        UpdatePage["UpdatePageInterface<br/>open(), saveChanges()"]
        TreeElement["TreeElementInterface<br/>isTaxonOnTheList(), moveUpTaxon()"]
    end
    
    CreateRoute --> TaxonType
    UpdateRoute --> TaxonType
    TaxonType --> FormElement
    TaxonType --> ImageFormElement
    
    CreatePage --> CreateRoute
    UpdatePage --> UpdateRoute
    TreeElement --> IndexRoute
```

### Taxon CRUD Operations

**Creating Root Taxons:**
- Route: `sylius_admin_taxon_create`
- Form: `Sylius\Bundle\AdminBundle\Form\Type\TaxonType`
- Context: [src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:50-57]()

**Creating Child Taxons:**
- Route: `sylius_admin_taxon_create_for_parent` [src/Sylius/Bundle/AdminBundle/Resources/config/routing/taxon.yml:21-36]()
- Factory method: `createForParent` with parent taxon ID [src/Sylius/Bundle/AdminBundle/Resources/config/routing/taxon.yml:33]()
- Context: [src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:59-65]()

**Updating Taxons:**
- Route: `sylius_admin_taxon_update`
- Code field is immutable after creation
- Context: [src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:68-75]()

**Sources:** [src/Sylius/Bundle/AdminBundle/Resources/config/routing/taxon.yml:1-36](), [src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:33-48]()

---

## Taxon Images and Media

```mermaid
graph LR
    subgraph "Image Management"
        Taxon["TaxonInterface"]
        TaxonImage["ImageInterface"]
        
        Taxon -->|"images<br/>Collection"| TaxonImage
        
        TaxonImage -->|"type: string<br/>banner, thumbnail, etc."| TypeAttr["Image Type"]
        TaxonImage -->|"path: string"| PathAttr["File Path"]
    end
    
    subgraph "Image Operations"
        ImageFormElement["ImageFormElementInterface"]
        AttachImage["attachImage(path, type)"]
        RemoveImage["removeImageWithType(type)"]
        ChangeImage["changeImageWithType(type, path)"]
        
        ImageFormElement --> AttachImage
        ImageFormElement --> RemoveImage
        ImageFormElement --> ChangeImage
    end
    
    subgraph "Image Storage"
        ImageUploader["ImageUploaderInterface"]
        Filesystem["Flysystem Storage"]
        
        ImageUploader --> Filesystem
    end
    
    TaxonImage -.upload.-> ImageUploader
```

### Image Type System

Taxons support multiple images with different types (e.g., "banner", "thumbnail", "icon"). Each image has:
- **file**: Uploaded file reference
- **type**: String identifier for image purpose
- **path**: Storage location after upload

**Image Management Methods:**
- Attaching images: [src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:165-174]()
- Removing images: [src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:176-182]()
- Changing images: [src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:411-416]()

**Sources:** [src/Sylius/Behat/Context/Setup/TaxonomyContext.php:94-111](), [src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:18-19]()

---

## Multi-Locale Support and Translations

```mermaid
graph TB
    subgraph "Translation Entity Structure"
        Taxon["TaxonInterface<br/>code: CLOTHING<br/>enabled: true"]
        TaxonTranslation_EN["TaxonTranslationInterface<br/>locale: en_US<br/>name: Clothing<br/>slug: clothing<br/>description: ..."]
        TaxonTranslation_FR["TaxonTranslationInterface<br/>locale: fr_FR<br/>name: Vêtements<br/>slug: vetements<br/>description: ..."]
        TaxonTranslation_DE["TaxonTranslationInterface<br/>locale: de_DE<br/>name: Kleidung<br/>slug: kleidung<br/>description: ..."]
        
        Taxon -->|translations| TaxonTranslation_EN
        Taxon -->|translations| TaxonTranslation_FR
        Taxon -->|translations| TaxonTranslation_DE
    end
    
    subgraph "Translation Management"
        FormElement["FormElementInterface"]
        NameIt["nameIt(name, localeCode)"]
        SlugIt["slugIt(slug, localeCode)"]
        DescribeIt["describeItAs(description, localeCode)"]
        GenerateSlug["generateSlug(localeCode)"]
        
        FormElement --> NameIt
        FormElement --> SlugIt
        FormElement --> DescribeIt
        FormElement --> GenerateSlug
    end
    
    subgraph "Slug Generation"
        TaxonSlugGenerator["TaxonSlugGeneratorInterface"]
        SlugGenerator["generate(name) -> slug"]
        
        TaxonSlugGenerator --> SlugGenerator
    end
    
    GenerateSlug -.uses.-> TaxonSlugGenerator
```

### Translatable Fields

The following taxon fields are translatable per locale:
- **name**: Display name in each language
- **slug**: URL-friendly identifier (must be unique per locale)
- **description**: Category description text

### Translation Workflow

**Setting Translations:**
[src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:94-102]()

**Slug Generation:**
Slugs can be auto-generated from the name for a specific locale:
[src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:114-120]()

**Multi-Locale Creation:**
[src/Sylius/Behat/Context/Setup/TaxonomyContext.php:57-67]()

**Sources:** [src/Sylius/Behat/Context/Setup/TaxonomyContext.php:32-33](), [src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:40]()

---

## Taxon Positioning and Ordering

```mermaid
graph TB
    subgraph "Position Management"
        TreeElement["TreeElementInterface"]
        MoveUp["moveUpTaxon(taxonName)"]
        MoveDown["moveDownTaxon(taxonName)"]
        GetFirst["getFirstTaxonOnTheList()"]
        GetLast["getLastTaxonOnTheList()"]
        
        TreeElement --> MoveUp
        TreeElement --> MoveDown
        TreeElement --> GetFirst
        TreeElement --> GetLast
    end
    
    subgraph "Product Position in Taxons"
        ProductTaxonEntity["ProductTaxonInterface"]
        PositionField["position: integer"]
        
        ProductTaxonEntity --> PositionField
    end
    
    subgraph "Position Routes"
        UpdatePositions["sylius_admin_product_taxon_update_positions<br/>/taxons/{taxonId}/products/<br/>Update product positions"]
    end
    
    subgraph "Position Grid Actions"
        ManagePositions["update_product_taxon_positions<br/>Grid action template"]
        PositionsPage["IndexPerTaxonPageInterface<br/>Browse products by taxon"]
    end
    
    UpdatePositions --> ProductTaxonEntity
    ManagePositions --> UpdatePositions
    PositionsPage --> ManagePositions
```

### Taxon Position in Tree

Taxons have a `position` field that determines their order among siblings. The admin interface provides move up/down actions:

[src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:192-206]()

### Product Position Within Taxons

When products are associated with taxons via `ProductTaxon`, each association has its own position value. This allows products to be ordered differently in each category:

**Creating positioned associations:**
[src/Sylius/Behat/Context/Setup/ProductContext.php:129-143]()

**Managing positions in admin:**
- Route: `sylius_admin_product_taxon_update_positions`
- Grid action: `update_product_taxon_positions`
- Configuration: [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:34]()

**Viewing products by taxon:**
[src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php:272-295]()

**Sources:** [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product_taxon.yml:1-3](), [src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php:30]()

---

## Taxon State Management

```mermaid
graph LR
    subgraph "Enabled/Disabled State"
        EnabledTaxon["Taxon<br/>enabled: true<br/>Visible in shop"]
        DisabledTaxon["Taxon<br/>enabled: false<br/>Hidden from shop"]
    end
    
    subgraph "State Operations"
        FormElement["FormElementInterface"]
        Enable["enable()"]
        Disable["disable()"]
        IsEnabled["isEnabled() -> bool"]
        
        FormElement --> Enable
        FormElement --> Disable
        FormElement --> IsEnabled
    end
    
    subgraph "Admin Context"
        EnableIt["iEnableIt()"]
        DisableIt["iDisableIt()"]
        
        EnableIt --> Enable
        DisableIt --> Disable
    end
    
    Enable --> EnabledTaxon
    Disable --> DisabledTaxon
```

Taxons can be enabled or disabled, controlling their visibility in the shop:

**Enabling/Disabling:**
[src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:209-222]()

**Checking State:**
[src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:475-489]()

**Sources:** [src/Sylius/Behat/Context/Setup/TaxonomyContext.php:129-147]()

---

## Validation and Constraints

### Code Validation

| Constraint | Description |
|------------|-------------|
| Required | Code must be specified |
| Unique | Code must be unique across all taxons |
| Max Length | 255 characters maximum |

Validation contexts:
[src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:286-335]()

### Slug Validation

| Constraint | Description |
|------------|-------------|
| Required | Slug must be specified per locale |
| Unique | Slug must be unique per locale |
| Format | URL-friendly format |

Validation context:
[src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:293-302]()

### Deletion Constraints

Taxons cannot be deleted if:
1. They are set as a channel's menu taxon
2. They are in use by products (as main taxon or in associations)

**Validation:**
[src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:437-457]()

**Sources:** [src/Sylius/Behat/Context/Ui/Admin/ManagingTaxonsContext.php:305-335]()

---

## Navigation and Menu Integration

```mermaid
graph TB
    subgraph "Admin Menu"
        MainMenu["MainMenuBuilder::createMenu()"]
        CatalogMenu["Catalog Submenu"]
        TaxonsItem["taxons menu item<br/>route: sylius_admin_taxon_create"]
        
        MainMenu --> CatalogMenu
        CatalogMenu --> TaxonsItem
    end
    
    subgraph "Shop Navigation"
        ChannelConfig["ChannelInterface"]
        MenuTaxon["menuTaxon: ?TaxonInterface"]
        
        ChannelConfig --> MenuTaxon
    end
    
    subgraph "Product Categorization"
        ProductIndex["Product Index/Grid"]
        TaxonFilter["Filter by taxon"]
        MainTaxonFilter["Filter by main taxon"]
        
        ProductIndex --> TaxonFilter
        ProductIndex --> MainTaxonFilter
    end
    
    TaxonsItem -.links to.-> TaxonManagement["Taxon Create/Update Pages"]
```

**Admin Menu Configuration:**
[src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:70-77]()

**Channel Menu Taxon:**
Each channel can specify a menu taxon that serves as the root for shop navigation. This taxon and its children populate the shop's category menu.

**Product Filtering:**
Products can be filtered by taxon or main taxon in the admin index:
[src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php:289-313]()

**Sources:** [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:61-77](), [src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php:272-313]()

---

## Key Components Summary

| Component | Path | Purpose |
|-----------|------|---------|
| `TaxonInterface` | Core Component | Taxon entity interface |
| `TaxonTranslationInterface` | Core Component | Taxon translation entity |
| `ProductTaxonInterface` | Core Component | Product-taxon association |
| `TaxonType` | `Sylius\Bundle\AdminBundle\Form\Type\TaxonType` | Admin form type |
| `TaxonSlugGeneratorInterface` | Taxonomy Component | Slug generation |
| `TaxonRepositoryInterface` | [src/Sylius/Component/Taxonomy/Repository/TaxonRepositoryInterface.php]() | Taxon repository |
| `sylius_admin_taxon_create` | [src/Sylius/Bundle/AdminBundle/Resources/config/routing/taxon.yml:2-11]() | Create taxon route |
| `sylius_admin_taxon_update` | [src/Sylius/Bundle/AdminBundle/Resources/config/routing/taxon.yml:2-11]() | Update taxon route |
| `sylius_admin_product_taxon_update_positions` | [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product_taxon.yml]() | Position management route |

**Sources:** [src/Sylius/Bundle/AdminBundle/Resources/config/routing/taxon.yml:1-36](), [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product_taxon.yml:1-3]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Sylius/Behat/Behaviour/Toggles.php](src/Sylius/Behat/Behaviour/Toggles.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php)
- [src/Sylius/Behat/Page/Admin/Locale/IndexPage.php](src/Sylius/Behat/Page/Admin/Locale/IndexPage.php)
- [src/Sylius/Behat/Page/Admin/Locale/IndexPageInterface.php](src/Sylius/Behat/Page/Admin/Locale/IndexPageInterface.php)
- [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php](src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php)
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml](src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml](src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml](src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml](src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml](src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml)
- [src/Sylius/Bundle/UiBundle/.gitignore](src/Sylius/Bundle/UiBundle/.gitignore)
- [src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/UiBundle/DependencyInjection/SyliusUiExtension.php](src/Sylius/Bundle/UiBundle/DependencyInjection/SyliusUiExtension.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services.php](src/Sylius/Bundle/UiBundle/Resources/config/services.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/controller.php](src/Sylius/Bundle/UiBundle/Resources/config/services/controller.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/form.php](src/Sylius/Bundle/UiBundle/Resources/config/services/form.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/twig.php](src/Sylius/Bundle/UiBundle/Resources/config/services/twig.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/twig/error_renderer.php](src/Sylius/Bundle/UiBundle/Resources/config/services/twig/error_renderer.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/twig/ux.php](src/Sylius/Bundle/UiBundle/Resources/config/services/twig/ux.php)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml)

</details>



Sylius provides two distinct user interfaces: the **Shop Interface** for customers to browse products and make purchases, and the **Admin Interface** for store administrators to manage products, orders, and other aspects of the e-commerce platform. This document explains the architecture, components, and customization points of these interfaces.

For information about the core architecture that powers these interfaces, see [Architecture Overview](#1.1).

## UI Architecture

Sylius implements a clear separation between its two main interfaces while sharing common UI components through the `SyliusUiBundle`. This architecture enables specialized experiences for different user types while maintaining consistency and code reuse.

```mermaid
graph TD
    UiBundle["SyliusUiBundle<br>(Core UI Components)"]
    AdminBundle["SyliusAdminBundle<br>(Admin Interface)"]
    ShopBundle["SyliusShopBundle<br>(Shop Interface)"]

    UiBundle --> AdminBundle
    UiBundle --> ShopBundle

    AdminBundle --> AdminTemplates["Admin Templates"]
    AdminBundle --> AdminAssets["Admin Assets"]
    AdminBundle --> AdminRoutes["Admin Routes"]

    ShopBundle --> ShopTemplates["Shop Templates"]
    ShopBundle --> ShopAssets["Shop Assets"]
    ShopBundle --> ShopRoutes["Shop Routes"]

    AdminBundle --> GridSystem["Grid System"]
    ShopBundle --> ProductDisplay["Product Display"]

    GridSystem --> ResourceManagement["Resource Management"]
    ProductDisplay --> ShoppingExperience["Shopping Experience"]
```

The UiBundle serves as the foundation providing shared translations, base templates, and UI components. The Admin and Shop bundles extend this foundation with interface-specific implementations.

Sources:
- src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml
- src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml
- src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml

## UI Bundle Foundation

The `SyliusUiBundle` serves as the foundational layer for all user interfaces in Sylius. It provides shared components, translation infrastructure, and common templates that are utilized by both the Admin and Shop bundles. This approach ensures consistency and reusability across the platform's UIs.

The bundle defines common UI elements and translations, such as general labels, form elements, and action buttons, which are then inherited and potentially overridden by specific interface bundles. For example, the `sylius.ui` translation domain contains many generic labels like `sylius.ui.add` or `sylius.ui.edit` [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:28-29]().

It also integrates with Symfony UX components, allowing for dynamic and interactive UI elements. The configuration for these components, including live component tags and anonymous component template prefixes, is managed within the `SyliusUiBundle` [src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php:30-48]().

For details, see [UI Bundle Foundation](#5.1).

Sources:
- src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml
- src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php
- src/Sylius/Bundle/UiBundle/DependencyInjection/SyliusUiExtension.php

## Admin Interface

The Admin Interface provides a comprehensive system for managing all aspects of a Sylius e-commerce store. It's organized into logical sections for catalog management, sales, customer management, marketing, and configuration.

### Navigation Structure

The Admin menu is built by the `MainMenuBuilder` [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:22]() and organized into hierarchical sections. Each menu item is defined with a label (often a translation key like `sylius.ui.dashboard` [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:56]()) and a route.

```mermaid
graph TD
    Dashboard["Dashboard"]

    Dashboard --> Catalog["Catalog"]
    Dashboard --> Sales["Sales"]
    Dashboard --> Customers["Customers"]
    Dashboard --> Marketing["Marketing"]
    Dashboard --> Configuration["Configuration"]
    Dashboard --> OfficialSupport["Official Support"]
    Dashboard --> Administration["Administration"]

    Catalog --> Products["Products"]
    Catalog --> Taxons["Taxons"]
    Catalog --> Inventory["Inventory"]
    Catalog --> Attributes["Attributes"]
    Catalog --> Options["Options"]
    Catalog --> AssociationTypes["Association Types"]

    Sales --> Orders["Orders"]
    Sales --> Payments["Payments"]
    Sales --> Shipments["Shipments"]

    Customers --> CustomersList["Customers List"]
    Customers --> Groups["Customer Groups"]

    Marketing --> CartPromotions["Cart Promotions"]
    Marketing --> CatalogPromotions["Catalog Promotions"]
    Marketing --> ProductReviews["Product Reviews"]

    Configuration --> Channels["Channels"]
    Configuration --> Countries["Countries"]
    Configuration --> Currencies["Currencies"]
    Configuration --> PaymentMethods["Payment Methods"]
    Configuration --> ShippingMethods["Shipping Methods"]
    Configuration --> Locales["Locales"]
    Configuration --> AdminUsers["Administrators"]
```

Sources:
- src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php
- src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml

### Admin Routes

The admin routes are prefixed with `/admin` by default (configurable via `SYLIUS_ADMIN_ROUTING_PATH_NAME` environment variable) [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:8-9]() and organized by resource type. The main routing file `src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml` imports specific routes for each resource type, such as `sylius_admin_product` for product management [src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml:66]().

For details, see [Admin Interface](#5.2).

Sources:
- src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml
- src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml

## Shop Interface

The Shop Interface is the customer-facing storefront that allows users to browse products, make purchases, and manage their accounts.

### Product Browsing Flow

The product browsing experience is central to the shop interface:

```mermaid
graph TD
    HomePage["Homepage"] --> TaxonPage["Taxon/Category Page"]
    TaxonPage --> ProductIndex["Product Listing Page"]
    ProductIndex --> ProductShow["Product Detail Page"]
    ProductShow --> Cart["Shopping Cart"]

    ProductIndex -- "Filter/Sort" --> ProductIndex
    ProductShow -- "Select Variant" --> ProductShow
    ProductShow -- "Add to Cart" --> Cart

    subgraph "Product Repository"
        findLatestByChannel["findLatestByChannel()"]
        createShopListQueryBuilder["createShopListQueryBuilder()"]
        findOneByChannelAndSlug["findOneByChannelAndSlug()"]
    end

    TaxonPage -- "Query Products" --> createShopListQueryBuilder
    HomePage -- "Featured Products" --> findLatestByChannel
    ProductShow -- "Find Product" --> findOneByChannelAndSlug
```

The product show page is a complex component that displays product details, variants, options, images, pricing, and add-to-cart functionality.

### Shop Grid System

The shop also uses grids, particularly for customer account areas like order history. The `sylius_shop_account_order` grid [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml:6]() defines how customer orders are displayed, including fields for order number, date, shipping address, total, and state. It also includes actions like `shop_show` to view order details and `shop_pay` to proceed with payment [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml:53-69]().

```mermaid
graph LR
    ShopAccount["Shop Account"] --> OrderGrid["Order History Grid"]
    OrderGrid --> OrderShow["Order Details"]

    OrderGrid -- "Lists Orders" --> CustomerOrders["Customer Orders"]
    OrderShow -- "Shows Details" --> OrderDetails["Order Details"]
```

For details, see [Shop Interface](#5.3).

Sources:
- src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml

## Forms and Validation

Sylius leverages Symfony's Form component for building forms across both Admin and Shop interfaces. This includes a robust system for defining form types, extending existing forms, transforming data, and applying validation constraints.

Form types are defined as services and tagged with `form.type`. For example, the `SecurityLoginType` is defined as `sylius.form.type.security_login` and tagged as `form.type` [src/Sylius/Bundle/UiBundle/Resources/config/services/form.php:21](). Validation rules are typically defined using Symfony's Validator component, allowing for flexible validation logic and error message localization.

For details, see [Forms and Validation](#5.4).

Sources:
- src/Sylius/Bundle/UiBundle/Resources/config/services/form.php

## Grid System

The grid system is a core component in Sylius user interfaces, primarily used in the admin interface but also in some parts of the shop. It provides a flexible way to display tabular data with features like filtering, sorting, and bulk actions.

### Grid Definition Structure

A grid definition typically includes:

1.  **Driver**: Specifies the data source (usually Doctrine ORM)
2.  **Fields**: Defines what columns to display, often using Twig templates for custom rendering [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:20-27]()
3.  **Filters**: Specifies available filters, which can be of various types like `string`, `date`, `entity`, or `select` [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:39-50]()
4.  **Actions**: Defines item and bulk actions, such as `create`, `update`, `delete`, or `apply_transition` [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:21-27]()
5.  **Sorting**: Default and available sorting options

Example grid configuration for products:

```yaml
sylius_grid:
    grids:
        sylius_admin_product:
            driver:
                name: doctrine/orm
                options:
                    class: "%sylius.model.product.class%"
                    repository:
                        method: createListQueryBuilder
                        arguments: ["expr:service('sylius.context.locale').getLocaleCode()"]
            sorting:
                code: asc
            fields:
                image:
                    type: twig
                    label: sylius.ui.image
                    path: .
                    options:
                        template: "@SyliusAdmin/product/grid/field/product_image.html.twig"
                # more fields...
            filters:
                search:
                    type: string
                    label: sylius.ui.search
                    options:
                        fields: [code, translation.name]
                # more filters...
            actions:
                # various actions...
```

For details, see [Grid System](#5.5).

Sources:
- src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml
- src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml

## Internationalization and Localization

Sylius provides comprehensive support for internationalization (i18n) and localization (l10n), allowing stores to operate in multiple languages and currencies across different channels.

Locale management is handled through the Admin interface, where administrators can add or remove available locales [src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php:44-48](). The system uses Symfony's Translation component, with translation messages stored in YAML files, such as `messages.en.yml` for English translations [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:1](). This allows for easy customization and extension of all UI texts.

Currency handling and channel-specific locale configurations are also integral parts of the localization system, ensuring that product prices and content are displayed correctly based on the customer's context.

For details, see [Internationalization and Localization](#5.6).

Sources:
- src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml
- src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php

## UI Components

Sylius provides several UI components used across both interfaces:

### Modals and Confirmations

Modals are used for confirmations (e.g., deletion) and additional information. The shop interface uses components like:

```html
{% component 'sylius_shop:delete_modal', {
    id: id,
    path: path,
    label: action.label,
    icon: action.icon
} %}
```

Sources:
- src/Sylius/Bundle/ShopBundle/templates/shared/components/delete_modal.html.twig
- src/Sylius/Bundle/ShopBundle/templates/shared/components/confirmation_modal.html.twig

### Grid Actions

Grid actions provide consistent buttons for CRUD operations:

```html
{% import '@SyliusShop/shared/buttons.html.twig' as buttons %}

{{ buttons.default(path, label, 'update', null, 'btn-sm btn-outline-gray') }}
```

Sources:
- src/Sylius/Bundle/ShopBundle/templates/grid/action/update.html.twig
- src/Sylius/Bundle/ShopBundle/templates/grid/action/delete.html.twig
- src/Sylius/Bundle/ShopBundle/templates/grid/action/list.html.twig

## Customization Points

Sylius provides several ways to customize the user interfaces:

1.  **Template Overriding**: Override specific templates in your project's templates directory
2.  **Grid Customization**: Modify grid definitions to change how resources are displayed
3.  **Menu Customization**: Add, remove, or modify menu items by listening to menu events
4.  **Form Customization**: Extend or replace form types for customized data entry
5.  **Asset Overrides**: Replace CSS and JavaScript to customize look and behavior

## Technical Implementation Details

### Admin Interface Request Flow

```mermaid
graph TD
    Request["Admin Request<br>/admin/products"] --> AdminController["AdminController"]
    AdminController --> Repository["ProductRepository"]
    Repository --> QueryBuilder["QueryBuilder"]
    QueryBuilder --> Data["Product Data"]
    Data --> GridHandler["Grid Handler"]
    GridHandler --> GridView["Grid View"]
    GridView --> Response["Response<br>(HTML Grid)"]
```

Sources:
- src/Sylius/Bundle/AdminBundle/Resources/config/routing/product.yml
- src/Sylius/Component/Core/Repository/ProductRepositoryInterface.php

### Shop Interface Product Flow

```mermaid
graph TD
    Request["Shop Request<br>/products/my-product"] --> ShopController["ShopController"]
    ShopController --> ChannelContext["ChannelContext"]
    ShopController --> Repository["ProductRepository"]
    ChannelContext --> Channel["Current Channel"]
    Repository --> findBySlug["findOneByChannelAndSlug()"]
    Channel --> findBySlug
    findBySlug --> ProductData["Product Data"]
    ProductData --> ProductShow["Product Show Template"]
    ProductShow --> Response["Response<br>(Product Page)"]
```

Sources:
- src/Sylius/Behat/Context/Ui/Shop/ProductContext.php
- src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php:158-185

## JavaScript Components

The Shop interface uses Bootstrap JavaScript components for dropdowns, tooltips, and other interactive elements:

```javascript
// Initialize tooltips
(() => {
    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach((tooltipTriggerEl) => {
        new bootstrap.Tooltip(tooltipTriggerEl);
    });
})();
```

Sources:
- src/Sylius/Bundle/ShopBundle/Resources/assets/scripts/bootstrap.js

## Conclusion

Sylius provides a flexible and comprehensive UI system with separate interfaces for administrators and customers. The component-based architecture allows for extensive customization while maintaining consistency and best practices. Both interfaces leverage shared components like the grid system, but tailor the experience to their specific user needs.

---

# Page: UI Bundle Foundation

# UI Bundle Foundation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Sylius/Bundle/UiBundle/.gitignore](src/Sylius/Bundle/UiBundle/.gitignore)
- [src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/UiBundle/DependencyInjection/SyliusUiExtension.php](src/Sylius/Bundle/UiBundle/DependencyInjection/SyliusUiExtension.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services.php](src/Sylius/Bundle/UiBundle/Resources/config/services.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/controller.php](src/Sylius/Bundle/UiBundle/Resources/config/services/controller.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/form.php](src/Sylius/Bundle/UiBundle/Resources/config/services/form.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/twig.php](src/Sylius/Bundle/UiBundle/Resources/config/services/twig.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/twig/error_renderer.php](src/Sylius/Bundle/UiBundle/Resources/config/services/twig/error_renderer.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/twig/ux.php](src/Sylius/Bundle/UiBundle/Resources/config/services/twig/ux.php)

</details>



## Purpose and Scope

The UI Bundle (`SyliusUiBundle`) serves as the foundational presentation layer for Sylius, providing shared UI components, translation infrastructure, menu systems, and common templates that are reused by both the Admin Bundle and Shop Bundle. This bundle contains framework-agnostic UI abstractions that prevent code duplication across the different user-facing interfaces.

For information about the Admin-specific interface implementation, see [Admin Interface](#5.2). For the Shop-specific interface, see [Shop Interface](#5.3). For grid-specific functionality, see [Grid System](#5.5). For internationalization features, see [Internationalization and Localization](#5.6).

---

## Bundle Dependency Architecture

The UI Bundle acts as a shared foundation that both AdminBundle and ShopBundle extend. This architectural pattern ensures consistent UI components and translations across all interfaces.

**Diagram: Bundle Import Hierarchy**

```mermaid
graph TD
    UiBundle["SyliusUiBundle<br/>Foundation Layer"]
    AdminBundle["SyliusAdminBundle<br/>Admin Interface"]
    ShopBundle["SyliusShopBundle<br/>Shop Interface"]
    
    AdminConfig["@SyliusAdminBundle/.../config.yml"]
    ShopConfig["@SyliusShopBundle/.../config.yml"]
    UiConfig["@SyliusUiBundle/.../config.yml"]
    
    AdminTranslations["messages.en.yml<br/>Admin-specific"]
    ShopTranslations["messages.en.yml<br/>Shop-specific"]
    UiTranslations["messages.en.yml<br/>Shared UI strings"]
    
    AdminConfig -->|"imports"| UiConfig
    ShopConfig -->|"imports"| UiConfig
    
    AdminBundle -->|"depends on"| UiBundle
    ShopBundle -->|"depends on"| UiBundle
    
    AdminBundle -.->|"overrides"| AdminTranslations
    ShopBundle -.->|"overrides"| ShopTranslations
    UiBundle -.->|"provides"| UiTranslations
    
    AdminTranslations -->|"extends"| UiTranslations
    ShopTranslations -->|"extends"| UiTranslations
```

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:1-2]()
- [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:4-5]()

The configuration import pattern ensures that both presentation bundles inherit the base UI configuration:

```yaml
# AdminBundle config.yml
imports:
    - { resource: "@SyliusUiBundle/Resources/config/app/config.yml" }
```

```yaml
# ShopBundle config.yml
imports:
    - { resource: "@SyliusUiBundle/Resources/config/app/config.yml" }
```

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:1-2]()
- [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:4-5]()

---

## Translation Infrastructure

The UI Bundle provides a comprehensive translation system with over 1,000 pre-defined UI strings in the `sylius.ui` namespace. These translations cover common interface elements, form labels, actions, and messages that are shared across both Admin and Shop interfaces.

**Diagram: Translation Key Organization**

```mermaid
graph TB
    Root["sylius namespace"]
    
    Form["sylius.form<br/>Form-related translations"]
    UI["sylius.ui<br/>UI-related translations"]
    Menu["sylius.menu<br/>Menu-related translations"]
    
    FormLogin["login.username<br/>login.password<br/>login.remember_me"]
    FormOption["option.name"]
    FormNotes["notes"]
    
    UIActions["add, edit, delete<br/>save, cancel, create"]
    UIStates["active, inactive<br/>enabled, disabled"]
    UILabels["dashboard, login<br/>profile, settings"]
    UIMessages["success, error<br/>confirmation"]
    
    Root --> Form
    Root --> UI
    Root --> Menu
    
    Form --> FormLogin
    Form --> FormOption
    Form --> FormNotes
    
    UI --> UIActions
    UI --> UIStates
    UI --> UILabels
    UI --> UIMessages
```

**Sources:**
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:1-979]()

### Translation Categories

The base UI translations are organized into logical categories:

| Category | Key Prefix | Examples | Purpose |
|----------|-----------|----------|---------|
| **Form Elements** | `sylius.form.*` | `login.username`, `login.password` | Common form field labels |
| **UI Actions** | `sylius.ui.{action}` | `add`, `edit`, `delete`, `save`, `cancel` | Action buttons and links |
| **UI States** | `sylius.ui.{state}` | `active`, `inactive`, `enabled`, `disabled` | Entity state labels |
| **UI Labels** | `sylius.ui.{label}` | `dashboard`, `profile`, `settings` | General interface labels |
| **Navigation** | `sylius.ui.{nav}` | `back`, `next`, `previous` | Navigation elements |
| **Messages** | `sylius.ui.{message}` | `success`, `error`, `confirmation` | User feedback messages |

**Sources:**
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:1-50]()
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:12-979]()

### Bundle-Specific Translation Extensions

Both AdminBundle and ShopBundle extend the base translations with their specific needs:

**AdminBundle Extensions:**
- Menu structure translations (`sylius.menu.admin.main.*`)
- Admin-specific UI elements (`sylius.ui.admin_user`, `sylius.ui.catalog_promotion`)
- Email templates (`sylius.email.shipment_confirmation.*`)

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml:1-129]()

---

## Twig UX and Component System

The UI Bundle integrates Symfony UX components to provide modern, interactive UI elements. This system supports both live components (server-rendered with real-time updates) and anonymous components (reusable template fragments).

**Diagram: Twig UX Component Architecture**

```mermaid
graph TB
    SyliusUiConfig["sylius_ui configuration<br/>in config.yml"]
    
    TwigUxSection["twig_ux section"]
    LiveComponents["live_component_tags"]
    AnonymousComponents["anonymous_component_template_prefixes"]
    DefaultTemplate["component_default_template"]
    
    AdminLive["admin:<br/>route: sylius_admin_live_component"]
    ShopLive["shop:<br/>route: sylius_shop_live_component"]
    ShopAccountLive["shop_account:<br/>route: sylius_shop_account_live_component"]
    
    AdminPrefix["sylius_admin:<br/>@SyliusAdmin/shared/components"]
    ShopPrefix["sylius_shop:<br/>@SyliusShop/shared/components"]
    
    DefaultTwig["@SyliusUi/components/default.html.twig"]
    
    SyliusUiConfig --> TwigUxSection
    
    TwigUxSection --> LiveComponents
    TwigUxSection --> AnonymousComponents
    TwigUxSection --> DefaultTemplate
    
    LiveComponents --> AdminLive
    LiveComponents --> ShopLive
    LiveComponents --> ShopAccountLive
    
    AnonymousComponents --> AdminPrefix
    AnonymousComponents --> ShopPrefix
    
    DefaultTemplate --> DefaultTwig
```

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:52-59]()
- [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:73-82]()
- [src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php:30-48]()

### Live Component Configuration

Live components enable server-rendered interactivity without writing JavaScript. Each bundle registers its own live component routes:

```yaml
# AdminBundle configuration
sylius_ui:
    twig_ux:
        live_component_tags:
            admin:
                route: sylius_admin_live_component
```

```yaml
# ShopBundle configuration
sylius_ui:
    twig_ux:
        live_component_tags:
            shop:
                route: sylius_shop_live_component
            shop_account:
                route: sylius_shop_account_live_component
```

The `SyliusUiExtension` processes these configurations and sets parameters for the Twig UX integration [src/Sylius/Bundle/UiBundle/DependencyInjection/SyliusUiExtension.php:32](). The `Configuration` class defines the structure for `live_component_tags`, requiring a `route` attribute for each tag [src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php:34-41]().

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:52-56]()
- [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:73-82]()
- [src/Sylius/Bundle/UiBundle/DependencyInjection/SyliusUiExtension.php:32]()
- [src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php:34-41]()

### Anonymous Component Template Prefixes

Anonymous components allow reusable template fragments to be referenced by simple names. The prefix configuration maps component namespaces to template directories:

| Prefix | Template Directory | Purpose |
|--------|-------------------|---------|
| `sylius_admin` | `@SyliusAdmin/shared/components` | Admin-specific components |
| `sylius_shop` | `@SyliusShop/shared/components` | Shop-specific components |

This allows templates to reference components like `<twig:sylius_admin:ComponentName />` without full paths. The `ComponentTemplateFinder` service, decorated by `sylius.twig.ux.component_template_finder`, uses these prefixes to locate templates [src/Sylius/Bundle/UiBundle/Resources/config/services/twig/ux.php:22-28]().

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:57-58]()
- [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:80-81]()
- [src/Sylius/Bundle/UiBundle/Resources/config/services/twig/ux.php:22-28]()

---

## Menu System

The UI Bundle provides a menu building infrastructure based on KnpMenuBundle, with an event-driven extension system that allows customization of menus throughout the application.

**Diagram: Menu System Architecture**

```mermaid
graph TB
    MenuBuilder["MainMenuBuilder"]
    EventDispatcher["EventDispatcherInterface"]
    MenuFactory["FactoryInterface<br/>(KnpMenu)"]
    MenuEvent["MenuBuilderEvent<br/>from SyliusUiBundle"]
    
    CreateMenu["createMenu(array options): ItemInterface"]
    
    BuildMenu["Build menu structure:<br/>- addDashboardItem<br/>- addCatalogSubMenu<br/>- addSalesSubMenu<br/>- addCustomersSubMenu<br/>- addMarketingSubMenu<br/>- addConfigurationSubMenu"]
    
    DispatchEvent["dispatch(MenuBuilderEvent)"]
    
    CustomListeners["Custom event listeners<br/>can modify menu"]
    
    MenuBuilder --> CreateMenu
    CreateMenu --> BuildMenu
    BuildMenu --> DispatchEvent
    
    MenuBuilder --> MenuFactory
    MenuBuilder --> EventDispatcher
    
    DispatchEvent --> MenuEvent
    MenuEvent --> CustomListeners
    
    MenuEvent -.->|"sylius.menu.admin.main"| CustomListeners
```

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:14-49]()

### Menu Builder Implementation

The `MainMenuBuilder` class demonstrates the menu construction pattern:

```php
final readonly class MainMenuBuilder
{
    public const EVENT_NAME = 'sylius.menu.admin.main';

    public function __construct(
        private FactoryInterface $factory,
        private EventDispatcherInterface $eventDispatcher,
        private RouterInterface $router,
    ) {
    }

    public function createMenu(array $options): ItemInterface
    {
        $menu = $this->factory->createItem('root');

        $this->addDashboardItem($menu);
        $this->addCatalogSubMenu($menu);
        $this->addSalesSubMenu($menu);
        // ... other submenu methods

        $this->eventDispatcher->dispatch(
            new MenuBuilderEvent($this->factory, $menu), 
            self::EVENT_NAME
        );

        return $menu;
    }
}
```

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:22-49]()

### MenuBuilderEvent Extension Point

The `MenuBuilderEvent` class (provided by UiBundle) allows external code to modify menus after their initial construction. This event is dispatched with the event name `sylius.menu.admin.main`, enabling plugins and customizations to add, remove, or modify menu items.

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:18]()
- [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:46]()

### Menu Item Structure

Menu items support rich metadata through KnpMenu's API:

| Method | Purpose | Example |
|--------|---------|---------|
| `setLabel()` | Set translation key | `sylius.ui.dashboard` |
| `setLabelAttribute()` | Add icon or other attributes | `['icon' => 'tabler:dashboard']` |
| `setUri()` / `setRoute()` | Define navigation target | `sylius_admin_dashboard` |
| `setExtra()` | Add custom metadata | `['always_open' => true]` |
| `addChild()` | Add submenu item | Create hierarchical menus |

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:51-58]()
- [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:61-126]()

---

## Grid Template System

The UI Bundle provides template overrides for the Grid system that are shared across Admin and Shop interfaces. These templates define the rendering of grid actions, bulk actions, and filters.

**Diagram: Grid Template Organization**

```mermaid
graph TB
    SyliusGrid["sylius_grid configuration"]
    
    Templates["templates section"]
    
    Actions["action templates"]
    BulkActions["bulk_action templates"]
    Filters["filter templates"]
    
    ActionDefault["default:<br/>@SyliusAdmin/shared/grid/action/default.html.twig"]
    ActionCreate["create, update, delete, show"]
    ActionCustom["Resource-specific actions"]
    
    BulkDelete["delete:<br/>@SyliusAdmin/shared/grid/bulk_action/delete.html.twig"]
    
    FilterBoolean["boolean, date, string"]
    FilterEntity["entity, entities"]
    FilterAutocomplete["ux_autocomplete"]
    
    SyliusGrid --> Templates
    
    Templates --> Actions
    Templates --> BulkActions
    Templates --> Filters
    
    Actions --> ActionDefault
    Actions --> ActionCreate
    Actions --> ActionCustom
    
    BulkActions --> BulkDelete
    
    Filters --> FilterBoolean
    Filters --> FilterEntity
    Filters --> FilterAutocomplete
```

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:16-50]()

### Grid Action Templates

Grid actions define how users interact with individual grid rows. The Admin bundle provides numerous action templates:

| Action Type | Template Path | Purpose |
|------------|---------------|---------|
| `default` | `@SyliusAdmin/shared/grid/action/default.html.twig` | Generic action button |
| `create` | `@SyliusAdmin/shared/grid/action/create.html.twig` | Create new resource |
| `update` | `@SyliusAdmin/shared/grid/action/update.html.twig` | Edit existing resource |
| `delete` | `@SyliusAdmin/shared/grid/action/delete.html.twig` | Delete resource |
| `show` | `@SyliusAdmin/shared/grid/action/show.html.twig` | View resource details |
| `apply_transition` | `@SyliusAdmin/shared/grid/action/apply_transition.html.twig` | State machine transitions |

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:17-27]()

### Resource-Specific Action Templates

Some resources require specialized action rendering:

| Resource | Action | Template | Purpose |
|----------|--------|----------|---------|
| Product | `generate_variants` | `@SyliusAdmin/product/grid/action/generate_variants.html.twig` | Variant generation |
| Product Variant | `price_history` | `@SyliusAdmin/product_variant/grid/action/price_history.html.twig` | Price history view |
| Shipment | `ship_with_tracking_code` | `@SyliusAdmin/shipment/grid/action/ship_with_tracking_code.html.twig` | Shipping with tracking |
| Catalog Promotion | `delete_catalog_promotion` | `@SyliusAdmin/catalog_promotion/grid/action/delete.html.twig` | Special delete handling |

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:28-36]()

### Grid Filter Templates

Filters enable users to narrow down grid results. Each filter type has a corresponding template:

| Filter Type | Template | Data Types |
|------------|----------|------------|
| `boolean` | `@SyliusAdmin/shared/grid/filter/boolean.html.twig` | True/False checkboxes |
| `date` | `@SyliusAdmin/shared/grid/filter/date.html.twig` | Date range pickers |
| `string` | `@SyliusAdmin/shared/grid/filter/string.html.twig` | Text search |
| `entity` | `@SyliusAdmin/shared/grid/filter/entity.html.twig` | Single entity selection |
| `entities` | `@SyliusAdmin/shared/grid/filter/entities.html.twig` | Multiple entity selection |
| `money` | `@SyliusAdmin/shared/grid/filter/money.html.twig` | Currency-aware filtering |
| `ux_autocomplete` | `@SyliusAdmin/shared/grid/filter/autocomplete.html.twig` | Autocomplete search |

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:39-50]()

---

## Sylius UI Configuration Structure

The `sylius_ui` configuration block provides a central point for configuring UI-related features across both Admin and Shop bundles.

**Diagram: Configuration Hierarchy**

```mermaid
graph TB
    Config["sylius_ui configuration"]
    
    TwigUx["twig_ux"]
    TwigHooks["sylius_twig_hooks<br/>(separate bundle)"]
    
    LiveTags["live_component_tags"]
    AnonymousPrefix["anonymous_component_template_prefixes"]
    DefaultTemplate["component_default_template"]
    
    HooksConfig["enable_autoprefixing: true<br/>hook_name_section_separator: '#'"]
    
    Config --> TwigUx
    Config -.->|"related configuration"| TwigHooks
    
    TwigUx --> LiveTags
    TwigUx --> AnonymousPrefix
    TwigUx --> DefaultTemplate
    
    TwigHooks --> HooksConfig
```

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:52-59]()
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:80-82]()
- [src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php:28-50]()

### Twig Hooks Configuration

Twig Hooks (via `sylius_twig_hooks`) provides a template extension system that works alongside the UI Bundle:

```yaml
sylius_twig_hooks:
    enable_autoprefixing: true
    hook_name_section_separator: '#'
```

This configuration enables:
- **Autoprefixing**: Automatically prefixes hook names with bundle identifiers
- **Section separator**: Uses `#` to separate hook names from section identifiers (e.g., `sylius_admin.channel.create#content`)

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:80-82]()

---

## Integration with Other Bundles

The UI Bundle's foundational role means it integrates with several other Sylius bundles and external libraries.

**Diagram: UI Bundle Integration Points**

```mermaid
graph TB
    UiBundle["SyliusUiBundle"]
    
    GridBundle["SyliusGridBundle<br/>Grid system"]
    TwigHooksBundle["SyliusTwigHooksBundle<br/>Template hooks"]
    KnpMenuBundle["KnpMenuBundle<br/>Menu system"]
    SymfonyUX["Symfony UX<br/>Live components"]
    
    AdminBundle["AdminBundle"]
    ShopBundle["ShopBundle"]
    
    GridTemplates["Grid templates<br/>actions, filters"]
    MenuEvents["MenuBuilderEvent"]
    LiveComponentRoutes["Live component routes"]
    
    UiBundle -->|"provides"| GridTemplates
    UiBundle -->|"provides"| MenuEvents
    UiBundle -->|"configures"| LiveComponentRoutes
    
    UiBundle -.->|"uses"| GridBundle
    UiBundle -.->|"uses"| TwigHooksBundle
    UiBundle -.->|"uses"| KnpMenuBundle
    UiBundle -.->|"uses"| SymfonyUX
    
    AdminBundle -->|"extends"| UiBundle
    ShopBundle -->|"extends"| UiBundle
    
    AdminBundle -->|"overrides"| GridTemplates
    ShopBundle -->|"overrides"| GridTemplates
```

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:1-86]()
- [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:1-86]()

### Key Integration Points

1. **Grid System Integration**: UI Bundle provides default grid templates that bundles can override
2. **Menu System Integration**: `MenuBuilderEvent` allows extensions to modify menus
3. **Twig Hooks Integration**: Template extension points for customization
4. **Symfony UX Integration**: Live component and anonymous component configuration. The `SyliusUiExtension` also prepends configuration for `ux_icons` to define icon sets like `tabler` and `flagpack` [src/Sylius/Bundle/UiBundle/DependencyInjection/SyliusUiExtension.php:38-61]().
5. **Translation Integration**: Base translation keys that bundles extend
6. **Form Types**: The bundle defines common form types like `SecurityLoginType` [src/Sylius/Bundle/UiBundle/Resources/config/services/form.php:17-21]().
7. **Controllers**: Common controllers such as `SecurityController` are defined here [src/Sylius/Bundle/UiBundle/Resources/config/services/controller.php:22-33]().
8. **Twig Extensions**: Custom Twig extensions like `PercentageExtension`, `MergeRecursiveExtension`, and `RedirectPathExtension` are provided [src/Sylius/Bundle/UiBundle/Resources/config/services/twig.php:17-35]().
9. **Error Renderer**: The bundle decorates the default Twig error renderer to provide custom error page handling [src/Sylius/Bundle/UiBundle/Resources/config/services/twig/error_renderer.php:17-29]().

**Sources:**
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:16-50]()
- [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:18]()
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:52-59]()
- [src/Sylius/Bundle/UiBundle/DependencyInjection/SyliusUiExtension.php:38-61]()
- [src/Sylius/Bundle/UiBundle/Resources/config/services/form.php:17-21]()
- [src/Sylius/Bundle/UiBundle/Resources/config/services/controller.php:22-33]()
- [src/Sylius/Bundle/UiBundle/Resources/config/services/twig.php:17-35]()
- [src/Sylius/Bundle/UiBundle/Resources/config/services/twig/error_renderer.php:17-29]()

---

## Locale and Channel Context Management

The UI Bundle provides infrastructure for managing locale and channel contexts across different interfaces, enabling multi-language and multi-channel support.

**Diagram: Context Management in Behat Tests**

```mermaid
graph TB
    SharedStorage["SharedStorageInterface"]
    
    LocaleContext["LocaleContext<br/>(UI/API)"]
    ChannelContext["ChannelContext<br/>(API)"]
    
    CurrentLocale["'current_locale_code'<br/>SharedStorage key"]
    CurrentHostname["'hostname'<br/>SharedStorage key"]
    
    LocaleSwitch["iSwitchTheLocaleToTheLocale()<br/>Sets current locale"]
    ChannelBrowse["iAmBrowsingChannel()<br/>Sets hostname"]
    
    HomePageInterface["HomePageInterface<br/>switchLocale() method"]
    ApiClient["ApiClientInterface<br/>show() method"]
    
    LocaleContext --> SharedStorage
    ChannelContext --> SharedStorage
    
    LocaleContext --> LocaleSwitch
    ChannelContext --> ChannelBrowse
    
    LocaleSwitch --> CurrentLocale
    ChannelBrowse --> CurrentHostname
    
    LocaleContext -.->|"uses"| HomePageInterface
    ChannelContext -.->|"uses"| ApiClient
```

**Sources:**
- [src/Sylius/Behat/Context/Ui/Shop/LocaleContext.php:23-43]()
- [src/Sylius/Behat/Context/Api/Shop/ChannelContext.php:24-45]()

### SharedStorage Pattern

The UI Bundle testing infrastructure uses `SharedStorageInterface` to maintain context across test steps. This pattern allows test scenarios to:

1. Store the current locale code: `$sharedStorage->set('current_locale_code', $locale->getCode())`
2. Store the current channel hostname: `$sharedStorage->set('hostname', $channel->getHostname())`
3. Retrieve context in subsequent steps: `$sharedStorage->get('current_locale_code')`

**Sources:**
- [src/Sylius/Behat/Context/Ui/Shop/LocaleContext.php:42]()
- [src/Sylius/Behat/Context/Api/Shop/ChannelContext.php:41-42]()

---

## Summary

The UI Bundle provides the essential foundation for all Sylius user interfaces:

| Component | Purpose | Key Classes/Files |
|-----------|---------|-------------------|
| **Translation System** | 1000+ shared UI strings | `messages.en.yml` |
| **Twig UX Integration** | Live and anonymous components | `sylius_ui.twig_ux` configuration, `SyliusUiExtension`, `Configuration` |
| **Menu System** | KnpMenu with event extension | `MenuBuilderEvent` |
| **Grid Templates** | Shared action/filter templates | Grid template configuration |
| **Configuration** | Central UI settings | `sylius_ui` config block |
| **Form Types** | Common form definitions | `SecurityLoginType` |
| **Controllers** | Shared UI controllers | `SecurityController` |
| **Twig Extensions** | Utility Twig functions | `PercentageExtension`, `MergeRecursiveExtension`, `RedirectPathExtension` |
| **Error Handling** | Custom error page rendering | `TwigErrorRenderer` |

Both AdminBundle and ShopBundle depend on this foundation, importing its configuration and extending its translations and templates to provide their specific functionality.

**Sources:**
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:1-979]()
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:1-86]()
- [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:1-86]()
- [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:14-49]()
- [src/Sylius/Bundle/UiBundle/DependencyInjection/SyliusUiExtension.php:22-34]()
- [src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php:28-50]()
- [src/Sylius/Bundle/UiBundle/Resources/config/services/form.php:17-21]()
- [src/Sylius/Bundle/UiBundle/Resources/config/services/controller.php:22-33]()
- [src/Sylius/Bundle/UiBundle/Resources/config/services/twig.php:17-35]()
- [src/Sylius/Bundle/UiBundle/Resources/config/services/twig/error_renderer.php:17-29]()

---

# Page: Admin Interface

# Admin Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/packages/doctrine.yaml](config/packages/doctrine.yaml)
- [config/packages/http_discovery.yaml](config/packages/http_discovery.yaml)
- [src/Sylius/Behat/Behaviour/Toggles.php](src/Sylius/Behat/Behaviour/Toggles.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php)
- [src/Sylius/Behat/Page/Admin/Locale/IndexPage.php](src/Sylius/Behat/Page/Admin/Locale/IndexPage.php)
- [src/Sylius/Behat/Page/Admin/Locale/IndexPageInterface.php](src/Sylius/Behat/Page/Admin/Locale/IndexPageInterface.php)
- [src/Sylius/Bundle/AdminBundle/Action/Account/RenderRequestPasswordResetPageAction.php](src/Sylius/Bundle/AdminBundle/Action/Account/RenderRequestPasswordResetPageAction.php)
- [src/Sylius/Bundle/AdminBundle/Action/Account/RenderResetPasswordPageAction.php](src/Sylius/Bundle/AdminBundle/Action/Account/RenderResetPasswordPageAction.php)
- [src/Sylius/Bundle/AdminBundle/Action/Account/RequestPasswordResetAction.php](src/Sylius/Bundle/AdminBundle/Action/Account/RequestPasswordResetAction.php)
- [src/Sylius/Bundle/AdminBundle/Action/Account/ResetPasswordAction.php](src/Sylius/Bundle/AdminBundle/Action/Account/ResetPasswordAction.php)
- [src/Sylius/Bundle/AdminBundle/Action/ResendOrderConfirmationEmailAction.php](src/Sylius/Bundle/AdminBundle/Action/ResendOrderConfirmationEmailAction.php)
- [src/Sylius/Bundle/AdminBundle/Action/ResendShipmentConfirmationEmailAction.php](src/Sylius/Bundle/AdminBundle/Action/ResendShipmentConfirmationEmailAction.php)
- [src/Sylius/Bundle/AdminBundle/Console/Command/DeleteAdminUserCommand.php](src/Sylius/Bundle/AdminBundle/Console/Command/DeleteAdminUserCommand.php)
- [src/Sylius/Bundle/AdminBundle/Controller/DashboardController.php](src/Sylius/Bundle/AdminBundle/Controller/DashboardController.php)
- [src/Sylius/Bundle/AdminBundle/Doctrine/Query/Taxon/AllTaxons.php](src/Sylius/Bundle/AdminBundle/Doctrine/Query/Taxon/AllTaxons.php)
- [src/Sylius/Bundle/AdminBundle/Doctrine/Query/Taxon/AllTaxonsInterface.php](src/Sylius/Bundle/AdminBundle/Doctrine/Query/Taxon/AllTaxonsInterface.php)
- [src/Sylius/Bundle/AdminBundle/Form/Model/PasswordResetRequest.php](src/Sylius/Bundle/AdminBundle/Form/Model/PasswordResetRequest.php)
- [src/Sylius/Bundle/AdminBundle/Form/RequestPasswordResetType.php](src/Sylius/Bundle/AdminBundle/Form/RequestPasswordResetType.php)
- [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php](src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php)
- [src/Sylius/Bundle/AdminBundle/Resources/assets/controllers/ProductAttributeAutocomplete.js](src/Sylius/Bundle/AdminBundle/Resources/assets/controllers/ProductAttributeAutocomplete.js)
- [src/Sylius/Bundle/AdminBundle/Resources/assets/controllers/ProductTaxonTreeController.js](src/Sylius/Bundle/AdminBundle/Resources/assets/controllers/ProductTaxonTreeController.js)
- [src/Sylius/Bundle/AdminBundle/Resources/assets/controllers/TaxonTreeController.js](src/Sylius/Bundle/AdminBundle/Resources/assets/controllers/TaxonTreeController.js)
- [src/Sylius/Bundle/AdminBundle/Resources/assets/entrypoint.js](src/Sylius/Bundle/AdminBundle/Resources/assets/entrypoint.js)
- [src/Sylius/Bundle/AdminBundle/Resources/assets/scripts/autocomplete-xss-protection.js](src/Sylius/Bundle/AdminBundle/Resources/assets/scripts/autocomplete-xss-protection.js)
- [src/Sylius/Bundle/AdminBundle/Resources/assets/styles/_infinite-tree.scss](src/Sylius/Bundle/AdminBundle/Resources/assets/styles/_infinite-tree.scss)
- [src/Sylius/Bundle/AdminBundle/Resources/assets/styles/main.scss](src/Sylius/Bundle/AdminBundle/Resources/assets/styles/main.scss)
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml](src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product/create.yaml](src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product/create.yaml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product/update.yaml](src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product/update.yaml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product_variant/create.yaml](src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product_variant/create.yaml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product_variant/update.yaml](src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product_variant/update.yaml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml](src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml](src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/security.yml](src/Sylius/Bundle/AdminBundle/Resources/config/routing/security.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/validation/PasswordResetRequest.xml](src/Sylius/Bundle/AdminBundle/Resources/config/validation/PasswordResetRequest.xml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Customer/OrderStatisticsComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Customer/OrderStatisticsComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/ChannelSelectorComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/ChannelSelectorComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/NewCustomersComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/NewCustomersComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/NewOrdersComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/NewOrdersComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/StatisticsComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/StatisticsComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Order/AddressHistoryComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Order/AddressHistoryComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Order/FormComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Order/FormComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Product/Form/ProductTaxonsComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Product/Form/ProductTaxonsComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Product/FormComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Product/FormComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Product/ProductAttributeAutocompleteComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Product/ProductAttributeAutocompleteComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/ProductAttribute/FormComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/ProductAttribute/FormComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/ProductOption/FormComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/ProductOption/FormComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Shared/Navbar/NotificationsComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Shared/Navbar/NotificationsComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Shared/Navbar/ShopPreviewComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Shared/Navbar/ShopPreviewComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Shared/Navbar/UserDropdownComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Shared/Navbar/UserDropdownComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Shared/RenderEntityWithTemplateComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Shared/RenderEntityWithTemplateComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Taxon/DeleteComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Taxon/DeleteComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Taxon/FormComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Taxon/FormComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Taxon/TreeComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Taxon/TreeComponent.php)
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Zone/FormComponent.php](src/Sylius/Bundle/AdminBundle/Twig/Component/Zone/FormComponent.php)
- [src/Sylius/Bundle/AdminBundle/phpunit.xml.dist](src/Sylius/Bundle/AdminBundle/phpunit.xml.dist)
- [src/Sylius/Bundle/AdminBundle/templates/product/form.html.twig](src/Sylius/Bundle/AdminBundle/templates/product/form.html.twig)
- [src/Sylius/Bundle/AdminBundle/templates/product/form/sections/associations.html.twig](src/Sylius/Bundle/AdminBundle/templates/product/form/sections/associations.html.twig)
- [src/Sylius/Bundle/AdminBundle/templates/product/form/sections/channel_pricing.html.twig](src/Sylius/Bundle/AdminBundle/templates/product/form/sections/channel_pricing.html.twig)
- [src/Sylius/Bundle/AdminBundle/templates/product/form/sections/inventory.html.twig](src/Sylius/Bundle/AdminBundle/templates/product/form/sections/inventory.html.twig)
- [src/Sylius/Bundle/AdminBundle/templates/product/form/sections/media.html.twig](src/Sylius/Bundle/AdminBundle/templates/product/form/sections/media.html.twig)
- [src/Sylius/Bundle/AdminBundle/templates/product/form/sections/shipping.html.twig](src/Sylius/Bundle/AdminBundle/templates/product/form/sections/shipping.html.twig)
- [src/Sylius/Bundle/AdminBundle/templates/product/form/sections/taxes.html.twig](src/Sylius/Bundle/AdminBundle/templates/product/form/sections/taxes.html.twig)
- [src/Sylius/Bundle/AdminBundle/templates/product/form/sections/taxonomy.html.twig](src/Sylius/Bundle/AdminBundle/templates/product/form/sections/taxonomy.html.twig)
- [src/Sylius/Bundle/AdminBundle/templates/product/form/sections/taxonomy/product_taxons.html.twig](src/Sylius/Bundle/AdminBundle/templates/product/form/sections/taxonomy/product_taxons.html.twig)
- [src/Sylius/Bundle/AdminBundle/templates/product/form/sections/translations.html.twig](src/Sylius/Bundle/AdminBundle/templates/product/form/sections/translations.html.twig)
- [src/Sylius/Bundle/AdminBundle/templates/product_variant/form/sections/channel_pricing.html.twig](src/Sylius/Bundle/AdminBundle/templates/product_variant/form/sections/channel_pricing.html.twig)
- [src/Sylius/Bundle/AdminBundle/templates/product_variant/form/sections/translations.html.twig](src/Sylius/Bundle/AdminBundle/templates/product_variant/form/sections/translations.html.twig)
- [src/Sylius/Bundle/AdminBundle/test/.env](src/Sylius/Bundle/AdminBundle/test/.env)
- [src/Sylius/Bundle/AdminBundle/test/.env.test](src/Sylius/Bundle/AdminBundle/test/.env.test)
- [src/Sylius/Bundle/AdminBundle/test/.gitignore](src/Sylius/Bundle/AdminBundle/test/.gitignore)
- [src/Sylius/Bundle/AdminBundle/test/config/bootstrap.php](src/Sylius/Bundle/AdminBundle/test/config/bootstrap.php)
- [src/Sylius/Bundle/AdminBundle/test/config/routes/routes.yaml](src/Sylius/Bundle/AdminBundle/test/config/routes/routes.yaml)
- [src/Sylius/Bundle/AdminBundle/tests/Console/Command/DeleteAdminUserCommandTest.php](src/Sylius/Bundle/AdminBundle/tests/Console/Command/DeleteAdminUserCommandTest.php)
- [src/Sylius/Bundle/AdminBundle/tests/PendingAction/Provider/CountOrdersToProcessProviderTest.php](src/Sylius/Bundle/AdminBundle/tests/PendingAction/Provider/CountOrdersToProcessProviderTest.php)
- [src/Sylius/Bundle/AdminBundle/tests/PendingAction/Provider/CountPendingPaymentsProviderTest.php](src/Sylius/Bundle/AdminBundle/tests/PendingAction/Provider/CountPendingPaymentsProviderTest.php)
- [src/Sylius/Bundle/AdminBundle/tests/PendingAction/Provider/CountProductReviewsToApproveProviderTest.php](src/Sylius/Bundle/AdminBundle/tests/PendingAction/Provider/CountProductReviewsToApproveProviderTest.php)
- [src/Sylius/Bundle/AdminBundle/tests/PendingAction/Provider/CountProductVariantsOutOfStockProviderTest.php](src/Sylius/Bundle/AdminBundle/tests/PendingAction/Provider/CountProductVariantsOutOfStockProviderTest.php)
- [src/Sylius/Bundle/AdminBundle/tests/PendingAction/Provider/CountShipmentsToShipProviderTest.php](src/Sylius/Bundle/AdminBundle/tests/PendingAction/Provider/CountShipmentsToShipProviderTest.php)
- [src/Sylius/Bundle/AdminBundle/tests/Twig/Component/Dashboard/PendingActionCountComponentTest.php](src/Sylius/Bundle/AdminBundle/tests/Twig/Component/Dashboard/PendingActionCountComponentTest.php)
- [src/Sylius/Bundle/CoreBundle/Doctrine/ORM/CustomerRepository.php](src/Sylius/Bundle/CoreBundle/Doctrine/ORM/CustomerRepository.php)
- [src/Sylius/Bundle/PayumBundle/HttpClient/HttpClient.php](src/Sylius/Bundle/PayumBundle/HttpClient/HttpClient.php)
- [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml](src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml](src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml)
- [src/Sylius/Bundle/UiBundle/DependencyInjection/Compiler/LiveComponentTagPass.php](src/Sylius/Bundle/UiBundle/DependencyInjection/Compiler/LiveComponentTagPass.php)
- [src/Sylius/Bundle/UiBundle/DependencyInjection/Compiler/TwigComponentTagPass.php](src/Sylius/Bundle/UiBundle/DependencyInjection/Compiler/TwigComponentTagPass.php)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Bundle/UiBundle/SyliusUiBundle.php](src/Sylius/Bundle/UiBundle/SyliusUiBundle.php)
- [src/Sylius/Bundle/UiBundle/Twig/Component/LiveCollectionTrait.php](src/Sylius/Bundle/UiBundle/Twig/Component/LiveCollectionTrait.php)
- [src/Sylius/Bundle/UiBundle/Twig/Component/ResourceFormComponent.php](src/Sylius/Bundle/UiBundle/Twig/Component/ResourceFormComponent.php)
- [src/Sylius/Bundle/UiBundle/Twig/Component/ResourceFormComponentTrait.php](src/Sylius/Bundle/UiBundle/Twig/Component/ResourceFormComponentTrait.php)
- [src/Sylius/Bundle/UiBundle/tests/Controller/SecurityControllerTest.php](src/Sylius/Bundle/UiBundle/tests/Controller/SecurityControllerTest.php)
- [src/Sylius/Component/Core/Repository/CustomerRepositoryInterface.php](src/Sylius/Component/Core/Repository/CustomerRepositoryInterface.php)
- [tests/DataFixtures/ORM/resources/year_sales.yml](tests/DataFixtures/ORM/resources/year_sales.yml)

</details>



This document provides a comprehensive overview of the Sylius Admin Interface, which serves as the control center for managing your e-commerce platform. The Admin Interface provides tools for managing products, orders, customers, promotions, and configuring various aspects of your store.

For information about the customer-facing storefront, see [Shop Interface](#5.3).

## Architecture Overview

The Sylius Admin Interface is built on top of the Symfony framework and follows a modular architecture. It's primarily implemented in the `SyliusAdminBundle`, which integrates with various domain bundles to provide management functionality.

```mermaid
graph TD
    subgraph "Presentation Layer"
        AdminInterface["Admin Interface"]
        AdminControllers["Admin Controllers"]
        AdminGrids["Grid System"]
        AdminForms["Form System"]
        AdminLiveComponents["Live Components (UX)"]
    end
    
    subgraph "Core Layer"
        CoreBundle["CoreBundle"]
        ResourceBundle["ResourceBundle"]
        GridBundle["GridBundle"]
        UiBundle["UiBundle"]
    end
    
    subgraph "Domain Bundles"
        ProductBundle["ProductBundle"]
        OrderBundle["OrderBundle"]
        CustomerBundle["CustomerBundle"]
        PromotionBundle["PromotionBundle"]
        TaxonBundle["TaxonomyBundle"]
        ChannelBundle["ChannelBundle"]
    end
    
    AdminInterface --> AdminControllers
    AdminInterface --> AdminGrids
    AdminInterface --> AdminForms
    AdminInterface --> AdminLiveComponents
    
    AdminControllers --> CoreBundle
    AdminGrids --> GridBundle
    AdminForms --> UiBundle
    AdminLiveComponents --> UiBundle
    
    CoreBundle --> ProductBundle
    CoreBundle --> OrderBundle
    CoreBundle --> CustomerBundle
    CoreBundle --> PromotionBundle
    CoreBundle --> TaxonBundle
    CoreBundle --> ChannelBundle
```

The `SyliusAdminBundle` imports configurations from `SyliusUiBundle` [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:2](), indicating its reliance on shared UI components. It also defines its own Webpack Encore build for `admin` assets [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:12-14](), ensuring a distinct frontend for the administration panel.

Sources:
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml]()
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml]()
- [src/Sylius/Bundle/UiBundle/SyliusUiBundle.php]()

## Navigation and Menu Structure

The Admin Interface provides a hierarchical navigation menu that organizes all management functions. The menu is built by the `MainMenuBuilder` class [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:22](). This builder dynamically adds menu items for various sections like Dashboard, Catalog, Sales, Customers, Marketing, Configuration, and Official Support [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:38-45](). The menu structure is extensible via the `sylius.menu.admin.main` event [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:24,47]().

```mermaid
graph TD
    root["Root Menu"]
    
    dashboard["Dashboard (sylius.ui.dashboard)"]
    catalog["Catalog (sylius.menu.admin.main.catalog.header)"]
    sales["Sales (sylius.menu.admin.main.sales.header)"]
    customers["Customers (sylius.menu.admin.main.customers.header)"]
    marketing["Marketing (sylius.menu.admin.main.marketing.header)"]
    configuration["Configuration (sylius.menu.admin.main.configuration.header)"]
    support["Official Support (sylius.menu.admin.main.official_support.header)"]
    
    root --> dashboard
    root --> catalog
    root --> sales
    root --> customers
    root --> marketing
    root --> configuration
    root --> support
    
    catalog --> taxons["Taxons (sylius_admin_taxon_create)"]
    catalog --> products["Products (sylius_admin_product_index)"]
    catalog --> inventory["Inventory (sylius_admin_inventory_index)"]
    catalog --> attributes["Attributes (sylius_admin_product_attribute_index)"]
    catalog --> options["Options (sylius_admin_product_option_index)"]
    catalog --> associationTypes["Association types (sylius_admin_product_association_type_index)"]
    
    sales --> orders["Orders (sylius_admin_order_index)"]
    
    customers --> customersList["Customers (sylius_admin_customer_index)"]
    customers --> groups["Groups (sylius_admin_customer_group_index)"]
    
    marketing --> cartPromotions["Cart promotions (sylius_admin_promotion_index)"]
    marketing --> catalogPromotions["Catalog promotions (sylius_admin_catalog_promotion_index)"]
    marketing --> productReviews["Product reviews (sylius_admin_product_review_index)"]
    
    configuration --> adminUsers["Administrators (sylius_admin_admin_user_index)"]
    configuration --> channels["Channels (sylius_admin_channel_index)"]
    configuration --> countries["Countries (sylius_admin_country_index)"]
    configuration --> currencies["Currencies (sylius_admin_currency_index)"]
    configuration --> exchangeRates["Exchange rates (sylius_admin_exchange_rate_index)"]
    configuration --> locales["Locales (sylius_admin_locale_index)"]
    configuration --> paymentMethods["Payment methods (sylius_admin_payment_method_index)"]
    configuration --> shippingCategories["Shipping categories (sylius_admin_shipping_category_index)"]
    configuration --> shippingMethods["Shipping methods (sylius_admin_shipping_method_index)"]
    configuration --> taxCategories["Tax categories (sylius_admin_tax_category_index)"]
    configuration --> taxRates["Tax rates (sylius_admin_tax_rate_index)"]
    configuration --> zones["Zones (sylius_admin_zone_index)"]

    support --> browsePlugins["Browse plugins"]
    support --> syliusPlus["Sylius Plus"]
    support --> professionalServices["Professional services"]
    support --> findAPartner["Find a partner"]
    support --> syliusCertification["Sylius certification"]
```

Sources:
- [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php]()
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml:18-62]()

## Dashboard

The Admin Dashboard provides an overview of the store's performance and key metrics. The `DashboardController` [src/Sylius/Bundle/AdminBundle/Controller/DashboardController.php:25]() is responsible for rendering the dashboard. It retrieves channel information and renders the `@SyliusAdmin/dashboard/index.html.twig` template [src/Sylius/Bundle/AdminBundle/Controller/DashboardController.php:43-45](). If no channels are configured, it redirects to the channel creation page [src/Sylius/Bundle/AdminBundle/Controller/DashboardController.php:40]().

The dashboard leverages Symfony UX Live Components for dynamic content, such as the `StatisticsComponent` [src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/StatisticsComponent.php:33](). This component provides sales statistics, allowing administrators to change the period and interval of the displayed data [src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/StatisticsComponent.php:110-120,131-141]().

```mermaid
graph TD
    A[Request /admin] --> B[sylius_admin_dashboard route]
    B --> C[DashboardController::__invoke]
    C --> D{Channel exists?}
    D -- No --> E[Redirect to sylius_admin_channel_create]
    D -- Yes --> F[Find Channel by code or first]
    F --> G[Render @SyliusAdmin/dashboard/index.html.twig]
    G --> H[StatisticsComponent (Live Component)]
    H --> I[StatisticsProviderInterface::provide]
    I --> J[Display Sales Summary & Business Activity]
    H --> K[ChannelSelectorComponent (Live Component)]
    K --> L[Change Channel Event]
    L --> H
```

Sources:
- [src/Sylius/Bundle/AdminBundle/Controller/DashboardController.php]()
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml:5-9]()
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/StatisticsComponent.php]()
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/ChannelSelectorComponent.php]()

## Product Management

The Admin Interface provides powerful tools for managing products. Products in Sylius can be either simple (without variants) or configurable (with multiple variants based on options).

### Product Types

Sylius supports two types of products:

| Product Type | Description | Created Via |
|---|---|---|
| Simple Product | A product without variants | `sylius_admin_product_create_simple` route |
| Configurable Product | A product that can have multiple variants based on options | `sylius_admin_product_create` route |

### Product Management Workflow

```mermaid
graph TD
    start["Start"]
    
    chooseType["Choose Product Type"]
    createSimple["Create Simple Product"]
    createConfigurable["Create Configurable Product"]
    
    defineBasics["Define Basic Information"]
    defineAttributes["Define Attributes"]
    defineChannelPricing["Define Channel Pricing"]
    defineOptions["Define Options"]
    
    generateVariants["Generate Variants"]
    configureVariants["Configure Variants"]
    
    manageInventory["Manage Inventory"]
    
    start --> chooseType
    chooseType --> createSimple
    chooseType --> createConfigurable
    
    createSimple --> defineBasics
    createSimple --> defineAttributes
    createSimple --> defineChannelPricing
    
    createConfigurable --> defineBasics
    createConfigurable --> defineAttributes
    createConfigurable --> defineOptions
    
    defineOptions --> generateVariants
    generateVariants --> configureVariants
    
    defineChannelPricing --> manageInventory
    configureVariants --> manageInventory
```

Sources:
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/product.yml]()
- [src/Sylius/Bundle/AdminBundle/Resources/config/grids/product.yml]()

### Product Creation and Update Forms

Product creation and update forms are highly modular, leveraging Twig Hooks for extensibility. The `sylius_admin.product.create.content` and `sylius_admin.product.update.content` hooks define the main form structure, including side navigation and sections [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product/create.yaml:6-22](), [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product/update.yaml:8-24](). Each section (e.g., general, channel pricing, taxes, shipping, inventory, translations, taxonomy, attributes, associations, media) is a separate Twig template, allowing for granular customization [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product/create.yaml:58-90](), [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product/update.yaml:92-124]().

The `Sylius\Bundle\AdminBundle\Twig\Component\Product\FormComponent` [src/Sylius/Bundle/AdminBundle/Twig/Component/Product/FormComponent.php]() is used to render the product form, providing a Live Component for interactive elements.

Sources:
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product/create.yaml]()
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product/update.yaml]()
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Product/FormComponent.php]()
- [src/Sylius/Bundle/AdminBundle/templates/product/form/sections/channel_pricing.html.twig]()
- [src/Sylius/Bundle/AdminBundle/templates/product/form/sections/translations.html.twig]()
- [src/Sylius/Bundle/AdminBundle/templates/product/form/sections/associations.html.twig]()
- [src/Sylius/Bundle/AdminBundle/templates/product/form/sections/taxonomy/product_taxons.html.twig]()

## Product Variants Management

Product variants represent specific versions of a configurable product, such as different sizes or colors. The Admin Interface provides tools for managing these variants.

### Variant Creation and Management

```mermaid
graph TD
    product["Configurable Product"]
    
    defineOptions["Define Product Options"]
    generateVariants["Generate Variants"]
    editVariants["Edit Variants"]
    
    defineChannelPricing["Define Channel Pricing"]
    manageInventory["Manage Inventory"]
    configureShipping["Configure Shipping"]
    
    product --> defineOptions
    defineOptions --> generateVariants
    generateVariants --> editVariants
    
    editVariants --> defineChannelPricing
    editVariants --> manageInventory
    editVariants --> configureShipping
```

The `sylius_admin.product.update.content.header.title_block.actions.manage_variants` hook provides actions for managing variants, including listing, creating, and generating variants [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product/update.yaml:39-48](). Similar to product forms, variant forms also use Twig Hooks for their structure, defined in `sylius_admin.product_variant.create.content` and `sylius_admin.product_variant.update.content` [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product_variant/create.yaml](), [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product_variant/update.yaml](). The `Sylius\Bundle\AdminBundle\Twig\Component\ProductOption\FormComponent` [src/Sylius/Bundle/AdminBundle/Twig/Component/ProductOption/FormComponent.php]() is used for product option forms.

Sources:
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product/update.yaml]()
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product_variant/create.yaml]()
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product_variant/update.yaml]()
- [src/Sylius/Bundle/AdminBundle/Twig/Component/ProductOption/FormComponent.php]()

## Taxon Management

Taxons are categories that organize products in a hierarchical structure. The Admin Interface provides tools for creating and managing this taxonomy.

```mermaid
graph TD
    rootTaxon["Root Taxon"]
    
    category1["Category 1"]
    category2["Category 2"]
    
    subcategory1["Subcategory 1.1"]
    subcategory2["Subcategory 1.2"]
    subcategory3["Subcategory 2.1"]
    
    rootTaxon --> category1
    rootTaxon --> category2
    
    category1 --> subcategory1
    category1 --> subcategory2
    category2 --> subcategory3
    
    product1["Product 1"]
    product2["Product 2"]
    product3["Product 3"]
    
    subcategory1 -.-> product1
    subcategory1 -.-> product2
    subcategory2 -.-> product3
```

The taxon management interface allows administrators to:

1. Create new taxons
2. Organize taxons in a hierarchical structure using the `TaxonTreeController` [src/Sylius/Bundle/AdminBundle/Resources/assets/controllers/TaxonTreeController.js]() and `ProductTaxonTreeController` [src/Sylius/Bundle/AdminBundle/Resources/assets/controllers/ProductTaxonTreeController.js]() for product-specific taxon trees.
3. Associate products with taxons
4. Manage taxon images and descriptions
5. Configure taxon visibility in different channels

The `Sylius\Bundle\AdminBundle\Twig\Component\Taxon\FormComponent` [src/Sylius/Bundle/AdminBundle/Twig/Component/Taxon/FormComponent.php]() and `Sylius\Bundle\AdminBundle\Twig\Component\Taxon\TreeComponent` [src/Sylius/Bundle/AdminBundle/Twig/Component/Taxon/TreeComponent.php]() are used for rendering taxon forms and the taxon tree, respectively. The `AllTaxons` query [src/Sylius/Bundle/AdminBundle/Doctrine/Query/Taxon/AllTaxons.php]() is used to retrieve all taxons for display.

Sources:
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/taxon.yml]()
- [src/Sylius/Bundle/AdminBundle/Resources/assets/controllers/TaxonTreeController.js]()
- [src/Sylius/Bundle/AdminBundle/Resources/assets/controllers/ProductTaxonTreeController.js]()
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Taxon/FormComponent.php]()
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Taxon/TreeComponent.php]()
- [src/Sylius/Bundle/AdminBundle/Doctrine/Query/Taxon/AllTaxons.php]()

## Grid System

The Admin Interface uses a powerful grid system for listing and managing resources. Grids provide filtering, sorting, and bulk actions. The `sylius_grid` configuration in `config.yml` defines custom templates for various grid actions and filters [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:17-50]().

```mermaid
graph TD
    gridDefinition["Grid Definition (e.g., sylius_admin_product)"]
    
    dataProvider["Data Provider (doctrine/orm)"]
    renderer["Grid Renderer"]
    
    filters["Filters (boolean, date, entity, string, autocomplete)"]
    sorters["Sorters"]
    paginators["Paginators"]
    actions["Actions (create, update, delete, show, apply_transition, archive, links, list)"]
    fields["Fields (image, name, code, etc.)"]
    
    gridDefinition --> dataProvider
    gridDefinition --> renderer
    
    gridDefinition --> filters
    gridDefinition --> sorters
    gridDefinition --> paginators
    gridDefinition --> actions
    gridDefinition --> fields
```

Example of a product grid configuration:

```yaml
sylius_grid:
    grids:
        sylius_admin_product:
            driver:
                name: doctrine/orm
                options:
                    class: "%sylius.model.product.class%"
                    repository:
                        method: createListQueryBuilder
                        arguments: ["expr:service('sylius.context.locale').getLocaleCode()"]
            sorting:
                code: asc
            fields:
                image:
                    type: twig
                    label: sylius.ui.image
                    path: .
                name:
                    type: twig
                    label: sylius.ui.name
                    sortable: translation.name
                code:
                    type: twig
                    label: sylius.ui.code
                    sortable: ~
```

Sources:
- [src/Sylius/Bundle/AdminBundle/Resources/config/grids/product.yml]()
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:17-50]()
- [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml]()

## Channel Management

Channels in Sylius represent different sales channels, such as web stores, mobile apps, or physical stores. Each channel can have its own:

- Currencies
- Locales
- Payment methods
- Shipping methods
- Products

The Admin Interface provides tools for managing these channels and their specific configurations. The `Sylius\Bundle\AdminBundle\Twig\Component\Zone\FormComponent` [src/Sylius/Bundle/AdminBundle/Twig/Component/Zone/FormComponent.php]() is used for managing zones, which are often tied to channel configurations.

Sources:
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/channel.yml]()
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Zone/FormComponent.php]()

## Localization Support

The Admin Interface supports multiple locales, allowing administrators to manage translations for:

- Products
- Taxons
- Attributes
- Options
- And other translatable resources

The interface automatically adapts to the administrator's chosen locale while providing tools to manage content in all configured locales. The `ManagingLocalesContext` [src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php]() is used in Behat tests to verify locale management functionality.

Sources:
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/locale.yml]()
- [src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php]()
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml]()

## Repository Layer

The Admin Interface interacts with the domain model through specialized repositories. For example, the `ChannelRepositoryInterface` [src/Sylius/Bundle/AdminBundle/Controller/DashboardController.php:16]() is used by the `DashboardController` to find channels [src/Sylius/Bundle/AdminBundle/Controller/DashboardController.php:36]().

These repositories encapsulate the database access logic and provide a clean API for the controllers.

Sources:
- [src/Sylius/Bundle/AdminBundle/Controller/DashboardController.php:16]()
- [config/packages/doctrine.yaml]()

## Routes and Controllers

The Admin Interface defines numerous routes for managing different resources. These routes are organized into separate YAML files within `src/Sylius/Bundle/AdminBundle/Resources/config/routing/` and then imported into the main `routing.yml` [src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml]().

| Route Collection | Purpose |
|---|---|
| `sylius_admin_admin_user` | Managing administrator users |
| `sylius_admin_catalog_promotion` | Managing catalog promotions |
| `sylius_admin_channel` | Managing channels |
| `sylius_admin_country` | Managing countries |
| `sylius_admin_currency` | Managing currencies |
| `sylius_admin_customer` | Managing customers |
| `sylius_admin_customer_group` | Managing customer groups |
| `sylius_admin_exchange_rate` | Managing exchange rates |
| `sylius_admin_inventory` | Managing product inventory |
| `sylius_admin_locale` | Managing locales |
| `sylius_admin_order` | Managing orders |
| `sylius_admin_payment` | Managing payments |
| `sylius_admin_payment_method` | Managing payment methods |
| `sylius_admin_product` | Managing products |
| `sylius_admin_product_association_type` | Managing product association types |
| `sylius_admin_product_attribute` | Managing product attributes |
| `sylius_admin_product_option` | Managing product options |
| `sylius_admin_product_review` | Managing product reviews |
| `sylius_admin_product_taxon` | Managing product-taxon associations |
| `sylius_admin_product_variant` | Managing product variants |
| `sylius_admin_promotion` | Managing cart promotions |
| `sylius_admin_promotion_coupon` | Managing promotion coupons |
| `sylius_admin_security` | Admin security routes (login, logout, password reset) |
| `sylius_admin_shipment` | Managing shipments |
| `sylius_admin_shipping_category` | Managing shipping categories |
| `sylius_admin_shipping_method` | Managing shipping methods |
| `sylius_admin_shop_user` | Managing shop users (customers) |
| `sylius_admin_tax_category` | Managing tax categories |
| `sylius_admin_tax_rate` | Managing tax rates |
| `sylius_admin_zone` | Managing zones |

The `sylius_admin_dashboard` route points to the `sylius_admin.controller.dashboard` service [src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml:8](), which is an alias for `Sylius\Bundle\AdminBundle\Controller\DashboardController` [src/Sylius/Bundle/AdminBundle/Controller/DashboardController.php:25]().
Password reset functionality is handled by `RequestPasswordResetAction` [src/Sylius/Bundle/AdminBundle/Action/Account/RequestPasswordResetAction.php](), `RenderResetPasswordPageAction` [src/Sylius/Bundle/AdminBundle/Action/Account/RenderResetPasswordPageAction.php](), and `ResetPasswordAction` [src/Sylius/Bundle/AdminBundle/Action/Account/ResetPasswordAction.php](), using the `RequestPasswordResetType` form [src/Sylius/Bundle/AdminBundle/Form/RequestPasswordResetType.php]().
Email resending actions for orders and shipments are handled by `ResendOrderConfirmationEmailAction` [src/Sylius/Bundle/AdminBundle/Action/ResendOrderConfirmationEmailAction.php]() and `ResendShipmentConfirmationEmailAction` [src/Sylius/Bundle/AdminBundle/Action/ResendShipmentConfirmationEmailAction.php]().

Sources:
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml]()
- [src/Sylius/Bundle/AdminBundle/Controller/DashboardController.php]()
- [src/Sylius/Bundle/AdminBundle/Action/Account/RequestPasswordResetAction.php]()
- [src/Sylius/Bundle/AdminBundle/Action/Account/RenderResetPasswordPageAction.php]()
- [src/Sylius/Bundle/AdminBundle/Action/Account/ResetPasswordAction.php]()
- [src/Sylius/Bundle/AdminBundle/Form/RequestPasswordResetType.php]()
- [src/Sylius/Bundle/AdminBundle/Action/ResendOrderConfirmationEmailAction.php]()
- [src/Sylius/Bundle/AdminBundle/Action/ResendShipmentConfirmationEmailAction.php]()

## Frontend Assets and Styling

The Admin Interface uses Webpack Encore for asset management. The main entry point for JavaScript and SCSS is `src/Sylius/Bundle/AdminBundle/Resources/assets/entrypoint.js` [src/Sylius/Bundle/AdminBundle/Resources/assets/entrypoint.js:10]().
Styling is based on Tabler Core [src/Sylius/Bundle/AdminBundle/Resources/assets/styles/main.scss:13]() and includes custom styles for various UI elements like accordion, datatable, forms, infinite-tree, layout, navbar, and sidebar [src/Sylius/Bundle/AdminBundle/Resources/assets/styles/main.scss:15-35](). The `_infinite-tree.scss` [src/Sylius/Bundle/AdminBundle/Resources/assets/styles/_infinite-tree.scss]() specifically styles tree-like structures often used for taxonomies.

Sources:
- [src/Sylius/Bundle/AdminBundle/Resources/assets/entrypoint.js]()
- [src/Sylius/Bundle/AdminBundle/Resources/assets/styles/main.scss]()
- [src/Sylius/Bundle/AdminBundle/Resources/assets/styles/_infinite-tree.scss]()

## Live Components

Sylius Admin leverages Symfony UX Live Components for interactive UI elements without full page reloads. The `sylius_ui` configuration defines the route for admin live components [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:52-55]().
Examples include:
- `StatisticsComponent` [src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/StatisticsComponent.php]() for dynamic dashboard statistics.
- `ChannelSelectorComponent` [src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/ChannelSelectorComponent.php]() for channel selection.
- `UserDropdownComponent` [src/Sylius/Bundle/AdminBundle/Twig/Component/Shared/Navbar/UserDropdownComponent.php]() for the user menu.
- `NotificationsComponent` [src/Sylius/Bundle/AdminBundle/Twig/Component/Shared/Navbar/NotificationsComponent.php]() for displaying notifications (e.g., new Sylius version available [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml:128-129]()).
- `AddressHistoryComponent` [src/Sylius/Bundle/AdminBundle/Twig/Component/Order/AddressHistoryComponent.php]() for order address history.

These components use `HookableLiveComponentTrait` [src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/StatisticsComponent.php:37]() and `TemplatePropTrait` [src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/StatisticsComponent.php:17]() from `SyliusUiBundle` [src/Sylius/Bundle/UiBundle/Twig/Component/TemplatePropTrait.php](), [src/Sylius/Bundle/UiBundle/Twig/Component/ResourceFormComponent.php](). The `LiveComponentTagPass` [src/Sylius/Bundle/UiBundle/DependencyInjection/Compiler/LiveComponentTagPass.php]() and `TwigComponentTagPass` [src/Sylius/Bundle/UiBundle/DependencyInjection/Compiler/TwigComponentTagPass.php]() compiler passes integrate these components into the Symfony container.

Sources:
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:52-55]()
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/StatisticsComponent.php]()
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Dashboard/ChannelSelectorComponent.php]()
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Shared/Navbar/UserDropdownComponent.php]()
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Shared/Navbar/NotificationsComponent.php]()
- [src/Sylius/Bundle/AdminBundle/Twig/Component/Order/AddressHistoryComponent.php]()
- [src/Sylius/Bundle/UiBundle/Twig/Component/TemplatePropTrait.php]()
- [src/Sylius/Bundle/UiBundle/Twig/Component/ResourceFormComponent.php]()
- [src/Sylius/Bundle/UiBundle/DependencyInjection/Compiler/LiveComponentTagPass.php]()
- [src/Sylius/Bundle/UiBundle/DependencyInjection/Compiler/TwigComponentTagPass.php]()
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml:128-129]()

## Extending the Admin Interface

The Sylius Admin Interface is designed to be extensible. You can:

1.  **Add new sections to the main menu**: By dispatching to `sylius.menu.admin.main` event [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:47]().
2.  **Customize existing grids**: By overriding grid templates or defining new ones in `sylius_grid.templates` [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:17-50]().
3.  **Override templates**: Standard Symfony template overriding mechanisms apply.
4.  **Add new routes and controllers**: By creating new routing files and importing them.
5.  **Extend forms using Twig Hooks**: The `sylius_twig_hooks` configuration allows injecting custom content into various parts of the admin forms [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product/update.yaml](), [src/Sylius/Bundle/AdminBundle/Resources/config/app/twig_hooks/product/create.yaml]().

This extensibility allows you to adapt the Admin Interface to your specific business requirements.

## Best Practices

When working with the Admin Interface, consider these best practices:

1.  **Use Repository Methods**: Rather than writing custom queries, use the provided repository methods that encapsulate data access logic.
2.  **Leverage the Grid System**: For listing and managing resources, use the grid system which provides filtering, sorting, and bulk actions out of the box.
3.  **Follow Form Organization**: When creating or extending forms, follow the same organization as existing forms, with tabs for different aspects of the resource.
4.  **Use Translations**: Always use translation keys rather than hardcoded strings to ensure multilingual support [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml](), [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml]().
5.  **Leverage Events**: Sylius provides various events you can hook into to extend functionality without modifying core code.
6.  **Utilize Live Components**: For interactive UI elements, consider using or extending existing Live Components or creating new ones.

## Conclusion

The Sylius Admin Interface provides a comprehensive set of tools for managing your e-commerce platform. Its modular architecture and extensibility make it adaptable to various business requirements, while its clean code organization makes it maintainable over time.

For information on how to customize the Admin Interface for your specific needs, consult the Customization & Extension guide [Customization & Extension](#7.3).

---

# Page: Shop Interface

# Shop Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UPGRADE-2.1.md](UPGRADE-2.1.md)
- [features/shop/account/customer_account/subscribing_newsletter.feature](features/shop/account/customer_account/subscribing_newsletter.feature)
- [features/shop/channel/products_accessibility_in_multiple_channels/products_accessibility_in_multiple_channels.feature](features/shop/channel/products_accessibility_in_multiple_channels/products_accessibility_in_multiple_channels.feature)
- [features/shop/channel/theming/displaying_themed_channel_website.feature](features/shop/channel/theming/displaying_themed_channel_website.feature)
- [features/shop/channel/theming/overriding_plugin_template_with_theme.feature](features/shop/channel/theming/overriding_plugin_template_with_theme.feature)
- [features/shop/product/list/accessing_disabled_taxon.feature](features/shop/product/list/accessing_disabled_taxon.feature)
- [features/shop/product/list/redirecting_to_products_when_there_is_a_trailing_slash_in_path.feature](features/shop/product/list/redirecting_to_products_when_there_is_a_trailing_slash_in_path.feature)
- [features/shop/product/list/sorting/filtering_out_disabled_channels.feature](features/shop/product/list/sorting/filtering_out_disabled_channels.feature)
- [features/shop/product/list/sorting/sorting_products_by_first_variant_price.feature](features/shop/product/list/sorting/sorting_products_by_first_variant_price.feature)
- [features/shop/product/list/sorting/sorting_products_by_their_discounted_price.feature](features/shop/product/list/sorting/sorting_products_by_their_discounted_price.feature)
- [features/shop/product/list/sorting/viewing_products_from_specific_taxon_sorted_by_position.feature](features/shop/product/list/sorting/viewing_products_from_specific_taxon_sorted_by_position.feature)
- [features/shop/product/list/sorting/viewing_products_with_multiple_variants_sorted_by_price.feature](features/shop/product/list/sorting/viewing_products_with_multiple_variants_sorted_by_price.feature)
- [features/shop/product/list/sorting/viewing_sorted_products_multiple_channels.feature](features/shop/product/list/sorting/viewing_sorted_products_multiple_channels.feature)
- [features/shop/product/list/viewing_children_taxons_from_specific_taxon.feature](features/shop/product/list/viewing_children_taxons_from_specific_taxon.feature)
- [features/shop/product/list/viewing_enabled_products_only.feature](features/shop/product/list/viewing_enabled_products_only.feature)
- [features/shop/product/list/viewing_product_price_on_products_list.feature](features/shop/product/list/viewing_product_price_on_products_list.feature)
- [src/Sylius/Behat/Context/Api/Shop/ProductVariantContext.php](src/Sylius/Behat/Context/Api/Shop/ProductVariantContext.php)
- [src/Sylius/Behat/Context/Setup/ThemeContext.php](src/Sylius/Behat/Context/Setup/ThemeContext.php)
- [src/Sylius/Behat/Context/Transform/ThemeContext.php](src/Sylius/Behat/Context/Transform/ThemeContext.php)
- [src/Sylius/Behat/Context/Ui/BrowserContext.php](src/Sylius/Behat/Context/Ui/BrowserContext.php)
- [src/Sylius/Behat/Context/Ui/ChannelContext.php](src/Sylius/Behat/Context/Ui/ChannelContext.php)
- [src/Sylius/Behat/Context/Ui/CustomerContext.php](src/Sylius/Behat/Context/Ui/CustomerContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/AccountContext.php](src/Sylius/Behat/Context/Ui/Shop/AccountContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/CartContext.php](src/Sylius/Behat/Context/Ui/Shop/CartContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/HomepageContext.php](src/Sylius/Behat/Context/Ui/Shop/HomepageContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/ProductContext.php](src/Sylius/Behat/Context/Ui/Shop/ProductContext.php)
- [src/Sylius/Behat/Context/Ui/ThemeContext.php](src/Sylius/Behat/Context/Ui/ThemeContext.php)
- [src/Sylius/Behat/Context/Ui/UserContext.php](src/Sylius/Behat/Context/Ui/UserContext.php)
- [src/Sylius/Behat/Element/BrowserElement.php](src/Sylius/Behat/Element/BrowserElement.php)
- [src/Sylius/Behat/Element/BrowserElementInterface.php](src/Sylius/Behat/Element/BrowserElementInterface.php)
- [src/Sylius/Behat/Page/Shop/Account/Order/IndexPage.php](src/Sylius/Behat/Page/Shop/Account/Order/IndexPage.php)
- [src/Sylius/Behat/Page/Shop/Account/Order/IndexPageInterface.php](src/Sylius/Behat/Page/Shop/Account/Order/IndexPageInterface.php)
- [src/Sylius/Behat/Page/Shop/Account/Order/ShowPage.php](src/Sylius/Behat/Page/Shop/Account/Order/ShowPage.php)
- [src/Sylius/Behat/Page/Shop/Account/Order/ShowPageInterface.php](src/Sylius/Behat/Page/Shop/Account/Order/ShowPageInterface.php)
- [src/Sylius/Behat/Page/Shop/Cart/SummaryPage.php](src/Sylius/Behat/Page/Shop/Cart/SummaryPage.php)
- [src/Sylius/Behat/Page/Shop/Cart/SummaryPageInterface.php](src/Sylius/Behat/Page/Shop/Cart/SummaryPageInterface.php)
- [src/Sylius/Behat/Page/Shop/HomePage.php](src/Sylius/Behat/Page/Shop/HomePage.php)
- [src/Sylius/Behat/Page/Shop/HomePageInterface.php](src/Sylius/Behat/Page/Shop/HomePageInterface.php)
- [src/Sylius/Behat/Page/Shop/Product/IndexPage.php](src/Sylius/Behat/Page/Shop/Product/IndexPage.php)
- [src/Sylius/Behat/Page/Shop/Product/IndexPageInterface.php](src/Sylius/Behat/Page/Shop/Product/IndexPageInterface.php)
- [src/Sylius/Behat/Page/Shop/Product/ShowPage.php](src/Sylius/Behat/Page/Shop/Product/ShowPage.php)
- [src/Sylius/Behat/Page/Shop/Product/ShowPageInterface.php](src/Sylius/Behat/Page/Shop/Product/ShowPageInterface.php)
- [src/Sylius/Bundle/AdminBundle/Controller/CustomerStatisticsController.php](src/Sylius/Bundle/AdminBundle/Controller/CustomerStatisticsController.php)
- [src/Sylius/Bundle/AdminBundle/Controller/ImpersonateUserController.php](src/Sylius/Bundle/AdminBundle/Controller/ImpersonateUserController.php)
- [src/Sylius/Bundle/ShopBundle/Controller/ContactController.php](src/Sylius/Bundle/ShopBundle/Controller/ContactController.php)
- [src/Sylius/Bundle/ShopBundle/Controller/CurrencySwitchController.php](src/Sylius/Bundle/ShopBundle/Controller/CurrencySwitchController.php)
- [src/Sylius/Bundle/ShopBundle/Controller/LocaleSwitchController.php](src/Sylius/Bundle/ShopBundle/Controller/LocaleSwitchController.php)
- [src/Sylius/Bundle/ShopBundle/Controller/RedirectTrait.php](src/Sylius/Bundle/ShopBundle/Controller/RedirectTrait.php)
- [src/Sylius/Bundle/ShopBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/ShopBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/ShopBundle/DependencyInjection/SyliusShopExtension.php](src/Sylius/Bundle/ShopBundle/DependencyInjection/SyliusShopExtension.php)
- [src/Sylius/Bundle/ShopBundle/EventListener/ShopUserLogoutHandler.php](src/Sylius/Bundle/ShopBundle/EventListener/ShopUserLogoutHandler.php)
- [src/Sylius/Bundle/ShopBundle/Locale/LocaleSwitcherInterface.php](src/Sylius/Bundle/ShopBundle/Locale/LocaleSwitcherInterface.php)
- [src/Sylius/Bundle/ShopBundle/Locale/StorageBasedLocaleSwitcher.php](src/Sylius/Bundle/ShopBundle/Locale/StorageBasedLocaleSwitcher.php)
- [src/Sylius/Bundle/ShopBundle/Locale/UrlBasedLocaleSwitcher.php](src/Sylius/Bundle/ShopBundle/Locale/UrlBasedLocaleSwitcher.php)
- [src/Sylius/Bundle/ShopBundle/phpunit.xml.dist](src/Sylius/Bundle/ShopBundle/phpunit.xml.dist)
- [src/Sylius/Bundle/UiBundle/Controller/SecurityController.php](src/Sylius/Bundle/UiBundle/Controller/SecurityController.php)
- [src/Sylius/Bundle/UiBundle/Form/Type/SecurityLoginType.php](src/Sylius/Bundle/UiBundle/Form/Type/SecurityLoginType.php)
- [src/Sylius/Component/Core/Locale/LocaleStorage.php](src/Sylius/Component/Core/Locale/LocaleStorage.php)
- [src/Sylius/Component/Core/Locale/LocaleStorageInterface.php](src/Sylius/Component/Core/Locale/LocaleStorageInterface.php)

</details>



The Shop Interface (`ShopBundle`) provides the customer-facing storefront for Sylius e-commerce applications. It implements product browsing, shopping cart management, multi-step checkout, customer accounts, and order history functionality. The Shop Interface extends the [UI Bundle Foundation](#5.1) for shared components and differs fundamentally from the [Admin Interface](#5.2), which is designed for store management rather than customer purchasing.

**Sources:** [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:1-86]()

## Bundle Configuration and Structure

The ShopBundle is configured through YAML files that define routing patterns, template configurations, grid systems, and integration points with other Sylius components.

### Core Configuration

The main configuration file imports several key resources:

```yaml
imports:
    - { resource: "@SyliusUiBundle/Resources/config/app/config.yml" }
    - { resource: 'twig_hooks/**/*.yaml' }
    - { resource: "@SyliusShopBundle/Resources/config/app/integration/twig_hooks.php" }
    - { resource: "@SyliusShopBundle/Resources/config/app/sylius/sylius_mailer.yml" }
    - { resource: "@SyliusShopBundle/Resources/config/grids/account/order.yml" }
    - { resource: "@SyliusShopBundle/Resources/config/grids/product.yml" }
```

The shop interface is protected by a security regex pattern that matches all routes except admin and API endpoints:

```yaml
parameters:
    sylius.security.shop_regex: "^/(?!%sylius_admin.path_name%|api/.*|api$|media/.*)[^/]++"
```

**Sources:** [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:4-13]()

### Frontend Asset Management

The ShopBundle uses Webpack Encore for frontend asset compilation with a dedicated build directory:

```yaml
webpack_encore:
    builds:
        shop: '%kernel.project_dir%/public/build/shop'
```

This separates shop frontend assets from admin assets, allowing independent styling and JavaScript bundles.

**Sources:** [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:15-17]()

## Shop Architecture and Dependencies

```mermaid
graph TB
    subgraph "ShopBundle Structure"
        ShopBundle["ShopBundle<br/>@SyliusShopBundle"]
        
        Controllers["Controllers<br/>Product, Cart, Checkout,<br/>Account"]
        Templates["Twig Templates<br/>twig_hooks/**/*.yaml"]
        Routing["Routing<br/>Product, Cart, Checkout,<br/>Account, Security"]
        Grids["Grid Definitions<br/>account/order.yml<br/>product.yml"]
        Translations["Translations<br/>messages.en.yml"]
        Assets["Frontend Assets<br/>public/build/shop"]
    end
    
    subgraph "Foundation Layer"
        UIBundle["UIBundle<br/>@SyliusUiBundle<br/>Shared Components"]
        TwigHooks["Twig Hooks System<br/>Template Composition"]
        Forms["Form System<br/>Validation"]
    end
    
    subgraph "Business Logic"
        CommandBus["Command Bus<br/>sylius.command_bus"]
        OrderManager["Order Management<br/>Cart Operations"]
        ProductRepo["Product Repository<br/>Catalog Access"]
        CustomerContext["Customer Context<br/>Authentication"]
        ChannelContext["Channel Context<br/>Multi-Store"]
    end
    
    subgraph "Infrastructure"
        Security["Symfony Security<br/>Shop Firewall"]
        Mailer["Sylius Mailer<br/>Order Confirmations"]
        ImageFilters["LiipImagine<br/>Product Images"]
        LiveComponents["Twig UX<br/>Live Components"]
    end
    
    ShopBundle --> Controllers
    ShopBundle --> Templates
    ShopBundle --> Routing
    ShopBundle --> Grids
    ShopBundle --> Translations
    ShopBundle --> Assets
    
    ShopBundle --> UIBundle
    Templates --> TwigHooks
    Controllers --> Forms
    
    Controllers --> CommandBus
    Controllers --> OrderManager
    Controllers --> ProductRepo
    Controllers --> CustomerContext
    Controllers --> ChannelContext
    
    ShopBundle --> Security
    ShopBundle --> Mailer
    Templates --> ImageFilters
    Templates --> LiveComponents
    
    style ShopBundle fill:#e3f2fd,stroke:#1976d2,stroke-width:3px
    style UIBundle fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

**Sources:** [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:1-86](), [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:1-50]()

## Checkout Flow and State Resolution

The ShopBundle implements a multi-step checkout process with automatic state-based routing. The checkout resolver redirects customers to the appropriate step based on their order's current state.

### Checkout Resolver Configuration

```yaml
sylius_shop:
    checkout_resolver:
        pattern: "%sylius.security.shop_regex%/checkout/.+"
        enabled: true # Added for clarity, default is true
        route_map:
            empty_order:
                route: sylius_shop_cart_summary
            cart:
                route: sylius_shop_checkout_address
            addressed:
                route: sylius_shop_checkout_select_shipping
            shipping_selected:
                route: sylius_shop_checkout_select_payment
            shipping_skipped:
                route: sylius_shop_checkout_select_payment
            payment_selected:
                route: sylius_shop_checkout_complete
            payment_skipped:
                route: sylius_shop_checkout_complete
```

The `SyliusShopExtension::configureCheckoutResolverIfNeeded` method [src/Sylius/Bundle/ShopBundle/DependencyInjection/SyliusShopExtension:64-92]() is responsible for registering the `CheckoutResolver` and `CheckoutStateUrlGenerator` services if the `checkout_resolver` is enabled. The `CheckoutResolver` is an event subscriber that listens to kernel events to determine the current checkout state and redirect accordingly. The `CheckoutRedirectListener` [src/Sylius/Bundle/ShopBundle/DependencyInjection/SyliusShopExtension:94-119]() is also registered to handle redirects after specific order events like `sylius.order.post_address`, `sylius.order.post_select_shipping`, and `sylius.order.post_payment`.

**Sources:** [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:30-47](), [src/Sylius/Bundle/ShopBundle/DependencyInjection/SyliusShopExtension:64-92](), [src/Sylius/Bundle/ShopBundle/DependencyInjection/SyliusShopExtension:94-119]()

### Checkout State Machine Flow

```mermaid
stateDiagram-v2
    [*] --> EmptyOrder: Customer visits shop
    EmptyOrder --> Cart: Add items
    Cart --> Addressed: sylius_shop_checkout_address
    Addressed --> ShippingSelected: sylius_shop_checkout_select_shipping
    ShippingSelected --> PaymentSelected: sylius_shop_checkout_select_payment
    PaymentSelected --> Complete: sylius_shop_checkout_complete
    
    Addressed --> PaymentSelected: Shipping skipped<br/>(digital products)
    Cart --> Complete: Payment skipped<br/>(free order)
    
    Complete --> [*]: Order placed
    
    note right of EmptyOrder
        Route: sylius_shop_cart_summary
        No items in cart
    end note
    
    note right of Cart
        Route: sylius_shop_checkout_address
        Cart has items but no address
    end note
    
    note right of Addressed
        Route: sylius_shop_checkout_select_shipping
        Address provided, select shipping
    end note
    
    note right of ShippingSelected
        Route: sylius_shop_checkout_select_payment
        Shipping method chosen
    end note
    
    note right of PaymentSelected
        Route: sylius_shop_checkout_complete
        Ready to place order
    end note
```

**Sources:** [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:30-47]()

## Key Functional Areas

The Shop Interface is organized into several major functional areas, each with dedicated routes, controllers, and templates.

### Product Catalog

The product catalog allows customers to browse products by taxonomy, search, and filter. The `ProductContext` [src/Sylius/Behat/Context/Ui/Shop/ProductContext:1-32]() handles UI interactions related to product browsing, such as opening product pages [src/Sylius/Behat/Context/Ui/Shop/ProductContext:72-75]() and browsing products by taxon [src/Sylius/Behat/Context/Ui/Shop/ProductContext:149-152](). The `ShowPage` [src/Sylius/Behat/Page/Shop/Product/ShowPage:1-34]() and `IndexPage` [src/Sylius/Behat/Page/Shop/Product/IndexPage:1-34]() classes define the page objects for product details and listings respectively.

Translation keys for product browsing include:

| Translation Key | Purpose |
|-----------------|---------|
| `sylius.ui.browse_products` | Browse products link |
| `sylius.ui.browse_all_products` | View all products |
| `sylius.ui.products_categorized_as_name` | Category page heading |
| `sylius.ui.search_products` | Search functionality |
| `sylius.ui.show_product` | View product details |

**Sources:** [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:107-108,717-718,795,846](), [src/Sylius/Behat/Context/Ui/Shop/ProductContext:1-32](), [src/Sylius/Behat/Context/Ui/Shop/ProductContext:72-75](), [src/Sylius/Behat/Context/Ui/Shop/ProductContext:149-152](), [src/Sylius/Behat/Page/Shop/Product/ShowPage:1-34](), [src/Sylius/Behat/Page/Shop/Product/IndexPage:1-34]()

### Shopping Cart

The shopping cart system manages customer item selections before checkout. The `CartContext` [src/Sylius/Behat/Context/Ui/Shop/CartContext:1-36]() handles UI interactions for the cart, such as checking cart details [src/Sylius/Behat/Context/Ui/Shop/CartContext:51-59](), removing products [src/Sylius/Behat/Context/Ui/Shop/CartContext:84-88](), and changing quantities [src/Sylius/Behat/Context/Ui/Shop/CartContext:100-112](). The `SummaryPage` [src/Sylius/Behat/Page/Shop/Cart/SummaryPage:1-25]() provides methods to interact with the cart summary page, including getting totals [src/Sylius/Behat/Page/Shop/Cart/SummaryPage:27-76]() and applying coupons [src/Sylius/Behat/Page/Shop/Cart/SummaryPage:116-121]().

| Translation Key | Purpose |
|-----------------|---------|
| `sylius.ui.cart` | Cart page title |
| `sylius.ui.cart_summary` | Cart summary section |
| `sylius.ui.cart_locked` | Cart locked state |
| `sylius.ui.add_to_cart` | Add to cart button |
| `sylius.ui.clear_cart` | Clear cart action |
| `sylius.ui.items_total` | Cart items subtotal |
| `sylius.ui.apply_coupon` | Apply promotion coupon |

**Sources:** [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:46,71,119-121,149,444-445](), [src/Sylius/Behat/Context/Ui/Shop/CartContext:1-36](), [src/Sylius/Behat/Context/Ui/Shop/CartContext:51-59](), [src/Sylius/Behat/Context/Ui/Shop/CartContext:84-88](), [src/Sylius/Behat/Context/Ui/Shop/CartContext:100-112](), [src/Sylius/Behat/Page/Shop/Cart/SummaryPage:1-25](), [src/Sylius/Behat/Page/Shop/Cart/SummaryPage:27-76](), [src/Sylius/Behat/Page/Shop/Cart/SummaryPage:116-121]()

### Customer Account

The customer account area provides order history, address management, and profile editing. The `AccountContext` [src/Sylius/Behat/Context/Ui/Shop/AccountContext:1-34]() handles UI interactions for customer accounts, such as modifying profiles [src/Sylius/Behat/Context/Ui/Shop/AccountContext:50-53]() and changing passwords [src/Sylius/Behat/Context/Ui/Shop/AccountContext:154-157](). The `DashboardPage`, `ProfileUpdatePage`, `ChangePasswordPage`, `OrderIndexPage`, and `OrderShowPage` interfaces define the page objects for these functionalities.

| Translation Key | Purpose |
|-----------------|---------|
| `sylius.ui.my_account` | Account page title |
| `sylius.ui.account_panel_outline` | Account description |
| `sylius.ui.order_history` | Order history section |
| `sylius.ui.address_book` | Saved addresses |
| `sylius.ui.personal_information` | Profile information |
| `sylius.ui.change_password` | Password change |

**Sources:** [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:24,548,639,54,679,129](), [src/Sylius/Behat/Context/Ui/Shop/AccountContext:1-34](), [src/Sylius/Behat/Context/Ui/Shop/AccountContext:50-53](), [src/Sylius/Behat/Context/Ui/Shop/AccountContext:154-157]()

### Account Order Grid

The account order grid displays customer order history with filtering and sorting:

```yaml
sylius_grid:
    grids:
        sylius_shop_account_order:
            driver:
                name: doctrine/orm
                options:
                    class: "%sylius.model.order.class%"
                    repository:
                        method: createByCustomerAndChannelIdQueryBuilder
                        arguments:
                            - "expr:service('sylius.context.customer').getCustomer().getId()"
                            - "expr:service('sylius.context.channel').getChannel().getId()"
            sorting:
                checkoutCompletedAt: desc
            fields:
                number:
                    type: twig
                    label: sylius.ui.number
                    sortable: ~
                    options:
                        template: "@SyliusShop/account/order/grid/field/number.html.twig"
                checkoutCompletedAt:
                    type: datetime
                    label: sylius.ui.date
                    sortable: ~
                    options:
                        format: m/d/Y
                shippingAddress:
                    type: twig
                    label: sylius.ui.ship_to
                    options:
                        template: "@SyliusShop/account/order/grid/field/address.html.twig"
                total:
                    type: twig
                    label: sylius.ui.total
                    path: .
                    sortable: total
                    options:
                        template: "@SyliusShop/account/order/grid/field/total.html.twig"
                state:
                    type: twig
                    label: sylius.ui.state
                    sortable: ~
                    options:
                        template: "@SyliusUi/grid/field/label.html.twig"
                        vars:
                            labels: "@SyliusShop/account/order/label/state"
            actions:
                item:
                    show:
                        type: shop_show
                        label: sylius.ui.show
                        options:
                            link:
                                route: sylius_shop_account_order_show
                                parameters:
                                    number: resource.number
                    pay:
                        type: shop_pay
                        label: sylius.ui.pay
                        options:
                            link:
                                route: sylius_shop_order_show
                                parameters:
                                    tokenValue: resource.tokenValue
```

The grid uses expression language to filter orders by the current customer and channel, ensuring customers only see their own orders in the appropriate store context.

**Sources:** [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml:1-69]()

## Template System and Twig Hooks

The Shop Interface uses the Twig Hooks system for composable, extensible templates. This allows customization without overriding entire template files.

### Twig Hooks Configuration

```yaml
sylius_ui:
    twig_ux:
        live_component_tags:
            shop:
                route: sylius_shop_live_component
            shop_account: 
                route: sylius_shop_account_live_component
        anonymous_component_template_prefixes:
            sylius_shop: "@SyliusShop/shared/components"
        component_default_template: "@SyliusUi/components/default.html.twig"
```

Live components enable interactive UI elements with server-side rendering for cart updates, product variants, and account forms.

**Sources:** [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:73-82]()

### Admin Integration Hooks

When the AdminBundle is present, the ShopBundle registers integration hooks for admin channel management:

```php
return static function (ContainerConfigurator $container) {
    if (class_exists(SyliusAdminBundle::class)) {
        $container->import('@SyliusShopBundle/Resources/config/app/integration/twig_hooks/sylius_admin/**/*.yaml');
    }
};
```

This integration allows shop theme selection directly in the admin channel configuration:

```yaml
sylius_twig_hooks:
    hooks:
        'sylius_admin.channel.create.content.form.sections.look_and_feel':
            theme:
                template: '@SyliusShop/integrations/sylius_admin/channel/form/sections/look_and_feel/theme.html.twig'
                priority: 300
```

**Sources:** [src/Sylius/Bundle/ShopBundle/Resources/config/app/integration/twig_hooks.php:1-22](), [src/Sylius/Bundle/ShopBundle/Resources/config/app/integration/twig_hooks/sylius_admin/channel/create.yaml:1-7](), [src/Sylius/Bundle/ShopBundle/Resources/config/app/integration/twig_hooks/sylius_admin/channel/update.yaml:1-7]()

## Grid System Templates

The ShopBundle defines custom grid templates for customer-facing data displays:

```yaml
sylius_grid:
    templates:
        action:
            shop_delete: "@SyliusShop/grid/action/delete.html.twig"
            shop_list: "@SyliusShop/grid/action/list.html.twig"
            shop_pay: "@SyliusShop/account/order/grid/action/pay.html.twig"
            shop_show: "@SyliusShop/grid/action/show.html.twig"
            shop_update: "@SyliusShop/grid/action/update.html.twig"
        filter:
            shop_string: "@SyliusShop/grid/filter/string.html.twig"
```

These templates are styled for the customer experience rather than administrative functionality. The `shop_pay` action template is specifically designed for the account order grid to enable quick payment for unpaid orders.

**Sources:** [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:19-28]()

## Image Handling

The Shop Interface uses LiipImagine for responsive product and category images:

```yaml
liip_imagine:
    filter_sets:
        sylius_shop_product_original: ~
        sylius_shop_product_small_thumbnail:
            format: webp
            quality: 80
            filters:
                thumbnail: { size: [300, 400], mode: outbound }
        sylius_shop_product_thumbnail:
            format: webp
            quality: 80
            filters:
                thumbnail: { size: [600, 800], mode: outbound }
        sylius_shop_product_large_thumbnail:
            format: webp
            quality: 80
            filters:
                thumbnail: { size: [1200, 1600], mode: outbound }
        sylius_shop_taxon_thumbnail:
            format: webp
            quality: 80
            filters:
                thumbnail: { size: [1200, 300], mode: outbound }
```

The filter sets generate multiple image sizes for different contexts (product listings, detail pages, category headers) with WebP format for optimal performance.

**Sources:** [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:49-71]()

## Locale and Channel Context

The Shop Interface handles multi-locale and multi-channel scenarios through context services and locale switching mechanisms.

### Locale Switching

Customer locale switching is implemented through the `LocaleSwitcherInterface` [src/Sylius/Bundle/ShopBundle/Locale/LocaleSwitcherInterface.php:1-13](). The `UrlBasedLocaleSwitcher` [src/Sylius/Bundle/ShopBundle/Locale/UrlBasedLocaleSwitcher.php:1-20]() and `StorageBasedLocaleSwitcher` [src/Sylius/Bundle/ShopBundle/Locale/StorageBasedLocaleSwitcher.php:1-20]() are available implementations. The `SyliusShopExtension` [src/Sylius/Bundle/ShopBundle/DependencyInjection/SyliusShopExtension:38-39]() configures which locale switcher to use.

```php
public function iSwitchTheLocaleToTheLocale(LocaleInterface $locale): void
{
    $this->homePage->open();
    $this->homePage->switchLocale($locale->getCode());
    
    $this->sharedStorage->set('current_locale_code', $locale->getCode());
}
```

The shop verifies locale availability:

```php
public function iShouldBeAbleToShopUsingTheLocale(string $localeNameInCurrentLocale): void
{
    Assert::oneOf($localeNameInCurrentLocale, $this->homePage->getAvailableLocales());
}
```

**Sources:** [src/Sylius/Behat/Context/Ui/Shop/LocaleContext.php:37-69](), [src/Sylius/Bundle/ShopBundle/Locale/LocaleSwitcherInterface.php:1-13](), [src/Sylius/Bundle/ShopBundle/Locale/UrlBasedLocaleSwitcher.php:1-20](), [src/Sylius/Bundle/ShopBundle/Locale/StorageBasedLocaleSwitcher.php:1-20](), [src/Sylius/Bundle/ShopBundle/DependencyInjection/SyliusShopExtension:38-39]()

### Channel Context

The API shop context demonstrates channel browsing:

```php
public function iAmBrowsingChannel(ChannelInterface $channel): void
{
    $this->sharedStorage->set('hostname', $channel->getHostname());
    $this->sharedStorage->remove('current_locale_code');
    
    $this->client->show(Resources::CHANNELS, $channel->getCode());
}
```

Currency verification per channel:

```php
public function iShouldShopUsingTheCurrency(string $currencyCode): void
{
    Assert::same(
        $this->responseChecker->getValue(
            $this->client->getLastResponse(),
            'baseCurrency',
        ),
        sprintf('%s/shop/currencies/%s', $this->apiUrlPrefix, $currencyCode),
    );
}
```

**Sources:** [src/Sylius/Behat/Context/Api/Shop/ChannelContext.php:39-59]()

## Security and Authentication

The Shop Interface uses Symfony's security system with a dedicated shop firewall. The security pattern ensures customers cannot access admin routes:

```yaml
parameters:
    sylius.security.shop_regex: "^/(?!%sylius_admin.path_name%|api/.*|api$|media/.*)[^/]++"
```

### Authentication Flow

| Translation Key | Purpose |
|-----------------|---------|
| `sylius.ui.login` | Login page |
| `sylius.ui.login_to_your_account` | Login prompt |
| `sylius.ui.sign_in` | Sign in action |
| `sylius.ui.register` | Registration page |
| `sylius.ui.create_an_account` | Create account action |
| `sylius.ui.forgot_password` | Password reset |
| `sylius.ui.logout` | Logout action |

**Sources:** [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:382,471,474,749-751,382,851]()

## Routing Structure

The Shop Interface routing follows a hierarchical pattern based on functional areas:

```mermaid
graph LR
    subgraph "Shop Routes"
        Home["sylius_shop_homepage<br/>Landing Page"]
        
        subgraph "Product Routes"
            ProductIndex["sylius_shop_product_index<br/>Product Listing"]
            ProductShow["sylius_shop_product_show<br/>Product Detail"]
            TaxonShow["sylius_shop_taxon_show<br/>Category Page"]
        end
        
        subgraph "Cart Routes"
            CartSummary["sylius_shop_cart_summary<br/>Cart Page"]
            CartAdd["sylius_shop_cart_add_item<br/>Add to Cart"]
            CartRemove["sylius_shop_cart_remove_item<br/>Remove Item"]
        end
        
        subgraph "Checkout Routes"
            CheckoutAddress["sylius_shop_checkout_address<br/>Addressing Step"]
            CheckoutShipping["sylius_shop_checkout_select_shipping<br/>Shipping Selection"]
            CheckoutPayment["sylius_shop_checkout_select_payment<br/>Payment Selection"]
            CheckoutComplete["sylius_shop_checkout_complete<br/>Order Confirmation"]
        end
        
        subgraph "Account Routes"
            AccountDashboard["sylius_shop_account_dashboard<br/>Account Home"]
            AccountOrderIndex["sylius_shop_account_order_index<br/>Order History"]
            AccountOrderShow["sylius_shop_account_order_show<br/>Order Details"]
            AccountProfile["sylius_shop_account_profile_update<br/>Edit Profile"]
            AccountAddress["sylius_shop_account_address_book<br/>Manage Addresses"]
        end
        
        subgraph "Security Routes"
            Login["sylius_shop_login<br/>Login Page"]
            Register["sylius_shop_register<br/>Registration"]
            ResetPassword["sylius_shop_request_password_reset<br/>Password Reset"]
            Logout["sylius_shop_logout<br/>Logout"]
        end
    end
    
    Home --> ProductIndex
    Home --> TaxonShow
    ProductShow --> CartAdd
    CartAdd --> CartSummary
    CartSummary --> CheckoutAddress
    CheckoutAddress --> CheckoutShipping
    CheckoutShipping --> CheckoutPayment
    CheckoutPayment --> CheckoutComplete
    
    Home --> Login
    Home --> Register
    Login --> AccountDashboard
    AccountDashboard --> AccountOrderIndex
    AccountOrderIndex --> AccountOrderShow
```

**Sources:** [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:30-47]()

## Integration with Business Logic

The Shop Interface controllers interact with the command bus and domain services rather than directly manipulating entities. This follows the CQRS pattern documented in [Command Handlers and CQRS](#3.2).

### Common Translation Keys

The shop uses extensive translation keys for UI elements:

| Category | Key Examples |
|----------|-------------|
| Navigation | `browse_products`, `my_account`, `cart`, `checkout` |
| Actions | `add_to_cart`, `place_order`, `sign_in`, `register` |
| Labels | `product`, `price`, `quantity`, `total`, `subtotal` |
| Messages | `placed_an_order`, `payment_ready_to_pay`, `order_confirmation_name` |
| States | `awaiting_payment`, `completed`, `shipped`, `cancelled` |

**Sources:** [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:1-900]()

## Testing Infrastructure

The Shop Interface is extensively tested through Behat UI and API contexts. Locale switching, channel browsing, and checkout flow are all covered by behavioral tests.

### Example Test Scenarios

Locale switching tests verify customer experience:
- Switching between available locales
- Verifying locale availability in channel
- Handling unavailable locales
- Testing locale persistence across pages

Channel browsing tests ensure multi-store support:
- Browsing specific channels
- Verifying channel-specific currencies
- Testing locale availability per channel

**Sources:** [src/Sylius/Behat/Context/Ui/Shop/LocaleContext.php:1-98](), [src/Sylius/Behat/Context/Api/Shop/ChannelContext.php:1-92](), [src/Sylius/Behat/Context/Api/Shop/LocaleContext.php:1-133]()

## Extension Points

The Shop Interface can be extended through:

1.  **Twig Hooks**: Add custom content blocks to existing templates
2.  **Grid Customization**: Modify account order displays
3.  **Route Extensions**: Add custom shop routes
4.  **Live Components**: Add interactive UI elements
5.  **Event Listeners**: React to shop events (order placement, cart changes)
6.  **Theme System**: Custom shop themes per channel

The integration with AdminBundle demonstrates hook-based extension patterns that allow the shop bundle to contribute UI elements to admin forms.

**Sources:** [src/Sylius/Bundle/ShopBundle/Resources/config/app/integration/twig_hooks.php:1-22](), [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:73-82]()

---

# Page: Forms and Validation

# Forms and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Sylius/Bundle/AddressingBundle/EventListener/ZoneMemberIntegrityListener.php](src/Sylius/Bundle/AddressingBundle/EventListener/ZoneMemberIntegrityListener.php)
- [src/Sylius/Bundle/AddressingBundle/Resources/config/services.php](src/Sylius/Bundle/AddressingBundle/Resources/config/services.php)
- [src/Sylius/Bundle/AddressingBundle/Resources/config/services/checkers.php](src/Sylius/Bundle/AddressingBundle/Resources/config/services/checkers.php)
- [src/Sylius/Bundle/AddressingBundle/Resources/config/services/form.php](src/Sylius/Bundle/AddressingBundle/Resources/config/services/form.php)
- [src/Sylius/Bundle/AddressingBundle/Resources/config/services/listeners.php](src/Sylius/Bundle/AddressingBundle/Resources/config/services/listeners.php)
- [src/Sylius/Bundle/AddressingBundle/Resources/config/validation/Country.xml](src/Sylius/Bundle/AddressingBundle/Resources/config/validation/Country.xml)
- [src/Sylius/Bundle/AddressingBundle/Resources/translations/validators.en.yml](src/Sylius/Bundle/AddressingBundle/Resources/translations/validators.en.yml)
- [src/Sylius/Bundle/AddressingBundle/Validator/Constraints/UniqueProvinceCollection.php](src/Sylius/Bundle/AddressingBundle/Validator/Constraints/UniqueProvinceCollection.php)
- [src/Sylius/Bundle/AddressingBundle/Validator/Constraints/UniqueProvinceCollectionValidator.php](src/Sylius/Bundle/AddressingBundle/Validator/Constraints/UniqueProvinceCollectionValidator.php)
- [src/Sylius/Bundle/AddressingBundle/test/var/db.sql](src/Sylius/Bundle/AddressingBundle/test/var/db.sql)
- [src/Sylius/Bundle/CoreBundle/Resources/config/validation/ChannelPricing.xml](src/Sylius/Bundle/CoreBundle/Resources/config/validation/ChannelPricing.xml)
- [src/Sylius/Bundle/CoreBundle/Resources/translations/validators.en.yml](src/Sylius/Bundle/CoreBundle/Resources/translations/validators.en.yml)
- [src/Sylius/Bundle/CoreBundle/Validator/Constraints/ExistingChannelCode.php](src/Sylius/Bundle/CoreBundle/Validator/Constraints/ExistingChannelCode.php)
- [src/Sylius/Bundle/CoreBundle/Validator/Constraints/ExistingChannelCodeValidator.php](src/Sylius/Bundle/CoreBundle/Validator/Constraints/ExistingChannelCodeValidator.php)

</details>



This document describes the form type system and validation infrastructure used throughout Sylius's Admin and Shop interfaces. Forms handle user input collection, data binding, and rendering, while the validation system ensures data integrity before persistence.

For information about how forms are rendered in templates, see [UI Bundle Foundation](#5.1). For grid-based filtering and data display, see [Grid System](#5.5). For locale-specific validation messages, see [Internationalization and Localization](#5.6).

---

## Purpose and Scope

Sylius uses Symfony's Form component as the foundation for all user input handling. This page documents:

- Form type definitions and extensions
- Validation constraint configuration
- Validation groups for context-specific rules
- Data transformers for complex field conversions
- Error message localization and display

The form and validation system is shared between Admin and Shop bundles but configured with different validation groups and constraints depending on the context.

---

## Form Type Architecture

### Form Type Organization

Sylius organizes form types into domain-specific bundles, with CoreBundle providing enhanced versions that extend base functionality with channel-specific and multi-locale features.

**Diagram: Form Type Service Registration Flow**

```mermaid
graph TB
    subgraph "Form Type Definition"
        FormClass["Form Type Class<br/>(e.g., ProductReviewType)"]
        ServiceDef["Service Definition<br/>(services/form.xml)"]
        Parameters["Validation Groups<br/>Parameter"]
    end
    
    subgraph "Symfony Form Component"
        FormRegistry["FormRegistry"]
        FormFactory["FormFactory"]
    end
    
    subgraph "Usage in Controllers/API"
        CreateForm["createForm()"]
        FormHandler["Form Handling"]
        Validator["Validator Service"]
    end
    
    ServiceDef -->|"<tag name='form.type' />"| FormRegistry
    Parameters --> FormClass
    FormClass --> ServiceDef
    
    FormRegistry --> FormFactory
    FormFactory --> CreateForm
    CreateForm --> FormHandler
    FormHandler --> Validator
    
    style FormClass fill:#f9f9f9
    style Validator fill:#f9f9f9
```

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:19-66](), [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:139-169]()

### Core Form Types

The CoreBundle defines form types for domain entities with enhanced features:

| Form Type | Entity | Key Features | Validation Groups |
|-----------|--------|--------------|-------------------|
| `ProductReviewType` | ProductReview | Review submission | `sylius`, `sylius_review` |
| `AdminUserType` | AdminUser | Administrator management | `sylius` |
| `ShopUserType` | ShopUser | Customer accounts | `sylius` |
| `ShopUserRegistrationType` | ShopUser | User registration | `sylius`, `sylius_user_registration` |
| `CustomerGuestType` | Customer | Guest checkout | `sylius_customer_guest` |
| `CustomerCheckoutGuestType` | Customer | Guest checkout flow | `sylius_customer_checkout_guest` |
| `AddToCartType` | AddToCartCommand | Cart operations | `sylius` |
| `ChannelPricingType` | ChannelPricing | Multi-channel pricing | `sylius` |

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:19-61](), [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:139-169]()

### Form Type Extensions

Form extensions augment existing form types without modifying their original classes. Sylius uses extensions to add channel-specific fields, locale-specific inputs, and domain logic.

**Diagram: Form Extension System**

```mermaid
graph LR
    subgraph "Base Form Types"
        AddressType["AddressType"]
        ChannelType["ChannelType"]
        OrderType["OrderType"]
        ProductType["ProductType"]
        PromotionType["PromotionType"]
    end
    
    subgraph "CoreBundle Extensions"
        AddressExt["AddressTypeExtension<br/>+province logic"]
        ChannelExt["ChannelTypeExtension<br/>+currencies, locales"]
        OrderExt["OrderTypeExtension<br/>+channel context"]
        ProductExt["ProductTypeExtension<br/>+images, variants"]
        PromotionExt["PromotionTypeExtension<br/>+channels"]
    end
    
    subgraph "Extended Behavior"
        FieldAddition["Additional Fields"]
        DataTransform["Data Transformers"]
        EventListeners["Event Listeners"]
    end
    
    AddressType -.extended by.-> AddressExt
    ChannelType -.extended by.-> ChannelExt
    OrderType -.extended by.-> OrderExt
    ProductType -.extended by.-> ProductExt
    PromotionType -.extended by.-> PromotionExt
    
    AddressExt --> FieldAddition
    ChannelExt --> FieldAddition
    OrderExt --> DataTransform
    ProductExt --> EventListeners
    
    style AddressExt fill:#f9f9f9
    style ChannelExt fill:#f9f9f9
    style OrderExt fill:#f9f9f9
```

**Extension Implementation Example:**

The `CartItemTypeExtension` adds quantity limits based on configuration:

[src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:85-88]()

```xml
<service id="sylius.form.extension.type.cart_item" 
         class="Sylius\Bundle\CoreBundle\Form\Extension\CartItemTypeExtension">
    <argument>%sylius.order_item_quantity_modifier.limit%</argument>
    <tag name="form.type_extension" priority="100" />
</service>
```

Extensions are tagged with `form.type_extension` and automatically applied by Symfony's form system.

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:69-137]()

---

## Data Transformers

Data transformers convert between view data (user input) and model data (application objects). Sylius uses transformers extensively for code-to-entity conversions.

**Diagram: Data Transformer Pattern**

```mermaid
graph LR
    subgraph "User Input (View Data)"
        TaxonCodes["Taxon Codes<br/>['t_shirts', 'accessories']"]
        ProductCodes["Product Codes<br/>['MUG_01', 'SHIRT_02']"]
        VariantCodes["Variant Codes<br/>['mug_blue', 'shirt_large']"]
    end
    
    subgraph "Data Transformers"
        TaxonsTransformer["TaxonsToCodesTransformer"]
        ProductsTransformer["ProductsToCodesTransformer"]
        VariantsTransformer["ProductVariantsToCodesTransformer"]
    end
    
    subgraph "Application Data (Model)"
        TaxonEntities["Taxon[]<br/>Entity Collection"]
        ProductEntities["Product[]<br/>Entity Collection"]
        VariantEntities["ProductVariant[]<br/>Entity Collection"]
    end
    
    TaxonCodes -->|transform| TaxonsTransformer
    TaxonsTransformer -->|reverseTransform| TaxonEntities
    
    ProductCodes -->|transform| ProductsTransformer
    ProductsTransformer -->|reverseTransform| ProductEntities
    
    VariantCodes -->|transform| VariantsTransformer
    VariantsTransformer -->|reverseTransform| VariantEntities
    
    style TaxonsTransformer fill:#f9f9f9
    style ProductsTransformer fill:#f9f9f9
    style VariantsTransformer fill:#f9f9f9
```

**Common Transformers:**

| Transformer Class | Purpose | Used By |
|------------------|---------|---------|
| `TaxonsToCodesTransformer` | Converts taxon codes ↔ Taxon entities | Promotion rules, catalog promotions |
| `ProductsToCodesTransformer` | Converts product codes ↔ Product entities | Promotion actions/rules |
| `ProductVariantsToCodesTransformer` | Converts variant codes ↔ ProductVariant entities | Catalog promotions |

**Transformer Registration:**

[src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:247-257]()

```xml
<service id="sylius.form.type.data_transformer.taxons_to_codes" 
         class="Sylius\Bundle\CoreBundle\Form\DataTransformer\TaxonsToCodesTransformer">
    <argument type="service" id="sylius.repository.taxon" />
</service>
```

These transformers are injected into form types that need entity lookups:

[src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:194-198]()

```xml
<service id="sylius.form.type.catalog_promotion_scope.for_products_scope_configuration" 
         class="Sylius\Bundle\CoreBundle\Form\Type\CatalogPromotionScope\ForProductsScopeConfigurationType">
    <argument type="service" id="sylius.form.type.data_transformer.products_to_codes" />
    <tag name="sylius.catalog_promotion.scope_configuration_type" 
         key="%sylius.catalog_promotion.scope.for_products%" />
</service>
```

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:247-257](), [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:194-210]()

---

## Validation System

### Validation Groups

Validation groups allow different validation rules to apply based on context (registration vs. update, admin vs. shop, etc.). Groups are configured as form type parameters.

**Diagram: Validation Group Application**

```mermaid
graph TB
    subgraph "Form Submission Contexts"
        AdminUserCreate["Admin User Create<br/>(Backend)"]
        ShopUserReg["Shop User Registration<br/>(Frontend)"]
        GuestCheckout["Guest Checkout<br/>(No Account)"]
        CartOperation["Add to Cart"]
    end
    
    subgraph "Validation Group Configuration"
        AdminGroups["['sylius']"]
        RegGroups["['sylius',<br/>'sylius_user_registration']"]
        GuestGroups["['sylius_customer_checkout_guest']"]
        CartGroups["['sylius']"]
    end
    
    subgraph "Applied Constraints"
        BasicConstraints["Basic Constraints<br/>(email, username)"]
        PasswordConstraints["Password Rules<br/>(min length, complexity)"]
        ProfileConstraints["Profile Data<br/>(first name, last name)"]
        StockConstraints["Stock Availability<br/>(inventory check)"]
    end
    
    AdminUserCreate --> AdminGroups
    ShopUserReg --> RegGroups
    GuestCheckout --> GuestGroups
    CartOperation --> CartGroups
    
    AdminGroups --> BasicConstraints
    RegGroups --> BasicConstraints
    RegGroups --> PasswordConstraints
    RegGroups --> ProfileConstraints
    
    GuestGroups --> BasicConstraints
    CartGroups --> StockConstraints
    
    style BasicConstraints fill:#f9f9f9
    style PasswordConstraints fill:#f9f9f9
```

**Validation Group Parameters:**

[src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:19-61]()

```xml
<parameter key="sylius.form.type.product_review.validation_groups" type="collection">
    <parameter>sylius</parameter>
    <parameter>sylius_review</parameter>
</parameter>

<parameter key="sylius.form.type.shop_user_registration.validation_groups" type="collection">
    <parameter>sylius</parameter>
    <parameter>sylius_user_registration</parameter>
</parameter>

<parameter key="sylius.form.type.customer_checkout_guest.validation_groups" type="collection">
    <parameter>sylius_customer_checkout_guest</parameter>
</parameter>
```

These parameters are passed to form type constructors, which apply them during validation:

[src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:145-150]()

```xml
<service id="sylius.form.type.admin_user" 
         class="Sylius\Bundle\CoreBundle\Form\Type\User\AdminUserType">
    <argument>%sylius.model.admin_user.class%</argument>
    <argument>%sylius.form.type.admin_user.validation_groups%</argument>
    <argument>%sylius_locale.locale%</argument>
    <tag name="form.type" />
</service>
```

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/services/form.xml:19-61]()

### Custom Validation Constraints

Sylius defines domain-specific validators beyond Symfony's built-in constraints:

**Diagram: Custom Validator Architecture**

```mermaid
graph TB
    subgraph "Constraint Classes"
        CartItemAvailability["CartItemAvailability<br/>@Assert"]
        HasAllPricesDefined["HasAllPricesDefined<br/>@Assert"]
        ExistingChannelCode["ExistingChannelCode<br/>@Assert"]
        OrderShippingEligibility["OrderShippingMethodEligibility<br/>@Assert"]
        RegisteredUser["RegisteredUser<br/>@Assert"]
        UniqueProvinceCollection["UniqueProvinceCollection<br/>@Assert"]
    end
    
    subgraph "Validator Services"
        CartItemValidator["CartItemAvailabilityValidator"]
        PriceValidator["HasAllPricesDefinedValidator"]
        ChannelValidator["ExistingChannelCodeValidator"]
        ShippingValidator["OrderShippingMethodEligibilityValidator"]
        UserValidator["RegisteredUserValidator"]
        UniqueProvinceValidator["UniqueProvinceCollectionValidator"]
    end
    
    subgraph "External Services"
        InventoryChecker["AvailabilityChecker"]
        ChannelRepo["ChannelRepository"]
        ShippingChecker["ShippingMethodEligibilityChecker"]
        CustomerRepo["CustomerRepository"]
    end
    
    CartItemAvailability --> CartItemValidator
    HasAllPricesDefined --> PriceValidator
    ExistingChannelCode --> ChannelValidator
    OrderShippingEligibility --> ShippingValidator
    RegisteredUser --> UserValidator
    UniqueProvinceCollection --> UniqueProvinceValidator
    
    CartItemValidator --> InventoryChecker
    ChannelValidator --> ChannelRepo
    ShippingValidator --> ShippingChecker
    UserValidator --> CustomerRepo
    
    style CartItemValidator fill:#f9f9f9
    style PriceValidator fill:#f9f9f9
    style ChannelValidator fill:#f9f9f9
    style UniqueProvinceValidator fill:#f9f9f9
```

**Key Custom Validators:**

| Validator | Purpose | Dependencies |
|-----------|---------|--------------|
| `CartItemAvailabilityValidator` | Ensures sufficient stock for cart items | `sylius.checker.inventory.availability` |
| `HasAllPricesDefinedValidator` | Validates all channel prices exist | None (entity inspection) |
| `OrderShippingMethodEligibilityValidator` | Checks shipping method compatibility | `sylius.checker.shipping_method_eligibility` |
| `RegisteredUserValidator` | Prevents duplicate email registration | `sylius.repository.customer` |
| `ExistingChannelCodeValidator` | Validates channel code exists | `sylius.repository.channel` |
| `UniqueProvinceCollectionValidator` | Ensures unique province codes/names within a country | None (collection inspection) |

**Validator Registration:**

[src/Sylius/Bundle/CoreBundle/Resources/config/services/validators.xml:36-43]()

```xml
<service id="sylius.validator.cart_item_availability" 
         class="Sylius\Bundle\CoreBundle\Validator\Constraints\CartItemAvailabilityValidator">
    <argument type="service" id="sylius.checker.inventory.availability" />
    <tag name="validator.constraint_validator" alias="sylius_cart_item_availability" />
</service>
```
The `UniqueProvinceCollectionValidator` is registered in the AddressingBundle:
[src/Sylius/Bundle/AddressingBundle/Resources/config/services.php:90-93]()
```php
    $services
        ->set('sylius.validator.unique_province_collection', UniqueProvinceCollectionValidator::class)
        ->tag('validator.constraint_validator', ['alias' => 'sylius_unique_province_collection_validator'])
    ;
```

The `alias` attribute connects the validator to its constraint annotation.

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/services/validators.xml:20-164](), [src/Sylius/Bundle/AddressingBundle/Resources/config/services.php:90-93]()

### Validation Constraint Examples

**Channel Pricing Validation:**

[src/Sylius/Bundle/CoreBundle/Resources/config/validation/ChannelPricing.xml:15-64]()

The `ChannelPricing` entity demonstrates multiple validation strategies:

```xml
<class name="Sylius\Component\Core\Model\ChannelPricing">
    <!-- Unique constraint on channel+variant combination -->
    <constraint name="Symfony\Bridge\Doctrine\Validator\Constraints\UniqueEntity">
        <option name="fields">
            <value>channelCode</value>
            <value>productVariant</value>
        </option>
        <option name="groups">sylius</option>
        <option name="message">sylius.channel_pricing.channel_code.unique</option>
    </constraint>
    
    <!-- Price must be non-negative -->
    <property name="price">
        <constraint name="Range">
            <option name="min">0</option>
            <option name="minMessage">sylius.channel_pricing.price.min</option>
            <option name="groups">sylius</option>
        </constraint>
        <constraint name="Sylius\Bundle\CoreBundle\Validator\Constraints\MaxInteger">
            <option name="groups">sylius</option>
        </constraint>
    </property>
    
    <!-- Channel code must exist -->
    <property name="channelCode">
        <constraint name="NotBlank">
            <option name="message">sylius.channel_pricing.channel_code.not_blank</option>
            <option name="groups">sylius</option>
        </constraint>
        <constraint name="Sylius\Bundle\CoreBundle\Validator\Constraints\ExistingChannelCode">
            <option name="groups">sylius</option>
        </constraint>
    </property>
</class>
```

**Custom Constraint Implementation:**

[src/Sylius/Bundle/CoreBundle/Validator/Constraints/ExistingChannelCode.php:1-33]()

```php
#[\Attribute]
final class ExistingChannelCode extends Constraint
{
    public string $message = 'sylius.product_variant.channel_pricing.existing_code';

    public function validatedBy(): string
    {
        return 'sylius_channel_code_among_existing_ones';
    }
}
```

[src/Sylius/Bundle/CoreBundle/Validator/Constraints/ExistingChannelCodeValidator.php:20-43]()

```php
final class ExistingChannelCodeValidator extends ConstraintValidator
{
    public function __construct(private ChannelRepositoryInterface $channelRepository)
    {
    }

    public function validate(mixed $value, Constraint $constraint): void
    {
        if ($value === null || $value === '') {
            return;
        }

        if ($this->channelRepository->findOneByCode($value) === null) {
            $this->context->buildViolation($constraint->message)
                ->setParameter('{{ channelCode }}', $value)
                ->addViolation();
        }
    }
}
```

**Unique Province Collection Constraint:**

The `UniqueProvinceCollection` constraint ensures that all provinces within a country have unique codes and names.
[src/Sylius/Bundle/AddressingBundle/Validator/Constraints/UniqueProvinceCollection.php:19-28]()
```php
final class UniqueProvinceCollection extends Constraint
{
    public string $message = 'sylius.country.unique_provinces';

    public function validatedBy(): string
    {
        return 'sylius_unique_province_collection_validator';
    }
}
```
The validator iterates through the collection of provinces and checks for duplicate codes or names.
[src/Sylius/Bundle/AddressingBundle/Validator/Constraints/UniqueProvinceCollectionValidator.php:22-54]()
```php
final class UniqueProvinceCollectionValidator extends ConstraintValidator
{
    public function validate(mixed $value, Constraint $constraint): void
    {
        /** @var Collection<array-key, ProvinceInterface> $value */
        Assert::allIsInstanceOf($value, ProvinceInterface::class);
        /** @var UniqueProvinceCollection $constraint */
        Assert::isInstanceOf($constraint, UniqueProvinceCollection::class);

        if ($value->isEmpty()) {
            return;
        }

        $provincesWithAnyRequiredData = $value->filter(
            fn (ProvinceInterface $province): bool => null !== $province->getCode() || null !== $province->getName(),
        );

        $codes = [];
        $names = [];
        foreach ($provincesWithAnyRequiredData as $province) {
            $code = $province->getCode();
            $name = $province->getName();

            if (isset($code) && in_array($code, $codes) || isset($name) && in_array($name, $names)) {
                $this->context->addViolation($constraint->message);

                return;
            }

            $codes[] = $code;
            $names[] = $name;
        }
    }
}
```
This constraint is applied to the `provinces` property of the `Country` model:
[src/Sylius/Bundle/AddressingBundle/Resources/config/validation/Country.xml:31-36]()
```xml
        <property name="provinces">
            <constraint name="Sylius\Bundle\AddressingBundle\Validator\Constraints\UniqueProvinceCollection">
                <option name="groups">sylius</option>
            </constraint>
            <constraint name="Valid" />
        </property>
```

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/validation/ChannelPricing.xml:1-65](), [src/Sylius/Bundle/CoreBundle/Validator/Constraints/ExistingChannelCode.php:1-33](), [src/Sylius/Bundle/CoreBundle/Validator/Constraints/ExistingChannelCodeValidator.php:1-44](), [src/Sylius/Bundle/AddressingBundle/Validator/Constraints/UniqueProvinceCollection.php:1-28](), [src/Sylius/Bundle/AddressingBundle/Validator/Constraints/UniqueProvinceCollectionValidator.php:1-56](), [src/Sylius/Bundle/AddressingBundle/Resources/config/validation/Country.xml:31-36]()

---

## Error Message Localization

### Translation Keys

Validation error messages use translation keys that map to localized strings. The translation domain is typically `validators`.

**Error Message Structure:**

[src/Sylius/Bundle/CoreBundle/Resources/translations/validators.en.yml:1-214]()

Validation messages follow a hierarchical naming pattern:

```yaml
sylius:
    channel_pricing:
        channel_code:
            not_blank: Please set channel code.
            unique: This channel already has a price for this product variant.
        price:
            min: Price cannot be lower than 0.
            not_blank: Please enter the price.
    
    cart_item:
        not_available: '%itemName% does not have sufficient stock.'
        quantity:
            not_in_range: Quantity must be between {{ min }} and {{ max }}.
    
    order:
        currency_code:
            not_valid: The currency code you entered is invalid.
        invalid_state_transition: 'Cannot complete as order is in a wrong state.'
    
    user:
        email:
            unique: This email is already used.
            invalid: This email is invalid.
```

**Parameter Interpolation:**

Messages can include parameters using `{{ parameter }}` syntax:

[src/Sylius/Bundle/CoreBundle/Resources/translations/validators.en.yml:93-99]()

```yaml
cart_item:
    not_available: '%itemName% does not have sufficient stock.'
    quantity:
        not_in_range: Quantity must be between {{ min }} and {{ max }}.
```

Parameters are set in the validator:

```php
$this->context->buildViolation($constraint->message)
    ->setParameter('{{ min }}', (string) $min)
    ->setParameter('{{ max }}', (string) $max)
    ->addViolation();
```

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/translations/validators.en.yml:1-214](), [src/Sylius/Bundle/AddressingBundle/Resources/translations/validators.en.yml:1-69]()

### UI-Specific Messages

The `messages.en.yml` file contains form labels and UI text, separate from validation messages:

[src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:1-50]()

```yaml
sylius:
    form:
        login:
            username: 'Username'
            password: 'Password'
            remember_me: 'Remember me'
        option:
            name: 'Name'
        notes: 'Extra notes'
        variant:
            tracked: 'Tracked'
```

Form field labels are referenced automatically by Symfony's form system:

```php
$builder->add('username', TextType::class, [
    'label' => 'sylius.form.login.username',
]);
```

**Sources:** [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:1-900]()

---

## Promotion Form Configuration

Promotions demonstrate advanced form configuration with dynamic rules and actions using service registries.

**Diagram: Promotion Form Configuration System**

```mermaid
graph TB
    subgraph "Promotion Bundle Forms"
        PromotionType["PromotionType"]
        PromotionActionType["PromotionActionType"]
        PromotionRuleType["PromotionRuleType"]
    end
    
    subgraph "Form Registries"
        ActionRegistry["Form Registry<br/>promotion_action"]
        RuleRegistry["Form Registry<br/>promotion_rule_checker"]
    end
    
    subgraph "Action Form Types"
        PercentageDiscount["PercentageDiscountConfigurationType"]
        FixedDiscount["ChannelBasedFixedDiscountConfigurationType"]
        UnitDiscount["UnitPercentageDiscountConfigurationType"]
    end
    
    subgraph "Rule Form Types"
        CustomerGroup["CustomerGroupConfigurationType"]
        HasTaxon["HasTaxonConfigurationType"]
        ItemTotal["ChannelBasedItemTotalConfigurationType"]
        ContainsProduct["ContainsProductConfigurationType"]
    end
    
    PromotionType --> PromotionActionType
    PromotionType --> PromotionRuleType
    
    PromotionActionType --> ActionRegistry
    PromotionRuleType --> RuleRegistry
    
    ActionRegistry --> PercentageDiscount
    ActionRegistry --> FixedDiscount
    ActionRegistry --> UnitDiscount
    
    RuleRegistry --> CustomerGroup
    RuleRegistry --> HasTaxon
    RuleRegistry --> ItemTotal
    RuleRegistry --> ContainsProduct
    
    style ActionRegistry fill:#f9f9f9
    style RuleRegistry fill:#f9f9f9
```

**Form Type with Registry:**

[src/Sylius/Bundle/PromotionBundle/Resources/config/services/forms.xml:87-92]()

```xml
<service id="sylius.form.type.promotion_action" 
         class="Sylius\Bundle\PromotionBundle\Form\Type\PromotionActionType">
    <argument>%sylius.model.promotion_action.class%</argument>
    <argument>%sylius.form.type.promotion_action.validation_groups%</argument>
    <argument type="service" id="sylius.form_registry.promotion_action" />
    <tag name="form.type" />
</service>
```

The form registry allows dynamic selection of configuration forms based on the promotion action type chosen by the user.

**Rule Registration Example:**

[src/Sylius/Bundle/CoreBundle/Resources/config/services/promotion.xml:34-36]()

```xml
<service id="sylius.checker.promotion_rule.customer_group" 
         class="Sylius\Component\Core\Promotion\Checker\Rule\CustomerGroupRuleChecker">
    <tag name="sylius.promotion_rule_checker" 
         type="customer_group" 
         label="sylius.form.promotion_rule.customer_group" 
         form-type="Sylius\Bundle\CoreBundle\Form\Type\Promotion\Rule\CustomerGroupConfigurationType" />
</service>
```

The `form-type` attribute connects the rule checker to its configuration form, which appears dynamically in the admin interface.

**Sources:** [src/Sylius/Bundle/PromotionBundle/Resources/config/services/forms.xml:46-142](), [src/Sylius/Bundle/CoreBundle/Resources/config/services/promotion.xml:34-59]()

---

## Form Lifecycle

**Diagram: Form Request Handling Flow**

```mermaid
graph TB
    UserSubmit["User Submits Form"]
    
    subgraph "Controller/API Layer"
        ControllerAction["Controller Action"]
        CreateFormMethod["createForm()"]
        HandleRequest["handleRequest()"]
    end
    
    subgraph "Form Component"
        FormBuild["Form Builder"]
        FormView["Form View"]
        DataBind["Data Binding"]
    end
    
    subgraph "Validation"
        ValidatorTrigger["Validator Triggered"]
        GroupSelection["Select Validation Groups"]
        ConstraintCheck["Check Constraints"]
        ErrorCollection["Collect Errors"]
    end
    
    subgraph "Data Processing"
        DataTransform["Apply Data Transformers"]
        EntityPersist["Persist to Database"]
        SuccessResponse["Success Response"]
    end
    
    subgraph "Error Handling"
        FormErrors["Form Errors"]
        TranslateMessages["Translate Messages"]
        RenderErrors["Render in View"]
    end
    
    UserSubmit --> ControllerAction
    ControllerAction --> CreateFormMethod
    CreateFormMethod --> FormBuild
    FormBuild --> FormView
    
    UserSubmit -.POST data.-> HandleRequest
    HandleRequest --> DataBind
    DataBind --> DataTransform
    DataTransform --> ValidatorTrigger
    
    ValidatorTrigger --> GroupSelection
    GroupSelection --> ConstraintCheck
    ConstraintCheck -->|Valid| EntityPersist
    ConstraintCheck -->|Invalid| ErrorCollection
    
    EntityPersist --> SuccessResponse
    
    ErrorCollection --> FormErrors
    FormErrors --> TranslateMessages
    TranslateMessages --> RenderErrors
    
    style ValidatorTrigger fill:#f9f9f9
    style DataTransform fill:#f9f9f9
    style TranslateMessages fill:#f9f9f9
```

**Key Phases:**

1. **Form Creation**: Controller calls `createForm()` with form type and data
2. **Request Handling**: `handleRequest()` binds POST data to form
3. **Data Transformation**: Transformers convert view data to model data
4. **Validation**: Validator checks constraints in configured groups
5. **Error Handling**: Invalid forms collect errors with translated messages
6. **Persistence**: Valid forms trigger entity persistence

**Sources:** General Symfony form flow documented through service configuration patterns

---

## Integration with Admin and Shop

### Admin Forms

Admin forms prioritize comprehensive data entry with all fields visible:

[src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:1-86]()

Admin-specific configuration includes:
- Webpack Encore build configuration for admin assets
- Grid templates for form rendering
- Twig hooks for form extension points

**Admin Form Characteristics:**

- Use all entity properties
- Include complex nested forms (variants, images, translations)
- Support bulk operations through grid actions
- Provide inline validation feedback

### Shop Forms

Shop forms emphasize user experience with minimal required fields:

[src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:1-86]()

**Shop Form Characteristics:**

- Simplified field sets (registration, checkout)
- Progressive disclosure (multi-step checkout)
- Guest checkout support with different validation groups
- Mobile-responsive form layouts

**Checkout Flow Forms:**

The checkout resolver maps form submissions to specific routes:

[src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:31-47]()

```yaml
sylius_shop:
    checkout_resolver:
        route_map:
            cart:
                route: sylius_shop_checkout_address
            addressed:
                route: sylius_shop_checkout_select_shipping
            shipping_selected:
                route: sylius_shop_checkout_select_payment
            payment_selected:
                route: sylius_shop_checkout_complete
```

Each route has its own form with appropriate validation groups applied.

**Sources:** [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:1-86](), [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:1-86]()

---

## Summary

Sylius's form and validation system provides:

- **Extensible Form Types**: Base types extended through form extensions and decorators
- **Context-Aware Validation**: Validation groups ensure appropriate rules for different contexts
- **Data Transformation**: Automatic conversion between user input and domain entities
- **Localized Messaging**: Translation-aware error messages with parameter interpolation
- **Registry Pattern**: Dynamic form configuration for extensible systems (promotions, catalog rules)
- **Dual Interface Support**: Shared validation logic with interface-specific presentation

The system balances flexibility (allowing customization) with convention (providing sensible defaults) to support both standard e-commerce workflows and custom business requirements.

---

# Page: Grid System

# Grid System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Sylius/Behat/Behaviour/Toggles.php](src/Sylius/Behat/Behaviour/Toggles.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingPaymentsContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingPaymentsContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingShipmentsContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingShipmentsContext.php)
- [src/Sylius/Behat/Page/Admin/ExchangeRate/IndexPage.php](src/Sylius/Behat/Page/Admin/ExchangeRate/IndexPage.php)
- [src/Sylius/Behat/Page/Admin/ExchangeRate/IndexPageInterface.php](src/Sylius/Behat/Page/Admin/ExchangeRate/IndexPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Locale/IndexPage.php](src/Sylius/Behat/Page/Admin/Locale/IndexPage.php)
- [src/Sylius/Behat/Page/Admin/Locale/IndexPageInterface.php](src/Sylius/Behat/Page/Admin/Locale/IndexPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Payment/IndexPage.php](src/Sylius/Behat/Page/Admin/Payment/IndexPage.php)
- [src/Sylius/Behat/Page/Admin/Payment/IndexPageInterface.php](src/Sylius/Behat/Page/Admin/Payment/IndexPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Shipment/IndexPage.php](src/Sylius/Behat/Page/Admin/Shipment/IndexPage.php)
- [src/Sylius/Behat/Page/Admin/Shipment/IndexPageInterface.php](src/Sylius/Behat/Page/Admin/Shipment/IndexPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Shipment/ShowPage.php](src/Sylius/Behat/Page/Admin/Shipment/ShowPage.php)
- [src/Sylius/Behat/Page/Admin/Shipment/ShowPageInterface.php](src/Sylius/Behat/Page/Admin/Shipment/ShowPageInterface.php)
- [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php](src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php)
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml](src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/grids/exchange_rate.yml](src/Sylius/Bundle/AdminBundle/Resources/config/grids/exchange_rate.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/grids/payment.yml](src/Sylius/Bundle/AdminBundle/Resources/config/grids/payment.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/grids/shipment.yml](src/Sylius/Bundle/AdminBundle/Resources/config/grids/shipment.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml](src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml](src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/payment.yml](src/Sylius/Bundle/AdminBundle/Resources/config/routing/payment.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/shipment.yml](src/Sylius/Bundle/AdminBundle/Resources/config/routing/shipment.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/OrderItemUnit.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/OrderItemUnit.orm.xml)
- [src/Sylius/Bundle/ShippingBundle/Resources/config/doctrine/model/ShipmentUnit.orm.xml](src/Sylius/Bundle/ShippingBundle/Resources/config/doctrine/model/ShipmentUnit.orm.xml)
- [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml](src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml](src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Component/Shipping/Model/ShipmentUnit.php](src/Sylius/Component/Shipping/Model/ShipmentUnit.php)
- [src/Sylius/Component/Shipping/Model/ShipmentUnitInterface.php](src/Sylius/Component/Shipping/Model/ShipmentUnitInterface.php)

</details>



The Grid System is Sylius's infrastructure component for displaying tabular data with built-in filtering, sorting, pagination, and bulk operations. It provides a declarative YAML-based configuration approach that eliminates the need for repetitive controller and template code when creating data listing pages.

For information about form handling and validation, see [Forms and Validation](#5.4). For details about the admin and shop interfaces that use grids extensively, see [Admin Interface](#5.2) and [Shop Interface](#5.3).

---

## Purpose and Scope

The Grid System serves as the primary mechanism for displaying collections of resources throughout Sylius. It abstracts:

- **Data retrieval** through configurable drivers (primarily Doctrine ORM)
- **Field rendering** with customizable templates per field type
- **Filtering** with various filter types (string, date, boolean, entity, etc.)
- **Sorting** by any field
- **Actions** (create, update, delete, custom operations)
- **Bulk operations** for batch processing
- **Pagination** with configurable page sizes

Both the AdminBundle and ShopBundle rely heavily on the Grid System for resource management interfaces such as product listings, order history, customer management, and inventory views.

Sources: [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:16-50](), [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:19-28]()

---

## Grid System Architecture

```mermaid
graph TB
    subgraph "Presentation Layer"
        AdminUI["AdminBundle UI"]
        ShopUI["ShopBundle UI"]
    end
    
    subgraph "Grid System Core"
        GridConfig["Grid Configuration<br/>(YAML)"]
        GridRegistry["Grid Registry"]
        GridRenderer["Grid Renderer"]
    end
    
    subgraph "Grid Components"
        Driver["Driver<br/>(doctrine/orm)"]
        Fields["Field Types<br/>(twig, datetime, string)"]
        Filters["Filter Types<br/>(string, date, entity)"]
        Actions["Action Types<br/>(create, update, delete)"]
        BulkActions["Bulk Action Types<br/>(delete)"]
    end
    
    subgraph "Templates"
        ActionTemplates["Action Templates<br/>@SyliusAdmin/shared/grid/action/*.twig"]
        FilterTemplates["Filter Templates<br/>@SyliusAdmin/shared/grid/filter/*.twig"]
        FieldTemplates["Field Templates<br/>@SyliusUi/grid/field/*.twig"]
        BulkActionTemplates["Bulk Action Templates<br/>@SyliusAdmin/shared/grid/bulk_action/*.twig"]
    end
    
    subgraph "Data Layer"
        DoctrineORM["Doctrine ORM"]
        QueryBuilder["QueryBuilder"]
        Repository["Repository<br/>(custom methods)"]
    end
    
    AdminUI --> GridConfig
    ShopUI --> GridConfig
    
    GridConfig --> GridRegistry
    GridRegistry --> GridRenderer
    
    GridRenderer --> Driver
    GridRenderer --> Fields
    GridRenderer --> Filters
    GridRenderer --> Actions
    GridRenderer --> BulkActions
    
    Actions --> ActionTemplates
    Filters --> FilterTemplates
    Fields --> FieldTemplates
    BulkActions --> BulkActionTemplates
    
    Driver --> Repository
    Repository --> QueryBuilder
    QueryBuilder --> DoctrineORM
```

**Diagram: Grid System Component Architecture**

The Grid System operates as a configuration-driven rendering pipeline. Grid definitions specify the data source (via driver), presentation (via fields), filtering capabilities, and available actions. The GridRenderer orchestrates template rendering using the configured templates for each component type.

Sources: [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:16-50](), [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml:1-69]()

---

## Grid Configuration Structure

Grid definitions follow a hierarchical YAML structure under the `sylius_grid.grids` key. Each grid has a unique identifier and consists of several key sections:

| Section | Purpose | Required |
|---------|---------|----------|
| `driver` | Specifies the data source and query configuration | Yes |
| `sorting` | Defines default sorting behavior | No |
| `fields` | Configures which entity properties to display and how | Yes |
| `filters` | Defines available filtering options | No |
| `actions` | Specifies operations available on items and the grid | No |

### Grid Definition Example

The Shop bundle's account order grid demonstrates a complete grid configuration:

[src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml:1-69]()

```yaml
sylius_grid:
    grids:
        sylius_shop_account_order:
            driver:
                name: doctrine/orm
                options:
                    class: "%sylius.model.order.class%"
                    repository:
                        method: createByCustomerAndChannelIdQueryBuilder
                        arguments:
                            - "expr:service('sylius.context.customer').getCustomer().getId()"
                            - "expr:service('sylius.context.channel').getChannel().getId()"
            sorting:
                checkoutCompletedAt: desc
            fields:
                number:
                    type: twig
                    label: sylius.ui.number
                    sortable: ~
                    options:
                        template: "@SyliusShop/account/order/grid/field/number.html.twig"
                checkoutCompletedAt:
                    type: datetime
                    label: sylius.ui.date
                    sortable: ~
                    options:
                        format: m/d/Y
                total:
                    type: twig
                    label: sylius.ui.total
                    path: .
                    sortable: total
                    options:
                        template: "@SyliusShop/account/order/grid/field/total.html.twig"
            actions:
                item:
                    show:
                        type: shop_show
                        label: sylius.ui.show
                    pay:
                        type: shop_pay
                        label: sylius.ui.pay
```

Sources: [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml:1-69]()

---

## Driver Configuration

The driver section specifies how data is retrieved. Sylius primarily uses the `doctrine/orm` driver which queries entities via Doctrine repositories.

### Driver Structure

```yaml
driver:
    name: doctrine/orm
    options:
        class: "%sylius.model.order.class%"  # Entity class to query
        repository:
            method: createByCustomerAndChannelIdQueryBuilder  # Custom repository method
            arguments:
                - "expr:service('sylius.context.customer').getCustomer().getId()"
                - "expr:service('sylius.context.channel').getChannel().getId()"
```

**Key elements:**

- `name`: Driver type identifier (typically `doctrine/orm`)
- `class`: Fully qualified entity class or parameter reference
- `repository.method`: Repository method that returns a QueryBuilder
- `repository.arguments`: Arguments passed to the method, supporting Symfony expression language (`expr:`)

The taxon grid demonstrates a simpler driver configuration using a standard repository method:

[src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml:4-9]()

```yaml
driver:
    name: doctrine/orm
    options:
        class: "%sylius.model.taxon.class%"
        repository:
            method: createListQueryBuilder
```

Sources: [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml:7-15](), [src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml:4-9]()

---

## Field Types and Rendering

Fields define which entity properties are displayed and how they are rendered. Each field has a `type` that determines its rendering behavior.

### Common Field Types

| Type | Purpose | Example Use Case |
|------|---------|------------------|
| `string` | Plain text rendering | Product codes, customer names |
| `datetime` | Date/time formatting | Order dates, creation timestamps |
| `twig` | Custom Twig template rendering | Complex data structures, formatted values |
| `money` | Currency formatting | Prices, totals |
| `boolean` | True/false indicators | Enabled status, tracking flags |

### Field Configuration Options

```yaml
fields:
    number:
        type: twig
        label: sylius.ui.number           # Translation key for column header
        sortable: ~                        # Enable sorting on this field
        options:
            template: "@SyliusShop/account/order/grid/field/number.html.twig"
    checkoutCompletedAt:
        type: datetime
        label: sylius.ui.date
        sortable: ~
        options:
            format: m/d/Y                  # Date format string
    total:
        type: twig
        label: sylius.ui.total
        path: .                            # Access entire entity (not specific property)
        sortable: total                    # Sort by 'total' property
        options:
            template: "@SyliusShop/account/order/grid/field/total.html.twig"
```

The `sortable` option can be:
- `~` (null): Sort by the field name
- `false`: Disable sorting
- A string: Sort by a different property name

Sources: [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml:18-42]()

---

## Filter System

Filters allow users to narrow down grid results based on specific criteria. Each filter has a type that determines its UI and query behavior.

### Filter Types Available

The Admin bundle configures templates for these filter types:

[src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:39-50]()

- `boolean`: True/false selection
- `date`: Date range picker
- `entities`: Multiple entity selection
- `entity`: Single entity selection
- `exists`: Check if related entity exists
- `money`: Monetary value range
- `resource_autocomplete`: Autocomplete entity search
- `select`: Dropdown selection
- `string`: Text input with operators
- `ux_autocomplete`: Symfony UX autocomplete component
- `ux_translatable_autocomplete`: Translatable autocomplete

### Filter Configuration Example

[src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml:10-18]()

```yaml
filters:
    code:
        type: string
        options:
            fields: [code]
    name:
        type: string
        options:
            fields: [translation.name]  # Filter on related entity property
```

String filters support multiple operators:
- Contains
- Not contains
- Equal
- Not equal
- Starts with
- Ends with
- Empty
- Not empty

Sources: [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:39-50](), [src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml:10-18](), [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:168-620]()

---

## Actions System

Actions define operations that can be performed on grid items or the entire grid. Actions are organized into two categories:

### Action Categories

```mermaid
graph LR
    Actions["Grid Actions"]
    
    ItemActions["Item Actions<br/>(Per-row operations)"]
    MainActions["Main Actions<br/>(Grid-level operations)"]
    
    Actions --> ItemActions
    Actions --> MainActions
    
    ItemActions --> Show["show<br/>(View details)"]
    ItemActions --> Update["update<br/>(Edit item)"]
    ItemActions --> Delete["delete<br/>(Remove item)"]
    ItemActions --> Custom["Custom Actions<br/>(Domain-specific)"]
    
    MainActions --> Create["create<br/>(Add new item)"]
    MainActions --> BulkDelete["Bulk Delete<br/>(Delete multiple)"]
    
    Show --> ShowTemplate["@SyliusAdmin/shared/grid/action/show.html.twig"]
    Update --> UpdateTemplate["@SyliusAdmin/shared/grid/action/update.html.twig"]
    Delete --> DeleteTemplate["@SyliusAdmin/shared/grid/action/delete.html.twig"]
    Create --> CreateTemplate["@SyliusAdmin/shared/grid/action/create.html.twig"]
```

**Diagram: Action Types and Templates**

### Action Template Configuration

The Admin bundle configures action templates for various action types:

[src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:18-36]()

```yaml
sylius_grid:
    templates:
        action:
            apply_transition: '@SyliusAdmin/shared/grid/action/apply_transition.html.twig'
            archive: '@SyliusAdmin/shared/grid/action/archive.html.twig'
            create: '@SyliusAdmin/shared/grid/action/create.html.twig'
            default: '@SyliusAdmin/shared/grid/action/default.html.twig'
            delete: '@SyliusAdmin/shared/grid/action/delete.html.twig'
            links: '@SyliusAdmin/shared/grid/action/links.html.twig'
            list: '@SyliusAdmin/shared/grid/action/list.html.twig'
            show: '@SyliusAdmin/shared/grid/action/show.html.twig'
            update: '@SyliusAdmin/shared/grid/action/update.html.twig'
            # Resource specific actions
            create_payment_method: "@SyliusAdmin/payment_method/grid/action/create.html.twig"
            create_product_attribute: "@SyliusAdmin/product_attribute/grid/action/create.html.twig"
            delete_catalog_promotion: "@SyliusAdmin/catalog_promotion/grid/action/delete.html.twig"
            generate_variants: "@SyliusAdmin/product/grid/action/generate_variants.html.twig"
            ship_with_tracking_code: '@SyliusAdmin/shipment/grid/action/ship_with_tracking_code.html.twig'
            update_product_taxon_positions: "@SyliusAdmin/product_taxon/grid/action/update_positions.html.twig"
            update_product_variant_positions: "@SyliusAdmin/product_variant/grid/action/update_positions.html.twig"
            price_history: "@SyliusAdmin/product_variant/grid/action/price_history.html.twig"
```

### Custom Action Example

Resource-specific custom actions can be defined with specialized templates. For instance, the `ship_with_tracking_code` action for shipments:

[src/Sylius/Bundle/AdminBundle/Resources/config/grids/shipment.yml:81-83]()

```yaml
            actions:
                item:
                    ship:
                        type: ship_with_tracking_code
```

This action type is defined in [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:33]() and uses the template `@SyliusAdmin/shipment/grid/action/ship_with_tracking_code.html.twig`. This template likely includes a form for entering a tracking code before shipping.

Actions can access the current resource item via the `resource` variable to build dynamic routes with entity-specific parameters.

Sources: [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:18-36](), [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml:51-68](), [src/Sylius/Bundle/AdminBundle/Resources/config/grids/shipment.yml:81-83]()

---

## Bulk Actions

Bulk actions operate on multiple selected grid items simultaneously. They are typically rendered as buttons that appear when items are selected via checkboxes.

### Bulk Action Configuration

[src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:37-38]()

```yaml
sylius_grid:
    templates:
        bulk_action:
            delete: '@SyliusAdmin/shared/grid/bulk_action/delete.html.twig'
```

Bulk actions require:
1. Checkbox selection in the grid template
2. JavaScript to handle selection state
3. Confirmation dialogs for destructive operations
4. Backend handler to process multiple resource IDs

Translation keys for bulk action UI elements:

[src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:112-139]()

- `sylius.ui.bulk_actions`: Bulk actions header
- `sylius.ui.check_all`: Select all items checkbox
- `sylius.ui.delete_products`: Bulk delete action label
- `sylius.ui.are_your_sure_you_want_to_perform_this_action`: Confirmation message

Sources: [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:37-38](), [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:112-139]()

---

## Grid Integration with Bundles

```mermaid
graph TB
    subgraph "AdminBundle"
        AdminConfig["config.yml<br/>sylius_grid templates"]
        AdminGrids["grids/*.yml<br/>Grid definitions"]
        AdminRoutes["routing/*.yml<br/>Resource routes"]
        AdminMenu["MainMenuBuilder<br/>Navigation links"]
    end
    
    subgraph "ShopBundle"
        ShopConfig["config.yml<br/>sylius_grid templates"]
        ShopGrids["grids/*.yml<br/>Grid definitions"]
        ShopRoutes["routing/*.yml<br/>Resource routes"]
    end
    
    subgraph "Grid Rendering Flow"
        Controller["Resource Controller"]
        GridFactory["Grid Factory"]
        GridView["Grid View"]
        Template["Twig Template"]
    end
    
    AdminConfig --> GridFactory
    ShopConfig --> GridFactory
    
    AdminGrids --> GridFactory
    ShopGrids --> GridFactory
    
    AdminRoutes --> Controller
    ShopRoutes --> Controller
    
    Controller --> GridFactory
    GridFactory --> GridView
    GridView --> Template
    
    AdminMenu -.links to.-> AdminRoutes
    
    Template -.renders.-> GridTable["HTML Table with<br/>filters, sorting, pagination"]
```

**Diagram: Grid Integration Flow**

### AdminBundle Integration

The AdminBundle uses grids extensively for all resource management interfaces. Grid routes are defined using the resource routing system:

[src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml:1-122]()

Key routing patterns:
- `sylius_admin_product_index`: Product listing grid
- `sylius_admin_order_index`: Order listing grid
- `sylius_admin_customer_index`: Customer listing grid
- `sylius_admin_inventory_index`: Inventory grid

The main menu links to these grid routes:

[src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:79-92]()

```php
$catalog
    ->addChild('products', ['route' => 'sylius_admin_product_index', 'extras' => ['routes' => [
        ['route' => 'sylius_admin_product_create'],
        ['route' => 'sylius_admin_product_update'],
        ['route' => 'sylius_admin_product_show'],
        ['route' => 'sylius_admin_product_variant_index'],
        // ...
    ]]])
    ->setLabel('sylius.menu.admin.main.catalog.products')
    ->setLabelAttribute('icon', 'tabler:cube')
;
```

### ShopBundle Integration

The ShopBundle uses grids for customer account features, particularly order history:

[src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:9-10]()

```yaml
imports:
    - { resource: "@SyliusShopBundle/Resources/config/grids/account/order.yml" }
    - { resource: "@SyliusShopBundle/Resources/config/grids/product.yml" }
```

Shop grids use specialized action types with different templates than Admin grids:

[src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:21-26]()

```yaml
sylius_grid:
    templates:
        action:
            shop_delete: "@SyliusShop/grid/action/delete.html.twig"
            shop_list: "@SyliusShop/grid/action/list.html.twig"
            shop_pay: "@SyliusShop/account/order/grid/action/pay.html.twig"
            shop_show: "@SyliusShop/grid/action/show.html.twig"
            shop_update: "@SyliusShop/grid/action/update.html.twig"
```

Sources: [src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml:1-122](), [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:79-92](), [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:9-28]()

---

## Sorting and Pagination

### Default Sorting

Default sorting is configured in the grid definition's `sorting` section:

[src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml:16-17]()

```yaml
sorting:
    checkoutCompletedAt: desc  # Sort by checkout completion date, descending
```

Multiple sort criteria can be specified with priority order.

### Field-Level Sorting Control

Individual fields can enable or disable sorting:

```yaml
fields:
    number:
        type: twig
        label: sylius.ui.number
        sortable: ~              # Enable sorting by 'number' field
    total:
        type: twig
        label: sylius.ui.total
        path: .
        sortable: total          # Sort by 'total' property (not 'path')
```

### Pagination UI Elements

Translation keys for pagination controls:

[src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:447-588]()

- `sylius.ui.jump_to_page`: Jump to page input
- `sylius.ui.next`: Next page button
- `sylius.ui.previous`: Previous page button
- `sylius.ui.pagination.number_of_results`: "Showing %from% to %to% of %total% entries"

Sources: [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml:16-42](), [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:447-588]()

---

## Template Customization

Grid templates follow a hierarchical override system. Bundle-level templates can be overridden at the application level or via Twig namespaces.

### Template Override Hierarchy

```mermaid
graph TB
    Default["Default Grid Templates<br/>(SyliusGridBundle)"]
    BundleLevel["Bundle-Level Overrides<br/>(AdminBundle/ShopBundle)"]
    AppLevel["Application-Level Overrides<br/>(templates/)"]
    
    Default --> BundleLevel
    BundleLevel --> AppLevel
    
    BundleLevel --> AdminTemplates["Admin Templates<br/>@SyliusAdmin/shared/grid/"]
    BundleLevel --> ShopTemplates["Shop Templates<br/>@SyliusShop/grid/"]
    
    AppLevel --> CustomAction["templates/bundles/SyliusAdminBundle/<br/>shared/grid/action/custom.html.twig"]
    AppLevel --> CustomFilter["templates/bundles/SyliusAdminBundle/<br/>shared/grid/filter/custom.html.twig"]
    AppLevel --> CustomField["templates/bundles/SyliusUiBundle/<br/>grid/field/custom.html.twig"]
```

**Diagram: Template Override Hierarchy**

### Admin Template Paths

[src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:18-50]()

| Component | Template Location |
|-----------|------------------|
| Actions | `@SyliusAdmin/shared/grid/action/` |
| Bulk Actions | `@SyliusAdmin/shared/grid/bulk_action/` |
| Filters | `@SyliusAdmin/shared/grid/filter/` |
| Fields | `@SyliusUi/grid/field/` |

### Shop Template Paths

[src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:21-28]()

| Component | Template Location |
|-----------|------------------|
| Actions | `@SyliusShop/grid/action/` |
| Filters | `@SyliusShop/grid/filter/` |

### Custom Template Registration

To register a custom template for a grid component type:

```yaml
sylius_grid:
    templates:
        action:
            my_custom_action: '@App/grid/action/my_custom.html.twig'
        filter:
            my_custom_filter: '@App/grid/filter/my_custom.html.twig'
```

Then reference it in grid definitions:

```yaml
actions:
    item:
        custom:
            type: my_custom_action
            label: My Custom Action
```

Sources: [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:18-50](), [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml:19-28]()

---

## Testing Grid Implementations

Grid functionality is tested through Behat contexts that interact with grid interfaces in both UI and API modes.

### UI Grid Testing

The Admin locale management grid demonstrates typical grid testing patterns:

[src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php:37-83]()

```php
/**
 * @Given I am browsing locales
 */
public function iAmBrowsingLocales(): void
{
    $this->indexPage->open();
}

/**
 * @When I filter by code containing :phrase
 */
public function iFilterByCodeContaining(string $phrase): void
{
    $this->indexPage->filterByCode($phrase);
    $this->indexPage->filter();
}
```

The `IndexPage` (e.g., [src/Sylius/Behat/Page/Admin/Shipment/IndexPage.php](), [src/Sylius/Behat/Page/Admin/Payment/IndexPage.php](), [src/Sylius/Behat/Page/Admin/Locale/IndexPage.php]()) implements grid-specific interactions:

[src/Sylius/Behat/Page/Admin/Locale/IndexPage.php:20-23]()

```php
public function filterByCode(string $code): void
{
    $this->getElement('code_filter')->setValue($code);
}
```

For example, the `ManagingShipmentsContext` uses `IndexPageInterface` to interact with the shipment grid:

[src/Sylius/Behat/Context/Ui/Admin/ManagingShipmentsContext.php:39-43]()

```php
final class ManagingShipmentsContext implements Context
{
    public function __construct(
        private IndexPageInterface $indexPage,
        // ...
    ) {
    }

    #[When('I browse shipments')]
    public function iBrowseShipments(): void
    {
        $this->indexPage->open();
    }
    // ...
    #[When('I choose :shipmentState as a shipment state')]
    public function iChooseShipmentState(string $shipmentState): void
    {
        $this->indexPage->chooseStateToFilter($shipmentState);
    }
    // ...
}
```

The `IndexPage` for shipments ([src/Sylius/Behat/Page/Admin/Shipment/IndexPage.php]()) implements methods like `chooseStateToFilter` and `shipShipmentOfOrderWithTrackingCode` to interact with the grid's filters and actions.

[src/Sylius/Behat/Page/Admin/Shipment/IndexPage.php:38-40]()

```php
    public function chooseStateToFilter(string $shipmentState): void
    {
        $this->getElement('filter_state')->selectOption($shipmentState);
    }
```

### Grid Filter Elements

Page objects define CSS selectors for grid filter inputs:

[src/Sylius/Behat/Page/Admin/Locale/IndexPage.php:25-30]()

```php
protected function getDefinedElements(): array
{
    return array_merge(parent::getDefinedElements(), [
        'code_filter' => '#criteria_code_value',
    ]);
}
```

Filter input IDs follow the pattern: `#criteria_{filter_name}_value`

Sources: [src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php:37-83](), [src/Sylius/Behat/Page/Admin/Locale/IndexPage.php:20-30](), [src/Sylius/Behat/Context/Ui/Admin/ManagingShipmentsContext.php:39-43](), [src/Sylius/Behat/Page/Admin/Shipment/IndexPage.php:38-40](), [src/Sylius/Behat/Page/Admin/Shipment/IndexPage.php:100-104]()

---

## Common Grid Patterns

### Pattern: Customer-Scoped Data

Grids often need to show data filtered by the current customer or channel context. This is achieved through repository method arguments with Symfony expression language:

```yaml
driver:
    name: doctrine/orm
    options:
        class: "%sylius.model.order.class%"
        repository:
            method: createByCustomerAndChannelIdQueryBuilder
            arguments:
                - "expr:service('sylius.context.customer').getCustomer().getId()"
                - "expr:service('sylius.context.channel').getChannel().getId()"
```

This pattern ensures the grid automatically filters results based on the authenticated customer and selected channel.

### Pattern: Translatable Fields

For entities with translations, filter on the translation relationship:

```yaml
filters:
    name:
        type: string
        options:
            fields: [translation.name]
```

### Pattern: Custom Field Templates

When field data requires complex rendering logic:

```yaml
fields:
    shippingAddress:
        type: twig
        label: sylius.ui.ship_to
        options:
            template: "@SyliusShop/account/order/grid/field/address.html.twig"
```

The template receives the current resource as `data`:

```twig
{{ data.shippingAddress.street }}<br/>
{{ data.shippingAddress.city }}, {{ data.shippingAddress.postcode }}
```

### Pattern: Conditional Action Visibility

Actions can include conditions to show/hide based on resource state. For example, the `ship` action for a shipment is only available if the shipment is in a `ready` state. This logic is typically handled within the action's Twig template or by the underlying state machine.

[src/Sylius/Bundle/AdminBundle/Resources/config/grids/shipment.yml:81-83]()

```yaml
actions:
    item:
        ship:
            type: ship_with_tracking_code
```

The `ship_with_tracking_code` action type is configured to use a specific template [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:33](). This template would contain the conditional logic to display the "Ship" button only when appropriate. The `sylius_admin_shipment_ship` route [src/Sylius/Bundle/AdminBundle/Resources/config/routing/shipment.yml:11-26]() is configured with a state machine transition, ensuring the action is only possible if the shipment can transition to a "shipped" state.

Sources: [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml:7-68](), [src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml:10-18](), [src/Sylius/Bundle/AdminBundle/Resources/config/grids/shipment.yml:81-83](), [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:33](), [src/Sylius/Bundle/AdminBundle/Resources/config/routing/shipment.yml:11-26]()

---

## Summary

The Grid System provides a declarative, template-driven approach to data listing throughout Sylius:

**Key Components:**
- **YAML Configuration**: Grid definitions in `grids/*.yml` files
- **Driver System**: Primarily Doctrine ORM with custom repository methods
- **Field Types**: String, datetime, twig, money, boolean
- **Filter Types**: String, date, entity, boolean, autocomplete
- **Action System**: Item and main actions with custom templates
- **Bulk Operations**: Multi-select actions with confirmation flows
- **Template Override**: Hierarchical template resolution system

**Integration Points:**
- AdminBundle: Resource management interfaces
- ShopBundle: Customer account features (order history, address book)
- ResourceBundle: CRUD operations via routing system
- Translation System: Label and UI text localization

**Best Practices:**
- Use expression language for dynamic repository arguments
- Leverage custom Twig templates for complex field rendering
- Define resource-specific action templates for domain operations
- Filter translatable fields via `translation.propertyName`
- Test grid interactions via Behat page objects and contexts

Sources: All sections above

---

# Page: Internationalization and Localization

# Internationalization and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Sylius/Behat/Context/Api/Shop/ProductReviewContext.php](src/Sylius/Behat/Context/Api/Shop/ProductReviewContext.php)
- [src/Sylius/Bundle/AddressingBundle/Resources/translations/validators.de.yml](src/Sylius/Bundle/AddressingBundle/Resources/translations/validators.de.yml)
- [src/Sylius/Bundle/AddressingBundle/Resources/translations/validators.fr.yml](src/Sylius/Bundle/AddressingBundle/Resources/translations/validators.fr.yml)
- [src/Sylius/Bundle/AddressingBundle/Resources/translations/validators.he.yml](src/Sylius/Bundle/AddressingBundle/Resources/translations/validators.he.yml)
- [src/Sylius/Bundle/AddressingBundle/Twig/CountryNameExtension.php](src/Sylius/Bundle/AddressingBundle/Twig/CountryNameExtension.php)
- [src/Sylius/Bundle/AddressingBundle/Twig/ProvinceNamingExtension.php](src/Sylius/Bundle/AddressingBundle/Twig/ProvinceNamingExtension.php)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/flashes.de.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/flashes.de.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.be.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.be.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.cs.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.cs.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.de.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.de.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.fr.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.fr.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.hr.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.hr.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.hu.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.hu.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.it.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.it.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.ja.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.ja.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.lt.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.lt.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.nl.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.nl.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.no.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.no.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.pt.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.pt.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.ro.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.ro.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.sk.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.sk.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.sv.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.sv.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.uk.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.uk.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.zh_CN.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.zh_CN.yml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/validation/AddProductReview.xml](src/Sylius/Bundle/ApiBundle/Resources/config/validation/AddProductReview.xml)
- [src/Sylius/Bundle/CoreBundle/Provider/ChannelBasedProductTranslationProvider.php](src/Sylius/Bundle/CoreBundle/Provider/ChannelBasedProductTranslationProvider.php)
- [src/Sylius/Bundle/CoreBundle/Provider/ChannelBasedProductTranslationProviderInterface.php](src/Sylius/Bundle/CoreBundle/Provider/ChannelBasedProductTranslationProviderInterface.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius.yml](src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius.yml)
- [src/Sylius/Bundle/CoreBundle/Resources/translations/messages.de.yml](src/Sylius/Bundle/CoreBundle/Resources/translations/messages.de.yml)
- [src/Sylius/Bundle/CoreBundle/Resources/translations/messages.fr.yml](src/Sylius/Bundle/CoreBundle/Resources/translations/messages.fr.yml)
- [src/Sylius/Bundle/CoreBundle/Resources/translations/validators.de.yml](src/Sylius/Bundle/CoreBundle/Resources/translations/validators.de.yml)
- [src/Sylius/Bundle/CoreBundle/Resources/translations/validators.de_CH.yml](src/Sylius/Bundle/CoreBundle/Resources/translations/validators.de_CH.yml)
- [src/Sylius/Bundle/CoreBundle/Resources/translations/validators.fr.yml](src/Sylius/Bundle/CoreBundle/Resources/translations/validators.fr.yml)
- [src/Sylius/Bundle/CoreBundle/Twig/CheckoutStepsExtension.php](src/Sylius/Bundle/CoreBundle/Twig/CheckoutStepsExtension.php)
- [src/Sylius/Bundle/CoreBundle/Twig/PriceExtension.php](src/Sylius/Bundle/CoreBundle/Twig/PriceExtension.php)
- [src/Sylius/Bundle/CoreBundle/Twig/ProductTranslationExtension.php](src/Sylius/Bundle/CoreBundle/Twig/ProductTranslationExtension.php)
- [src/Sylius/Bundle/CoreBundle/Twig/VariantResolverExtension.php](src/Sylius/Bundle/CoreBundle/Twig/VariantResolverExtension.php)
- [src/Sylius/Bundle/CurrencyBundle/DependencyInjection/SyliusCurrencyExtension.php](src/Sylius/Bundle/CurrencyBundle/DependencyInjection/SyliusCurrencyExtension.php)
- [src/Sylius/Bundle/CurrencyBundle/Form/Type/CurrencyChoiceType.php](src/Sylius/Bundle/CurrencyBundle/Form/Type/CurrencyChoiceType.php)
- [src/Sylius/Bundle/CurrencyBundle/Resources/config/services.php](src/Sylius/Bundle/CurrencyBundle/Resources/config/services.php)
- [src/Sylius/Bundle/CurrencyBundle/Resources/config/services/form.php](src/Sylius/Bundle/CurrencyBundle/Resources/config/services/form.php)
- [src/Sylius/Bundle/CurrencyBundle/Resources/config/services/integrations/doctrine/orm.php](src/Sylius/Bundle/CurrencyBundle/Resources/config/services/integrations/doctrine/orm.php)
- [src/Sylius/Bundle/CurrencyBundle/SyliusCurrencyBundle.php](src/Sylius/Bundle/CurrencyBundle/SyliusCurrencyBundle.php)
- [src/Sylius/Bundle/CurrencyBundle/Twig/CurrencyExtension.php](src/Sylius/Bundle/CurrencyBundle/Twig/CurrencyExtension.php)
- [src/Sylius/Bundle/CustomerBundle/Resources/translations/validators.de.yml](src/Sylius/Bundle/CustomerBundle/Resources/translations/validators.de.yml)
- [src/Sylius/Bundle/InventoryBundle/Twig/InventoryExtension.php](src/Sylius/Bundle/InventoryBundle/Twig/InventoryExtension.php)
- [src/Sylius/Bundle/LocaleBundle/Resources/translations/validators.fr.yml](src/Sylius/Bundle/LocaleBundle/Resources/translations/validators.fr.yml)
- [src/Sylius/Bundle/LocaleBundle/SyliusLocaleBundle.php](src/Sylius/Bundle/LocaleBundle/SyliusLocaleBundle.php)
- [src/Sylius/Bundle/LocaleBundle/Twig/LocaleExtension.php](src/Sylius/Bundle/LocaleBundle/Twig/LocaleExtension.php)
- [src/Sylius/Bundle/OrderBundle/Twig/AggregateAdjustmentsExtension.php](src/Sylius/Bundle/OrderBundle/Twig/AggregateAdjustmentsExtension.php)
- [src/Sylius/Bundle/PaymentBundle/Resources/translations/messages.de.yml](src/Sylius/Bundle/PaymentBundle/Resources/translations/messages.de.yml)
- [src/Sylius/Bundle/PaymentBundle/Resources/translations/messages.de_CH.yml](src/Sylius/Bundle/PaymentBundle/Resources/translations/messages.de_CH.yml)
- [src/Sylius/Bundle/PaymentBundle/Resources/translations/validators.de.yml](src/Sylius/Bundle/PaymentBundle/Resources/translations/validators.de.yml)
- [src/Sylius/Bundle/PaymentBundle/Resources/translations/validators.de_CH.yml](src/Sylius/Bundle/PaymentBundle/Resources/translations/validators.de_CH.yml)
- [src/Sylius/Bundle/PaymentBundle/Resources/translations/validators.fr.yml](src/Sylius/Bundle/PaymentBundle/Resources/translations/validators.fr.yml)
- [src/Sylius/Bundle/PayumBundle/Resources/translations/validators.fr.yml](src/Sylius/Bundle/PayumBundle/Resources/translations/validators.fr.yml)
- [src/Sylius/Bundle/ProductBundle/EventListener/SelectProductAttributeChoiceRemoveListener.php](src/Sylius/Bundle/ProductBundle/EventListener/SelectProductAttributeChoiceRemoveListener.php)
- [src/Sylius/Bundle/ProductBundle/Resources/translations/validators.de.yml](src/Sylius/Bundle/ProductBundle/Resources/translations/validators.de.yml)
- [src/Sylius/Bundle/ProductBundle/Resources/translations/validators.de_CH.yml](src/Sylius/Bundle/ProductBundle/Resources/translations/validators.de_CH.yml)
- [src/Sylius/Bundle/ProductBundle/Resources/translations/validators.fr.yml](src/Sylius/Bundle/ProductBundle/Resources/translations/validators.fr.yml)
- [src/Sylius/Bundle/PromotionBundle/Resources/translations/messages.de.yml](src/Sylius/Bundle/PromotionBundle/Resources/translations/messages.de.yml)
- [src/Sylius/Bundle/PromotionBundle/Resources/translations/messages.fr.yml](src/Sylius/Bundle/PromotionBundle/Resources/translations/messages.fr.yml)
- [src/Sylius/Bundle/PromotionBundle/Resources/translations/messages.it.yml](src/Sylius/Bundle/PromotionBundle/Resources/translations/messages.it.yml)
- [src/Sylius/Bundle/PromotionBundle/Resources/translations/validators.de.yml](src/Sylius/Bundle/PromotionBundle/Resources/translations/validators.de.yml)
- [src/Sylius/Bundle/PromotionBundle/Resources/translations/validators.fr.yml](src/Sylius/Bundle/PromotionBundle/Resources/translations/validators.fr.yml)
- [src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.de.yml](src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.de.yml)
- [src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.fr.yml](src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.fr.yml)
- [src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.it.yml](src/Sylius/Bundle/ShippingBundle/Resources/translations/messages.it.yml)
- [src/Sylius/Bundle/ShippingBundle/Resources/translations/validators.de.yml](src/Sylius/Bundle/ShippingBundle/Resources/translations/validators.de.yml)
- [src/Sylius/Bundle/ShippingBundle/Resources/translations/validators.fr.yml](src/Sylius/Bundle/ShippingBundle/Resources/translations/validators.fr.yml)
- [src/Sylius/Bundle/ShippingBundle/Resources/translations/validators.it.yml](src/Sylius/Bundle/ShippingBundle/Resources/translations/validators.it.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/translations/messages.fr.yml](src/Sylius/Bundle/ShopBundle/Resources/translations/messages.fr.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/translations/messages.it.yml](src/Sylius/Bundle/ShopBundle/Resources/translations/messages.it.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/translations/messages.ro.yml](src/Sylius/Bundle/ShopBundle/Resources/translations/messages.ro.yml)
- [src/Sylius/Bundle/TaxationBundle/Resources/translations/messages.fr.yml](src/Sylius/Bundle/TaxationBundle/Resources/translations/messages.fr.yml)
- [src/Sylius/Bundle/TaxationBundle/Resources/translations/messages.it.yml](src/Sylius/Bundle/TaxationBundle/Resources/translations/messages.it.yml)
- [src/Sylius/Bundle/TaxationBundle/Resources/translations/validators.fr.yml](src/Sylius/Bundle/TaxationBundle/Resources/translations/validators.fr.yml)
- [src/Sylius/Bundle/TaxationBundle/Resources/translations/validators.it.yml](src/Sylius/Bundle/TaxationBundle/Resources/translations/validators.it.yml)
- [src/Sylius/Bundle/TaxonomyBundle/Resources/translations/messages.it.yml](src/Sylius/Bundle/TaxonomyBundle/Resources/translations/messages.it.yml)
- [src/Sylius/Bundle/TaxonomyBundle/Resources/translations/validators.fr.yml](src/Sylius/Bundle/TaxonomyBundle/Resources/translations/validators.fr.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/flashes.de.yml](src/Sylius/Bundle/UiBundle/Resources/translations/flashes.de.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/flashes.it.yml](src/Sylius/Bundle/UiBundle/Resources/translations/flashes.it.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.be.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.be.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.cs.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.cs.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.de.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.de.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.el.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.el.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.es.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.es.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.fr.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.fr.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.it.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.it.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.nl.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.nl.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.pl.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.pl.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.pt_BR.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.pt_BR.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.ru.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.ru.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.sk.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.sk.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.sv.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.sv.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.th.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.th.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.tr.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.tr.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.uk.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.uk.yml)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.zh_CN.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.zh_CN.yml)
- [src/Sylius/Bundle/UiBundle/Twig/PercentageExtension.php](src/Sylius/Bundle/UiBundle/Twig/PercentageExtension.php)

</details>



This document describes Sylius's internationalization (i18n) and localization (l10n) system, which enables multi-language and multi-region support across the platform. It covers locale management, translation infrastructure, channel-specific locale configuration, and runtime locale resolution.

For information about currency handling and pricing in multiple currencies, see [Channel System](). For form validation messages and error localization, see [Forms and Validation]().

## Overview

Sylius implements i18n/l10n through:

- **Locale entities** stored in the database representing available languages/regions
- **Channel-locale associations** where each channel defines available locales and a default locale
- **Translation files** using Symfony's translation system with YAML/XLIFF resources
- **Locale context** resolving the active locale for each request
- **Translatable entities** with locale-specific field values
- **UI components** for locale switching in shop and admin interfaces

The system separates locale configuration (which locales exist) from locale availability (which locales are active per channel), enabling different channels to support different language sets.

## Locale Entity and Data Model

### Locale Structure

The locale entity represents an available language/region combination using ISO 639-1 and ISO 3166-1 codes (e.g., `en_US`, `fr_FR`, `de_DE`).

```mermaid
erDiagram
    LOCALE {
        string code PK
    }
    
    CHANNEL {
        string code PK
        string defaultLocale FK
    }
    
    CHANNEL_LOCALES {
        int channel_id FK
        int locale_id FK
    }
    
    TRANSLATABLE_ENTITY {
        int id PK
    }
    
    ENTITY_TRANSLATION {
        int id PK
        int translatable_id FK
        string locale FK
        string field_value
    }
    
    LOCALE ||--o{ CHANNEL_LOCALES : "available in"
    CHANNEL ||--o{ CHANNEL_LOCALES : "supports"
    CHANNEL ||--o| LOCALE : "default locale"
    LOCALE ||--o{ ENTITY_TRANSLATION : "translates to"
    TRANSLATABLE_ENTITY ||--o{ ENTITY_TRANSLATION : "has translations"
```

Sources: []

### Locale Repository and Factory

Locales are managed through the standard resource pattern:

| Service | Interface | Purpose |
|---------|-----------|---------|
| `sylius.repository.locale` | `RepositoryInterface<LocaleInterface>` | CRUD operations for locales |
| `sylius.factory.locale` | `FactoryInterface<LocaleInterface>` | Creates new locale instances |
| `sylius.locale_converter` | `LocaleConverterInterface` | Converts locale names to codes |

The `LocaleConverterInterface` provides bidirectional conversion between human-readable names (e.g., "English (United States)") and locale codes (e.g., "en_US").
The `LocaleExtension` Twig extension uses `LocaleConverterInterface` to convert locale codes to names for display in the UI [src/Sylius/Bundle/LocaleBundle/Twig/LocaleExtension.php:38-44]().

Sources: [src/Sylius/Bundle/LocaleBundle/Twig/LocaleExtension.php:25-26]()

## Channel-Locale Configuration

### Channel Locale Association

Each channel defines:
- **Available locales**: Set of locales enabled for the channel
- **Default locale**: Primary locale used when no preference is specified

```mermaid
graph TB
    Channel["Channel<br/>(e.g., 'WEB')"]
    DefaultLocale["Default Locale<br/>en_US"]
    AvailableLocales["Available Locales"]
    
    Locale1["en_US<br/>(English)"]
    Locale2["fr_FR<br/>(French)"]
    Locale3["de_DE<br/>(German)"]
    
    Channel -->|"defaultLocale"| DefaultLocale
    Channel -->|"locales collection"| AvailableLocales
    
    AvailableLocales --> Locale1
    AvailableLocales --> Locale2
    AvailableLocales --> Locale3
    
    DefaultLocale -.->|"must be in"| Locale1
```

Sources: []

### Configuration Workflow

Setting up channel locales:

```mermaid
sequenceDiagram
    participant Setup as Setup Context
    participant LocRepo as Locale Repository
    participant Channel
    participant ChannelMgr as Channel Manager
    
    Setup->>LocRepo: findOneBy(['code' => 'en_US'])
    alt Locale exists
        LocRepo-->>Setup: LocaleInterface
    else Locale not found
        Setup->>LocRepo: createNew()
        Setup->>LocRepo: add(locale)
        LocRepo-->>Setup: LocaleInterface
    end
    
    Setup->>Channel: addLocale(locale)
    Setup->>Channel: setDefaultLocale(locale)
    Setup->>ChannelMgr: flush()
```

Sources: []

## Translation System

### Translation File Organization

Sylius uses Symfony's translation component with YAML files organized by bundle and domain:

```
src/Sylius/Bundle/UiBundle/Resources/translations/
└── messages.en.yml          # UI translations for English

src/Sylius/Bundle/AdminBundle/Resources/translations/
└── messages.en.yml          # Admin-specific English translations

src/Sylius/Bundle/ShopBundle/Resources/translations/
└── messages.en.yml          # Shop-specific English translations
```

Sources: [src/Sylius/Bundle/UiBundle/Resources/translations/messages.de.yml:1-3](), [src/Sylius/Bundle/UiBundle/Resources/translations/messages.pl.yml:1-3](), [src/Sylius/Bundle/UiBundle/Resources/translations/messages.fr.yml:1-3](), [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.fr.yml:1-3](), [src/Sylius/Bundle/UiBundle/Resources/translations/messages.ru.yml:1-3](), [src/Sylius/Bundle/CoreBundle/Resources/translations/messages.fr.yml:1-3](), [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.de.yml:1-3](), [src/Sylius/Bundle/UiBundle/Resources/translations/messages.es.yml:1-3]()

### Translation Key Structure

Translation keys follow a hierarchical namespace pattern:

```yaml
# messages.en.yml
sylius:
    ui:
        locale: 'Locale'
        locales: 'Locales'
        add_new_locale: 'Add new locale'
        default_locale: 'Default locale'
    menu:
        admin:
            main:
                configuration:
                    locales: Locales
```

Sources: [src/Sylius/Bundle/UiBundle/Resources/translations/messages.de.yml:51](), [src/Sylius/Bundle/UiBundle/Resources/translations/messages.de.yml:54](), [src/Sylius/Bundle/UiBundle/Resources/translations/messages.de.yml:129](), [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.de.yml:44]()

### Translation Domains

| Domain | Purpose | Example Keys |
|--------|---------|--------------|
| `messages` | General UI text | `sylius.ui.locale`, `sylius.ui.language` |
| `validators` | Validation error messages | Entity constraint violations |
| `flashes` | Success/error notifications | Action completion messages |

Sources: [src/Sylius/Bundle/UiBundle/Resources/translations/messages.de.yml:4-15](), [src/Sylius/Bundle/CoreBundle/Resources/translations/validators.fr.yml:4-120]()

### Translatable Entities

Entities with locale-specific content implement a translation pattern:

```mermaid
graph LR
    Product["Product"]
    ProductTranslation["ProductTranslation"]
    
    Product -->|"translations[]"| ProductTranslation
    ProductTranslation -->|"locale"| LocaleCode["locale: 'en_US'"]
    ProductTranslation -->|"fields"| Fields["name<br/>description<br/>slug"]
```

Common translatable entities:
- Product (name, description, slug)
- Taxon (name, description, slug)
- ProductAttribute (name)
- ShippingMethod (name, description)
- PaymentMethod (name, description)

Sources: []

## Locale Resolution and Context

### Locale Resolution Flow

```mermaid
sequenceDiagram
    participant Request
    participant Router as Symfony Router
    participant LocaleContext as Locale Context
    participant Channel as Channel Context
    participant Storage as Session Storage
    
    Request->>Router: GET /en_US/products
    Router->>Router: Extract _locale from URL
    
    alt Locale in URL
        Router->>LocaleContext: Set locale from URL
    else No locale in URL
        Router->>Storage: Get locale from session
        alt Session has locale
            Storage-->>LocaleContext: Return stored locale
        else No session locale
            LocaleContext->>Channel: getDefaultLocale()
            Channel-->>LocaleContext: Default locale
        end
    end
    
    LocaleContext->>LocaleContext: Validate locale in channel
    LocaleContext-->>Request: Set request locale
```

Sources: []

### Locale Switching

Users can switch locales through UI components in the shop interface:

```mermaid
graph TB
    HomePage["Home Page"]
    LocaleSwitcher["Locale Switcher<br/>Component"]
    
    User["User Action"]
    Session["Session Storage"]
    Redirect["Page Reload<br/>with new locale"]
    
    User -->|"clicks locale"| LocaleSwitcher
    LocaleSwitcher -->|"switchLocale(code)"| HomePage
    HomePage -->|"store in session"| Session
    HomePage -->|"redirect"| Redirect
    Redirect -->|"URL with _locale"| NewPage["/{locale}/..."]
```

Sources: []

## Admin Locale Management

### Admin Menu Configuration

Locale management is accessible through the admin configuration menu:

```yaml
# MainMenuBuilder.php configuration
configuration:
  - locales:
      route: sylius_admin_locale_index
      label: sylius.menu.admin.main.configuration.locales
      icon: tabler:bubble-text
```

Sources: [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.fr.yml:39]()

### Admin Locale Operations

```mermaid
graph TB
    subgraph "Admin Operations"
        Index["Locale Index<br/>sylius_admin_locale_index"]
        Create["Create Locale<br/>sylius_admin_locale_create"]
        Update["Update Locale<br/>sylius_admin_locale_update"]
    end
    
    subgraph "Validation Rules"
        UniqueCode["Locale code must be unique"]
        ValidCode["Must be valid ISO code"]
        ChannelCheck["Cannot delete if used by channel"]
        TranslationCheck["Cannot delete if has translations"]
    end
    
    Index --> Create
    Index --> Update
    
    Create --> UniqueCode
    Create --> ValidCode
    
    Update -.delete.-> ChannelCheck
    Update -.delete.-> TranslationCheck
```

Sources: [src/Sylius/Bundle/CoreBundle/Resources/translations/validators.fr.yml:118-120]()

### Locale Creation Workflow

The admin interface provides a dropdown of available locales (from `Intl` library):

```mermaid
sequenceDiagram
    participant Admin as Admin User
    participant CreatePage as Locale Create Page
    participant FormElement as Locale Form Element
    participant IntlLib as Intl Library
    participant Repository as Locale Repository
    
    Admin->>CreatePage: Navigate to create locale
    CreatePage->>IntlLib: getAvailableLocales()
    IntlLib-->>CreatePage: List of locale codes
    CreatePage->>FormElement: Populate dropdown
    
    Admin->>FormElement: Select locale
    FormElement->>CreatePage: Submit form
    CreatePage->>Repository: Check if exists
    
    alt Already exists
        CreatePage-->>Admin: Error: Locale exists
    else Does not exist
        CreatePage->>Repository: add(locale)
        Repository-->>Admin: Success notification
    end
```

Sources: []

### Locale Deletion Constraints

Locales cannot be deleted if:
- Used as default locale by any channel
- Associated with any channel's available locales
- Referenced by entity translations

Sources: [src/Sylius/Bundle/CoreBundle/Resources/translations/validators.fr.yml:118-120]()

## Shop Locale Switching

### Shop Locale Context

The shop provides locale switching functionality through the `HomePageInterface`:

| Method | Purpose |
|--------|---------|
| `switchLocale(string $code)` | Changes active locale |
| `getActiveLocale()` | Returns current locale display name |
| `getAvailableLocales()` | Returns list of available locale names |

Sources: []

### Locale Storage

Current locale preference is stored in:
- **Session storage**: For UI/Shop requests
- **SharedStorage**: For Behat test context
- **URL parameter**: `_locale` parameter in routes

```mermaid
graph LR
    Request["HTTP Request"]
    
    subgraph "Locale Sources (Priority Order)"
        URLParam["URL _locale parameter"]
        SessionLocale["Session locale"]
        ChannelDefault["Channel default locale"]
    end
    
    Request --> URLParam
    URLParam -.not present.-> SessionLocale
    SessionLocale -.not set.-> ChannelDefault
```

Sources: []

## API Locale Endpoints

### Shop API Locale Resources

The API provides locale discovery endpoints:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v2/shop/locales` | GET | List available locales for current channel |
| `/api/v2/shop/locales/{code}` | GET | Get specific locale details |

Sources: []

### API Locale Response Structure

```json
{
  "code": "en_US",
  "name": "English (United States)"
}
```

Sources: []

### API Locale Switching

API clients set the locale by:
1. Including `_locale` query parameter in requests
2. Storing locale preference in shared storage for subsequent requests
3. Creating orders automatically use the current locale context

```mermaid
sequenceDiagram
    participant Client as API Client
    participant API as API Endpoint
    participant LocaleContext as Locale Context
    participant OrderFactory as Order Factory
    
    Client->>API: POST /orders?_locale=fr_FR
    API->>LocaleContext: setCurrentLocale('fr_FR')
    LocaleContext->>OrderFactory: createOrder()
    OrderFactory->>OrderFactory: Set localeCode='fr_FR'
    OrderFactory-->>Client: Order with locale
```

Sources: []

## Testing Locale Functionality

### Test Suite Organization

Locale testing is organized into dedicated suites:

```yaml
# api_locales suite
api_locales:
    contexts:
        - sylius.behat.context.transform.locale
        - sylius.behat.context.setup.locale
        - sylius.behat.context.api.shop.locale
    filters:
        tags: "@locales&&@api"
```

Sources: []

### Locale Test Contexts

| Context | Purpose | Key Methods |
|---------|---------|-------------|
| `Setup\LocaleContext` | Create test locales | `theStoreHasLocale()`, `thatChannelAllowsToShopUsingLocales()` |
| `Transform\LocaleContext` | Convert locale names to codes | `castToLocaleCode()`, `getLocaleByName()` |
| `Ui\Shop\LocaleContext` | Test shop locale switching | `iSwitchTheLocaleToTheLocale()`, `iShouldShopUsingTheLocale()` |
| `Api\Shop\LocaleContext` | Test API locale operations | `iGetAvailableLocales()`, `iShouldBeAbleToShopUsingTheLocale()` |

Sources: []

### Example Test Scenarios

Typical Behat scenarios for locale testing:

```gherkin
# Setup phase
Given the store has locale "en_US"
And the store is available in "fr_FR"
And that channel allows to shop using "en_US" and "fr_FR" locales
And it uses the "en_US" locale by default

# Shop UI testing
When I switch to the "fr_FR" locale
Then I should shop using the "French (France)" locale

# API testing
When I get available locales
Then I should have 2 locales
And the "English (United States)" locale with code "en_US" should be available
```

Sources: [src/Sylius/Behat/Context/Api/Shop/ProductReviewContext.php:105-109]()

## Configuration Files

### Core Locale Configuration

Locale-related configuration is imported through the core bundle:

```yaml
# CoreBundle/Resources/config/app/sylius.yml
imports:
    - { resource: "@SyliusCoreBundle/Resources/config/app/sylius/sylius_locale.yml" }
```

Sources: [src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius.yml:5]()

### Admin Bundle Configuration

Admin-specific locale configuration includes routing and grid definitions:

```yaml
# AdminBundle routing
sylius_admin_locale:
    resource: "@SyliusAdminBundle/Resources/config/routing/locale.yml"
```

Sources: []

## Integration Points

### Currency vs. Locale

While related, currency and locale are configured separately:

- **Locale**: Determines language and regional formats (date, number formatting)
- **Currency**: Determines pricing and monetary amounts
- **Channel**: Associates both locale and currency configurations

A channel might have:
- Default locale: `en_US`
- Base currency: `EUR`
- Available locales: `en_US`, `de_DE`, `fr_FR`
- Available currencies: `EUR`, `USD`, `GBP`

Sources: [src/Sylius/Bundle/CoreBundle/Resources/translations/messages.fr.yml:98-99]()

### Translation Loading Priority

Symfony's translation system loads translations in order:
1. Bundle-specific translations (e.g., `ShopBundle/Resources/translations`)
2. App-level translations override bundle translations
3. Database translations (if configured)

This allows customization without modifying bundle files.

Sources: [src/Sylius/Bundle/UiBundle/Resources/translations/messages.de.yml:1-3](), [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.de.yml:1-3]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/admin/order/managing_orders/assigning_customer_ip_address_to_placed_order.feature](features/admin/order/managing_orders/assigning_customer_ip_address_to_placed_order.feature)
- [features/admin/user/managing_users/changing_shop_user_password.feature](features/admin/user/managing_users/changing_shop_user_password.feature)
- [src/Sylius/Behat/Client/ApiClientInterface.php](src/Sylius/Behat/Client/ApiClientInterface.php)
- [src/Sylius/Behat/Client/ApiPlatformClient.php](src/Sylius/Behat/Client/ApiPlatformClient.php)
- [src/Sylius/Behat/Client/Request.php](src/Sylius/Behat/Client/Request.php)
- [src/Sylius/Behat/Client/RequestInterface.php](src/Sylius/Behat/Client/RequestInterface.php)
- [src/Sylius/Behat/Client/ResponseChecker.php](src/Sylius/Behat/Client/ResponseChecker.php)
- [src/Sylius/Behat/Client/ResponseCheckerInterface.php](src/Sylius/Behat/Client/ResponseCheckerInterface.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingCurrenciesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingCurrenciesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingCustomerGroupsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingCustomerGroupsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingExchangeRatesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingExchangeRatesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingPaymentsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingPaymentsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductImagesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductImagesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductOptionsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductOptionsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductReviewsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductReviewsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShipmentsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShipmentsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShippingCategoriesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShippingCategoriesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShippingMethodsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShippingMethodsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingTaxCategoriesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingTaxCategoriesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingTaxonImagesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingTaxonImagesContext.php)
- [src/Sylius/Behat/Context/Setup/AdminSecurityContext.php](src/Sylius/Behat/Context/Setup/AdminSecurityContext.php)
- [src/Sylius/Behat/Context/Setup/ShopSecurityContext.php](src/Sylius/Behat/Context/Setup/ShopSecurityContext.php)
- [src/Sylius/Behat/Resources/config/services.xml](src/Sylius/Behat/Resources/config/services.xml)
- [src/Sylius/Behat/Service/ApiSecurityService.php](src/Sylius/Behat/Service/ApiSecurityService.php)
- [src/Sylius/Behat/Service/SecurityService.php](src/Sylius/Behat/Service/SecurityService.php)
- [src/Sylius/Behat/Service/SecurityServiceInterface.php](src/Sylius/Behat/Service/SecurityServiceInterface.php)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/Taxon.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/Taxon.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/TaxonTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/TaxonTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/resources/admin/Customer.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/resources/admin/Customer.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Taxon.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Taxon.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonImage.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonImage.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Customer/PersistProcessor.php](src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Customer/PersistProcessor.php)
- [src/Sylius/Bundle/PromotionBundle/Criteria/CriteriaInterface.php](src/Sylius/Bundle/PromotionBundle/Criteria/CriteriaInterface.php)
- [src/Sylius/Bundle/PromotionBundle/Criteria/DateRange.php](src/Sylius/Bundle/PromotionBundle/Criteria/DateRange.php)
- [src/Sylius/Bundle/PromotionBundle/Criteria/Enabled.php](src/Sylius/Bundle/PromotionBundle/Criteria/Enabled.php)
- [src/Sylius/Bundle/PromotionBundle/Doctrine/ORM/CatalogPromotionRepository.php](src/Sylius/Bundle/PromotionBundle/Doctrine/ORM/CatalogPromotionRepository.php)
- [src/Sylius/Bundle/PromotionBundle/Provider/EligibleCatalogPromotionsProvider.php](src/Sylius/Bundle/PromotionBundle/Provider/EligibleCatalogPromotionsProvider.php)
- [src/Sylius/Bundle/PromotionBundle/Provider/EligibleCatalogPromotionsProviderInterface.php](src/Sylius/Bundle/PromotionBundle/Provider/EligibleCatalogPromotionsProviderInterface.php)
- [src/Sylius/Component/Promotion/Repository/CatalogPromotionRepositoryInterface.php](src/Sylius/Component/Promotion/Repository/CatalogPromotionRepositoryInterface.php)
- [tests/Api/Admin/TaxonImagesTest.php](tests/Api/Admin/TaxonImagesTest.php)
- [tests/Api/Admin/TaxonsTest.php](tests/Api/Admin/TaxonsTest.php)
- [tests/Api/DataFixtures/ORM/taxonomy.yaml](tests/Api/DataFixtures/ORM/taxonomy.yaml)
- [tests/Api/Responses/admin/taxon/post_taxon_response.json](tests/Api/Responses/admin/taxon/post_taxon_response.json)
- [tests/Api/Responses/admin/taxon/put_taxon_response.json](tests/Api/Responses/admin/taxon/put_taxon_response.json)

</details>



This document provides a comprehensive overview of the testing infrastructure used in Sylius. The testing framework is built around behavior-driven development (BDD) principles using Behat and includes specialized components for API, UI, and domain testing.

## Testing Architecture Overview

The Sylius testing framework follows a layered architecture that enables comprehensive coverage of different application aspects, from API endpoints to UI interactions. It's primarily built around Behat with custom extensions and abstractions to simplify test authoring. For details, see [Behat Testing Architecture](#6.1).

### High-Level Testing Architecture

```mermaid
graph TD
    subgraph "Test Suites"
        UI["UI Tests"]
        API["API Tests"]
        CLI["CLI Tests"]
        DOMAIN["Domain Tests"]
        HYBRID["Hybrid Tests"]
    end
    
    subgraph "Testing Infrastructure"
        BEHAT["Behat Framework"]
        CONTEXTS["Context Classes"]
        TRANSFORMERS["Data Transformers"]
        SETUP["Setup Helpers"]
    end
    
    subgraph "UI Testing Components"
        PAGES["Page Objects"]
        ELEMENTS["UI Elements"]
        MINK["Mink Session"]
    end
    
    subgraph "API Testing Components"
        CLIENTS["API Clients"]
        REQUESTS["Request Objects"]
        CHECKERS["Response Checkers"]
    end
    
    subgraph "Shared Services"
        STORAGE["Shared Storage"]
        SECURITY["Security Service"]
    end
    
    UI --> BEHAT
    API --> BEHAT
    CLI --> BEHAT
    DOMAIN --> BEHAT
    HYBRID --> BEHAT
    
    BEHAT --> CONTEXTS
    CONTEXTS --> TRANSFORMERS
    CONTEXTS --> SETUP
    
    UI --> PAGES
    PAGES --> ELEMENTS
    PAGES --> MINK
    
    API --> CLIENTS
    CLIENTS --> REQUESTS
    CLIENTS --> CHECKERS
    
    CONTEXTS --> STORAGE
    CONTEXTS --> SECURITY
```

Sources:
- [src/Sylius/Behat/Resources/config/suites.yml]()
- [src/Sylius/Behat/Resources/config/suites/api.yml]()
- [src/Sylius/Behat/Resources/config/suites/ui.yml]()

## BDD Testing with Behat

Sylius uses Behat as its primary testing framework, employing a behavior-driven development approach. Tests are written in Gherkin syntax and implemented using context classes that provide step definitions. For details, see [Test Context System](#6.2).

### Context Organization

```mermaid
graph TD
    subgraph "Context Types"
        direction LR
        
        API_CTX["API Contexts"]
        UI_CTX["UI Contexts"]
        SETUP_CTX["Setup Contexts"]
        TRANSFORM_CTX["Transform Contexts"]
        HOOK_CTX["Hook Contexts"]
    end
    
    subgraph "API Contexts"
        SHOP_API["Shop API Contexts"]
        ADMIN_API["Admin API Contexts"]
    end
    
    subgraph "UI Contexts"
        SHOP_UI["Shop UI Contexts"]
        ADMIN_UI["Admin UI Contexts"]
    end
    
    subgraph "Shared Infrastructure"
        STORAGE["SharedStorage"]
        CLIENT["ApiClientInterface"]
        CHECKER["ResponseCheckerInterface"]
    end
    
    API_CTX --> SHOP_API
    API_CTX --> ADMIN_API
    
    UI_CTX --> SHOP_UI
    UI_CTX --> ADMIN_UI
    
    SHOP_API --> CLIENT
    ADMIN_API --> CLIENT
    CLIENT --> CHECKER
    
    SHOP_API --> STORAGE
    ADMIN_API --> STORAGE
    SHOP_UI --> STORAGE
    ADMIN_UI --> STORAGE
    SETUP_CTX --> STORAGE
```

Sources:
- [src/Sylius/Behat/Resources/config/services/contexts/api.xml]()
- [src/Sylius/Behat/Resources/config/services/contexts/api/admin.xml]()
- [src/Sylius/Behat/Resources/config/services/contexts/api/shop.xml]()
- [src/Sylius/Behat/Resources/config/services/contexts/ui.xml]()

## API Testing Infrastructure

The API testing infrastructure in Sylius provides a comprehensive way to test both Admin API and Shop API endpoints using a custom client abstraction built on top of Symfony's HTTP client. For details, see [API Testing Infrastructure](#6.3).

### API Testing Components

```mermaid
classDiagram
    class ApiClientInterface {
        +index(resource, queryParameters): Response
        +show(resource, id): Response
        +create(): Response
        +update(): Response
        +delete(resource, id): Response
        +applyTransition(resource, id, transition): Response
        +buildCreateRequest(url): self
        +buildUpdateRequest(uri, id): self
        +addRequestData(key, value): self
        +filter(): Response
        +getLastResponse(): Response
    }
    
    class ApiPlatformClient {
        -client: AbstractBrowser
        -sharedStorage: SharedStorageInterface
        -requestFactory: RequestFactoryInterface
        -authorizationHeader: string
        -section: string
        -request: RequestInterface
        -lastResponse: Response
        +request(RequestInterface): Response
    }
    
    class RequestInterface {
        +url(): string
        +method(): string
        +headers(): array
        +content(): string
        +getContent(): array
        +parameters(): array
        +files(): array
        +authorize(token, headerName): void
    }
    
    class Request {
        -url: string
        -method: string
        -parameters: array
        -headers: array
        -content: array
        -files: array
    }
    
    class ResponseCheckerInterface {
        +getCollection(response): array
        +getValue(response, key)
        +hasValue(response, key, value): bool
        +isCreationSuccessful(response): bool
        +isUpdateSuccessful(response): bool
        +isDeletionSuccessful(response): bool
        +hasViolations(response): bool
        +getError(response): string
    }
    
    ApiClientInterface <|.. ApiPlatformClient
    RequestInterface <|.. Request
    ApiPlatformClient --> RequestInterface
    ApiPlatformClient --> ResponseCheckerInterface
```

Sources:
- [src/Sylius/Behat/Client/ApiClientInterface.php:19-113]()
- [src/Sylius/Behat/Client/ApiPlatformClient.php:22-34]()
- [src/Sylius/Behat/Client/RequestInterface.php:16-59]()
- [src/Sylius/Behat/Client/Request.php:16-25]()
- [src/Sylius/Behat/Client/ResponseCheckerInterface.php:20-105]()
- [src/Sylius/Behat/Client/ResponseChecker.php:21-28]()

### API Testing Workflow

The API testing flow follows a request-response pattern that allows for testing API endpoints:

1. Create an API client for the relevant section (admin or shop) using `Sylius\Behat\Client\ApiPlatformClient` [src/Sylius/Behat/Client/ApiPlatformClient.php:29-34]().
2. Build a request with the necessary data using methods like `buildCreateRequest()` or `buildUpdateRequest()` [src/Sylius/Behat/Client/ApiPlatformClient.php:157-201]().
3. Send the request to the appropriate endpoint using `create()`, `update()`, or `index()` [src/Sylius/Behat/Client/ApiPlatformClient.php:38-80]().
4. Validate the response using the `Sylius\Behat\Client\ResponseCheckerInterface` [src/Sylius/Behat/Client/ResponseCheckerInterface:20-105]().

Example API context classes implement business-specific test steps such as "When I add a product to cart" or "Then I should see my order history". For example, `Sylius\Behat\Context\Api\Admin\ManagingProductsContext` [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:44-55]() uses the API client to manage products.

Sources:
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php]()
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:44-55]()
- [src/Sylius/Behat/Context/Api/Admin/ManagingOrdersContext.php]()
- [src/Sylius/Behat/Resources/config/services/api.xml]()

## UI Testing Infrastructure

The UI testing infrastructure is built around the Page Object pattern and uses Mink for browser interaction. It provides abstractions for pages and page elements to help write maintainable UI tests. For details, see [UI Testing with Page Objects](#6.4).

### UI Testing Components

```mermaid
classDiagram
    class PageInterface {
        +open(array parameters): void
        +tryToOpen(array parameters): bool
        +verify(array urlParameters): bool
        +getElement(string name, array parameters): NodeElement
        +hasElement(string name, array parameters): bool
        +getRouteName(): string
    }
    
    class Page {
        #getUrl(array parameters): string
        #getDefinedElements(): array
    }
    
    class ShopPageInterface {
        +getRouteName(): string
    }
    
    class ElementInterface {
        +getElement(string name): NodeElement
        +hasElement(string name): bool
        +getDefinedElements(): array
    }
    
    class SummaryPageInterface {
        +getGrandTotal(): string
        +getIncludedTaxTotal(): string
        +getItemsTotal(): string
        +removeProduct(string productName): void
        +changeQuantity(string productName, string quantity): void
        +hasItemNamed(string name): bool
        +clearCart(): void
    }
    
    class SummaryPage {
        -getDefinedElements(): array
        +countOrderItems(): int
        +checkout(): void
        +waitForRedirect(int timeout): void
    }
    
    PageInterface <|-- Page
    PageInterface <|.. ShopPageInterface
    ShopPageInterface <|.. SummaryPageInterface
    SummaryPageInterface <|.. SummaryPage
    ElementInterface <|-- Element
```

Sources:
- [src/Sylius/Behat/Page/Shop/Cart/SummaryPageInterface.php]()
- [src/Sylius/Behat/Page/Shop/Cart/SummaryPage.php]()
- [src/Sylius/Behat/Resources/config/services/elements/admin.xml]()

### UI Testing Workflow

The UI testing flow typically follows these steps:

1. Open a specific page using the page object (e.g., `Sylius\Behat\Page\Shop\Cart\SummaryPage::open()`).
2. Interact with page elements (filling forms, clicking buttons).
3. Assert the expected state of the page.
4. Navigate to the next page in the workflow.

UI context classes provide step definitions that use page objects to implement business-specific test steps.

Sources:
- [src/Sylius/Behat/Context/Ui/Shop/CartContext.php]()
- [src/Sylius/Behat/Resources/config/suites/ui/checkout/checkout.yml]()

## Test Suite Organization

Sylius organizes test suites by functionality and testing approach. There are separate suites for UI testing, API testing, domain testing, and hybrid approaches. For details, see [Behat Testing Architecture](#6.1).

### Test Suite Structure

| Suite Type | Purpose | Example Suites |
|------------|---------|----------------|
| UI Suites | Test the application through the browser interface | `ui_checkout`, `ui_managing_orders` |
| API Suites | Test the REST API endpoints | `api_checkout`, `api_managing_orders` |
| CLI Suites | Test console commands | `cli_installer`, `cli_managing_resources` |
| Domain Suites | Test business logic directly | `domain_cart`, `domain_promotion` |
| Hybrid Suites | Combine multiple testing approaches | `hybrid_addressing`, `hybrid_user` |

Sources:
- [src/Sylius/Behat/Resources/config/suites.yml]()
- [src/Sylius/Behat/Resources/config/suites/api/checkout/checkout.yml]()
- [src/Sylius/Behat/Resources/config/suites/ui/checkout/checkout.yml]()
- [src/Sylius/Behat/Resources/config/suites/ui/checkout/paying_for_order.yml]()

## Shared Infrastructure Services

### Shared Storage

The `Sylius\Behat\Service\SharedStorageInterface` service provides a way to share state between different contexts and steps during a test scenario. It acts as a key-value store that persists throughout a scenario's execution. For details, see [Test Data Management](#6.5).

Sources:
- [src/Sylius/Behat/Service/SharedStorageInterface.php]()

### Data Transformers

Transformer contexts convert string representations in Gherkin steps to PHP objects, such as transforming product names to `ProductInterface` instances. For details, see [Test Context System](#6.2).

### Setup Contexts

Setup contexts are used to prepare the application state before test execution, such as creating products, customers, or orders. For details, see [Test Data Management](#6.5).

Sources:
- [src/Sylius/Behat/Context/Setup/CartContext.php]()

## Writing Effective Tests

### API Test Example

A typical API test involves:

1. Setting up test data using setup contexts.
2. Executing API actions using API contexts, for example, `Sylius\Behat\Context\Api\Admin\ManagingProductsContext::iAddIt()` [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:144-148]().
3. Asserting the expected results using `Sylius\Behat\Client\ResponseCheckerInterface`, for example, `Sylius\Behat\Context\Api\Admin\ManagingProductsContext::theProductShouldBeInTheRegistry()` [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:240-249]().

Example feature file structure:

```gherkin
Feature: Adding items to the cart
  In order to select items for purchase
  As a Visitor
  I want to be able to add products to my cart

  Background:
    Given the store has a product "Sylius T-Shirt" priced at "$19.99"
    And the store has a product "Sylius Mug" priced at "$5.99"

  Scenario: Adding a simple product to the cart
    When I add "Sylius T-Shirt" product to the cart
    Then I should be notified that the product has been successfully added
    And I should see "Sylius T-Shirt" with quantity 1 in my cart
    And my cart total should be "$19.99"
```
Sources:
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:144-148]()
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:240-249]()

### UI Test Example

A typical UI test involves:

1. Setting up test data using setup contexts.
2. Navigating through pages using UI contexts.
3. Interacting with UI elements.
4. Asserting the expected page state.

Example UI test structure follows a similar Gherkin format but uses UI-specific step definitions.

## Test Environment Configuration

The testing infrastructure uses a dedicated Docker environment for test execution, ensuring consistent test results across different environments.

Sources:
- [docker-compose.test.yml]()

## Conclusion

The Sylius testing framework provides a comprehensive solution for testing e-commerce functionality at different levels - from UI interactions to API endpoints and domain logic. By leveraging Behat and custom abstractions, it enables readable, maintainable tests that verify business requirements.

For specific information on Behat testing architecture, see [Behat Testing Architecture](#6.1).
For details about the test context system, see [Test Context System](#6.2).
For details about API testing, see [API Testing Infrastructure](#6.3).
For details about UI testing, see [UI Testing with Page Objects](#6.4).
For details about test data management, see [Test Data Management](#6.5).

---

# Page: Behat Testing Architecture

# Behat Testing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/admin/user/managing_users/changing_shop_user_password.feature](features/admin/user/managing_users/changing_shop_user_password.feature)
- [src/Sylius/Behat/Client/ApiClientInterface.php](src/Sylius/Behat/Client/ApiClientInterface.php)
- [src/Sylius/Behat/Client/ApiPlatformClient.php](src/Sylius/Behat/Client/ApiPlatformClient.php)
- [src/Sylius/Behat/Client/Request.php](src/Sylius/Behat/Client/Request.php)
- [src/Sylius/Behat/Client/RequestInterface.php](src/Sylius/Behat/Client/RequestInterface.php)
- [src/Sylius/Behat/Client/ResponseChecker.php](src/Sylius/Behat/Client/ResponseChecker.php)
- [src/Sylius/Behat/Client/ResponseCheckerInterface.php](src/Sylius/Behat/Client/ResponseCheckerInterface.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingCurrenciesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingCurrenciesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingCustomerGroupsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingCustomerGroupsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingExchangeRatesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingExchangeRatesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingPaymentsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingPaymentsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductImagesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductImagesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductOptionsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductOptionsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductReviewsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductReviewsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShipmentsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShipmentsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShippingCategoriesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShippingCategoriesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShippingMethodsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShippingMethodsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingTaxCategoriesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingTaxCategoriesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingTaxonImagesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingTaxonImagesContext.php)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/Taxon.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/Taxon.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/TaxonTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/TaxonTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/resources/admin/Customer.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/resources/admin/Customer.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Taxon.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Taxon.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonImage.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonImage.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Customer/PersistProcessor.php](src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Customer/PersistProcessor.php)
- [src/Sylius/Bundle/AttributeBundle/Resources/views/Types/default.html.twig](src/Sylius/Bundle/AttributeBundle/Resources/views/Types/default.html.twig)
- [tests/Api/Admin/TaxonImagesTest.php](tests/Api/Admin/TaxonImagesTest.php)
- [tests/Api/Admin/TaxonsTest.php](tests/Api/Admin/TaxonsTest.php)
- [tests/Api/DataFixtures/ORM/taxonomy.yaml](tests/Api/DataFixtures/ORM/taxonomy.yaml)
- [tests/Api/Responses/admin/taxon/post_taxon_response.json](tests/Api/Responses/admin/taxon/post_taxon_response.json)
- [tests/Api/Responses/admin/taxon/put_taxon_response.json](tests/Api/Responses/admin/taxon/put_taxon_response.json)

</details>



This page documents the behavior-driven development (BDD) testing architecture used in Sylius. It explains how Behat tests are organized, the core concepts, and how different components interact to enable comprehensive functional testing across UI, API, and Domain layers.

## Overview

Sylius uses the Behat testing framework to implement behavior-driven tests that verify system functionality from the user's perspective. Tests are written in Gherkin and executed through PHP implementation classes called contexts. The architecture is designed to support multiple "interfaces" (UI vs API) for the same business logic.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Feature["Feature File (.feature)"]
        Scenario["Scenario"]
        Step["Step (Given/When/Then)"]
    end
    
    subgraph "Code Entity Space"
        Context["Context Class (e.g. ManagingProductsContext)"]
        Page["Page Object (e.g. CreateSimpleProductPage)"]
        Client["API Client (ApiPlatformClient)"]
        SharedStorage["SharedStorage"]
    end
    
    Feature --> Scenario
    Scenario --> Step
    Step --> Context
    Context --> |UI Testing| Page
    Context --> |API Testing| Client
    Context -.-> |Data Persistence| SharedStorage
    
    style Feature fill:#f9f9f9,stroke:#333
    style Scenario fill:#f9f9f9,stroke:#333
    style Step fill:#f9f9f9,stroke:#333
    style Context fill:#f9f9f9,stroke:#333
    style Page fill:#f9f9f9,stroke:#333
    style Client fill:#f9f9f9,stroke:#333
    style SharedStorage fill:#f9f9f9,stroke:#333
```

Sources:
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:43-56]()
- [src/Sylius/Behat/Client/ApiPlatformClient.php:22-36]()
- [src/Sylius/Behat/Service/SharedStorageInterface.php:14-19]()

## Suite Organization

Sylius organizes tests into distinct suites defined in `src/Sylius/Behat/Resources/config/suites.yml`. These suites determine which contexts are loaded and which driver (Symfony, Panther, or Selenium) is used.

*   **API Suites**: Test the system via REST API endpoints using `ApiPlatformClient` [src/Sylius/Behat/Client/ApiPlatformClient.php:22-36]().
*   **UI Suites**: Test the system via the browser (AdminBundle/ShopBundle) using Mink and Page Objects.
*   **Domain Suites**: Test business logic directly through PHP services, bypassing the web layer.
*   **Hybrid Suites**: Combine multiple approaches where necessary.

Sources:
- [src/Sylius/Behat/Resources/config/suites.yml:1-10]()
- [src/Sylius/Behat/Resources/config/suites/api.yml:1-5]()

## Core Components

### 1. API Testing Infrastructure
The API testing stack relies on a specialized client that abstracts HTTP interactions with API Platform.

*   **ApiClientInterface**: Defines the contract for interacting with resources (index, show, create, update, delete) [src/Sylius/Behat/Client/ApiClientInterface.php:19-113]().
*   **ApiPlatformClient**: The primary implementation. It manages `Request` objects, handles JWT authorization headers, and stores the `lastResponse` [src/Sylius/Behat/Client/ApiPlatformClient.php:22-106]().
*   **ResponseChecker**: A utility service used by contexts to assert status codes (e.g., `isCreationSuccessful`), count collection items, or verify specific JSON values [src/Sylius/Behat/Client/ResponseChecker.php:21-117]().

### 2. Context Layer
Contexts map Gherkin steps to code. API contexts are typically suffixed with `Context` and located in `src/Sylius/Behat/Context/Api`.

| Context Type | Responsibility | Example Class |
| :--- | :--- | :--- |
| **Setup** | Creating initial data (Fixtures) | `ProductContext` (Setup) |
| **API** | Sending requests & verifying responses | `ManagingProductsContext` (API) [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:43-56]() |
| **UI** | Browser interaction via Page Objects | `ManagingProductsContext` (UI) |

### 3. Shared Storage
Because Behat steps are executed sequentially, data created in a `Given` step (like a Product entity) must be available to a `Then` step. `SharedStorage` acts as a registry for these entities and values during a single scenario execution [src/Sylius/Behat/Service/SharedStorageInterface.php:14-19]().

Sources:
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:69-70]()
- [src/Sylius/Behat/Client/ApiPlatformClient.php:30-30]()

## Data Flow: API Request Example

The following diagram illustrates how a step like `When I specify its code as "MUG_CODE"` flows through the API testing architecture.

```mermaid
sequenceDiagram
    participant Step as Behat Step
    participant Context as ManagingProductsContext
    participant Client as ApiPlatformClient
    participant Factory as RequestFactory
    participant Request as Request Object
    participant Browser as AbstractBrowser (Symfony)

    Step->>Context: iSpecifyItsCodeAs("MUG_CODE")
    Context->>Client: addRequestData("code", "MUG_CODE")
    Client->>Request: updateContent(["code" => "MUG_CODE"])
    
    Note over Step, Context: When I add it
    Context->>Client: create()
    Client->>Factory: build request based on section/resource
    Client->>Browser: request(method, url, content, headers)
    Browser-->>Client: returns Response
    Client-->>Context: returns Response
    Context->>Context: validationTrait->assertResponseCode(...)
```

Sources:
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:100-105]()
- [src/Sylius/Behat/Client/ApiPlatformClient.php:79-82]()
- [src/Sylius/Behat/Client/Request.php:53-61]()
- [src/Sylius/Behat/Client/ApiClientInterface.php:74-74]()

## Bridge: Natural Language to Code Entities

This table maps common Gherkin concepts to their specific implementation classes within the Sylius codebase.

| Gherkin Concept | Code Entity (API) | Code Entity (UI) |
| :--- | :--- | :--- |
| **Resource** | `Resources::PRODUCTS` [src/Sylius/Behat/Context/Api/Resources.php]() | `Product` Entity |
| **Action** | `ApiClientInterface::applyTransition` [src/Sylius/Behat/Client/ApiClientInterface.php:45-45]() | `Element::click()` |
| **Assertion** | `ResponseChecker::hasValue` [src/Sylius/Behat/Client/ResponseChecker.php:119-126]() | `Assert::elementExists()` |
| **Identification** | `IriConverterInterface` [src/Sylius/Behat/Service/Converter/IriConverterInterface.php]() | Repository ID |

Sources:
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:77-77]()
- [src/Sylius/Behat/Client/ResponseChecker.php:21-45]()
- [src/Sylius/Behat/Client/ApiClientInterface.php:19-50]()

## Session and Driver Configuration

Sylius uses different Mink sessions based on the testing requirement:
*   **symfony**: The default session for fast, headless testing. It interacts directly with the Symfony Kernel [src/Sylius/Behat/Client/ApiPlatformClient.php:29-29]().
*   **panther / selenium**: Used for UI tests that require JavaScript execution (e.g., complex checkout interactions).

For API tests, the `ApiPlatformClient` uses a `Symfony\Component\BrowserKit\AbstractBrowser` to simulate requests without leaving the PHP process, ensuring high performance [src/Sylius/Behat/Client/ApiPlatformClient.php:29-29]().

Sources:
- [src/Sylius/Behat/Client/ApiPlatformClient.php:28-36]()
- [src/Sylius/Behat/Resources/config/services/api.xml]()

---

# Page: Test Context System

# Test Context System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/admin/product/managing_products/adding_product.feature](features/admin/product/managing_products/adding_product.feature)
- [features/admin/product/managing_products/editing_product_slug.feature](features/admin/product/managing_products/editing_product_slug.feature)
- [features/admin/product/managing_products/editing_product_slug_in_multiple_locales.feature](features/admin/product/managing_products/editing_product_slug_in_multiple_locales.feature)
- [features/admin/switching_admins_locale.feature](features/admin/switching_admins_locale.feature)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductVariantsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductVariantsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingTaxonsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingTaxonsContext.php)
- [src/Sylius/Behat/Context/Setup/OrderContext.php](src/Sylius/Behat/Context/Setup/OrderContext.php)
- [src/Sylius/Behat/Context/Setup/ProductContext.php](src/Sylius/Behat/Context/Setup/ProductContext.php)
- [src/Sylius/Behat/Context/Setup/PromotionContext.php](src/Sylius/Behat/Context/Setup/PromotionContext.php)
- [src/Sylius/Behat/Context/Setup/UserContext.php](src/Sylius/Behat/Context/Setup/UserContext.php)
- [src/Sylius/Behat/Context/Transform/ChannelContext.php](src/Sylius/Behat/Context/Transform/ChannelContext.php)
- [src/Sylius/Behat/Context/Transform/CountryContext.php](src/Sylius/Behat/Context/Transform/CountryContext.php)
- [src/Sylius/Behat/Context/Transform/CouponContext.php](src/Sylius/Behat/Context/Transform/CouponContext.php)
- [src/Sylius/Behat/Context/Transform/PaymentMethodContext.php](src/Sylius/Behat/Context/Transform/PaymentMethodContext.php)
- [src/Sylius/Behat/Context/Transform/ProductContext.php](src/Sylius/Behat/Context/Transform/ProductContext.php)
- [src/Sylius/Behat/Context/Transform/ProductOptionContext.php](src/Sylius/Behat/Context/Transform/ProductOptionContext.php)
- [src/Sylius/Behat/Context/Transform/ProductOptionValueContext.php](src/Sylius/Behat/Context/Transform/ProductOptionValueContext.php)
- [src/Sylius/Behat/Context/Transform/ProductVariantContext.php](src/Sylius/Behat/Context/Transform/ProductVariantContext.php)
- [src/Sylius/Behat/Context/Transform/PromotionContext.php](src/Sylius/Behat/Context/Transform/PromotionContext.php)
- [src/Sylius/Behat/Context/Transform/ProvinceContext.php](src/Sylius/Behat/Context/Transform/ProvinceContext.php)
- [src/Sylius/Behat/Context/Transform/ShippingMethodContext.php](src/Sylius/Behat/Context/Transform/ShippingMethodContext.php)
- [src/Sylius/Behat/Context/Transform/TaxCategoryContext.php](src/Sylius/Behat/Context/Transform/TaxCategoryContext.php)
- [src/Sylius/Behat/Context/Transform/TaxRateContext.php](src/Sylius/Behat/Context/Transform/TaxRateContext.php)
- [src/Sylius/Behat/Context/Transform/TaxonContext.php](src/Sylius/Behat/Context/Transform/TaxonContext.php)
- [src/Sylius/Behat/Context/Transform/ZoneContext.php](src/Sylius/Behat/Context/Transform/ZoneContext.php)
- [src/Sylius/Behat/Context/Transform/ZoneMemberContext.php](src/Sylius/Behat/Context/Transform/ZoneMemberContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/DashboardContext.php](src/Sylius/Behat/Context/Ui/Admin/DashboardContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/LocaleContext.php](src/Sylius/Behat/Context/Ui/Admin/LocaleContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingOrdersContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingOrdersContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingProductVariantsContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingProductVariantsContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php)
- [src/Sylius/Behat/Page/Admin/DashboardPage.php](src/Sylius/Behat/Page/Admin/DashboardPage.php)
- [src/Sylius/Behat/Page/Admin/DashboardPageInterface.php](src/Sylius/Behat/Page/Admin/DashboardPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Order/ShowPage.php](src/Sylius/Behat/Page/Admin/Order/ShowPage.php)
- [src/Sylius/Behat/Page/Admin/Order/ShowPageInterface.php](src/Sylius/Behat/Page/Admin/Order/ShowPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Product/CreateConfigurableProductPage.php](src/Sylius/Behat/Page/Admin/Product/CreateConfigurableProductPage.php)
- [src/Sylius/Behat/Page/Admin/Product/CreateConfigurableProductPageInterface.php](src/Sylius/Behat/Page/Admin/Product/CreateConfigurableProductPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Product/CreateSimpleProductPage.php](src/Sylius/Behat/Page/Admin/Product/CreateSimpleProductPage.php)
- [src/Sylius/Behat/Page/Admin/Product/CreateSimpleProductPageInterface.php](src/Sylius/Behat/Page/Admin/Product/CreateSimpleProductPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Product/UpdateConfigurableProductPage.php](src/Sylius/Behat/Page/Admin/Product/UpdateConfigurableProductPage.php)
- [src/Sylius/Behat/Page/Admin/Product/UpdateConfigurableProductPageInterface.php](src/Sylius/Behat/Page/Admin/Product/UpdateConfigurableProductPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Product/UpdateSimpleProductPage.php](src/Sylius/Behat/Page/Admin/Product/UpdateSimpleProductPage.php)
- [src/Sylius/Behat/Page/Admin/Product/UpdateSimpleProductPageInterface.php](src/Sylius/Behat/Page/Admin/Product/UpdateSimpleProductPageInterface.php)
- [src/Sylius/Behat/Page/Admin/ProductVariant/CreatePage.php](src/Sylius/Behat/Page/Admin/ProductVariant/CreatePage.php)
- [src/Sylius/Behat/Page/Admin/ProductVariant/CreatePageInterface.php](src/Sylius/Behat/Page/Admin/ProductVariant/CreatePageInterface.php)
- [src/Sylius/Behat/Page/Admin/ProductVariant/UpdatePage.php](src/Sylius/Behat/Page/Admin/ProductVariant/UpdatePage.php)
- [src/Sylius/Behat/Page/Admin/ProductVariant/UpdatePageInterface.php](src/Sylius/Behat/Page/Admin/ProductVariant/UpdatePageInterface.php)
- [src/Sylius/Behat/Resources/fixtures/sylius.svg](src/Sylius/Behat/Resources/fixtures/sylius.svg)
- [src/Sylius/Behat/Service/Helper/AutocompleteHelper.php](src/Sylius/Behat/Service/Helper/AutocompleteHelper.php)
- [src/Sylius/Behat/Service/Helper/AutocompleteHelperInterface.php](src/Sylius/Behat/Service/Helper/AutocompleteHelperInterface.php)
- [src/Sylius/Bundle/AdminBundle/Twig/OrderUnitTaxesExtension.php](src/Sylius/Bundle/AdminBundle/Twig/OrderUnitTaxesExtension.php)
- [src/Sylius/Bundle/ApiBundle/Behat/Extension/SyliusApiBundleExtension.php](src/Sylius/Bundle/ApiBundle/Behat/Extension/SyliusApiBundleExtension.php)
- [src/Sylius/Bundle/ApiBundle/Behat/Tester/ApiScenarioEventDispatchingScenarioTester.php](src/Sylius/Bundle/ApiBundle/Behat/Tester/ApiScenarioEventDispatchingScenarioTester.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/validation/Payment.xml](src/Sylius/Bundle/CoreBundle/Resources/config/validation/Payment.xml)

</details>



## Purpose and Scope

This document explains the Behat context architecture in Sylius's testing framework. Contexts are classes that implement test step definitions (Given/When/Then statements) and are organized into four distinct categories based on their responsibilities: Setup, Transform, UI, and API contexts. Each category serves a specific purpose in the BDD testing workflow.

For information about the overall Behat testing architecture and suite organization, see [Behat Testing Architecture](#6.1). For details about API-specific testing infrastructure, see [API Testing Infrastructure](#6.3). For UI testing patterns with Page Objects, see [UI Testing with Page Objects](#6.4).

## Context Type Architecture

Sylius organizes Behat contexts into four categories, each with distinct responsibilities in the testing lifecycle:

```mermaid
graph TB
    subgraph "Gherkin Features"
        Feature["Feature File<br/>.feature"]
    end
    
    subgraph "Context Types"
        Setup["Setup Contexts<br/>ProductContext<br/>OrderContext<br/>TaxonomyContext"]
        Transform["Transform Contexts<br/>TaxonContext<br/>ProductOptionValueContext"]
        UI["UI Contexts<br/>ManagingProductsContext<br/>ManagingOrdersContext"]
        API["API Contexts<br/>ManagingProductVariantsContext"]
    end
    
    subgraph "Infrastructure"
        SharedStorage["SharedStorage<br/>Inter-step data"]
        Factories["Entity Factories"]
        Repositories["Repositories"]
        PageObjects["Page Objects"]
        ApiClient["API Client"]
    end
    
    subgraph "System Under Test"
        Database[("Test Database")]
        WebApp["Web Application"]
        APIEndpoints["API Endpoints"]
    end
    
    Feature -->|"Given steps"| Setup
    Feature -->|"Transform '@param'"| Transform
    Feature -->|"When/Then UI"| UI
    Feature -->|"When/Then API"| API
    
    Setup --> Factories
    Setup --> Repositories
    Setup --> SharedStorage
    
    Transform --> Repositories
    Transform --> SharedStorage
    
    UI --> PageObjects
    UI --> SharedStorage
    
    API --> ApiClient
    API --> SharedStorage
    
    Factories --> Database
    Repositories --> Database
    PageObjects --> WebApp
    ApiClient --> APIEndpoints
```

**Sources:** [src/Sylius/Behat/Context/Setup/ProductContext.php:14-87](), [src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php:51-77](), [src/Sylius/Behat/Context/Transform/TaxonContext.php:1-58](), [src/Sylius/Behat/Context/Api/Admin/ManagingProductVariantsContext.php:1-46]()

## Setup Contexts

Setup contexts are responsible for creating test data programmatically using `Given` steps. They use entity factories, repositories, and the object manager to populate the database with the state required for test scenarios.

### Core Responsibilities

| Responsibility | Implementation |
|----------------|----------------|
| Entity Creation | Use `FactoryInterface` to create domain entities [src/Sylius/Behat/Context/Setup/ProductContext.php:68-76]() |
| Data Persistence | Use `ProductRepositoryInterface` and `ObjectManager` to persist entities [src/Sylius/Behat/Context/Setup/ProductContext.php:67-77]() |
| State Sharing | Store created entities in `SharedStorageInterface` for later steps [src/Sylius/Behat/Context/Setup/ProductContext.php:66]() |
| Complex Setup | Configure entity relationships and state machine transitions [src/Sylius/Behat/Context/Setup/OrderContext.php:77]() |

### ProductContext Example

The `ProductContext` demonstrates typical setup patterns for creating products with variants, pricing, and relationships:

```mermaid
graph LR
    subgraph "ProductContext Flow"
        GivenStep["Given Step<br/>storeHasAProductPricedAt()"]
        CreateProduct["createProduct()<br/>Factory Pattern"]
        ConfigureVariant["Configure Variant<br/>Pricing, Channels"]
        SaveProduct["saveProduct()<br/>Repository"]
        SharedStorage["SharedStorage<br/>Store 'product'"]
    end
    
    GivenStep --> CreateProduct
    CreateProduct --> ConfigureVariant
    ConfigureVariant --> SaveProduct
    SaveProduct --> SharedStorage
    
    CreateProduct -.uses.-> ProductFactory["ProductFactoryInterface"]
    CreateProduct -.uses.-> VariantFactory["FactoryInterface&lt;ProductVariantInterface&gt;"]
    SaveProduct -.uses.-> ProductRepository["ProductRepositoryInterface"]
    SaveProduct -.uses.-> ObjectManager["ObjectManager"]
```

**Key Given Steps:**

| Step Pattern | Method | Purpose |
|-------------|---------|---------|
| `the store has a product "..." priced at "..."` | `storeHasAProductPricedAt()` | Create simple product with price [src/Sylius/Behat/Context/Setup/ProductContext.php:89-99]() |
| `the store has a product "..." belonging to the "..." taxon` | `storeHasAProductPricedAtBelongingToTheTaxon()` | Create product with taxon association [src/Sylius/Behat/Context/Setup/ProductContext.php:101-111]() |
| `(this product) is originally priced at "..." in "..." channel` | `thisProductHasOriginallyPriceInChannel()` | Configure original price for variants [src/Sylius/Behat/Context/Setup/ProductContext.php:149-160]() |

**Sources:** [src/Sylius/Behat/Context/Setup/ProductContext.php:89-160]()

### OrderContext Example

The `OrderContext` handles complex order creation scenarios including checkout state management:

```mermaid
graph TB
    subgraph "Order Creation Flow"
        CreateOrder["createOrder()<br/>Factory + Customer"]
        AddItems["addProductVariantToOrder()<br/>Order Items"]
        SetAddress["theCustomerAddressedItTo()<br/>Shipping Address"]
        SelectShipping["theCustomerChoseShippingTo()<br/>Shipping Method"]
        SelectPayment["theCustomerChosePayment()<br/>Payment Method"]
        CompleteCheckout["completeCheckout()<br/>State Machine"]
    end
    
    subgraph "State Machine Transitions"
        CartState["STATE: cart"]
        AddressedState["STATE: addressed"]
        ShippingState["STATE: shipping_selected"]
        PaymentState["STATE: payment_selected"]
        CompletedState["STATE: completed"]
    end
    
    CreateOrder --> AddItems
    AddItems --> SetAddress
    SetAddress --> SelectShipping
    SelectShipping --> SelectPayment
    SelectPayment --> CompleteCheckout
    
    SetAddress --> AddressedState
    SelectShipping --> ShippingState
    SelectPayment --> PaymentState
    CompleteCheckout --> CompletedState
```

**Key Given Steps:**

| Step Pattern | Method | Purpose |
|-------------|---------|---------|
| `there is a customer "..." that placed an order` | `thereIsCustomerThatPlacedOrder()` | Create completed order and store in `SharedStorage` [src/Sylius/Behat/Context/Setup/OrderContext.php:91-108]() |
| `there is a customer "..." that placed order with "..." product to "..." address...` | `thereIsACustomerThatPlacedOrderWithProductToBasedBillingAddressWithShippingMethodAndPaymentMethod()` | Comprehensive order setup [src/Sylius/Behat/Context/Setup/OrderContext.php:117-127]() |

**Sources:** [src/Sylius/Behat/Context/Setup/OrderContext.php:56-127]()

## Transform Contexts

Transform contexts convert Gherkin string parameters into domain entities. They use the `#[Transform]` attribute to automatically process step arguments before passing them to context methods.

### Transformation Pattern

```mermaid
graph LR
    subgraph "Gherkin Step"
        StepText["Given ... '\"Category\"' taxon"]
    end
    
    subgraph "Transform Context"
        TransformMethod["#[Transform]<br/>getTaxonByName()"]
        Repository["TaxonRepository<br/>findByName()"]
    end
    
    subgraph "Context Method"
        ActualMethod["Receives TaxonInterface<br/>not string"]
    end
    
    StepText -->|"string: 'Category'"| TransformMethod
    TransformMethod --> Repository
    Repository -->|"TaxonInterface"| ActualMethod
```

### TaxonContext Example

The `TaxonContext` demonstrates string-to-entity transformation:

| Transform Pattern | Method | Return Type |
|------------------|---------|-------------|
| `"([^"]+)" taxon` | `getTaxonByName()` | `TaxonInterface` [src/Sylius/Behat/Context/Transform/TaxonContext.php:29-53]() |
| `taxon with "([^"]+)" code` | `getTaxonByCode()` | `TaxonInterface` [src/Sylius/Behat/Context/Transform/TaxonContext.php:56-62]() |

The transform context queries the repository to find the matching entity and validates that exactly one entity is found using `Webmozart\Assert\Assert`.

**Sources:** [src/Sylius/Behat/Context/Transform/TaxonContext.php:29-62]()

## UI Contexts

UI contexts interact with the browser through Page Objects to test the user interface. They implement `When`/`Then` steps that perform actions and verify outcomes in the web UI.

### UI Context Architecture

```mermaid
graph TB
    subgraph "UI Context Layer"
        ManagingProductsContext["ManagingProductsContext"]
        ManagingOrdersContext["ManagingOrdersContext"]
    end
    
    subgraph "Page Object Layer"
        IndexPage["IndexPageInterface<br/>Product List"]
        CreatePage["CreateSimpleProductPageInterface"]
        UpdatePage["UpdateSimpleProductPageInterface"]
        ShowPage["ShowPageInterface<br/>Order Details"]
    end
    
    subgraph "Form Element Layer"
        AttributesForm["AttributesFormElementInterface"]
        ChannelPricingForm["ChannelPricingsFormElementInterface"]
        TranslationsForm["TranslationsFormElementInterface"]
    end
    
    subgraph "Browser Driver"
        Mink["Mink Session"]
        Driver["Symfony/Chrome/Panther"]
    end
    
    ManagingProductsContext --> IndexPage
    ManagingProductsContext --> CreatePage
    ManagingProductsContext --> UpdatePage
    ManagingOrdersContext --> ShowPage
    
    CreatePage --> AttributesForm
    CreatePage --> ChannelPricingForm
    CreatePage --> TranslationsForm
    
    IndexPage --> Mink
    CreatePage --> Mink
    Mink --> Driver
```

**Sources:** [src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php:55-76](), [src/Sylius/Behat/Page/Admin/Product/UpdateSimpleProductPage.php:25-38]()

### ManagingProductsContext Example

The `ManagingProductsContext` demonstrates typical UI interaction patterns:

| Step Type | Example Step | Method | Page Object Used |
|-----------|-------------|---------|------------------|
| Navigation | `I want to create a new simple product` | `iWantToCreateANewSimpleProduct()` | `CreateSimpleProductPageInterface` [src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php:79-83]() |
| Input | `I specify its code as :code` | `iSpecifyItsCodeAs()` | `resolveCurrentPage()->specifyCode()` [src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php:91-98]() |
| Action | `I add it` | `iAddIt()` | `resolveCurrentPage()->create()` [src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php:126-134]() |
| Form Element | `I name it :name in :localeCode locale` | `iRenameItToInLocale()` | `TranslationsFormElementInterface` [src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php:106-112]() |

**Sources:** [src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php:79-134]()

### Page Object Implementation

Page objects encapsulate browser interaction logic using Mink. For example, `UpdateSimpleProductPage` uses `data-test-*` selectors defined in `getDefinedElements()`:

```php
protected function getDefinedElements(): array
{
    return array_merge(parent::getDefinedElements(), [
        'code' => '[data-test-code]',
        'enabled' => '[data-test-enabled]',
        'tracked' => '[name="sylius_admin_product[variant][tracked]"]',
        'view_in_store' => '[data-test-view-in-store]',
    ]);
}
```

**Sources:** [src/Sylius/Behat/Page/Admin/Product/UpdateSimpleProductPage.php:157-174]()

## API Contexts

API contexts test REST API endpoints by building HTTP requests and validating responses. They use the `ApiClient` to interact with the API Platform-based REST API.

### API Context Architecture

```mermaid
graph TB
    subgraph "API Context"
        ManagingVariantsContext["ManagingProductVariantsContext"]
    end
    
    subgraph "API Client Infrastructure"
        ApiClient["ApiClientInterface<br/>buildCreateRequest()<br/>addRequestData()"]
        ResponseChecker["ResponseCheckerInterface<br/>hasValue()<br/>getError()"]
    end
    
    subgraph "API Platform"
        APIEndpoints["/api/v2/admin/product-variants"]
        Serializers["Normalizers/Denormalizers"]
    end
    
    ManagingVariantsContext --> ApiClient
    ManagingVariantsContext --> ResponseChecker
```

**Sources:** [src/Sylius/Behat/Context/Api/Admin/ManagingProductVariantsContext.php:36-49]()

### ManagingProductVariantsContext Example

The API context demonstrates typical request/response patterns:

**Building Requests:**

| Step Type | Example Step | Method | API Client Method |
|-----------|-------------|---------|-------------------|
| Start Request | `I want to create a new variant of (this product)` | `iWantToCreateANewProductVariant()` | `buildCreateRequest()` [src/Sylius/Behat/Context/Api/Admin/ManagingProductVariantsContext.php:51-55]() |
| Add Data | `I specify its code as :code` | `iSpecifyItsCodeAs()` | `addRequestData('code', $code)` [src/Sylius/Behat/Context/Api/Admin/ManagingProductVariantsContext.php:59-62]() |
| Submit | `I add it` | `iAddIt()` | `create()` [src/Sylius/Behat/Context/Api/Admin/ManagingProductVariantsContext.php:143-146]() |

**Sources:** [src/Sylius/Behat/Context/Api/Admin/ManagingProductVariantsContext.php:51-146]()

## Context Integration and Workflow

The four context types work together in a typical test scenario:

```mermaid
sequenceDiagram
    participant Feature as Feature File
    participant Setup as Setup Context
    participant Transform as Transform Context
    participant UI as UI Context
    participant Storage as SharedStorage
    participant PageObject as Page Object
    
    Feature->>Setup: Given the store has "Category" taxon
    Setup->>Storage: Store created taxon [src/Sylius/Behat/Context/Setup/ProductContext.php:108]()
    
    Feature->>Setup: Given the store has "Product" priced at "$10"
    Setup->>Storage: Store created product [src/Sylius/Behat/Context/Setup/ProductContext.php:98]()
    
    Feature->>Transform: When I want to modify ("Product")
    Transform->>Storage: Retrieve product by name
    Transform-->>UI: Return ProductInterface
    
    Feature->>UI: When I name it "New Name" in "en_US" locale
    UI->>PageObject: specify name in TranslationsForm [src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php:111]()
```

**Key Integration Points:**

1. **Setup → SharedStorage**: Setup contexts store entities for later retrieval [src/Sylius/Behat/Context/Setup/ProductContext.php:66]().
2. **SharedStorage → Transform**: Transform contexts retrieve entities by name/code [src/Sylius/Behat/Context/Transform/TaxonContext.php:42-53]().
3. **UI → PageObjects**: UI contexts delegate browser interaction to specialized Page Object interfaces [src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php:57-65]().

**Sources:** [src/Sylius/Behat/Context/Setup/ProductContext.php:66-108](), [src/Sylius/Behat/Context/Transform/TaxonContext.php:42-53](), [src/Sylius/Behat/Context/Ui/Admin/ManagingProductsContext.php:57-111]()

---

# Page: API Testing Infrastructure

# API Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/admin/user/managing_users/changing_shop_user_password.feature](features/admin/user/managing_users/changing_shop_user_password.feature)
- [src/Sylius/Behat/Client/ApiClientInterface.php](src/Sylius/Behat/Client/ApiClientInterface.php)
- [src/Sylius/Behat/Client/ApiPlatformClient.php](src/Sylius/Behat/Client/ApiPlatformClient.php)
- [src/Sylius/Behat/Client/Request.php](src/Sylius/Behat/Client/Request.php)
- [src/Sylius/Behat/Client/RequestInterface.php](src/Sylius/Behat/Client/RequestInterface.php)
- [src/Sylius/Behat/Client/ResponseChecker.php](src/Sylius/Behat/Client/ResponseChecker.php)
- [src/Sylius/Behat/Client/ResponseCheckerInterface.php](src/Sylius/Behat/Client/ResponseCheckerInterface.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingCurrenciesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingCurrenciesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingCustomerGroupsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingCustomerGroupsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingExchangeRatesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingExchangeRatesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingPaymentsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingPaymentsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductImagesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductImagesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductOptionsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductOptionsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductReviewsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductReviewsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShipmentsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShipmentsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShippingCategoriesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShippingCategoriesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShippingMethodsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShippingMethodsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingTaxCategoriesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingTaxCategoriesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingTaxonImagesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingTaxonImagesContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php](src/Sylius/Behat/Context/Api/Shop/CartContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ChannelContext.php](src/Sylius/Behat/Context/Api/Shop/ChannelContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php](src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CustomerContext.php](src/Sylius/Behat/Context/Api/Shop/CustomerContext.php)
- [src/Sylius/Behat/Context/Api/Shop/HomepageContext.php](src/Sylius/Behat/Context/Api/Shop/HomepageContext.php)
- [src/Sylius/Behat/Context/Api/Shop/OrderContext.php](src/Sylius/Behat/Context/Api/Shop/OrderContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ProductContext.php](src/Sylius/Behat/Context/Api/Shop/ProductContext.php)
- [src/Sylius/Behat/Context/Api/Shop/RegistrationContext.php](src/Sylius/Behat/Context/Api/Shop/RegistrationContext.php)
- [src/Sylius/Behat/Context/Setup/CartContext.php](src/Sylius/Behat/Context/Setup/CartContext.php)
- [src/Sylius/Bundle/ApiBundle/Exception/AdminUserNotFoundException.php](src/Sylius/Bundle/ApiBundle/Exception/AdminUserNotFoundException.php)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/Taxon.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/Taxon.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/TaxonTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/TaxonTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/resources/admin/Customer.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/resources/admin/Customer.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ChannelPricing.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ChannelPricing.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/AddProductReview.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/AddProductReview.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Payment.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Payment.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PaymentMethod.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PaymentMethod.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductReview.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductReview.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariantTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariantTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Shipment.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Shipment.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethod.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethod.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethodTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethodTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Taxon.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Taxon.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonImage.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonImage.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml](src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml)
- [src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Customer/PersistProcessor.php](src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Customer/PersistProcessor.php)
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibility.php](src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibility.php)
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibilityValidator.php](src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibilityValidator.php)
- [src/Sylius/Bundle/CoreBundle/DependencyInjection/Compiler/BackwardsCompatibility/Symfony6PrivateServicesPass.php](src/Sylius/Bundle/CoreBundle/DependencyInjection/Compiler/BackwardsCompatibility/Symfony6PrivateServicesPass.php)
- [tests/Api/Admin/AvatarImageTest.php](tests/Api/Admin/AvatarImageTest.php)
- [tests/Api/Admin/CustomersTest.php](tests/Api/Admin/CustomersTest.php)
- [tests/Api/Admin/OrdersTest.php](tests/Api/Admin/OrdersTest.php)
- [tests/Api/Admin/PaymentsTest.php](tests/Api/Admin/PaymentsTest.php)
- [tests/Api/Admin/ProductVariantsTest.php](tests/Api/Admin/ProductVariantsTest.php)
- [tests/Api/Admin/ShippingMethodsTest.php](tests/Api/Admin/ShippingMethodsTest.php)
- [tests/Api/Admin/TaxonImagesTest.php](tests/Api/Admin/TaxonImagesTest.php)
- [tests/Api/Admin/TaxonsTest.php](tests/Api/Admin/TaxonsTest.php)
- [tests/Api/DataFixtures/ORM/avatar_image.yaml](tests/Api/DataFixtures/ORM/avatar_image.yaml)
- [tests/Api/DataFixtures/ORM/cart.yaml](tests/Api/DataFixtures/ORM/cart.yaml)
- [tests/Api/DataFixtures/ORM/customer_order.yaml](tests/Api/DataFixtures/ORM/customer_order.yaml)
- [tests/Api/DataFixtures/ORM/gateway_config_payment_request.yaml](tests/Api/DataFixtures/ORM/gateway_config_payment_request.yaml)
- [tests/Api/DataFixtures/ORM/order/customer.yaml](tests/Api/DataFixtures/ORM/order/customer.yaml)
- [tests/Api/DataFixtures/ORM/order/fulfilled.yaml](tests/Api/DataFixtures/ORM/order/fulfilled.yaml)
- [tests/Api/DataFixtures/ORM/order/new.yaml](tests/Api/DataFixtures/ORM/order/new.yaml)
- [tests/Api/DataFixtures/ORM/order/new_in_different_currencies.yaml](tests/Api/DataFixtures/ORM/order/new_in_different_currencies.yaml)
- [tests/Api/DataFixtures/ORM/payment_method.yaml](tests/Api/DataFixtures/ORM/payment_method.yaml)
- [tests/Api/DataFixtures/ORM/product/product_review.yaml](tests/Api/DataFixtures/ORM/product/product_review.yaml)
- [tests/Api/DataFixtures/ORM/shipping_method.yaml](tests/Api/DataFixtures/ORM/shipping_method.yaml)
- [tests/Api/DataFixtures/ORM/taxonomy.yaml](tests/Api/DataFixtures/ORM/taxonomy.yaml)
- [tests/Api/JsonApiTestCase.php](tests/Api/JsonApiTestCase.php)
- [tests/Api/Responses/admin/avatar_image/get_an_avatar_image.json](tests/Api/Responses/admin/avatar_image/get_an_avatar_image.json)
- [tests/Api/Responses/admin/avatar_image/get_an_avatar_image_with_an_image_filter.json](tests/Api/Responses/admin/avatar_image/get_an_avatar_image_with_an_image_filter.json)
- [tests/Api/Responses/admin/avatar_image/post_avatar_image.json](tests/Api/Responses/admin/avatar_image/post_avatar_image.json)
- [tests/Api/Responses/admin/customer/get_customer_without_shop_user_response.json](tests/Api/Responses/admin/customer/get_customer_without_shop_user_response.json)
- [tests/Api/Responses/admin/taxon/post_taxon_response.json](tests/Api/Responses/admin/taxon/post_taxon_response.json)
- [tests/Api/Responses/admin/taxon/put_taxon_response.json](tests/Api/Responses/admin/taxon/put_taxon_response.json)
- [tests/Api/Responses/shop/payment/get_payment.json](tests/Api/Responses/shop/payment/get_payment.json)
- [tests/Api/Responses/shop/shipment/get_shipment_response.json](tests/Api/Responses/shop/shipment/get_shipment_response.json)
- [tests/Api/Shop/AdjustmentsTest.php](tests/Api/Shop/AdjustmentsTest.php)
- [tests/Api/Shop/OrdersTest.php](tests/Api/Shop/OrdersTest.php)
- [tests/Api/Shop/PaymentMethodsTest.php](tests/Api/Shop/PaymentMethodsTest.php)
- [tests/Api/Shop/PaymentsTest.php](tests/Api/Shop/PaymentsTest.php)
- [tests/Api/Shop/ShipmentsTest.php](tests/Api/Shop/ShipmentsTest.php)
- [tests/Api/Shop/ShippingMethodsTest.php](tests/Api/Shop/ShippingMethodsTest.php)
- [tests/Api/Utils/AdminUserLoginTrait.php](tests/Api/Utils/AdminUserLoginTrait.php)
- [tests/Api/Utils/HeadersBuilder.php](tests/Api/Utils/HeadersBuilder.php)
- [tests/Api/Utils/OrderPlacerTrait.php](tests/Api/Utils/OrderPlacerTrait.php)
- [tests/Api/Utils/ShopUserLoginTrait.php](tests/Api/Utils/ShopUserLoginTrait.php)

</details>



## Purpose and Scope

This document describes the API testing infrastructure used in Sylius's Behat BDD test suite and PHPUnit integration tests. The infrastructure provides tools for making HTTP requests to the REST API, validating responses, and asserting expected behavior through a fluent PHP interface.

For information about UI testing with Page Objects and Mink, see [UI Testing with Page Objects](). For the overall Behat architecture and suite organization, see [Behat Testing Architecture](). For test data management patterns, see [Test Data Management]().

---

## Core Components Overview

The API testing stack consists of four primary components that work together to enable declarative HTTP testing:

| Component | Purpose | Key Class |
|-----------|---------|-----------|
| **API Client** | Executes HTTP requests against API endpoints | `ApiPlatformClient` |
| **Request Factory** | Builds request objects with proper headers and auth | `RequestFactory` |
| **Request Object** | Encapsulates HTTP request data (URL, method, body, headers) | `Request` |
| **Response Checker** | Validates and extracts data from HTTP responses | `ResponseChecker` |

### Component Dependency Graph

```mermaid
graph TB
    Context["API Context Classes<br/>(ManagingProductsContext, etc.)"]
    Client["ApiPlatformClient"]
    Factory["RequestFactory"]
    Request["Request"]
    Checker["ResponseChecker"]
    Storage["SharedStorage"]
    Browser["Symfony AbstractBrowser"]
    
    Context -->|"uses"| Client
    Context -->|"uses"| Checker
    Context -->|"uses"| Storage
    
    Client -->|"creates via"| Factory
    Client -->|"stores"| Request
    Client -->|"executes with"| Browser
    Client -->|"passes responses to"| Checker
    Client -->|"reads token from"| Storage
    
    Factory -->|"produces"| Request
    
    style Client fill:none
    style Checker fill:none
    style Context fill:none
```

**Sources:**
- [src/Sylius/Behat/Client/ApiPlatformClient.php:22-36]()
- [src/Sylius/Behat/Client/ResponseChecker.php:14-30]()

---

## ApiPlatformClient

The `ApiPlatformClient` class is the primary interface for executing HTTP requests in API tests. It implements `ApiClientInterface` and provides methods for all common REST operations.

### Key Properties

[src/Sylius/Behat/Client/ApiPlatformClient.php:24-35]()

- `client`: Symfony's `AbstractBrowser` for making actual HTTP requests.
- `sharedStorage`: For accessing JWT tokens and shared test data.
- `requestFactory`: Creates properly formatted request objects.
- `responseChecker`: Validates responses and extracts data.
- `authorizationHeader`: Name of the auth header (typically 'AUTHORIZATION').
- `section`: API section ('admin' or 'shop').

### Common Operation Methods

| Method | HTTP Method | Purpose |
|--------|-------------|---------|
| `index()` | GET | Retrieve collection of resources [src/Sylius/Behat/Client/ApiPlatformClient.php:38-46]() |
| `show()` | GET | Retrieve single resource by ID [src/Sylius/Behat/Client/ApiPlatformClient.php:65-77]() |
| `showByIri()` | GET | Retrieve resource by IRI [src/Sylius/Behat/Client/ApiPlatformClient.php:48-54]() |
| `create()` | POST | Create new resource [src/Sylius/Behat/Client/ApiPlatformClient.php:79-82]() |
| `update()` | PUT | Update existing resource [src/Sylius/Behat/Client/ApiPlatformClient.php:84-87]() |
| `delete()` | DELETE | Delete resource [src/Sylius/Behat/Client/ApiPlatformClient.php:94-106]() |
| `applyTransition()` | PATCH | Apply state machine transition [src/Sylius/Behat/Client/ApiPlatformClient.php:125-132]() |
| `requestPatch()` | PATCH | Direct PATCH request [src/Sylius/Behat/Client/ApiPlatformClient.php:322-334]() |

### Request Building Pattern

The client supports a fluent building pattern where data is accumulated before execution.

```mermaid
sequenceDiagram
    participant Context as "Context Class"
    participant Client as "ApiPlatformClient"
    participant Factory as "RequestFactory"
    participant Request as "Request Object"
    
    Context->>Client: buildCreateRequest("products")
    Client->>Factory: default(section, url, "POST", token)
    Factory->>Request: new Request()
    Request-->>Factory: request
    Factory-->>Client: request
    Client->>Client: store in this.request
    
    Context->>Client: addRequestData("code", "tshirt")
    Client->>Request: updateContent(data)
    
    Context->>Client: create()
    Client->>Client: request(this.request)
    Client-->>Context: Response
```

**Sources:**
- [src/Sylius/Behat/Client/ApiPlatformClient.php:157-168]()
- [src/Sylius/Behat/Client/ApiPlatformClient.php:234-239]()
- [src/Sylius/Behat/Client/ApiPlatformClient.php:79-82]()

---

## Response Validation and Testing

Sylius uses two distinct layers for API testing: Behat Contexts (for BDD) and `JsonApiTestCase` (for PHPUnit integration tests).

### ResponseChecker

The `ResponseChecker` class provides assertion and data extraction methods for validating API responses.

| Method | Purpose |
|--------|---------|
| `getResponseContent()` | Decodes JSON response body [src/Sylius/Behat/Client/ResponseChecker.php:154-159]() |
| `getValue()` | Extracts a specific key from the response [src/Sylius/Behat/Client/ResponseChecker.php:161-167]() |
| `isCreationSuccessful()` | Checks for 201 status [src/Sylius/Behat/Client/ResponseChecker.php:78-81]() |
| `hasViolationWithMessage()` | Checks for specific validation errors [src/Sylius/Behat/Client/ResponseChecker.php:264-282]() |

### JsonApiTestCase

For standard PHPUnit tests, `JsonApiTestCase` provides a base class with built-in headers and response assertions.

- **Default Headers**: Sets up `application/ld+json` for standard requests and `application/merge-patch+json` for PATCH [tests/Api/JsonApiTestCase.php:25-29]().
- **Response Assertions**: Inherits from `ApiTestCase\JsonApiTestCase` to provide `assertResponse` and `assertResponseCode` [tests/Api/JsonApiTestCase.php:23-24]().

**Sources:**
- [src/Sylius/Behat/Client/ResponseChecker.php:1-379]()
- [tests/Api/JsonApiTestCase.php:1-212]()

---

## API Testing in Action: Checkout Flow

The `CheckoutContext` demonstrates how the infrastructure handles complex stateful operations like a checkout process.

```mermaid
graph TD
    Step1["iSpecifyTheBillingAddress<br/>(POST /api/v2/shop/orders)"]
    Step2["iTryToCompleteTheShippingStep<br/>(PATCH /api/v2/shop/orders/{token}/shipments/{id})"]
    Step3["iChoosePaymentMethod<br/>(PATCH /api/v2/shop/orders/{token}/payments/{id})"]
    Step4["iCompleteTheOrder<br/>(PATCH /api/v2/shop/orders/{token}/complete)"]

    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4

    subgraph "Code Entities"
        CheckoutContext["CheckoutContext.php"]
        ApiClient["ApiPlatformClient.php"]
        IriConverter["IriConverter.php"]
    end

    CheckoutContext -->|"uses"| ApiClient
    CheckoutContext -->|"uses"| IriConverter
```

### Addressing and Shipping
In the checkout flow, the client retrieves the current order state via `requestGet` to find shipment IDs before sending a `requestPatch` to update them [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:93-106]().

### Payment and Completion
Payment methods are chosen by converting the `PaymentMethod` entity to an IRI using the `IriConverter` and patching the order's payment resource [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:115-130]().

**Sources:**
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:48-130]()
- [src/Sylius/Behat/Client/ApiPlatformClient.php:322-334]()

---

## Administrative Product Management

The `ManagingProductsContext` handles complex product creation, including configurable products with options and taxons.

### Creating a Product
1. **Initiate**: `buildCreateRequest(Resources::PRODUCTS)` [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:94-98]().
2. **Add Data**: `addRequestData('code', $code)` [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:100-105]().
3. **Handle Translations**: Nested arrays are used for localized fields like `name` or `slug` [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:113-120]().
4. **Execute**: `create()` [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:144-148]().

### Filtering and Sorting
Admin contexts extensively use the client's filtering capabilities:
- **Filtering**: `addFilter('productTaxons.taxon.code', $taxon->getCode())` followed by `filter()` [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:162-169]().
- **Sorting**: `sort(['translation.name' => 'asc'])` [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:58-70]().

**Sources:**
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:43-200]()
- [src/Sylius/Behat/Client/ApiPlatformClient.php:113-122]()

---

## Validation Testing

API tests frequently assert that the system correctly rejects invalid data.

### Validation Constraints
Constraints are defined in translation files like `validators.en.yaml`. Common API-specific errors include:
- `sylius.product_variant.not_sufficient`: Insufficient stock [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml:37]().
- `sylius.shipping_method.not_available`: Shipping method unavailable for the order [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml:49]().

### Asserting Violations
The `ResponseChecker` is used to verify these messages appear in the response:
```php
$this->responseChecker->hasViolationWithMessage(
    $this->client->getLastResponse(),
    'Please enter a code.',
    'code'
);
```

**Sources:**
- [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml:1-54]()
- [src/Sylius/Behat/Client/ResponseChecker.php:264-282]()

---

## Cart Operations via Commands

While many tests use the `ApiPlatformClient`, some setup contexts use the `MessageBusInterface` to manipulate the cart state directly via commands.

- **PickupCart**: Initializes a new cart [src/Sylius/Behat/Context/Setup/CartContext.php:25]().
- **AddItemToCart**: Adds products or variants to an existing cart [src/Sylius/Behat/Context/Setup/CartContext.php:23]().
- **ChangeItemQuantityInCart**: Updates quantities [src/Sylius/Behat/Context/Setup/CartContext.php:24]().

This approach is faster for "Given" steps where the focus is not on testing the HTTP layer itself but on preparing a specific state for a "When" step [src/Sylius/Behat/Context/Setup/CartContext.php:123-128]().

**Sources:**
- [src/Sylius/Behat/Context/Setup/CartContext.php:23-27]()
- [src/Sylius/Behat/Context/Setup/CartContext.php:112-128]()

---

# Page: UI Testing with Page Objects

# UI Testing with Page Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/admin/blocking_login_for_disabled_administrators.feature](features/admin/blocking_login_for_disabled_administrators.feature)
- [features/admin/redirecting_on_login_after_being_logout.feature](features/admin/redirecting_on_login_after_being_logout.feature)
- [features/admin/resetting_password.feature](features/admin/resetting_password.feature)
- [features/admin/resetting_password_validation.feature](features/admin/resetting_password_validation.feature)
- [features/admin/signing_in_to_administration_panel.feature](features/admin/signing_in_to_administration_panel.feature)
- [features/admin/user/managing_administrators/adding_avatar_to_administrator.feature](features/admin/user/managing_administrators/adding_avatar_to_administrator.feature)
- [features/admin/user/managing_administrators/changing_administrator_avatar.feature](features/admin/user/managing_administrators/changing_administrator_avatar.feature)
- [features/admin/user/managing_administrators/removing_administrator_avatar.feature](features/admin/user/managing_administrators/removing_administrator_avatar.feature)
- [features/shop/account/customer_account/address_book/adding_address.feature](features/shop/account/customer_account/address_book/adding_address.feature)
- [features/shop/account/customer_account/address_book/adding_address_validation.feature](features/shop/account/customer_account/address_book/adding_address_validation.feature)
- [features/shop/account/customer_account/address_book/address_province_validation.feature](features/shop/account/customer_account/address_book/address_province_validation.feature)
- [features/shop/account/customer_account/address_book/deleting_address.feature](features/shop/account/customer_account/address_book/deleting_address.feature)
- [features/shop/account/customer_account/address_book/deleting_address_created_after_checkout.feature](features/shop/account/customer_account/address_book/deleting_address_created_after_checkout.feature)
- [features/shop/account/customer_account/address_book/editing_address.feature](features/shop/account/customer_account/address_book/editing_address.feature)
- [features/shop/account/customer_account/address_book/preventing_not_logged_user_from_operations_on_address_book.feature](features/shop/account/customer_account/address_book/preventing_not_logged_user_from_operations_on_address_book.feature)
- [features/shop/account/customer_account/address_book/preventing_xss_attack_during_updating_address.feature](features/shop/account/customer_account/address_book/preventing_xss_attack_during_updating_address.feature)
- [features/shop/account/customer_account/address_book/setting_default_address.feature](features/shop/account/customer_account/address_book/setting_default_address.feature)
- [features/shop/account/customer_account/address_book/viewing_addresses.feature](features/shop/account/customer_account/address_book/viewing_addresses.feature)
- [features/shop/account/customer_account/address_book/viewing_addresses_created_after_checkout.feature](features/shop/account/customer_account/address_book/viewing_addresses_created_after_checkout.feature)
- [features/shop/account/customer_account/address_book/viewing_empty_address_book.feature](features/shop/account/customer_account/address_book/viewing_empty_address_book.feature)
- [features/shop/locale/browsing_shop_in_different_than_default_locale.feature](features/shop/locale/browsing_shop_in_different_than_default_locale.feature)
- [features/shop/locale/getting_available_locales_in_current_channel.feature](features/shop/locale/getting_available_locales_in_current_channel.feature)
- [features/shop/locale/handling_different_locales_on_multiple_channels.feature](features/shop/locale/handling_different_locales_on_multiple_channels.feature)
- [features/shop/locale/redirecting_to_default_locale.feature](features/shop/locale/redirecting_to_default_locale.feature)
- [features/shop/locale/switching_current_locale.feature](features/shop/locale/switching_current_locale.feature)
- [src/Sylius/Behat/Context/Api/Admin/BrowsingCatalogPromotionProductVariantsContext.php](src/Sylius/Behat/Context/Api/Admin/BrowsingCatalogPromotionProductVariantsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/LoginContext.php](src/Sylius/Behat/Context/Api/Admin/LoginContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ResettingPasswordContext.php](src/Sylius/Behat/Context/Api/Admin/ResettingPasswordContext.php)
- [src/Sylius/Behat/Context/Api/Shop/AddressContext.php](src/Sylius/Behat/Context/Api/Shop/AddressContext.php)
- [src/Sylius/Behat/Context/Hybrid/Setup/CartContext.php](src/Sylius/Behat/Context/Hybrid/Setup/CartContext.php)
- [src/Sylius/Behat/Context/Hybrid/Setup/SecurityContext.php](src/Sylius/Behat/Context/Hybrid/Setup/SecurityContext.php)
- [src/Sylius/Behat/Context/Setup/AdminUserContext.php](src/Sylius/Behat/Context/Setup/AdminUserContext.php)
- [src/Sylius/Behat/Context/Setup/Checkout/AddressContext.php](src/Sylius/Behat/Context/Setup/Checkout/AddressContext.php)
- [src/Sylius/Behat/Context/Transform/AdminUserContext.php](src/Sylius/Behat/Context/Transform/AdminUserContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ChannelPricingLogEntryContext.php](src/Sylius/Behat/Context/Ui/Admin/ChannelPricingLogEntryContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/LoginContext.php](src/Sylius/Behat/Context/Ui/Admin/LoginContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingAdministratorsContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingAdministratorsContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ProductShowPageContext.php](src/Sylius/Behat/Context/Ui/Admin/ProductShowPageContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ResettingPasswordContext.php](src/Sylius/Behat/Context/Ui/Admin/ResettingPasswordContext.php)
- [src/Sylius/Behat/Context/Ui/Shop/AddressBookContext.php](src/Sylius/Behat/Context/Ui/Shop/AddressBookContext.php)
- [src/Sylius/Behat/Element/Admin/Account/ResetElement.php](src/Sylius/Behat/Element/Admin/Account/ResetElement.php)
- [src/Sylius/Behat/Element/Admin/Account/ResetElementInterface.php](src/Sylius/Behat/Element/Admin/Account/ResetElementInterface.php)
- [src/Sylius/Behat/Element/Admin/TopBarElement.php](src/Sylius/Behat/Element/Admin/TopBarElement.php)
- [src/Sylius/Behat/Element/Admin/TopBarElementInterface.php](src/Sylius/Behat/Element/Admin/TopBarElementInterface.php)
- [src/Sylius/Behat/Element/Product/ShowPage/AssociationsElement.php](src/Sylius/Behat/Element/Product/ShowPage/AssociationsElement.php)
- [src/Sylius/Behat/Element/Product/ShowPage/AssociationsElementInterface.php](src/Sylius/Behat/Element/Product/ShowPage/AssociationsElementInterface.php)
- [src/Sylius/Behat/Element/Product/ShowPage/AttributesElement.php](src/Sylius/Behat/Element/Product/ShowPage/AttributesElement.php)
- [src/Sylius/Behat/Element/Product/ShowPage/DetailsElement.php](src/Sylius/Behat/Element/Product/ShowPage/DetailsElement.php)
- [src/Sylius/Behat/Element/Product/ShowPage/DetailsElementInterface.php](src/Sylius/Behat/Element/Product/ShowPage/DetailsElementInterface.php)
- [src/Sylius/Behat/Element/Product/ShowPage/PricingElement.php](src/Sylius/Behat/Element/Product/ShowPage/PricingElement.php)
- [src/Sylius/Behat/Element/Product/ShowPage/PricingElementInterface.php](src/Sylius/Behat/Element/Product/ShowPage/PricingElementInterface.php)
- [src/Sylius/Behat/Element/Product/ShowPage/ShippingElement.php](src/Sylius/Behat/Element/Product/ShowPage/ShippingElement.php)
- [src/Sylius/Behat/Element/Product/ShowPage/TranslationsElement.php](src/Sylius/Behat/Element/Product/ShowPage/TranslationsElement.php)
- [src/Sylius/Behat/Element/Product/ShowPage/VariantsElement.php](src/Sylius/Behat/Element/Product/ShowPage/VariantsElement.php)
- [src/Sylius/Behat/Element/Product/ShowPage/VariantsElementInterface.php](src/Sylius/Behat/Element/Product/ShowPage/VariantsElementInterface.php)
- [src/Sylius/Behat/Page/Admin/Account/RequestPasswordResetPage.php](src/Sylius/Behat/Page/Admin/Account/RequestPasswordResetPage.php)
- [src/Sylius/Behat/Page/Admin/Account/RequestPasswordResetPageInterface.php](src/Sylius/Behat/Page/Admin/Account/RequestPasswordResetPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Account/ResetPasswordPage.php](src/Sylius/Behat/Page/Admin/Account/ResetPasswordPage.php)
- [src/Sylius/Behat/Page/Admin/Account/ResetPasswordPageInterface.php](src/Sylius/Behat/Page/Admin/Account/ResetPasswordPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Administrator/CreatePage.php](src/Sylius/Behat/Page/Admin/Administrator/CreatePage.php)
- [src/Sylius/Behat/Page/Admin/Administrator/CreatePageInterface.php](src/Sylius/Behat/Page/Admin/Administrator/CreatePageInterface.php)
- [src/Sylius/Behat/Page/Admin/Administrator/UpdatePage.php](src/Sylius/Behat/Page/Admin/Administrator/UpdatePage.php)
- [src/Sylius/Behat/Page/Admin/Administrator/UpdatePageInterface.php](src/Sylius/Behat/Page/Admin/Administrator/UpdatePageInterface.php)
- [src/Sylius/Behat/Page/Admin/ChannelPricingLogEntry/IndexPage.php](src/Sylius/Behat/Page/Admin/ChannelPricingLogEntry/IndexPage.php)
- [src/Sylius/Behat/Page/Admin/ChannelPricingLogEntry/IndexPageInterface.php](src/Sylius/Behat/Page/Admin/ChannelPricingLogEntry/IndexPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Crud/CreatePage.php](src/Sylius/Behat/Page/Admin/Crud/CreatePage.php)
- [src/Sylius/Behat/Page/Admin/Crud/IndexPage.php](src/Sylius/Behat/Page/Admin/Crud/IndexPage.php)
- [src/Sylius/Behat/Page/Admin/Crud/IndexPageInterface.php](src/Sylius/Behat/Page/Admin/Crud/IndexPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Crud/UpdatePage.php](src/Sylius/Behat/Page/Admin/Crud/UpdatePage.php)
- [src/Sylius/Behat/Page/Admin/Product/IndexPage.php](src/Sylius/Behat/Page/Admin/Product/IndexPage.php)
- [src/Sylius/Behat/Page/Admin/Product/IndexPageInterface.php](src/Sylius/Behat/Page/Admin/Product/IndexPageInterface.php)
- [src/Sylius/Behat/Page/Admin/Product/ShowPage.php](src/Sylius/Behat/Page/Admin/Product/ShowPage.php)
- [src/Sylius/Behat/Page/Admin/Product/ShowPageInterface.php](src/Sylius/Behat/Page/Admin/Product/ShowPageInterface.php)
- [src/Sylius/Behat/Page/Shop/Account/AddressBook/CreatePage.php](src/Sylius/Behat/Page/Shop/Account/AddressBook/CreatePage.php)
- [src/Sylius/Behat/Page/Shop/Account/AddressBook/CreatePageInterface.php](src/Sylius/Behat/Page/Shop/Account/AddressBook/CreatePageInterface.php)
- [src/Sylius/Behat/Page/Shop/Account/AddressBook/IndexPage.php](src/Sylius/Behat/Page/Shop/Account/AddressBook/IndexPage.php)
- [src/Sylius/Behat/Page/Shop/Account/AddressBook/IndexPageInterface.php](src/Sylius/Behat/Page/Shop/Account/AddressBook/IndexPageInterface.php)
- [src/Sylius/Behat/Page/Shop/Account/AddressBook/UpdatePage.php](src/Sylius/Behat/Page/Shop/Account/AddressBook/UpdatePage.php)
- [src/Sylius/Behat/Page/Shop/Account/AddressBook/UpdatePageInterface.php](src/Sylius/Behat/Page/Shop/Account/AddressBook/UpdatePageInterface.php)
- [src/Sylius/Behat/Resources/config/services/contexts/hybrid.php](src/Sylius/Behat/Resources/config/services/contexts/hybrid.php)
- [src/Sylius/Behat/Service/Accessor/TableAccessor.php](src/Sylius/Behat/Service/Accessor/TableAccessor.php)
- [src/Sylius/Behat/Service/Accessor/TableAccessorInterface.php](src/Sylius/Behat/Service/Accessor/TableAccessorInterface.php)
- [src/Sylius/Behat/Service/Factory/AddressFactory.php](src/Sylius/Behat/Service/Factory/AddressFactory.php)
- [src/Sylius/Behat/Service/Factory/AddressFactoryInterface.php](src/Sylius/Behat/Service/Factory/AddressFactoryInterface.php)
- [src/Sylius/Behat/Service/ResponseLoader.php](src/Sylius/Behat/Service/ResponseLoader.php)
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing/admin_user.yml](src/Sylius/Bundle/AdminBundle/Resources/config/routing/admin_user.yml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/validation/AdminResetPassword.xml](src/Sylius/Bundle/ApiBundle/Resources/config/validation/AdminResetPassword.xml)
- [src/Sylius/Bundle/CoreBundle/Application/SyliusPluginTrait.php](src/Sylius/Bundle/CoreBundle/Application/SyliusPluginTrait.php)
- [src/Sylius/Bundle/CoreBundle/EventListener/CustomerDefaultAddressListener.php](src/Sylius/Bundle/CoreBundle/EventListener/CustomerDefaultAddressListener.php)
- [src/Sylius/Bundle/CoreBundle/Factory/OrderFactory.php](src/Sylius/Bundle/CoreBundle/Factory/OrderFactory.php)
- [src/Sylius/Bundle/CoreBundle/Factory/OrderFactoryInterface.php](src/Sylius/Bundle/CoreBundle/Factory/OrderFactoryInterface.php)
- [src/Sylius/Bundle/CoreBundle/Form/Type/User/AdminUserType.php](src/Sylius/Bundle/CoreBundle/Form/Type/User/AdminUserType.php)
- [src/Sylius/Bundle/CoreBundle/Form/Type/User/AvatarImageType.php](src/Sylius/Bundle/CoreBundle/Form/Type/User/AvatarImageType.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/ChannelPricingLogEntry.orm.xml](src/Sylius/Bundle/CoreBundle/Resources/config/doctrine/model/ChannelPricingLogEntry.orm.xml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/validation/RequestResetPasswordEmail.xml](src/Sylius/Bundle/CoreBundle/Resources/config/validation/RequestResetPasswordEmail.xml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/validation/ResendShipmentConfirmationEmail.xml](src/Sylius/Bundle/CoreBundle/Resources/config/validation/ResendShipmentConfirmationEmail.xml)
- [src/Sylius/Component/Core/Model/ChannelPricingLogEntry.php](src/Sylius/Component/Core/Model/ChannelPricingLogEntry.php)
- [src/Sylius/Component/Core/Model/ChannelPricingLogEntryInterface.php](src/Sylius/Component/Core/Model/ChannelPricingLogEntryInterface.php)
- [tests/Api/Admin/AdminUsersTest.php](tests/Api/Admin/AdminUsersTest.php)
- [tests/Api/DataFixtures/ORM/authentication/api_administrator.yaml](tests/Api/DataFixtures/ORM/authentication/api_administrator.yaml)
- [tests/Api/DataFixtures/ORM/product/product_variant_with_translation_in_many_locales.yaml](tests/Api/DataFixtures/ORM/product/product_variant_with_translation_in_many_locales.yaml)

</details>



## Purpose and Scope

This document describes Sylius's implementation of the Page Object pattern for UI testing with Behat. The Page Object pattern encapsulates web page interactions behind object-oriented APIs, making tests maintainable and readable. This covers the architecture of page objects, form elements, UI contexts, and their interaction with Mink and browser drivers.

For API testing infrastructure, see [API Testing Infrastructure](6.3). For the overall Behat testing architecture including suite organization, see [Behat Testing Architecture](6.1). For test data management and setup contexts, see [Test Data Management](6.5).

## Page Object Pattern Overview

The Page Object pattern separates test logic from page interaction details. Each page in the application is represented by a page object class that provides high-level methods for interacting with that page.

```mermaid
graph TB
    subgraph "Behat Feature Files"
        Scenario["Scenario: Adding an administrator<br/>When I specify its email as 'admin@example.com'<br/>And I add it"]
    end
    
    subgraph "UI Context Layer"
        ManagingAdministratorsContext["ManagingAdministratorsContext<br/>iSpecifyItsEmailAs(email)<br/>iAddIt()"]
    end
    
    subgraph "Page Object Layer"
        AdminCreatePage["CreatePage (Admin)<br/>setEmail(email)<br/>create()"]
        AdminIndexPage["IndexPage (Admin)<br/>isSingleResourceOnPage(params)"]
    end
    
    subgraph "Browser Automation"
        Mink["Mink Session<br/>Browser Control"]
        NodeElement["NodeElement<br/>DOM Interaction"]
    end
    
    subgraph "Application Under Test"
        AdminUI["Admin Interface<br/>HTML Pages"]
    end
    
    Scenario -->|"step definitions"| ManagingAdministratorsContext
    ManagingAdministratorsContext -->|"uses"| AdminCreatePage
    ManagingAdministratorsContext -->|"uses"| AdminIndexPage
    
    AdminCreatePage -->|"interacts via"| Mink
    AdminIndexPage -->|"interacts via"| Mink
    
    Mink -->|"controls"| AdminUI
```

**Sources:** [src/Sylius/Behat/Context/Ui/Admin/ManagingAdministratorsContext.php:31-128](), [src/Sylius/Behat/Page/Admin/Crud/CreatePage.php:25-44](), [src/Sylius/Behat/Page/Admin/Crud/IndexPage.php:25-46]()

## Page Object Architecture

### Base Classes and Interfaces

Sylius provides a robust hierarchy for CRUD (Create, Read, Update, Delete) operations in the Admin panel. Most admin pages extend these base classes to inherit common behavior.

```mermaid
graph TB
    subgraph "Interfaces"
        CreatePageInterface["CreatePageInterface"]
        UpdatePageInterface["UpdatePageInterface"]
        IndexPageInterface["IndexPageInterface"]
    end
    
    subgraph "Base Classes"
        SyliusPage["SyliusPage<br/>Base Mink integration"]
        BaseCreatePage["CreatePage<br/>create()<br/>getValidationMessage()"]
        BaseUpdatePage["UpdatePage<br/>saveChanges()<br/>hasResourceValues()"]
        BaseIndexPage["IndexPage<br/>deleteResourceOnPage()<br/>bulkDelete()"]
    end
    
    subgraph "Concrete Admin Pages"
        AdminCreate["Administrator/CreatePage"]
        AdminUpdate["Administrator/UpdatePage"]
        ProductIndex["Product/IndexPage"]
    end
    
    CreatePageInterface -.implements.-> BaseCreatePage
    UpdatePageInterface -.implements.-> BaseUpdatePage
    IndexPageInterface -.implements.-> BaseIndexPage
    
    BaseCreatePage -->|extends| SyliusPage
    BaseUpdatePage -->|extends| SyliusPage
    BaseIndexPage -->|extends| SyliusPage
    
    AdminCreate -->|extends| BaseCreatePage
    AdminUpdate -->|extends| BaseUpdatePage
    ProductIndex -->|extends| BaseIndexPage
```

**Sources:** [src/Sylius/Behat/Page/Admin/Crud/CreatePage.php:25-34](), [src/Sylius/Behat/Page/Admin/Crud/UpdatePage.php:26-35](), [src/Sylius/Behat/Page/Admin/Crud/IndexPage.php:25-35]()

### Common CRUD Operations

The base CRUD pages provide standard implementations for interacting with Sylius's resource-based UI.

| Class | Key Method | Behavior |
|-------|------------|----------|
| `CreatePage` | `create()` | Blurs current element, waits for form updates, and presses "Create" [src/Sylius/Behat/Page/Admin/Crud/CreatePage.php:36-44]() |
| `UpdatePage` | `saveChanges()` | Presses the update button and waits for the page to load [src/Sylius/Behat/Page/Admin/Crud/UpdatePage.php:37-44]() |
| `IndexPage` | `deleteResourceOnPage()` | Locates a row by parameters and triggers the delete modal confirmation [src/Sylius/Behat/Page/Admin/Crud/IndexPage.php:104-113]() |
| `IndexPage` | `bulkDelete()` | Presses the bulk delete button and confirms [src/Sylius/Behat/Page/Admin/Crud/IndexPage.php:143-147]() |

## Element Definition Pattern

Page objects define CSS selectors for UI elements using the `getDefinedElements()` method. Sylius uses `data-test-*` attributes extensively to ensure selectors remain stable even if styling changes.

**Example: Admin Index Page Elements**
[src/Sylius/Behat/Page/Admin/Crud/IndexPage.php:211-218]()
* `bulk_actions`: `.sylius-grid-nav__bulk`
* `table`: `.table`
* `filter`: `[data-test-grid-filter-button]`

**Example: Shop Address Book Update Elements**
[src/Sylius/Behat/Page/Shop/Account/AddressBook/UpdatePage.php:86-100]()
* `first_name`: `[data-test-first-name]`
* `last_name`: `[data-test-last-name]`
* `save_button`: `[data-test-button="save-changes"]`

## Form Elements and Interaction

Form elements are specialized components or methods within Page Objects that handle complex input scenarios, such as AJAX-loaded dropdowns or multi-step forms.

### Table Accessor

The `TableAccessor` is a critical service used by `IndexPage` to interact with the Sylius Grid system. It allows tests to find rows based on specific field values (e.g., finding a row where "Email" is "admin@example.com").

```mermaid
graph LR
    subgraph "IndexPage"
        IsOnPage["isSingleResourceOnPage(params)"]
    end
    
    subgraph "TableAccessor"
        GetRows["getRowsWithFields(table, params)"]
        GetField["getFieldFromRow(table, row, column)"]
    end
    
    subgraph "DOM"
        GridTable["HTML Table"]
    end
    
    IsOnPage --> GetRows
    GetRows --> GridTable
```

**Sources:** [src/Sylius/Behat/Page/Admin/Crud/IndexPage.php:31-46](), [src/Sylius/Behat/Service/Accessor/TableAccessor.php:1-50]()

### AJAX and Form Updates

Many Sylius forms (like Address or Product creation) use AJAX to update fields based on previous selections (e.g., loading provinces after selecting a country). Page objects include logic to wait for these background processes.

* `waitForFormUpdate()`: Checks for a `busy` attribute on the form element [src/Sylius/Behat/Page/Admin/Crud/CreatePage.php:87-94]().
* `DriverHelper::waitForFormToStopLoading()`: A utility used in Shop pages to ensure the UI is interactive [src/Sylius/Behat/Page/Shop/Account/AddressBook/UpdatePage.php:64-72]().

## UI Contexts

UI Contexts bridge the gap between Behat Gherkin steps and Page Objects. They are responsible for orchestrating the flow and performing assertions using libraries like Webmozart Assert.

### Context Example: Managing Administrators

The `ManagingAdministratorsContext` demonstrates how multiple page objects are combined to test a feature.

```php
// src/Sylius/Behat/Context/Ui/Admin/ManagingAdministratorsContext.php:33-42
public function __construct(
    private CreatePageInterface $createPage,
    private IndexPageInterface $indexPage,
    private UpdatePageInterface $updatePage,
    // ...
) {}

// src/Sylius/Behat/Context/Ui/Admin/ManagingAdministratorsContext.php:123-128
#[When('I add it')]
public function iAddIt()
{
    $this->createPage->create();
}
```

**Sources:** [src/Sylius/Behat/Context/Ui/Admin/ManagingAdministratorsContext.php:31-42](), [src/Sylius/Behat/Context/Ui/Admin/ManagingAdministratorsContext.php:123-128]()

### Assertion Pattern

Assertions are never placed inside Page Objects. Instead, Contexts use Page Object getters to retrieve state and then assert.

```php
// src/Sylius/Behat/Context/Ui/Admin/ManagingAdministratorsContext.php:162-170
#[Then('the administrator :email should appear in the store')]
public function theAdministratorShouldAppearInTheStore($email)
{
    $this->indexPage->open();
    Assert::true($this->indexPage->isSingleResourceOnPage(['email' => $email]));
}
```

**Sources:** [src/Sylius/Behat/Context/Ui/Admin/ManagingAdministratorsContext.php:162-170]()

## Interaction with Mink and Drivers

Sylius uses Mink to abstract browser interactions. The choice of driver affects how tests behave, particularly regarding JavaScript.

### Driver Helper

The `DriverHelper` service provides utility methods to detect the current driver's capabilities and perform driver-specific waits.

* **JavaScript Detection**: Used to decide whether to trigger blurs or wait for AJAX [src/Sylius/Behat/Page/Admin/Crud/CreatePage.php:38-41]().
* **Status Code Verification**: Since some JS drivers (like Selenium) cannot check HTTP status codes, base pages wrap these checks in try-catch blocks [src/Sylius/Behat/Page/Admin/Crud/CreatePage.php:96-112]().

### Navigation Flow

```mermaid
sequenceDiagram
    participant Context as ManagingAdministratorsContext
    participant Page as Admin/CreatePage
    participant Mink as Mink Session
    participant Driver as Browser Driver (Chrome/Panther)

    Context->>Page: open()
    Page->>Mink: visit(route)
    Mink->>Driver: Navigate to URL
    
    Context->>Page: setEmail('admin@example.com')
    Page->>Mink: find('css', '[data-test-email]')->setValue(...)
    
    Context->>Page: create()
    Page->>Page: waitForFormUpdate()
    Page->>Mink: pressButton('Create')
    Mink->>Driver: Click element
    Driver-->>Context: Page Load / Redirect
```

**Sources:** [src/Sylius/Behat/Page/Admin/Crud/CreatePage.php:36-44](), [src/Sylius/Behat/Service/DriverHelper.php:1-50]()

## Summary of Key Interfaces

| Interface | Purpose |
|-----------|---------|
| `CreatePageInterface` | Contract for resource creation pages [src/Sylius/Behat/Page/Admin/Crud/CreatePage.php:25]() |
| `UpdatePageInterface` | Contract for resource editing pages [src/Sylius/Behat/Page/Admin/Crud/UpdatePage.php:26]() |
| `IndexPageInterface` | Contract for resource listing (Grid) pages [src/Sylius/Behat/Page/Admin/Crud/IndexPage.php:25]() |
| `TableAccessorInterface` | Contract for helper that parses HTML tables into data structures [src/Sylius/Behat/Page/Admin/Crud/IndexPage.php:31]() |
| `ShowPageInterface` | Contract for read-only detail views (e.g., Product details) [src/Sylius/Behat/Page/Admin/Product/ShowPage.php:23]() |

**Sources:** [src/Sylius/Behat/Page/Admin/Crud/CreatePage.php:25](), [src/Sylius/Behat/Page/Admin/Crud/UpdatePage.php:26](), [src/Sylius/Behat/Page/Admin/Crud/IndexPage.php:25](), [src/Sylius/Behat/Page/Admin/Product/ShowPage.php:23]()

---

# Page: Test Data Management

# Test Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/admin/order/managing_orders/assigning_customer_ip_address_to_placed_order.feature](features/admin/order/managing_orders/assigning_customer_ip_address_to_placed_order.feature)
- [src/Sylius/Behat/Context/Setup/AdminSecurityContext.php](src/Sylius/Behat/Context/Setup/AdminSecurityContext.php)
- [src/Sylius/Behat/Context/Setup/ChannelContext.php](src/Sylius/Behat/Context/Setup/ChannelContext.php)
- [src/Sylius/Behat/Context/Setup/ShippingContext.php](src/Sylius/Behat/Context/Setup/ShippingContext.php)
- [src/Sylius/Behat/Context/Setup/ShopSecurityContext.php](src/Sylius/Behat/Context/Setup/ShopSecurityContext.php)
- [src/Sylius/Behat/Context/Setup/ZoneContext.php](src/Sylius/Behat/Context/Setup/ZoneContext.php)
- [src/Sylius/Behat/Resources/config/services.xml](src/Sylius/Behat/Resources/config/services.xml)
- [src/Sylius/Behat/Service/ApiSecurityService.php](src/Sylius/Behat/Service/ApiSecurityService.php)
- [src/Sylius/Behat/Service/SecurityService.php](src/Sylius/Behat/Service/SecurityService.php)
- [src/Sylius/Behat/Service/SecurityServiceInterface.php](src/Sylius/Behat/Service/SecurityServiceInterface.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/AbstractResourceFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/AbstractResourceFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/ChannelFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/ChannelFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/AdminUserExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/AdminUserExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/ChannelExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/ChannelExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CustomerGroupExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CustomerGroupExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/OrderExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/OrderExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/PaymentMethodExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/PaymentMethodExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/ProductAssociationTypeExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/ProductAssociationTypeExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/ProductAttributeExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/ProductAttributeExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/ProductExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/ProductExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/ProductOptionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/ProductOptionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/ProductReviewExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/ProductReviewExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/PromotionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/PromotionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/ShippingCategoryExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/ShippingCategoryExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/ShippingMethodExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/ShippingMethodExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/ShopUserExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/ShopUserExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/TaxCategoryExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/TaxCategoryExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/TaxRateExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/TaxRateExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/TaxonExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/TaxonExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/LocaleFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/LocaleFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/OrderFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/OrderFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/PaymentMethodFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/PaymentMethodFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/ProductAttributeFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/ProductAttributeFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/ProductFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/ProductFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/ProductReviewFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/ProductReviewFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/PromotionFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/PromotionFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/ShippingCategoryFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/ShippingCategoryFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/ShippingMethodFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/ShippingMethodFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/TaxCategoryFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/TaxCategoryFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/TaxRateFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/TaxRateFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/TaxonFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/TaxonFixture.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures.yml](src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures.yml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/custom_fixtures.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/custom_fixtures.yaml)
- [src/Sylius/Bundle/PromotionBundle/Criteria/CriteriaInterface.php](src/Sylius/Bundle/PromotionBundle/Criteria/CriteriaInterface.php)
- [src/Sylius/Bundle/PromotionBundle/Criteria/DateRange.php](src/Sylius/Bundle/PromotionBundle/Criteria/DateRange.php)
- [src/Sylius/Bundle/PromotionBundle/Criteria/Enabled.php](src/Sylius/Bundle/PromotionBundle/Criteria/Enabled.php)
- [src/Sylius/Bundle/PromotionBundle/Doctrine/ORM/CatalogPromotionRepository.php](src/Sylius/Bundle/PromotionBundle/Doctrine/ORM/CatalogPromotionRepository.php)
- [src/Sylius/Bundle/PromotionBundle/Provider/EligibleCatalogPromotionsProvider.php](src/Sylius/Bundle/PromotionBundle/Provider/EligibleCatalogPromotionsProvider.php)
- [src/Sylius/Bundle/PromotionBundle/Provider/EligibleCatalogPromotionsProviderInterface.php](src/Sylius/Bundle/PromotionBundle/Provider/EligibleCatalogPromotionsProviderInterface.php)
- [src/Sylius/Component/Core/Factory/ChannelFactory.php](src/Sylius/Component/Core/Factory/ChannelFactory.php)
- [src/Sylius/Component/Core/OrderCheckoutStates.php](src/Sylius/Component/Core/OrderCheckoutStates.php)
- [src/Sylius/Component/Core/OrderCheckoutTransitions.php](src/Sylius/Component/Core/OrderCheckoutTransitions.php)
- [src/Sylius/Component/Core/Test/Services/DefaultChannelFactory.php](src/Sylius/Component/Core/Test/Services/DefaultChannelFactory.php)
- [src/Sylius/Component/Core/Test/Services/DefaultChannelFactoryInterface.php](src/Sylius/Component/Core/Test/Services/DefaultChannelFactoryInterface.php)
- [src/Sylius/Component/Core/Test/Services/DefaultUnitedStatesChannelFactory.php](src/Sylius/Component/Core/Test/Services/DefaultUnitedStatesChannelFactory.php)
- [src/Sylius/Component/Promotion/Repository/CatalogPromotionRepositoryInterface.php](src/Sylius/Component/Promotion/Repository/CatalogPromotionRepositoryInterface.php)

</details>



## Purpose and Scope

Test Data Management in Sylius refers to the infrastructure and patterns used to create, manipulate, and share test data programmatically within Behat BDD tests. This system enables test scenarios to set up complex e-commerce entities (products, orders, customers, etc.) and their relationships through natural language `Given` steps.

This document covers the Setup context system, factory usage, `SharedStorage` for inter-step communication, and state machine manipulation. For information about how UI tests interact with test data through Page Objects, see **6.4 UI Testing with Page Objects**.

---

## Architectural Overview

The following diagram illustrates the flow of test data from a Gherkin step definition through Setup contexts, factories, and ultimately to persistence.

### Data Flow: From Gherkin to Database
```mermaid
graph TB
    Gherkin["Gherkin Step<br/>'Given the store operates on a single channel'"]
    
    subgraph "Behat Context Layer"
        SetupContext["ChannelContext::storeOperatesOnASingleChannel()"]
        TransformContext["Transform Context<br/>Convert strings to entities"]
    end
    
    subgraph "Data Creation Layer"
        Factories["Example Factories<br/>ChannelExampleFactory<br/>ProductExampleFactory<br/>OrderExampleFactory"]
        SharedStorage["SharedStorage<br/>Inter-step data sharing"]
    end
    
    subgraph "Business Logic Layer"
        Entities["Domain Entities<br/>Channel<br/>Product<br/>Order"]
        StateMachine["State Machine<br/>Apply transitions"]
    end
    
    subgraph "Persistence Layer"
        ObjectManager["Doctrine ObjectManager"]
        Repositories["Repositories<br/>ChannelRepository<br/>OrderRepository"]
        Database[("Test Database")]
    end
    
    Gherkin --> SetupContext
    SetupContext --> Factories
    SetupContext --> SharedStorage
    Factories --> Entities
    SetupContext --> StateMachine
    StateMachine --> Entities
    SetupContext --> Repositories
    Entities --> ObjectManager
    ObjectManager --> Database
    Repositories --> Database
    SharedStorage -.stores.-> Entities
    TransformContext -.reads.-> SharedStorage
```
**Sources:**
- [src/Sylius/Behat/Context/Setup/ChannelContext.php:90-98]()
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/ChannelExampleFactory.php:64-108]()
- [src/Sylius/Behat/Context/Setup/OrderContext.php:1-100]()

---

## Core Components

### SharedStorage Interface

`SharedStorage` provides a key-value store for sharing data between Behat steps within a scenario. It enables Setup contexts to store entities that later Transform contexts can retrieve, or that subsequent steps reference.

**Key Interface**: `Sylius\Behat\Service\SharedStorageInterface`

| Method | Purpose | Example Usage |
|--------|---------|---------------|
| `set(string $key, $value)` | Store a value | `$this->sharedStorage->set('channel', $channel)` |
| `get(string $key)` | Retrieve a value | `$channel = $this->sharedStorage->get('channel')` |
| `setClipboard(mixed $value)` | Store a collection of data | `$this->sharedStorage->setClipboard($defaultData)` |

**Common SharedStorage Keys**:
- `channel`: The current channel context [src/Sylius/Behat/Context/Setup/ChannelContext.php:77-77]()
- `product`: Current product entity
- `order`: Current order entity [src/Sylius/Behat/Context/Setup/OrderContext.php:98-109]()
- `zone`: Current addressing zone [src/Sylius/Behat/Context/Setup/ZoneContext.php:197-197]()

**Sources:**
- [src/Sylius/Behat/Service/SharedStorageInterface.php:1-30]()
- [src/Sylius/Behat/Context/Setup/ChannelContext.php:40-48]()

---

### Example Factory System

Sylius utilizes "Example Factories" to simplify the creation of complex entities with valid default data. These factories often use `Faker` to generate random values and `OptionsResolver` to handle optional overrides.

### Example Factory Hierarchy
```mermaid
graph TB
    subgraph "Example Factory Pattern"
        ExampleFactoryInterface["ExampleFactoryInterface&lt;T&gt;<br/>create(array options): T"]
        
        ChannelExampleFactory["ChannelExampleFactory<br/>create()<br/>configureOptions()"]
        ProductExampleFactory["ProductExampleFactory<br/>create()<br/>createVariants()"]
        OrderExampleFactory["OrderExampleFactory<br/>create()<br/>fulfillOrder()"]
        ShippingMethodExampleFactory["ShippingMethodExampleFactory<br/>create()"]
        
        ExampleFactoryInterface -.-> ChannelExampleFactory
        ExampleFactoryInterface -.-> ProductExampleFactory
        ExampleFactoryInterface -.-> OrderExampleFactory
        ExampleFactoryInterface -.-> ShippingMethodExampleFactory
    end
    
    subgraph "Context Usage"
        ChannelContext["ChannelContext"]
        ShippingContext["ShippingContext"]
    end
    
    ChannelContext --> ChannelExampleFactory
    ShippingContext --> ShippingMethodExampleFactory
```

**Implementation Detail**: `ProductExampleFactory` orchestrates the creation of a product along with its translations, variants, images, and taxon associations in a single `create()` call [src/Sylius/Bundle/CoreBundle/Fixture/Factory/ProductExampleFactory.php:94-113]().

**Sources:**
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/ChannelExampleFactory.php:36-63]()
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/ProductExampleFactory.php:50-92]()
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/OrderExampleFactory.php:47-83]()

---

## Data Management Workflows

### Channel and Zone Setup

Channels are the foundation of most test data. The `ChannelContext` uses specialized factories like `DefaultChannelFactory` to set up the environment.

**Workflow**:
1. **Create**: The context calls `defaultChannelFactory->create()` [src/Sylius/Behat/Context/Setup/ChannelContext.php:94-94]().
2. **Store**: The resulting channel is saved to `SharedStorage` [src/Sylius/Behat/Context/Setup/ChannelContext.php:97-97]().
3. **Persist**: The factory typically handles the initial persistence, or the context uses a `channelManager` to flush changes [src/Sylius/Behat/Context/Setup/ChannelContext.php:68-68]().

**Sources:**
- [src/Sylius/Behat/Context/Setup/ChannelContext.php:33-48]()
- [src/Sylius/Behat/Context/Setup/ZoneContext.php:181-190]()

### Order Creation and Fulfillment

Orders are complex entities requiring interaction with products, customers, and state machines. `OrderExampleFactory` handles the heavy lifting of generating items and completing checkout steps.

**Order Setup Steps**:
1. **Instantiate**: Create order via `orderFactory->createNew()` [src/Sylius/Bundle/CoreBundle/Fixture/Factory/OrderExampleFactory.php:139-139]().
2. **Populate**: Set channel, customer, currency, and locale [src/Sylius/Bundle/CoreBundle/Fixture/Factory/OrderExampleFactory.php:140-144]().
3. **Generate Items**: Randomly select products and add them to the order [src/Sylius/Bundle/CoreBundle/Fixture/Factory/OrderExampleFactory.php:146-146]().
4. **Checkout**: Apply shipping and payment methods [src/Sylius/Bundle/CoreBundle/Fixture/Factory/OrderExampleFactory.php:148-150]().
5. **State Transition**: If `fulfilled` is requested, the factory calls `fulfillOrder()` which triggers state machine transitions for payment and shipment [src/Sylius/Bundle/CoreBundle/Fixture/Factory/OrderExampleFactory.php:99-101]().

**Sources:**
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/OrderExampleFactory.php:85-104]()
- [src/Sylius/Bundle/CoreBundle/Fixture/OrderFixture.php:37-54]()

---

## State Machine Manipulation

In tests, entities often need to be moved to specific states (e.g., a "Paid" order or a "Shipped" shipment). This is achieved by injecting the `StateMachineInterface` into contexts or factories.

| Graph | Transition | Purpose |
|-------|------------|---------|
| `OrderCheckoutTransitions::GRAPH` | `TRANSITION_COMPLETE` | Finalize the checkout process [src/Sylius/Bundle/CoreBundle/Fixture/Factory/OrderExampleFactory.php:150-150]() |
| `PaymentTransitions::GRAPH` | `TRANSITION_COMPLETE` | Mark a payment as completed |
| `ShipmentTransitions::GRAPH` | `TRANSITION_SHIP` | Mark a shipment as shipped |

**Example**: In `OrderExampleFactory`, the checkout is completed using the state machine abstraction [src/Sylius/Bundle/CoreBundle/Fixture/Factory/OrderExampleFactory.php:150-150]().

**Sources:**
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/OrderExampleFactory.php:76-76]()
- [src/Sylius/Component/Core/OrderCheckoutTransitions.php:1-30]()

---

## Repository and Persistence

Setup contexts use Doctrine `ObjectManager` and Sylius Repositories to persist and manage the lifecycle of test entities.

**Common Patterns**:
- **Adding**: `repository->add($entity)` is used to persist new test data [src/Sylius/Behat/Context/Setup/ZoneContext.php:198-198]().
- **Removing**: `repository->remove($entity)` is used to clean up or simulate deletions [src/Sylius/Behat/Context/Setup/ChannelContext.php:153-153]().
- **Flushing**: `objectManager->flush()` is called to synchronize the in-memory state with the database [src/Sylius/Behat/Context/Setup/ChannelContext.php:55-55]().

**Sources:**
- [src/Sylius/Behat/Context/Setup/ChannelContext.php:44-46]()
- [src/Sylius/Behat/Context/Setup/ZoneContext.php:41-46]()
- [src/Sylius/Behat/Context/Setup/ShippingContext.php:48-53]()

---

## Summary Table: Key Setup Contexts

| Context Class | Responsibility | Key Service Dependencies |
|---------------|----------------|--------------------------|
| `ChannelContext` | Store channels, locales, and currencies | `unitedStatesChannelFactory`, `defaultChannelFactory` |
| `ShippingContext` | Shipping methods and rules | `shippingMethodExampleFactory`, `shippingMethodRepository` |
| `ZoneContext` | Countries, provinces, and zones | `zoneFactory`, `zoneRepository` |
| `ShopSecurityContext` | Customer login and sessions | `securityService` |
| `AdminSecurityContext` | Administrator login | `securityService` |

**Sources:**
- [src/Sylius/Behat/Context/Setup/ChannelContext.php:33-48]()
- [src/Sylius/Behat/Context/Setup/ShippingContext.php:39-54]()
- [src/Sylius/Behat/Context/Setup/ZoneContext.php:33-47]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/routes/sylius_api.yaml](config/routes/sylius_api.yaml)

</details>



This guide provides practical guidance for developers working with or extending the Sylius e-commerce platform. It covers environment setup, configuration patterns, extension points, and the CI/CD infrastructure.

Sylius is built on **Symfony 6.4/7.2** and requires **PHP 8.2+**. It utilizes a monorepo structure where business logic is separated into decoupled Components and Symfony integration is handled via Bundles.

## 7.1 Installation & Setup

Sylius supports multiple installation methods, with Docker being the recommended approach for a consistent development environment.

### Environment Architecture
The development environment orchestrates several containers to provide a full e-commerce stack.

```mermaid
graph TD
    subgraph "Docker Development Stack"
        PHP["php (PHP-FPM 8.2+)"]
        NGINX["nginx (Web Server)"]
        DB["mysql (Database)"]
        MAIL["mailhog (Email Testing)"]
        NODE["node (Asset Compilation)"]
    end

    USER["Developer"] -- "HTTP :80" --> NGINX
    NGINX -- "FastCGI" --> PHP
    PHP -- "PDO" --> DB
    PHP -- "SMTP" --> MAIL
    NODE -- "Yarn/Encore" --> PHP
```

*   **Docker:** Uses `.docker/` configurations and `docker-compose.yml` to define services.
*   **Composer:** Primary dependency manager for PHP packages.
*   **Yarn/Webpack Encore:** Manages frontend assets for Admin and Shop bundles.
*   **Bunnyshell:** Used for ephemeral preview environments in PRs.

For detailed instructions, see [Installation & Setup](#7.1).

Sources: [docker-compose.yml:1-50](), [composer.json:1-20]()

## 7.2 Configuration System

Sylius leverages Symfony's flexible configuration system, using a hierarchy of YAML and XML files to manage bundle settings, security, and routing.

### Routing Configuration
The API routing is prefixed and imported from the `SyliusApiBundle`.

```yaml
sylius_api:
    resource: "@SyliusApiBundle/Resources/config/routing.yml"
    prefix: "%sylius.security.api_route%"
```

*   **Bundle Configs:** Located in `src/Sylius/Bundle/*/Resources/config/`.
*   **App Configs:** Located in `config/packages/`.
*   **Environment Overrides:** Managed via `.env` files and `config/packages/{env}/`.

For details on the configuration processing and parameters, see [Configuration System](#7.2).

Sources: [config/routes/sylius_api.yaml:1-4](), [config/bundles.php:1-30]()

## 7.3 Extending Sylius

Sylius is designed for extensibility. Developers can customize almost every part of the system without modifying core files.

### Extension Strategies
| Strategy | Use Case | Code Entity |
| :--- | :--- | :--- |
| **Service Decoration** | Modify or wrap existing service logic | `Symfony\Component\DependencyInjection\Compiler\CompilerPassInterface` |
| **Event Listeners** | Hook into the lifecycle of orders or products | `Symfony\Component\EventDispatcher\EventSubscriberInterface` |
| **Resource Overriding** | Change the model class for an entity | `sylius_resource.resources` configuration |
| **Grid Customization** | Add columns or filters to admin tables | `sylius_grid.grids` configuration |

For a deep dive into plugin development and decoration patterns, see [Extending Sylius](#7.3).

Sources: [src/Sylius/Bundle/ResourceBundle/Resources/config/services.xml:1-50]()

## 7.4 CI/CD Pipeline

The project uses **GitHub Actions** for continuous integration, ensuring code quality through a rigorous matrix of tests and static analysis.

### CI Workflow Mapping
The pipeline associates specific checks with the codebase to prevent regressions.

```mermaid
graph LR
    subgraph "GitHub Actions Pipeline"
        STATIC["Static Analysis (PHPStan)"]
        SPEC["Specs (PHPSpec)"]
        UNIT["Unit Tests (PHPUnit)"]
        BEHAT["BDD Tests (Behat)"]
    end

    SRC["src/Sylius/Component"] --> SPEC
    SRC["src/Sylius/Bundle"] --> UNIT
    SRC --> STATIC
    APP["Features/"] --> BEHAT
```

*   **Matrix:** Tests are run against MySQL, MariaDB, and PostgreSQL.
*   **Quality Gates:** Includes PHPStan (Level 8+), Psalm, and ECS for coding standards.
*   **Bunnyshell:** Automatically deploys a "Preview Environment" for each Pull Request.

For details on workflow definitions and test suites, see [CI/CD Pipeline](#7.4).

Sources: [Makefile:1-100](), [behat.yml.dist:1-50]()

## 7.5 Dependency Management

Sylius is managed as a monorepo. While it appears as one repository, it consists of multiple standalone components and bundles.

*   **Composer:** Manages PHP dependencies and version constraints.
*   **Monorepo Split:** Components (e.g., `Sylius/Component/Order`) can be used independently of the full framework.
*   **Asset Management:** Uses `package.json` and `yarn.lock` for managing JavaScript and CSS dependencies.

For details on conflict resolution and the monorepo structure, see [Dependency Management](#7.5).

Sources: [composer.json:1-150](), [package.json:1-50]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.env.test](.env.test)
- [.env.test_cached](.env.test_cached)
- [.env.test_cached_payum](.env.test_cached_payum)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [behat.dist.php](behat.dist.php)
- [config/encryption/.gitkeep](config/encryption/.gitkeep)
- [config/encryption/test.key](config/encryption/test.key)
- [config/routes/sylius_api.yaml](config/routes/sylius_api.yaml)
- [features/cli/canceling_unpaid_orders.feature.feature](features/cli/canceling_unpaid_orders.feature.feature)
- [features/cli/change_admin_password.feature](features/cli/change_admin_password.feature)
- [src/Sylius/Behat/Context/Cli/CancelUnpaidOrdersContext.php](src/Sylius/Behat/Context/Cli/CancelUnpaidOrdersContext.php)
- [src/Sylius/Behat/Context/Cli/ChangeAdminPasswordContext.php](src/Sylius/Behat/Context/Cli/ChangeAdminPasswordContext.php)
- [src/Sylius/Behat/Context/Cli/InstallerContext.php](src/Sylius/Behat/Context/Cli/InstallerContext.php)
- [src/Sylius/Behat/Resources/config/suites.php](src/Sylius/Behat/Resources/config/suites.php)
- [src/Sylius/Behat/Resources/config/suites/cli.php](src/Sylius/Behat/Resources/config/suites/cli.php)
- [src/Sylius/Behat/Resources/config/suites/cli/canceling_unpaid_orders.php](src/Sylius/Behat/Resources/config/suites/cli/canceling_unpaid_orders.php)
- [src/Sylius/Behat/Resources/config/suites/cli/change_admin_password.php](src/Sylius/Behat/Resources/config/suites/cli/change_admin_password.php)
- [src/Sylius/Behat/Resources/config/suites/cli/installer.php](src/Sylius/Behat/Resources/config/suites/cli/installer.php)
- [src/Sylius/Behat/Resources/config/suites/domain.php](src/Sylius/Behat/Resources/config/suites/domain.php)
- [src/Sylius/Bundle/AdminBundle/Exception/CreateAdminUserFailedException.php](src/Sylius/Bundle/AdminBundle/Exception/CreateAdminUserFailedException.php)
- [src/Sylius/Bundle/CoreBundle/Installer/Checker/CommandDirectoryChecker.php](src/Sylius/Bundle/CoreBundle/Installer/Checker/CommandDirectoryChecker.php)
- [src/Sylius/Bundle/CoreBundle/test/.env](src/Sylius/Bundle/CoreBundle/test/.env)

</details>



This page documents the installation process, system requirements, and initial configuration needed to set up a Sylius application. It covers dependency installation via Composer, database configuration, Docker-based development, and CLI-based initialization.

---

## System Requirements

Sylius requires specific PHP extensions and versions to function properly. The platform is built on Symfony and requires a compatible environment.

### Required PHP Version and Extensions

| Requirement | Version/Status | Purpose |
|------------|----------------|---------|
| **PHP** | `^8.2` | Core runtime |
| **Symfony** | `^6.4` or `^7.2` | Framework foundation |
| **ext-intl** | Required | Internationalization |
| **ext-gd** | Required | Image processing |
| **ext-exif** | Required | Image metadata |
| **ext-fileinfo** | Required | File type detection |

The version constraint is defined as `"php": "^8.2"` in [composer.json:23]().

### Database Support

Sylius uses Doctrine ORM with support for:
- MySQL 5.7+
- PostgreSQL 9.6+
- MariaDB 10.2+

The default connection URL is defined in the environment configuration at [.env:27]().

**Sources:** [composer.json:22-33](), [.env:27](), [README.md:21]()

---

## Installation via Composer

Sylius is distributed as a Composer package and follows standard Symfony installation practices.

### Installation Diagram

```mermaid
graph TB
    ComposerInstall["composer create-project sylius/sylius-standard"]
    VendorDir["vendor/ directory"]
    AutoloadGeneration["PSR-4 Autoloading<br/>Sylius\\Bundle\\<br/>Sylius\\Component\\"]
    PostInstallScripts["Post-install Scripts"]
    CacheClear["bin/console cache:clear"]
    
    ComposerInstall --> VendorDir
    ComposerInstall --> AutoloadGeneration
    ComposerInstall --> PostInstallScripts
    PostInstallScripts --> CacheClear
    
    subgraph "Autoload Namespaces"
        AutoloadGeneration --> BundleNS["Sylius\\Bundle\\*"]
        AutoloadGeneration --> ComponentNS["Sylius\\Component\\*"]
    end
```

### PSR-4 Autoloading Configuration

The monorepo structure maps namespaces to specific source directories:

```json
"autoload": {
    "psr-4": {
        "Sylius\\Abstraction\\StateMachine\\": "src/Sylius/Abstraction/StateMachine/src",
        "Sylius\\Behat\\": "src/Sylius/Behat/",
        "Sylius\\Bundle\\": "src/Sylius/Bundle/",
        "Sylius\\Component\\": "src/Sylius/Component/"
    }
}
```

This configuration at [composer.json:270-276]() allows the application to resolve all Sylius internal packages.

**Sources:** [composer.json:270-276](), [README.md:18-21]()

---

## Environment Configuration

Sylius uses Symfony's `.env` system for infrastructure-related configuration.

### Environment File Hierarchy

| File | Role | Committed |
|------|------|-----------|
| `.env` | Default values | Yes |
| `.env.local` | Local overrides | No |
| `.env.test` | Test environment defaults | Yes |
| `.env.test_cached` | Cached test environment | Yes |

The `.gitignore` file ensures local secrets are not committed at [.gitignore:35-37]().

### Key Environment Variables

| Variable | Default Value | File |
|----------|---------------|------|
| `APP_ENV` | `dev` | [.env:17]() |
| `DATABASE_URL` | `mysql://root@127.0.0.1/sylius_%kernel.environment%` | [.env:27]() |
| `JWT_SECRET_KEY` | `%kernel.project_dir%/config/jwt/private.pem` | [.env:30]() |
| `SYLIUS_MESSENGER_TRANSPORT_MAIN_DSN` | `doctrine://default` | [.env:36]() |

**Sources:** [.env:1-49](), [.env.test:1-24](), [.gitignore:35-37]()

---

## Docker-based Development

Sylius provides a pre-configured Docker environment for development, located in the `.docker/` directory (not explicitly shown in snippets but referenced in setup).

### Preview Environments with Bunnyshell

The codebase includes integration for ephemeral preview environments via Bunnyshell, defined in the `.bunnyshell/` directory. This allows developers to spin up a full stack (PHP, Webserver, Database, Cache) for every Pull Request.

**Sources:** [README.md:18-23](), [7.4 CI/CD Pipeline]()

---

## CLI-based Setup & Initialization

Sylius provides several interactive and non-interactive commands to initialize the system.

### The Installer Flow

The `sylius:install:setup` command orchestrates the initial configuration of the shop.

```mermaid
graph TD
    "bin/console sylius:install:setup" --> "Sylius\\Bundle\\CoreBundle\\Installer\\Setup\\CurrencySetup"
    "Sylius\\Bundle\\CoreBundle\\Installer\\Setup\\CurrencySetup" --> "Sylius\\Bundle\\CoreBundle\\Installer\\Setup\\LocaleSetup"
    "Sylius\\Bundle\\CoreBundle\\Installer\\Setup\\LocaleSetup" --> "Sylius\\Bundle\\CoreBundle\\Installer\\Setup\\ChannelSetup"
    "Sylius\\Bundle\\CoreBundle\\Installer\\Setup\\ChannelSetup" --> "AdminUserCreation"
```

### Key Installation Commands

| Command | Class | Purpose |
|---------|-------|---------|
| `sylius:install:setup` | `SetupCommand` | Interactive setup of currency, locale, and admin user. |
| `sylius:install:sample-data` | `InstallSampleDataCommand` | Loads fixtures and images for testing. |
| `sylius:cancel-unpaid-orders` | `CancelUnpaidOrdersCommand` | CLI utility to clean up expired orders. |
| `sylius:admin-user:change-password` | `ChangeAdminPasswordCommand` | Resets admin credentials via terminal. |

### Command Directory Checker

Before running installation commands, the `CommandDirectoryChecker` ensures that the environment is writable:

```php
public function ensureDirectoryIsWritable(string $directory, OutputInterface $output): void
{
    if (is_writable($directory)) {
        return;
    }
    // ... logic to chmod 0755 ...
}
```

This utility at [src/Sylius/Bundle/CoreBundle/Installer/Checker/CommandDirectoryChecker.php:51-72]() prevents runtime errors during asset or media generation.

**Sources:** [src/Sylius/Behat/Context/Cli/InstallerContext.php:73-101](), [src/Sylius/Bundle/CoreBundle/Installer/Checker/CommandDirectoryChecker.php:28-72](), [src/Sylius/Behat/Context/Cli/CancelUnpaidOrdersContext.php:28-48](), [src/Sylius/Behat/Context/Cli/ChangeAdminPasswordContext.php:33-77]()

---

## Testing Setup

The testing infrastructure requires specific configurations for Behat and PHPUnit.

### Behat Configuration

Behat is configured via `behat.dist.php` and organized into suites:

```php
return (new Config())
    ->import('src/Sylius/Behat/Resources/config/suites.php')
    ->withProfile(
        (new Profile('default'))
        ->withExtension(new Extension(MinkExtension::class, [
            'base_url' => 'http://127.0.0.1:8080/',
            'default_session' => 'symfony',
            'javascript_session' => 'panther',
        ]))
    );
```

The suites are separated by concern (API, CLI, Domain, Hybrid, UI) as defined in [src/Sylius/Behat/Resources/config/suites.php:16-24]().

### Test Database and Cache

When running tests, Sylius uses dedicated environment files:
- `.env.test`: Sets `SYLIUS_MESSENGER_TRANSPORT_MAIN_DSN=sync://` to ensure synchronous execution during tests [ .env.test:13-19]().
- `.env.test_cached`: Similar to `.env.test` but optimized for CI pipelines [.env.test_cached:1-25]().

**Sources:** [behat.dist.php:29-108](), [src/Sylius/Behat/Resources/config/suites.php:1-24](), [.env.test:1-24](), [.env.test_cached:1-25]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UPGRADE-API-2.0.md](UPGRADE-API-2.0.md)
- [config/bundles.php](config/bundles.php)
- [config/packages/security.yaml](config/packages/security.yaml)
- [src/Sylius/Behat/Client/ApiPlatformSecurityClient.php](src/Sylius/Behat/Client/ApiPlatformSecurityClient.php)
- [src/Sylius/Bundle/AdminBundle/test/config/bundles.php](src/Sylius/Bundle/AdminBundle/test/config/bundles.php)
- [src/Sylius/Bundle/ApiBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/ApiBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/ApiBundle/DependencyInjection/SyliusApiExtension.php](src/Sylius/Bundle/ApiBundle/DependencyInjection/SyliusApiExtension.php)
- [src/Sylius/Bundle/ApiBundle/EventSubscriber/KernelRequestEventSubscriber.php](src/Sylius/Bundle/ApiBundle/EventSubscriber/KernelRequestEventSubscriber.php)
- [src/Sylius/Bundle/ApiBundle/Provider/PathPrefixProvider.php](src/Sylius/Bundle/ApiBundle/Provider/PathPrefixProvider.php)
- [src/Sylius/Bundle/ApiBundle/Provider/PathPrefixProviderInterface.php](src/Sylius/Bundle/ApiBundle/Provider/PathPrefixProviderInterface.php)
- [src/Sylius/Bundle/ApiBundle/Provider/PathPrefixes.php](src/Sylius/Bundle/ApiBundle/Provider/PathPrefixes.php)
- [src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml](src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/routing.yml](src/Sylius/Bundle/ApiBundle/Resources/config/routing.yml)
- [src/Sylius/Bundle/ApiBundle/fixtures/.gitignore](src/Sylius/Bundle/ApiBundle/fixtures/.gitignore)
- [src/Sylius/Bundle/ApiBundle/tests/Application/config/bundles.php](src/Sylius/Bundle/ApiBundle/tests/Application/config/bundles.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionApplicatorCriteria.php](src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionApplicatorCriteria.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionPriceCalculator.php](src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionPriceCalculator.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsEntityObserver.php](src/Sylius/Bundle/CoreBundle/Attribute/AsEntityObserver.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemUnitsTaxesApplicator.php](src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemUnitsTaxesApplicator.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemsTaxesApplicator.php](src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemsTaxesApplicator.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsProductVariantMapProvider.php](src/Sylius/Bundle/CoreBundle/Attribute/AsProductVariantMapProvider.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsTaxCalculationStrategy.php](src/Sylius/Bundle/CoreBundle/Attribute/AsTaxCalculationStrategy.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsUriBasedSectionResolver.php](src/Sylius/Bundle/CoreBundle/Attribute/AsUriBasedSectionResolver.php)
- [src/Sylius/Bundle/CoreBundle/DependencyInjection/Compiler/CheckStatisticsOrdersTotalsProviderTypePass.php](src/Sylius/Bundle/CoreBundle/DependencyInjection/Compiler/CheckStatisticsOrdersTotalsProviderTypePass.php)
- [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php](src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml](src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius.yml](src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius.yml)
- [src/Sylius/Bundle/CoreBundle/Validator/Constraints/AllowedImageMimeTypesValidator.php](src/Sylius/Bundle/CoreBundle/Validator/Constraints/AllowedImageMimeTypesValidator.php)
- [src/Sylius/Bundle/CoreBundle/test/config/bundles.php](src/Sylius/Bundle/CoreBundle/test/config/bundles.php)
- [src/Sylius/Bundle/CurrencyBundle/DependencyInjection/SyliusCurrencyExtension.php](src/Sylius/Bundle/CurrencyBundle/DependencyInjection/SyliusCurrencyExtension.php)
- [src/Sylius/Bundle/CurrencyBundle/Form/Type/CurrencyChoiceType.php](src/Sylius/Bundle/CurrencyBundle/Form/Type/CurrencyChoiceType.php)
- [src/Sylius/Bundle/CurrencyBundle/Resources/config/services.php](src/Sylius/Bundle/CurrencyBundle/Resources/config/services.php)
- [src/Sylius/Bundle/CurrencyBundle/Resources/config/services/form.php](src/Sylius/Bundle/CurrencyBundle/Resources/config/services/form.php)
- [src/Sylius/Bundle/CurrencyBundle/Resources/config/services/integrations/doctrine/orm.php](src/Sylius/Bundle/CurrencyBundle/Resources/config/services/integrations/doctrine/orm.php)
- [symfony.lock](symfony.lock)

</details>



## Purpose and Scope

This page documents Sylius's configuration system, explaining how YAML, XML, and PHP configuration files are organized, loaded, and processed across the application and bundle layers. It covers the configuration hierarchy, bundle extension mechanics, service definition patterns, and the flow from configuration files to the Symfony service container.

For information about individual bundle configurations and their domain-specific options, see [Bundle System](#2.1). For service container usage and dependency injection patterns, see [Service Configuration](#2.2).

---

## Configuration Architecture Overview

Sylius uses a hierarchical configuration system built on Symfony's configuration component. Configuration flows from application-level settings through bundle extensions into the service container.

### Configuration Flow Diagram

Title: Configuration Processing Pipeline
```mermaid
graph TB
    subgraph "Application_Layer"
        AppConfig["config/packages/*.yaml<br/>Application Configuration"]
        EnvConfig["config/packages/{env}/*.yaml<br/>Environment Overrides"]
        BundleReg["config/bundles.php<br/>Bundle Registration"]
    end
    
    subgraph "Bundle_Configuration_Layer"
        CoreConfig["@SyliusCoreBundle/Resources/config/app/<br/>Bundle Defaults"]
        BundleConfigs["Individual Bundle Configs<br/>sylius_*.yml"]
        ServiceDefs["services.php<br/>Service Definitions"]
    end
    
    subgraph "Processing_Layer"
        Extension["SyliusCoreExtension<br/>Extension Class"]
        ConfigTree["Configuration.php<br/>Configuration Tree"]
        CompilerPasses["Compiler Passes<br/>Process Container"]
    end
    
    subgraph "Runtime_Container"
        Container["Symfony Service Container<br/>Compiled Services"]
        Parameters["Container Parameters<br/>sylius_core.*"]
    end
    
    AppConfig --> Extension
    EnvConfig --> Extension
    BundleReg --> Extension
    CoreConfig --> Extension
    BundleConfigs --> Extension
    
    Extension --> ConfigTree
    ConfigTree --> Extension
    Extension --> ServiceDefs
    ServiceDefs --> CompilerPasses
    Extension --> CompilerPasses
    
    CompilerPasses --> Container
    Extension --> Parameters
    Parameters --> Container
```

**Sources:** [config/bundles.php:1-63](), [src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius.yml:1-20](), [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:58-100]()

---

## Configuration File Hierarchy

Sylius organizes configuration files in a specific hierarchy that determines loading order and override precedence.

### Application-Level Configuration

Located in `config/packages/`, these files contain application-specific settings that override bundle defaults.

| File Pattern | Purpose | Example |
|--------------|---------|---------|
| `config/packages/*.yaml` | General configuration | `doctrine.yaml`, `api_platform.yaml` |
| `config/packages/{env}/*.yaml` | Environment-specific overrides | `config/packages/prod/doctrine.yaml` |
| `config/routes/*.yaml` | Routing configuration | `api_platform.yaml`, `sylius_shop.yaml` |

### Bundle-Level Configuration

Bundles provide default configurations in their `Resources/config/` directories. The `SyliusCoreBundle` acts as a central aggregator for all other Sylius bundles.

**Configuration Aggregation Pattern:**

Title: Sylius Configuration Aggregator
```mermaid
graph LR
    SyliusYml["sylius.yml<br/>Aggregator"]
    
    Addressing["sylius_addressing.yml"]
    Channel["sylius_channel.yml"]
    Inventory["sylius_inventory.yml"]
    Order["sylius_order.yml"]
    Product["sylius_product.yml"]
    Payment["sylius_payment.yml"]
    MoreBundles["+ 12 more bundles..."]
    
    SyliusYml --> Addressing
    SyliusYml --> Channel
    SyliusYml --> Inventory
    SyliusYml --> Order
    SyliusYml --> Product
    SyliusYml --> Payment
    SyliusYml --> MoreBundles
```

**Sources:** [src/Sylius/Bundle/CoreBundle/Resources/config/app/sylius.yml:1-20](), [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml:1-114]()

---

## Bundle Extension System

Each Sylius bundle provides an Extension class that processes configuration and registers services. The `SyliusCoreExtension` serves as the primary integration point.

### Extension Class Mechanics

The `SyliusCoreExtension` implements `PrependExtensionInterface` to allow it to modify the configuration of other bundles before they are loaded.

Title: Extension Lifecycle and Methods
```mermaid
graph TB
    Extension["SyliusCoreExtension"]
    
    LoadMethod["load(array configs, ContainerBuilder)<br/>- Process configuration<br/>- Load service files<br/>- Set parameters"]
    
    PrependMethod["prepend(ContainerBuilder)<br/>- Modify other bundle configs<br/>- Set default drivers<br/>- Configure migrations"]
    
    ConfigTree["getConfiguration()<br/>Returns Configuration instance"]
    
    Extension --> LoadMethod
    Extension --> PrependMethod
    Extension --> ConfigTree
    
    LoadMethod --> PhpLoader["PhpFileLoader<br/>Load services.php"]
    LoadMethod --> Parameters["Container Parameters<br/>sylius_core.*"]
    
    PrependMethod --> OtherBundles["Prepend to:<br/>- sylius_addressing<br/>- hwi_oauth<br/>- doctrine_migrations"]
```

**Key Extension Operations:**

1.  **Processing Configuration:** The `load()` method uses `processConfiguration()` to merge and validate the provided configuration array against the `Configuration` tree [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:60-60]().
2.  **Service Loading:** It uses a `PhpFileLoader` to load service definitions from `services.php` and driver-specific integrations [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:61-67]().
3.  **Resource Registration:** It registers domain resources (entities, factories, repositories) using `registerResources()` [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:65-65]().
4.  **Parameter Injection:** Configuration values are converted into container parameters, such as `sylius_core.order_token_length` [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:73-73]().
5.  **Autoconfiguration:** It registers PHP 8 attributes for automatic service tagging via `registerAutoconfiguration()` [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:99-99]().

**Sources:** [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:33-100]()

---

## Configuration Tree Definition

The `Configuration` class defines the structure, default values, and validation rules for bundle configuration.

### Configuration Options Map

Title: SyliusCore Configuration Tree
```mermaid
graph TB
    Root["sylius_core configuration root"]
    
    Driver["driver: doctrine_orm<br/>Database driver selection"]
    Shipping["shipping_address_based_taxation: false<br/>Tax calculation strategy"]
    Token["order_token_length: 64<br/>Order token size (1-255)"]
    
    CatalogPromo["catalog_promotions:<br/>batch_size: 100"]
    PriceHistory["price_history:<br/>batch_size: 100"]
    
    Filesystem["filesystem:<br/>adapter: default|flysystem"]
    Images["allowed_images_mime_types:<br/>- image/jpeg, image/png, etc"]
    
    Checkout["checkout:<br/>payment.allowed_states:<br/>- new, cart"]
    
    OrderStats["orders_statistics:<br/>intervals_map:<br/>day/month/year"]
    
    Resources["resources:<br/>- product_image<br/>- avatar_image<br/>- taxon_image<br/>- channel_pricing"]
    
    Root --> Driver
    Root --> Shipping
    Root --> Token
    Root --> CatalogPromo
    Root --> PriceHistory
    Root --> Filesystem
    Root --> Images
    Root --> Checkout
    Root --> OrderStats
    Root --> Resources
```

### Common Parameters

The following parameters are extracted from configuration and made available in the service container:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `sylius_core.order_token_length` | `64` | Length of the generated order token [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php:66-66]() |
| `sylius_core.catalog_promotions.batch_size` | `100` | Processing batch size for catalog promotions [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php:103-103]() |
| `sylius_core.allowed_images_mime_types` | `['image/jpeg', 'image/png', 'image/gif', 'image/webp']` | Allowed MIME types for uploaded images [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php:137-137]() |
| `sylius_core.checkout.payment.allowed_states` | `['new', 'cart']` | States where payment can be processed [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php:147-147]() |

**Sources:** [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php:46-150](), [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:71-79]()

---

## Service Tagging and Autoconfiguration

Sylius uses PHP 8 attributes to automatically register and tag services, reducing the need for manual XML/YAML service definitions.

### Autoconfiguration Attributes

The `SyliusCoreExtension` uses `registerAttributeForAutoconfiguration()` to detect specific attributes and apply corresponding tags.

| Attribute Class | Service Tag | Purpose |
|----------------|-------------|---------|
| `AsCatalogPromotionApplicatorCriteria` | `sylius.catalog_promotion.applicator_criteria` | Criteria for applying catalog promotions [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:150-153]() |
| `AsCatalogPromotionPriceCalculator` | `sylius.catalog_promotion.price_calculator` | Custom price calculation logic [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:157-160]() |
| `AsEntityObserver` | `sylius.entity_observer` | Observes entity lifecycle changes [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:167-170]() |
| `AsTaxCalculationStrategy` | `sylius.taxation.calculation_strategy` | Strategy for tax calculation [src/Sylius/Bundle/CoreBundle/Attribute/AsTaxCalculationStrategy.php:14-22]() |
| `AsUriBasedSectionResolver` | `sylius.uri_based_section_resolver` | Resolves the application section (Admin/Shop) from URI [src/Sylius/Bundle/CoreBundle/Attribute/AsUriBasedSectionResolver.php:14-22]() |

**Sources:** [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:148-175](), [src/Sylius/Bundle/CoreBundle/Attribute/AsTaxCalculationStrategy.php:14-22]()

---

## API Configuration System

The `SyliusApiBundle` integrates with API Platform and LexikJWTAuthenticationBundle to provide a headless e-commerce interface.

### API Specific Configuration

Title: API Configuration Hierarchy
```mermaid
graph TB
    ApiConfig["src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml"]
    
    Parameters["Parameters:<br/>sylius.security.api_route: /api/v2<br/>sylius.security.api_admin_route: /api/v2/admin<br/>sylius.security.api_shop_route: /api/v2/shop"]
    
    ApiPlatform["api_platform:<br/>formats: jsonld, json<br/>patch_formats: json (merge-patch+json)"]
    
    Security["lexik_jwt_authentication:<br/>check_path: /api/v2/administrators/token"]
    
    ApiConfig --> Parameters
    ApiConfig --> ApiPlatform
    ApiConfig --> Security
```

**Key API Parameters:**
- `sylius.security.api_route`: The base path for all API operations, defaulting to `/api/v2` [src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml:12-12]().
- `sylius.api.authorization_header`: Configurable header for JWT tokens, defaulting to `Authorization` [src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml:5-6]().

**Sources:** [src/Sylius/Bundle/ApiBundle/Resources/config/app/config.yaml:1-90](), [src/Sylius/Bundle/ApiBundle/DependencyInjection/Configuration.php:20-69]()

---

## Security Configuration

The security system is configured via `config/packages/security.yaml`, defining firewalls and access controls for different application sections.

### Firewall Configuration

Title: Firewall and Security Mapping
```mermaid
graph LR
    Firewall_Admin["admin firewall<br/>pattern: ^/admin"]
    Firewall_Shop["shop firewall<br/>pattern: ^/"]
    Firewall_ApiAdmin["api_admin firewall<br/>pattern: ^/api/v2/admin"]
    Firewall_ApiShop["api_shop firewall<br/>pattern: ^/api/v2/shop"]
    
    Provider_Admin["sylius_admin_user_provider"]
    Provider_Shop["sylius_shop_user_provider"]
    
    Firewall_Admin --> Provider_Admin
    Firewall_ApiAdmin --> Provider_Admin
    Firewall_Shop --> Provider_Shop
    Firewall_ApiShop --> Provider_Shop
```

**Security Features:**
- **Password Hashing:** Uses `argon2i` for `UserInterface` implementations [config/packages/security.yaml:12-13]().
- **Stateless API:** API firewalls (`api_admin`, `api_shop`) are marked as `stateless: true` and use `jwt` for authentication [config/packages/security.yaml:50-58]().
- **Access Control:** Restricts paths based on roles, such as `ROLE_ADMINISTRATION_ACCESS` for the admin panel [config/packages/security.yaml:122-122]().

**Sources:** [config/packages/security.yaml:1-131]()

---

## Symfony Flex and Recipes

Sylius relies on Symfony Flex to automate the configuration of standard bundles via recipes. These recipes generate initial configuration files in `config/packages/` during package installation.

**Example Recipe Managed Bundles:**
- `api-platform/symfony`: Generates `config/packages/api_platform.yaml` [symfony.lock:8-21]().
- `doctrine/doctrine-bundle`: Generates `config/packages/doctrine.yaml` [symfony.lock:85-99]().
- `league/flysystem-bundle`: Generates `config/packages/flysystem.yaml` [symfony.lock:227-239]().

**Sources:** [symfony.lock:1-260]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.docker/dev/Dockerfile](.docker/dev/Dockerfile)
- [.docker/dev/php.ini](.docker/dev/php.ini)
- [.docker/test/Dockerfile](.docker/test/Dockerfile)
- [.docker/test/php.ini](.docker/test/php.ini)
- [.editorconfig](.editorconfig)
- [.env](.env)
- [.env.test](.env.test)
- [.env.test_cached](.env.test_cached)
- [.env.test_cached_payum](.env.test_cached_payum)
- [.gitattributes](.gitattributes)
- [.github/workflows/auto-merge.yaml](.github/workflows/auto-merge.yaml)
- [.github/workflows/ci__full_1_14.yaml](.github/workflows/ci__full_1_14.yaml)
- [.github/workflows/ci__full_2_1.yaml](.github/workflows/ci__full_2_1.yaml)
- [.github/workflows/ci__full_2_2.yaml](.github/workflows/ci__full_2_2.yaml)
- [.github/workflows/ci__minimal.yaml](.github/workflows/ci__minimal.yaml)
- [.github/workflows/ci_e2e-mariadb.yaml](.github/workflows/ci_e2e-mariadb.yaml)
- [.github/workflows/ci_e2e-mysql.yaml](.github/workflows/ci_e2e-mysql.yaml)
- [.github/workflows/ci_e2e-pgsql.yaml](.github/workflows/ci_e2e-pgsql.yaml)
- [.github/workflows/ci_e2e-unstable.yaml](.github/workflows/ci_e2e-unstable.yaml)
- [.github/workflows/ci_frontend.yaml](.github/workflows/ci_frontend.yaml)
- [.github/workflows/ci_js.yaml](.github/workflows/ci_js.yaml)
- [.github/workflows/ci_packages-unstable.yaml](.github/workflows/ci_packages-unstable.yaml)
- [.github/workflows/ci_packages.yaml](.github/workflows/ci_packages.yaml)
- [.github/workflows/ci_static-checks.yaml](.github/workflows/ci_static-checks.yaml)
- [.github/workflows/matrix.json](.github/workflows/matrix.json)
- [.github/workflows/refactor.yaml](.github/workflows/refactor.yaml)
- [.github/workflows/upmerge_pr.yaml](.github/workflows/upmerge_pr.yaml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [config/encryption/.gitkeep](config/encryption/.gitkeep)
- [config/encryption/test.key](config/encryption/test.key)
- [docker-compose.test.yml](docker-compose.test.yml)
- [docker-compose.yml](docker-compose.yml)
- [phparkitect.php](phparkitect.php)
- [src/Sylius/Bundle/ApiBundle/.gitattributes](src/Sylius/Bundle/ApiBundle/.gitattributes)
- [src/Sylius/Bundle/ApiBundle/OpenApi/Documentation/StatisticsDocumentationModifier.php](src/Sylius/Bundle/ApiBundle/OpenApi/Documentation/StatisticsDocumentationModifier.php)
- [src/Sylius/Bundle/CoreBundle/test/.env](src/Sylius/Bundle/CoreBundle/test/.env)
- [src/Sylius/Bundle/UiBundle/.gitattributes](src/Sylius/Bundle/UiBundle/.gitattributes)

</details>



## Purpose and Scope

This document describes the Sylius continuous integration and continuous deployment (CI/CD) infrastructure powered by GitHub Actions. It details the workflow matrix, test execution strategies across different databases (MySQL, MariaDB, PostgreSQL), static analysis checks, frontend builds, and quality gates. 

For information about the testing framework itself (Behat contexts, page objects), see [Testing Framework](). For local development environment setup, see [Installation & Setup]().

## CI/CD Architecture

Sylius utilizes a matrix-based CI approach to ensure compatibility across multiple PHP versions, Symfony versions, and database engines. The pipeline is orchestrated through a set of reusable workflows and a central matrix configuration.

```mermaid
graph TD
    subgraph "Triggers"
        PR["Pull Request"]
        Push["Push to Branch"]
        Dispatch["workflow_dispatch"]
        Schedule["Cron Schedule"]
    end

    subgraph "Orchestration"
        MatrixConfig["matrix.json"]
        MainWorkflow["CI Workflow"]
    end

    subgraph "Execution Matrix"
        Static["Static Analysis"]
        Packages["Package Tests"]
        MySQL["Tests (MySQL)"]
        MariaDB["Tests (MariaDB)"]
        PostgreSQL["Tests (PostgreSQL)"]
        Frontend["Frontend Build"]
    end

    subgraph "Quality Gates"
        PHPStan["PHPStan"]
        PHPSpec["PHPSpec"]
        PHPUnit["PHPUnit"]
        Behat["Behat (CLI/API/UI)"]
        Linter["JS/Twig/Yaml Linters"]
    end

    PR --> MainWorkflow
    Push --> MainWorkflow
    MainWorkflow --> MatrixConfig
    MatrixConfig --> Static
    MatrixConfig --> Packages
    MatrixConfig --> MySQL
    MatrixConfig --> MariaDB
    MatrixConfig --> PostgreSQL
    MatrixConfig --> Frontend

    Static --> PHPStan
    Static --> Linter
    Packages --> PHPSpec
    MySQL --> PHPUnit
    MySQL --> Behat
    MariaDB --> Behat
    PostgreSQL --> Behat
```

**Sources:** [.github/workflows/matrix.json:1-131](), [.github/workflows/ci_e2e-mysql.yaml:1-5]()

## Workflow Matrix Configuration

The CI pipeline is driven by a centralized configuration file `.github/workflows/matrix.json`. This file defines two primary build types: `minimal` and `full`.

### Build Types
- **Minimal:** Used for standard pull requests to provide fast feedback. It tests a subset of supported versions (e.g., PHP 8.4 with Symfony 6.4, PHP 8.5 with Symfony 7.4) [.github/workflows/matrix.json:2-132]().
- **Full:** Executed on main branches or scheduled runs, covering the entire compatibility matrix including multiple PHP versions (8.3, 8.4, 8.5) and database versions [.github/workflows/matrix.json:133-230]().

### Database Matrix
Sylius validates the application against three major database systems:
- **MySQL:** Versions 8.0 and 8.4 [.github/workflows/matrix.json:37-52]().
- **MariaDB:** Versions 10.11 and 11.4 [.github/workflows/matrix.json:19-36]().
- **PostgreSQL:** Versions 15 and 17 [.github/workflows/matrix.json:101-114]().

**Sources:** [.github/workflows/matrix.json:1-230]()

## Pipeline Stages and Quality Gates

### 1. Static Analysis and Linting
The `static-checks` job ensures code quality and architectural integrity before executing functional tests.

| Tool | Purpose | File Reference |
|---|---|---|
| **PHPStan** | Level-based static analysis | [.github/workflows/ci_static-checks.yaml:122-123]() |
| **PHPArkitect** | Enforces architectural rules and dependencies | [.github/workflows/ci_static-checks.yaml:118-120]() |
| **Monorepo Builder** | Validates package versions across the monorepo | [.github/workflows/ci_static-checks.yaml:115-116]() |
| **Symfony Linters** | Validates Twig, Yaml, and Container configuration | [.github/workflows/ci_static-checks.yaml:106-113]() |
| **ComposerRequireChecker** | Checks for missing dependencies in `composer.json` | [.github/workflows/ci_static-checks.yaml:129-134]() |

### 2. Package Isolation Tests
As a monorepo, Sylius must ensure that individual components (found in `src/Sylius/Component`) and bundles (found in `src/Sylius/Bundle`) work in isolation.
- The `ci_packages.yaml` workflow identifies all packages using a `find` command on `composer.json` files [.github/workflows/ci_packages.yaml:100-101]().
- It executes a specialized pipeline via `vendor/bin/robo ci:packages` to test each package independently [.github/workflows/ci_packages.yaml:101]().

### 3. End-to-End (E2E) Testing
The E2E stage involves building the full Sylius application and running functional tests.

```mermaid
sequenceDiagram
    participant GHA as GitHub Action
    participant Build as BuildTestAppAction
    participant DB as Database (MySQL/PGSQL/Maria)
    participant Test as Test Runner (Behat/PHPUnit)

    GHA->>Build: Initialize (PHP, Node, Symfony versions)
    Build->>Build: composer install
    Build->>Build: yarn install & build
    GHA->>DB: Start Service Container
    GHA->>Build: bin/console sylius:install
    GHA->>Test: Run PHPUnit (Unit/Integration)
    GHA->>Test: Run Behat (CLI)
    GHA->>Test: Run Behat (API/Domain)
    GHA->>Test: Run Behat (UI/JS)
```

- **Application Build:** Uses `SyliusLabs/BuildTestAppAction@v4` to handle dependency installation and asset compilation [.github/workflows/ci_e2e-mysql.yaml:97-107]().
- **Database Initialization:** The `sylius:install` command is run to prepare the schema and fixtures [.github/workflows/ci_e2e-mysql.yaml:114-115]().
- **Test Execution Order:**
    1. **PHPUnit:** Executes the "Sylius Test Suite" [.github/workflows/ci_e2e-mysql.yaml:117-120]().
    2. **CLI Behat:** Tests command-line interfaces [.github/workflows/ci_e2e-mysql.yaml:122-125]().
    3. **API Behat:** Validates REST endpoints using `@api` and `@domain` tags [.github/workflows/ci_e2e-mysql.yaml:127-130]().
    4. **UI Behat:** Runs browser-based tests. UI tests are often split into groups (e.g., "Managing Products", "Checkout") to allow parallel execution [.github/workflows/matrix.json:53-91]().

**Sources:** [.github/workflows/ci_e2e-mysql.yaml:96-130](), [.github/workflows/ci_e2e-mariadb.yaml:118-144]()

## Test Execution Strategies

### Behat Suite Determination
Sylius uses Behat tags and suites to categorize tests. The CI environment specifically filters these:
- **CLI Suite:** Executed with `--tags="@cli&&~@todo"` [.github/workflows/ci_e2e-mysql.yaml:124]().
- **API/Domain Suite:** Executed with `--tags="~@todo&&~@cli"` and `--suite-tags="@api,@domain"` [.github/workflows/ci_e2e-mysql.yaml:129]().
- **PostgreSQL Compatibility:** Some tests are excluded from PostgreSQL runs using the `~@no-postgres` tag [.github/workflows/ci_e2e-pgsql.yaml:117]().

### Unstable Dependency Testing
Sylius maintains a `ci_e2e-unstable.yaml` workflow that tests against beta or dev versions of dependencies (e.g., Symfony `^7.4@beta`). This job sets `minimum-stability` to `dev` to catch upstream regressions early [.github/workflows/ci_e2e-unstable.yaml:40-43]().

### State Machine Adapters
The CI validates different state machine implementations. The MariaDB workflow tests both `winzou_state_machine` and `symfony_workflow` by setting the `TEST_SYLIUS_STATE_MACHINE_ADAPTER` environment variable [.github/workflows/ci_e2e-mariadb.yaml:55]().

**Sources:** [.github/workflows/ci_e2e-mariadb.yaml:21-55](), [.github/workflows/ci_e2e-unstable.yaml:1-43]()

## Frontend Builds and Quality
The `ci_frontend.yaml` workflow focuses on the JavaScript and CSS assets.
- It validates assets using `yarn lint` [.github/workflows/ci_frontend.yaml:86]().
- It ensures that `manifest.json` files are correctly generated for the Admin and Shop bundles [.github/workflows/ci_e2e-mysql.yaml:84-95]().
- Node.js version 24.x is the standard for current builds [.github/workflows/matrix.json:117]().

**Sources:** [.github/workflows/ci_frontend.yaml:1-87](), [.github/workflows/matrix.json:115-119]()

## Maintenance Workflows

### Upmerge PRs
Sylius uses an automated upmerge strategy to propagate changes from older maintenance branches to newer ones (e.g., `2.1` -> `2.2` -> `2.3`).
- The `upmerge_pr.yaml` workflow runs on a schedule (daily at 02:00) [.github/workflows/upmerge_pr.yaml:4-6]().
- It identifies differences between branches and automatically creates a Pull Request if conflicts are not present or can be resolved [.github/workflows/upmerge_pr.yaml:45-80]().

### Artifacts and Logs
In case of failure, the pipeline uploads:
- Symfony logs (`var/log`) [.github/workflows/ci_e2e-mysql.yaml:139]().
- Behat screenshots and build artifacts (`etc/build/`) [.github/workflows/ci_e2e-mysql.yaml:138]().
- These are stored as GitHub Actions artifacts for 90 days by default [.github/workflows/ci_e2e-mysql.yaml:132-142]().

**Sources:** [.github/workflows/upmerge_pr.yaml:1-81](), [.github/workflows/ci_e2e-mysql.yaml:132-142]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.babelrc](.babelrc)
- [CONFLICTS.md](CONFLICTS.md)
- [composer.json](composer.json)
- [eslint.config.mjs](eslint.config.mjs)
- [package.json](package.json)
- [public/.htaccess](public/.htaccess)
- [public/favicon.ico](public/favicon.ico)
- [public/robots.txt](public/robots.txt)
- [src/Sylius/Bundle/AddressingBundle/composer.json](src/Sylius/Bundle/AddressingBundle/composer.json)
- [src/Sylius/Bundle/AdminBundle/Resources/assets/scripts/spotlight.js](src/Sylius/Bundle/AdminBundle/Resources/assets/scripts/spotlight.js)
- [src/Sylius/Bundle/AdminBundle/composer.json](src/Sylius/Bundle/AdminBundle/composer.json)
- [src/Sylius/Bundle/AdminBundle/package.json](src/Sylius/Bundle/AdminBundle/package.json)
- [src/Sylius/Bundle/ApiBundle/composer.json](src/Sylius/Bundle/ApiBundle/composer.json)
- [src/Sylius/Bundle/AttributeBundle/composer.json](src/Sylius/Bundle/AttributeBundle/composer.json)
- [src/Sylius/Bundle/ChannelBundle/composer.json](src/Sylius/Bundle/ChannelBundle/composer.json)
- [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php](src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php)
- [src/Sylius/Bundle/CoreBundle/composer.json](src/Sylius/Bundle/CoreBundle/composer.json)
- [src/Sylius/Bundle/CurrencyBundle/composer.json](src/Sylius/Bundle/CurrencyBundle/composer.json)
- [src/Sylius/Bundle/InventoryBundle/composer.json](src/Sylius/Bundle/InventoryBundle/composer.json)
- [src/Sylius/Bundle/LocaleBundle/composer.json](src/Sylius/Bundle/LocaleBundle/composer.json)
- [src/Sylius/Bundle/MoneyBundle/composer.json](src/Sylius/Bundle/MoneyBundle/composer.json)
- [src/Sylius/Bundle/OrderBundle/composer.json](src/Sylius/Bundle/OrderBundle/composer.json)
- [src/Sylius/Bundle/PaymentBundle/composer.json](src/Sylius/Bundle/PaymentBundle/composer.json)
- [src/Sylius/Bundle/PayumBundle/composer.json](src/Sylius/Bundle/PayumBundle/composer.json)
- [src/Sylius/Bundle/ProductBundle/composer.json](src/Sylius/Bundle/ProductBundle/composer.json)
- [src/Sylius/Bundle/PromotionBundle/composer.json](src/Sylius/Bundle/PromotionBundle/composer.json)
- [src/Sylius/Bundle/ReviewBundle/composer.json](src/Sylius/Bundle/ReviewBundle/composer.json)
- [src/Sylius/Bundle/ShippingBundle/composer.json](src/Sylius/Bundle/ShippingBundle/composer.json)
- [src/Sylius/Bundle/ShopBundle/Resources/assets/controllers.json](src/Sylius/Bundle/ShopBundle/Resources/assets/controllers.json)
- [src/Sylius/Bundle/ShopBundle/Resources/assets/controllers/.gitkeep](src/Sylius/Bundle/ShopBundle/Resources/assets/controllers/.gitkeep)
- [src/Sylius/Bundle/ShopBundle/Resources/assets/entrypoint.js](src/Sylius/Bundle/ShopBundle/Resources/assets/entrypoint.js)
- [src/Sylius/Bundle/ShopBundle/Resources/assets/scripts/spotlight.js](src/Sylius/Bundle/ShopBundle/Resources/assets/scripts/spotlight.js)
- [src/Sylius/Bundle/ShopBundle/Resources/assets/styles/_accordion.scss](src/Sylius/Bundle/ShopBundle/Resources/assets/styles/_accordion.scss)
- [src/Sylius/Bundle/ShopBundle/composer.json](src/Sylius/Bundle/ShopBundle/composer.json)
- [src/Sylius/Bundle/ShopBundle/package.json](src/Sylius/Bundle/ShopBundle/package.json)
- [src/Sylius/Bundle/TaxationBundle/composer.json](src/Sylius/Bundle/TaxationBundle/composer.json)
- [src/Sylius/Bundle/TaxonomyBundle/composer.json](src/Sylius/Bundle/TaxonomyBundle/composer.json)
- [src/Sylius/Bundle/UiBundle/composer.json](src/Sylius/Bundle/UiBundle/composer.json)
- [src/Sylius/Bundle/UserBundle/composer.json](src/Sylius/Bundle/UserBundle/composer.json)
- [src/Sylius/Component/Addressing/composer.json](src/Sylius/Component/Addressing/composer.json)
- [src/Sylius/Component/Attribute/composer.json](src/Sylius/Component/Attribute/composer.json)
- [src/Sylius/Component/Channel/composer.json](src/Sylius/Component/Channel/composer.json)
- [src/Sylius/Component/Core/composer.json](src/Sylius/Component/Core/composer.json)
- [src/Sylius/Component/Currency/composer.json](src/Sylius/Component/Currency/composer.json)
- [src/Sylius/Component/Inventory/composer.json](src/Sylius/Component/Inventory/composer.json)
- [src/Sylius/Component/Locale/composer.json](src/Sylius/Component/Locale/composer.json)
- [src/Sylius/Component/Order/composer.json](src/Sylius/Component/Order/composer.json)
- [src/Sylius/Component/Payment/composer.json](src/Sylius/Component/Payment/composer.json)
- [src/Sylius/Component/Product/composer.json](src/Sylius/Component/Product/composer.json)
- [src/Sylius/Component/Promotion/composer.json](src/Sylius/Component/Promotion/composer.json)
- [src/Sylius/Component/Shipping/composer.json](src/Sylius/Component/Shipping/composer.json)
- [src/Sylius/Component/Taxation/composer.json](src/Sylius/Component/Taxation/composer.json)
- [src/Sylius/Component/Taxonomy/composer.json](src/Sylius/Component/Taxonomy/composer.json)
- [src/Sylius/Component/User/composer.json](src/Sylius/Component/User/composer.json)

</details>



This document explains how Sylius manages its dependencies through Composer and Yarn, including the monorepo structure, version constraints, conflict resolution, and frontend asset management with Webpack Encore.

---

## Monorepo Architecture

Sylius is structured as a **monorepo**, where multiple packages (bundles and components) are maintained in a single repository but distributed as separate Composer packages. The root `composer.json` uses the `replace` directive to indicate that it provides all internal packages.

### Package Distribution Diagram

The following diagram shows how the root package provides the individual domain packages through the `replace` mechanism.

```mermaid
graph TB
    subgraph "Root Package: sylius/sylius"
        RootComposer["composer.json<br/>version: v2.2.5-dev"]
    end
    
    subgraph "Replaced Packages (20+ packages)"
        CoreBundle["sylius/core-bundle"]
        CoreComponent["sylius/core"]
        ApiBundle["sylius/api-bundle"]
        AdminBundle["sylius/admin-bundle"]
        ShopBundle["sylius/shop-bundle"]
        UiBundle["sylius/ui-bundle"]
        ProductBundle["sylius/product-bundle"]
        OrderBundle["sylius/order-bundle"]
        PaymentBundle["sylius/payment-bundle"]
        More["11+ more bundles/components..."]
    end
    
    subgraph "Distribution Mechanism"
        Replace["replace section<br/>all versions: self.version"]
    end
    
    RootComposer -->|defines| Replace
    Replace -->|provides| CoreBundle
    Replace -->|provides| CoreComponent
    Replace -->|provides| ApiBundle
    Replace -->|provides| AdminBundle
    Replace -->|provides| ShopBundle
    Replace -->|provides| UiBundle
    Replace -->|provides| ProductBundle
    Replace -->|provides| OrderBundle
    Replace -->|provides| PaymentBundle
    Replace -->|provides| More
```

**Sources:** [composer.json:147-185](), [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:43-53]()

The `replace` section declares that installing `sylius/sylius` satisfies requirements for all internal packages. This prevents Composer from attempting to download individual bundles from Packagist when they are already present in the main repository.

| Package Type | Example Package | Version |
|--------------|----------------|---------|
| Bundles | `sylius/core-bundle`, `sylius/api-bundle`, `sylius/admin-bundle` | `self.version` |
| Components | `sylius/core`, `sylius/product`, `sylius/order` | `self.version` |
| Abstractions | `sylius/state-machine-abstraction` | `self.version` |

**Sources:** [composer.json:147-185]()

---

## Root composer.json Structure

The root `composer.json` defines the environment for the entire framework. It manages over 100 production dependencies.

### Production Dependencies (require)

Sylius balances stability with modern features by supporting multiple Symfony and Doctrine versions.

| Category | Key Packages | Version Constraint |
|----------|--------------|--------------------|
| **PHP** | `php` | `^8.2` |
| **Symfony** | `symfony/framework-bundle`, `symfony/messenger` | `^6.4.1 || ^7.4` |
| **API Platform** | `api-platform/symfony`, `api-platform/doctrine-orm` | `^4.2.1` |
| **Doctrine** | `doctrine/orm`, `doctrine/dbal` | `^2.18 || ^3.5` (ORM), `^3.9` (DBAL) |
| **UI & Assets** | `symfony/webpack-encore-bundle`, `symfony/ux-live-component` | `^2.2`, `^2.25` |
| **Templating** | `twig/twig`, `sylius/twig-hooks` | `^3.16`, `^0.9` |

**Sources:** [composer.json:22-146]()

### Symfony Version Strategy
Sylius supports **dual major versions** of Symfony. The configuration in the `extra` section guides Symfony Flex to prefer the latest supported version.
- **Constraint:** `^6.4.1 || ^7.4` [composer.json:102]()
- **Flex Preference:** `^7.4` [composer.json:265]()

---

## Conflict Resolution

Sylius maintains a `conflict` section to prevent the installation of known incompatible or buggy package versions. Detailed justifications for these exclusions are documented in `CONFLICTS.md`.

```mermaid
graph LR
    subgraph "Conflict Detection"
        ConflictSection["composer.json<br/>conflict section"]
        ConflictsDocs["CONFLICTS.md<br/>Justifications"]
    end
    
    subgraph "Active Conflicts"
        DoctrineORM["doctrine/orm<br/>2.20.7 || 3.5.3"]
        UxLive["symfony/ux-live-component<br/>2.28.0 || 2.28.1 || ^2.29"]
        ApiPlatform["api-platform/serializer<br/>4.2.17"]
    end
    
    subgraph "Reasoning"
        ORM_Bug["Empty array regression<br/>WHERE id IN ()"]
        UX_Bug["MethodNotAllowedException<br/>UrlFactory behavior change"]
        API_Bug["DTO denormalization bug<br/>Missing constructor args"]
    end
    
    ConflictSection --> DoctrineORM
    ConflictSection --> UxLive
    ConflictSection --> ApiPlatform
    
    DoctrineORM -.-> ORM_Bug
    UxLive -.-> UX_Bug
    ApiPlatform -.-> API_Bug
```

**Sources:** [composer.json:245-251](), [CONFLICTS.md:5-25]()

### Conflict Details

| Package | Conflicting Versions | Reason |
|---------|---------------------|--------|
| `doctrine/orm` | `2.20.7`, `3.5.3` | Regression causing SQL syntax errors with empty arrays in `WHERE IN` clauses. [CONFLICTS.md:10-16]() |
| `symfony/ux-live-component` | `2.28.0`, `2.28.1`, `^2.29` | `MethodNotAllowedException` or breaking changes in `UrlFactory`. [CONFLICTS.md:5-9]() |
| `api-platform/serializer` | `4.2.17` | Bug in `AbstractItemNormalizer` affecting DTO constructor reporting. [CONFLICTS.md:17-25]() |

---

## Symfony Flex and symfony.lock

The `symfony.lock` file tracks the state of Symfony Flex recipes. It ensures that every developer and environment uses the exact same configuration files generated by Flex.

| Package | Version | Recipe Hash |
|---------|---------|-------------|
| `api-platform/symfony` | `4.0` | `e9952e9f393c2d048f10a78f272cd35e807d972b` [symfony.lock:8-13]() |
| `doctrine/doctrine-bundle` | `2.12` | `9072a4cc0eed9018b6e6ae67299066469603fe35` [symfony.lock:85-90]() |
| `symfony/messenger` | `6.0` | `0660ef093f6f96602321481f33583f749842813e` [symfony.lock:640-645]() |

---

## Standalone Bundle Management

Each bundle in `src/Sylius/Bundle/` contains its own `composer.json`. To allow these bundles to be developed and tested in isolation while still depending on other local bundles, Sylius uses **path repositories**.

```json
"repositories": [
    {
        "type": "path",
        "url": "../../*/*"
    }
]
```
**Sources:** [src/Sylius/Bundle/CoreBundle/composer.json:109-114](), [src/Sylius/Bundle/ApiBundle/composer.json:75-80]()

This configuration tells Composer to look for dependencies in the parent directories of the bundle before searching Packagist. This allows `sylius/api-bundle` to require `sylius/core-bundle: ^2.0` and resolve it to the local directory `src/Sylius/Bundle/CoreBundle`.

**Sources:** [src/Sylius/Bundle/ApiBundle/composer.json:31]()

---

## Frontend Asset Management

Sylius uses **Yarn** and **Webpack Encore** to manage JavaScript and CSS dependencies. The root `package.json` acts as a workspace manager, linking assets from different bundles.

### package.json Dependencies

The root `package.json` uses local file references to pull in assets from the Admin and Shop bundles.

| Package Name | Source Path |
|--------------|-------------|
| `@sylius-ui/admin` | `file:src/Sylius/Bundle/AdminBundle` |
| `@sylius-ui/shop` | `file:src/Sylius/Bundle/ShopBundle` |
| `@symfony/ux-autocomplete` | `file:vendor/symfony/ux-autocomplete/assets` |

**Sources:** [package.json:16-21]()

### Webpack Encore Integration

Asset compilation is handled via scripts defined in the root:
- `yarn build`: Executes `encore dev` [package.json:11]()
- `yarn build:prod`: Executes `encore production` [package.json:12]()
- `yarn watch`: Executes `encore dev --watch` [package.json:13]()

### Frontend Dependency Graph

```mermaid
graph TD
    subgraph "Root Assets"
        RootPackage["package.json"]
        Encore["Webpack Encore"]
    end
    
    subgraph "Internal UI Packages"
        AdminUI["@sylius-ui/admin<br/>(AdminBundle/Resources/assets)"]
        ShopUI["@sylius-ui/shop<br/>(ShopBundle/Resources/assets)"]
    end
    
    subgraph "External JS Dependencies"
        Stimulus["@hotwired/stimulus"]
        TomSelect["tom-select"]
        ESLint["eslint"]
    end
    
    RootPackage -->|references| AdminUI
    RootPackage -->|references| ShopUI
    RootPackage -->|requires| Stimulus
    RootPackage -->|requires| TomSelect
    
    Encore -->|compiles| AdminUI
    Encore -->|compiles| ShopUI
```

**Sources:** [package.json:16-32](), [src/Sylius/Bundle/AdminBundle/package.json:1-10](), [src/Sylius/Bundle/ShopBundle/package.json:1-10]()

The `engines` requirement in `package.json` strictly enforces a Node.js version of `>=20` to ensure compatibility with modern build tools.

**Sources:** [package.json:33-36]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFLICTS.md](CONFLICTS.md)
- [adr/2021_05_06_command_bus_unification.md](adr/2021_05_06_command_bus_unification.md)
- [composer.json](composer.json)
- [src/Sylius/Behat/Behaviour/Toggles.php](src/Sylius/Behat/Behaviour/Toggles.php)
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php](src/Sylius/Behat/Context/Api/Shop/CartContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ChannelContext.php](src/Sylius/Behat/Context/Api/Shop/ChannelContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php](src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php)
- [src/Sylius/Behat/Context/Api/Shop/CustomerContext.php](src/Sylius/Behat/Context/Api/Shop/CustomerContext.php)
- [src/Sylius/Behat/Context/Api/Shop/HomepageContext.php](src/Sylius/Behat/Context/Api/Shop/HomepageContext.php)
- [src/Sylius/Behat/Context/Api/Shop/OrderContext.php](src/Sylius/Behat/Context/Api/Shop/OrderContext.php)
- [src/Sylius/Behat/Context/Api/Shop/ProductContext.php](src/Sylius/Behat/Context/Api/Shop/ProductContext.php)
- [src/Sylius/Behat/Context/Api/Shop/RegistrationContext.php](src/Sylius/Behat/Context/Api/Shop/RegistrationContext.php)
- [src/Sylius/Behat/Context/Setup/CartContext.php](src/Sylius/Behat/Context/Setup/CartContext.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php)
- [src/Sylius/Behat/Page/Admin/Locale/IndexPage.php](src/Sylius/Behat/Page/Admin/Locale/IndexPage.php)
- [src/Sylius/Behat/Page/Admin/Locale/IndexPageInterface.php](src/Sylius/Behat/Page/Admin/Locale/IndexPageInterface.php)
- [src/Sylius/Bundle/AddressingBundle/composer.json](src/Sylius/Bundle/AddressingBundle/composer.json)
- [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php](src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php)
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml](src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml](src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml](src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Bundle/AdminBundle/composer.json](src/Sylius/Bundle/AdminBundle/composer.json)
- [src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php](src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Address.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ChannelPricing.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ChannelPricing.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/AddProductReview.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Commands/AddProductReview.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/OrderItem.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Payment.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Payment.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PaymentMethod.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/PaymentMethod.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductReview.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductReview.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariant.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariantTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ProductVariantTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Shipment.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Shipment.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethod.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethod.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethodTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/ShippingMethodTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml](src/Sylius/Bundle/ApiBundle/Resources/translations/validators.en.yaml)
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibility.php](src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibility.php)
- [src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibilityValidator.php](src/Sylius/Bundle/ApiBundle/Validator/Constraints/ChosenShippingMethodEligibilityValidator.php)
- [src/Sylius/Bundle/ApiBundle/composer.json](src/Sylius/Bundle/ApiBundle/composer.json)
- [src/Sylius/Bundle/AttributeBundle/composer.json](src/Sylius/Bundle/AttributeBundle/composer.json)
- [src/Sylius/Bundle/ChannelBundle/composer.json](src/Sylius/Bundle/ChannelBundle/composer.json)
- [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php](src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php)
- [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php](src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/CatalogPromotionFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/CatalogPromotionFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionActionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionActionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionScopeExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionScopeExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/ProductAssociationFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/ProductAssociationFixture.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml)
- [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php](src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php)
- [src/Sylius/Bundle/CoreBundle/composer.json](src/Sylius/Bundle/CoreBundle/composer.json)
- [src/Sylius/Bundle/CurrencyBundle/composer.json](src/Sylius/Bundle/CurrencyBundle/composer.json)
- [src/Sylius/Bundle/InventoryBundle/composer.json](src/Sylius/Bundle/InventoryBundle/composer.json)
- [src/Sylius/Bundle/LocaleBundle/composer.json](src/Sylius/Bundle/LocaleBundle/composer.json)
- [src/Sylius/Bundle/MoneyBundle/composer.json](src/Sylius/Bundle/MoneyBundle/composer.json)
- [src/Sylius/Bundle/OrderBundle/composer.json](src/Sylius/Bundle/OrderBundle/composer.json)
- [src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml](src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml)
- [src/Sylius/Bundle/PaymentBundle/composer.json](src/Sylius/Bundle/PaymentBundle/composer.json)
- [src/Sylius/Bundle/PayumBundle/composer.json](src/Sylius/Bundle/PayumBundle/composer.json)
- [src/Sylius/Bundle/ProductBundle/composer.json](src/Sylius/Bundle/ProductBundle/composer.json)
- [src/Sylius/Bundle/PromotionBundle/composer.json](src/Sylius/Bundle/PromotionBundle/composer.json)
- [src/Sylius/Bundle/ReviewBundle/composer.json](src/Sylius/Bundle/ReviewBundle/composer.json)
- [src/Sylius/Bundle/ShippingBundle/composer.json](src/Sylius/Bundle/ShippingBundle/composer.json)
- [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml](src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml](src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml)
- [src/Sylius/Bundle/ShopBundle/composer.json](src/Sylius/Bundle/ShopBundle/composer.json)
- [src/Sylius/Bundle/TaxationBundle/composer.json](src/Sylius/Bundle/TaxationBundle/composer.json)
- [src/Sylius/Bundle/TaxonomyBundle/composer.json](src/Sylius/Bundle/TaxonomyBundle/composer.json)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Bundle/UiBundle/composer.json](src/Sylius/Bundle/UiBundle/composer.json)
- [src/Sylius/Bundle/UserBundle/composer.json](src/Sylius/Bundle/UserBundle/composer.json)
- [src/Sylius/Component/Addressing/composer.json](src/Sylius/Component/Addressing/composer.json)
- [src/Sylius/Component/Attribute/composer.json](src/Sylius/Component/Attribute/composer.json)
- [src/Sylius/Component/Channel/composer.json](src/Sylius/Component/Channel/composer.json)
- [src/Sylius/Component/Core/composer.json](src/Sylius/Component/Core/composer.json)
- [src/Sylius/Component/Currency/composer.json](src/Sylius/Component/Currency/composer.json)
- [src/Sylius/Component/Inventory/composer.json](src/Sylius/Component/Inventory/composer.json)
- [src/Sylius/Component/Locale/composer.json](src/Sylius/Component/Locale/composer.json)
- [src/Sylius/Component/Order/composer.json](src/Sylius/Component/Order/composer.json)
- [src/Sylius/Component/Payment/composer.json](src/Sylius/Component/Payment/composer.json)
- [src/Sylius/Component/Product/composer.json](src/Sylius/Component/Product/composer.json)
- [src/Sylius/Component/Promotion/composer.json](src/Sylius/Component/Promotion/composer.json)
- [src/Sylius/Component/Shipping/composer.json](src/Sylius/Component/Shipping/composer.json)
- [src/Sylius/Component/Taxation/composer.json](src/Sylius/Component/Taxation/composer.json)
- [src/Sylius/Component/Taxonomy/composer.json](src/Sylius/Component/Taxonomy/composer.json)
- [src/Sylius/Component/User/composer.json](src/Sylius/Component/User/composer.json)
- [tests/Api/Admin/ProductVariantsTest.php](tests/Api/Admin/ProductVariantsTest.php)
- [tests/Api/DataFixtures/ORM/product/product_review.yaml](tests/Api/DataFixtures/ORM/product/product_review.yaml)

</details>



This glossary defines the technical terms, domain concepts, and architectural patterns used throughout the Sylius codebase. It serves as a reference for onboarding engineers to understand the specific vocabulary used in the implementation of the platform.

## E-commerce Domain Terms

### Taxon
A **Taxon** (plural: **Taxons**) is a node within a hierarchical tree used for categorizing products. Unlike traditional "categories," taxons can be nested infinitely and products can belong to multiple taxons across different trees (Taxonomies).
*   **Implementation:** `Sylius\Component\Core\Model\Taxon` [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:71-76]() (Note: Sylius uses a custom inflector to ensure "taxon" pluralizes to "taxons").
*   **Usage:** Used in the `TaxonomyBundle` and linked to products via `ProductTaxon` entities.

### Channel
A **Channel** represents a single sales outlet (e.g., a web store, a mobile app, or a specific region's site). It defines the available locales, currencies, and base configuration for that specific context.
*   **Implementation:** `Sylius\Component\Channel\Model\ChannelInterface` [src/Sylius/Bundle/ChannelBundle/composer.json:2-3]().
*   **Usage:** Most resources in Sylius (Products, Orders, Promotions) are "Channel Aware."

### Adjustment
An **Adjustment** is a modifier applied to an Order, OrderItem, or OrderItemUnit. It represents non-product costs or deductions such as taxes, shipping fees, or promotion discounts.
*   **Data Flow:** Adjustments are calculated by processors and attached to the order. They are not hardcoded values but dynamic records.
*   **UI Reference:** `sylius.ui.adjustments` [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:58]().

### Catalog Promotion
A **Catalog Promotion** is a discount applied directly to product prices in the catalog (visible while browsing), as opposed to "Order Promotions" which are applied at checkout.
*   **Implementation:** `Sylius\Component\Core\Model\CatalogPromotion` [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:122]().
*   **Async Processing:** Managed via the `catalog_promotion_removal` messenger transport [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml]().

## Architectural Terms

### Resource
The **Resource** concept is the foundation of Sylius CRUD. Every major entity (Product, Order, etc.) is registered as a Resource, which automatically provides repositories, factories, and controllers.
*   **Core Logic:** `Sylius\Bundle\ResourceBundle\AbstractResourceBundle` [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:36-41]().
*   **Metadata:** Managed via `Sylius\Resource\Metadata\Metadata` [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:38]().

### Grid
A **Grid** is a configuration-driven way to define tabular data views (typically in the Admin panel). It handles filtering, sorting, and actions without requiring custom controller logic for every list view.
*   **Configuration:** Defined in YAML files [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:5]().
*   **Implementation:** `Sylius\Bundle\GridBundle` [src/Sylius/Bundle/CoreBundle/composer.json:45]().

### State Machine
Sylius uses state machines to manage the lifecycle of complex entities like Orders, Payments, and Shipments. This ensures that an order cannot move from "New" to "Shipped" without being "Paid" first (depending on configuration).
*   **Abstraction:** `Sylius\Bundle\StateMachineAbstractionBundle` [src/Sylius/Bundle/CoreBundle/composer.json:57]().
*   **Transitions:** Triggered via the `apply_transition` grid action [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:19]().

### IRI (Internationalized Resource Identifier)
In the API context, resources are referenced by their IRI (e.g., `/api/v2/shop/products/MUG_123`) rather than just an ID.
*   **Usage:** Used extensively in Behat API tests [src/Sylius/Behat/Context/Api/Shop/CartContext.php:45]() and API Platform integration.

## Sylius-Specific Patterns

### Bundle/Component Split
Sylius follows a strict separation between **Components** (pure PHP, framework-agnostic business logic) and **Bundles** (Symfony integration logic).
*   **Component Location:** `src/Sylius/Component/*` (e.g., `Sylius\Component\Order`) [src/Sylius/Bundle/OrderBundle/composer.json]().
*   **Bundle Location:** `src/Sylius/Bundle/*` (e.g., `Sylius\Bundle\OrderBundle`) [src/Sylius/Bundle/CoreBundle/composer.json:50]().

### Cart Token
The **Cart Token** (or `tokenValue`) is a unique string identifier for a non-completed order (a cart). It allows the system to identify a visitor's cart via the API without requiring a logged-in session.
*   **Usage:** `orders/%s` where `%s` is the token [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:95]().
*   **Storage:** Often kept in `SharedStorage` during tests [src/Sylius/Behat/Context/Api/Shop/CartContext.php:57]().

### Checkout State Machine
A specific state machine that governs the steps of the checkout process: `address`, `select_shipping`, `select_payment`, and `complete`.
*   **States:** Defined in `OrderCheckoutStates` [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:40-54]().

## Natural Language to Code Entity Mapping

### Mapping: Checkout Process
The following diagram bridges the natural language "Checkout Steps" to the actual code entities and API resources that handle them.

Title: Checkout Step Mapping
```mermaid
graph TD
    subgraph "Natural Language"
        A["'I specify my address'"]
        B["'I choose shipping'"]
        C["'I choose payment'"]
        D["'I complete order'"]
    end

    subgraph "Code Entity Space"
        A1["CheckoutContext::iSpecifiedTheBillingAddress()"]
        B1["CheckoutShippingContext::chooseShippingMethod()"]
        C1["CheckoutContext::iChoosePaymentMethod()"]
        D1["OrderCheckoutStates::STATE_COMPLETED"]
    end

    subgraph "API Resource / Route"
        A2["PATCH /api/v2/shop/orders/{token}/address"]
        B2["PATCH /api/v2/shop/orders/{token}/shipments/{id}"]
        C2["PATCH /api/v2/shop/orders/{token}/payments/{id}"]
        D2["PATCH /api/v2/shop/orders/{token}/complete"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2
    D --> D1
    D1 --> D2
```
**Sources:** [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:48-146](), [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Order.xml]().

### Mapping: Catalog & Taxonomy
Mapping how users talk about "Categories" vs how the system implements "Taxons".

Title: Taxonomy Implementation Mapping
```mermaid
graph LR
    subgraph "Natural Language"
        User1["'Category'"]
        User2["'Sub-category'"]
        User3["'Product List'"]
    end

    subgraph "Code Entity (Component)"
        T1["TaxonInterface"]
        T2["Taxon (Parent/Child)"]
        P1["ProductTaxon"]
    end

    subgraph "Code Entity (Bundle/API)"
        G1["sylius_grid: taxonomy"]
        R1["Resources::PRODUCTS"]
        F1["addFilter('taxon', iri)"]
    end

    User1 --> T1
    User2 --> T2
    User3 --> R1
    T1 --> G1
    P1 --> F1
    R1 --> F1
```
**Sources:** [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:71-76](), [src/Sylius/Behat/Context/Api/Shop/ProductContext.php:104-114](), [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:5]().

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **CQRS** | Command Query Responsibility Segregation | The API uses Commands for write operations. | [src/Sylius/Bundle/ApiBundle/composer.json:33]() |
| **DTO** | Data Transfer Object | Objects used to denormalize API input. | [CONFLICTS.md:19-22]() |
| **IRI** | Internationalized Resource Identifier | The unique URI for a resource in API Platform. | [src/Sylius/Behat/Context/Api/Shop/CartContext.php:45]() |
| **ORM** | Object-Relational Mapping | Doctrine is used for database interaction. | [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:59]() |

**Sources:** [src/Sylius/Bundle/CoreBundle/SyliusCoreBundle.php:1-115](), [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:1-180](), [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php:1-158](), [src/Sylius/Behat/Context/Api/Shop/CartContext.php:1-184](), [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:1-86](), [CONFLICTS.md:1-25]().