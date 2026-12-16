# Page: Introduction to Aimeos Laravel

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

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.coveralls.yml](.coveralls.yml)
- [README.md](README.md)
- [composer.json](composer.json)

</details>



This document provides a comprehensive overview of the key features and technical capabilities of the Aimeos Laravel e-commerce package. It describes the core functionalities that make Aimeos a robust solution for building online shops, B2B portals, and multi-vendor marketplaces.

For installation instructions, see [Installation and Setup](#2), and for in-depth architectural information, see [Core Architecture](#3).

## Core E-commerce Features

Aimeos offers a complete set of e-commerce features that support various business models:

### Business Model Support

| Feature | Description |
|---------|-------------|
| Multi-vendor | Support for marketplaces with multiple sellers on a single platform |
| Multi-channel | Sell through different channels with unified inventory and order management |
| Multi-warehouse | Manage inventory across multiple physical locations |
| Multi-tenant | Run separate shops for different clients on a single installation |
| High scalability | Performance optimized from small shops to catalogs with billions of items |
| Response times | Extremely fast performance down to 20ms |

Sources: [README.md:23-28]()

### Product Types and Management

Aimeos supports a wide range of product types and related functionality:

* Bundle products (combinations sold as one unit)
* Vouchers with code generation
* Virtual/downloadable products
* Configurable products with selectable options
* Custom products with user-definable attributes
* Event products with time/date components
* Subscription products with recurring payments
* Configurable product data sets for complex product information

Sources: [README.md:29-31, 39]()

### Pricing and Payment

* Integration with 100+ payment gateways
* Block/tier pricing natively supported
* Extension for customer/group-based pricing
* Comprehensive discount and voucher system
* Flexible basket rule system for complex promotions

Sources: [README.md:32-36]()

## System Architecture

The diagram below illustrates the high-level architecture of the Aimeos Laravel e-commerce framework:

```mermaid
graph TD
    subgraph "Laravel Application"
        Laravel["Laravel Framework"]
    end
    
    subgraph "Aimeos Laravel Package"
        ShopServiceProvider["ShopServiceProvider"]
        
        subgraph "Core Components"
            Context["Context Management"]
            Config["Configuration System"]
            View["View Engine"]
            Locale["Locale/i18n Service"]
            Support["Support Utilities"]
        end
        
        subgraph "Interface Layer"
            Frontend["Frontend Shop Components"]
            AdminJQAdm["Admin Interface (JQAdm)"]
            JSONApi["JSON REST API"]
            GraphQL["GraphQL API"]
        end
        
        subgraph "Controllers"
            FrontendControllers["Frontend Controllers"]
            AdminControllers["Admin Controllers"]
            APIControllers["API Controllers"]
        end
    end
    
    subgraph "External Systems"
        Database[("Database")]
        FileSystem[("File System")]
        Cache[("Cache")]
    end
    
    Laravel --- ShopServiceProvider
    ShopServiceProvider --> "Core Components"
    ShopServiceProvider --> Controllers
    
    Context --> Config
    Context --> Locale
    Context --> Support
    
    View --> Context
    
    Controllers --> "Interface Layer"
    Controllers --> "Core Components"
    
    Context --> "External Systems"
```

Sources: [composer.json:22-31](), [src/ShopServiceProvider.php]()

### Request Flow

The following sequence diagram shows how a typical request flows through the Aimeos system:

```mermaid
sequenceDiagram
    participant User
    participant Laravel as "Laravel Router"
    participant Controller as "Aimeos Controller"
    participant Context as "Context Manager"
    participant Manager as "Aimeos Manager"
    participant View as "View System"
    participant Database
    
    User->>Laravel: HTTP Request
    Laravel->>Controller: Route to Controller Action
    Controller->>Context: Get Context
    Context->>Manager: Create Manager
    Controller->>View: Create View
    Controller->>Manager: Data Operation
    Manager->>Database: Query/Update
    Database-->>Manager: Result
    Manager-->>Controller: Processed Data
    Controller->>View: Render with Data
    View-->>Controller: HTML/JSON Response
    Controller-->>Laravel: Return Response
    Laravel-->>User: HTTP Response
```

Sources: [src/Controller/](), [src/Base/Context.php]()

## User Interfaces

### Frontend Shop

The frontend shop provides a complete customer-facing interface with:

* Responsive catalog browser with category navigation
* Advanced search functionality
* Product detail pages with variants and options
* Shopping cart management
* Multi-step checkout process
* Customer account management
* Order history and tracking

The frontend is implemented through these primary controllers:

| Controller | Purpose | Main Routes |
|------------|---------|------------|
| CatalogController | Product browsing and search | `/shop/search`, `/shop/catalog` |
| BasketController | Shopping cart management | `/shop/basket` |
| CheckoutController | Order processing | `/shop/checkout` |
| AccountController | User account management | `/shop/account` |

Sources: [composer.json:27](), [README.md:357-362]()

### Admin Interface

The admin interface provides a comprehensive management console:

* Dashboard with sales statistics and KPIs
* Complete product management
* Order processing and fulfillment
* Customer management
* Content management
* Configuration settings

The admin interface is implemented through:

| Controller | Purpose | Route Pattern |
|------------|---------|--------------|
| JqadmController | JavaScript-based admin UI | `/admin/{site}/jqadm/{resource}` |
| JsonadmController | Admin REST API | `/admin/{site}/jsonadm/{resource}` |
| GraphqlController | GraphQL API for admin | `/admin/{site}/graphql` |

Sources: [composer.json:24-26](), [README.md:384-386]()

## API Capabilities

### JSON REST API

* RESTful API following jsonapi.org standard
* Endpoints for products, categories, customers, baskets, and orders
* Authentication using Laravel's mechanisms
* Comprehensive filtering, sorting, and pagination
* Suitable for headless implementations

Sources: [composer.json:27](), [README.md:40]()

### GraphQL API

* GraphQL API for advanced querying
* Operations for all admin resources
* Mutations for data modification
* Comprehensive schema with relations
* Authentication integrated with Laravel

Sources: [composer.json:24](), [README.md:41]()

## Internationalization

Aimeos provides extensive internationalization features:

| Feature | Description |
|---------|-------------|
| 30+ languages | Comprehensive translation coverage |
| RTL support | Full support for right-to-left languages |
| Locale formatting | Proper display of dates, numbers, and currencies |
| AI-based translation | Automated translation capabilities |

The internationalization system connects to all parts of the application:

```mermaid
graph LR
    subgraph "I18n System"
        I18nService["I18n Service"]
        Translations["Translation Repository"]
        LocaleService["Locale Service"]
    end
    
    subgraph "Application Layers"
        Frontend["Frontend Templates"]
        Admin["Admin Interface"]
        API["API Responses"]
    end
    
    I18nService --> Translations
    I18nService --> LocaleService
    
    Frontend --> I18nService
    Admin --> I18nService
    API --> I18nService
```

Sources: [README.md:46-47, 54-92]()

## Content Management

* Integrated CMS functionality via GrapesJS
* Full SEO optimization including rich snippets
* Customizable templates and layouts
* Media management
* Mobile optimization

Sources: [composer.json:29](), [README.md:45, 48]()

## Command Line Tools

Aimeos provides several Artisan commands for system management:

| Command | Purpose |
|---------|---------|
| `php artisan aimeos:setup` | Initialize and update the shop database |
| `php artisan aimeos:account` | Create and manage user accounts |
| `php artisan aimeos:jobs` | Run background tasks |
| `php artisan aimeos:clear` | Clear caches |

Sources: [README.md:242-252](), [composer.json:229-234]()

## Security and Performance

* Secure and reviewed implementation
* High-quality source code with automated testing
* Performance optimization for high-traffic scenarios
* Caching mechanisms at multiple levels
* Secure authentication and authorization

Sources: [README.md:27, 49-50](), [.circleci/config.yml]()

## Extension and Customization

Aimeos is designed to be highly customizable and extensible:

* Completely modular structure
* Numerous extension points
* Template overriding capabilities
* Custom controllers and routes
* Configuration via `config/shop.php`

The extension system allows customizing virtually any aspect of the shop without modifying core code.

Sources: [README.md:42-43]()

## Database Support

Aimeos supports multiple database systems:

* MySQL (fully supported)
* MariaDB (fully supported)
* PostgreSQL (fully supported)
* SQL Server (fully supported)

The system requires specific minimum versions for optimal performance and functionality:
* MySQL >= 5.7.8
* MariaDB >= 10.2.2
* PostgreSQL 9.6+
* SQL Server 2019+

Sources: [README.md:147, 191-194]()

## Integration with Laravel

Aimeos integrates seamlessly with Laravel through:

* Service provider: `Aimeos\Shop\ShopServiceProvider`
* Facades for service access
* Artisan commands for management
* Middleware for request handling
* Blade template integration

Sources: [composer.json:55-57](), [src/ShopServiceProvider.php]()

## Multi-Shop Capabilities

Aimeos supports running multiple shops from a single installation:

* Site-specific configurations
* Shared or separate product catalogs
* Unified management interface
* Domain-specific themes and layouts

Sources: [README.md:373]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.coveralls.yml](.coveralls.yml)
- [README.md](README.md)
- [composer.json](composer.json)

</details>



This page documents the system requirements necessary for running the Aimeos Laravel e-commerce package. It covers server environment requirements, PHP and database specifications, and other dependencies required for successful deployment and operation of the Aimeos shop system.

For installation instructions, see [Basic Installation](#2.1), and for configuration settings after installation, see [Configuration](#2.2).

## Server Environment

Aimeos requires a robust server environment to ensure optimal performance and stability of your e-commerce platform.

```mermaid
flowchart TD
    subgraph "Server Requirements"
        OS["Operating System:
        Linux/Unix, macOS, or Windows (WAMP/XAMPP)"]
        WS["Web Server:
        Apache, Nginx, or PHP built-in server (testing only)"]
        Memory["Memory:
        Minimum 256MB PHP memory limit recommended"]
        Disk["Storage:
        Depends on product catalog size"]
    end
    
    OS --> WS
    WS --> App["Aimeos Laravel Application"]
    Memory --> App
    Disk --> App
```

Sources: [README.md:142-148]()

## PHP Requirements

Aimeos requires specific PHP versions and several PHP extensions to function properly.

```mermaid
flowchart LR
    subgraph "PHP Requirements"
        PHPVersion["PHP Version ≥ 8.1"]
        
        subgraph "Required Extensions"
            CoreExt["Core Extensions:
            - json
            - intl
            - fileinfo
            - curl
            - gd/imagick
            - mbstring
            - pdo
            - zip"]
            
            DBExt["Database Extensions:
            - pdo_mysql
            - pdo_pgsql
            - pdo_sqlsrv (optional)"]
            
            OptExt["Recommended Extensions:
            - opcache
            - apcu"]
        end
    end
    
    PHPVersion --> CoreExt
    PHPVersion --> DBExt
    PHPVersion --> OptExt
```

Sources: [README.md:146](), [composer.json:17-31](), [.circleci/config.yml:10-78]()

## Database Requirements

Aimeos supports several database systems, each with specific version requirements. The database server needs to be properly configured for optimal performance.

```mermaid
flowchart TD
    subgraph "Supported Database Systems"
        MySQL["MySQL ≥ 5.7.8"]
        MariaDB["MariaDB ≥ 10.2.2"]
        PostgreSQL["PostgreSQL ≥ 9.6"]
        SQLServer["SQL Server ≥ 2019"]
    end
    
    subgraph "Database Configuration"
        Charset["Character Set:
        UTF-8"]
        Engine["Storage Engine:
        InnoDB (MySQL/MariaDB)"]
        Settings["Important Settings:
        - innodb_large_prefix=ON
        - innodb_file_format=Barracuda
        (for MySQL < 8.0)"]
    end
    
    MySQL --> Charset
    MariaDB --> Charset
    PostgreSQL --> Charset
    SQLServer --> Charset
    
    MySQL --> Engine
    MariaDB --> Engine
    
    MySQL --> Settings
    MariaDB --> Settings
    
    NotSupported["NOT SUPPORTED:
    SQLite"]
```

**Important Notes:**
- SQLite is explicitly not supported for production use
- For MySQL < 5.7.8 or MariaDB < 10.2.2, you may encounter key length issues with error message: "Specified key was too long; max key length is 767 bytes"
- MyISAM tables will not work due to foreign key constraint requirements

Sources: [README.md:147](), [README.md:156-207]()

## Laravel Compatibility

Aimeos works with specific Laravel versions and requires particular configurations to function correctly.

| Aimeos Version | Supported Laravel Versions | PHP Version |
|----------------|----------------------------|-------------|
| 2024.10+ (LTS) | Laravel 10.x and 11.x     | PHP ≥ 8.1   |
| 2023.10 (Old LTS) | Laravel 9.x, 10.x, and 11.x | PHP ≥ 8.1 |

**Critical Laravel Configuration:**
- Session driver must be set to `file` in your `.env` file
- Database connection must be configured properly in `.env` and possibly in `config/shop.php`
- APP_URL must be set to the actual URL of your application

Sources: [README.md:134-140](), [composer.json:18](), [README.md:329-334]()

## Dependency Architecture

The following diagram shows how the Aimeos package interacts with its required dependencies within the Laravel ecosystem:

```mermaid
graph TD
    subgraph "Aimeos Laravel Package Architecture"
        AimeosLaravel["aimeos/aimeos-laravel"]
        
        subgraph "Core Dependencies"
            LaravelFrm["laravel/framework
            ^10.0 || ^11.0 || ^12.0"]
            
            AimeosCore["aimeos/aimeos-core"]
            
            PSRBridge["symfony/psr-http-message-bridge
            ~6.0 || ~7.0"]
            
            Diactoros["laminas/laminas-diactoros
            ~2.5 || ~3.0"]
            
            PSR7["nyholm/psr7
            ~1.2"]
        end
        
        subgraph "Aimeos Extensions"
            AILaravel["aimeos/ai-laravel"]
            AIAdminGraph["aimeos/ai-admin-graphql"]
            AIAdminJQ["aimeos/ai-admin-jqadm"]
            AIAdminJSON["aimeos/ai-admin-jsonadm"]
            AIClientHTML["aimeos/ai-client-html"]
            AIClientJSON["aimeos/ai-client-jsonapi"]
            AICMS["aimeos/ai-cms-grapesjs"]
            AICtrlJobs["aimeos/ai-controller-jobs"]
            AICtrlFront["aimeos/ai-controller-frontend"]
        end
    end
    
    AimeosLaravel --> LaravelFrm
    AimeosLaravel --> AimeosCore
    AimeosLaravel --> PSRBridge
    AimeosLaravel --> Diactoros
    AimeosLaravel --> PSR7
    
    AimeosLaravel --> AILaravel
    AimeosLaravel --> AIAdminGraph
    AimeosLaravel --> AIAdminJQ
    AimeosLaravel --> AIAdminJSON
    AimeosLaravel --> AIClientHTML
    AimeosLaravel --> AIClientJSON
    AimeosLaravel --> AICMS
    AimeosLaravel --> AICtrlJobs
    AimeosLaravel --> AICtrlFront
```

Sources: [composer.json:16-31]()

## Composer Requirements

Aimeos requires Composer 2.1 or later for installation and dependency management:

```mermaid
flowchart LR
    subgraph "Composer Requirements"
        ComposerVer["Composer ≥ 2.1"]
        RuntimeAPI["composer-runtime-api ^2.1"]
    end
    
    ComposerVer --> Install["Installation Process"]
    RuntimeAPI --> Install
    
    Install --> Config["composer.json Configuration:
    - prefer-stable: true
    - minimum-stability: dev"]
```

Sources: [README.md:212-216](), [composer.json:14-17]()

## File System Requirements

Aimeos needs specific directory permissions to function properly:

```mermaid
flowchart TD
    subgraph "File System Requirements"
        PubDir["Public Directory"]
        
        AimeosDir["public/aimeos
        (writable by web server)"]
        
        VendorDir["public/vendor
        (writable by web server)"]
        
        StorageDir["storage/
        (writable by web server)"]
    end
    
    PubDir --> AimeosDir
    PubDir --> VendorDir
    
    AimeosDir --> ImgFiles["Product Images"]
    VendorDir --> AssetFiles["Asset Files"]
    StorageDir --> CacheFiles["Cache Files"]
    StorageDir --> LogFiles["Log Files"]
```

Sources: [README.md:336-344]()

## Production Environment Considerations

For production environments, additional requirements should be considered:

| Requirement | Development | Production |
|-------------|-------------|------------|
| PHP OPcache | Optional | Recommended |
| APCu Cache | Optional | Recommended |
| Content Cache | Can be disabled | Should be enabled |
| File Permissions | 777 (permissive) | Restrictive/specific |
| Error Reporting | Verbose | Minimal |
| HTTPS | Optional | Required |

To disable content cache for development (not recommended for production):

```php
// config/shop.php
'madmin' => [
    'cache' => [
        'manager' => [
            'name' => 'None',
        ],
    ],
],
```

Sources: [README.md:398-411]()

## System Requirements Testing

You can verify if your system meets all requirements by running the Aimeos setup command:

```bash
php artisan aimeos:setup
```

This command will check your system configuration and report any issues before attempting to set up the database.

Sources: [README.md:248-249]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.coveralls.yml](.coveralls.yml)
- [README.md](README.md)
- [composer.json](composer.json)
- [tests/AimeosTestAbstract.php](tests/AimeosTestAbstract.php)

</details>



This document provides a comprehensive guide for installing and configuring the Aimeos Laravel e-commerce package in your existing Laravel application. It covers system requirements, database preparation, package installation, and initial configuration steps.

For more detailed information about specific aspects of the setup process, please refer to the sub-pages:
- [Basic Installation](#2.1) - Step-by-step instructions for installing via Composer
- [Configuration](#2.2) - Detailed configuration options after installation
- [Database Setup](#2.3) - Database configuration specifics
- [Multi-shop Setup](#2.4) - Instructions for setting up multiple shops in one installation

## System Requirements

Before installing Aimeos, ensure your environment meets these prerequisites:

| Requirement | Specification |
|-------------|---------------|
| Operating System | Linux/Unix, WAMP/XAMP, or MacOS |
| PHP | >= 8.1 |
| Database | MySQL >= 5.7.8, MariaDB >= 10.2.2, PostgreSQL 9.6+, or SQL Server 2019+ |
| Web Server | Apache, Nginx, or PHP's built-in server (for testing only) |
| Composer | 2.1+ |

Sources: [README.md:142-151](), [.circleci/config.yml:6-86]()

## Installation Process Overview

The following diagram illustrates the complete Aimeos installation flow from prerequisites to verification:

```mermaid
flowchart TD
    A["System Requirements Check"] --> B["Database Setup"]
    B --> C["Composer Package Installation"]
    C --> D["Publish Assets & Config"]
    D --> E["Database Migration"]
    E --> F["aimeos:setup Command"]
    F --> G["Authentication Configuration"]
    G --> H["Admin Account Creation"]
    H --> I["Environment Configuration"]
    I --> J["Installation Verification"]

    subgraph "Laravel Application"
        C
        D
        E
        F
        G
        H
        I
    end
```

Sources: [README.md:119-130](), [README.md:205-252]()

## Database Setup

Aimeos stores all shop data in a database, which must be created before installation.

### Supported Databases

| Database | Support Level | Minimum Version |
|----------|---------------|-----------------|
| MySQL | Full | 5.7.8+ |
| MariaDB | Full | 10.2.2+ |
| PostgreSQL | Full | 9.6+ |
| SQL Server | Full | 2019+ |

**Note:** SQLite is NOT supported.

### Database Configuration

1. Create a database for your Aimeos shop
2. Configure the database connection in your Laravel `.env` file:

```
DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=aimeos
DB_USERNAME=root
DB_PASSWORD=
```

For MySQL versions prior to 5.7.8 or MariaDB versions prior to 10.2.2, you must modify the charset configuration in `config/database.php`:

```php
'connections' => [
    'mysql' => [
        // ...
        'charset' => 'utf8',
        'collation' => 'utf8_unicode_ci',
        // ...
    ]
]
```

**Important:** Ensure your MySQL server creates InnoDB tables by default, as MyISAM tables will cause foreign key constraint errors.

Sources: [README.md:156-207](), [tests/AimeosTestAbstract.php:11-37]()

## Composer Installation

Aimeos is installed via Composer using the following steps:

1. Ensure Composer 2.1+ is available:
   ```bash
   wget https://getcomposer.org/download/latest-stable/composer.phar -O composer
   ```

2. Add these lines to your Laravel application's `composer.json`:
   ```json
   "prefer-stable": true,
   "minimum-stability": "dev",
   "require": {
       "aimeos/aimeos-laravel": "~2024.10",
       ...
   },
   "scripts": {
       "post-update-cmd": [
           "@php artisan vendor:publish --tag=laravel-assets --ansi --force",
           "@php artisan vendor:publish --tag=public --ansi",
           "\\Aimeos\\Shop\\Composer::join"
       ],
       ...
   }
   ```

3. Install the package:
   ```bash
   php composer update -W
   ```

Sources: [README.md:210-240](), [composer.json:1-60]()

## Package Dependencies

This diagram shows the main Aimeos package dependencies that will be installed with the Laravel package:

```mermaid
graph TD
    subgraph "Core Package"
        A["aimeos/aimeos-core"] --> B["Core Libraries"]
    end
    
    subgraph "Integration Packages"
        C["aimeos/ai-laravel"] --> D["Laravel Integration"]
    end
    
    subgraph "Interface Packages"
        E["aimeos/ai-admin-jqadm"] --> F["Admin Interface"]
        G["aimeos/ai-admin-jsonadm"] --> H["Admin JSON API"]
        I["aimeos/ai-admin-graphql"] --> J["GraphQL API"]
        K["aimeos/ai-client-html"] --> L["Shop Frontend"]
        M["aimeos/ai-client-jsonapi"] --> N["JSON REST API"]
        O["aimeos/ai-cms-grapesjs"] --> P["CMS Editor"]
    end
    
    subgraph "Controller Packages"
        Q["aimeos/ai-controller-jobs"] --> R["Background Jobs"]
        S["aimeos/ai-controller-frontend"] --> T["Frontend Controllers"]
    end
    
    AimeosLaravel["aimeos/aimeos-laravel"] --> A
    AimeosLaravel --> C
    AimeosLaravel --> E
    AimeosLaravel --> G
    AimeosLaravel --> I
    AimeosLaravel --> K
    AimeosLaravel --> M
    AimeosLaravel --> O
    AimeosLaravel --> Q
    AimeosLaravel --> S
```

Sources: [composer.json:16-31]()

## Post-Installation Setup

After installing the Aimeos package, complete the following steps:

### Publishing Assets and Configuration

Publish configuration files and assets:

```bash
php artisan vendor:publish --tag=config --tag=public
```

This command publishes:
- Configuration files to `config/shop.php`
- Public assets to the `public/` directory

### Database Migration

Run Laravel migrations to create required database tables:

```bash
php artisan migrate
```

### Initial Setup

Initialize the shop with the Aimeos setup command:

```bash
php artisan aimeos:setup
```

To install demo data (recommended for new installations), add the `--option` flag:

```bash
php artisan aimeos:setup --option=setup/default/demo:1
```

Sources: [README.md:242-252]()

## Authentication Setup

Aimeos requires Laravel's authentication system for user management and admin access.

### Installing Authentication

1. Install a Laravel authentication system (Breeze is recommended for simplicity):

```bash
composer require laravel/breeze
php artisan breeze:install
npm install && npm run build
```

When prompted, select "Blade" as the stack type.

2. Modify the profile routes in `routes/web.php` to avoid conflicts with Aimeos routes:

```php
Route::middleware('auth')->group(function () {
    Route::get('/profile/me', [ProfileController::class, 'edit'])->name('profile.edit');
    Route::patch('/profile/me', [ProfileController::class, 'update'])->name('profile.update');
    Route::delete('/profile/me', [ProfileController::class, 'destroy'])->name('profile.destroy');
});
```

### Configuring Admin Authorization

Add this code to the `boot()` method in `app/Providers/AppServiceProvider.php`:

```php
public function boot()
{
    // Keep any existing code here

    \Illuminate\Support\Facades\Gate::define('admin', function($user, $class, $roles) {
        if( isset( $user->superuser ) && $user->superuser ) {
            return true;
        }
        return app( '\Aimeos\Shop\Base\Support' )->checkUserGroup( $user, $roles );
    });
}
```

### Creating an Admin Account

Create an admin account with superuser privileges:

```bash
php artisan aimeos:account --super <email>
```

You will be prompted to enter a password for this account.

Sources: [README.md:254-319]()

## Final Configuration

### Environment Configuration

Update your `.env` file with the correct URL and session driver:

```
APP_URL=http://127.0.0.1:8000
SESSION_DRIVER=file
```

**Important:** The `file` session driver is required for proper shopping basket functionality.

### Directory Permissions

If your `./public` directory isn't writable by the web server, create these directories with appropriate permissions:

```bash
mkdir public/aimeos public/vendor
chmod 777 public/aimeos public/vendor
```

For production environments, use more specific permissions based on your server setup.

Sources: [README.md:321-345]()

## Service Provider Integration

This diagram shows how the Aimeos `ShopServiceProvider` integrates with Laravel:

```mermaid
flowchart TD
    subgraph "Laravel Application"
        A["Laravel Service Container"]
        B["Route Service Provider"]
        C["View Service Provider"]
    end
    
    subgraph "Aimeos Integration"
        D["ShopServiceProvider"]
        E["Aimeos\\Shop\\Composer"]
        
        subgraph "Services"
            F["Context Service"]
            G["Shop Service"]
            H["Locale Service"]
            I["I18n Service"]
            J["View Service"]
        end
        
        subgraph "Commands"
            K["aimeos:setup"]
            L["aimeos:account"]
            M["aimeos:jobs"]
            N["aimeos:clear"]
        end
        
        subgraph "Routes"
            O["Frontend Routes"]
            P["Admin Routes"]
            Q["JSON API Routes"]
            R["GraphQL Routes"]
        end
    end
    
    A --> D
    D --> E
    D --> F
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L
    D --> M
    D --> N
    D --> O
    D --> P
    D --> Q
    D --> R
    
    B <--> O
    B <--> P
    B <--> Q
    B <--> R
    
    C <--> J
```

Sources: [composer.json:53-59]()

## Testing Installation

### Starting the Development Server

For testing, use Laravel's built-in development server:

```bash
php artisan serve
```

### Accessing the Frontend

Access the shop frontend at:
- For Aimeos 2024.x+: http://127.0.0.1:8000/shop/search
- For Aimeos 2023.x: http://127.0.0.1:8000/shop

### Accessing the Backend

Access the admin interface at:
http://127.0.0.1:8000/admin

Log in with the email address and password of the admin account you created earlier.

**Note:** Ensure you're not already logged in as a non-admin user when trying to access the admin interface.

### Home Page Integration (Optional)

To replace Laravel's default home page with the Aimeos catalog page, add this route to `routes/web.php`:

```php
Route::group(['middleware' => ['web']], function () {
    Route::get('/', '\Aimeos\Shop\Controller\CatalogController@homeAction')->name('aimeos_home');
});
```

Sources: [README.md:346-395]()

## Development Configuration

For development environments, disable the content cache by adding this configuration to `config/shop.php`:

```php
'madmin' => [
    'cache' => [
        'manager' => [
            'name' => 'None',
        ],
    ],
],
```

Sources: [README.md:397-411]()

## Next Steps

After completing the installation and setup, you can:

- Learn about further configuration options: [Configuration](#2.2)
- Configure database settings: [Database Setup](#2.3)
- Set up multiple shops: [Multi-shop Setup](#2.4)
- Explore front-end customization: [Frontend Shop](#4)
- Understand the admin interface: [Admin Interface](#5)
- Integrate via API: [API Layer](#6)

---

# Page: Basic Installation

# Basic Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.coveralls.yml](.coveralls.yml)
- [README.md](README.md)
- [composer.json](composer.json)

</details>



This document provides a step-by-step guide for installing the Aimeos Laravel e-commerce package in an existing Laravel application. It covers the initial setup process from adding the package via Composer to running the necessary setup commands. For configuration details after installation, see [Configuration](#2.2). For database setup specifics, see [Database Setup](#2.3).

## System Requirements

Before installing Aimeos, ensure your environment meets the following requirements:

| Requirement | Minimum Version |
|-------------|-----------------|
| PHP | 8.1+ |
| Database | MySQL 5.7.8+, MariaDB 10.2.2+, PostgreSQL 9.6+, or SQL Server 2019+ |
| Web Server | Apache, Nginx, or PHP's built-in server (for testing) |
| Composer | 2.1+ |
| Laravel | 9.x, 10.x, or 11.x (depending on Aimeos version) |

**Note**: SQLite is **not** supported as a database for Aimeos.

Sources: [README.md:142-151](), [composer.json:17-19](), [.circleci/config.yml:8-79]()

## Pre-Installation Steps

### Database Preparation

Before installing Aimeos, you must create a database. Configure the database connection in your Laravel application's `.env` file:

```
DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=aimeos
DB_USERNAME=root
DB_PASSWORD=
```

If you're using MySQL < 5.7.8 or MariaDB < 10.2.2, you may need to adjust the charset/collation in `config/database.php`:

```php
'connections' => [
    'mysql' => [
        // ...
        'charset' => 'utf8',
        'collation' => 'utf8_unicode_ci',
        // ...
    ]
]
```

**Caution**: Ensure your MySQL server is set up to create InnoDB tables by default.

Sources: [README.md:156-207]()

## Installation Process

```mermaid
flowchart TD
    A["Prerequisites Check"] --> B["Add Aimeos to composer.json"]
    B --> C["Run Composer Update"]
    C --> D["Publish Assets"]
    D --> E["Run Database Migrations"]
    E --> F["Execute Aimeos Setup"]
    
    subgraph "Commands"
        C1["php composer update -W"]
        C2["php artisan vendor:publish --tag=config --tag=public"]
        C3["php artisan migrate"]
        C4["php artisan aimeos:setup --option=setup/default/demo:1"]
    end
    
    C --> C1
    D --> C2
    E --> C3
    F --> C4
```

### 1. Add Aimeos to Your Laravel Application

Add these lines to your Laravel application's `composer.json`:

```json
"prefer-stable": true,
"minimum-stability": "dev",
"require": {
    "aimeos/aimeos-laravel": "~2024.10",
    ...
},
"scripts": {
    "post-update-cmd": [
        "@php artisan vendor:publish --tag=laravel-assets --ansi --force",
        "@php artisan vendor:publish --tag=public --ansi",
        "\\Aimeos\\Shop\\Composer::join"
    ],
    ...
}
```

Sources: [README.md:219-236](), [composer.json:14-31]()

### 2. Install via Composer

From the root directory of your Laravel application, run:

```bash
php composer update -W
```

This installs Aimeos and its dependencies. The `-W` flag ensures all constraints are validated.

Sources: [README.md:239-241]()

### 3. Run Setup Commands

Execute these Artisan commands to complete the installation:

```bash
php artisan vendor:publish --tag=config --tag=public
php artisan migrate
php artisan aimeos:setup --option=setup/default/demo:1
```

The first command publishes configuration files and assets to your Laravel application.
The second command runs database migrations.
The third command initializes Aimeos and installs demo data (omit the `--option` flag for a clean installation without demo data).

Sources: [README.md:245-252]()

## Integration Architecture

```mermaid
graph TD
    subgraph "Laravel Application"
        Laravel["Laravel Framework"]
        Routes["Web Routes"]
        Controllers["Controllers"]
        Middleware["Middleware"]
    end
    
    subgraph "Aimeos Package"
        ShopServiceProvider["ShopServiceProvider"]
        AimeosCommands["Artisan Commands"]
        AimeosMiddleware["Aimeos Middleware"]
        AimeosControllers["Aimeos Controllers"]
        AimeosRoutes["Aimeos Routes"]
    end
    
    subgraph "Assets & Configuration"
        PublicAssets["Public Assets"]
        ConfigFiles["Configuration Files"]
    end
    
    Laravel --> ShopServiceProvider
    ShopServiceProvider --> AimeosCommands
    ShopServiceProvider --> AimeosMiddleware
    ShopServiceProvider --> AimeosControllers
    ShopServiceProvider --> AimeosRoutes
    
    AimeosRoutes --> Routes
    AimeosMiddleware --> Middleware
    AimeosControllers --> Controllers
    
    ShopServiceProvider -- "vendor:publish" --> PublicAssets
    ShopServiceProvider -- "vendor:publish" --> ConfigFiles
    
    style ShopServiceProvider fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [composer.json:53-58](), [README.md:245-252]()

## Authentication Setup

After installing Aimeos, you need to configure Laravel authentication for your application.

### 1. Install Laravel Breeze (or another auth package)

```bash
composer require laravel/breeze
php artisan breeze:install
npm install && npm run build
```

When prompted, select "Blade" stack for simplest integration.

Sources: [README.md:256-266]()

### 2. Configure Profile Routes

To avoid route conflicts, modify the profile routes in `routes/web.php`:

```php
Route::middleware('auth')->group(function () {
    Route::get('/profile/me', [ProfileController::class, 'edit'])->name('profile.edit');
    Route::patch('/profile/me', [ProfileController::class, 'update'])->name('profile.update');
    Route::delete('/profile/me', [ProfileController::class, 'destroy'])->name('profile.destroy');
});
```

Sources: [README.md:270-279]()

### 3. Configure Admin Authorization

Add this code to the `boot()` method in `app/Providers/AppServiceProvider.php`:

```php
public function boot()
{
    // Keep any existing lines here
    
    \Illuminate\Support\Facades\Gate::define('admin', function($user, $class, $roles) {
        if( isset( $user->superuser ) && $user->superuser ) {
            return true;
        }
        return app( '\Aimeos\Shop\Base\Support' )->checkUserGroup( $user, $roles );
    });
}
```

Sources: [README.md:293-304]()

### 4. Create Admin Account

Create an administrator account using the Artisan command:

```bash
php artisan aimeos:account --super <email>
```

The command will prompt for a password. This creates a superuser account that can access both the frontend and admin interface.

Sources: [README.md:310-318]()

## Post-Installation Configuration

### Environment Settings

Ensure these settings are correct in your `.env` file:

```
APP_URL=http://127.0.0.1:8000  # Set to your actual URL
SESSION_DRIVER=file  # Required for basket functionality
```

Sources: [README.md:322-334]()

### Directory Permissions

If your `./public` directory isn't writable by the web server, create and set permissions for these directories:

```bash
mkdir public/aimeos public/vendor
chmod 777 public/aimeos public/vendor
```

In production, use more restrictive permissions appropriate to your environment.

Sources: [README.md:336-344]()

## Testing Your Installation

```mermaid
sequenceDiagram
    participant User
    participant WebServer as "Web Server"
    participant Laravel as "Laravel Framework"
    participant Aimeos as "Aimeos Components"
    participant Database as "Database"
    
    User->>WebServer: HTTP Request to /shop/search
    WebServer->>Laravel: Route Request
    Laravel->>Aimeos: Dispatch to Aimeos Controller
    Aimeos->>Database: Fetch Products
    Database-->>Aimeos: Return Data
    Aimeos-->>Laravel: Render Response
    Laravel-->>WebServer: HTML Response
    WebServer-->>User: Display Shop Page
```

### Starting the Development Server

For testing, start Laravel's built-in development server:

```bash
php artisan serve
```

Sources: [README.md:348-354]()

### Accessing the Frontend

Access the shop frontend at:
- For Aimeos 2024.x+: http://127.0.0.1:8000/shop/search
- For Aimeos 2023.x: http://127.0.0.1:8000/shop

To make Aimeos available on the home page, add this route to `routes/web.php`:

```php
Route::group(['middleware' => ['web']], function () {
    Route::get('/', '\Aimeos\Shop\Controller\CatalogController@homeAction')->name('aimeos_home');
});
```

Sources: [README.md:356-375]()

### Accessing the Admin Interface

Access the admin interface at:

http://127.0.0.1:8000/admin

Log in with the email and password you created with the `aimeos:account` command.

**Note**: Make sure you're not already logged in as a non-admin user, as Laravel requires you to log out first before logging in as a different user.

Sources: [README.md:382-394]()

## Development Configuration

For development, disable the content cache by adding these lines to `config/shop.php`:

```php
'madmin' => [
    'cache' => [
        'manager' => [
            'name' => 'None',
        ],
    ],
],
```

This simplifies development by ensuring changes are immediately visible without needing to clear caches.

Sources: [README.md:398-411]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/default.php](config/default.php)
- [src/Base/Aimeos.php](src/Base/Aimeos.php)
- [src/Base/Config.php](src/Base/Config.php)
- [src/Base/I18n.php](src/Base/I18n.php)
- [src/Base/Locale.php](src/Base/Locale.php)
- [tests/AimeosTestAbstract.php](tests/AimeosTestAbstract.php)

</details>



This page documents the configuration system for the Aimeos Laravel e-commerce framework. It explains how to configure your Aimeos installation after the basic setup and covers the configuration file structure, key settings, and configuration hierarchy. For information on the installation process itself, see [Basic Installation](#2.1), and for database-specific configuration, see [Database Setup](#2.3).

## Configuration Overview

The Aimeos Laravel package uses a hierarchical configuration system that combines Laravel's configuration capabilities with Aimeos' own configuration mechanism. Configuration settings can be defined at multiple levels, with more specific settings overriding more general ones.

```mermaid
flowchart TD
    subgraph "Configuration Sources" 
        L["Laravel Config"]
        D["Default Config"]
        E["Extension Config"]
        M["Memory/Runtime Config"]
    end
    
    subgraph "Config Object Hierarchy"
        PC["PHP Config Array"]
        APC["APC Cache Decorator"]
        MEM["Memory Decorator"]
        TYPE["Type-specific Config"]
    end
    
    L --> MEM
    D --> PC
    E --> PC
    M --> MEM
    
    PC --> APC
    APC --> MEM
    MEM --> TYPE
    
    subgraph "Config Types"
        FE["Frontend Config"]
        BE["Backend Config"]
    end
    
    TYPE --> FE
    TYPE --> BE
    
    C["Context"] --> FE
    C["Context"] --> BE
```

Sources: [src/Base/Config.php:45-74](), [config/default.php:1-293]()

## Configuration File Structure

Aimeos configuration is organized across several files and locations:

1. **Laravel Configuration** - Defined in your Laravel application's `config/shop.php` file
2. **Default Configuration** - Located in the package's `config/default.php` file
3. **Extension Configuration** - Located in each Aimeos extension's `config` directory

### Laravel Configuration File

The main configuration file for Aimeos Laravel is `config/shop.php` in your Laravel application. This file is created during installation and contains your application-specific settings.

Key sections in this file include:

- **Resource configuration** - Database, filesystem, etc.
- **Route configuration** - URL route settings
- **Page configuration** - Component lists for pages
- **Client configuration** - Frontend client settings
- **Admin configuration** - Backend administration settings
- **Controller configuration** - Controller-specific settings
- **Locale configuration** - Site, language, and currency settings

### Default Configuration

The Aimeos package comes with default configuration values in `config/default.php`. This file provides fallback values that are used when no custom configuration is specified.

```mermaid
classDiagram
    class ConfigSystem {
        +get(type)
        -loadConfigFiles()
        -mergeConfigurations()
        -applyDecorators()
    }
    
    class PHPArray {
        +get(key)
        +set(key, value)
        -configValues
    }
    
    class APCDecorator {
        +get(key)
        +set(key, value)
        -getFromCache()
        -storeInCache()
    }
    
    class MemoryDecorator {
        +get(key)
        +set(key, value)
        -overrideValues
    }
    
    ConfigSystem --> PHPArray: creates
    ConfigSystem --> APCDecorator: creates if enabled
    ConfigSystem --> MemoryDecorator: creates
    
    PHPArray <|-- APCDecorator: decorates
    APCDecorator <|-- MemoryDecorator: decorates
```

Sources: [src/Base/Config.php:45-74](), [config/default.php:1-293]()

## Key Configuration Settings

### Resource Configuration

Resource configuration defines how Aimeos accesses external resources like databases and file systems.

#### Database Configuration

```php
'resource' => [
    'db' => [
        'adapter' => 'mysql',
        'host' => env('DB_HOST', '127.0.0.1'),
        'port' => env('DB_PORT', '3306'),
        'database' => env('DB_DATABASE', 'laravel'),
        'username' => env('DB_USERNAME', 'aimeos'),
        'password' => env('DB_PASSWORD', 'aimeos'),
        'stmt' => ["SET SESSION sort_buffer_size=2097144; SET SESSION sql_mode='ANSI'; SET NAMES 'utf8'"],
        'limit' => 3, // maximum number of concurrent connections
        'defaultTableOptions' => [
            'collate' => 'utf8_unicode_ci',
            'charset' => 'utf8',
        ],
    ],
]
```

Sources: [tests/AimeosTestAbstract.php:24-37]()

#### Filesystem Configuration

```php
'resource' => [
    'fs' => [
        'adapter' => 'Standard',
        'tempdir' => storage_path('tmp'),
        'basedir' => storage_path('tmp'),
        'baseurl' => '/aimeos',
    ],
]
```

Sources: [tests/AimeosTestAbstract.php:39-44]()

### Feature Configuration

These settings control various features of the Aimeos shop system.

```php
// Enable/disable APC cache
'apc_enabled' => false,
'apc_prefix' => 'laravel:',

// Control process control settings for background jobs
'pcntl_max' => 4,
'pcntl_priority' => 19,

// Disable site restriction
'disableSites' => false,

// Enable/disable access control
'accessControl' => false,

// Debug settings
'admin.graphql.debug' => true,
```

Sources: [tests/AimeosTestAbstract.php:46-49](), [config/default.php:12-15]()

### Route Configuration

Route configuration defines the URL patterns for the different components of the shop.

```php
'routes' => [
    'jqadm' => ['prefix' => '{site}/jqadm'],
    'graphql' => ['prefix' => '{site}/graphql'],
    'jsonadm' => ['prefix' => '{site}/jsonadm'],
    'jsonapi' => ['prefix' => '{site}/jsonapi'],
    'account' => ['prefix' => '{site}/profile'],
    'default' => ['prefix' => '{site}/shop'],
    'confirm' => ['prefix' => '{site}/shop'],
    'update' => ['prefix' => '{site}'],
    'page' => ['prefix' => '{site}/p'],
    'resolve' => ['prefix' => '{site}', 'middleware' => ['web']],
    'login' => [],
]
```

Sources: [tests/AimeosTestAbstract.php:50-60]()

### Page Configuration

Page configuration defines which components are used on different shop pages.

```php
'page' => [
    'account-index' => ['locale/select', 'basket/mini', 'catalog/tree', 'catalog/search', 'account/profile',...],
    'basket-index' => ['locale/select', 'catalog/tree', 'catalog/search', 'basket/standard',...],
    'catalog-detail' => ['locale/select', 'basket/mini', 'catalog/tree', 'catalog/search',...],
    // ... more page configurations
]
```

Sources: [config/default.php:17-32]()

## Configuration Hierarchy and Overrides

Aimeos uses a layered approach to configuration, allowing for different levels of overrides:

1. **Base Configuration** - Values from Aimeos core extensions
2. **Default Configuration** - Values from `config/default.php`
3. **Laravel Configuration** - Values from Laravel's `config/shop.php`
4. **Runtime Configuration** - Values set during request processing

This hierarchy allows for precise control over configuration at different levels.

```mermaid
flowchart LR
    subgraph "Configuration Flow"
        direction TB
        A["Create Config Object"] --> B["Load Base Values"]
        B --> C["Apply Default Configuration"]
        C --> D["Apply Laravel Config"]
        D --> E["Apply Type-Specific Config"]
        E --> F["Apply Runtime Config"]
    end
    
    subgraph "Config Object Usage" 
        direction TB
        G["Create Context"] --> H["Get Config Object"]
        H --> I["Access Config Values"]
        I --> J["Controllers/Components Use Values"]
    end
    
    F --> G
```

Sources: [src/Base/Config.php:45-74]()

## Advanced Configuration

### APC Cache Configuration

For performance optimization, Aimeos can use APC cache for configuration values:

```php
'apc_enabled' => true,
'apc_prefix' => 'laravel:', // Prefix for cache keys
```

When enabled, the configuration system wraps the base configuration object with an APC cache decorator.

Sources: [src/Base/Config.php:60-62](), [src/Base/I18n.php:61-63]()

### Type-Specific Configuration

Aimeos supports different configuration types, primarily:

1. **Frontend Configuration** - Used by shop frontend components
2. **Backend Configuration** - Used by administration interface

You can specify settings for each type in your Laravel configuration:

```php
'frontend' => [
    // Frontend-specific settings
],
'backend' => [
    // Backend-specific settings
]
```

These are applied as separate layers in the configuration stack.

Sources: [src/Base/Config.php:66-68]()

### Locale Configuration

Site, language, and currency settings are managed through locale configuration:

```php
'mshop.locale.site' => 'default', // Default site code
```

The system fetches the appropriate locale based on the current request:

```php
$site = config('shop.mshop.locale.site', 'default');
$lang = app()->getLocale();
$currency = '';
```

Sources: [src/Base/Locale.php:52-54](), [tests/AimeosTestAbstract.php:61]()

## Integration with Other Components

The configuration system is a fundamental part of the Aimeos framework and is used by many other components:

```mermaid
classDiagram
    class ShopServiceProvider {
        +register()
        +boot()
    }
    
    class ConfigService {
        +get(type)
    }
    
    class ContextService {
        +get()
    }
    
    class I18nService {
        +get(languages)
    }
    
    class LocaleService {
        +get(context)
        +getBackend(context, site)
    }
    
    class Controllers {
        +action()
    }
    
    ShopServiceProvider --> ConfigService: registers
    ShopServiceProvider --> ContextService: registers
    ShopServiceProvider --> I18nService: registers
    ShopServiceProvider --> LocaleService: registers
    
    ContextService --> ConfigService: uses
    I18nService --> ConfigService: uses
    LocaleService --> ConfigService: uses
    
    Controllers --> ContextService: uses
    Controllers --> ConfigService: may use directly
```

Sources: [src/Base/Config.php:38-42](), [src/Base/I18n.php:38-42](), [src/Base/Locale.php:36-38]()

## Configuration Tips

1. **Modifying Configuration**: 
   - For application-wide settings, modify `config/shop.php`
   - For runtime changes, use the Config decorator

2. **Debug Configuration Issues**:
   - Enable debugging in your Laravel environment
   - Check the configuration object contents at runtime

3. **Performance Optimization**:
   - Enable APC cache for production environments
   - Be mindful of configuration array sizes as they impact memory usage

4. **Extension Configuration**:
   - Custom extensions can provide their own configuration
   - Extension configuration is loaded automatically from their respective directories

Sources: [src/Base/Aimeos.php:43-58](), [src/Base/Config.php:51-73]()

---

# Page: Database Setup

# Database Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.coveralls.yml](.coveralls.yml)
- [README.md](README.md)
- [composer.json](composer.json)
- [src/Command/AbstractCommand.php](src/Command/AbstractCommand.php)
- [src/Command/JobsCommand.php](src/Command/JobsCommand.php)
- [src/Command/SetupCommand.php](src/Command/SetupCommand.php)
- [tests/Command/JobsCommandTest.php](tests/Command/JobsCommandTest.php)
- [tests/Command/SetupCommandTest.php](tests/Command/SetupCommandTest.php)

</details>



This document provides a comprehensive guide for setting up and configuring the database for Aimeos Laravel e-commerce framework. It covers database requirements, configuration, initialization process, and troubleshooting common issues. For information about post-setup configuration, see [Configuration](#2.2).

## Database Requirements

Before setting up Aimeos Laravel, you need to ensure your database environment meets the following requirements:

### Supported Database Systems

Aimeos fully supports the following database management systems:

| Database System | Support Level | Minimum Version |
|-----------------|---------------|-----------------|
| MySQL           | Full          | 5.7.8           |
| MariaDB         | Full          | 10.2.2          |
| PostgreSQL      | Full          | 9.6             |
| SQL Server      | Full          | 2019+           |
| SQLite          | Not Supported | -               |

Sources: [README.md:147-148](), [README.md:191-195]()

### MySQL/MariaDB Specific Requirements

When using MySQL or MariaDB, you need to be aware of these specific requirements:

1. **InnoDB Engine**: MySQL/MariaDB must be configured to use InnoDB tables by default, as MyISAM tables will result in foreign key constraint errors.

2. **Character Set**: For optimal compatibility, use UTF-8 encoding.

3. **Older MySQL Versions**: If using older MySQL versions (below 5.7.8), you may encounter the "Specified key was too long" error. In such cases, you'll need to adjust the charset/collation settings in your `config/database.php` file:

```php
'connections' => [
    'mysql' => [
        // ...
        'charset' => 'utf8',
        'collation' => 'utf8_unicode_ci',
        // ...
    ]
]
```

Sources: [README.md:164-183](), [README.md:185-186]()

## Database Configuration

### Environment Configuration

The simplest way to configure the database is through the `.env` file in your Laravel application root directory. Here's an example configuration for MySQL:

```
DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=aimeos
DB_USERNAME=root
DB_PASSWORD=your_password
```

Sources: [README.md:197-205]()

### Alternative Configuration

If you encounter issues with the `.env` file, you can also add database credentials to the resource/db section of your `config/shop.php` file.

### Database Creation

You must create the database before running the Aimeos setup commands:

```bash
# MySQL/MariaDB
mysql -u root -p -e "CREATE DATABASE aimeos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

Sources: [README.md:156-162]()

## Database Initialization Process

### Setup Flow

The following diagram illustrates the database initialization process in Aimeos:

```mermaid
flowchart TD
    A["php artisan migrate"] --> B["Create Laravel Tables"]
    B --> C["php artisan aimeos:setup"]
    C --> D["SetupCommand Class"]
    D --> E["Create Context Object"]
    E --> F["Load Bootstrap"]
    F --> G["Setup Database Tables"]
    G --> H["Populate with Data"]
    
    subgraph "Optional"
        H -- "With Demo Data" --> I["Load Demo Data"]
        H -- "Without Demo Data" --> J["Basic Setup Only"]
    end
```

Sources: [src/Command/SetupCommand.php:46-66](), [README.md:245-252]()

### Database Structure

The Aimeos database consists of numerous interconnected tables organized by domain:

```mermaid
graph TD
    subgraph "Aimeos Database Structure"
        Core["Core Tables"]
        
        subgraph "Domain Tables"
            Catalog["Catalog Domain"]
            Product["Product Domain"]
            Price["Price Domain"]
            Media["Media Domain"]
            Order["Order Domain"]
            Customer["Customer Domain"]
            Supplier["Supplier Domain"]
            Service["Service Domain"]
            Attribute["Attribute Domain"]
            Text["Text Domain"]
            Locale["Locale Domain"]
        end
        
        Core --> Catalog
        Core --> Product
        Core --> Customer
        Core --> Order
        Core --> Locale
        
        Product --> Price
        Product --> Media
        Product --> Text
        Product --> Attribute
        
        Order --> Service
        
        Catalog --> Text
        Catalog --> Media
    end
```

## Setup Command Usage

The primary command for initializing the Aimeos database is `aimeos:setup`:

```bash
php artisan aimeos:setup [site] [tplsite] [--option=*]
```

### Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| site      | Site for updating database entries | Value from config (shop.mshop.locale.site) |
| tplsite   | Site used as template for creating the new one | 'default' |

### Options

| Option | Description | Example |
|--------|-------------|---------|
| --option | Setup configuration, name and value are separated by colon | --option=setup/default/demo:1 |
| --q | Quiet mode | --q |
| --v | Verbosity level | --v=vv |

Sources: [src/Command/SetupCommand.php:25-31](), [src/Command/SetupCommand.php:38]()

### Example Usage

1. **Basic setup without demo data (production environment)**:
   ```bash
   php artisan aimeos:setup
   ```

2. **Setup with demo data (development environment)**:
   ```bash
   php artisan aimeos:setup --option=setup/default/demo:1
   ```

3. **Setup for a specific site**:
   ```bash
   php artisan aimeos:setup myshop --option=setup/default/demo:0
   ```

Sources: [README.md:245-252](), [tests/Command/SetupCommandTest.php:5-9]()

## Under the Hood: SetupCommand Implementation

The `aimeos:setup` command is implemented in the `SetupCommand` class, which extends the `AbstractCommand` class. Here's how it works:

```mermaid
classDiagram
    class AbstractCommand {
        #addConfig(ctx): MShopContextIface
        #exec(context, fcn, sites)
    }
    
    class SetupCommand {
        -signature: string
        -description: string
        +handle()
    }
    
    AbstractCommand <|-- SetupCommand
    
    SetupCommand --> Context: creates
    SetupCommand --> Bootstrap: uses
    
    class Context {
        +get(locale, type): MShopContextIface
    }
    
    class Bootstrap {
        +use(): SetupObject
    }
    
    class SetupObject {
        +verbose()
        +context()
        +up(site, template)
    }
    
    Bootstrap --> SetupObject: creates
    SetupCommand --> SetupObject: configures
```

The setup process involves:

1. Disabling the cache for MShop and MAdmin
2. Getting the bootstrap object and context
3. Adding configuration options from command input
4. Running the setup using the specified site and template

Sources: [src/Command/SetupCommand.php:46-66](), [src/Command/AbstractCommand.php:17-35]()

## Troubleshooting

### Common Issues

1. **"Specified key was too long" error**:
   - **Cause**: Occurs with MySQL versions below 5.7.8 or MariaDB below 10.2.2
   - **Solution**: Modify charset/collation settings in `config/database.php` as described earlier

2. **Foreign key constraint errors**:
   - **Cause**: Usually happens when using MyISAM engine instead of InnoDB
   - **Solution**: Ensure your MySQL/MariaDB is configured to use InnoDB tables by default

3. **"Connection failed" errors**:
   - **Cause**: Incorrect database credentials in `.env` file
   - **Solution**: Double-check credentials and consider adding them to `config/shop.php` as well

4. **Database not found**:
   - **Cause**: Database hasn't been created before running setup
   - **Solution**: Create the database manually before running the setup commands

Sources: [README.md:164-186](), [README.md:156-162]()

## Multi-Database Setup

For advanced configurations where different database connections are needed for different parts of the application, you can configure them in the `config/shop.php` file. For detailed information about setting up multiple shops with separate databases, see [Multi-shop Setup](#2.4).

Sources: [README.md:373]()

## Next Steps

After successfully setting up the database, you should:

1. Configure your application environment for proper operation
2. Create an admin account using `php artisan aimeos:account --super <email>`
3. Test both the frontend and backend interfaces

To learn more about these steps, refer to [Configuration](#2.2).

---

# Page: Multi-shop Setup

# Multi-shop Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.coveralls.yml](.coveralls.yml)
- [README.md](README.md)
- [composer.json](composer.json)
- [tests/AimeosTestAbstract.php](tests/AimeosTestAbstract.php)

</details>



This document explains how to configure and manage multiple shops (multi-tenant setup) within a single Aimeos Laravel installation. The multi-shop capability allows you to run different storefronts with separate catalogs, customers, and configurations while sharing the same codebase and database.

For information about basic installation, see [Installation and Setup](#2) and for database configuration, see [Database Setup](#2.3).

## Overview

Aimeos Laravel supports multi-shop setups out of the box. This feature is useful for:

- Multi-tenant e-commerce platforms
- Companies managing multiple brands
- Marketplaces with different vendors
- Businesses targeting multiple geographic markets with localized shops

In a multi-shop setup, each shop has its own:

- Domain/subdomain
- Product catalog
- Categories
- Customers (optional)
- Content
- Design and templates (optional)

While sharing:

- Codebase
- Database (with separated data)
- Admin interface

```mermaid
flowchart TD
    subgraph "Aimeos Multi-shop Architecture"
        A["Single Aimeos Installation"] --> B["Shared Database"]
        A --> C["Shared Admin Interface"]
        A --> D["Shared Codebase"]
        
        B --> S1[("Site 1\nData")]
        B --> S2[("Site 2\nData")]
        B --> S3[("Site 3\nData")]
        
        S1 --> P1["Products/Categories"]
        S1 --> O1["Orders"]
        S1 --> CU1["Customers"]
        
        S2 --> P2["Products/Categories"]
        S2 --> O2["Orders"]
        S2 --> CU2["Customers"]
        
        S3 --> P3["Products/Categories"]
        S3 --> O3["Orders"]
        S3 --> CU3["Customers"]
    end
```

Sources: [README.md:373-374](), [tests/AimeosTestAbstract.php:50-60]()

## Configuration

### Enabling Multi-shop Support

Multi-shop support is enabled by default in Aimeos. The key configuration is done in your Laravel application's `config/shop.php` file.

The most important settings to configure for a multi-shop setup are:

| Configuration | Description | Default |
|---------------|-------------|---------|
| disableSites | Disable site selector in admin interface | false |
| mshop.locale.site | Default site code | 'default' |
| routes.*.prefix | Route prefixes with {site} placeholder | '{site}/[endpoint]' |

### Site Configuration

Each shop/site in your installation needs a unique site code. The site code is used in URLs and to separate data in the database.

To create a new site, you use the Aimeos setup command with the site parameter:

```bash
php artisan aimeos:setup --site=myshop1
```

This creates the necessary database records for the new site. Repeat for each shop you want to create:

```bash
php artisan aimeos:setup --site=myshop2
```

Sources: [tests/AimeosTestAbstract.php:61]()

## Routing

The route configuration is essential for a multi-shop setup. Aimeos Laravel uses the `{site}` placeholder in route prefixes to direct requests to the correct shop.

### Default Route Configuration for Multiple Sites

```mermaid
flowchart LR
    subgraph "Multi-shop Routing"
        Request["HTTP Request\nexample.com/{site}/..."] --> Router["Laravel Router"]
        Router --> SiteResolver["Site Resolver\n(Context Service)"]
        SiteResolver --> SiteContext["Site-specific Context"]
        SiteContext --> Controller["Aimeos Controller"]
        Controller --> Response["HTTP Response"]
    end
```

The default route configuration for multiple sites looks like this:

| Route Name | Default Prefix | Example URL |
|------------|----------------|-------------|
| jqadm | {site}/jqadm | example.com/myshop1/jqadm |
| graphql | {site}/graphql | example.com/myshop1/graphql |
| jsonadm | {site}/jsonadm | example.com/myshop1/jsonadm |
| jsonapi | {site}/jsonapi | example.com/myshop1/jsonapi |
| account | {site}/profile | example.com/myshop1/profile |
| default | {site}/shop | example.com/myshop1/shop |
| confirm | {site}/shop | example.com/myshop1/shop/confirm |
| update | {site} | example.com/myshop1/update |
| page | {site}/p | example.com/myshop1/p |

You can customize these route prefixes in `config/shop.php`:

```php
'routes' => [
    'account' => ['prefix' => '{site}/profile'],
    'default' => ['prefix' => '{site}/shop'],
    'confirm' => ['prefix' => '{site}/shop'],
    'update' => ['prefix' => '{site}'],
    // ... other routes
]
```

Sources: [tests/AimeosTestAbstract.php:50-60]()

## Context Management

In a multi-shop setup, each shop has its own context, which provides access to shop-specific resources such as configuration, locale, and database records.

### Site Context Initialization

```mermaid
classDiagram
    class ContextManager {
        +get(locale, site): MShopContextIface
        -getSiteItem(site): SiteItem
        -getLocale(locale, site): LocaleItem
    }
    
    class MShopContextIface {
        +setLocale(locale)
        +getLocale(): LocaleItem
        +getI18n(): I18n
        +getConfig(): ConfigIface
    }
    
    class LocaleItem {
        +getSiteId(): string
        +getSiteCode(): string
        +getLanguageId(): string
        +getCurrencyId(): string
    }
    
    class SiteItem {
        +getCode(): string
        +getLabel(): string
        +getStatus(): int
        +getChildren(): array
    }
    
    ContextManager --> MShopContextIface: creates
    MShopContextIface --> LocaleItem: contains
    ContextManager --> SiteItem: uses
```

The context manager creates a separate context for each site, which ensures that:

1. Data operations are limited to the current site
2. Site-specific configurations are applied
3. Correct locale (language, currency) is used

When a request is made to a site-specific URL (e.g., `example.com/myshop1/shop`), the site code is extracted from the URL and used to initialize the correct context.

## Domain Setups

There are two main approaches to setting up multiple shops with different domains:

### 1. Subdirectory Approach

All shops are accessed via the same domain but different paths:

- Shop 1: `example.com/shop1/shop`
- Shop 2: `example.com/shop2/shop`

This is the simplest setup and requires no additional configuration beyond the default route prefixes.

### 2. Domain/Subdomain Approach

Each shop has its own domain or subdomain:

- Shop 1: `shop1.example.com`
- Shop 2: `shop2.example.com`

For this approach, you need to:

1. Configure your web server (Apache/Nginx) to point multiple domains to the same Laravel application
2. Add the domain resolution logic to your Laravel routes

Here's an example of how to modify your Laravel route configuration to support multiple domains:

```php
// In routes/web.php
Route::domain('{site}.example.com')->group(function () {
    Route::get('/', function ($site) {
        return redirect()->route('aimeos_shop_list', ['site' => $site]);
    });
    
    // Other routes...
});
```

## Administration

The Aimeos admin interface allows you to manage all your shops from a single interface.

### Site Selector

By default, the admin interface displays a site selector that allows administrators to switch between shops. You can disable this with the `disableSites` configuration:

```php
// config/shop.php
'disableSites' => false, // Set to true to disable site selector
```

### Permission Control

You can restrict administrators to specific shops by assigning them appropriate permissions. The `super` user has access to all shops, while other users can be limited to specific sites.

To create an admin for a specific site:

```bash
php artisan aimeos:account --admin --site=myshop1 admin@myshop1.com
```

## Shared and Site-specific Resources

When running multiple shops, you need to decide which resources are shared and which are site-specific:

| Resource | Can Be Shared | Can Be Site-specific | Notes |
|----------|---------------|----------------------|-------|
| Products | ✓ | ✓ | Products can be assigned to specific sites |
| Categories | | ✓ | Categories are typically site-specific |
| Customers | ✓ | ✓ | Customers can access multiple shops |
| Orders | | ✓ | Orders are always site-specific |
| Vouchers | | ✓ | Vouchers are site-specific |
| Content | | ✓ | CMS content is site-specific |
| Settings | ✓ | ✓ | Many settings can be configured per site |

## Example Multi-shop Implementation

Here's a simplified sequence of steps to implement a multi-shop setup:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant System as Aimeos System
    participant DB as Database
    
    Dev->>System: Install Aimeos Laravel
    Dev->>DB: Create and configure database
    Dev->>System: Run setup for default site
    Note over Dev,System: php artisan aimeos:setup
    
    Dev->>System: Create additional site 1
    Note over Dev,System: php artisan aimeos:setup --site=shop1
    System->>DB: Create site records for shop1
    
    Dev->>System: Create additional site 2
    Note over Dev,System: php artisan aimeos:setup --site=shop2
    System->>DB: Create site records for shop2
    
    Dev->>System: Configure routes in shop.php
    Note over Dev,System: Ensure {site} placeholder in routes
    
    Dev->>System: Create admin for each site
    Note over Dev,System: php artisan aimeos:account --admin --site=shop1 admin@shop1.com
    
    Dev->>System: Configure web server for domains (optional)
    Note over Dev,System: For domain/subdomain approach
```

Sources: [README.md:372-374](), [tests/AimeosTestAbstract.php:46-61]()

## Conclusion

Aimeos Laravel provides robust multi-shop capabilities that allow you to run multiple e-commerce shops from a single installation. This approach reduces maintenance overhead and allows for efficient management of multiple storefronts.

The key components of a multi-shop setup are:
- Site-specific database records
- Route configuration with site placeholders
- Context management to isolate shop data
- Domain configuration (if using separate domains)
- Permission management for administrators

With these components properly configured, you can create a scalable multi-shop e-commerce platform that meets the needs of complex business requirements.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.coveralls.yml](.coveralls.yml)
- [README.md](README.md)
- [composer.json](composer.json)
- [src/Base/Context.php](src/Base/Context.php)
- [src/Base/Support.php](src/Base/Support.php)
- [src/Base/View.php](src/Base/View.php)
- [src/Command/AccountCommand.php](src/Command/AccountCommand.php)
- [tests/Base/ViewTest.php](tests/Base/ViewTest.php)
- [tests/Command/AccountCommandTest.php](tests/Command/AccountCommandTest.php)

</details>



The Aimeos Laravel e-commerce framework is built on a modular, service-oriented architecture designed for flexibility, extensibility, and performance. This document provides a technical overview of the core architectural components that form the foundation of the Aimeos system, how they interact, and their roles within the larger application structure. For information on specific frontend components, see [Frontend Shop](#4), and for admin interface details, see [Admin Interface](#5).

## Core System Overview

Aimeos follows a layered architecture pattern with clear separation between infrastructure, domain, and presentation layers. The core architecture provides the foundational infrastructure that supports all other components of the system.

```mermaid
graph TD
    subgraph "Core Components"
        Context["Context System"]
        View["View System"]
        Config["Configuration System"] 
        I18n["Internationalization"]
        Support["Support Functions"]
    end
    
    subgraph "Infrastructure Layer"
        DB[(Database Manager)]
        FS[(Filesystem Manager)]
        Cache[(Cache Manager)]
        MQ[(Message Queue)]
        Session[(Session Manager)]
        Mail[(Mail Manager)]
    end
    
    subgraph "Interface Layer"
        Frontend["Frontend Shop Controllers"]
        Admin["Admin Controllers"]
        API["API Controllers"]
    end
    
    Context --> DB
    Context --> FS
    Context --> Cache
    Context --> MQ
    Context --> Session
    Context --> Mail
    
    View --> Context
    Config --> Context
    I18n --> Context
    
    Frontend --> Context
    Frontend --> View
    Admin --> Context
    Admin --> View
    API --> Context
    API --> View

    Support --> Context
```

The diagram illustrates how the Context system serves as the central component that connects all parts of the application together, providing access to infrastructure services and core components.

Sources: [src/Base/Context.php](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/Context.php), [composer.json](https://github.com/aimeos/aimeos-laravel/blob/master/composer.json)

## The Context System

The Context system is the most critical component of the Aimeos architecture. It serves as a service locator that provides access to all necessary resources and services throughout the application.

```mermaid
classDiagram
    class Context {
        -context: MShopContextIface
        -config: Config
        -i18n: I18n
        -locale: Locale
        -session: Session
        +get(boolean, string): MShopContextIface
        -addDataBaseManager()
        -addFilesystemManager()
        -addCache()
        -addLogger()
        -addMailer()
        -addMessageQueueManager()
        -addSession()
        -addNonce()
        -addPassword()
        -addProcess()
        -addToken()
        -addUserGroups()
    }
    
    class MShopContextIface {
        +setConfig()
        +setLocale()
        +setI18n()
        +setSession()
        +setLogger()
        +setDatabaseManager()
        +setFilesystemManager()
        +setMailer()
        +setMessageQueueManager()
        +setCache()
        +setPassword()
        +setProcess()
        +setEditor()
        +setUser()
        +setGroups()
    }
    
    Context --> MShopContextIface : creates and configures
```

The Context system initializes and manages access to essential services:

1. **Database Manager**: Provides access to the database using DBAL for database abstraction
2. **Filesystem Manager**: Manages file operations using Laravel's filesystem
3. **Cache Manager**: Provides caching functionality
4. **Logger**: Handles logging across the application
5. **Mailer**: Integrates with Laravel's mail system
6. **Message Queue Manager**: Manages asynchronous processing
7. **Session**: Manages user session data
8. **User and Groups**: Manages user authentication and authorization

The most important method in the Context class is `get()`, which returns a fully configured context object with access to all these services. This context object is used throughout the application to maintain state and access resources.

Sources: [src/Base/Context.php:64-108](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/Context.php#L64-L108)

### Key Context Components

| Component | Purpose | Laravel Integration |
|-----------|---------|---------------------|
| Database Manager | Handles database connections and queries | Uses Laravel's database connections |
| Filesystem Manager | Manages file operations | Uses Laravel's filesystem |
| Cache | Provides caching for better performance | Can use Laravel's cache drivers |
| Session | Stores user session data | Integrates with Laravel's session |
| Mail | Sends emails | Uses Laravel's mail service |
| Message Queue | Handles asynchronous tasks | Can integrate with Laravel queues |
| User Authentication | Manages user identity | Integrates with Laravel Auth |

Sources: [src/Base/Context.php:111-305](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/Context.php#L111-L305)

## The View System

The View system is responsible for rendering templates and providing helper methods for generating output. It integrates with Laravel's Blade template engine but can also use other template engines.

```mermaid
graph TD
    subgraph "View System"
        View["View Service"]
        Helpers["View Helpers"]
        TemplateEngine["Template Engines"]
    end
    
    subgraph "View Helpers"
        Config["config Helper"]
        Translate["translate Helper"]
        Url["url Helper"]
        Param["param Helper"]
        Csrf["csrf Helper"]
        Access["access Helper"]
        Request["request Helper"]
        Response["response Helper"]
        Session["session Helper"]
        Number["number Helper"]
    end
    
    View --> Helpers
    View --> TemplateEngine
    
    TemplateEngine --> Blade["Blade Engine"]
    
    Context["Context System"] --> View
```

The View class provides a `create()` method that returns a configured view object with all necessary helpers. These helpers provide functionality such as:

1. **Access Control**: Controls what features users can access based on their groups
2. **Configuration**: Provides access to configuration values
3. **CSRF Protection**: Generates and validates CSRF tokens
4. **Number Formatting**: Formats numbers according to locale settings
5. **Request/Response Handling**: Provides access to HTTP request and response objects
6. **Session Management**: Provides access to the user session
7. **Translation**: Handles internationalization
8. **URL Generation**: Generates URLs for routes

The View system is designed to be template-engine agnostic, but it includes special integration with Laravel's Blade templating engine.

Sources: [src/Base/View.php:53-82](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/View.php#L53-L82), [src/Base/View.php:84-290](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/View.php#L84-L290)

## Component Interactions and Request Flow

The following diagram illustrates how components interact during a typical request:

```mermaid
sequenceDiagram
    participant User
    participant LaravelRouter as "Laravel Router"
    participant AimeosController as "Aimeos Controller"
    participant ContextService as "Context Service"
    participant ViewService as "View Service"
    participant Domain as "Domain Logic"
    participant Database as "Database"
    
    User->>LaravelRouter: HTTP Request
    LaravelRouter->>AimeosController: Route Request
    
    AimeosController->>ContextService: get Context
    ContextService->>ContextService: Initialize Services
    ContextService-->>AimeosController: Context Object
    
    AimeosController->>ViewService: create View
    ViewService->>ViewService: Add Helpers
    ViewService-->>AimeosController: View Object
    
    AimeosController->>Domain: Process Request
    Domain->>Database: Query/Update
    Database-->>Domain: Results
    Domain-->>AimeosController: Domain Data
    
    AimeosController->>ViewService: Render Response
    ViewService-->>AimeosController: HTML/JSON
    AimeosController-->>User: HTTP Response
```

This sequence illustrates the crucial role of the Context and View systems in handling requests. The Context service provides access to infrastructure resources like the database, while the View service handles rendering the response.

Sources: [src/Base/Context.php](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/Context.php), [src/Base/View.php](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/View.php)

## Service Provider and Integration with Laravel

Aimeos integrates with Laravel through the `ShopServiceProvider`, which bootstraps the Aimeos services within the Laravel application:

```mermaid
flowchart TD
    LaravelBoot["Laravel Application Boot"]
    ShopServiceProvider["ShopServiceProvider Registration"]
    RegisterServices["Register Aimeos Services"]
    RegisterRoutes["Register Routes"]
    RegisterCommands["Register Commands"]
    RegisterMiddleware["Register Middleware"]
    
    subgraph "Service Registration"
        AimeosService["Aimeos Service"]
        ContextService["Context Service"]
        ViewService["View Service"]
        I18nService["I18n Service"]
        LocaleService["Locale Service"]
        SupportService["Support Service"]
    end
    
    LaravelBoot --> ShopServiceProvider
    ShopServiceProvider --> RegisterServices
    ShopServiceProvider --> RegisterRoutes
    ShopServiceProvider --> RegisterCommands
    ShopServiceProvider --> RegisterMiddleware
    
    RegisterServices --> AimeosService
    RegisterServices --> ContextService
    RegisterServices --> ViewService
    RegisterServices --> I18nService
    RegisterServices --> LocaleService
    RegisterServices --> SupportService
```

The `ShopServiceProvider` is specified in the `composer.json` file under the "laravel.providers" key, which ensures that Laravel registers it automatically.

Sources: [composer.json:53-58](https://github.com/aimeos/aimeos-laravel/blob/master/composer.json#L53-L58)

## System Startup and Bootstrapping Process

When a request comes in, Aimeos follows this bootstrapping process:

1. The Laravel framework initializes
2. The `ShopServiceProvider` is registered (specified in `composer.json`)
3. The provider registers Aimeos services, routes, and commands
4. The appropriate controller handles the request
5. The controller gets a configured Context object from the Context service
6. The controller gets a View object from the View service
7. The controller processes the request using domain logic
8. The View renders the response, which is returned to the user

This process ensures that all necessary services are available and properly configured before any business logic is executed.

Sources: [composer.json](https://github.com/aimeos/aimeos-laravel/blob/master/composer.json), [README.md:287-304](https://github.com/aimeos/aimeos-laravel/blob/master/README.md#L287-L304)

## Authentication and Authorization

Aimeos integrates with Laravel's authentication system and extends it with group-based authorization:

```mermaid
graph TD
    subgraph "Authentication"
        LaravelAuth["Laravel Auth"]
        LaravelGuards["Laravel Guards"]
        UserModel["User Model"]
    end
    
    subgraph "Authorization"
        GateDefine["Gate Definition"]
        SupportClass["Support Class"]
        UserGroups["User Groups"]
    end
    
    LaravelAuth --> LaravelGuards
    LaravelGuards --> UserModel
    
    GateDefine --> SupportClass
    SupportClass --> UserGroups
    
    ContextSystem["Context System"] --> LaravelAuth
    ContextSystem --> UserGroups
```

Authorization is handled through Laravel's Gate facade, which is configured in the `AppServiceProvider` as shown in the README. The `Support` class provides the `checkUserGroup()` method that verifies if a user belongs to specific groups.

Sources: [src/Base/Support.php:49-86](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/Support.php#L49-L86), [README.md:287-304](https://github.com/aimeos/aimeos-laravel/blob/master/README.md#L287-L304)

## Command Line Interface

Aimeos provides several Artisan commands for administrative tasks:

```mermaid
graph TD
    subgraph "Command Line Interface"
        ArtisanCLI["Artisan CLI"]
        SetupCommand["Setup Command"]
        AccountCommand["Account Command"]
        JobsCommand["Jobs Command"]
        ClearCommand["Clear Command"]
    end
    
    ArtisanCLI --> SetupCommand
    ArtisanCLI --> AccountCommand
    ArtisanCLI --> JobsCommand
    ArtisanCLI --> ClearCommand
    
    subgraph "Core Architecture"
        Context["Context System"]
    end
    
    AccountCommand --> Context
    SetupCommand --> Context
    JobsCommand --> Context
    ClearCommand --> Context
```

The `AccountCommand` allows administrators to create user accounts with different permission levels (super user, admin, editor). All commands use the Context system to access resources and services.

Sources: [src/Command/AccountCommand.php](https://github.com/aimeos/aimeos-laravel/blob/master/src/Command/AccountCommand.php), [tests/Command/AccountCommandTest.php](https://github.com/aimeos/aimeos-laravel/blob/master/tests/Command/AccountCommandTest.php)

## Summary

The Aimeos core architecture consists of several interconnected components:

1. **Context System**: Provides access to all infrastructure services
2. **View System**: Handles rendering and provides view helpers
3. **Configuration System**: Manages application settings
4. **Internationalization**: Handles translations and localization
5. **Support Functions**: Provides utility functions and services

These components form the foundation of the Aimeos Laravel e-commerce framework, providing a solid infrastructure for building flexible and powerful e-commerce applications. The modular design allows for extension and customization while maintaining a clear separation of concerns.

For more detailed information on specific components, refer to [Context System](#3.1), [View System](#3.2), [Configuration System](#3.3), and [Internationalization](#3.4).

---

# Page: Context System

# Context System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Base/Context.php](src/Base/Context.php)
- [src/Base/Support.php](src/Base/Support.php)
- [src/Base/View.php](src/Base/View.php)
- [src/Command/AccountCommand.php](src/Command/AccountCommand.php)
- [tests/Command/AccountCommandTest.php](tests/Command/AccountCommandTest.php)

</details>



The Context System is the central infrastructure of the Aimeos Laravel e-commerce framework that provides access to all resources and services required by the application. It acts as a dependency injection container that centralizes the management of crucial components like database connections, filesystem access, caching, sessions, user authentication, and more. 

The Context System bridges the Laravel framework with Aimeos-specific functionality, serving as the backbone that enables all other components to function properly. For information about the View System that works closely with Context, see [View System](#3.2).

## Context System Architecture

The Context System revolves around the `\Aimeos\Shop\Base\Context` class, which is responsible for creating and providing context objects that implement the `\Aimeos\MShop\ContextIface` interface. This context object serves as the central repository of all services and resources.

```mermaid
classDiagram
    class Context {
        -context: MShopContextIface
        -config: Config
        -i18n: I18n
        -locale: Locale
        -session: Store
        +get(locale, type): MShopContextIface
        -addDatabaseManager()
        -addFilesystemManager()
        -addCache()
        -addLogger()
        -addMailer()
        -addMessageQueueManager()
        -addSession()
        -addNonce()
        -addPassword()
        -addProcess()
        -addToken()
        -addUserGroups()
    }
    
    class MShopContextIface {
        +setConfig()
        +setLocale()
        +setI18n()
        +setSession()
        +setLogger()
        +getConfig()
        +getLocale()
        +getI18n()
        +getSession()
        +getLogger()
        +user(): ?CustomerItem
        +groups(): array
    }
    
    class Config {
        +get(type): ConfigIface
    }
    
    class Locale {
        +get(context): LocaleItem
        +getBackend(context, site): LocaleItem
    }
    
    class I18n {
        +get(locales): array
    }
    
    Context --> MShopContextIface: creates
    Context --> Config: uses
    Context --> Locale: uses
    Context --> I18n: uses
    
    MShopContextIface --> Config: contains
    MShopContextIface --> Locale: contains
    MShopContextIface --> I18n: contains
```

Sources: [src/Base/Context.php:19-62](), [src/Base/Context.php:71-108]()

## Context Initialization and Configuration

When a context object is requested via the `get()` method, the Context class creates an instance of `\Aimeos\MShop\Context` and configures it with various services and managers. The initialization process follows a specific sequence to ensure all dependencies are properly set up.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Context as "Context Class"
    participant MContext as "MShop Context"
    participant Config
    participant Locale
    participant I18n
    
    App->>Context: get(true, "frontend")
    Context->>Config: get("frontend")
    Config-->>Context: ConfigInterface
    
    alt Context not initialized
        Context->>MContext: new Context()
        Context->>MContext: setConfig(config)
        Context->>MContext: addDatabaseManager()
        Context->>MContext: addFilesystemManager()
        Context->>MContext: addMessageQueueManager()
        Context->>MContext: addLogger()
        Context->>MContext: addCache()
        Context->>MContext: addMailer()
        Context->>MContext: addNonce()
        Context->>MContext: addPassword()
        Context->>MContext: addProcess()
        Context->>MContext: addSession()
        Context->>MContext: addToken()
        Context->>MContext: addUserGroups()
    end
    
    Context->>MContext: setConfig(config)
    
    alt locale parameter is true
        Context->>Locale: get(context)
        Locale-->>Context: LocaleItem
        Context->>MContext: setLocale(localeItem)
        Context->>I18n: get([localeItem.getLanguageId()])
        I18n-->>Context: TranslationInterface[]
        Context->>MContext: setI18n(i18n)
        Context->>Config: apply(localeItem.getSiteItem().getConfig())
    end
    
    Context-->>App: MShopContextIface
```

Sources: [src/Base/Context.php:71-108]()

## Core Components Added to Context

The Context System adds several essential components to the context object. Each component is added through a dedicated method:

### Database Manager

Provides access to database connections using DBAL:

```php
$dbm = new \Aimeos\Base\DB\Manager\Standard($context->config()->get('resource'), 'DBAL');
$context->setDatabaseManager($dbm);
```

Sources: [src/Base/Context.php:131-136]()

### Filesystem Manager

Integrates with Laravel's filesystem to provide access to files:

```php
$fs = new \Aimeos\Base\Filesystem\Manager\Laravel(app('filesystem'), $config, storage_path('aimeos'));
$context->setFilesystemManager($fs);
```

Sources: [src/Base/Context.php:145-151]()

### Cache

Provides caching functionality:

```php
$cache = \Aimeos\MAdmin::create($context, 'cache')->getCache();
$context->setCache($cache);
```

Sources: [src/Base/Context.php:117-122]()

### Session Management

Adapts Laravel's session to Aimeos interfaces:

```php
$session = new \Aimeos\Base\Session\Laravel($this->session);
$context->setSession($session);
```

Sources: [src/Base/Context.php:246-251]()

### User Authentication and Groups

Integrates with Laravel's authentication system to determine the current user and their access rights:

```mermaid
flowchart TD
    A["addUserGroups()"] --> B{"User authenticated?"}
    B -->|Yes| C["Set user callback"]
    B -->|No| F["Set editor to IP address"]
    C --> D["Set groups callback"]
    D --> E["Set editor to email or IP"]
    E --> G["Return context"]
    F --> G
```

This component:
1. Determines which authentication guard to use based on the current route
2. If a user is authenticated, sets callbacks to lazily load the user and their groups
3. Sets the editor name (for audit logs) to either the user's email or IP address

Sources: [src/Base/Context.php:276-305]()

## Context Usage in Commands

The Context System is used extensively throughout the framework, including in the command-line tools. For example, the `AccountCommand` creates or updates user accounts:

```mermaid
sequenceDiagram
    participant Command as "AccountCommand"
    participant ContextSvc as "Context Service"
    participant Context as "Context Object"
    participant MShop as "MShop Factories"
    
    Command->>ContextSvc: getLaravel()->make('aimeos.context')
    ContextSvc->>Context: get(false, 'command')
    Context-->>Command: context
    
    Command->>Context: setEditor('aimeos:account')
    
    Command->>MShop: create(context, 'locale')
    MShop-->>Command: localeManager
    Command->>MShop: bootstrap(site, '', '', false, null, true)
    MShop-->>Command: localeItem
    
    Command->>Context: setLocale(localeItem)
    
    Command->>MShop: create(context, 'customer')
    MShop-->>Command: customerManager
    
    alt Customer exists
        Command->>MShop: find(email)
        MShop-->>Command: customerItem
    else Customer does not exist
        Command->>MShop: create()
        MShop-->>Command: customerItem
    end
    
    Command->>MShop: save(customerItem)
```

Sources: [src/Command/AccountCommand.php:47-85](), [tests/Command/AccountCommandTest.php:5-23]()

## Context and View System Integration

The Context System integrates closely with the View System ([View System](#3.2)), as views require access to many of the same resources. The View class uses the context to create view objects and add various helpers:

```php
public function create(\Aimeos\MShop\ContextIface $context, array $templatePaths,
    string $locale = null) : \Aimeos\Base\View\Iface
{
    // Create view object
    $engine = new \Aimeos\Base\View\Engine\Blade(app('Illuminate\Contracts\View\Factory'));
    $view = new \Aimeos\Base\View\Standard($templatePaths, array('.blade.php' => $engine));

    // Get resources from context
    $config = $context->config();
    $session = $context->session();

    // Add various helpers
    $this->addCsrf($view);
    $this->addAccess($view, $context);
    $this->addConfig($view, $config);
    $this->addNumber($view, $config, $locale);
    $this->addParam($view);
    $this->addRequest($view);
    $this->addResponse($view);
    $this->addSession($view, $session);
    $this->addTranslate($view, $locale);
    $this->addUrl($view);

    return $view;
}
```

Sources: [src/Base/View.php:61-82]()

## Support Utilities Using Context

The Support class, which provides utility functions, depends on the Context System to perform tasks such as checking user group membership:

```php
public function checkUserGroup(\Illuminate\Foundation\Auth\User $user, $groupcodes) : bool
{
    // Check cache first
    $groups = (is_array($groupcodes) ? implode(',', $groupcodes) : $groupcodes);
    if (isset($this->access[$user->id][$groups])) {
        return $this->access[$user->id][$groups];
    }

    // Get context and set locale
    $context = $this->context->get(false);
    $siteid = current(array_reverse(explode('.', trim($user->siteid, '.'))));
    
    // Determine site
    if ($siteid) {
        $site = \Aimeos\MShop::create($context, 'locale/site')->get($siteid)->getCode();
    } else {
        $site = config('shop.mshop.locale.site', 'default');
    }
    
    // Check permissions
    $site = (Route::current() ? Route::input('site', Request::get('site', $site)) : $site);
    $context->setLocale($this->locale->getBackend($context, $site));
    
    // Check group membership in site hierarchy
    foreach (array_reverse($context->locale()->getSitePath()) as $siteid) {
        if ($user->siteid === '' || $user->siteid === $siteid) {
            $this->access[$user->id][$groups] = $this->checkGroups($context, $user->id, $groupcodes);
        }
    }
    
    return $this->access[$user->id][$groups];
}
```

Sources: [src/Base/Support.php:56-86]()

## Best Practices for Using the Context System

When working with the Aimeos Laravel framework, follow these best practices for using the Context System:

1. **Obtain context objects through dependency injection** rather than creating them directly.

2. **Always set the editor name** when making changes that should be tracked:
   ```php
   $context->setEditor('component-name');
   ```

3. **Set the locale when needed** to ensure proper site-specific behavior:
   ```php
   $localeItem = $localeManager->bootstrap($site);
   $context->setLocale($localeItem);
   ```

4. **Use MShop factories** to create managers with the context:
   ```php
   $manager = \Aimeos\MShop::create($context, 'customer');
   ```

5. **Use lazy-loading callbacks** for expensive operations:
   ```php
   $context->setUser(function() use ($context, $userid) {
       return \Aimeos\MShop::create($context, 'customer')->get($userid);
   });
   ```

## Summary

The Context System is the backbone of the Aimeos Laravel e-commerce framework, providing centralized access to all resources and services needed by the application. It bridges Laravel functionality with Aimeos components, ensuring consistent access to databases, file storage, caching, sessions, and user authentication throughout the framework.

By creating and configuring context objects, the system enables all other components of the framework to function properly while maintaining separation of concerns and promoting dependency injection as a design pattern.

Sources: [src/Base/Context.php](), [src/Base/Support.php](), [src/Base/View.php](), [src/Command/AccountCommand.php]()

---

# Page: View System

# View System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers.php](src/helpers.php)
- [tests/Base/ViewTest.php](tests/Base/ViewTest.php)

</details>



The View System in Aimeos Laravel is responsible for rendering templates and handling the presentation layer of the e-commerce framework. It provides a flexible and extensible interface for generating HTML, JSON, and other output formats while maintaining separation between business logic and presentation. For information about configuration management, see [Configuration System](#3.3).

## Overview and Purpose

The View System serves as a bridge between controllers and templates, providing:

1. A consistent interface for template rendering
2. Support for multiple output formats
3. Integration with Laravel Blade templates
4. Internationalization support
5. Access to helper functions for common view operations

```mermaid
graph TD
    subgraph "View System Architecture"
        ViewService["View Service"]
        ViewFactory["View Factory"]
        ViewObject["View Object (Aimeos\\Base\\View\\Iface)"]
        ViewHelpers["View Helpers"]
    end
    
    subgraph "External Dependencies"
        Context["Context System"]
        I18n["Internationalization"]
        Config["Configuration"]
        Support["Support Utilities"]
    end
    
    subgraph "Consumers"
        FrontendControllers["Frontend Controllers"]
        AdminControllers["Admin Controllers"]
        APIControllers["API Controllers"]
    end
    
    ViewService --> ViewFactory
    ViewFactory --> ViewObject
    ViewObject --> ViewHelpers
    
    Context --> ViewService
    I18n --> ViewService
    Config --> ViewService
    Support --> ViewService
    
    FrontendControllers --> ViewService
    AdminControllers --> ViewService
    APIControllers --> ViewService
```

Sources: [tests/Base/ViewTest.php:22-24]()

## View Service and Factory

The View System is implemented as a service that creates view objects for controllers and other components. The core class responsible for this is `\Aimeos\Shop\Base\View`, which acts as a factory for view objects.

### View Service Structure

```mermaid
classDiagram
    class ViewService {
        -config: ConfigRepository
        -i18n: I18nInterface
        -support: SupportInterface
        +create(context, paths): ViewInterface
        -getTranslations(context, locale): array
        -addAccess(view, context): void
    }
    
    class ViewInterface {
        +assign(name, value): ViewInterface
        +render(template): string
        +addHelper(name, object): ViewInterface
    }
    
    class ConfigRepository {
        +get(key, default): mixed
    }
    
    class I18nInterface {
        +getTranslations(locale): array
    }
    
    class SupportInterface {
        +getAimeos(): Aimeos
    }
    
    ViewService --> ViewInterface: creates
    ViewService --> ConfigRepository: uses
    ViewService --> I18nInterface: uses
    ViewService --> SupportInterface: uses
```

Sources: [tests/Base/ViewTest.php:9-22]()

### View Creation Process

The View System follows a factory pattern, where the `\Aimeos\Shop\Base\View` class instantiates view objects through its `create()` method:

```mermaid
sequenceDiagram
    participant Controller as Controller
    participant ViewService as View Service
    participant Context as Context Service
    participant I18n as I18n Service
    participant ViewObject as View Object
    
    Controller->>ViewService: create(context, paths)
    ViewService->>Context: getConfig()
    Context-->>ViewService: config object
    ViewService->>Context: getI18n()
    Context-->>ViewService: i18n object
    ViewService->>I18n: getTranslations(locale)
    I18n-->>ViewService: translation array
    ViewService->>ViewObject: new View()
    ViewService->>ViewObject: addHelpers()
    ViewService->>ViewObject: addData()
    ViewService-->>Controller: view object
```

Sources: [tests/Base/ViewTest.php:22-24]()

## Core View Object

The view object implements the `\Aimeos\Base\View\Iface` interface and provides methods for assigning variables, rendering templates, and managing view helpers.

### View Object Capabilities

- Assigning variables to templates
- Rendering template files
- Managing and accessing view helpers
- Supporting method chaining for fluent interfaces
- Handling different output formats

### View Creation Example

From the test file, we can see a basic example of view creation:

```php
$context = new \Aimeos\MShop\Context();
$context->setConfig(new \Aimeos\Base\Config\PHPArray());
$context->setSession(new \Aimeos\Base\Session\None());

$object = new \Aimeos\Shop\Base\View($config, $i18n, $support);
$view = $object->create($context, array());
```

This creates a view object with default settings.

Sources: [tests/Base/ViewTest.php:18-24]()

## Integration with Internationalization

The View System integrates with the Internationalization system to provide translation capabilities within templates. This allows templates to display content in multiple languages based on user preferences.

```mermaid
graph TD
    subgraph "View System"
        View["View Object"]
        TransHelper["Translation Helper"]
    end
    
    subgraph "Internationalization System"
        I18n["I18n Service"]
        Translations["Translation Repository"]
        Locales["Locale Management"]
    end
    
    View --> TransHelper
    TransHelper --> I18n
    I18n --> Translations
    I18n --> Locales
    
    subgraph "Helper Functions"
        aitrans["aitrans()"]
        aitransplural["aitransplural()"]
    end
    
    aitrans --> I18n
    aitransplural --> I18n
```

Sources: [src/helpers.php:51-90]()

### Translation Helper Functions

The View System provides helper functions for translations that can be used within templates:

- `aitrans()`: Translates a single message
- `aitransplural()`: Translates messages based on pluralization rules

Example usage in templates:

```php
<?= aitrans('Product', [], 'client') ?>
<?= aitransplural('One product', '%1$d products', $count, [$count], 'client') ?>
```

Sources: [src/helpers.php:51-90]()

## View Helpers

View helpers are specialized objects that provide functionality to templates. They encapsulate complex logic and provide a simple interface for use in templates.

### Common View Helpers

```mermaid
classDiagram
    class ViewInterface {
        +addHelper(name, object): ViewInterface
        +get(name): HelperInterface
    }
    
    class HelperInterface {
        +transform(): mixed
    }
    
    class UrlHelper {
        +transform(route, params, absolute): string
    }
    
    class TranslateHelper {
        +transform(singular, plural, number, params, domain): string
    }
    
    class FormatHelper {
        +transform(value, type): string
    }
    
    class ConfigHelper {
        +transform(key, default): mixed
    }
    
    ViewInterface --> HelperInterface: uses
    HelperInterface <|-- UrlHelper: implements
    HelperInterface <|-- TranslateHelper: implements
    HelperInterface <|-- FormatHelper: implements
    HelperInterface <|-- ConfigHelper: implements
```

Sources: [src/helpers.php:9-90]()

### URL Generation in Views

The View System includes URL generation capabilities through the `airoute()` helper function, which allows templates to generate URLs while maintaining site, locale, and currency information:

```php
$url = airoute('aimeos_shop_basket', ['site' => 'default']);
```

This function builds upon Laravel's route system while preserving contextual information.

Sources: [src/helpers.php:9-32]()

## Integration with Laravel

The View System integrates with Laravel's view system, allowing Aimeos templates to be used alongside Laravel Blade templates.

```mermaid
graph TD
    subgraph "Laravel Components"
        LaravelView["Laravel View System"]
        Blade["Blade Templating"]
        LaravelRouting["Laravel Routing"]
    end
    
    subgraph "Aimeos View System"
        AimeosView["Aimeos View Service"]
        ViewObject["View Object"]
        ViewHelpers["View Helpers"]
    end
    
    subgraph "Controllers"
        FrontendCtrl["Frontend Controllers"]
        AdminCtrl["Admin Controllers"]
    end
    
    FrontendCtrl --> AimeosView
    FrontendCtrl --> LaravelView
    AdminCtrl --> AimeosView
    AdminCtrl --> LaravelView
    
    AimeosView --> ViewObject
    ViewObject --> ViewHelpers
    
    AimeosView --> LaravelView: "integrates with"
    ViewHelpers --> LaravelRouting: "uses for URL generation"
    LaravelView --> Blade
```

Sources: [src/helpers.php:9-32]()

## Best Practices for Using the View System

When working with the Aimeos View System, consider the following best practices:

1. **Use the Factory Pattern**: Always obtain view objects through the View service rather than creating them directly.

2. **Leverage Helper Functions**: Use the provided helper functions for common operations like translation and URL generation.

3. **Maintain Separation of Concerns**: Keep business logic in controllers and managers, using views only for presentation.

4. **Use Context for Shared Resources**: Access shared resources through the context object rather than recreating them.

## Summary

The View System is a central component of the Aimeos Laravel framework, providing a flexible and extensible interface for template rendering. It integrates with Laravel's view system while offering additional capabilities specific to e-commerce needs, such as internationalization, URL generation, and access to configuration settings.

By leveraging the View System effectively, developers can create rich and dynamic user interfaces for both the frontend shop and administrative interfaces while maintaining clean separation between business logic and presentation.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/default.php](config/default.php)
- [src/Base/Aimeos.php](src/Base/Aimeos.php)
- [src/Base/Config.php](src/Base/Config.php)
- [src/Base/I18n.php](src/Base/I18n.php)
- [src/Base/Locale.php](src/Base/Locale.php)
- [tests/AimeosTestAbstract.php](tests/AimeosTestAbstract.php)
- [tests/Base/ConfigTest.php](tests/Base/ConfigTest.php)
- [tests/Base/I18nTest.php](tests/Base/I18nTest.php)

</details>



This document details the configuration system in the Aimeos Laravel e-commerce framework. It explains how configuration values are organized, loaded, and accessed throughout the application. For information about setting up internationalization, see [Internationalization](#3.4).

## Overview

The Aimeos configuration system provides a flexible way to manage settings across the e-commerce platform. It combines Laravel's configuration capabilities with Aimeos-specific configuration handling to offer a layered approach to configuration management.

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        A["Laravel config/shop.php"]
        B["Aimeos default.php"]
        C["Extension configs"]
        D["Runtime overrides"]
    end

    subgraph "Configuration Manager"
        E["Aimeos\Shop\Base\Config"]
        F["get(type)"]
    end

    subgraph "Configuration Decorators"
        G["Memory Decorator"]
        H["APC Decorator"]
    end

    subgraph "Config Interface"
        I["Aimeos\Base\Config\Iface"]
    end

    A --> E
    B --> E
    C --> E
    D --> G

    E --> F
    F --> G
    G --> H
    H --> I

    I --> J["Application Components"]
```

Sources: [src/Base/Config.php:1-75](), [config/default.php:1-294]()

## Configuration Architecture

The configuration system is built around several key components that work together to provide configuration values to all parts of the application.

### Core Components

```mermaid
classDiagram
    class Config {
        -objects: array
        -aimeos: Aimeos
        -config: Repository
        +__construct(config, aimeos)
        +get(type): ConfigIface
    }
    
    class ConfigIface {
        <<interface>>
        +get(key, default)
        +set(key, value)
    }
    
    class PHPArray {
        +__construct(file, paths)
    }
    
    class MemoryDecorator {
        +__construct(config, values)
    }
    
    class APCDecorator {
        +__construct(config, prefix)
    }
    
    Config --> ConfigIface: creates
    PHPArray ..|> ConfigIface: implements
    MemoryDecorator ..|> ConfigIface: implements
    APCDecorator ..|> ConfigIface: implements
    
    MemoryDecorator o-- ConfigIface: decorates
    APCDecorator o-- ConfigIface: decorates
```

Sources: [src/Base/Config.php:14-74]()

The configuration system uses the Decorator pattern to layer different configuration sources. The base configuration comes from PHP arrays, which can be decorated with in-memory overrides and APC caching for performance.

## Configuration Flow

The following sequence diagram illustrates how configuration is loaded and accessed in the application:

```mermaid
sequenceDiagram
    participant A as "Application Code"
    participant S as "Shop Service Provider"
    participant C as "Config Service"
    participant D as "default.php"
    participant L as "Laravel Config"
    participant M as "Memory Decorator"
    participant APC as "APC Decorator (optional)"
    
    A->>S: Request configuration
    S->>C: get(type)
    C->>C: Check if config exists for type
    C->>D: Load default config
    C->>L: Get shop.apc_enabled
    alt APC Enabled
        C->>APC: Create APC decorator
        APC->>M: Decorate with Memory
    else APC Disabled
        C->>M: Create Memory decorator
    end
    C->>L: Get shop.[type] config
    alt Type-specific config exists
        C->>M: Add type-specific config
    end
    C->>A: Return configured instance
```

Sources: [src/Base/Config.php:51-74]()

## Configuration Sources

The Aimeos configuration system uses multiple sources of configuration, which are combined in a specific order:

1. **Base Configuration**: Loaded from the framework's default.php file 
2. **Extension Configuration**: Loaded from Aimeos extensions
3. **Laravel Configuration**: Settings from Laravel's config/shop.php 
4. **Type-Specific Configuration**: Additional settings for specific types (frontend/backend)

### Default Configuration

The default configuration is defined in `config/default.php` and provides base settings for all aspects of the system, including:

- Client HTML templates and URLs
- Admin interface settings
- Controller configurations
- Shop settings

Sources: [config/default.php:1-294]()

### Configuration Structure

| Configuration Section | Purpose | Example Keys |
|----------------------|---------|-------------|
| `apc_*` | APC cache settings | `apc_enabled`, `apc_prefix` |
| `page` | Page component definitions | `account-index`, `basket-index`, `catalog-detail` |
| `admin` | Admin interface configuration | `graphql.url`, `jqadm.url` |
| `client` | Frontend client configuration | `html.account`, `html.catalog` |
| `controller` | Controller configuration | `jobs.to-email` |
| `mshop` | Shop configuration | `customer.manager`, `index.manager` |

Sources: [config/default.php:10-293]()

## The Config Service

The `Aimeos\Shop\Base\Config` class is the central service for managing configuration in the framework.

```php
// Example usage of Config service
$config = app('aimeos.config')->get('frontend');
$value = $config->get('key', 'default');
```

### Key Methods

- **get(string $type = 'frontend')**: Returns a configured instance of `\Aimeos\Base\Config\Iface`
- The returned config object allows retrieving values with `get($key, $default)`

Sources: [src/Base/Config.php:51-74]()

## Integration with Other Systems

### Context System

The Configuration service is a key component of the Context system, which provides all necessary resources to components throughout the application.

```mermaid
graph TD
    subgraph "Context System"
        Context["Context"]
        DBManager["Database Manager"]
        FSManager["Filesystem Manager"]
        Session["Session"]
        Cache["Cache"]
        Logger["Logger"]
        Mailer["Mailer"]
        MQManager["Message Queue"]
    end
    
    subgraph "Configuration System"
        ConfigService["Config Service"]
        ConfigObject["Config Object"]
    end
    
    Context --> ConfigService
    ConfigService --> ConfigObject
    Context --> DBManager
    Context --> FSManager
    Context --> Session
    Context --> Cache
    Context --> Logger
    Context --> Mailer
    Context --> MQManager
    
    ConfigObject --> DBManager
    ConfigObject --> FSManager
    ConfigObject --> Cache
```

Sources: [src/Base/Config.php:1-75](), [tests/AimeosTestAbstract.php:5-76]()

### Internationalization

The configuration system also provides settings for the internationalization system, including language settings and translation paths.

```mermaid
graph LR
    subgraph "Configuration"
        Config["Config Service"]
        APCSetting["shop.apc_enabled"]
        PrefixSetting["shop.apc_prefix"]
        I18nSettings["shop.i18n.[language]"]
    end
    
    subgraph "Internationalization"
        I18n["I18n Service"]
        Gettext["Translation\Gettext"]
        APCDecorator["Translation\Decorator\APC"]
        MemoryDecorator["Translation\Decorator\Memory"]
    end
    
    Config --> I18n
    I18n --> Gettext
    APCSetting --> I18n
    PrefixSetting --> I18n
    I18nSettings --> I18n
    I18n --> APCDecorator
    I18n --> MemoryDecorator
```

Sources: [src/Base/I18n.php:1-75](), [tests/Base/I18nTest.php:1-24]()

## Configuration in Tests

The test environment demonstrates how to set up configuration for different components of the system:

```php
// Example test configuration setup
$app['config']->set('shop.resource.db', [
    'adapter' => 'mysql',
    'host' => env('DB_HOST', '127.0.0.1'),
    'database' => env('DB_DATABASE', 'laravel'),
    'username' => env('DB_USERNAME', 'aimeos'),
    'password' => env('DB_PASSWORD', 'aimeos'),
    'stmt' => ["SET SESSION sort_buffer_size=2097144; SET SESSION sql_mode='ANSI'; SET NAMES 'utf8'"],
    'opt-persistent' => 0,
    'limit' => 3,
]);
```

Sources: [tests/AimeosTestAbstract.php:24-37]()

## Best Practices

1. **Use the Config Service**: Always use the Config service to access configuration values instead of accessing them directly
2. **Layer Configuration**: Use the layered approach to override configuration (default → extension → Laravel → memory)
3. **Cache When Appropriate**: Enable APC caching in production for better performance
4. **Type-Specific Configuration**: Use different configuration types (frontend/backend) to separate concerns

## Summary

The Aimeos Configuration System provides a flexible and efficient way to manage settings across the e-commerce platform. By combining Laravel's configuration capabilities with Aimeos-specific handling, it creates a layered approach that allows for proper separation of concerns and effective configuration management.

Sources: [src/Base/Config.php:1-75](), [config/default.php:1-294](), [tests/Base/ConfigTest.php:1-20]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers.php](src/helpers.php)
- [tests/Base/ConfigTest.php](tests/Base/ConfigTest.php)
- [tests/Base/I18nTest.php](tests/Base/I18nTest.php)

</details>



This document provides a comprehensive guide to the internationalization (i18n) system in Aimeos Laravel. It covers how multilingual support is implemented, configured, and used throughout the e-commerce framework. For information on locale-specific configurations, see [Configuration System](#3.3).

## Overview

The internationalization system in Aimeos allows your e-commerce site to operate in multiple languages simultaneously, supporting content translation, currency formatting, and locale-specific configurations. The system integrates with Laravel's localization features while providing additional e-commerce specific functionality.

```mermaid
graph TD
    subgraph "Internationalization System"
        I18n["I18n Service"]
        TranslationHelpers["Translation Helpers"]
        LocaleSystem["Locale System"]
    end
    
    subgraph "Core Architecture"
        Context["Context System"]
        Config["Configuration"]
        View["View System"]
    end
    
    subgraph "Implementation"
        Templates["Templates"]
        Controllers["Controllers"]
        APIs["API Endpoints"]
    end
    
    I18n <--> Context
    I18n <--> Config
    LocaleSystem <--> I18n
    TranslationHelpers --> I18n
    
    View --> I18n
    Templates --> I18n
    Controllers --> TranslationHelpers
    APIs --> TranslationHelpers
```

Sources: [src/helpers.php](). [tests/Base/I18nTest.php]()

## Core I18n Service

The I18n service is responsible for providing translation capabilities throughout the Aimeos system. It is initialized as part of the Context system and makes translations available to all components that need them.

### Architecture

```mermaid
classDiagram
    class I18nService {
        +get(array locales): array~TranslationIface~
    }
    
    class TranslationIface {
        +dt(domain, string): string
        +dn(domain, singular, plural, number): string
    }
    
    class ContextManager {
        +i18n(locale): TranslationIface
    }
    
    class TranslationHelpers {
        +aitrans(singular, params, domain, locale): string
        +aitransplural(singular, plural, number, params, domain, locale): string
    }
    
    I18nService --> TranslationIface: creates
    ContextManager --> TranslationIface: provides
    TranslationHelpers --> ContextManager: uses
```

Sources: [src/helpers.php:51-90](). [tests/Base/I18nTest.php:5-22]()

The I18n service operates by:

1. Loading translation files based on configured locales
2. Providing translation functions through the TranslationIface
3. Making translations accessible via the Context system
4. Offering helper functions for simplified usage in controllers and templates

## Configuration

Internationalization is configured in the Laravel configuration files. The system supports both Laravel's translation mechanism and Aimeos-specific translations.

### Language Configuration

The available languages are configured in the shop configuration. Aimeos can load translations from multiple sources:

1. Laravel translation files
2. Aimeos core translation files
3. Custom translation files

The system prioritizes translations in the following order:
- Custom translations
- Laravel translations
- Aimeos core translations

### Locale Selection

The locale is typically determined through:
- URL parameters (e.g., /en/shop)
- User preferences in their account
- Browser language settings
- Default locale configuration

```mermaid
flowchart TD
    A["Request"] --> B{"URL has locale?"}
    B -->|Yes| C["Use URL locale"]
    B -->|No| D{"User has preference?"}
    D -->|Yes| E["Use user preference"]
    D -->|No| F{"Browser locale available?"}
    F -->|Yes| G["Use browser locale"]
    F -->|No| H["Use default locale"]
    
    C --> Z["Apply locale to context"]
    E --> Z
    G --> Z
    H --> Z
```

Sources: [src/helpers.php:19-31]()

## Translation Helpers

Aimeos provides helper functions to simplify translation in controllers and templates:

### aitrans

The `aitrans()` function translates a single string:

```php
aitrans(
    'string to translate',    // String to translate
    ['param1', 'param2'],     // Optional parameters for placeholders
    'client',                 // Translation domain (default: 'client')
    'en'                      // Optional locale code
);
```

Sources: [src/helpers.php:51-68]()

### aitransplural

The `aitransplural()` function handles plural forms based on a count:

```php
aitransplural(
    'One item',               // Singular form
    'Many items',             // Plural form
    $count,                   // Number to determine form
    ['param1', 'param2'],     // Optional parameters
    'client',                 // Translation domain
    'en'                      // Optional locale code
);
```

Sources: [src/helpers.php:70-90]()

Both functions retrieve the i18n object from the Aimeos context and use it to translate the strings.

## Translation Process Flow

The following diagram illustrates how translations are processed in the Aimeos system:

```mermaid
sequenceDiagram
    participant View as Template/Controller
    participant Helper as Helper Functions
    participant Context as Context System
    participant I18n as I18n Service
    participant TransFiles as Translation Files
    
    View->>Helper: Call aitrans()/aitransplural()
    Helper->>Context: Get i18n object for locale
    Context->>I18n: Request translation
    I18n->>TransFiles: Load translation strings
    TransFiles-->>I18n: Return translations
    I18n-->>Context: Provide translation
    Context-->>Helper: Return translated string
    Helper-->>View: Return formatted string with parameters
```

Sources: [src/helpers.php:51-90]()

## Using Internationalization

### In Controllers

In controllers, you can use the helper functions directly:

```php
public function someAction()
{
    $translatedText = aitrans('Welcome to our shop');
    $itemCount = 5;
    $itemText = aitransplural('One product', '%1$d products', $itemCount, [$itemCount]);
    
    // Use translated text...
}
```

### In Templates

In Blade templates, you can use the helper functions the same way:

```blade
<h1>{{ aitrans('Welcome to our shop') }}</h1>
<p>{{ aitransplural('One item', '%1$d items', $count, [$count]) }}</p>
```

### Direct Access via Context

For more advanced usage, you can access the i18n object directly from the context:

```php
$context = app('aimeos.context')->get();
$i18n = $context->i18n(); // Gets i18n for current locale
$i18n = $context->i18n('de'); // Gets i18n for specific locale

$translated = $i18n->dt('client', 'Text to translate');
```

## Locale-aware URL Generation

Aimeos provides the `airoute()` helper function to generate URLs that maintain the current locale:

```php
$url = airoute('route.name', ['param' => 'value']);
```

This function automatically adds the current locale, site, and currency parameters to the URL.

Sources: [src/helpers.php:9-32]()

## Best Practices

1. **Use Translation Domains**: Organize translations into domains ('client', 'admin', etc.)
2. **Avoid String Concatenation**: Use placeholders instead
3. **Provide Context for Translators**: Use comments in translation files
4. **Use Plural Forms**: Always use aitransplural() for countable items
5. **Test with RTL Languages**: Ensure your layout works with right-to-left languages

## Extending the Translation System

To add custom translations:

1. Create translation files in Laravel's resources/lang directory
2. Add translations to Aimeos extensions in their appropriate i18n directories
3. Use Laravel's localization features alongside Aimeos

## Common Challenges

| Challenge | Solution |
|-----------|----------|
| Missing translations | Check domain and locale parameters |
| Translation not showing up | Verify translation files are loaded correctly |
| Wrong plural forms | Ensure correct plural forms for the language |
| Performance issues | Use translation caching |
| RTL display problems | Test with direction: rtl CSS property |

## Related Pages

- [Configuration System](#3.3) - For configuration-related internationalization settings
- [View System](#3.2) - For information on how views use internationalization
- [Context System](#3.1) - For details on how i18n integrates with the context

---

# Page: Frontend Shop

# Frontend Shop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Controller/AccountControllerTest.php](tests/Controller/AccountControllerTest.php)
- [tests/Controller/AdminControllerTest.php](tests/Controller/AdminControllerTest.php)
- [tests/Controller/BasketControllerTest.php](tests/Controller/BasketControllerTest.php)
- [tests/Controller/CatalogControllerTest.php](tests/Controller/CatalogControllerTest.php)
- [tests/Controller/CheckoutControllerTest.php](tests/Controller/CheckoutControllerTest.php)
- [tests/Controller/PageControllerTest.php](tests/Controller/PageControllerTest.php)
- [views/account/index.blade.php](views/account/index.blade.php)
- [views/base.blade.php](views/base.blade.php)
- [views/basket/index.blade.php](views/basket/index.blade.php)
- [views/catalog/detail.blade.php](views/catalog/detail.blade.php)
- [views/catalog/home.blade.php](views/catalog/home.blade.php)
- [views/catalog/list.blade.php](views/catalog/list.blade.php)
- [views/catalog/session.blade.php](views/catalog/session.blade.php)
- [views/catalog/tree.blade.php](views/catalog/tree.blade.php)
- [views/checkout/confirm.blade.php](views/checkout/confirm.blade.php)
- [views/checkout/index.blade.php](views/checkout/index.blade.php)
- [views/page/index.blade.php](views/page/index.blade.php)

</details>



The Frontend Shop is the customer-facing portion of the Aimeos Laravel e-commerce framework that manages all shopper interactions with the store. This system provides the essential functionality for browsing products, searching, managing shopping carts, checking out, and handling user accounts.

For information about the administrative backend interface, see [Admin Interface](#5).

## Overview

The Frontend Shop consists of five main controllers that handle different aspects of the shopping experience, each with associated views and components:

1. **Catalog Controller** - Product browsing, searching, and display
2. **Basket Controller** - Shopping cart management
3. **Checkout Controller** - Order processing
4. **Account Controller** - User profile and order history
5. **Page Controller** - CMS content pages

These controllers work with Blade templates and specialized Aimeos components to create a complete shopping experience.

Sources: [tests/Controller/CatalogControllerTest.php:1-87](), [tests/Controller/BasketControllerTest.php:1-15](), [tests/Controller/CheckoutControllerTest.php:1-35](), [tests/Controller/AccountControllerTest.php:1-24](), [tests/Controller/PageControllerTest.php:1-13]()

## Frontend Shop Architecture

### Controller-View Structure

The Frontend Shop follows a consistent structure where controllers provide actions that render specific views, which in turn include various components.

```mermaid
graph TD
    subgraph "Frontend Shop"
        subgraph "Controllers"
            CatalogCtrl["CatalogController"]
            BasketCtrl["BasketController"]
            CheckoutCtrl["CheckoutController"]
            AccountCtrl["AccountController"]
            PageCtrl["PageController"]
        end

        subgraph "Blade Views"
            CatalogDetail["catalog/detail.blade.php"]
            CatalogList["catalog/list.blade.php"]
            CatalogTree["catalog/tree.blade.php"]
            CatalogHome["catalog/home.blade.php"]
            CatalogSession["catalog/session.blade.php"]
            BasketView["basket/index.blade.php"]
            CheckoutView["checkout/index.blade.php"]
            ConfirmView["checkout/confirm.blade.php"]
            AccountView["account/index.blade.php"]
            PageView["page/index.blade.php"]
        end

        subgraph "Aimeos Components"
            CatalogSearch["catalog/search"]
            CatalogFilter["catalog/filter"]
            CatalogStage["catalog/stage"]
            CatalogLists["catalog/lists"]
            CatalogDetailComp["catalog/detail"]
            BasketMini["basket/mini"]
            BasketStandard["basket/standard"]
            CheckoutStandard["checkout/standard"]
            AccountProfile["account/profile"]
            AccountHistory["account/history"]
        end

        CatalogCtrl --> CatalogDetail
        CatalogCtrl --> CatalogList
        CatalogCtrl --> CatalogTree
        CatalogCtrl --> CatalogHome
        CatalogCtrl --> CatalogSession
        BasketCtrl --> BasketView
        CheckoutCtrl --> CheckoutView
        CheckoutCtrl --> ConfirmView
        AccountCtrl --> AccountView
        PageCtrl --> PageView

        BasketView --> BasketStandard
        BasketView --> BasketMini
        CheckoutView --> CheckoutStandard
        AccountView --> AccountProfile
        AccountView --> AccountHistory
    end
```

Sources: [views/catalog/detail.blade.php:1-41](), [views/catalog/list.blade.php:1-44](), [views/catalog/tree.blade.php:1-48](), [views/catalog/home.blade.php:1-32](), [views/basket/index.blade.php:1-34](), [views/checkout/index.blade.php:1-22](), [views/checkout/confirm.blade.php:1-23](), [views/account/index.blade.php:1-50](), [views/page/index.blade.php:1-22]()

### Typical User Shopping Flow

The following sequence diagram illustrates the typical user journey through the Frontend Shop system:

```mermaid
sequenceDiagram
    participant User
    participant CatalogController as "CatalogController"
    participant BasketController as "BasketController"
    participant CheckoutController as "CheckoutController"
    participant AccountController as "AccountController"
    
    User->>CatalogController: Browse products<br/>(listAction/treeAction)
    CatalogController-->>User: Product listings
    
    User->>CatalogController: View product details<br/>(detailAction)
    CatalogController-->>User: Product detail page
    
    User->>BasketController: Add to cart
    BasketController-->>User: Updated mini basket
    
    User->>BasketController: View cart<br/>(indexAction)
    BasketController-->>User: Cart contents & related items
    
    User->>CheckoutController: Begin checkout<br/>(indexAction)
    CheckoutController-->>User: Checkout form<br/>(address, payment, etc.)
    
    User->>CheckoutController: Submit order
    CheckoutController-->>User: Order confirmation<br/>(confirmAction)
    
    User->>AccountController: View account<br/>(indexAction)
    AccountController-->>User: Account information<br/>and order history
```

Sources: [tests/Controller/CatalogControllerTest.php:16-26](), [tests/Controller/CatalogControllerTest.php:28-37](), [tests/Controller/BasketControllerTest.php:5-14](), [tests/Controller/CheckoutControllerTest.php:15-23](), [tests/Controller/CheckoutControllerTest.php:5-12](), [tests/Controller/AccountControllerTest.php:5-13]()

## Controllers in Detail

### Catalog Controller

The Catalog Controller is the central entry point for product browsing and searching. It manages product views, category navigation, and search functionality.

Key actions:

| Action | Purpose | Route Parameter(s) |
|--------|---------|-------------------|
| `detailAction` | Displays detailed product information | `d_name` (product URL name) |
| `listAction` | Shows product lists based on search or filters | - |
| `countAction` | Returns counts for product lists as JSON | - |
| `stockAction` | Provides product stock information | - |
| `suggestAction` | Returns search suggestions as JSON | `f_search` (search term) |
| `treeAction` | Shows products in a specific category | `f_catid` (category ID) |
| `sessionAction` | Displays recently viewed and saved products | - |

Sources: [tests/Controller/CatalogControllerTest.php:5-72]()

### Basket Controller

The Basket Controller manages the shopping cart, allowing users to view and modify the products they intend to purchase.

Key actions:

| Action | Purpose |
|--------|---------|
| `indexAction` | Displays the cart contents and related products |

Sources: [tests/Controller/BasketControllerTest.php:5-14](), [views/basket/index.blade.php:1-34]()

### Checkout Controller

The Checkout Controller processes orders, handling the steps necessary to complete a purchase.

Key actions:

| Action | Purpose |
|--------|---------|
| `indexAction` | Displays the checkout process (address, delivery, payment) |
| `confirmAction` | Shows order confirmation after successful checkout |
| `updateAction` | Processes payment provider updates |

Sources: [tests/Controller/CheckoutControllerTest.php:5-34](), [views/checkout/index.blade.php:1-22](), [views/checkout/confirm.blade.php:1-23]()

### Account Controller

The Account Controller manages user profile information, order history, and other account-related functions.

Key actions:

| Action | Purpose | Parameters |
|--------|---------|------------|
| `indexAction` | Displays account dashboard including profile and orders | - |
| `downloadAction` | Handles secure file downloads (requires authentication) | `dl_id` (download ID) |

Sources: [tests/Controller/AccountControllerTest.php:5-23](), [views/account/index.blade.php:1-50]()

### Page Controller

The Page Controller handles CMS content pages for static information like "About Us", "Terms & Conditions", etc.

Key actions:

| Action | Purpose | Parameters |
|--------|---------|------------|
| `indexAction` | Displays CMS pages | `path` (page identifier) |

Sources: [tests/Controller/PageControllerTest.php:5-12](), [views/page/index.blade.php:1-22]()

## View Templates and Components

The Frontend Shop uses Laravel Blade templates that integrate with Aimeos components through a structured system of sections and component inclusion.

### Template Structure

All frontend templates extend the base template (`views/base.blade.php`), which defines the page structure and common sections. Each specific view then populates these sections with relevant content.

```mermaid
graph TD
    subgraph "Template Inheritance"
        BaseTemplate["base.blade.php"]
        
        CatalogDetailTemplate["catalog/detail.blade.php"]
        CatalogListTemplate["catalog/list.blade.php"]
        CatalogTreeTemplate["catalog/tree.blade.php"]
        BasketTemplate["basket/index.blade.php"]
        CheckoutTemplate["checkout/index.blade.php"]
        AccountTemplate["account/index.blade.php"]
        
        BaseTemplate --> CatalogDetailTemplate
        BaseTemplate --> CatalogListTemplate
        BaseTemplate --> CatalogTreeTemplate
        BaseTemplate --> BasketTemplate
        BaseTemplate --> CheckoutTemplate
        BaseTemplate --> AccountTemplate
    end
    
    subgraph "Template Sections"
        HS1["aimeos_header"]
        HS2["aimeos_head_nav"]
        HS3["aimeos_head_locale"]
        HS4["aimeos_head_search"]
        HS5["aimeos_head_basket"]
        HS6["aimeos_stage"]
        HS7["aimeos_body"]
        HS8["aimeos_aside"]
    end
```

Sources: [views/base.blade.php:1-131](), [views/catalog/detail.blade.php:1-41](), [views/catalog/list.blade.php:1-44](), [views/catalog/tree.blade.php:1-48](), [views/basket/index.blade.php:1-34](), [views/checkout/index.blade.php:1-22](), [views/account/index.blade.php:1-50]()

### Component Integration

Templates include Aimeos components using two variables:
- `$aiheader` - Contains component headers (CSS, JS)
- `$aibody` - Contains the component's rendered HTML

Example from the detail template:

```php
@section('aimeos_header')
    <?= $aiheader['locale/select'] ?? '' ?>
    <?= $aiheader['basket/mini'] ?? '' ?>
    <?= $aiheader['catalog/tree'] ?? '' ?>
    <?= $aiheader['catalog/search'] ?? '' ?>
    <?= $aiheader['catalog/stage'] ?? '' ?>
    <?= $aiheader['catalog/detail'] ?? '' ?>
    <?= $aiheader['catalog/session'] ?? '' ?>
@stop

@section('aimeos_body')
    <?= $aibody['catalog/detail'] ?? '' ?>
    <?= $aibody['cms/page'] ?? '' ?>
@stop
```

Sources: [views/catalog/detail.blade.php:3-11](), [views/catalog/detail.blade.php:33-36]()

## Key Components and Their Functions

The Frontend Shop integrates various specialized components that handle specific aspects of the shopping experience:

| Component | Purpose | Used In |
|-----------|---------|---------|
| `catalog/search` | Product search form | Header section |
| `catalog/filter` | Filter options for product lists | Catalog list/tree views |
| `catalog/lists` | Product listings | Catalog list/tree views |
| `catalog/detail` | Product detail information | Catalog detail view |
| `catalog/stage` | Category header/banner | Catalog list/detail views |
| `catalog/session` | Recently viewed products | Various views |
| `catalog/tree` | Category navigation | Header section |
| `basket/mini` | Mini basket in header | Header section |
| `basket/standard` | Main basket contents | Basket view |
| `basket/related` | Related products in basket | Basket view |
| `checkout/standard` | Checkout process | Checkout view |
| `checkout/confirm` | Order confirmation | Confirmation view |
| `account/profile` | User profile management | Account view |
| `account/history` | Order history | Account view |
| `account/subscription` | Subscription management | Account view |
| `account/favorite` | Favorite products | Account view |
| `account/watch` | Watched products | Account view |

Sources: [views/catalog/detail.blade.php:1-41](), [views/catalog/list.blade.php:1-44](), [views/catalog/tree.blade.php:1-48](), [views/basket/index.blade.php:1-34](), [views/checkout/index.blade.php:1-22](), [views/account/index.blade.php:1-50]()

## Integration with Base Layout

The Frontend Shop components are integrated into the base layout template through specific sections:

```mermaid
graph TD
    subgraph "Base Layout"
        Header["Page Header"]
        NavBar["Navigation Bar"]
        Content["Main Content Area"]
        Footer["Page Footer"]
    end
    
    subgraph "Template Sections"
        HeadNav["aimeos_head_nav"]
        HeadSearch["aimeos_head_search"]
        HeadLocale["aimeos_head_locale"]
        HeadBasket["aimeos_head_basket"]
        Stage["aimeos_stage"]
        Body["aimeos_body"]
        Aside["aimeos_aside"]
    end
    
    subgraph "Components"
        Tree["catalog/tree"]
        Search["catalog/search"]
        LocaleSelect["locale/select"]
        BasketMini["basket/mini"]
        StageComp["catalog/stage"]
        MainContent["Main content component"]
        SidebarContent["Sidebar component"]
    end
    
    Header --> NavBar
    NavBar --> HeadNav
    NavBar --> HeadSearch
    NavBar --> HeadLocale
    NavBar --> HeadBasket
    
    HeadNav --> Tree
    HeadSearch --> Search
    HeadLocale --> LocaleSelect
    HeadBasket --> BasketMini
    
    Content --> Stage
    Content --> Body
    Content --> Aside
    
    Stage --> StageComp
    Body --> MainContent
    Aside --> SidebarContent
```

Sources: [views/base.blade.php:36-77]()

## Common Frontend Shop Flows

### Product Browsing Flow

1. User enters the shop through the home page or category page
2. The `CatalogController` renders the appropriate view (home, list, or tree)
3. User can navigate through categories via the `catalog/tree` component
4. User can use the `catalog/filter` component to filter products
5. Product listings are displayed via the `catalog/lists` component
6. User can click on a product to view details via the `detailAction`

Sources: [tests/Controller/CatalogControllerTest.php:16-37]()

### Shopping Cart Flow

1. User adds products to cart from detail or list views
2. The mini basket (`basket/mini`) updates to show the current cart status
3. User can view the full cart via the `BasketController::indexAction`
4. The `basket/standard` component displays the full cart contents
5. The `basket/related` component shows related products

Sources: [tests/Controller/BasketControllerTest.php:5-14](), [views/basket/index.blade.php:1-34]()

### Checkout Flow

1. User proceeds to checkout from the basket view
2. The `CheckoutController::indexAction` renders the checkout process
3. The `checkout/standard` component handles:
   - Address collection
   - Delivery method selection
   - Payment method selection
   - Order review
4. After successful order placement, the `confirmAction` shows the confirmation

Sources: [tests/Controller/CheckoutControllerTest.php:5-34](), [views/checkout/index.blade.php:1-22](), [views/checkout/confirm.blade.php:1-23]()

## Security Considerations

The Frontend Shop implements several security measures:

1. **CSRF Protection**: All forms use Laravel's CSRF token protection
2. **Content Security Policy**: Restricts resource loading to prevent XSS attacks
3. **Authentication**: Protected routes (like account pages) require user authentication
4. **Download Protection**: Sensitive downloads are authenticated and authorized

Sources: [views/base.blade.php:7-11](), [tests/Controller/AccountControllerTest.php:16-23]()

## Integration with Other Systems

The Frontend Shop integrates with other Aimeos systems:

1. **Context System** ([Context System](#3.1)): Provides access to configuration, locale, and resources
2. **View System** ([View System](#3.2)): Renders templates and components
3. **Configuration System** ([Configuration System](#3.3)): Manages shop settings
4. **Internationalization** ([Internationalization](#3.4)): Handles translations

## Summary

The Frontend Shop provides all the customer-facing functionality of the Aimeos Laravel e-commerce framework through a structured system of controllers, templates, and components. It follows a consistent pattern where controllers handle specific shopping functions, templates integrate components, and components render the actual user interface elements. This modular design allows for easy customization and extension while maintaining a consistent user experience.

---

# Page: Catalog Controller

# Catalog Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Controller/AccountControllerTest.php](tests/Controller/AccountControllerTest.php)
- [tests/Controller/AdminControllerTest.php](tests/Controller/AdminControllerTest.php)
- [tests/Controller/BasketControllerTest.php](tests/Controller/BasketControllerTest.php)
- [tests/Controller/CatalogControllerTest.php](tests/Controller/CatalogControllerTest.php)
- [tests/Controller/CheckoutControllerTest.php](tests/Controller/CheckoutControllerTest.php)
- [tests/Controller/PageControllerTest.php](tests/Controller/PageControllerTest.php)

</details>



The Catalog Controller is a central component of the Aimeos Laravel frontend shop system responsible for handling all product catalog browsing and search functionalities. It manages product listings, product detail views, category navigation, search capabilities, and session-based product tracking.

For information about shopping cart functionality, see the Basket Controller [4.2](#4.2). For checkout process information, see the Checkout Controller [4.3](#4.3).

## Overview of Catalog Controller Actions

The Catalog Controller provides several distinct actions that handle different aspects of catalog browsing:

| Action           | Purpose                                                      | Response Type    |
|------------------|--------------------------------------------------------------|-----------------|
| `listAction`     | Displays a paginated product list with filtering             | HTML            |
| `detailAction`   | Shows detailed information for a specific product            | HTML            |
| `treeAction`     | Displays products in a category tree structure               | HTML            |
| `countAction`    | Returns count of products matching criteria                  | JSON            |
| `suggestAction`  | Provides search suggestions as users type                    | JSON            |
| `stockAction`    | Returns real-time stock information for products             | JSON            |
| `sessionAction`  | Manages and displays recently viewed and pinned products     | HTML            |

Sources: [tests/Controller/CatalogControllerTest.php:6-86]()

## Request Flow Architecture

The following diagram illustrates how user requests flow through the Catalog Controller system:

```mermaid
flowchart TD
    subgraph "HTTP Layer"
        A["User Browser"] --> B["Laravel Router"]
        B --> C["CatalogController"]
    end
    
    subgraph "Controller Layer"
        C --> D["listAction()"]
        C --> E["detailAction()"]
        C --> F["treeAction()"]
        C --> G["countAction()"]
        C --> H["suggestAction()"]
        C --> I["stockAction()"]
        C --> J["sessionAction()"]
    end
    
    subgraph "Service Layer"
        K["Context Service"]
        L["Frontend Catalog Controller"]
        M["Frontend Product Controller"]
    end
    
    D --> K
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L
    K --> M
    
    subgraph "View Layer"
        N["catalog-list Template"]
        O["catalog-detail Template"]
        P["catalog-filter Template"]
        Q["catalog-session Template"]
    end
    
    D --> N
    E --> O
    F --> P
    J --> Q
```

Sources: [tests/Controller/CatalogControllerTest.php:15-85]()

## Controller Actions in Detail

### List Action

The `listAction` renders a product listing page that includes filtering options and pagination. This is typically the main entry point for browsing products in a shop.

```mermaid
sequenceDiagram
    participant U as "User"
    participant CC as "CatalogController"
    participant C as "Context"
    participant FC as "Frontend Catalog Controller"
    participant V as "View"
    
    U->>CC: GET /shop/catalog/list
    CC->>C: Get context
    CC->>FC: Create frontend controller
    CC->>FC: Get product list
    FC-->>CC: Return filtered products
    CC->>V: Assign products data
    CC->>V: Render catalog-list template
    V-->>CC: Return HTML
    CC-->>U: Display product listing
```

The `listAction` test verifies that the response contains both catalog filter and catalog list sections:

Sources: [tests/Controller/CatalogControllerTest.php:28-37]()

### Detail Action

The `detailAction` displays detailed information about a specific product, including images, description, attributes, variants, and purchasing options. 

It accepts a product name parameter (`d_name`) to identify which product to display:

Sources: [tests/Controller/CatalogControllerTest.php:16-25]()

### Tree Action

The `treeAction` displays products within a category tree structure, allowing users to navigate through categories hierarchically. It accepts category ID (`f_catid`) and name (`f_name`) parameters:

Sources: [tests/Controller/CatalogControllerTest.php:75-86]()

### Count Action

The `countAction` returns a JSON response with the count of products matching certain criteria. This is useful for dynamic filtering interfaces that show the number of matching products for each filter option:

Sources: [tests/Controller/CatalogControllerTest.php:5-13]()

### Suggest Action

The `suggestAction` provides search suggestions as users type in the search field. It returns matching product or category names in JSON format:

Sources: [tests/Controller/CatalogControllerTest.php:64-72]()

### Stock Action

The `stockAction` returns real-time stock information for products, which can be used to update product availability indicators on the frontend:

Sources: [tests/Controller/CatalogControllerTest.php:53-61]()

### Session Action

The `sessionAction` manages and displays products that the user has recently viewed ("seen") or saved ("pinned") for later reference:

Sources: [tests/Controller/CatalogControllerTest.php:40-50]()

## Integration with Aimeos Components

The Catalog Controller integrates with several core Aimeos components:

```mermaid
classDiagram
    class CatalogController {
        +listAction(Request $request): Response
        +detailAction(Request $request): Response
        +treeAction(Request $request): Response
        +countAction(Request $request): Response
        +suggestAction(Request $request): Response
        +stockAction(Request $request): Response
        +sessionAction(Request $request): Response
    }
    
    class ContextManager {
        +get(locale, type): MShopContextIface
    }
    
    class "Frontend Catalog Controller" {
        +uses() : array
        +sort() : self
        +search() : self
        +slice() : self
        +getTree() : CategoryNode
        +getProduct() : ProductItem
        +getProducts() : array
    }
    
    class View {
        +assign(name, value) : self
        +render(template) : string
    }
    
    CatalogController --> ContextManager : uses
    CatalogController --> "Frontend Catalog Controller" : uses
    CatalogController --> View : uses
```

Sources: [tests/Controller/CatalogControllerTest.php:6-86]()

## Request Parameters

The Catalog Controller accepts various request parameters to customize the product views:

| Parameter       | Description                                   | Used In Actions                      |
|----------------|-----------------------------------------------|-------------------------------------|
| `f_catid`      | Category ID for filtering products            | treeAction                          |
| `f_name`       | Name parameter for tree navigation            | treeAction                          |
| `d_name`       | Product name for detail view                  | detailAction                        |
| `f_search`     | Search term for filtering products            | suggestAction, listAction           |
| `l_type`       | List type parameter                           | listAction                          |
| `l_pos`        | List position parameter                       | listAction                          |

Sources: [tests/Controller/CatalogControllerTest.php:20, 68, 81]()

## Working with the Catalog Controller

### Example URL Patterns

The Catalog Controller actions are accessible through routes that typically follow these patterns:

- List page: `/shop/catalog/list`
- Detail page: `/shop/catalog/detail/{product-name}`
- Category tree: `/shop/catalog/tree/{category-id}`
- Count API: `/shop/catalog/count`
- Suggest API: `/shop/catalog/suggest?f_search={term}`
- Stock API: `/shop/catalog/stock`
- Session products: `/shop/catalog/session`

### View Templates

The Catalog Controller uses several view templates to render its responses:

- `catalog/list` - For product listing pages
- `catalog/detail` - For product detail pages
- `catalog/filter` - For category navigation and filtering
- `catalog/session` - For recently viewed and pinned products

The test file shows these templates being checked in the responses:

Sources: [tests/Controller/CatalogControllerTest.php:23-24, 35-36, 47-49, 84-85]()

## Common Customization Tasks

### Adding Custom Filters

The catalog filter section can be customized by extending or overriding the filter components. The filter section is included in both list and tree views:

Sources: [tests/Controller/CatalogControllerTest.php:35, 84]()

### Extending Product Detail Information

The product detail page can be customized to show additional product information or change the layout of existing information:

Sources: [tests/Controller/CatalogControllerTest.php:24]()

### Customizing Session Products Display

The session products section includes both "pinned" and "seen" products, which can be customized separately:

Sources: [tests/Controller/CatalogControllerTest.php:47-49]()

## Related Pages

- For shopping cart functionality, see the Basket Controller [4.2](#4.2)
- For checkout processes, see the Checkout Controller [4.3](#4.3)
- For user account functionality, see the Account Controller [4.4](#4.4)
- For template customization, see Frontend Templates [4.5](#4.5)
- For context system information, see Context System [3.1](#3.1)

---

# Page: Basket Controller

# Basket Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Controller/AccountControllerTest.php](tests/Controller/AccountControllerTest.php)
- [tests/Controller/AdminControllerTest.php](tests/Controller/AdminControllerTest.php)
- [tests/Controller/BasketControllerTest.php](tests/Controller/BasketControllerTest.php)
- [tests/Controller/CatalogControllerTest.php](tests/Controller/CatalogControllerTest.php)
- [tests/Controller/CheckoutControllerTest.php](tests/Controller/CheckoutControllerTest.php)
- [tests/Controller/PageControllerTest.php](tests/Controller/PageControllerTest.php)

</details>



The Basket Controller is a core component of the Aimeos Laravel e-commerce framework responsible for managing shopping cart functionality. It handles all operations related to the customer's shopping basket, including displaying the current contents, adding products, updating quantities, and showing related products.

For information about the checkout process after a customer has finalized their basket, see [Checkout Controller](#4.3).

## Overview and Purpose

The Basket Controller manages the shopping cart experience within the Aimeos frontend shop. It provides functionality for customers to:

- View the current contents of their shopping basket
- Add products to the basket
- Remove products from the basket
- Update product quantities
- View product suggestions related to items in their basket

This controller serves as the intermediary between the user's shopping actions and the underlying basket management system.

Sources: [tests/Controller/BasketControllerTest.php:3-14]()

## Architecture and Position in the System

The Basket Controller is a key component in the Frontend Shop subsystem. It integrates with the Laravel routing system to handle HTTP requests related to basket operations.

```mermaid
graph TD
    subgraph "HTTP Layer"
        Request["HTTP Request"]
        Response["HTTP Response"]
    end
    
    subgraph "Laravel Framework"
        Routes["Laravel Routes"]
    end
    
    subgraph "Aimeos Frontend Controllers"
        BasketController["Basket Controller"]
    end
    
    subgraph "Aimeos Core Components"
        Context["Context Service"]
        View["View Service"]
        BasketManager["Basket Manager"]
    end
    
    subgraph "Templates"
        BasketStandardTemplate["basket-standard Template"]
        BasketRelatedTemplate["basket-related Template"]
    end
    
    Request --> Routes
    Routes --> BasketController
    BasketController --> Context
    BasketController --> View
    BasketController --> BasketManager
    View --> BasketStandardTemplate
    View --> BasketRelatedTemplate
    BasketController --> Response
```

The controller interacts with several core Aimeos components:
- **Context Service**: Provides access to configuration, localization, and other resources
- **View Service**: Handles template rendering
- **Basket Manager**: Manages the actual basket data and operations

Sources: [tests/Controller/BasketControllerTest.php:3-14]()

## Controller Actions

The Basket Controller provides several actions to handle different basket-related operations:

### indexAction

The primary action that displays the current contents of the shopping basket along with related product suggestions.

```mermaid
sequenceDiagram
    participant User
    participant Router as "Laravel Router"
    participant Controller as "Basket Controller"
    participant Context as "Context Service"
    participant BasketManager as "Basket Manager"
    participant View as "View Service"
    
    User->>Router: GET /shop/basket
    Router->>Controller: indexAction(site)
    Controller->>Context: Get Context
    Controller->>BasketManager: Get Current Basket
    Controller->>View: Create View
    Controller->>View: Add basket-standard section
    Controller->>BasketManager: Get Related Products
    Controller->>View: Add basket-related section
    View-->>Controller: Rendered HTML
    Controller-->>Router: Return Response
    Router-->>User: HTML Response
```

The rendered output includes two main sections:
1. `basket-standard`: Displays the current items in the basket, quantities, prices, and options for modification
2. `basket-related`: Shows product suggestions related to the items currently in the basket

Sources: [tests/Controller/BasketControllerTest.php:5-14]()

### Additional Actions

While not explicitly shown in the test files, based on common e-commerce patterns and the architecture of other controllers in the system, the Basket Controller likely includes additional actions such as:

- **addAction**: Adds products to the basket
- **deleteAction**: Removes products from the basket
- **updateAction**: Updates quantities or options of products in the basket

## Request Flow

When a user interacts with the basket functionality, the request follows this typical flow:

```mermaid
flowchart LR
    subgraph "Client Side"
        UserAction["User Action"]
    end
    
    subgraph "Server Side"
        LaravelRouter["Laravel Router"]
        BasketController["Basket Controller"]
        ContextService["Context Service"]
        BasketManager["Basket Manager"]
        ViewService["View Service"]
    end
    
    UserAction --> LaravelRouter
    LaravelRouter --> BasketController
    BasketController --> ContextService
    ContextService --> BasketController
    BasketController --> BasketManager
    BasketManager --> BasketController
    BasketController --> ViewService
    ViewService --> BasketController
    BasketController --> LaravelRouter
    LaravelRouter --> UserAction
```

The process typically involves:
1. The user performs an action (view basket, add item, etc.)
2. The request is routed to the appropriate controller action
3. The controller retrieves the necessary context and basket data
4. The controller performs the requested operation on the basket
5. The view templates render the updated basket information
6. The response is returned to the user

Sources: [tests/Controller/BasketControllerTest.php:5-14]()

## Integration with Other Components

The Basket Controller interacts with several other components in the Aimeos Laravel framework:

### Relationship with Catalog Controller

The Basket Controller works closely with the [Catalog Controller](#4.1) - users typically browse products in the catalog and then add them to their basket.

### Relationship with Checkout Controller

After finalizing their basket, users proceed to checkout, which is handled by the [Checkout Controller](#4.3).

```mermaid
graph LR
    subgraph "Shopping Flow"
        CatalogBrowse["Browse Catalog"]
        AddToBasket["Add to Basket"]
        ViewBasket["View Basket"]
        ModifyBasket["Modify Basket"]
        Checkout["Proceed to Checkout"]
    end
    
    subgraph "Controllers"
        CatalogController["Catalog Controller"]
        BasketController["Basket Controller"]
        CheckoutController["Checkout Controller"]
    end
    
    CatalogBrowse --> CatalogController
    AddToBasket --> BasketController
    ViewBasket --> BasketController
    ModifyBasket --> BasketController
    Checkout --> CheckoutController
    
    CatalogController --> AddToBasket
    BasketController --> Checkout
```

Sources: [tests/Controller/BasketControllerTest.php:3-14](), [tests/Controller/CatalogControllerTest.php:3-87](), [tests/Controller/CheckoutControllerTest.php:3-35]()

## Configuration and Customization

The Basket Controller can be configured through the Aimeos configuration system. Common customizations include:

- Changing the number of related products shown
- Adjusting basket display options
- Modifying rules for basket operations (minimum quantities, maximum items, etc.)

## View Templates

The Basket Controller uses two main view templates:

1. **basket-standard**: Displays the current basket with all items, quantities, and prices
2. **basket-related**: Shows product recommendations based on the current basket contents

These templates can be customized to match the design of your shop.

Sources: [tests/Controller/BasketControllerTest.php:11-13]()

## Testing

The Basket Controller's functionality can be tested as shown in the `BasketControllerTest.php` file. The test verifies that the index action properly renders the expected HTML sections.

```php
// Example test for the Basket Controller
$response = $this->action('GET', '\Aimeos\Shop\Controller\BasketController@indexAction', ['site' => 'unittest']);
$this->assertResponseOk();
$this->assertStringContainsString('<div class="section aimeos basket-standard"', $response->getContent());
$this->assertStringContainsString('<div class="section aimeos basket-related"', $response->getContent());
```

Sources: [tests/Controller/BasketControllerTest.php:5-14]()

## Summary

The Basket Controller is a critical component in the Aimeos e-commerce system, providing all the functionality needed to manage the shopping cart experience. It works in concert with other controllers to create a complete shopping flow from browsing products to completing a purchase.

Understanding how the Basket Controller works is essential for customizing the shopping cart experience in your Aimeos-based e-commerce application.

---

# Page: Checkout Controller

# Checkout Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Controller/AccountControllerTest.php](tests/Controller/AccountControllerTest.php)
- [tests/Controller/AdminControllerTest.php](tests/Controller/AdminControllerTest.php)
- [tests/Controller/BasketControllerTest.php](tests/Controller/BasketControllerTest.php)
- [tests/Controller/CatalogControllerTest.php](tests/Controller/CatalogControllerTest.php)
- [tests/Controller/CheckoutControllerTest.php](tests/Controller/CheckoutControllerTest.php)
- [tests/Controller/PageControllerTest.php](tests/Controller/PageControllerTest.php)

</details>



The Checkout Controller manages the order processing flow within the Aimeos Laravel e-commerce framework. It handles the multi-step checkout process, from collecting delivery and payment information to confirming orders and redirecting to payment gateways. This controller is part of the frontend shop system and works closely with the [Basket Controller](#4.2) to complete the purchasing process.

## Overview

The Checkout Controller processes HTTP requests related to the checkout workflow. It provides interfaces for users to enter shipping addresses, select delivery options, choose payment methods, and confirm their orders.

```mermaid
flowchart TB
    subgraph "Checkout Process"
        A["Customer Cart"] -->|Proceed to checkout| B["Address Selection/Entry"]
        B -->|Next step| C["Delivery Method Selection"]
        C -->|Next step| D["Payment Method Selection"]
        D -->|Next step| E["Order Summary"]
        E -->|Confirm order| F["Order Confirmation"]
        F -->|If external payment| G["Payment Gateway Redirect"]
        G -->|Payment completed| H["Order Complete"]
    end
    
    style A stroke-width:2px
    style H stroke-width:2px
```

Sources: [tests/Controller/CheckoutControllerTest.php:5-34]()

## Controller Actions

The Checkout Controller implements the following primary actions:

### indexAction

The `indexAction` serves as the main entry point to the checkout process. It renders the multi-step checkout form that includes address selection, delivery and payment method choices, and order summary sections.

### confirmAction

The `confirmAction` handles the final confirmation of orders. It is called after the payment has been processed (especially for redirect payment methods like PayPal) to finalize the order and show the confirmation page to the customer.

### updateAction

The `updateAction` processes updates during the checkout process, particularly for handling payment provider redirects and callbacks. This action is often called with a payment provider code (e.g., 'paypalexpress') to process payment-specific logic.

Sources: [tests/Controller/CheckoutControllerTest.php:5-34]()

## Request Flow

The following sequence diagram illustrates how a checkout request is processed through the Aimeos system:

```mermaid
sequenceDiagram
    participant Customer
    participant Router as "Laravel Router"
    participant Controller as "CheckoutController"
    participant Context as "Context Service"
    participant Frontend as "Frontend Controller"
    participant Manager as "Order Manager"
    participant View as "View System"
    participant Payment as "Payment Provider"
    
    Customer->>Router: HTTP Request to /shop/checkout
    Router->>Controller: Route to indexAction
    Controller->>Context: Get Context
    Controller->>Frontend: Create Frontend Controller
    Controller->>View: Create View
    
    alt Initial Checkout Page
        Controller->>View: Render Checkout Template
        View-->>Controller: HTML Response
        Controller-->>Customer: Display Checkout Form
    else Process Checkout Step
        Customer->>Controller: Submit Step Data
        Controller->>Frontend: Process Step Data
        Frontend->>Manager: Update Order Data
        Manager-->>Frontend: Updated Data
        Controller->>View: Render Next Step
        View-->>Controller: HTML Response
        Controller-->>Customer: Display Next Step
    else Payment Processing
        Customer->>Controller: Choose Payment Method
        Controller->>Frontend: Init Payment
        Frontend->>Payment: Redirect Request
        Payment-->>Customer: External Payment Form
        Customer->>Payment: Complete Payment
        Payment->>Controller: Callback to updateAction
        Controller->>Frontend: Verify Payment Status
        Frontend->>Manager: Finalize Order
        Controller->>View: Render Confirmation
        View-->>Controller: HTML Response
        Controller-->>Customer: Display Confirmation
    end
```

Sources: [tests/Controller/CheckoutControllerTest.php:5-34]()

## Component Relationships

The Checkout Controller interacts with several other components in the Aimeos ecosystem:

```mermaid
graph TD
    subgraph "Frontend Controllers"
        CheckoutCtrl["CheckoutController"]
        BasketCtrl["BasketController"]
        CatalogCtrl["CatalogController"]
        AccountCtrl["AccountController"]
    end
    
    subgraph "Core Services"
        Context["Context Service"]
        Config["Configuration"]
        I18n["Internationalization"]
        View["View Service"]
    end
    
    subgraph "Frontend Components"
        FrontendBasket["Basket Frontend Controller"]
        FrontendOrder["Order Frontend Controller"]
        FrontendCustomer["Customer Frontend Controller"]
    end
    
    subgraph "Managers"
        OrderManager["Order Manager"]
        CustomerManager["Customer Manager"]
        ProductManager["Product Manager"]
        ServiceManager["Service Manager"]
    end
    
    subgraph "External Systems"
        PaymentProvider["Payment Providers"]
        DeliveryProvider["Delivery Services"]
    end
    
    CheckoutCtrl --> Context
    CheckoutCtrl --> View
    CheckoutCtrl --> FrontendBasket
    CheckoutCtrl --> FrontendOrder
    CheckoutCtrl --> FrontendCustomer
    
    BasketCtrl -.-> CheckoutCtrl
    
    FrontendBasket --> OrderManager
    FrontendOrder --> OrderManager
    FrontendOrder --> ServiceManager
    FrontendCustomer --> CustomerManager
    
    OrderManager --> PaymentProvider
    ServiceManager --> DeliveryProvider
```

Sources: [tests/Controller/CheckoutControllerTest.php:5-34]()

## Template Structure

The Checkout Controller uses a set of templates to render the different steps of the checkout process. These templates follow a hierarchical structure:

| Template | Purpose |
|----------|---------|
| checkout/standard | Main checkout template with subparts |
| checkout/standard/address | Address selection and entry |
| checkout/standard/delivery | Delivery method selection |
| checkout/standard/payment | Payment method selection |
| checkout/standard/summary | Order summary before confirmation |
| checkout/confirm | Order confirmation page |

The templates are rendered by the View system, which passes data from the Checkout Controller to the templates.

Sources: [tests/Controller/CheckoutControllerTest.php:15-23]()

## Error Handling

The Checkout Controller implements error handling for various scenarios that may occur during checkout:

1. Invalid input data (address validation, etc.)
2. Unavailable delivery or payment methods
3. Payment processing errors
4. Stock issues (products becoming unavailable)

Errors are handled gracefully, with appropriate messages displayed to users and logging for administrators.

## Extending the Checkout Controller

The Checkout Controller can be extended or customized through various mechanisms:

1. **Decorators**: The frontend controllers used by the Checkout Controller can be extended using decorators
2. **Template Overriding**: The checkout templates can be overridden in the Laravel views structure
3. **Custom Routes**: Additional routes can be defined to add custom steps to the checkout process

## Integration with Payment Providers

The Checkout Controller, particularly the `updateAction`, handles integration with external payment providers. After a customer selects a payment method and confirms the order, they may be redirected to an external payment gateway. Upon completion of the payment, the customer is redirected back to the shop, where the `updateAction` processes the payment status and finalizes the order.

```mermaid
sequenceDiagram
    participant Customer
    participant Shop as "Aimeos Shop"
    participant CheckoutCtrl as "CheckoutController"
    participant Payment as "Payment Gateway"
    
    Customer->>Shop: Confirm Order
    Shop->>CheckoutCtrl: Process Order
    CheckoutCtrl->>Payment: Redirect to Payment Gateway
    Payment->>Customer: Display Payment Form
    Customer->>Payment: Enter Payment Details
    Payment->>Payment: Process Payment
    Payment->>CheckoutCtrl: Return to updateAction with Status
    CheckoutCtrl->>CheckoutCtrl: Process Payment Result
    alt Payment Successful
        CheckoutCtrl->>Customer: Show Confirmation Page
    else Payment Failed
        CheckoutCtrl->>Customer: Show Error Message
    end
```

Sources: [tests/Controller/CheckoutControllerTest.php:26-34]()

## Relationship to the Order System

The Checkout Controller is closely tied to the Order system in Aimeos. It converts the contents of a customer's basket into an order record when the order is confirmed. This involves:

1. Creating an order record in the database
2. Transferring all basket items to order items
3. Recording customer information, addresses, and selected services
4. Initiating payment processing
5. Managing inventory based on ordered products

## Summary

The Checkout Controller is a critical component of the Aimeos Laravel e-commerce framework, handling the complete order processing workflow. It manages the multi-step checkout process, integrates with payment providers, and ensures that orders are properly recorded in the system. By understanding its components and functions, developers can effectively customize and extend the checkout process to meet specific business requirements.

---

# Page: Account Controller

# Account Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Controller/AccountControllerTest.php](tests/Controller/AccountControllerTest.php)
- [tests/Controller/AdminControllerTest.php](tests/Controller/AdminControllerTest.php)
- [tests/Controller/BasketControllerTest.php](tests/Controller/BasketControllerTest.php)
- [tests/Controller/CatalogControllerTest.php](tests/Controller/CatalogControllerTest.php)
- [tests/Controller/CheckoutControllerTest.php](tests/Controller/CheckoutControllerTest.php)
- [tests/Controller/PageControllerTest.php](tests/Controller/PageControllerTest.php)

</details>



## Purpose and Scope

The Account Controller in Aimeos Laravel manages all user account-related functionality in the frontend shop. It handles user profile display, order history, watch lists, favorite products, and subscription management. This controller provides self-service capabilities to customers, allowing them to view and manage their account information and order-related data.

For information about shopping cart management, see [Basket Controller](#4.2). For checkout process management, see [Checkout Controller](#4.3).

## Controller Overview

The Account Controller is located within the Aimeos Laravel framework's frontend controller system and follows the Laravel controller pattern.

```mermaid
classDiagram
    class AccountController {
        +indexAction()
        +downloadAction()
        +favoriteAction()
        +watchAction()
        +historyAction()
        +subscriptionAction()
    }

    class BaseController {
        #context
        #view
        #createClient()
        #getContext()
        #getPageSize()
    }

    class Controller~Laravel~ {
    }

    Controller <|-- BaseController
    BaseController <|-- AccountController
```

The Account Controller inherits from Aimeos' BaseController, which provides essential methods for accessing the Aimeos context and view objects. These methods handle the integration between Laravel and the Aimeos e-commerce framework.

Sources: [tests/Controller/AccountControllerTest.php:3-14]()

## Controller Actions

The Account Controller provides several actions to handle different aspects of user account management:

| Action | Route Name | Description |
|--------|------------|-------------|
| indexAction | shop_account | Main account dashboard showing profile information and overview of orders, subscriptions, etc. |
| downloadAction | shop_account_download | Handles file downloads for order-related files (invoices, digital products) |
| favoriteAction | shop_account_favorite | Manages the user's favorite/bookmarked products |
| watchAction | shop_account_watch | Manages the user's product watch list |
| historyAction | shop_account_history | Displays the user's order history |
| subscriptionAction | shop_account_subscription | Manages user subscriptions to products |

### Index Action

The main entry point to the account section, displaying the user's profile information and potentially other account-related information.

```php
public function indexAction()
{
    // Renders the account dashboard with profile information
}
```

Sources: [tests/Controller/AccountControllerTest.php:5-13]()

### Download Action

Handles secure file downloads for registered users, such as invoices, digital products, or other account-related documents.

```php
public function downloadAction()
{
    // Authenticates user and serves the requested file
    // Returns 401 if authentication fails
}
```

Sources: [tests/Controller/AccountControllerTest.php:16-23]()

## Request Flow

When a user accesses an account-related URL, the request flows through the system as follows:

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant Router as "Laravel Router"
    participant Middleware as "Auth Middleware"
    participant Controller as "AccountController"
    participant Client as "Aimeos Frontend Client"
    participant Context as "Aimeos Context"
    participant View as "Aimeos View"
    participant Template as "Blade Template"

    User->>Router: Request to /profile
    Router->>Middleware: Route to account controller
    Middleware->>Middleware: Check user authentication
    Middleware->>Controller: Forward request if authenticated
    Controller->>Context: Get context object
    Controller->>View: Create view object
    Controller->>Client: Create client with context and view
    Client->>Client: Process user data
    Client->>View: Add data to view
    View->>Template: Render output using template
    Controller->>User: Return rendered HTML response
```

Most account controller actions require user authentication. The Laravel authentication middleware verifies the user is logged in before allowing access to these actions.

Sources: [tests/Controller/AccountControllerTest.php:5-13]()

## Integration with Aimeos System

The Account Controller integrates with several core components of the Aimeos system:

```mermaid
graph TD
    subgraph "Controllers"
        AC["AccountController"]
    end
    
    subgraph "Core Aimeos Components"
        Context["Context System"]
        View["View System"]
        I18n["i18n/Locale"]
        Config["Configuration"]
    end
    
    subgraph "Frontend Clients"
        AccountClient["Account Frontend Client"]
    end
    
    subgraph "Domain Managers"
        CustomerManager["Customer Manager"]
        OrderManager["Order Manager"]
        SubscriptionManager["Subscription Manager"]
    end
    
    subgraph "Templates"
        AccountTemplate["Account Templates"]
    end
    
    AC --> Context
    AC --> View
    AC --> AccountClient
    
    AccountClient --> CustomerManager
    AccountClient --> OrderManager
    AccountClient --> SubscriptionManager
    
    Context --> I18n
    Context --> Config
    
    View --> AccountTemplate
```

The controller primarily serves as a bridge between HTTP requests and the Aimeos frontend clients, which handle the business logic.

Sources: [tests/Controller/AccountControllerTest.php](), [tests/Controller/CatalogControllerTest.php]()

## Template System

The Account Controller renders views using the Aimeos template system. The templates for the account section typically follow this structure:

- **account/index.blade.php** - Main account dashboard
- **account/history.blade.php** - Order history
- **account/favorite.blade.php** - Favorite products
- **account/watch.blade.php** - Watch lists
- **account/subscription.blade.php** - User subscriptions
- **account/download.blade.php** - Download section

Each template uses components from the Aimeos view system to render user-specific information.

## Security Considerations

The Account Controller implements several security measures:

1. **Authentication Check**: All account actions verify that the user is authenticated
2. **Resource Authorization**: The download action ensures the user has proper permissions to access the requested file
3. **CSRF Protection**: Laravel's built-in CSRF protection is used for all forms

As shown in the test file, the download action returns a 401 status code when attempting to access it without proper authentication:

```php
public function testDownload()
{
    View::addLocation( dirname( __DIR__ ) . '/fixtures/views' );

    $response = $this->action( 'GET', '\Aimeos\Shop\Controller\AccountController@downloadAction', ['site' => 'unittest', 'dl_id' => 0] );

    $this->assertEquals( 401, $response->getStatusCode() );
}
```

Sources: [tests/Controller/AccountControllerTest.php:16-23]()

## Customization

The Account Controller can be customized through several methods:

1. **Configuration**: Modify the shop configuration to change behavior
2. **View Templates**: Override the templates to change the appearance
3. **Extension**: Create custom extensions that modify or extend the account functionality

Since the Account Controller is part of the frontend system, customizations should follow the patterns established for frontend customization in Aimeos Laravel.

## Integration with Laravel Authentication

The Account Controller integrates with Laravel's built-in authentication system to verify user identity and access permissions. This integration allows the controller to leverage Laravel's robust authentication mechanisms while providing e-commerce account functionality.

---

# Page: Frontend Templates

# Frontend Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [views/account/index.blade.php](views/account/index.blade.php)
- [views/base.blade.php](views/base.blade.php)
- [views/basket/index.blade.php](views/basket/index.blade.php)
- [views/catalog/detail.blade.php](views/catalog/detail.blade.php)
- [views/catalog/home.blade.php](views/catalog/home.blade.php)
- [views/catalog/list.blade.php](views/catalog/list.blade.php)
- [views/catalog/session.blade.php](views/catalog/session.blade.php)
- [views/catalog/tree.blade.php](views/catalog/tree.blade.php)
- [views/checkout/confirm.blade.php](views/checkout/confirm.blade.php)
- [views/checkout/index.blade.php](views/checkout/index.blade.php)
- [views/page/index.blade.php](views/page/index.blade.php)

</details>



This document explains the structure and customization of frontend templates in the Aimeos Laravel e-commerce framework. It covers the template hierarchy, how specific shop pages are assembled, and how to customize the appearance of your e-commerce store. For information about admin templates, see [Admin Templates](#5.3).

## Template System Overview

Aimeos frontend templates use Laravel's Blade templating engine with an extension system that allows for modular component inclusion. The template system follows a hierarchical structure where page-specific templates extend a common base template.

```mermaid
flowchart TD
    subgraph "Template Hierarchy"
        BaseTemplate["base.blade.php"] --> CatalogDetail["catalog/detail.blade.php"]
        BaseTemplate --> CatalogList["catalog/list.blade.php"]
        BaseTemplate --> CatalogTree["catalog/tree.blade.php"]
        BaseTemplate --> CheckoutIndex["checkout/index.blade.php"]
        BaseTemplate --> BasketIndex["basket/index.blade.php"]
        BaseTemplate --> AccountIndex["account/index.blade.php"]
    end
    
    subgraph "Component Integration"
        CatalogDetail --> |"includes"| Components["Aimeos Components ($aiheader/$aibody)"]
        CatalogList --> |"includes"| Components
        CheckoutIndex --> |"includes"| Components
        BasketIndex --> |"includes"| Components
        AccountIndex --> |"includes"| Components
    end
    
    Components --> |"renders in"| Sections["Template Sections"]
    
    subgraph "Sections in base.blade.php"
        Sections --> Header["aimeos_header"]
        Sections --> HeadNav["aimeos_head_nav"]
        Sections --> HeadSearch["aimeos_head_search"]
        Sections --> HeadBasket["aimeos_head_basket"]
        Sections --> HeadLocale["aimeos_head_locale"]
        Sections --> Stage["aimeos_stage"]
        Sections --> Body["aimeos_body"]
        Sections --> Scripts["aimeos_scripts"]
    end
```

Sources: [views/base.blade.php:1-131](), [views/catalog/detail.blade.php:1-41](), [views/checkout/index.blade.php:1-22](), [views/basket/index.blade.php:1-34](), [views/account/index.blade.php:1-50]()

## Base Template Structure

The `base.blade.php` serves as the foundation for all frontend templates. It defines the HTML structure, includes necessary CSS and JavaScript files, and provides placeholder sections that page-specific templates can fill.

### Key Sections in the Base Template

```mermaid
classDiagram
    class "base.blade.php" {
        +aimeos_header
        +aimeos_head_nav
        +aimeos_head_locale
        +aimeos_head_search
        +aimeos_head_basket
        +aimeos_stage
        +aimeos_body
        +aimeos_aside
        +aimeos_scripts
        +content
    }
    
    class "Page-specific Template" {
        +@section("aimeos_header")
        +@section("aimeos_head_nav")
        +@section("aimeos_head_locale")
        +@section("aimeos_head_search")
        +@section("aimeos_head_basket")
        +@section("aimeos_stage")
        +@section("aimeos_body")
        +@section("aimeos_aside")
        +@section("aimeos_scripts")
    }
    
    "Page-specific Template" --|> "base.blade.php" : extends
```

The base template provides these key areas:

1. **Head section** - Contains meta tags, CSS files, and the site's title
2. **Navigation** - Top navigation bar with site logo, language selector, search, login/account links
3. **Content area** - Main content divided into sections for stage and main content
4. **Footer** - Site footer with links to legal pages and social media
5. **Scripts** - JavaScript files loaded at the end of the document

Sources: [views/base.blade.php:1-131]()

## Component Integration with $aiheader and $aibody

Aimeos uses a unique approach for integrating components into templates using the `$aiheader` and `$aibody` variables. The `$aiheader` variable includes component-specific headers and styles, while `$aibody` renders the component's HTML content.

### Example of Component Integration

```mermaid
flowchart LR
    subgraph "Template File"
        Header["@section('aimeos_header')
        <?= $aiheader['catalog/tree'] ?>
        <?= $aiheader['basket/mini'] ?>
        @stop"]
        
        Body["@section('aimeos_body')
        <?= $aibody['catalog/tree'] ?>
        @stop"]
        
        Basket["@section('aimeos_head_basket')
        <?= $aibody['basket/mini'] ?>
        @stop"]
    end
    
    subgraph "Renders Components"
        CatalogTree["catalog/tree Component"]
        BasketMini["basket/mini Component"]
    end
    
    Header --> CatalogTree
    Header --> BasketMini
    Body --> CatalogTree
    Basket --> BasketMini
```

This approach allows for flexible component placement within different template sections and makes it easy to add or remove components without modifying the template structure.

Sources: [views/catalog/detail.blade.php:3-11](), [views/catalog/detail.blade.php:13-40]()

## Page-Specific Templates

Each page in the Aimeos shop has its own template that extends the base template and specifies which components to load and where to place them.

### Common Page Templates

| Template | Purpose | Key Components |
|----------|---------|----------------|
| catalog/home.blade.php | Homepage | catalog/tree, catalog/search, catalog/home |
| catalog/list.blade.php | Product category listing | catalog/tree, catalog/filter, catalog/lists |
| catalog/detail.blade.php | Product detail page | catalog/detail, catalog/stage |
| basket/index.blade.php | Shopping cart page | basket/standard, basket/related |
| checkout/index.blade.php | Checkout process | checkout/standard |
| account/index.blade.php | User account page | account/profile, account/history |

Sources: [views/catalog/home.blade.php:1-32](), [views/catalog/list.blade.php:1-44](), [views/catalog/detail.blade.php:1-41](), [views/basket/index.blade.php:1-34](), [views/checkout/index.blade.php:1-22](), [views/account/index.blade.php:1-50]()

### Template Sections and Component Placement

Each page template defines which Aimeos components should be loaded in specific sections of the base template:

```mermaid
flowchart TD
    subgraph "catalog/detail.blade.php"
        Header["aimeos_header"] --> |"includes"| HeaderComponents["$aiheader['locale/select']
        $aiheader['basket/mini']
        $aiheader['catalog/tree']
        $aiheader['catalog/search']
        $aiheader['catalog/stage']
        $aiheader['catalog/detail']
        $aiheader['catalog/session']"]
        
        HeadBasket["aimeos_head_basket"] --> |"includes"| BasketComponent["$aibody['basket/mini']"]
        HeadNav["aimeos_head_nav"] --> |"includes"| NavComponent["$aibody['catalog/tree']"]
        HeadLocale["aimeos_head_locale"] --> |"includes"| LocaleComponent["$aibody['locale/select']"]
        HeadSearch["aimeos_head_search"] --> |"includes"| SearchComponent["$aibody['catalog/search']"]
        Stage["aimeos_stage"] --> |"includes"| StageComponent["$aibody['catalog/stage']"]
        Body["aimeos_body"] --> |"includes"| BodyComponents["$aibody['catalog/detail']
        $aibody['cms/page']"]
        Aside["aimeos_aside"] --> |"includes"| AsideComponent["$aibody['catalog/session']"]
    end
```

Sources: [views/catalog/detail.blade.php:1-41]()

## Customizing Frontend Templates

There are several approaches to customizing the frontend templates in Aimeos Laravel:

### 1. Overriding Blade Templates

You can override Aimeos templates by placing your custom templates in the appropriate directory structure in your Laravel application. For example, to override the catalog detail template:

1. Create a directory: `resources/views/vendor/shop/catalog/`
2. Copy the original `detail.blade.php` file from the package to this directory
3. Modify your copy of the template

Laravel's view resolution will use your custom template instead of the one provided by Aimeos.

### 2. Modifying the Base Template

If you need to make global changes to the layout, you can override the base template:

1. Create a file at `resources/views/vendor/shop/base.blade.php`
2. Copy the content from the original base template and make your modifications

### 3. Using Themes

Aimeos supports theming by allowing you to create your own CSS and JavaScript files. The default theme is loaded in the base template:

```php
<link type="text/css" rel="stylesheet" href="{{ asset('vendor/shop/themes/default/app.css?v=' . config( 'shop.version', 1 ) ) }}">
<link type="text/css" rel="stylesheet" href="{{ asset('vendor/shop/themes/default/aimeos.css?v=' . config( 'shop.version', 1 ) ) }}">
```

To create a custom theme:

1. Create your CSS files
2. Override the base template to include your custom CSS files
3. Optionally, create custom JavaScript files

### 4. Using CSS Variables for Styling

Aimeos uses CSS variables to define theme colors and other styling properties. You can customize these variables in the site configuration:

```mermaid
flowchart LR
    subgraph "Base Template"
        CSSVariables["CSS Variables in :root"]
    end
    
    subgraph "Site Configuration"
        ThemeConfig["theme/default Configuration Values"]
    end
    
    ThemeConfig --> CSSVariables
```

Sources: [views/base.blade.php:22-28]()

## Template Rendering Flow

The following diagram illustrates how templates are rendered in the Aimeos Laravel framework:

```mermaid
sequenceDiagram
    participant User
    participant Controller as "Laravel Controller"
    participant View as "View Factory"
    participant BaseTemplate as "base.blade.php"
    participant PageTemplate as "Page-specific Template"
    participant Components as "Aimeos Components"
    
    User->>Controller: HTTP Request
    Controller->>Components: Initialize Components ($aiheader, $aibody)
    Controller->>View: render('shop::page/template', data)
    View->>PageTemplate: Load template
    PageTemplate->>BaseTemplate: Extend base template
    PageTemplate->>Components: Include component headers
    BaseTemplate->>PageTemplate: Yield sections
    PageTemplate->>Components: Render component bodies in sections
    BaseTemplate-->>Controller: Rendered HTML
    Controller-->>User: HTTP Response
```

Sources: [views/base.blade.php:1-131](), [views/catalog/detail.blade.php:1-41]()

## Template Structure Summary

The following table summarizes the key sections in templates and their purposes:

| Section | Purpose | Common Components |
|---------|---------|-------------------|
| aimeos_header | Includes component headers, styles, and metadata | All component headers |
| aimeos_head_nav | Top navigation menu | catalog/tree |
| aimeos_head_locale | Language selector | locale/select |
| aimeos_head_search | Search form | catalog/search |
| aimeos_head_basket | Mini basket | basket/mini |
| aimeos_stage | Hero/banner area | catalog/stage |
| aimeos_body | Main content area | catalog/lists, catalog/detail, checkout/standard |
| aimeos_aside | Sidebar content | catalog/filter, catalog/session |
| aimeos_scripts | Additional JavaScript | Custom scripts |

Sources: [views/base.blade.php:1-131](), [views/catalog/tree.blade.php:1-48](), [views/catalog/detail.blade.php:1-41](), [views/checkout/index.blade.php:1-22](), [views/basket/index.blade.php:1-34](), [views/account/index.blade.php:1-50]()

## Best Practices for Template Customization

1. **Use overrides sparingly**: Override only the templates you need to change to keep upgrading simple
2. **Leverage CSS variables**: Use CSS variables for styling changes when possible instead of modifying HTML
3. **Understand the component system**: Learn how components connect through `$aiheader` and `$aibody` before making changes
4. **Maintain the section structure**: Keep the core section structure intact to ensure components render correctly
5. **Test across devices**: Ensure your customizations work well on all device sizes

By following these guidelines, you can effectively customize the frontend appearance of your Aimeos shop while maintaining compatibility with future updates.

---

# Page: Admin Interface

# Admin Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [routes/aimeos.php](routes/aimeos.php)
- [src/Base/Shop.php](src/Base/Shop.php)
- [src/Controller/JqadmController.php](src/Controller/JqadmController.php)
- [src/Controller/ResolveController.php](src/Controller/ResolveController.php)
- [tests/Base/AimeosTest.php](tests/Base/AimeosTest.php)
- [tests/Base/ContextTest.php](tests/Base/ContextTest.php)
- [tests/Controller/JqadmControllerTest.php](tests/Controller/JqadmControllerTest.php)
- [tests/Controller/JsonadmControllerTest.php](tests/Controller/JsonadmControllerTest.php)
- [tests/Controller/ResolveControllerTest.php](tests/Controller/ResolveControllerTest.php)
- [views/jqadm/index.blade.php](views/jqadm/index.blade.php)

</details>



The Admin Interface in Aimeos Laravel provides a comprehensive backend management system for e-commerce operations. This documentation describes the architecture, components, and functionality of the administrative interface, which includes a jQuery-based user interface (JQAdm), a JSON REST API (JSONAdm), and a GraphQL API.

For information about the frontend shop functionality, see [Frontend Shop](#4). For API integration details, see [API Layer](#6).

## 1. Overview and Architecture

The Aimeos administrative interface provides tools for managing all aspects of an e-commerce system, including:

- Product catalog management
- Order processing
- Customer management
- Content management
- System configuration
- Analytics and reporting

```mermaid
flowchart TB
    subgraph "Admin Interface Components"
        direction TB
        AdminUI["Admin UI (JQAdm)"]
        JSONAPI["JSON REST API (JSONAdm)"]
        GraphQLAPI["GraphQL API"]
    end

    subgraph "Middleware"
        direction TB
        Auth["Authentication"]
        Authorization["Authorization"]
    end

    subgraph "Controllers"
        direction TB
        JqadmController["JqadmController"]
        JsonadmController["JsonadmController"]
        GraphqlController["GraphqlController"]
    end

    subgraph "Context System"
        direction TB
        ContextManager["Context Service"]
        I18n["Internationalization"]
        Config["Configuration"]
        View["View Rendering"]
    end

    subgraph "Data Access"
        direction TB
        Managers["Domain Managers"]
        Database[(Database)]
    end

    Browser["Administrator Browser"] --> Auth
    Auth --> Authorization
    Authorization --> Controllers

    JqadmController --> AdminUI
    JsonadmController --> JSONAPI
    GraphqlController --> GraphQLAPI

    Controllers --> ContextManager
    ContextManager --> Managers
    Managers --> Database

    ContextManager --> I18n
    ContextManager --> Config
    ContextManager --> View
```

Sources: [src/Controller/JqadmController.php:20-300](), [routes/aimeos.php:1-84]()

The Admin Interface follows a layered architecture:

1. **Routes and Middleware** - Define URL endpoints and apply authentication/authorization
2. **Controllers** - Process requests and coordinate between components
3. **Admin Clients** - Implement business logic and interface rendering
4. **Context System** - Provides access to configuration, database, and other resources
5. **Domain Managers** - Handle data persistence and business rules

This separation of concerns allows for flexible customization while maintaining a clean architecture.

## 2. Authentication and Authorization

The Admin Interface is protected by:

1. **Authentication** - Using Laravel's built-in authentication system
2. **Role-based authorization** - Configurable roles control access to admin functions

```mermaid
sequenceDiagram
    participant Admin as "Administrator"
    participant Router as "Laravel Router"
    participant Auth as "Auth Middleware"
    participant JQAdm as "JQAdm Controller"
    participant Policy as "Authorization Policy"
    participant Admin_Client as "Admin Client"

    Admin->>Router: Access admin URL
    Router->>Auth: Check authentication
    
    alt Not authenticated
        Auth->>Admin: Redirect to login
    else Is authenticated
        Auth->>JQAdm: Forward request
        JQAdm->>Policy: authorize('admin', [roles])
        
        alt Not authorized
            Policy->>JQAdm: Throw AuthorizationException
            JQAdm->>Admin: 403 Forbidden
        else Is authorized
            Policy->>JQAdm: Allow access
            JQAdm->>Admin_Client: Create admin client
            Admin_Client->>JQAdm: Return HTML content
            JQAdm->>Admin: Display admin interface
        end
    end
```

Sources: [src/Controller/JqadmController.php:30-36](), [src/Controller/JqadmController.php:65-69](), [routes/aimeos.php:16-18]()

Authorization is implemented in the controller methods, checking if the user has the required roles:

```php
if( config( 'shop.authorize', true ) ) {
    $this->authorize( 'admin', [JqadmController::class, config( 'shop.roles', ['admin', 'editor'] )] );
}
```

Routes are configured with the 'auth' middleware to enforce authentication:

```php
if( ( $conf = config( 'shop.routes.jqadm', ['prefix' => 'admin/{site}/jqadm', 'middleware' => ['web', 'auth']] ) ) !== false ) {
    Route::group( $conf, function() {
        // Admin routes...
    });
}
```

## 3. jQuery Admin Interface (JQAdm)

The jQuery-based admin interface (JQAdm) provides a feature-rich web UI for administration. It is the primary interface for human administrators.

### 3.1 JQAdm Controller

The JQAdm controller handles HTTP requests for the admin interface and maps them to appropriate operations:

| Action | HTTP Method | Purpose |
|--------|-------------|---------|
| fileAction | GET | Serves CSS and JS assets for the admin interface |
| batchAction | POST | Performs operations on multiple items at once |
| copyAction | GET/POST | Creates a copy of an existing item |
| createAction | GET/POST | Creates a new item |
| deleteAction | POST | Removes one or more items |
| exportAction | GET/POST | Exports data for reporting or integration |
| getAction | GET | Retrieves a single item |
| importAction | POST | Imports data from external sources |
| saveAction | POST | Updates an existing item |
| searchAction | GET/POST | Searches for items based on criteria |

Sources: [src/Controller/JqadmController.php:30-245](), [tests/Controller/JqadmControllerTest.php:5-119]()

### 3.2 JQAdm Routes

The admin interface routes follow a RESTful pattern:

```mermaid
graph LR
    subgraph "JQAdm Routes"
        direction LR
        root["admin/{site}/jqadm"] --> file["file/{name}/{locale}"]
        root --> batch["batch/{resource}"]
        root --> copy["copy/{resource}/{id}"]
        root --> create["create/{resource}"]
        root --> delete["delete/{resource}/{id?}"]
        root --> export["export/{resource}"]
        root --> get["get/{resource}/{id}"]
        root --> import["import/{resource}"]
        root --> save["save/{resource}"]
        root --> search["search/{resource}"]
    end

    subgraph "Route Parameters"
        direction TB
        site["site - Shop site code"]
        resource["resource - Entity type (product, order, etc.)"]
        id["id - Entity identifier"]
        locale["locale - Language code"]
        name["name - Asset filename"]
    end
```

Sources: [routes/aimeos.php:16-71]()

All routes include a `site` parameter to support multi-site installations.

### 3.3 Admin UI Template

The admin interface uses a main Blade template (`views/jqadm/index.blade.php`) that provides:

1. HTML structure and DOCTYPE
2. CSS and JavaScript imports
3. Meta tags for security and responsiveness
4. Light/dark theme support
5. Content container for dynamic content

Sources: [views/jqadm/index.blade.php:1-49]()

## 4. JSON REST API (JSONAdm)

The JSONAdm component provides a RESTful API for programmatic administration of the e-commerce system. This can be used for:

- Custom admin tools
- Integration with external systems
- Automation scripts

### 4.1 JSON API Routes

The JSONAdm routes follow standard REST conventions:

| HTTP Method | Route | Action | Purpose |
|-------------|-------|--------|---------|
| DELETE | /jsonadm/{resource}/{id?} | deleteAction | Remove resource(s) |
| GET | /jsonadm/{resource}/{id?} | getAction | Retrieve resource(s) |
| PATCH | /jsonadm/{resource}/{id?} | patchAction | Partially update resource(s) |
| POST | /jsonadm/{resource}/{id?} | postAction | Create new resource(s) |
| PUT | /jsonadm/{resource}/{id?} | putAction | Replace resource(s) |
| OPTIONS | /jsonadm/{resource?} | optionsAction | Get metadata about resources |

Sources: [routes/aimeos.php:87-122](), [tests/Controller/JsonadmControllerTest.php:5-211]()

### 4.2 JSON API Data Format

The JSONAdm API follows a standard format for data exchange:

```
{
  "data": {
    "type": "resource-type",
    "id": "resource-id",
    "attributes": {
      "property1": "value1",
      "property2": "value2"
    }
  },
  "meta": {
    "total": 1
  }
}
```

For bulk operations, multiple items can be included in the `data` array.

Sources: [tests/Controller/JsonadmControllerTest.php:53-55](), [tests/Controller/JsonadmControllerTest.php:115-119]()

## 5. GraphQL API

The GraphQL API provides a modern, query-based approach to accessing and modifying administrative data. This is particularly useful for:

- Complex data requirements with a single request
- Custom admin interfaces with precise data needs
- Mobile admin applications

### 5.1 GraphQL Routes

The GraphQL API is exposed through a single endpoint:

```
POST /admin/{site}/graphql
```

All GraphQL operations (queries, mutations, and subscriptions) are handled through this single endpoint with POST requests.

Sources: [routes/aimeos.php:74-84]()

### 5.2 GraphQL Authentication

Like the other admin interfaces, the GraphQL API is protected by authentication and authorization:

```php
if( ( $conf = config( 'shop.routes.graphql', ['prefix' => 'admin/{site}/graphql', 'middleware' => ['web', 'auth']] ) ) !== false ) {
    // GraphQL route definition...
}
```

Sources: [routes/aimeos.php:74-76]()

## 6. Creating Admin Context

A key aspect of the admin interface is the creation of a proper context for operations. The context encapsulates:

- Site configuration
- User permissions
- Locale settings
- Resource access

```mermaid
sequenceDiagram
    participant Controller as "JqadmController"
    participant ContextSvc as "Context Service"
    participant I18n as "I18n Service"
    participant Locale as "Locale Service"
    participant SiteManager as "Site Manager"
    participant View as "View Service"
    participant AdminClient as "Admin Client"

    Controller->>ContextSvc: get(false, 'backend')
    ContextSvc->>Controller: context
    Controller->>I18n: get([lang, 'en'])
    I18n->>Controller: i18n objects
    Controller->>context: setI18n(i18n objects)
    Controller->>Locale: getBackend(context, site)
    Locale->>Controller: locale
    Controller->>context: setLocale(locale)
    Controller->>SiteManager: find(site)
    SiteManager->>Controller: siteItem
    Controller->>context: config()->apply(siteConfig)
    Controller->>View: create(context, paths, lang)
    View->>Controller: view
    Controller->>context: setView(view)
    Controller->>AdminClient: create(context, aimeos, resource)
    AdminClient->>Controller: client
```

Sources: [src/Controller/JqadmController.php:253-278]()

The controller's `createAdmin()` method creates this context with proper configuration:

1. Gets the context from the service
2. Sets internationalization objects
3. Sets locale with site and language
4. Applies site-specific configuration
5. Creates and sets the view with proper templates
6. Creates the admin client with the configured context

## 7. Customization

The Admin Interface can be customized in several ways:

1. **Route Configuration** - Adjusting route prefixes, middleware, etc. in your Laravel configuration
2. **Templates** - Overriding the admin templates in your Laravel views
3. **Themes** - Creating custom themes for the admin interface
4. **Authorization** - Configuring custom roles and permissions

Example route configuration in `config/shop.php`:

```php
'routes' => [
    'jqadm' => [
        'prefix' => 'custom-admin/{site}/jqadm',
        'middleware' => ['web', 'auth', 'custom.admin.middleware'],
    ],
],
```

## 8. Admin Interface Components

The admin interface is composed of various components for different resources:

| Resource | Purpose |
|----------|---------|
| product | Manage products, variants, and attributes |
| catalog | Manage categories and navigation |
| attribute | Manage product attributes and types |
| customer | Manage customer accounts |
| order | Process and manage orders |
| stock | Track inventory levels |
| service | Configure payment and delivery methods |
| supplier | Manage suppliers and manufacturers |
| coupon | Create and manage discount codes |
| locale | Configure languages, currencies, and sites |
| plugin | Manage system plugins and extensions |
| dashboard | Overview and reports |

Each resource has its own set of views and controllers for list, detail, and configuration operations.

## Summary

The Aimeos Laravel Admin Interface provides a comprehensive set of tools for managing an e-commerce system:

1. A user-friendly jQuery-based UI for human administrators
2. A RESTful JSON API for system integration
3. A GraphQL API for complex data operations
4. Proper authentication and authorization
5. Customizable routes, templates, and behavior

Understanding the admin interface architecture helps both users and developers effectively utilize and extend the Aimeos e-commerce framework.

---

# Page: JQAdm Controller

# JQAdm Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [routes/aimeos.php](routes/aimeos.php)
- [src/Base/Shop.php](src/Base/Shop.php)
- [src/Controller/JqadmController.php](src/Controller/JqadmController.php)
- [src/Controller/ResolveController.php](src/Controller/ResolveController.php)
- [tests/Base/AimeosTest.php](tests/Base/AimeosTest.php)
- [tests/Base/ContextTest.php](tests/Base/ContextTest.php)
- [tests/Controller/JqadmControllerTest.php](tests/Controller/JqadmControllerTest.php)
- [tests/Controller/JsonadmControllerTest.php](tests/Controller/JsonadmControllerTest.php)
- [tests/Controller/ResolveControllerTest.php](tests/Controller/ResolveControllerTest.php)
- [views/jqadm/index.blade.php](views/jqadm/index.blade.php)

</details>



The JQAdm Controller is the primary backend component that powers the JavaScript/jQuery-based administration interface in Aimeos Laravel. It handles all HTTP requests related to the admin panel, including resource management operations (CRUD), file serving, and data import/export functions. This controller is responsible for rendering the admin interface and processing all administrative actions.

For information about the JSON REST-based admin interface, see [JSONAdm Controller](#5.2).

## Position in System Architecture

The JQAdm Controller operates as part of the administration interface layer in the Aimeos Laravel ecosystem. It serves as a bridge between HTTP requests and the core Aimeos administration functionality.

```mermaid
flowchart TD
    subgraph "HTTP Layer"
        Routes["Laravel Routes<br>('/admin/{site}/jqadm/*')"]
        WebAuth["Web & Auth<br>Middleware"]
    end
    
    subgraph "Controller Layer"
        JQAdm["JqadmController<br>(Administration UI)"]
    end
    
    subgraph "Core Components"
        Context["Aimeos Context"]
        View["View System"]
        AimeosObject["Aimeos Object"]
    end
    
    subgraph "Admin Interface"
        AdminClient["Admin JQAdm Client"]
    end
    
    subgraph "Resources"
        Products["Products"]
        Categories["Categories"]
        Orders["Orders"]
        Customers["Customers"]
        Other["Other Resources..."]
    end
    
    Routes --> WebAuth
    WebAuth --> JQAdm
    JQAdm --> Context
    JQAdm --> View
    JQAdm --> AimeosObject
    JQAdm --> AdminClient
    AdminClient --> Resources
```

Sources: [src/Controller/JqadmController.php:9-21](), [routes/aimeos.php:16-71]()

## Route Structure

The JQAdm Controller is mapped to multiple routes, all following the pattern `/admin/{site}/jqadm/...`. These routes are defined in the Aimeos routes file with middleware for web and authentication protection.

| Route Pattern | Method | Action | Purpose |
|---------------|--------|--------|---------|
| `/file/{name}/{locale}` | GET | fileAction | Serve CSS/JS files for admin interface |
| `/batch/{resource}` | POST | batchAction | Execute batch operations on resources |
| `/copy/{resource}/{id}` | GET/POST | copyAction | Copy a resource |
| `/create/{resource}` | GET/POST | createAction | Create a new resource |
| `/delete/{resource}/{id?}` | POST | deleteAction | Delete a resource |
| `/export/{resource}` | GET/POST | exportAction | Export resource data |
| `/get/{resource}/{id}` | GET | getAction | Retrieve a specific resource |
| `/import/{resource}` | POST | importAction | Import resource data |
| `/save/{resource}` | POST | saveAction | Save a resource |
| `/search/{resource}` | GET/POST | searchAction | Search for resources |

Sources: [routes/aimeos.php:16-71]()

## Request Processing Flow

The controller follows a consistent pattern for processing requests, with authorization checks, context initialization, and response generation.

```mermaid
sequenceDiagram
    participant Client as Browser/Client
    participant Router as Laravel Router
    participant JqCtrl as JqadmController
    participant Auth as Authorization
    participant AdminObj as Admin JQAdm Client
    participant Context as Aimeos Context
    participant View as View System
    
    Client->>Router: HTTP Request to admin route
    Router->>JqCtrl: Route to appropriate action
    
    JqCtrl->>Auth: Check authorization
    Auth-->>JqCtrl: Authorized/Unauthorized
    
    alt Not Authorized
        JqCtrl-->>Client: 403 Forbidden
    else Authorized
        JqCtrl->>JqCtrl: createAdmin()
        JqCtrl->>Context: Initialize context
        JqCtrl->>View: Create view
        JqCtrl->>AdminObj: Create Admin JQAdm client
        
        JqCtrl->>AdminObj: Execute action (create/get/save/etc.)
        AdminObj-->>JqCtrl: HTML content
        
        JqCtrl->>JqCtrl: getHtml()
        JqCtrl-->>Client: HTTP Response
    end
```

Sources: [src/Controller/JqadmController.php:25-299]()

## Key Components and Methods

### Controller Actions

The controller provides multiple actions that handle different types of requests to the admin interface:

1. **File Action** - Serves JavaScript and CSS files needed by the admin interface
   ```php
   public function fileAction()
   ```

2. **Resource Management Actions** - Handle CRUD operations on resources:
   ```php
   public function createAction()  // Create new resources
   public function getAction()     // Retrieve a resource
   public function saveAction()    // Save a resource
   public function deleteAction()  // Delete a resource
   ```

3. **Advanced Operations** - Handle more complex operations:
   ```php
   public function copyAction()    // Copy a resource
   public function searchAction()  // Search for resources
   public function exportAction()  // Export data
   public function importAction()  // Import data
   public function batchAction()   // Perform batch operations
   ```

Sources: [src/Controller/JqadmController.php:30-245]()

### Supporting Methods

The controller includes two key supporting methods that are used by all action methods:

1. **createAdmin()** - Creates and configures the Admin JQAdm client:
   ```php
   protected function createAdmin() : \Aimeos\Admin\JQAdm\Iface
   ```
   This method:
   - Retrieves the site, language, and resource from the request
   - Creates an Aimeos context object for the backend
   - Sets up internationalization
   - Configures the locale
   - Creates and configures the view object
   - Returns the JQAdm client for the requested resource

2. **getHtml()** - Generates the HTML response:
   ```php
   protected function getHtml(string $content)
   ```
   This method:
   - Retrieves site and language information
   - Renders the admin interface template with the content

Sources: [src/Controller/JqadmController.php:253-299]()

## Authorization and Security

The JQAdm Controller uses Laravel's authorization system to control access to admin functions. Each action method includes an authorization check to ensure the user has the necessary permissions.

```php
if( config( 'shop.authorize', true ) ) {
    $this->authorize( 'admin', [JqadmController::class, config( 'shop.roles', ['admin', 'editor'] )] );
}
```

This check verifies that the user has the 'admin' ability for the JqadmController, with roles configured in shop.roles (defaulting to 'admin' and 'editor').

The controller also includes Laravel's `AuthorizesRequests` trait to enable the authorization functionality.

Sources: [src/Controller/JqadmController.php:22](), [src/Controller/JqadmController.php:32-34]()

## View Rendering

The controller uses a dedicated template (`views/jqadm/index.blade.php`) to render the administration interface. This template:

1. Sets up a basic HTML structure
2. Configures Content Security Policy headers (when not in debug mode)
3. Loads CSS and JavaScript files
4. Supports both LTR and RTL layouts
5. Includes a theme toggle (light/dark mode)
6. Renders the content generated by the JQAdm client

Sources: [views/jqadm/index.blade.php:1-49](), [src/Controller/JqadmController.php:292-298]()

## Technical Architecture

The following diagram illustrates the technical architecture and class relationships of the JQAdm Controller system:

```mermaid
classDiagram
    class JqadmController {
        +fileAction()
        +batchAction()
        +copyAction()
        +createAction()
        +deleteAction()
        +exportAction()
        +getAction()
        +importAction() 
        +saveAction()
        +searchAction()
        #createAdmin()
        #getHtml(string content)
    }
    
    class AdminController {
        +indexAction()
    }
    
    class AuthorizesRequests {
        +authorize()
    }
    
    class Context {
        +get(bool $locale, string $type)
    }
    
    class View {
        +create()
    }
    
    class AimeosInterface {
        +get()
        +getTemplatePaths()
    }
    
    class AdminJQAdmInterface {
        +create()
        +batch()
        +copy()
        +create() 
        +delete()
        +export()
        +get()
        +import()
        +save()
        +search()
    }
    
    JqadmController --|> AdminController: extends
    JqadmController --* AuthorizesRequests: uses trait
    JqadmController --> Context: creates context
    JqadmController --> View: creates view
    JqadmController --> AimeosInterface: uses
    JqadmController --> AdminJQAdmInterface: creates and calls
```

Sources: [src/Controller/JqadmController.php:20-300]()

## Integration with Laravel

The JQAdm Controller integrates with Laravel using several key mechanisms:

1. **Laravel Routing**: Uses Laravel's routing system to map URLs to controller actions
2. **Laravel Authorization**: Uses the AuthorizesRequests trait for permission checks
3. **Laravel Views**: Utilizes Laravel's Blade templating for rendering responses
4. **Laravel Session**: Accesses the Laravel session for various operations
5. **Laravel Request/Response**: Uses Laravel's HTTP request and response objects

This integration ensures that the Aimeos admin interface works seamlessly within a Laravel application while leveraging Laravel's security and request handling features.

Sources: [src/Controller/JqadmController.php:11-14](), [routes/aimeos.php:16-71]()

## Usage Example

A typical usage scenario involves the administrator navigating to a URL like:

```
/admin/default/jqadm/search/product
```

This request flow would be:

1. Laravel routes the request to `JqadmController@searchAction`
2. The controller checks if the user is authorized
3. It creates an Admin JQAdm client for the 'product' resource
4. The client executes the search operation and generates HTML
5. The controller wraps the HTML in the admin template
6. The response is returned to the browser

The admin interface would display a list of products with options for filtering, sorting, and performing various operations.

Sources: [src/Controller/JqadmController.php:232-245](), [tests/Controller/JqadmControllerTest.php:109-119]()

## Conclusion

The JQAdm Controller is a vital component in the Aimeos Laravel e-commerce framework, providing the server-side logic for the administration interface. It handles all HTTP requests for the admin panel, ensures proper authorization, and orchestrates the interaction between the Laravel application and the Aimeos core components.

By leveraging Laravel's routing, authentication, and view systems, the controller provides a seamless integration between the Aimeos admin interface and Laravel applications, enabling comprehensive e-commerce management capabilities.

---

# Page: JSONAdm Controller

# JSONAdm Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/shop.php](config/shop.php)
- [src/Controller/AdminController.php](src/Controller/AdminController.php)
- [src/Controller/GraphqlController.php](src/Controller/GraphqlController.php)
- [src/Controller/JsonadmController.php](src/Controller/JsonadmController.php)
- [tests/Base/AimeosTest.php](tests/Base/AimeosTest.php)
- [tests/Base/ContextTest.php](tests/Base/ContextTest.php)
- [tests/Controller/JqadmControllerTest.php](tests/Controller/JqadmControllerTest.php)
- [tests/Controller/JsonadmControllerTest.php](tests/Controller/JsonadmControllerTest.php)

</details>



The JSONAdm Controller is a core component of the Aimeos Laravel e-commerce framework that provides a RESTful JSON API for administrative operations. This controller enables programmatic access to the backend resources of the Aimeos system, allowing developers to manage products, orders, customers, and other shop resources through structured API calls.

For information about the JavaScript-based admin interface, see [JQAdm Controller](#5.1).

## Overview

The JSONAdm Controller functions as the server-side handler for administrative API requests, enabling developers to perform CRUD (Create, Read, Update, Delete) operations on Aimeos resources via JSON-based HTTP requests. This controller is particularly useful for integrating the Aimeos admin backend with custom administrative tools, external systems, or creating automated workflows.

```mermaid
flowchart TD
    subgraph "Client Applications"
        ExternalApp["External App"]
        CustomAdmin["Custom Admin Interface"]
        IntegrationScript["Integration Script"]
    end

    subgraph "Aimeos JSONAdm Controller"
        JsonadmController["JsonadmController"]
        createAdmin["createAdmin()"]
        
        subgraph "HTTP Actions"
            getAction["getAction()"]
            postAction["postAction()"]
            patchAction["patchAction()"]
            deleteAction["deleteAction()"]
            optionsAction["optionsAction()"]
            putAction["putAction()"]
        end
    end
    
    subgraph "Aimeos Core"
        AdminJsonAdm["Aimeos\\Admin\\JsonAdm"]
        Context["Context Object"]
        Managers["Domain Managers"]
        Database[(Database)]
    end
    
    ExternalApp -->|"HTTP Request"| JsonadmController
    CustomAdmin -->|"HTTP Request"| JsonadmController
    IntegrationScript -->|"HTTP Request"| JsonadmController
    
    JsonadmController --> createAdmin
    createAdmin --> AdminJsonAdm
    
    HTTP Actions --> AdminJsonAdm
    
    AdminJsonAdm --> Context
    Context --> Managers
    Managers --> Database
```

Sources: [src/Controller/JsonadmController.php:22-144]()

## Architecture

The JSONAdm Controller is built on Laravel's routing system and implements a standardized RESTful API interface. It acts as a thin wrapper around the Aimeos Admin JsonAdm core component, providing the necessary context and routing for handling API requests within a Laravel application.

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Route as "Laravel Router"
    participant JsonadmCtrl as "JsonadmController"
    participant Auth as "Authorization"
    participant AdminJsonadm as "Aimeos\Admin\JsonAdm"
    participant Context as "Context"
    participant Database as "Database"
    
    Client->>Route: HTTP Request (GET, POST, etc.)
    Route->>JsonadmCtrl: Route to appropriate action
    JsonadmCtrl->>Auth: Check authorization
    
    alt Authorization Failed
        Auth-->>JsonadmCtrl: Unauthorized
        JsonadmCtrl-->>Client: 401 Unauthorized
    else Authorization Successful
        Auth-->>JsonadmCtrl: Authorized
        JsonadmCtrl->>JsonadmCtrl: createAdmin()
        JsonadmCtrl->>Context: Get/Configure Context
        Context-->>JsonadmCtrl: Configured Context
        JsonadmCtrl->>AdminJsonadm: Create JsonAdm instance
        AdminJsonadm-->>JsonadmCtrl: JsonAdm instance
        JsonadmCtrl->>AdminJsonadm: Call appropriate method (get, post, etc.)
        AdminJsonadm->>Database: Perform database operations
        Database-->>AdminJsonadm: Database results
        AdminJsonadm-->>JsonadmCtrl: JSON response
        JsonadmCtrl-->>Client: HTTP Response with JSON data
    end
```

Sources: [src/Controller/JsonadmController.php:26-120](), [tests/Controller/JsonadmControllerTest.php:5-191]()

## Controller Actions

The JSONAdm Controller provides a set of standard RESTful actions that map to HTTP methods:

| HTTP Method | Controller Action | Purpose | 
|-------------|-------------------|---------|
| GET | getAction() | Retrieve resources or collections |
| POST | postAction() | Create new resources |
| PATCH | patchAction() | Partially update resources |
| PUT | putAction() | Replace resources (not fully implemented) |
| DELETE | deleteAction() | Remove resources |
| OPTIONS | optionsAction() | Get information about available resources and operations |

Each action handles the corresponding HTTP request, performs authorization checks, and delegates the actual processing to the Aimeos Admin JsonAdm core component.

Sources: [src/Controller/JsonadmController.php:33-120]()

## Authentication and Authorization

The JSONAdm Controller implements Laravel's `AuthorizesRequests` trait to handle authorization for admin operations. By default, it checks if the user has the necessary permissions to access administrative functions based on their roles.

```php
if( config( 'shop.authorize', true ) ) {
    $this->authorize( 'admin', [JsonadmController::class, array_merge( config( 'shop.roles', ['admin', 'editor'] ), ['api'] )] );
}
```

The controller adds the 'api' role to the configured admin roles to allow API access. This mechanism ensures that only authorized users can perform administrative operations through the API.

Sources: [src/Controller/JsonadmController.php:35-37](), [config/shop.php:10]()

## Route Configuration

The JSONAdm routes are configured in the `shop.php` configuration file. By default, the routes are defined as:

```php
'jsonadm' => ['prefix' => 'admin/{site}/jsonadm', 'middleware' => ['web', 'auth']]
```

This configuration can be customized to fit specific requirements, such as changing the URL prefix or adding additional middleware for security or logging purposes.

Sources: [config/shop.php:19]()

## Creating the JsonAdm Instance

The JSONAdm Controller uses a factory method `createAdmin()` to create an instance of the `\Aimeos\Admin\JsonAdm\Iface` interface which handles the actual API operations:

```mermaid
flowchart TD
    subgraph "createAdmin() Method"
        A["Start"]
        B["Get site code from route/request"]
        C["Get language code"]
        D["Get resource from route"]
        E["Get Aimeos Bootstrap"]
        F["Get template paths"]
        G["Create context"]
        H["Set i18n in context"]
        I["Set locale in context"]
        J["Set view in context"]
        K["Create Admin\JsonAdm instance"]
        L["Return JsonAdm instance"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

This method:
1. Extracts parameters like site code, language, and resource from the request
2. Creates and configures a context object with internationalization, locale, and view
3. Creates and returns an instance of `\Aimeos\Admin\JsonAdm` for the specified resource

Sources: [src/Controller/JsonadmController.php:128-143]()

## Usage Examples

Based on the test cases, here are examples of how to interact with the JSONAdm Controller:

### List Resources (OPTIONS)

To get information about available resources:

```
OPTIONS /admin/{site}/jsonadm
```

Response will include metadata about available resources.

### Get a Specific Resource

To retrieve a specific resource:

```
GET /admin/{site}/jsonadm/{resource}/{id}
```

For example, to get a product with ID 123:

```
GET /admin/default/jsonadm/product/123
```

### Create a New Resource

To create a new resource:

```
POST /admin/{site}/jsonadm/{resource}
Content-Type: application/json

{
  "data": {
    "type": "product",
    "attributes": {
      "product.code": "test",
      "product.label": "Test product"
    }
  }
}
```

### Batch Creation

To create multiple resources at once:

```
POST /admin/{site}/jsonadm/{resource}
Content-Type: application/json

{
  "data": [
    {
      "type": "product",
      "attributes": {
        "product.code": "test1",
        "product.label": "Test product 1"
      }
    },
    {
      "type": "product",
      "attributes": {
        "product.code": "test2",
        "product.label": "Test product 2"
      }
    }
  ]
}
```

### Update a Resource

To update an existing resource:

```
PATCH /admin/{site}/jsonadm/{resource}/{id}
Content-Type: application/json

{
  "data": {
    "type": "product",
    "attributes": {
      "product.label": "Updated product label"
    }
  }
}
```

### Delete a Resource

To delete a resource:

```
DELETE /admin/{site}/jsonadm/{resource}/{id}
```

Sources: [tests/Controller/JsonadmControllerTest.php:5-191]()

## Filtering and Sorting

The JSONAdm API supports filtering and sorting capabilities when retrieving collections of resources:

### Filtering

```
GET /admin/{site}/jsonadm/{resource}?filter[operator][property]=value
```

For example:
```
GET /admin/default/jsonadm/product?filter[=~][product.code]=test
```

### Complex Filtering

Multiple filters can be combined:

```
GET /admin/default/jsonadm/stock/type?filter[&&][][=~][stock.type.code]=laravel&filter[&&][][==][stock.type.label]=laravel2
```

### Sorting

```
GET /admin/{site}/jsonadm/{resource}?sort=property
```

For example:
```
GET /admin/default/jsonadm/product?sort=product.code
```

### Pagination

```
GET /admin/{site}/jsonadm/{resource}?page[offset]=0&page[limit]=10
```

Sources: [tests/Controller/JsonadmControllerTest.php:156-163]()

## Error Handling

The JSONAdm Controller follows standard HTTP status codes for indicating success or failure:

- 200: Successful operation
- 201: Resource created successfully
- 401: Unauthorized access
- 404: Resource not found
- 500: Server error

Error responses include JSON-formatted information about the error that occurred.

Sources: [tests/Controller/JsonadmControllerTest.php:106-191]()

## Relationship with Other Controllers

The JSONAdm Controller is part of the admin interface ecosystem in Aimeos Laravel:

```mermaid
flowchart LR
    subgraph "Admin Controllers"
        JQAdm["JQAdm Controller (UI)"]
        JSONAdm["JSONAdm Controller (API)"]
        GraphQL["GraphQL Controller (API)"]
        Admin["Admin Controller (Entry)"]
    end
    
    subgraph "Authentication/Authorization"
        Auth["Laravel Auth"]
        Gates["Laravel Gates"]
    end
    
    subgraph "Admin Interfaces"
        AdminUI["JavaScript Admin UI"]
        API["Admin REST API"]
        GQL["GraphQL API"]
    end
    
    Admin --> JQAdm
    JQAdm --> AdminUI
    AdminUI -.->|"API Calls"| JSONAdm
    
    JSONAdm --> API
    GraphQL --> GQL
    
    Auth --> Admin
    Auth --> JQAdm
    Auth --> JSONAdm
    Auth --> GraphQL
    
    Gates --> Admin
    Gates --> JQAdm
    Gates --> JSONAdm
    Gates --> GraphQL
```

Sources: [src/Controller/JsonadmController.php:22-144](), [src/Controller/GraphqlController.php:21-48](), [src/Controller/AdminController.php:22-55]()

## Conclusion

The JSONAdm Controller provides a powerful RESTful API for administrative operations in Aimeos Laravel, enabling developers to programmatically manage e-commerce resources. By following RESTful principles and providing comprehensive CRUD operations, it allows for flexible integration with external systems and custom admin interfaces.

---

# Page: Admin Templates

# Admin Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [routes/aimeos.php](routes/aimeos.php)
- [src/Base/Shop.php](src/Base/Shop.php)
- [src/Controller/JqadmController.php](src/Controller/JqadmController.php)
- [src/Controller/ResolveController.php](src/Controller/ResolveController.php)
- [src/helpers.php](src/helpers.php)
- [tests/Controller/ResolveControllerTest.php](tests/Controller/ResolveControllerTest.php)
- [views/jqadm/index.blade.php](views/jqadm/index.blade.php)

</details>



This page documents the administration interface template system in Aimeos Laravel. It covers the structure, customization, and implementation of the templates used in the backend administration panel. For information about frontend templates, see [Frontend Templates](#4.5).

The admin interface in Aimeos is built on jQuery and uses a set of templates to render various administration panels for managing products, categories, orders, customers, and other e-commerce entities.

## Template Structure and Organization

The Aimeos admin interface uses a templating system based on Laravel Blade templates. The main template file serves as a container that loads necessary CSS and JavaScript files and provides the basic layout structure.

### Main Template

The main admin template is located at `views/jqadm/index.blade.php`. This template provides:

- HTML document structure 
- CSS and JavaScript inclusions
- Light/dark theme toggle
- Logout functionality
- Main content container

The template receives content from various admin panels and embeds it within the layout structure.

```php
// Main content inclusion in index.blade.php
<?= $content ?>
```

Sources: [views/jqadm/index.blade.php:1-49]()

### Template Rendering Flow

The following diagram illustrates how admin templates are processed and rendered:

```mermaid
sequenceDiagram
    participant "Browser" as Browser
    participant "JqadmController" as JQAdmCtrl
    participant "createAdmin()" as CreateAdmin
    participant "getHtml()" as GetHtml
    participant "index.blade.php" as Template
    participant "Admin\JQAdm" as JQAdm

    Browser->>JQAdmCtrl: HTTP Request
    JQAdmCtrl->>CreateAdmin: Create admin client
    CreateAdmin->>JQAdm: Create JQAdm client for resource
    JQAdm-->>CreateAdmin: Return JQAdm instance
    CreateAdmin-->>JQAdmCtrl: Return configured admin client
    JQAdmCtrl->>JQAdm: Call action method (search, get, etc.)
    JQAdm-->>JQAdmCtrl: Return generated HTML content
    JQAdmCtrl->>GetHtml: Pass content to getHtml()
    GetHtml->>Template: Render with content, site, locale
    Template-->>GetHtml: Return complete HTML page
    GetHtml-->>JQAdmCtrl: Return view
    JQAdmCtrl-->>Browser: Send HTML response
```

Sources: [src/Controller/JqadmController.php:246-299](), [views/jqadm/index.blade.php:1-49]()

## Template Integration with Controller

The admin templates are rendered through the `JqadmController`, which handles various admin operations and prepares the data needed by the templates.

### Controller Structure

The `JqadmController` contains methods for different CRUD operations:

- `batchAction()` - Batch operations on resources
- `copyAction()` - Copy a resource
- `createAction()` - Create a new resource
- `deleteAction()` - Delete a resource
- `exportAction()` - Export resources
- `getAction()` - Retrieve a resource
- `importAction()` - Import resources
- `saveAction()` - Save changes to a resource
- `searchAction()` - Search for resources

Each action renders a specific admin panel and passes the generated HTML to the main template.

Sources: [src/Controller/JqadmController.php:64-245]()

### Template Context Setup

The controller provides two key methods that handle template rendering:

1. `createAdmin()` - Creates the admin client with proper context
2. `getHtml()` - Renders the template with the generated content

The `createAdmin()` method:
- Sets up the site context
- Configures locale and language
- Creates and configures the view object
- Applies site-specific configuration
- Creates the appropriate JQAdm client

The `getHtml()` method:
- Takes the generated HTML content
- Passes it to the main template (`index.blade.php`)
- Adds site, locale, and theme information

Sources: [src/Controller/JqadmController.php:246-299]()

## Admin Interface Architecture

The following diagram shows how the admin templates fit into the overall architecture:

```mermaid
graph TD
    subgraph "HTTP Layer"
        Routes["Route Definitions"]
        Controller["JqadmController"]
    end
    
    subgraph "Admin Template System"
        MainTemplate["index.blade.php"]
        AdminClient["Admin JQAdm Client"]
        ViewHelper["View Helpers"]
    end
    
    subgraph "Core Components"
        Context["Context System"]
        Config["Configuration"]
        Locale["Locale System"]
        JQAdmBundle["JQAdm Bundle JS/CSS"]
    end
    
    Routes-->Controller
    Controller-->AdminClient
    Controller-->Context
    AdminClient-->ViewHelper
    AdminClient-->Context
    Context-->Config
    Context-->Locale
    Controller-->MainTemplate
    AdminClient-->MainTemplate
    Controller-->JQAdmBundle
    MainTemplate-->JQAdmBundle
```

Sources: [routes/aimeos.php:15-71](), [src/Controller/JqadmController.php:1-300](), [views/jqadm/index.blade.php:1-49]()

## Route Configuration

The admin templates are accessed through routes defined in the Aimeos configuration. The primary route group for the admin interface is configured under `shop.routes.jqadm`.

### Core Admin Routes

| Route Name | HTTP Method | URL Pattern | Controller Action | Purpose |
|------------|-------------|-------------|------------------|---------|
| aimeos_shop_jqadm_file | GET | file/{name}/{locale} | fileAction | Load JS/CSS files |
| aimeos_shop_jqadm_batch | POST | batch/{resource} | batchAction | Batch operations |
| aimeos_shop_jqadm_copy | GET/POST | copy/{resource}/{id} | copyAction | Copy resources |
| aimeos_shop_jqadm_create | GET/POST | create/{resource} | createAction | Create resources |
| aimeos_shop_jqadm_delete | POST | delete/{resource}/{id?} | deleteAction | Delete resources |
| aimeos_shop_jqadm_export | GET/POST | export/{resource} | exportAction | Export resources |
| aimeos_shop_jqadm_get | GET | get/{resource}/{id} | getAction | Retrieve resources |
| aimeos_shop_jqadm_import | POST | import/{resource} | importAction | Import resources |
| aimeos_shop_jqadm_save | POST | save/{resource} | saveAction | Save resources |
| aimeos_shop_jqadm_search | GET/POST | search/{resource} | searchAction | Search resources |

Sources: [routes/aimeos.php:15-71]()

## Template Asset Management

The admin interface loads its CSS and JavaScript files through the `fileAction` method in the `JqadmController`. 

### Asset Bundling

Assets are bundled using the `\Aimeos\Admin\JQAdm\Bundle::get()` method, which combines multiple files into a single response. The main CSS and JS bundles are:

- `vendor-css` - Third-party CSS dependencies
- `index-ltr-css` - LTR (left-to-right) specific styles
- `index-rtl-css` - RTL (right-to-left) specific styles
- `index-css` - Main application styles
- `vendor-js` - Third-party JavaScript dependencies
- `index-js` - Main application JavaScript

```php
// Example of asset loading in template
<link rel="stylesheet" href="<?= airoute( 'aimeos_shop_jqadm_file', ['site' => $site, 'locale' => 'en', 'name' => 'vendor-css'] ) ?>">
```

Sources: [views/jqadm/index.blade.php:15-47](), [src/Controller/JqadmController.php:30-56]()

## Customizing Admin Templates

### Theme Support

The admin interface supports both light and dark themes. The theme is selected by the user and stored in a cookie (`aimeos_backend_theme`).

```php
// Theme toggle buttons
<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" class="bi bi-sun icon btn-theme light-mode" viewBox="0 0 16 16">...</svg>
<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" class="bi bi-moon icon btn-theme dark-mode" viewBox="0 0 16 16">...</svg>
```

The templates adjust their appearance based on the theme class applied to the body element.

Sources: [views/jqadm/index.blade.php:31-38]()

### Template Overriding

The admin templates can be customized by overriding the default templates in your Laravel application. Aimeos uses the following lookup paths for templates:

```mermaid
flowchart TD
    Request["HTTP Request"]-->Controller
    Controller["JqadmController"]-->CreateAdmin["createAdmin()"]
    CreateAdmin-->TemplatePaths["Get Template Paths"]
    TemplatePaths-->CustomPaths["Custom Paths First"]
    TemplatePaths-->CorePaths["Core Paths Last"]
    CustomPaths-->ViewCreation["Create View Object"]
    CorePaths-->ViewCreation
    ViewCreation-->Render["Render Template"]
    Render-->Response["HTTP Response"]
```

The template paths are retrieved with:

```php
$paths = $aimeos->getTemplatePaths('admin/jqadm/templates', $context->locale()->getSiteItem()->getTheme());
```

To override a template, create a corresponding file in your application's template directory structure.

Sources: [src/Controller/JqadmController.php:268]()

## Template Localization

The admin templates support internationalization for multiple languages and right-to-left language support.

### RTL Support

For right-to-left languages (Arabic, Hebrew, etc.), a different CSS file is loaded, and the page direction is set accordingly:

```php
@if( $localeDir == 'rtl' )
    <link rel="stylesheet" href="<?= airoute( 'aimeos_shop_jqadm_file', ['site' => $site, 'locale' => 'en', 'name' => 'index-rtl-css'] ) ?>">
@else
    <link rel="stylesheet" href="<?= airoute( 'aimeos_shop_jqadm_file', ['site' => $site, 'locale' => 'en', 'name' => 'index-ltr-css'] ) ?>">
@endif
```

The `localeDir` parameter is determined in the controller based on the current language:

```php
'localeDir' => in_array( $lang, ['ar', 'az', 'dv', 'fa', 'he', 'ku', 'ur'] ) ? 'rtl' : 'ltr'
```

Sources: [views/jqadm/index.blade.php:16-20](), [src/Controller/JqadmController.php:296]()

## Helper Functions for Admin Templates

The admin templates utilize several helper functions for routing, translations, and configuration access.

### Route Helper

The `airoute()` function is used to generate URLs for admin routes with the proper site and locale parameters:

```php
airoute('aimeos_shop_jqadm_file', ['site' => $site, 'locale' => 'en', 'name' => 'vendor-css'])
```

Sources: [src/helpers.php:9-32](), [views/jqadm/index.blade.php:15-47]()

### Configuration Helper

The `aiconfig()` function retrieves configuration values from the Aimeos configuration:

```php
aiconfig('key', 'default-value')
```

Sources: [src/helpers.php:35-48]()

### Translation Helpers

For internationalization, templates can use:

- `aitrans()` - Translates a single string
- `aitransplural()` - Translates strings with singular/plural forms

Sources: [src/helpers.php:51-90]()

## Authentication and Authorization

The admin templates are protected by Laravel's authentication system and Aimeos' role-based authorization.

### Authorization Checks

Each controller action checks authorization before allowing access:

```php
if( config( 'shop.authorize', true ) ) {
    $this->authorize( 'admin', [JqadmController::class, config( 'shop.roles', ['admin', 'editor'] )] );
}
```

Sources: [src/Controller/JqadmController.php:66-68]()

### Logout Form

The admin template includes a logout form that submits to Laravel's logout route:

```php
<form id="logout-form" action="{{ airoute( 'logout', ['locale' => Request::get( 'locale', app()->getLocale() )] ) }}" method="POST">
    {{ csrf_field() }}
    <button>...</button>
</form>
```

Sources: [views/jqadm/index.blade.php:35-40]()

## Security Considerations

The admin templates implement several security features:

### Content Security Policy

When not in debug mode, the templates set a Content-Security-Policy header to mitigate XSS attacks:

```php
@if( config( 'app.debug' ) !== true )
    <meta http-equiv="Content-Security-Policy" content="default-src 'self' data: blob:; {{ config( 'shop.csp.backend', 'style-src \'unsafe-inline\' \'self\' https://cdnjs.cloudflare.com; script-src \'unsafe-eval\' \'self\'; connect-src \'self\' https://*.deepl.com https://api.openai.com; img-src \'self\' data: blob: https://*.tile.openstreetmap.org https://aimeos.org; frame-src https://www.youtube.com https://player.vimeo.com' ) }}">
@endif
```

Sources: [views/jqadm/index.blade.php:9-11]()

### CSRF Protection

Cross-Site Request Forgery protection is implemented using Laravel's CSRF token system:

```php
<meta name="csrf-token" content="{{ csrf_token() }}" />
```

Sources: [views/jqadm/index.blade.php:7]()

## Related Components

The admin templates work closely with several other components in the system:

1. **JQAdm Controller** - Handles admin operations and renders templates
2. **Context System** - Provides access to resources like database, configuration, and locale
3. **View System** - Renders templates with helper methods
4. **Route Configuration** - Defines URL patterns for admin operations

For more information about these related components, see:
- [Context System](#3.1)
- [View System](#3.2)
- [JQAdm Controller](#5.1)
- [Admin Authentication](#5.4)

---

# Page: Admin Authentication

# Admin Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.coveralls.yml](.coveralls.yml)
- [README.md](README.md)
- [composer.json](composer.json)
- [tests/Base/SupportTest.php](tests/Base/SupportTest.php)

</details>



This page describes the authentication and authorization process for the Aimeos admin interface. It explains how admin users are authenticated, how permissions are checked, and how to set up admin authentication in your Laravel application. For information about API authentication, see [API Authorization](#6.3).

## Overview

Aimeos integrates with Laravel's built-in authentication system to secure the admin interface. The admin panel at `/admin` requires authenticated users with appropriate permissions to access it. Permissions are checked using Laravel's Gate functionality, which is configured to work with Aimeos user roles.

```mermaid
flowchart TD
    A["User Request to /admin"] --> B["Laravel Auth Middleware"]
    B -- "Not authenticated" --> C["Redirect to Login"]
    B -- "Authenticated" --> D["Admin Gate Check"]
    D -- "Has admin permission" --> E["Display Admin Interface"]
    D -- "No admin permission" --> F["Access Denied"]
    
    subgraph "Authorization Logic"
        G["Check if user is superuser"] -- "Yes" --> H["Grant Access"]
        G -- "No" --> I["Check user groups via Support class"]
        I -- "Has required group" --> H
        I -- "No required group" --> J["Deny Access"]
    end
    
    D --> G
```

Sources: [README.md:254-304]()

## Authentication Setup

Aimeos requires Laravel's authentication system to be set up before admin authentication will work. You'll need to use either Laravel Breeze or Jetstream to provide the authentication scaffolding.

### Setting Up Laravel Authentication

1. Install Laravel Breeze (the simpler option):

```bash
composer require laravel/breeze
php artisan breeze:install
npm install && npm run build
```

2. When prompted, select "Blade" for the stack type.

3. Modify the profile routes to avoid conflicts with Aimeos routes by changing `/profile` to `/profile/me` in your `routes/web.php` file:

```php
Route::middleware('auth')->group(function () {
    Route::get('/profile/me', [ProfileController::class, 'edit'])->name('profile.edit');
    Route::patch('/profile/me', [ProfileController::class, 'update'])->name('profile.update');
    Route::delete('/profile/me', [ProfileController::class, 'destroy'])->name('profile.destroy');
});
```

Sources: [README.md:255-279]()

### Configuring Admin Authorization

To enable the admin authorization check, you need to extend the `boot()` method of your `AppServiceProvider` class. This defines how authorization for "admin" is checked:

1. Open `app/Providers/AppServiceProvider.php`
2. Add the following code to the `boot()` method:

```php
public function boot()
{
    // Keep any existing code here
    
    \Illuminate\Support\Facades\Gate::define('admin', function($user, $class, $roles) {
        if( isset( $user->superuser ) && $user->superuser ) {
            return true;
        }
        return app( '\Aimeos\Shop\Base\Support' )->checkUserGroup( $user, $roles );
    });
}
```

This authorization logic does two checks:
1. First, it checks if the user is a superuser
2. If not, it uses the `Support` class to check if the user belongs to the required group(s)

Sources: [README.md:286-304](), [tests/Base/SupportTest.php:1-16]()

## Admin Roles and Permissions

Aimeos supports several predefined roles for admin users, each with different levels of access to the admin interface.

| Role | Flag | Description | Access |
|------|------|-------------|--------|
| Super User | `--super` | Full access to everything | All areas, all sites |
| Admin | `--admin` | Administrative access | Most areas, restricted by site |
| Editor | `--editor` | Content editor access | Limited areas, restricted by site |
| API | `--api` | API access only | API endpoints only |

The roles are implemented through user groups in the Aimeos system, which are checked by the `Support::checkUserGroup()` method when determining if a user has access to a specific area.

```mermaid
classDiagram
    class User {
        +id
        +email
        +password
        +superuser
        +siteid
        +groups[]
    }
    
    class Gate {
        +define(ability, callback)
        +allows(ability, arguments)
        +denies(ability, arguments)
    }
    
    class Support {
        +checkUserGroup(user, roles)
    }
    
    class AdminController {
        +indexAction()
    }
    
    User --> Gate: is checked by
    Gate --> Support: uses
    AdminController --> Gate: checks "admin" ability
```

Sources: [README.md:306-319](), [tests/Base/SupportTest.php:5-15]()

## Creating Admin Accounts

To create an admin account that can access the Aimeos admin interface, use the `aimeos:account` Artisan command:

```bash
php artisan aimeos:account --super <email>
```

The command will prompt for a password. The created account will have full access to the admin interface.

For more restricted accounts, use one of these flags instead:

```bash
php artisan aimeos:account --admin <email>   # Admin access
php artisan aimeos:account --editor <email>  # Editor access
php artisan aimeos:account --api <email>     # API access only
```

Sources: [README.md:306-319]()

## Authentication Flow in Detail

When a user attempts to access the admin interface, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant Route as Laravel Router
    participant Auth as Auth Middleware
    participant AdminCtrl as Admin Controller
    participant Gate as Laravel Gate
    participant Support as Aimeos Support

    User->>Route: GET /admin
    Route->>Auth: Check Authentication
    Auth->>AdminCtrl: User Authenticated
    AdminCtrl->>Gate: Check "admin" ability
    Gate->>Gate: Check if superuser
    alt is superuser
        Gate-->>AdminCtrl: Allow Access
    else not superuser
        Gate->>Support: checkUserGroup(user, roles)
        Support-->>Gate: Result (true/false)
        Gate-->>AdminCtrl: Allow/Deny Access
    end
    AdminCtrl-->>User: Render Admin Interface/Deny Access
```

The admin routes are defined with middleware that checks if the user has access to the admin interface. The `admin` ability is checked using Laravel's Gate system, which delegates to the `Support::checkUserGroup()` method if the user is not a superuser.

Sources: [README.md:286-304](), [tests/Base/SupportTest.php:5-15]()

## Accessing the Admin Interface

After setting up authentication and creating an admin account, you can access the admin interface at:

```
http://your-app-url/admin
```

You'll need to log in with the email address and password of an account with admin privileges. If you're already logged in but with a non-admin account, you'll need to log out first.

Sources: [README.md:380-395]()

## User Group Verification

The `Support::checkUserGroup()` method is responsible for verifying if a user belongs to the required group(s) for accessing admin functionality. This is the second check performed by the admin Gate after the superuser check.

The method takes a user object and the required role(s) as parameters and returns a boolean indicating whether the user has the necessary permissions.

The test in `SupportTest.php` demonstrates that a user without proper site ID and group settings will be denied access.

Sources: [tests/Base/SupportTest.php:5-15]()

## Security Considerations

When implementing admin authentication, consider the following security best practices:

1. Always use HTTPS for admin access
2. Implement strong password policies
3. Consider adding two-factor authentication (supported through Laravel's authentication packages)
4. Regularly audit admin accounts and their permissions
5. Follow the principle of least privilege when assigning roles

Remember that the superuser flag provides unrestricted access to all functionality, so be careful who you grant this privilege to.

---

# Page: API Layer

# API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/shop.php](config/shop.php)
- [src/Controller/AdminController.php](src/Controller/AdminController.php)
- [src/Controller/GraphqlController.php](src/Controller/GraphqlController.php)
- [src/Controller/JsonadmController.php](src/Controller/JsonadmController.php)
- [tests/Controller/JsonapiControllerTest.php](tests/Controller/JsonapiControllerTest.php)

</details>



The API Layer in Aimeos provides interfaces for programmatic access to the e-commerce system. This documentation explains the available API components, their architecture, and integration points. For detailed information about specific APIs, see the [JSON REST API](#6.1), [GraphQL API](#6.2), or [API Authorization](#6.3) pages.

## API Components Overview

Aimeos provides three primary API types for different use cases:

| API Type | Purpose | Access Level | Primary Use Cases |
|----------|---------|--------------|-------------------|
| JSON REST API | Frontend operations | Public/Customer | Product browsing, basket management, checkout |
| JSON Admin API | Backend operations (REST) | Administrative | Resource management, configuration |
| GraphQL API | Backend operations (Query) | Administrative | Flexible data retrieval and manipulation |

### API Component Architecture

```mermaid
graph TB
    subgraph "Client Applications"
        FrontendApp["Frontend Applications"]
        AdminApp["Admin Applications"]
        IntegrationSystems["Integration Systems"]
    end
    
    subgraph "Aimeos API Layer"
        JsonapiController["JsonapiController"]
        JsonadmController["JsonadmController"]
        GraphqlController["GraphqlController"]
    end
    
    subgraph "Core Services"
        ContextService["Context Service"]
        I18nService["I18n Service"]
        LocaleService["Locale Service"]
        ViewService["View Service"]
    end
    
    subgraph "Aimeos Core"
        CoreComponents["Shop Components"]
    end
    
    FrontendApp --> JsonapiController
    AdminApp --> JsonadmController
    AdminApp --> GraphqlController
    IntegrationSystems --> JsonapiController
    IntegrationSystems --> JsonadmController
    
    JsonapiController --> ContextService
    JsonadmController --> ContextService
    GraphqlController --> ContextService
    
    ContextService --> I18nService
    ContextService --> LocaleService
    ContextService --> ViewService
    
    ContextService --> CoreComponents
```

Sources: 
- [src/Controller/JsonadmController.php]()
- [src/Controller/GraphqlController.php]()
- [config/shop.php]()

## API Controllers and Implementation

The API layer consists of controller classes that handle HTTP requests and delegate processing to core implementations:

```mermaid
classDiagram
    class Controller {
        <<Laravel Base Controller>>
    }
    
    class AuthorizesRequests {
        <<Laravel Trait>>
    }
    
    class JsonapiController {
        +getAction(ServerRequestInterface): ResponseInterface
        +postAction(ServerRequestInterface): ResponseInterface
        +patchAction(ServerRequestInterface): ResponseInterface
        +putAction(ServerRequestInterface): ResponseInterface
        +deleteAction(ServerRequestInterface): ResponseInterface
        +optionsAction(ServerRequestInterface): ResponseInterface
    }
    
    class JsonadmController {
        +getAction(ServerRequestInterface): ResponseInterface
        +postAction(ServerRequestInterface): ResponseInterface
        +patchAction(ServerRequestInterface): ResponseInterface
        +putAction(ServerRequestInterface): ResponseInterface
        +deleteAction(ServerRequestInterface): ResponseInterface
        +optionsAction(ServerRequestInterface): ResponseInterface
        #createAdmin(): \Aimeos\Admin\JsonAdm\Iface
    }
    
    class GraphqlController {
        +indexAction(ServerRequestInterface): ResponseInterface
    }
    
    Controller <|-- JsonapiController
    Controller <|-- JsonadmController
    Controller <|-- GraphqlController
    
    AuthorizesRequests -- JsonapiController
    AuthorizesRequests -- JsonadmController
    AuthorizesRequests -- GraphqlController
```

Sources:
- [src/Controller/JsonadmController.php]()
- [src/Controller/GraphqlController.php]()
- [tests/Controller/JsonapiControllerTest.php]()

## API Request Flow

The following diagram shows how API requests are processed:

```mermaid
sequenceDiagram
    participant Client as API Client
    participant Router as Laravel Router
    participant Controller as Aimeos Controller
    participant Auth as Authorization
    participant Context as Context Service
    participant Core as Aimeos Core
    
    Client->>Router: HTTP Request (GET/POST/etc.)
    Router->>Controller: Route to controller action
    
    Controller->>Auth: authorize('admin', roles)
    alt Authorization enabled
        Auth-->>Controller: User authorized
    else Authorization disabled
        Auth-->>Controller: Skip authorization
    end
    
    Controller->>Context: app('aimeos.context')->get()
    Controller->>Context: setI18n(app('aimeos.i18n')->get())
    Controller->>Context: setLocale(app('aimeos.locale')->getBackend())
    Controller->>Context: setView(app('aimeos.view')->create())
    
    Controller->>Core: Execute API operation
    Core-->>Controller: Result data
    Controller-->>Client: HTTP Response
```

Sources:
- [src/Controller/JsonadmController.php:33-41]()
- [src/Controller/JsonadmController.php:128-143]()
- [src/Controller/GraphqlController.php:32-46]()

## JSON REST API (Frontend)

The JSON REST API provides access to frontend shop functionality:

- **Resource Access**: Products, categories, attributes, etc.
- **Basket Operations**: Add, modify, remove items
- **Customer Management**: Registration, profile management
- **Order Processing**: Checkout, order history

### HTTP Methods Mapping

| HTTP Method | Action | Purpose |
|-------------|--------|---------|
| GET | getAction | Retrieve resources |
| POST | postAction | Create new resources |
| PATCH | patchAction | Update parts of existing resources |
| PUT | putAction | Replace existing resources |
| DELETE | deleteAction | Delete resources |
| OPTIONS | optionsAction | Discover available resources and methods |

Sources:
- [tests/Controller/JsonapiControllerTest.php]()

## JSON Admin API (Backend)

The JSON Admin API provides administrative access to the system, following RESTful principles with the same HTTP method mapping as the JSON REST API, but targeting administrative resources.

The backend API is created using the `createAdmin()` method in `JsonadmController`:

```php
protected function createAdmin() : \Aimeos\Admin\JsonAdm\Iface
{
    $site = Route::input( 'site', Request::get( 'site', config( 'shop.mshop.locale.site', 'default' ) ) );
    $lang = Request::get( 'locale', config( 'app.locale', 'en' ) );
    $resource = Route::input( 'resource', '' );

    $aimeos = app( 'aimeos' )->get();
    $templatePaths = $aimeos->getTemplatePaths( 'admin/jsonadm/templates' );

    $context = app( 'aimeos.context' )->get( false, 'backend' );
    $context->setI18n( app( 'aimeos.i18n' )->get( array( $lang, 'en' ) ) );
    $context->setLocale( app( 'aimeos.locale' )->getBackend( $context, $site ) );
    $context->setView( app( 'aimeos.view' )->create( $context, $templatePaths, $lang ) );

    return \Aimeos\Admin\JsonAdm::create( $context, $aimeos, $resource );
}
```

Sources:
- [src/Controller/JsonadmController.php:128-143]()

## GraphQL API (Backend)

The GraphQL API provides a modern approach to querying the system:

- **Single Endpoint**: All operations through one endpoint (`/admin/{site}/graphql`)
- **Flexible Queries**: Request exactly the data you need
- **Reduced Overhead**: No over-fetching or under-fetching

The controller implementation is streamlined:

```php
public function indexAction( ServerRequestInterface $request )
{
    if( config( 'shop.authorize', true ) ) {
        $this->authorize( 'admin', [GraphqlController::class, array_merge( config( 'shop.roles', ['admin', 'editor'] ), ['api'] )] );
    }

    $site = Route::input( 'site', Request::get( 'site', config( 'shop.mshop.locale.site', 'default' ) ) );
    $lang = Request::get( 'locale', config( 'app.locale', 'en' ) );

    $context = app( 'aimeos.context' )->get( false, 'backend' );
    $context->setI18n( app( 'aimeos.i18n' )->get( array( $lang, 'en' ) ) );
    $context->setLocale( app( 'aimeos.locale' )->getBackend( $context, $site ) );
    $context->setView( app( 'aimeos.view' )->create( $context, [], $lang ) );

    return \Aimeos\Admin\Graphql::execute( $context, $request );
}
```

Sources:
- [src/Controller/GraphqlController.php]()

## API Route Configuration

API routes are configured in the `shop.php` configuration file:

```php
'routes' => [
    // 'jsonapi' => ['prefix' => 'jsonapi', 'middleware' => ['web', 'api']],
    // 'jsonadm' => ['prefix' => 'admin/{site}/jsonadm', 'middleware' => ['web', 'auth']],
    // 'graphql' => ['prefix' => 'admin/{site}/graphql', 'middleware' => ['web', 'auth']],
    // other routes...
]
```

This configuration defines:
- URL prefix for each API
- Middleware for authentication and request processing
- Route parameters (like `{site}` for multi-site support)

Sources:
- [config/shop.php:13-30]()

## Authentication and Authorization

API endpoints use Laravel's authorization mechanisms to control access:

```mermaid
flowchart TD
    A["API Request"] --> B{"shop.authorize\nenabled?"}
    B -- "Yes" --> C["Check user roles"]
    B -- "No" --> E["Process Request"]
    
    C --> D{"User has\nrequired role?"}
    D -- "Yes" --> E
    D -- "No" --> F["Return 403\nForbidden"]
    
    E --> G["Return Response"]
```

The roles required for API access are configured in `shop.php`:

```php
'roles' => ['admin', 'editor'], // user groups allowed to access the admin backend
```

For API calls, these roles are augmented with the 'api' role:

```php
$this->authorize( 'admin', [JsonadmController::class, array_merge( config( 'shop.roles', ['admin', 'editor'] ), ['api'] )] );
```

Sources:
- [src/Controller/JsonadmController.php:35-37]()
- [src/Controller/GraphqlController.php:34-36]()
- [config/shop.php:10]()

## API Usage Examples

### JSON REST API Example

```mermaid
sequenceDiagram
    participant Client
    participant API as JsonapiController
    
    Client->>API: GET /jsonapi/product?filter[f_search]=Cafe&sort=product.code
    API-->>Client: {"data":[{"id":"123","attributes":{"product.code":"CNC",...}},...]}
    
    Client->>API: POST /jsonapi/basket/default/product
    Note right of API: {"data":{"attributes":{"product.id":"123"}}}
    API-->>Client: {"data":{"attributes":{...}},"included":[{"attributes":{"order.product.prodcode":"CNC"}}]}
    
    Client->>API: PATCH /jsonapi/basket/default/product/0
    Note right of API: {"data":{"attributes":{"quantity":2}}}
    API-->>Client: {"data":{"attributes":{...}},"included":[{"attributes":{"order.product.quantity":2}}]}
    
    Client->>API: DELETE /jsonapi/basket/default/product/0
    API-->>Client: {"data":{"attributes":{...}},"included":[]}
```

Sources:
- [tests/Controller/JsonapiControllerTest.php:54-92]()

## Summary

The Aimeos API Layer provides comprehensive interfaces for integrating with the e-commerce system:

1. **JSON REST API**: Frontend-focused operations (browsing products, managing baskets)
2. **JSON Admin API**: RESTful administrative operations 
3. **GraphQL API**: Flexible query-based administrative access

Each API leverages the same underlying context infrastructure but targets different use cases and access patterns. For more detailed information about each specific API, refer to the dedicated pages linked at the beginning of this document.

---

# Page: JSON REST API

# JSON REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Controller/JsonapiControllerTest.php](tests/Controller/JsonapiControllerTest.php)

</details>



This page documents the JSON REST API of the Aimeos Laravel e-commerce framework, which provides a standardized interface for frontend operations and third-party integrations. For information about the admin-focused API, see [JSONAdm Controller](#5.2).

## Overview

The Aimeos JSON REST API follows RESTful principles and implements the JSON:API specification for consistent and predictable interaction patterns. It enables external applications to access product information, manage customer accounts, manipulate shopping baskets, and place orders.

```mermaid
flowchart LR
    subgraph "External Systems"
        Mobile["Mobile App"]
        SPA["Single Page Application"]
        ThirdParty["Third-party System"]
    end
    
    subgraph "JSON REST API"
        JsonapiController["JsonapiController"]
        Routes["API Routes"]
        
        subgraph "Resources"
            Product["Product Resource"]
            Category["Category Resource"]
            Basket["Basket Resource"]
            Customer["Customer Resource"]
            Order["Order Resource"]
            Service["Service Resource"]
            Stock["Stock Resource"]
            Locale["Locale Resource"]
        end
    end
    
    subgraph "Core Components"
        Context["Context System"]
        Managers["Aimeos Managers"]
        Database[(Database)]
    end
    
    External Systems -->|HTTP Request| Routes
    Routes -->|Route to Action| JsonapiController
    JsonapiController --> Resources
    Resources --> Managers
    Managers --> Database
    Managers --> Context
```

Title: JSON REST API Architecture

Sources: [tests/Controller/JsonapiControllerTest.php:1-106]()

## Endpoint Structure

The JSON REST API follows a consistent URL pattern for accessing resources:

```
/jsonapi/{site}/{resource}[/{id}[/{related}[/{relatedid}]]]
```

Where:
- `{site}`: Site code for multi-site installations
- `{resource}`: The resource type (product, basket, etc.)
- `{id}`: Optional resource ID
- `{related}`: Optional related resource
- `{relatedid}`: Optional related resource ID

### Available Resources

The API provides access to various resources including:

| Resource | Description | Operations |
|----------|-------------|------------|
| product | Product information | GET |
| catalog | Category tree and lists | GET |
| basket | Shopping basket | GET, POST, PATCH, DELETE |
| customer | Customer accounts | GET, POST, PATCH |
| order | Order history and details | GET, POST |
| service | Payment and delivery options | GET |
| stock | Product stock levels | GET |
| locale | Available languages and currencies | GET |

Sources: [tests/Controller/JsonapiControllerTest.php:25-36]()

## Request and Response Format

The API follows the JSON:API specification (https://jsonapi.org/), providing a standardized format for requests and responses.

### Headers

Common headers for API requests:

| Header | Value | Description |
|--------|-------|-------------|
| Content-Type | application/vnd.api+json | Required for requests with body |
| Accept | application/vnd.api+json | Indicates expected response format |
| Authorization | Bearer {token} | For authenticated requests |

### Response Structure

Responses follow this general structure:

```json
{
  "meta": {
    "total": 123,
    "resources": ["product", "basket", ...]
  },
  "data": [...],
  "included": [...],
  "links": {...}
}
```

- `meta`: Contains metadata about the response
- `data`: Primary resource data
- `included`: Related resources
- `links`: Navigation links for pagination

Sources: [tests/Controller/JsonapiControllerTest.php:12-17](), [tests/Controller/JsonapiControllerTest.php:30-36]()

## API Operations

```mermaid
sequenceDiagram
    participant Client
    participant JsonapiController as "JsonapiController"
    participant Manager as "Aimeos Manager"
    participant Database
    
    Client->>JsonapiController: OPTIONS /jsonapi/{site}
    JsonapiController->>Manager: getResourceTypes()
    Manager-->>JsonapiController: Available Resources
    JsonapiController-->>Client: 200 OK (Resource List)
    
    Client->>JsonapiController: GET /jsonapi/{site}/{resource}
    JsonapiController->>Manager: searchItems(filter, sort)
    Manager->>Database: Execute Query
    Database-->>Manager: Result Data
    Manager-->>JsonapiController: Items Collection
    JsonapiController-->>Client: 200 OK (Resources)
    
    Client->>JsonapiController: GET /jsonapi/{site}/{resource}/{id}
    JsonapiController->>Manager: getItem(id)
    Manager->>Database: Execute Query
    Database-->>Manager: Item Data
    Manager-->>JsonapiController: Item
    JsonapiController-->>Client: 200 OK (Resource)
    
    Client->>JsonapiController: POST /jsonapi/{site}/{resource}
    JsonapiController->>Manager: createItem(data)
    Manager->>Database: Insert Data
    Database-->>Manager: New Item
    Manager-->>JsonapiController: Item
    JsonapiController-->>Client: 201 Created (Resource)
    
    Client->>JsonapiController: PATCH /jsonapi/{site}/{resource}/{id}
    JsonapiController->>Manager: saveItem(data)
    Manager->>Database: Update Data
    Database-->>Manager: Updated Item
    Manager-->>JsonapiController: Item
    JsonapiController-->>Client: 200 OK (Resource)
    
    Client->>JsonapiController: DELETE /jsonapi/{site}/{resource}/{id}
    JsonapiController->>Manager: deleteItem(id)
    Manager->>Database: Delete Record
    Database-->>Manager: Confirmation
    Manager-->>JsonapiController: Success
    JsonapiController-->>Client: 200 OK (Empty)
```

Title: JSON REST API Request Flow

Sources: [tests/Controller/JsonapiControllerTest.php:5-105]()

### OPTIONS Method

The OPTIONS method provides information about available API resources and endpoints:

```
OPTIONS /jsonapi/{site}
```

Example response:
```json
{
  "meta": {
    "resources": ["product", "basket", "customer", ...]
  }
}
```

Sources: [tests/Controller/JsonapiControllerTest.php:5-18]()

### GET Method

Retrieve resource collections or individual resources:

```
GET /jsonapi/{site}/{resource}            # Collection
GET /jsonapi/{site}/{resource}/{id}       # Single item
```

Parameters for collection requests:
- `filter`: Filter criteria
- `sort`: Sorting attributes
- `page`: Pagination parameters
- `include`: Related resources to include

Example product request:
```
GET /jsonapi/unittest/product?filter[f_search]=Cafe%20Noire%20Cap&sort=product.code
```

Sources: [tests/Controller/JsonapiControllerTest.php:21-51]()

### POST Method

Create new resources or add items to collections:

```
POST /jsonapi/{site}/{resource}
POST /jsonapi/{site}/{resource}/{id}/{related}
```

Example adding a product to basket:
```
POST /jsonapi/unittest/basket/default/product
```
With body:
```json
{
  "data": {
    "attributes": {
      "product.id": "123"
    }
  }
}
```

Sources: [tests/Controller/JsonapiControllerTest.php:68-74]()

### PATCH Method

Update existing resources:

```
PATCH /jsonapi/{site}/{resource}/{id}
PATCH /jsonapi/{site}/{resource}/{id}/{related}/{relatedid}
```

Example updating product quantity in basket:
```
PATCH /jsonapi/unittest/basket/default/product/0
```
With body:
```json
{
  "data": {
    "attributes": {
      "quantity": 2
    }
  }
}
```

Sources: [tests/Controller/JsonapiControllerTest.php:77-83]()

### DELETE Method

Remove resources:

```
DELETE /jsonapi/{site}/{resource}/{id}
DELETE /jsonapi/{site}/{resource}/{id}/{related}/{relatedid}
```

Example removing a product from basket:
```
DELETE /jsonapi/unittest/basket/default/product/0
```

Sources: [tests/Controller/JsonapiControllerTest.php:86-92]()

## Resource Details

```mermaid
classDiagram
    class JsonapiController {
        +optionsAction(Request request)
        +getAction(Request request)
        +postAction(Request request)
        +patchAction(Request request)
        +deleteAction(Request request)
        +putAction(Request request)
    }
    
    class Product {
        +id: string
        +type: string
        +attributes: object
        +relationships: object
    }
    
    class Basket {
        +id: string
        +type: string
        +attributes: object
        +relationships: object
    }
    
    class ProductItem {
        +id: string
        +attributes: object
    }
    
    class BasketItem {
        +id: string
        +attributes: object
    }
    
    class BasketProduct {
        +id: string
        +attributes: object
    }
    
    JsonapiController --> Product: manages
    JsonapiController --> Basket: manages
    Product --> ProductItem: contains
    Basket --> BasketItem: contains
    Basket --> BasketProduct: contains
```

Title: JSON API Resource Relationships

Sources: [tests/Controller/JsonapiControllerTest.php:25-92]()

### Product Resource

The product resource provides access to product information:

- **Endpoint**: `/jsonapi/{site}/product`
- **Methods**: GET
- **Attributes**: product.id, product.code, product.label, product.status, etc.
- **Filter Parameters**:
  - `f_search`: Full-text search
  - `f_catid`: Filter by category ID
  - `f_listtype`: Filter by list type

Example response:
```json
{
  "meta": {
    "total": 3
  },
  "data": [
    {
      "id": "123",
      "type": "product",
      "attributes": {
        "product.id": "123",
        "product.code": "CNC",
        "product.label": "Cafe Noire Cap"
      }
    }
  ]
}
```

Sources: [tests/Controller/JsonapiControllerTest.php:25-51]()

### Basket Resource

The basket resource provides shopping cart management:

- **Endpoint**: `/jsonapi/{site}/basket/{id}`
- **Methods**: GET, POST, PATCH, DELETE
- **Related Resources**:
  - `product`: Basket products
  - `service`: Payment and delivery options
  - `address`: Billing and shipping addresses
  - `coupon`: Discount coupons

#### Adding Products to Basket

```
POST /jsonapi/{site}/basket/{id}/product
```
With body:
```json
{
  "data": {
    "attributes": {
      "product.id": "123"
    }
  }
}
```

#### Updating Product Quantity

```
PATCH /jsonapi/{site}/basket/{id}/product/{position}
```
With body:
```json
{
  "data": {
    "attributes": {
      "quantity": 2
    }
  }
}
```

#### Removing Products from Basket

```
DELETE /jsonapi/{site}/basket/{id}/product/{position}
```

Sources: [tests/Controller/JsonapiControllerTest.php:68-92]()

## Error Handling

The API returns appropriate HTTP status codes and error messages in case of problems:

| Status Code | Description |
|-------------|-------------|
| 200 | OK - Request successful |
| 201 | Created - Resource created successfully |
| 400 | Bad Request - Invalid request format |
| 401 | Unauthorized - Authentication required |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found - Resource not found |
| 405 | Method Not Allowed - HTTP method not supported |
| 500 | Internal Server Error - Server error |

Error responses follow this format:
```json
{
  "errors": [
    {
      "title": "Error title",
      "detail": "Detailed error message",
      "status": 400
    }
  ]
}
```

Sources: [tests/Controller/JsonapiControllerTest.php:95-105]()

## Authentication and Authorization

The JSON REST API supports token-based authentication for protected resources. Tokens can be obtained through the customer login endpoint.

For authenticated requests, include the token in the Authorization header:
```
Authorization: Bearer <token>
```

Some operations (like modifying the basket) don't require authentication, while others (like accessing customer information) do. Requests to protected resources without proper authentication will receive a 401 Unauthorized response.

Sources: [tests/Controller/JsonapiControllerTest.php:95-105]()

## Best Practices

1. **Use OPTIONS to discover available resources**: Before interacting with the API, use OPTIONS to discover available endpoints.

2. **Include only necessary fields**: Use sparse fieldsets to reduce response size:
   ```
   GET /jsonapi/{site}/product?fields[product]=product.id,product.label
   ```

3. **Paginate large responses**: Use pagination for collections with many items:
   ```
   GET /jsonapi/{site}/product?page[offset]=0&page[limit]=10
   ```

4. **Include related resources**: Reduce the number of requests by including related resources:
   ```
   GET /jsonapi/{site}/product?include=text,media,price
   ```

5. **Handle errors gracefully**: Always check for error responses and handle them appropriately in your client application.

## Example Usage Scenarios

Here are some common usage patterns for the JSON REST API:

1. **Product Catalog Integration**:
   - Fetch product information for display in external applications
   - Search and filter products based on criteria
   - Retrieve product details including prices, images, and descriptions

2. **Shopping Basket Management**:
   - Create and manage shopping baskets
   - Add, update, and remove products
   - Apply coupons and calculate totals

3. **Customer Account Operations**:
   - Register new customers
   - Update customer information
   - View order history

4. **Checkout Process**:
   - Select shipping and payment methods
   - Set delivery and billing addresses
   - Place orders

Sources: [tests/Controller/JsonapiControllerTest.php:54-92]()

---

# Page: GraphQL API

# GraphQL API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/shop.php](config/shop.php)
- [src/Controller/AdminController.php](src/Controller/AdminController.php)
- [src/Controller/GraphqlController.php](src/Controller/GraphqlController.php)
- [src/Controller/JsonadmController.php](src/Controller/JsonadmController.php)

</details>



The GraphQL API in Aimeos Laravel provides a flexible, powerful interface for programmatically accessing and managing backend (administrative) operations. Unlike the [JSON REST API](#6.1), which focuses on frontend shop operations, the GraphQL API is specifically designed for backend administrative tasks, offering a modern query language for complex data retrieval and manipulation.

## Architecture and Request Flow

The GraphQL API is implemented through a single controller endpoint that processes all queries and mutations within the Aimeos admin system.

### Controller Architecture

```mermaid
classDiagram
    class GraphqlController {
        +indexAction(ServerRequestInterface request)
        -authorize()
    }
    
    class AimeosAdminGraphql {
        +execute(Context context, ServerRequestInterface request)
    }
    
    class Context {
        +setI18n()
        +setLocale()
        +setView()
    }
    
    class LaravelRouter {
        +route()
    }
    
    LaravelRouter --> GraphqlController: routes request to
    GraphqlController --> AimeosAdminGraphql: calls execute()
    GraphqlController --> Context: configures
    AimeosAdminGraphql --> Context: uses
```

Sources: [src/Controller/GraphqlController.php:21-47]()

### Request Processing Flow

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Router as "Laravel Router"
    participant GQLCtrl as "GraphqlController"
    participant Auth as "Authorization Check"
    participant Context as "Aimeos Context"
    participant GraphQL as "Aimeos\Admin\Graphql"
    participant DB as "Database"
    
    Client->>Router: POST /admin/{site}/graphql
    Router->>GQLCtrl: Route to indexAction()
    GQLCtrl->>Auth: Check authorization
    Auth-->>GQLCtrl: Authorization result
    GQLCtrl->>Context: Get context
    GQLCtrl->>Context: Set I18n
    GQLCtrl->>Context: Set Locale
    GQLCtrl->>Context: Set View
    GQLCtrl->>GraphQL: execute(context, request)
    GraphQL->>DB: Perform database operations
    DB-->>GraphQL: Return data
    GraphQL-->>GQLCtrl: Return response
    GQLCtrl-->>Client: JSON response
```

Sources: [src/Controller/GraphqlController.php:32-46]()

## Configuration

The GraphQL API is configured in the `config/shop.php` file under the `routes` section. By default, this configuration is commented out and needs to be enabled:

```php
'graphql' => ['prefix' => 'admin/{site}/graphql', 'middleware' => ['web', 'auth']],
```

Key configuration elements:
- URL pattern: `admin/{site}/graphql` where `{site}` is the site code (e.g., 'default')
- Middleware protection: 'web' (session handling) and 'auth' (authentication)

Sources: [config/shop.php:18]()

## Authorization

The GraphQL API implements security through Laravel's authorization system. Access is restricted to authenticated users with appropriate roles:

```php
'roles' => ['admin', 'editor'], // user groups allowed to access the admin backend
```

The controller checks authorization with:

```php
$this->authorize('admin', [GraphqlController::class, array_merge(config('shop.roles', ['admin', 'editor']), ['api'])]);
```

This ensures only users with admin, editor, or api roles can access the GraphQL endpoint.

Sources: [src/Controller/GraphqlController.php:34-36](), [config/shop.php:10]()

## Implementation Details

The GraphqlController's `indexAction` method handles all GraphQL requests through these steps:

1. Verify user authorization
2. Determine site code from URL or request parameters
3. Determine language from request or defaults
4. Create and configure Aimeos context
5. Execute the GraphQL request through `\Aimeos\Admin\Graphql::execute()`

The relevant code:

```php
$site = Route::input('site', Request::get('site', config('shop.mshop.locale.site', 'default')));
$lang = Request::get('locale', config('app.locale', 'en'));

$context = app('aimeos.context')->get(false, 'backend');
$context->setI18n(app('aimeos.i18n')->get(array($lang, 'en')));
$context->setLocale(app('aimeos.locale')->getBackend($context, $site));
$context->setView(app('aimeos.view')->create($context, [], $lang));

return \Aimeos\Admin\Graphql::execute($context, $request);
```

Sources: [src/Controller/GraphqlController.php:38-46]()

## Using the GraphQL API

### Endpoint Access

The GraphQL API is accessible at:

```
/admin/{site}/graphql
```

Where `{site}` is your site code (e.g., 'default').

### Authentication

To use the API, you must be authenticated with appropriate permissions. This typically involves:

1. Logging in through Laravel's authentication system
2. Including the session cookies or authentication tokens with your requests

### Request Format

GraphQL requests are sent as HTTP POST requests with a JSON payload:

```json
{
  "query": "query { ... }",
  "variables": { ... }
}
```

### Sample Authentication and Request

Using JavaScript:

```javascript
// Login first through Laravel authentication
// Then make GraphQL requests

fetch('/admin/default/graphql', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
  },
  body: JSON.stringify({
    query: 'query { ... }',
    variables: { ... }
  }),
  credentials: 'include' // includes session cookies
})
.then(response => response.json())
.then(data => console.log(data));
```

## Comparison with Other APIs

| Feature | GraphQL API | JSON REST API (JSONAdm) |
|---------|------------|-------------|
| Purpose | Admin backend operations | Frontend shop operations |
| Endpoint structure | Single endpoint | Multiple resource-based endpoints |
| Request method | Primarily POST | RESTful (GET, POST, PUT, DELETE, etc.) |
| Query flexibility | Multiple resources in one request | One resource type per request |
| Response structure | Client-specified fields only | Complete resource or specified fields |
| Implementation | GraphqlController with single action | JsonadmController with multiple actions |

Sources: [src/Controller/GraphqlController.php](), [src/Controller/JsonadmController.php]()

## Error Handling

GraphQL responses include standardized error formats:

```json
{
  "errors": [
    {
      "message": "Error message",
      "locations": [{ "line": 2, "column": 3 }],
      "path": ["fieldName"]
    }
  ],
  "data": null
}
```

This provides precise information about query errors, including location within the query and affected paths.

## Security Considerations

When implementing the GraphQL API:

1. Always use HTTPS to protect data transmission
2. Implement rate limiting to prevent abuse
3. Consider implementing query complexity analysis to prevent resource-intensive queries
4. Review the authorization policies to ensure only appropriate users have access
5. Monitor API usage for suspicious patterns

Sources: [src/Controller/GraphqlController.php:34-36]()

## Summary

The Aimeos GraphQL API provides a modern, flexible interface for administrative operations in the Aimeos Laravel e-commerce framework. It enables developers to build custom admin interfaces or integrate with other systems that need administrative capabilities while providing the benefits of GraphQL's query language, including precise data selection and reduced over-fetching.

For frontend shop operations, refer to the [JSON REST API](#6.1) documentation.

---

# Page: API Authorization

# API Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/shop.php](config/shop.php)
- [src/Controller/AdminController.php](src/Controller/AdminController.php)
- [src/Controller/GraphqlController.php](src/Controller/GraphqlController.php)
- [src/Controller/JsonadmController.php](src/Controller/JsonadmController.php)
- [tests/Base/SupportTest.php](tests/Base/SupportTest.php)

</details>



This document explains the authorization mechanisms used in the Aimeos Laravel e-commerce framework's API layer. It covers how access to API endpoints is controlled, configured, and customized. For information about admin interface authentication, see [Admin Authentication](#5.4).

## Overview

Aimeos provides several API interfaces for integrating with external systems, including JSON REST API and GraphQL. Access to these APIs requires proper authorization to ensure that only authorized users can perform operations.

```mermaid
flowchart TD
    subgraph "API Request Flow"
        A["API Request"] --> B["Laravel Routing"]
        B --> C["Aimeos API Controller"]
        C --> D["Authorization Check"]
        D -->|"Authorized"| E["API Processing"]
        D -->|"Unauthorized"| F["403 Forbidden"]
        E --> G["API Response"]
    end
```

Sources: [src/Controller/JsonadmController.php:34-37](), [src/Controller/GraphqlController.php:34-36]()

## Authorization Mechanisms

Aimeos leverages Laravel's built-in authorization system to control access to API endpoints. The framework uses role-based access control to determine if a user has permission to access specific API resources.

### Role-Based Access Control

Users must have appropriate roles to access the API endpoints. The framework's default configuration includes `admin` and `editor` roles, and adds an `api` role specifically for API access.

```mermaid
classDiagram
    class User {
        +id: int
        +email: string
        +password: string
        +siteid: string
        +roles: array
    }
    
    class AuthorizesRequests {
        +authorize(ability, arguments): void
    }
    
    class JsonadmController {
        +deleteAction(request): Response
        +getAction(request): Response
        +patchAction(request): Response
        +postAction(request): Response
        +putAction(request): Response
        +optionsAction(request): Response
        #createAdmin(): JsonAdm
    }
    
    class GraphqlController {
        +indexAction(request): Response
    }
    
    AuthorizesRequests <|-- JsonadmController: uses
    AuthorizesRequests <|-- GraphqlController: uses
    User --> JsonadmController: authenticates
    User --> GraphqlController: authenticates
```

Sources: [src/Controller/JsonadmController.php](), [src/Controller/GraphqlController.php]()

## Configuration

### Default Configuration

Authorization settings are defined in the shop.php configuration file. By default, the `admin` and `editor` roles are allowed to access the admin backend including APIs.

```php
'roles' => ['admin', 'editor'], // user groups allowed to access the admin backend
```

Sources: [config/shop.php:10]()

### API-Specific Authorization

When accessing API endpoints, controllers check both the default roles and add the 'api' role to the authorized list:

```php
$this->authorize('admin', [JsonadmController::class, array_merge(config('shop.roles', ['admin', 'editor']), ['api'])]);
```

This means users with either `admin`, `editor`, or `api` roles can access the API endpoints.

Sources: [src/Controller/JsonadmController.php:36](), [src/Controller/GraphqlController.php:35]()

### Disabling Authorization

Authorization can be disabled by setting the `shop.authorize` configuration value to `false`:

```php
// In your .env file or config:
SHOP_AUTHORIZE=false
```

In the code, this is checked before performing authorization:

```php
if( config( 'shop.authorize', true ) ) {
    $this->authorize( 'admin', [JsonadmController::class, array_merge( config( 'shop.roles', ['admin', 'editor'] ), ['api'] )] );
}
```

Sources: [src/Controller/JsonadmController.php:35-37](), [src/Controller/GraphqlController.php:34-36]()

## API Endpoint Authorization

### JSON REST API Authorization

The JSON REST API (JsonadmController) checks for authorization before processing any request method (GET, POST, PUT, PATCH, DELETE, OPTIONS). Each action follows the same pattern:

```mermaid
sequenceDiagram
    participant Client
    participant Router as "Laravel Router"
    participant JSONAdm as "JsonadmController"
    participant Auth as "Laravel Authorizer"
    participant API as "Admin\JsonAdm"
    
    Client->>Router: HTTP Request
    Router->>JSONAdm: Route to appropriate action
    JSONAdm->>Auth: authorize('admin', [JSONAdm, roles+api])
    alt Authorization Successful
        Auth-->>JSONAdm: Authorized
        JSONAdm->>API: Process request
        API-->>JSONAdm: Response
        JSONAdm-->>Client: HTTP Response
    else Authorization Failed
        Auth-->>JSONAdm: Throws AuthorizationException
        JSONAdm-->>Client: 403 Forbidden
    end
```

Sources: [src/Controller/JsonadmController.php:33-120]()

### GraphQL API Authorization

The GraphQL API (GraphqlController) follows a similar authorization pattern to the JSON REST API:

```php
if( config( 'shop.authorize', true ) ) {
    $this->authorize( 'admin', [GraphqlController::class, array_merge( config( 'shop.roles', ['admin', 'editor'] ), ['api'] )] );
}
```

Sources: [src/Controller/GraphqlController.php:34-36]()

## Routing and Middleware

API routes can be configured with specific middleware to handle authorization. In the default configuration, the JsonAdm and GraphQL routes use the `auth` middleware:

```php
'routes' => [
    // 'jsonadm' => ['prefix' => 'admin/{site}/jsonadm', 'middleware' => ['web', 'auth']],
    // 'graphql' => ['prefix' => 'admin/{site}/graphql', 'middleware' => ['web', 'auth']],
]
```

The commented lines show the default configuration pattern. When uncommented and customized, these settings determine how routes are set up and which middleware is applied.

Sources: [config/shop.php:17-19]()

## Testing Authorization

The framework includes tests for checking user groups and permissions, such as the `checkUserGroup` method:

```php
public function testCheckUserGroup()
{
    $context = $this->app->make( '\Aimeos\Shop\Base\Context' );
    $locale = $this->app->make( '\Aimeos\Shop\Base\Locale' );

    $object = new \Aimeos\Shop\Base\Support( $context, $locale );
    $user = new \Illuminate\Foundation\Auth\User();
    $user->siteid = '0';

    $this->assertFalse( $object->checkUserGroup( $user, 'admin' ) );
}
```

This test verifies that a user without proper configuration doesn't have the 'admin' role.

Sources: [tests/Base/SupportTest.php:5-15]()

## Customizing Authorization

To customize API authorization:

1. Modify the `roles` array in `config/shop.php` to include additional roles
2. Create custom policies in your Laravel application to define more granular permissions
3. Configure API routes with custom middleware for additional security layers

Example of extending roles in configuration:

```php
// In config/shop.php
'roles' => ['admin', 'editor', 'api-user', 'external-system'],
```

## Summary

Aimeos API Authorization provides:

1. Role-based access control for API endpoints
2. Integration with Laravel's authentication and authorization systems
3. Configuration options to customize or disable authorization
4. Consistent authorization checks across JSON REST and GraphQL APIs

By understanding these mechanisms, developers can securely integrate external systems with Aimeos while maintaining proper access control.

---

# Page: Helper Functions

# Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers.php](src/helpers.php)

</details>



This document provides a detailed overview of the global helper functions provided by the Aimeos Laravel e-commerce framework. These functions offer convenient shortcuts to frequently used functionality across the application, including routing, configuration access, and internationalization.

For information about Facades, which provide alternative, object-oriented access to Aimeos services, see [Facades](#8).

## Overview

Aimeos provides several global helper functions to simplify common operations across your application. These functions are designed to be simple to use while abstracting away the complexity of the underlying services.

```mermaid
graph TD
    subgraph "Application Code"
        RouteGen["Route Generation"]
        ConfigAccess["Configuration Access"]
        Translation["Translation/i18n"]
    end
    
    subgraph "Helper Functions"
        airoute["airoute()"]
        aiconfig["aiconfig()"]
        aitrans["aitrans()"]
        aitransplural["aitransplural()"]
    end
    
    subgraph "Aimeos Services"
        ContextObj["Context Object"]
        ConfigObj["Config Object"]
        I18nObj["I18n Object"]
        UrlGen["URL Generator"]
    end

    RouteGen --> airoute
    ConfigAccess --> aiconfig
    Translation --> aitrans
    Translation --> aitransplural
    
    airoute --> UrlGen
    aiconfig --> ConfigObj
    aitrans --> I18nObj
    aitransplural --> I18nObj
    
    ContextObj --> I18nObj
    ContextObj --> ConfigObj
```

Sources: [src/helpers.php:1-91]()

## Helper Function Details

The helper functions are defined in `src/helpers.php` and are globally available throughout your application.

| Function | Purpose | Parameters | Return Value |
|----------|---------|------------|-------------|
| `airoute()` | Generate URLs to named routes | Route name, parameters, absolute flag | URL string |
| `aiconfig()` | Get configuration values | Configuration key, default value | Configuration value |
| `aitrans()` | Translate singular text | Text, parameters, domain, locale | Translated string |
| `aitransplural()` | Translate plural forms | Singular, plural, number, parameters, domain, locale | Translated string |

Sources: [src/helpers.php:1-91]()

### Route Helpers

The `airoute()` function simplifies the generation of URLs for named routes while automatically preserving multi-shop parameters.

```mermaid
flowchart LR
    subgraph "airoute() Function"
        A["Call airoute()"] --> B["Get current route"]
        B --> C{"Is multi-shop enabled?"}
        C -->|"Yes"| D["Add site parameter"]
        C -->|"No"| E["Skip site parameter"]
        D --> F["Add locale & currency parameters"]
        E --> F
        F --> G["Generate route URL"]
    end
    
    subgraph "Parameters"
        P1["Name: route name"]
        P2["Parameters: array"]
        P3["Absolute: boolean"]
    end
    
    A --- P1
    A --- P2
    A --- P3
```

#### Usage Example

The `airoute()` function preserves the current site, locale, and currency parameters when generating URLs, which is essential for multi-shop environments:

```php
// Generate URL to the product detail page
$url = airoute('aimeos_shop_detail', ['d_prodid' => $productId]);
```

When called, `airoute()` automatically adds:
- `site` parameter from current request or configuration
- `locale` parameter from current request
- `currency` parameter from current request

#### Implementation Details

The function ensures that the site, locale, and currency parameters are preserved when generating URLs. It first checks if a current route exists and then adds these parameters if they aren't already provided.

Sources: [src/helpers.php:9-32]()

### Configuration Helpers

The `aiconfig()` function provides a convenient way to access Aimeos configuration values.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant aiconfig as "aiconfig() Function"
    participant AimeosConfig as "Aimeos Config Service"
    participant ConfigObj as "Configuration Object"
    
    App->>aiconfig: aiconfig(key, default)
    aiconfig->>AimeosConfig: app('aimeos.config')
    AimeosConfig->>ConfigObj: get()
    ConfigObj->>aiconfig: Config instance
    aiconfig->>ConfigObj: get(key, default)
    ConfigObj->>aiconfig: Configuration value
    aiconfig->>App: Return value
```

#### Usage Example

Retrieve configuration values using a dot-notation path:

```php
// Get the number of products per page with a default of 48
$limit = aiconfig('client/html/catalog/lists/size', 48);

// Get payment methods configuration
$paymentMethods = aiconfig('client/html/checkout/standard/payment/methods');
```

#### Implementation Details

The function provides a shortcut to the Aimeos configuration service, using Laravel's service container to access it.

Sources: [src/helpers.php:35-48]()

### Translation Helpers

Aimeos provides two translation helper functions:

1. `aitrans()` - For singular translations
2. `aitransplural()` - For translations with plural forms

```mermaid
graph TD
    subgraph "Translation Functions"
        aitrans["aitrans()"]
        aitransplural["aitransplural()"]
    end
    
    subgraph "Context Service"
        ContextGet["get()"]
    end
    
    subgraph "I18n System"
        i18n["i18n() Method"]
        dt["dt() - Domain Translation"]
        dn["dn() - Domain Translation with Plural"]
    end
    
    aitrans --> ContextGet
    aitransplural --> ContextGet
    ContextGet --> i18n
    i18n --> dt
    i18n --> dn
    aitrans --> dt
    aitransplural --> dn
    dt --> vsprintf["vsprintf() - Parameter Replacement"]
    dn --> vsprintf
```

#### Usage Examples

Singular translation:

```php
// Simple translation
$message = aitrans('Thank you for your order');

// Translation with parameter replacement
$message = aitrans('Hello %1$s', [$username], 'client');

// Translation with specific locale
$message = aitrans('Add to basket', [], 'client', 'en');
```

Plural translation:

```php
// Translate based on item count
$message = aitransplural(
    '%1$d product', // singular form
    '%1$d products', // plural form
    $count, // number to determine form
    [$count], // parameters for replacement
    'client', // domain
    'en' // locale (optional)
);
```

#### Implementation Details

Both translation functions access the i18n service through the Aimeos context:

1. `aitrans()` uses the `dt()` (domain translation) method
2. `aitransplural()` uses the `dn()` (domain translation with number/plural support) method

The functions automatically handle parameter replacement using `vsprintf()`.

Sources: [src/helpers.php:51-90]()

## Helper Function Integration

The following diagram illustrates how the helper functions integrate with the larger Aimeos architecture:

```mermaid
graph TD
    subgraph "Application Code"
        Controller["Controller"]
        View["View/Templates"]
        Model["Model/Service"]
    end
    
    subgraph "Helper Functions"
        airoute["airoute()"]
        aiconfig["aiconfig()"]
        aitrans["aitrans()"]
        aitransplural["aitransplural()"]
    end
    
    subgraph "Core Systems"
        Context["Context System"]
        Config["Configuration System"]
        I18n["Internationalization"]
        Routes["Route System"]
    end
    
    Controller --> airoute
    Controller --> aiconfig
    Controller --> aitrans
    Controller --> aitransplural
    
    View --> airoute
    View --> aiconfig
    View --> aitrans
    View --> aitransplural
    
    Model --> aiconfig
    
    airoute --> Routes
    aiconfig --> Config
    aitrans --> I18n
    aitransplural --> I18n
    
    Context --> Config
    Context --> I18n
```

Sources: [src/helpers.php:1-91]()

## Best Practices

When using the Aimeos helper functions, consider the following best practices:

1. **Route Generation**: Use `airoute()` instead of Laravel's `route()` function when generating URLs within the Aimeos shop to ensure that multi-shop parameters are preserved.

2. **Configuration Access**: 
   - Use `aiconfig()` for accessing Aimeos-specific configuration values
   - For Laravel configuration, continue using Laravel's `config()` helper

3. **Translations**:
   - Use `aitrans()` for simple translations
   - Use `aitransplural()` when dealing with content that requires different forms based on quantity
   - Always specify the translation domain (typically 'client' for frontend and 'admin' for backend)

4. **Performance Consideration**: For high-frequency code paths, consider caching the values returned by these helper functions to reduce overhead.

Sources: [src/helpers.php:1-91]()

## Related Topics

For more information about related systems, see:

- [Context System](#3.1) - Details about the Context system which powers the translation and configuration helpers
- [Internationalization](#3.4) - In-depth information about the internationalization system
- [Facades](#8) - Object-oriented alternatives to helper functions
- [Configuration System](#3.3) - Details about how configuration works across the application

---

# Page: Route Helpers

# Route Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers.php](src/helpers.php)

</details>



The Aimeos Laravel package provides helper functions to simplify common tasks in e-commerce development. This document describes the route helper functions available in the Aimeos Laravel framework, with a focus on the `airoute()` function which extends Laravel's routing capabilities with Aimeos-specific features.

For information about translation helpers, see [Translation Helpers](#7.2), and for configuration helpers, see [Configuration Helpers](#7.3).

## The airoute() Function

The `airoute()` function generates URLs to named routes while automatically preserving important contextual parameters like site, locale, and currency. This ensures consistent user experience across page requests, especially in multi-shop setups.

### Function Signature

```php
function airoute($name, $parameters = [], $absolute = true)
```

Parameters:
- `$name`: The name of the route (string or array)
- `$parameters`: Parameters to pass to the route (array)
- `$absolute`: Whether to generate an absolute URL (boolean, default: true)

Returns:
- A string containing the generated URL

Sources: [src/helpers.php:19-31]()

### URL Generation Process

Here's a diagram showing how `airoute()` processes and generates URLs:

```mermaid
flowchart TD
    A["Call to airoute()"] --> B["Check current route"]
    B --> C{"Current route exists?"}
    C -->|"Yes"| D["Get site, locale, currency from current request"]
    C -->|"No"| F["Skip parameter inheritance"]
    D --> E{"Is multi-shop enabled?"}
    E -->|"Yes"| G["Use site from request or config default"]
    E -->|"No"| H["No site handling needed"]
    G --> I["Merge parameters"]
    H --> I
    F --> I
    I --> J["Filter out null parameters"]
    J --> K["Generate URL with Laravel route()"]
    K --> L["Return final URL"]
```

Sources: [src/helpers.php:19-31]()

## Parameter Preservation

The key feature of `airoute()` is its automatic handling of contextual parameters, which eliminates the need to manually pass these parameters with every route call:

```mermaid
graph LR
    subgraph "Request Sources"
        A["Current Route Parameters"]
        B["Request Query Parameters"]
        C["Configuration Defaults"]
    end
    
    subgraph "airoute() Parameter Handling"
        D["Parameter Collection"]
        E["Parameter Merging"]
        F["Null Filtering"]
    end
    
    subgraph "Result"
        G["Generated URL with Context"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
```

The function automatically preserves these critical parameters:

| Parameter | Source                                            | Purpose                               |
|-----------|---------------------------------------------------|---------------------------------------|
| site      | Route parameter, request, or configuration default | Identifies shop in multi-shop setups  |
| locale    | Route parameter or request                        | Sets language/region                  |
| currency  | Route parameter or request                        | Sets currency for product pricing     |

Sources: [src/helpers.php:23-27]()

## Multi-shop Support

For multi-shop setups, `airoute()` has special handling:

1. Checks if multi-shop is enabled via `config('app.shop_multishop')`
2. If enabled, it retrieves the site parameter from:
   - Current route parameters
   - Request parameters
   - Default site in configuration (`config('shop.mshop.locale.site', 'default')`)
3. This site parameter is automatically added to generated URLs

This ensures users remain in their selected shop context when navigating through the application.

Sources: [src/helpers.php:23]()

## Usage Examples

### Basic Route Generation

```php
// Generate URL for product detail page
$url = airoute('shop.detail', ['d_prodid' => '123']);

// Result: https://example.com/shop/detail/123?site=default&locale=en&currency=USD
```

### With Custom Parameters

```php
// Generate URL with custom parameters while preserving context
$url = airoute('shop.checkout.confirm', [
    'step' => 'payment',
    'order_id' => '1001'
]);

// Result preserves site, locale, and currency from current request
```

### Overriding Context Parameters

```php
// Switch language while keeping other context
$url = airoute('shop.account', ['locale' => 'de']);

// Result: https://example.com/shop/account?site=default&locale=de&currency=USD
```

## Comparison with Laravel's Route Functions

This comparison highlights why you should use `airoute()` for Aimeos routes:

| Function      | Preserves Context | Multi-shop Aware | Default URL Type |
|---------------|-------------------|------------------|------------------|
| `airoute()`   | Yes               | Yes              | Absolute         |
| `route()`     | No                | No               | Absolute         |
| `url()->route()` | No            | No               | Absolute         |

## Implementation Details

The `airoute()` function is implemented in the helpers.php file and is globally available throughout your application once the Aimeos service provider is loaded.

The function is wrapped in a conditional check to avoid redefinition if it already exists:

```php
if (!function_exists('airoute')) {
    function airoute($name, $parameters = [], $absolute = true) {
        // Implementation
    }
}
```

Sources: [src/helpers.php:9-32]()

## Integration with Aimeos Components

The `airoute()` function works seamlessly with other Aimeos components:

```mermaid
graph TD
    subgraph "Frontend Controllers"
        CatalogCtrl["CatalogController"]
        CheckoutCtrl["CheckoutController"]
        BasketCtrl["BasketController"]
        AccountCtrl["AccountController"]
    end
    
    subgraph "Templates"
        Views["Blade Views"]
    end
    
    subgraph "Helper Functions"
        airoute["airoute()"]
        aitrans["aitrans()"]
        aiconfig["aiconfig()"]
    end
    
    CatalogCtrl --> airoute
    CheckoutCtrl --> airoute
    BasketCtrl --> airoute
    AccountCtrl --> airoute
    Views --> airoute
    
    airoute --> Router["Laravel Router"]
    Router --> URL["Generated URL"]
```

Sources: [src/helpers.php:9-32]()

## Best Practices

- Always use `airoute()` instead of Laravel's `route()` for Aimeos routes to maintain proper context
- Don't explicitly pass site, locale, or currency parameters unless you want to override the current values
- Use `airoute()` in both controllers and views for consistent URL generation
- Remember that `airoute()` generates absolute URLs by default (set the third parameter to `false` for relative URLs)

## Summary

The `airoute()` function is a critical component of the Aimeos Laravel framework that ensures proper URL generation with context preservation. By automatically including site, locale, and currency parameters, it simplifies development of multi-shop, multi-language e-commerce applications.

---

# Page: Translation Helpers

# Translation Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers.php](src/helpers.php)

</details>



Translation helpers in Aimeos Laravel provide a straightforward way to internationalize text in your application. These global functions make it easy to translate strings and handle singular/plural variations across different languages. For more information about the broader internationalization system, see [Internationalization](#3.4).

## Overview of Translation Helpers

Aimeos Laravel provides two primary translation helper functions that simplify the process of displaying text in multiple languages:

1. `aitrans()` - Translates a single message with optional parameter substitution
2. `aitransplural()` - Translates messages with singular/plural forms based on a numeric value

These helper functions serve as convenient wrappers around the core i18n functionality, allowing easy access to translations throughout your application.

Sources: [src/helpers.php:51-90]()

## Translation Helper Architecture

The translation helpers connect your application code with the Aimeos internationalization system through the context object.

```mermaid
flowchart TD
    A["Application Code"] --> B["aitrans()/aitransplural()"]
    B --> C["Context i18n System"]
    C --> D["Translation Storage"]
    D --> E["Translated Output"]
    
    subgraph "Helper Function Flow"
        B
    end
    
    subgraph "Aimeos Core"
        C
        D
    end
```

Both helper functions follow a similar pattern:
1. Obtain the i18n object from the Aimeos context
2. Call the appropriate translation method on the i18n object
3. Apply parameter substitution using vsprintf
4. Return the resulting translated string

Sources: [src/helpers.php:51-90]()

## The `aitrans()` Function

The `aitrans()` function is used for simple translations of a single message string.

### Function Signature

```mermaid
classDiagram
    class aitrans {
        +aitrans(string $singular, array $params, string $domain, string $locale) string
    }
    
    class "Parameters" {
        $singular: "Text to translate"
        $params: "Parameters for placeholders (optional)"
        $domain: "Translation domain (default: 'client')"
        $locale: "Language code (optional)"
    }
    
    aitrans --> "Parameters"
```

### Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| $singular | string | The message to translate | (required) |
| $params | array | List of parameters for replacing placeholders | empty array |
| $domain | string | Translation domain | 'client' |
| $locale | string | ISO language code (e.g., 'en', 'en_US') | null (uses current locale) |

### Implementation Details

The `aitrans()` function retrieves the i18n object from the current context, then calls the `dt()` (domain translate) method to translate the string. Finally, it uses `vsprintf()` to replace any placeholders with the provided parameters.

Sources: [src/helpers.php:51-68]()

## The `aitransplural()` Function

The `aitransplural()` function handles translations that require singular and plural forms based on a numeric value.

### Function Signature

```mermaid
classDiagram
    class aitransplural {
        +aitransplural(string $singular, string $plural, int $number, array $params, string $domain, string $locale) string
    }
    
    class "Parameters" {
        $singular: "Text for singular form"
        $plural: "Text for plural form"
        $number: "Count to determine form"
        $params: "Parameters for placeholders (optional)"
        $domain: "Translation domain (default: 'client')"
        $locale: "Language code (optional)"
    }
    
    aitransplural --> "Parameters"
```

### Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| $singular | string | Message for singular form | (required) |
| $plural | string | Message for plural form | (required) |
| $number | integer | Count to determine which form to use | (required) |
| $params | array | Parameters for replacing placeholders | empty array |
| $domain | string | Translation domain | 'client' |
| $locale | string | ISO language code (e.g., 'en', 'en_US') | null (uses current locale) |

### Implementation Details

The `aitransplural()` function retrieves the i18n object from the current context, then calls the `dn()` (domain numeric) method to translate the string with the appropriate singular or plural form based on the provided number. Then it uses `vsprintf()` to replace placeholders with parameters.

Sources: [src/helpers.php:71-90]()

## Translation Process Flow

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Helper as "Translation Helper"
    participant Context as "Aimeos Context"
    participant I18n as "i18n Object"
    participant Trans as "Translation Repository"
    
    App->>Helper: aitrans("Hello %s", ["World"])
    Helper->>Context: app('aimeos.context')->get()
    Context->>Helper: context object
    Helper->>Context: context->i18n(locale)
    Context->>I18n: i18n object for locale
    I18n->>Helper: i18n instance
    Helper->>I18n: i18n->dt("client", "Hello %s")
    I18n->>Trans: Look up translation
    Trans->>I18n: Translated text
    Helper->>App: vsprintf(translation, ["World"])
```

Sources: [src/helpers.php:51-90]()

## Usage Examples

### Basic Translation

```php
// Simple translation
echo aitrans('Hello');
// Output: 'Hallo' (in German)
```

### Translation with Parameter Substitution

```php
// Translation with parameter
echo aitrans('Hello %s', ['World']);
// Output: 'Hallo Welt' (in German)

// Multiple parameters
echo aitrans('Welcome to %s, %s', ['Aimeos', 'User']);
// Output: 'Willkommen bei Aimeos, Benutzer' (in German)
```

### Plural Translation

```php
// Singular form
echo aitransplural('One item', '%1$d items', 1);
// Output: 'Ein Artikel' (in German)

// Plural form
echo aitransplural('One item', '%1$d items', 5, [5]);
// Output: '5 Artikel' (in German)
```

### Translation with Custom Domain

```php
// Using admin domain instead of client
echo aitrans('Product', [], 'admin');
// Output: 'Produkt' (in German, using admin translations)
```

### Translation with Specified Locale

```php
// Force translation to French regardless of current locale
echo aitrans('Hello', [], 'client', 'fr');
// Output: 'Bonjour' (in French)
```

Sources: [src/helpers.php:51-90]()

## Translation Domains

Translation domains separate translations into logical groups. Each domain has its own set of translation strings.

Common domains in Aimeos include:

| Domain | Description |
|--------|-------------|
| client | Frontend shop translations |
| admin | Admin interface translations |
| mshop | Core shop components translations |
| controller | Controller-specific translations |

When using translation helpers, specifying the correct domain ensures you get the appropriate translation for the context in which the text is displayed.

Sources: [src/helpers.php:51-90]()

## Relationship to i18n System

The translation helpers are convenient wrappers around the core i18n system in Aimeos. They access the i18n component through the Aimeos context.

```mermaid
graph TD
    subgraph "Helper Functions"
        A["aitrans()"]
        B["aitransplural()"]
    end
    
    subgraph "Aimeos Core"
        C["Context"]
        D["i18n System"]
        E["Translation Storage"]
    end
    
    A --> |"Uses"| C
    B --> |"Uses"| C
    C --> |"Provides"| D
    D --> |"Retrieves from"| E
```

The underlying i18n system handles:
- Loading translations for the requested locale
- Selecting the appropriate plural form based on language rules
- Falling back to default translations when needed

Sources: [src/helpers.php:51-90]()

## Best Practices

1. **Use parameters instead of string concatenation**: Always use placeholders and parameters rather than concatenating strings for better translation quality.

   ```php
   // Good
   aitrans('Hello %s', ['World']);
   
   // Bad
   aitrans('Hello') . ' ' . 'World';
   ```

2. **Provide context with domains**: Use the appropriate domain for the context where the translation will be used.

3. **Use plural translation when count varies**: When displaying count-based messages, always use `aitransplural()` instead of conditionals.

   ```php
   // Good
   aitransplural('One item', '%1$d items', $count, [$count]);
   
   // Bad
   if($count == 1) {
       aitrans('One item');
   } else {
       aitrans('%1$d items', [$count]);
   }
   ```

4. **Include the number in parameters**: For plural translations, remember to include the number in the parameters array for correct substitution.

Sources: [src/helpers.php:51-90]()

---

# Page: Configuration Helpers

# Configuration Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers.php](src/helpers.php)

</details>



## Purpose and Scope

This document describes the configuration helper functions available in the Aimeos Laravel e-commerce framework. These helpers provide a convenient way to access configuration settings throughout your application without having to inject the configuration service or manually create a context object. For information about the overall configuration system architecture, see [Configuration System](#3.3).

Sources: [src/helpers.php:35-48]()

## Available Configuration Helpers

The Aimeos Laravel package provides a global helper function for accessing configuration values:

| Function | Description |
|----------|-------------|
| `aiconfig(string $key, mixed $default = null): mixed` | Returns the configuration value for the specified key or the default value if the key doesn't exist |

### Function Details

#### aiconfig()

The `aiconfig()` function allows you to retrieve any configuration value from the Aimeos configuration system:

```php
$value = aiconfig('client/html/catalog/lists/basket-add', false);
```

**Parameters:**
- `$key` (string): The configuration key using the Aimeos path notation (component/subpart/section/setting)
- `$default` (mixed, optional): Default value to return if the configuration key is not found

**Returns:**
- The configuration value (of any type) or the default value if the key doesn't exist

Sources: [src/helpers.php:35-48]()

## How Configuration Helpers Work

The configuration helpers provide a simplified interface to access the underlying configuration system in Aimeos.

### Configuration Helper Access Pattern

```mermaid
flowchart TD
    A["Application Code"] -->|"aiconfig('key', default)"| B["Helper Function"]
    B -->|"app('aimeos.config')"| C["Aimeos Config Service"]
    C -->|"get()"| D["Config Object"]
    D -->|"get('key', default)"| E["Configuration Value"]
    E --> A
```

The `aiconfig()` function internally uses Laravel's service container to retrieve the 'aimeos.config' service, which provides access to the configuration system. This eliminates the need to manually create a context object or inject dependencies when you just need to access configuration values.

Sources: [src/helpers.php:44-46]()

### Configuration System Integration

```mermaid
classDiagram
    class aiconfig {
        <<function>>
        +aiconfig(key, default) mixed
    }
    
    class AimeosConfigService {
        +get() ConfigIface
    }
    
    class ConfigIface {
        +get(key, default) mixed
        +set(key, value) void
        +getAll() array
    }
    
    class LaravelServiceContainer {
        +make(service) object
    }
    
    aiconfig --> LaravelServiceContainer: uses app()
    LaravelServiceContainer --> AimeosConfigService: provides
    AimeosConfigService --> ConfigIface: returns
    aiconfig --> ConfigIface: calls get()
```

The diagram above shows how the `aiconfig()` helper function interacts with the Aimeos configuration system through Laravel's service container.

Sources: [src/helpers.php:35-48]()

## Configuration Key Structure

Configuration keys in Aimeos follow a hierarchical structure using slashes as separators:

```
component/subpart/section/setting
```

For example:
- `client/html/catalog/lists/limit` - Default number of products shown in a product list
- `controller/jobs/product/import/csv/location` - Location of CSV import files

The Aimeos configuration system supports a wide variety of settings for all components of the shop system.

## Best Practices

### When to Use Configuration Helpers

- Use `aiconfig()` when you need quick access to configuration values without creating a context
- Best for accessing global configuration settings in blade templates or controllers
- Useful for reusable components that need consistent configuration access

### Example Usage Scenarios

1. **In Blade Templates:**
   ```php
   @if(aiconfig('client/html/catalog/filter/enable', true))
       <!-- Show filter component -->
   @endif
   ```

2. **In Controllers:**
   ```php
   $limit = aiconfig('client/html/catalog/lists/limit', 12);
   ```

3. **For Feature Flags:**
   ```php
   if(aiconfig('custom/features/new-checkout', false)) {
       // Use new checkout process
   } else {
       // Use traditional checkout
   }
   ```

## Related Configuration Tools

While `aiconfig()` provides direct access to configuration values, remember that Aimeos also offers:

1. A full configuration system accessible through the context object
2. Environment-specific configuration through Laravel's config system
3. Multi-site configuration capabilities

These facilities are documented in [Configuration System](#3.3).

Sources: [src/helpers.php:35-48]()

---

# Page: Facades

# Facades

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Facades/Attribute.php](src/Facades/Attribute.php)
- [src/Facades/Basket.php](src/Facades/Basket.php)
- [src/Facades/Catalog.php](src/Facades/Catalog.php)
- [src/Facades/Cms.php](src/Facades/Cms.php)
- [src/Facades/Customer.php](src/Facades/Customer.php)
- [src/Facades/Locale.php](src/Facades/Locale.php)
- [src/Facades/Order.php](src/Facades/Order.php)
- [src/Facades/Product.php](src/Facades/Product.php)
- [src/Facades/Service.php](src/Facades/Service.php)
- [src/Facades/Stock.php](src/Facades/Stock.php)
- [src/Facades/Subscription.php](src/Facades/Subscription.php)

</details>



Facades in the Aimeos Laravel e-commerce framework provide a simplified, static interface to access the underlying frontend controllers. They serve as convenient entry points for developers to interact with core Aimeos services while maintaining Laravel's elegant syntax. This document covers all available facades, their purpose, and how to use them effectively in your application.

## Purpose and Scope

Aimeos facades are built on top of Laravel's facade system and give you access to core e-commerce functionality like product management, order processing, customer management, and more. They abstract away the complexity of obtaining and configuring controller instances, enabling a clean syntax for common operations.

For information about helper functions that provide similar functionality, see [Helper Functions](#7).

## Available Facades

The Aimeos package provides a comprehensive set of facades that map to frontend controllers, each responsible for a specific domain in the e-commerce framework. All facades are located in the `Aimeos\Shop\Facades` namespace.

| Facade | Service Identifier | Controller Interface | Purpose |
|--------|-------------------|---------------------|---------|
| Attribute | aimeos.frontend.attribute | \Aimeos\Controller\Frontend\Attribute\Iface | Managing product attributes |
| Basket | aimeos.frontend.basket | \Aimeos\Controller\Frontend\Basket\Iface | Shopping cart operations |
| Catalog | aimeos.frontend.catalog | \Aimeos\Controller\Frontend\Catalog\Iface | Category handling |
| Cms | aimeos.frontend.cms | \Aimeos\Controller\Frontend\Product\Iface | Content management |
| Customer | aimeos.frontend.customer | \Aimeos\Controller\Frontend\Customer\Iface | Customer operations |
| Locale | aimeos.frontend.locale | \Aimeos\Controller\Frontend\Locale\Iface | Site and language handling |
| Order | aimeos.frontend.order | \Aimeos\Controller\Frontend\Order\Iface | Order processing |
| Product | aimeos.frontend.product | \Aimeos\Controller\Frontend\Product\Iface | Product operations |
| Service | aimeos.frontend.service | \Aimeos\Controller\Frontend\Service\Iface | Payment and delivery services |
| Stock | aimeos.frontend.stock | \Aimeos\Controller\Frontend\Stock\Iface | Stock level management |
| Subscription | aimeos.frontend.subscription | \Aimeos\Controller\Frontend\Subscription\Iface | Subscription handling |

Sources: [src/Facades/Attribute.php](), [src/Facades/Basket.php](), [src/Facades/Catalog.php](), [src/Facades/Cms.php](), [src/Facades/Customer.php](), [src/Facades/Locale.php](), [src/Facades/Order.php](), [src/Facades/Product.php](), [src/Facades/Service.php](), [src/Facades/Stock.php](), [src/Facades/Subscription.php]()

## How Facades Work in Aimeos

### Facade Architecture

```mermaid
classDiagram
    class IlluminateFacade {
        +static __callStatic()
        #static getFacadeAccessor()
        -static resolveFacadeInstance()
    }
    
    class AimeosFacade {
        #getFacadeAccessor(): string
    }
    
    class ProductFacade {
        #getFacadeAccessor(): string
    }
    
    class BasketFacade {
        #getFacadeAccessor(): string
    }
    
    class CustomerFacade {
        #getFacadeAccessor(): string
    }
    
    class FrontendController {
        +method1()
        +method2()
        +method3()
    }
    
    class ServiceContainer {
        +make(service: string): object
    }
    
    IlluminateFacade <|-- AimeosFacade
    AimeosFacade <|-- ProductFacade
    AimeosFacade <|-- BasketFacade
    AimeosFacade <|-- CustomerFacade
    
    IlluminateFacade ..> ServiceContainer: resolves service from
    ServiceContainer ..> FrontendController: returns instance of
```

Aimeos facades follow Laravel's facade pattern. The underlying mechanism works as follows:

1. Each facade extends Laravel's base `Illuminate\Support\Facades\Facade` class
2. The facade implements the `getFacadeAccessor()` method that returns a service identifier
3. When you call a method on the facade, Laravel resolves the service from the container
4. The method call is proxied to the resolved service instance

For example, the `Product` facade resolves to the product frontend controller registered with the service identifier `aimeos.frontend.product`.

Sources: [src/Facades/Product.php]()

### Integration with Aimeos Context

```mermaid
sequenceDiagram
    participant Developer
    participant Facade as "Aimeos Facade"
    participant Container as "Service Container"
    participant ShopServiceProvider as "ShopServiceProvider"
    participant Controller as "Frontend Controller"
    participant Context as "Aimeos Context"
    
    Developer->>Facade: Call static method
    Facade->>Container: Request service
    Container->>ShopServiceProvider: Resolve service binding
    ShopServiceProvider->>Controller: Create controller instance
    ShopServiceProvider->>Context: Get context
    Context->>Controller: Inject context
    Controller->>Facade: Return configured controller
    Facade->>Developer: Return result
```

When you use an Aimeos facade, the following process happens behind the scenes:

1. The static facade call is intercepted by Laravel's `__callStatic` method
2. The service container resolves the appropriate frontend controller
3. The controller is initialized with the Aimeos context containing configurations, database connections, and other dependencies
4. Your method call is executed on the fully configured controller
5. The result is returned to your code

This process abstracts away the complexity of manually creating and configuring controller instances.

## Using Facades in Your Code

### Basic Usage

To use Aimeos facades in your code, simply import the facade class and call methods on it:

```php
<?php
use Aimeos\Shop\Facades\Product;

// Get a list of products
$products = Product::uses(['text', 'price', 'media'])
    ->category(123)
    ->search();
```

### Product Operations Example

```php
<?php
use Aimeos\Shop\Facades\Product;

// Search for products with specific criteria
$products = Product::uses(['text', 'price', 'media'])
    ->text('search term')
    ->category(123)
    ->sort('name')
    ->slice(0, 10)
    ->search();
```

### Basket Operations Example

```php
<?php
use Aimeos\Shop\Facades\Basket;

// Add a product to the basket
$basket = Basket::get();
$basket = Basket::addProduct($basket, 123, 1);
```

### Order Retrieval Example

```php
<?php
use Aimeos\Shop\Facades\Order;

// Get list of orders for current user
$orders = Order::search();
```

## Facade Relationships

The following diagram illustrates how the different facades relate to each other and the overall Aimeos system:

```mermaid
graph TD
    subgraph "Frontend Controllers"
        Product["Product Controller"]
        Basket["Basket Controller"]
        Order["Order Controller"]
        Customer["Customer Controller"]
        Catalog["Catalog Controller"]
        Service["Service Controller"]
        Attribute["Attribute Controller"]
        Stock["Stock Controller"]
        Subscription["Subscription Controller"]
        Locale["Locale Controller"]
        Cms["CMS Controller"]
    end
    
    subgraph "Aimeos Facades"
        ProductFacade["Product Facade"]
        BasketFacade["Basket Facade"]
        OrderFacade["Order Facade"]
        CustomerFacade["Customer Facade"]
        CatalogFacade["Catalog Facade"]
        ServiceFacade["Service Facade"]
        AttributeFacade["Attribute Facade"]
        StockFacade["Stock Facade"]
        SubscriptionFacade["Subscription Facade"]
        LocaleFacade["Locale Facade"]
        CmsFacade["Cms Facade"]
    end
    
    subgraph "Application Code"
        Controllers["Laravel Controllers"]
        Commands["Artisan Commands"]
        Middleware["Middleware"]
        Views["Blade Views"]
    end
    
    ProductFacade --> Product
    BasketFacade --> Basket
    OrderFacade --> Order
    CustomerFacade --> Customer
    CatalogFacade --> Catalog
    ServiceFacade --> Service
    AttributeFacade --> Attribute
    StockFacade --> Stock
    SubscriptionFacade --> Subscription
    LocaleFacade --> Locale
    CmsFacade --> Cms
    
    Controllers --> ProductFacade
    Controllers --> BasketFacade
    Controllers --> OrderFacade
    Controllers --> CustomerFacade
    Controllers --> CatalogFacade
    
    Commands --> ProductFacade
    Commands --> CustomerFacade
    
    Views --> ProductFacade
    
    BasketFacade --> ProductFacade
    BasketFacade --> ServiceFacade
    OrderFacade --> BasketFacade
    
    Product --> Basket: "can be added to"
    Catalog --> Product: "contains"
    Service --> Basket: "is used in"
    Customer --> Order: "places"
    Order --> Subscription: "can create"
```

Sources: [src/Facades/Product.php](), [src/Facades/Basket.php](), [src/Facades/Order.php](), [src/Facades/Customer.php](), [src/Facades/Catalog.php](), [src/Facades/Service.php](), [src/Facades/Attribute.php](), [src/Facades/Stock.php](), [src/Facades/Subscription.php](), [src/Facades/Locale.php](), [src/Facades/Cms.php]()

## Facade to Service Container Mapping

This diagram shows how facade names in your code map to service identifiers in the service container:

```mermaid
graph LR
    subgraph "Frontend Code"
        PF["Product::method()"]
        BF["Basket::method()"]
        OF["Order::method()"]
        CF["Customer::method()"]
        SF["Service::method()"]
    end
    
    subgraph "Service Container"
        PS["aimeos.frontend.product"]
        BS["aimeos.frontend.basket"]
        OS["aimeos.frontend.order"]
        CS["aimeos.frontend.customer"]
        SS["aimeos.frontend.service"]
    end
    
    subgraph "Controller Implementations"
        PI["ProductController"]
        BI["BasketController"]
        OI["OrderController"]
        CI["CustomerController"]
        SI["ServiceController"]
    end
    
    PF --> PS
    BF --> BS
    OF --> OS
    CF --> CS
    SF --> SS
    
    PS --> PI
    BS --> BI
    OS --> OI
    CS --> CI
    SS --> SI
```

Sources: [src/Facades/Product.php](), [src/Facades/Basket.php](), [src/Facades/Order.php](), [src/Facades/Customer.php](), [src/Facades/Service.php]()

## Best Practices

1. **Type Hinting**: When working with facades, use the correct return type in your docblocks to get proper IDE autocompletion:
   ```php
   /**
    * @return \Aimeos\Controller\Frontend\Product\Iface
    */
   public function getProducts()
   {
       return Product::uses(['text', 'price'])->search();
   }
   ```

2. **Dependency Injection**: Consider using dependency injection for testable code instead of facades in complex applications:
   ```php
   public function __construct(
       protected \Aimeos\Controller\Frontend\Product\Iface $productController
   ) {}
   ```

3. **Service Locator Pattern**: Facades implement the Service Locator pattern, which provides a convenient way to access services but can make dependencies less explicit. Use them judiciously.

4. **Method Chaining**: Most Aimeos controller methods support method chaining, allowing for expressive, fluent interfaces when using facades.

## Conclusion

Aimeos facades provide a convenient, static interface for accessing the core functionality of the e-commerce framework. They simplify common operations and maintain Laravel's elegant syntax while giving you access to powerful e-commerce capabilities. For more detailed information on the specific methods available for each controller, refer to the Aimeos API documentation.

For information on helper functions that provide similar functionality, see [Helper Functions](#7).
For information on using command-line tools instead of facades, see [Command Line Tools](#9).

---

# Page: Available Facades

# Available Facades

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Facades/Attribute.php](src/Facades/Attribute.php)
- [src/Facades/Basket.php](src/Facades/Basket.php)
- [src/Facades/Catalog.php](src/Facades/Catalog.php)
- [src/Facades/Cms.php](src/Facades/Cms.php)
- [src/Facades/Customer.php](src/Facades/Customer.php)
- [src/Facades/Locale.php](src/Facades/Locale.php)
- [src/Facades/Order.php](src/Facades/Order.php)
- [src/Facades/Product.php](src/Facades/Product.php)
- [src/Facades/Service.php](src/Facades/Service.php)
- [src/Facades/Stock.php](src/Facades/Stock.php)
- [src/Facades/Subscription.php](src/Facades/Subscription.php)

</details>



## Purpose and Overview

Aimeos Laravel provides a set of facades that offer convenient access to the Aimeos frontend controllers. These facades follow the Laravel facade pattern, providing a static interface to objects that are registered in Laravel's service container. Using facades simplifies code by eliminating the need for manual dependency injection when accessing Aimeos services.

For information about how to effectively use these facades in your code, see [Using Facades](#8.2).

## Facade Architecture

The Aimeos Laravel package implements facades that serve as proxies to the underlying frontend controllers. Each facade extends Laravel's base `Facade` class and maps to a specific service in the container.

```mermaid
graph TD
    subgraph "Laravel Application"
        Controller["Application Controller"]
    end
    
    subgraph "Aimeos Facades"
        AF["Attribute::class"]
        BF["Basket::class"]
        CF["Catalog::class"]
        PF["Product::class"]
        OF["Order::class"]
        SF["Service::class"]
        OtherF["Other Facades..."]
    end
    
    subgraph "Service Container"
        AS["aimeos.frontend.attribute"]
        BS["aimeos.frontend.basket"]
        CS["aimeos.frontend.catalog"]
        PS["aimeos.frontend.product"]
        OS["aimeos.frontend.order"]
        SS["aimeos.frontend.service"]
        OtherS["Other Services..."]
    end
    
    subgraph "Aimeos Frontend Controllers"
        AC["Attribute Controller"]
        BC["Basket Controller"]
        CC["Catalog Controller"]
        PC["Product Controller"]
        OC["Order Controller"]
        SC["Service Controller"]
        OtherC["Other Controllers..."]
    end
    
    Controller --> AF & BF & CF & PF & OF & SF & OtherF
    
    AF --> AS
    BF --> BS
    CF --> CS
    PF --> PS
    OF --> OS
    SF --> SS
    OtherF --> OtherS
    
    AS --> AC
    BS --> BC
    CS --> CC
    PS --> PC
    OS --> OC
    SS --> SC
    OtherS --> OtherC
```

Sources: [src/Facades/Attribute.php](), [src/Facades/Basket.php](), [src/Facades/Catalog.php](), [src/Facades/Product.php](), [src/Facades/Order.php](), [src/Facades/Service.php]()

## Available Facades

Aimeos Laravel provides the following facades, each corresponding to a specific frontend controller:

| Facade | Service Container Key | Purpose |
|--------|----------------------|---------|
| `Aimeos\Shop\Facades\Attribute` | aimeos.frontend.attribute | Manages product attributes (color, size, etc.) |
| `Aimeos\Shop\Facades\Basket` | aimeos.frontend.basket | Handles shopping carts |
| `Aimeos\Shop\Facades\Catalog` | aimeos.frontend.catalog | Manages product categories |
| `Aimeos\Shop\Facades\Cms` | aimeos.frontend.cms | Manages content pages |
| `Aimeos\Shop\Facades\Customer` | aimeos.frontend.customer | Handles customer accounts |
| `Aimeos\Shop\Facades\Locale` | aimeos.frontend.locale | Manages languages and currencies |
| `Aimeos\Shop\Facades\Order` | aimeos.frontend.order | Processes orders |
| `Aimeos\Shop\Facades\Product` | aimeos.frontend.product | Manages products |
| `Aimeos\Shop\Facades\Service` | aimeos.frontend.service | Handles payment and delivery services |
| `Aimeos\Shop\Facades\Stock` | aimeos.frontend.stock | Manages product inventory |
| `Aimeos\Shop\Facades\Subscription` | aimeos.frontend.subscription | Handles recurring orders |

Sources: [src/Facades/Attribute.php](), [src/Facades/Basket.php](), [src/Facades/Catalog.php](), [src/Facades/Cms.php](), [src/Facades/Customer.php](), [src/Facades/Locale.php](), [src/Facades/Order.php](), [src/Facades/Product.php](), [src/Facades/Service.php](), [src/Facades/Stock.php](), [src/Facades/Subscription.php]()

## Facade Implementation Details

Each facade in Aimeos Laravel follows the same implementation pattern:

1. It extends `\Illuminate\Support\Facades\Facade`
2. It implements a `getFacadeAccessor()` method that returns the service container key
3. The return value from the facade is the corresponding frontend controller interface

For example, the Product facade is implemented as:

```php
class Product extends \Illuminate\Support\Facades\Facade
{
    protected static function getFacadeAccessor()
    {
        return 'aimeos.frontend.product';
    }
}
```

This implementation allows you to call methods on the facade statically, which will be delegated to the frontend controller instance.

Sources: [src/Facades/Product.php:14-26]()

## Facade Usage Pattern

The following diagram illustrates how facade calls are processed in the Aimeos Laravel system:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Facade as "Aimeos Facade"
    participant Container as "Service Container"
    participant Controller as "Frontend Controller"
    participant Domain as "Domain Manager"
    participant DB as "Database"

    App->>Facade: Static method call
    Facade->>Container: Resolve service
    Container->>Controller: Return controller instance
    Facade->>Controller: Forward method call
    Controller->>Domain: Execute business logic
    Domain->>DB: Perform database operations
    DB-->>Domain: Return data
    Domain-->>Controller: Return result
    Controller-->>Facade: Return result
    Facade-->>App: Return result
```

Sources: [src/Facades/Attribute.php](), [src/Facades/Basket.php](), [src/Facades/Catalog.php](), [src/Facades/Product.php](), [src/Facades/Order.php]()

## Facade Return Types

Each facade returns a specific controller interface:

| Facade | Return Type |
|--------|-------------|
| `Attribute` | `\Aimeos\Controller\Frontend\Attribute\Iface` |
| `Basket` | `\Aimeos\Controller\Frontend\Basket\Iface` |
| `Catalog` | `\Aimeos\Controller\Frontend\Catalog\Iface` |
| `Cms` | `\Aimeos\Controller\Frontend\Cms\Iface` |
| `Customer` | `\Aimeos\Controller\Frontend\Customer\Iface` |
| `Locale` | `\Aimeos\Controller\Frontend\Locale\Iface` |
| `Order` | `\Aimeos\Controller\Frontend\Order\Iface` |
| `Product` | `\Aimeos\Controller\Frontend\Product\Iface` |
| `Service` | `\Aimeos\Controller\Frontend\Service\Iface` |
| `Stock` | `\Aimeos\Controller\Frontend\Stock\Iface` |
| `Subscription` | `\Aimeos\Controller\Frontend\Subscription\Iface` |

Sources: [src/Facades/Attribute.php:20](), [src/Facades/Basket.php:20](), [src/Facades/Catalog.php:20](), [src/Facades/Cms.php:20](), [src/Facades/Customer.php:20](), [src/Facades/Locale.php:20](), [src/Facades/Order.php:20](), [src/Facades/Product.php:20](), [src/Facades/Service.php:20](), [src/Facades/Stock.php:20](), [src/Facades/Subscription.php:20]()

## Registration and Availability

The facades are registered through the Aimeos service provider and are automatically available throughout your Laravel application. Each facade provides access to a different component of the e-commerce functionality, allowing you to perform domain-specific operations.

These facades represent the primary entry points for interacting with Aimeos functionality from your Laravel application code. By providing a clean, consistent interface, they help maintain separation between your application and the Aimeos core.

---

# Page: Using Facades

# Using Facades

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Facades/Attribute.php](src/Facades/Attribute.php)
- [src/Facades/Basket.php](src/Facades/Basket.php)
- [src/Facades/Catalog.php](src/Facades/Catalog.php)
- [src/Facades/Cms.php](src/Facades/Cms.php)
- [src/Facades/Customer.php](src/Facades/Customer.php)
- [src/Facades/Locale.php](src/Facades/Locale.php)
- [src/Facades/Order.php](src/Facades/Order.php)
- [src/Facades/Product.php](src/Facades/Product.php)
- [src/Facades/Service.php](src/Facades/Service.php)
- [src/Facades/Stock.php](src/Facades/Stock.php)
- [src/Facades/Subscription.php](src/Facades/Subscription.php)

</details>



This page explains how to use Aimeos Facades in your Laravel application to access various frontend controllers easily. Facades provide a convenient, static interface to Aimeos services that are available in the service container. For a complete list of available facades, see [Available Facades](#8.1).

## What are Aimeos Facades?

Aimeos Facades follow the Laravel Facade pattern, providing a "static" interface to classes that are available in the service container. They serve as static proxies to underlying services, offering the convenience of static methods while maintaining testability and flexibility.

```mermaid
graph TD
    subgraph "Application Code"
        AppCode["Your Application Code"]
    end
    
    subgraph "Facade Layer"
        ProductFacade["Product Facade"]
        BasketFacade["Basket Facade"]
        CatalogFacade["Catalog Facade"]
        OtherFacades["Other Facades..."]
    end
    
    subgraph "Service Container"
        ProductService["aimeos.frontend.product"]
        BasketService["aimeos.frontend.basket"]
        CatalogService["aimeos.frontend.catalog"]
        OtherServices["Other Services..."]
    end
    
    subgraph "Aimeos Core Controllers"
        ProductController["Product Frontend Controller"]
        BasketController["Basket Frontend Controller"]
        CatalogController["Catalog Frontend Controller"]
        OtherControllers["Other Frontend Controllers"]
    end
    
    AppCode --> ProductFacade
    AppCode --> BasketFacade
    AppCode --> CatalogFacade
    AppCode --> OtherFacades
    
    ProductFacade --> ProductService
    BasketFacade --> BasketService
    CatalogFacade --> CatalogService
    OtherFacades --> OtherServices
    
    ProductService --> ProductController
    BasketService --> BasketController
    CatalogService --> CatalogController
    OtherServices --> OtherControllers
```

Sources: [src/Facades/Product.php](), [src/Facades/Basket.php](), [src/Facades/Catalog.php]()

## Available Facades

Aimeos provides several facades for accessing different parts of the e-commerce system:

| Facade | Service Identifier | Description |
|--------|-------------------|-------------|
| `Attribute` | aimeos.frontend.attribute | Access product attributes |
| `Basket` | aimeos.frontend.basket | Manage shopping baskets |
| `Catalog` | aimeos.frontend.catalog | Browse product categories |
| `Cms` | aimeos.frontend.cms | Access content management data |
| `Customer` | aimeos.frontend.customer | Manage customer data |
| `Locale` | aimeos.frontend.locale | Manage locale settings |
| `Order` | aimeos.frontend.order | Manage orders |
| `Product` | aimeos.frontend.product | Browse and search products |
| `Service` | aimeos.frontend.service | Access payment and delivery services |
| `Stock` | aimeos.frontend.stock | Retrieve stock information |
| `Subscription` | aimeos.frontend.subscription | Manage subscriptions |

Sources: [src/Facades/Attribute.php](), [src/Facades/Basket.php](), [src/Facades/Catalog.php](), [src/Facades/Cms.php](), [src/Facades/Customer.php](), [src/Facades/Locale.php](), [src/Facades/Order.php](), [src/Facades/Product.php](), [src/Facades/Service.php](), [src/Facades/Stock.php](), [src/Facades/Subscription.php]()

## Structure of Facades

Each Aimeos facade follows the same structure, extending Laravel's base `Facade` class and implementing the `getFacadeAccessor()` method that returns a service identifier:

```mermaid
classDiagram
    class LaravelFacade {
        #static getFacadeAccessor()
        +static __callStatic()
    }
    
    class ProductFacade {
        #static getFacadeAccessor(): string
    }
    
    class BasketFacade {
        #static getFacadeAccessor(): string
    }
    
    class OtherFacades {
        #static getFacadeAccessor(): string
    }
    
    LaravelFacade <|-- ProductFacade
    LaravelFacade <|-- BasketFacade
    LaravelFacade <|-- OtherFacades
    
    note for ProductFacade "Returns 'aimeos.frontend.product'"
    note for BasketFacade "Returns 'aimeos.frontend.basket'"
```

Sources: [src/Facades/Product.php:15-26](), [src/Facades/Basket.php:15-26]()

## Using Facades in Your Code

### Importing Facades

To use Aimeos facades in your code, you need to import them first:

```php
use Aimeos\Shop\Facades\Product;
use Aimeos\Shop\Facades\Basket;
use Aimeos\Shop\Facades\Catalog;
```

### Typical Usage Patterns

Here's how you would typically use Aimeos facades in your application:

```mermaid
sequenceDiagram
    participant Controller as "Your Controller"
    participant Facade as "Aimeos Facade"
    participant Service as "Frontend Service"
    participant Core as "Aimeos Core"
    
    Controller->>Facade: Static Method Call
    Facade->>Service: Resolve Service from Container
    Service->>Core: Execute Business Logic
    Core-->>Service: Return Results
    Service-->>Facade: Pass Results
    Facade-->>Controller: Return Results to Controller
```

Sources: [src/Facades/Product.php](), [src/Facades/Basket.php]()

### Examples for Common Facades

#### Product Facade

The Product Facade provides access to the product frontend controller. Use it to search and retrieve product information:

```php
// Search for products
$search = Product::uses(['text', 'price', 'media'])
    ->compare('product.status', '==', 1)
    ->compare('text.type', '==', 'name')
    ->compare('text.content', '~=', 'search term')
    ->sort('product.id')
    ->slice(0, 10)
    ->search();

// Get product by ID
$product = Product::uses(['text', 'price', 'media'])
    ->get($id);
```

#### Basket Facade

The Basket Facade allows you to manipulate the current user's shopping basket:

```php
// Get the basket for the current user
$basket = Basket::get();

// Add a product to the basket
$basket = Basket::get()->addProduct($productId, 1, [], [], [], [], []);

// Set the customer's address
$basket = Basket::get()->setAddress('payment', $addressData);

// Set the delivery service
$basket = Basket::get()->setService('delivery', $serviceId, []);
```

#### Catalog Facade

The Catalog Facade gives you access to the product category tree:

```php
// Get the root categories
$tree = Catalog::uses(['text', 'media'])
    ->getTree();

// Find a specific category
$node = Catalog::uses(['text', 'media'])
    ->find($catId);
```

## Best Practices for Using Facades

1. **Use Type Hinting**: When possible, use interface type hints rather than relying on facades in your services:

```php
public function myMethod(\Aimeos\Controller\Frontend\Product\Iface $productController)
{
    // Use $productController directly
}
```

2. **Dependency Injection in Tests**: When writing tests, you can mock the facade's underlying service:

```php
public function testSomething()
{
    $mock = $this->mock('aimeos.frontend.product');
    $mock->shouldReceive('search')->once()->andReturn([]);
    
    // Test code that uses Product facade
}
```

3. **Performance Considerations**: Be mindful of using multiple facade calls in loops - this can impact performance. Instead, get the controller instance once and reuse it:

```php
// Better approach for performance
$controller = Product::get();
foreach ($items as $item) {
    $controller->process($item);
}
```

By following these guidelines, you can effectively use Aimeos facades to access the e-commerce functionality within your Laravel application in a clean and maintainable way.

Sources: [src/Facades/Product.php](), [src/Facades/Basket.php](), [src/Facades/Catalog.php]()

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Command/AbstractCommand.php](src/Command/AbstractCommand.php)
- [src/Command/JobsCommand.php](src/Command/JobsCommand.php)
- [src/Command/SetupCommand.php](src/Command/SetupCommand.php)
- [tests/Command/JobsCommandTest.php](tests/Command/JobsCommandTest.php)
- [tests/Command/SetupCommandTest.php](tests/Command/SetupCommandTest.php)

</details>



Aimeos Laravel provides a set of command line tools that extend Laravel's Artisan command system. These tools facilitate various administrative tasks such as initializing the database, running background jobs, managing user accounts, and clearing caches. This page documents the available command line tools, their purpose, usage patterns, and implementation details.

For information about installation and setup, see [Installation and Setup](#2).

## Command Architecture

Aimeos commands follow a consistent architecture pattern, with all commands extending the `AbstractCommand` class, which itself extends Laravel's `Command` class. This provides a common foundation for all commands.

```mermaid
classDiagram
    class Command {
        <<Laravel>>
        #signature: string
        #description: string
        +handle()
    }
    
    class AbstractCommand {
        #addConfig(ctx): ContextIface
        #exec(context, fcn, sites): void
    }
    
    class SetupCommand {
        #signature: string
        #description: string
        +handle(): void
    }
    
    class JobsCommand {
        #signature: string
        #description: string
        +handle(): void
        #context(): ContextIface
    }
    
    class AccountCommand {
        #signature: string
        #description: string
        +handle(): void
    }
    
    class ClearCommand {
        #signature: string
        #description: string
        +handle(): void
    }
    
    Command <|-- AbstractCommand
    AbstractCommand <|-- SetupCommand
    AbstractCommand <|-- JobsCommand
    AbstractCommand <|-- AccountCommand
    AbstractCommand <|-- ClearCommand
```

Sources: [src/Command/AbstractCommand.php](), [src/Command/SetupCommand.php](), [src/Command/JobsCommand.php]()

### Common Command Features

The `AbstractCommand` class provides shared functionality for all Aimeos commands:

1. **Configuration Management**: The `addConfig()` method allows commands to apply configuration options passed via the command line.
2. **Multi-site Execution**: The `exec()` method provides a way to execute functions across multiple sites.

```php
// Example usage of an Aimeos command
php artisan aimeos:setup --option="setup/default/demo:1"
```

Sources: [src/Command/AbstractCommand.php:24-35]()

## Available Commands

### Setup Command

The Setup command initializes or updates the Aimeos database tables for a specific site.

#### Signature
```
aimeos:setup
    {site? : Site for updating database entries}
    {tplsite=default : Site used as template for creating the new one}
    {--q : Quiet}
    {--v=v : Verbosity level}
    {--option=* : Setup configuration, name and value are separated by colon like "setup/default/demo:1"}
```

#### Purpose
This command creates or updates database tables required by Aimeos. It can be used during initial installation and when updating to a new version.

```mermaid
flowchart TD
    A["Begin Setup Command"] --> B["Disable MShop/MAdmin Cache"]
    B --> C["Get Site Code"]
    C --> D["Get Bootstrap and Context"]
    D --> E["Run Setup with Context"]
    E --> F{"Has Demo Option?"}
    F -->|"Yes"| G["Create Demo Data"]
    F -->|"No"| H["End Setup"]
    G --> H
```

Sources: [src/Command/SetupCommand.php:46-66](), [tests/Command/SetupCommandTest.php:5-9]()

#### Example Usage
```bash
# Initialize database for default site
php artisan aimeos:setup

# Initialize database for specific site
php artisan aimeos:setup myshop

# Initialize database without demo data
php artisan aimeos:setup --option=setup/default/demo:0

# Update database with detailed output
php artisan aimeos:setup --v=vv
```

### Jobs Command

The Jobs command executes Aimeos background job controllers.

#### Signature
```
aimeos:jobs
    {jobs : One or more job controller names like "admin/job customer/email/watch"}
    {site? : Site codes to execute the jobs for like "default unittest" (none for all)}
    {--option= : Setup configuration, name and value are separated by colon like "setup/default/demo:1"}
```

#### Purpose
This command runs scheduled or maintenance tasks defined as job controllers. Jobs can be run for specific sites or all sites.

```mermaid
flowchart TD
    A["Begin Jobs Command"] --> B["Parse Job Names"]
    B --> C["Create Context Object"]
    C --> D["Get View & I18n Objects"]
    D --> E["Loop Through Sites"]
    E --> F["For Each Site"]
    F --> G["Setup Site Context"]
    G --> H["Process Jobs in Parallel"]
    H --> I["Wait for Completion"]
    I --> J["End Jobs Command"]
```

Sources: [src/Command/JobsCommand.php:43-67](), [tests/Command/JobsCommandTest.php:5-8]()

#### Common Job Controllers
| Controller Path | Purpose |
|-----------------|---------|
| `admin/job` | Administrative maintenance tasks |
| `customer/email/watch` | Sends notifications for product watches |
| `catalog/import/csv` | Imports catalog data from CSV files |
| `order/email/delivery` | Sends delivery status emails |
| `order/email/payment` | Sends payment status emails |
| `product/export` | Exports product data |
| `supplier/import/csv` | Imports supplier data from CSV files |

#### Example Usage
```bash
# Run email watch job for the default site
php artisan aimeos:jobs "customer/email/watch"

# Run multiple jobs for multiple sites
php artisan aimeos:jobs "admin/job order/email/payment" "default myshop"

# Run job with specific configuration
php artisan aimeos:jobs "catalog/index" --option="controller/jobs/catalog/index/domains:product,price,text"
```

### Account Command

The Account command manages user accounts in the Aimeos system.

#### Signature
```
aimeos:account
    {email : E-Mail address of the user}
    {site=default : Site code to create the user in}
    {--password= : Password for the account}
    {--super : If account should have super user privileges}
    {--admin : If account should have admin privileges}
    {--editor : If account should have editor privileges}
    {--api : If account should have API privileges}
```

#### Purpose
This command creates or updates user accounts in the Aimeos system with various privilege levels.

```mermaid
flowchart TD
    A["Begin Account Command"] --> B["Get Site & Email"]
    B --> C["Create Context"]
    C --> D{"Account Exists?"}
    D -->|"No"| E["Create New Account"]
    D -->|"Yes"| F["Update Existing Account"]
    E --> G{"Set Privileges"}
    F --> G
    G -->|"--super"| H["Grant Super User Rights"]
    G -->|"--admin"| I["Grant Admin Rights"]
    G -->|"--editor"| J["Grant Editor Rights"]
    G -->|"--api"| K["Grant API Rights"]
    H --> L["Save Account"]
    I --> L
    J --> L
    K --> L
    L --> M["End Account Command"]
```

#### Example Usage
```bash
# Create a regular user
php artisan aimeos:account user@example.com --password=secret

# Create an admin user for specific site
php artisan aimeos:account admin@example.com myshop --password=secret --admin

# Create a super user with all privileges
php artisan aimeos:account super@example.com --password=secret --super
```

### Clear Command

The Clear command clears various caches used by Aimeos.

#### Signature
```
aimeos:clear
    {site? : Site codes to clear the caches for like "default unittest" (none for all)}
    {--a|all : Clear all caches}
    {--c|config : Clear configuration cache}
    {--t|template : Clear template cache}
```

#### Purpose
This command clears different types of caches to ensure that changes to configuration, templates, or other elements take effect.

```mermaid
flowchart TD
    A["Begin Clear Command"] --> B["Parse Options"]
    B --> C{"Which Cache to Clear?"}
    C -->|"--all"| D["Clear All Caches"]
    C -->|"--config"| E["Clear Config Cache"]
    C -->|"--template"| F["Clear Template Cache"]
    D --> G["For Each Site"]
    E --> G
    F --> G
    G --> H["Apply Site-Specific Clearing"]
    H --> I["End Clear Command"]
```

#### Example Usage
```bash
# Clear all caches for all sites
php artisan aimeos:clear --all

# Clear template cache for default site
php artisan aimeos:clear default --template

# Clear configuration cache for specific site
php artisan aimeos:clear myshop --config
```

## Command Execution Process

The following diagram illustrates the general process of how Aimeos commands execute across multiple sites:

```mermaid
sequenceDiagram
    participant User
    participant Artisan as "Laravel Artisan"
    participant Command as "Aimeos Command"
    participant AbstractCommand as "AbstractCommand.exec()"
    participant SiteManager as "Site Manager"
    participant Context as "Context Object"
    participant Core as "Aimeos Core"
    
    User->>Artisan: php artisan aimeos:command
    Artisan->>Command: handle()
    Command->>AbstractCommand: exec(context, function, sites)
    AbstractCommand->>SiteManager: search(filter)
    SiteManager-->>AbstractCommand: Site Items
    
    loop For Each Site
        AbstractCommand->>Context: Clone & Configure for Site
        AbstractCommand->>Core: Execute Command Function
        Core-->>AbstractCommand: Result
    end
    
    AbstractCommand-->>Command: Return
    Command-->>Artisan: Return Status
    Artisan-->>User: Display Output
```

Sources: [src/Command/AbstractCommand.php:44-91]()

## Integration with Laravel Task Scheduling

Aimeos commands can be integrated into Laravel's task scheduling system to run them automatically at specified intervals:

```php
// In app/Console/Kernel.php
protected function schedule(Schedule $schedule)
{
    // Run email watch job daily
    $schedule->command('aimeos:jobs "customer/email/watch"')
             ->daily();
    
    // Run order cleanup weekly
    $schedule->command('aimeos:jobs "order/cleanup"')
             ->weekly();
    
    // Run full index rebuild nightly
    $schedule->command('aimeos:jobs "index/rebuild"')
             ->dailyAt('01:00');
}
```

## Command Implementation Architecture

The following diagram shows how the commands integrate with the overall Aimeos architecture:

```mermaid
graph TD
    subgraph "Laravel Framework"
        Artisan["Artisan Command System"]
        Schedule["Task Scheduler"]
    end
    
    subgraph "Aimeos Commands"
        AbstractCommand["AbstractCommand Base Class"]
        SetupCmd["SetupCommand"]
        JobsCmd["JobsCommand"]
        AccountCmd["AccountCommand"]
        ClearCmd["ClearCommand"]
    end
    
    subgraph "Aimeos Core Services"
        Context["Context Service"]
        Bootstrap["Aimeos Bootstrap"]
        Setup["Setup Manager"]
        JobController["Job Controllers"]
        UserManager["User Manager"]
        CacheManager["Cache Manager"]
    end
    
    subgraph "External Systems"
        Database[(Database)]
        FileSystem[(File System)]
        CacheStorage[(Cache Storage)]
    end
    
    Artisan --> AbstractCommand
    Schedule --> Artisan
    
    AbstractCommand --> SetupCmd
    AbstractCommand --> JobsCmd
    AbstractCommand --> AccountCmd
    AbstractCommand --> ClearCmd
    
    SetupCmd --> Context
    SetupCmd --> Bootstrap
    SetupCmd --> Setup
    
    JobsCmd --> Context
    JobsCmd --> JobController
    
    AccountCmd --> Context
    AccountCmd --> UserManager
    
    ClearCmd --> Context
    ClearCmd --> CacheManager
    
    Context --> Database
    Context --> FileSystem
    Context --> CacheStorage
    
    Setup --> Database
    JobController --> Database
    UserManager --> Database
    CacheManager --> CacheStorage
```

Sources: [src/Command/AbstractCommand.php](), [src/Command/SetupCommand.php](), [src/Command/JobsCommand.php]()

## Best Practices for Command Usage

1. **Always specify site codes** when working with multi-site installations to avoid unintended operations on all sites.
2. **Run setup commands during maintenance windows** as they may temporarily affect database performance.
3. **Schedule resource-intensive jobs** during off-peak hours to minimize impact on performance.
4. **Use appropriate verbosity levels** to diagnose issues (e.g., `--v=vv` for detailed output).
5. **Test commands on staging environments** before running them on production.
6. **Add commands to version-controlled deployment scripts** to ensure consistency across environments.

## Troubleshooting

| Issue | Possible Solution |
|-------|-------------------|
| Command times out | Increase PHP CLI timeout settings or run resource-intensive parts separately |
| Database errors | Verify database credentials and permissions in your Laravel `.env` file |
| Memory exhaustion | Increase PHP memory limit for CLI (`memory_limit` in php.ini) |
| Job failures | Check logs for specific error messages; run with increased verbosity |
| Site not found | Verify site code exists in database; check for typos |

---

# Page: Setup Command

# Setup Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Command/AbstractCommand.php](src/Command/AbstractCommand.php)
- [src/Command/JobsCommand.php](src/Command/JobsCommand.php)
- [src/Command/SetupCommand.php](src/Command/SetupCommand.php)
- [tests/Command/JobsCommandTest.php](tests/Command/JobsCommandTest.php)
- [tests/Command/SetupCommandTest.php](tests/Command/SetupCommandTest.php)

</details>



The `aimeos:setup` command is a crucial tool for initializing and updating the Aimeos database tables in a Laravel application. This command establishes the necessary database schema and can optionally populate it with demo data, making it an essential part of the installation and maintenance workflow.

For information about scheduled background tasks, see [Jobs Command](#9.2).

## Purpose

The Setup Command serves two main purposes:

1. **Initial Installation**: Creates all required database tables when setting up Aimeos for the first time
2. **Schema Updates**: Updates existing database tables when upgrading to a new Aimeos version

Sources: [src/Command/SetupCommand.php:16-18]()

## Command Signature

```
php artisan aimeos:setup
    {site? : Site for updating database entries}
    {tplsite=default : Site used as template for creating the new one}
    {--q : Quiet}
    {--v=v : Verbosity level}
    {--option=* : Setup configuration, name and value are separated by colon like "setup/default/demo:1"}
```

Sources: [src/Command/SetupCommand.php:25-31]()

## Command Flow

The following diagram illustrates how the Setup Command works and interacts with other components:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "SetupCommand" as SetupCommand
    participant "AbstractCommand" as AbstractCommand
    participant "Context" as Context
    participant "Bootstrap" as Bootstrap
    participant "Setup" as Setup
    participant "Database" as Database

    User->>SetupCommand: php artisan aimeos:setup
    SetupCommand->>SetupCommand: Disable caching
    SetupCommand->>SetupCommand: Get site/template arguments
    SetupCommand->>Bootstrap: get bootstrap object
    SetupCommand->>Context: get context object
    SetupCommand->>AbstractCommand: addConfig(context)
    AbstractCommand-->>SetupCommand: configured context
    SetupCommand->>Setup: use(bootstrap)
    SetupCommand->>Setup: verbose(verbosity level)
    SetupCommand->>Setup: context(context)
    SetupCommand->>Setup: up(site, template)
    Setup->>Database: Initialize/update schemas
    Setup-->>SetupCommand: Complete
    SetupCommand-->>User: Success message
```

Sources: [src/Command/SetupCommand.php:46-66](), [src/Command/AbstractCommand.php:24-35]()

## Command Structure

The Setup Command extends the AbstractCommand class, which provides common functionality for all Aimeos commands:

```mermaid
classDiagram
    class Command {
        <<Laravel>>
        +handle()
        +argument()
        +option()
    }
    
    class AbstractCommand {
        +addConfig(context)
        +exec(context, function, sites)
    }
    
    class SetupCommand {
        -signature
        -description
        +handle()
    }
    
    Command <|-- AbstractCommand
    AbstractCommand <|-- SetupCommand
```

Sources: [src/Command/SetupCommand.php:18](), [src/Command/AbstractCommand.php:17]()

## Arguments and Options

### Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `site` | Site code for updating database entries | Value from config `shop.mshop.locale.site` or 'default' |
| `tplsite` | Site code used as template for creating the new one | 'default' |

### Options

| Option | Description | Example |
|--------|-------------|---------|
| `--q` | Quiet mode, suppresses output | `--q` |
| `--v` | Verbosity level | `--v=vv` for more verbose output |
| `--option` | Setup configuration options | `--option=setup/default/demo:1` |

Sources: [src/Command/SetupCommand.php:25-31]()

## Common Configuration Options

The `--option` parameter allows passing configuration values that control the setup process. Some commonly used options include:

| Option | Description | Values |
|--------|-------------|--------|
| `setup/default/demo` | Install demo data | `0` (disabled), `1` (enabled) |
| `setup/site/<site>/demo` | Install demo data for specific site | `0` (disabled), `1` (enabled) |

Sources: [tests/Command/SetupCommandTest.php:7]()

## Implementation Details

The Setup Command works by:

1. Disabling caching for database and admin operations with `\Aimeos\MShop::cache(false)` and `\Aimeos\MAdmin::cache(false)`
2. Retrieving the site code from arguments or configuration
3. Creating an Aimeos bootstrap object
4. Getting a context object configured for command line operations
5. Adding any custom configuration options passed via `--option`
6. Calling the Aimeos Setup system with the context and site information

The command uses method chaining to configure and execute the setup process:

```
\Aimeos\Setup::use($bootstrap)
    ->verbose($verbosity)
    ->context($context)
    ->up($site, $template);
```

Sources: [src/Command/SetupCommand.php:62-65]()

## Usage Examples

### Basic Usage

To initialize or update the database tables for the default site:

```bash
php artisan aimeos:setup
```

### Specific Site

To initialize or update a specific site:

```bash
php artisan aimeos:setup myshop
```

### Without Demo Data

To set up without installing demo data:

```bash
php artisan aimeos:setup --option=setup/default/demo:0
```

### Multiple Configuration Options

You can pass multiple configuration options:

```bash
php artisan aimeos:setup --option=setup/default/demo:1 --option=setup/default/theme:myshoptheme
```

Sources: [tests/Command/SetupCommandTest.php:7-8]()

## Integration with Laravel

The Setup Command integrates with Laravel's Artisan command system and uses the service container to retrieve required dependencies:

```mermaid
flowchart TD
    subgraph "Laravel Application"
        A["Artisan CLI"]
        B["Service Container"]
    end
    
    subgraph "Aimeos Laravel"
        C["SetupCommand"]
        D["Bootstrap Service"]
        E["Context Service"]
    end
    
    subgraph "Aimeos Core"
        F["Setup System"]
        G["Database Schema"]
    end
    
    A -->|"aimeos:setup"| C
    C -->|"make('aimeos')"| B
    B -->|"get()"| D
    C -->|"make('aimeos.context')"| B
    B -->|"get()"| E
    C --> F
    F --> G
```

Sources: [src/Command/SetupCommand.php:57-58]()

## Best Practices

1. **Initial Setup**: Always run the setup command after installing Aimeos for the first time
2. **Updates**: Run the setup command after upgrading to a new version of Aimeos
3. **Multi-Site**: When managing multiple sites, specify the site code as an argument
4. **Development**: Use `--option=setup/default/demo:1` for development/testing to include demo data
5. **Production**: Use `--option=setup/default/demo:0` for production environments to omit demo data

## Related Commands

The Setup Command is part of a suite of commands for managing an Aimeos installation:

| Command | Purpose | Related Wiki |
|---------|---------|-------------|
| `aimeos:setup` | Initialize/update database tables | Current page |
| `aimeos:jobs` | Execute background tasks | [Jobs Command](#9.2) |
| `aimeos:account` | Manage user accounts | [Account Command](#9.3) |
| `aimeos:clear` | Clear caches | [Clear Command](#9.4) |

Sources: [src/Command/SetupCommand.php](), [src/Command/JobsCommand.php]()

---

# Page: Jobs Command

# Jobs Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Command/AbstractCommand.php](src/Command/AbstractCommand.php)
- [src/Command/JobsCommand.php](src/Command/JobsCommand.php)
- [src/Command/SetupCommand.php](src/Command/SetupCommand.php)
- [tests/Command/JobsCommandTest.php](tests/Command/JobsCommandTest.php)
- [tests/Command/SetupCommandTest.php](tests/Command/SetupCommandTest.php)

</details>



The Jobs Command in the Aimeos Laravel e-commerce framework provides a mechanism for executing background tasks through job controllers. This page explains how to use this command, its internal structure, and how it integrates with the rest of the Aimeos system. For other command line tools, see [Command Line Tools](#9).

## Purpose and Functionality

The `aimeos:jobs` command enables the execution of background tasks that handle various maintenance functions such as:
- Sending emails
- Processing orders
- Cleaning up expired data
- Rebuilding indexes
- Importing/exporting data

These jobs are typically executed through cron jobs or Laravel's task scheduler to automate routine maintenance tasks.

Sources: [src/Command/JobsCommand.php:15-36]()

## Command Signature

```
php artisan aimeos:jobs {jobs} {site?} {--option=}
```

### Arguments
- `jobs` (required): One or more job controller names (space-separated)
- `site` (optional): Site codes to execute the jobs for (space-separated, none for all sites)

### Options
- `--option`: Setup configuration, name and value separated by colon (e.g., `setup/default/demo:1`)

Sources: [src/Command/JobsCommand.php:20-28]()

## Command Class Structure

```mermaid
classDiagram
    class Command {
        <<Laravel>>
    }
    class AbstractCommand {
        #addConfig(ctx)
        #exec(context, fcn, sites)
    }
    class JobsCommand {
        #signature
        #description
        +handle()
        #context()
    }
    Command <|-- AbstractCommand
    AbstractCommand <|-- JobsCommand
```

The `JobsCommand` extends `AbstractCommand`, which provides shared functionality for all Aimeos commands, such as configuration handling and site execution.

Sources: [src/Command/JobsCommand.php:17](), [src/Command/AbstractCommand.php:17]()

## Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant JobsCommand as "JobsCommand"
    participant AbstractCommand as "AbstractCommand"
    participant Context as "Aimeos Context"
    participant JobController as "Job Controller"
    participant Process as "Process Manager"
    
    User->>JobsCommand: aimeos:jobs command
    JobsCommand->>JobsCommand: handle()
    JobsCommand->>JobsCommand: context()
    JobsCommand->>AbstractCommand: exec(context, closure, sites)
    AbstractCommand->>AbstractCommand: Loop through sites
    loop For each site
        AbstractCommand->>Context: Clone context with site locale
        AbstractCommand->>Process: start job function
        Process->>JobController: Create and run job controller
        JobController-->>Process: Job completed
    end
    Process-->>JobsCommand: All jobs completed
    JobsCommand-->>User: Command result
```

This diagram shows how the `JobsCommand` processes arguments and executes jobs for specified sites.

Sources: [src/Command/JobsCommand.php:43-67](), [src/Command/AbstractCommand.php:45-91]()

## Internal Implementation

When executed, the Jobs Command follows these steps:

1. Parses the job names from arguments
2. Creates a closure function that executes job controllers
3. Calls the `exec()` method from `AbstractCommand` to run this function for each site
4. For each site:
   - Creates a site-specific context with proper locale
   - Applies site-specific configuration
   - Creates appropriate view with template paths
   - Executes each job controller using the process manager

The `handle()` method contains the main logic, while `context()` prepares the execution environment.

Sources: [src/Command/JobsCommand.php:43-96]()

## Parallel Job Execution

```mermaid
graph TD
    subgraph "JobsCommand Execution"
        A["Parse job names"] --> B["Create execution context"]
        B --> C["Call exec() for sites"]
        C --> D["Process sites"]
    end
    
    subgraph "Per Site Processing"
        D --> E["Clone context for site"]
        E --> F["Create view with site templates"]
        F --> G["Apply site configuration"]
        G --> H["Start process for each job"]
    end
    
    subgraph "Job Controllers"
        H --> I["admin/job"]
        H --> J["customer/email/watch"]
        H --> K["catalog/index/optimize"]
        H --> L["order/cleanup"]
    end
```

Jobs are executed in parallel using the process manager from the context object. Each job runs in a separate process to improve performance and avoid memory issues.

Sources: [src/Command/JobsCommand.php:48-64]()

## Context Preparation

The `context()` method prepares the execution environment by:

1. Creating an Aimeos context object
2. Setting up template paths for job controllers
3. Creating a view for the context
4. Loading language IDs and internationalization objects
5. Setting up session and cache objects
6. Applying any configuration options

This ensures that job controllers have all the resources they need to execute properly.

Sources: [src/Command/JobsCommand.php:75-96]()

## Common Job Controllers

| Controller Name | Purpose |
|-----------------|---------|
| admin/job | Administrative tasks |
| customer/email/watch | Send emails for watched products |
| order/service/delivery | Process order deliveries |
| order/service/payment | Process payments |
| order/cleanup | Clean up old orders |
| catalog/index/rebuild | Rebuild product indexes |
| product/export | Export products to files |

Note that the exact set of available jobs depends on the installed Aimeos extensions.

## Usage Examples

### Running a Single Job for a Specific Site

```bash
php artisan aimeos:jobs customer/email/watch default
```

This executes the "customer/email/watch" job for the "default" site.

### Running Multiple Jobs for All Sites

```bash
php artisan aimeos:jobs "order/cleanup catalog/index/optimize"
```

This executes both "order/cleanup" and "catalog/index/optimize" jobs for all sites.

### Setting Configuration Options

```bash
php artisan aimeos:jobs catalog/index/rebuild default --option=madmin/cache/manager/name:None
```

This runs the index rebuild job with caching disabled.

## Integration with Laravel Scheduler

To run jobs regularly, you can add them to Laravel's task scheduler in `app/Console/Kernel.php`:

```php
protected function schedule(Schedule $schedule)
{
    // Daily at midnight
    $schedule->command('aimeos:jobs "order/cleanup catalog/index/optimize"')
             ->daily();
             
    // Every hour
    $schedule->command('aimeos:jobs customer/email/watch')
             ->hourly();
}
```

Sources: [tests/Command/JobsCommandTest.php:3-9]()

## Error Handling

The Jobs Command handles errors by:

1. Executing each job in a separate process
2. Continuing to the next job if one fails
3. Reporting errors through Laravel's logging system

If a job fails, it won't affect other jobs, ensuring that critical maintenance tasks can still be performed.

Sources: [src/Command/AbstractCommand.php:79-91]()

---

# Page: Account Command

# Account Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Base/Context.php](src/Base/Context.php)
- [src/Base/Support.php](src/Base/Support.php)
- [src/Base/View.php](src/Base/View.php)
- [src/Command/AccountCommand.php](src/Command/AccountCommand.php)
- [tests/Command/AccountCommandTest.php](tests/Command/AccountCommandTest.php)

</details>



The Account Command in Aimeos Laravel is a command-line tool that enables administrators to create and manage user accounts within the Aimeos e-commerce system. This tool is particularly useful for creating administrative accounts with various privilege levels, resetting passwords, and managing account access.

For information about scheduled background tasks, see [Jobs Command](#9.2). For general system setup, see [Setup Command](#9.1).

## Overview

The Account Command allows you to:
- Create new user accounts
- Update existing user accounts
- Reset passwords
- Assign administrator privileges
- Assign editor privileges
- Define multi-site access permissions

This command operates directly on the Aimeos user database, providing a straightforward way to manage accounts without going through the web interface.

Sources: [src/Command/AccountCommand.php:15-40]()

## Command Syntax

The Account Command follows the Laravel Artisan command pattern and is called using:

```bash
php artisan aimeos:account [email] [site] [options]
```

### Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `email` | E-Mail address of the user | Will prompt if not provided |
| `site` | Site to create the account for | Value from config `shop.mshop.locale.site` (usually 'default') |

### Options

| Option | Description |
|--------|-------------|
| `--password=` | Secret password for the account (will prompt if not provided) |
| `--super` | If account should have super user privileges for all sites |
| `--admin` | If account should have site administrator privileges |
| `--editor` | If account should have limited editor privileges |

If you don't provide the email or password, the command will interactively prompt you to enter them.

Sources: [src/Command/AccountCommand.php:25-39]()

## Command Flow

The following diagram illustrates the execution flow of the Account Command:

```mermaid
flowchart TD
    A["Command Execution"] --> B["Process Arguments"]
    B --> C["Initialize Context"]
    C --> D["Setup Locale"]
    D --> E["Find/Create Customer"]
    E --> F["Set Account Details"]
    F --> G["Add Group Memberships"]
    G --> H["Update Auth User"]
    
    subgraph "Account Creation Process"
        E
        F
        G
    end
    
    subgraph "Permission Configuration"
        H --> I["Super User?"]
        H --> J["Admin User?"]
        H --> K["Editor User?"]
    end
```

Sources: [src/Command/AccountCommand.php:47-85]()

## Implementation Details

The command handles account creation and management through the following process:

### 1. Context Initialization

The command first initializes the Aimeos context, which provides access to the core Aimeos functionality:

```mermaid
sequenceDiagram
    participant Command as "AccountCommand"
    participant Context as "Context Service"
    participant Locale as "Locale Manager"
    participant Customer as "Customer Manager"
    participant Group as "Group Manager"
    
    Command->>Context: getLaravel()->make('aimeos.context')->get()
    Context->>Command: returns context
    Command->>Context: setEditor('aimeos:account')
    Command->>Locale: bootstrap(site)
    Locale->>Command: returns localeItem
    Command->>Context: setLocale(localeItem)
    Command->>Customer: MShop::create(context, 'customer')
```

The context is configured with the command name as the editor and bootstrapped with the appropriate locale for the specified site.

Sources: [src/Command/AccountCommand.php:59-64](), [src/Base/Context.php:71-108]()

### 2. Customer Management

Once the context is initialized, the command attempts to find the user by email or creates a new user if one doesn't exist:

```mermaid
flowchart TD
    A["Find customer by email"] -->|"Customer exists"| B["Update existing customer"]
    A -->|"Customer not found"| C["Create new customer"]
    B --> D["Set password"]
    C --> D
    D --> E["Set email & status"]
    E --> F["Save customer"]
```

The customer item is configured with the provided email as both the code and label, and the account is activated (status = 1).

Sources: [src/Command/AccountCommand.php:66-76]()

### 3. Group Assignment

Based on the provided options, the command assigns the user to appropriate groups:

```mermaid
flowchart TD
    A["Check options"] --> B{"--admin option?"}
    B -->|"Yes"| C["Add to admin group"]
    B -->|"No"| D{"--editor option?"}
    C --> D
    D -->|"Yes"| E["Add to editor group"]
    D -->|"No"| F["Save user without special groups"]
    E --> F

    subgraph "Group Assignment Process"
        G["Find group by code"] -->|"Group exists"| H["Use existing group"]
        G -->|"Group not found"| I["Create new group"]
        H --> J["Add user to group"]
        I --> J
    end
```

The groups determine what permissions the user has within the Aimeos system. If the specified groups don't exist, they will be created automatically.

Sources: [src/Command/AccountCommand.php:87-154]()

### 4. Authentication Update

Finally, the command updates the Laravel authentication record for the user:

```mermaid
sequenceDiagram
    participant Command as "AccountCommand"
    participant Auth as "Laravel Auth User"
    
    Command->>Auth: findOrFail(item->getId())
    Command->>Auth: forceFill(['siteid', 'superuser', 'email_verified_at'])
    Command->>Auth: save()
```

If the `--super` option is specified, the siteid is set to an empty string (granting access to all sites) and the superuser flag is set to 1.

Sources: [src/Command/AccountCommand.php:79-84]()

## User Permissions and Groups

The Account Command manages three primary permission levels:

| Permission Level | Option | Description |
|------------------|--------|-------------|
| Super User | `--super` | Full access to all sites and functionality |
| Administrator | `--admin` | Site-specific administrative access |
| Editor | `--editor` | Limited editing capabilities for the specific site |

The permission system is implemented through Aimeos groups, which are created and assigned as needed.

```mermaid
classDiagram
    class User {
        id
        email
        password
        siteid
        superuser
    }
    
    class Group {
        id
        code
        label
    }
    
    class UserGroup {
        userid
        groupid
    }
    
    class Site {
        id
        code
        label
    }
    
    User "1" -- "many" UserGroup : has
    Group "1" -- "many" UserGroup : contains
    User "many" -- "1" Site : belongs to
    
    note for User "superuser=1 grants access to all sites"
    note for UserGroup "Stored as customer_lists in database"
```

Sources: [src/Command/AccountCommand.php:95-126]()

## Usage Examples

### Creating a Basic User

```bash
php artisan aimeos:account user@example.com mysite --password=secret
```

This creates a regular user for the "mysite" site with the email "user@example.com" and password "secret".

### Creating an Administrator

```bash
php artisan aimeos:account admin@example.com mysite --password=admin123 --admin
```

This creates an administrator account for the "mysite" site.

### Creating a Super User

```bash
php artisan aimeos:account super@example.com --password=super123 --super
```

This creates a super user with access to all sites.

### Creating an Editor

```bash
php artisan aimeos:account editor@example.com mysite --password=edit123 --editor
```

This creates an editor account with limited privileges for the "mysite" site.

Sources: [tests/Command/AccountCommandTest.php:5-23]()

## Integration with Aimeos Context

The Account Command relies on the Aimeos Context system to access necessary resources like the database, locale, and configuration. The following diagram shows how the command integrates with the Aimeos Context:

```mermaid
flowchart TD
    A["AccountCommand"] --> B["Context Service"]
    B --> C["Config"]
    B --> D["Locale Manager"]
    B --> E["Customer Manager"]
    B --> F["Group Manager"]
    
    C --> G["Database Manager"]
    D --> H["Site Manager"]
    
    subgraph "Context System"
        C
        D
        G
        H
    end
    
    subgraph "Entity Managers"
        E
        F
    end
```

The command accesses these components through the Context service, which acts as the central hub for accessing Aimeos resources.

Sources: [src/Base/Context.php:19-108]()

## Security Considerations

When using the Account Command:

1. Passwords provided via command-line options may be visible in command history. For production systems, it's recommended to omit the `--password` option and enter it when prompted.

2. The super user permission should be granted sparingly as it provides full access to all sites and functionality.

3. Account creation is not automatically logged, so maintain your own records of account creation for auditing purposes.

4. User emails are verified automatically (email_verified_at is set), bypassing the normal verification process.

Sources: [src/Command/AccountCommand.php:79-84]()

---

# Page: Clear Command

# Clear Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Command/ClearCommandTest.php](tests/Command/ClearCommandTest.php)

</details>



This document describes the `aimeos:clear` Artisan command in the Aimeos Laravel e-commerce framework. This command is used to clear various caches and temporary data to ensure the system operates with the most current information.

## Purpose

The `aimeos:clear` command is designed to clear various caches that Aimeos uses to improve performance. Over time, cached data can become stale, especially when making changes to products, categories, or configurations. Running this command ensures that all parts of the system operate with fresh data.

For information about other maintenance commands, see [Setup Command](#9.1), [Jobs Command](#9.2), and [Account Command](#9.3).

## Command Usage

The clear command is invoked through Laravel's Artisan CLI:

```bash
php artisan aimeos:clear
```

Sources: [tests/Command/ClearCommandTest.php:7]()

## What Gets Cleared

When executed, the `aimeos:clear` command clears several types of caches within the Aimeos framework:

1. **Configuration Cache** - Cached configuration settings
2. **Template Cache** - Compiled templates for both frontend and admin interfaces
3. **Media Cache** - Cached media files like resized product images
4. **Context Cache** - Cached context objects which provide access to resources
5. **i18n/Locale Cache** - Cached translation and locale information

## System Integration

The following diagram illustrates how the Clear Command interacts with the various cache systems in the Aimeos framework:

```mermaid
flowchart TD
    A["php artisan aimeos:clear"] --> B["ClearCommand"]
    
    B --> C["Cache Management"]
    
    C --> D["ConfigCache"]
    C --> E["TemplateCache"]
    C --> F["MediaCache"]
    C --> G["ContextCache"]
    C --> H["i18nCache"]
    
    subgraph "Storage Systems"
        I["File System"]
        J["Memory Cache"]
        K["Database Cache"]
    end
    
    D --> I
    E --> I
    F --> I
    G --> J
    H --> K
```

The clear command accesses different cache stores through the Context system, which is central to the Aimeos architecture.

Sources: [tests/Command/ClearCommandTest.php]()

## Command Implementation

The following diagram shows how the Clear Command is implemented within the command line tools of Aimeos Laravel:

```mermaid
classDiagram
    class ArtisanCommand {
        +handle()
    }
    
    class ClearCommand {
        +handle()
        -clearCaches()
        -clearConfig()
        -clearTemplates()
        -clearMedia()
    }
    
    class ContextManager {
        +get()
        -getCache()
    }
    
    ArtisanCommand <|-- ClearCommand : extends
    ClearCommand --> ContextManager : uses
```

When the clear command is executed through Artisan, it uses the Context system to access and clear various caches.

Sources: [tests/Command/ClearCommandTest.php]()

## When to Use

You should run the `aimeos:clear` command in the following situations:

1. After updating the Aimeos package
2. After making configuration changes 
3. After modifying templates or themes
4. When experiencing unexpected behavior that might be caused by stale cache data
5. As part of a deployment process for new code or configuration changes
6. After bulk updates to products, categories, or other shop data

## Verification

The command returns an exit code of 0 when successful, which you can use to verify that the caches were cleared properly in automated scripts:

```bash
php artisan aimeos:clear
echo $? # Should output 0 if successful
```

This is verified by the test at [tests/Command/ClearCommandTest.php:7]().

## Related Commands

Aimeos Laravel provides several maintenance commands that complement the clear command:

| Command | Purpose | Related Wiki |
|---------|---------|-------------|
| `aimeos:setup` | Initialize or update the database schema | [Setup Command](#9.1) |
| `aimeos:jobs` | Run scheduled background tasks | [Jobs Command](#9.2) |
| `aimeos:account` | Manage user accounts | [Account Command](#9.3) |

These commands are part of the comprehensive maintenance toolkit for Aimeos shops.

## Technical Implementation

The following diagram illustrates the execution flow of the clear command:

```mermaid
sequenceDiagram
    participant User
    participant Artisan as "Artisan CLI"
    participant Command as "Clear Command"
    participant Context as "Context Service"
    participant Cache as "Cache Services"
    participant Storage as "Storage Systems"
    
    User->>Artisan: php artisan aimeos:clear
    Artisan->>Command: dispatch command
    Command->>Context: get context object
    Context->>Command: return context
    Command->>Cache: clear configuration cache
    Command->>Cache: clear template cache
    Command->>Cache: clear media cache
    Command->>Cache: clear context cache
    Command->>Cache: clear i18n cache
    Cache->>Storage: delete cached files/data
    Storage-->>Cache: confirm deletion
    Cache-->>Command: report success
    Command-->>Artisan: return exit code 0
    Artisan-->>User: display success message
```

This sequence shows how the command interacts with various system components to clear all cached data.

Sources: [tests/Command/ClearCommandTest.php]()

## Best Practices

1. **Run in Maintenance Mode**: For production systems, consider running the clear command while the site is in maintenance mode to prevent inconsistent user experiences.

2. **Automation**: Include the clear command in your deployment scripts to ensure caches are refreshed after updates.

3. **Scheduled Clearing**: For high-traffic sites, consider setting up a scheduled task to clear caches during low-traffic periods.

4. **Selective Clearing**: If you experience performance issues after clearing all caches, consider implementing a more targeted approach by clearing only specific caches related to your changes.

By following these practices, you can maintain an optimal balance between performance and data freshness in your Aimeos shop.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [phpunit.xml.dist](phpunit.xml.dist)
- [tests/Command/JobsCommandTest.php](tests/Command/JobsCommandTest.php)
- [tests/Command/SetupCommandTest.php](tests/Command/SetupCommandTest.php)

</details>



This document provides guidance on testing the Aimeos Laravel e-commerce framework, including setting up test environments, writing unit tests, and running test suites. For information about setting up the application itself, see [Installation and Setup](#2).

## Overview of Testing in Aimeos Laravel

Aimeos Laravel uses PHPUnit as its primary testing framework. The test suite is organized into several distinct categories, allowing for focused testing of specific components of the system.

```mermaid
flowchart TD
    A["Testing in Aimeos Laravel"]
    A --> B["Unit Tests"]
    A --> C["Command Tests"]
    A --> D["Controller Tests"]
    A --> E["Helper Tests"]
    
    B --> F["Base Tests"]
    C --> G["Setup Command"]
    C --> H["Clear Command"]
    C --> I["Jobs Command"]
    C --> J["Account Command"]
    D --> K["Frontend Controller Tests"]
    D --> L["Admin Controller Tests"]
    D --> M["API Controller Tests"]
```

Sources: [phpunit.xml.dist:18-34]()

## Test Environment Setup

### PHPUnit Configuration

Aimeos Laravel includes a default PHPUnit configuration file that defines the testing environment, test suites, and code coverage settings.

```mermaid
graph LR
    A["phpunit.xml.dist"] --> B["Environment Settings"]
    A --> C["Test Suites Definition"]
    A --> D["Coverage Configuration"]
    
    B --> B1["APP_ENV=testing"]
    B --> B2["CACHE_DRIVER=array"]
    B --> B3["SESSION_DRIVER=array"]
    
    C --> C1["command"]
    C --> C2["base"]
    C --> C3["controller"]
    C --> C4["helpers"]
    
    D --> D1["Clover Report"]
```

To set up your testing environment:

1. Copy the default configuration file:
   ```bash
   cp phpunit.xml.dist phpunit.xml
   ```

2. Modify the configuration as needed for your specific testing requirements.

3. Ensure your `.env.testing` file (if used) contains appropriate test database credentials.

Sources: [phpunit.xml.dist:1-35](), [.gitignore:3-4]()

### Testing-Specific Files

The following files are important for testing in Aimeos Laravel:

| File | Purpose |
|------|---------|
| `phpunit.xml.dist` | Default PHPUnit configuration template |
| `phpunit.xml` | Your customized PHPUnit configuration (git-ignored) |
| `.phpunit.result.cache` | Cache of test results (git-ignored) |
| `.phpunit.cache` | PHPUnit cache directory (git-ignored) |
| `tests/` directory | Contains all test files |
| `coverage.xml` | Code coverage report output |

Sources: [.gitignore:1-7](), [.gitattributes:1-6](), [phpunit.xml.dist:9-12]()

## Test Organization

Aimeos organizes tests into several test suites, each focusing on a different aspect of the framework.

### Test Suites

The test suites defined in the PHPUnit configuration include:

1. **command** - Tests for Artisan commands provided by Aimeos
2. **base** - Tests for base functionality and core components
3. **controller** - Tests for frontend, admin, and API controllers
4. **helpers** - Tests for global helper functions

This organization ensures that related tests are grouped together and can be run separately if needed.

```mermaid
graph TD
    subgraph "Test Suite Structure"
        A["tests/"]
        A --> B["Command/"]
        A --> C["Base/"]
        A --> D["Controller/"]
        A --> E["HelpersTest.php"]
        
        B --> B1["SetupCommandTest.php"]
        B --> B2["ClearCommandTest.php"]
        B --> B3["JobsCommandTest.php"]
        B --> B4["AccountCommandTest.php"]
        
        D --> D1["Frontend/"]
        D --> D2["Admin/"]
        D --> D3["Api/"]
    end
```

Sources: [phpunit.xml.dist:18-34](), [tests/Command/SetupCommandTest.php:1-11](), [tests/Command/JobsCommandTest.php:1-10]()

## Writing Tests

### Base Test Class

Most test classes in Aimeos Laravel extend an abstract base test class named `AimeosTestAbstract`, which provides common functionality needed across tests.

```mermaid
classDiagram
    class AimeosTestAbstract {
        +artisan(command, parameters)
    }
    
    class SetupCommandTest {
        +testSetupCommand()
    }
    
    class JobsCommandTest {
        +testJobsCommand()
    }
    
    AimeosTestAbstract <|-- SetupCommandTest
    AimeosTestAbstract <|-- JobsCommandTest
```

Sources: [tests/Command/SetupCommandTest.php:3-10](), [tests/Command/JobsCommandTest.php:3-9]()

### Command Tests

Command tests verify that Artisan commands function correctly. These tests use the `artisan()` method provided by the base test class to execute commands and check their return values.

Example of a command test:

```php
public function testSetupCommand()
{
    $args = array('site' => 'unittest', 'tplsite' => 'unittest', '--option' => 'setup/default/demo:0');
    $this->assertEquals(0, $this->artisan('aimeos:setup', $args));
}
```

Sources: [tests/Command/SetupCommandTest.php:5-9](), [tests/Command/JobsCommandTest.php:5-8]()

### Testing Controllers

Controller tests verify that controllers respond correctly to HTTP requests. Typical controller tests:

1. Create a request with specified parameters
2. Send the request to the controller
3. Assert that the response has the expected status code and content

Each controller test focuses on specific functionality like product listing, checkout process, or admin operations.

### Testing Custom Extensions

When testing custom extensions for Aimeos Laravel:

1. Set up a dedicated test environment with your extension installed
2. Create test classes that extend `AimeosTestAbstract`
3. Test each component of your extension separately
4. Use dependency injection to mock external services where appropriate

## Running Tests

To run all tests:

```bash
./vendor/bin/phpunit
```

To run a specific test suite:

```bash
./vendor/bin/phpunit --testsuite command
```

To run a specific test file:

```bash
./vendor/bin/phpunit tests/Command/SetupCommandTest.php
```

### CI/CD Integration

Aimeos Laravel is set up to work with continuous integration systems. The `.gitattributes` file marks test directories as export-ignore so they don't get included in production packages.

Sources: [.gitattributes:1-6]()

## Testing in a Multi-Site Environment

When testing in a multi-site environment, it's important to specify the site parameter in your tests:

```php
$this->artisan('aimeos:jobs', array('jobs' => 'customer/email/watch', 'site' => 'unittest'));
```

This ensures that tests run against the correct site context.

Sources: [tests/Command/JobsCommandTest.php:7](), [tests/Command/SetupCommandTest.php:7]()

## Test Environment Isolation

Aimeos tests use environment variables to ensure proper isolation:

```xml
<php>
  <env name="APP_ENV" value="testing"/>
  <env name="CACHE_DRIVER" value="array"/>
  <env name="SESSION_DRIVER" value="array"/>
</php>
```

This configuration ensures that:
- The application runs in testing mode
- Cache data is stored in memory rather than persisted
- Sessions are stored in memory rather than persisted

These settings help maintain test isolation and prevent test data from affecting other environments.

Sources: [phpunit.xml.dist:13-17]()

## Conclusion

Testing in Aimeos Laravel follows standard Laravel and PHPUnit practices while providing specific support for e-commerce functionality. By understanding the test organization and available tools, you can effectively test both the core framework and your custom extensions.

For more detailed information on unit testing specifically, see [Unit Testing](#10.1). For more information about setting up a dedicated test environment, see [Test Environment](#10.2).

---

# Page: Unit Testing

# Unit Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [phpunit.xml.dist](phpunit.xml.dist)
- [tests/Command/JobsCommandTest.php](tests/Command/JobsCommandTest.php)
- [tests/Command/SetupCommandTest.php](tests/Command/SetupCommandTest.php)

</details>



This document provides comprehensive guidance for unit testing in the Aimeos Laravel e-commerce framework. It explains how to set up, organize, write, and run unit tests for both the core system and custom extensions. For information about configuring a specialized test environment, see [Test Environment](#10.2).

## Test Configuration

Aimeos uses PHPUnit for testing, with a configuration defined in the project's root directory.

### PHPUnit Configuration File

The repository includes a `phpunit.xml.dist` file that serves as a template for PHPUnit configuration:

```
[phpunit.xml.dist:1-35]()
```

This configuration file defines:

- Test source directories (the `src` directory)
- Code coverage reporting configuration
- Environment variables for testing
- Test suites organization

Sources: `phpunit.xml.dist`

## Test Organization

Aimeos organizes tests into logical suites based on component types. The test structure mirrors the actual system architecture.

```mermaid
graph TD
    subgraph "Test Structure"
        TestRoot["tests/"]
        Command["Command/"]
        Base["Base/"]
        Controller["Controller/"]
        Helpers["HelpersTest.php"]

        TestRoot --> Command
        TestRoot --> Base
        TestRoot --> Controller
        TestRoot --> Helpers

        Command --> SetupCommandTest["SetupCommandTest.php"]
        Command --> ClearCommandTest["ClearCommandTest.php"]
        Command --> JobsCommandTest["JobsCommandTest.php"]
        Command --> AccountCommandTest["AccountCommandTest.php"]
    end
```

*Diagram: Aimeos Laravel Test Directory Structure*

The PHPUnit configuration defines four main test suites:

| Test Suite | Purpose | Location |
|------------|---------|----------|
| command | Tests CLI commands | `tests/Command/` |
| base | Tests base functionality | `tests/Base/` |
| controller | Tests HTTP controllers | `tests/Controller/` |
| helpers | Tests helper functions | `tests/HelpersTest.php` |

Sources: `phpunit.xml.dist`

## Test Base Class

Tests in Aimeos extend an abstract base class called `AimeosTestAbstract`, which provides common functionality for test cases.

```mermaid
classDiagram
    class AimeosTestAbstract {
        +setUp()
        +tearDown()
        +artisan(command, parameters): int
    }
    
    class SetupCommandTest {
        +testSetupCommand()
    }
    
    class JobsCommandTest {
        +testJobsCommand()
    }
    
    AimeosTestAbstract <|-- SetupCommandTest
    AimeosTestAbstract <|-- JobsCommandTest
```

*Diagram: Test Class Inheritance Hierarchy*

The `AimeosTestAbstract` class likely handles:
- Environment setup before each test
- Clean up after tests
- Common test utilities including the `artisan()` method to run Laravel Artisan commands

Sources: `tests/Command/SetupCommandTest.php`, `tests/Command/JobsCommandTest.php`

## Writing Command Tests

Examining the command test examples shows a clear pattern for testing Artisan commands:

### Testing the Setup Command

```
[tests/Command/SetupCommandTest.php:1-10]()
```

This test verifies that the `aimeos:setup` command executes successfully with specific parameters:
- 'site' => 'unittest' - Tests against the unittest site
- 'tplsite' => 'unittest' - Uses unittest templates
- '--option' => 'setup/default/demo:0' - Disables demo data

The test expects the command to return a success exit code (0).

Sources: `tests/Command/SetupCommandTest.php`

### Testing the Jobs Command

```
[tests/Command/JobsCommandTest.php:1-9]()
```

This test checks that the `aimeos:jobs` command successfully executes the "customer/email/watch" job for the "unittest" site.

Sources: `tests/Command/JobsCommandTest.php`

## Test Execution Flow

```mermaid
sequenceDiagram
    participant Developer
    participant PHPUnit as "PHPUnit Runner"
    participant TestClass as "Command Test Class"
    participant AimeosTestAbstract
    participant Artisan as "Laravel Artisan"
    participant AimeosCommand as "Aimeos Command"
    
    Developer->>PHPUnit: Run tests
    PHPUnit->>TestClass: Instantiate
    PHPUnit->>AimeosTestAbstract: Call setUp()
    AimeosTestAbstract->>AimeosTestAbstract: Initialize test environment
    
    PHPUnit->>TestClass: Call test method
    TestClass->>AimeosTestAbstract: Call artisan()
    AimeosTestAbstract->>Artisan: Execute command
    Artisan->>AimeosCommand: Handle command
    AimeosCommand-->>Artisan: Return result
    Artisan-->>AimeosTestAbstract: Return exit code
    AimeosTestAbstract-->>TestClass: Return exit code
    TestClass->>TestClass: Assert expected result
    
    PHPUnit->>AimeosTestAbstract: Call tearDown()
    AimeosTestAbstract->>AimeosTestAbstract: Clean up
    PHPUnit-->>Developer: Report test results
```

*Diagram: Test Execution Flow for Command Tests*

Sources: `tests/Command/SetupCommandTest.php`, `tests/Command/JobsCommandTest.php`

## Running Tests

To run tests, you need to have PHPUnit installed, typically via Composer.

### Running All Tests

```bash
php vendor/bin/phpunit
```

### Running Specific Test Suites

```bash
# Test all commands
php vendor/bin/phpunit --testsuite command

# Test base functionality
php vendor/bin/phpunit --testsuite base

# Test controllers
php vendor/bin/phpunit --testsuite controller

# Test helpers
php vendor/bin/phpunit --testsuite helpers
```

Sources: `phpunit.xml.dist`

### Environment Configuration

The PHPUnit configuration sets the following environment variables for testing:

```
[phpunit.xml.dist:13-17]()
```

These settings ensure tests run in a clean, isolated environment:
- `APP_ENV` is set to "testing"
- Array drivers are used for cache and session to prevent test side effects

Sources: `phpunit.xml.dist`

## Best Practices for Testing Custom Extensions

When developing custom extensions for Aimeos Laravel, follow these testing best practices:

1. **Extend the base test class**: Use `AimeosTestAbstract` as the parent class for your tests
2. **Organize tests logically**: Follow the same structure as Aimeos core tests
3. **Test in isolation**: Avoid dependencies between tests
4. **Use the unittest site**: Configure tests to use the "unittest" site for consistent environments
5. **Disable demo data**: Use `--option` flags to disable demo data when appropriate
6. **Clean up after tests**: Ensure tests don't leave persistent changes in the system

## References to Core Test Files

The core test files provide examples of how to write tests for different components:

| Component | Test File Examples |
|-----------|-------------------|
| Commands | `tests/Command/SetupCommandTest.php`, `tests/Command/JobsCommandTest.php` |
| Base Components | Files in `tests/Base/` directory |
| Controllers | Files in `tests/Controller/` directory |
| Helpers | `tests/HelpersTest.php` |

Sources: `phpunit.xml.dist`

## Ignored Testing Files

The following testing-related files are excluded from version control:

```
[.gitignore:1-8]()
```

Key excluded files include:
- `composer.lock`
- `.phpunit.result.cache`
- `.phpunit.cache`
- `phpunit.xml` (your local version of `phpunit.xml.dist`)

Sources: `.gitignore`

These exclusions ensure that test results and environment-specific configurations don't interfere with the project repository.

---

# Page: Test Environment

# Test Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/AimeosTestAbstract.php](tests/AimeosTestAbstract.php)
- [tests/Command/JobsCommandTest.php](tests/Command/JobsCommandTest.php)
- [tests/Command/SetupCommandTest.php](tests/Command/SetupCommandTest.php)

</details>



This page provides comprehensive information about setting up and configuring a test environment for the Aimeos Laravel e-commerce framework. A proper test environment is essential for developing and testing extensions, customizations, and integrations with the Aimeos system. For information about writing specific unit tests, see [Unit Testing](#10.1).

## Test Environment Architecture

The Aimeos test environment is built on top of Orchestra Testbench, a testing framework designed specifically for Laravel packages. All Aimeos tests extend from the `AimeosTestAbstract` class, which provides the necessary configuration and setup for testing.

### Test Environment Components

```mermaid
graph TD
    A["Orchestra\Testbench\BrowserKit\TestCase"] --> B["AimeosTestAbstract"]
    B --> C1["SetupCommandTest"]
    B --> C2["JobsCommandTest"]
    B --> C3["Other Specific Test Classes"]
    
    subgraph "Environment Configuration"
        D1["Database Config"]
        D2["Filesystem Config"]
        D3["Shop Config"]
        D4["Route Setup"]
    end
    
    B --> D1
    B --> D2
    B --> D3
    B --> D4
```

Sources: [tests/AimeosTestAbstract.php:3-4]()

## Setting Up the Test Environment

The `AimeosTestAbstract` class configures the Laravel application for testing Aimeos components through the `getEnvironmentSetUp()` and `getPackageProviders()` methods.

### Base Configuration

The test environment sets the application in debug mode and configures basic Laravel settings:

```mermaid
graph LR
    A["Base Configuration"] --> B["APP_DEBUG=1"]
    A --> C["app.key=SomeRandomStringWith32Characters"]
    A --> D["app.cipher=AES-256-CBC"]
```

Sources: [tests/AimeosTestAbstract.php:5-10]()

### Database Configuration

By default, the test environment uses MySQL with the following configuration:

| Setting | Default Value | Environment Variable |
|---------|--------------|---------------------|
| Driver | mysql | - |
| Host | 127.0.0.1 | DB_HOST |
| Port | 3306 | DB_PORT |
| Database | laravel | DB_DATABASE |
| Username | aimeos | DB_USERNAME |
| Password | aimeos | DB_PASSWORD |
| Collation | utf8_unicode_ci | - |

Additional database settings for the shop include SQL statements to configure the session and specific table options for character sets and collation.

Sources: [tests/AimeosTestAbstract.php:12-37]()

### Filesystem Configuration

The test environment configures the filesystem for storing and retrieving files:

| Setting | Value | Description |
|---------|-------|-------------|
| Adapter | Standard | The filesystem adapter to use |
| Temporary Directory | storage_path('tmp') | Directory for temporary files |
| Base Directory | storage_path('tmp') | Base directory for file storage |
| Base URL | /aimeos | Base URL for accessing files |

Sources: [tests/AimeosTestAbstract.php:39-44]()

### Shop Configuration

The test environment configures various shop-specific settings:

| Setting | Value | Description |
|---------|-------|-------------|
| authorize | false | Disables authorization checks |
| disableSites | false | Enables multiple sites |
| accessControl | false | Disables access control |
| admin.graphql.debug | true | Enables GraphQL debugging |
| mshop.locale.site | unittest | Sets default site code |
| resource.email.from-email | root@localhost | Default sender email |

Sources: [tests/AimeosTestAbstract.php:46-62]()

### Route Configuration

The test environment configures routes for various components with specific prefixes:

```mermaid
graph TD
    subgraph "Route Configuration"
        A["Routes"] --> B["Admin Routes"]
        A --> C["Shop Routes"]
        A --> D["API Routes"]
        
        B --> B1["jqadm: {site}/jqadm"]
        B --> B2["jsonadm: {site}/jsonadm"]
        
        C --> C1["account: {site}/profile"]
        C --> C2["default: {site}/shop"]
        C --> C3["confirm: {site}/shop"]
        C --> C4["update: {site}"]
        C --> C5["page: {site}/p"]
        C --> C6["resolve: {site}"]
        
        D --> D1["graphql: {site}/graphql"]
        D --> D2["jsonapi: {site}/jsonapi"]
    end
```

Sources: [tests/AimeosTestAbstract.php:50-69]()

### Service Provider Registration

The test environment registers the Aimeos `ShopServiceProvider` to make all Aimeos services available:

```php
protected function getPackageProviders($app)
{
    return ['Aimeos\Shop\ShopServiceProvider'];
}
```

Sources: [tests/AimeosTestAbstract.php:73-76]()

## Example Test Cases

### Testing Setup Command

The `SetupCommandTest` demonstrates how to test the Aimeos setup command:

```php
public function testSetupCommand()
{
    $args = array('site' => 'unittest', 'tplsite' => 'unittest', '--option' => 'setup/default/demo:0');
    $this->assertEquals(0, $this->artisan('aimeos:setup', $args));
}
```

This test runs the `aimeos:setup` command for the "unittest" site without demo data and verifies that it completes successfully.

Sources: [tests/Command/SetupCommandTest.php:5-9]()

### Testing Jobs Command

The `JobsCommandTest` demonstrates how to test the Aimeos jobs command:

```php
public function testJobsCommand()
{
    $this->assertEquals(0, $this->artisan('aimeos:jobs', array('jobs' => 'customer/email/watch', 'site' => 'unittest')));
}
```

This test runs the `customer/email/watch` job for the "unittest" site and verifies successful execution.

Sources: [tests/Command/JobsCommandTest.php:5-8]()

## Creating Your Own Test Case

To create your own test case for Aimeos Laravel:

1. Create a test class that extends `AimeosTestAbstract`
2. Implement test methods to test specific functionality
3. Use PHPUnit assertions to verify expected behavior

Example:

```php
class MyCustomTest extends AimeosTestAbstract
{
    public function testCustomFeature()
    {
        // Your test code here
        $result = /* perform some operation */;
        $this->assertTrue($result);
    }
}
```

## Running Tests

To run Aimeos tests, use PHPUnit:

```bash
vendor/bin/phpunit
```

To run specific test classes or methods:

```bash
vendor/bin/phpunit tests/Command/SetupCommandTest.php
vendor/bin/phpunit --filter=testSetupCommand
```

## Common Testing Patterns

### Testing Commands

As demonstrated in the example test cases, testing Aimeos commands involves:

1. Setting up the necessary arguments
2. Running the command using `$this->artisan()`
3. Verifying the return code or output

### Testing Controllers

When testing controllers:

1. Make HTTP requests using Orchestra Testbench's methods
2. Check response status and content
3. Verify database changes if applicable

## Troubleshooting

### Database Connection Issues

If you encounter database connection issues:

1. Verify that your database server is running
2. Check the database credentials in your `.env` file or test configuration
3. Ensure the database exists and is accessible

### Missing Tables

If tests fail due to missing tables:

1. Run the `aimeos:setup` command before tests that require the database structure
2. Ensure the setup command completes successfully

### File Permission Issues

If you encounter file system issues:

1. Ensure the temporary and storage directories are writable
2. Check that the user running the tests has appropriate permissions

## Test Database Preparation

Before running tests that interact with the database, you should prepare the test database:

1. Create a test database (e.g., `laravel_test`)
2. Update your `.env.testing` file with the test database credentials
3. Run the setup command to initialize the database structure:

```bash
php artisan aimeos:setup --option=setup/default/demo:0 --site=unittest
```

This ensures that your tests run against a clean, properly configured database environment.

Sources: [tests/Command/SetupCommandTest.php:5-9]()