<!-- source: DeepWiki mcp.deepwiki.com · repo aimeos/aimeos-laravel · page 1 Introduction to Aimeos Laravel · fetched 2026-11-17 -->

# Introduction to Aimeos Laravel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.coveralls.yml](.coveralls.yml)
- [README.md](README.md)
- [composer.json](composer.json)

</details>



Aimeos Laravel is a professional, full-featured e-commerce package that integrates seamlessly with Laravel applications. It provides a comprehensive solution for building online shops, marketplaces, and complex B2B e-commerce projects. This document provides an overview of the Aimeos Laravel package, its architecture, core features, and integration points with Laravel.

For detailed installation instructions, see [Installation and Setup](#2).

## What is Aimeos Laravel?

Aimeos Laravel is a Laravel package that turns your Laravel application into a full-featured e-commerce platform. It is designed with a modular architecture that follows modern software development principles, making it highly adaptable and extensible.

```mermaid
graph TD
    subgraph "Aimeos Laravel Package Overview"
        A["Laravel Application"] --> B["Shop Service Provider"]
        B --> C["Core Components"]
        B --> D["Controllers"]
        C --> E["Frontend Shop"]
        C --> F["Admin Interface"]
        C --> G["APIs"]
        D --> E
        D --> F
        D --> G
    end
```

Sources: [README.md:5-17](). [composer.json:1-8]().

## Core Features

Aimeos Laravel offers a comprehensive set of features required for modern e-commerce applications:

| Category | Features |
|----------|----------|
| **Scale & Performance** | - Handles from 1 to 1,000,000,000+ items<br>- Ultra-fast performance (down to 20ms)<br>- Multi-tenant architecture |
| **Product Types** | - Physical products<br>- Digital/virtual products<br>- Configurable products<br>- Bundles<br>- Vouchers<br>- Event tickets<br>- Subscriptions with recurring payments |
| **Sales Features** | - Block/tier pricing<br>- Discount system<br>- Voucher support<br>- Flexible basket rules<br>- 100+ payment gateways |
| **Interfaces** | - Feature-rich admin backend<br>- JSON REST API<br>- GraphQL API for administration<br>- Responsive frontend |
| **Internationalization** | - Support for 30+ languages<br>- AI-based text translation<br>- Full RTL support |
| **Architecture** | - Modular structure<br>- Highly configurable<br>- Extensible design<br>- SEO optimized |

Sources: [README.md:21-52]().

## System Architecture

The architecture of Aimeos Laravel follows a layered approach with clear separation of concerns, making it maintainable and extensible.

```mermaid
graph TD
    subgraph "Laravel Application"
        Laravel["Laravel Framework"]
    end
    
    subgraph "Aimeos Integration"
        ShopServiceProvider["ShopServiceProvider"]
        
        subgraph "Core Services"
            Context["Context System"]
            Config["Configuration"]
            Locale["Locale/i18n"]
            View["View System"]
        end
        
        subgraph "Controllers"
            FrontendCtrl["Frontend Controllers"]
            AdminCtrl["Admin Controllers"]
            APICtrl["API Controllers"]
        end
        
        subgraph "Interfaces"
            Frontend["Frontend Shop"]
            AdminJQAdm["Admin Interface"]
            JSONAPI["JSON REST API"]
            GraphQL["GraphQL API"]
        end
        
        subgraph "External Resources"
            DB[(Database)]
            FS[(File System)]
            Cache[(Cache)]
        end
    end
    
    Laravel <--> ShopServiceProvider
    ShopServiceProvider --> Core Services
    ShopServiceProvider --> Controllers
    
    Context --> Config
    Context --> Locale
    Context --> View
    Context --> External Resources
    
    Controllers --> Core Services
    Controllers --> Interfaces
```

Sources: [README.md:14-53](). [composer.json:16-31]().

### Key Components

1. **ShopServiceProvider**: The entry point for Aimeos integration with Laravel, registered in your Laravel application through the service provider mechanism.

2. **Context System**: The backbone of Aimeos that provides access to resources like database connections, file systems, cache, and other services. It's central to the operation of all components.

3. **Controllers**: Handle HTTP requests and use the Context system to access resources and services. Include:
   - Frontend Controllers (Catalog, Basket, Checkout, Account)
   - Admin Controllers (JQAdm, JSONAdm)
   - API Controllers (JSON REST API, GraphQL)

4. **View System**: Handles rendering templates and responses.

5. **Configuration System**: Manages application settings and customizations.

6. **Locale/i18n**: Handles internationalization and localization.

Sources: [composer.json:22-31]().

## Request Flow

Understanding how a request flows through the system helps in comprehending how Aimeos processes user interactions.

```mermaid
sequenceDiagram
    participant User
    participant Laravel as "Laravel Router"
    participant Controller as "Aimeos Controller"
    participant Context as "Context System"
    participant Manager as "Domain Manager"
    participant DB as "Database"
    participant View as "View System"
    
    User->>Laravel: HTTP Request
    Laravel->>Controller: Route to Controller Action
    Controller->>Context: Get Context
    Context->>Manager: Create Manager
    Controller->>Manager: Execute Operation
    Manager->>DB: Query/Update
    DB-->>Manager: Result
    Manager-->>Controller: Processed Data
    Controller->>View: Render Response
    View-->>Controller: HTML/JSON Output
    Controller-->>Laravel: Return Response
    Laravel-->>User: HTTP Response
```

Sources: [README.md:345-371]().

## System Requirements

Before installing Aimeos Laravel, ensure your environment meets these requirements:

| Requirement | Specification |
|-------------|---------------|
| **Environment** | Linux/Unix, WAMP/XAMP, or MacOS |
| **PHP** | >= 8.1 |
| **Database** | MySQL >= 5.7.8, MariaDB >= 10.2.2, PostgreSQL 9.6+, SQL Server 2019+ |
| **Web Server** | Apache, Nginx, or PHP's built-in server (for development) |
| **Laravel** | 9.x, 10.x, or 11.x (depending on Aimeos version) |

Sources: [README.md:142-148](). [composer.json:16-18](). [.circleci/config.yml:7-86]().

## Integration with Laravel

Aimeos integrates with Laravel through several mechanisms:

1. **Service Provider**: The `Aimeos\Shop\ShopServiceProvider` is registered in Laravel's service container.

2. **Routes**: Aimeos adds routes for shop frontend (`/shop`), admin backend (`/admin`), and APIs.

3. **Commands**: Artisan commands for setup, maintenance, and account management.

4. **Middlewares**: For handling authentication and other cross-cutting concerns.

5. **Views**: For rendering templates and responses.

Sources: [composer.json:53-58](). [README.md:208-236]().

## Available Components

Aimeos Laravel consists of several components that provide different functionalities:

```mermaid
classDiagram
    class ShopServiceProvider {
        +register()
        +boot()
    }
    
    class Context {
        +get()
        +getBackend()
    }
    
    class FrontendControllers {
        +CatalogController
        +BasketController
        +CheckoutController
        +AccountController
    }
    
    class AdminControllers {
        +JqadmController
        +JsonadmController
        +GraphqlController
    }
    
    class APIControllers {
        +JsonapiController
    }
    
    class Commands {
        +SetupCommand
        +AccountCommand
        +JobsCommand
        +ClearCommand
    }
    
    ShopServiceProvider --> Context
    ShopServiceProvider --> FrontendControllers
    ShopServiceProvider --> AdminControllers
    ShopServiceProvider --> APIControllers
    ShopServiceProvider --> Commands
```

Sources: [composer.json:22-31](). [README.md:358-395]().

## Core Concepts

### Context System

The Context system is the backbone of Aimeos, providing access to configuration, database connections, file systems, and other resources. It's created by the `ContextManager` and configured based on the current request.

### Multi-shop Support

Aimeos supports running multiple shops within a single installation, each with its own configuration, products, customers, and orders. This is especially useful for marketplace scenarios or multi-brand stores.

### Internationalization

Aimeos includes comprehensive support for multiple languages and locales, allowing you to create a truly global e-commerce platform. It currently supports 30+ languages out of the box.

Sources: [README.md:54-93]().

## Conclusion

Aimeos Laravel provides a powerful, flexible, and extensible e-commerce solution that integrates seamlessly with Laravel. Its modular architecture and comprehensive feature set make it suitable for a wide range of e-commerce scenarios, from simple online shops to complex marketplaces and B2B platforms.

For more detailed information about specific aspects of Aimeos Laravel, refer to the other sections of this wiki:

- For installation instructions, see [Installation and Setup](#2)
- For core architecture details, see [Core Architecture](#3)
- For frontend shop components, see [Frontend Shop](#4)
- For admin interface details, see [Admin Interface](#5)
- For API integration, see [API Layer](#6)

Sources: [README.md:1-426](). [composer.json:1-60]().

---

