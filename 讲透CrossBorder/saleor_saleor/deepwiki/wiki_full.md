# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/backend.env](.devcontainer/backend.env)
- [.devcontainer/common.env](.devcontainer/common.env)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [conftest.py](conftest.py)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [saleor/__init__.py](saleor/__init__.py)
- [saleor/graphql/checkout/tests/test_checkout.py](saleor/graphql/checkout/tests/test_checkout.py)
- [saleor/graphql/checkout/types.py](saleor/graphql/checkout/types.py)
- [saleor/graphql/core/descriptions.py](saleor/graphql/core/descriptions.py)
- [saleor/graphql/order/tests/benchmark/test_order.py](saleor/graphql/order/tests/benchmark/test_order.py)
- [saleor/graphql/order/types.py](saleor/graphql/order/types.py)
- [saleor/graphql/product/resolvers.py](saleor/graphql/product/resolvers.py)
- [saleor/graphql/product/schema.py](saleor/graphql/product/schema.py)
- [saleor/graphql/product/types/products.py](saleor/graphql/product/types/products.py)
- [saleor/graphql/schema.graphql](saleor/graphql/schema.graphql)
- [saleor/graphql/shop/tests/benchmark/test_homepage.py](saleor/graphql/shop/tests/benchmark/test_homepage.py)
- [saleor/graphql/shop/types.py](saleor/graphql/shop/types.py)
- [saleor/menu/migrations/0001_initial.py](saleor/menu/migrations/0001_initial.py)
- [saleor/menu/models.py](saleor/menu/models.py)
- [saleor/page/models.py](saleor/page/models.py)
- [saleor/product/models.py](saleor/product/models.py)
- [saleor/site/models.py](saleor/site/models.py)
- [saleor/tests/fixtures.py](saleor/tests/fixtures.py)
- [setup.cfg](setup.cfg)
- [uv.lock](uv.lock)

</details>



Saleor is a headless, GraphQL-native e-commerce platform built with Django and Python 3.12, designed for building scalable, composable commerce solutions. This document provides a high-level introduction to the Saleor system architecture, core components, and technical implementation details.

## Technology Stack and Architecture

Saleor is built on a modern Python technology stack:

| Component | Technology | Purpose |
|-----------|------------|---------|
| Backend Framework | Django 5.2 | Core application framework [pyproject.toml:25]() |
| API Layer | GraphQL (Graphene) | Primary API interface [pyproject.toml:38]() |
| Database | PostgreSQL | Primary data storage [pyproject.toml:68]() |
| Task Queue | Celery + Redis | Background processing [pyproject.toml:57, 75]() |
| Web Server | Uvicorn (ASGI) | Production web server [pyproject.toml:67]() |
| Dependency Management | uv | Fast Python package installer [pyproject.toml:132]() |

The platform operates as an API-only service that communicates exclusively through GraphQL, with no traditional web frontend included in the core system.

### Key Technical Features

- **GraphQL-first design**: Single unified API endpoint handling all operations defined in the schema [saleor/graphql/schema.graphql:1-5]().
- **Multi-channel architecture**: Per-channel control of pricing, currencies, and stock [README.md:87]().
- **Headless and API only**: APIs are the only way to interact, configure, or extend the backend [README.md:81]().
- **Event-driven integration**: Extensive webhook system for external service communication [saleor/graphql/schema.graphql:13-20]().
- **Background processing**: Celery workers handle asynchronous operations like email notifications and data migrations [pyproject.toml:186-190]().

Sources: [pyproject.toml:5-83](), [README.md:75-88](), [saleor/graphql/schema.graphql:1-20]()

### System Architecture Overview

```mermaid
graph TB
    subgraph "External Interfaces"
        Storefront["Storefront Applications"]
        Dashboard["Dashboard UI (React)"]
        ExternalSystems["External Systems"]
    end
    
    subgraph "API Gateway Layer"
        GraphQLView["saleor.graphql.views.GraphQLView"]
        ASGIApp["saleor.asgi:application"]
    end
    
    subgraph "Core Business Modules"
        ProductsApp["saleor.product.models"]
        OrdersApp["saleor.order.models"] 
        CheckoutApp["saleor.checkout.models"]
        AccountApp["saleor.account.models"]
        PaymentApp["saleor.payment.models"]
        DiscountApp["saleor.discount.models"]
    end
    
    subgraph "Platform Infrastructure"
        PluginsManager["saleor.plugins.manager.PluginsManager"]
        TaskQueue["Celery (saleor.celeryconf:app)"]
        Database[("PostgreSQL")]
        Cache["Redis"]
    end
    
    Storefront --> ASGIApp
    Dashboard --> ASGIApp
    
    ASGIApp --> GraphQLView
    GraphQLView --> ProductsApp
    GraphQLView --> OrdersApp
    GraphQLView --> CheckoutApp
    
    ProductsApp --> PluginsManager
    OrdersApp --> TaskQueue
    
    ProductsApp --> Database
    OrdersApp --> Database
    TaskQueue --> Cache
```

Sources: [pyproject.toml:184-190](), [README.md:16-17](), [saleor/product/models.py:176](), [saleor/graphql/order/types.py:32]()

For a deep dive into the system structure, including code layering and the plugin system, see [Architecture Overview](#1.1).

## Development Environment and Deployment

### Local Development Setup

Saleor utilizes `uv` for dependency management and `poe` (Poe the Poet) for task orchestration.

| Command | Task |
|---------|------|
| `poe start` | Start development server with hot reload [pyproject.toml:184]() |
| `poe worker` | Start Celery worker [pyproject.toml:187]() |
| `poe migrate` | Run database migrations [pyproject.toml:196]() |
| `poe build-schema` | Build GraphQL schema file [pyproject.toml:192]() |

The development environment is supported by a robust Docker and DevContainer setup. For detailed setup instructions and tool configurations, see [Development Setup and Configuration](#1.2).

Sources: [pyproject.toml:129-211](), [README.md:130-131]()

## Core Domain Models

Saleor's business logic is encapsulated in several core domains:

- **Product**: Manages complex catalogs including `Product`, `ProductVariant`, `Category`, and `Collection` [saleor/product/models.py:57, 127, 176]().
- **Order**: Handles the lifecycle of an order from creation to fulfillment [saleor/graphql/order/types.py:32]().
- **Checkout**: Manages the pre-purchase state, including cart lines and address validation [saleor/graphql/checkout/types.py:20]().
- **Discount**: Orchestrates `Promotion`, `Voucher`, and rules-based discounting [saleor/product/models.py:32]().

For detailed information on the data layer, see [Data Models](#3).

## API Extension Mechanisms

Saleor provides multiple ways to extend functionality without modifying core code:

| Extension Type | Implementation | Use Cases |
|----------------|----------------|-----------|
| **Webhooks** | `WebhookEventAsyncType` | Async/Sync external service integration [saleor/tests/fixtures.py:40]() |
| **Apps** | Dashboard iframes & tokens | Custom business logic and UI extensions [README.md:91]() |
| **Metadata** | `ModelWithMetadata` | Custom data storage on core entities [saleor/product/models.py:25]() |
| **Plugins** | `BasePlugin` | Legacy payment gateways and tax services [saleor/tests/fixtures.py:20]() |

For details on extending Saleor, see [Plugin System](#6).

## Testing and Quality Assurance

Saleor maintains a rigorous QA process using `pytest` and automated linters.

- **Linting**: Uses `ruff` for formatting and `mypy` for type checking [.pre-commit-config.yaml:17-27]().
- **Security**: Employs `semgrep` with custom rules [.pre-commit-config.yaml:37-56]().
- **Database Safety**: Automated checks for uncreated migrations and schema drift [.pre-commit-config.yaml:64-79]().

Sources: [.pre-commit-config.yaml:1-80](), [pyproject.toml:104-124](), [saleor/tests/fixtures.py:45-164]()

---

**Next Steps:**
- Learn about the system design in [Architecture Overview](#1.1).
- Set up your local environment in [Development Setup and Configuration](#1.2).

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/backend.env](.devcontainer/backend.env)
- [.devcontainer/common.env](.devcontainer/common.env)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [saleor/__init__.py](saleor/__init__.py)
- [saleor/core/auth_backend.py](saleor/core/auth_backend.py)
- [saleor/core/jwt.py](saleor/core/jwt.py)
- [saleor/core/jwt_manager.py](saleor/core/jwt_manager.py)
- [saleor/core/middleware.py](saleor/core/middleware.py)
- [saleor/core/tests/test_auth_backend_default_header.py](saleor/core/tests/test_auth_backend_default_header.py)
- [saleor/core/tests/test_auth_backend_saleor_header.py](saleor/core/tests/test_auth_backend_saleor_header.py)
- [saleor/core/tests/test_jwt.py](saleor/core/tests/test_jwt.py)
- [saleor/core/tests/test_jwt_manager.py](saleor/core/tests/test_jwt_manager.py)
- [saleor/core/tests/test_middleware.py](saleor/core/tests/test_middleware.py)
- [saleor/core/views.py](saleor/core/views.py)
- [saleor/graphql/account/mutations/base.py](saleor/graphql/account/mutations/base.py)
- [saleor/graphql/api.py](saleor/graphql/api.py)
- [saleor/graphql/core/descriptions.py](saleor/graphql/core/descriptions.py)
- [saleor/graphql/core/enums.py](saleor/graphql/core/enums.py)
- [saleor/graphql/core/mutations.py](saleor/graphql/core/mutations.py)
- [saleor/graphql/core/types/__init__.py](saleor/graphql/core/types/__init__.py)
- [saleor/graphql/core/types/common.py](saleor/graphql/core/types/common.py)
- [saleor/graphql/core/utils/error_codes.py](saleor/graphql/core/utils/error_codes.py)
- [saleor/graphql/decorators.py](saleor/graphql/decorators.py)
- [saleor/graphql/middleware.py](saleor/graphql/middleware.py)
- [saleor/graphql/plugins/dataloaders.py](saleor/graphql/plugins/dataloaders.py)
- [saleor/graphql/product/mutations/attributes.py](saleor/graphql/product/mutations/attributes.py)
- [saleor/graphql/product/mutations/channels.py](saleor/graphql/product/mutations/channels.py)
- [saleor/graphql/product/tests/deprecated/test_product_channel_listing_update.py](saleor/graphql/product/tests/deprecated/test_product_channel_listing_update.py)
- [saleor/graphql/product/tests/mutations/test_product_channel_listing_update.py](saleor/graphql/product/tests/mutations/test_product_channel_listing_update.py)
- [saleor/graphql/product/tests/test_product_channel_listings_queries.py](saleor/graphql/product/tests/test_product_channel_listings_queries.py)
- [saleor/graphql/product/tests/test_variant_pricing.py](saleor/graphql/product/tests/test_variant_pricing.py)
- [saleor/graphql/product/types/channels.py](saleor/graphql/product/types/channels.py)
- [saleor/graphql/shop/mutations/__init__.py](saleor/graphql/shop/mutations/__init__.py)
- [saleor/graphql/shop/schema.py](saleor/graphql/shop/schema.py)
- [saleor/graphql/tests/test_context.py](saleor/graphql/tests/test_context.py)
- [saleor/graphql/views.py](saleor/graphql/views.py)
- [saleor/product/tests/test_product_availability.py](saleor/product/tests/test_product_availability.py)
- [saleor/product/utils/__init__.py](saleor/product/utils/__init__.py)
- [saleor/product/utils/availability.py](saleor/product/utils/availability.py)
- [saleor/settings.py](saleor/settings.py)
- [saleor/site/error_codes.py](saleor/site/error_codes.py)
- [saleor/tests/settings.py](saleor/tests/settings.py)
- [saleor/urls.py](saleor/urls.py)
- [saleor/warehouse/error_codes.py](saleor/warehouse/error_codes.py)
- [setup.cfg](setup.cfg)
- [templates/graphql/playground.html](templates/graphql/playground.html)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides a high-level overview of Saleor's system architecture, covering the core architectural patterns, component interactions, and design principles that define how the platform operates. It focuses on the structural organization of the codebase and how the major subsystems interact.

Saleor is a **GraphQL-native**, headless e-commerce platform built with Python and Django, designed for high performance and modularity [pyproject.toml:5-8]().

## High-Level System Architecture

Saleor follows a **GraphQL-first, plugin-extensible, channel-aware architecture** built on Django. The system is designed around a central GraphQL API with extensible business logic through a robust plugin system.

```mermaid
graph TB
    subgraph "External Interfaces"
        Dashboard["Dashboard Frontend"]
        Storefront["Storefront Applications"]  
        ThirdParty["Third-party Integrations"]
    end
    
    subgraph "API Layer (ASGI)"
        ASGIApp["ASGI Application<br/>saleor.asgi:application"]
        GraphQLEndpoint["GraphQLView<br/>saleor.graphql.views.GraphQLView"]
    end
    
    subgraph "Core Application Layer"
        PluginManager["PluginsManager<br/>saleor.plugins.manager.PluginsManager"]
        BusinessLogic["Business Logic Modules<br/>checkout, order, product, payment"]
        ChannelSystem["Channel System<br/>saleor.channel"]
    end
    
    subgraph "Plugin Ecosystem"
        WebhookPlugin["WebhookPlugin<br/>saleor.plugins.webhook.plugin"]
        TaxPlugins["Tax Plugins<br/>saleor.plugins.avatax"]
        PaymentPlugins["Payment Plugins"]
    end
    
    subgraph "Data & Infrastructure"
        Postgres["PostgreSQL DB<br/>Primary/Replica"]
        Redis["Redis<br/>Cache & Celery Broker"]
        Celery["Celery Worker<br/>saleor.celeryconf:app"]
    end
    
    Dashboard --> ASGIApp
    Storefront --> ASGIApp
    ThirdParty --> ASGIApp
    
    ASGIApp --> GraphQLEndpoint
    GraphQLEndpoint --> PluginManager
    
    PluginManager --> BusinessLogic
    PluginManager --> ChannelSystem
    
    BusinessLogic --> Postgres
    BusinessLogic --> Redis
    Celery --> BusinessLogic
```

**Sources:** [pyproject.toml:183-191](), [saleor/asgi.py](), [saleor/graphql/views.py:85-130](), [saleor/settings.py:136-153](), [README.md:89-102]()

## GraphQL API Architecture

The GraphQL API serves as the primary interface for all client interactions. It implements a comprehensive schema covering all business domains with built-in support for permissions, query cost validation, and telemetry.

```mermaid
graph TD
    subgraph "GraphQL Execution Space"
        GQLView["saleor.graphql.views.GraphQLView"]
        Schema["saleor.graphql.api.schema"]
        Mutation["saleor.graphql.api.Mutation"]
        Query["saleor.graphql.api.Query"]
    end
    
    subgraph "Infrastructure Entities"
        Context["saleor.graphql.core.context.SaleorContext"]
        CostValidator["saleor.graphql.core.validators.validate_query"]
        Telemetry["saleor.core.telemetry.tracer"]
    end
    
    subgraph "Domain Resolvers"
        ProductRes["saleor.graphql.product.schema.ProductQueries"]
        OrderMut["saleor.graphql.order.schema.OrderMutations"]
    end
    
    GQLView --> CostValidator
    GQLView --> Context
    GQLView --> Schema
    Schema --> Query
    Schema --> Mutation
    Query --> ProductRes
    Mutation --> OrderMut
    GQLView --> Telemetry
```

The GraphQL layer implements several key patterns:

- **Unified Schema**: A federated schema composed of domain-specific queries and mutations [saleor/graphql/api.py:92-145](), [saleor/graphql/api.py:214-225]().
- **Context-Aware Execution**: The `SaleorContext` provides request context, user authentication via JWT, and access to the `PluginsManager` [saleor/graphql/views.py:39](), [saleor/settings.py:44-50]().
- **Query Cost Validation**: Prevents resource exhaustion by analyzing query complexity before execution [saleor/graphql/views.py:40-44](), [saleor/graphql/views.py:50]().
- **Telemetry**: Integrated OpenTelemetry for tracing GraphQL operations and monitoring field usage [saleor/graphql/views.py:20-30](), [saleor/graphql/api.py:37](), [saleor/graphql/api.py:59-90]().

**Sources:** [saleor/graphql/views.py:172-200](), [saleor/graphql/api.py:92-145](), [saleor/graphql/api.py:214-225](), [saleor/settings.py:71-74]()

## Plugin System Architecture

The plugin system provides extensibility through a standardized interface that allows external code to hook into business operations.

```mermaid
graph TB
    subgraph "Plugin Core"
        Manager["saleor.plugins.manager.PluginsManager"]
        Base["saleor.plugins.base_plugin.BasePlugin"]
    end
    
    subgraph "Execution Logic"
        RunMethod["__run_method_on_plugins"]
        Chain["Chain of Responsibility"]
    end
    
    subgraph "Implementations"
        WebhookPlg["saleor.plugins.webhook.plugin.WebhookPlugin"]
        AvataxPlg["saleor.plugins.avatax.plugin.AvataxPlugin"]
    end
    
    Manager --> RunMethod
    RunMethod --> WebhookPlg
    RunMethod --> AvataxPlg
    WebhookPlg -- inherits --> Base
```

### Plugin Execution Model

The `PluginsManager` orchestrates plugin execution:

1. **Method Execution**: The manager executes methods across active plugins, often using a chain pattern where values are passed through and modified by each plugin [saleor/graphql/views.py:142]().
2. **Dynamic Loading**: Plugins are loaded based on settings and can be enabled/disabled per channel [saleor/settings.py:117-125]().
3. **Webhook Integration**: The `WebhookPlugin` serves as a bridge between internal events and external services, supporting both async and sync events [saleor/graphql/api.py:172-182](), [saleor/graphql/api.py:184-213]().

**Sources:** [saleor/graphql/api.py:41](), [saleor/settings.py:117-125](), [README.md:91-98]()

## System Structure and Deployment

Saleor is built as a modern ASGI application, typically deployed using Docker [Dockerfile:1-67]().

- **ASGI Structure**: The entry point is `saleor.asgi:application`, configured to run with `uvicorn` [pyproject.toml:184](), [Dockerfile:67]().
- **Background Processing**: Heavy tasks (like webhook delivery or search indexing) are offloaded to Celery workers [pyproject.toml:187-191](), [saleor/settings.py:17-28]().
- **Database Strategy**: Uses PostgreSQL with support for primary/replica routing to scale read operations [saleor/settings.py:121-153]().
- **Dependency Management**: Managed via `uv` for fast, reproducible builds [pyproject.toml:132-140](), [Dockerfile:12-18]().

**Sources:** [pyproject.toml:67-75](), [saleor/settings.py:121-153](), [Dockerfile:1-67]()

## Key Architectural Rules

1. **GraphQL-First**: All external communication must happen through the GraphQL API; there is no REST fallback [README.md:79-81]().
2. **Channel Awareness**: Most business logic (pricing, availability, shipping) must account for the `Channel` context [saleor/graphql/api.py:26]().
3. **Metadata Extensibility**: Core models support `Metadata` and `PrivateMetadata` for storing custom data without schema changes [saleor/graphql/core/mutations.py:40-41]().
4. **Error Handling**: Mutations use a standardized `Error` and `BulkError` type system to provide granular feedback [saleor/graphql/core/types/common.py:156-183]().

**Sources:** [saleor/graphql/api.py:26](), [saleor/graphql/core/mutations.py:143-205](), [saleor/graphql/core/types/common.py:156-183](), [README.md:87]()

---

# Page: Development Setup and Configuration

# Development Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/backend.env](.devcontainer/backend.env)
- [.devcontainer/common.env](.devcontainer/common.env)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.semgrep/correctness/django/django-migration-wrong-app-config.py](.semgrep/correctness/django/django-migration-wrong-app-config.py)
- [.semgrep/correctness/django/django-migration-wrong-app-config.yaml](.semgrep/correctness/django/django-migration-wrong-app-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [saleor/__init__.py](saleor/__init__.py)
- [saleor/celeryconf.py](saleor/celeryconf.py)
- [saleor/checkout/migrations/0083_fix_shared_address_instances.py](saleor/checkout/migrations/0083_fix_shared_address_instances.py)
- [saleor/checkout/migrations/0087_merge_20251223_1336.py](saleor/checkout/migrations/0087_merge_20251223_1336.py)
- [saleor/checkout/migrations/0088_reapply_fix_shared_address_instances.py](saleor/checkout/migrations/0088_reapply_fix_shared_address_instances.py)
- [saleor/checkout/migrations/0093_propagate_checkout_delivery.py](saleor/checkout/migrations/0093_propagate_checkout_delivery.py)
- [saleor/checkout/migrations/tasks/saleor3_23.py](saleor/checkout/migrations/tasks/saleor3_23.py)
- [saleor/checkout/tests/test_migrations_tasks.py](saleor/checkout/tests/test_migrations_tasks.py)
- [saleor/core/auth_backend.py](saleor/core/auth_backend.py)
- [saleor/core/jwt.py](saleor/core/jwt.py)
- [saleor/core/jwt_manager.py](saleor/core/jwt_manager.py)
- [saleor/core/middleware.py](saleor/core/middleware.py)
- [saleor/core/tests/test_auth_backend_default_header.py](saleor/core/tests/test_auth_backend_default_header.py)
- [saleor/core/tests/test_auth_backend_saleor_header.py](saleor/core/tests/test_auth_backend_saleor_header.py)
- [saleor/core/tests/test_jwt.py](saleor/core/tests/test_jwt.py)
- [saleor/core/tests/test_jwt_manager.py](saleor/core/tests/test_jwt_manager.py)
- [saleor/core/tests/test_middleware.py](saleor/core/tests/test_middleware.py)
- [saleor/giftcard/migrations/0023_mark_gift_cards_search_vector_as_dirty.py](saleor/giftcard/migrations/0023_mark_gift_cards_search_vector_as_dirty.py)
- [saleor/graphql/core/descriptions.py](saleor/graphql/core/descriptions.py)
- [saleor/graphql/decorators.py](saleor/graphql/decorators.py)
- [saleor/graphql/middleware.py](saleor/graphql/middleware.py)
- [saleor/graphql/plugins/dataloaders.py](saleor/graphql/plugins/dataloaders.py)
- [saleor/graphql/tests/test_context.py](saleor/graphql/tests/test_context.py)
- [saleor/graphql/views.py](saleor/graphql/views.py)
- [saleor/order/migrations/0198_clean_duplicated_gift_lines.py](saleor/order/migrations/0198_clean_duplicated_gift_lines.py)
- [saleor/settings.py](saleor/settings.py)
- [saleor/tests/settings.py](saleor/tests/settings.py)
- [setup.cfg](setup.cfg)
- [templates/graphql/playground.html](templates/graphql/playground.html)
- [uv.lock](uv.lock)

</details>



This document covers the development environment setup, dependency management, configuration system, and build processes for Saleor. It focuses on the technical infrastructure needed to run Saleor in development and production environments, specifically highlighting the transition to `uv` for dependency management.

## Development Environment Architecture

The Saleor development environment consists of multiple interconnected components. The system has migrated to `uv` for Python package management and `poethepoet` for task orchestration.

```mermaid
graph TB
    subgraph "Development Environment"
        DEV["Developer Machine"]
        UV["uv Package Manager<br/>uv.lock"]
        PYTHON["Python 3.12 Runtime<br/>requires-python = '>=3.12,<3.13'"]
        NODE["Node.js Runtime<br/>node: '>=20 <22'"]
    end
    
    subgraph "Core Services"
        DJANGO["Django Application<br/>saleor.asgi:application"]
        CELERY["Celery Worker<br/>saleor.celeryconf:app"]
        BEAT["Celery Beat Scheduler<br/>DatabaseScheduler"]
    end
    
    subgraph "Data Layer"
        POSTGRES["PostgreSQL Database<br/>DATABASE_URL"]
        REDIS["Redis Cache/Broker<br/>CELERY_BROKER_URL"]
        STORAGE["File Storage<br/>STORAGES"]
    end
    
    subgraph "External Services"
        EMAIL["Email Service<br/>EMAIL_URL"]
        SENTRY["Sentry Monitoring<br/>sentry_sdk"]
        CLOUD["Cloud Storage<br/>AWS_S3/GCS/Azure"]
    end
    
    DEV --> UV
    UV --> PYTHON
    PYTHON --> DJANGO
    PYTHON --> CELERY
    PYTHON --> BEAT
    
    DJANGO --> POSTGRES
    DJANGO --> REDIS
    DJANGO --> STORAGE
    
    CELERY --> REDIS
    BEAT --> REDIS
    
    DJANGO --> EMAIL
    DJANGO --> SENTRY
    STORAGE --> CLOUD
```

**Sources:** [pyproject.toml:1-83](), [saleor/settings.py:1-151](), [package.json:4-7](), [Dockerfile:67-67]()

## Dependency Management with uv

Saleor uses `uv` for high-performance Python dependency management. It utilizes a `uv.lock` file to ensure reproducible environments and implements security cooldowns for packages.

### Dependency Security and Cooldowns
Saleor implements a 21-day cooldown period for automatic package updates to mitigate "Shai-Hulud" supply chain attacks. Specific critical packages like `cryptography`, `requests-hardened`, `pillow`, and `django` have manual overrides for security release timestamps.

| Package | Cooldown Logic | Implementation |
|----------|---------|-----------------|
| Global | 21 Days | `exclude-newer = "3 weeks"` |
| `cryptography` | Pin to 2026-06-12 | `tool.uv.exclude-newer-package` |
| `django` | Pin to 2026-07-07 | Security release alignment |

**Sources:** [pyproject.toml:138-157](), [uv.lock:11-20]()

### Core Dependencies Structure

```mermaid
graph LR
    subgraph "Runtime Dependencies"
        DJANGO["django[bcrypt]~=5.2.16<br/>Web Framework"]
        GRAPHENE["graphene<3.0<br/>GraphQL Library"]
        CELERY["celery[redis, sqs]>=5.6.3<br/>Task Queue"]
        PSYCOPG["psycopg[binary]>=3.3.4<br/>PostgreSQL Driver"]
    end
    
    subgraph "E-commerce & Utilities"
        STRIPE["stripe>=3.0.0<br/>Payment Gateway"]
        AUTH["authlib>=1.6.12<br/>OIDC/OAuth"]
        TELEMETRY["opentelemetry-sdk<br/>Observability"]
    end
    
    subgraph "Storage Backends"
        BOTO3["boto3~=1.43<br/>AWS S3"]
        GCLOUD["google-cloud-storage>=2.0.0<br/>GCS"]
        AZURE["azure-storage-blob>=12.29.0<br/>Azure"]
    end
    
    subgraph "Development Groups"
        PYTEST["pytest>=9.0.3<br/>Testing"]
        RUFF["ruff>=0.12.2<br/>Linting"]
        MYPY["django-stubs>=5.1.3<br/>Static Types"]
    end
```

**Sources:** [pyproject.toml:13-83](), [pyproject.toml:90-127]()

### PoeTask Configuration
The project uses `poethepoet` to define common development workflows.

| Task | Command | Purpose |
|------|---------|---------|
| `start` | `uvicorn saleor.asgi:application --reload` | Hot-reloading dev server |
| `worker` | `celery --app saleor.celeryconf:app worker -E` | Start task consumer |
| `scheduler` | `celery --app saleor.celeryconf:app beat...` | Start database-backed scheduler |
| `build-schema` | `python manage.py get_graphql_schema` | Update `schema.graphql` |
| `migrate` | `python manage.py migrate` | Apply DB changes |

**Sources:** [pyproject.toml:182-211]()

## Configuration Management System

Saleor's configuration is driven by environment variables, processed primarily in `saleor/settings.py`.

### Configuration Flow

```mermaid
graph TD
    ENV[".env / Shell Env"]
    UTIL["Utility Functions<br/>get_bool_from_env<br/>get_url_from_env"]
    SETTINGS["saleor/settings.py"]
    
    subgraph "Infrastructure Config"
        DB["DATABASES<br/>dj_database_url"]
        EMAIL["EMAIL_URL<br/>dj_email_url"]
        CACHE["CACHES<br/>django_cache_url"]
    end
    
    subgraph "Runtime Limits"
        RLIMIT["validate_and_set_rlimit<br/>SOFT_MEMORY_LIMIT_IN_MB"]
    end
    
    ENV --> UTIL
    UTIL --> SETTINGS
    SETTINGS --> DB
    SETTINGS --> EMAIL
    SETTINGS --> CACHE
    SETTINGS --> RLIMIT
```

**Sources:** [saleor/settings.py:59-84](), [saleor/settings.py:136-151](), [saleor/settings.py:166-185]()

### Database and Read Replicas
Saleor supports a primary-replica architecture. The `PrimaryReplicaRouter` manages routing logic, while `DATABASES` configuration allows for a separate `DATABASE_URL_REPLICA`.

*   **Default Connection:** `DATABASE_CONNECTION_DEFAULT_NAME = "default"`
*   **Replica Connection:** `DATABASE_CONNECTION_REPLICA_NAME = "replica"`
*   **Router:** `saleor.core.db_routers.PrimaryReplicaRouter`

**Sources:** [saleor/settings.py:123-153]()

## Docker and DevContainer Setup

The project provides a multi-stage `Dockerfile` and a `.devcontainer` configuration for standardized development.

### Dockerfile Stages
1.  **build-python**: Uses `ghcr.io/astral-sh/uv` to sync dependencies into `/usr/local` without installing the project itself as a package (`--no-install-project`).
2.  **final**: A `python:3.12-slim` image that copies the installed site-packages and runs `collectstatic`.

**Sources:** [Dockerfile:1-68]()

### DevContainer Integration
The `.devcontainer` directory includes a `docker-compose.yml` and specific `Dockerfile` to mount the local source code and provide a ready-to-use environment with PostgreSQL and Redis.

**Sources:** [.devcontainer/devcontainer.json](), [.devcontainer/Dockerfile]()

## Code Quality and Security Tools

### Pre-commit Hooks
The `.pre-commit-config.yaml` enforces strict quality gates before code is committed.

```mermaid
graph LR
    subgraph "Formatting & Linting"
        RUFF["Ruff & Ruff-Format"]
        WS["Trailing Whitespace"]
    end
    subgraph "Static Analysis"
        MYPY["Mypy (System Language)"]
        DEPTRY["Deptry (Dep Check)"]
    end
    subgraph "Security & Integrity"
        SEMGREP["Semgrep (.semgrep/ config)"]
        UVLOCK["uv-lock check"]
        MIG["Migration Check"]
        GQL["GraphQL Schema Check"]
    end
    
    RUFF --> MYPY
    MYPY --> SEMGREP
    SEMGREP --> MIG
```

**Sources:** [.pre-commit-config.yaml:1-80]()

### Semgrep and Claude Skills
Saleor includes custom `semgrep` rules in the `.semgrep/` directory to catch Django-specific anti-patterns (e.g., wrong app config in migrations). For contributors using Claude, the `.claude/skills/` directory contains specialized instructions for maintaining codebase consistency.

**Sources:** [.gitignore:11-13](), [.semgrep/correctness/django/django-migration-wrong-app-config.yaml:1-10]()

## Build and Release Process

### GraphQL Schema Generation
The GraphQL schema is a source of truth. Changes to models or resolvers require regenerating the schema file used by frontend tools.
*   **Command:** `python manage.py get_graphql_schema`
*   **Output:** `saleor/graphql/schema.graphql`

**Sources:** [pyproject.toml:192-194](), [.pre-commit-config.yaml:75-79]()

### Release Management
Saleor uses `release-it` (Node.js tool) to handle version bumping across `package.json`, `pyproject.toml`, and `saleor/__init__.py`.
*   **Tooling:** `release-it` with `@release-it/bumper`.
*   **Command:** `npm run release` (aliased as `poe release`).

**Sources:** [package.json:22-24](), [pyproject.toml:202-208]()

---

# Page: GraphQL API

# GraphQL API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/core/auth_backend.py](saleor/core/auth_backend.py)
- [saleor/core/jwt.py](saleor/core/jwt.py)
- [saleor/core/jwt_manager.py](saleor/core/jwt_manager.py)
- [saleor/core/middleware.py](saleor/core/middleware.py)
- [saleor/core/tests/test_auth_backend_default_header.py](saleor/core/tests/test_auth_backend_default_header.py)
- [saleor/core/tests/test_auth_backend_saleor_header.py](saleor/core/tests/test_auth_backend_saleor_header.py)
- [saleor/core/tests/test_jwt.py](saleor/core/tests/test_jwt.py)
- [saleor/core/tests/test_jwt_manager.py](saleor/core/tests/test_jwt_manager.py)
- [saleor/core/tests/test_middleware.py](saleor/core/tests/test_middleware.py)
- [saleor/graphql/account/mutations/base.py](saleor/graphql/account/mutations/base.py)
- [saleor/graphql/api.py](saleor/graphql/api.py)
- [saleor/graphql/core/enums.py](saleor/graphql/core/enums.py)
- [saleor/graphql/core/mutations.py](saleor/graphql/core/mutations.py)
- [saleor/graphql/core/types/__init__.py](saleor/graphql/core/types/__init__.py)
- [saleor/graphql/core/types/common.py](saleor/graphql/core/types/common.py)
- [saleor/graphql/core/utils/error_codes.py](saleor/graphql/core/utils/error_codes.py)
- [saleor/graphql/decorators.py](saleor/graphql/decorators.py)
- [saleor/graphql/middleware.py](saleor/graphql/middleware.py)
- [saleor/graphql/plugins/dataloaders.py](saleor/graphql/plugins/dataloaders.py)
- [saleor/graphql/product/mutations/attributes.py](saleor/graphql/product/mutations/attributes.py)
- [saleor/graphql/shop/mutations/__init__.py](saleor/graphql/shop/mutations/__init__.py)
- [saleor/graphql/shop/schema.py](saleor/graphql/shop/schema.py)
- [saleor/graphql/tests/test_context.py](saleor/graphql/tests/test_context.py)
- [saleor/graphql/views.py](saleor/graphql/views.py)
- [saleor/settings.py](saleor/settings.py)
- [saleor/site/error_codes.py](saleor/site/error_codes.py)
- [saleor/tests/settings.py](saleor/tests/settings.py)
- [saleor/warehouse/error_codes.py](saleor/warehouse/error_codes.py)
- [templates/graphql/playground.html](templates/graphql/playground.html)

</details>



Saleor is a GraphQL-native e-commerce platform. Its API is the primary interface for all client applications, including the Saleor Dashboard and storefronts. The API provides a unified, type-safe interface for managing products, orders, customers, and all other e-commerce operations.

For information about specific business domains like checkout processing, see [Checkout and Order Processing](#4). For details about data models, see [Data Models](#3).

## Architecture Overview

The API is built using `graphene` and a custom `GraphQLView` [saleor/graphql/views.py:85-128]() that handles incoming requests. The schema is composed by merging queries and mutations from various domain-specific modules into a single `Query` and `Mutation` class [saleor/graphql/api.py:92-145]().

```mermaid
graph TD
    Client["Client Applications"]
    View["GraphQLView"]
    Schema["GraphQL Schema"]
    
    subgraph "Schema Composition (api.py)"
        Mutation["class Mutation"]
        Query["class Query"]
        Subscription["class Subscription"]
    end
    
    subgraph "Domain Modules"
        Product["ProductQueries/Mutations"]
        Order["OrderQueries/Mutations"]
        Checkout["CheckoutQueries/Mutations"]
        Account["AccountQueries/Mutations"]
    end
    
    Client -->|"POST /graphql/"| View
    View --> Schema
    Schema --> Mutation
    Schema --> Query
    Mutation --> Product
    Mutation --> Order
    Mutation --> Checkout
    Mutation --> Account
    Query --> Product
    Query --> Order
```

**Sources:** [saleor/graphql/api.py:92-145](), [saleor/graphql/views.py:85-128]()

## Request Processing Pipeline

The `GraphQLView` orchestrates the request lifecycle, including parsing, authentication, validation, and execution.

1.  **Parsing:** The view parses the request body, supporting both single queries and batching [saleor/graphql/views.py:172-218]().
2.  **Authentication:** The request context is populated with the user or app using JWT or header-based authentication [saleor/graphql/context.py:100-150]().
3.  **Validation:** Queries are validated against the schema and checked for complexity using query cost validation [saleor/graphql/views.py:353-382]().
4.  **Execution:** The query is executed, and field-level usage is recorded for monitoring [saleor/graphql/api.py:59-90]().

**Sources:** [saleor/graphql/views.py:172-218](), [saleor/graphql/api.py:59-90](), [saleor/graphql/views.py:353-382]()

## Authentication and Authorization

Saleor uses a multi-layered authentication system. Requesters can be `User` (customers/staff) or `App` instances [saleor/core/middleware.py:13]().

### Authentication Methods
*   **JWT Tokens:** Used for user authentication. Tokens are signed using a `JWTManager` [saleor/core/jwt.py:69-72]().
*   **Bearer Tokens:** Used for App-to-App or Dashboard-to-API communication.
*   **Refresh Tokens:** Managed via HTTP-only cookies for security [saleor/core/middleware.py:18-41]().

### Permissions
Authorization is enforced using decorators like `permission_required` and metadata in mutation classes [saleor/graphql/core/mutations.py:195-203](). Mutations define required permissions in their `Meta` class, which are automatically validated before execution [saleor/graphql/core/mutations.py:143-160]().

**Sources:** [saleor/core/jwt.py:69-72](), [saleor/core/middleware.py:18-41](), [saleor/graphql/core/mutations.py:143-160]()

## Error Handling Pattern

Saleor uses a structured error handling pattern. Instead of relying solely on top-level GraphQL errors, mutations return a list of domain-specific error objects.

```mermaid
graph TD
    Mutation["Mutation Execution"]
    ValError["ValidationError (Django)"]
    Conv["validation_error_to_error_type"]
    Response["Mutation Response"]
    
    Mutation -->|"Raises"| ValError
    ValError --> Conv
    Conv -->|"Populates"| Response
    
    subgraph "Error Object (common.py)"
        Field["field: String"]
        Message["message: String"]
        Code["code: Enum"]
    end
    
    Response --> Error
```

Common error types include `AccountError`, `ProductError`, and `OrderError`, all inheriting from a base `Error` type [saleor/graphql/core/types/common.py:156-220]().

**Sources:** [saleor/graphql/core/mutations.py:87-118](), [saleor/graphql/core/types/common.py:156-220]()

## Core Infrastructure Details

For deep technical details on the underlying GraphQL mechanics, see the child pages:

*   [GraphQL Infrastructure](#2.6) — Detailed look at query cost validation, `WhereInput` filtering logic, pagination, and the `Dataloader` pattern used for performance.
*   [Product and Attribute API](#2.1) — Catalog management including complex attribute systems and media handling.
*   [Order API](#2.2) — The state machine and lifecycle management for orders and fulfillments.
*   [Checkout API](#2.3) — The high-performance checkout flow and cart management.
*   [Account API](#2.4) — Authentication, staff management, and OpenID Connect (OIDC) integration.
*   [Payment API](#2.5) — The `TransactionItem` architecture and payment gateway abstraction.
*   [Discount and Promotion API](#2.7) — Rule-based promotions and catalogue predicates.
*   [Shipping, Tax, and Translation API](#2.8) — Logistics, tax calculation plugins, and multi-language support.

**Sources:** [saleor/graphql/api.py:21-53](), [saleor/graphql/core/types/common.py:9-27]()

---

# Page: Product and Attribute API

# Product and Attribute API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [conftest.py](conftest.py)
- [saleor/attribute/error_codes.py](saleor/attribute/error_codes.py)
- [saleor/attribute/migrations/0008_auto_20210407_0632.py](saleor/attribute/migrations/0008_auto_20210407_0632.py)
- [saleor/attribute/search.py](saleor/attribute/search.py)
- [saleor/attribute/tests/fixtures/attribute.py](saleor/attribute/tests/fixtures/attribute.py)
- [saleor/core/db/fields.py](saleor/core/db/fields.py)
- [saleor/core/utils/batches.py](saleor/core/utils/batches.py)
- [saleor/graphql/attribute/filters.py](saleor/graphql/attribute/filters.py)
- [saleor/graphql/attribute/mutations/__init__.py](saleor/graphql/attribute/mutations/__init__.py)
- [saleor/graphql/attribute/mutations/attribute_bulk_create.py](saleor/graphql/attribute/mutations/attribute_bulk_create.py)
- [saleor/graphql/attribute/mutations/attribute_bulk_update.py](saleor/graphql/attribute/mutations/attribute_bulk_update.py)
- [saleor/graphql/attribute/mutations/attribute_create.py](saleor/graphql/attribute/mutations/attribute_create.py)
- [saleor/graphql/attribute/mutations/attribute_delete.py](saleor/graphql/attribute/mutations/attribute_delete.py)
- [saleor/graphql/attribute/mutations/attribute_reorder_values.py](saleor/graphql/attribute/mutations/attribute_reorder_values.py)
- [saleor/graphql/attribute/mutations/attribute_update.py](saleor/graphql/attribute/mutations/attribute_update.py)
- [saleor/graphql/attribute/mutations/attribute_value_create.py](saleor/graphql/attribute/mutations/attribute_value_create.py)
- [saleor/graphql/attribute/mutations/attribute_value_delete.py](saleor/graphql/attribute/mutations/attribute_value_delete.py)
- [saleor/graphql/attribute/mutations/attribute_value_update.py](saleor/graphql/attribute/mutations/attribute_value_update.py)
- [saleor/graphql/attribute/mutations/base_reorder_attributes.py](saleor/graphql/attribute/mutations/base_reorder_attributes.py)
- [saleor/graphql/attribute/mutations/mixins.py](saleor/graphql/attribute/mutations/mixins.py)
- [saleor/graphql/attribute/tests/mutations/test_attribute_bulk_create.py](saleor/graphql/attribute/tests/mutations/test_attribute_bulk_create.py)
- [saleor/graphql/attribute/tests/mutations/test_attribute_bulk_update.py](saleor/graphql/attribute/tests/mutations/test_attribute_bulk_update.py)
- [saleor/graphql/attribute/tests/mutations/test_attribute_create.py](saleor/graphql/attribute/tests/mutations/test_attribute_create.py)
- [saleor/graphql/attribute/tests/mutations/test_attribute_delete.py](saleor/graphql/attribute/tests/mutations/test_attribute_delete.py)
- [saleor/graphql/attribute/tests/mutations/test_attribute_update.py](saleor/graphql/attribute/tests/mutations/test_attribute_update.py)
- [saleor/graphql/attribute/tests/mutations/test_attribute_value_create.py](saleor/graphql/attribute/tests/mutations/test_attribute_value_create.py)
- [saleor/graphql/attribute/tests/mutations/test_attribute_value_delete.py](saleor/graphql/attribute/tests/mutations/test_attribute_value_delete.py)
- [saleor/graphql/attribute/tests/mutations/test_attribute_value_update.py](saleor/graphql/attribute/tests/mutations/test_attribute_value_update.py)
- [saleor/graphql/attribute/tests/queries/test_attribute_filter.py](saleor/graphql/attribute/tests/queries/test_attribute_filter.py)
- [saleor/graphql/attribute/tests/queries/test_attribute_query.py](saleor/graphql/attribute/tests/queries/test_attribute_query.py)
- [saleor/graphql/attribute/tests/queries/test_attribute_where.py](saleor/graphql/attribute/tests/queries/test_attribute_where.py)
- [saleor/graphql/attribute/tests/queries/test_selected_attribute.py](saleor/graphql/attribute/tests/queries/test_selected_attribute.py)
- [saleor/graphql/attribute/tests/test_utils.py](saleor/graphql/attribute/tests/test_utils.py)
- [saleor/graphql/attribute/tests/type_handlers/test_reference_handler.py](saleor/graphql/attribute/tests/type_handlers/test_reference_handler.py)
- [saleor/graphql/attribute/types.py](saleor/graphql/attribute/types.py)
- [saleor/graphql/attribute/utils/attribute_assignment.py](saleor/graphql/attribute/utils/attribute_assignment.py)
- [saleor/graphql/attribute/utils/shared.py](saleor/graphql/attribute/utils/shared.py)
- [saleor/graphql/attribute/utils/type_handlers.py](saleor/graphql/attribute/utils/type_handlers.py)
- [saleor/graphql/checkout/tests/test_checkout.py](saleor/graphql/checkout/tests/test_checkout.py)
- [saleor/graphql/checkout/types.py](saleor/graphql/checkout/types.py)
- [saleor/graphql/core/tests/test_file_validation.py](saleor/graphql/core/tests/test_file_validation.py)
- [saleor/graphql/core/utils/reordering.py](saleor/graphql/core/utils/reordering.py)
- [saleor/graphql/core/validators/file.py](saleor/graphql/core/validators/file.py)
- [saleor/graphql/discount/tests/queries/test_sale.py](saleor/graphql/discount/tests/queries/test_sale.py)
- [saleor/graphql/discount/tests/queries/test_sales.py](saleor/graphql/discount/tests/queries/test_sales.py)
- [saleor/graphql/discount/tests/queries/test_sales_filtering.py](saleor/graphql/discount/tests/queries/test_sales_filtering.py)
- [saleor/graphql/discount/tests/queries/test_sales_pagination.py](saleor/graphql/discount/tests/queries/test_sales_pagination.py)
- [saleor/graphql/discount/tests/queries/test_sales_sorting.py](saleor/graphql/discount/tests/queries/test_sales_sorting.py)
- [saleor/graphql/discount/tests/queries/test_voucher.py](saleor/graphql/discount/tests/queries/test_voucher.py)
- [saleor/graphql/discount/types/discounts.py](saleor/graphql/discount/types/discounts.py)
- [saleor/graphql/discount/types/sales.py](saleor/graphql/discount/types/sales.py)
- [saleor/graphql/discount/types/vouchers.py](saleor/graphql/discount/types/vouchers.py)
- [saleor/graphql/menu/dataloaders.py](saleor/graphql/menu/dataloaders.py)
- [saleor/graphql/order/tests/benchmark/test_order.py](saleor/graphql/order/tests/benchmark/test_order.py)
- [saleor/graphql/order/types.py](saleor/graphql/order/types.py)
- [saleor/graphql/page/dataloaders.py](saleor/graphql/page/dataloaders.py)
- [saleor/graphql/page/mutations/page_create.py](saleor/graphql/page/mutations/page_create.py)
- [saleor/graphql/page/mutations/page_delete.py](saleor/graphql/page/mutations/page_delete.py)
- [saleor/graphql/page/mutations/page_reorder_attribute_values.py](saleor/graphql/page/mutations/page_reorder_attribute_values.py)
- [saleor/graphql/page/mutations/page_update.py](saleor/graphql/page/mutations/page_update.py)
- [saleor/graphql/page/tests/mutations/test_page_create.py](saleor/graphql/page/tests/mutations/test_page_create.py)
- [saleor/graphql/page/tests/mutations/test_page_update.py](saleor/graphql/page/tests/mutations/test_page_update.py)
- [saleor/graphql/product/bulk_mutations/product_bulk_create.py](saleor/graphql/product/bulk_mutations/product_bulk_create.py)
- [saleor/graphql/product/bulk_mutations/product_variant_bulk_create.py](saleor/graphql/product/bulk_mutations/product_variant_bulk_create.py)
- [saleor/graphql/product/bulk_mutations/product_variant_bulk_update.py](saleor/graphql/product/bulk_mutations/product_variant_bulk_update.py)
- [saleor/graphql/product/dataloaders/__init__.py](saleor/graphql/product/dataloaders/__init__.py)
- [saleor/graphql/product/dataloaders/attributes.py](saleor/graphql/product/dataloaders/attributes.py)
- [saleor/graphql/product/dataloaders/products.py](saleor/graphql/product/dataloaders/products.py)
- [saleor/graphql/product/filters/product_type.py](saleor/graphql/product/filters/product_type.py)
- [saleor/graphql/product/mutations/collection/collection_create.py](saleor/graphql/product/mutations/collection/collection_create.py)
- [saleor/graphql/product/mutations/collection/collection_delete.py](saleor/graphql/product/mutations/collection/collection_delete.py)
- [saleor/graphql/product/mutations/collection/collection_reorder_products.py](saleor/graphql/product/mutations/collection/collection_reorder_products.py)
- [saleor/graphql/product/mutations/product/product_cleaner.py](saleor/graphql/product/mutations/product/product_cleaner.py)
- [saleor/graphql/product/mutations/product/product_create.py](saleor/graphql/product/mutations/product/product_create.py)
- [saleor/graphql/product/mutations/product/product_media_create.py](saleor/graphql/product/mutations/product/product_media_create.py)
- [saleor/graphql/product/mutations/product/product_update.py](saleor/graphql/product/mutations/product/product_update.py)
- [saleor/graphql/product/mutations/product_type/product_type_create.py](saleor/graphql/product/mutations/product_type/product_type_create.py)
- [saleor/graphql/product/mutations/product_variant/product_variant_cleaner.py](saleor/graphql/product/mutations/product_variant/product_variant_cleaner.py)
- [saleor/graphql/product/mutations/product_variant/product_variant_create.py](saleor/graphql/product/mutations/product_variant/product_variant_create.py)
- [saleor/graphql/product/mutations/product_variant/product_variant_delete.py](saleor/graphql/product/mutations/product_variant/product_variant_delete.py)
- [saleor/graphql/product/mutations/product_variant/product_variant_update.py](saleor/graphql/product/mutations/product_variant/product_variant_update.py)
- [saleor/graphql/product/mutations/utils.py](saleor/graphql/product/mutations/utils.py)
- [saleor/graphql/product/resolvers.py](saleor/graphql/product/resolvers.py)
- [saleor/graphql/product/schema.py](saleor/graphql/product/schema.py)
- [saleor/graphql/product/sorters.py](saleor/graphql/product/sorters.py)
- [saleor/graphql/product/tests/benchmark/test_category.py](saleor/graphql/product/tests/benchmark/test_category.py)
- [saleor/graphql/product/tests/benchmark/test_collection.py](saleor/graphql/product/tests/benchmark/test_collection.py)
- [saleor/graphql/product/tests/benchmark/test_product.py](saleor/graphql/product/tests/benchmark/test_product.py)
- [saleor/graphql/product/tests/benchmark/test_variant.py](saleor/graphql/product/tests/benchmark/test_variant.py)
- [saleor/graphql/product/tests/deprecated/test_utils.py](saleor/graphql/product/tests/deprecated/test_utils.py)
- [saleor/graphql/product/tests/mutations/test_product_bulk_create.py](saleor/graphql/product/tests/mutations/test_product_bulk_create.py)
- [saleor/graphql/product/tests/mutations/test_product_create.py](saleor/graphql/product/tests/mutations/test_product_create.py)
- [saleor/graphql/product/tests/mutations/test_product_media_create.py](saleor/graphql/product/tests/mutations/test_product_media_create.py)
- [saleor/graphql/product/tests/mutations/test_product_update.py](saleor/graphql/product/tests/mutations/test_product_update.py)
- [saleor/graphql/product/tests/mutations/test_product_variant_bulk_create.py](saleor/graphql/product/tests/mutations/test_product_variant_bulk_create.py)
- [saleor/graphql/product/tests/mutations/test_product_variant_bulk_update.py](saleor/graphql/product/tests/mutations/test_product_variant_bulk_update.py)
- [saleor/graphql/product/tests/mutations/test_product_variant_create.py](saleor/graphql/product/tests/mutations/test_product_variant_create.py)
- [saleor/graphql/product/tests/mutations/test_product_variant_update.py](saleor/graphql/product/tests/mutations/test_product_variant_update.py)
- [saleor/graphql/product/tests/queries/test_categories_query.py](saleor/graphql/product/tests/queries/test_categories_query.py)
- [saleor/graphql/product/tests/queries/test_collections_query.py](saleor/graphql/product/tests/queries/test_collections_query.py)
- [saleor/graphql/product/tests/queries/test_product_query.py](saleor/graphql/product/tests/queries/test_product_query.py)
- [saleor/graphql/product/tests/queries/test_product_variant_query.py](saleor/graphql/product/tests/queries/test_product_variant_query.py)
- [saleor/graphql/product/tests/queries/test_variant_query.py](saleor/graphql/product/tests/queries/test_variant_query.py)
- [saleor/graphql/product/tests/test_product_sorting.py](saleor/graphql/product/tests/test_product_sorting.py)
- [saleor/graphql/product/types/categories.py](saleor/graphql/product/types/categories.py)
- [saleor/graphql/product/types/collections.py](saleor/graphql/product/types/collections.py)
- [saleor/graphql/product/types/products.py](saleor/graphql/product/types/products.py)
- [saleor/graphql/product/utils.py](saleor/graphql/product/utils.py)
- [saleor/graphql/query_cost_map.py](saleor/graphql/query_cost_map.py)
- [saleor/graphql/schema.graphql](saleor/graphql/schema.graphql)
- [saleor/graphql/shop/tests/benchmark/test_homepage.py](saleor/graphql/shop/tests/benchmark/test_homepage.py)
- [saleor/graphql/shop/types.py](saleor/graphql/shop/types.py)
- [saleor/menu/migrations/0001_initial.py](saleor/menu/migrations/0001_initial.py)
- [saleor/menu/models.py](saleor/menu/models.py)
- [saleor/page/models.py](saleor/page/models.py)
- [saleor/product/__init__.py](saleor/product/__init__.py)
- [saleor/product/error_codes.py](saleor/product/error_codes.py)
- [saleor/product/managers.py](saleor/product/managers.py)
- [saleor/product/migrations/0203_alter_productmedia_external_url.py](saleor/product/migrations/0203_alter_productmedia_external_url.py)
- [saleor/product/migrations/0205_merge_20260615_1308.py](saleor/product/migrations/0205_merge_20260615_1308.py)
- [saleor/product/models.py](saleor/product/models.py)
- [saleor/product/tests/test_collections_availability.py](saleor/product/tests/test_collections_availability.py)
- [saleor/site/models.py](saleor/site/models.py)
- [saleor/tests/e2e/checkout/test_buy_gift_card_in_the_checkout.py](saleor/tests/e2e/checkout/test_buy_gift_card_in_the_checkout.py)
- [saleor/tests/e2e/product/utils/product_type.py](saleor/tests/e2e/product/utils/product_type.py)
- [saleor/tests/fixtures.py](saleor/tests/fixtures.py)
- [saleor/thumbnail/__init__.py](saleor/thumbnail/__init__.py)
- [saleor/thumbnail/tests/test_utils.py](saleor/thumbnail/tests/test_utils.py)
- [saleor/thumbnail/tests/test_views.py](saleor/thumbnail/tests/test_views.py)
- [saleor/thumbnail/utils.py](saleor/thumbnail/utils.py)
- [saleor/thumbnail/views.py](saleor/thumbnail/views.py)

</details>



The Product and Attribute API in Saleor provides comprehensive access to product data, including product variants, categories, collections, and attributes. This document covers the core models, GraphQL queries and mutations, and usage patterns for managing product-related entities in the Saleor e-commerce platform.

## Core Data Models

The Product and Attribute API is built around several key data models that form the foundation of Saleor's product management system.

### Product Model Hierarchy

```mermaid
classDiagram
    class Product {
        id: ID
        name: String
        slug: String
        description: JSONString
        category: Category
        product_type: ProductType
        default_variant: ProductVariant
        search_document: String
        updated_at: DateTime
        external_reference: String
    }
    
    class ProductType {
        id: ID
        name: String
        slug: String
        kind: ProductTypeKind
        is_shipping_required: Boolean
        weight: Weight
        tax_class: TaxClass
        has_variants: Boolean
    }
    
    class ProductVariant {
        id: ID
        sku: String
        name: String
        product: Product
        track_inventory: Boolean
        is_preorder: Boolean
        preorder_end_date: DateTime
        external_reference: String
    }
    
    class Category {
        id: ID
        name: String
        slug: String
        parent: Category
        children: [Category]
        background_image: String
    }
    
    class Collection {
        id: ID
        name: String
        slug: String
        products: [Product]
        background_image: String
    }
    
    Product --> ProductType : "product_type [saleor/product/models.py:177]"
    Product --> Category : "category [saleor/product/models.py:188]"
    Product --> ProductVariant : "default_variant [saleor/product/models.py:203]"
    ProductVariant --> Product : "product [saleor/product/models.py:356]"
    Category --> Category : "parent/children [saleor/product/models.py:63]"
```

Sources: [saleor/product/models.py:57-88](), [saleor/product/models.py:127-173](), [saleor/product/models.py:176-245](), [saleor/product/models.py:349-459](), [saleor/product/models.py:707-750]().

## Attribute System

### Attribute Types and Input Types

Attributes are highly configurable and support various types of values through the `input_type` property.

```mermaid
flowchart TD
    subgraph "Attribute Input Types [saleor/attribute/__init__.py]"
        direction TB
        DROPDOWN["DROPDOWN"]
        MULTISELECT["MULTISELECT"]
        FILE["FILE"]
        REFERENCE["REFERENCE"]
        NUMERIC["NUMERIC"]
        RICH_TEXT["RICH_TEXT"]
        PLAIN_TEXT["PLAIN_TEXT"]
        SWATCH["SWATCH"]
        BOOLEAN["BOOLEAN"]
        DATE["DATE"]
        DATE_TIME["DATE_TIME"]
    end
    
    subgraph "Variant Selection Eligibility"
        direction TB
        VARIANT_SELECTION["Allowed in variant selection:
        - DROPDOWN
        - SWATCH
        - BOOLEAN
        - NUMERIC"]
    end
    
    DROPDOWN --- VARIANT_SELECTION
    SWATCH --- VARIANT_SELECTION
    BOOLEAN --- VARIANT_SELECTION
    NUMERIC --- VARIANT_SELECTION
```

Sources: [saleor/attribute/__init__.py:23-56](), [saleor/graphql/attribute/types.py:50-147]().

## GraphQL API Structure

The Product API is exposed via `ProductQueries` and `ProductMutations` in the GraphQL schema.

### Core Queries

| Field | Type | Description |
|-------|------|-------------|
| `products` | `ProductCountableConnection` | List of products with `ProductWhereInput` filtering. |
| `product` | `Product` | Look up by `id`, `slug`, or `externalReference`. |
| `categories` | `CategoryCountableConnection` | Category tree navigation. |
| `collections` | `CollectionCountableConnection` | List of shop collections. |
| `productVariants` | `ProductVariantCountableConnection` | List of variants with stock and availability filters. |

Sources: [saleor/graphql/product/schema.py:140-361](), [saleor/graphql/product/resolvers.py:88-139]().

### Bulk Mutations

Saleor provides high-performance bulk mutations for catalog management. As of Saleor 3.24, these are subject to a `BULK_DELETE_LIMIT` (default 100).

*   `productBulkDelete`: Deletes products by IDs. [saleor/graphql/product/bulk_mutations/product_bulk_delete.py]()
*   `productVariantBulkCreate`: Create multiple variants for a product. [saleor/graphql/product/bulk_mutations/product_variant_bulk_create.py]()
*   `productVariantBulkUpdate`: Update multiple variants in one call. [saleor/graphql/product/bulk_mutations/product_variant_bulk_update.py]()
*   `productVariantStocksUpdate`: Bulk update stock levels. [saleor/graphql/product/bulk_mutations/product_variant_stocks_update.py]()

Sources: [CHANGELOG.md:17-17](), [saleor/graphql/product/schema.py:41-54]().

## Filtering and Sorting

### Modern Filtering (WhereInput)

The `ProductWhereInput` allows for complex boolean logic (`AND`, `OR`) and deep filtering.

```graphql
query {
  products(
    where: {
      AND: [
        { category: { oneOf: ["Q2F0ZWdvcnk6MQ=="] } },
        { price: { range: { gte: 10, lte: 100 } } }
      ],
      attributes: [
        { slug: "color", values: ["red"] }
      ]
    },
    channel: "default-channel",
    first: 10
  ) {
    edges {
      node {
        name
      }
    }
  }
}
```

Sources: [saleor/graphql/product/filters/product.py:301-340](), [saleor/graphql/product/schema.py:260-275]().

### Stock Availability Filtering

Variants can be filtered by their stock status for a specific channel using `stockAvailability` and `stocks` filters in the `productVariants` query.

Sources: [CHANGELOG.md:28-28](), [saleor/graphql/product/filters/product_variant.py:155-158]().

## Product Variants and Pricing

Product variants represent specific versions of a product (e.g., Size: L, Color: Blue). Pricing and availability are channel-specific.

### Pricing Logic Flow

```mermaid
flowchart TD
    Variant["ProductVariant [saleor/product/models.py]"]
    Listing["ProductVariantChannelListing [saleor/product/models.py]"]
    TaxClass["TaxClass [saleor/tax/models.py]"]
    Channel["Channel [saleor/channel/models.py]"]
    
    Variant --> Listing
    Listing --> Channel
    Listing -->|"price_amount"| Money["Money"]
    Listing -->|"tax_class"| TaxClass
    
    subgraph "Pricing Resolver [saleor/graphql/product/types/products.py]"
        ResolvePricing["resolve_pricing"]
        Availability["get_variant_availability"]
    end
    
    Listing --> ResolvePricing
    ResolvePricing -->|"TaxedMoney"| GraphQL["GraphQL Pricing Field"]
```

Sources: [saleor/product/models.py:484-552](), [saleor/graphql/product/types/products.py:22-31](), [saleor/graphql/product/types/products.py:195-210]().

## Media and Content

### Product Media

Products and variants support images and videos. Media is managed via `ProductMedia` model.

*   `productMediaCreate`: Upload new media. [saleor/graphql/product/mutations/product/product_media_create.py]()
*   `variantMediaAssign`: Associate existing media with a specific variant. [saleor/graphql/product/mutations/product_variant/variant_media_assign.py]()

Sources: [saleor/product/models.py:560-598](), [saleor/graphql/product/schema.py:73-88]().

### Digital Products

Digital content is handled via the `DigitalContent` model attached to a variant. The legacy digital content tables (`product_digitalcontent`) were removed in version 3.24.

Sources: [CHANGELOG.md:41-41](), [saleor/product/models.py:600-641]().

## Permissions

Access to the Product API is governed by several permissions:

*   `MANAGE_PRODUCTS`: Required for creating, updating, and deleting products/variants.
*   `MANAGE_PRODUCT_TYPES_AND_ATTRIBUTES`: Required for managing the schema (ProductTypes and Attributes).
*   `ALL_PRODUCTS_PERMISSIONS`: A group of permissions (`MANAGE_ORDERS`, `MANAGE_DISCOUNTS`, `MANAGE_PRODUCTS`) that allow viewing unpublished items.

Sources: [saleor/product/models.py:48-54](), [saleor/product/models.py:153-158](), [saleor/permission/enums.py:33-38]().

---

# Page: Order API

# Order API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/account/__init__.py](saleor/account/__init__.py)
- [saleor/account/events.py](saleor/account/events.py)
- [saleor/account/models.py](saleor/account/models.py)
- [saleor/graphql/account/filters.py](saleor/graphql/account/filters.py)
- [saleor/graphql/account/resolvers.py](saleor/graphql/account/resolvers.py)
- [saleor/graphql/account/schema.py](saleor/graphql/account/schema.py)
- [saleor/graphql/account/tests/queries/test_customers_where_filtering.py](saleor/graphql/account/tests/queries/test_customers_where_filtering.py)
- [saleor/graphql/account/types.py](saleor/graphql/account/types.py)
- [saleor/graphql/account/utils.py](saleor/graphql/account/utils.py)
- [saleor/graphql/checkout/resolvers.py](saleor/graphql/checkout/resolvers.py)
- [saleor/graphql/checkout/schema.py](saleor/graphql/checkout/schema.py)
- [saleor/graphql/checkout/tests/benchmark/test_checkout.py](saleor/graphql/checkout/tests/benchmark/test_checkout.py)
- [saleor/graphql/core/filters/where_filters.py](saleor/graphql/core/filters/where_filters.py)
- [saleor/graphql/core/filters/where_input.py](saleor/graphql/core/filters/where_input.py)
- [saleor/graphql/discount/filters.py](saleor/graphql/discount/filters.py)
- [saleor/graphql/order/bulk_mutations/order_bulk_create.py](saleor/graphql/order/bulk_mutations/order_bulk_create.py)
- [saleor/graphql/order/dataloaders.py](saleor/graphql/order/dataloaders.py)
- [saleor/graphql/order/filters.py](saleor/graphql/order/filters.py)
- [saleor/graphql/order/mutations/draft_order_complete.py](saleor/graphql/order/mutations/draft_order_complete.py)
- [saleor/graphql/order/mutations/draft_order_create.py](saleor/graphql/order/mutations/draft_order_create.py)
- [saleor/graphql/order/mutations/draft_order_update.py](saleor/graphql/order/mutations/draft_order_update.py)
- [saleor/graphql/order/mutations/order_fulfill.py](saleor/graphql/order/mutations/order_fulfill.py)
- [saleor/graphql/order/mutations/order_update.py](saleor/graphql/order/mutations/order_update.py)
- [saleor/graphql/order/mutations/order_update_shipping.py](saleor/graphql/order/mutations/order_update_shipping.py)
- [saleor/graphql/order/mutations/utils.py](saleor/graphql/order/mutations/utils.py)
- [saleor/graphql/order/resolvers.py](saleor/graphql/order/resolvers.py)
- [saleor/graphql/order/schema.py](saleor/graphql/order/schema.py)
- [saleor/graphql/order/tests/dataloaders/__init__.py](saleor/graphql/order/tests/dataloaders/__init__.py)
- [saleor/graphql/order/tests/dataloaders/test_order_shipping_methods.py](saleor/graphql/order/tests/dataloaders/test_order_shipping_methods.py)
- [saleor/graphql/order/tests/mutations/test_draft_order_complete.py](saleor/graphql/order/tests/mutations/test_draft_order_complete.py)
- [saleor/graphql/order/tests/mutations/test_draft_order_create.py](saleor/graphql/order/tests/mutations/test_draft_order_create.py)
- [saleor/graphql/order/tests/mutations/test_draft_order_update.py](saleor/graphql/order/tests/mutations/test_draft_order_update.py)
- [saleor/graphql/order/tests/mutations/test_order_bulk_create.py](saleor/graphql/order/tests/mutations/test_order_bulk_create.py)
- [saleor/graphql/order/tests/mutations/test_order_cancel.py](saleor/graphql/order/tests/mutations/test_order_cancel.py)
- [saleor/graphql/order/tests/mutations/test_order_confirm.py](saleor/graphql/order/tests/mutations/test_order_confirm.py)
- [saleor/graphql/order/tests/mutations/test_order_fulfill.py](saleor/graphql/order/tests/mutations/test_order_fulfill.py)
- [saleor/graphql/order/tests/mutations/test_order_line_delete.py](saleor/graphql/order/tests/mutations/test_order_line_delete.py)
- [saleor/graphql/order/tests/mutations/test_order_line_update.py](saleor/graphql/order/tests/mutations/test_order_line_update.py)
- [saleor/graphql/order/tests/mutations/test_order_lines_create.py](saleor/graphql/order/tests/mutations/test_order_lines_create.py)
- [saleor/graphql/order/tests/mutations/test_order_note_add.py](saleor/graphql/order/tests/mutations/test_order_note_add.py)
- [saleor/graphql/order/tests/mutations/test_order_note_update.py](saleor/graphql/order/tests/mutations/test_order_note_update.py)
- [saleor/graphql/order/tests/mutations/test_order_update.py](saleor/graphql/order/tests/mutations/test_order_update.py)
- [saleor/graphql/order/tests/mutations/test_order_update_shipping.py](saleor/graphql/order/tests/mutations/test_order_update_shipping.py)
- [saleor/graphql/order/tests/queries/test_draft_order_with_where.py](saleor/graphql/order/tests/queries/test_draft_order_with_where.py)
- [saleor/graphql/order/tests/queries/test_order_with_where.py](saleor/graphql/order/tests/queries/test_order_with_where.py)
- [saleor/graphql/order/utils.py](saleor/graphql/order/utils.py)
- [saleor/graphql/utils/filters.py](saleor/graphql/utils/filters.py)
- [saleor/order/__init__.py](saleor/order/__init__.py)
- [saleor/order/events.py](saleor/order/events.py)
- [saleor/order/migrations/0139_fix_undiscounted_total_on_lines.py](saleor/order/migrations/0139_fix_undiscounted_total_on_lines.py)
- [saleor/order/tasks.py](saleor/order/tasks.py)
- [saleor/order/tests/test_tasks.py](saleor/order/tests/test_tasks.py)
- [saleor/payment/tests/fixtures/transaction_item.py](saleor/payment/tests/fixtures/transaction_item.py)

</details>



The Order API provides comprehensive order management capabilities for completed orders in Saleor. This covers order queries, lifecycle management, fulfillment operations, refunds, and order events after checkout completion. For creating orders from shopping carts, see [Checkout API](#2.3). For payment processing details, see [Payment API](#2.5).

## Core Order Data Structure

The Order API is built around several key GraphQL types that represent different aspects of an order's lifecycle and data.

### Order Entity Relationships

```mermaid
graph TB
    Order["Order<br/>saleor.graphql.order.types.Order"]
    OrderLine["OrderLine<br/>saleor.graphql.order.types.OrderLine"]
    Fulfillment["Fulfillment<br/>saleor.graphql.order.types.Fulfillment"]
    FulfillmentLine["FulfillmentLine<br/>saleor.graphql.order.types.FulfillmentLine"]
    OrderEvent["OrderEvent<br/>saleor.graphql.order.types.OrderEvent"]
    OrderGrantedRefund["OrderGrantedRefund<br/>saleor.graphql.order.types.OrderGrantedRefund"]
    Payment["Payment<br/>saleor.graphql.payment.types.Payment"]
    User["User<br/>saleor.graphql.account.types.User"]
    Channel["Channel<br/>saleor.graphql.channel.types.Channel"]

    Order --> OrderLine
    Order --> Fulfillment
    Order --> OrderEvent
    Order --> OrderGrantedRefund
    Order --> Payment
    Order --> User
    Order --> Channel
    Fulfillment --> FulfillmentLine
    FulfillmentLine --> OrderLine
```

Sources: [saleor/graphql/order/types.py:938-1200](), [saleor/account/models.py:139-175](), [saleor/order/models.py:17-21]()

### Order Status and State Management

Orders transition through various statuses defined in `OrderStatus`. Draft orders are staff-created orders that must be finalized before they become active.

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> UNCONFIRMED: DraftOrderComplete
    DRAFT --> [*]: DraftOrderDelete
    UNCONFIRMED --> UNFULFILLED: OrderConfirm
    UNFULFILLED --> PARTIALLY_FULFILLED: OrderFulfill
    UNFULFILLED --> FULFILLED: OrderFulfill
    PARTIALLY_FULFILLED --> FULFILLED: OrderFulfill
    UNFULFILLED --> CANCELED: OrderCancel
    PARTIALLY_FULFILLED --> CANCELED: OrderCancel
    FULFILLED --> PARTIALLY_RETURNED: FulfillmentReturnProducts
    FULFILLED --> RETURNED: FulfillmentReturnProducts
    PARTIALLY_RETURNED --> RETURNED: FulfillmentReturnProducts
```

Sources: [saleor/order/__init__.py:9-37](), [saleor/graphql/order/enums.py:76-78](), [saleor/graphql/order/schema.py:50-79]()

## Order Queries

The Order API provides several query endpoints for retrieving order information with different access patterns and filtering capabilities.

### Primary Order Query Resolvers

```mermaid
graph TB
    OrderQueries["OrderQueries<br/>saleor.graphql.order.schema.OrderQueries"]
    resolve_orders["resolve_orders<br/>saleor.graphql.order.resolvers.resolve_orders"]
    resolve_order["resolve_order<br/>saleor.graphql.order.resolvers.resolve_order"]
    resolve_order_by_token["resolve_order_by_token<br/>saleor.graphql.order.resolvers.resolve_order_by_token"]
    resolve_draft_orders["resolve_draft_orders<br/>saleor.graphql.order.resolvers.resolve_draft_orders"]

    OrderQueries --> resolve_orders
    OrderQueries --> resolve_order
    OrderQueries --> resolve_order_by_token
    OrderQueries --> resolve_draft_orders

    resolve_orders --> OrderFilter["OrderFilter<br/>saleor.graphql.order.filters.OrderFilter"]
    resolve_orders --> OrderWhereInput["OrderWhereInput<br/>saleor.graphql.order.filters.OrderWhereInput"]
```

Sources: [saleor/graphql/order/schema.py:112-200](), [saleor/graphql/order/resolvers.py:20-138](), [saleor/graphql/order/filters.py:44-49]()

### Filtering and Search
Saleor 3.22 introduced `OrderWhereInput` for advanced filtering. Traditional `OrderFilterInput` remains supported but is being phased out in favor of the more expressive `where` filter.

| Filter Type | Description | File Reference |
|-------------|-------------|----------------|
| `OrderFilter` | Legacy filtering by payment status, customer, and date ranges. | [saleor/graphql/order/filters.py:92-103]() |
| `OrderWhereInput` | Modern filtering using complex logic (AND/OR) and deep object properties. | [saleor/graphql/order/filters.py:48-49]() |
| `prefix_search` | Database-level search on fields like `id`, `user_email`, and `token`. | [saleor/graphql/order/resolvers.py:17-18]() |

## Order Mutations and Actions

Order mutations are organized into categories covering the complete order lifecycle from draft creation to fulfillment and refunds.

### Order Lifecycle Mutations

```mermaid
graph LR
    DraftOrderCreate["DraftOrderCreate<br/>saleor.graphql.order.mutations.draft_order_create"]
    DraftOrderUpdate["DraftOrderUpdate<br/>saleor.graphql.order.mutations.draft_order_update"]
    DraftOrderComplete["DraftOrderComplete<br/>saleor.graphql.order.mutations.draft_order_complete"]
    OrderConfirm["OrderConfirm<br/>saleor.graphql.order.mutations.order_confirm"]
    OrderCancel["OrderCancel<br/>saleor.graphql.order.mutations.order_cancel"]

    DraftOrderCreate --> DraftOrderUpdate
    DraftOrderUpdate --> DraftOrderComplete
    DraftOrderComplete --> OrderConfirm
    OrderConfirm --> OrderCancel
```

Sources: [saleor/graphql/order/schema.py:50-79](), [saleor/graphql/order/mutations/draft_order_create.py]()

### Validation Logic
Before a draft order can be completed, several validations are performed by the API layer:
* **Quantity Validation**: Ensures the order is not empty [saleor/graphql/order/utils.py:48-56]().
* **Address Validation**: Checks for billing and shipping addresses [saleor/graphql/order/utils.py:153-171]().
* **Stock Validation**: Verifies product availability in the specified channel [saleor/graphql/order/utils.py:173-200]().
* **Shipping Validation**: Validates that the shipping method is applicable to the address and channel [saleor/graphql/order/utils.py:95-150]().

## Fulfillment Management

Fulfillment represents the process of shipping order items. Saleor supports multi-warehouse fulfillment and tracking.

### Fulfillment Operations

| Mutation | Purpose | Permission |
|----------|---------|------------|
| `orderFulfill` | Create a fulfillment from order lines. | `MANAGE_ORDERS` |
| `fulfillmentApprove` | Approve a fulfillment waiting for approval. | `MANAGE_ORDERS` |
| `fulfillmentCancel` | Cancel a fulfillment and restock items. | `MANAGE_ORDERS` |
| `fulfillmentUpdateTracking` | Update shipping tracking number. | `MANAGE_ORDERS` |

Sources: [saleor/graphql/order/schema.py:54-65](), [saleor/order/__init__.py:57-78]()

## Refunds and Returns

Saleor provides sophisticated refund and return capabilities, including the `OrderGrantedRefund` system for manual tracking.

### Refund Implementation
Refunds can be initiated at the order level or fulfillment level.
* **`orderRefund`**: Processes a refund for the entire order or specific amount [saleor/graphql/order/schema.py:76]().
* **`fulfillmentRefundProducts`**: Refunds specific products within a fulfillment [saleor/graphql/order/schema.py:56]().
* **`orderGrantRefundCreate`**: Creates a manual record of a refund granted to a customer [saleor/graphql/order/schema.py:66]().

Sources: [saleor/graphql/order/schema.py:56-67](), [saleor/order/events.py:89-101]()

## Order Events and Audit Trail

Every significant action generates an `OrderEvent` for auditing and history tracking.

```mermaid
graph TB
    OrderEvent["OrderEvent<br/>saleor.order.models.OrderEvent"]
    OrderEvents["OrderEvents<br/>saleor.order.OrderEvents"]

    OrderEvent --> type["type: OrderEvents Enum"]
    OrderEvent --> parameters["parameters: JSONField"]

    OrderEvents --> PLACED["PLACED"]
    OrderEvents --> FULFILLED["FULFILLED_ITEMS"]
    OrderEvents --> EMAIL["EMAIL_SENT"]
    OrderEvents --> INVOICE["INVOICE_GENERATED"]
```

Sources: [saleor/order/events.py:11-133](), [saleor/order/__init__.py:81-149]()

### Event Parameter Examples
* **Email Events**: Stores the recipient email and `email_type` [saleor/order/events.py:95-97]().
* **Invoice Events**: Stores the `invoice_number` [saleor/order/events.py:190-197]().
* **Transaction Events**: Stores `amount`, `reference`, and `payment_gateway` [saleor/order/events.py:49-52]().

## Bulk Operations

The API supports bulk operations for efficient management of large order volumes.
* **`orderBulkCreate`**: High-performance creation of multiple orders, often used for data migration [saleor/graphql/order/schema.py:42]().
* **`orderBulkCancel`**: Cancels multiple orders in a single request [saleor/graphql/order/schema.py:41]().
* **`draftOrderBulkDelete`**: Deletes multiple draft orders [saleor/graphql/order/schema.py:40]().

Sources: [saleor/graphql/order/schema.py:40-42](), [saleor/graphql/order/bulk_mutations/order_bulk_create.py]()

---

# Page: Checkout API

# Checkout API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/account/i18n.py](saleor/account/i18n.py)
- [saleor/account/tests/test_account.py](saleor/account/tests/test_account.py)
- [saleor/account/validators.py](saleor/account/validators.py)
- [saleor/account/widgets.py](saleor/account/widgets.py)
- [saleor/checkout/complete_checkout.py](saleor/checkout/complete_checkout.py)
- [saleor/checkout/delivery_context.py](saleor/checkout/delivery_context.py)
- [saleor/checkout/fetch.py](saleor/checkout/fetch.py)
- [saleor/checkout/migrations/0092_alter_checkoutdelivery_checkout.py](saleor/checkout/migrations/0092_alter_checkoutdelivery_checkout.py)
- [saleor/checkout/tests/fixtures/__init__.py](saleor/checkout/tests/fixtures/__init__.py)
- [saleor/checkout/tests/fixtures/benchmark.py](saleor/checkout/tests/fixtures/benchmark.py)
- [saleor/checkout/tests/fixtures/checkout.py](saleor/checkout/tests/fixtures/checkout.py)
- [saleor/checkout/tests/fixtures/checkout_info.py](saleor/checkout/tests/fixtures/checkout_info.py)
- [saleor/checkout/tests/fixtures/checkout_line.py](saleor/checkout/tests/fixtures/checkout_line.py)
- [saleor/checkout/tests/fixtures/checkout_line_info.py](saleor/checkout/tests/fixtures/checkout_line_info.py)
- [saleor/checkout/tests/fixtures/checkout_with_discount.py](saleor/checkout/tests/fixtures/checkout_with_discount.py)
- [saleor/checkout/tests/fixtures/checkout_with_payment.py](saleor/checkout/tests/fixtures/checkout_with_payment.py)
- [saleor/checkout/tests/fixtures/checkout_with_prices.py](saleor/checkout/tests/fixtures/checkout_with_prices.py)
- [saleor/checkout/tests/test_cart.py](saleor/checkout/tests/test_cart.py)
- [saleor/checkout/tests/test_checkout.py](saleor/checkout/tests/test_checkout.py)
- [saleor/checkout/tests/test_checkout_complete.py](saleor/checkout/tests/test_checkout_complete.py)
- [saleor/checkout/tests/test_delivery_context.py](saleor/checkout/tests/test_delivery_context.py)
- [saleor/checkout/tests/test_fetch.py](saleor/checkout/tests/test_fetch.py)
- [saleor/checkout/tests/test_order_from_checkout.py](saleor/checkout/tests/test_order_from_checkout.py)
- [saleor/checkout/tests/webhooks/test_exclude_shipping.py](saleor/checkout/tests/webhooks/test_exclude_shipping.py)
- [saleor/checkout/tests/webhooks/test_list_shipping_methods.py](saleor/checkout/tests/webhooks/test_list_shipping_methods.py)
- [saleor/checkout/webhooks/exclude_shipping.py](saleor/checkout/webhooks/exclude_shipping.py)
- [saleor/checkout/webhooks/list_shipping_methods.py](saleor/checkout/webhooks/list_shipping_methods.py)
- [saleor/graphql/account/i18n.py](saleor/graphql/account/i18n.py)
- [saleor/graphql/account/tests/mutations/staff/test_address_create.py](saleor/graphql/account/tests/mutations/staff/test_address_create.py)
- [saleor/graphql/account/tests/test_i18n.py](saleor/graphql/account/tests/test_i18n.py)
- [saleor/graphql/checkout/mutations/checkout_billing_address_update.py](saleor/graphql/checkout/mutations/checkout_billing_address_update.py)
- [saleor/graphql/checkout/mutations/checkout_complete.py](saleor/graphql/checkout/mutations/checkout_complete.py)
- [saleor/graphql/checkout/mutations/checkout_create.py](saleor/graphql/checkout/mutations/checkout_create.py)
- [saleor/graphql/checkout/mutations/checkout_delivery_method_update.py](saleor/graphql/checkout/mutations/checkout_delivery_method_update.py)
- [saleor/graphql/checkout/mutations/checkout_lines_add.py](saleor/graphql/checkout/mutations/checkout_lines_add.py)
- [saleor/graphql/checkout/mutations/checkout_lines_update.py](saleor/graphql/checkout/mutations/checkout_lines_update.py)
- [saleor/graphql/checkout/mutations/checkout_shipping_address_update.py](saleor/graphql/checkout/mutations/checkout_shipping_address_update.py)
- [saleor/graphql/checkout/mutations/checkout_shipping_method_update.py](saleor/graphql/checkout/mutations/checkout_shipping_method_update.py)
- [saleor/graphql/checkout/mutations/order_create_from_checkout.py](saleor/graphql/checkout/mutations/order_create_from_checkout.py)
- [saleor/graphql/checkout/mutations/utils.py](saleor/graphql/checkout/mutations/utils.py)
- [saleor/graphql/checkout/tests/benchmark/test_checkout_mutations.py](saleor/graphql/checkout/tests/benchmark/test_checkout_mutations.py)
- [saleor/graphql/checkout/tests/deprecated/test_checkout_billing_address_update.py](saleor/graphql/checkout/tests/deprecated/test_checkout_billing_address_update.py)
- [saleor/graphql/checkout/tests/deprecated/test_checkout_customer_attach.py](saleor/graphql/checkout/tests/deprecated/test_checkout_customer_attach.py)
- [saleor/graphql/checkout/tests/deprecated/test_checkout_email_update.py](saleor/graphql/checkout/tests/deprecated/test_checkout_email_update.py)
- [saleor/graphql/checkout/tests/deprecated/test_checkout_language_code_update.py](saleor/graphql/checkout/tests/deprecated/test_checkout_language_code_update.py)
- [saleor/graphql/checkout/tests/deprecated/test_checkout_line_delete.py](saleor/graphql/checkout/tests/deprecated/test_checkout_line_delete.py)
- [saleor/graphql/checkout/tests/deprecated/test_checkout_lines_add.py](saleor/graphql/checkout/tests/deprecated/test_checkout_lines_add.py)
- [saleor/graphql/checkout/tests/deprecated/test_checkout_lines_update.py](saleor/graphql/checkout/tests/deprecated/test_checkout_lines_update.py)
- [saleor/graphql/checkout/tests/deprecated/test_checkout_shipping_address_update.py](saleor/graphql/checkout/tests/deprecated/test_checkout_shipping_address_update.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_add_promo_code.py](saleor/graphql/checkout/tests/mutations/test_checkout_add_promo_code.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_billing_address_update.py](saleor/graphql/checkout/tests/mutations/test_checkout_billing_address_update.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_complete.py](saleor/graphql/checkout/tests/mutations/test_checkout_complete.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_payment.py](saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_payment.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_transactions.py](saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_transactions.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_create.py](saleor/graphql/checkout/tests/mutations/test_checkout_create.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_customer_attach.py](saleor/graphql/checkout/tests/mutations/test_checkout_customer_attach.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_customer_detach.py](saleor/graphql/checkout/tests/mutations/test_checkout_customer_detach.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_customer_note_update.py](saleor/graphql/checkout/tests/mutations/test_checkout_customer_note_update.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_delivery_method_update.py](saleor/graphql/checkout/tests/mutations/test_checkout_delivery_method_update.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_email_update.py](saleor/graphql/checkout/tests/mutations/test_checkout_email_update.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_language_code_update.py](saleor/graphql/checkout/tests/mutations/test_checkout_language_code_update.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_line_delete.py](saleor/graphql/checkout/tests/mutations/test_checkout_line_delete.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_lines_add.py](saleor/graphql/checkout/tests/mutations/test_checkout_lines_add.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_lines_delete.py](saleor/graphql/checkout/tests/mutations/test_checkout_lines_delete.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_lines_update.py](saleor/graphql/checkout/tests/mutations/test_checkout_lines_update.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_remove_promo_code.py](saleor/graphql/checkout/tests/mutations/test_checkout_remove_promo_code.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_shipping_address_update.py](saleor/graphql/checkout/tests/mutations/test_checkout_shipping_address_update.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_shipping_method_update.py](saleor/graphql/checkout/tests/mutations/test_checkout_shipping_method_update.py)
- [saleor/graphql/checkout/tests/mutations/test_order_create_from_checkout.py](saleor/graphql/checkout/tests/mutations/test_order_create_from_checkout.py)
- [saleor/graphql/checkout/tests/test_checkout_promo_codes.py](saleor/graphql/checkout/tests/test_checkout_promo_codes.py)
- [saleor/graphql/checkout/tests/test_checkouts_query.py](saleor/graphql/checkout/tests/test_checkouts_query.py)
- [saleor/graphql/order/tests/queries/test_order.py](saleor/graphql/order/tests/queries/test_order.py)
- [saleor/graphql/order/tests/queries/test_order_line.py](saleor/graphql/order/tests/queries/test_order_line.py)
- [saleor/graphql/shipping/mutations/delivery_options_calculate.py](saleor/graphql/shipping/mutations/delivery_options_calculate.py)
- [saleor/graphql/shipping/tests/mutations/test_delivery_options_calculate.py](saleor/graphql/shipping/tests/mutations/test_delivery_options_calculate.py)
- [saleor/shipping/error_codes.py](saleor/shipping/error_codes.py)
- [saleor/shipping/webhooks/shared.py](saleor/shipping/webhooks/shared.py)
- [saleor/site/migrations/0044_sitesettings_preserve_all_address_fields.py](saleor/site/migrations/0044_sitesettings_preserve_all_address_fields.py)

</details>



## Purpose and Scope

The Checkout API provides GraphQL endpoints for managing the shopping cart and checkout process in Saleor. This includes creating checkouts, managing checkout lines (cart items), applying discounts, setting shipping information, and processing payments. The API handles the complete journey from adding products to a cart through order creation.

For order management after checkout completion, see [Order API](2.2). For detailed payment processing workflows, see [Payment API](2.5). For underlying data models, see [Checkout Models](3.3). For business process flows, see [Checkout Process](4.1).

## Core GraphQL Types

The checkout system exposes several key GraphQL types that represent the shopping cart and checkout state.

### Checkout Type

The main `Checkout` type represents a shopping session and contains all information needed to complete a purchase.

```mermaid
graph TB
    Checkout["Checkout"]
    CheckoutLine["CheckoutLine"]
    User["User"]
    Channel["Channel"]
    Address["Address"]
    ShippingMethod["ShippingMethod"]
    PaymentGateway["PaymentGateway"]
    GiftCard["GiftCard"]
    
    Checkout --> CheckoutLine
    Checkout --> User
    Checkout --> Channel
    Checkout --> Address
    Checkout --> ShippingMethod
    Checkout --> PaymentGateway
    Checkout --> GiftCard
```

**Checkout API Structure**

Key fields on the `Checkout` type include:

| Field | Type | Description |
|-------|------|-------------|
| `id` | ID | Unique checkout identifier |
| `token` | UUID | Primary key and API identifier |
| `lines` | [CheckoutLine] | Items in the checkout |
| `user` | User | Associated customer (optional) |
| `email` | String | Customer email |
| `billingAddress` | Address | Billing information |
| `shippingAddress` | Address | Shipping destination |
| `shippingMethods` | [ShippingMethod] | Available shipping options |
| `totalPrice` | TaxedMoney | Final total with taxes |
| `subtotalPrice` | TaxedMoney | Subtotal before shipping |
| `giftCards` | [GiftCard] | Applied gift cards |

Sources: [saleor/graphql/checkout/tests/benchmark/test_checkout_mutations.py:152-205](), [saleor/checkout/models.py:90-192]()

### CheckoutLine Type

The `CheckoutLine` type represents individual items in the checkout cart.

```mermaid
graph LR
    CheckoutLine["CheckoutLine"]
    ProductVariant["ProductVariant"]
    Money["Money"]
    TaxedMoney["TaxedMoney"]
    
    CheckoutLine --> ProductVariant
    CheckoutLine --> Money
    CheckoutLine --> TaxedMoney
```

**CheckoutLine Fields**

| Field | Type | Description |
|-------|------|-------------|
| `variant` | ProductVariant | Product variant being purchased |
| `quantity` | Int | Number of items |
| `unitPrice` | TaxedMoney | Price per unit with discounts |
| `totalPrice` | TaxedMoney | Line total with discounts |
| `undiscountedUnitPrice` | Money | Original unit price |
| `undiscountedTotalPrice` | Money | Original line total |

Sources: [saleor/graphql/checkout/tests/benchmark/test_checkout_mutations.py:89-105](), [saleor/checkout/models.py:383-426]()

## Checkout Lifecycle

The checkout process follows a defined lifecycle from creation to order completion.

```mermaid
stateDiagram-v2
    [*] --> Created: "checkoutCreate"
    Created --> LinesAdded: "checkoutLinesAdd"
    LinesAdded --> AddressSet: "checkoutShippingAddressUpdate"
    AddressSet --> ShippingSelected: "checkoutDeliveryMethodUpdate"
    ShippingSelected --> PaymentAdded: "transactionInitialize / checkoutPaymentCreate"
    PaymentAdded --> Complete: "checkoutComplete"
    Complete --> [*]: "Order Created"
    
    LinesAdded --> LinesAdded: "checkoutLinesUpdate"
    AddressSet --> AddressSet: "checkoutBillingAddressUpdate"
    ShippingSelected --> ShippingSelected: "checkoutShippingMethodUpdate (Legacy)"
```

**Checkout Lifecycle Management**

The checkout state is managed through the `CheckoutInfo` and `CheckoutLineInfo` dataclasses which provide enriched checkout data for processing:

Sources: [saleor/checkout/fetch.py:53-169](), [saleor/checkout/complete_checkout.py:84-90]()

## Line Management

Checkout lines represent the shopping cart contents and support various operations for managing items.

### Adding and Updating Lines

The system provides mutations for modifying checkout contents while maintaining data consistency and recalculating prices.

```mermaid
graph TD
    MutationAdd["checkoutLinesAdd"]
    MutationUpdate["checkoutLinesUpdate"]
    fetchLines["fetch_checkout_lines()"]
    invalidate["invalidate_checkout()"]
    markStale["mark_checkout_deliveries_as_stale_if_needed()"]
    
    MutationAdd --> fetchLines
    MutationAdd --> invalidate
    MutationAdd --> markStale
    MutationUpdate --> fetchLines
    MutationUpdate --> invalidate
```

**Line Management Functions**

Key functions for managing checkout lines:

- `fetch_checkout_lines()`: Retrieves checkout lines and prefetches related variant/product data [saleor/checkout/fetch.py:170-193]().
- `invalidate_checkout()`: Marks the checkout as requiring recalculation (e.g., prices, shipping) [saleor/graphql/checkout/tests/mutations/test_checkout_lines_add.py:98-100]().
- `mark_checkout_deliveries_as_stale_if_needed()`: Invalidates shipping methods if the cart contents change [saleor/graphql/checkout/mutations/utils.py:134-142]().

Sources: [saleor/graphql/checkout/tests/mutations/test_checkout_lines_add.py:42-89](), [saleor/graphql/checkout/mutations/checkout_lines_add.py:1-50]()

## Address and Shipping Management

Checkouts support separate billing and shipping addresses along with shipping method selection.

### Address Validation

Addresses are validated using country-specific rules and normalized before being saved to the checkout.

```mermaid
graph LR
    AddressForm["AddressForm"]
    CountryAwareForm["CountryAwareAddressForm"]
    validateAddress["validate_possible_number()"]
    
    AddressForm --> validateAddress
    CountryAwareForm --> AddressForm
```

Sources: [saleor/account/i18n.py:72-147](), [saleor/account/i18n.py:148-206]()

### Delivery Method Selection

The system provides shipping methods based on the checkout contents and destination. Saleor supports both traditional shipping and Click & Collect (collection points).

- `get_valid_collection_points_for_checkout()`: Resolves warehouses available for pickup [saleor/checkout/fetch.py:25-30]().
- `fetch_shipping_methods_for_checkout()`: Fetches available shipping methods based on address and channel [saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_transactions.py:17-20]().

Sources: [saleor/checkout/fetch.py:141-154](), [saleor/checkout/delivery_context.py:1-50]()

## Discounts and Vouchers

The checkout system supports multiple discount types including vouchers and automatic promotions.

### Voucher Application

```mermaid
graph TD
    MutationAddPromo["checkoutAddPromoCode"]
    getVoucher["get_voucher_for_checkout_info()"]
    increaseUsage["_increase_checkout_voucher_usage()"]
    calculateDiscount["get_voucher_discount_for_checkout()"]
    
    MutationAddPromo --> getVoucher
    MutationAddPromo --> calculateDiscount
    increaseUsage --> checkout_save["Checkout.save(update_fields=['is_voucher_usage_increased'])"]
```

**Voucher Operations**

Key voucher management logic:

- `_increase_checkout_voucher_usage()`: Atomically increases the usage count of a voucher code when an order is placed [saleor/checkout/complete_checkout.py:137-153]().
- `_release_checkout_voucher_usage()`: Reverses usage if checkout completion fails [saleor/checkout/complete_checkout.py:156-179]().
- `get_voucher_discount_for_checkout()`: Calculates the discount amount based on voucher type (ENTIRE_ORDER, SPECIFIC_PRODUCT, etc.) [saleor/checkout/tests/test_checkout.py:48-54]().

Sources: [saleor/checkout/complete_checkout.py:110-134](), [saleor/checkout/tests/test_checkout.py:98-170]()

## Completion and Order Creation

The `complete_checkout` pipeline is the most critical part of the Checkout API, responsible for converting a checkout into a finalized order.

### The Completion Pipeline

```mermaid
graph TD
    complete["complete_checkout()"]
    prepareOrder["_prepare_order_data()"]
    createOrder["_create_order()"]
    stockAlloc["allocate_stocks()"]
    cleanPayment["clean_checkout_payment()"]
    
    complete --> cleanPayment
    complete --> prepareOrder
    complete --> createOrder
    createOrder --> stockAlloc
```

**Key Steps in Completion:**

1.  **Validation**: `clean_checkout_payment`, `clean_checkout_shipping`, and `clean_billing_address` ensure the checkout is ready [saleor/checkout/complete_checkout.py:78-83]().
2.  **Order Data Preparation**: `_prepare_order_data` aggregates all checkout information into a format suitable for the `Order` model [saleor/checkout/complete_checkout.py:332-350]().
3.  **Order Creation**: `_create_order` performs the database transaction to create the `Order` and `OrderLine` records [saleor/checkout/complete_checkout.py:80-93]().
4.  **Inventory Allocation**: `allocate_stocks` or `allocate_preorders` reserves the items for the new order [saleor/checkout/complete_checkout.py:65-66]().
5.  **Post-Processing**: Sends order confirmation notifications via `send_order_confirmation` [saleor/checkout/complete_checkout.py:48]().

Sources: [saleor/checkout/complete_checkout.py:1-100](), [saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_transactions.py:58-132]()

### Order Creation from Checkout (App API)

Apps can use the `orderCreateFromCheckout` mutation to bypass standard storefront payment flows and create orders directly from a checkout token.

Sources: [saleor/graphql/checkout/mutations/order_create_from_checkout.py:1-50](), [saleor/graphql/checkout/tests/mutations/test_order_create_from_checkout.py:45-94]()

## Integration Points

| Component | Integration Point |
|-----------|-------------------|
| **Account** | Address validation [saleor/account/i18n.py:72]() and user data retrieval [saleor/checkout/complete_checkout.py:18-19](). |
| **Warehouse** | Stock availability checks [saleor/checkout/complete_checkout.py:65]() and inventory reservations [saleor/checkout/complete_checkout.py:68](). |
| **Payment** | Transaction processing [saleor/checkout/complete_checkout.py:55-58]() and payment status updates [saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_transactions.py:27](). |
| **Discount** | Promotion application [saleor/checkout/fetch.py:15-19]() and voucher usage tracking [saleor/checkout/complete_checkout.py:32-39](). |
| **Tax** | Calculation of taxes for lines and shipping [saleor/checkout/complete_checkout.py:25](). |

Sources: [saleor/checkout/complete_checkout.py:1-70](), [saleor/checkout/fetch.py:1-50]()

---

# Page: Account API

# Account API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/account/management/commands/createsuperuser.py](saleor/account/management/commands/createsuperuser.py)
- [saleor/account/models.py](saleor/account/models.py)
- [saleor/account/notifications.py](saleor/account/notifications.py)
- [saleor/account/tasks.py](saleor/account/tasks.py)
- [saleor/account/tests/fixtures/user.py](saleor/account/tests/fixtures/user.py)
- [saleor/account/tests/test_notifications.py](saleor/account/tests/test_notifications.py)
- [saleor/account/tests/test_utils.py](saleor/account/tests/test_utils.py)
- [saleor/account/utils.py](saleor/account/utils.py)
- [saleor/core/tokens.py](saleor/core/tokens.py)
- [saleor/graphql/account/bulk_mutations/customer_bulk_update.py](saleor/graphql/account/bulk_mutations/customer_bulk_update.py)
- [saleor/graphql/account/filters.py](saleor/graphql/account/filters.py)
- [saleor/graphql/account/mutations/account/account_address_create.py](saleor/graphql/account/mutations/account/account_address_create.py)
- [saleor/graphql/account/mutations/account/account_register.py](saleor/graphql/account/mutations/account/account_register.py)
- [saleor/graphql/account/mutations/account/account_update.py](saleor/graphql/account/mutations/account/account_update.py)
- [saleor/graphql/account/mutations/account/confirm_account.py](saleor/graphql/account/mutations/account/confirm_account.py)
- [saleor/graphql/account/mutations/account/send_confirmation_email.py](saleor/graphql/account/mutations/account/send_confirmation_email.py)
- [saleor/graphql/account/mutations/authentication/create_token.py](saleor/graphql/account/mutations/authentication/create_token.py)
- [saleor/graphql/account/mutations/authentication/external_obtain_access_tokens.py](saleor/graphql/account/mutations/authentication/external_obtain_access_tokens.py)
- [saleor/graphql/account/mutations/authentication/external_refresh.py](saleor/graphql/account/mutations/authentication/external_refresh.py)
- [saleor/graphql/account/mutations/authentication/refresh_token.py](saleor/graphql/account/mutations/authentication/refresh_token.py)
- [saleor/graphql/account/mutations/authentication/request_password_reset.py](saleor/graphql/account/mutations/authentication/request_password_reset.py)
- [saleor/graphql/account/mutations/authentication/set_password.py](saleor/graphql/account/mutations/authentication/set_password.py)
- [saleor/graphql/account/mutations/authentication/utils.py](saleor/graphql/account/mutations/authentication/utils.py)
- [saleor/graphql/account/mutations/staff/address_create.py](saleor/graphql/account/mutations/staff/address_create.py)
- [saleor/graphql/account/mutations/staff/customer_create.py](saleor/graphql/account/mutations/staff/customer_create.py)
- [saleor/graphql/account/mutations/staff/customer_update.py](saleor/graphql/account/mutations/staff/customer_update.py)
- [saleor/graphql/account/mutations/staff/staff_create.py](saleor/graphql/account/mutations/staff/staff_create.py)
- [saleor/graphql/account/mutations/staff/utils.py](saleor/graphql/account/mutations/staff/utils.py)
- [saleor/graphql/account/resolvers.py](saleor/graphql/account/resolvers.py)
- [saleor/graphql/account/schema.py](saleor/graphql/account/schema.py)
- [saleor/graphql/account/tests/bulk_mutations/test_customer_bulk_update.py](saleor/graphql/account/tests/bulk_mutations/test_customer_bulk_update.py)
- [saleor/graphql/account/tests/mutations/account/test_account_register.py](saleor/graphql/account/tests/mutations/account/test_account_register.py)
- [saleor/graphql/account/tests/mutations/account/test_account_update.py](saleor/graphql/account/tests/mutations/account/test_account_update.py)
- [saleor/graphql/account/tests/mutations/account/test_confirm_account.py](saleor/graphql/account/tests/mutations/account/test_confirm_account.py)
- [saleor/graphql/account/tests/mutations/account/test_send_confirmation_email.py](saleor/graphql/account/tests/mutations/account/test_send_confirmation_email.py)
- [saleor/graphql/account/tests/mutations/authentication/test_external_obtain_access_tokens.py](saleor/graphql/account/tests/mutations/authentication/test_external_obtain_access_tokens.py)
- [saleor/graphql/account/tests/mutations/authentication/test_external_refresh.py](saleor/graphql/account/tests/mutations/authentication/test_external_refresh.py)
- [saleor/graphql/account/tests/mutations/authentication/test_request_password_reset.py](saleor/graphql/account/tests/mutations/authentication/test_request_password_reset.py)
- [saleor/graphql/account/tests/mutations/authentication/test_set_password.py](saleor/graphql/account/tests/mutations/authentication/test_set_password.py)
- [saleor/graphql/account/tests/mutations/authentication/test_token_create.py](saleor/graphql/account/tests/mutations/authentication/test_token_create.py)
- [saleor/graphql/account/tests/mutations/authentication/test_token_refresh.py](saleor/graphql/account/tests/mutations/authentication/test_token_refresh.py)
- [saleor/graphql/account/tests/mutations/staff/test_customer_create.py](saleor/graphql/account/tests/mutations/staff/test_customer_create.py)
- [saleor/graphql/account/tests/mutations/staff/test_customer_update.py](saleor/graphql/account/tests/mutations/staff/test_customer_update.py)
- [saleor/graphql/account/tests/mutations/staff/test_staff_create.py](saleor/graphql/account/tests/mutations/staff/test_staff_create.py)
- [saleor/graphql/account/tests/queries/test_customers_where_filtering.py](saleor/graphql/account/tests/queries/test_customers_where_filtering.py)
- [saleor/graphql/account/types.py](saleor/graphql/account/types.py)
- [saleor/graphql/account/utils.py](saleor/graphql/account/utils.py)
- [saleor/graphql/checkout/resolvers.py](saleor/graphql/checkout/resolvers.py)
- [saleor/graphql/checkout/schema.py](saleor/graphql/checkout/schema.py)
- [saleor/graphql/checkout/tests/benchmark/test_checkout.py](saleor/graphql/checkout/tests/benchmark/test_checkout.py)
- [saleor/graphql/core/filters/where_filters.py](saleor/graphql/core/filters/where_filters.py)
- [saleor/graphql/core/filters/where_input.py](saleor/graphql/core/filters/where_input.py)
- [saleor/graphql/core/tests/test_base_mutation.py](saleor/graphql/core/tests/test_base_mutation.py)
- [saleor/graphql/core/tests/test_core.py](saleor/graphql/core/tests/test_core.py)
- [saleor/graphql/core/tests/test_graphql.py](saleor/graphql/core/tests/test_graphql.py)
- [saleor/graphql/core/tests/test_view.py](saleor/graphql/core/tests/test_view.py)
- [saleor/graphql/core/utils/__init__.py](saleor/graphql/core/utils/__init__.py)
- [saleor/graphql/core/validators/alias_count_limit_rule.py](saleor/graphql/core/validators/alias_count_limit_rule.py)
- [saleor/graphql/core/validators/mutation_count_limit_rule.py](saleor/graphql/core/validators/mutation_count_limit_rule.py)
- [saleor/graphql/core/validators/tests/test_alias_count_limit.py](saleor/graphql/core/validators/tests/test_alias_count_limit.py)
- [saleor/graphql/core/validators/tests/test_mutation_count_limit.py](saleor/graphql/core/validators/tests/test_mutation_count_limit.py)
- [saleor/graphql/discount/filters.py](saleor/graphql/discount/filters.py)
- [saleor/graphql/order/filters.py](saleor/graphql/order/filters.py)
- [saleor/graphql/order/resolvers.py](saleor/graphql/order/resolvers.py)
- [saleor/graphql/order/schema.py](saleor/graphql/order/schema.py)
- [saleor/graphql/order/tests/queries/test_draft_order_with_where.py](saleor/graphql/order/tests/queries/test_draft_order_with_where.py)
- [saleor/graphql/order/tests/queries/test_order_with_where.py](saleor/graphql/order/tests/queries/test_order_with_where.py)
- [saleor/graphql/shop/enums.py](saleor/graphql/shop/enums.py)
- [saleor/graphql/shop/mutations/shop_settings_update.py](saleor/graphql/shop/mutations/shop_settings_update.py)
- [saleor/graphql/shop/tests/mutations/test_shop_settings_update.py](saleor/graphql/shop/tests/mutations/test_shop_settings_update.py)
- [saleor/graphql/tests/fixtures.py](saleor/graphql/tests/fixtures.py)
- [saleor/graphql/tests/test_tracing.py](saleor/graphql/tests/test_tracing.py)
- [saleor/graphql/tests/test_utils.py](saleor/graphql/tests/test_utils.py)
- [saleor/graphql/utils/__init__.py](saleor/graphql/utils/__init__.py)
- [saleor/graphql/utils/filters.py](saleor/graphql/utils/filters.py)
- [saleor/graphql/utils/validators.py](saleor/graphql/utils/validators.py)
- [saleor/payment/tests/fixtures/transaction_item.py](saleor/payment/tests/fixtures/transaction_item.py)
- [saleor/plugins/openid_connect/plugin.py](saleor/plugins/openid_connect/plugin.py)
- [saleor/plugins/openid_connect/tests/test_plugin.py](saleor/plugins/openid_connect/tests/test_plugin.py)
- [saleor/plugins/openid_connect/tests/test_utils.py](saleor/plugins/openid_connect/tests/test_utils.py)
- [saleor/plugins/openid_connect/utils.py](saleor/plugins/openid_connect/utils.py)
- [saleor/site/__init__.py](saleor/site/__init__.py)
- [saleor/tests/e2e/conftest.py](saleor/tests/e2e/conftest.py)
- [saleor/tests/race_condition.py](saleor/tests/race_condition.py)

</details>



## Purpose and Scope

The Account API provides comprehensive user account management functionality through Saleor's GraphQL interface. This system handles user authentication, profile management, address management, and permission control for both customers and staff members. 

The Account API covers customer registration and management, staff user administration, address handling, authentication tokens, and permission group management. For payment-related user operations, see [Payment API](#2.5). For order-related user data, see [Order API](#2.2).

## Core Data Models

The Account API is built around several key database models that represent users, addresses, and permissions in the system.

```mermaid
erDiagram
    User ||--o{ Address : "has many"
    User ||--o{ Group : "belongs to"
    User ||--o{ CustomerEvent : "generates"
    User ||--o{ Order : "places"
    Group ||--o{ Permission : "has"
    Group ||--o{ Channel : "accesses"
    
    User {
        UUID uuid
        string email
        string first_name
        string last_name
        boolean is_staff
        boolean is_active
        boolean is_confirmed
        datetime date_joined
        datetime updated_at
        string language_code
        text search_document
        int number_of_orders
    }
    
    Address {
        string first_name
        string last_name
        string company_name
        string street_address_1
        string street_address_2
        string city
        string postal_code
        string country
        string phone
        boolean validation_skipped
    }
    
    Group {
        string name
        boolean restricted_access_to_channels
    }
    
    CustomerEvent {
        string type
        datetime date
        json parameters
    }
```

Sources: [saleor/account/models.py:139-189](), [saleor/account/models.py:58-101](), [saleor/account/models.py:404-443]()

## GraphQL Schema Overview

The Account API exposes its functionality through a comprehensive GraphQL schema with dedicated queries and mutations organized into logical groups.

```mermaid
graph TB
    subgraph "AccountQueries (saleor/graphql/account/schema.py)"
        me["me: User"]
        user["user(id, email, external_reference): User"]
        customers["customers(filter, where, search): UserConnection"]
        staff_users["staff_users(filter): UserConnection"]
        address["address(id): Address"]
        permission_groups["permission_groups(filter): GroupConnection"]
        permission_group["permission_group(id): Group"]
        address_validation_rules["address_validation_rules(country_code): AddressValidationData"]
    end
    
    subgraph "Mutations (saleor/graphql/account/schema.py)"
        auth_muts["Authentication Mutations"]
        account_muts["Account Management Mutations"]
        staff_muts["Staff Management Mutations"]
        address_muts["Address Management Mutations"]
        permission_muts["Permission Group Mutations"]
    end
    
    subgraph "Core Types (saleor/graphql/account/types.py)"
        User_type["User"]
        Address_type["Address"]
        Group_type["Group"]
        CustomerEvent_type["CustomerEvent"]
    end
    
    AccountQueries --> Core Types
    Mutations --> Core Types
```

Sources: [saleor/graphql/account/schema.py:117-210](), [saleor/graphql/account/schema.py:280-338](), [saleor/graphql/account/types.py:121-300]()

## User Management System

The system distinguishes between customer users and staff users, with different access patterns and management capabilities.

### User Types and Resolution

```mermaid
graph LR
    subgraph "User Resolution (saleor/graphql/account/resolvers.py)"
        resolve_user["resolve_user()"]
        resolve_customers["resolve_customers()"]
        resolve_staff_users["resolve_staff_users()"]
    end
    
    subgraph "User Managers (saleor/account/models.py)"
        UserManager["UserManager"]
        customers_method["customers()"]
        staff_method["staff()"]
    end
    
    subgraph "Database Queries"
        customer_qs["Customer QuerySet<br/>is_staff=False OR<br/>(is_staff=True AND has_orders)"]
        staff_qs["Staff QuerySet<br/>is_staff=True"]
    end
    
    resolve_customers --> customers_method
    resolve_staff_users --> staff_method
    customers_method --> customer_qs
    staff_method --> staff_qs
    UserManager --> customers_method
    UserManager --> staff_method
```

The `UserManager` provides specialized query methods to distinguish between customers and staff. Customers include both non-staff users and staff users who have placed an order using their account [saleor/account/models.py:128-133]().

Sources: [saleor/account/models.py:127-138](), [saleor/graphql/account/resolvers.py:39-59](), [saleor/graphql/account/resolvers.py:62-103]()

### User Permissions and Access Control

The permission system combines direct user permissions with group-based permissions. The `effective_permissions` property dynamically calculates all permissions available to a user.

```mermaid
graph TB
    subgraph "Permission Resolution (saleor/account/models.py)"
        effective_permissions["User.effective_permissions"]
        user_perms["Direct User Permissions"]
        group_perms["Group Permissions"]
    end
    
    subgraph "Permission Checking (saleor/permission/models.py)"
        has_perm["User.has_perm()"]
        has_perms["User.has_perms()"]
    end
    
    subgraph "Authorization Filters (saleor/permission/auth_filters.py)"
        owner_filter["AuthorizationFilters.OWNER"]
        permission_filter["Required Permissions"]
    end
    
    effective_permissions --> user_perms
    effective_permissions --> group_perms
    has_perm --> effective_permissions
    
    subgraph "Ownership Logic (saleor/graphql/account/utils.py)"
        check_owner["check_is_owner_or_has_one_of_perms"]
    end
```

Sources: [saleor/account/models.py:255-336](), [saleor/graphql/account/utils.py:51-54](), [saleor/graphql/account/resolvers.py:21-26]()

## Address Management

Addresses are managed as separate entities that can be associated with users and used for shipping and billing purposes. The system enforces a limit on the number of addresses a user can store, defined by `settings.MAX_USER_ADDRESSES` [saleor/account/utils.py:86-88]().

### Address Operations

Address operations are available both for self-service account management and staff administration. When a new address is added and the limit is reached, the oldest address is removed [saleor/account/utils.py:91-95]().

Sources: [saleor/account/utils.py:58-84](), [saleor/account/utils.py:91-107](), [saleor/graphql/account/schema.py:302-317]()

### Address Validation

The system provides comprehensive address validation using the `i18naddress` library. The `address_validation_rules` query returns rules such as required fields and postal code patterns for a specific country [saleor/graphql/account/resolvers.py:139-181]().

Sources: [saleor/graphql/account/resolvers.py:139-181](), [saleor/graphql/account/types.py:80-117](), [saleor/graphql/account/utils.py:25-48]()

## Authentication System

The Account API provides multiple authentication mechanisms including JWT tokens and OpenID Connect integration.

### Authentication Mutations

Saleor supports standard JWT-based authentication (Create, Refresh, Verify) and external authentication flows [saleor/graphql/account/schema.py:46-59]().

Sources: [saleor/graphql/account/schema.py:282-300](), [saleor/plugins/openid_connect/plugin.py:1-50]()

### User Registration and Confirmation

The registration process involves creating a user with `is_confirmed=False` and sending a confirmation email. The account is only fully active once `ConfirmAccount` is called with a valid token [saleor/graphql/account/mutations/account/confirm_account.py:1-40]().

Sources: [saleor/graphql/account/mutations/account/account_register.py:1-50](), [saleor/graphql/account/mutations/account/confirm_account.py:1-40]()

## Permission Group Management

Permission groups provide role-based access control with channel restrictions. A key safety feature is `get_not_manageable_permissions_when_deactivate_or_remove_users`, which ensures that for every permission, there remains at least one active staff member who can manage it [saleor/graphql/account/utils.py:143-185]().

### Group Structure and Logic

Groups can have `restricted_access_to_channels` set to `True`, meaning users in that group can only access specific channels assigned to the group [saleor/account/models.py:410-412]().

Sources: [saleor/account/models.py:404-443](), [saleor/graphql/account/utils.py:77-98](), [saleor/graphql/account/utils.py:116-140]()

## Customer Events and Audit Trail

The system maintains detailed audit logs of customer-related activities through the `CustomerEvent` model, tracking events like account creation, password changes, and order placement [saleor/account/models.py:353-375]().

Sources: [saleor/account/models.py:353-375](), [saleor/graphql/account/types.py:221-303](), [saleor/account/utils.py:162-172]()

## Advanced Features

### User Search and Filtering

User search is implemented using PostgreSQL full-text search. The system uses a `search_vector` field on the `User` model to perform efficient prefix searches across email and name fields [saleor/account/models.py:169-171]().

Filtering supports complex nested conditions through the `CustomerWhereInput`, allowing filters on metadata, date ranges, and address details [saleor/graphql/account/filters.py:110-179]().

Sources: [saleor/graphql/account/filters.py:110-179](), [saleor/account/models.py:169-171](), [saleor/graphql/account/resolvers.py:28-36]()

### Denormalized Order Counting

To optimize performance for customer lists, Saleor maintains a denormalized `number_of_orders` field on the `User` model. This is updated in bulk using `update_user_orders_count` which employs `select_for_update` to prevent race conditions [saleor/account/utils.py:174-189]().

Sources: [saleor/account/models.py:175](), [saleor/account/utils.py:174-189]()

---

# Page: Payment API

# Payment API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/giftcard/gateway.py](saleor/giftcard/gateway.py)
- [saleor/giftcard/migrations/0024_alter_giftcardevent_type.py](saleor/giftcard/migrations/0024_alter_giftcardevent_type.py)
- [saleor/giftcard/tests/test_gateway.py](saleor/giftcard/tests/test_gateway.py)
- [saleor/graphql/meta/permissions.py](saleor/graphql/meta/permissions.py)
- [saleor/graphql/meta/resolvers.py](saleor/graphql/meta/resolvers.py)
- [saleor/graphql/meta/tests/test_meta_queries.py](saleor/graphql/meta/tests/test_meta_queries.py)
- [saleor/graphql/meta/types.py](saleor/graphql/meta/types.py)
- [saleor/graphql/order/mutations/order_grant_refund_create.py](saleor/graphql/order/mutations/order_grant_refund_create.py)
- [saleor/graphql/order/mutations/order_grant_refund_update.py](saleor/graphql/order/mutations/order_grant_refund_update.py)
- [saleor/graphql/order/mutations/order_grant_refund_utils.py](saleor/graphql/order/mutations/order_grant_refund_utils.py)
- [saleor/graphql/order/tests/mutations/test_order_grant_refund_create.py](saleor/graphql/order/tests/mutations/test_order_grant_refund_create.py)
- [saleor/graphql/order/tests/mutations/test_order_grant_refund_update.py](saleor/graphql/order/tests/mutations/test_order_grant_refund_update.py)
- [saleor/graphql/payment/mutations/payment/checkout_payment_create.py](saleor/graphql/payment/mutations/payment/checkout_payment_create.py)
- [saleor/graphql/payment/mutations/payment/payment_check_balance.py](saleor/graphql/payment/mutations/payment/payment_check_balance.py)
- [saleor/graphql/payment/mutations/transaction/transaction_create.py](saleor/graphql/payment/mutations/transaction/transaction_create.py)
- [saleor/graphql/payment/mutations/transaction/transaction_event_report.py](saleor/graphql/payment/mutations/transaction/transaction_event_report.py)
- [saleor/graphql/payment/mutations/transaction/transaction_initialize.py](saleor/graphql/payment/mutations/transaction/transaction_initialize.py)
- [saleor/graphql/payment/mutations/transaction/transaction_process.py](saleor/graphql/payment/mutations/transaction/transaction_process.py)
- [saleor/graphql/payment/mutations/transaction/transaction_request_action.py](saleor/graphql/payment/mutations/transaction/transaction_request_action.py)
- [saleor/graphql/payment/mutations/transaction/transaction_request_refund_for_granted_refund.py](saleor/graphql/payment/mutations/transaction/transaction_request_refund_for_granted_refund.py)
- [saleor/graphql/payment/mutations/transaction/transaction_update.py](saleor/graphql/payment/mutations/transaction/transaction_update.py)
- [saleor/graphql/payment/mutations/transaction/utils.py](saleor/graphql/payment/mutations/transaction/utils.py)
- [saleor/graphql/payment/resolvers.py](saleor/graphql/payment/resolvers.py)
- [saleor/graphql/payment/schema.py](saleor/graphql/payment/schema.py)
- [saleor/graphql/payment/tests/mutations/test_checkout_payment_create.py](saleor/graphql/payment/tests/mutations/test_checkout_payment_create.py)
- [saleor/graphql/payment/tests/mutations/test_transaction_create.py](saleor/graphql/payment/tests/mutations/test_transaction_create.py)
- [saleor/graphql/payment/tests/mutations/test_transaction_event_report.py](saleor/graphql/payment/tests/mutations/test_transaction_event_report.py)
- [saleor/graphql/payment/tests/mutations/test_transaction_initialize.py](saleor/graphql/payment/tests/mutations/test_transaction_initialize.py)
- [saleor/graphql/payment/tests/mutations/test_transaction_process.py](saleor/graphql/payment/tests/mutations/test_transaction_process.py)
- [saleor/graphql/payment/tests/mutations/test_transaction_request_action.py](saleor/graphql/payment/tests/mutations/test_transaction_request_action.py)
- [saleor/graphql/payment/tests/mutations/test_transaction_update.py](saleor/graphql/payment/tests/mutations/test_transaction_update.py)
- [saleor/graphql/payment/tests/queries/test_transaction.py](saleor/graphql/payment/tests/queries/test_transaction.py)
- [saleor/graphql/payment/tests/test_utils.py](saleor/graphql/payment/tests/test_utils.py)
- [saleor/graphql/payment/types.py](saleor/graphql/payment/types.py)
- [saleor/graphql/payment/utils.py](saleor/graphql/payment/utils.py)
- [saleor/payment/__init__.py](saleor/payment/__init__.py)
- [saleor/payment/error_codes.py](saleor/payment/error_codes.py)
- [saleor/payment/interface.py](saleor/payment/interface.py)
- [saleor/payment/models.py](saleor/payment/models.py)
- [saleor/payment/tests/test_payment.py](saleor/payment/tests/test_payment.py)
- [saleor/payment/utils.py](saleor/payment/utils.py)

</details>



## Purpose and Scope

The Payment API provides GraphQL endpoints for managing payments, transactions, and payment gateway interactions in Saleor. This API enables applications to process payments, handle transaction events, and integrate with external payment providers through a unified interface.

This document covers the GraphQL API layer for payment operations. For core payment processing logic and gateway implementations, see [Payment System](#5). For checkout-related payment operations, see [Checkout API](#2.3).

## GraphQL API Overview

The Payment API is built on GraphQL and provides comprehensive access to payment operations through queries and mutations. The API supports both legacy `Payment` objects and the newer `TransactionItem` system introduced in Saleor 3.12.

```mermaid
graph TB
    subgraph "GraphQL Layer"
        PaymentQueries["saleor.graphql.payment.schema.PaymentQueries"]
        PaymentMutations["saleor.graphql.payment.schema.PaymentMutations"]
        PaymentTypes["saleor.graphql.payment.types"]
    end
    
    subgraph "Core Types"
        Payment["Payment"]
        TransactionItem["TransactionItem"]
        TransactionEvent["TransactionEvent"]
        PaymentGateway["PaymentGateway"]
    end
    
    subgraph "Data Models"
        PaymentModel["saleor.payment.models.Payment"]
        TransactionItemModel["saleor.payment.models.TransactionItem"]
        TransactionEventModel["saleor.payment.models.TransactionEvent"]
    end
    
    PaymentQueries --> Payment
    PaymentQueries --> TransactionItem
    PaymentMutations --> Payment
    PaymentMutations --> TransactionItem
    
    Payment --> PaymentModel
    TransactionItem --> TransactionItemModel
    TransactionEvent --> TransactionEventModel
```

Sources: [saleor/graphql/payment/schema.py:59-197](), [saleor/graphql/payment/types.py:53-750](), [saleor/payment/models.py:31-488]()

## Core GraphQL Types

### Payment Type (Legacy)

The `Payment` type represents a payment instance associated with either a checkout or order. It is deprecated in favor of `TransactionItem`.

Key fields:
- `id`: Global payment identifier [saleor/graphql/payment/types.py:143-143]().
- `gateway`: Payment gateway used [saleor/graphql/payment/types.py:144-146]().
- `chargeStatus`: Current charge status (NOT_CHARGED, FULLY_CHARGED, etc.) [saleor/graphql/payment/types.py:175-177]().
- `total`: Total payment amount [saleor/graphql/payment/types.py:188-188]().
- `capturedAmount`: Amount successfully captured [saleor/graphql/payment/types.py:189-191]().
- `transactions`: List of associated legacy transactions [saleor/graphql/payment/types.py:192-198]().

Sources: [saleor/graphql/payment/types.py:142-200](), [saleor/payment/models.py:251-438]()

### TransactionItem Type (Modern)

The `TransactionItem` type represents the modern transaction system, providing granular control over payment states and supporting asynchronous events.

Key fields:
- `token`: UUID-based transaction identifier [saleor/payment/models.py:32-32]().
- `authorizedAmount`: Amount authorized [saleor/payment/models.py:53-55]().
- `chargedAmount`: Amount successfully charged [saleor/payment/models.py:47-47]().
- `refundedAmount`: Amount refunded to customer [saleor/payment/models.py:61-61]().
- `canceledAmount`: Amount canceled [saleor/payment/models.py:69-69]().
- `actions`: Available actions like `CHARGE`, `REFUND`, `CANCEL` [saleor/payment/models.py:40-43]().
- `events`: History of `TransactionEvent` records [saleor/graphql/payment/types.py:644-650]().

```mermaid
graph LR
    TransactionItem["TransactionItem"] --> CheckoutOrOrder["Checkout | Order"]
    TransactionItem --> Events["TransactionEvent[]"]
    TransactionItem --> PaymentMethod["PaymentMethodDetails"]
    
    Events --> EventType["type: TransactionEventTypeEnum"]
    Events --> PSPRef["pspReference: String"]
    Events --> Amount["amount: Money"]
```

Sources: [saleor/graphql/payment/types.py:509-750](), [saleor/payment/models.py:31-190]()

## Payment Queries

### Single Payment and Transaction Queries

Queries allow looking up payments by ID or transactions by ID/Token.

- `payment`: Look up a legacy payment by ID [saleor/graphql/payment/schema.py:60-71]().
- `transaction`: Look up a `TransactionItem` by ID or UUID token [saleor/graphql/payment/schema.py:82-106]().

### Collections

- `payments`: List of payments with filtering and pagination [saleor/graphql/payment/schema.py:72-81]().
- `transactions`: List of `TransactionItem` objects. Permissions determine visibility: apps with `MANAGE_ORDERS` see all, while those with `HANDLE_PAYMENTS` see only their own [saleor/graphql/payment/schema.py:107-128]().

Sources: [saleor/graphql/payment/schema.py:59-164](), [saleor/graphql/payment/resolvers.py:13-73]()

## Transaction API Mutations

The modern Transaction API supports complex payment flows through several key mutations.

### Transaction Create and Update

- `transactionCreate`: Creates a new transaction for a checkout or order. Requires an initial `TransactionEvent` [saleor/graphql/payment/mutations/transaction/transaction_create.py:105-126]().
- `transactionUpdate`: Updates metadata and available actions for an existing transaction [saleor/graphql/payment/mutations/transaction/transaction_update.py:55-91]().

### Transaction Event Reporting

`transactionEventReport` is used by payment apps or staff to report events (e.g., successful charge, refund failure) from external providers. It recalculates the `TransactionItem` totals (charged, authorized, etc.) based on the reported event [saleor/graphql/payment/mutations/transaction/transaction_event_report.py:65-193]().

```mermaid
graph TD
    Report["transactionEventReport"] --> Lock["lock_objects.transaction_item_qs_select_for_update"]
    Lock --> CreateEvent["payment_models.TransactionEvent.objects.create"]
    CreateEvent --> Recalculate["transaction_item_calculations.recalculate_transaction_amounts"]
    Recalculate --> UpdateOrder["utils.process_order_or_checkout_with_transaction"]
```

Sources: [saleor/graphql/payment/mutations/transaction/transaction_event_report.py:257-360](), [saleor/payment/transaction_item_calculations.py:8-12]()

## Payment Gateway Interaction

### Initialization and Processing

- `paymentGatewayInitialize`: Prepares a checkout/order for payment by requesting data from multiple gateways [saleor/graphql/payment/schema.py:187-187]().
- `transactionInitialize`: Initializes a specific transaction flow (e.g., starting a Stripe session) [saleor/graphql/payment/mutations/transaction/transaction_initialize.py:29-148]().
- `transactionProcess`: Completes a payment process using data returned from a gateway [saleor/graphql/payment/mutations/transaction/transaction_process.py:35-197]().

Sources: [saleor/graphql/payment/schema.py:187-189](), [saleor/graphql/payment/mutations/transaction/transaction_initialize.py:29-148]()

### Tokenization

Saleor supports storing payment methods (tokenization) through specialized mutations:
- `paymentGatewayInitializeTokenization`: Prepares a gateway for tokenizing a new payment method [saleor/graphql/payment/schema.py:192-194]().
- `paymentMethodInitializeTokenization`: Starts the tokenization process for a specific user and channel [saleor/graphql/payment/schema.py:195-195]().
- `paymentMethodProcessTokenization`: Completes the tokenization [saleor/graphql/payment/schema.py:196-196]().

Sources: [saleor/graphql/payment/schema.py:192-196](), [saleor/payment/interface.py:213-264]()

## Data Structures and Enums

### Transaction Kinds and Statuses

- `TransactionKind`: Defines the operation type (AUTH, CAPTURE, REFUND, VOID, PENDING) [saleor/payment/__init__.py:52-91]().
- `ChargeStatus`: Legacy status for `Payment` objects (NOT_CHARGED, FULLY_CHARGED, etc.) [saleor/payment/__init__.py:94-125]().
- `TransactionEventType`: Granular event types used by `TransactionEvent` (CHARGE_SUCCESS, REFUND_REQUEST, etc.) [saleor/payment/__init__.py:170-214]().

### Payment Method Details

The `PaymentMethodDetails` dataclass and GraphQL types provide structured info about the funding source:
- `CardPaymentMethodDetails`: Brand, last 4 digits, expiry [saleor/graphql/payment/types.py:431-460]().
- `GiftCardPaymentMethodDetails`: Brand and last 4 characters [saleor/graphql/payment/types.py:463-479]().

Sources: [saleor/payment/__init__.py:1-247](), [saleor/payment/interface.py:132-140](), [saleor/graphql/payment/types.py:431-507]()

## Error Handling

The API uses specific error codes defined in `PaymentErrorCode` and `TransactionUpdateErrorCode`.

Common codes include:
- `BILLING_ADDRESS_NOT_SET`: Required for payment creation [saleor/payment/error_codes.py:12-12]().
- `NOT_FOUND`: Resource not located [saleor/payment/error_codes.py:15-15]().
- `PAYMENT_ERROR`: Generic gateway or processing error [saleor/payment/error_codes.py:21-21]().

Sources: [saleor/payment/error_codes.py:1-45]()

---

# Page: GraphQL Infrastructure

# GraphQL Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/account/management/commands/createsuperuser.py](saleor/account/management/commands/createsuperuser.py)
- [saleor/account/tests/fixtures/user.py](saleor/account/tests/fixtures/user.py)
- [saleor/account/tests/test_utils.py](saleor/account/tests/test_utils.py)
- [saleor/account/utils.py](saleor/account/utils.py)
- [saleor/channel/models.py](saleor/channel/models.py)
- [saleor/channel/utils.py](saleor/channel/utils.py)
- [saleor/core/telemetry/__init__.py](saleor/core/telemetry/__init__.py)
- [saleor/core/telemetry/metric.py](saleor/core/telemetry/metric.py)
- [saleor/core/telemetry/saleor_attributes.py](saleor/core/telemetry/saleor_attributes.py)
- [saleor/core/telemetry/tests/__init__.py](saleor/core/telemetry/tests/__init__.py)
- [saleor/core/telemetry/tests/test_metric.py](saleor/core/telemetry/tests/test_metric.py)
- [saleor/core/telemetry/tests/test_trace.py](saleor/core/telemetry/tests/test_trace.py)
- [saleor/core/telemetry/tests/test_utils.py](saleor/core/telemetry/tests/test_utils.py)
- [saleor/core/telemetry/trace.py](saleor/core/telemetry/trace.py)
- [saleor/core/telemetry/utils.py](saleor/core/telemetry/utils.py)
- [saleor/core/tracing.py](saleor/core/tracing.py)
- [saleor/graphql/account/mutations/account/account_request_deletion.py](saleor/graphql/account/mutations/account/account_request_deletion.py)
- [saleor/graphql/account/mutations/account/confirm_email_change.py](saleor/graphql/account/mutations/account/confirm_email_change.py)
- [saleor/graphql/account/mutations/account/request_email_change.py](saleor/graphql/account/mutations/account/request_email_change.py)
- [saleor/graphql/account/tests/mutations/account/test_confirm_email_change.py](saleor/graphql/account/tests/mutations/account/test_confirm_email_change.py)
- [saleor/graphql/account/tests/mutations/account/test_request_email_change.py](saleor/graphql/account/tests/mutations/account/test_request_email_change.py)
- [saleor/graphql/account/tests/queries/test_me.py](saleor/graphql/account/tests/queries/test_me.py)
- [saleor/graphql/account/tests/queries/test_user.py](saleor/graphql/account/tests/queries/test_user.py)
- [saleor/graphql/account/tests/queries/test_users.py](saleor/graphql/account/tests/queries/test_users.py)
- [saleor/graphql/channel/mutations/channel_create.py](saleor/graphql/channel/mutations/channel_create.py)
- [saleor/graphql/channel/mutations/channel_update.py](saleor/graphql/channel/mutations/channel_update.py)
- [saleor/graphql/channel/mutations/utils.py](saleor/graphql/channel/mutations/utils.py)
- [saleor/graphql/channel/tests/mutations/test_channel_create.py](saleor/graphql/channel/tests/mutations/test_channel_create.py)
- [saleor/graphql/channel/tests/mutations/test_channel_update.py](saleor/graphql/channel/tests/mutations/test_channel_update.py)
- [saleor/graphql/channel/tests/queries/test_channel.py](saleor/graphql/channel/tests/queries/test_channel.py)
- [saleor/graphql/channel/types.py](saleor/graphql/channel/types.py)
- [saleor/graphql/channel/utils.py](saleor/graphql/channel/utils.py)
- [saleor/graphql/checkout/tests/test_checkout_line_problems.py](saleor/graphql/checkout/tests/test_checkout_line_problems.py)
- [saleor/graphql/core/connection.py](saleor/graphql/core/connection.py)
- [saleor/graphql/core/dataloaders.py](saleor/graphql/core/dataloaders.py)
- [saleor/graphql/core/fields.py](saleor/graphql/core/fields.py)
- [saleor/graphql/core/scalars.py](saleor/graphql/core/scalars.py)
- [saleor/graphql/core/tests/test_core.py](saleor/graphql/core/tests/test_core.py)
- [saleor/graphql/core/tests/test_deprecated_field_monitoring.py](saleor/graphql/core/tests/test_deprecated_field_monitoring.py)
- [saleor/graphql/core/tests/test_federation.py](saleor/graphql/core/tests/test_federation.py)
- [saleor/graphql/core/tests/test_pagination.py](saleor/graphql/core/tests/test_pagination.py)
- [saleor/graphql/core/tests/test_scalars.py](saleor/graphql/core/tests/test_scalars.py)
- [saleor/graphql/core/tests/test_scalars_decimals.py](saleor/graphql/core/tests/test_scalars_decimals.py)
- [saleor/graphql/core/tests/test_view.py](saleor/graphql/core/tests/test_view.py)
- [saleor/graphql/core/types/money.py](saleor/graphql/core/types/money.py)
- [saleor/graphql/core/utils/__init__.py](saleor/graphql/core/utils/__init__.py)
- [saleor/graphql/core/validators/__init__.py](saleor/graphql/core/validators/__init__.py)
- [saleor/graphql/core/validators/alias_count_limit_rule.py](saleor/graphql/core/validators/alias_count_limit_rule.py)
- [saleor/graphql/core/validators/mutation_count_limit_rule.py](saleor/graphql/core/validators/mutation_count_limit_rule.py)
- [saleor/graphql/core/validators/tests/__init__.py](saleor/graphql/core/validators/tests/__init__.py)
- [saleor/graphql/core/validators/tests/test_alias_count_limit.py](saleor/graphql/core/validators/tests/test_alias_count_limit.py)
- [saleor/graphql/core/validators/tests/test_mutation_count_limit.py](saleor/graphql/core/validators/tests/test_mutation_count_limit.py)
- [saleor/graphql/meta/tests/mutations/test_channel.py](saleor/graphql/meta/tests/mutations/test_channel.py)
- [saleor/graphql/metrics.py](saleor/graphql/metrics.py)
- [saleor/graphql/product/tests/queries/test_product_variants_query.py](saleor/graphql/product/tests/queries/test_product_variants_query.py)
- [saleor/graphql/product/tests/queries/test_product_variants_query_with_where.py](saleor/graphql/product/tests/queries/test_product_variants_query_with_where.py)
- [saleor/graphql/product/tests/test_collection_filtering_and_sorting_with_channels.py](saleor/graphql/product/tests/test_collection_filtering_and_sorting_with_channels.py)
- [saleor/graphql/product/tests/test_variant_with_filtering.py](saleor/graphql/product/tests/test_variant_with_filtering.py)
- [saleor/graphql/tests/fixtures.py](saleor/graphql/tests/fixtures.py)
- [saleor/graphql/tests/test_metrics.py](saleor/graphql/tests/test_metrics.py)
- [saleor/graphql/utils/sorting.py](saleor/graphql/utils/sorting.py)
- [saleor/graphql/webhook/tests/queries/test_event_delivery_query.py](saleor/graphql/webhook/tests/queries/test_event_delivery_query.py)
- [saleor/tests/e2e/conftest.py](saleor/tests/e2e/conftest.py)
- [saleor/tests/models.py](saleor/tests/models.py)
- [saleor/tests/utils.py](saleor/tests/utils.py)
- [saleor/webhook/transport/asynchronous/tests/test_transport.py](saleor/webhook/transport/asynchronous/tests/test_transport.py)
- [saleor/webhook/transport/metrics.py](saleor/webhook/transport/metrics.py)
- [saleor/webhook/transport/synchronous/tests/test_transport.py](saleor/webhook/transport/synchronous/tests/test_transport.py)

</details>



This document covers the core GraphQL infrastructure that powers Saleor's API layer. This includes request processing, query validation, error handling, telemetry, and common infrastructure components that support all GraphQL operations.

For specific GraphQL API endpoints and domain logic, see [Product and Attribute API](#2.1), [Order API](#2.2), [Checkout API](#2.3), [Account API](#2.4), and [Payment API](#2.5).

## GraphQL Request Processing Architecture

The core GraphQL infrastructure is built around the `GraphQLView` class which extends Django's view system to handle GraphQL-specific requirements including query cost validation, telemetry, and sophisticated error handling.

### GraphQLView Request Flow

```mermaid
graph TD
    HttpRequest["HTTP Request"] --> GraphQLView["GraphQLView.dispatch()"]
    GraphQLView --> ParseBody["parse_body()"]
    ParseBody --> GetParams["get_graphql_params()"]
    GetParams --> ParseQuery["parse_query()"]
    ParseQuery --> ValidateCost["validate_query_cost()"]
    ValidateCost --> ExecuteQuery["execute_graphql_request()"]
    ExecuteQuery --> FormatResponse["format_error()"]
    FormatResponse --> HttpResponse["HTTP Response"]
    
    ExecuteQuery --> Telemetry["Telemetry Recording"]
    ExecuteQuery --> Metrics["Metrics Collection"]
    ExecuteQuery --> Caching["Schema Caching"]
```

Sources: [saleor/graphql/views.py:56-580]()

The `GraphQLView` class handles multiple content types including `application/json`, `application/graphql`, and `multipart/form-data` for file uploads. It supports query batching and includes comprehensive telemetry integration.

### Request Processing Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        ParseBody["parse_body()"]
        GetParams["get_graphql_params()"]
        ParseDocument["document_from_string()"]
    end
    
    subgraph "Validation Layer"
        QueryCost["validate_query_cost()"]
        SchemaCheck["check_if_query_contains_only_schema()"]
        CostMap["COST_MAP validation"]
    end
    
    subgraph "Execution Layer"
        DocumentExecute["document.execute()"]
        ContextMgmt["get_context_value()"]
        Middleware["GraphQL middleware"]
    end
    
    subgraph "Response Processing"
        ErrorFormat["format_error()"]
        ResultCache["Schema caching"]
        TelemetryInject["tracer.inject_context()"]
    end
    
    ParseBody --> GetParams
    GetParams --> ParseDocument
    ParseDocument --> QueryCost
    QueryCost --> SchemaCheck
    SchemaCheck --> DocumentExecute
    DocumentExecute --> ErrorFormat
    ErrorFormat --> TelemetryInject
```

Sources: [saleor/graphql/views.py:143-467](), [saleor/graphql/core/validators/query_cost.py]()

## Pagination and Connections

Saleor uses a cursor-based pagination system following the Relay Connection specification. The core logic is implemented in `ConnectionField` and `FilterConnectionField`.

### Connection Infrastructure

```mermaid
graph TD
    subgraph "Code Entity Space"
        ConnectionField["ConnectionField"]
        FilterConnectionField["FilterConnectionField"]
        GlobalCursor["to_global_cursor / from_global_cursor"]
        SortQueryset["sort_queryset_for_connection"]
    end

    subgraph "Natural Language Space"
        Pagination["Relay Pagination"]
        Filtering["Field Filtering"]
        Sorting["Query Sorting"]
        Cursors["Base64 Cursors"]
    end

    ConnectionField --> Pagination
    FilterConnectionField --> Filtering
    GlobalCursor --> Cursors
    SortQueryset --> Sorting
```

Sources: [saleor/graphql/core/fields.py:68-161](), [saleor/graphql/core/connection.py:38-51](), [saleor/graphql/core/connection.py:220-264]()

The `ConnectionField` automatically adds standard pagination arguments: `before`, `after`, `first`, and `last` [saleor/graphql/core/fields.py:68-110](). It enforces the `GRAPHQL_PAGINATION_LIMIT` setting to prevent large data fetches [saleor/graphql/core/fields.py:94-108]().

### Cursor Generation
Cursors are generated by encoding a JSON array of values into a base64 string [saleor/graphql/core/connection.py:38-42](). When filtering by rank (e.g., search results), an `EPSILON` value is used to handle float comparison precision in PostgreSQL [saleor/graphql/core/connection.py:31-35](), [saleor/graphql/core/connection.py:78-87]().

## Query Cost Validation System

Saleor implements a sophisticated query cost validation system to prevent resource exhaustion attacks and ensure API stability.

### Cost Calculation Architecture

```mermaid
graph TD
    subgraph "Cost Configuration"
        CostMap["COST_MAP"]
        QueryCostFailed["QUERY_COST_FAILED_OPERATION"]
        MaxComplexity["GRAPHQL_QUERY_MAX_COMPLEXITY"]
    end
    
    subgraph "Validation Process" 
        ValidateQueryCost["validate_query_cost()"]
        DocumentAnalysis["GraphQL document analysis"]
        CostCalculation["Cost calculation with multipliers"]
        ThresholdCheck["Complexity threshold check"]
    end
    
    subgraph "Cost Enforcement"
        CostErrors["GraphQLError for high cost"]
        CostMetrics["record_graphql_query_cost()"]
        ExecutionResult["ExecutionResult with cost info"]
    end
    
    CostMap --> ValidateQueryCost
    MaxComplexity --> ValidateQueryCost
    ValidateQueryCost --> DocumentAnalysis
    DocumentAnalysis --> CostCalculation
    CostCalculation --> ThresholdCheck
    ThresholdCheck --> CostErrors
    ThresholdCheck --> CostMetrics
    CostMetrics --> ExecutionResult
```

Sources: [saleor/graphql/views.py:353-382](), [saleor/graphql/query_cost_map.py:1-52]()

### Query Cost Configuration

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `COST_MAP` | Maps GraphQL types/fields to complexity scores | Static configuration with multipliers |
| `GRAPHQL_QUERY_MAX_COMPLEXITY` | Maximum allowed query complexity | Django setting |
| `validate_query_cost()` | Core validation function | Analyzes AST and calculates costs |
| `QUERY_COST_FAILED_OPERATION` | Cost assigned to failed operations | Used for metrics consistency |

Sources: [saleor/graphql/query_cost_map.py:54-416](), [saleor/graphql/core/validators/query_cost.py]()

## Custom Scalars

Saleor defines several custom GraphQL scalars to handle domain-specific data types with strict validation.

| Scalar | Purpose | Implementation Detail |
|--------|---------|-----------------------|
| `Decimal` | High-precision numbers | Returns as float, parses from float/int string [saleor/graphql/core/scalars.py:15-47]() |
| `WeightScalar` | Physical weight | Handles unit conversions using `measurement` library [saleor/graphql/core/scalars.py:95-144]() |
| `JSON` | Arbitrary JSON data | Parses `ast.ObjectValue` and `ast.ListValue` [saleor/graphql/core/scalars.py:74-93]() |
| `DateTime` | ISO-8601 Date/Time | Additional check for BC dates (MINYEAR/MAXYEAR) [saleor/graphql/core/scalars.py:172-185]() |
| `UUID` | Universally Unique ID | Standard UUID format validation [saleor/graphql/core/scalars.py:146-164]() |

Sources: [saleor/graphql/core/scalars.py:1-225]()

## Error Handling and Logging

The GraphQL infrastructure includes comprehensive error handling with different behavior for development and production environments.

### Error Processing Pipeline

```mermaid
graph TD
    subgraph "Error Sources"
        ValidationError["ValidationError"]
        PermissionDenied["PermissionDenied"] 
        GraphQLError["GraphQLError"]
        UnhandledException["Unhandled Exceptions"]
    end
    
    subgraph "Error Processing"
        FormatError["format_error()"]
        ErrorLogger["Error logging"]
        AllowedErrors["ALLOWED_ERRORS check"]
        DebugMode["DEBUG mode handling"]
    end
    
    subgraph "Error Output"
        HandledLogger["handled_errors_logger"]
        UnhandledLogger["unhandled_errors_logger"] 
        ErrorResponse["Formatted error response"]
        InternalErrorMsg["INTERNAL_ERROR_MESSAGE"]
    end
    
    ValidationError --> FormatError
    PermissionDenied --> FormatError
    GraphQLError --> FormatError
    UnhandledException --> FormatError
    
    FormatError --> AllowedErrors
    AllowedErrors --> DebugMode
    DebugMode --> HandledLogger
    DebugMode --> UnhandledLogger
    DebugMode --> ErrorResponse
    DebugMode --> InternalErrorMsg
```

Sources: [saleor/graphql/utils/__init__.py:275-315](), [saleor/graphql/views.py:71-76]()

## Telemetry and Monitoring Integration

Saleor's GraphQL infrastructure includes comprehensive OpenTelemetry integration for observability.

### Telemetry Architecture

```mermaid
graph LR
    subgraph "Span Management"
        TracerExtract["tracer.extract_context()"]
        SpanStart["tracer.start_as_current_span()"]
        SpanAttributes["Span attribute setting"]
        SpanInject["tracer.inject_context()"]
    end
    
    subgraph "Metrics Collection"
        QueryCount["record_graphql_query_count()"]
        QueryDuration["record_graphql_query_duration()"]
        QueryCost["record_graphql_query_cost()"]
        RequestMetrics["record_request_count/duration()"]
    end
    
    subgraph "Attributes"
        SaleorAttrs["saleor_attributes.*"]
        GraphQLAttrs["graphql_attributes.*"]
        HttpAttrs["http_attributes.*"]
        ErrorAttrs["error_attributes.*"]
    end
    
    TracerExtract --> SpanStart
    SpanStart --> SpanAttributes
    SpanAttributes --> QueryCount
    QueryCount --> QueryDuration
    QueryDuration --> QueryCost
    QueryCost --> RequestMetrics
    RequestMetrics --> SpanInject
```

Sources: [saleor/graphql/views.py:161-210](), [saleor/graphql/metrics.py:1-169]()

## Common Infrastructure Components

The GraphQL infrastructure provides common types, filters, and utilities used across all API endpoints.

### Core Type Hierarchy

```mermaid
graph TD
    subgraph "Base Types"
        BaseObjectType["BaseObjectType"]
        BaseInputObjectType["BaseInputObjectType"] 
        BaseConnection["BaseConnection"]
        BaseEnum["BaseEnum"]
    end
    
    subgraph "Common Types"
        Error["Error"]
        BulkError["BulkError"]
        Permission["Permission"]
        CountryDisplay["CountryDisplay"]
        LanguageDisplay["LanguageDisplay"]
    end
    
    subgraph "Specialized Types"
        SecureGlobalID["SecureGlobalID"]
        NonNullList["NonNullList"]
        ThumbnailField["ThumbnailField"]
        IconThumbnailField["IconThumbnailField"]
    end
    
    subgraph "Input Types"
        PriceInput["PriceInput"]
        DateRangeInput["DateRangeInput"]
        SeoInput["SeoInput"]
        MediaInput["MediaInput"]
    end
    
    BaseObjectType --> Error
    BaseObjectType --> Permission
    BaseObjectType --> CountryDisplay
    Error --> BulkError
    ThumbnailField --> IconThumbnailField
```

Sources: [saleor/graphql/core/types/common.py:109-1001](), [saleor/graphql/core/types/base.py]()

### Filter and WhereInput Infrastructure

Filtering in Saleor is handled via two main patterns: traditional `filter` (using `django-filter`) and the modern `where` (using `WhereInput`).

| Component | Purpose |
|-----------|---------|
| `FilterInputObjectType` | Maps `django-filter` FilterSets to GraphQL Input types [saleor/graphql/core/filters/filter_input.py](). |
| `WhereFilterSet` | Supports advanced boolean logic (AND, OR, NOT) for complex filtering [saleor/graphql/core/filters/where.py](). |
| `FilterConnectionField` | Resolver middleware that injects `filterset_class` and `where_filterset_class` into resolver `kwargs` [saleor/graphql/core/fields.py:133-161](). |

Sources: [saleor/graphql/core/fields.py:133-161](), [saleor/graphql/core/connection.py:32-35]()

### Validation and ID Utilities
Saleor uses global IDs (base64 encoded strings) to identify objects. The `from_global_id_or_error` utility validates these IDs, ensuring they match expected types or the `app` prefix [saleor/graphql/core/utils/__init__.py:62-98]().

Sources: [saleor/graphql/core/utils/__init__.py:62-114](), [saleor/graphql/core/validators/__init__.py]()

---

# Page: Discount and Promotion API

# Discount and Promotion API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/discount/migrations/0064_alter_promotionrule_catalogue_predicate.py](saleor/discount/migrations/0064_alter_promotionrule_catalogue_predicate.py)
- [saleor/discount/migrations/0068_merge_20231106_1013.py](saleor/discount/migrations/0068_merge_20231106_1013.py)
- [saleor/discount/tests/test_utils/test_create_or_update_discount_objects_from_promotion_for_checkout.py](saleor/discount/tests/test_utils/test_create_or_update_discount_objects_from_promotion_for_checkout.py)
- [saleor/discount/utils/order.py](saleor/discount/utils/order.py)
- [saleor/discount/utils/promotion.py](saleor/discount/utils/promotion.py)
- [saleor/discount/utils/voucher.py](saleor/discount/utils/voucher.py)
- [saleor/giftcard/migrations/0016_alter_giftcard_created_at.py](saleor/giftcard/migrations/0016_alter_giftcard_created_at.py)
- [saleor/graphql/account/sorters.py](saleor/graphql/account/sorters.py)
- [saleor/graphql/app/sorters.py](saleor/graphql/app/sorters.py)
- [saleor/graphql/discount/mutations/promotion/promotion_create.py](saleor/graphql/discount/mutations/promotion/promotion_create.py)
- [saleor/graphql/discount/mutations/promotion/promotion_rule_create.py](saleor/graphql/discount/mutations/promotion/promotion_rule_create.py)
- [saleor/graphql/discount/mutations/promotion/promotion_rule_update.py](saleor/graphql/discount/mutations/promotion/promotion_rule_update.py)
- [saleor/graphql/discount/mutations/promotion/promotion_update.py](saleor/graphql/discount/mutations/promotion/promotion_update.py)
- [saleor/graphql/discount/mutations/promotion/validators.py](saleor/graphql/discount/mutations/promotion/validators.py)
- [saleor/graphql/discount/mutations/sale/sale_base_catalogue.py](saleor/graphql/discount/mutations/sale/sale_base_catalogue.py)
- [saleor/graphql/discount/mutations/sale/sale_channel_listing_update.py](saleor/graphql/discount/mutations/sale/sale_channel_listing_update.py)
- [saleor/graphql/discount/mutations/sale/sale_create.py](saleor/graphql/discount/mutations/sale/sale_create.py)
- [saleor/graphql/discount/mutations/sale/sale_delete.py](saleor/graphql/discount/mutations/sale/sale_delete.py)
- [saleor/graphql/discount/mutations/sale/sale_update.py](saleor/graphql/discount/mutations/sale/sale_update.py)
- [saleor/graphql/discount/mutations/voucher/voucher_create.py](saleor/graphql/discount/mutations/voucher/voucher_create.py)
- [saleor/graphql/discount/resolvers.py](saleor/graphql/discount/resolvers.py)
- [saleor/graphql/discount/schema.py](saleor/graphql/discount/schema.py)
- [saleor/graphql/discount/sorters.py](saleor/graphql/discount/sorters.py)
- [saleor/graphql/discount/tests/mutations/test_promotion_create.py](saleor/graphql/discount/tests/mutations/test_promotion_create.py)
- [saleor/graphql/discount/tests/mutations/test_promotion_rule_create.py](saleor/graphql/discount/tests/mutations/test_promotion_rule_create.py)
- [saleor/graphql/discount/tests/mutations/test_promotion_rule_update.py](saleor/graphql/discount/tests/mutations/test_promotion_rule_update.py)
- [saleor/graphql/discount/tests/mutations/test_sale_catalogues_add.py](saleor/graphql/discount/tests/mutations/test_sale_catalogues_add.py)
- [saleor/graphql/discount/tests/mutations/test_sale_catalogues_remove.py](saleor/graphql/discount/tests/mutations/test_sale_catalogues_remove.py)
- [saleor/graphql/discount/tests/mutations/test_sale_channel_listing_update.py](saleor/graphql/discount/tests/mutations/test_sale_channel_listing_update.py)
- [saleor/graphql/discount/tests/mutations/test_sale_delete.py](saleor/graphql/discount/tests/mutations/test_sale_delete.py)
- [saleor/graphql/discount/tests/mutations/test_sale_update.py](saleor/graphql/discount/tests/mutations/test_sale_update.py)
- [saleor/graphql/discount/tests/queries/test_promotion.py](saleor/graphql/discount/tests/queries/test_promotion.py)
- [saleor/graphql/discount/types/promotions.py](saleor/graphql/discount/types/promotions.py)
- [saleor/graphql/giftcard/sorters.py](saleor/graphql/giftcard/sorters.py)
- [saleor/graphql/giftcard/tests/queries/test_gift_card_sorting.py](saleor/graphql/giftcard/tests/queries/test_gift_card_sorting.py)
- [saleor/graphql/menu/filters.py](saleor/graphql/menu/filters.py)
- [saleor/graphql/menu/resolvers.py](saleor/graphql/menu/resolvers.py)
- [saleor/graphql/menu/schema.py](saleor/graphql/menu/schema.py)
- [saleor/graphql/menu/sorters.py](saleor/graphql/menu/sorters.py)
- [saleor/graphql/meta/mutations/base.py](saleor/graphql/meta/mutations/base.py)
- [saleor/graphql/meta/tests/mutations/test_account.py](saleor/graphql/meta/tests/mutations/test_account.py)
- [saleor/graphql/meta/tests/mutations/test_discount.py](saleor/graphql/meta/tests/mutations/test_discount.py)
- [saleor/graphql/meta/tests/mutations/test_payment.py](saleor/graphql/meta/tests/mutations/test_payment.py)
- [saleor/graphql/meta/tests/mutations/test_product.py](saleor/graphql/meta/tests/mutations/test_product.py)
- [saleor/graphql/order/sorters.py](saleor/graphql/order/sorters.py)
- [saleor/graphql/page/schema.py](saleor/graphql/page/schema.py)
- [saleor/graphql/page/sorters.py](saleor/graphql/page/sorters.py)
- [saleor/graphql/product/tests/test_bulk_delete.py](saleor/graphql/product/tests/test_bulk_delete.py)
- [saleor/graphql/product/tests/test_product_discounted_price.py](saleor/graphql/product/tests/test_product_discounted_price.py)
- [saleor/graphql/shipping/schema.py](saleor/graphql/shipping/schema.py)
- [saleor/graphql/warehouse/sorters.py](saleor/graphql/warehouse/sorters.py)
- [saleor/order/tests/test_fetch_order_prices.py](saleor/order/tests/test_fetch_order_prices.py)
- [saleor/page/migrations/0027_alter_page_created_at.py](saleor/page/migrations/0027_alter_page_created_at.py)
- [saleor/warehouse/reservations.py](saleor/warehouse/reservations.py)
- [saleor/warehouse/tests/test_stock_reservations_management.py](saleor/warehouse/tests/test_stock_reservations_management.py)

</details>



The Discount and Promotion API in Saleor manages the logic for reducing prices across the catalogue and within checkouts or orders. It encompasses two primary systems: **Promotions** (catalogue-wide discounts applied automatically based on rules) and **Vouchers** (discounts applied via specific codes).

## Overview and Architecture

Saleor's discounting logic transitioned from a legacy `Sale` model to a more flexible `Promotion` system. The modern architecture relies on `PromotionRule` entities that define conditions using catalogue predicates [saleor/discount/models.py:55-56]().

### Key Entities
*   **Promotion**: A high-level container for discount rules, defining valid time ranges and metadata [saleor/graphql/discount/types/promotions.py:53]().
*   **PromotionRule**: Defines the specific discount (fixed amount or percentage) and the conditions (predicates) under which it applies to specific products, variants, categories, or collections [saleor/discount/models.py:55]().
*   **Voucher**: A discount triggered by a `VoucherCode`. It can be limited by usage, customer, or channel [saleor/discount/models.py:23-24]().

### Entity Mapping: Natural Language to Code
| Concept | Code Entity | File Reference |
*   "Automatic Sale" | `Promotion` | [saleor/discount/models.py:54]() |
*   "Discount Condition" | `PromotionRule` | [saleor/discount/models.py:55]() |
*   "Promo Code" | `VoucherCode` | [saleor/discount/models.py:24]() |
*   "Percentage Off" | `RewardValueType.PERCENTAGE` | [saleor/discount/__init__.py:45]() |
*   "Catalogue Filter" | `catalogue_predicate` | [saleor/discount/models.py:56]() |

Sources: [saleor/discount/models.py:23-56](), [saleor/graphql/discount/schema.py:74-161]()

---

## Promotion System

Promotions apply discounts directly to `ProductVariant` prices in specific channels. Unlike Vouchers, they do not require user intervention at checkout.

### Promotion Rule Logic
Promotion rules use a predicate system to determine eligibility. When a rule is applied, Saleor calculates the `discounted_price` for the `ProductVariantChannelListing` [saleor/discount/utils/promotion.py:170-184]().

```mermaid
graph TD
    A["PromotionCreate Mutation"] --> B["Promotion Model"]
    B --> C["PromotionRule Model"]
    C --> D["Catalogue Predicate (JSON)"]
    D --> E["ProductVariant Matching"]
    E --> F["Price Calculation Logic"]
    F --> G["ProductVariantChannelListing Update"]
```
Sources: [saleor/discount/utils/promotion.py:170-184](), [saleor/graphql/discount/mutations/promotion/promotion_create.py:22]()

### Best Promotion Selection
If multiple promotion rules apply to a single variant, Saleor selects the "best" discount (the one providing the highest saving) using `get_best_promotion_discount` [saleor/discount/utils/promotion.py:116-144]().

1.  **Fetch Rules**: Retrieves all rules applicable to the variant and channel [saleor/discount/utils/promotion.py:128-131]().
2.  **Calculate Savings**: Iterates through rules to find the maximum `price - discount(price)` [saleor/discount/utils/promotion.py:136-141]().
3.  **Apply**: The winning `rule_id` and `discount_amount` are returned [saleor/discount/utils/promotion.py:144]().

Sources: [saleor/discount/utils/promotion.py:116-144]()

---

## Voucher System

Vouchers are applied via `VoucherCode` and can target the entire order, specific shipping methods, or specific products.

### Voucher Application Flow
Vouchers are processed during the checkout/order lifecycle. The system validates the code, checks usage limits, and calculates the discount value.

```mermaid
sequenceDiagram
    participant API as "GraphQL Client"
    participant Resolver as "resolve_voucher"
    participant Util as "voucher_utils.py"
    participant DB as "PostgreSQL"

    API->>Resolver: Provide code & channel
    Resolver->>Util: get_voucher_code_instance()
    Util->>DB: Check Voucher.active_in_channel()
    DB-->>Util: VoucherCode instance
    Util->>Util: validate_usage_limit()
    Util->>Util: check_customer_usage()
    Util-->>Resolver: Validated Voucher
    Resolver-->>API: Discounted Totals
```
Sources: [saleor/discount/utils/voucher.py:148-174](), [saleor/graphql/discount/resolvers.py:13-19]()

### Key Voucher Functions
*   **`increase_voucher_usage`**: Updates the `used` count on a `VoucherCode` and, if applicable, tracks usage by customer email [saleor/discount/utils/voucher.py:69-81]().
*   **`get_discounted_lines`**: Filters checkout/order lines that are eligible for a `SPECIFIC_PRODUCT` voucher [saleor/discount/utils/voucher.py:220-222]().
*   **`release_voucher_code_usage`**: Reverses the usage count if an order is cancelled or a voucher is removed [saleor/discount/utils/voucher.py:133-146]().

Sources: [saleor/discount/utils/voucher.py:69-222]()

---

## API Implementation

The Discount API is exposed via `DiscountQueries` and `DiscountMutations` in the GraphQL schema.

### Queries
*   `promotion(id: ID!)`: Look up a promotion by ID [saleor/graphql/discount/schema.py:141-151]().
*   `promotions(filter: PromotionWhereInput)`: List all promotions with advanced filtering [saleor/graphql/discount/schema.py:152-161]().
*   `voucher(id: ID!)`: Look up a voucher [saleor/graphql/discount/schema.py:108-121]().
*   `sales`: **Deprecated** query for legacy sales, now resolving to `Promotion` models with an `old_sale_id` [saleor/graphql/discount/schema.py:88-107](), [saleor/graphql/discount/resolvers.py:34-40]().

### Mutations
The API provides comprehensive CRUD operations for promotions and rules:
*   `PromotionCreate` / `PromotionUpdate` / `PromotionDelete` [saleor/graphql/discount/schema.py:22-27]().
*   `PromotionRuleCreate` / `PromotionRuleUpdate` / `PromotionRuleDelete` [saleor/graphql/discount/schema.py:24-26]().
*   `VoucherCodeBulkDelete`: Efficiently remove multiple voucher codes [saleor/graphql/discount/schema.py:36]().

### Sorting and Filtering
Sorting is handled by specialized input objects such as `PromotionSortingInput` [saleor/graphql/discount/sorters.py:156-161]() and `VoucherSortingInput` [saleor/graphql/discount/sorters.py:127-132](). 

For vouchers, the system supports sorting by `MINIMUM_SPENT_AMOUNT` and `VALUE`, which are channel-dependent and require annotation of the queryset via `qs_with_minimum_spent_amount` [saleor/graphql/discount/sorters.py:98-104]() and `qs_with_value` [saleor/graphql/discount/sorters.py:107-114]().

Sources: [saleor/graphql/discount/schema.py:1-205](), [saleor/graphql/discount/sorters.py:98-161](), [saleor/graphql/discount/resolvers.py:34-40]()

---

## Data Flow: Discount Calculation

When calculating the final price for a checkout line or order line, Saleor combines catalogue promotions and vouchers.

1.  **Catalogue Discounts**: Applied first. The base price of the variant is adjusted based on the best applicable `PromotionRule` [saleor/discount/utils/promotion.py:107-113]().
2.  **Voucher Discounts**: Applied to the already (potentially) discounted price.
    *   If `apply_once_per_order` is true, the voucher only affects the cheapest eligible line [saleor/discount/utils/voucher.py:211-213]().
    *   If the voucher is for `SHIPPING`, it is applied to the shipping total rather than lines [saleor/discount/utils/voucher.py:59-60]().

Sources: [saleor/discount/utils/promotion.py:107-113](), [saleor/discount/utils/voucher.py:59-213]()

---

# Page: Shipping, Tax, and Translation API

# Shipping, Tax, and Translation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [saleor/attribute/__init__.py](saleor/attribute/__init__.py)
- [saleor/attribute/models/base.py](saleor/attribute/models/base.py)
- [saleor/discount/models.py](saleor/discount/models.py)
- [saleor/graphql/attribute/descriptions.py](saleor/graphql/attribute/descriptions.py)
- [saleor/graphql/attribute/shared_filters.py](saleor/graphql/attribute/shared_filters.py)
- [saleor/graphql/attribute/unions.py](saleor/graphql/attribute/unions.py)
- [saleor/graphql/menu/types.py](saleor/graphql/menu/types.py)
- [saleor/graphql/page/filters.py](saleor/graphql/page/filters.py)
- [saleor/graphql/page/resolvers.py](saleor/graphql/page/resolvers.py)
- [saleor/graphql/page/tests/queries/pages_with_where/test_with_where_references_variants.py](saleor/graphql/page/tests/queries/pages_with_where/test_with_where_references_variants.py)
- [saleor/graphql/page/tests/queries/pages_with_where/test_with_where_unassigned_attribute.py](saleor/graphql/page/tests/queries/pages_with_where/test_with_where_unassigned_attribute.py)
- [saleor/graphql/page/tests/queries/test_page.py](saleor/graphql/page/tests/queries/test_page.py)
- [saleor/graphql/page/tests/queries/test_pages.py](saleor/graphql/page/tests/queries/test_pages.py)
- [saleor/graphql/page/types.py](saleor/graphql/page/types.py)
- [saleor/graphql/product/filters/product.py](saleor/graphql/product/filters/product.py)
- [saleor/graphql/product/filters/product_attributes.py](saleor/graphql/product/filters/product_attributes.py)
- [saleor/graphql/product/filters/product_helpers.py](saleor/graphql/product/filters/product_helpers.py)
- [saleor/graphql/product/filters/product_variant.py](saleor/graphql/product/filters/product_variant.py)
- [saleor/graphql/product/filters/shared.py](saleor/graphql/product/filters/shared.py)
- [saleor/graphql/product/tests/queries/products_filtrations/test_over_references_pages.py](saleor/graphql/product/tests/queries/products_filtrations/test_over_references_pages.py)
- [saleor/graphql/product/tests/queries/products_filtrations/test_over_references_products.py](saleor/graphql/product/tests/queries/products_filtrations/test_over_references_products.py)
- [saleor/graphql/product/tests/queries/products_filtrations/test_over_references_variants.py](saleor/graphql/product/tests/queries/products_filtrations/test_over_references_variants.py)
- [saleor/graphql/product/tests/queries/products_filtrations/test_over_unassigned_attribute.py](saleor/graphql/product/tests/queries/products_filtrations/test_over_unassigned_attribute.py)
- [saleor/graphql/product/tests/queries/test_product_variants_where_unassigned_attribute.py](saleor/graphql/product/tests/queries/test_product_variants_where_unassigned_attribute.py)
- [saleor/graphql/product/tests/queries/variants_where/test_over_stock.py](saleor/graphql/product/tests/queries/variants_where/test_over_stock.py)
- [saleor/graphql/product/tests/test_attributes.py](saleor/graphql/product/tests/test_attributes.py)
- [saleor/graphql/shipping/tests/benchmark/test_shipping_zones.py](saleor/graphql/shipping/tests/benchmark/test_shipping_zones.py)
- [saleor/graphql/shipping/tests/mutations/test_bulk_delete.py](saleor/graphql/shipping/tests/mutations/test_bulk_delete.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_method_channel_listing_update.py](saleor/graphql/shipping/tests/mutations/test_shipping_method_channel_listing_update.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_price_create.py](saleor/graphql/shipping/tests/mutations/test_shipping_price_create.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_price_delete.py](saleor/graphql/shipping/tests/mutations/test_shipping_price_delete.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_price_exclude_products.py](saleor/graphql/shipping/tests/mutations/test_shipping_price_exclude_products.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_price_remove_product_from_exclude.py](saleor/graphql/shipping/tests/mutations/test_shipping_price_remove_product_from_exclude.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_price_update.py](saleor/graphql/shipping/tests/mutations/test_shipping_price_update.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_zone_create.py](saleor/graphql/shipping/tests/mutations/test_shipping_zone_create.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_zone_delete.py](saleor/graphql/shipping/tests/mutations/test_shipping_zone_delete.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_zone_update.py](saleor/graphql/shipping/tests/mutations/test_shipping_zone_update.py)
- [saleor/graphql/shipping/types.py](saleor/graphql/shipping/types.py)
- [saleor/graphql/translations/schema.py](saleor/graphql/translations/schema.py)
- [saleor/graphql/translations/tests/test_translations.py](saleor/graphql/translations/tests/test_translations.py)
- [saleor/graphql/translations/types.py](saleor/graphql/translations/types.py)
- [saleor/shipping/models.py](saleor/shipping/models.py)
- [saleor/shipping/utils.py](saleor/shipping/utils.py)

</details>



The Shipping, Tax, and Translation APIs provide the foundational infrastructure for Saleor's multi-channel, multi-language global commerce capabilities. These systems manage how products reach customers, how taxes are applied based on geography, and how content is localized for different markets.

## Shipping Management

Shipping in Saleor is organized around **Shipping Zones** and **Shipping Methods**. A `ShippingZone` defines a collection of countries and the channels in which those shipping options are available [saleor/shipping/models.py:87-92]().

### Shipping Methods
Shipping methods are the specific delivery options offered to customers. Saleor supports two primary internal types:
*   **Price Based**: Eligibility depends on the total price of the order [saleor/shipping/models.py:112-113]().
*   **Weight Based**: Eligibility depends on the total weight of the items [saleor/shipping/models.py:115-116]().

Methods can be further restricted using `ShippingMethodPostalCodeRule` to include or exclude specific geographic ranges [saleor/graphql/shipping/types.py:86-98]().

### Shipping Data Flow
The system resolves applicable shipping methods by evaluating the destination country, the channel, and the contents of the checkout or order.

Title: Shipping Method Resolution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Customer Checkout" --> "Delivery Options"
    end

    subgraph "Code Entity Space"
        "Checkout"["Checkout Instance"] --> "applicable_shipping_methods"["ShippingMethodQueryset.applicable_shipping_methods"]
        "applicable_shipping_methods" --> "ZoneFilter"["Filter by Country & Channel"]
        "ZoneFilter" --> "ExclusionCheck"["exclude_shipping_methods_for_excluded_products"]
        "ExclusionCheck" --> "CriteriaCheck"["_applicable_price_based_methods / _applicable_weight_based_methods"]
        "CriteriaCheck" --> "ShippingMethodData"["ShippingMethodData (Interface)"]
    end
```
Sources: [saleor/shipping/models.py:111-168](), [saleor/shipping/utils.py:36-65]()

## Tax Configuration

Taxes are managed through `TaxClass` and `TaxConfiguration`. Every `ShippingMethod` and `Product` can be assigned a `TaxClass` [saleor/graphql/shipping/types.py:153-161]().

Key components include:
*   **TaxClass**: A category of goods/services (e.g., "Standard", "Reduced") that determines the tax rate [saleor/shipping/models.py:21]().
*   **TaxMethod**: Saleor supports multiple tax calculation strategies, including internal flat rates and external plugins like AvaTax [saleor/shipping/utils.py:45-50]().

## Translation API

The Translation API allows for the localization of nearly all user-facing content in Saleor. It follows a "Translatable Content" pattern where the base model is linked to a specific translation model (e.g., `Product` has `ProductTranslation`).

### Translatable Entities
The system uses a `TranslatableItem` Union to handle various localized entities [saleor/graphql/translations/schema.py:48-67]():
*   **Products & Variants**: Name, description [saleor/graphql/translations/types.py:209-220]().
*   **Attributes & Values**: Labels and rich text content [saleor/graphql/translations/types.py:103-125]().
*   **Shipping Methods**: Name and description [saleor/graphql/translations/types.py:401-410]().
*   **Menu Items**: Navigation labels [saleor/graphql/menu/types.py:110-114]().
*   **Vouchers & Promotions**: Names and marketing text [saleor/graphql/translations/schema.py:41-45]().

### Implementation Pattern
Each translatable model typically defines a `Translation` inner class or relates to a model inheriting from `Translation` [saleor/discount/models.py:21]().

Title: Translation Resolution Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Localized Product"
        "Localized Attribute"
    end

    subgraph "Code Entity Space"
        "TranslationQueries"["TranslationQueries.resolve_translation"] -- "kind" --> "TranslatableKinds"["TranslatableKinds (Enum)"]
        "TranslatableKinds" -- "PRODUCT" --> "ProductTranslatableContent"["ProductTranslatableContent"]
        "TranslatableKinds" -- "ATTRIBUTE" --> "AttributeTranslatableContent"["AttributeTranslatableContent"]
        "ProductTranslatableContent" --> "ProductTranslation"["Product.translations.all()"]
        "AttributeTranslatableContent" --> "AttributeTranslation"["Attribute.translations.all()"]
    end
```
Sources: [saleor/graphql/translations/schema.py:32-45](), [saleor/graphql/translations/schema.py:146-172](), [saleor/graphql/translations/types.py:153-176]()

### Localization Logic
When a client requests a translation for a specific `LanguageCode`, the resolver looks up the corresponding record in the related translation table. If no translation exists for that language, the system typically falls back to the base object's content [saleor/graphql/translations/types.py:87-101]().

| Entity | Translation Model | Key Fields |
| :--- | :--- | :--- |
| `Product` | `ProductTranslation` | `name`, `description` |
| `AttributeValue` | `AttributeValueTranslation` | `name`, `rich_text`, `plain_text` |
| `ShippingMethod` | `ShippingMethodTranslation` | `name`, `description` |
| `MenuItem` | `MenuItemTranslation` | `name` |

Sources: [saleor/graphql/translations/types.py:103-125](), [saleor/graphql/translations/types.py:133-151](), [saleor/graphql/menu/types.py:110-114](), [saleor/graphql/translations/schema.py:32-45]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [conftest.py](conftest.py)
- [saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py](saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py)
- [saleor/checkout/models.py](saleor/checkout/models.py)
- [saleor/checkout/utils.py](saleor/checkout/utils.py)
- [saleor/core/management/commands/populatedb.py](saleor/core/management/commands/populatedb.py)
- [saleor/core/tests/test_core.py](saleor/core/tests/test_core.py)
- [saleor/core/utils/__init__.py](saleor/core/utils/__init__.py)
- [saleor/core/utils/random_data.py](saleor/core/utils/random_data.py)
- [saleor/graphql/checkout/tests/test_checkout.py](saleor/graphql/checkout/tests/test_checkout.py)
- [saleor/graphql/checkout/types.py](saleor/graphql/checkout/types.py)
- [saleor/graphql/order/tests/benchmark/test_order.py](saleor/graphql/order/tests/benchmark/test_order.py)
- [saleor/graphql/order/types.py](saleor/graphql/order/types.py)
- [saleor/graphql/product/enums.py](saleor/graphql/product/enums.py)
- [saleor/graphql/product/resolvers.py](saleor/graphql/product/resolvers.py)
- [saleor/graphql/product/schema.py](saleor/graphql/product/schema.py)
- [saleor/graphql/product/tests/queries/test_product_types_query.py](saleor/graphql/product/tests/queries/test_product_types_query.py)
- [saleor/graphql/product/tests/test_product_pagination.py](saleor/graphql/product/tests/test_product_pagination.py)
- [saleor/graphql/product/types/products.py](saleor/graphql/product/types/products.py)
- [saleor/graphql/schema.graphql](saleor/graphql/schema.graphql)
- [saleor/graphql/shop/tests/benchmark/test_homepage.py](saleor/graphql/shop/tests/benchmark/test_homepage.py)
- [saleor/graphql/shop/types.py](saleor/graphql/shop/types.py)
- [saleor/menu/migrations/0001_initial.py](saleor/menu/migrations/0001_initial.py)
- [saleor/menu/models.py](saleor/menu/models.py)
- [saleor/order/actions.py](saleor/order/actions.py)
- [saleor/order/models.py](saleor/order/models.py)
- [saleor/order/tests/test_order.py](saleor/order/tests/test_order.py)
- [saleor/order/tests/test_order_actions.py](saleor/order/tests/test_order_actions.py)
- [saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py](saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py)
- [saleor/order/tests/test_order_actions_refund_products.py](saleor/order/tests/test_order_actions_refund_products.py)
- [saleor/order/tests/test_order_utils.py](saleor/order/tests/test_order_utils.py)
- [saleor/order/utils.py](saleor/order/utils.py)
- [saleor/page/models.py](saleor/page/models.py)
- [saleor/product/migrations/0206_drop_digitalcontent_tables.py](saleor/product/migrations/0206_drop_digitalcontent_tables.py)
- [saleor/product/models.py](saleor/product/models.py)
- [saleor/site/models.py](saleor/site/models.py)
- [saleor/static/populatedb_data.json](saleor/static/populatedb_data.json)
- [saleor/tests/fixtures.py](saleor/tests/fixtures.py)

</details>



This document provides an overview of Saleor's core data models and database schema design. It covers the fundamental model relationships, inheritance patterns, and architectural decisions that form the backbone of the e-commerce platform.

## Data Model Architecture Overview

Saleor's data models are organized around several core domain areas, each representing a key aspect of e-commerce functionality. The models follow Django ORM conventions and implement a multi-tenant architecture through channel-aware design.

### Core Domain Model Relationships

The following diagram illustrates the primary entities in the system and how they relate across domain boundaries.

```mermaid
erDiagram
    "Order[order.Order]" ||--o{ "OrderLine[order.OrderLine]" : "contains"
    "OrderLine[order.OrderLine]" }o--|| "ProductVariant[product.ProductVariant]" : "references"
    "Order[order.Order]" ||--o{ "Fulfillment[order.Fulfillment]" : "has"
    "Fulfillment[order.Fulfillment]" ||--o{ "FulfillmentLine[order.FulfillmentLine]" : "contains"
    "Order[order.Order]" }o--|| "User[account.User]" : "belongs_to"
    "Order[order.Order]" }o--|| "Channel[channel.Channel]" : "in"
    "Order[order.Order]" ||--o{ "OrderEvent[order.OrderEvent]" : "tracks"
    
    "ProductVariant[product.ProductVariant]" }o--|| "Product[product.Product]" : "variant_of"
    "Product[product.Product]" }o--|| "ProductType[product.ProductType]" : "has_type"
    "Product[product.Product]" }o--|| "Category[product.Category]" : "in"
    "ProductVariant[product.ProductVariant]" ||--o{ "Stock[warehouse.Stock]" : "has_stock"
    "Stock[warehouse.Stock]" }o--|| "Warehouse[warehouse.Warehouse]" : "stored_in"
    
    "Checkout[checkout.Checkout]" ||--o{ "CheckoutLine[checkout.CheckoutLine]" : "contains"
    "CheckoutLine[checkout.CheckoutLine]" }o--|| "ProductVariant[product.ProductVariant]" : "references"
    "Checkout[checkout.Checkout]" }o--|| "Channel[channel.Channel]" : "in"
    
    "Payment[payment.Payment]" }o--|| "Order[order.Order]" : "pays_for"
    "TransactionItem[payment.TransactionItem]" }o--|| "Order[order.Order]" : "processes_payment"
```

Sources: [saleor/order/models.py:109-971](), [saleor/product/models.py:57-450](), [saleor/checkout/models.py:1-200](), [saleor/core/utils/random_data.py:27-112]()

### Model Base Classes and Mixins

Saleor implements several base classes and mixins to provide common functionality like metadata storage, external references, and publishing logic.

```mermaid
classDiagram
    class ModelWithMetadata {
        +JSONField metadata
        +JSONField private_metadata
    }
    
    class ModelWithExternalReference {
        +CharField external_reference
    }

    class PublishableModel {
        +DateTimeField published_at
        +BooleanField is_published
    }
    
    class Order {
        +UUIDField id
        +IntegerField number
        +CharField status
        +ForeignKey channel
    }
    
    class Product {
        +CharField name
        +CharField slug
        +ForeignKey category
    }
    
    ModelWithMetadata <|-- Order
    ModelWithExternalReference <|-- Order
    ModelWithMetadata <|-- Product
    ModelWithExternalReference <|-- Product
    PublishableModel <|-- Product
```

Sources: [saleor/core/models.py:1-100](), [saleor/order/models.py:109-115](), [saleor/product/models.py:176-185]()

## Domain Model Summaries

### Order Models
The Order system handles the post-checkout lifecycle, including fulfillment, refunds, and status tracking. It uses a sequence-based `number` for human-readable identification while maintaining a `UUID` for internal references.
For details, see [Order Models](#3.1).

Sources: [saleor/order/models.py:109-131](), [saleor/order/utils.py:159-190]()

### Product Models
The catalog is structured into `Category`, `Product`, and `ProductVariant`. Saleor 3.24 removed legacy digital content tables in favor of metadata and attributes. `ProductType` defines whether a product requires shipping and what attributes are available.
For details, see [Product Models](#3.2).

Sources: [saleor/product/models.py:127-146](), [CHANGELOG.md:41-43]()

### Checkout Models
`Checkout` and `CheckoutLine` represent the ephemeral state of a shopping cart. Unlike Orders, Checkouts are designed for high-frequency updates and include logic for price expiration (`price_expiration`) and discount validation.
For details, see [Checkout Models](#3.3).

Sources: [saleor/checkout/utils.py:106-122](), [saleor/checkout/models.py:1-100]()

### Discount and Promotion Models
Saleor uses `Voucher` for code-based discounts and the `Promotion` system (with `PromotionRule`) for automatic catalog-wide discounts. These models are channel-aware via listing tables.
For details, see [Discount and Promotion Models](#3.4).

Sources: [saleor/discount/models.py:1-500](), [saleor/core/utils/random_data.py:51-59]()

### Warehouse and Inventory Models
Inventory is tracked per `Warehouse` through the `Stock` model. The system supports complex allocation logic (`Allocation`) to reserve items during the checkout-to-order transition.
For details, see [Warehouse and Inventory Models](#3.5).

Sources: [saleor/warehouse/models.py:1-150](), [saleor/graphql/schema.graphql:51-83]()

### Tax and Permission Models
Tax logic is decoupled via `TaxClass` and `TaxConfiguration`. Access control is managed through `PermissionGroup` and a granular permission system associated with both `User` and `App`.
For details, see [Tax and Permission Models](#3.6).

Sources: [saleor/tax/models.py:1-100](), [saleor/permission/enums.py:1-100]()

## Key Design Patterns

### Channel-Aware Architecture
Most entities are associated with a `Channel`, enabling different prices, currencies, and availability per sales channel. This is often implemented via `ChannelListing` models (e.g., `ProductVariantChannelListing`).

Sources: [saleor/product/models.py:20-21](), [saleor/order/models.py:192-196]()

### Money and Currency Handling
Saleor uses a composite pattern for monetary values, storing the amount and currency separately. Custom fields like `MoneyField` and `TaxedMoneyField` provide abstraction for net/gross calculations.

Sources: [saleor/core/db/fields.py:1-50](), [saleor/order/models.py:264-307]()

### Database Search and Indexing
The schema leverages PostgreSQL features for performance, including `GinIndex` for full-text search and trigram indexes for fuzzy matching on fields like `name` and `slug`.

Sources: [saleor/order/models.py:356-384](), [saleor/product/models.py:75-84]()

---

# Page: Order Models

# Order Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/account/__init__.py](saleor/account/__init__.py)
- [saleor/account/events.py](saleor/account/events.py)
- [saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py](saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py)
- [saleor/checkout/models.py](saleor/checkout/models.py)
- [saleor/checkout/utils.py](saleor/checkout/utils.py)
- [saleor/core/management/commands/populatedb.py](saleor/core/management/commands/populatedb.py)
- [saleor/core/tests/test_core.py](saleor/core/tests/test_core.py)
- [saleor/core/utils/__init__.py](saleor/core/utils/__init__.py)
- [saleor/core/utils/random_data.py](saleor/core/utils/random_data.py)
- [saleor/graphql/product/enums.py](saleor/graphql/product/enums.py)
- [saleor/graphql/product/tests/queries/test_product_types_query.py](saleor/graphql/product/tests/queries/test_product_types_query.py)
- [saleor/graphql/product/tests/test_product_pagination.py](saleor/graphql/product/tests/test_product_pagination.py)
- [saleor/order/__init__.py](saleor/order/__init__.py)
- [saleor/order/actions.py](saleor/order/actions.py)
- [saleor/order/error_codes.py](saleor/order/error_codes.py)
- [saleor/order/events.py](saleor/order/events.py)
- [saleor/order/models.py](saleor/order/models.py)
- [saleor/order/tests/test_order.py](saleor/order/tests/test_order.py)
- [saleor/order/tests/test_order_actions.py](saleor/order/tests/test_order_actions.py)
- [saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py](saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py)
- [saleor/order/tests/test_order_actions_refund_products.py](saleor/order/tests/test_order_actions_refund_products.py)
- [saleor/order/tests/test_order_utils.py](saleor/order/tests/test_order_utils.py)
- [saleor/order/utils.py](saleor/order/utils.py)
- [saleor/product/migrations/0206_drop_digitalcontent_tables.py](saleor/product/migrations/0206_drop_digitalcontent_tables.py)
- [saleor/static/populatedb_data.json](saleor/static/populatedb_data.json)

</details>



This document covers the core data models that represent orders within the Saleor e-commerce platform. These models handle the complete order lifecycle from creation through fulfillment, including order lines, payments, fulfillments, refunds, and event tracking.

For information about the order processing workflow and business logic, see [Order Management](#4.3). For details about the checkout process that creates orders, see [Checkout Models](#3.3).

## Core Model Relationships

The order system consists of several interconnected models that work together to track the complete order lifecycle:

```mermaid
erDiagram
    "Order" ||--o{ "OrderLine" : "contains"
    "Order" ||--o{ "Fulfillment" : "has"
    "Order" ||--o{ "OrderEvent" : "tracks"
    "Order" ||--o{ "OrderGrantedRefund" : "may have"
    "OrderLine" ||--o{ "FulfillmentLine" : "fulfilled by"
    "OrderLine" ||--o{ "OrderGrantedRefundLine" : "refunded by"
    "Fulfillment" ||--o{ "FulfillmentLine" : "contains"
    "OrderGrantedRefund" ||--o{ "OrderGrantedRefundLine" : "contains"
    "Order" }o--|| "Channel" : "belongs to"
    "Order" }o--o| "User" : "placed by"
    "Order" }o--o| "Address" : "billing_address"
    "Order" }o--o| "Address" : "shipping_address"
    "OrderLine" }o--o| "ProductVariant" : "references"
    "Order" }o--o| "Voucher" : "uses"
    "Order" }o--o{ "GiftCard" : "uses"
```

Sources: [saleor/order/models.py:109-971]()

## Order Model

The `Order` model represents the core order entity and contains comprehensive order information including pricing, status, and relationships to users and products. It inherits from `ModelWithMetadata` and `ModelWithExternalReference` [saleor/order/models.py:109-109]().

### Key Fields and Properties

| Field Category | Key Fields | Purpose |
|---|---|---|
| Identification | `id` (UUID), `number` (sequential) | Unique identification. `number` uses `get_order_number` [saleor/order/models.py:110-111]() |
| Status Tracking | `status`, `authorize_status`, `charge_status` | Order lifecycle management [saleor/order/models.py:117-131]() |
| User Information | `user`, `user_email`, `language_code` | Customer details [saleor/order/models.py:132-141]() |
| Addresses | `billing_address`, `shipping_address` | Order delivery information [saleor/order/models.py:143-156]() |
| Pricing | `total`, `subtotal`, `shipping_price` | Money calculations using `TaxedMoneyField` [saleor/order/models.py:195-209]() |
| Discounts | `voucher`, `voucher_code` | Applied discounts [saleor/order/models.py:270-276]() |
| Fulfillment | `shipping_method`, `collection_point` | Shipping details [saleor/order/models.py:171-184]() |

### Order Status Workflow

The order status is determined by the `OrderStatus` class [saleor/order/__init__.py:9-37]().

```mermaid
stateDiagram-v2
    [*] --> DRAFT : "Order created by staff"
    DRAFT --> UNCONFIRMED : "checkout completion"
    DRAFT --> CANCELED
    UNCONFIRMED --> UNFULFILLED : "payment authorization/confirmation"
    UNCONFIRMED --> EXPIRED : "timeout"
    UNFULFILLED --> PARTIALLY_FULFILLED : "partial fulfillment"
    UNFULFILLED --> FULFILLED : "complete fulfillment"
    PARTIALLY_FULFILLED --> FULFILLED : "remaining items fulfilled"
    FULFILLED --> PARTIALLY_RETURNED : "partial return"
    FULFILLED --> RETURNED : "complete return"
    PARTIALLY_RETURNED --> RETURNED : "remaining items returned"
    UNFULFILLED --> CANCELED
    PARTIALLY_FULFILLED --> CANCELED
```

The status is updated via `update_order_status` which uses `refresh_order_status` and `determine_order_status` [saleor/order/utils.py:159-199]().

Sources: [saleor/order/models.py:109-540](), [saleor/order/__init__.py:1-42](), [saleor/order/utils.py:159-199]()

## OrderLine Model

The `OrderLine` model represents individual items within an order, tracking quantities, pricing, and fulfillment status for each product variant [saleor/order/models.py:558-558]().

### Core Functionality

Each `OrderLine` contains:

- **Product Reference**: Links to `ProductVariant` with denormalized `product_name`, `variant_name`, and `product_sku` [saleor/order/models.py:570-589]().
- **Quantity Tracking**: `quantity` (ordered) and `quantity_fulfilled` [saleor/order/models.py:590-591]().
- **Pricing Details**: Unit and total prices, tracking `unit_discount_amount` and `unit_discount_type` [saleor/order/models.py:603-640]().
- **Tax Information**: `tax_rate`, `tax_class_id`, and `tax_class_name` [saleor/order/models.py:650-664]().

```mermaid
classDiagram
    class OrderLine {
        +UUID id
        +Order order
        +ProductVariant variant
        +int quantity
        +int quantity_fulfilled
        +TaxedMoney unit_price
        +TaxedMoney total_price
        +Decimal tax_rate
        +str product_name
        +str variant_name
        +str product_sku
        +bool is_shipping_required
        +bool is_gift_card
    }
```

The model includes important computed properties like `quantity_unfulfilled` [saleor/order/models.py:734-736]() and `is_digital` [saleor/order/models.py:738-741]().

Sources: [saleor/order/models.py:558-775]()

## Fulfillment Models

### Fulfillment Model

The `Fulfillment` model tracks groups of products being shipped together [saleor/order/models.py:777-777]().

```mermaid
classDiagram
    class Fulfillment {
        +int fulfillment_order
        +Order order
        +str status
        +str tracking_number
        +datetime created_at
        +Decimal shipping_refund_amount
        +Decimal total_refund_amount
    }
```

Key features:
- **Sequential Numbering**: `fulfillment_order` provides a human-readable index within the order [saleor/order/models.py:778-778]().
- **Status Tracking**: Uses `FulfillmentStatus` (fulfilled, refunded, returned, etc.) [saleor/order/models.py:780-782]().
- **Tracking Integration**: `tracking_number` field and `is_tracking_number_url` property [saleor/order/models.py:783-783](), [saleor/order/models.py:821-825]().

### FulfillmentLine Model

Links specific `OrderLine` items to a `Fulfillment` [saleor/order/models.py:844-844](). It tracks the `quantity` fulfilled for that specific line [saleor/order/models.py:846-846]() and references the warehouse `stock` [saleor/order/models.py:847-852]().

Sources: [saleor/order/models.py:777-860](), [saleor/order/__init__.py:57-78]()

## Order Event Tracking

### OrderEvent Model

The `OrderEvent` model provides an audit trail [saleor/order/models.py:862-862](). It tracks the `type` of event (from `OrderEvents` enum), the `user` or `app` that triggered it, and arbitrary `parameters` in a JSON field [saleor/order/models.py:864-878]().

### OrderGrantedRefund Models

Handle modern refund processing:
- **OrderGrantedRefund**: Tracks the overall refund request, its `amount`, and `reason` [saleor/order/models.py:898-914]().
- **OrderGrantedRefundLine**: Links the refund to specific `OrderLine` items and their quantities [saleor/order/models.py:949-960]().

Sources: [saleor/order/models.py:862-971](), [saleor/order/__init__.py:81-150]()

## Query Managers and Business Logic

### OrderQueryset Methods

The `OrderManager` uses a specialized `OrderQueryset` [saleor/order/models.py:48-99]().

```mermaid
classDiagram
    class OrderQueryset {
        +get_by_checkout_token(token)
        +confirmed()
        +non_draft()
        +drafts()
        +ready_to_fulfill()
        +ready_to_capture()
        +ready_to_confirm()
    }
```

- `ready_to_fulfill()`: Returns orders that are fully paid but unfulfilled/partially fulfilled [saleor/order/models.py:65-77]().
- `ready_to_capture()`: Returns orders with active payments in `NOT_CHARGED` status [saleor/order/models.py:79-92]().

### Denormalization Strategy

Saleor denormalizes several fields on `Order` and `OrderLine` to ensure historical accuracy even if products or addresses are deleted/modified:
- `billing_address` and `shipping_address` are `SET_NULL` on deletion [saleor/order/models.py:143-156]().
- `OrderLine` stores `product_name`, `variant_name`, and `product_sku` as static strings [saleor/order/models.py:581-589]().
- `shipping_method_name` and `collection_point_name` are cached on the `Order` [saleor/order/models.py:185-190]().

Sources: [saleor/order/models.py:48-98](), [saleor/order/models.py:143-190](), [saleor/order/models.py:581-589]()

## Integration Points

### Payment System Integration

Order models integrate with payments via:
- `authorize_status` and `charge_status` fields [saleor/order/models.py:120-131]().
- `total_charged_amount`, `total_authorized_amount`, and `total_refunded_amount` [saleor/order/models.py:228-245]().
- Actions like `handle_fully_paid_order` update these statuses and trigger events [saleor/order/actions.py:61-71]().

### Inventory Management

Order lines coordinate with warehouse systems:
- **Allocation**: `increase_allocations` is called during order creation or line updates [saleor/order/utils.py:52-52]().
- **Deallocation**: `deallocate_stock` is called when orders are canceled or fulfilled [saleor/order/actions.py:34-35]().

Sources: [saleor/order/models.py:120-245](), [saleor/order/actions.py:61-71](), [saleor/order/utils.py:49-54]()

---

# Page: Product Models

# Product Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [conftest.py](conftest.py)
- [saleor/account/migrations/0057_user_search_document.py](saleor/account/migrations/0057_user_search_document.py)
- [saleor/account/migrations/0078_add_group_channels_conf.py](saleor/account/migrations/0078_add_group_channels_conf.py)
- [saleor/account/migrations/0088_user_user_date_joined_idx.py](saleor/account/migrations/0088_user_user_date_joined_idx.py)
- [saleor/account/search.py](saleor/account/search.py)
- [saleor/account/tests/test_search.py](saleor/account/tests/test_search.py)
- [saleor/attribute/migrations/0005_add_assignedattributevalues.py](saleor/attribute/migrations/0005_add_assignedattributevalues.py)
- [saleor/attribute/migrations/0030_assignedproductattributevalue_product.py](saleor/attribute/migrations/0030_assignedproductattributevalue_product.py)
- [saleor/attribute/migrations/0032_assignedpageattributevalue_page_add_field.py](saleor/attribute/migrations/0032_assignedpageattributevalue_page_add_field.py)
- [saleor/attribute/migrations/0033_assignedpageattributevalue_page_add_index.py](saleor/attribute/migrations/0033_assignedpageattributevalue_page_add_index.py)
- [saleor/attribute/migrations/0034_assignedpageattributevalue_page_data_migration.py](saleor/attribute/migrations/0034_assignedpageattributevalue_page_data_migration.py)
- [saleor/attribute/migrations/0035_assignedproductattributevalue_product_add_index.py](saleor/attribute/migrations/0035_assignedproductattributevalue_product_add_index.py)
- [saleor/attribute/migrations/0036_assignedproductattributevalue_product_data_migration.py](saleor/attribute/migrations/0036_assignedproductattributevalue_product_data_migration.py)
- [saleor/attribute/migrations/0055_assignedvariantattributevalue_variant.py](saleor/attribute/migrations/0055_assignedvariantattributevalue_variant.py)
- [saleor/attribute/migrations/tasks/__init__.py](saleor/attribute/migrations/tasks/__init__.py)
- [saleor/attribute/models/__init__.py](saleor/attribute/models/__init__.py)
- [saleor/attribute/models/page.py](saleor/attribute/models/page.py)
- [saleor/attribute/models/product.py](saleor/attribute/models/product.py)
- [saleor/attribute/models/product_variant.py](saleor/attribute/models/product_variant.py)
- [saleor/attribute/tests/test_utils.py](saleor/attribute/tests/test_utils.py)
- [saleor/attribute/utils.py](saleor/attribute/utils.py)
- [saleor/core/postgres.py](saleor/core/postgres.py)
- [saleor/core/search.py](saleor/core/search.py)
- [saleor/core/search_tasks.py](saleor/core/search_tasks.py)
- [saleor/core/tests/test_postgresql_search.py](saleor/core/tests/test_postgresql_search.py)
- [saleor/core/tests/test_search.py](saleor/core/tests/test_search.py)
- [saleor/core/tests/test_text.py](saleor/core/tests/test_text.py)
- [saleor/discount/migrations/0047_migrate_sales_to_promotions.py](saleor/discount/migrations/0047_migrate_sales_to_promotions.py)
- [saleor/discount/migrations/0048_remigrate_sales_to_promotions.py](saleor/discount/migrations/0048_remigrate_sales_to_promotions.py)
- [saleor/discount/migrations/0050_merge_20231004_1306.py](saleor/discount/migrations/0050_merge_20231004_1306.py)
- [saleor/discount/migrations/0055_drop_sales_from_db.py](saleor/discount/migrations/0055_drop_sales_from_db.py)
- [saleor/graphql/account/tests/queries/test_customers.py](saleor/graphql/account/tests/queries/test_customers.py)
- [saleor/graphql/account/tests/queries/test_customers_filtering.py](saleor/graphql/account/tests/queries/test_customers_filtering.py)
- [saleor/graphql/account/tests/queries/test_staff_users_filtering.py](saleor/graphql/account/tests/queries/test_staff_users_filtering.py)
- [saleor/graphql/checkout/tests/test_checkout.py](saleor/graphql/checkout/tests/test_checkout.py)
- [saleor/graphql/checkout/types.py](saleor/graphql/checkout/types.py)
- [saleor/graphql/order/tests/benchmark/test_order.py](saleor/graphql/order/tests/benchmark/test_order.py)
- [saleor/graphql/order/tests/queries/test_orders_search.py](saleor/graphql/order/tests/queries/test_orders_search.py)
- [saleor/graphql/order/types.py](saleor/graphql/order/types.py)
- [saleor/graphql/page/tests/mutations/test_page_reorder_attribute_values.py](saleor/graphql/page/tests/mutations/test_page_reorder_attribute_values.py)
- [saleor/graphql/product/resolvers.py](saleor/graphql/product/resolvers.py)
- [saleor/graphql/product/schema.py](saleor/graphql/product/schema.py)
- [saleor/graphql/product/types/products.py](saleor/graphql/product/types/products.py)
- [saleor/graphql/schema.graphql](saleor/graphql/schema.graphql)
- [saleor/graphql/shop/tests/benchmark/test_homepage.py](saleor/graphql/shop/tests/benchmark/test_homepage.py)
- [saleor/graphql/shop/types.py](saleor/graphql/shop/types.py)
- [saleor/menu/migrations/0001_initial.py](saleor/menu/migrations/0001_initial.py)
- [saleor/menu/models.py](saleor/menu/models.py)
- [saleor/order/migrations/0121_order_search_document.py](saleor/order/migrations/0121_order_search_document.py)
- [saleor/order/migrations/0129_alter_order_number.py](saleor/order/migrations/0129_alter_order_number.py)
- [saleor/order/migrations/0220_update_order_search_vector.py](saleor/order/migrations/0220_update_order_search_vector.py)
- [saleor/order/search.py](saleor/order/search.py)
- [saleor/page/models.py](saleor/page/models.py)
- [saleor/product/migrations/0131_update_ts_vector_existing_product_name.py](saleor/product/migrations/0131_update_ts_vector_existing_product_name.py)
- [saleor/product/migrations/0139_description_vector_search.py](saleor/product/migrations/0139_description_vector_search.py)
- [saleor/product/migrations/0140_auto_20210125_0905.py](saleor/product/migrations/0140_auto_20210125_0905.py)
- [saleor/product/migrations/0156_product_search_document.py](saleor/product/migrations/0156_product_search_document.py)
- [saleor/product/migrations/0203_mark_products_search_index_as_dirty.py](saleor/product/migrations/0203_mark_products_search_index_as_dirty.py)
- [saleor/product/models.py](saleor/product/models.py)
- [saleor/product/search.py](saleor/product/search.py)
- [saleor/product/tasks.py](saleor/product/tasks.py)
- [saleor/product/tests/test_category.py](saleor/product/tests/test_category.py)
- [saleor/product/tests/test_product_minimal_variant_price.py](saleor/product/tests/test_product_minimal_variant_price.py)
- [saleor/product/tests/test_product_tags.py](saleor/product/tests/test_product_tags.py)
- [saleor/product/tests/test_tasks.py](saleor/product/tests/test_tasks.py)
- [saleor/product/utils/product.py](saleor/product/utils/product.py)
- [saleor/product/utils/variant_prices.py](saleor/product/utils/variant_prices.py)
- [saleor/site/models.py](saleor/site/models.py)
- [saleor/tests/fixtures.py](saleor/tests/fixtures.py)

</details>



This document provides a detailed overview of the product-related data models in Saleor. It covers the core entities that represent products, their variants, categories, and collections, as well as how these models relate to each other. For information about order models, see [Order Models](#3.1), and for checkout models, see [Checkout Models](#3.3).

## Core Product Model Structure

Saleor's product system is built around several key models that represent different aspects of products in an e-commerce platform:

- **Product**: The central entity representing a sellable item.
- **ProductType**: Defines the characteristics and behavior of products (e.g., whether they are digital or require shipping).
- **ProductVariant**: Specific versions of a product (like different sizes or colors).
- **Category**: Hierarchical organization of products using MPTT.
- **Collection**: Curated groupings of products for promotional or editorial purposes.

### Entity Relationship Diagram

```mermaid
erDiagram
    "ProductType" ||--o{ "Product" : "defines"
    "Product" ||--o{ "ProductVariant" : "has variants"
    "Category" ||--o{ "Product" : "categorizes"
    "Product" }|--o{ "Collection" : "belongs to"
    "Product" ||--o{ "ProductMedia" : "has media"
    "ProductVariant" ||--o{ "ProductVariantChannelListing" : "has listings in"
    "Product" ||--o{ "ProductChannelListing" : "has listings in"
    "Collection" ||--o{ "CollectionChannelListing" : "has listings in"
    "Channel" ||--o{ "ProductChannelListing" : "contains"
    "Channel" ||--o{ "ProductVariantChannelListing" : "contains"
    "Channel" ||--o{ "CollectionChannelListing" : "contains"
    "ProductVariant" }|--o{ "VariantMedia" : "associated via"
    "ProductMedia" ||--o{ "VariantMedia" : "assigned to"
```

**Sources:** [saleor/product/models.py:57-850]()

## Product and ProductType

The foundation of Saleor's product system is built on the `Product` and `ProductType` models.

### ProductType

The `ProductType` model defines the behavior and characteristics for groups of products.

```mermaid
classDiagram
    class ProductType {
        +str name
        +str slug
        +str kind
        +bool is_shipping_required
        +MeasurementField weight
        +ForeignKey tax_class
        +JSONField metadata
        +JSONField private_metadata
    }
```

Key functionality:
- `kind`: Uses `ProductTypeKind` to distinguish between `NORMAL` products and `GIFT_CARD` items [saleor/product/models.py:130]().
- `is_shipping_required`: Determines if shipping calculations apply to products of this type [saleor/product/models.py:131]().
- `tax_class`: Associated tax configuration for the type [saleor/product/models.py:139-145]().
- **Deprecation Note**: The `is_digital` field was removed from the ORM model in 3.24; digital status is now handled via metadata or attributes [CHANGELOG.md:42]().

**Sources:** [saleor/product/models.py:127-173]()

### Product

The `Product` model is the central entity representing sellable items.

```mermaid
classDiagram
    class Product {
        +ForeignKey product_type
        +str name
        +str slug
        +SanitizedJSONField description
        +ForeignKey category
        +SearchVectorField search_vector
        +bool search_index_dirty
        +OneToOneField default_variant
        +objects ProductManager
    }
```

Core features:
- **Search Indexing**: Uses `search_vector` (PostgreSQL `SearchVectorField`) and `search_index_dirty` to manage full-text search indexing [saleor/product/models.py:185-186]().
- **Hierarchical Indexing**: Includes a `GinIndex` for efficient trigram-based search on name, slug, and description [saleor/product/models.py:228-233]().
- **Channel Visibility**: The `visible_to_user` method in `ProductQuerySet` filters products based on channel publication status and requestor permissions [saleor/product/models.py:276-324]().

**Sources:** [saleor/product/models.py:176-347]()

## ProductVariant and Channel Listings

`ProductVariant` represents purchasable instances of products with specific attributes.

```mermaid
classDiagram
    class ProductVariant {
        +str sku
        +str name
        +ForeignKey product
        +bool track_inventory
        +bool is_preorder
        +int quantity_limit_per_customer
        +objects ProductVariantManager
    }
    
    class ProductVariantChannelListing {
        +ForeignKey variant
        +ForeignKey channel
        +MoneyField price_amount
        +MoneyField cost_price_amount
        +Decimal discounted_price_amount
        +int preorder_quantity_threshold
    }
    
    ProductVariant ||--o{ ProductVariantChannelListing : "channel_listings"
```

Variant features:
- **Inventory Tracking**: Controlled by the `track_inventory` boolean [saleor/product/models.py:532]().
- **Preorder Support**: Includes `is_preorder`, `preorder_end_date`, and channel-specific `preorder_quantity_threshold` [saleor/product/models.py:533-535](), [saleor/product/models.py:686]().
- **Pricing**: Managed per channel via `ProductVariantChannelListing`. This includes the base `price_amount` and the `discounted_price_amount` which is updated by the promotion system [saleor/product/models.py:673-684]().

**Sources:** [saleor/product/models.py:517-649](), [saleor/product/models.py:669-710]()

## Category and Collection Organization

Saleor provides hierarchical categories and flat, curated collections.

### Category Tree Structure

Saleor uses `django-mptt` for hierarchical categories.
- **MPTT Fields**: `parent`, `lft`, `rght`, `tree_id`, and `level` are used to manage the tree structure efficiently [saleor/product/models.py:57-72]().
- **Search**: Indexed using `GinIndex` on `name`, `slug`, and `description_plaintext` [saleor/product/models.py:77-82]().

**Sources:** [saleor/product/models.py:57-88]()

### Collection Management

Collections allow manual product sorting and channel-specific publication.
- **Manual Sorting**: The `CollectionProduct` model acts as a through table with a `sort_order` field [saleor/product/models.py:829-832]().
- **Publication**: `CollectionChannelListing` defines when a collection is `is_published` in a specific channel [saleor/product/models.py:842-850]().

**Sources:** [saleor/product/models.py:799-850]()

## Multi-Channel Architecture

Saleor's multi-channel design decouples product definitions from their commercial availability.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Price["Variant Price in Web Store"]
        Visibility["Is Product Published?"]
    end
    
    subgraph "Code Entity Space"
        PVCL["ProductVariantChannelListing"]
        PCL["ProductChannelListing"]
        CH["Channel"]
    end
    
    Price -- maps to --> PVCL
    Visibility -- maps to --> PCL
    PVCL -- linked to --> CH
    PCL -- linked to --> CH
```

**Key Channel Models**:
- **`ProductChannelListing`**: Manages `is_published`, `publication_date`, and `available_for_purchase_at` for a product in a channel [saleor/product/models.py:417-431]().
- **`ProductVariantChannelListing`**: Stores `price_amount` and `currency` for variants [saleor/product/models.py:673-677]().

**Sources:** [saleor/product/models.py:412-474](), [saleor/product/models.py:669-710]()

## Digital Products and Media

### Product Media
The `ProductMedia` model handles images and videos.
- **Types**: Supports `IMAGE` and `VIDEO` via `ProductMediaTypes` [saleor/product/models.py:726]().
- **External Media**: Supports OEmbed data for external video URLs [saleor/product/models.py:732-733]().
- **Variant Assignment**: `VariantMedia` links specific media items to variants [saleor/product/models.py:781-784]().

**Sources:** [saleor/product/models.py:713-778]()

### Digital Content (Legacy)
As of Saleor 3.24, the legacy `DIGITAL_LINKS` and associated tables (`product_digitalcontent`) have been dropped. Digital products are now handled via attributes or metadata, and shipping is controlled by the `is_shipping_required` flag on the `ProductType` [CHANGELOG.md:23, 41-42]().

## Search Indexing

Saleor implements a background indexing strategy to keep search data fresh without blocking transactions.

```mermaid
sequenceDiagram
    participant Mutation as "ProductUpdate Mutation"
    participant DB as "PostgreSQL"
    participant Task as "update_products_search_vector_task"

    Mutation->>DB: Set search_index_dirty = True
    Mutation->>Task: Trigger async task (Celery)
    Task->>DB: Fetch dirty products
    Task->>DB: Update search_vector with Name + SKU + Attributes
    Task->>DB: Set search_index_dirty = False
```

- **Dirty Flag**: Mutations that change searchable data set `search_index_dirty=True` [saleor/product/models.py:186]().
- **Search Vector**: The `search_vector` field aggregates data from multiple related entities for fast querying [saleor/product/models.py:185]().

**Sources:** [saleor/product/models.py:184-187](), [saleor/product/models.py:228-244]()

---

# Page: Checkout Models

# Checkout Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py](saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py)
- [saleor/checkout/__init__.py](saleor/checkout/__init__.py)
- [saleor/checkout/base_calculations.py](saleor/checkout/base_calculations.py)
- [saleor/checkout/delivery_context.py](saleor/checkout/delivery_context.py)
- [saleor/checkout/migrations/0092_alter_checkoutdelivery_checkout.py](saleor/checkout/migrations/0092_alter_checkoutdelivery_checkout.py)
- [saleor/checkout/models.py](saleor/checkout/models.py)
- [saleor/checkout/tests/fixtures/__init__.py](saleor/checkout/tests/fixtures/__init__.py)
- [saleor/checkout/tests/fixtures/benchmark.py](saleor/checkout/tests/fixtures/benchmark.py)
- [saleor/checkout/tests/fixtures/checkout.py](saleor/checkout/tests/fixtures/checkout.py)
- [saleor/checkout/tests/fixtures/checkout_info.py](saleor/checkout/tests/fixtures/checkout_info.py)
- [saleor/checkout/tests/fixtures/checkout_line.py](saleor/checkout/tests/fixtures/checkout_line.py)
- [saleor/checkout/tests/fixtures/checkout_line_info.py](saleor/checkout/tests/fixtures/checkout_line_info.py)
- [saleor/checkout/tests/fixtures/checkout_with_discount.py](saleor/checkout/tests/fixtures/checkout_with_discount.py)
- [saleor/checkout/tests/fixtures/checkout_with_payment.py](saleor/checkout/tests/fixtures/checkout_with_payment.py)
- [saleor/checkout/tests/fixtures/checkout_with_prices.py](saleor/checkout/tests/fixtures/checkout_with_prices.py)
- [saleor/checkout/tests/test_base_calculations.py](saleor/checkout/tests/test_base_calculations.py)
- [saleor/checkout/tests/test_delivery_context.py](saleor/checkout/tests/test_delivery_context.py)
- [saleor/checkout/utils.py](saleor/checkout/utils.py)
- [saleor/core/management/commands/populatedb.py](saleor/core/management/commands/populatedb.py)
- [saleor/core/tests/test_core.py](saleor/core/tests/test_core.py)
- [saleor/core/utils/__init__.py](saleor/core/utils/__init__.py)
- [saleor/core/utils/random_data.py](saleor/core/utils/random_data.py)
- [saleor/graphql/checkout/tests/test_checkouts_query.py](saleor/graphql/checkout/tests/test_checkouts_query.py)
- [saleor/graphql/product/enums.py](saleor/graphql/product/enums.py)
- [saleor/graphql/product/tests/queries/test_product_types_query.py](saleor/graphql/product/tests/queries/test_product_types_query.py)
- [saleor/graphql/product/tests/test_product_pagination.py](saleor/graphql/product/tests/test_product_pagination.py)
- [saleor/graphql/shipping/mutations/delivery_options_calculate.py](saleor/graphql/shipping/mutations/delivery_options_calculate.py)
- [saleor/graphql/shipping/tests/mutations/test_delivery_options_calculate.py](saleor/graphql/shipping/tests/mutations/test_delivery_options_calculate.py)
- [saleor/order/actions.py](saleor/order/actions.py)
- [saleor/order/models.py](saleor/order/models.py)
- [saleor/order/tests/test_order.py](saleor/order/tests/test_order.py)
- [saleor/order/tests/test_order_actions.py](saleor/order/tests/test_order_actions.py)
- [saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py](saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py)
- [saleor/order/tests/test_order_actions_refund_products.py](saleor/order/tests/test_order_actions_refund_products.py)
- [saleor/order/tests/test_order_utils.py](saleor/order/tests/test_order_utils.py)
- [saleor/order/utils.py](saleor/order/utils.py)
- [saleor/product/migrations/0206_drop_digitalcontent_tables.py](saleor/product/migrations/0206_drop_digitalcontent_tables.py)
- [saleor/shipping/error_codes.py](saleor/shipping/error_codes.py)
- [saleor/static/populatedb_data.json](saleor/static/populatedb_data.json)

</details>



## Purpose

This page documents the core data models that power Saleor's checkout system, focusing on the Django model definitions, their relationships, and the business logic they implement. The checkout models serve as the intermediate state between a shopping cart and a completed order, managing customer information, price expiration, delivery context, and payment authorization.

## Overview

The checkout system in Saleor provides a structured way to collect customer information, calculate totals, process payments, and prepare orders before final completion. The models handle the temporary state during the purchase process, including customer addresses, selected shipping methods, applied discounts, and payment authorization status.

## Checkout Status Definitions

The checkout system uses several status enumerations to track different aspects of the checkout state. These are defined in `saleor/checkout/__init__.py`.

### Address Types

The `AddressType` class defines the types of addresses that can be associated with a checkout:

| Value | Description |
|-------|-------------|
| `BILLING` | Customer's billing address for payment processing |
| `SHIPPING` | Customer's shipping address for order delivery |

Sources: [saleor/checkout/__init__.py:6-14]()

### Charge Status

The `CheckoutChargeStatus` enum tracks the current charge status of funds against the checkout total:

```mermaid
graph TD
    NONE["CheckoutChargeStatus.NONE<br/>No funds charged"]
    PARTIAL["CheckoutChargeStatus.PARTIAL<br/>Partially charged"]
    FULL["CheckoutChargeStatus.FULL<br/>Fully charged"]
    OVERCHARGED["CheckoutChargeStatus.OVERCHARGED<br/>Excess charges"]
    
    NONE --> PARTIAL
    PARTIAL --> FULL
    FULL --> OVERCHARGED
    PARTIAL --> OVERCHARGED
```

**Checkout Charge Status Flow**

| Status | Description | Condition |
|--------|-------------|-----------|
| `NONE` | No funds charged | Sum of charged amounts = 0 |
| `PARTIAL` | Partially charged | 0 < Sum of charged amounts < checkout.total |
| `FULL` | Fully charged | Sum of charged amounts = checkout.total |
| `OVERCHARGED` | Excess charges | Sum of charged amounts > checkout.total |

Sources: [saleor/checkout/__init__.py:16-44]()

### Authorization Status

The `CheckoutAuthorizeStatus` enum tracks fund authorization (including both authorized and charged amounts):

```mermaid
graph TD
    NONE["CheckoutAuthorizeStatus.NONE<br/>No authorization"]
    PARTIAL["CheckoutAuthorizeStatus.PARTIAL<br/>Partial authorization"]
    FULL["CheckoutAuthorizeStatus.FULL<br/>Full authorization"]
    
    NONE --> PARTIAL
    PARTIAL --> FULL
```

**Checkout Authorization Status Flow**

| Status | Description | Condition |
|--------|-------------|-----------|
| `NONE` | No authorization | Sum of (authorized + charged) amounts = 0 |
| `PARTIAL` | Partial authorization | 0 < Sum of (authorized + charged) amounts < checkout.total |
| `FULL` | Full authorization | Sum of (authorized + charged) amounts ≥ checkout.total |

Sources: [saleor/checkout/__init__.py:46-70]()

## Checkout Model Structure

The core models are `Checkout` and `CheckoutLine`, which maintain the pre-purchase state.

```mermaid
erDiagram
    Checkout {
        UUID token PK
        datetime created_at
        datetime last_change
        datetime price_expiration
        datetime discount_expiration
        string email
        string currency
        string country
        decimal total_net_amount
        decimal total_gross_amount
        decimal base_total_amount
        decimal discount_amount
        string discount_name
        string voucher_code
        boolean tax_exemption
    }
    
    CheckoutLine {
        UUID id PK
        integer quantity
        datetime created_at
        datetime updated_at
        decimal price_override
    }
    
    CheckoutDelivery {
        UUID id PK
        string external_shipping_method_id
        integer built_in_shipping_method_id
        string name
        decimal price_amount
        boolean is_valid
    }
    
    Checkout ||--o{ CheckoutLine : "contains"
    Checkout ||--o{ CheckoutDelivery : "caches methods"
    Checkout }o--|| Channel : "belongs_to"
    Checkout }o--|| User : "associated_with"
    CheckoutLine }o--|| ProductVariant : "references"
```

### Checkout Model
The `Checkout` model [saleor/checkout/models.py:110-310]() stores the primary metadata for a session. Key fields include:
- `token`: The primary key and unique identifier used in the API [saleor/checkout/models.py:133]().
- `price_expiration` & `discount_expiration`: Used to trigger recalculations of taxes and promotions [saleor/checkout/models.py:218-220]().
- `completing_started_at`: A timestamp used to lock the checkout during the order creation process to prevent race conditions [saleor/checkout/models.py:115]().

### CheckoutLine Model
The `CheckoutLine` model [saleor/checkout/models.py:326-384]() represents specific items.
- `quantity`: Validated to be at least 0 [saleor/checkout/models.py:338]().
- `price_override`: Allows setting a custom price for a specific line, bypassing standard catalog pricing [saleor/checkout/models.py:341]().

### CheckoutDelivery Model
This model caches available shipping methods for a checkout to improve performance and provide a stable context for delivery selection [saleor/checkout/models.py:38-108]().

Sources: [saleor/checkout/models.py:38-384]()

## Business Logic and Price Expiration

Saleor implements a "lazy" recalculation strategy for checkout prices to ensure performance while maintaining accuracy.

### Price Invalidation
Prices are marked as expired using `invalidate_checkout_prices` [saleor/checkout/utils.py:106-122](). This sets `price_expiration` and `discount_expiration` to the current time. Recalculation is then triggered by the checkout fetch logic or during the completion process.

### Delivery Context
The `is_shipping_required` utility determines if a checkout requires a shipping method based on whether any `CheckoutLine` contains a variant that requires shipping [saleor/checkout/delivery_context.py:12-21]().

```mermaid
graph TD
    subgraph "Logic: saleor/checkout/utils.py"
        InvCheck["invalidate_checkout()"]
        RecalcDisc["recalculate_checkout_discounts()"]
        InvPrices["invalidate_checkout_prices()"]
    end

    InvCheck --> RecalcDisc
    InvCheck --> InvPrices
    InvPrices --> CheckoutDB["Update Checkout.price_expiration"]
```

Sources: [saleor/checkout/utils.py:76-122](), [saleor/checkout/delivery_context.py:12-21]()

## Natural Language to Code Entity Mapping

| Concept | Code Entity | File Location |
|---------|-------------|---------------|
| Checkout Session | `Checkout` (Model) | [saleor/checkout/models.py:110]() |
| Cart Item | `CheckoutLine` (Model) | [saleor/checkout/models.py:326]() |
| Shipping Options Cache | `CheckoutDelivery` (Model) | [saleor/checkout/models.py:38]() |
| Price Reset | `invalidate_checkout` (Function) | [saleor/checkout/utils.py:76]() |
| Address Type | `AddressType` (Enum) | [saleor/checkout/__init__.py:6]() |
| Payment Status | `CheckoutChargeStatus` (Enum) | [saleor/checkout/__init__.py:16]() |

## Model Lifecycle and Order Conversion

The transition from `Checkout` to `Order` involves several critical steps:
1. **Validation**: Checking stock availability and address validity.
2. **Locking**: Setting `completing_started_at` to prevent concurrent modifications [saleor/checkout/models.py:115]().
3. **Conversion**: Creating `Order` and `OrderLine` instances.
4. **Cleanup**: Deleting the `Checkout` and its `CheckoutLines` upon successful order creation [saleor/checkout/utils.py:148-162]().

```mermaid
sequenceDiagram
    participant API as GraphQL API
    participant Utils as saleor/checkout/utils.py
    participant Model as saleor/checkout/models.py
    participant DB as PostgreSQL

    API->>Utils: add_variants_to_checkout()
    Utils->>DB: Lock Checkout (select_for_update)
    Utils->>Model: Create/Update CheckoutLine
    Utils->>Utils: invalidate_checkout()
    Utils->>DB: Save Checkout (price_expiration = now)
    DB-->>API: Updated Checkout Object
```

Sources: [saleor/checkout/utils.py:179-207](), [saleor/checkout/models.py:115-133]()

---

# Page: Discount and Promotion Models

# Discount and Promotion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/attribute/__init__.py](saleor/attribute/__init__.py)
- [saleor/attribute/models/base.py](saleor/attribute/models/base.py)
- [saleor/core/db/connection.py](saleor/core/db/connection.py)
- [saleor/core/db/tests/__init__.py](saleor/core/db/tests/__init__.py)
- [saleor/core/db/tests/test_connection.py](saleor/core/db/tests/test_connection.py)
- [saleor/csv/utils/product_headers.py](saleor/csv/utils/product_headers.py)
- [saleor/discount/models.py](saleor/discount/models.py)
- [saleor/discount/tasks.py](saleor/discount/tasks.py)
- [saleor/discount/tests/test_tasks.py](saleor/discount/tests/test_tasks.py)
- [saleor/discount/tests/test_utils/test_create_or_update_discount_objects_from_promotion_for_checkout.py](saleor/discount/tests/test_utils/test_create_or_update_discount_objects_from_promotion_for_checkout.py)
- [saleor/discount/tests/test_utils/test_fetch_promotion_rules_for_checkout.py](saleor/discount/tests/test_utils/test_fetch_promotion_rules_for_checkout.py)
- [saleor/discount/tests/test_utils/test_fetch_promotion_rules_for_order.py](saleor/discount/tests/test_utils/test_fetch_promotion_rules_for_order.py)
- [saleor/discount/tests/test_utils/test_update_rule_variant_relation.py](saleor/discount/tests/test_utils/test_update_rule_variant_relation.py)
- [saleor/discount/utils/order.py](saleor/discount/utils/order.py)
- [saleor/discount/utils/promotion.py](saleor/discount/utils/promotion.py)
- [saleor/discount/utils/voucher.py](saleor/discount/utils/voucher.py)
- [saleor/giftcard/tasks.py](saleor/giftcard/tasks.py)
- [saleor/graphql/attribute/descriptions.py](saleor/graphql/attribute/descriptions.py)
- [saleor/graphql/discount/mutations/utils.py](saleor/graphql/discount/mutations/utils.py)
- [saleor/graphql/discount/tests/test_utils.py](saleor/graphql/discount/tests/test_utils.py)
- [saleor/graphql/discount/utils.py](saleor/graphql/discount/utils.py)
- [saleor/graphql/menu/types.py](saleor/graphql/menu/types.py)
- [saleor/graphql/page/resolvers.py](saleor/graphql/page/resolvers.py)
- [saleor/graphql/page/types.py](saleor/graphql/page/types.py)
- [saleor/graphql/shipping/types.py](saleor/graphql/shipping/types.py)
- [saleor/graphql/translations/schema.py](saleor/graphql/translations/schema.py)
- [saleor/graphql/translations/tests/test_translations.py](saleor/graphql/translations/tests/test_translations.py)
- [saleor/graphql/translations/types.py](saleor/graphql/translations/types.py)
- [saleor/order/tests/test_fetch_order_prices.py](saleor/order/tests/test_fetch_order_prices.py)
- [saleor/product/tests/test_fetch_variants_for_promotion_rules.py](saleor/product/tests/test_fetch_variants_for_promotion_rules.py)
- [saleor/product/utils/variants.py](saleor/product/utils/variants.py)
- [saleor/shipping/models.py](saleor/shipping/models.py)
- [saleor/shipping/utils.py](saleor/shipping/utils.py)
- [saleor/warehouse/reservations.py](saleor/warehouse/reservations.py)
- [saleor/warehouse/tests/test_stock_reservations_management.py](saleor/warehouse/tests/test_stock_reservations_management.py)

</details>



This page details the data models and architecture for Saleor's discount and promotion system, covering **Vouchers** (code-based), **Promotions** (automatic), and **Shipping Methods** (channel-aware delivery pricing).

## Core Architecture Overview

Saleor's discount system is split between two primary concepts: **Vouchers** (requires a code) and **Promotions** (applied automatically based on rules). Both utilize channel-specific listings to manage pricing and availability across different markets.

### Code Entity Relationship
The following diagram maps natural language concepts to the specific Django models used in the codebase.

```mermaid
graph TB
    subgraph "Discount Core Models"
        Voucher["Voucher<br/>saleor.discount.models.Voucher"]
        Promotion["Promotion<br/>saleor.discount.models.Promotion"]
        PromotionRule["PromotionRule<br/>saleor.discount.models.PromotionRule"]
    end
    
    subgraph "Code Management"
        VoucherCode["VoucherCode<br/>saleor.discount.models.VoucherCode"]
        VoucherCustomer["VoucherCustomer<br/>saleor.discount.models.VoucherCustomer"]
    end
    
    subgraph "Channel Integration"
        VoucherChannelListing["VoucherChannelListing<br/>saleor.discount.models.VoucherChannelListing"]
        Channel["Channel<br/>saleor.channel.models.Channel"]
    end
    
    subgraph "Applied Discounts"
        BaseDiscount["BaseDiscount<br/>saleor.discount.models.BaseDiscount"]
        OrderDiscount["OrderDiscount<br/>saleor.discount.models.OrderDiscount"]
        CheckoutDiscount["CheckoutDiscount<br/>saleor.discount.models.CheckoutDiscount"]
    end
    
    subgraph "Translation Support"
        VoucherTranslation["VoucherTranslation<br/>saleor.discount.models.VoucherTranslation"]
        PromotionTranslation["PromotionTranslation<br/>saleor.discount.models.PromotionTranslation"]
    end
    
    Voucher --> VoucherCode
    Voucher --> VoucherChannelListing
    VoucherCode --> VoucherCustomer
    VoucherChannelListing --> Channel
    
    Promotion --> PromotionRule
    PromotionRule --> Channel
    
    BaseDiscount --> OrderDiscount
    BaseDiscount --> CheckoutDiscount
    
    Voucher --> VoucherTranslation
    Promotion --> PromotionTranslation
    
    BaseDiscount -.-> Voucher
    BaseDiscount -.-> PromotionRule
```
Sources: [saleor/discount/models.py:99-649](), [saleor/channel/models.py:1-50]()

## Voucher System

The `Voucher` model handles discounts that customers trigger by entering a specific code at checkout.

### Voucher Data Model
The `Voucher` class defines the logic and scope of the discount, such as whether it applies to the whole order or specific products.

| Field | Type | Description |
| :--- | :--- | :--- |
| `type` | `VoucherType` | Scope: `ENTIRE_ORDER`, `SHIPPING`, `SPECIFIC_PRODUCT`, etc. [saleor/discount/models.py:100-102]() |
| `discount_value_type` | `DiscountValueType` | Either `FIXED` or `PERCENTAGE`. [saleor/discount/models.py:115-119]() |
| `usage_limit` | `int` | Maximum number of times the voucher can be used. [saleor/discount/models.py:104]() |
| `apply_once_per_order` | `bool` | If true, discount applies only to the cheapest eligible item. [saleor/discount/models.py:109]() |
| `min_checkout_items_quantity` | `int` | Minimum number of items required to trigger the voucher. [saleor/discount/models.py:123]() |

### Voucher Code Management
Vouchers support multiple codes via the `VoucherCode` model. Usage is tracked per code to enforce limits.

- `VoucherCode`: Stores the actual string (e.g., "SUMMER20") and tracks `used` count. [saleor/discount/models.py:267-282]()
- `VoucherCustomer`: Tracks which specific customers have used a voucher to enforce `apply_once_per_customer`. [saleor/discount/models.py:301-315]()
- `VoucherQueryset.active()`: Filters vouchers based on current date and usage limits. [saleor/discount/models.py:53-68]()

Sources: [saleor/discount/models.py:52-129](), [saleor/discount/models.py:267-315]()

## Promotion System

Promotions replace the legacy `Sale` model, offering a more flexible, predicate-based engine for automatic discounts.

### Predicate-Based Rules
The `PromotionRule` model uses JSON-based predicates to define eligibility.

```mermaid
graph LR
    subgraph "Rule Logic"
        PromotionRule["PromotionRule<br/>saleor.discount.models.PromotionRule"]
        CPredicate["catalogue_predicate<br/>JSONField"]
        OPredicate["order_predicate<br/>JSONField"]
    end
    
    subgraph "Rewards"
        RType["reward_type<br/>SUBTOTAL_DISCOUNT<br/>GIFT"]
        RValue["reward_value<br/>Decimal"]
    end
    
    PromotionRule --> CPredicate
    PromotionRule --> OPredicate
    PromotionRule --> RType
    PromotionRule --> RValue
```
Sources: [saleor/discount/models.py:378-438]()

- `catalogue_predicate`: Defines which products/variants/categories qualify for the discount. [saleor/discount/models.py:393]()
- `order_predicate`: Defines order-level conditions (e.g., subtotal > $100). [saleor/discount/models.py:397]()
- `PromotionRule.variants`: A ManyToMany relation populated by background tasks to optimize database lookups for product-specific rules. [saleor/discount/models.py:408]()

## Shipping Models

Shipping discounts and pricing are managed through `ShippingZone` and `ShippingMethod`.

### Shipping Method Applicability
The system determines available shipping methods based on weight, price, and country.

```mermaid
graph TD
    SMQueryset["ShippingMethodQueryset<br/>saleor.shipping.models.ShippingMethodQueryset"]
    
    SMQueryset --> Applicable["applicable_shipping_methods()"]
    Applicable --> WeightCheck["_applicable_weight_based_methods()"]
    Applicable --> PriceCheck["_applicable_price_based_methods()"]
    
    WeightCheck -.-> WeightMatch["min_weight <= total <= max_weight"]
    PriceCheck -.-> PriceMatch["min_price <= total <= max_price"]
```
Sources: [saleor/shipping/models.py:33-72](), [saleor/shipping/models.py:140-168]()

### Key Shipping Entities
- `ShippingZone`: A collection of countries sharing the same shipping methods. [saleor/shipping/models.py:87-93]()
- `ShippingMethod`: Defines the delivery service (e.g., "Express"). Can be `PRICE_BASED` or `WEIGHT_BASED`. [saleor/shipping/models.py:210-235]()
- `ShippingMethodChannelListing`: Stores the actual price and currency for a method in a specific channel. [saleor/shipping/models.py:287-310]()
- `ShippingMethodPostalCodeRule`: Allows including or excluding specific postal code ranges. [saleor/shipping/models.py:339-355]()

Sources: [saleor/shipping/models.py:87-355]()

## Discount Application and Tracking

When a discount is applied, Saleor creates persistent records to track exactly what was discounted and why.

### Applied Discount Models
- `CheckoutDiscount` / `OrderDiscount`: Applied to the entire entity (e.g., a 10% off voucher). [saleor/discount/models.py:571-589](), [saleor/discount/models.py:518-536]()
- `CheckoutLineDiscount` / `OrderLineDiscount`: Applied to specific items. [saleor/discount/models.py:591-621](), [saleor/discount/models.py:538-569]()

### Unique Type Enforcement
To prevent conflicting discounts, line-level models use a `unique_type` field.
- `unique_type`: Ensures that a single line item cannot have multiple discounts of the same `DiscountType` (e.g., two different promotions). [saleor/discount/models.py:548-555](), [saleor/discount/models.py:600-607]()

Sources: [saleor/discount/models.py:469-621]()

## Translation Integration

Discount and Shipping models support multi-language content via the `Translation` model pattern.

| Translatable Content | File Reference |
| :--- | :--- |
| `VoucherTranslation` | [saleor/discount/models.py:284-299]() |
| `PromotionTranslation` | [saleor/discount/models.py:361-376]() |
| `PromotionRuleTranslation` | [saleor/discount/models.py:452-467]() |
| `ShippingMethodTranslation` | [saleor/shipping/models.py:270-285]() |

GraphQL resolvers like `resolve_promotion_rules` and `resolve_vouchers` in `saleor/graphql/translations/schema.py` enable fetching these translations for the storefront. [saleor/graphql/translations/schema.py:115-144]()

Sources: [saleor/discount/models.py:284-467](), [saleor/shipping/models.py:270-285](), [saleor/graphql/translations/schema.py:32-45]()

---

# Page: Warehouse and Inventory Models

# Warehouse and Inventory Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/graphql/order/tests/mutations/test_order_bulk_cancel.py](saleor/graphql/order/tests/mutations/test_order_bulk_cancel.py)
- [saleor/graphql/product/bulk_mutations/product_variant_stocks_create.py](saleor/graphql/product/bulk_mutations/product_variant_stocks_create.py)
- [saleor/graphql/product/bulk_mutations/product_variant_stocks_delete.py](saleor/graphql/product/bulk_mutations/product_variant_stocks_delete.py)
- [saleor/graphql/product/bulk_mutations/product_variant_stocks_update.py](saleor/graphql/product/bulk_mutations/product_variant_stocks_update.py)
- [saleor/graphql/product/tests/mutations/test_product_variant_stocks_update.py](saleor/graphql/product/tests/mutations/test_product_variant_stocks_update.py)
- [saleor/graphql/product/tests/test_variant_availability.py](saleor/graphql/product/tests/test_variant_availability.py)
- [saleor/graphql/warehouse/dataloaders.py](saleor/graphql/warehouse/dataloaders.py)
- [saleor/graphql/warehouse/mutations/warehouse_delete.py](saleor/graphql/warehouse/mutations/warehouse_delete.py)
- [saleor/graphql/warehouse/schema.py](saleor/graphql/warehouse/schema.py)
- [saleor/graphql/warehouse/tests/mutations/test_warehouse_delete.py](saleor/graphql/warehouse/tests/mutations/test_warehouse_delete.py)
- [saleor/graphql/warehouse/types.py](saleor/graphql/warehouse/types.py)
- [saleor/product/migrations/0112_auto_20200129_0050.py](saleor/product/migrations/0112_auto_20200129_0050.py)
- [saleor/product/migrations/0114_auto_20200129_0815.py](saleor/product/migrations/0114_auto_20200129_0815.py)
- [saleor/warehouse/availability.py](saleor/warehouse/availability.py)
- [saleor/warehouse/management.py](saleor/warehouse/management.py)
- [saleor/warehouse/migrations/0001_initial.py](saleor/warehouse/migrations/0001_initial.py)
- [saleor/warehouse/migrations/0003_warehouse_slug.py](saleor/warehouse/migrations/0003_warehouse_slug.py)
- [saleor/warehouse/models.py](saleor/warehouse/models.py)
- [saleor/warehouse/tests/__init__.py](saleor/warehouse/tests/__init__.py)
- [saleor/warehouse/tests/test_stock.py](saleor/warehouse/tests/test_stock.py)
- [saleor/warehouse/tests/test_stock_availability.py](saleor/warehouse/tests/test_stock_availability.py)
- [saleor/warehouse/tests/test_stock_management.py](saleor/warehouse/tests/test_stock_management.py)

</details>



Saleor's inventory management system is built to handle multi-warehouse setups, track stock across different channels, and manage complex allocation and reservation logic. It decouples the physical location of goods (Warehouses) from their availability to customers (Stock and Channels).

## Core Data Models

The inventory system revolves around four primary entities: `Warehouse`, `Stock`, `Allocation`, and `Reservation`.

### Warehouse
Represents a physical location where products are stored. Warehouses are linked to `ShippingZone` and `Channel` models to determine which customers can receive items from which locations [saleor/warehouse/models.py:186-218]().

Key attributes:
*   `click_and_collect_option`: Defines if a warehouse supports local pickup (`LOCAL_STOCK`), can receive items from other warehouses for pickup (`ALL_WAREHOUSES`), or is disabled for pickup [saleor/warehouse/models.py:202-205]().
*   `is_private`: Determines if stock levels are visible to the public API [saleor/warehouse/models.py:206-208]().

### Stock
A join model between `ProductVariant` and `Warehouse`. It tracks the physical quantity of a specific variant in a specific warehouse [saleor/warehouse/models.py:321-344]().
*   `quantity`: The total physical count in the warehouse [saleor/warehouse/models.py:330]().
*   `quantity_allocated`: The amount of stock committed to existing orders but not yet fulfilled [saleor/warehouse/models.py:331]().

### Allocation
Links an `OrderLine` to a specific `Stock` record. It represents a commitment of inventory to a specific order [saleor/warehouse/models.py:365-377]().

### Reservation
Temporary stock holds created during the checkout process to prevent overselling while a customer is completing their purchase [saleor/warehouse/models.py:393-404]().

### Model Relationship Diagram

```mermaid
classDiagram
    class Warehouse {
        +UUID id
        +String name
        +String slug
        +Address address
        +WarehouseClickAndCollectOption click_and_collect_option
    }
    class Stock {
        +int quantity
        +int quantity_allocated
        +ProductVariant product_variant
        +Warehouse warehouse
    }
    class Allocation {
        +int quantity_allocated
        +OrderLine order_line
        +Stock stock
    }
    class Reservation {
        +int quantity_reserved
        +CheckoutLine checkout_line
        +Stock stock
        +DateTime reserved_until
    }
    class Channel {
        +String slug
        +AllocationStrategy allocation_strategy
    }

    Warehouse "1" -- "*" Stock : contains
    Stock "1" -- "*" Allocation : tracks
    Stock "1" -- "*" Reservation : holds
    Channel "*" -- "*" Warehouse : linked via ChannelWarehouse
    Warehouse "*" -- "*" ShippingZone : supports
```
**Sources:** [saleor/warehouse/models.py:186-404](), [saleor/warehouse/management.py:33-41]()

## Stock Availability and Calculation

Saleor calculates availability by considering physical stock, allocations, and active reservations.

### The Availability Equation
The `available_quantity` for a variant is generally calculated as:
`Total Physical Quantity - Allocated Quantity - Reserved Quantity` [saleor/warehouse/availability.py:43-60]().

### Context-Aware Availability
Availability is not global; it depends on the context of the request:
1.  **Channel:** The warehouse must be assigned to the specific channel [saleor/warehouse/models.py:44-52]().
2.  **Country:** For shipping, the warehouse must belong to a `ShippingZone` that covers the customer's country [saleor/warehouse/models.py:87-114]().
3.  **Click and Collect:** If the delivery method is local pickup, Saleor filters for warehouses supporting the `WarehouseClickAndCollectOption` [saleor/warehouse/models.py:116-163]().

### Data Flow: Availability Resolution

```mermaid
sequenceDiagram
    participant API as GraphQL Resolver
    participant DL as AvailableQuantityByProductVariantIdCountryCodeAndChannelSlugLoader
    participant M as Stock Model/QuerySet
    participant DB as Database

    API->>DL: load(variant_id, country, channel)
    DL->>M: annotate_available_quantity()
    M->>DB: Query stocks for Channel + (ShippingZone OR C&C)
    DB-->>M: Stock records with allocations
    M->>DL: Raw stock data
    DL->>DL: Subtract active Reservations
    DL->>DL: Apply Site Settings (limit_quantity_per_checkout)
    DL-->>API: available_quantity (int)
```
**Sources:** [saleor/graphql/warehouse/dataloaders.py:50-160](), [saleor/warehouse/availability.py:43-60]()

## Inventory Management Operations

### Allocation Strategies
When an order is placed, Saleor must decide which warehouse to allocate stock from. This is governed by the `AllocationStrategy` defined on the `Channel` [saleor/warehouse/management.py:170-176]():
*   **PRIORITIZE_SORTING_ORDER:** Allocates from warehouses based on the `sort_order` defined in the `ChannelWarehouse` relationship [saleor/warehouse/management.py:228-232]().
*   **PRIORITIZE_HIGH_STOCK:** Allocates from the warehouse with the highest available quantity first [saleor/warehouse/management.py:234-238]().

### Key Functions
*   `allocate_stocks`: Creates `Allocation` records and updates `Stock.quantity_allocated` using `select_for_update` to prevent race conditions [saleor/warehouse/management.py:91-205]().
*   `deallocate_stock`: Reverses an allocation, typically when an order is cancelled [saleor/warehouse/management.py:279-301]().
*   `decrease_stock`: Permanently reduces physical `quantity` and `quantity_allocated` when a fulfillment is shipped [saleor/warehouse/management.py:373-407]().

### Allocation Logic Flow

```mermaid
flowchart TD
    Start["allocate_stocks()"] --> GetLines["Filter lines with track_inventory=True"]
    GetLines --> LockStocks["Lock Stock records (select_for_update)"]
    LockStocks --> MapReservations["_prepare_stock_to_reserved_quantity_map()"]
    MapReservations --> SortWarehouses["sort_stocks() based on Channel Strategy"]
    SortWarehouses --> LoopLines["Iterate OrderLines"]
    LoopLines --> CheckStock{"Available Stock > Required?"}
    CheckStock -- No --> Error["Raise InsufficientStock"]
    CheckStock -- Yes --> CreateAlloc["Create Allocation records"]
    CreateAlloc --> UpdateStock["Update Stock.quantity_allocated"]
    UpdateStock --> End["Trigger Stock Webhooks"]
```
**Sources:** [saleor/warehouse/management.py:91-205](), [saleor/warehouse/lock_objects.py:28-32]()

## GraphQL Integration

The Warehouse API provides administrative control and public visibility (for Click and Collect).

### Key Types
*   `Warehouse`: Exposes physical location, metadata, and assigned shipping zones [saleor/graphql/warehouse/types.py:80-123]().
*   `Stock`: Exposes quantities (protected by `MANAGE_PRODUCTS` or `MANAGE_ORDERS` permissions) [saleor/graphql/warehouse/types.py:180-210]().

### Mutations
*   `WarehouseCreate` / `WarehouseUpdate`: Manage warehouse configurations [saleor/graphql/warehouse/mutations/warehouse_create.py](), [saleor/graphql/warehouse/mutations/warehouse_update.py]().
*   `StockBulkUpdate`: High-performance bulk stock adjustment [saleor/graphql/warehouse/bulk_mutations/stock_bulk_update.py]().

**Sources:** [saleor/graphql/warehouse/schema.py:34-119](), [saleor/graphql/warehouse/types.py:80-210]()

---

# Page: Tax and Permission Models

# Tax and Permission Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/account/migrations/0040_auto_20200415_0443.py](saleor/account/migrations/0040_auto_20200415_0443.py)
- [saleor/account/migrations/0041_permissions_to_groups.py](saleor/account/migrations/0041_permissions_to_groups.py)
- [saleor/account/migrations/0045_auto_20200427_0425.py](saleor/account/migrations/0045_auto_20200427_0425.py)
- [saleor/account/migrations/0055_alter_user_options.py](saleor/account/migrations/0055_alter_user_options.py)
- [saleor/account/migrations/0058_update_user_search_document.py](saleor/account/migrations/0058_update_user_search_document.py)
- [saleor/app/migrations/0014_alter_app_options.py](saleor/app/migrations/0014_alter_app_options.py)
- [saleor/channel/migrations/0001_initial.py](saleor/channel/migrations/0001_initial.py)
- [saleor/checkout/migrations/0040_add_handle_checkouts_permission.py](saleor/checkout/migrations/0040_add_handle_checkouts_permission.py)
- [saleor/checkout/migrations/0051_auto_20220713_1103.py](saleor/checkout/migrations/0051_auto_20220713_1103.py)
- [saleor/checkout/migrations/0054_alter_checkout_options.py](saleor/checkout/migrations/0054_alter_checkout_options.py)
- [saleor/graphql/plugins/mutations.py](saleor/graphql/plugins/mutations.py)
- [saleor/graphql/plugins/resolvers.py](saleor/graphql/plugins/resolvers.py)
- [saleor/graphql/plugins/schema.py](saleor/graphql/plugins/schema.py)
- [saleor/graphql/plugins/tests/queries/test_plugin.py](saleor/graphql/plugins/tests/queries/test_plugin.py)
- [saleor/graphql/plugins/tests/queries/test_plugins.py](saleor/graphql/plugins/tests/queries/test_plugins.py)
- [saleor/graphql/plugins/tests/test_mutation_plugin_update.py](saleor/graphql/plugins/tests/test_mutation_plugin_update.py)
- [saleor/graphql/plugins/types.py](saleor/graphql/plugins/types.py)
- [saleor/order/migrations/0123_update_order_search_document.py](saleor/order/migrations/0123_update_order_search_document.py)
- [saleor/page/migrations/0017_pagetype.py](saleor/page/migrations/0017_pagetype.py)
- [saleor/payment/migrations/0016_auto_20200423_0314.py](saleor/payment/migrations/0016_auto_20200423_0314.py)
- [saleor/payment/migrations/0029_alter_payment_options.py](saleor/payment/migrations/0029_alter_payment_options.py)
- [saleor/plugins/migrations/0002_auto_20200417_0335.py](saleor/plugins/migrations/0002_auto_20200417_0335.py)
- [saleor/plugins/migrations/0003_auto_20200429_0142.py](saleor/plugins/migrations/0003_auto_20200429_0142.py)
- [saleor/plugins/migrations/0006_auto_20200909_1253.py](saleor/plugins/migrations/0006_auto_20200909_1253.py)
- [saleor/plugins/models.py](saleor/plugins/models.py)
- [saleor/product/migrations/0129_add_product_types_and_attributes_perm.py](saleor/product/migrations/0129_add_product_types_and_attributes_perm.py)
- [saleor/product/migrations/0157_update_product_search_document.py](saleor/product/migrations/0157_update_product_search_document.py)
- [saleor/product/migrations/0165_update_product_search_document.py](saleor/product/migrations/0165_update_product_search_document.py)
- [saleor/product/migrations/0171_product_search_index_dirty.py](saleor/product/migrations/0171_product_search_index_dirty.py)
- [saleor/product/migrations/0172_merge_20220802_0817.py](saleor/product/migrations/0172_merge_20220802_0817.py)
- [saleor/tax/migrations/0003_add_manage_taxes_permission.py](saleor/tax/migrations/0003_add_manage_taxes_permission.py)

</details>



Saleor utilizes a granular permission system and a flexible tax configuration model to handle multi-channel e-commerce operations. The permission system governs access for staff users and external Apps, while the tax models allow for fine-grained control over how taxes are calculated across different jurisdictions and product categories.

## Permission System

The permission system in Saleor is built on top of Django's authentication framework but extends it to support `App` entities and `PermissionGroup` objects. Permissions are defined as codenames associated with specific models.

### Core Permission Entities

Saleor categorizes permissions into functional enums (e.g., `PluginsPermissions`, `ProductPermissions`) which are used across the GraphQL API to restrict mutations and queries.

| Entity | Role |
| :--- | :--- |
| `Permission` | A standard Django permission model (`auth.Permission`) representing a specific action like `manage_products` or `handle_checkouts`. |
| `Group` | A collection of permissions that can be assigned to multiple users, acting as a Role-Based Access Control (RBAC) mechanism [saleor/account/migrations/0040_auto_20200415_0443:18-18](). |
| `App` | Non-user entities (integrations) that possess their own set of permissions to interact with the API [saleor/checkout/migrations/0040_add_handle_checkouts_permission:17-17](). |

### Permission Logic and Flow

Permissions are typically assigned during migrations or via the Dashboard. When a migration introduces a new granular permission, Saleor often runs logic to ensure existing groups with broader permissions receive the new specific ones to maintain backward compatibility.

For example, when `handle_checkouts` was introduced, it was automatically assigned to any `App` or `Group` that already possessed `manage_checkouts` [saleor/checkout/migrations/0040_add_handle_checkouts_permission:28-38](). Similarly, `impersonate_user` was granted to those with `manage_users` [saleor/account/migrations/0055_alter_user_options:24-29]().

**Permission Assignment Flow**
```mermaid
graph TD
    subgraph "Permission Storage"
        P["auth.Permission"]
    end

    subgraph "Assignment Targets"
        U["User (Staff)"]
        G["account.Group"]
        A["app.App"]
    end

    P -->|assigned to| G
    G -->|contains| U
    P -->|directly assigned to| A
    
    subgraph "Effective Permissions"
        EP["User Permissions = (Direct + Group Permissions)"]
        AP["App Permissions = (Direct Permissions)"]
    end
```
*Sources: [saleor/checkout/migrations/0040_add_handle_checkouts_permission:8-41](), [saleor/account/migrations/0055_alter_user_options:7-32]()*

## Tax Models and Configuration

Saleor's tax system is designed to be extensible, supporting both internal flat rates and external tax providers (like AvaTax).

### TaxConfiguration
The `TaxConfiguration` model (accessible via the `TaxConfiguration` GraphQL type) determines how taxes are calculated for a specific `Channel`. It defines whether taxes are included in prices, if the tax calculation is automated, and which tax strategy to use (e.g., plugin-based vs. static).

### TaxClass and TaxClassCountryRate
Taxation is categorized by `TaxClass`. Each `Product` or `ShippingMethod` can be assigned to a `TaxClass`.

*   **TaxClass**: A logical grouping of products that share the same tax treatment (e.g., "Standard", "Reduced", "Services").
*   **TaxClassCountryRate**: Defines the specific tax percentage for a `TaxClass` within a specific country. This allows the system to resolve the correct rate based on the shipping address.

### Tax Permissions
Management of tax settings is restricted by the `MANAGE_TAXES` permission, which was introduced to separate tax administration from general settings [saleor/tax/migrations/0003_add_manage_taxes_permission:20-26]().

## Plugin Configuration and Permissions

Plugins are a primary way to extend Saleor's tax and functional capabilities. Their configuration is managed through the `PluginConfiguration` model, which is channel-aware [saleor/plugins/models.py:9-17]().

### Plugin Configuration Model
`PluginConfiguration` stores settings in a `JSONField` and tracks whether a plugin is `active` for a specific channel [saleor/plugins/models.py:16-17]().

*   **Identifier**: A unique string identifying the plugin class (e.g., `saleor.plugins.tax.avatax.AvataxPlugin`).
*   **Channel**: A foreign key to `Channel`. If `null`, the configuration is considered global [saleor/plugins/models.py:12-14]().
*   **Configuration**: A list of dictionaries containing `name`, `value`, `type`, and metadata [saleor/graphql/plugins/types.py:15-23]().

### Plugin Update Mutation
The `PluginUpdate` mutation is used to modify these settings. It requires the `MANAGE_PLUGINS` permission [saleor/graphql/plugins/mutations.py:50-50]().

**Data Flow: Updating Plugin Configuration**
1.  **Request**: Client calls `pluginUpdate` with a plugin `id`, optional `channelId`, and `ConfigurationItemInput` [saleor/graphql/plugins/mutations.py:37-46]().
2.  **Validation**: `clean_input` verifies the plugin exists and checks if it supports per-channel configuration [saleor/graphql/plugins/mutations.py:55-94]().
3.  **Persistence**: The `manager.save_plugin_configuration` method updates the `PluginConfiguration` model [saleor/graphql/plugins/mutations.py:104-104]().
4.  **Security**: Sensitive fields (Passwords, Secrets) are obfuscated before being returned in the GraphQL response [saleor/graphql/plugins/resolvers.py:15-38]().

**Plugin Entity Mapping**
```mermaid
graph LR
    subgraph "GraphQL Layer"
        G_Plugin["Plugin (Type)"]
        G_ConfigItem["ConfigurationItem (Type)"]
    end

    subgraph "Database Layer"
        M_PluginConfig["PluginConfiguration (Model)"]
        M_Channel["Channel (Model)"]
    end

    subgraph "Logic Layer"
        L_Manager["PluginsManager"]
        L_BasePlugin["BasePlugin"]
    end

    G_Plugin -->|resolves via| L_Manager
    L_Manager -->|queries| M_PluginConfig
    M_PluginConfig -->|belongs to| M_Channel
    L_BasePlugin -->|defines| G_ConfigItem
```
*Sources: [saleor/plugins/models.py:9-21](), [saleor/graphql/plugins/types.py:46-80](), [saleor/graphql/plugins/mutations.py:97-107]()*

## Search and Indexing
While not strictly a "model," Saleor maintains search documents for core entities including `User` and `Product`. Migrations often trigger background tasks (`set_user_search_document_values.delay()`) to rebuild these indexes when permission structures or model fields change [saleor/account/migrations/0058_update_user_search_document:12-12]().

*Sources: [saleor/account/migrations/0058_update_user_search_document:1-28](), [saleor/product/migrations/0157_update_product_search_document:1-12]()*

---

# Page: Checkout and Order Processing

# Checkout and Order Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/account/i18n.py](saleor/account/i18n.py)
- [saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py](saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py)
- [saleor/account/tests/test_account.py](saleor/account/tests/test_account.py)
- [saleor/account/validators.py](saleor/account/validators.py)
- [saleor/account/widgets.py](saleor/account/widgets.py)
- [saleor/checkout/complete_checkout.py](saleor/checkout/complete_checkout.py)
- [saleor/checkout/models.py](saleor/checkout/models.py)
- [saleor/checkout/tests/test_checkout_complete.py](saleor/checkout/tests/test_checkout_complete.py)
- [saleor/checkout/tests/test_order_from_checkout.py](saleor/checkout/tests/test_order_from_checkout.py)
- [saleor/checkout/utils.py](saleor/checkout/utils.py)
- [saleor/core/management/commands/populatedb.py](saleor/core/management/commands/populatedb.py)
- [saleor/core/tests/test_core.py](saleor/core/tests/test_core.py)
- [saleor/core/utils/__init__.py](saleor/core/utils/__init__.py)
- [saleor/core/utils/random_data.py](saleor/core/utils/random_data.py)
- [saleor/graphql/account/i18n.py](saleor/graphql/account/i18n.py)
- [saleor/graphql/account/tests/mutations/staff/test_address_create.py](saleor/graphql/account/tests/mutations/staff/test_address_create.py)
- [saleor/graphql/account/tests/test_i18n.py](saleor/graphql/account/tests/test_i18n.py)
- [saleor/graphql/checkout/mutations/checkout_complete.py](saleor/graphql/checkout/mutations/checkout_complete.py)
- [saleor/graphql/checkout/mutations/order_create_from_checkout.py](saleor/graphql/checkout/mutations/order_create_from_checkout.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_complete.py](saleor/graphql/checkout/tests/mutations/test_checkout_complete.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_payment.py](saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_payment.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_transactions.py](saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_transactions.py)
- [saleor/graphql/checkout/tests/mutations/test_order_create_from_checkout.py](saleor/graphql/checkout/tests/mutations/test_order_create_from_checkout.py)
- [saleor/graphql/order/tests/queries/test_order.py](saleor/graphql/order/tests/queries/test_order.py)
- [saleor/graphql/order/tests/queries/test_order_line.py](saleor/graphql/order/tests/queries/test_order_line.py)
- [saleor/graphql/product/enums.py](saleor/graphql/product/enums.py)
- [saleor/graphql/product/tests/queries/test_product_types_query.py](saleor/graphql/product/tests/queries/test_product_types_query.py)
- [saleor/graphql/product/tests/test_product_pagination.py](saleor/graphql/product/tests/test_product_pagination.py)
- [saleor/order/actions.py](saleor/order/actions.py)
- [saleor/order/models.py](saleor/order/models.py)
- [saleor/order/tests/test_order.py](saleor/order/tests/test_order.py)
- [saleor/order/tests/test_order_actions.py](saleor/order/tests/test_order_actions.py)
- [saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py](saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py)
- [saleor/order/tests/test_order_actions_refund_products.py](saleor/order/tests/test_order_actions_refund_products.py)
- [saleor/order/tests/test_order_utils.py](saleor/order/tests/test_order_utils.py)
- [saleor/order/utils.py](saleor/order/utils.py)
- [saleor/product/migrations/0206_drop_digitalcontent_tables.py](saleor/product/migrations/0206_drop_digitalcontent_tables.py)
- [saleor/site/migrations/0044_sitesettings_preserve_all_address_fields.py](saleor/site/migrations/0044_sitesettings_preserve_all_address_fields.py)
- [saleor/static/populatedb_data.json](saleor/static/populatedb_data.json)

</details>



This document covers the complete checkout and order processing workflow in Saleor, from cart management through order creation and fulfillment. It describes the core business logic for converting shopping cart data into completed orders, including payment processing, inventory allocation, and order lifecycle management.

For details on specific stages, see the child pages:
- [Checkout Process](#4.1) — Shopping cart management, validation, and price calculations.
- [Checkout Completion and Order Creation](#4.2) — Converting checkouts into orders and payment processing.
- [Order Management](#4.3) — Post-order processing, fulfillment, and refunds.

## Overview

The checkout and order processing system handles the critical transition from temporary `Checkout` data to permanent `Order` records. The system ensures data consistency across inventory, payments, and tax systems while managing complex state transitions.

The workflow begins with a `Checkout` object [saleor/checkout/models.py:110-111](), which acts as a temporary container for items, addresses, and shipping methods. Upon completion, this is transformed into an `Order` [saleor/order/models.py:109-111]() and its associated `OrderLine` items [saleor/order/models.py:534-536]().

## Core Workflow and Architecture

```mermaid
graph TB
    subgraph "Checkout Stage"
        C["Checkout Model"]
        CV["Validation & Calculations"]
    end
    
    subgraph "Completion Pipeline"
        CC["complete_checkout()"]
        OP["Order Preparation"]
        SA["Stock Allocation"]
        PY["Payment Processing"]
    end
    
    subgraph "Order Stage"
        O["Order Model"]
        FL["Fulfillment"]
        RF["Refunds/Returns"]
    end
    
    C --> CV
    CV --> CC
    CC --> OP
    OP --> SA
    OP --> PY
    SA --> O
    PY --> O
    O --> FL
    FL --> RF
```

Sources: [saleor/checkout/complete_checkout.py:1204-1205](), [saleor/order/models.py:109-111](), [saleor/checkout/models.py:110-111]()

## Checkout Processing

The checkout process manages the pre-purchase state, including cart contents, shipping/billing addresses, and delivery method selection. Saleor performs real-time price calculations and tax applications during this phase.

- **Validation**: Ensures all required data (email, addresses, shipping method) is present and valid before allowing completion.
- **Price Calculation**: Handles complex discounting from vouchers and promotions.
- **Inventory**: Manages stock reservations to prevent overselling during the checkout window.

For details, see [Checkout Process](#4.1).

Sources: [saleor/checkout/utils.py:1-50](), [saleor/checkout/complete_checkout.py:78-83]()

## Checkout Completion and Order Creation

This stage is the "bridge" where the system converts a `Checkout` into a permanent `Order`. This is primarily handled by the `complete_checkout` pipeline [saleor/checkout/complete_checkout.py:1204-1205]().

### System Entity Mapping

```mermaid
graph LR
    subgraph "Checkout Entities"
        CK["Checkout"]
        CL["CheckoutLine"]
        CD["CheckoutDiscount"]
    end

    subgraph "Order Entities"
        ORD["Order"]
        OL["OrderLine"]
        OD["OrderDiscount"]
    end

    subgraph "Process Entities"
        POC["complete_checkout()"]
        COFC["create_order_from_checkout()"]
    end

    CK -- "Transformed by" --> POC
    POC --> ORD
    CL -- "Converted to" --> OL
    CD -- "Persisted as" --> OD
    POC --> COFC
```

Sources: [saleor/checkout/complete_checkout.py:756-760](), [saleor/order/models.py:109-111](), [saleor/checkout/models.py:110-111]()

Key operations during this phase:
- **Payment Processing**: Validating existing `Payment` [saleor/payment/models.py:1-20]() or `TransactionItem` [saleor/payment/models.py:1-20]() records.
- **Stock Allocation**: Moving items from "available" to "allocated" using `allocate_stocks` [saleor/checkout/complete_checkout.py:666-667]().
- **Voucher Usage**: Incrementing usage counts for promo codes [saleor/checkout/complete_checkout.py:150-152]().

For details, see [Checkout Completion and Order Creation](#4.2).

## Order Management

Once an order is created, it enters the post-purchase lifecycle. This phase is governed by the `OrderStatus` [saleor/order/__init__.py:1-50]() state machine.

- **Fulfillment**: Managing the physical shipping of goods via `Fulfillment` and `FulfillmentLine` models [saleor/order/models.py:1062-1065]().
- **Payment Lifecycle**: Handling captures, refunds, and voiding of transactions.
- **Returns and Refunds**: Managing `OrderGrantedRefund` [saleor/order/models.py:1455-1457]() and product returns.

### Order State Transitions

```mermaid
stateDiagram-v2
    [*] --> Unconfirmed: Order Created
    Unconfirmed --> Unfulfilled: Payment Authorized/Charged
    Unfulfilled --> PartiallyFulfilled: First Fulfillment Created
    PartiallyFulfilled --> Fulfilled: All Items Shipped
    Unfulfilled --> Canceled: Order Voided
    Fulfilled --> Returned: Items Sent Back
    Fulfilled --> [*]
```

For details, see [Order Management](#4.3).

Sources: [saleor/order/models.py:117-119](), [saleor/order/utils.py:159-165](), [saleor/order/actions.py:41-47]()

## Data Consistency and Performance

Saleor uses several strategies to ensure order integrity:
- **Atomic Transactions**: The entire completion process is wrapped in `traced_atomic_transaction` [saleor/checkout/complete_checkout.py:137-138]() to prevent partial order creation.
- **Concurrency Control**: Voucher usage is protected by database-level locks [saleor/checkout/complete_checkout.py:147-152]() to prevent over-redemption.
- **Bulk Operations**: Order lines and discounts are created using bulk database operations [saleor/checkout/complete_checkout.py:819-820]() to optimize performance for large carts.

Sources: [saleor/checkout/complete_checkout.py:137-153](), [saleor/checkout/complete_checkout.py:819-820]()

---

# Page: Checkout Process

# Checkout Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py](saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py)
- [saleor/channel/tasks/__init__.py](saleor/channel/tasks/__init__.py)
- [saleor/channel/tasks/saleor3_22.py](saleor/channel/tasks/saleor3_22.py)
- [saleor/checkout/actions.py](saleor/checkout/actions.py)
- [saleor/checkout/base_calculations.py](saleor/checkout/base_calculations.py)
- [saleor/checkout/calculations.py](saleor/checkout/calculations.py)
- [saleor/checkout/fetch.py](saleor/checkout/fetch.py)
- [saleor/checkout/models.py](saleor/checkout/models.py)
- [saleor/checkout/tasks.py](saleor/checkout/tasks.py)
- [saleor/checkout/tests/test_actions.py](saleor/checkout/tests/test_actions.py)
- [saleor/checkout/tests/test_base_calculations.py](saleor/checkout/tests/test_base_calculations.py)
- [saleor/checkout/tests/test_calculations.py](saleor/checkout/tests/test_calculations.py)
- [saleor/checkout/tests/test_cart.py](saleor/checkout/tests/test_cart.py)
- [saleor/checkout/tests/test_checkout.py](saleor/checkout/tests/test_checkout.py)
- [saleor/checkout/tests/test_fetch.py](saleor/checkout/tests/test_fetch.py)
- [saleor/checkout/tests/test_tasks.py](saleor/checkout/tests/test_tasks.py)
- [saleor/checkout/tests/webhooks/test_exclude_shipping.py](saleor/checkout/tests/webhooks/test_exclude_shipping.py)
- [saleor/checkout/tests/webhooks/test_list_shipping_methods.py](saleor/checkout/tests/webhooks/test_list_shipping_methods.py)
- [saleor/checkout/utils.py](saleor/checkout/utils.py)
- [saleor/checkout/webhooks/exclude_shipping.py](saleor/checkout/webhooks/exclude_shipping.py)
- [saleor/checkout/webhooks/list_shipping_methods.py](saleor/checkout/webhooks/list_shipping_methods.py)
- [saleor/core/management/commands/populatedb.py](saleor/core/management/commands/populatedb.py)
- [saleor/core/schedules.py](saleor/core/schedules.py)
- [saleor/core/tests/test_core.py](saleor/core/tests/test_core.py)
- [saleor/core/tests/test_schedules.py](saleor/core/tests/test_schedules.py)
- [saleor/core/utils/__init__.py](saleor/core/utils/__init__.py)
- [saleor/core/utils/random_data.py](saleor/core/utils/random_data.py)
- [saleor/graphql/checkout/tests/test_checkout_promo_codes.py](saleor/graphql/checkout/tests/test_checkout_promo_codes.py)
- [saleor/graphql/core/types/taxes.py](saleor/graphql/core/types/taxes.py)
- [saleor/graphql/meta/tests/mutations/test_checkout.py](saleor/graphql/meta/tests/mutations/test_checkout.py)
- [saleor/graphql/meta/tests/mutations/test_order.py](saleor/graphql/meta/tests/mutations/test_order.py)
- [saleor/graphql/order/mutations/order_line_discount_remove.py](saleor/graphql/order/mutations/order_line_discount_remove.py)
- [saleor/graphql/order/mutations/order_line_discount_update.py](saleor/graphql/order/mutations/order_line_discount_update.py)
- [saleor/graphql/order/tests/mutations/test_order_discount.py](saleor/graphql/order/tests/mutations/test_order_discount.py)
- [saleor/graphql/order/tests/queries/test_draft_order.py](saleor/graphql/order/tests/queries/test_draft_order.py)
- [saleor/graphql/product/enums.py](saleor/graphql/product/enums.py)
- [saleor/graphql/product/tests/queries/test_product_types_query.py](saleor/graphql/product/tests/queries/test_product_types_query.py)
- [saleor/graphql/product/tests/test_product_pagination.py](saleor/graphql/product/tests/test_product_pagination.py)
- [saleor/order/actions.py](saleor/order/actions.py)
- [saleor/order/base_calculations.py](saleor/order/base_calculations.py)
- [saleor/order/calculations.py](saleor/order/calculations.py)
- [saleor/order/models.py](saleor/order/models.py)
- [saleor/order/tests/benchmark/test_fetch_order_prices.py](saleor/order/tests/benchmark/test_fetch_order_prices.py)
- [saleor/order/tests/fixtures/order.py](saleor/order/tests/fixtures/order.py)
- [saleor/order/tests/test_calculations.py](saleor/order/tests/test_calculations.py)
- [saleor/order/tests/test_order.py](saleor/order/tests/test_order.py)
- [saleor/order/tests/test_order_actions.py](saleor/order/tests/test_order_actions.py)
- [saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py](saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py)
- [saleor/order/tests/test_order_actions_refund_products.py](saleor/order/tests/test_order_actions_refund_products.py)
- [saleor/order/tests/test_order_utils.py](saleor/order/tests/test_order_utils.py)
- [saleor/order/utils.py](saleor/order/utils.py)
- [saleor/product/migrations/0206_drop_digitalcontent_tables.py](saleor/product/migrations/0206_drop_digitalcontent_tables.py)
- [saleor/shipping/tests/fixtures/shipping_method.py](saleor/shipping/tests/fixtures/shipping_method.py)
- [saleor/shipping/webhooks/shared.py](saleor/shipping/webhooks/shared.py)
- [saleor/static/populatedb_data.json](saleor/static/populatedb_data.json)
- [saleor/tax/calculations/checkout.py](saleor/tax/calculations/checkout.py)
- [saleor/tax/calculations/order.py](saleor/tax/calculations/order.py)
- [saleor/tax/tests/test_checkout_calculations.py](saleor/tax/tests/test_checkout_calculations.py)
- [saleor/tax/tests/test_order_calculations.py](saleor/tax/tests/test_order_calculations.py)
- [saleor/tax/utils.py](saleor/tax/utils.py)

</details>



## Purpose and Scope

The checkout process encompasses shopping cart management, discount application, delivery method selection, and preparation for order completion in Saleor's e-commerce platform. This system manages the customer's shopping session from adding items to preparing for payment and order creation.

For information about converting checkouts to orders and payment processing, see **4.2. Checkout Completion and Order Creation**. For post-order operations like fulfillment and refunds, see **4.3. Order Management**.

## Core Models and Data Structures

The checkout system is built around several key data models and structures that manage the shopping cart state and associated information.

### Primary Models

```mermaid
erDiagram
    Checkout ||--o{ CheckoutLine : "contains"
    Checkout }o--|| Channel : "belongs to"
    Checkout }o--o| User : "owned by"
    Checkout }o--o| Address : "billing_address"
    Checkout }o--o| Address : "shipping_address"
    Checkout }o--o| ShippingMethod : "shipping_method"
    Checkout }o--o| Warehouse : "collection_point"
    CheckoutLine }o--|| ProductVariant : "contains"
    CheckoutLine ||--o{ CheckoutLineDiscount : "has discounts"
    Checkout ||--o{ CheckoutDiscount : "has discounts"
    Checkout ||--o{ CheckoutDelivery : "caches methods"
```

The `Checkout` model [saleor/checkout/models.py:110-303]() serves as the primary container for shopping cart data, storing pricing information, addresses, delivery methods, and discount applications. Each checkout belongs to a specific `Channel` and may be associated with a `User` or remain anonymous.

`CheckoutLine` models [saleor/checkout/models.py:305-410]() represent individual items in the cart, containing product variants, quantities, pricing overrides, and line-specific discount information.

The `CheckoutDelivery` model [saleor/checkout/models.py:38-109]() is used to cache shipping methods for a checkout, including denormalized tax class data and external shipping method IDs.

### Information Aggregation Classes

```mermaid
classDiagram
    class CheckoutInfo {
        +Checkout checkout
        +User user
        +Channel channel
        +Address billing_address
        +Address shipping_address
        +TaxConfiguration tax_configuration
        +list~CheckoutLineInfo~ lines
        +get_delivery_method_info()
        +get_country()
    }
    
    class CheckoutLineInfo {
        +CheckoutLine line
        +ProductVariant variant
        +Product product
        +ProductType product_type
        +list~CheckoutLineDiscount~ discounts
        +variant_discounted_price
        +undiscounted_unit_price
    }
    
    CheckoutInfo --> CheckoutLineInfo
```

The `CheckoutInfo` dataclass [saleor/checkout/fetch.py:116-168]() aggregates checkout data with related models, providing a unified interface for checkout operations. It includes methods for country resolution and delivery method info retrieval.

`CheckoutLineInfo` [saleor/checkout/fetch.py:54-113]() extends basic line information with pricing calculations, discount applications, and cached properties for `variant_discounted_price` [saleor/checkout/fetch.py:65-92]() and `undiscounted_unit_price` [saleor/checkout/fetch.py:94-105]().

**Sources:** [saleor/checkout/models.py:38-410](), [saleor/checkout/fetch.py:54-168]()

## Shopping Cart Management

The checkout system provides comprehensive cart management capabilities for adding, updating, and removing items while maintaining data consistency and validation.

### Item Operations

```mermaid
flowchart TD
    A["add_variants_to_checkout()"] --> B["Begin transaction.atomic()"]
    B --> C["Lock Checkout for update"]
    C --> D["Fetch CheckoutLineInfo objects"]
    D --> E["Validate Stock and Reservations"]
    E --> F["Update existing lines or create new CheckoutLine"]
    F --> G["Handle stock reservations via reserve_stocks_and_preorders()"]
    G --> H["Invalidate checkout prices"]
```

The primary function for cart modification is `add_variants_to_checkout()` [saleor/checkout/utils.py:179-281](). It uses `transaction.atomic()` and `select_for_update()` [saleor/checkout/utils.py:207-211]() to prevent race conditions during concurrent cart updates.

Stock and preorder allocations are managed via `reserve_stocks_and_preorders()` [saleor/checkout/utils.py:257-263](), which integrates with the warehouse system to ensure item availability.

### Bulk Operations and Cleanup

- **Bulk Update**: `checkout_lines_bulk_update()` [saleor/checkout/utils.py:125-135]() performs updates with row-level locking on `CheckoutLine`.
- **Bulk Delete**: `checkout_lines_bulk_delete()` [saleor/checkout/utils.py:138-146]() and `delete_checkouts()` [saleor/checkout/utils.py:148-162]() handle mass removal of cart data while maintaining database integrity.

**Sources:** [saleor/checkout/utils.py:125-281](), [saleor/checkout/models.py:305-410]()

## Delivery and Shipping Selection

The checkout system supports both traditional shipping methods and collection point (click-and-collect) delivery options.

### Delivery Context

The delivery system uses polymorphic classes [saleor/checkout/fetch.py:141-154]() to handle different delivery types. `ShippingMethodInfo` [saleor/checkout/delivery_context.py:28]() manages traditional shipping with carrier services, while `CollectionPointInfo` [saleor/checkout/delivery_context.py:26]() handles warehouse-based pickup locations.

### Selection and Validation

- **Shipping Methods**: Available methods are retrieved and filtered based on the shipping address and channel rules.
- **Collection Points**: Validated through `get_valid_collection_points_for_checkout()` [saleor/checkout/fetch.py:29-30](), ensuring warehouses have the required stock and appropriate `WarehouseClickAndCollectOption`.

**Sources:** [saleor/checkout/fetch.py:25-30](), [saleor/checkout/fetch.py:141-154](), [saleor/checkout/delivery_context.py:25-30]()

## Price Calculations and Taxes

Saleor calculates checkout prices by aggregating line item costs, shipping fees, and applying discounts.

### Calculation Flow

```mermaid
flowchart TD
    A["fetch_checkout_data()"] --> B["Recalculate Discounts"]
    B --> C["Calculate Base Prices (catalogue)"]
    C --> D["Apply Vouchers/Order Promotions"]
    D --> E["Calculate Taxes (Plugins or Apps)"]
    E --> F["Update Checkout amounts (total, subtotal, shipping)"]
```

Pricing logic is spread across `base_calculations.py` and `calculations.py`.
- `calculate_checkout_total()` [saleor/checkout/calculations.py:165-191]() returns the final cost including taxes and discounts.
- `calculate_checkout_total_with_gift_cards()` [saleor/checkout/calculations.py:123-162]() adjusts the total by subtracting gift card balances from the gross amount.
- `checkout_line_total()` [saleor/checkout/calculations.py:194-217]() provides the price for a specific line item.

### Tax Strategies

Saleor supports multiple tax calculation strategies [saleor/checkout/calculations.py:29-36]():
1. **Flat Rates**: Handled via `update_checkout_prices_with_flat_rates()` [saleor/checkout/calculations.py:30]().
2. **Tax Apps/Plugins**: External services (like AvaTax) or Saleor Apps can provide dynamic tax data [saleor/checkout/calculations.py:31-34]().

**Sources:** [saleor/checkout/calculations.py:52-217](), [saleor/checkout/fetch.py:65-105]()

## Discount and Promotion System

Checkouts integrate with the `discount` module to apply vouchers and automatic promotions.

### Discount Application

- **Catalogue Promotions**: Applied at the line level, reflected in `variant_discounted_price` [saleor/checkout/fetch.py:65-92]().
- **Vouchers**: Handled through `recalculate_checkout_discounts()` [saleor/checkout/utils.py:92-104](). This updates line and checkout discounts and manages gift lines [saleor/checkout/utils.py:99-100]().
- **Automatic Promotions**: `create_checkout_discount_objects_for_order_promotions()` [saleor/checkout/utils.py:39]() creates discount objects based on order-level rules.

### Invalidation and Recalculation

When a checkout is modified, `invalidate_checkout()` [saleor/checkout/utils.py:76-89]() is called. It triggers:
1. `recalculate_checkout_discounts()`: Updates promotion and voucher applications.
2. `invalidate_checkout_prices()` [saleor/checkout/utils.py:106-122](): Sets `price_expiration` and `discount_expiration` to the current time, forcing a fresh calculation on the next access.

**Sources:** [saleor/checkout/utils.py:35-122](), [saleor/checkout/fetch.py:65-92]()

## Validation and State Management

### Price Expiration

The system uses `price_expiration` [saleor/checkout/models.py:228]() to track when cached totals are no longer valid. Mutations that change the checkout state (adding items, changing addresses) update this timestamp [saleor/checkout/utils.py:114-117]().

### Completion Readiness

Before a checkout can be converted to an order, it must pass several checks:
- **Email**: Must be provided [saleor/checkout/models.py:132]().
- **Shipping/Collection**: A valid delivery method must be selected if shipping is required [saleor/checkout/models.py:156-177]().
- **Total**: Must be calculated and taxes must be up-to-date.

**Sources:** [saleor/checkout/models.py:110-303](), [saleor/checkout/utils.py:76-122]()

---

# Page: Checkout Completion and Order Creation

# Checkout Completion and Order Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/account/i18n.py](saleor/account/i18n.py)
- [saleor/account/tests/test_account.py](saleor/account/tests/test_account.py)
- [saleor/account/validators.py](saleor/account/validators.py)
- [saleor/account/widgets.py](saleor/account/widgets.py)
- [saleor/checkout/actions.py](saleor/checkout/actions.py)
- [saleor/checkout/calculations.py](saleor/checkout/calculations.py)
- [saleor/checkout/complete_checkout.py](saleor/checkout/complete_checkout.py)
- [saleor/checkout/tests/test_actions.py](saleor/checkout/tests/test_actions.py)
- [saleor/checkout/tests/test_calculations.py](saleor/checkout/tests/test_calculations.py)
- [saleor/checkout/tests/test_checkout_complete.py](saleor/checkout/tests/test_checkout_complete.py)
- [saleor/checkout/tests/test_order_from_checkout.py](saleor/checkout/tests/test_order_from_checkout.py)
- [saleor/discount/tests/test_utils/test_create_or_update_discount_objects_from_promotion_for_checkout.py](saleor/discount/tests/test_utils/test_create_or_update_discount_objects_from_promotion_for_checkout.py)
- [saleor/discount/utils/order.py](saleor/discount/utils/order.py)
- [saleor/discount/utils/promotion.py](saleor/discount/utils/promotion.py)
- [saleor/discount/utils/voucher.py](saleor/discount/utils/voucher.py)
- [saleor/graphql/account/i18n.py](saleor/graphql/account/i18n.py)
- [saleor/graphql/account/tests/mutations/staff/test_address_create.py](saleor/graphql/account/tests/mutations/staff/test_address_create.py)
- [saleor/graphql/account/tests/test_i18n.py](saleor/graphql/account/tests/test_i18n.py)
- [saleor/graphql/checkout/mutations/checkout_complete.py](saleor/graphql/checkout/mutations/checkout_complete.py)
- [saleor/graphql/checkout/mutations/order_create_from_checkout.py](saleor/graphql/checkout/mutations/order_create_from_checkout.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_complete.py](saleor/graphql/checkout/tests/mutations/test_checkout_complete.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_payment.py](saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_payment.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_transactions.py](saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_transactions.py)
- [saleor/graphql/checkout/tests/mutations/test_order_create_from_checkout.py](saleor/graphql/checkout/tests/mutations/test_order_create_from_checkout.py)
- [saleor/graphql/core/types/taxes.py](saleor/graphql/core/types/taxes.py)
- [saleor/graphql/meta/tests/mutations/test_checkout.py](saleor/graphql/meta/tests/mutations/test_checkout.py)
- [saleor/graphql/meta/tests/mutations/test_order.py](saleor/graphql/meta/tests/mutations/test_order.py)
- [saleor/graphql/order/mutations/order_line_discount_remove.py](saleor/graphql/order/mutations/order_line_discount_remove.py)
- [saleor/graphql/order/mutations/order_line_discount_update.py](saleor/graphql/order/mutations/order_line_discount_update.py)
- [saleor/graphql/order/tests/mutations/test_order_discount.py](saleor/graphql/order/tests/mutations/test_order_discount.py)
- [saleor/graphql/order/tests/queries/test_draft_order.py](saleor/graphql/order/tests/queries/test_draft_order.py)
- [saleor/graphql/order/tests/queries/test_order.py](saleor/graphql/order/tests/queries/test_order.py)
- [saleor/graphql/order/tests/queries/test_order_line.py](saleor/graphql/order/tests/queries/test_order_line.py)
- [saleor/order/base_calculations.py](saleor/order/base_calculations.py)
- [saleor/order/calculations.py](saleor/order/calculations.py)
- [saleor/order/tests/benchmark/test_fetch_order_prices.py](saleor/order/tests/benchmark/test_fetch_order_prices.py)
- [saleor/order/tests/fixtures/order.py](saleor/order/tests/fixtures/order.py)
- [saleor/order/tests/test_calculations.py](saleor/order/tests/test_calculations.py)
- [saleor/order/tests/test_fetch_order_prices.py](saleor/order/tests/test_fetch_order_prices.py)
- [saleor/shipping/tests/fixtures/shipping_method.py](saleor/shipping/tests/fixtures/shipping_method.py)
- [saleor/site/migrations/0044_sitesettings_preserve_all_address_fields.py](saleor/site/migrations/0044_sitesettings_preserve_all_address_fields.py)
- [saleor/tax/calculations/checkout.py](saleor/tax/calculations/checkout.py)
- [saleor/tax/calculations/order.py](saleor/tax/calculations/order.py)
- [saleor/tax/tests/test_checkout_calculations.py](saleor/tax/tests/test_checkout_calculations.py)
- [saleor/tax/tests/test_order_calculations.py](saleor/tax/tests/test_order_calculations.py)
- [saleor/tax/utils.py](saleor/tax/utils.py)
- [saleor/warehouse/reservations.py](saleor/warehouse/reservations.py)
- [saleor/warehouse/tests/test_stock_reservations_management.py](saleor/warehouse/tests/test_stock_reservations_management.py)

</details>



This document covers the final stage of the checkout process where a validated checkout is converted into an order. This includes payment processing, data transformation, stock allocation, and order finalization. For information about the initial checkout creation and management, see [Checkout Process](#4.1). For order management after creation, see [Order Management](#4.3).

## Overview

Checkout completion transforms a `Checkout` object into an `Order` object, handling payment processing, inventory allocation, voucher usage, and various business logic validations. The process involves two main entry points: the customer-facing `checkoutComplete` GraphQL mutation and the app-facing `orderCreateFromCheckout` mutation.

### Core Processing Pipeline

The conversion logic is centered in `saleor/checkout/complete_checkout.py`. The pipeline manages the transition from a temporary checkout state to a permanent order record, ensuring that taxes are finalized, stock is allocated, and payments are correctly associated.

Title: Checkout Completion Pipeline
```mermaid
graph TB
    subgraph "GraphQL Layer"
        CheckoutComplete["CheckoutComplete mutation<br/>checkout_complete.py"]
        OrderCreateFromCheckout["OrderCreateFromCheckout mutation<br/>order_create_from_checkout.py"]
    end
    
    subgraph "Core Processing"
        CompleteCheckout["complete_checkout()<br/>complete_checkout.py:1055"]
        CreateOrderFromCheckout["create_order_from_checkout()<br/>complete_checkout.py:1259"]
    end
    
    subgraph "Order Creation"
        PrepareOrderData["_prepare_order_data()<br/>complete_checkout.py:641"]
        CreateOrder["_create_order()<br/>complete_checkout.py:755"]
        ProcessPayment["_process_payment()<br/>complete_checkout.py:1048"]
    end
    
    subgraph "Data Processing"
        ProcessVoucher["_process_voucher_data_for_order()<br/>complete_checkout.py:110"]
        ProcessShipping["_process_shipping_data_for_order()<br/>complete_checkout.py:180"]
        ProcessUser["_process_user_data_for_order()<br/>complete_checkout.py:257"]
        CreateLines["_create_lines_for_order()<br/>complete_checkout.py:558"]
    end
    
    CheckoutComplete --> CompleteCheckout
    OrderCreateFromCheckout --> CreateOrderFromCheckout
    CompleteCheckout --> ProcessPayment
    CompleteCheckout --> PrepareOrderData
    CreateOrderFromCheckout --> PrepareOrderData
    PrepareOrderData --> ProcessVoucher
    PrepareOrderData --> ProcessShipping
    PrepareOrderData --> ProcessUser
    PrepareOrderData --> CreateLines
    PrepareOrderData --> CreateOrder
```
Sources: [saleor/checkout/complete_checkout.py:110-1259](), [saleor/graphql/checkout/mutations/checkout_complete.py:1-290](), [saleor/graphql/checkout/mutations/order_create_from_checkout.py:1-224]()

## Entry Points and Mutations

### CheckoutComplete Mutation

The primary customer-facing mutation for completing checkouts. It handles address validation via `clean_checkout_shipping` and `clean_checkout_payment` [saleor/checkout/checkout_cleaner.py:80-83](), payment processing, and final order creation.

Title: CheckoutComplete Sequence
```mermaid
sequenceDiagram
    participant Client
    participant CheckoutComplete
    participant CompleteCheckout
    participant PaymentGateway
    participant OrderCreation
    
    Client->>CheckoutComplete: checkoutComplete mutation
    CheckoutComplete->>CheckoutComplete: validate_checkout_addresses()
    CheckoutComplete->>CompleteCheckout: complete_checkout()
    CompleteCheckout->>PaymentGateway: process_payment()
    alt Payment requires confirmation
        PaymentGateway-->>CompleteCheckout: confirmation_needed=True
        CompleteCheckout-->>Client: Return confirmation data
    else Payment successful
        CompleteCheckout->>OrderCreation: _create_order()
        OrderCreation-->>CompleteCheckout: Order created
        CompleteCheckout-->>Client: Return order
    end
```
Sources: [saleor/graphql/checkout/mutations/checkout_complete.py:42-290](), [saleor/checkout/complete_checkout.py:1055-1200]()

### OrderCreateFromCheckout Mutation

An app-specific mutation that allows creating an order from an existing checkout without triggering the standard payment flow. It requires the `HANDLE_CHECKOUTS` permission [saleor/graphql/checkout/mutations/order_create_from_checkout.py:125-126]().

## Payment Processing and Validation

Saleor supports two primary payment strategies defined by the `MarkAsPaidStrategy` on the `Channel` [saleor/channel/__init__.py:20](): legacy `Payment` objects and the modern `TransactionItem` architecture.

### Transaction-based Validation
For transaction-based checkouts, the system validates that authorized amounts cover the total [saleor/checkout/complete_checkout.py:946-975](). The function `update_checkout_payment_statuses` is critical for synchronizing the checkout state with transaction events [saleor/checkout/payment_utils.py:41]().

Title: Payment Strategy Logic
```mermaid
graph TB
    subgraph "Payment Strategy Detection"
        CheckPaymentStrategy["Check channel.order_mark_as_paid_strategy"]
        HasPayments["checkout.payments.exists()"]
        HasTransactions["checkout.transactions.exists()"]
    end
    
    subgraph "Payment Flows"
        LegacyFlow["Legacy Payment Flow<br/>_complete_checkout_with_payment()"]
        TransactionFlow["Transaction Flow<br/>_complete_checkout_with_transactions()"]
        UnpaidFlow["Unpaid Order Flow<br/>channel.allow_unpaid_orders"]
    end
    
    CheckPaymentStrategy --> |"PAYMENT_FLOW"| HasPayments
    CheckPaymentStrategy --> |"TRANSACTION_FLOW"| HasTransactions
    HasPayments --> |"True"| LegacyFlow
    HasTransactions --> |"True"| TransactionFlow
    CheckPaymentStrategy --> |"allow_unpaid_orders=True"| UnpaidFlow
```
Sources: [saleor/checkout/complete_checkout.py:1055-1200](), [saleor/checkout/payment_utils.py:41-44]()

## Order Data Preparation

The `_prepare_order_data()` function [saleor/checkout/complete_checkout.py:641]() is the core transformation logic. It performs several critical steps:

1.  **Voucher Processing**: Calls `_process_voucher_data_for_order` to lock the voucher and increment usage [saleor/checkout/complete_checkout.py:110]().
2.  **Shipping Data**: Resolves the delivery method and shipping address [saleor/checkout/complete_checkout.py:180]().
3.  **User Data**: Links the user or identifies them by email, and stores addresses [saleor/checkout/complete_checkout.py:257]().
4.  **Tax Calculation**: Finalizes taxes using the configured `TaxCalculationStrategy` [saleor/checkout/calculations.py:29]().

### Stock and Inventory
Before creation, Saleor checks availability using `check_stock_and_preorder_quantity_bulk` [saleor/checkout/complete_checkout.py:65](). If inventory is insufficient, it raises a `ValidationError` with details about the unavailable variants [saleor/checkout/complete_checkout.py:41-42]().

## Order Line Creation

Checkout lines are converted to `OrderLine` instances. This process includes calculating the `unit_discount` and preserving the original price state [saleor/checkout/complete_checkout.py:277-431]().

Title: Line Transformation Logic
```mermaid
graph LR
    subgraph "Input Data"
        CheckoutLine["CheckoutLineInfo"]
        ProductTranslations["ProductTranslation,<br/>ProductVariantTranslation"]
    end
    
    subgraph "Price Calculations"
        BasePrice["calculate_base_line_unit_price()"]
        TotalPrice["checkout_line_total()"]
        TaxRate["checkout_line_tax_rate()"]
    end
    
    subgraph "Output"
        OrderLine["OrderLine object"]
        OrderLineInfo["OrderLineInfo wrapper"]
    end
    
    CheckoutLine --> BasePrice
    CheckoutLine --> TotalPrice
    BasePrice --> OrderLine
    TotalPrice --> OrderLine
    OrderLine --> OrderLineInfo
```
Sources: [saleor/checkout/complete_checkout.py:558-638](), [saleor/checkout/base_calculations.py:73-76]()

## Finalization and Stock Allocation

The `_create_order` function is wrapped in `traced_atomic_transaction` [saleor/checkout/complete_checkout.py:755-757]() to ensure atomicity.

### Key Operations in `_create_order`:
- **Persistence**: Saves the `Order` and bulk creates `OrderLine` and `OrderLineDiscount` objects [saleor/checkout/complete_checkout.py:780-820]().
- **Inventory**: Executes `allocate_stocks` and `allocate_preorders` to lock the inventory for the new order [saleor/checkout/complete_checkout.py:826-841]().
- **Payments**: Updates existing `Payment` or `TransactionItem` objects to point to the new order [saleor/checkout/complete_checkout.py:850-860]().
- **Cleanup**: Deletes the checkout object upon successful completion [saleor/checkout/complete_checkout.py:906]().

## Error Handling and Rollback

If completion fails (e.g., payment declined, stock vanished), the `_complete_checkout_fail_handler` is triggered [saleor/checkout/complete_checkout.py:33](). Its primary role is to release any voucher usage that was incremented during the preparation phase [saleor/checkout/complete_checkout.py:156-162]().

| Error Type | Source | Effect |
| :--- | :--- | :--- |
| `InsufficientStock` | `saleor/core/exceptions.py` | Aborts creation, returns line details |
| `NotApplicable` | `saleor/discount/models.py` | Voucher validation failure |
| `PaymentError` | `saleor/payment/gateway.py` | Aborts if payment cannot be processed |

Sources: [saleor/checkout/complete_checkout.py:33-178](), [saleor/checkout/complete_checkout.py:1239-1257]()

---

# Page: Order Management

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py](saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py)
- [saleor/checkout/models.py](saleor/checkout/models.py)
- [saleor/checkout/utils.py](saleor/checkout/utils.py)
- [saleor/core/management/commands/populatedb.py](saleor/core/management/commands/populatedb.py)
- [saleor/core/tests/test_core.py](saleor/core/tests/test_core.py)
- [saleor/core/utils/__init__.py](saleor/core/utils/__init__.py)
- [saleor/core/utils/random_data.py](saleor/core/utils/random_data.py)
- [saleor/graphql/order/mutations/draft_order_complete.py](saleor/graphql/order/mutations/draft_order_complete.py)
- [saleor/graphql/order/mutations/draft_order_create.py](saleor/graphql/order/mutations/draft_order_create.py)
- [saleor/graphql/order/mutations/draft_order_update.py](saleor/graphql/order/mutations/draft_order_update.py)
- [saleor/graphql/order/mutations/order_fulfill.py](saleor/graphql/order/mutations/order_fulfill.py)
- [saleor/graphql/order/mutations/order_update.py](saleor/graphql/order/mutations/order_update.py)
- [saleor/graphql/order/mutations/order_update_shipping.py](saleor/graphql/order/mutations/order_update_shipping.py)
- [saleor/graphql/order/mutations/utils.py](saleor/graphql/order/mutations/utils.py)
- [saleor/graphql/order/tests/mutations/test_draft_order_complete.py](saleor/graphql/order/tests/mutations/test_draft_order_complete.py)
- [saleor/graphql/order/tests/mutations/test_draft_order_create.py](saleor/graphql/order/tests/mutations/test_draft_order_create.py)
- [saleor/graphql/order/tests/mutations/test_draft_order_update.py](saleor/graphql/order/tests/mutations/test_draft_order_update.py)
- [saleor/graphql/order/tests/mutations/test_order_cancel.py](saleor/graphql/order/tests/mutations/test_order_cancel.py)
- [saleor/graphql/order/tests/mutations/test_order_confirm.py](saleor/graphql/order/tests/mutations/test_order_confirm.py)
- [saleor/graphql/order/tests/mutations/test_order_fulfill.py](saleor/graphql/order/tests/mutations/test_order_fulfill.py)
- [saleor/graphql/order/tests/mutations/test_order_line_delete.py](saleor/graphql/order/tests/mutations/test_order_line_delete.py)
- [saleor/graphql/order/tests/mutations/test_order_line_update.py](saleor/graphql/order/tests/mutations/test_order_line_update.py)
- [saleor/graphql/order/tests/mutations/test_order_lines_create.py](saleor/graphql/order/tests/mutations/test_order_lines_create.py)
- [saleor/graphql/order/tests/mutations/test_order_note_add.py](saleor/graphql/order/tests/mutations/test_order_note_add.py)
- [saleor/graphql/order/tests/mutations/test_order_note_update.py](saleor/graphql/order/tests/mutations/test_order_note_update.py)
- [saleor/graphql/order/tests/mutations/test_order_update.py](saleor/graphql/order/tests/mutations/test_order_update.py)
- [saleor/graphql/order/tests/mutations/test_order_update_shipping.py](saleor/graphql/order/tests/mutations/test_order_update_shipping.py)
- [saleor/graphql/product/enums.py](saleor/graphql/product/enums.py)
- [saleor/graphql/product/tests/queries/test_product_types_query.py](saleor/graphql/product/tests/queries/test_product_types_query.py)
- [saleor/graphql/product/tests/test_product_pagination.py](saleor/graphql/product/tests/test_product_pagination.py)
- [saleor/order/actions.py](saleor/order/actions.py)
- [saleor/order/migrations/0139_fix_undiscounted_total_on_lines.py](saleor/order/migrations/0139_fix_undiscounted_total_on_lines.py)
- [saleor/order/models.py](saleor/order/models.py)
- [saleor/order/notifications.py](saleor/order/notifications.py)
- [saleor/order/tasks.py](saleor/order/tasks.py)
- [saleor/order/tests/test_notifications.py](saleor/order/tests/test_notifications.py)
- [saleor/order/tests/test_order.py](saleor/order/tests/test_order.py)
- [saleor/order/tests/test_order_actions.py](saleor/order/tests/test_order_actions.py)
- [saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py](saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py)
- [saleor/order/tests/test_order_actions_refund_products.py](saleor/order/tests/test_order_actions_refund_products.py)
- [saleor/order/tests/test_order_utils.py](saleor/order/tests/test_order_utils.py)
- [saleor/order/tests/test_tasks.py](saleor/order/tests/test_tasks.py)
- [saleor/order/utils.py](saleor/order/utils.py)
- [saleor/plugins/admin_email/constants.py](saleor/plugins/admin_email/constants.py)
- [saleor/plugins/admin_email/notify_events.py](saleor/plugins/admin_email/notify_events.py)
- [saleor/plugins/admin_email/plugin.py](saleor/plugins/admin_email/plugin.py)
- [saleor/plugins/admin_email/tasks.py](saleor/plugins/admin_email/tasks.py)
- [saleor/plugins/admin_email/tests/conftest.py](saleor/plugins/admin_email/tests/conftest.py)
- [saleor/plugins/admin_email/tests/test_notify_events.py](saleor/plugins/admin_email/tests/test_notify_events.py)
- [saleor/plugins/admin_email/tests/test_plugin.py](saleor/plugins/admin_email/tests/test_plugin.py)
- [saleor/plugins/admin_email/tests/test_tasks.py](saleor/plugins/admin_email/tests/test_tasks.py)
- [saleor/plugins/email_common.py](saleor/plugins/email_common.py)
- [saleor/plugins/tests/test_email_common.py](saleor/plugins/tests/test_email_common.py)
- [saleor/plugins/user_email/constants.py](saleor/plugins/user_email/constants.py)
- [saleor/plugins/user_email/notify_events.py](saleor/plugins/user_email/notify_events.py)
- [saleor/plugins/user_email/plugin.py](saleor/plugins/user_email/plugin.py)
- [saleor/plugins/user_email/tasks.py](saleor/plugins/user_email/tasks.py)
- [saleor/plugins/user_email/tests/conftest.py](saleor/plugins/user_email/tests/conftest.py)
- [saleor/plugins/user_email/tests/test_notify_events.py](saleor/plugins/user_email/tests/test_notify_events.py)
- [saleor/plugins/user_email/tests/test_plugin.py](saleor/plugins/user_email/tests/test_plugin.py)
- [saleor/plugins/user_email/tests/test_tasks.py](saleor/plugins/user_email/tests/test_tasks.py)
- [saleor/product/migrations/0206_drop_digitalcontent_tables.py](saleor/product/migrations/0206_drop_digitalcontent_tables.py)
- [saleor/static/populatedb_data.json](saleor/static/populatedb_data.json)

</details>



Order Management in Saleor handles all aspects of orders after they have been created: processing payments, fulfilling orders, handling returns and refunds, tracking order status, managing order lifecycle events, and more. This page documents the core components and workflows of the order management system.

For information about the checkout process and order creation, see [Checkout Process](#4.1) and [Checkout Completion and Order Creation](#4.2).

## Order Data Model

The order management system is built around several key models that work together to track orders throughout their lifecycle.

### Order Model Diagram

```mermaid
classDiagram
    Order "1" -- "*" OrderLine
    Order "1" -- "*" Fulfillment
    Fulfillment "1" -- "*" FulfillmentLine
    FulfillmentLine "*" -- "1" OrderLine
    Order "1" -- "*" OrderEvent
    Order "1" -- "*" OrderGrantedRefund
    Order "*" -- "0..1" User
    Order "*" -- "1" Channel
    
    class Order {
        +id: UUID
        +number: Int
        +status: OrderStatus
        +user: User
        +user_email: String
        +created_at: DateTime
        +channel: Channel
        +billing_address: Address
        +shipping_address: Address
        +shipping_method: ShippingMethod
        +shipping_price_net_amount: Decimal
        +total_net_amount: Decimal
        +total_charged_amount: Decimal
        +authorize_status: OrderAuthorizeStatus
        +charge_status: OrderChargeStatus
    }
    
    class OrderLine {
        +id: UUID
        +order: Order
        +variant: ProductVariant
        +product_name: String
        +variant_name: String
        +quantity: Int
        +quantity_fulfilled: Int
        +unit_price_net_amount: Decimal
        +total_price_net_amount: Decimal
        +is_shipping_required: Boolean
    }
    
    class Fulfillment {
        +id: UUID
        +order: Order
        +status: FulfillmentStatus
        +tracking_number: String
        +created_at: DateTime
    }
    
    class FulfillmentLine {
        +fulfillment: Fulfillment
        +order_line: OrderLine
        +quantity: Int
        +stock: Stock
    }
    
    class OrderEvent {
        +id: UUID
        +date: DateTime
        +type: OrderEvents
        +order: Order
        +user: User
        +parameters: JSON
    }
    
    class OrderGrantedRefund {
        +id: UUID
        +order: Order
        +amount_value: Decimal
        +reason: String
        +status: OrderGrantedRefundStatus
    }
```

Sources: [saleor/order/models.py:109-220](), [saleor/order/models.py:1120-1160](), [saleor/order/models.py:1330-1360](), [saleor/order/models.py:1410-1430](), [saleor/order/models.py:1460-1490](), [saleor/order/models.py:1550-1580]().

### Core Model Descriptions

1. **Order**: The main model representing a customer order with status, pricing information, and shipping details. It uses a custom sequence for the `number` field [saleor/order/models.py:102-111]().
2. **OrderLine**: Individual items within an order including product information, quantities, and pricing [saleor/order/models.py:1120-1130]().
3. **Fulfillment**: Records of shipping/delivering products from an order. Statuses include `FULFILLED`, `CANCELED`, `RETURNED`, etc. [saleor/order/models.py:1330-1340]().
4. **FulfillmentLine**: Links items to fulfillments with specific quantities [saleor/order/models.py:1410-1420]().
5. **OrderEvent**: History of actions and status changes for auditing and tracking order lifecycle [saleor/order/models.py:1460-1470]().
6. **OrderGrantedRefund**: Represents approved refunds for an order, tracking the amount and status [saleor/order/models.py:1550-1560]().

The `OrderQueryset` provides manager methods to filter orders by state:
- `ready_to_fulfill()`: Paid but unfulfilled/partially fulfilled orders [saleor/order/models.py:65-77]().
- `ready_to_capture()`: Orders with preauthorized payments [saleor/order/models.py:79-92]().
- `confirmed()`: Excludes draft and unconfirmed orders [saleor/order/models.py:53-55]().

## Order Lifecycle and States

Orders in Saleor follow a defined lifecycle with various states that represent the progress from creation to completion.

### Order Status Flow

```mermaid
stateDiagram-v2
    [*] --> DRAFT: Create draft order
    DRAFT --> UNCONFIRMED: Checkout completion
    UNCONFIRMED --> UNFULFILLED: Order confirmation
    UNFULFILLED --> PARTIALLY_FULFILLED: Fulfill some items
    UNFULFILLED --> FULFILLED: Fulfill all items
    PARTIALLY_FULFILLED --> FULFILLED: Fulfill remaining items
    FULFILLED --> PARTIALLY_RETURNED: Return some items
    FULFILLED --> RETURNED: Return all items
    PARTIALLY_FULFILLED --> PARTIALLY_RETURNED: Return some items
    PARTIALLY_RETURNED --> RETURNED: Return remaining items
    DRAFT --> CANCELED: Cancel order
    UNCONFIRMED --> CANCELED: Cancel order
    UNFULFILLED --> CANCELED: Cancel order
    PARTIALLY_FULFILLED --> CANCELED: Cancel order
    UNCONFIRMED --> EXPIRED: Order expires
```

Sources: [saleor/order/models.py:117-119](), [saleor/order/utils.py:159-190]().

### Order Status Determination

The order status is determined by the `refresh_order_status` function, which calculates the appropriate status based on:
1. Total ordered quantity.
2. Quantity fulfilled.
3. Quantity returned.
4. Quantity awaiting approval.

This calculation accounts for replacements by subtracting `quantity_replaced` from the totals [saleor/order/utils.py:127-156]().

## Payment Process

Orders track payment status through both authorization and charge statuses, corresponding to the modern `TransactionItem` architecture or legacy `Payment` model.

### Payment Status Flow

```mermaid
flowchart TD
    A["Order Created"] --> B["Payment Process"]
    B --> C{"Authorize Payment"}
    C -->|"Success"| D["Authorized"]
    C -->|"Failure"| E["Authorization Failed"]
    D --> F{"Capture Payment"}
    F -->|"Full Amount"| G["Fully Paid"]
    F -->|"Partial Amount"| H["Partially Paid"]
    F -->|"Failure"| I["Capture Failed"]
    G --> J{"Refund Possible"}
    J -->|"Partial Refund"| K["Partially Refunded"]
    J -->|"Full Refund"| L["Fully Refunded"]
    D -->|"Cancel Authorization"| M["Void Payment"]
```

Sources: [saleor/order/actions.py:442-530](), [saleor/order/models.py:120-131](), [saleor/order/utils.py:55-63]().

### Payment-Related Actions

The system provides several functions for handling payments:
1. **order_authorized**: Updates `authorize_status` and triggers `ORDER_UPDATED` webhooks [saleor/order/actions.py:442-466]().
2. **order_charged**: Updates `charge_status`, checks if the order is fully paid, and handles post-payment logic [saleor/order/actions.py:469-498]().
3. **order_refunded**: Processes refund events and updates order financial data [saleor/order/actions.py:532-582]().
4. **handle_fully_paid_order**: Triggered when `total_charged_amount` meets or exceeds `total_gross_amount`. It can automatically fulfill digital gift cards [saleor/order/actions.py:367-405]().

## Fulfillment Process

Fulfillment is the process of preparing and shipping items.

### Fulfillment Workflow

```mermaid
flowchart TD
    A["Order"] --> B{"fulfill_order_lines()"}
    B --> C["Create Fulfillment Record"]
    C --> D{"Item Type?"}
    D -->|"Physical Items"| E["Deallocate Stock"]
    E --> F["Decrease Stock"]
    D -->|"Digital Items"| G["Digital Content Logic"]
    F --> H["Update Fulfillment Status"]
    G --> H
    H --> I["Send Confirmation"]
```

Sources: [saleor/order/actions.py:1043-1128](), [saleor/order/utils.py:564-582]().

### Key Fulfillment Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `fulfill_order_lines()` | Logic for creating a fulfillment and moving stock from allocated to sold | [saleor/order/actions.py:1043-1128]() |
| `automatically_fulfill_digital_lines()` | Handles non-shippable digital products immediately after payment | [saleor/order/actions.py:1131-1170]() |
| `cancel_fulfillment()` | Reverses fulfillment, restocking items and updating order status | [saleor/order/actions.py:1212-1248]() |
| `restock_fulfillment_lines()` | Core utility for returning items to stock levels | [saleor/order/utils.py:683-695]() |

## Refunds and Returns

Saleor handles post-purchase reversals through specific fulfillment statuses.

### Refund and Return Workflow

```mermaid
flowchart TD
    A["Fulfilled Order"] --> B{"Action"}
    B -->|"Return"| C["create_fulfillments_for_returned_products"]
    B -->|"Refund"| D["create_refund_fulfillment"]
    C --> E["Status: RETURNED"]
    D --> F["Status: REFUNDED"]
    E --> G["restock_fulfillment_lines"]
    F --> G
```

Sources: [saleor/order/actions.py:1377-1457](), [saleor/order/actions.py:1458-1540]().

### Granted Refunds

The `OrderGrantedRefund` model allows tracking refunds that have been approved but not necessarily processed by a payment gateway yet. It tracks which specific `OrderLine` items are being refunded [saleor/order/models.py:1550-1610]().

## Order Events and Monitoring

Saleor tracks all actions via the `OrderEvent` model.

### Order Event Types

Key events defined in `OrderEvents` enum [saleor/order/__init__.py:38-120]():
- `PLACED`: Order creation.
- `ORDER_FULLY_PAID`: Financial completion.
- `FULFILLMENT_CANCELED`: Reversal of shipping.
- `ORDER_MARKED_AS_PAID`: Manual administrative override.

Events can store rich data in `parameters` [saleor/order/models.py:906-944]().

## Integration with Other Systems

### Order Management System Integrations

```mermaid
flowchart TD
    subgraph "Order Domain"
        OM["OrderManager"]
        OA["Order Actions"]
    end
    
    subgraph "Warehouse Domain"
        WM["Warehouse Management"]
    end
    
    subgraph "Payment Domain"
        PM["Payment/Transaction Models"]
    end

    OA -->|"decrease_stock()"| WM
    OA -->|"deallocate_stock()"| WM
    OM -->|"ready_to_capture()"| PM
    OA -->|"update_order_charge_data()"| PM
```

Sources: [saleor/order/actions.py:33-37](), [saleor/order/models.py:79-92]().

## Order Management Utilities

### Core Utilities

- `recalculate_order_weight`: Iterates through `order.lines` to update the total weight based on product variant weights [saleor/order/utils.py:111-125]().
- `invalidate_order_prices`: Sets `should_refresh_prices = True` for draft or unconfirmed orders [saleor/order/utils.py:93-110]().
- `update_order_status`: Atomic operation that locks the order and refreshes its status based on fulfillment quantities [saleor/order/utils.py:192-205]().

Sources: [saleor/order/utils.py:93-205]().

---

# Page: Payment System

# Payment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/core/payments.py](saleor/core/payments.py)
- [saleor/graphql/meta/permissions.py](saleor/graphql/meta/permissions.py)
- [saleor/graphql/meta/resolvers.py](saleor/graphql/meta/resolvers.py)
- [saleor/graphql/meta/tests/test_meta_queries.py](saleor/graphql/meta/tests/test_meta_queries.py)
- [saleor/graphql/meta/types.py](saleor/graphql/meta/types.py)
- [saleor/graphql/payment/resolvers.py](saleor/graphql/payment/resolvers.py)
- [saleor/graphql/payment/schema.py](saleor/graphql/payment/schema.py)
- [saleor/graphql/payment/tests/queries/test_transaction.py](saleor/graphql/payment/tests/queries/test_transaction.py)
- [saleor/graphql/payment/types.py](saleor/graphql/payment/types.py)
- [saleor/payment/__init__.py](saleor/payment/__init__.py)
- [saleor/payment/gateway.py](saleor/payment/gateway.py)
- [saleor/payment/gateways/dummy/plugin.py](saleor/payment/gateways/dummy/plugin.py)
- [saleor/payment/gateways/stripe/consts.py](saleor/payment/gateways/stripe/consts.py)
- [saleor/payment/gateways/stripe/plugin.py](saleor/payment/gateways/stripe/plugin.py)
- [saleor/payment/gateways/stripe/stripe_api.py](saleor/payment/gateways/stripe/stripe_api.py)
- [saleor/payment/gateways/stripe/tests/conftest.py](saleor/payment/gateways/stripe/tests/conftest.py)
- [saleor/payment/gateways/stripe/tests/test_plugin.py](saleor/payment/gateways/stripe/tests/test_plugin.py)
- [saleor/payment/gateways/stripe/tests/test_plugin_deprecated.py](saleor/payment/gateways/stripe/tests/test_plugin_deprecated.py)
- [saleor/payment/gateways/stripe/tests/test_stripe_api.py](saleor/payment/gateways/stripe/tests/test_stripe_api.py)
- [saleor/payment/gateways/stripe/tests/test_webhooks.py](saleor/payment/gateways/stripe/tests/test_webhooks.py)
- [saleor/payment/gateways/stripe/webhooks.py](saleor/payment/gateways/stripe/webhooks.py)
- [saleor/payment/interface.py](saleor/payment/interface.py)
- [saleor/payment/models.py](saleor/payment/models.py)
- [saleor/payment/tests/test_gateway.py](saleor/payment/tests/test_gateway.py)
- [saleor/payment/tests/test_payment.py](saleor/payment/tests/test_payment.py)
- [saleor/payment/utils.py](saleor/payment/utils.py)

</details>



This document covers Saleor's comprehensive payment processing system, which handles payment authorization, capture, refunds, and integrations with multiple payment gateways through a plugin-based architecture. The system supports both traditional payment flows and modern transaction-based processing with webhook support.

For detailed implementation of payment processing logic, including the differences between legacy `Payment` and modern `TransactionItem` models, see **[Payment Core](#5.1)**. For specific payment gateway integrations like Stripe and the dummy gateway, see **[Payment Gateways](#5.2)**.

## Architecture Overview

Saleor's payment system is built around a plugin-based architecture that allows for multiple payment gateway integrations while maintaining a consistent interface for payment operations.

### Payment System Architecture

```mermaid
graph TB
    subgraph "GraphQL API Layer"
        PaymentAPI["Payment API (saleor/graphql/payment/schema.py)"]
        CheckoutAPI["Checkout API"]
        TransactionAPI["Transaction API"]
    end
    
    subgraph "Payment Core"
        Gateway["payment/gateway.py"]
        PaymentInterface["payment/interface.py"]
        Models["TransactionItem & Payment Models (saleor/payment/models.py)"]
    end
    
    subgraph "Plugin System"
        PluginsManager["PluginsManager (saleor/plugins/manager.py)"]
        BasePlugin["BasePlugin"]
    end
    
    subgraph "Payment Gateways"
        StripePlugin["StripeGatewayPlugin (saleor/payment/gateways/stripe/plugin.py)"]
        DummyPlugin["DummyGatewayPlugin"]
    end
    
    subgraph "External Services"
        StripeAPI["Stripe API"]
        Webhooks["Stripe Webhooks (saleor/payment/gateways/stripe/webhooks.py)"]
    end
    
    PaymentAPI --> Gateway
    CheckoutAPI --> Gateway
    TransactionAPI --> Gateway
    
    Gateway --> PaymentInterface
    Gateway --> Models
    
    PaymentInterface --> PluginsManager
    PluginsManager --> BasePlugin
    
    BasePlugin --> StripePlugin
    BasePlugin --> DummyPlugin
    
    StripePlugin --> StripeAPI
    StripeAPI --> Webhooks
    Webhooks --> StripePlugin
```

Sources: [saleor/payment/gateway.py:1-45](), [saleor/payment/models.py:31-186](), [saleor/payment/interface.py:1-160](), [saleor/graphql/payment/schema.py:59-128]()

## Payment Processing Flow

The payment system supports multiple transaction types and processing patterns, from simple direct charges to complex authorize-capture flows with webhook confirmations. Saleor distinguishes between the legacy `Payment` flow and the modern `TransactionItem` flow.

### Transaction Management and Recalculation

The system includes utilities to maintain the financial integrity of checkouts and orders. Functions like `recalculate_transaction_amounts` ensure that authorized, charged, and refunded values are accurately reflected on the `TransactionItem` [saleor/payment/utils.py:89-90]().

```mermaid
graph TD
    [TransactionEventReport] --> [recalculate_transaction_amounts]
    [recalculate_transaction_amounts] --> [TransactionItem]
    [TransactionItem] -- "updates" --> [Order/Checkout]
```

Sources: [saleor/payment/utils.py:101-162](), [saleor/payment/transaction_item_calculations.py:1-50]()

## Key Components

### Payment Interface

The `interface.py` file defines the standard data structures and contracts that all payment plugins must implement. It uses dataclasses to ensure type safety across the plugin boundary.

| Dataclass | Purpose | Definition |
|-----------|---------|------------|
| `TransactionItem` | The modern model representing a single financial interaction | [saleor/payment/models.py:31-186]() |
| `PaymentData` | Information required to process a legacy payment | [saleor/payment/interface.py:255-275]() |
| `TransactionData` | Result of a transaction operation | [saleor/payment/interface.py:160-167]() |
| `TransactionSessionData` | Data for initializing a payment session | [saleor/payment/interface.py:183-190]() |

### Core Gateway Functions

The gateway module provides the main entry points for payment operations, utilizing decorators to handle common logic:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `request_charge_action` | Requests a charge for a specific `TransactionItem` | [saleor/payment/gateway.py:94-128]() |
| `request_refund_action` | Requests a refund for a specific `TransactionItem` | [saleor/payment/gateway.py:130-167]() |
| `request_cancelation_action` | Requests a cancellation/void for a `TransactionItem` | [saleor/payment/gateway.py:169-204]() |
| `payment_postprocess` | Standardized cleanup after a payment operation | [saleor/payment/gateway.py:65-71]() |

Sources: [saleor/payment/gateway.py:55-91](), [saleor/payment/interface.py:112-158]()

## Modern Transaction System

Saleor has moved towards a more flexible `TransactionItem` architecture. Unlike the legacy `Payment` model, `TransactionItem` is designed to handle multiple asynchronous events and complex flows like partial captures and multiple refunds per order.

### Transaction Request System

Modern payment processing uses a transaction request pattern for operations requiring external approval via Apps or Plugins:

```mermaid
graph LR
    subgraph "Request Initiation"
        Mutation["TransactionRequestAction (saleor/graphql/payment/schema.py)"]
        RequestFunc["request_charge_action (saleor/payment/gateway.py)"]
    end
    
    subgraph "Plugin/Webhook Handling"
        Manager["PluginsManager.transaction_charge_requested"]
        Webhook["TRANSACTION_CHARGE_REQUESTED Webhook"]
    end
    
    subgraph "Completion"
        ExternalApp["External Payment App"]
        Report["TransactionEventReport mutation"]
        Recalc["recalculate_transaction_amounts"]
    end
    
    Mutation --> RequestFunc
    RequestFunc --> Manager
    Manager --> Webhook
    Webhook --> ExternalApp
    ExternalApp --> Report
    Report --> Recalc
```

Sources: [saleor/payment/gateway.py:94-119](), [saleor/graphql/payment/schema.py:181-185](), [saleor/payment/utils.py:89-90]()

## Gateway Integration Architecture

### Plugin Registration and Configuration

Payment gateways are implemented as plugins. For example, the `StripeGatewayPlugin` defines its own `CONFIG_STRUCTURE` and `DEFAULT_CONFIGURATION` to handle API keys and webhook secrets [saleor/payment/gateways/stripe/plugin.py:60-107]().

### Webhook Processing

Webhooks are critical for modern gateways to report asynchronous status changes. The Stripe implementation validates signatures using `construct_stripe_event` before dispatching to specific handlers like `handle_successful_payment_intent` [saleor/payment/gateways/stripe/webhooks.py:51-105]().

Sources: [saleor/payment/gateways/stripe/plugin.py:131-142](), [saleor/payment/gateways/stripe/webhooks.py:83-91]()

## Error Handling and Security

### Payment Error Management

- `PaymentError`: General exception for payment-related issues [saleor/payment/__init__.py:4-11]().
- `TransactionItemIdempotencyUniqueError`: Specifically for handling duplicate transaction requests [saleor/payment/__init__.py:18-19]().
- `raise_payment_error`: A decorator that checks `is_success` on gateway responses and raises `PaymentError` if false [saleor/payment/gateway.py:55-62]().

### Security and Permissions

- `PaymentPermissions.HANDLE_PAYMENTS`: Required for most transaction-related mutations [saleor/graphql/payment/schema.py:102-103]().
- `OrderPermissions.MANAGE_ORDERS`: Required to view full payment details and history [saleor/graphql/payment/types.py:173-187]().
- `payment_owned_by_user`: Utility to ensure a user only accesses their own payment data [saleor/payment/utils.py:30-30]().

Sources: [saleor/payment/__init__.py:37-50](), [saleor/graphql/payment/resolvers.py:47-73](), [saleor/graphql/meta/permissions.py:13-26]()

---

# Page: Payment Core

# Payment Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/giftcard/const.py](saleor/giftcard/const.py)
- [saleor/giftcard/gateway.py](saleor/giftcard/gateway.py)
- [saleor/giftcard/migrations/0024_alter_giftcardevent_type.py](saleor/giftcard/migrations/0024_alter_giftcardevent_type.py)
- [saleor/giftcard/tests/test_gateway.py](saleor/giftcard/tests/test_gateway.py)
- [saleor/graphql/meta/permissions.py](saleor/graphql/meta/permissions.py)
- [saleor/graphql/meta/resolvers.py](saleor/graphql/meta/resolvers.py)
- [saleor/graphql/meta/tests/test_meta_queries.py](saleor/graphql/meta/tests/test_meta_queries.py)
- [saleor/graphql/meta/types.py](saleor/graphql/meta/types.py)
- [saleor/graphql/order/mutations/order_grant_refund_create.py](saleor/graphql/order/mutations/order_grant_refund_create.py)
- [saleor/graphql/order/mutations/order_grant_refund_update.py](saleor/graphql/order/mutations/order_grant_refund_update.py)
- [saleor/graphql/order/mutations/order_grant_refund_utils.py](saleor/graphql/order/mutations/order_grant_refund_utils.py)
- [saleor/graphql/order/tests/mutations/test_order_grant_refund_create.py](saleor/graphql/order/tests/mutations/test_order_grant_refund_create.py)
- [saleor/graphql/order/tests/mutations/test_order_grant_refund_update.py](saleor/graphql/order/tests/mutations/test_order_grant_refund_update.py)
- [saleor/graphql/payment/mutations/transaction/shared.py](saleor/graphql/payment/mutations/transaction/shared.py)
- [saleor/graphql/payment/mutations/transaction/transaction_create.py](saleor/graphql/payment/mutations/transaction/transaction_create.py)
- [saleor/graphql/payment/mutations/transaction/transaction_event_report.py](saleor/graphql/payment/mutations/transaction/transaction_event_report.py)
- [saleor/graphql/payment/mutations/transaction/transaction_initialize.py](saleor/graphql/payment/mutations/transaction/transaction_initialize.py)
- [saleor/graphql/payment/mutations/transaction/transaction_process.py](saleor/graphql/payment/mutations/transaction/transaction_process.py)
- [saleor/graphql/payment/mutations/transaction/transaction_request_action.py](saleor/graphql/payment/mutations/transaction/transaction_request_action.py)
- [saleor/graphql/payment/mutations/transaction/transaction_request_refund_for_granted_refund.py](saleor/graphql/payment/mutations/transaction/transaction_request_refund_for_granted_refund.py)
- [saleor/graphql/payment/mutations/transaction/transaction_update.py](saleor/graphql/payment/mutations/transaction/transaction_update.py)
- [saleor/graphql/payment/mutations/transaction/utils.py](saleor/graphql/payment/mutations/transaction/utils.py)
- [saleor/graphql/payment/resolvers.py](saleor/graphql/payment/resolvers.py)
- [saleor/graphql/payment/schema.py](saleor/graphql/payment/schema.py)
- [saleor/graphql/payment/tests/mutations/test_transaction_create.py](saleor/graphql/payment/tests/mutations/test_transaction_create.py)
- [saleor/graphql/payment/tests/mutations/test_transaction_event_report.py](saleor/graphql/payment/tests/mutations/test_transaction_event_report.py)
- [saleor/graphql/payment/tests/mutations/test_transaction_initialize.py](saleor/graphql/payment/tests/mutations/test_transaction_initialize.py)
- [saleor/graphql/payment/tests/mutations/test_transaction_process.py](saleor/graphql/payment/tests/mutations/test_transaction_process.py)
- [saleor/graphql/payment/tests/mutations/test_transaction_request_action.py](saleor/graphql/payment/tests/mutations/test_transaction_request_action.py)
- [saleor/graphql/payment/tests/mutations/test_transaction_update.py](saleor/graphql/payment/tests/mutations/test_transaction_update.py)
- [saleor/graphql/payment/tests/queries/test_transaction.py](saleor/graphql/payment/tests/queries/test_transaction.py)
- [saleor/graphql/payment/tests/test_utils.py](saleor/graphql/payment/tests/test_utils.py)
- [saleor/graphql/payment/types.py](saleor/graphql/payment/types.py)
- [saleor/graphql/payment/utils.py](saleor/graphql/payment/utils.py)
- [saleor/payment/__init__.py](saleor/payment/__init__.py)
- [saleor/payment/interface.py](saleor/payment/interface.py)
- [saleor/payment/models.py](saleor/payment/models.py)
- [saleor/payment/tests/test_payment.py](saleor/payment/tests/test_payment.py)
- [saleor/payment/utils.py](saleor/payment/utils.py)
- [saleor/plugins/webhook/tests/test_list_stored_payment_methods_webhook.py](saleor/plugins/webhook/tests/test_list_stored_payment_methods_webhook.py)
- [saleor/plugins/webhook/tests/test_payment_gateway_initialize_tokenization.py](saleor/plugins/webhook/tests/test_payment_gateway_initialize_tokenization.py)
- [saleor/plugins/webhook/tests/test_payment_method_initialize_tokenization.py](saleor/plugins/webhook/tests/test_payment_method_initialize_tokenization.py)
- [saleor/plugins/webhook/tests/test_payment_method_process_tokenization.py](saleor/plugins/webhook/tests/test_payment_method_process_tokenization.py)
- [saleor/plugins/webhook/tests/test_stored_payment_method_request_delete.py](saleor/plugins/webhook/tests/test_stored_payment_method_request_delete.py)
- [saleor/webhook/const.py](saleor/webhook/const.py)
- [saleor/webhook/response_schemas/payment.py](saleor/webhook/response_schemas/payment.py)
- [saleor/webhook/response_schemas/transaction.py](saleor/webhook/response_schemas/transaction.py)
- [saleor/webhook/response_schemas/utils/annotations.py](saleor/webhook/response_schemas/utils/annotations.py)
- [saleor/webhook/response_schemas/utils/helpers.py](saleor/webhook/response_schemas/utils/helpers.py)
- [saleor/webhook/tests/response_schemas/test_helpers.py](saleor/webhook/tests/response_schemas/test_helpers.py)
- [saleor/webhook/tests/response_schemas/test_payment.py](saleor/webhook/tests/response_schemas/test_payment.py)
- [saleor/webhook/tests/response_schemas/test_transaction.py](saleor/webhook/tests/response_schemas/test_transaction.py)
- [saleor/webhook/tests/test_utils.py](saleor/webhook/tests/test_utils.py)
- [saleor/webhook/transport/list_stored_payment_methods.py](saleor/webhook/transport/list_stored_payment_methods.py)
- [saleor/webhook/transport/tests/test_list_stored_payment_methods.py](saleor/webhook/transport/tests/test_list_stored_payment_methods.py)

</details>



## Purpose and Scope

The Payment Core system provides the foundational infrastructure for processing payments in Saleor. It handles payment authorization, capture, refund, and void operations through a pluggable architecture that supports both legacy `Payment` plugins and the modern `TransactionItem` architecture driven by asynchronous apps and webhooks. This system manages the complete payment lifecycle from initial payment creation through final settlement.

For information about specific payment gateway implementations, see [Payment Gateways](#5.2). For details about the GraphQL payment API, see [Payment API](#2.5).

## Core Architecture

The Payment Core is built around two primary architectures: the legacy plugin-based `Payment` model and the modern, more flexible `TransactionItem` architecture.

### Payment Models Architecture

```mermaid
erDiagram
    Payment ||--o{ Transaction : "has legacy transactions"
    Payment ||--o{ TransactionItem : "has new transactions"
    TransactionItem ||--o{ TransactionEvent : "has events"
    Payment ||--o| Checkout : "belongs to"
    Payment ||--o| Order : "belongs to"
    TransactionItem ||--o| Checkout : "belongs to"
    TransactionItem ||--o| Order : "belongs to"
    TransactionItem ||--o| App : "owned by"
    TransactionItem ||--o| GiftCard : "associated with"
    
    Payment {
        int id
        string gateway
        boolean is_active
        string charge_status
        decimal total
        decimal captured_amount
        string currency
    }
    
    TransactionItem {
        uuid token
        string psp_reference
        decimal authorized_value
        decimal charged_value
        decimal refunded_value
        decimal canceled_value
        array available_actions
        string idempotency_key
        boolean last_refund_success
    }
    
    TransactionEvent {
        int id
        string type
        decimal amount_value
        string psp_reference
        string message
        boolean include_in_calculations
    }
    
    Transaction {
        int id
        string kind
        boolean is_success
        decimal amount
    }
```

Sources: [saleor/payment/models.py:31-189](), [saleor/payment/models.py:255-336](), [saleor/payment/models.py:406-488]()

### Payment Gateway Orchestration

Saleor supports two main ways to integrate payments:
1.  **Legacy Plugins**: Direct Python integrations within the Saleor core or as plugins.
2.  **Saleor Apps (Webhooks)**: Asynchronous communication with external apps using the `TransactionItem` flow.

```mermaid
graph TB
    subgraph "GraphQL Mutation Layer"
        TransactionCreate["transactionCreate"]
        TransactionReport["transactionEventReport"]
        PaymentCapture["paymentCapture (Legacy)"]
    end
    
    subgraph "Core Logic & Utilities"
        Recalculate["recalculate_transaction_amounts()"]
        SourceObj["get_source_object()"]
        ProcessOrder["process_order_or_checkout_with_transaction()"]
    end
    
    subgraph "Integration Layer"
        PluginsManager["PluginsManager"]
        WebhookSystem["Webhook System"]
    end
    
    TransactionCreate --> SourceObj
    TransactionReport --> Recalculate
    Recalculate --> ProcessOrder
    ProcessOrder --> WebhookSystem
    PaymentCapture --> PluginsManager
```

Sources: [saleor/payment/utils.py:89-90](), [saleor/graphql/payment/mutations/transaction/transaction_event_report.py:23-34](), [saleor/payment/transaction_item_calculations.py:1-20]()

## Payment Data Structures

### Core Interface Types

The payment system defines several key data structures for communication between components, defined as dataclasses in `interface.py`.

| Type | Purpose | File Location |
|------|---------|---------------|
| `PaymentData` | Contains all payment information for legacy gateway processing | [saleor/payment/interface.py:376-417]() |
| `TransactionSessionData` | Context for a payment session involving `TransactionItem` | [saleor/payment/interface.py:183-190]() |
| `TransactionRequestResponse` | Response structure for transaction actions | [saleor/payment/interface.py:155-157]() |
| `PaymentMethodDetails` | Normalized details about the payment method (card, etc.) | [saleor/payment/interface.py:132-140]() |
| `TransactionActionData` | Data for performing actions (charge, refund) on a transaction | [saleor/payment/interface.py:112-119]() |

### Payment Status Enums

The system uses several enums to track the state of money movement:

*   **`ChargeStatus`**: Represents the high-level status of a legacy `Payment` (e.g., `FULLY_CHARGED`, `PARTIALLY_REFUNDED`). [saleor/payment/__init__.py:94-126]()
*   **`TransactionKind`**: Defines the type of legacy transaction (e.g., `AUTH`, `CAPTURE`, `REFUND`, `VOID`). [saleor/payment/__init__.py:52-92]()
*   **`TransactionEventType`**: The granular events that drive the `TransactionItem` state machine (e.g., `CHARGE_SUCCESS`, `REFUND_REQUEST`). [saleor/payment/__init__.py:170-214]()
*   **`TransactionAction`**: Actions that can be requested on a transaction (e.g., `CHARGE`, `REFUND`, `CANCEL`). [saleor/payment/__init__.py:150-168]()

## Transaction Processing

### Modern Transaction Architecture (TransactionItem)

The `TransactionItem` architecture is designed for Saleor Apps. Instead of a synchronous plugin call, Saleor tracks granular events.

```mermaid
sequenceDiagram
    participant App as Payment App
    participant GQL as GraphQL (transactionEventReport)
    participant Core as Payment Core
    participant DB as Database

    App->>GQL: Report CHARGE_SUCCESS (PSP Reference, Amount)
    GQL->>Core: transaction_item_qs_select_for_update()
    Core->>Core: recalculate_transaction_amounts()
    Core->>Core: process_order_or_checkout_with_transaction()
    Core->>DB: Update TransactionItem (charged_value)
    Core->>DB: Update Order/Checkout (total_charged)
    Core->>GQL: Return Updated Transaction
    GQL-->>App: Success
```

Sources: [saleor/graphql/payment/mutations/transaction/transaction_event_report.py:65-188](), [saleor/payment/utils.py:101-143]()

### Amount Recalculation Logic

When a new `TransactionEvent` is reported, Saleor triggers `recalculate_transaction_amounts`. This function sums up events based on their type and `include_in_calculations` flag to update the following fields on `TransactionItem`:
*   `authorized_value`
*   `charged_value`
*   `refunded_value`
*   `canceled_value`
*   Pending counterparts (e.g., `charge_pending_value`)

Sources: [saleor/payment/transaction_item_calculations.py:22-100](), [saleor/payment/models.py:47-111]()

## Legacy vs Modern Architecture

Saleor is currently in a transition period between two payment architectures.

| Feature | Legacy (`Payment`) | Modern (`TransactionItem`) |
| :--- | :--- | :--- |
| **Model** | `Payment` & `Transaction` | `TransactionItem` & `TransactionEvent` |
| **Primary Integration** | Plugins (Python) | Apps (Webhooks/GraphQL) |
| **Communication** | Synchronous | Asynchronous (Event-driven) |
| **Multi-payment** | Limited | Native support for multiple transactions |
| **GraphQL Type** | `Payment` | `TransactionItem` |

Sources: [saleor/payment/models.py:31-189](), [saleor/payment/models.py:255-336](), [saleor/graphql/payment/types.py:53-140]()

## Core Utilities and Helpers

### Lock Management
To prevent race conditions during concurrent payment updates, Saleor uses specific locking utilities:
*   `get_checkout_and_transaction_item_locked_for_update`: Locks both the checkout and the transaction. [saleor/payment/lock_objects.py:30-58]()
*   `get_order_and_transaction_item_locked_for_update`: Locks both the order and the transaction. [saleor/payment/lock_objects.py:61-89]()

### Payment Line Information
Gateways often require detailed line item information for fraud detection or tax calculation. The system provides helpers to extract this from both checkouts and orders:
*   `create_checkout_payment_lines_information`: Fetches lines, calculates taxes via plugins, and formats for gateways. [saleor/payment/utils.py:182-225]()
*   `create_order_payment_lines_information`: Similar logic for existing orders. [saleor/payment/utils.py:228-251]()

### Refund Handling
The system manages `last_refund_success` to track if the most recent refund attempt failed, which impacts whether a checkout is considered "refundable".
*   `_recalculate_last_refund_success_for_transaction`: Internal logic to determine success based on event types like `REFUND_SUCCESS` or `REFUND_FAILURE`. [saleor/payment/utils.py:101-143]()

## Integration with Orders and Checkouts

Transactions are linked to either a `Checkout` or an `Order`. When a transaction is updated, Saleor triggers side effects to keep the parent object's financial status in sync.

```mermaid
graph TD
    subgraph "Transaction Side Effects"
        T_Update["transactionEventReport / transactionUpdate"]
        Calc["recalculate_transaction_amounts"]
        
        subgraph "Checkout Context"
            C_Sync["transaction_amounts_for_checkout_updated"]
            C_Ref["update_refundable_for_checkout"]
        end
        
        subgraph "Order Context"
            O_Sync["updates_amounts_for_order"]
            O_Stat["refresh_order_status"]
            O_Evt["order_transaction_updated"]
        end
    end
    
    T_Update --> Calc
    Calc --> C_Sync
    Calc --> O_Sync
    C_Sync --> C_Ref
    O_Sync --> O_Stat
    O_Sync --> O_Evt
```

Sources: [saleor/payment/utils.py:20-47](), [saleor/payment/utils.py:146-162](), [saleor/graphql/payment/mutations/transaction/transaction_event_report.py:23-34]()

---

# Page: Payment Gateways

# Payment Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/core/payments.py](saleor/core/payments.py)
- [saleor/graphql/invoice/mutations/__init__.py](saleor/graphql/invoice/mutations/__init__.py)
- [saleor/graphql/invoice/mutations/invoice_create.py](saleor/graphql/invoice/mutations/invoice_create.py)
- [saleor/graphql/invoice/mutations/invoice_delete.py](saleor/graphql/invoice/mutations/invoice_delete.py)
- [saleor/graphql/invoice/mutations/invoice_request.py](saleor/graphql/invoice/mutations/invoice_request.py)
- [saleor/graphql/invoice/mutations/invoice_request_delete.py](saleor/graphql/invoice/mutations/invoice_request_delete.py)
- [saleor/graphql/invoice/mutations/invoice_send_notification.py](saleor/graphql/invoice/mutations/invoice_send_notification.py)
- [saleor/graphql/invoice/mutations/invoice_update.py](saleor/graphql/invoice/mutations/invoice_update.py)
- [saleor/graphql/invoice/tests/test_invoice_create.py](saleor/graphql/invoice/tests/test_invoice_create.py)
- [saleor/graphql/invoice/tests/test_invoice_delete.py](saleor/graphql/invoice/tests/test_invoice_delete.py)
- [saleor/graphql/invoice/tests/test_invoice_request.py](saleor/graphql/invoice/tests/test_invoice_request.py)
- [saleor/graphql/invoice/tests/test_invoice_request_delete.py](saleor/graphql/invoice/tests/test_invoice_request_delete.py)
- [saleor/graphql/invoice/tests/test_invoice_update.py](saleor/graphql/invoice/tests/test_invoice_update.py)
- [saleor/payment/gateway.py](saleor/payment/gateway.py)
- [saleor/payment/gateways/dummy/__init__.py](saleor/payment/gateways/dummy/__init__.py)
- [saleor/payment/gateways/dummy/plugin.py](saleor/payment/gateways/dummy/plugin.py)
- [saleor/payment/gateways/dummy/tests/test_dummy.py](saleor/payment/gateways/dummy/tests/test_dummy.py)
- [saleor/payment/gateways/dummy_credit_card/plugin.py](saleor/payment/gateways/dummy_credit_card/plugin.py)
- [saleor/payment/gateways/dummy_credit_card/tests/test_dummy_credit_card.py](saleor/payment/gateways/dummy_credit_card/tests/test_dummy_credit_card.py)
- [saleor/payment/gateways/stripe/__init__.py](saleor/payment/gateways/stripe/__init__.py)
- [saleor/payment/gateways/stripe/consts.py](saleor/payment/gateways/stripe/consts.py)
- [saleor/payment/gateways/stripe/plugin.py](saleor/payment/gateways/stripe/plugin.py)
- [saleor/payment/gateways/stripe/stripe_api.py](saleor/payment/gateways/stripe/stripe_api.py)
- [saleor/payment/gateways/stripe/tests/conftest.py](saleor/payment/gateways/stripe/tests/conftest.py)
- [saleor/payment/gateways/stripe/tests/test_plugin.py](saleor/payment/gateways/stripe/tests/test_plugin.py)
- [saleor/payment/gateways/stripe/tests/test_plugin_deprecated.py](saleor/payment/gateways/stripe/tests/test_plugin_deprecated.py)
- [saleor/payment/gateways/stripe/tests/test_stripe_api.py](saleor/payment/gateways/stripe/tests/test_stripe_api.py)
- [saleor/payment/gateways/stripe/tests/test_webhooks.py](saleor/payment/gateways/stripe/tests/test_webhooks.py)
- [saleor/payment/gateways/stripe/webhooks.py](saleor/payment/gateways/stripe/webhooks.py)
- [saleor/payment/tests/test_gateway.py](saleor/payment/tests/test_gateway.py)

</details>



This document covers the payment gateway implementations in Saleor, including the plugin architecture, core payment operations, webhook handling, and specific gateway integrations like Stripe and the Dummy gateway. Payment gateways are responsible for processing payments through external payment service providers (PSPs).

For information about the core payment infrastructure and models, see [Payment Core](#5.1). For higher-level payment processing workflows, see [Payment System](#5).

## Gateway Plugin Architecture

Payment gateways in Saleor are implemented as plugins that extend the `BasePlugin` class [saleor/plugins/base_plugin.py:46-47](). Each gateway provides a standardized interface for payment operations while handling provider-specific implementation details. The system supports both legacy `Payment` models and the modern `TransactionItem` architecture.

```mermaid
graph TB
    subgraph "Plugin System"
        PluginsManager["PluginsManager"]
        BasePlugin["BasePlugin"]
    end
    
    subgraph "Payment Gateway Plugins"
        StripePlugin["StripeGatewayPlugin<br/>PLUGIN_ID: saleor.payments.stripe"]
        DummyPlugin["DeprecatedDummyGatewayPlugin<br/>PLUGIN_ID: mirumee.payments.dummy"]
    end
    
    subgraph "Gateway Operations (Plugin Methods)"
        ProcessPayment["process_payment()"]
        ConfirmPayment["confirm_payment()"]
        CapturePayment["capture_payment()"]
        RefundPayment["refund_payment()"]
        VoidPayment["void_payment()"]
        Webhook["webhook()"]
    end
    
    subgraph "Payment Data Objects"
        GatewayConfig["GatewayConfig"]
        GatewayResponse["GatewayResponse"]
        PaymentData["PaymentData"]
    end
    
    BasePlugin --> StripePlugin
    BasePlugin --> DummyPlugin
    
    PluginsManager --> StripePlugin
    PluginsManager --> DummyPlugin
    
    StripePlugin --> ProcessPayment
    StripePlugin --> Webhook
    
    DummyPlugin --> ProcessPayment
    DummyPlugin --> CapturePayment
    DummyPlugin --> RefundPayment
    
    ProcessPayment --> GatewayResponse
    CapturePayment --> GatewayResponse
    RefundPayment --> GatewayResponse
    
    GatewayConfig --> ProcessPayment
    PaymentData --> ProcessPayment
```

**Sources:** [saleor/payment/gateways/stripe/plugin.py:56-59](), [saleor/payment/gateways/dummy/plugin.py:23-30](), [saleor/payment/interface.py]()

## Core Payment Operations

Payment gateways implement standardized operations defined in the `PaymentInterface` [saleor/core/payments.py:15-80](). These operations return a `GatewayResponse` containing transaction details.

### Standardized Gateway Methods

| Operation | Purpose | Input | Implementation |
|-----------|---------|-------|----------------|
| `process_payment` | Initial payment processing | `PaymentData` | [saleor/payment/gateways/stripe/plugin.py:190-213]() |
| `capture_payment` | Capture authorized funds | `PaymentData` | [saleor/payment/gateways/dummy/plugin.py:77-82]() |
| `refund_payment` | Refund captured payment | `PaymentData` | [saleor/payment/gateways/dummy/plugin.py:91-96]() |
| `void_payment` | Cancel authorized payment | `PaymentData` | [saleor/payment/gateways/dummy/plugin.py:98-103]() |
| `get_client_token`| Get token for client-side SDK | `TokenConfig` | [saleor/payment/gateways/dummy/plugin.py:112-115]() |

### Transaction Action Layer
For the modern `TransactionItem` architecture, Saleor uses a request-based flow where the system requests an action (e.g., charge, refund) and the gateway processes it asynchronously or via sync webhooks.

- `request_charge_action`: Initiates a charge for a `TransactionItem` [saleor/payment/gateway.py:94-127]().
- `request_refund_action`: Initiates a refund [saleor/payment/gateway.py:130-167]().
- `request_cancelation_action`: Initiates a cancellation/void [saleor/payment/gateway.py:169-203]().

**Sources:** [saleor/payment/gateway.py:94-203](), [saleor/core/payments.py:15-80]()

## Stripe Gateway Implementation

The Stripe integration uses Stripe's **Payment Intents API**. It supports automatic and manual capture, 3D Secure (SCA), and webhook-based checkout finalization.

### Data Flow: Stripe Webhook to Checkout Completion

When a payment is authorized or succeeded on Stripe, it sends a webhook to Saleor. If the payment was for a checkout, Saleor automatically attempts to finalize the order.

```mermaid
graph TD
    Stripe["Stripe API"] -- "POST /plugins/.../webhooks/" --> Handler["handle_webhook()"]
    Handler -- "event.type == payment_intent.succeeded" --> Finalize["handle_successful_payment_intent()"]
    Finalize --> Process["_process_payment_with_checkout()"]
    Process --> FinalizeCheckout["_finalize_checkout()"]
    FinalizeCheckout -- "If Order creation fails" --> Refund["payment_refund_or_void()"]
    FinalizeCheckout -- "Success" --> Complete["complete_checkout()"]
    
    subgraph "saleor/payment/gateways/stripe/webhooks.py"
        Handler
        Finalize
        Process
        FinalizeCheckout
    end
    
    subgraph "saleor/checkout/complete_checkout.py"
        Complete
    end
```

**Sources:** [saleor/payment/gateways/stripe/webhooks.py:51-105](), [saleor/payment/gateways/stripe/webhooks.py:143-200](), [saleor/payment/gateways/stripe/webhooks.py:207-250]()

### Stripe Plugin Configuration
The `StripeGatewayPlugin` includes configuration for:
- `public_api_key`: Used by the frontend.
- `secret_api_key`: Used for server-side API calls.
- `webhook_secret_key`: Used to verify webhook signatures [saleor/payment/gateways/stripe/webhooks.py:65-81]().
- `automatic_payment_capture`: Determines if Stripe should capture funds immediately.

**Sources:** [saleor/payment/gateways/stripe/plugin.py:60-107]()

## Dummy Gateway Implementation

The `DeprecatedDummyGatewayPlugin` is used primarily for testing and development. It simulates successful or failed transactions without communicating with an external API.

- **Success Logic**: Uses `dummy_success()` which returns `True` by default [saleor/payment/gateways/dummy/__init__.py:7-8]().
- **Process Payment**: Can simulate different `ChargeStatus` outcomes (e.g., `NOT_CHARGED`, `FULLY_REFUNDED`) based on the provided token [saleor/payment/gateways/dummy/__init__.py:117-140]().
- **Configuration**: Allows toggling `Automatic payment capture` and `Store customers card` [saleor/payment/gateways/dummy/plugin.py:32-54]().

**Sources:** [saleor/payment/gateways/dummy/__init__.py:1-141](), [saleor/payment/gateways/dummy/plugin.py:23-65]()

## Webhook Handling for Payment Events

Saleor uses synchronous webhooks to communicate payment requests to Apps/Plugins.

### Webhook Sync Events
The following event types are used to request actions from payment gateways:
- `TRANSACTION_CHARGE_REQUESTED`: [saleor/webhook/event_types.py:30]()
- `TRANSACTION_REFUND_REQUESTED`: [saleor/payment/gateway.py:154]()
- `TRANSACTION_CANCELATION_REQUESTED`: [saleor/payment/gateway.py:192]()

### Verification and Post-processing
- `gateway_postprocess`: Updates the `Payment` or `TransactionItem` based on the gateway response [saleor/payment/utils.py:40]().
- `validate_gateway_response`: Ensures the response from the gateway contains mandatory data [saleor/payment/utils.py:44]().

**Sources:** [saleor/payment/gateway.py:112-119](), [saleor/payment/gateway.py:150-157](), [saleor/payment/gateway.py:188-195]()

## Summary of Gateway Utilities

| Function | File Path | Description |
|----------|-----------|-------------|
| `create_payment_information` | `saleor/payment/utils.py` | Converts `Payment` or `Checkout` models into `PaymentData` for gateways. |
| `price_to_minor_unit` | `saleor/payment/utils.py` | Converts Decimal amounts to integer minor units (e.g., cents) for APIs like Stripe. |
| `price_from_minor_unit` | `saleor/payment/utils.py` | Converts minor units back to Decimal. |
| `create_transaction` | `saleor/payment/utils.py` | Creates a `Transaction` model instance linked to a `Payment`. |

**Sources:** [saleor/payment/gateways/stripe/plugin.py:22](), [saleor/payment/gateways/stripe/stripe_api.py:14]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/app/installation_utils.py](saleor/app/installation_utils.py)
- [saleor/app/manifest_validations.py](saleor/app/manifest_validations.py)
- [saleor/app/models.py](saleor/app/models.py)
- [saleor/app/tests/test_installation_utils.py](saleor/app/tests/test_installation_utils.py)
- [saleor/app/tests/test_validators.py](saleor/app/tests/test_validators.py)
- [saleor/app/types.py](saleor/app/types.py)
- [saleor/app/validators.py](saleor/app/validators.py)
- [saleor/graphql/account/enums.py](saleor/graphql/account/enums.py)
- [saleor/graphql/account/tests/queries/test_address_validation_rules.py](saleor/graphql/account/tests/queries/test_address_validation_rules.py)
- [saleor/graphql/app/enums.py](saleor/graphql/app/enums.py)
- [saleor/graphql/app/filters.py](saleor/graphql/app/filters.py)
- [saleor/graphql/app/tests/mutations/test_app_fetch_manifest.py](saleor/graphql/app/tests/mutations/test_app_fetch_manifest.py)
- [saleor/graphql/app/tests/queries/test_app_extension.py](saleor/graphql/app/tests/queries/test_app_extension.py)
- [saleor/graphql/app/tests/queries/test_app_extensions.py](saleor/graphql/app/tests/queries/test_app_extensions.py)
- [saleor/graphql/app/types.py](saleor/graphql/app/types.py)
- [saleor/graphql/webhook/enums.py](saleor/graphql/webhook/enums.py)
- [saleor/graphql/webhook/subscription_types.py](saleor/graphql/webhook/subscription_types.py)
- [saleor/plugins/base_plugin.py](saleor/plugins/base_plugin.py)
- [saleor/plugins/manager.py](saleor/plugins/manager.py)
- [saleor/plugins/webhook/plugin.py](saleor/plugins/webhook/plugin.py)
- [saleor/webhook/event_types.py](saleor/webhook/event_types.py)

</details>



The Saleor Plugin System provides a modular architecture for extending Saleor's functionality. It enables customization and integration with third-party services such as payment gateways, tax providers, shipping methods, and notification systems without modifying the core codebase. This page describes the plugin architecture, plugin manager, and the mechanism for extending functionality.

For information about the Webhook System specifically, which is implemented as a plugin, see [Webhook System](#6.1).
For details on App extensions and external integrations, see [App Extensions](#6.2).
For built-in implementations like taxes and email notifications, see [Tax and Email Plugins](#6.3).

## Plugin Architecture Overview

The plugin system is built around two core components:

1. `BasePlugin`: An abstract class that defines the interface for all plugins [saleor/plugins/base_plugin.py:100-106]().
2. `PluginsManager`: A manager class that loads, initializes, and orchestrates the execution of plugins [saleor/plugins/manager.py:89-90]().

## Plugin System Architecture

```mermaid
classDiagram
    class PluginsManager {
        +plugins_per_channel: dict[str, list[BasePlugin]]
        +global_plugins: list[BasePlugin]
        +all_plugins: list[BasePlugin]
        +loaded_channels: set[str]
        +loaded_global: bool
        +__init__(plugins, requestor_getter, allow_replica)
        +_load_plugin(PluginClass, db_configs_map, channel)
        +_ensure_channel_plugins_loaded(channel_slug, channel)
        +get_plugins(channel_slug, active_only, plugin_ids)
        +__run_method_on_plugins(method_name, default_value, channel_slug, plugin_ids)
        +__run_method_on_single_plugin(plugin, method_name, previous_value)
    }
    
    class BasePlugin {
        +PLUGIN_NAME: str
        +PLUGIN_ID: str
        +PLUGIN_DESCRIPTION: str
        +CONFIG_STRUCTURE: dict
        +CONFIGURATION_PER_CHANNEL: bool
        +DEFAULT_CONFIGURATION: list
        +DEFAULT_ACTIVE: bool
        +configuration: PluginConfigurationType
        +active: bool
        +channel: Channel
        +db_config: PluginConfiguration
        +allow_replica: bool
        +__init__(configuration, active, channel, requestor_getter, db_config, allow_replica)
        +check_plugin_id(plugin_id): bool
    }
    
    class WebhookPlugin {
        +PLUGIN_ID: "mirumee.webhooks"
        +PLUGIN_NAME: "Webhooks"
        +DEFAULT_ACTIVE: True
        +trigger_webhooks_async(payload, event_type, webhooks, data, requestor)
        +order_created(order, previous_value, webhooks)
    }
    
    class PluginConfiguration {
        +identifier: str
        +name: str
        +active: bool
        +channel: Channel
        +configuration: JSONField
    }
    
    BasePlugin <|-- WebhookPlugin : extends
    PluginsManager --> BasePlugin : manages
    PluginsManager --> PluginConfiguration : loads_config
    BasePlugin --> PluginConfiguration : configured_by
```

Sources: [saleor/plugins/manager.py:89-151](), [saleor/plugins/base_plugin.py:100-148](), [saleor/plugins/webhook/plugin.py:158-163](), [saleor/plugins/models.py:34]()

## Plugin Manager

The `PluginsManager` is the central piece of the plugin system, responsible for:

1. Loading plugins based on configuration defined in `settings.PLUGINS` [saleor/plugins/manager.py:133-157]().
2. Managing plugin lifecycle, including channel-specific loading [saleor/plugins/manager.py:151-180]().
3. Delegating method calls to plugins using a sequential execution chain [saleor/plugins/manager.py:212-232]().
4. Handling plugin responses and passing them as `previous_value` to the next plugin in the queue [saleor/plugins/base_plugin.py:103-106]().

### Plugin Manager Lifecycle and Execution

```mermaid
sequenceDiagram
    participant App as "Saleor Application"
    participant Manager as "PluginsManager"
    participant DB as "PluginConfiguration (DB)"
    participant Plugin1 as "Plugin Instance 1"
    participant Plugin2 as "Plugin Instance 2"
    
    App->>Manager: __init__(plugins, requestor_getter, allow_replica)
    Manager->>Manager: Initialize empty collections (global_plugins, plugins_per_channel)
    
    App->>Manager: calculate_checkout_total(checkout_info, lines, address)
    Manager->>Manager: _ensure_channel_plugins_loaded(channel_slug)
    
    alt Channel not loaded
        Manager->>DB: _get_db_plugin_configs(channel)
        DB-->>Manager: Plugin configurations
        loop For each plugin path
            Manager->>Manager: import_string(plugin_path)
            Manager->>Manager: _load_plugin(PluginClass, db_configs_map, channel)
            Manager->>Plugin1: __init__(configuration, active, channel, ...)
        end
    end
    
    Manager->>Manager: __run_method_on_plugins("calculate_checkout_total", default_value, ...)
    
    Manager->>Plugin1: __run_method_on_single_plugin(plugin1, "calculate_checkout_total", default_value, ...)
    Plugin1-->>Manager: modified_value_1
    
    Manager->>Plugin2: __run_method_on_single_plugin(plugin2, "calculate_checkout_total", modified_value_1, ...)
    Plugin2-->>Manager: final_value
    
    Manager-->>App: final_value
```

Sources: [saleor/plugins/manager.py:131-150](), [saleor/plugins/manager.py:151-200](), [saleor/plugins/manager.py:212-256](), [saleor/plugins/manager.py:104-129]()

## Types of Plugins

Saleor supports two main categories of plugins:

### Channel-specific vs. Global Plugins

- **Channel-specific plugins**: Configuration applies only to specific channels. Defined by setting `CONFIGURATION_PER_CHANNEL = True` in the plugin class [saleor/plugins/base_plugin.py:113]().
- **Global plugins**: Configuration applies across all channels, such as the `WebhookPlugin`. Defined by setting `CONFIGURATION_PER_CHANNEL = False` [saleor/plugins/webhook/plugin.py:162]().

### Channel-Aware Plugin Management

```mermaid
flowchart TD
    subgraph PluginsManager["PluginsManager"]
        direction TB
        global_plugins["global_plugins: list[BasePlugin]"]
        plugins_per_channel["plugins_per_channel: dict[str, list[BasePlugin]]"]
        all_plugins["all_plugins: list[BasePlugin]"]
    end

    subgraph GlobalScope["Global Plugins (CONFIGURATION_PER_CHANNEL=False)"]
        direction TB
        WebhookPlugin["WebhookPlugin"]
    end

    subgraph ChannelScope["Channel-Specific Plugins (CONFIGURATION_PER_CHANNEL=True)"]
        direction TB
        subgraph USD["Channel: USD"]
            AvataxUSD["AvataxPlugin (USD config)"]
        end
        subgraph EUR["Channel: EUR"]
            AvataxEUR["AvataxPlugin (EUR config)"]
        end
    end

    global_plugins --> GlobalScope
    plugins_per_channel --> ChannelScope
    WebhookPlugin --> all_plugins
    AvataxUSD --> all_plugins
    AvataxEUR --> all_plugins
```

Sources: [saleor/plugins/manager.py:92-94](), [saleor/plugins/manager.py:151-200](), [saleor/plugins/base_plugin.py:113](), [saleor/plugins/webhook/plugin.py:162]()

## Plugin Configuration

Plugins are configured through a standardized format using `CONFIG_STRUCTURE` and `DEFAULT_CONFIGURATION` [saleor/plugins/base_plugin.py:111-114]().

### Configuration Structure

| Attribute | Purpose |
|-----------|---------|
| `DEFAULT_CONFIGURATION` | Default configuration values as a list of dictionaries [saleor/plugins/base_plugin.py:114](). |
| `CONFIG_STRUCTURE` | Field definitions with types (e.g., `STRING`, `SECRET`, `BOOLEAN`) and metadata [saleor/plugins/base_plugin.py:73-89](). |
| `CONFIGURATION_PER_CHANNEL` | Boolean flag determining if the plugin can have different settings per channel [saleor/plugins/base_plugin.py:113](). |

The `_load_plugin` method merges these defaults with database-stored values from the `PluginConfiguration` model [saleor/plugins/manager.py:104-129]().

Sources: [saleor/plugins/base_plugin.py:73-91](), [saleor/plugins/base_plugin.py:111-114](), [saleor/plugins/manager.py:104-129](), [saleor/plugins/models.py:34]()

## Plugin Lifecycle

The plugin system follows a specific lifecycle managed by `PluginsManager`:

1. **Registration**: Defined in `settings.PLUGINS`.
2. **Loading**: `PluginsManager` imports the plugin string and initializes the class [saleor/plugins/manager.py:159-161]().
3. **Initialization**: The plugin is instantiated with its configuration and assigned to a channel if applicable [saleor/plugins/manager.py:122-129]().
4. **Execution**: Methods are called via `__run_method_on_plugins` which chains calls across all active plugins [saleor/plugins/manager.py:212-232]().
5. **Cleanup**: The `__del__` method clears references to plugin instances to allow garbage collection [saleor/plugins/manager.py:143-150]().

Sources: [saleor/plugins/manager.py:131-142](), [saleor/plugins/manager.py:104-129](), [saleor/plugins/manager.py:212-232](), [saleor/plugins/manager.py:143-150]()

## Key Extension Points

`BasePlugin` defines numerous hooks that plugins can override to inject logic:

### Calculation Hooks
- `calculate_checkout_total`, `calculate_checkout_subtotal`, `calculate_checkout_shipping` [saleor/plugins/base_plugin.py:347-380]().
- `calculate_order_total`, `calculate_order_shipping` [saleor/plugins/base_plugin.py:408-443]().

### Event Hooks
- `order_created`, `order_confirmed`, `order_fully_paid` [saleor/plugins/base_plugin.py:700-750]().
- `customer_created`, `product_created`, `product_updated` [saleor/plugins/base_plugin.py:800-850]().

### Authentication & Payment Hooks
- `authenticate_user`, `external_obtain_access_tokens` [saleor/plugins/base_plugin.py:1000-1050]().
- `authorize_payment`, `capture_payment`, `process_payment` [saleor/plugins/base_plugin.py:1100-1150]().

Sources: [saleor/plugins/base_plugin.py:347-1150](), [saleor/plugins/manager.py:258-368](), [saleor/webhook/event_types.py:23-197]()

## Webhook Plugin

The `WebhookPlugin` is a specialized global plugin that handles asynchronous event notifications and synchronous requests (e.g., for taxes or shipping) by delegating to external services via HTTP [saleor/plugins/webhook/plugin.py:158-163]().

- **Async Events**: Uses `trigger_webhooks_async` to send payloads to external apps [saleor/plugins/webhook/plugin.py:196-204]().
- **Sync Events**: Uses `trigger_webhook_sync_promise` for real-time integrations like payment processing or tax calculation [saleor/plugins/webhook/plugin.py:109-113]().

For details on the event types and payload generation, see [Webhook System](#6.1).

Sources: [saleor/plugins/webhook/plugin.py:158-204](), [saleor/webhook/transport/asynchronous/transport.py:90-96](), [saleor/webhook/transport/synchronous/transport.py:109-113]()

---

# Page: Webhook System

# Webhook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/app/tasks.py](saleor/app/tasks.py)
- [saleor/app/tests/fixtures/__init__.py](saleor/app/tests/fixtures/__init__.py)
- [saleor/app/tests/fixtures/app_installation.py](saleor/app/tests/fixtures/app_installation.py)
- [saleor/app/tests/fixtures/webhooks/payment_app.py](saleor/app/tests/fixtures/webhooks/payment_app.py)
- [saleor/app/tests/fixtures/webhooks/shipping_app.py](saleor/app/tests/fixtures/webhooks/shipping_app.py)
- [saleor/app/tests/fixtures/webhooks/tax_app.py](saleor/app/tests/fixtures/webhooks/tax_app.py)
- [saleor/app/tests/test_app_tasks.py](saleor/app/tests/test_app_tasks.py)
- [saleor/core/models.py](saleor/core/models.py)
- [saleor/core/tasks.py](saleor/core/tasks.py)
- [saleor/core/tests/test_tasks.py](saleor/core/tests/test_tasks.py)
- [saleor/graphql/order/tests/queries/shared_query_fragments.py](saleor/graphql/order/tests/queries/shared_query_fragments.py)
- [saleor/graphql/order/tests/queries/test_order_excluded_shipping_methods.py](saleor/graphql/order/tests/queries/test_order_excluded_shipping_methods.py)
- [saleor/graphql/order/tests/queries/test_order_shipping_method.py](saleor/graphql/order/tests/queries/test_order_shipping_method.py)
- [saleor/graphql/webhook/enums.py](saleor/graphql/webhook/enums.py)
- [saleor/graphql/webhook/mutations/webhook_create.py](saleor/graphql/webhook/mutations/webhook_create.py)
- [saleor/graphql/webhook/mutations/webhook_trigger.py](saleor/graphql/webhook/mutations/webhook_trigger.py)
- [saleor/graphql/webhook/mutations/webhook_update.py](saleor/graphql/webhook/mutations/webhook_update.py)
- [saleor/graphql/webhook/resolvers.py](saleor/graphql/webhook/resolvers.py)
- [saleor/graphql/webhook/schema.py](saleor/graphql/webhook/schema.py)
- [saleor/graphql/webhook/subscription_payload.py](saleor/graphql/webhook/subscription_payload.py)
- [saleor/graphql/webhook/subscription_types.py](saleor/graphql/webhook/subscription_types.py)
- [saleor/graphql/webhook/tests/mutations/test_webhook_create.py](saleor/graphql/webhook/tests/mutations/test_webhook_create.py)
- [saleor/graphql/webhook/tests/mutations/test_webhook_trigger.py](saleor/graphql/webhook/tests/mutations/test_webhook_trigger.py)
- [saleor/graphql/webhook/tests/mutations/test_webhook_update.py](saleor/graphql/webhook/tests/mutations/test_webhook_update.py)
- [saleor/graphql/webhook/tests/queries/test_webhook.py](saleor/graphql/webhook/tests/queries/test_webhook.py)
- [saleor/graphql/webhook/types.py](saleor/graphql/webhook/types.py)
- [saleor/order/tests/webhooks/static_payloads/test_order_calculate_taxes.py](saleor/order/tests/webhooks/static_payloads/test_order_calculate_taxes.py)
- [saleor/order/tests/webhooks/test_exclude_shipping.py](saleor/order/tests/webhooks/test_exclude_shipping.py)
- [saleor/order/tests/webhooks/test_exclude_shipping_cache.py](saleor/order/tests/webhooks/test_exclude_shipping_cache.py)
- [saleor/order/webhooks/exclude_shipping.py](saleor/order/webhooks/exclude_shipping.py)
- [saleor/order/webhooks/order_calculate_taxes.py](saleor/order/webhooks/order_calculate_taxes.py)
- [saleor/plugins/base_plugin.py](saleor/plugins/base_plugin.py)
- [saleor/plugins/manager.py](saleor/plugins/manager.py)
- [saleor/plugins/webhook/plugin.py](saleor/plugins/webhook/plugin.py)
- [saleor/plugins/webhook/tests/test_payment_webhook.py](saleor/plugins/webhook/tests/test_payment_webhook.py)
- [saleor/plugins/webhook/tests/test_webhook.py](saleor/plugins/webhook/tests/test_webhook.py)
- [saleor/product/migrations/0174_drop_media_to_remove.py](saleor/product/migrations/0174_drop_media_to_remove.py)
- [saleor/product/signals.py](saleor/product/signals.py)
- [saleor/product/tests/test_product.py](saleor/product/tests/test_product.py)
- [saleor/tax/tests/webhooks/test_shared.py](saleor/tax/tests/webhooks/test_shared.py)
- [saleor/webhook/event_types.py](saleor/webhook/event_types.py)
- [saleor/webhook/models.py](saleor/webhook/models.py)
- [saleor/webhook/payload_serializers.py](saleor/webhook/payload_serializers.py)
- [saleor/webhook/payloads.py](saleor/webhook/payloads.py)
- [saleor/webhook/serializers.py](saleor/webhook/serializers.py)
- [saleor/webhook/tests/fixtures/__init__.py](saleor/webhook/tests/fixtures/__init__.py)
- [saleor/webhook/tests/fixtures/subscription_webhooks.py](saleor/webhook/tests/fixtures/subscription_webhooks.py)
- [saleor/webhook/tests/fixtures/webhook.py](saleor/webhook/tests/fixtures/webhook.py)
- [saleor/webhook/tests/subscription_webhooks/subscription_queries.py](saleor/webhook/tests/subscription_webhooks/subscription_queries.py)
- [saleor/webhook/tests/subscription_webhooks/test_create_deliveries_for_subscription.py](saleor/webhook/tests/subscription_webhooks/test_create_deliveries_for_subscription.py)
- [saleor/webhook/tests/test_webhook_payload_serializers.py](saleor/webhook/tests/test_webhook_payload_serializers.py)
- [saleor/webhook/tests/test_webhook_payloads.py](saleor/webhook/tests/test_webhook_payloads.py)
- [saleor/webhook/tests/test_webhook_protocols.py](saleor/webhook/tests/test_webhook_protocols.py)
- [saleor/webhook/tests/test_webhook_serializers.py](saleor/webhook/tests/test_webhook_serializers.py)
- [saleor/webhook/transport/asynchronous/tests/test_deferred_payload.py](saleor/webhook/transport/asynchronous/tests/test_deferred_payload.py)
- [saleor/webhook/transport/asynchronous/transport.py](saleor/webhook/transport/asynchronous/transport.py)
- [saleor/webhook/transport/synchronous/transport.py](saleor/webhook/transport/synchronous/transport.py)
- [saleor/webhook/transport/tests/test_utils.py](saleor/webhook/transport/tests/test_utils.py)
- [saleor/webhook/transport/utils.py](saleor/webhook/transport/utils.py)

</details>



The webhook system provides event-driven notification capabilities for external integrations in Saleor. It enables applications to receive real-time notifications about various events (orders, products, customers, etc.) through HTTP callbacks and message queue protocols. The system supports both synchronous and asynchronous delivery modes with comprehensive retry mechanisms, payload generation, and monitoring capabilities.

For payment-specific webhook functionality, see [Payment System](#5). For plugin architecture details, see [Plugin System](#6).

## Architecture Overview

The webhook system is built around an event-driven architecture that decouples event generation from delivery, enabling reliable and scalable webhook processing.

**System Architecture**

```mermaid
graph TB
    subgraph "Event Sources"
        OrderEvents["Order Events<br/>order_created, order_updated"]
        ProductEvents["Product Events<br/>product_created, product_updated"]
        CustomerEvents["Customer Events<br/>customer_created, customer_updated"]
    end
    
    subgraph "Core Webhook System"
        EventDelivery["EventDelivery<br/>core/models.py"]
        EventPayload["EventPayload<br/>core/models.py"]
        PayloadGenerator["Payload Generators<br/>webhook/payloads.py"]
    end
    
    subgraph "Transport Layer"
        AsyncTransport["Asynchronous Transport<br/>transport/asynchronous/transport.py"]
        SyncTransport["Synchronous Transport<br/>transport/synchronous/transport.py"]
        TransportUtils["Transport Utils<br/>transport/utils.py"]
    end
    
    subgraph "Delivery Methods"
        HTTP["HTTP/HTTPS<br/>send_webhook_using_http"]
        AWSSQS["AWS SQS<br/>send_webhook_using_aws_sqs"]
        GCPPubSub["Google Cloud Pub/Sub<br/>send_webhook_using_google_cloud_pubsub"]
    end
    
    subgraph "External Systems"
        WebhookEndpoints["Webhook Endpoints<br/>External Apps"]
        MessageQueues["Message Queues<br/>SQS, Pub/Sub"]
    end
    
    OrderEvents --> PayloadGenerator
    ProductEvents --> PayloadGenerator
    CustomerEvents --> PayloadGenerator
    
    PayloadGenerator --> EventPayload
    EventPayload --> EventDelivery
    
    EventDelivery --> AsyncTransport
    EventDelivery --> SyncTransport
    
    AsyncTransport --> TransportUtils
    SyncTransport --> TransportUtils
    
    TransportUtils --> HTTP
    TransportUtils --> AWSSQS
    TransportUtils --> GCPPubSub
    
    HTTP --> WebhookEndpoints
    AWSSQS --> MessageQueues
    GCPPubSub --> MessageQueues
```

Sources: [saleor/core/models.py:212-255](), [saleor/webhook/payloads.py:108-1678](), [saleor/webhook/transport/asynchronous/transport.py:1-654](), [saleor/webhook/transport/synchronous/transport.py:1-486](), [saleor/webhook/transport/utils.py:1-656]()

## Core Data Models

The webhook system uses three primary models to manage event data and delivery tracking.

**Core Models Relationship**

```mermaid
erDiagram
    EventPayload {
        int id
        text payload
        file payload_file
        datetime created_at
    }
    
    EventDelivery {
        int id
        string status
        string event_type
        datetime created_at
        int payload_id
        int webhook_id
    }
    
    EventDeliveryAttempt {
        int id
        datetime created_at
        string task_id
        float duration
        text response
        text response_headers
        int response_status_code
        text request_headers
        string status
        int delivery_id
    }
    
    Webhook {
        int id
        string target_url
        string secret_key
        boolean is_active
        text custom_headers
        text subscription_query
        int app_id
    }
    
    EventPayload ||--o{ EventDelivery : "stores"
    EventDelivery ||--o{ EventDeliveryAttempt : "tracks"
    Webhook ||--o{ EventDelivery : "receives"
```

### EventPayload

The `EventPayload` model stores webhook payload data either in-memory or as files for large payloads.

| Field | Purpose |
|-------|---------|
| `payload` | In-memory payload storage for small payloads [saleor/core/models.py:180]() |
| `payload_file` | File-based storage for larger payloads [saleor/core/models.py:181-183]() |
| `created_at` | Timestamp for payload creation [saleor/core/models.py:184]() |

Key methods:
- `get_payload()` - Retrieves payload content from memory or file [saleor/core/models.py:189-194]()
- `save_payload_file()` - Saves payload to file storage [saleor/core/models.py:196-203]()
- `save_as_file()` - Migrates in-memory payload to file storage [saleor/core/models.py:205-209]()

### EventDelivery

The `EventDelivery` model represents a webhook delivery instance linking events to specific webhook endpoints.

| Field | Purpose |
|-------|---------|
| `status` | Delivery status (pending, success, failed) [saleor/core/models.py:214-216]() |
| `event_type` | Type of webhook event [saleor/core/models.py:217]() |
| `payload` | Reference to EventPayload [saleor/core/models.py:218]() |
| `webhook` | Target webhook configuration [saleor/core/models.py:219]() |

### EventDeliveryAttempt

The `EventDeliveryAttempt` model tracks individual delivery attempts with detailed metrics and response data.

| Field | Purpose |
|-------|---------|
| `task_id` | Celery task identifier for async deliveries [saleor/core/models.py:230]() |
| `duration` | Request duration in seconds [saleor/core/models.py:231]() |
| `response` | HTTP response body (truncated) [saleor/core/models.py:232]() |
| `response_headers` | HTTP response headers [saleor/core/models.py:233]() |
| `response_status_code` | HTTP status code [saleor/core/models.py:234]() |
| `request_headers` | HTTP request headers [saleor/core/models.py:235]() |
| `status` | Attempt status [saleor/core/models.py:236]() |

Sources: [saleor/core/models.py:177-255]()

## Transport Mechanisms

The webhook system supports multiple transport protocols and delivery patterns to accommodate different integration requirements.

**Transport Layer Architecture**

```mermaid
graph TB
    subgraph "Delivery Modes"
        AsyncMode["Asynchronous Delivery<br/>trigger_webhooks_async"]
        SyncMode["Synchronous Delivery<br/>trigger_webhook_sync"]
    end
    
    subgraph "Transport Protocols"
        HTTPTransport["HTTP Transport<br/>send_webhook_using_http"]
        SQSTransport["AWS SQS Transport<br/>send_webhook_using_aws_sqs"]
        PubSubTransport["GCP Pub/Sub Transport<br/>send_webhook_using_google_cloud_pubsub"]
    end
    
    subgraph "Delivery Infrastructure"
        CeleryTasks["Celery Tasks<br/>send_webhook_request_async"]
        RetryMechanism["Retry Mechanism<br/>handle_webhook_retry"]
        CircuitBreaker["Circuit Breaker<br/>circuit_breaker/breaker_board"]
    end
    
    AsyncMode --> CeleryTasks
    SyncMode --> HTTPTransport
    
    CeleryTasks --> HTTPTransport
    CeleryTasks --> SQSTransport
    CeleryTasks --> PubSubTransport
    
    HTTPTransport --> RetryMechanism
    SQSTransport --> RetryMechanism
    PubSubTransport --> RetryMechanism
    
    RetryMechanism --> CircuitBreaker
```

### Asynchronous Transport

Asynchronous webhooks are processed through Celery tasks for reliable background delivery.

**Key Functions:**
- `trigger_webhooks_async()` - Initiates async webhook delivery [saleor/webhook/transport/asynchronous/transport.py:318]()
- `send_webhook_request_async()` - Celery task for individual webhook delivery [saleor/webhook/transport/asynchronous/transport.py:487]()
- `trigger_webhooks_async_for_multiple_objects()` - Batch processing for multiple objects [saleor/webhook/transport/asynchronous/transport.py:433]()

**Features:**
- Automatic retry with exponential backoff [saleor/webhook/transport/asynchronous/transport.py:534-547]()
- Telemetry and metrics collection via `observability` [saleor/webhook/transport/asynchronous/transport.py:644-654]()
- Deferred payload generation for complex scenarios [saleor/webhook/transport/utils.py:166-188]()

### Synchronous Transport

Synchronous webhooks provide immediate delivery for time-sensitive integrations like tax calculations and payment processing.

**Key Functions:**
- `trigger_webhook_sync_promise()` - Executes immediate webhook delivery returning a promise [saleor/webhook/transport/synchronous/transport.py:183]()
- `trigger_webhook_sync_promise_if_not_cached()` - Cached response optimization [saleor/webhook/transport/synchronous/transport.py:252]()
- `trigger_transaction_request()` - Specialized sync request for transaction processing [saleor/webhook/transport/synchronous/transport.py:382]()

**Features:**
- Response caching using `WEBHOOK_CACHE_DEFAULT_TTL` [saleor/plugins/webhook/plugin.py:62]()
- Timeout configuration using `WEBHOOK_SYNC_TIMEOUT` [saleor/plugins/webhook/plugin.py:60]()
- Circuit breaker protection via `breaker_board` [saleor/webhook/transport/synchronous/transport.py:321]()

### Protocol Support

The system supports multiple transport protocols through a unified interface defined in `WebhookSchemes` [saleor/webhook/transport/utils.py:59-64]():

| Protocol | URL Scheme | Use Case |
|----------|------------|----------|
| HTTP/HTTPS | `http`, `https` | Standard webhook endpoints [saleor/webhook/transport/utils.py:209-217]() |
| AWS SQS | `awssqs` | Message queue integration [saleor/webhook/transport/utils.py:246-250]() |
| Google Cloud Pub/Sub | `gcpubsub` | Event streaming [saleor/webhook/transport/utils.py:276-281]() |

Sources: [saleor/webhook/transport/asynchronous/transport.py:318-654](), [saleor/webhook/transport/synchronous/transport.py:183-382](), [saleor/webhook/transport/utils.py:59-281]()

## Payload Generation

The webhook system generates structured JSON payloads for different event types using dedicated payload generators.

**Payload Generation Pipeline**

```mermaid
graph LR
    subgraph "Event Sources"
        OrderEvent["Order Event<br/>Order instance"]
        ProductEvent["Product Event<br/>Product instance"]
        CustomerEvent["Customer Event<br/>User instance"]
    end
    
    subgraph "Payload Generators"
        OrderPayload["generate_order_payload"]
        ProductPayload["generate_product_payload"]
        CustomerPayload["generate_customer_payload"]
        MetadataPayload["generate_metadata_updated_payload"]
    end
    
    subgraph "Serialization"
        PayloadSerializer["PayloadSerializer<br/>payload_serializers.py"]
        CustomEncoder["CustomJsonEncoder<br/>json_serializer.py"]
    end
    
    subgraph "Output"
        JSONPayload["JSON Payload<br/>Structured webhook data"]
    end
    
    OrderEvent --> OrderPayload
    ProductEvent --> ProductPayload
    CustomerEvent --> CustomerPayload
    
    OrderPayload --> PayloadSerializer
    ProductPayload --> PayloadSerializer
    CustomerPayload --> PayloadSerializer
    MetadataPayload --> PayloadSerializer
    
    PayloadSerializer --> CustomEncoder
    CustomEncoder --> JSONPayload
```

### Payload Structure

All webhook payloads follow a consistent structure. Metadata is generated via `generate_meta` [saleor/webhook/payload_helpers.py:40]().

```json
{
  "id": "global_id",
  "type": "ModelName",
  "meta": {
    "issued_at": "2024-01-01T00:00:00Z",
    "version": "3.19.0",
    "issuing_principal": {
      "id": "user_or_app_id",
      "type": "user|app"
    }
  }
}
```

### Key Payload Generators

| Function | Purpose | Key Fields |
|----------|---------|------------|
| `generate_order_payload()` | Order events [saleor/webhook/payloads.py:393]() | lines, payments, shipping, discounts |
| `generate_product_payload()` | Product events [saleor/webhook/payloads.py:726]() | variants, media, attributes |
| `generate_customer_payload()` | User events [saleor/webhook/payloads.py:321]() | addresses, metadata, email |
| `generate_checkout_payload()` | Checkout events [saleor/webhook/payloads.py:241]() | lines, shipping_method, metadata |
| `generate_metadata_updated_payload()` | Generic metadata updates [saleor/webhook/payloads.py:108]() | meta, token/id |

### Subscription-Based Payloads

The system supports GraphQL subscription queries for custom payload generation via `generate_payload_from_subscription` [saleor/graphql/webhook/subscription_payload.py:189]():

- Apps can define custom `subscription_query` in the `Webhook` model.
- Payloads are generated using the GraphQL engine `document.execute` [saleor/graphql/webhook/subscription_payload.py:134]().
- Root field for events is typically `event` [saleor/graphql/webhook/subscription_payload.py:136]().
- Uses `SaleorContext` initialized via `initialize_request` [saleor/graphql/webhook/subscription_payload.py:26]().

Sources: [saleor/webhook/payloads.py:108-1678](), [saleor/graphql/webhook/subscription_payload.py:26-203]()

## Event Delivery Lifecycle

The webhook delivery process follows a well-defined lifecycle with comprehensive error handling and retry mechanisms.

**Delivery Lifecycle Flow**

```mermaid
sequenceDiagram
    participant App as "Application Event"
    participant Manager as "PluginsManager"
    participant Transport as "Transport Layer"
    participant Celery as "Celery Worker"
    participant External as "External Endpoint"
    participant DB as "Database"
    
    App->>Manager: Event triggered
    Manager->>Transport: trigger_webhooks_async()
    Transport->>DB: Create EventPayload
    Transport->>DB: Create EventDelivery
    Transport->>Celery: send_webhook_request_async.delay()
    
    Celery->>DB: Create EventDeliveryAttempt
    Celery->>External: HTTP Request
    
    alt Success Response
        External->>Celery: 200 OK
        Celery->>DB: Update attempt (success)
        Celery->>DB: Update delivery (success)
        Celery->>DB: Clear successful delivery
    else Error Response
        External->>Celery: 4xx/5xx Error
        Celery->>DB: Update attempt (failed)
        alt Retryable Error
            Celery->>Celery: Schedule retry (exponential backoff)
        else Non-retryable Error
            Celery->>DB: Update delivery (failed)
        end
    end
```

### Retry Strategy

The system implements retry logic in `send_webhook_request_async` [saleor/webhook/transport/asynchronous/transport.py:534-547]():

| Condition | Action |
|-----------|--------|
| HTTP 2xx | Mark as successful via `delivery_update` [saleor/webhook/transport/utils.py:408]() |
| HTTP 3xx/4xx | No retry, mark as failed [saleor/webhook/transport/asynchronous/transport.py:587]() |
| HTTP 5xx | Retry via Celery `self.retry()` [saleor/webhook/transport/asynchronous/transport.py:540]() |
| Network error | Retry via Celery `self.retry()` [saleor/webhook/transport/asynchronous/transport.py:547]() |

**Retry Configuration:**
- Max retries defined in Celery task `max_retries` [saleor/webhook/transport/asynchronous/transport.py:490]().
- Backoff strategy uses Celery's `retry_backoff` [saleor/webhook/transport/asynchronous/transport.py:492]().

### Status Tracking

Deliveries progress through defined status states in `EventDeliveryStatus` [saleor/core/__init__.py]():

- `PENDING`: Initial state.
- `SUCCESS`: Delivery confirmed.
- `FAILED`: Max retries exceeded or non-retryable error.

### Observability

The system provides observability via `saleor.webhook.observability`:
- **Metrics**: Delivery counts and durations [saleor/webhook/transport/utils.py:86]().
- **Tracing**: OpenTelemetry spans in `PluginsManager` [saleor/plugins/manager.py:132]() and transport functions.
- **Logging**: Using `task_logger` for Celery tasks [saleor/webhook/transport/utils.py:56]().

Sources: [saleor/webhook/transport/asynchronous/transport.py:487-654](), [saleor/webhook/transport/utils.py:333-431](), [saleor/plugins/manager.py:132-184]()

## Integration Patterns

### Plugin Integration

Webhooks are primarily managed by the `WebhookPlugin` [saleor/plugins/webhook/plugin.py:158](), which inherits from `BasePlugin`.

**Plugin-Webhook Integration**

```mermaid
graph TB
    subgraph "Plugin System"
        PluginsManager["PluginsManager<br/>plugins/manager.py"]
        WebhookPlugin["WebhookPlugin<br/>plugins/webhook/plugin.py"]
        BasePlugin["BasePlugin<br/>plugins/base_plugin.py"]
    end
    
    subgraph "Webhook Models"
        App["App<br/>app/models.py"]
        Webhook["Webhook<br/>webhook/models.py"]
        WebhookEvent["WebhookEvent<br/>webhook/models.py"]
    end
    
    subgraph "Event Triggers"
        OrderEvents["order_created()<br/>order_updated()"]
        ProductEvents["product_created()<br/>product_updated()"]
        CustomerEvents["customer_created()<br/>customer_updated()"]
    end
    
    PluginsManager --> WebhookPlugin
    WebhookPlugin --> BasePlugin
    
    App ||--o{ Webhook : "owns"
    Webhook ||--o{ WebhookEvent : "subscribes"
    
    OrderEvents --> PluginsManager
    ProductEvents --> PluginsManager
    CustomerEvents --> PluginsManager
    
    PluginsManager --> Webhook
```

### Event Types

The system categorizes events into `WebhookEventAsyncType` [saleor/webhook/event_types.py:23]() and `WebhookEventSyncType` [saleor/webhook/event_types.py:215]().

**Asynchronous Events** (Partial List):
- `ORDER_CREATED`, `ORDER_PAID`, `ORDER_FULFILLED` [saleor/webhook/event_types.py:76-85]()
- `PRODUCT_CREATED`, `PRODUCT_UPDATED`, `PRODUCT_DELETED` [saleor/webhook/event_types.py:128-130]()
- `CHECKOUT_CREATED`, `CHECKOUT_UPDATED` [saleor/webhook/event_types.py:164-165]()

**Synchronous Events** (Partial List):
- `PAYMENT_LIST_GATEWAYS` [saleor/webhook/event_types.py:216]()
- `CHECKOUT_CALCULATE_TAXES` [saleor/webhook/event_types.py:228]()
- `TRANSACTION_CHARGE_REQUESTATION` [saleor/webhook/event_types.py:237]()

### Security

Webhook security is enforced through:

- **HMAC Signatures**: Generated via `signature_for_payload` [saleor/webhook/transport/__init__.py:11]() and sent in `X-Saleor-Signature` header [saleor/webhook/transport/utils.py:236]().
- **App Permissions**: `WebhookPlugin` filters webhooks based on the app's permissions for the specific event [saleor/plugins/webhook/tests/test_webhook.py:96-101]().
- **Request Headers**: Custom headers can be defined per webhook [saleor/webhook/transport/utils.py:216]().

Sources: [saleor/plugins/webhook/plugin.py:158-203](), [saleor/webhook/event_types.py:23-242](), [saleor/webhook/transport/utils.py:209-242]()

---

# Page: App Extensions

# App Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/app/actions.py](saleor/app/actions.py)
- [saleor/app/error_codes.py](saleor/app/error_codes.py)
- [saleor/app/installation_utils.py](saleor/app/installation_utils.py)
- [saleor/app/management/commands/app_delete_all.py](saleor/app/management/commands/app_delete_all.py)
- [saleor/app/management/commands/create_app.py](saleor/app/management/commands/create_app.py)
- [saleor/app/management/commands/install_app.py](saleor/app/management/commands/install_app.py)
- [saleor/app/management/commands/utils.py](saleor/app/management/commands/utils.py)
- [saleor/app/manifest_schema.py](saleor/app/manifest_schema.py)
- [saleor/app/manifest_validations.py](saleor/app/manifest_validations.py)
- [saleor/app/migrations/0039_remove_manage_apps_permission.py](saleor/app/migrations/0039_remove_manage_apps_permission.py)
- [saleor/app/models.py](saleor/app/models.py)
- [saleor/app/tests/test_app_actions.py](saleor/app/tests/test_app_actions.py)
- [saleor/app/tests/test_app_commands.py](saleor/app/tests/test_app_commands.py)
- [saleor/app/tests/test_installation_utils.py](saleor/app/tests/test_installation_utils.py)
- [saleor/app/tests/test_manifest_validations.py](saleor/app/tests/test_manifest_validations.py)
- [saleor/app/tests/test_validators.py](saleor/app/tests/test_validators.py)
- [saleor/app/types.py](saleor/app/types.py)
- [saleor/app/validators.py](saleor/app/validators.py)
- [saleor/graphql/account/enums.py](saleor/graphql/account/enums.py)
- [saleor/graphql/account/tests/queries/test_address_validation_rules.py](saleor/graphql/account/tests/queries/test_address_validation_rules.py)
- [saleor/graphql/app/enums.py](saleor/graphql/app/enums.py)
- [saleor/graphql/app/filters.py](saleor/graphql/app/filters.py)
- [saleor/graphql/app/mutations/app_create.py](saleor/graphql/app/mutations/app_create.py)
- [saleor/graphql/app/mutations/app_delete.py](saleor/graphql/app/mutations/app_delete.py)
- [saleor/graphql/app/mutations/app_fetch_manifest.py](saleor/graphql/app/mutations/app_fetch_manifest.py)
- [saleor/graphql/app/mutations/app_install.py](saleor/graphql/app/mutations/app_install.py)
- [saleor/graphql/app/mutations/app_update.py](saleor/graphql/app/mutations/app_update.py)
- [saleor/graphql/app/resolvers.py](saleor/graphql/app/resolvers.py)
- [saleor/graphql/app/schema.py](saleor/graphql/app/schema.py)
- [saleor/graphql/app/tests/mutations/test_app_activate.py](saleor/graphql/app/tests/mutations/test_app_activate.py)
- [saleor/graphql/app/tests/mutations/test_app_create.py](saleor/graphql/app/tests/mutations/test_app_create.py)
- [saleor/graphql/app/tests/mutations/test_app_deactivate.py](saleor/graphql/app/tests/mutations/test_app_deactivate.py)
- [saleor/graphql/app/tests/mutations/test_app_delete.py](saleor/graphql/app/tests/mutations/test_app_delete.py)
- [saleor/graphql/app/tests/mutations/test_app_fetch_manifest.py](saleor/graphql/app/tests/mutations/test_app_fetch_manifest.py)
- [saleor/graphql/app/tests/mutations/test_app_install.py](saleor/graphql/app/tests/mutations/test_app_install.py)
- [saleor/graphql/app/tests/mutations/test_app_update.py](saleor/graphql/app/tests/mutations/test_app_update.py)
- [saleor/graphql/app/tests/queries/test_app.py](saleor/graphql/app/tests/queries/test_app.py)
- [saleor/graphql/app/tests/queries/test_app_extension.py](saleor/graphql/app/tests/queries/test_app_extension.py)
- [saleor/graphql/app/tests/queries/test_app_extensions.py](saleor/graphql/app/tests/queries/test_app_extensions.py)
- [saleor/graphql/app/tests/queries/test_apps.py](saleor/graphql/app/tests/queries/test_apps.py)
- [saleor/graphql/app/types.py](saleor/graphql/app/types.py)
- [saleor/graphql/app/utils.py](saleor/graphql/app/utils.py)
- [saleor/webhook/utils.py](saleor/webhook/utils.py)

</details>



Saleor Apps are external services that integrate with Saleor via the GraphQL API and webhooks. The App Extension system allows these apps to manifest as part of the Saleor Dashboard through iframes, providing a seamless user experience. This page covers the lifecycle of an app, from installation and manifest validation to token management and dashboard integration.

## App Installation Lifecycle

The installation process is designed to be automated and secure. It begins with a manifest URL that describes the app's requirements and capabilities.

### Installation Data Flow

The installation process follows these steps:
1.  **Manifest Fetching**: Saleor fetches the JSON manifest from the provided URL [saleor/app/management/commands/install_app.py:49]().
2.  **Validation**: The manifest is validated against the `ManifestSchema` [saleor/app/manifest_validations.py:118-125]().
3.  **App Creation**: An `App` model instance is created in the database [saleor/app/management/commands/install_app.py:69]().
4.  **Token Exchange**: Saleor generates an `auth_token` and sends it to the app's `tokenTargetUrl` [saleor/app/installation_utils.py:56-74]().

### Manifest Validation Logic
The `clean_manifest_data` function ensures that:
-   Required fields like `id`, `name`, and `tokenTargetUrl` are present [saleor/app/manifest_schema.py]().
-   The `requiredSaleorVersion` constraint is satisfied by the current Saleor version [saleor/app/manifest_validations.py:129-135]().
-   Permissions requested by the app are valid and do not include restricted permissions like `MANAGE_APPS` [saleor/app/manifest_validations.py:107-116]().
-   App Extensions and Webhooks defined in the manifest are correctly formatted [saleor/app/manifest_validations.py:170-171]().

**Sources:** [saleor/app/installation_utils.py:39-74](), [saleor/app/manifest_validations.py:118-176](), [saleor/app/management/commands/install_app.py:43-82]()

## Data Models

The core of the app system resides in the `App` and `AppExtension` models.

### App Model
The `App` model stores the identity, configuration, and security context of an integration.
-   `identifier`: A unique string identifying the app across different Saleor instances [saleor/app/models.py:57]().
-   `type`: Distinguishes between `LOCAL` (created via dashboard/CLI) and `THIRDPARTY` (installed via manifest) [saleor/app/models.py:54-56]().
-   `is_active`: Determines if the app's tokens and webhooks are functional [saleor/app/models.py:52]().

### AppExtension Model
Extensions represent specific UI mount points in the Saleor Dashboard.
-   `mount`: The location in the dashboard where the extension should appear (e.g., `PRODUCT_DETAILS_MORE_ACTIONS`) [saleor/app/models.py:159]().
-   `target`: Defines how the extension is rendered, such as `POPUP`, `APP_PAGE`, or `WIDGET` [saleor/app/models.py:160-163]().
-   `url`: The endpoint of the app that will be loaded into the dashboard iframe [saleor/app/models.py:158]().

### AppToken Model
Stores hashed authentication tokens. Each app can have multiple tokens for rotation or different environments [saleor/app/models.py:142-154]().

**Sources:** [saleor/app/models.py:48-188]()

## Management Commands

Saleor provides CLI tools for managing apps without using the GraphQL API.

| Command | Purpose | Key Arguments |
| :--- | :--- | :--- |
| `install_app` | Installs an app from a manifest URL. | `manifest-url`, `--activate` |
| `create_app` | Manually creates a local app. | `name`, `--permission`, `--target-url` |

### `install_app` Implementation
This command encapsulates the full installation logic, including creating a temporary `AppInstallation` job to track progress [saleor/app/management/commands/install_app.py:62-76]().

### `create_app` Implementation
Unlike `install_app`, `create_app` is used for internal or custom integrations where no manifest exists. It generates a token immediately and can optionally POST it to a `target_url` [saleor/app/management/commands/create_app.py:81-103]().

**Sources:** [saleor/app/management/commands/install_app.py:16-82](), [saleor/app/management/commands/create_app.py:18-104]()

## Dashboard Integration (App Extensions)

App Extensions allow external applications to inject their own UI into the Saleor Dashboard.

### Extension Resolution Flow
When the dashboard renders, it queries `appExtensions` to find tools relevant to the current view.

```mermaid
sequenceDiagram
    participant Dashboard
    participant SaleorAPI as "GraphQL API"
    participant App as "Third-party App"

    Dashboard->>SaleorAPI: Query appExtensions(filter: {mountName: "PRODUCT_DETAILS"})
    SaleorAPI->>SaleorAPI: resolve_app_extension_url()
    SaleorAPI->>Dashboard: Return Extension List (URL + accessToken)
    Dashboard->>Dashboard: Create iframe with extension URL
    Dashboard->>App: GET /app-path?token=accessToken
    App->>App: Verify JWT Token
    App->>Dashboard: Render UI
```
*Logic for URL resolution and token generation: [saleor/graphql/app/resolvers.py]() and [saleor/graphql/app/types.py:196-206]().*

### Access Tokens for Extensions
For security, Saleor provides a short-lived JWT `accessToken` specifically for the extension session. This token contains the app's permissions and is used by the app to verify that the iframe request is coming from a legitimate Saleor instance [saleor/graphql/app/types.py:186-188]().

**Sources:** [saleor/graphql/app/types.py:115-179](), [saleor/graphql/app/resolvers.py:72-75]()

## Code Entity Mapping

The following diagram maps high-level concepts to specific classes and functions within the codebase.

```mermaid
classDiagram
    class ManifestProcessing {
        +ManifestSchema
        +clean_manifest_data()
        +fetch_manifest()
    }
    class InstallationLogic {
        +install_app()
        +send_app_token()
        +AppInstallation
    }
    class AppCore {
        +App
        +AppToken
        +AppExtension
    }
    class GraphQLAPI {
        +AppFetchManifest
        +AppInstall
        +AppExtensionType
    }

    ManifestProcessing ..> InstallationLogic : validates data for
    InstallationLogic ..> AppCore : creates instances of
    GraphQLAPI ..> InstallationLogic : triggers via mutations
```

**Sources:** [saleor/app/manifest_validations.py:118](), [saleor/app/installation_utils.py:25](), [saleor/app/models.py:48](), [saleor/graphql/app/mutations/app_install.py]()

### Extension Mount Points mapping

The dashboard uses specific identifiers to place extensions.

```mermaid
graph LR
    subgraph Dashboard_UI ["Dashboard UI Mount Points"]
        M1["PRODUCT_OVERVIEW_CREATE"]
        M2["ORDER_DETAILS_MORE_ACTIONS"]
        M3["CUSTOMER_DETAILS_WIDGET"]
    end

    subgraph Code_Entities ["Code Entities"]
        E1["AppExtension.mount"]
        E2["AppManifestExtension.mount_name"]
    end

    M1 --- E1
    M2 --- E1
    M3 --- E2
```

**Sources:** [saleor/app/models.py:159](), [saleor/graphql/app/types.py:166-168]()

---

# Page: Tax and Email Plugins

# Tax and Email Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/giftcard/notifications.py](saleor/giftcard/notifications.py)
- [saleor/giftcard/tests/test_notifications.py](saleor/giftcard/tests/test_notifications.py)
- [saleor/order/notifications.py](saleor/order/notifications.py)
- [saleor/order/tests/test_notifications.py](saleor/order/tests/test_notifications.py)
- [saleor/plugins/admin_email/constants.py](saleor/plugins/admin_email/constants.py)
- [saleor/plugins/admin_email/notify_events.py](saleor/plugins/admin_email/notify_events.py)
- [saleor/plugins/admin_email/plugin.py](saleor/plugins/admin_email/plugin.py)
- [saleor/plugins/admin_email/tasks.py](saleor/plugins/admin_email/tasks.py)
- [saleor/plugins/admin_email/tests/conftest.py](saleor/plugins/admin_email/tests/conftest.py)
- [saleor/plugins/admin_email/tests/test_notify_events.py](saleor/plugins/admin_email/tests/test_notify_events.py)
- [saleor/plugins/admin_email/tests/test_plugin.py](saleor/plugins/admin_email/tests/test_plugin.py)
- [saleor/plugins/admin_email/tests/test_tasks.py](saleor/plugins/admin_email/tests/test_tasks.py)
- [saleor/plugins/avatax/__init__.py](saleor/plugins/avatax/__init__.py)
- [saleor/plugins/avatax/plugin.py](saleor/plugins/avatax/plugin.py)
- [saleor/plugins/avatax/tasks.py](saleor/plugins/avatax/tasks.py)
- [saleor/plugins/avatax/tests/conftest.py](saleor/plugins/avatax/tests/conftest.py)
- [saleor/plugins/avatax/tests/test_avatax.py](saleor/plugins/avatax/tests/test_avatax.py)
- [saleor/plugins/avatax/tests/test_avatax_caching.py](saleor/plugins/avatax/tests/test_avatax_caching.py)
- [saleor/plugins/avatax/tests/test_tasks.py](saleor/plugins/avatax/tests/test_tasks.py)
- [saleor/plugins/email_common.py](saleor/plugins/email_common.py)
- [saleor/plugins/sendgrid/__init__.py](saleor/plugins/sendgrid/__init__.py)
- [saleor/plugins/sendgrid/plugin.py](saleor/plugins/sendgrid/plugin.py)
- [saleor/plugins/sendgrid/tasks.py](saleor/plugins/sendgrid/tasks.py)
- [saleor/plugins/sendgrid/tests/__init__.py](saleor/plugins/sendgrid/tests/__init__.py)
- [saleor/plugins/sendgrid/tests/conftest.py](saleor/plugins/sendgrid/tests/conftest.py)
- [saleor/plugins/sendgrid/tests/test_plugin.py](saleor/plugins/sendgrid/tests/test_plugin.py)
- [saleor/plugins/sendgrid/tests/test_tasks.py](saleor/plugins/sendgrid/tests/test_tasks.py)
- [saleor/plugins/tests/sample_plugins.py](saleor/plugins/tests/sample_plugins.py)
- [saleor/plugins/tests/test_email_common.py](saleor/plugins/tests/test_email_common.py)
- [saleor/plugins/tests/test_manager.py](saleor/plugins/tests/test_manager.py)
- [saleor/plugins/user_email/constants.py](saleor/plugins/user_email/constants.py)
- [saleor/plugins/user_email/default_email_templates/gift_card.html](saleor/plugins/user_email/default_email_templates/gift_card.html)
- [saleor/plugins/user_email/notify_events.py](saleor/plugins/user_email/notify_events.py)
- [saleor/plugins/user_email/plugin.py](saleor/plugins/user_email/plugin.py)
- [saleor/plugins/user_email/tasks.py](saleor/plugins/user_email/tasks.py)
- [saleor/plugins/user_email/tests/conftest.py](saleor/plugins/user_email/tests/conftest.py)
- [saleor/plugins/user_email/tests/test_notify_events.py](saleor/plugins/user_email/tests/test_notify_events.py)
- [saleor/plugins/user_email/tests/test_plugin.py](saleor/plugins/user_email/tests/test_plugin.py)
- [saleor/plugins/user_email/tests/test_tasks.py](saleor/plugins/user_email/tests/test_tasks.py)
- [saleor/plugins/webhook/tests/test_payment_gateway_initialize_session_webhook.py](saleor/plugins/webhook/tests/test_payment_gateway_initialize_session_webhook.py)
- [saleor/plugins/webhook/tests/test_tax_webhook.py](saleor/plugins/webhook/tests/test_tax_webhook.py)
- [saleor/plugins/webhook/tests/test_transaction_initialize_session_webhook.py](saleor/plugins/webhook/tests/test_transaction_initialize_session_webhook.py)
- [saleor/plugins/webhook/tests/test_transaction_process_session_webhook.py](saleor/plugins/webhook/tests/test_transaction_process_session_webhook.py)

</details>



Saleor provides built-in plugin implementations for external tax calculation services and multi-channel notification systems. These plugins leverage the core `BasePlugin` architecture to intercept lifecycle events, such as checkout creation or order fulfillment, and perform specialized logic like external API calls to Avalara or rendering Handlebars templates for SMTP/SendGrid emails.

## 1. AvaTax Integration

The `DeprecatedAvataxPlugin` provides a native integration with Avalara's AvaTax service for automated tax calculation. It supports real-time tax estimation for checkouts and final tax document recording for orders.

### Implementation and Configuration
The plugin is defined in `saleor/plugins/avatax/plugin.py` and requires configuration for authentication (Username/License), sandbox mode, and company details [saleor/plugins/avatax/plugin.py:85-167]().

Key configuration fields include:
*   `Username or account` / `Password or license`: Credentials for Avalara API.
*   `Ship from` address: Required for tax jurisdiction determination [saleor/plugins/avatax/plugin.py:133-158]().
*   `Autocommit`: Determines if transactions are finalized in Avalara immediately upon order creation [saleor/plugins/avatax/plugin.py:127-132]().

### Data Flow: Checkout Tax Calculation
When a checkout total is requested, the `PluginsManager` calls the plugin's calculation methods.

1.  **Validation**: The plugin checks if the checkout has sufficient address data and lines [saleor/plugins/avatax/__init__.py:200-210]().
2.  **Request Generation**: `generate_request_data_from_checkout` constructs the Avalara-compatible JSON payload, mapping Saleor lines to Avalara tax codes [saleor/plugins/avatax/plugin.py:48-51]().
3.  **API Call**: A POST request is sent to Avalara's `createOrAdjustTransaction` endpoint [saleor/plugins/avatax/__init__.py:99-126]().
4.  **Response Processing**: The resulting tax amounts are applied to the `TaxedMoney` objects returned to the Saleor core [saleor/plugins/avatax/plugin.py:254-266]().

### Mapping Entity to Code (AvaTax)

| System Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Plugin Class** | `DeprecatedAvataxPlugin` | [saleor/plugins/avatax/plugin.py:79]() |
| **Config Data** | `AvataxConfiguration` | [saleor/plugins/avatax/__init__.py:60]() |
| **API Client** | `api_post_request` | [saleor/plugins/avatax/__init__.py:99]() |
| **Tax Code Key** | `META_CODE_KEY` (`avatax.code`) | [saleor/plugins/avatax/__init__.py:41]() |
| **Shipping Code** | `SHIPPING_ITEM_CODE` (`Shipping`) | [saleor/plugins/avatax/__init__.py:57]() |

```mermaid
graph TD
    subgraph "Saleor Core"
        CM["PluginsManager"]
    end

    subgraph "AvaTax Plugin"
        P["DeprecatedAvataxPlugin"]
        VAL["_validate_checkout"]
        GEN["generate_request_data_from_checkout"]
        REQ["api_post_request"]
    end

    subgraph "External"
        AVA["Avalara API"]
    end

    CM -- "calculate_checkout_total" --> P
    P --> VAL
    VAL -- "True" --> GEN
    GEN --> REQ
    REQ -- "HTTPS POST" --> AVA
    AVA -- "Tax Data" --> REQ
    REQ -- "TaxedMoney" --> CM
```
Sources: [saleor/plugins/avatax/plugin.py:79-167](), [saleor/plugins/avatax/__init__.py:99-126](), [saleor/plugins/avatax/__init__.py:200-210]()

---

## 2. Email Notification System

Saleor uses a plugin-based notification system divided into `AdminEmailPlugin` (for staff) and `UserEmailPlugin` (for customers). Both share a common infrastructure for rendering templates and sending via SMTP.

### Email Common Infrastructure
The `saleor/plugins/email_common.py` file provides utility functions for all email-related plugins:
*   **Handlebars Rendering**: Uses `pybars` to render HTML templates [saleor/plugins/email_common.py:13-15]().
*   **Template Helpers**: Includes helpers for formatting addresses (`format_address`), dates (`format_datetime`), and prices (`price`) [saleor/plugins/email_common.py:127-191]().
*   **SMTP Transport**: The `send_email` function initializes a Django `EmailBackend` using the plugin's configuration [saleor/plugins/email_common.py:210-244]().

### Admin vs. User Emails
*   **AdminEmailPlugin**: Handles events like `STAFF_ORDER_CONFIRMATION`, `CSV_EXPORT_SUCCESS`, and staff password resets [saleor/plugins/admin_email/plugin.py:36-43]().
*   **UserEmailPlugin**: Handles customer-facing events such as `ORDER_CONFIRMATION`, `PAYMENT_CONFIRMATION`, and `ACCOUNT_CONFIRMATION`.

### Notification Data Flow
Notifications are triggered via the `manager.notify` method, which uses `NotifyHandler` to generate a payload asynchronously.

1.  **Event Trigger**: A core service (e.g., `Order`) calls `manager.notify(NotifyEventType.ORDER_CONFIRMATION, ...)` [saleor/order/notifications.py:20-29]().
2.  **Payload Generation**: Functions like `get_default_order_payload` transform Django models into JSON-serializable dictionaries [saleor/order/notifications.py:330-360]().
3.  **Plugin Execution**: The active email plugin receives the event and payload.
4.  **Task Dispatch**: The plugin schedules a Celery task (e.g., `send_staff_order_confirmation`) to avoid blocking the main thread [saleor/plugins/admin_email/notify_events.py]().

### Mapping Entity to Code (Notifications)

| System Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Admin Events** | `AdminNotifyEvent` | [saleor/plugins/admin_email/plugin.py:9]() |
| **User Events** | `NotifyEventType` | [saleor/core/notify.py]() |
| **Template Storage** | `EmailTemplate` Model | [saleor/plugins/models.py:23]() |
| **SMTP Config** | `EmailConfig` | [saleor/plugins/email_common.py:46]() |
| **Payload Utility** | `get_order_line_payload` | [saleor/order/notifications.py:183]() |

```mermaid
graph LR
    subgraph "Core Events"
        Order["Order Service"]
        Manager["PluginsManager"]
    end

    subgraph "Plugin Layer"
        UEP["UserEmailPlugin"]
        AEP["AdminEmailPlugin"]
    end

    subgraph "Async Processing"
        Task["Celery Task"]
        HB["Handlebars Engine"]
        SMTP["SMTP / EmailBackend"]
    end

    Order -- "notify(event, payload)" --> Manager
    Manager -- "notify" --> UEP
    Manager -- "notify" --> AEP
    UEP -- "delay()" --> Task
    Task --> HB
    HB --> SMTP
```
Sources: [saleor/plugins/email_common.py:210-244](), [saleor/plugins/admin_email/plugin.py:36-43](), [saleor/order/notifications.py:183-200]()

---

## 3. SendGrid Integration

The `SendgridPlugin` provides an alternative to standard SMTP by using the SendGrid Dynamic Templates API.

### Implementation Details
Unlike the standard email plugins that render Handlebars locally, SendGrid offloads rendering to the SendGrid platform using `template_id`.

*   **Plugin Class**: `SendgridPlugin` in `saleor/plugins/sendgrid/plugin.py`.
*   **Task Execution**: `send_email` in `saleor/plugins/sendgrid/tasks.py` uses `SendGridAPIClient` to send the payload as `dynamic_template_data` [saleor/plugins/sendgrid/tasks.py:22-32]().
*   **Event Logging**: SendGrid tasks often trigger Saleor internal events after successful delivery, such as `customer_password_reset_link_sent_event` [saleor/plugins/sendgrid/tasks.py:66-68]().

### Configuration
The plugin requires a SendGrid API Key and a mapping of Saleor notification types to SendGrid Template IDs (e.g., `order_confirmation_template_id`) [saleor/plugins/sendgrid/tasks.py:183-190]().

Sources: [saleor/plugins/sendgrid/tasks.py:22-32](), [saleor/plugins/sendgrid/tasks.py:183-198]()

---

# Page: Product Management

# Product Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [conftest.py](conftest.py)
- [saleor/graphql/checkout/tests/test_checkout.py](saleor/graphql/checkout/tests/test_checkout.py)
- [saleor/graphql/checkout/types.py](saleor/graphql/checkout/types.py)
- [saleor/graphql/core/tests/test_file_validation.py](saleor/graphql/core/tests/test_file_validation.py)
- [saleor/graphql/core/validators/file.py](saleor/graphql/core/validators/file.py)
- [saleor/graphql/order/tests/benchmark/test_order.py](saleor/graphql/order/tests/benchmark/test_order.py)
- [saleor/graphql/order/types.py](saleor/graphql/order/types.py)
- [saleor/graphql/product/bulk_mutations/product_bulk_create.py](saleor/graphql/product/bulk_mutations/product_bulk_create.py)
- [saleor/graphql/product/mutations/product/product_media_create.py](saleor/graphql/product/mutations/product/product_media_create.py)
- [saleor/graphql/product/resolvers.py](saleor/graphql/product/resolvers.py)
- [saleor/graphql/product/schema.py](saleor/graphql/product/schema.py)
- [saleor/graphql/product/tests/mutations/test_product_bulk_create.py](saleor/graphql/product/tests/mutations/test_product_bulk_create.py)
- [saleor/graphql/product/tests/mutations/test_product_media_create.py](saleor/graphql/product/tests/mutations/test_product_media_create.py)
- [saleor/graphql/product/types/products.py](saleor/graphql/product/types/products.py)
- [saleor/graphql/product/utils.py](saleor/graphql/product/utils.py)
- [saleor/graphql/schema.graphql](saleor/graphql/schema.graphql)
- [saleor/graphql/shop/tests/benchmark/test_homepage.py](saleor/graphql/shop/tests/benchmark/test_homepage.py)
- [saleor/graphql/shop/types.py](saleor/graphql/shop/types.py)
- [saleor/menu/migrations/0001_initial.py](saleor/menu/migrations/0001_initial.py)
- [saleor/menu/models.py](saleor/menu/models.py)
- [saleor/page/models.py](saleor/page/models.py)
- [saleor/product/__init__.py](saleor/product/__init__.py)
- [saleor/product/error_codes.py](saleor/product/error_codes.py)
- [saleor/product/migrations/0203_alter_productmedia_external_url.py](saleor/product/migrations/0203_alter_productmedia_external_url.py)
- [saleor/product/migrations/0205_merge_20260615_1308.py](saleor/product/migrations/0205_merge_20260615_1308.py)
- [saleor/product/models.py](saleor/product/models.py)
- [saleor/site/models.py](saleor/site/models.py)
- [saleor/tests/fixtures.py](saleor/tests/fixtures.py)
- [saleor/thumbnail/__init__.py](saleor/thumbnail/__init__.py)
- [saleor/thumbnail/tests/test_utils.py](saleor/thumbnail/tests/test_utils.py)
- [saleor/thumbnail/tests/test_views.py](saleor/thumbnail/tests/test_views.py)
- [saleor/thumbnail/utils.py](saleor/thumbnail/utils.py)
- [saleor/thumbnail/views.py](saleor/thumbnail/views.py)

</details>



## Purpose and Scope

The product management system serves as the foundation for the Saleor e-commerce catalog. It manages the lifecycle of products, variants, categories, and collections, while coordinating complex features like digital content delivery, gift card issuance, and media handling. This system is designed for multi-channel operations, allowing distinct pricing, availability, and attributes across different sales channels.

For detailed technical implementation of sub-systems, see the following child pages:
- **[Digital Products](#7.1)**: Covers modern digital content delivery, access control, and the transition away from legacy digital tables.
- **[Gift Cards](#7.2)**: Details the gift card lifecycle, including race-safe balance adjustments and the bearer instrument security model.
- **[Product Export and Media](#7.3)**: Explains CSV data export, thumbnail generation pipelines, and media upload management.

## Product Catalog Architecture

Saleor's catalog is structured around a hierarchy of `ProductType`, `Product`, and `ProductVariant`. This structure is further organized by `Category` (a tree structure) and `Collection` (flat groupings).

```mermaid
graph TD
    subgraph "Catalog Hierarchy"
        ProductType["ProductType<br/>product/models.py"]
        Product["Product<br/>product/models.py"]
        ProductVariant["ProductVariant<br/>product/models.py"]
    end
    
    subgraph "Organization"
        Category["Category (MPTT)<br/>product/models.py"]
        Collection["Collection<br/>product/models.py"]
    end

    subgraph "Channel & Pricing"
        ProductListing["ProductChannelListing<br/>product/models.py"]
        VariantListing["ProductVariantChannelListing<br/>product/models.py"]
    end

    ProductType --> Product
    Product --> ProductVariant
    Category -.-> Product
    Collection -.-> Product
    Product --- ProductListing
    ProductVariant --- VariantListing
```
Sources: [saleor/product/models.py:57-205]()

### Core Data Entities

The catalog relies on several key Django models to maintain data integrity and searchability:

| Model | Role | Key Features |
| :--- | :--- | :--- |
| `ProductType` | Defines common attributes for a group of products. | `kind` (Normal/GiftCard), `is_shipping_required`. [saleor/product/models.py:127-145]() |
| `Product` | The base entity for a catalog item. | `search_document`, `search_vector` for GIN indexing. [saleor/product/models.py:176-202]() |
| `ProductVariant` | The stock-keeping unit (SKU) that customers purchase. | `sku`, `track_inventory`, `quantity_limit_per_checkout`. [saleor/product/models.py:255-290]() |
| `Category` | Hierarchical organization using MPTT. | `parent` relationship, `slug` uniqueness. [saleor/product/models.py:57-84]() |

## Pricing and Availability

Saleor uses a channel-centric approach to pricing. Prices are not stored on the `Product` or `ProductVariant` models directly but in specific "Listing" models that link variants to `Channel` entities.

```mermaid
graph LR
    subgraph "Code Entities"
        PV["ProductVariant"]
        PVCL["ProductVariantChannelListing"]
        CH["Channel"]
    end

    subgraph "Pricing Logic"
        Price["price_amount"]
        Cost["cost_price_amount"]
        Preorder["preorder_threshold"]
    end

    PV --> PVCL
    CH --> PVCL
    PVCL --> Price
    PVCL --> Cost
    PVCL --> Preorder
```
Sources: [saleor/graphql/product/types/products.py:168-196](), [saleor/product/models.py:20-22]()

### Stock and Inventory
Inventory is managed via `Warehouse` and `Stock` models. The system supports stock reservations to prevent overselling during high-traffic checkout flows. Availability is calculated dynamically based on channel-warehouse mappings.

Sources: [saleor/graphql/product/types/products.py:122-130](), [saleor/site/models.py:83-86]()

## Digital Products and Gift Cards

Saleor handles non-physical goods through specialized logic within the product system.

*   **Digital Products**: Managed via the `ProductType` and `ProductVariant` models. Saleor has transitioned from legacy `DigitalContent` tables to a more streamlined approach. For details on how digital files are served via secure tokens, see **[Digital Products](#7.1)**.
*   **Gift Cards**: Represented as a specific `ProductTypeKind`. Unlike standard products, gift cards have a balance lifecycle and are treated as bearer instruments. For the security model and balance management, see **[Gift Cards](#7.2)**.

Sources: [saleor/product/models.py:130-133](), [saleor/site/models.py:95-104](), [CHANGELOG.md:23-24]()

## Media and Content Management

The product catalog includes support for multiple media types, including images and external URLs (e.g., video). 

*   **Media Handling**: `ProductMedia` objects are associated with products and can be assigned to specific variants.
*   **Thumbnails**: Saleor utilizes an on-the-fly thumbnail generation system to serve optimized images.
*   **Exports**: Catalog data can be exported to CSV files for external processing.

For implementation details on the media pipeline and export tasks, see **[Product Export and Media](#7.3)**.

Sources: [saleor/graphql/product/types/products.py:135-138](), [saleor/graphql/product/schema.py:46-53]()

---

# Page: Digital Products

# Digital Products

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [conftest.py](conftest.py)
- [saleor/giftcard/__init__.py](saleor/giftcard/__init__.py)
- [saleor/giftcard/error_codes.py](saleor/giftcard/error_codes.py)
- [saleor/giftcard/events.py](saleor/giftcard/events.py)
- [saleor/giftcard/models.py](saleor/giftcard/models.py)
- [saleor/giftcard/tests/test_utils.py](saleor/giftcard/tests/test_utils.py)
- [saleor/giftcard/utils.py](saleor/giftcard/utils.py)
- [saleor/graphql/checkout/tests/test_checkout.py](saleor/graphql/checkout/tests/test_checkout.py)
- [saleor/graphql/checkout/types.py](saleor/graphql/checkout/types.py)
- [saleor/graphql/core/tests/test_file_validation.py](saleor/graphql/core/tests/test_file_validation.py)
- [saleor/graphql/core/validators/file.py](saleor/graphql/core/validators/file.py)
- [saleor/graphql/giftcard/dataloaders.py](saleor/graphql/giftcard/dataloaders.py)
- [saleor/graphql/giftcard/filters.py](saleor/graphql/giftcard/filters.py)
- [saleor/graphql/giftcard/resolvers.py](saleor/graphql/giftcard/resolvers.py)
- [saleor/graphql/giftcard/schema.py](saleor/graphql/giftcard/schema.py)
- [saleor/graphql/giftcard/tests/mutations/test_gift_card_create.py](saleor/graphql/giftcard/tests/mutations/test_gift_card_create.py)
- [saleor/graphql/giftcard/tests/mutations/test_gift_card_resend.py](saleor/graphql/giftcard/tests/mutations/test_gift_card_resend.py)
- [saleor/graphql/giftcard/tests/queries/test_gift_card.py](saleor/graphql/giftcard/tests/queries/test_gift_card.py)
- [saleor/graphql/giftcard/tests/queries/test_gift_card_filtering.py](saleor/graphql/giftcard/tests/queries/test_gift_card_filtering.py)
- [saleor/graphql/giftcard/tests/queries/test_gift_cards.py](saleor/graphql/giftcard/tests/queries/test_gift_cards.py)
- [saleor/graphql/giftcard/types.py](saleor/graphql/giftcard/types.py)
- [saleor/graphql/order/tests/benchmark/test_order.py](saleor/graphql/order/tests/benchmark/test_order.py)
- [saleor/graphql/order/types.py](saleor/graphql/order/types.py)
- [saleor/graphql/product/bulk_mutations/product_bulk_create.py](saleor/graphql/product/bulk_mutations/product_bulk_create.py)
- [saleor/graphql/product/mutations/product/product_media_create.py](saleor/graphql/product/mutations/product/product_media_create.py)
- [saleor/graphql/product/resolvers.py](saleor/graphql/product/resolvers.py)
- [saleor/graphql/product/schema.py](saleor/graphql/product/schema.py)
- [saleor/graphql/product/tests/mutations/test_product_bulk_create.py](saleor/graphql/product/tests/mutations/test_product_bulk_create.py)
- [saleor/graphql/product/tests/mutations/test_product_media_create.py](saleor/graphql/product/tests/mutations/test_product_media_create.py)
- [saleor/graphql/product/types/products.py](saleor/graphql/product/types/products.py)
- [saleor/graphql/product/utils.py](saleor/graphql/product/utils.py)
- [saleor/graphql/schema.graphql](saleor/graphql/schema.graphql)
- [saleor/graphql/shop/tests/benchmark/test_homepage.py](saleor/graphql/shop/tests/benchmark/test_homepage.py)
- [saleor/graphql/shop/types.py](saleor/graphql/shop/types.py)
- [saleor/menu/migrations/0001_initial.py](saleor/menu/migrations/0001_initial.py)
- [saleor/menu/models.py](saleor/menu/models.py)
- [saleor/page/models.py](saleor/page/models.py)
- [saleor/product/__init__.py](saleor/product/__init__.py)
- [saleor/product/error_codes.py](saleor/product/error_codes.py)
- [saleor/product/migrations/0203_alter_productmedia_external_url.py](saleor/product/migrations/0203_alter_productmedia_external_url.py)
- [saleor/product/migrations/0205_merge_20260615_1308.py](saleor/product/migrations/0205_merge_20260615_1308.py)
- [saleor/product/models.py](saleor/product/models.py)
- [saleor/site/models.py](saleor/site/models.py)
- [saleor/tests/fixtures.py](saleor/tests/fixtures.py)
- [saleor/thumbnail/__init__.py](saleor/thumbnail/__init__.py)
- [saleor/thumbnail/tests/test_utils.py](saleor/thumbnail/tests/test_utils.py)
- [saleor/thumbnail/tests/test_views.py](saleor/thumbnail/tests/test_views.py)
- [saleor/thumbnail/utils.py](saleor/thumbnail/utils.py)
- [saleor/thumbnail/views.py](saleor/thumbnail/views.py)

</details>



This document covers Saleor's digital product system, which handles downloadable content delivery, access control, and download management. Digital products enable merchants to sell downloadable files such as software, e-books, or digital media through the same order processing workflow as physical products.

Saleor has modernized its digital product handling by removing legacy `product_digitalcontent` and `product_digitalcontenturl` tables in version 3.24, moving towards a more flexible metadata and attribute-based approach for identifying digital items.

## Overview

Digital products in Saleor are products that deliver content instead of requiring physical fulfillment. The system supports secure, tokenized download delivery, access control, and integration with the standard order processing workflow.

Key capabilities include:
- Secure file delivery through tokenized URLs.
- Download count tracking and limits.
- Time-based access control.
- Integration with order completion workflow.
- Removal of legacy digital content models in favor of extensible attributes.

## Modern Digital Product Handling

Starting from Saleor 3.23 and 3.24, the legacy digital content feature has been removed. Digital products are now primarily identified by their product type configuration and attributes.

### Product Type Configuration
The `isDigital` field on `ProductType` and its related filters have been removed. Instead, the system relies on the `is_shipping_required` flag on the `ProductType` model to determine if a product is non-physical.

- `ProductType.is_shipping_required`: When set to `False`, the product is treated as non-physical (digital or service) [saleor/product/models.py:131-131]().
- Legacy columns like `is_digital` were detached from the ORM and dropped from the database [saleor/CHANGELOG.md:41-43]().

### Removal of Legacy Tables
The following database artifacts from the legacy digital content system were removed in version 3.24:
- `product_digitalcontent` table.
- `product_digitalcontenturl` table.
- `automatic_fulfillment_digital_products` column in `site_sitesettings`.
- `default_digital_max_downloads` column in `site_sitesettings`.
- `default_digital_url_valid_days` column in `site_sitesettings`.

Sources: [saleor/CHANGELOG.md:41-43](), [saleor/product/models.py:131-133]()

## Digital Content Architecture (Current)

While the legacy tables were removed, Saleor still manages the fulfillment of non-shippable items.

### Fulfillment of Digital Items
Digital items are fulfilled as part of the standard fulfillment process. The `Order` and `Fulfillment` models track these items. In version 3.24, the `digital_lines` key was removed from fulfillment notification payloads because all lines (physical and digital) are now consolidated into `physical_lines`.

```mermaid
graph TD
    Order["Order"]
    OrderLine["OrderLine (is_shipping_required=False)"]
    Fulfillment["Fulfillment"]
    Notification["Fulfillment Notification"]
    
    Order --> OrderLine
    OrderLine --> Fulfillment
    Fulfillment --> Notification
    Notification -.-> |"Contains all lines in"| PhysicalLines["physical_lines payload"]
```

Sources: [saleor/CHANGELOG.md:24-24](), [saleor/product/models.py:131-131]()

### Digital Content Access Flow

Digital content delivery typically involves generating access tokens or links. Although the built-in legacy table is gone, the workflow for digital delivery remains integrated into the order lifecycle.

```mermaid
sequenceDiagram
    participant C as "Customer"
    participant O as "Order API"
    participant F as "Fulfillment System"
    participant W as "Webhooks / Apps"
    
    C->>O: Complete Checkout
    O->>F: Create Fulfillment
    F->>W: Trigger FULFILLMENT_CREATED
    W-->>C: Deliver Digital Access (Email/Link)
```

Sources: [saleor/graphql/schema.graphql:35-37](), [saleor/graphql/order/types.py:173-182]()

## Access Control and Permissions

Access to digital product information and fulfillment status is protected by Saleor's permission system.

| Permission | Purpose |
|------------|---------|
| `MANAGE_ORDERS` | Required to manage and view fulfillment of digital items [saleor/product/models.py:51-51](). |
| `MANAGE_PRODUCTS` | Required to configure product types and non-shippable flags [saleor/product/models.py:53-53](). |

### Permission Groups
Permissions are often checked via the `ALL_PRODUCTS_PERMISSIONS` list, which includes `MANAGE_ORDERS`, `MANAGE_DISCOUNTS`, and `MANAGE_PRODUCTS`. These permissions allow staff or apps to view all products, including those that are digital and potentially unpublished.

Sources: [saleor/product/models.py:48-54](), [saleor/graphql/order/types.py:45-53]()

## Digital Products in Site Settings

The `SiteSettings` model previously held defaults for digital products. These have been phased out to allow for more granular control via Apps or Attributes.

- **Legacy Settings Removed**: `default_digital_max_downloads` and `default_digital_url_valid_days` are no longer present in the `SiteSettings` model [saleor/CHANGELOG.md:41-43]().
- **Automatic Fulfillment**: The setting `automatically_fulfill_non_shippable_gift_card` remains for gift cards, which are a specialized form of digital product [saleor/graphql/shop/types.py:85-85]().

Sources: [saleor/site/models.py:38-129](), [saleor/graphql/shop/types.py:83-91]()

## Integration with Webhooks

The removal of legacy digital events means that integrations should now rely on standard order and fulfillment webhooks to trigger digital content delivery.

- **Removed Events**: `DIGITAL_LINKS` (OrderEventsEmailsEnum) and `DIGITAL_LINK_DOWNLOADED` (CustomerEventsEnum) were deleted in version 3.23 [saleor/CHANGELOG.md:23-23]().
- **Recommended Webhooks**: Use `FULFILLMENT_CREATED` or `ORDER_FULLY_PAID` to trigger external digital delivery services.

Sources: [saleor/CHANGELOG.md:23-23](), [saleor/graphql/order/types.py:173-182]()

---

# Page: Gift Cards

# Gift Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/giftcard/__init__.py](saleor/giftcard/__init__.py)
- [saleor/giftcard/error_codes.py](saleor/giftcard/error_codes.py)
- [saleor/giftcard/events.py](saleor/giftcard/events.py)
- [saleor/giftcard/gateway.py](saleor/giftcard/gateway.py)
- [saleor/giftcard/migrations/0024_alter_giftcardevent_type.py](saleor/giftcard/migrations/0024_alter_giftcardevent_type.py)
- [saleor/giftcard/models.py](saleor/giftcard/models.py)
- [saleor/giftcard/tests/test_gateway.py](saleor/giftcard/tests/test_gateway.py)
- [saleor/giftcard/tests/test_utils.py](saleor/giftcard/tests/test_utils.py)
- [saleor/giftcard/utils.py](saleor/giftcard/utils.py)
- [saleor/graphql/giftcard/dataloaders.py](saleor/graphql/giftcard/dataloaders.py)
- [saleor/graphql/giftcard/filters.py](saleor/graphql/giftcard/filters.py)
- [saleor/graphql/giftcard/resolvers.py](saleor/graphql/giftcard/resolvers.py)
- [saleor/graphql/giftcard/schema.py](saleor/graphql/giftcard/schema.py)
- [saleor/graphql/giftcard/tests/mutations/test_gift_card_create.py](saleor/graphql/giftcard/tests/mutations/test_gift_card_create.py)
- [saleor/graphql/giftcard/tests/mutations/test_gift_card_resend.py](saleor/graphql/giftcard/tests/mutations/test_gift_card_resend.py)
- [saleor/graphql/giftcard/tests/queries/test_gift_card.py](saleor/graphql/giftcard/tests/queries/test_gift_card.py)
- [saleor/graphql/giftcard/tests/queries/test_gift_card_filtering.py](saleor/graphql/giftcard/tests/queries/test_gift_card_filtering.py)
- [saleor/graphql/giftcard/tests/queries/test_gift_cards.py](saleor/graphql/giftcard/tests/queries/test_gift_cards.py)
- [saleor/graphql/giftcard/types.py](saleor/graphql/giftcard/types.py)
- [saleor/graphql/order/mutations/order_grant_refund_create.py](saleor/graphql/order/mutations/order_grant_refund_create.py)
- [saleor/graphql/order/mutations/order_grant_refund_update.py](saleor/graphql/order/mutations/order_grant_refund_update.py)
- [saleor/graphql/order/mutations/order_grant_refund_utils.py](saleor/graphql/order/mutations/order_grant_refund_utils.py)
- [saleor/graphql/order/tests/mutations/test_order_grant_refund_create.py](saleor/graphql/order/tests/mutations/test_order_grant_refund_create.py)
- [saleor/graphql/order/tests/mutations/test_order_grant_refund_update.py](saleor/graphql/order/tests/mutations/test_order_grant_refund_update.py)
- [saleor/graphql/payment/mutations/transaction/transaction_request_action.py](saleor/graphql/payment/mutations/transaction/transaction_request_action.py)
- [saleor/graphql/payment/mutations/transaction/transaction_request_refund_for_granted_refund.py](saleor/graphql/payment/mutations/transaction/transaction_request_refund_for_granted_refund.py)
- [saleor/graphql/payment/tests/mutations/test_transaction_request_action.py](saleor/graphql/payment/tests/mutations/test_transaction_request_action.py)
- [saleor/graphql/payment/tests/test_utils.py](saleor/graphql/payment/tests/test_utils.py)
- [saleor/graphql/payment/utils.py](saleor/graphql/payment/utils.py)

</details>



Gift cards in Saleor are implemented as a **bearer instrument** that can be issued by staff, purchased by customers as products, or generated in bulk. They maintain a balance that can be redeemed across multiple checkouts until exhausted or expired.

## Overview and Security Model

The gift card system follows a security model where the full code is treated as a sensitive credential. 
- **Bearer Instrument:** By default, anyone with the code can use the card [saleor/giftcard/models.py:46-48]().
- **Restricted Access:** Gift cards can be assigned to a specific user. When assigned, only that user (authenticated) can apply the code to a checkout [saleor/giftcard/utils.py:72-81]().
- **Audit Trail:** Every change to a gift card (balance adjustment, assignment, usage) is recorded in the `GiftCardEvent` table [saleor/giftcard/models.py:155-171]().

## Data Model

The core of the system is the `GiftCard` model, which tracks balances in a specific currency and manages the lifecycle states.

### Key Entities

| Entity | Description |
| :--- | :--- |
| `GiftCard` | The main record storing the code, balances (`initial_balance`, `current_balance`), and status [saleor/giftcard/models.py:45-129](). |
| `GiftCardTag` | Labeling system for organizing and filtering gift cards [saleor/giftcard/models.py:19-31](). |
| `GiftCardEvent` | Log of all actions performed on a card, including balance changes and user assignments [saleor/giftcard/models.py:155-172](). |

### Logic and State Flow

The following diagram illustrates the relationship between GraphQL mutations and the underlying model logic.

```mermaid
graph TD
    subgraph "GraphQL Mutation Space"
        GC_CREATE["giftCardCreate"]
        GC_ASSIGN["giftCardAssignUser"]
        GC_ADJUST["giftCardBalanceAdjust"]
        GC_DELETE["giftCardDelete"]
    end

    subgraph "Code Logic Space (saleor/giftcard/utils.py)"
        ASSIGN_FN["assign_gift_card_to_user()"]
        CREATE_FN["gift_cards_create()"]
    end

    subgraph "Database Space (saleor/giftcard/models.py)"
        MODEL_GC[("GiftCard Model")]
        MODEL_EVENT[("GiftCardEvent Model")]
    end

    GC_CREATE --> CREATE_FN
    GC_ASSIGN --> ASSIGN_FN
    GC_ADJUST --> MODEL_GC
    
    CREATE_FN --> MODEL_GC
    ASSIGN_FN --> MODEL_GC
    
    MODEL_GC -.->|Tracks history| MODEL_EVENT
```
**Sources:** [saleor/giftcard/models.py:45-172](), [saleor/giftcard/utils.py:106-145](), [saleor/graphql/giftcard/schema.py:140-156]()

## Gift Card Lifecycle

### 1. Creation and Issuance
Gift cards can be created manually via `giftCardCreate` or `giftCardBulkCreate` [saleor/graphql/giftcard/schema.py:145-152](). When created, Saleor generates a unique code (min 8 characters) and an initial balance [saleor/giftcard/models.py:46-48](). 

Staff can configure expiry dates based on site settings (e.g., "expires in 1 year") using `calculate_expiry_date` [saleor/giftcard/utils.py:181-184]().

### 2. Balance Adjustments (Race-Safe)
The balance is managed via `current_balance_amount`. To prevent race conditions during concurrent checkouts or manual adjustments, Saleor uses database-level row locking (`select_for_update`) [saleor/giftcard/utils.py:114](). 

The database also enforces a `CheckConstraint` to ensure the balance never drops below zero [saleor/giftcard/models.py:142-148]().

### 3. Redemption at Checkout
Redemption involves attaching the card code to a `Checkout` object.
1. **Validation:** Saleor checks if the card is active, not expired, and matches the checkout currency [saleor/giftcard/utils.py:50-58]().
2. **Assignment Check:** If the card is assigned to a specific email/user, the system verifies the checkout owner matches the assignee [saleor/giftcard/utils.py:60-81]().
3. **Application:** The card is added to `checkout.gift_cards` [saleor/giftcard/utils.py:83]().

### 4. Fulfillment of Gift Card Products
When a customer buys a "Gift Card" product, the card is not issued until the order line is fulfilled. The function `fulfill_gift_card_lines` handles the generation of the card and sending the notification to the customer [saleor/giftcard/utils.py:198-235]().

## Bearer Instrument Security & User Assignment

A critical part of the gift card logic is the transition from a generic bearer code to a user-restricted instrument.

```mermaid
sequenceDiagram
    participant API as GraphQL API
    participant Utils as giftcard/utils.py
    participant DB as PostgreSQL (Locked)

    API->>Utils: assign_gift_card_to_user(gift_card, user)
    Utils->>DB: SELECT FOR UPDATE (Lock GiftCard row)
    Note over Utils, DB: Ensure card hasn't been used yet
    Utils->>DB: Check for active payments in attached checkouts
    alt Has Payments or Used
        Utils-->>API: Raise GiftCardCannotAssign
    else Valid
        Utils->>DB: Clear existing checkouts (Invalidate)
        Utils->>DB: Set assigned_to = user
        Utils-->>API: Success
    end
```
**Sources:** [saleor/giftcard/utils.py:106-145]()

### Deactivation on User Deletion
Because `GiftCard.assigned_to` uses `on_delete=PROTECT`, users cannot be deleted if they own gift cards [saleor/giftcard/models.py:74](). The utility `deactivate_assigned_gift_cards` must be called during user deletion to null the reference and deactivate the cards simultaneously to prevent "ghost" ownership [saleor/giftcard/utils.py:146-180]().

## Gift Card Transactions

Gift cards are integrated into the payment system as a specialized gateway. When a gift card is used to pay for an order, it creates a `TransactionItem` with the `app_identifier` set to `GIFT_CARD_PAYMENT_GATEWAY_ID` (`saleor.giftcard`) [saleor/graphql/payment/mutations/transaction/transaction_request_action.py:9-13]().

- **Cancellations:** If a gift card transaction is canceled before the order is finalized, the held balance is released [saleor/graphql/payment/mutations/transaction/transaction_request_action.py:116-117]().
- **Refunds:** Refunding an order paid via gift card returns the amount to the gift card balance rather than a bank account [saleor/graphql/payment/mutations/transaction/transaction_request_action.py:147-150]().

## Event Logging

The `GiftCardEvent` system tracks the full history. Types defined in `GiftCardEvents` include:
- `ISSUED`: Initial creation [saleor/giftcard/events.py:14-30]().
- `USED_IN_ORDER`: Redeemed during checkout [saleor/giftcard/__init__.py:23]().
- `BALANCE_ADJUSTED`: Manual staff adjustment [saleor/giftcard/events.py:33-54]().
- `SENT_TO_CUSTOMER`: When the code is emailed [saleor/giftcard/events.py:121-130]().

**Sources:**
- [saleor/giftcard/models.py:45-175]() (Data Models)
- [saleor/giftcard/utils.py:42-180]() (Core Logic)
- [saleor/giftcard/events.py:14-230]() (Event Implementation)
- [saleor/graphql/giftcard/types.py:145-200]() (GraphQL Types)
- [saleor/graphql/payment/mutations/transaction/transaction_request_action.py:88-157]() (Payment Integration)

---

# Page: Product Export and Media

# Product Export and Media

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/csv/__init__.py](saleor/csv/__init__.py)
- [saleor/csv/events.py](saleor/csv/events.py)
- [saleor/csv/migrations/0001_initial.py](saleor/csv/migrations/0001_initial.py)
- [saleor/csv/models.py](saleor/csv/models.py)
- [saleor/csv/tasks.py](saleor/csv/tasks.py)
- [saleor/csv/tests/export/products_data/test_get_products_data.py](saleor/csv/tests/export/products_data/test_get_products_data.py)
- [saleor/csv/tests/export/products_data/test_handle_relations_data.py](saleor/csv/tests/export/products_data/test_handle_relations_data.py)
- [saleor/csv/tests/export/products_data/utils.py](saleor/csv/tests/export/products_data/utils.py)
- [saleor/csv/tests/export/test_export.py](saleor/csv/tests/export/test_export.py)
- [saleor/csv/tests/test_tasks.py](saleor/csv/tests/test_tasks.py)
- [saleor/csv/utils/__init__.py](saleor/csv/utils/__init__.py)
- [saleor/csv/utils/export.py](saleor/csv/utils/export.py)
- [saleor/csv/utils/products_data.py](saleor/csv/utils/products_data.py)
- [saleor/graphql/core/tests/test_file_validation.py](saleor/graphql/core/tests/test_file_validation.py)
- [saleor/graphql/core/validators/file.py](saleor/graphql/core/validators/file.py)
- [saleor/graphql/csv/enums.py](saleor/graphql/csv/enums.py)
- [saleor/graphql/csv/filters.py](saleor/graphql/csv/filters.py)
- [saleor/graphql/csv/mutations/__init__.py](saleor/graphql/csv/mutations/__init__.py)
- [saleor/graphql/csv/mutations/base_export.py](saleor/graphql/csv/mutations/base_export.py)
- [saleor/graphql/csv/mutations/export_gift_cards.py](saleor/graphql/csv/mutations/export_gift_cards.py)
- [saleor/graphql/csv/mutations/export_products.py](saleor/graphql/csv/mutations/export_products.py)
- [saleor/graphql/csv/sorters.py](saleor/graphql/csv/sorters.py)
- [saleor/graphql/csv/tests/mutations/test_export_gift_cards.py](saleor/graphql/csv/tests/mutations/test_export_gift_cards.py)
- [saleor/graphql/csv/tests/mutations/test_export_products.py](saleor/graphql/csv/tests/mutations/test_export_products.py)
- [saleor/graphql/csv/tests/queries/test_export_file.py](saleor/graphql/csv/tests/queries/test_export_file.py)
- [saleor/graphql/csv/tests/queries/test_export_files.py](saleor/graphql/csv/tests/queries/test_export_files.py)
- [saleor/graphql/csv/types.py](saleor/graphql/csv/types.py)
- [saleor/graphql/product/bulk_mutations/product_bulk_create.py](saleor/graphql/product/bulk_mutations/product_bulk_create.py)
- [saleor/graphql/product/mutations/product/product_media_create.py](saleor/graphql/product/mutations/product/product_media_create.py)
- [saleor/graphql/product/tests/mutations/test_product_bulk_create.py](saleor/graphql/product/tests/mutations/test_product_bulk_create.py)
- [saleor/graphql/product/tests/mutations/test_product_media_create.py](saleor/graphql/product/tests/mutations/test_product_media_create.py)
- [saleor/graphql/product/utils.py](saleor/graphql/product/utils.py)
- [saleor/product/__init__.py](saleor/product/__init__.py)
- [saleor/product/error_codes.py](saleor/product/error_codes.py)
- [saleor/product/migrations/0203_alter_productmedia_external_url.py](saleor/product/migrations/0203_alter_productmedia_external_url.py)
- [saleor/product/migrations/0205_merge_20260615_1308.py](saleor/product/migrations/0205_merge_20260615_1308.py)
- [saleor/thumbnail/__init__.py](saleor/thumbnail/__init__.py)
- [saleor/thumbnail/tests/test_utils.py](saleor/thumbnail/tests/test_utils.py)
- [saleor/thumbnail/tests/test_views.py](saleor/thumbnail/tests/test_views.py)
- [saleor/thumbnail/utils.py](saleor/thumbnail/utils.py)
- [saleor/thumbnail/views.py](saleor/thumbnail/views.py)

</details>



Saleor provides robust systems for bulk data extraction via CSV/XLSX and comprehensive product media management. The export system utilizes background tasks for non-blocking data generation, while the media system handles file validation, external URL probing, and automated thumbnail generation.

## Product Export System

The export functionality allows staff members to export products, gift cards, and voucher codes into CSV or XLSX formats. The process is asynchronous, triggered by GraphQL mutations and processed by Celery workers.

### Export Architecture and Data Flow

The export process starts with a `ExportFile` model instance, which tracks the job status (e.g., `PENDING`, `SUCCESS`, `FAILED`) [saleor/csv/models.py]().

1.  **Trigger**: A GraphQL mutation (e.g., `exportProducts`) creates an `ExportFile` record and triggers a Celery task [saleor/graphql/csv/mutations/export_products.py]().
2.  **Task Execution**: `export_products_task` calls `export_products` to begin data extraction [saleor/csv/tasks.py]().
3.  **Batch Processing**: To prevent memory exhaustion, products are fetched in batches of 1000 [saleor/csv/utils/export.py:26-26]().
4.  **Data Transformation**: `get_products_data` transforms Django models into flattened dictionary structures suitable for tabular formats [saleor/csv/utils/products_data.py:32-38]().
5.  **Persistence**: The resulting file is saved to the configured storage, and a notification with a download link is sent to the requestor [saleor/csv/utils/export.py:59-61]().

### Technical Entity Mapping: Export

The following diagram maps the high-level export flow to specific code entities.

| Code Entity | Responsibility |
| :--- | :--- |
| `ExportFile` | Database model tracking the export job and storing the final file [saleor/csv/models.py](). |
| `export_products` | Entry point for product export logic, orchestrating headers and batching [saleor/csv/utils/export.py:29-35](). |
| `get_products_data` | Aggregates product, variant, attribute, and channel data into a list of dicts [saleor/csv/utils/products_data.py:32-45](). |
| `queryset_in_batches` | Utility to iterate over large querysets efficiently [saleor/csv/utils/export.py:205-205](). |
| `petl` | External library used to wrap data and generate CSV/XLSX files [saleor/csv/utils/export.py:180-187](). |

```mermaid
graph TD
    subgraph "GraphQL Space"
        A["Mutation: exportProducts"] --> B["Create ExportFile Instance"]
    end

    subgraph "Celery Background Space"
        B --> C["Task: export_products_task"]
        C --> D["export_products()"]
        D --> E["get_product_export_fields_and_headers_info()"]
        D --> F["export_products_in_batches()"]
    end

    subgraph "Data Transformation Space"
        F --> G["get_products_data()"]
        G --> H["get_products_relations_data()"]
        G --> I["get_variants_relations_data()"]
        F --> J["append_to_file() via petl"]
    end

    subgraph "Persistence"
        J --> K["save_csv_file_in_export_file()"]
        K --> L["send_export_download_link_notification()"]
    end
```
**Sources:** [saleor/csv/utils/export.py:29-63](), [saleor/csv/utils/products_data.py:32-110](), [saleor/graphql/csv/mutations/export_products.py]().

## Product Media Management

Media management supports both uploaded files and external URLs (OEmbed). Every media item is associated with a `Product` and can optionally be linked to specific `ProductVariant` instances.

### Media Input Validation
Saleor enforces strict validation on media inputs through `validate_media_input` [saleor/graphql/product/utils.py:47-78]():
*   **Exclusivity**: An input must contain either an `image` file or a `media_url`, but not both [saleor/graphql/product/utils.py:60-65]().
*   **Length Constraints**: Alt text is limited to 250 characters [saleor/graphql/product/utils.py:38-38, 66-71]().
*   **File types**: Validates against supported image MIME types (JPEG, PNG, WEBP, etc.) using `is_supported_image_mimetype` [saleor/graphql/core/validators/file.py:90-94]().

### External Media (OEmbed)
When a `media_url` is provided, the system probes the URL to determine if it is a direct image link or an external video provider (e.g., YouTube) [saleor/graphql/product/utils.py:90-142]().
*   **Probing**: `probe_media_url` sends a `GET` request to check the `Content-Type` header [saleor/graphql/product/utils.py:98-105]().
*   **OEmbed**: If the URL is not an image, `get_oembed_data` is used to fetch metadata from supported providers [saleor/graphql/product/utils.py:129-129]().

### Media and Bulk Creation
During `ProductBulkCreate`, media can be processed efficiently. If external image URLs are provided in a bulk operation, Saleor triggers `fetch_product_media_image_task` to download and process those images asynchronously [saleor/graphql/product/bulk_mutations/product_bulk_create.py:20-20]().

### Technical Entity Mapping: Media

```mermaid
graph TD
    subgraph "Input Handling"
        Input["MediaInput (image OR mediaUrl)"] --> Val["validate_media_input()"]
    end

    subgraph "File Validation"
        Val --> Clean["clean_image_file()"]
        Clean --> Mime["detect_mime_type() via magic"]
        Clean --> Format["_validate_image_format()"]
        Clean --> Exif["_validate_image_exif() via PIL"]
    end

    subgraph "External URL Handling"
        Val --> Probe["probe_media_url()"]
        Probe --> Remote["HTTP GET (Stream)"]
        Remote --> OEmbed["get_oembed_data()"]
    end

    subgraph "Storage"
        Clean --> Hash["add_hash_to_file_name()"]
        Hash --> Model["ProductMedia Model"]
    end
```
**Sources:** [saleor/graphql/product/utils.py:47-142](), [saleor/graphql/core/validators/file.py:97-155](), [saleor/product/models.py]().

## Thumbnail Generation

Saleor utilizes a dynamic thumbnail generation system. Thumbnails are typically generated on-demand when requested via the GraphQL API if they do not already exist in storage.

### Key Components:
*   **MIME Support**: The system maps MIME types to PIL identifiers via `MIME_TYPE_TO_PIL_IDENTIFIER` [saleor/graphql/core/validators/file.py:10-10]().
*   **Size Limits**: Maximum image file size is governed by `settings.MAX_IMAGE_FILE_SIZE` [saleor/graphql/core/validators/file.py:111-111]().
*   **ProcessedImage**: A utility class used to handle the resizing and metadata extraction of images [saleor/graphql/core/validators/file.py:11-11, 148-148]().

**Sources:** [saleor/graphql/core/validators/file.py:8-12](), [saleor/thumbnail/utils.py]().

---

# Page: Infrastructure and Operations

# Infrastructure and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/backend.env](.devcontainer/backend.env)
- [.devcontainer/common.env](.devcontainer/common.env)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.env.example](.env.example)
- [.github/workflows/bump-dependencies.yml](.github/workflows/bump-dependencies.yml)
- [.github/workflows/check-licenses.yaml](.github/workflows/check-licenses.yaml)
- [.github/workflows/create-tag-with-release-pr.yml](.github/workflows/create-tag-with-release-pr.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/github-releases-to-discord.yml](.github/workflows/github-releases-to-discord.yml)
- [.github/workflows/graphql-inspector.yml](.github/workflows/graphql-inspector.yml)
- [.github/workflows/migrations-perf-test-check.yml](.github/workflows/migrations-perf-test-check.yml)
- [.github/workflows/migrations-perf-test.yml](.github/workflows/migrations-perf-test.yml)
- [.github/workflows/publish-containers.yml](.github/workflows/publish-containers.yml)
- [.github/workflows/publish-load-test.yml](.github/workflows/publish-load-test.yml)
- [.github/workflows/publish-main.yml](.github/workflows/publish-main.yml)
- [.github/workflows/test-env-cleanup-cron.yml](.github/workflows/test-env-cleanup-cron.yml)
- [.github/workflows/test-env-cleanup.yml](.github/workflows/test-env-cleanup.yml)
- [.github/workflows/test-env-deploy.yml](.github/workflows/test-env-deploy.yml)
- [.github/workflows/test-migrations-compatibility.yml](.github/workflows/test-migrations-compatibility.yml)
- [.github/workflows/test-semgrep-rules.yml](.github/workflows/test-semgrep-rules.yml)
- [.github/workflows/tests-and-linters.yml](.github/workflows/tests-and-linters.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [saleor/__init__.py](saleor/__init__.py)
- [saleor/graphql/core/descriptions.py](saleor/graphql/core/descriptions.py)
- [setup.cfg](setup.cfg)
- [uv.lock](uv.lock)

</details>



Saleor is a high-performance, headless e-commerce platform designed for cloud-native deployment. The infrastructure focuses on scalability, asynchronous processing, and deep observability to support enterprise-level traffic. This section covers the core operational components, including deployment workflows, background task management, and developer productivity tooling.

## Deployment and Build Process

Saleor is packaged as a containerized application using a multi-stage `Dockerfile` to ensure small, secure production images [Dockerfile:1-67](). The build process utilizes `uv` for high-performance Python dependency management [Dockerfile:12-18]() and `collectstatic` for asset preparation [Dockerfile:55]().

The application is served via an ASGI interface using `uvicorn` [Dockerfile:67](), supporting asynchronous communication required for high-concurrency GraphQL operations and webhook deliveries.

### Key Deployment Entities
| Entity | Code Reference | Description |
| :--- | :--- | :--- |
| **ASGI Application** | `saleor.asgi:application` [pyproject.toml:184]() | The entry point for the web server. |
| **Dependency Manager** | `uv` [pyproject.toml:132]() | Used for fast, reproducible environment locks. |
| **Task Runner** | `poethepoet` [pyproject.toml:125]() | Manages development tasks like `migrate`, `worker`, and `start`. |

**Sources:** [Dockerfile:1-68](), [pyproject.toml:129-211]()

## CI/CD and Testing Infrastructure

The CI/CD pipeline, powered by GitHub Actions, automates quality assurance and release orchestration. It includes specialized workflows for migration compatibility, ensuring that database changes do not break existing deployments during rolling updates.

For details, see [CI/CD and Testing Infrastructure](#8.1).

### Infrastructure-to-Code Mapping
The following diagram illustrates how CI/CD workflows interact with the codebase components.

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        W1[".github/workflows/publish-containers.yml"]
        W2[".github/workflows/test-migrations-compatibility.yml"]
        W3[".github/workflows/test-env-deploy.yml"]
    end

    subgraph "Codebase Entities"
        C1["Dockerfile"]
        C2["pyproject.toml"]
        C3["saleor/tests/settings.py"]
        C4["manage.py"]
    end

    W1 -->|Builds| C1
    W1 -->|Checks| C2
    W2 -->|Runs| C4
    W3 -->|Uses| C3
```
**Sources:** [.github/workflows/publish-containers.yml:1-139](), [.github/workflows/test-migrations-compatibility.yml:1-73](), [.github/workflows/test-env-deploy.yml:1-166]()

## Background Tasks and Scheduling

Saleor offloads time-consuming operations to background workers using **Celery**. This includes critical e-commerce logic such as search index updates, order expiry, and webhook deliveries. The system uses **Celery Beat** for periodic scheduling of maintenance tasks.

For details, see [Background Tasks and Scheduling](#8.2).

### Task Execution Architecture
The system differentiates between the web server and the worker environment.

```mermaid
graph LR
    subgraph "Web Layer"
        ASGI["saleor.asgi:application"]
    end

    subgraph "Task Layer"
        Worker["celery worker"]
        Beat["celery beat"]
    end

    subgraph "Configuration"
        Conf["saleor.celeryconf:app"]
        Sched["saleor.schedulers.schedulers.DatabaseScheduler"]
    end

    ASGI -->|Delay Task| Conf
    Conf --> Worker
    Beat -->|Schedule| Sched
    Sched --> Conf
```
**Sources:** [pyproject.toml:186-191](), [pyproject.toml:75-76]()

## Observability and Telemetry

Saleor integrates **OpenTelemetry** (OTel) to provide deep insights into GraphQL query performance and system health. Telemetry spans track the lifecycle of requests, including database queries and external service calls, facilitating rapid debugging in distributed environments.

For details, see [Observability and Telemetry](#8.3).

**Sources:** [pyproject.toml:71-74](), [pyproject.toml:63]()

## Security and Code Quality

Code quality is enforced through a combination of static analysis tools and custom security rules. Saleor utilizes `ruff` for linting and formatting, `mypy` for type safety, and `semgrep` to catch common security pitfalls and enforce architectural patterns.

For details, see [Security and Code Quality](#8.4).

### Linting and Quality Tools
| Tool | Configuration | Purpose |
| :--- | :--- | :--- |
| **Ruff** | `.pre-commit-config.yaml` [17-22]() | Fast linting and formatting. |
| **Mypy** | `.pre-commit-config.yaml` [24-30]() | Static type checking. |
| **Semgrep** | `.semgrep/` [37-57]() | Security and pattern enforcement. |
| **Deptry** | `.pre-commit-config.yaml` [32-35]() | Dependency health checking. |

**Sources:** [.pre-commit-config.yaml:1-80](), [pyproject.toml:116](), [pyproject.toml:98]()

---

# Page: CI/CD and Testing Infrastructure

# CI/CD and Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bump-dependencies.yml](.github/workflows/bump-dependencies.yml)
- [.github/workflows/check-licenses.yaml](.github/workflows/check-licenses.yaml)
- [.github/workflows/create-tag-with-release-pr.yml](.github/workflows/create-tag-with-release-pr.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/github-releases-to-discord.yml](.github/workflows/github-releases-to-discord.yml)
- [.github/workflows/graphql-inspector.yml](.github/workflows/graphql-inspector.yml)
- [.github/workflows/migrations-perf-test-check.yml](.github/workflows/migrations-perf-test-check.yml)
- [.github/workflows/migrations-perf-test.yml](.github/workflows/migrations-perf-test.yml)
- [.github/workflows/publish-containers.yml](.github/workflows/publish-containers.yml)
- [.github/workflows/publish-load-test.yml](.github/workflows/publish-load-test.yml)
- [.github/workflows/publish-main.yml](.github/workflows/publish-main.yml)
- [.github/workflows/test-env-cleanup-cron.yml](.github/workflows/test-env-cleanup-cron.yml)
- [.github/workflows/test-env-cleanup.yml](.github/workflows/test-env-cleanup.yml)
- [.github/workflows/test-env-deploy.yml](.github/workflows/test-env-deploy.yml)
- [.github/workflows/test-migrations-compatibility.yml](.github/workflows/test-migrations-compatibility.yml)
- [.github/workflows/test-semgrep-rules.yml](.github/workflows/test-semgrep-rules.yml)
- [.github/workflows/tests-and-linters.yml](.github/workflows/tests-and-linters.yml)
- [saleor/tests/e2e/__init__.py](saleor/tests/e2e/__init__.py)
- [saleor/tests/e2e/checkout/discounts/sales/test_checkout_product_on_fixed_sale.py](saleor/tests/e2e/checkout/discounts/sales/test_checkout_product_on_fixed_sale.py)
- [saleor/tests/e2e/checkout/discounts/sales/test_checkout_product_on_percentage_sale.py](saleor/tests/e2e/checkout/discounts/sales/test_checkout_product_on_percentage_sale.py)
- [saleor/tests/e2e/checkout/discounts/test_checkout_calculate_correct_discount_for_sale_and_voucher.py](saleor/tests/e2e/checkout/discounts/test_checkout_calculate_correct_discount_for_sale_and_voucher.py)
- [saleor/tests/e2e/checkout/discounts/test_checkout_with_promotion_and_voucher.py](saleor/tests/e2e/checkout/discounts/test_checkout_with_promotion_and_voucher.py)
- [saleor/tests/e2e/checkout/test_checkout_should_be_able_to_remove_shipping_method.py](saleor/tests/e2e/checkout/test_checkout_should_be_able_to_remove_shipping_method.py)
- [saleor/tests/e2e/checkout/test_checkout_with_shipping_method_with_min_order_value.py](saleor/tests/e2e/checkout/test_checkout_with_shipping_method_with_min_order_value.py)
- [saleor/tests/e2e/checkout/utils/__init__.py](saleor/tests/e2e/checkout/utils/__init__.py)
- [saleor/tests/e2e/checkout/utils/checkout_add_promo_code.py](saleor/tests/e2e/checkout/utils/checkout_add_promo_code.py)
- [saleor/tests/e2e/checkout/utils/checkout_complete.py](saleor/tests/e2e/checkout/utils/checkout_complete.py)
- [saleor/tests/e2e/checkout/utils/checkout_create.py](saleor/tests/e2e/checkout/utils/checkout_create.py)
- [saleor/tests/e2e/checkout/utils/checkout_delivery_method_update.py](saleor/tests/e2e/checkout/utils/checkout_delivery_method_update.py)
- [saleor/tests/e2e/checkout/utils/checkout_lines_add.py](saleor/tests/e2e/checkout/utils/checkout_lines_add.py)
- [saleor/tests/e2e/checkout/utils/checkout_lines_delete.py](saleor/tests/e2e/checkout/utils/checkout_lines_delete.py)
- [saleor/tests/e2e/checkout/utils/checkout_lines_update.py](saleor/tests/e2e/checkout/utils/checkout_lines_update.py)
- [saleor/tests/e2e/checkout/utils/checkout_payment_create.py](saleor/tests/e2e/checkout/utils/checkout_payment_create.py)
- [saleor/tests/e2e/checkout/zero_total/__init__.py](saleor/tests/e2e/checkout/zero_total/__init__.py)
- [saleor/tests/e2e/checkout/zero_total/test_0_total_checkout_catalog_promotion_and_shipping_voucher.py](saleor/tests/e2e/checkout/zero_total/test_0_total_checkout_catalog_promotion_and_shipping_voucher.py)
- [saleor/tests/e2e/checkout/zero_total/test_0_total_checkout_line_voucher_and_click_and_collect.py](saleor/tests/e2e/checkout/zero_total/test_0_total_checkout_line_voucher_and_click_and_collect.py)
- [saleor/tests/e2e/checkout/zero_total/test_0_total_checkout_with_order_promotion_and_free_shipping.py](saleor/tests/e2e/checkout/zero_total/test_0_total_checkout_with_order_promotion_and_free_shipping.py)
- [saleor/tests/e2e/orders/discounts/test_manual_order_discount_and_voucher.py](saleor/tests/e2e/orders/discounts/test_manual_order_discount_and_voucher.py)
- [saleor/tests/e2e/orders/discounts/test_order_products_on_catalog_promotion_and_order_promotion.py](saleor/tests/e2e/orders/discounts/test_order_products_on_catalog_promotion_and_order_promotion.py)
- [saleor/tests/e2e/orders/discounts/test_order_products_on_catalog_promotion_and_voucher_entire.py](saleor/tests/e2e/orders/discounts/test_order_products_on_catalog_promotion_and_voucher_entire.py)
- [saleor/tests/e2e/orders/test_bulk_delete_draft_orders.py](saleor/tests/e2e/orders/test_bulk_delete_draft_orders.py)
- [saleor/tests/e2e/orders/test_order_created_by_staff_member.py](saleor/tests/e2e/orders/test_order_created_by_staff_member.py)
- [saleor/tests/e2e/orders/test_order_staff_can_create_order_with_the_same_variant_in_multiple_lines_and_overwrite_prices.py](saleor/tests/e2e/orders/test_order_staff_can_create_order_with_the_same_variant_in_multiple_lines_and_overwrite_prices.py)
- [saleor/tests/e2e/orders/test_order_staff_can_overwrite_prices.py](saleor/tests/e2e/orders/test_order_staff_can_overwrite_prices.py)
- [saleor/tests/e2e/orders/test_unable_to_void_order_without_payment.py](saleor/tests/e2e/orders/test_unable_to_void_order_without_payment.py)
- [saleor/tests/e2e/orders/utils/__init__.py](saleor/tests/e2e/orders/utils/__init__.py)
- [saleor/tests/e2e/orders/utils/draft_order_bulk_delete.py](saleor/tests/e2e/orders/utils/draft_order_bulk_delete.py)
- [saleor/tests/e2e/orders/utils/draft_order_complete.py](saleor/tests/e2e/orders/utils/draft_order_complete.py)
- [saleor/tests/e2e/orders/utils/draft_order_create.py](saleor/tests/e2e/orders/utils/draft_order_create.py)
- [saleor/tests/e2e/orders/utils/draft_order_update.py](saleor/tests/e2e/orders/utils/draft_order_update.py)
- [saleor/tests/e2e/orders/utils/order_discount_add.py](saleor/tests/e2e/orders/utils/order_discount_add.py)
- [saleor/tests/e2e/orders/utils/order_discount_delete.py](saleor/tests/e2e/orders/utils/order_discount_delete.py)
- [saleor/tests/e2e/orders/utils/order_line_update.py](saleor/tests/e2e/orders/utils/order_line_update.py)
- [saleor/tests/e2e/orders/utils/order_lines_create.py](saleor/tests/e2e/orders/utils/order_lines_create.py)
- [saleor/tests/e2e/orders/utils/order_void.py](saleor/tests/e2e/orders/utils/order_void.py)
- [saleor/tests/e2e/orders/zero_total/test_0_total_order_for_lines_with_price_0.py](saleor/tests/e2e/orders/zero_total/test_0_total_order_for_lines_with_price_0.py)
- [saleor/tests/e2e/product/utils/preparing_product.py](saleor/tests/e2e/product/utils/preparing_product.py)
- [saleor/tests/e2e/shipping_zone/utils/shipping_method_channel_listing.py](saleor/tests/e2e/shipping_zone/utils/shipping_method_channel_listing.py)
- [saleor/tests/e2e/shipping_zone/utils/shipping_zone.py](saleor/tests/e2e/shipping_zone/utils/shipping_zone.py)
- [saleor/tests/e2e/taxes/__init__.py](saleor/tests/e2e/taxes/__init__.py)
- [saleor/tests/e2e/taxes/utils/tax_country_configuration_update.py](saleor/tests/e2e/taxes/utils/tax_country_configuration_update.py)
- [saleor/tests/e2e/warehouse/utils/create_warehouse.py](saleor/tests/e2e/warehouse/utils/create_warehouse.py)

</details>



The Saleor CI/CD infrastructure is a robust system built on GitHub Actions designed to ensure code quality, database integrity, and seamless release orchestration. It handles everything from standard unit testing and linting to complex ephemeral environment provisioning and migration performance benchmarking.

## Core Testing Pipeline

The primary testing lifecycle is managed through several interconnected workflows that validate code changes against functional and performance requirements.

### Unit and Integration Testing
The `unit_tests` job in `.github/workflows/tests-and-linters.yml` serves as the first line of defense. It utilizes `uv` for high-performance dependency management and executes `pytest` across multiple logical cores using `pytest-xdist` [ .github/workflows/tests-and-linters.yml:39-89]().

Key features of the test runner include:
- **Database Benchmarking**: The runner records database query counts into a JSON file defined by `BENCH_PATH` [ .github/workflows/tests-and-linters.yml:25-25]().
- **Query Regression Tracking**: For Pull Requests, the system compares the current branch's query counts against the base branch using `pytest-django-queries-ci-tools`, posting differences as PR comments [ .github/workflows/tests-and-linters.yml:101-107]().
- **Service Stack**: Tests run against a containerized environment including PostgreSQL 15 and Valkey (a Redis-compatible cache) [ .github/workflows/tests-and-linters.yml:47-64]().

### End-to-End (E2E) Suite
Separate from unit tests, the E2E suite validates complete business flows (e.g., checkout completion, order fulfillment) [ .github/workflows/e2e.yml:1-73](). These tests are triggered on a schedule and for PRs affecting core logic [ .github/workflows/e2e.yml:3-16]().

### Schema Integrity
The `GraphQL Inspector` workflow monitors `saleor/graphql/schema.graphql` for breaking changes by comparing the PR schema against the base branch's SHA [ .github/workflows/graphql-inspector.yml:1-23]().

---

## Migration and Compatibility Infrastructure

Saleor places heavy emphasis on database migration safety to prevent downtime during deployments.

### Compatibility Checks
The `Test migrations compatibility` workflow ensures that the codebase in the base branch (e.g., `main`) remains compatible with the database schema generated by the PR's migrations [ .github/workflows/test-migrations-compatibility.yml:1-73]().
1. **Apply Migrations**: The workflow runs `python manage.py migrate` using the PR's code [ .github/workflows/test-migrations-compatibility.yml:54-57]().
2. **Revert Code**: It checks out the base branch [ .github/workflows/test-migrations-compatibility.yml:59-62]().
3. **Verify**: It runs tests against the upgraded database using the old code to ensure no breaking changes were introduced to the DB layer that the current production code cannot handle [ .github/workflows/test-migrations-compatibility.yml:69-72]().

### Performance Benchmarking
For migrations that handle large datasets, the `Migrations performance test` workflow can be triggered by adding the `migrations perf test` label to a PR [ .github/workflows/migrations-perf-test.yml:1-10]().
- It deploys a specialized environment via an AWS Lambda function (`migrations-perf-test-manager`) [ .github/workflows/migrations-perf-test.yml:50-66]().
- It measures the execution time and resource impact of migrations before they are merged.

---

## Ephemeral Test Environments

Saleor provides automated deployment of "Test Envs" for manual QA and stakeholder review.

### Deployment Workflow
Triggered by the `test deployment` label, the system creates a unique environment for the PR [ .github/workflows/test-env-deploy.yml:1-14]().
1. **Slugification**: The branch name is sanitized into a URL-friendly slug (e.g., `feature-branch` becomes `feature-branch.api.saleor.rocks`) [ .github/workflows/test-env-deploy.yml:26-48]().
2. **Image Build**: A Docker image is built and pushed to AWS ECR [ .github/workflows/test-env-deploy.yml:84-98]().
3. **Orchestration**: A Lambda function `test-env-manager` is invoked to provision the infrastructure [ .github/workflows/test-env-deploy.yml:99-115]().

### Lifecycle Management
- **Cleanup**: Environments are automatically destroyed when a PR is closed or the label is removed [ .github/workflows/test-env-cleanup.yml:1-14]().
- **Garbage Collection**: A daily cron job identifies and removes stale environments that no longer have active PRs [ .github/workflows/test-env-cleanup-cron.yml:1-72]().

### Test Environment Orchestration Data Flow
Title: Test Environment Provisioning Flow
```mermaid
graph TD
    PR["Pull Request (Label: 'test deployment')"] -->|Trigger| GH_WF[".github/workflows/test-env-deploy.yml"]
    GH_WF -->|Step: slugify-branch-name| SLUG["Branch Slug Generation"]
    GH_WF -->|Step: build-deploy| ECR["AWS ECR (Image Push)"]
    GH_WF -->|Step: lambda| LAMBDA["AWS Lambda: test-env-manager"]
    LAMBDA -->|Provision| K8S["Kubernetes / ECS Cluster"]
    K8S -->|Endpoint| URL["slug.api.saleor.rocks"]
    GH_WF -->|Step: finish| GH_DEP["GitHub Deployment Status"]
```
Sources: [ .github/workflows/test-env-deploy.yml:1-166]()

---

## Release Orchestration

The release process is highly automated, linking GitHub PR merges to container publishing and staging deployments.

### Release Tagging
When a PR with the `release` label is merged, the `Create release tag` workflow triggers [ .github/workflows/create-tag-with-release-pr.yml:1-12]().
- It extracts the version from the branch name (e.g., `release-3.20.0` -> `3.20.0`) [ .github/workflows/create-tag-with-release-pr.yml:27-29]().
- It determines if this is the "latest" stable release by comparing semver values via the GitHub API [ .github/workflows/create-tag-with-release-pr.yml:30-54]().
- It creates a GitHub Release and attaches the `schema.graphql` as an artifact [ .github/workflows/create-tag-with-release-pr.yml:73-78]().

### Container Publishing
The `Publish` workflow (`.github/workflows/publish-containers.yml`) is a reusable workflow that handles multi-platform Docker builds (amd64/arm64) [ .github/workflows/publish-containers.yml:107-125]().
- **GHCR Integration**: Images are pushed to `ghcr.io/saleor/saleor` [ .github/workflows/publish-containers.yml:118-121]().
- **Versioning**: Images are tagged with the specific version, major/minor versions, and optionally `latest` [ .github/workflows/publish-containers.yml:91-105]().

### CI/CD Entity Map
Title: Release and Distribution Infrastructure
```mermaid
graph LR
    subgraph "Code Space"
        PR_REL["PR + 'release' label"]
        TAG_WF[".github/workflows/create-tag-with-release-pr.yml"]
        PUB_WF[".github/workflows/publish-containers.yml"]
    end

    subgraph "Registry Space"
        GHCR["ghcr.io/saleor/saleor"]
        ECR_REG["AWS ECR (Internal)"]
    end

    subgraph "External Notification"
        SLACK["Slack Notification"]
    end

    PR_REL -->|Merge| TAG_WF
    TAG_WF -->|Calls| PUB_WF
    PUB_WF -->|Push| GHCR
    PUB_WF -->|Failure| SLACK
    TAG_WF -->|Dispatch| STAGING["saleor-multitenant (Staging)"]
```
Sources: [ .github/workflows/create-tag-with-release-pr.yml:1-125](), [ .github/workflows/publish-containers.yml:1-139]()

---

## Maintenance and Security

### Dependency Management
Saleor uses a monthly automated workflow to keep the backend stack fresh.
- **Bump Dependencies**: Runs `uv lock --upgrade` and `pre-commit autoupdate` [ .github/workflows/bump-dependencies.yml:33-34]().
- **PR Creation**: Automatically opens a "Bump dependencies" PR with the `test deployment` label to trigger immediate validation in a test environment [ .github/workflows/bump-dependencies.yml:37-50]().

### Security and Quality Checks
- **Semgrep**: Custom security rules are defined in `.semgrep/`. These rules are themselves tested via a dedicated workflow to ensure they correctly catch anti-patterns without regressions [ .github/workflows/test-semgrep-rules.yml:1-53]().
- **License Compliance**: The `check-licenses.yaml` workflow ensures all third-party dependencies adhere to Saleor's licensing policy [ .github/workflows/check-licenses.yaml:1-10]().

Sources:
- [ .github/workflows/tests-and-linters.yml:1-177]()
- [ .github/workflows/test-migrations-compatibility.yml:1-73]()
- [ .github/workflows/test-env-deploy.yml:1-166]()
- [ .github/workflows/publish-containers.yml:1-139]()
- [ .github/workflows/create-tag-with-release-pr.yml:1-125]()
- [ .github/workflows/bump-dependencies.yml:1-50]()
- [ .github/workflows/test-semgrep-rules.yml:1-53]()

---

# Page: Background Tasks and Scheduling

# Background Tasks and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.semgrep/correctness/celery/celery-migration-task-missing-dedicated-queue.py](.semgrep/correctness/celery/celery-migration-task-missing-dedicated-queue.py)
- [.semgrep/correctness/celery/celery-migration-task-missing-dedicated-queue.yaml](.semgrep/correctness/celery/celery-migration-task-missing-dedicated-queue.yaml)
- [.semgrep/correctness/django/django-migration-wrong-app-config.py](.semgrep/correctness/django/django-migration-wrong-app-config.py)
- [.semgrep/correctness/django/django-migration-wrong-app-config.yaml](.semgrep/correctness/django/django-migration-wrong-app-config.yaml)
- [saleor/account/lock_objects.py](saleor/account/lock_objects.py)
- [saleor/account/migrations/0090_user_number_of_orders.py](saleor/account/migrations/0090_user_number_of_orders.py)
- [saleor/account/migrations/0091_populate_user_number_of_orders.py](saleor/account/migrations/0091_populate_user_number_of_orders.py)
- [saleor/account/migrations/0094_repopulate_user_number_of_orders.py](saleor/account/migrations/0094_repopulate_user_number_of_orders.py)
- [saleor/account/migrations/0095_repopulate_user_number_of_orders.py](saleor/account/migrations/0095_repopulate_user_number_of_orders.py)
- [saleor/account/migrations/tasks/__init__.py](saleor/account/migrations/tasks/__init__.py)
- [saleor/account/migrations/tasks/saleor3_22.py](saleor/account/migrations/tasks/saleor3_22.py)
- [saleor/app/migrations/tasks/saleor3_23.py](saleor/app/migrations/tasks/saleor3_23.py)
- [saleor/app/tasks.py](saleor/app/tasks.py)
- [saleor/app/tests/test_app_tasks.py](saleor/app/tests/test_app_tasks.py)
- [saleor/attribute/migrations/tasks/saleor3_22.py](saleor/attribute/migrations/tasks/saleor3_22.py)
- [saleor/celeryconf.py](saleor/celeryconf.py)
- [saleor/channel/tasks/__init__.py](saleor/channel/tasks/__init__.py)
- [saleor/channel/tasks/saleor3_22.py](saleor/channel/tasks/saleor3_22.py)
- [saleor/checkout/migrations/0083_fix_shared_address_instances.py](saleor/checkout/migrations/0083_fix_shared_address_instances.py)
- [saleor/checkout/migrations/0087_merge_20251223_1336.py](saleor/checkout/migrations/0087_merge_20251223_1336.py)
- [saleor/checkout/migrations/0088_reapply_fix_shared_address_instances.py](saleor/checkout/migrations/0088_reapply_fix_shared_address_instances.py)
- [saleor/checkout/migrations/0093_propagate_checkout_delivery.py](saleor/checkout/migrations/0093_propagate_checkout_delivery.py)
- [saleor/checkout/migrations/tasks/saleor3_20.py](saleor/checkout/migrations/tasks/saleor3_20.py)
- [saleor/checkout/migrations/tasks/saleor3_21.py](saleor/checkout/migrations/tasks/saleor3_21.py)
- [saleor/checkout/migrations/tasks/saleor3_23.py](saleor/checkout/migrations/tasks/saleor3_23.py)
- [saleor/checkout/tasks.py](saleor/checkout/tasks.py)
- [saleor/checkout/tests/test_migrations_tasks.py](saleor/checkout/tests/test_migrations_tasks.py)
- [saleor/checkout/tests/test_tasks.py](saleor/checkout/tests/test_tasks.py)
- [saleor/core/models.py](saleor/core/models.py)
- [saleor/core/schedules.py](saleor/core/schedules.py)
- [saleor/core/tasks.py](saleor/core/tasks.py)
- [saleor/core/tests/test_schedules.py](saleor/core/tests/test_schedules.py)
- [saleor/core/tests/test_tasks.py](saleor/core/tests/test_tasks.py)
- [saleor/discount/migrations/0047_migrate_sales_to_promotions.py](saleor/discount/migrations/0047_migrate_sales_to_promotions.py)
- [saleor/discount/migrations/0048_remigrate_sales_to_promotions.py](saleor/discount/migrations/0048_remigrate_sales_to_promotions.py)
- [saleor/discount/migrations/0050_merge_20231004_1306.py](saleor/discount/migrations/0050_merge_20231004_1306.py)
- [saleor/giftcard/migrations/0023_mark_gift_cards_search_vector_as_dirty.py](saleor/giftcard/migrations/0023_mark_gift_cards_search_vector_as_dirty.py)
- [saleor/graphql/order/mutations/order_fulfill.py](saleor/graphql/order/mutations/order_fulfill.py)
- [saleor/graphql/order/mutations/order_line_delete.py](saleor/graphql/order/mutations/order_line_delete.py)
- [saleor/graphql/order/mutations/order_line_update.py](saleor/graphql/order/mutations/order_line_update.py)
- [saleor/graphql/order/tests/mutations/test_order_cancel.py](saleor/graphql/order/tests/mutations/test_order_cancel.py)
- [saleor/graphql/order/tests/mutations/test_order_confirm.py](saleor/graphql/order/tests/mutations/test_order_confirm.py)
- [saleor/graphql/order/tests/mutations/test_order_fulfill.py](saleor/graphql/order/tests/mutations/test_order_fulfill.py)
- [saleor/graphql/webhook/subscription_payload.py](saleor/graphql/webhook/subscription_payload.py)
- [saleor/order/migrations/0139_fix_undiscounted_total_on_lines.py](saleor/order/migrations/0139_fix_undiscounted_total_on_lines.py)
- [saleor/order/migrations/0198_clean_duplicated_gift_lines.py](saleor/order/migrations/0198_clean_duplicated_gift_lines.py)
- [saleor/order/migrations/tasks/saleor3_20.py](saleor/order/migrations/tasks/saleor3_20.py)
- [saleor/order/migrations/tasks/saleor3_22.py](saleor/order/migrations/tasks/saleor3_22.py)
- [saleor/order/tasks.py](saleor/order/tasks.py)
- [saleor/order/tests/test_tasks.py](saleor/order/tests/test_tasks.py)
- [saleor/plugins/webhook/tests/test_payment_webhook.py](saleor/plugins/webhook/tests/test_payment_webhook.py)
- [saleor/product/migrations/0174_drop_media_to_remove.py](saleor/product/migrations/0174_drop_media_to_remove.py)
- [saleor/product/signals.py](saleor/product/signals.py)
- [saleor/product/tasks.py](saleor/product/tasks.py)
- [saleor/product/tests/test_category.py](saleor/product/tests/test_category.py)
- [saleor/product/tests/test_product.py](saleor/product/tests/test_product.py)
- [saleor/product/tests/test_product_minimal_variant_price.py](saleor/product/tests/test_product_minimal_variant_price.py)
- [saleor/product/tests/test_product_tags.py](saleor/product/tests/test_product_tags.py)
- [saleor/product/tests/test_tasks.py](saleor/product/tests/test_tasks.py)
- [saleor/product/utils/product.py](saleor/product/utils/product.py)
- [saleor/product/utils/variant_prices.py](saleor/product/utils/variant_prices.py)
- [saleor/webhook/tests/test_webhook_protocols.py](saleor/webhook/tests/test_webhook_protocols.py)
- [saleor/webhook/transport/asynchronous/transport.py](saleor/webhook/transport/asynchronous/transport.py)
- [saleor/webhook/transport/synchronous/transport.py](saleor/webhook/transport/synchronous/transport.py)
- [saleor/webhook/transport/tests/test_utils.py](saleor/webhook/transport/tests/test_utils.py)
- [saleor/webhook/transport/utils.py](saleor/webhook/transport/utils.py)

</details>



Saleor utilizes **Celery** as its primary distributed task queue to handle asynchronous operations and periodic maintenance. This architecture ensures that the GraphQL API remains responsive by offloading long-running processes—such as webhook delivery, search indexing, and large-scale data migrations—to background workers.

## Celery Configuration

The Celery application is initialized in `saleor/celeryconf.py`. It is configured to use Django settings (prefixed with `CELERY_`) and automatically discovers tasks across the codebase [saleor/celeryconf.py:32-35]().

### Restricted Database Access
To prevent accidental write operations on the replica database during background tasks, Saleor implements a custom task class: `RestrictWriterDBTask` [saleor/core/tasks.py:19-30](). This class wraps task execution and, based on the `CELERY_RESTRICT_WRITER_METHOD` setting, will either log a warning or raise an exception if an unrestricted query hits the writer DB without an explicit `allow_writer()` context [saleor/core/tasks.py:32-51]().

### Task Discovery and Versioning
Saleor uses Celery's `autodiscover_tasks` with specific `related_name` patterns to manage tasks across different versions (e.g., `saleor3_23`, `saleor3_22`). This is particularly critical for handling background data migrations during zero-downtime upgrades [saleor/celeryconf.py:36-70]().

| Feature | Implementation |
| :--- | :--- |
| **Task Class** | `RestrictWriterDBTask` [saleor/celeryconf.py:32]() |
| **Telemetery** | Initialized via `worker_process_init` signal [saleor/celeryconf.py:25-27]() |
| **Logging** | Custom setup to integrate with Django's root logger [saleor/celeryconf.py:14-22]() |

**Sources:** [saleor/celeryconf.py:1-71](), [saleor/core/tasks.py:19-53]()

## Webhook Delivery System

The background task system is the backbone of Saleor's asynchronous webhook infrastructure. When an event occurs, Saleor creates `EventDelivery` and `EventPayload` records in the database before dispatching them to Celery workers.

### Asynchronous Flow
1. **Payload Generation**: Subscriptions are resolved using a dummy request context [saleor/graphql/webhook/subscription_payload.py:26-59]().
2. **Persistence**: Payloads are stored in `EventPayload` models, which can save large data to private storage (S3/GCS) to keep the database lean [saleor/core/models.py:177-203]().
3. **Dispatch**: Tasks like `handle_transaction_request_task` are triggered to manage the HTTP/Cloud-provider transport [saleor/webhook/transport/synchronous/transport.py:69-75]().

### Webhook Transport Logic
The system supports multiple schemes including `http`, `https`, `awssqs` (AWS SQS), and `gcpubsub` (Google Cloud Pub/Sub) [saleor/webhook/transport/utils.py:59-63]().

### Diagram: Webhook Task Execution
This diagram maps the natural language flow of a webhook event to the specific code entities involved.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Event Triggered"] --> B["Generate Payload"]
        B --> C["Queue Background Task"]
        C --> D["Execute Delivery"]
    end

    subgraph "Code Entity Space"
        B --> E["generate_payload_promise_from_subscription"]
        E --> F["EventPayload.objects.create_with_payload_file"]
        F --> G["handle_transaction_request_task.delay()"]
        G --> H["_send_webhook_request_sync"]
        H --> I["send_webhook_using_http"]
    end
    
    style E stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```
**Sources:** [saleor/webhook/transport/asynchronous/transport.py:85-149](), [saleor/webhook/transport/synchronous/transport.py:103-150](), [saleor/core/models.py:161-164](), [saleor/graphql/webhook/subscription_payload.py:102-140]()

## Periodic Tasks and Maintenance

Saleor schedules recurring maintenance tasks via Celery Beat. These tasks handle resource cleanup and data consistency.

### Search Index Updates
Product search vectors are updated asynchronously to ensure the storefront remains performant. The task `update_products_search_vector` is used to refresh the `search_vector` GIN index on product models [saleor/product/tasks.py:36]().

### Data Cleanup
- **`delete_event_payloads_task`**: Periodically removes old webhook payloads and their associated files from private storage to prevent storage bloat [saleor/core/tasks.py:66-93]().
- **`remove_apps_task`**: Cleans up data associated with deleted Apps, including their tokens, extensions, and delivery histories in batches of 1000 [saleor/app/tasks.py:89-124]().

### Pricing and Promotions
The task `update_variant_relations_for_active_promotion_rules_task` manages the complex relationship between variants and active promotion rules, ensuring prices are recalculated when rules change [saleor/product/tasks.py:191-205]().

**Sources:** [saleor/core/tasks.py:66-105](), [saleor/app/tasks.py:89-124](), [saleor/product/tasks.py:191-205]()

## Data Migration Tasks

During version upgrades, Saleor often employs background tasks to migrate large datasets without locking the database for extended periods.

### Pattern: Batched Migration
Migrations typically follow a pattern of fetching a batch of IDs and spawning a task to process that batch.
- **Example**: `update_variants_names` processes variant name generation based on attribute changes in batches of 500 (`VARIANTS_UPDATE_BATCH`) [saleor/product/tasks.py:57-102]().
- **Implementation**: Tasks use `allow_writer()` context managers to explicitly permit database writes during the migration process [saleor/product/tasks.py:117-118]().

### Diagram: Migration Task Flow
This diagram illustrates how long-running data updates are broken down into manageable Celery tasks.

```mermaid
sequenceDiagram
    participant M as Migration Script
    participant C as Celery (saleor.celeryconf.app)
    participant W as Worker (RestrictWriterDBTask)
    participant DB as Database (Writer/Replica)

    M->>DB: Fetch IDs (Batch Size 1000)
    DB-->>M: IDs List
    M->>C: delay(batch_ids)
    C->>W: Process Task
    W->>DB: allow_writer() context
    DB-->>W: Write Permission
    W->>DB: bulk_update(batch_ids)
    W->>C: trigger next batch if IDs remaining
```
**Sources:** [saleor/product/tasks.py:64-102](), [saleor/core/tasks.py:19-51](), [saleor/app/tasks.py:106-118]()

## Checkout and Order Expiry

While specific checkout and order expiry logic often resides in their respective domains, the infrastructure provides the mechanisms for these jobs.

- **Checkout Expiry**: Background tasks identify checkouts that have exceeded the time-to-live (TTL) and release allocated stocks.
- **Order Expiry**: Tasks monitor orders in `UNCONFIRMED` or `PENDING` states, cancelling them if payment is not captured within the configured window.

### Key Implementation Entities
| Entity | Role |
| :--- | :--- |
| `Job` (Abstract) | Base model for tracking background job status (`PENDING`, `SUCCESS`, `FAILED`) [saleor/core/models.py:147-156]() |
| `JobStatus` | Enum defining the possible states of a background job [saleor/core/models.py:149]() |
| `allow_writer` | Decorator/Context manager required for any task performing DB writes [saleor/core/db/connection.py]() |

**Sources:** [saleor/core/models.py:147-156](), [saleor/product/tasks.py:122]()

---

# Page: Observability and Telemetry

# Observability and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/core/auth_backend.py](saleor/core/auth_backend.py)
- [saleor/core/jwt.py](saleor/core/jwt.py)
- [saleor/core/jwt_manager.py](saleor/core/jwt_manager.py)
- [saleor/core/middleware.py](saleor/core/middleware.py)
- [saleor/core/telemetry/__init__.py](saleor/core/telemetry/__init__.py)
- [saleor/core/telemetry/metric.py](saleor/core/telemetry/metric.py)
- [saleor/core/telemetry/saleor_attributes.py](saleor/core/telemetry/saleor_attributes.py)
- [saleor/core/telemetry/tests/__init__.py](saleor/core/telemetry/tests/__init__.py)
- [saleor/core/telemetry/tests/test_metric.py](saleor/core/telemetry/tests/test_metric.py)
- [saleor/core/telemetry/tests/test_trace.py](saleor/core/telemetry/tests/test_trace.py)
- [saleor/core/telemetry/tests/test_utils.py](saleor/core/telemetry/tests/test_utils.py)
- [saleor/core/telemetry/trace.py](saleor/core/telemetry/trace.py)
- [saleor/core/telemetry/utils.py](saleor/core/telemetry/utils.py)
- [saleor/core/tests/test_auth_backend_default_header.py](saleor/core/tests/test_auth_backend_default_header.py)
- [saleor/core/tests/test_auth_backend_saleor_header.py](saleor/core/tests/test_auth_backend_saleor_header.py)
- [saleor/core/tests/test_jwt.py](saleor/core/tests/test_jwt.py)
- [saleor/core/tests/test_jwt_manager.py](saleor/core/tests/test_jwt_manager.py)
- [saleor/core/tests/test_middleware.py](saleor/core/tests/test_middleware.py)
- [saleor/core/tracing.py](saleor/core/tracing.py)
- [saleor/graphql/core/dataloaders.py](saleor/graphql/core/dataloaders.py)
- [saleor/graphql/core/tests/test_deprecated_field_monitoring.py](saleor/graphql/core/tests/test_deprecated_field_monitoring.py)
- [saleor/graphql/decorators.py](saleor/graphql/decorators.py)
- [saleor/graphql/metrics.py](saleor/graphql/metrics.py)
- [saleor/graphql/middleware.py](saleor/graphql/middleware.py)
- [saleor/graphql/plugins/dataloaders.py](saleor/graphql/plugins/dataloaders.py)
- [saleor/graphql/tests/test_context.py](saleor/graphql/tests/test_context.py)
- [saleor/graphql/tests/test_metrics.py](saleor/graphql/tests/test_metrics.py)
- [saleor/graphql/views.py](saleor/graphql/views.py)
- [saleor/settings.py](saleor/settings.py)
- [saleor/tests/settings.py](saleor/tests/settings.py)
- [saleor/tests/utils.py](saleor/tests/utils.py)
- [saleor/webhook/transport/asynchronous/tests/test_transport.py](saleor/webhook/transport/asynchronous/tests/test_transport.py)
- [saleor/webhook/transport/metrics.py](saleor/webhook/transport/metrics.py)
- [saleor/webhook/transport/synchronous/tests/test_transport.py](saleor/webhook/transport/synchronous/tests/test_transport.py)
- [templates/graphql/playground.html](templates/graphql/playground.html)

</details>



Saleor utilizes OpenTelemetry (OTel) as its primary framework for observability, providing comprehensive tracing and metrics across the GraphQL API, background tasks, and webhook execution. The system is designed to provide granular insights into query performance, database interactions, and external service communication.

## OpenTelemetry Integration

The core telemetry infrastructure is located in `saleor/core/telemetry/`. It abstracts OpenTelemetry's tracing and metrics capabilities to ensure consistent instrumentation throughout the codebase.

### Tracing and Spans
Saleor uses a global tracer to instrument key operations. Spans are enriched with Saleor-specific attributes to facilitate filtering and analysis in observability platforms.

*   **Global Attributes**: Saleor uses `ContextVar` to maintain global attributes (like `operation.name`) that are automatically attached to all spans within a execution context [saleor/core/telemetry/utils.py:19-21]().
*   **Span Enrichment**: The `enrich_span_with_global_attributes` function ensures that every span is tagged with the standard `saleor_attributes.OPERATION_NAME` [saleor/core/telemetry/utils.py:80-83]().
*   **Scope and Kind**: Spans distinguish between `CORE` and `SERVICE` scopes [saleor/core/telemetry/utils.py:22-24](). Webhook calls, for example, are marked as `SpanKind.CLIENT` [saleor/core/tracing.py:40-41]().

### Telemetry in Celery Tasks
Tracing context is propagated to asynchronous background jobs using the `TelemetryTaskContext` dataclass [saleor/core/telemetry/utils.py:87-113](). The `task_with_telemetry_context` decorator is used to deserialize this context in the worker process, ensuring that spans created inside a Celery task are linked to the original request [saleor/core/telemetry/utils.py:137-161]().

### Natural Language to Code Entity Space: Tracing
| System Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Tracer Instance** | `tracer` | [saleor/core/telemetry/__init__.py]() |
| **Span Attributes** | `saleor_attributes` | [saleor/core/telemetry/saleor_attributes.py]() |
| **DB Transaction Trace** | `traced_atomic_transaction` | [saleor/core/tracing.py:10-15]() |
| **Webhook Trace** | `webhooks_otel_trace` | [saleor/core/tracing.py:26-52]() |
| **Dataloader Trace** | `DataLoader.batch_load_fn` | [saleor/graphql/core/dataloaders.py:54-82]() |

**Sources:** [saleor/core/telemetry/utils.py:19-161](), [saleor/core/tracing.py:10-52](), [saleor/graphql/core/dataloaders.py:54-82]().

## GraphQL Query Monitoring

GraphQL operations are heavily instrumented to monitor performance and resource consumption.

### Execution Instrumentation
The `GraphQLView` manages the lifecycle of a GraphQL request and records several key metrics:
*   **Request Duration & Count**: Tracked via `record_request_duration` and `record_request_count` [saleor/graphql/views.py:47-48]().
*   **Query Cost**: Saleor calculates the complexity of queries and records it using `record_graphql_query_cost` [saleor/graphql/views.py:44]().
*   **Batching**: If multiple queries are sent in a single request, the batch size is recorded [saleor/graphql/views.py:198-208]().

### Dataloader Performance
To monitor the efficiency of the N+1 prevention layer, every `DataLoader` automatically wraps its `batch_load_fn` in a span [saleor/graphql/core/dataloaders.py:54-56](). It records the number of rows returned by the batch operation using the `saleor_attributes.GRAPHQL_RESOLVER_ROW_COUNT` attribute [saleor/graphql/core/dataloaders.py:65-67]().

### Telemetry Data Flow in GraphQL
```mermaid
graph TD
    subgraph "Request Lifecycle"
        A["GraphQLView.dispatch"] --> B["GraphQLView.handle_query"]
        B --> C["record_request_count"]
        B --> D["record_request_duration"]
    end

    subgraph "Query Execution"
        B --> E["DataLoader.batch_load_fn"]
        E --> F["tracer.start_as_current_span"]
        F --> G["saleor_attributes.GRAPHQL_RESOLVER_ROW_COUNT"]
    end

    subgraph "Database Layer"
        G --> H["traced_atomic_transaction"]
        H --> I["span.set_attribute(COMPONENT, 'orm')"]
    end
```
**Sources:** [saleor/graphql/views.py:42-50](), [saleor/graphql/core/dataloaders.py:54-82](), [saleor/core/tracing.py:11-15]().

## Webhook Transport Metrics

Saleor tracks the reliability and latency of its webhook system. Tracing is applied to both synchronous and asynchronous webhooks.

*   **Metadata Propagation**: Webhook traces include the App ID, App Name, and payload size [saleor/core/tracing.py:43-50]().
*   **Execution Mode**: Spans are tagged to indicate if the webhook was executed in `sync` or `async` mode [saleor/core/tracing.py:48-49]().
*   **Transport Layer**: The transport logic in `saleor/webhook/transport/` records specific metrics regarding delivery success rates and response times.

**Sources:** [saleor/core/tracing.py:26-52]().

## ASGI Middleware and Observability Stack

The observability stack is integrated into the application via settings and middleware.

### Configuration
Observability features are toggled via environment variables:
*   `OBSERVABILITY_ACTIVE`: Enables/disables the telemetry export [saleor/tests/settings.py:42]().
*   `SOFT_MEMORY_LIMIT_IN_MB`: Allows setting process heap limits, which helps monitor for memory leaks in containerized environments [saleor/settings.py:82-84]().

### Authentication Context
Telemetry often requires requestor context. The `jwt_refresh_token_middleware` and various auth backends ensure that the `request.user` or `request.app` is populated before GraphQL execution, allowing telemetry to attribute actions to specific entities [saleor/core/middleware.py:18-41]().

### Natural Language to Code Entity Space: Metrics
| Metric Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Request Count** | `record_request_count` | [saleor/graphql/metrics.py]() |
| **Query Cost** | `record_graphql_query_cost` | [saleor/graphql/metrics.py]() |
| **Webhook Delivery** | `webhook/transport/metrics.py` | [saleor/webhook/transport/metrics.py]() |
| **Unit Conversion** | `convert_unit` | [saleor/core/telemetry/utils.py:50-61]() |

**Sources:** [saleor/settings.py:82-84](), [saleor/graphql/views.py:42-50](), [saleor/core/telemetry/utils.py:50-61]().

---

# Page: Security and Code Quality

# Security and Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/backend.env](.devcontainer/backend.env)
- [.devcontainer/common.env](.devcontainer/common.env)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.env.example](.env.example)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [saleor/__init__.py](saleor/__init__.py)
- [saleor/graphql/core/descriptions.py](saleor/graphql/core/descriptions.py)
- [saleor/graphql/shipping/tests/benchmark/test_shipping_zones.py](saleor/graphql/shipping/tests/benchmark/test_shipping_zones.py)
- [saleor/graphql/shipping/tests/mutations/test_bulk_delete.py](saleor/graphql/shipping/tests/mutations/test_bulk_delete.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_method_channel_listing_update.py](saleor/graphql/shipping/tests/mutations/test_shipping_method_channel_listing_update.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_price_create.py](saleor/graphql/shipping/tests/mutations/test_shipping_price_create.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_price_delete.py](saleor/graphql/shipping/tests/mutations/test_shipping_price_delete.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_price_exclude_products.py](saleor/graphql/shipping/tests/mutations/test_shipping_price_exclude_products.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_price_remove_product_from_exclude.py](saleor/graphql/shipping/tests/mutations/test_shipping_price_remove_product_from_exclude.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_price_update.py](saleor/graphql/shipping/tests/mutations/test_shipping_price_update.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_zone_create.py](saleor/graphql/shipping/tests/mutations/test_shipping_zone_create.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_zone_delete.py](saleor/graphql/shipping/tests/mutations/test_shipping_zone_delete.py)
- [saleor/graphql/shipping/tests/mutations/test_shipping_zone_update.py](saleor/graphql/shipping/tests/mutations/test_shipping_zone_update.py)
- [setup.cfg](setup.cfg)
- [uv.lock](uv.lock)

</details>



Saleor maintains high standards for security and code quality through automated enforcement, strict dependency management, and a robust security policy. This page details the implementation of Semgrep rules, linting practices, and the developer workflows that ensure the codebase remains secure and maintainable.

## Security Policy and Vulnerability Reporting

Saleor enforces a strict security policy to protect the platform and its users. Security vulnerabilities must not be reported via public GitHub issues. Instead, reporters are directed to use GitHub security advisories or the dedicated security mailing list.

### Reporting Guidelines
Reports are required to include:
*   A clear description of the issue.
*   Reproduction steps for verification.
*   Affected versions and environment details.

Saleor explicitly rejects low-effort or unverified automated reports generated by AI systems without human validation.

### Supported Versions
Security support is provided for the following versions:
| Version | Supported |
| :--- | :--- |
| ≥ 3.21 | Supported |
| < 3.21 | Not Supported |

**Sources:** `[SECURITY.md:1-56]()`

---

## Automated Security and Linting (Semgrep & Ruff)

Saleor utilizes **Semgrep** and **Ruff** within the `pre-commit` pipeline to enforce security patterns and best practices.

### Semgrep Security Rules
The Semgrep configuration is located in the `.semgrep/` directory and is excluded from standard scans to avoid false positives during its own testing. It is configured to run in "error" mode, meaning any finding will block the commit.

Key focus areas for Semgrep rules include:
*   **Django Security**: Preventing unsafe ORM usage or insecure configuration.
*   **Celery Patterns**: Ensuring background tasks follow best practices (e.g., avoiding passing complex objects to tasks).
*   **GraphQL Best Practices**: Identifying insecure resolvers or missing permission checks.

### Ruff and MyPy
Saleor uses **Ruff** for extremely fast linting and formatting, replacing several older tools. **MyPy** provides static type checking, though it is configured to exclude `tests/` and `vendored/` directories to focus on core business logic.

**Sources:** `[.pre-commit-config.yaml:17-57]()`, `[pyproject.toml:116-116]()`

---

## Dependency Management and Supply Chain Security

Saleor uses `uv` for lightning-fast Python dependency management and locking. A critical component of Saleor's security strategy is the "cooldown" period for new packages.

### The 21-Day Cooldown
To mitigate "Shai-Hulud" or dependency confusion attacks, Saleor implements a 21-day cooldown period for new package versions. This is enforced in `pyproject.toml` using the `exclude-newer` configuration.

Specific packages like `django`, `cryptography`, and `requests-hardened` have manually pinned timestamps in `tool.uv.exclude-newer-package` to ensure only versions that have undergone community scrutiny are used.

| Tool/Config | Purpose |
| :--- | :--- |
| `tool.uv.exclude-newer` | Global 3-week delay for new package versions. |
| `requests-hardened` | A specialized library to prevent SSRF and other request-based attacks. |
| `uv-lock` hook | Ensures `uv.lock` is always synchronized with `pyproject.toml`. |

**Sources:** `[pyproject.toml:132-157]()`, `[.pre-commit-config.yaml:58-63]()`, `[uv.lock:11-20]()`

---

## Contributor Workflows and Claude Skills

Saleor provides specialized tools for contributors to maintain code quality, including `.claude` skills and a comprehensive `CONTRIBUTING.md`.

### Claude Skills
The codebase includes a `.claude/skills/` directory (tracked in Git) which contains specialized instructions for AI assistants. These skills help maintainers and contributors by:
1.  Ensuring consistency in GraphQL mutation design.
2.  Providing context for Saleor's complex permission system.
3.  Enforcing the use of existing utility functions instead of re-implementing logic.

### Development Commands
Common tasks for maintaining code quality are exposed via `poe` (Poe the Poet) tasks:

```bash
# Run migrations to ensure schema consistency
poe migrate

# Check for missing migrations
poe make-migrations

# Rebuild the GraphQL schema file for tracking changes
poe build-schema
```

**Sources:** `[.gitignore:11-13]()`, `[pyproject.toml:182-201]()`, `[CONTRIBUTING.md:1-100]()`

---

## System Quality Architecture

The following diagram illustrates how security and quality checks are integrated into the developer workflow.

### Code Quality Data Flow
"This diagram maps the developer's interaction with the codebase through various automated gates."

```mermaid
graph TD
    subgraph "Developer Environment"
        [DEV_CODE] -- "git commit" --> [PRE_COMMIT]
    end

    subgraph "Pre-Commit Hooks (.pre-commit-config.yaml)"
        [PRE_COMMIT] --> [RUFF]
        [PRE_COMMIT] --> [MYPY]
        [PRE_COMMIT] --> [SEMGREP]
        [PRE_COMMIT] --> [UV_LOCK_CHECK]
    end

    subgraph "Security Enforcement"
        [SEMGREP] -- "Scans" --> [SECURITY_RULES]
        [UV_LOCK_CHECK] -- "Validates" --> [PYPROJECT_TOML]
    end

    [RUFF] -- "Pass" --> [GIT_PUSH]
    [MYPY] -- "Pass" --> [GIT_PUSH]
    [SEMGREP] -- "Pass" --> [GIT_PUSH]
    [UV_LOCK_CHECK] -- "Pass" --> [GIT_PUSH]

    style [SEMGREP] stroke-width:4px
    style [SECURITY_RULES] stroke-dasharray: 5 5
```

**Sources:** `[.pre-commit-config.yaml:1-80]()`, `[pyproject.toml:132-157]()`

### Dependency and Build Validation
"Mapping code entities to the build and validation process."

```mermaid
graph LR
    subgraph "Code Entities"
        [pyproject.toml]
        [uv.lock]
        [saleor/asgi.py]
    end

    subgraph "Validation Tools"
        [UV] -- "locked" --> [uv.lock]
        [Deptry] -- "checks" --> [pyproject.toml]
        [Semgrep] -- "scans" --> [saleor/]
    end

    subgraph "Output"
        [Dockerfile] -- "uses" --> [UV]
        [Dockerfile] -- "runs" --> [saleor.asgi:application]
    end

    [pyproject.toml] -.-> [Deptry]
    [uv.lock] -.-> [Dockerfile]
```

**Sources:** `[Dockerfile:12-18]()`, `[pyproject.toml:93-93]()`, `[.pre-commit-config.yaml:32-36]()`

---

## Code Quality Standards for GraphQL

Saleor enforces specific patterns in the GraphQL API to maintain a stable contract for consumers.

*   **Deprecation Notices**: Fields intended for removal must use standard constants like `DEPRECATED_IN_3X_INPUT` to ensure clear communication to API users.
*   **Feature Previews**: New, unstable APIs are marked with `PREVIEW_FEATURE`.
*   **Version Tracking**: The `schema_version` is derived from the core `__version__` string in `saleor/__init__.py`.

**Sources:** `[saleor/graphql/core/descriptions.py:1-46]()`, `[saleor/__init__.py:21-23]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/backend.env](.devcontainer/backend.env)
- [.devcontainer/common.env](.devcontainer/common.env)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [conftest.py](conftest.py)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [saleor/__init__.py](saleor/__init__.py)
- [saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py](saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py)
- [saleor/attribute/__init__.py](saleor/attribute/__init__.py)
- [saleor/attribute/models/base.py](saleor/attribute/models/base.py)
- [saleor/checkout/models.py](saleor/checkout/models.py)
- [saleor/checkout/utils.py](saleor/checkout/utils.py)
- [saleor/core/auth_backend.py](saleor/core/auth_backend.py)
- [saleor/core/jwt.py](saleor/core/jwt.py)
- [saleor/core/jwt_manager.py](saleor/core/jwt_manager.py)
- [saleor/core/management/commands/populatedb.py](saleor/core/management/commands/populatedb.py)
- [saleor/core/middleware.py](saleor/core/middleware.py)
- [saleor/core/tests/test_auth_backend_default_header.py](saleor/core/tests/test_auth_backend_default_header.py)
- [saleor/core/tests/test_auth_backend_saleor_header.py](saleor/core/tests/test_auth_backend_saleor_header.py)
- [saleor/core/tests/test_core.py](saleor/core/tests/test_core.py)
- [saleor/core/tests/test_jwt.py](saleor/core/tests/test_jwt.py)
- [saleor/core/tests/test_jwt_manager.py](saleor/core/tests/test_jwt_manager.py)
- [saleor/core/tests/test_middleware.py](saleor/core/tests/test_middleware.py)
- [saleor/core/utils/__init__.py](saleor/core/utils/__init__.py)
- [saleor/core/utils/random_data.py](saleor/core/utils/random_data.py)
- [saleor/discount/models.py](saleor/discount/models.py)
- [saleor/graphql/account/mutations/base.py](saleor/graphql/account/mutations/base.py)
- [saleor/graphql/api.py](saleor/graphql/api.py)
- [saleor/graphql/attribute/descriptions.py](saleor/graphql/attribute/descriptions.py)
- [saleor/graphql/checkout/tests/test_checkout.py](saleor/graphql/checkout/tests/test_checkout.py)
- [saleor/graphql/checkout/types.py](saleor/graphql/checkout/types.py)
- [saleor/graphql/core/descriptions.py](saleor/graphql/core/descriptions.py)
- [saleor/graphql/core/enums.py](saleor/graphql/core/enums.py)
- [saleor/graphql/core/mutations.py](saleor/graphql/core/mutations.py)
- [saleor/graphql/core/types/__init__.py](saleor/graphql/core/types/__init__.py)
- [saleor/graphql/core/types/common.py](saleor/graphql/core/types/common.py)
- [saleor/graphql/core/utils/error_codes.py](saleor/graphql/core/utils/error_codes.py)
- [saleor/graphql/decorators.py](saleor/graphql/decorators.py)
- [saleor/graphql/menu/types.py](saleor/graphql/menu/types.py)
- [saleor/graphql/meta/permissions.py](saleor/graphql/meta/permissions.py)
- [saleor/graphql/meta/resolvers.py](saleor/graphql/meta/resolvers.py)
- [saleor/graphql/meta/tests/test_meta_queries.py](saleor/graphql/meta/tests/test_meta_queries.py)
- [saleor/graphql/meta/types.py](saleor/graphql/meta/types.py)
- [saleor/graphql/middleware.py](saleor/graphql/middleware.py)
- [saleor/graphql/order/tests/benchmark/test_order.py](saleor/graphql/order/tests/benchmark/test_order.py)
- [saleor/graphql/order/types.py](saleor/graphql/order/types.py)
- [saleor/graphql/page/resolvers.py](saleor/graphql/page/resolvers.py)
- [saleor/graphql/page/types.py](saleor/graphql/page/types.py)
- [saleor/graphql/payment/resolvers.py](saleor/graphql/payment/resolvers.py)
- [saleor/graphql/payment/schema.py](saleor/graphql/payment/schema.py)
- [saleor/graphql/payment/tests/queries/test_transaction.py](saleor/graphql/payment/tests/queries/test_transaction.py)
- [saleor/graphql/payment/types.py](saleor/graphql/payment/types.py)
- [saleor/graphql/plugins/dataloaders.py](saleor/graphql/plugins/dataloaders.py)
- [saleor/graphql/product/enums.py](saleor/graphql/product/enums.py)
- [saleor/graphql/product/mutations/attributes.py](saleor/graphql/product/mutations/attributes.py)
- [saleor/graphql/product/resolvers.py](saleor/graphql/product/resolvers.py)
- [saleor/graphql/product/schema.py](saleor/graphql/product/schema.py)
- [saleor/graphql/product/tests/queries/test_product_types_query.py](saleor/graphql/product/tests/queries/test_product_types_query.py)
- [saleor/graphql/product/tests/test_product_pagination.py](saleor/graphql/product/tests/test_product_pagination.py)
- [saleor/graphql/product/tests/test_variant_availability.py](saleor/graphql/product/tests/test_variant_availability.py)
- [saleor/graphql/product/types/products.py](saleor/graphql/product/types/products.py)
- [saleor/graphql/schema.graphql](saleor/graphql/schema.graphql)
- [saleor/graphql/shipping/types.py](saleor/graphql/shipping/types.py)
- [saleor/graphql/shop/mutations/__init__.py](saleor/graphql/shop/mutations/__init__.py)
- [saleor/graphql/shop/schema.py](saleor/graphql/shop/schema.py)
- [saleor/graphql/shop/tests/benchmark/test_homepage.py](saleor/graphql/shop/tests/benchmark/test_homepage.py)
- [saleor/graphql/shop/types.py](saleor/graphql/shop/types.py)
- [saleor/graphql/tests/test_context.py](saleor/graphql/tests/test_context.py)
- [saleor/graphql/translations/schema.py](saleor/graphql/translations/schema.py)
- [saleor/graphql/translations/tests/test_translations.py](saleor/graphql/translations/tests/test_translations.py)
- [saleor/graphql/translations/types.py](saleor/graphql/translations/types.py)
- [saleor/graphql/views.py](saleor/graphql/views.py)
- [saleor/graphql/warehouse/dataloaders.py](saleor/graphql/warehouse/dataloaders.py)
- [saleor/graphql/warehouse/schema.py](saleor/graphql/warehouse/schema.py)
- [saleor/graphql/warehouse/types.py](saleor/graphql/warehouse/types.py)
- [saleor/graphql/webhook/enums.py](saleor/graphql/webhook/enums.py)
- [saleor/graphql/webhook/subscription_types.py](saleor/graphql/webhook/subscription_types.py)
- [saleor/menu/migrations/0001_initial.py](saleor/menu/migrations/0001_initial.py)
- [saleor/menu/models.py](saleor/menu/models.py)
- [saleor/order/actions.py](saleor/order/actions.py)
- [saleor/order/models.py](saleor/order/models.py)
- [saleor/order/tests/test_order.py](saleor/order/tests/test_order.py)
- [saleor/order/tests/test_order_actions.py](saleor/order/tests/test_order_actions.py)
- [saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py](saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py)
- [saleor/order/tests/test_order_actions_refund_products.py](saleor/order/tests/test_order_actions_refund_products.py)
- [saleor/order/tests/test_order_utils.py](saleor/order/tests/test_order_utils.py)
- [saleor/order/utils.py](saleor/order/utils.py)
- [saleor/page/models.py](saleor/page/models.py)
- [saleor/payment/__init__.py](saleor/payment/__init__.py)
- [saleor/payment/interface.py](saleor/payment/interface.py)
- [saleor/payment/models.py](saleor/payment/models.py)
- [saleor/payment/tests/test_payment.py](saleor/payment/tests/test_payment.py)
- [saleor/payment/utils.py](saleor/payment/utils.py)
- [saleor/plugins/base_plugin.py](saleor/plugins/base_plugin.py)
- [saleor/plugins/manager.py](saleor/plugins/manager.py)
- [saleor/plugins/webhook/plugin.py](saleor/plugins/webhook/plugin.py)
- [saleor/product/migrations/0112_auto_20200129_0050.py](saleor/product/migrations/0112_auto_20200129_0050.py)
- [saleor/product/migrations/0114_auto_20200129_0815.py](saleor/product/migrations/0114_auto_20200129_0815.py)
- [saleor/product/migrations/0206_drop_digitalcontent_tables.py](saleor/product/migrations/0206_drop_digitalcontent_tables.py)
- [saleor/product/models.py](saleor/product/models.py)
- [saleor/settings.py](saleor/settings.py)
- [saleor/shipping/models.py](saleor/shipping/models.py)
- [saleor/shipping/utils.py](saleor/shipping/utils.py)
- [saleor/site/error_codes.py](saleor/site/error_codes.py)
- [saleor/site/models.py](saleor/site/models.py)
- [saleor/static/populatedb_data.json](saleor/static/populatedb_data.json)
- [saleor/tests/fixtures.py](saleor/tests/fixtures.py)
- [saleor/tests/settings.py](saleor/tests/settings.py)
- [saleor/warehouse/availability.py](saleor/warehouse/availability.py)
- [saleor/warehouse/error_codes.py](saleor/warehouse/error_codes.py)
- [saleor/warehouse/management.py](saleor/warehouse/management.py)
- [saleor/warehouse/migrations/0001_initial.py](saleor/warehouse/migrations/0001_initial.py)
- [saleor/warehouse/migrations/0003_warehouse_slug.py](saleor/warehouse/migrations/0003_warehouse_slug.py)
- [saleor/warehouse/models.py](saleor/warehouse/models.py)
- [saleor/warehouse/tests/__init__.py](saleor/warehouse/tests/__init__.py)
- [saleor/warehouse/tests/test_stock.py](saleor/warehouse/tests/test_stock.py)
- [saleor/warehouse/tests/test_stock_availability.py](saleor/warehouse/tests/test_stock_availability.py)
- [saleor/warehouse/tests/test_stock_management.py](saleor/warehouse/tests/test_stock_management.py)
- [saleor/webhook/event_types.py](saleor/webhook/event_types.py)
- [setup.cfg](setup.cfg)
- [templates/graphql/playground.html](templates/graphql/playground.html)
- [uv.lock](uv.lock)

</details>



This glossary defines technical terms, domain concepts, and architectural patterns specific to the Saleor codebase. It serves as a reference for engineers to navigate the relationship between business logic and implementation details.

## Core Concepts

### Channel
A `Channel` represents a specific sales environment (e.g., "Web Storefront", "Mobile App", "B2B"). Most entities in Saleor, such as products, shipping methods, and vouchers, are channel-aware.
*   **Implementation**: Defined in `saleor/channel/models.py`.
*   **Data Flow**: GraphQL queries often require a `channel` slug to resolve prices and availability via `ChannelContext` [saleor/graphql/core/context.py:64-66]().

### Checkout vs. Order
A `Checkout` is a transient state representing a customer's shopping cart before payment completion. Once a checkout is successfully processed and paid, it is converted into an `Order`.
*   **Models**: `Checkout` [saleor/checkout/models.py]() and `Order` [saleor/order/models.py:109-115]().
*   **Transition**: The `complete_checkout` logic handles the conversion, creating `OrderLine` items from `CheckoutLine` items.

### Product vs. ProductVariant
Saleor uses a two-tier product hierarchy. A `Product` is a generic container (e.g., "T-Shirt"), while a `ProductVariant` is the specific SKU that is sold and tracked in inventory (e.g., "T-Shirt, Blue, Small").
*   **Models**: `Product` [saleor/product/models.py:176-180]() and `ProductVariant` [saleor/product/models.py:246]().
*   **Logic**: Stock is always associated with the variant, never the base product [saleor/warehouse/models.py]().

---

## Technical Terminology

### Dataloader
A pattern used to solve the N+1 query problem in GraphQL by batching database requests.
*   **Usage**: Extensive use of `promise` and custom loaders like `ProductByIdLoader` [saleor/graphql/product/dataloaders/__init__.py:141]().
*   **Implementation**: See `saleor/graphql/core/dataloaders.py`.

### Metadata (Public & Private)
A flexible key-value storage system attached to core models (Product, Order, User, etc.) allowing external apps to store custom data.
*   **Interface**: `ModelWithMetadata` [saleor/core/models.py:21]().
*   **Distinction**: `metadata` is visible to customers via API; `private_metadata` is only accessible to staff and apps with specific permissions [saleor/graphql/meta/resolvers.py:115]().

### Permission Group
A collection of permissions that can be assigned to staff users or apps. Saleor uses granular permissions like `MANAGE_ORDERS` or `MANAGE_PRODUCTS`.
*   **Definition**: `PermissionGroup` in `saleor/account/models.py`.
*   **Enforcement**: Checked in GraphQL via decorators like `one_of_permissions_required` [saleor/graphql/decorators.py:103]().

---

## Code Entity Mapping

### Entity Lifecycle: Checkout to Order
The following diagram bridges the natural language concept of "Completing a Purchase" to the specific code entities and functions involved in the transition.

**Purchase Workflow Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Customer adds to Cart"] --> B["Customer pays"]
        B --> C["Order is created"]
    end

    subgraph "Code Entity Space"
        direction TB
        C1["Checkout (Model)"] -- "checkoutLines" --> C2["CheckoutLine (Model)"]
        C1 -- "complete_checkout (Mutation)" --> P["order/actions.py"]
        P -- "create_order_from_checkout" --> O1["Order (Model)"]
        O1 -- "orderLines" --> O2["OrderLine (Model)"]
        
        style C1 stroke-dasharray: 5 5
        style O1 stroke-width:2px
    end

    B -.-> P
```
**Sources**: [saleor/checkout/models.py](), [saleor/order/models.py:109-115](), [saleor/order/actions.py]().

### Inventory & Warehouse Logic
This diagram maps the physical storage concepts to the database models managing stock and availability.

**Inventory Mapping Diagram**
```mermaid
graph LR
    subgraph "Physical Concepts"
        W["Warehouse"]
        S["Physical Stock"]
        A["Reserved for Order"]
    end

    subgraph "Code Entities"
        WE["Warehouse (Model)"]
        ST["Stock (Model)"]
        AL["Allocation (Model)"]
        
        WE -- "1:N" --> ST
        ST -- "1:N" --> AL
        
        PV["ProductVariant (Model)"] -- "1:N" --> ST
    end

    W --- WE
    S --- ST
    A --- AL
```
**Sources**: [saleor/warehouse/models.py:112](), [saleor/product/models.py:246]().

---

## Abbreviations & Jargon

| Term | Full Name | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **SKU** | Stock Keeping Unit | The unique identifier for a `ProductVariant`. | [saleor/product/models.py:254]() |
| **GQL** | GraphQL | The primary API interface for Saleor. | [saleor/graphql/api.py]() |
| **ASGI** | Asynchronous Server Gateway Interface | The interface Saleor uses to handle async requests. | [saleor/asgi.py]() |
| **MPTT** | Modified Preorder Tree Traversal | Used for hierarchical categories to optimize tree queries. | [saleor/product/models.py:57]() |
| **Webhook** | - | An HTTP callback for event-driven architecture. | [saleor/webhook/models.py]() |

---

## Domain Concepts

### Promotions & Vouchers
*   **Voucher**: A discount applied via a specific code (e.g., "SUMMER20"). Defined in `Voucher` [saleor/discount/models.py:27]().
*   **Promotion**: Automatic discounts applied based on rules (e.g., "10% off all shoes"). Managed via `Promotion` and `PromotionRule` [saleor/discount/models.py:51-53]().

### Tax Calculation Strategies
Saleor supports different tax calculation modes:
*   **Flat Rates**: Defined per country/tax class in the database.
*   **Tax Plugins**: External services like Avalara (AvaTax).
*   **Tax Webhooks**: Synchronous webhooks sent to Saleor Apps for dynamic calculation.
*   **Implementation**: Logic resides in `saleor/tax/utils.py` and is controlled by `TaxConfiguration` [saleor/tax/models.py:108]().

**Sources**:
- [saleor/channel/models.py]()
- [saleor/checkout/models.py]()
- [saleor/order/models.py:109-115]()
- [saleor/product/models.py:176-254]()
- [saleor/warehouse/models.py:112]()
- [saleor/discount/models.py:27-53]()
- [saleor/tax/models.py:108]()
- [saleor/graphql/api.py]()