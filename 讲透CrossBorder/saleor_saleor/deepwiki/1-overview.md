<!-- source: DeepWiki mcp.deepwiki.com · repo saleor/saleor · page 1 Overview · fetched 2026-11-17 -->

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

