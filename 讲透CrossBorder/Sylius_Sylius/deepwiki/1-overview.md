<!-- source: DeepWiki mcp.deepwiki.com · repo Sylius/Sylius · page 1 Overview · fetched 2026-11-17 -->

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

