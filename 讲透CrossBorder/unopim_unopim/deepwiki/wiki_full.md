# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.md](Changelog.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [docker-compose.yml](docker-compose.yml)
- [dockerfiles/q-entrypoint.sh](dockerfiles/q-entrypoint.sh)
- [dockerfiles/q.Dockerfile](dockerfiles/q.Dockerfile)
- [dockerfiles/web-entrypoint.sh](dockerfiles/web-entrypoint.sh)
- [dockerfiles/web.Dockerfile](dockerfiles/web.Dockerfile)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php)
- [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php)
- [packages/Webkul/Core/src/Config/visitor.php](packages/Webkul/Core/src/Config/visitor.php)
- [packages/Webkul/Core/src/Core.php](packages/Webkul/Core/src/Core.php)

</details>



UnoPim is an open-source Product Information Management (PIM) system built on the Laravel framework. It provides a comprehensive solution for businesses to centralize, organize, and enrich their product information in a single repository. The system enables efficient management of product data across multiple channels, currencies, and locales.

This document provides a high-level overview of the UnoPim system architecture, core components, and key features. For specific details about individual subsystems, please refer to their dedicated documentation pages.

## System Purpose and Scope

UnoPim serves as a centralized platform for managing product information, with the following primary purposes:

- **Centralized Product Data Management** - Store and organize all product information in a single repository
- **Product Data Enrichment** - Enhance product information with detailed attributes and descriptions
- **Multi-Channel Distribution** - Manage product data across multiple sales channels
- **Import/Export Capabilities** - Facilitate bulk data operations with advanced validation
- **AI-Enhanced Content Generation** - Generate product content using LLM technology

For detailed information about specific subsystems, refer to:
- [Architecture](#2) for system design
- [ElasticSearch Integration](#3) for search functionality
- [Product Management](#5) for catalog management
- [API Documentation](#8) for integration options
- [Magic AI](#9) for AI content generation capabilities

## Current Version

UnoPim is currently at version 0.2.0 as defined in [packages/Webkul/Core/src/Core.php:23]().

Sources: `packages/Webkul/Core/src/Core.php`, `Changelog.md`

## System Architecture

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "Frontend Interfaces"
        A["Admin UI"]
        B["Admin API"]
    end

    subgraph "Core Components"
        C["Product Management<br>(Webkul\\Product)"]
        D["Category Management<br>(Webkul\\Category)"]
        E["Attribute Management<br>(Webkul\\Attribute)"]
        F["User Management<br>(Webkul\\User)"]
        G["Data Transfer<br>(Webkul\\DataTransfer)"]
        H["Magic AI<br>(Webkul\\MagicAI)"]
        I["ElasticSearch Integration<br>(Webkul\\ElasticSearch)"]
        J["Notification System<br>(Webkul\\Notification)"]
        K["Core Services<br>(Webkul\\Core)"]
    end

    subgraph "Infrastructure"
        L["Database"]
        M["Queue Worker"]
        N["File Storage"]
        O["Cache"]
    end

    A --> C & D & E & F & G & H & J
    B --> C & D & E & F
    
    C & D & E & F & G & H & J --> K
    
    C <--> I
    D <--> I
    I <--> L
    
    C & D & E & F & J <--> L
    G --> M
    G <--> N
    M --> L
    K <--> O
```

Sources: `composer.json`, `README.md`, provided architecture diagrams

### Package Structure

UnoPim follows a modular architecture with separate packages for different functionalities:

| Package | Namespace | Description |
|---------|-----------|-------------|
| Admin | Webkul\Admin | Admin interface and controllers |
| AdminApi | Webkul\AdminApi | API for programmatic access |
| Attribute | Webkul\Attribute | Product attribute management |
| Category | Webkul\Category | Category hierarchy management |
| Core | Webkul\Core | Core services and configuration |
| DataGrid | Webkul\DataGrid | UI components for tabular data |
| DataTransfer | Webkul\DataTransfer | Import/export functionality |
| ElasticSearch | Webkul\ElasticSearch | Search integration |
| HistoryControl | Webkul\HistoryControl | Version tracking |
| Installer | Webkul\Installer | System installation tools |
| Inventory | Webkul\Inventory | Inventory management |
| MagicAI | Webkul\MagicAI | AI-powered content generation |
| Notification | Webkul\Notification | User notifications |
| Product | Webkul\Product | Product management |
| Theme | Webkul\Theme | UI theming |
| User | Webkul\User | User and permission management |

Sources: `composer.json`

## Key Components

### Core Services

The Core module (`Webkul\Core`) serves as the foundation of the system, providing essential services and functionality:

- **Configuration Management** - System-wide settings
- **Locale Management** - Multi-language support
- **Channel Management** - Sales channel configuration
- **Currency Management** - Multi-currency support

The `Core` class [packages/Webkul/Core/src/Core.php]() implements these foundational services and provides version information.

Sources: `packages/Webkul/Core/src/Core.php`

### Product Information Management

```mermaid
graph TD
    subgraph "Product Management"
        A["Products<br>(Webkul\\Product\\Models\\Product)"]
        B["Product Types<br>(Simple, Configurable)"]
        C["Product Attributes<br>(Webkul\\Attribute\\Models\\Attribute)"]
        D["Attribute Families<br>(Webkul\\Attribute\\Models\\AttributeFamily)"]
    end

    subgraph "Category Management"
        E["Categories<br>(Webkul\\Category\\Models\\Category)"]
        F["Category Attributes"]
    end

    subgraph "Search Integration"
        G["ElasticSearch Indexers<br>(Webkul\\ElasticSearch)"]
        H["Product Observers"]
        I["Category Observers"]
    end

    A --> B
    A --> C
    C --> D
    A --> E
    E --> F
    
    A --> H
    E --> I
    H --> G
    I --> G
```

The system provides robust product information management with:

- **Product Types** - Support for simple and configurable products
- **Attribute System** - Flexible attribute creation and grouping through attribute families
- **Category Management** - Hierarchical product categorization
- **ElasticSearch Integration** - Efficient product and category search

Sources: `composer.json`, provided architecture diagrams

### Data Transfer System

The Data Transfer module (`Webkul\DataTransfer`) handles importing and exporting product data:

```mermaid
graph TD
    subgraph "Admin Interface"
        A["Import Form"]
        B["Export Configuration"]
        C["Job Tracker UI"]
    end

    subgraph "Data Transfer Module"
        D["Import Jobs"]
        E["Export Jobs"]
        F["Job Tracking"]
        G["Batch Processing"]
    end

    subgraph "Infrastructure"
        H["Queue System"]
        I["File Storage"]
        J["Database"]
    end

    A --> D
    B --> E
    C --> F
    
    D & E --> H
    H --> G
    G --> J
    G --> I
    F --> D & E
```

Features include:
- Batch processing of data
- Job tracking and status updates
- Support for CSV and XLSX formats
- Validation and error reporting

Sources: provided architecture diagrams, `README.md`

### Magic AI Content Generation

The Magic AI module (`Webkul\MagicAI`) provides AI-powered content generation:

```mermaid
graph TD
    subgraph "Admin UI"
        A["Content Editor"]
        B["AI Generation Button"]
        C["Image Generation"]
    end

    subgraph "Magic AI Module"
        D["AI Controller"]
        E["Prompt Service"]
        F["AI Service Providers"]
    end

    subgraph "External Services"
        G["OpenAI API"]
        H["Groq API"]
        I["Ollama API"]
    end

    A --> B
    B --> D
    C --> D
    
    D --> E
    D --> F
    F --> G & H & I
    G & H & I --> D
    D --> A & C
```

This module leverages multiple AI providers to:
- Generate product descriptions
- Create marketing content
- Generate product images
- Enhance product data

Sources: provided architecture diagrams, `README.md`, `Changelog.md`

## Installation Options

UnoPim can be installed in two ways:

### Standard Installation

```bash
composer create-project unopim/unopim
cd unopim
php artisan unopim:install
php artisan serve
```

### Docker Installation

```bash
git clone https://github.com/unopim/unopim.git
cd unopim
docker-compose up -d
```

Docker setup includes:
- Web server (Apache)
- MySQL database
- Queue worker for background processing
- Mailpit for email testing

Sources: `README.md`, `docker-compose.yml`, `dockerfiles/web-entrypoint.sh`, `dockerfiles/q-entrypoint.sh`

## Security and Maintenance

UnoPim follows a structured security policy:

- Security vulnerabilities should be reported to [support@webkul.com](mailto:support@webkul.com)
- Current supported version: 0.2.x
- Security patches are released as needed

For detailed security information, refer to the security policy documentation.

Sources: `SECURITY.md`

## Technical Requirements

To run UnoPim, your system needs:

| Requirement | Specification |
|-------------|---------------|
| Server | Apache 2 |
| RAM | 8GB minimum |
| Node.js | 18.17.1 LTS or higher |
| PHP | 8.2 or higher |
| Composer | 2.5 or higher |
| MySQL | 8.0.32 or higher |
| PHP Extensions | calendar, curl, intl, mbstring, openssl, pdo, pdo_mysql, tokenizer |

Sources: `README.md`, `composer.json`

## API Integration

UnoPim provides a comprehensive API for programmatic access through the AdminApi package (`Webkul\AdminApi`). This enables external systems to:

- Retrieve product information
- Manage product catalog
- Handle categories and attributes
- Perform import/export operations

For detailed API documentation, refer to the [API Documentation](#8) section.

Sources: `composer.json`, `README.md`, provided architecture diagrams

## Conclusion

UnoPim provides a comprehensive solution for product information management with a modular, extensible architecture. Its combination of robust catalog management, flexible attribute system, AI-powered content generation, and multi-channel support makes it suitable for businesses of all sizes looking to centralize and enhance their product data.

For more detailed information about specific aspects of the system, refer to the corresponding sections in this documentation.

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php)
- [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php)
- [packages/Webkul/AdminApi/src/Config/api.php](packages/Webkul/AdminApi/src/Config/api.php)
- [packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php](packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php)
- [packages/Webkul/Core/src/Config/visitor.php](packages/Webkul/Core/src/Config/visitor.php)

</details>



This document provides a comprehensive overview of the UnoPim system architecture, detailing its core components, how they interact, and the technical design principles that power the application. For product and user-focused capabilities, see [Overview](#1).

UnoPim (Unified Product Information Management) is built as a highly modular Laravel-based system that follows a loosely coupled, event-driven design. This architecture enables easy extension and customization while maintaining separation of concerns.

## High-Level Architecture

UnoPim follows a modular architecture with well-defined responsibility boundaries. The following diagram shows the primary components and their relationships:

```mermaid
graph TD
    subgraph "Frontend Interfaces"
        AdminUI["Admin UI Module"]
        AdminAPI["Admin API Module"]
    end

    subgraph "Core Business Logic"
        PM["Product Management"]
        CM["Category Management"]
        AM["Attribute Management"]
        UsrM["User Management"]
        DTM["Data Transfer Module"]
        MAI["Magic AI"]
        Notif["Notification System"]
    end

    subgraph "Infrastructure Services"
        DB[(Database)]
        ES["ElasticSearch"]
        Queue["Queue Worker"]
        Cache["Cache"]
    end

    AdminUI --> PM & CM & AM & UsrM & DTM & MAI & Notif
    AdminAPI --> PM & CM & AM & UsrM
    
    PM <--> DB
    PM <--> ES
    CM <--> DB
    CM <--> ES
    AM <--> DB
    UsrM <--> DB
    DTM <--> DB
    DTM --> Queue
    DTM --> Notif
    MAI --> PM
    MAI --> CM
    
    ES <--> DB
    Cache <--> DB
```

Sources: [composer.json:60-83]()

## Modular Package Organization

UnoPim is organized into modular packages that encapsulate specific functionality domains. Each package follows an MVC architecture and contains its own models, views, controllers, repositories, and service providers.

| Package | Description | Main Responsibility |
|---------|-------------|---------------------|
| `Webkul\Admin` | Admin UI and controllers | Provides the administrative interface |
| `Webkul\AdminApi` | API controllers and authentication | Offers REST API for external integrations |
| `Webkul\Attribute` | Attribute and family management | Manages product attributes and attribute families |
| `Webkul\Category` | Category management | Handles product categorization |
| `Webkul\Core` | Core services and utilities | Provides foundational services like localization |
| `Webkul\DataGrid` | Reusable data grid component | Standardizes tabular data display |
| `Webkul\DataTransfer` | Import/export functionality | Handles batch import and export operations |
| `Webkul\ElasticSearch` | Search integration | Manages ElasticSearch indexing and queries |
| `Webkul\MagicAI` | AI content generation | Provides AI-powered content creation |
| `Webkul\Product` | Product management | Handles product CRUD operations |
| `Webkul\User` | User and ACL management | Manages users, roles, and permissions |

Sources: [composer.json:60-83](), [packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php:12-180]()

## Application Configuration

The system uses Laravel's standard configuration approach with environment-specific settings stored in `.env` files. Key configuration parameters include:

- Database connection details
- ElasticSearch settings
- Queue configuration 
- API token lifetimes
- Cache settings

```mermaid
graph TD
    subgraph "Environment Configuration"
        EnvFile[".env File"]
    end
    
    subgraph "Configuration Components"
        DB["Database Config"]
        ES["ElasticSearch Config"]
        Queue["Queue Config"]
        API["API Config"]
        Cache["Cache Config"]
    end
    
    EnvFile --> DB
    EnvFile --> ES
    EnvFile --> Queue
    EnvFile --> API
    EnvFile --> Cache
    
    DB --> DBConn["Database Connection"]
    ES --> ESClient["ElasticSearch Client"]
    Queue --> QueueWorker["Queue Worker"]
    API --> TokenLifetimes["Token TTL Settings"]
    Cache --> CacheDriver["Cache Driver"]
```

Sources: [.env.example:1-65](), [packages/Webkul/AdminApi/src/Config/api.php:1-7]()

## Core Components and Services

The system's core services provide foundational functionality used across different modules:

```mermaid
graph TD
    subgraph "Core Components"
        Config["Configuration System"]
        CoreService["Core Service"]
        LocaleSystem["Locale System"]
        ChannelSystem["Channel System"]
        CurrencySystem["Currency System"]
        EventSystem["Event System"]
    end

    subgraph "Module Dependencies"
        AdminUI["Admin UI"]
        API["API Layer"]
        ProductMgmt["Product Management"]
        CategoryMgmt["Category Management"]
        AttributeMgmt["Attribute Management"]
    end

    CoreService --> Config
    CoreService --> LocaleSystem
    CoreService --> ChannelSystem
    CoreService --> CurrencySystem
    CoreService --> EventSystem
    
    AdminUI --> CoreService
    API --> CoreService
    ProductMgmt --> CoreService
    CategoryMgmt --> CoreService
    AttributeMgmt --> CoreService
```

Sources: [composer.json:60-83]()

## Data Access Layer

UnoPim implements a repository pattern for data access, abstracting database operations behind repository interfaces. This provides a clean separation between business logic and data access.

```mermaid
graph TD
    subgraph "Controllers"
        AdminControllers["Admin Controllers"]
        APIControllers["API Controllers"]
    end
    
    subgraph "Data Access Layer"
        ProductRepo["ProductRepository"]
        CategoryRepo["CategoryRepository"]
        AttributeRepo["AttributeRepository"]
        FamilyRepo["AttributeFamilyRepository"]
        UserRepo["UserRepository"]
    end
    
    subgraph "Database Layer"
        DB[(Database)]
    end
    
    AdminControllers --> ProductRepo & CategoryRepo & AttributeRepo & FamilyRepo & UserRepo
    APIControllers --> ProductRepo & CategoryRepo & AttributeRepo & FamilyRepo & UserRepo
    
    ProductRepo --> DB
    CategoryRepo --> DB
    AttributeRepo --> DB
    FamilyRepo --> DB
    UserRepo --> DB
```

Sources: [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php:27-32](), [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php:17-20]()

## ElasticSearch Integration

The system leverages ElasticSearch for efficient product and category searching, with dedicated indexers and observers to keep the search indexes synchronized with the database.

```mermaid
graph TD
    subgraph "Search UI Components"
        ProdDataGrid["Product DataGrid"]
        CatDataGrid["Category DataGrid"]
    end

    subgraph "ElasticSearch Integration"
        ESClient["ElasticSearch Client"]
        ProdIndexer["Product Indexer"]
        CatIndexer["Category Indexer"]
        Reindexer["Reindexer"]
    end

    subgraph "Database Events"
        ProdObserver["Product Observer"]
        CatObserver["Category Observer"]
    end
    
    subgraph "Storage"
        DB[(Database)]
        ESIndex[(ElasticSearch Index)]
    end

    ProdDataGrid --> ESClient
    CatDataGrid --> ESClient
    
    ProdIndexer --> ESClient
    CatIndexer --> ESClient
    Reindexer --> ESClient
    
    ProdObserver --> DB
    ProdObserver --> ESClient
    CatObserver --> DB
    CatObserver --> ESClient
    
    ESClient --> ESIndex
```

Sources: [.env.example:54-61](), [composer.json:24]()

## Data Transfer System

The system includes a robust data transfer module for importing and exporting product and category data:

```mermaid
graph TD
    subgraph "Admin UI"
        ExportButton["Export Component"]
        ImportForm["Import Component"]
        JobTracker["Transfer Tracker UI"]
    end

    subgraph "Transfer Processing"
        ImportJob["Import Job"]
        ExportJob["Export Job"]
        BatchProcessor["Batch Processor"]
        QueueSystem["Queue System"]
    end

    subgraph "Data Processors"
        ProductImporter["Product Importer"]
        CategoryImporter["Category Importer"]
        ProductExporter["Product Exporter"]
        CategoryExporter["Category Exporter"]
    end
    
    subgraph "Storage"
        DB[(Database)]
        FileStorage["File Storage"]
        NotificationSystem["Notification System"]
    end

    ExportButton --> ExportJob
    ImportForm --> ImportJob
    
    ImportJob --> QueueSystem
    ExportJob --> QueueSystem
    
    QueueSystem --> BatchProcessor
    
    BatchProcessor --> ProductImporter & CategoryImporter & ProductExporter & CategoryExporter
    
    ProductImporter --> DB
    CategoryImporter --> DB
    ProductExporter --> DB
    CategoryExporter --> DB
    
    ProductImporter --> FileStorage
    ProductExporter --> FileStorage
    
    BatchProcessor --> NotificationSystem
    NotificationSystem --> JobTracker
```

Sources: [composer.json:70](), [.env.example:51-52]()

## API Architecture

The system provides a comprehensive API for programmatic access:

```mermaid
graph TD
    subgraph "External Clients"
        ExternalApp["External Applications"]
        MobileApp["Mobile Applications"]
        WebApp["Web Applications"]
    end

    subgraph "API Authentication"
        AuthMiddleware["Auth Middleware"]
        TokenAuthentication["OAuth Token Authentication"]
        ApiClient["API Client"]
    end

    subgraph "API Layer"
        ApiRoutes["API Routes"]
        ApiControllers["API Controllers"]
        ApiDataSources["API Data Sources"]
    end
    
    subgraph "Service Layer"
        Repositories["Repositories"]
        Validators["Validators"]
        Models["Eloquent Models"]
    end

    ExternalApp & MobileApp & WebApp --> AuthMiddleware
    AuthMiddleware --> TokenAuthentication
    TokenAuthentication --> ApiClient
    
    ApiClient --> ApiRoutes
    ApiRoutes --> ApiControllers
    ApiControllers --> ApiDataSources
    
    ApiDataSources --> Repositories
    Repositories --> Models
```

Sources: [packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php:12-180](), [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php:10-145](), [packages/Webkul/AdminApi/src/Config/api.php:1-7]()

## Magic AI Integration

UnoPim includes AI-powered content and image generation capabilities:

```mermaid
graph TD
    subgraph "Admin UI Components"
        TextEditor["TinyMCE Editor"]
        AIButton["AI Generation Button"]
        ImageUploader["Image Upload Component"]
    end

    subgraph "Magic AI Module"
        AIController["Magic AI Controller"]
        AIModelService["AI Model Service"]
        PromptService["Prompt Service"]
    end

    subgraph "AI Providers"
        OpenAIService["OpenAI Service"]
        GroqService["Groq Service"]
        OllamaService["Ollama Service"]
    end

    TextEditor --> AIButton
    AIButton --> AIController
    ImageUploader --> AIController
    
    AIController --> AIModelService
    AIController --> PromptService
    
    AIModelService --> OpenAIService & GroqService & OllamaService
    
    OpenAIService & GroqService & OllamaService --> AIController
    AIController --> TextEditor & ImageUploader
```

Sources: [composer.json:76](), [composer.json:40]()

## User Management and Access Control

The system includes a comprehensive user management and access control system:

```mermaid
graph TD
    subgraph "Admin Management UI"
        UserManagement["User Management UI"]
        RoleManagement["Role Management UI"]
        ACLManagement["Permission Management UI"]
    end

    subgraph "Authentication Components"
        LoginController["Login Controller"]
        AuthMiddleware["Auth Middleware"]
        ACLMiddleware["ACL Middleware"]
    end

    subgraph "User Management"
        UserController["User Controller"]
        RoleController["Role Controller"]
        UserRepository["User Repository"]
        RoleRepository["Role Repository"]
    end
    
    subgraph "Access Control"
        ACLSystem["ACL System"]
        AdminModel["Admin Model"]
        RoleModel["Role Model"]
        PermissionModel["Permission Model"]
    end

    UserManagement --> UserController
    RoleManagement --> RoleController
    
    LoginController --> AuthMiddleware
    AuthMiddleware --> ACLMiddleware
    
    UserController --> UserRepository
    RoleController --> RoleRepository
    
    UserRepository --> AdminModel
    RoleRepository --> RoleModel
    
    ACLMiddleware --> ACLSystem
    ACLSystem --> RoleModel
    RoleModel --> PermissionModel
```

Sources: [composer.json:80]()

## Event System

UnoPim implements an event-driven architecture for loosely coupled component interaction:

```mermaid
graph TD
    subgraph "Event Publishers"
        ProductController["Product Controller"]
        CategoryController["Category Controller"]
        AttributeController["Attribute Controller"]
    end

    subgraph "Event System"
        EventDispatcher["Event Dispatcher"]
        EventListeners["Event Listeners"]
    end

    subgraph "Event Consumers"
        ProductObserver["Product Observer"]
        CategoryObserver["Category Observer"]
        ElasticSearchIndexer["ElasticSearch Indexer"]
        NotificationSystem["Notification System"]
    end

    ProductController --> EventDispatcher
    CategoryController --> EventDispatcher
    AttributeController --> EventDispatcher
    
    EventDispatcher --> EventListeners
    EventListeners --> ProductObserver & CategoryObserver & ElasticSearchIndexer & NotificationSystem
```

Sources: [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php:178-182]()

## Database Structure

UnoPim uses a relational database (MySQL by default) with tables organized around the core entities:

| Entity Group | Main Tables | Purpose |
|--------------|-------------|---------|
| Products | products, product_* | Store product data and relationships |
| Categories | categories, category_* | Store category hierarchy and translations |
| Attributes | attributes, attribute_* | Store attribute definitions and options |
| Users | admins, roles, role_permissions | Store user and permission data |
| ElasticSearch | (not stored in DB) | Search indexes in ElasticSearch |
| Data Transfer | data_transfer_* | Import/export job tracking |

Sources: [.env.example:16-22]()

## Internationalization

The system supports multiple languages, locales, and currencies through Laravel's localization features and additional internationalization components:

```mermaid
graph TD
    subgraph "Internationalization Components"
        Translatable["Translatable Models"]
        LocaleService["Locale Service"]
        CurrencyService["Currency Service"]
        Translator["Translation Service"]
    end

    subgraph "Translated Entities"
        ProductTranslations["Product Translations"]
        CategoryTranslations["Category Translations"]
        AttributeTranslations["Attribute Translations"]
    end

    subgraph "Config"
        LocaleConfig["Locale Configuration"]
        CurrencyConfig["Currency Configuration"]
    end

    LocaleConfig --> LocaleService
    CurrencyConfig --> CurrencyService
    
    LocaleService --> Translatable
    Translator --> Translatable
    
    Translatable --> ProductTranslations & CategoryTranslations & AttributeTranslations
```

Sources: [.env.example:7-9](), [composer.json:20]()

## Conclusion

UnoPim's architecture follows modern software design principles with a focus on modularity, extensibility, and separation of concerns. The system is built on Laravel and leverages various libraries and services to provide a comprehensive product information management solution.

By organizing functionality into discrete packages and using design patterns like repositories, events, and services, the system maintains clean code boundaries while allowing components to interact through well-defined interfaces.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php)
- [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php)
- [packages/Webkul/Core/src/Config/visitor.php](packages/Webkul/Core/src/Config/visitor.php)

</details>



This page documents the fundamental components that form the backbone of the UnoPim Product Information Management (PIM) system. Core components are the essential services and modules that provide the foundation for all system functionality, enabling product, category, and attribute management, as well as supporting crucial infrastructure services.

For information about how events are used throughout these components, see [Event System](#2.2).

## Overview of Core Components

The UnoPim system is designed with a modular architecture where core components provide distinct services while working together to create a comprehensive PIM solution.

```mermaid
graph TD
    subgraph "Core Service Layer"
        CoreService["Core Service"]
        ConfigSystem["Configuration System"]
        LocaleSystem["Locale System"]
        ChannelSystem["Channel System"]
        CurrencySystem["Currency System"]
    end

    subgraph "Business Domain Components"
        PM["Product Management"]
        CM["Category Management"]
        AM["Attribute Management"]
        UsrM["User Management"]
        DTM["Data Transfer"]
        Notif["Notification System"]
    end

    subgraph "Support Components"
        MAI["Magic AI"]
        ES["ElasticSearch"]
    end

    CoreService --> ConfigSystem
    CoreService --> LocaleSystem
    CoreService --> ChannelSystem
    CoreService --> CurrencySystem
    
    PM --> CoreService
    CM --> CoreService
    AM --> CoreService
    DTM --> CoreService
    UsrM --> CoreService
    Notif --> CoreService
    
    PM <--> ES
    CM <--> ES
    
    MAI --> PM
    MAI --> CM
```

Sources: composer.json

## Core Service Layer

The Core Service Layer provides essential services that are used by all other components. It serves as the foundation for the entire system and includes configuration management, localization, channel management, and currency handling.

### Configuration System

The Configuration System manages system-wide and component-specific configuration settings. It provides a unified interface for storing and retrieving configuration values that control the behavior of the application.

### Locale System

The Locale System handles internationalization (i18n) and localization (l10n) within the application. It manages:

- Multiple languages for product information
- Locale-specific date, time, and number formatting
- Translation resources

The system uses the Laravel Translatable package for managing translatable content.

```mermaid
graph TD
    subgraph "Locale System"
        LocaleService["Locale Service"]
        LocaleRepository["Locale Repository"]
        TranslationModel["Translation Model"]
    end

    subgraph "Translation Implementations"
        ProductTranslation["Product Translation"]
        CategoryTranslation["Category Translation"]
        AttributeTranslation["Attribute Translation"]
    end

    LocaleService --> LocaleRepository
    LocaleRepository --> TranslationModel
    
    ProductTranslation --> TranslationModel
    CategoryTranslation --> TranslationModel
    AttributeTranslation --> TranslationModel
```

Sources: composer.json

### Channel System

The Channel System manages different sales and information channels. It allows products and categories to be organized and presented differently across multiple channels.

### Currency System

The Currency System handles currency conversion and formatting throughout the application. It supports:

- Multiple currencies
- Exchange rate management
- Price formatting according to locale

## Business Domain Components

These components provide the core business functionality of the PIM system.

### Product Management

The Product Management component is responsible for managing product information. It handles:

- Product creation, update, and deletion
- Product types (simple, configurable, etc.)
- Product attributes and attribute sets
- Product categorization
- Product validation

```mermaid
graph TD
    subgraph "Product Management"
        ProductRepo["Product Repository"]
        ProductModel["Product Model"]
        ProductType["Product Type Manager"]
        ProductValidator["Product Validator"]
    end

    subgraph "Related Components"
        AttributeManagement["Attribute Management"]
        CategoryManagement["Category Management"]
        ESIndexer["ElasticSearch Indexers"]
    end

    ProductRepo --> ProductModel
    ProductModel --> ProductType
    ProductRepo --> ProductValidator
    
    ProductRepo --> AttributeManagement
    ProductRepo --> CategoryManagement
    ProductModel --> ESIndexer
```

Sources: composer.json, packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php

### Category Management

The Category Management component handles the creation and organization of product categories. It includes:

- Category tree structure
- Category attributes
- Category-product associations

### Attribute Management

The Attribute Management component manages product attributes and attribute families. It controls:

- Attribute creation and configuration
- Attribute families (collections of attributes)
- Attribute groups within families
- Attribute value validation

```mermaid
graph TD
    subgraph "Attribute Management"
        AttributeRepo["Attribute Repository"]
        AttributeModel["Attribute Model"]
        AttributeFamilyRepo["Attribute Family Repository"]
        AttributeGroupRepo["Attribute Group Repository"]
    end

    subgraph "Attribute Types"
        Text["Text"]
        Select["Select"]
        Boolean["Boolean"]
        Datetime["Datetime"]
        Price["Price"]
        Image["Image"]
        File["File"]
        Textarea["Textarea"]
        Checkbox["Checkbox"]
    end

    AttributeRepo --> AttributeModel
    AttributeFamilyRepo --> AttributeGroupRepo
    AttributeFamilyRepo --> AttributeRepo
    
    AttributeModel --> Text
    AttributeModel --> Select
    AttributeModel --> Boolean
    AttributeModel --> Datetime
    AttributeModel --> Price
    AttributeModel --> Image
    AttributeModel --> File
    AttributeModel --> Textarea
    AttributeModel --> Checkbox
```

Sources: packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php, packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php

### User Management

The User Management component handles user accounts, authentication, and authorization. It includes:

- User administration
- Role-based access control
- Authentication
- Permission management

### Data Transfer

The Data Transfer component handles importing and exporting data to and from the system. It supports:

- Product import/export
- Category import/export
- Batch processing
- Data validation
- Progress tracking

### Notification System

The Notification System provides real-time and persistent notifications to users. It supports:

- System notifications
- User notifications
- Email notifications
- In-app notifications

## Support Components

These components provide support functionality to the business domain components.

### ElasticSearch Integration

The ElasticSearch component provides powerful search and indexing capabilities for products and categories. It includes:

- Product indexing
- Category indexing
- Advanced search features
- Filtering and faceting

### Magic AI

The Magic AI component provides AI-enhanced content generation capabilities. It includes:

- AI-powered product description generation
- AI-powered category description generation
- Image generation
- Integration with multiple AI providers

## Core Component Relationships

The following table summarizes the key relationships between core components:

| Component | Depends On | Provides Services To |
|-----------|------------|---------------------|
| Core Service | Configuration, Locale, Channel, Currency | All components |
| Product Management | Core Service, Attribute Management, Category Management | Admin UI, API, ElasticSearch |
| Category Management | Core Service | Admin UI, API, ElasticSearch, Product Management |
| Attribute Management | Core Service | Admin UI, API, Product Management |
| User Management | Core Service | Admin UI, API |
| Data Transfer | Core Service, Product Management, Category Management | Admin UI |
| Notification System | Core Service | All components |
| ElasticSearch | Product Management, Category Management | Admin UI, API |
| Magic AI | Core Service | Product Management, Category Management |

## Package Structure

UnoPim organizes its core components into separate packages within the Webkul namespace. This modular approach allows for better code organization and separation of concerns.

```mermaid
graph TD
    subgraph "UnoPim Packages"
        Core["Webkul/Core"]
        Product["Webkul/Product"]
        Category["Webkul/Category"]
        Attribute["Webkul/Attribute"]
        User["Webkul/User"]
        DataTransfer["Webkul/DataTransfer"]
        MagicAI["Webkul/MagicAI"]
        ElasticSearch["Webkul/ElasticSearch"]
        Notification["Webkul/Notification"]
        Admin["Webkul/Admin"]
        AdminApi["Webkul/AdminApi"]
    end

    Core --> Product
    Core --> Category
    Core --> Attribute
    Core --> User
    Core --> DataTransfer
    Core --> Notification
    
    Product --> Admin
    Product --> AdminApi
    Category --> Admin
    Category --> AdminApi
    Attribute --> Admin
    Attribute --> AdminApi
    
    Product --> ElasticSearch
    Category --> ElasticSearch
    
    MagicAI --> Product
    MagicAI --> Category
```

Sources: composer.json

Each package has its own directory structure, typically including:

- Controllers
- Models
- Repositories
- Providers
- Database migrations
- Config files
- Resources (views, translations, etc.)

## Integration with External Libraries

The core components integrate with several external libraries to provide additional functionality:

| Library | Purpose | Used By |
|---------|---------|---------|
| astrotomic/laravel-translatable | Multi-language content | Core, Product, Category, Attribute |
| kalnoy/nestedset | Hierarchical tree structures | Category |
| elasticsearch/elasticsearch | Search and indexing | ElasticSearch |
| intervention/image | Image processing | Product, MagicAI |
| maatwebsite/excel | Import/export spreadsheets | DataTransfer |
| openai-php/laravel | AI integration | MagicAI |
| laravel/passport | API authentication | AdminApi |
| laravel/sanctum | API token auth | AdminApi |

Sources: composer.json

## Summary

The core components of UnoPim provide the foundation for the entire PIM system. They work together to deliver a comprehensive product information management solution with advanced features like multi-language support, AI-powered content generation, and powerful search capabilities.

The modular design allows for flexibility and extensibility, making it possible to enhance or replace individual components without affecting the entire system.

Sources: composer.json

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/views/emails/data-transfer/index.blade.php](packages/Webkul/Admin/src/Resources/views/emails/data-transfer/index.blade.php)
- [packages/Webkul/Admin/tests/Feature/Notification/UserNotifyTest.php](packages/Webkul/Admin/tests/Feature/Notification/UserNotifyTest.php)
- [packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php](packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php)
- [packages/Webkul/DataTransfer/src/Helpers/Import.php](packages/Webkul/DataTransfer/src/Helpers/Import.php)
- [packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php](packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php)
- [packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php](packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php)
- [packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php](packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php)
- [packages/Webkul/MagicAI/src/Config/default_prompts.php](packages/Webkul/MagicAI/src/Config/default_prompts.php)
- [packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php](packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php)
- [packages/Webkul/Notification/src/Listeners/NotificationListener.php](packages/Webkul/Notification/src/Listeners/NotificationListener.php)
- [packages/Webkul/Notification/src/Listeners/SendNotificationListener.php](packages/Webkul/Notification/src/Listeners/SendNotificationListener.php)
- [packages/Webkul/Notification/src/Mail/UserNotify.php](packages/Webkul/Notification/src/Mail/UserNotify.php)
- [packages/Webkul/Notification/src/Models/Notification.php](packages/Webkul/Notification/src/Models/Notification.php)
- [packages/Webkul/Notification/src/Providers/NotificationServiceProvider.php](packages/Webkul/Notification/src/Providers/NotificationServiceProvider.php)
- [packages/Webkul/Notification/src/Repositories/NotificationRepository.php](packages/Webkul/Notification/src/Repositories/NotificationRepository.php)

</details>



## Purpose and Scope

This document details the event-driven architecture and notification system in UnoPim. The event system provides a mechanism for loosely coupled components to communicate with each other through events and listeners, enabling features like real-time notifications, email alerts, and asynchronous processing.

For information about specific implementations of event-driven features in other areas, see the [Data Transfer](#10) page or [Notification System](#12) page.

## Overview

UnoPim's event system leverages Laravel's built-in event broadcasting infrastructure, extending it with custom events and listeners to handle specific business processes. The system primarily consists of:

1. Events - Classes that represent something that has happened in the application
2. Listeners - Classes that handle events and perform actions in response
3. Notification Models - Database structures that store notification data
4. Notification Delivery - Mechanisms for delivering notifications to users (UI, email)

```mermaid
flowchart TD
    subgraph "Event System Core"
        E["Events"] --> L["Listeners"]
        L --> NM["Notification Models"]
        NM --> ND["Notification Delivery"]
    end
    
    subgraph "Triggering Components"
        DT["Data Transfer Module"]
        PM["Product Management"]
        CM["Category Management"]
    end
    
    subgraph "Delivery Channels"
        UI["Admin UI Notifications"]
        EM["Email Notifications"]
    end
    
    DT --> E
    PM --> E
    CM --> E
    
    ND --> UI
    ND --> EM
```

Sources: 
- `packages/Webkul/Notification/src/Listeners/NotificationListener.php`
- `packages/Webkul/Notification/src/Listeners/SendNotificationListener.php`
- `packages/Webkul/Notification/src/Models/Notification.php`

## Event Types and Structure

UnoPim implements several types of events for different purposes:

### System Events

These are events related to core system operations such as:
- Data import/export processes
- Product/category operations
- User management actions

### Notification Events

The `NotificationEvent` is a specialized event used to create and send notifications to users. It contains structured data that defines:
- Notification type
- Title and description
- Route information (for clickable notifications)
- Target users
- Email template information (if applicable)

```mermaid
classDiagram
    class NotificationEvent {
        +notificationData: array
        +dispatch(array data)
    }
    
    class NotificationData {
        +type: string
        +route: string
        +route_params: array
        +title: string
        +description: string
        +user_ids: array
        +mailable: boolean
        +user_emails: array
        +templateName: string
        +templateData: array
    }
    
    NotificationEvent --> NotificationData
```

Sources:
- `packages/Webkul/Admin/tests/Feature/Notification/UserNotifyTest.php`
- `packages/Webkul/Notification/src/Listeners/SendNotificationListener.php`

## Event Listeners

Listeners respond to events and perform actions. The system includes several important listeners:

### NotificationListener

Handles the `NotificationEvent` by:
1. Creating a notification record in the database
2. Associating it with specified users
3. Sending an email notification (if configured)

```php
// Example of how NotificationListener processes events
public function handle(NotificationEventInterface $event)
{
    $notification = Notification::create([
        'type'         => $event->notificationData['type'],
        'route'        => $event->notificationData['route'] ?? null,
        // More fields...
    ]);

    $notification->userNotifications()->createMany($userNotificationsData);
    
    event(new CreateNotification);
    
    // Send email if configured
    if (isset($event->notificationData['mailable']) && $event->notificationData['mailable']) {
        Mail::queue(new UserNotify(/* parameters */));
    }
}
```

### SendNotificationListener

Listens for specific events (like data transfer completions) and dispatches `NotificationEvent` with appropriate data.

Sources:
- `packages/Webkul/Notification/src/Listeners/NotificationListener.php:19-49`
- `packages/Webkul/Notification/src/Listeners/SendNotificationListener.php:26-58`

## Notification Models

The notification system uses two primary models:

### Notification

Stores core notification data:
- Type (e.g., "import", "export")
- Route (for clickable notifications)
- Title and description
- Context (additional data)

### UserNotification

Links notifications to specific users and tracks if they've been read.

```mermaid
erDiagram
    Notification ||--o{ UserNotification : has
    UserNotification }o--|| Admin : belongs_to
    
    Notification {
        int id
        string type
        string route
        string title
        string description
        json context
        timestamps created_at
    }
    
    UserNotification {
        int id
        int notification_id
        int admin_id
        boolean read
        timestamps created_at
    }
    
    Admin {
        int id
        string name
        string email
    }
```

Sources:
- `packages/Webkul/Notification/src/Models/Notification.php:8-41`

## Event Triggering in the System

Events are triggered throughout UnoPim's various modules. Here are some key examples:

### Data Transfer Module

The data transfer module is one of the main components that leverage the event system. It dispatches events during import and export processes:

```mermaid
sequenceDiagram
    participant User
    participant ImportJob
    participant EventSystem
    participant Notification
    participant Email
    
    User->>ImportJob: Start import
    ImportJob->>EventSystem: dispatch("data_transfer.imports.started")
    ImportJob->>ImportJob: Process data
    
    alt Success
        ImportJob->>EventSystem: dispatch("data_transfer.imports.completed")
    else Failure
        ImportJob->>EventSystem: dispatch("data_transfer.import.validate.state_failed")
    end
    
    EventSystem->>Notification: Create notification
    EventSystem->>Email: Send email notification
    Notification->>User: Show in UI
```

Sources:
- `packages/Webkul/DataTransfer/src/Helpers/Import.php:378`
- `packages/Webkul/DataTransfer/src/Helpers/Import.php:392`
- `packages/Webkul/DataTransfer/src/Helpers/Import.php:406`
- `packages/Webkul/DataTransfer/src/Helpers/Import.php:433`

### Event Dispatching

Events can be dispatched using Laravel's `Event::dispatch()` or the helper function `event()`:

```php
// Example from the codebase
Event::dispatch('data_transfer.imports.completed', $import);

// Alternative syntax
event(new NotificationEvent($notificationData));
```

Sources:
- `packages/Webkul/Notification/src/Listeners/SendNotificationListener.php:44-58`
- `packages/Webkul/DataTransfer/src/Helpers/Import.php:433`

## Notification Delivery

Notifications are delivered to users through two primary channels:

### Admin UI Notifications

Notifications are stored in the database and displayed in the Admin UI through a notification center. The `NotificationRepository` provides methods to retrieve notifications for the current user:

```php
// Example of retrieving notifications
$notifications = $user->notifications()
    ->with('notification')
    ->latest()
    ->paginate($params['limit'] ?? 10);
```

### Email Notifications

If configured, notifications can also be sent via email using the `UserNotify` mailable class:

```php
Mail::queue(new UserNotify(
    $event->notificationData['user_emails'],
    $event->notificationData['subject'] ?? $event->notificationData['title'],
    $event->notificationData['templateName'],
    $event->notificationData['templateData']
));
```

Sources:
- `packages/Webkul/Notification/src/Repositories/NotificationRepository.php:23-40`
- `packages/Webkul/Notification/src/Mail/UserNotify.php:22-49`
- `packages/Webkul/Admin/src/Resources/views/emails/data-transfer/index.blade.php`

## Integration with Queue System

Many event listeners, especially those that perform time-consuming tasks like sending emails, implement the `ShouldQueue` interface to process events asynchronously:

```php
class NotificationListener implements ShouldQueue
{
    // Implementation details
}

class SendNotificationListener implements ShouldQueue
{
    // Implementation details
}
```

This ensures that the event processing doesn't block the main application thread, providing a better user experience.

Sources:
- `packages/Webkul/Notification/src/Listeners/NotificationListener.php:12`
- `packages/Webkul/Notification/src/Listeners/SendNotificationListener.php:15`

## Example Flow: Data Transfer Notifications

One of the primary uses of the event system is to notify users about data transfer operations:

```mermaid
flowchart TD
    subgraph "Import Process"
        direction TB
        I["Import Job"] --> IV["Import Validation"]
        IV --> IS["Import Started Event"]
        IS --> IP["Import Processing"]
        IP --> IC["Import Completed Event"]
        
        IC --> N["NotificationEvent"]
    end
    
    subgraph "Notification Processing"
        direction TB
        N --> NL["NotificationListener"]
        NL --> DB["Create Database Record"]
        NL --> EM["Send Email (if configured)"]
    end
    
    subgraph "User Interface"
        direction TB
        DB --> UI["Admin UI Notification"]
        EM --> EI["Email Inbox"]
    end
```

1. An import job is initiated by a user
2. The system validates the import and updates its state
3. Events are dispatched at key points (started, completed, etc.)
4. The `SendNotificationListener` creates `NotificationEvent` objects
5. The `NotificationListener` processes these events, creating database records and sending emails
6. Users receive notifications in the Admin UI and/or via email

Sources:
- `packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php:45-107`
- `packages/Webkul/DataTransfer/src/Helpers/Import.php:376-437`
- `packages/Webkul/Notification/src/Listeners/SendNotificationListener.php:26-58`

## Configuration

The notification system can be enabled or disabled through environment configuration:

```php
if (! env('NOTIFICATIONS_ENABLED', true)) {
    Log::info('Notifications are disabled. No notification sent.', ['event' => $event]);
    return;
}
```

Email notifications require proper mail configuration:

```php
$mailConfigured = Config::get('mail.default') &&
    Config::get('mail.mailers.smtp.host') &&
    Config::get('mail.mailers.smtp.port') &&
    Config::get('mail.mailers.smtp.username') &&
    Config::get('mail.mailers.smtp.password');
```

Sources:
- `packages/Webkul/Notification/src/Listeners/SendNotificationListener.php:28-38`

## Conclusion

UnoPim's event system provides a robust infrastructure for component communication and user notifications. By leveraging Laravel's event broadcasting capabilities, the system enables:

1. Loose coupling between components
2. Real-time user notifications
3. Asynchronous processing of events
4. Flexible notification delivery options

This architecture supports the system's requirements for monitoring long-running processes like data imports and exports, while maintaining responsiveness and providing users with important status updates.

---

# Page: ElasticSearch Integration

# ElasticSearch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/elasticsearch.php](config/elasticsearch.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php)
- [packages/Webkul/Core/src/ElasticSearch.php](packages/Webkul/Core/src/ElasticSearch.php)
- [packages/Webkul/DataGrid/src/DataGrid.php](packages/Webkul/DataGrid/src/DataGrid.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php](packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php](packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php](packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php)
- [packages/Webkul/ElasticSearch/src/Observers/Category.php](packages/Webkul/ElasticSearch/src/Observers/Category.php)
- [packages/Webkul/ElasticSearch/src/Observers/Product.php](packages/Webkul/ElasticSearch/src/Observers/Product.php)
- [packages/Webkul/Installer/src/Console/Commands/Installer.php](packages/Webkul/Installer/src/Console/Commands/Installer.php)

</details>



This document explains how UnoPim integrates with ElasticSearch to provide high-performance search capabilities for products and categories. It covers the configuration, indexing processes, observers for automatic updates, and how the Admin UI leverages ElasticSearch for efficient data retrieval.

For information about the overall system architecture, see [Architecture](#2). For details about DataGrids that use ElasticSearch, see [DataGrids](#4.2).

## Overview

UnoPim integrates ElasticSearch to enable fast and efficient searching, filtering, and sorting of product and category data in the administrative interface. ElasticSearch serves as a secondary database optimized for search operations, maintaining a synchronized copy of relevant product and category information.

### Key Features

- **High-performance search**: ElasticSearch provides significantly faster search results compared to direct database queries
- **Advanced filtering**: Complex filtering operations on product attributes
- **Automatic synchronization**: Changes to products and categories are automatically reflected in ElasticSearch indexes
- **Command-line tools**: Utilities for indexing, reindexing, and managing ElasticSearch data

### Integration Architecture

```mermaid
graph TD
    subgraph "Admin UI"
        prodGrid["ProductDataGrid"]
        catGrid["CategoryDataGrid"]
    end

    subgraph "ElasticSearch Integration"
        ESClient["ElasticSearch Client"]
        ESConfig["ElasticSearch Config"]
        indexers["Indexers"]
        observers["Observers"]
        commands["CLI Commands"]
    end

    subgraph "UnoPim Database"
        products[(Products)]
        categories[(Categories)]
    end

    subgraph "ElasticSearch Server"
        prodIndex[("unopim_products Index")]
        catIndex[("unopim_categories Index")]
    end

    prodGrid --> ESClient
    catGrid --> ESClient
    ESClient --> ESConfig
    ESClient --> prodIndex
    ESClient --> catIndex
    
    indexers --> ESClient
    observers --> ESClient
    commands --> ESClient
    
    products --> observers
    categories --> observers
    products --> indexers
    categories --> indexers
```

Sources: [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:254-343](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:161-218](), [packages/Webkul/Core/src/ElasticSearch.php:1-157]()

## Configuration

ElasticSearch integration can be enabled and configured using environment variables. During installation, UnoPim will prompt for ElasticSearch configuration details.

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| ELASTICSEARCH_ENABLED | Enable/disable ElasticSearch | false |
| ELASTICSEARCH_CONNECTION | Connection type (default, api, cloud) | default |
| ELASTICSEARCH_HOST | ElasticSearch server URL | http://localhost:9200 |
| ELASTICSEARCH_USER | Username for authentication | |
| ELASTICSEARCH_PASS | Password for authentication | |
| ELASTICSEARCH_API_KEY | API key for authentication | |
| ELASTICSEARCH_CLOUD_ID | Cloud ID for Elastic Cloud | |
| ELASTICSEARCH_INDEX_PREFIX | Prefix for index names | APP_NAME |

The configuration is defined in the ElasticSearch configuration file:

Sources: [config/elasticsearch.php:1-78](), [packages/Webkul/Installer/src/Console/Commands/Installer.php:326-376]()

### Connection Types

UnoPim supports three connection methods to ElasticSearch:

1. **Default Connection**: Basic username/password authentication
2. **API Key Connection**: Authentication using an API key
3. **Elastic Cloud Connection**: Connection to Elastic Cloud service

```mermaid
flowchart TD
    start["Connection Request"]
    getConfig["Get Connection Config"]
    
    subgraph "Connection Types"
        default["Default Connection\nwith username/password"]
        api["API Key Connection"]
        cloud["Elastic Cloud Connection"]
    end
    
    client["Build ElasticSearch Client"]
    testConn["Test Connection"]
    update["Update Index Settings"]
    return["Return Client Instance"]
    
    start --> getConfig
    getConfig --> default
    getConfig --> api
    getConfig --> cloud
    
    default --> client
    api --> client
    cloud --> client
    
    client --> update
    update --> testConn
    testConn --> return
```

Sources: [packages/Webkul/Core/src/ElasticSearch.php:28-82](), [packages/Webkul/Core/src/ElasticSearch.php:132-145]()

## Indexing Mechanism

### Indexers

UnoPim provides command-line tools to manage ElasticSearch indexes:

1. **ProductIndexer**: Indexes all products into ElasticSearch
2. **CategoryIndexer**: Indexes all categories into ElasticSearch
3. **Reindexer**: Clears and rebuilds ElasticSearch indexes

```mermaid
flowchart TD
    subgraph "CLI Commands"
        prodIndex["unopim:product:index"]
        catIndex["unopim:category:index"]
        clear["unopim:elastic:clear"]
    end
    
    subgraph "Indexer Process"
        check["Check if ES is enabled"]
        getPrefix["Get index prefix"]
        fetch["Fetch data from database"]
        create["Create index if not exists"]
        process["Process in batches"]
        bulk["Bulk index to ElasticSearch"]
        clean["Remove stale entries"]
    end
    
    subgraph "ElasticSearch"
        prodIdx[("unopim_products")]
        catIdx[("unopim_categories")]
    end
    
    prodIndex --> check
    catIndex --> check
    clear --> check
    
    check --> getPrefix
    getPrefix --> fetch
    fetch --> create
    create --> process
    process --> bulk
    bulk --> clean
    
    bulk --> prodIdx
    bulk --> catIdx
    clean --> prodIdx
    clean --> catIdx
```

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php:26-193](), [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php:26-183](), [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php:10-86]()

### Automatic Synchronization

UnoPim maintains ElasticSearch indexes in sync with the database using observers. When products or categories are created, updated, or deleted, the corresponding ElasticSearch indexes are automatically updated.

```mermaid
sequenceDiagram
    participant DB as Database
    participant Observer as ElasticSearch Observer
    participant ES as ElasticSearch

    Note over Observer: Attached to Model Events
    
    DB->>Observer: Model Created
    Observer->>ES: Index Document
    
    DB->>Observer: Model Updated
    Observer->>ES: Update Document
    
    DB->>Observer: Model Deleted
    Observer->>ES: Delete Document
```

Sources: [packages/Webkul/ElasticSearch/src/Observers/Product.php:10-77](), [packages/Webkul/ElasticSearch/src/Observers/Category.php:10-73]()

### Index Structure

The ProductIndexer defines the mapping structure for the product index with properties for product attributes, including dynamic templates for handling varied data types.

For products, some key fields include:
- id
- sku (with sku_normalizer)
- attribute_family_id
- status
- type
- values (with nested fields)

The index also includes special analyzers and normalizers for improved search capabilities:
- sku_normalizer
- string_normalizer
- newline_remover

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php:260-402]()

## Admin UI Integration

### DataGrid ElasticSearch Integration

The UnoPim DataGrid components leverage ElasticSearch for efficient data retrieval, filtering, and sorting in the admin interface. Both ProductDataGrid and CategoryDataGrid check if ElasticSearch is enabled and use it when available, falling back to database queries otherwise.

```mermaid
flowchart TD
    request["DataGrid Request"]
    check["Check if ES is enabled"]
    
    subgraph "ElasticSearch Flow"
        esParams["Build ES Query"]
        esFilters["Apply Filters"]
        esSort["Apply Sorting"]
        esSearch["Execute ES Search"]
        esIds["Extract Document IDs"]
    end
    
    subgraph "Database Flow"
        dbQuery["Build DB Query"]
        dbFilters["Apply Filters"]
        dbSort["Apply Sorting"]
    end
    
    dbFetch["Fetch from Database\nusing IDs from ES"]
    paginate["Create Paginator"]
    response["Format Response"]
    
    request --> check
    
    check -->|ES Enabled| esParams
    check -->|ES Disabled| dbQuery
    
    esParams --> esFilters
    esFilters --> esSort
    esSort --> esSearch
    esSearch --> esIds
    esIds --> dbFetch
    
    dbQuery --> dbFilters
    dbFilters --> dbSort
    dbSort --> paginate
    
    dbFetch --> paginate
    paginate --> response
```

Sources: [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:253-343](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:161-219]()

### Search and Filter Process

The DataGrid components process search and filter requests differently when ElasticSearch is enabled:

1. Request parameters are validated
2. ElasticSearch query is built with filters and sort criteria
3. Results are fetched from ElasticSearch, returning document IDs
4. Database records are fetched using the IDs from ElasticSearch
5. Results are paginated and returned to the UI

This approach allows for fast search using ElasticSearch while still returning complete data records from the database.

For example, the ProductDataGrid processes filters like this:

```mermaid
flowchart TD
    filters["Filter Parameters"]
    process["ProcessRequest Method"]
    
    subgraph "ElasticSearch Query Building"
        getFilters["getElasticFilters Method"]
        parseFilter["Parse Each Filter"]
        buildQuery["Build Filter Query"]
        
        subgraph "Filter Types"
            productId["Product ID Filter"]
            attrFamily["Attribute Family Filter"]
            sku["SKU Filter"]
            name["Name Filter"]
            other["Other Filters"]
        end
    end
    
    executeQuery["Execute ElasticSearch Query"]
    getIds["Extract Document IDs"]
    dbQuery["Query Database with IDs"]
    
    filters --> process
    process --> getFilters
    getFilters --> parseFilter
    parseFilter --> buildQuery
    
    buildQuery --> productId
    buildQuery --> attrFamily
    buildQuery --> sku
    buildQuery --> name
    buildQuery --> other
    
    productId & attrFamily & sku & name & other --> executeQuery
    executeQuery --> getIds
    getIds --> dbQuery
```

Sources: [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:349-419](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:224-309]()

## Installation and Setup

ElasticSearch integration is set up during the UnoPim installation process. The installer:

1. Prompts for ElasticSearch configuration details
2. Tests the ElasticSearch connection
3. Clears any existing indexes
4. Creates indexes for products and categories
5. Performs initial indexing of data

```mermaid
sequenceDiagram
    participant User
    participant Installer as Installer Command
    participant Config as ElasticSearch Config
    participant ES as ElasticSearch
    
    User->>Installer: Run unopim:install
    Installer->>User: Prompt for ES details
    User->>Installer: Provide configuration
    Installer->>Config: Update config
    
    Installer->>ES: Test connection
    ES->>Installer: Connection successful
    
    Installer->>ES: Clear indexes
    Installer->>ES: Create indexes
    Installer->>ES: Index categories
    Installer->>ES: Index products
    
    Installer->>User: Installation complete
```

Sources: [packages/Webkul/Installer/src/Console/Commands/Installer.php:110-144](), [packages/Webkul/Installer/src/Console/Commands/Installer.php:325-376]()

## Technical Details

### ElasticSearch Client

The core `ElasticSearch` class provides a wrapper around the ElasticSearch PHP client, managing connections and providing a convenient interface for the rest of the application to interact with ElasticSearch.

Key features:
- Connection management based on configuration
- Authentication handling
- Index settings management
- Connection testing

Sources: [packages/Webkul/Core/src/ElasticSearch.php:10-156]()

### Index Management Commands

| Command | Description |
|---------|-------------|
| `unopim:elastic:clear` | Clears all ElasticSearch indexes for the project |
| `unopim:product:index` | Indexes all products into ElasticSearch |
| `unopim:category:index` | Indexes all categories into ElasticSearch |

These commands can be used for maintenance, troubleshooting, or initial setup of the ElasticSearch integration.

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php:11-86](), [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php:17-403](), [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php:17-251]()

### Fallback Mechanism

Both ProductDataGrid and CategoryDataGrid include a fallback mechanism to use standard database queries when:
- ElasticSearch is disabled
- The ElasticSearch index is not found
- There's an ElasticSearch error

This ensures the application remains functional even if the ElasticSearch service is unavailable.

Sources: [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:254-343](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:161-218]()

## Performance Considerations

ElasticSearch integration significantly improves the performance of search and filtering operations in the admin interface, especially for large datasets. Some performance optimizations include:

1. **Batch Processing**: Both indexers process data in batches to avoid memory issues with large datasets
2. **Index Settings**: The `max_result_window` is configured to handle large result sets
3. **Field Normalization**: Special normalizers improve search efficiency
4. **Selective Indexing**: Only changed records are updated in the index, reducing processing overhead

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php:15-193](), [packages/Webkul/Core/src/ElasticSearch.php:84-103]()

---

# Page: Indexers

# Indexers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/elasticsearch.php](config/elasticsearch.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php)
- [packages/Webkul/Core/src/ElasticSearch.php](packages/Webkul/Core/src/ElasticSearch.php)
- [packages/Webkul/DataGrid/src/DataGrid.php](packages/Webkul/DataGrid/src/DataGrid.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php](packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php](packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php](packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php)
- [packages/Webkul/ElasticSearch/src/Observers/Category.php](packages/Webkul/ElasticSearch/src/Observers/Category.php)
- [packages/Webkul/ElasticSearch/src/Observers/Product.php](packages/Webkul/ElasticSearch/src/Observers/Product.php)
- [packages/Webkul/Installer/src/Console/Commands/Installer.php](packages/Webkul/Installer/src/Console/Commands/Installer.php)

</details>



Indexers in the UnoPim system are responsible for creating, updating, and managing ElasticSearch indices for products and categories. They provide the foundation for fast and efficient searching, filtering, and sorting capabilities in the Admin interface. For information about how database changes are automatically reflected in ElasticSearch, see [Observers](#3.2).

## Purpose and Overview

The UnoPim ElasticSearch indexers serve several critical functions:

1. Creating and configuring ElasticSearch indices with appropriate mappings and settings
2. Populating indices with data from the database
3. Supporting efficient search and filtering in admin data grids
4. Maintaining data synchronization between the database and ElasticSearch
5. Cleaning up stale entries that exist in ElasticSearch but not in the database

```mermaid
graph TD
    subgraph "Indexing System"
        ProdIdx["ProductIndexer"]
        CatIdx["CategoryIndexer"]
        Reindexer["Reindexer"]
    end

    subgraph "Data Sources"
        ProdDB[("Products DB")]
        CatDB[("Categories DB")]
    end

    subgraph "ElasticSearch"
        ProdIndex["products_index"]
        CatIndex["categories_index"]
    end

    subgraph "Admin Interface"
        ProdGrid["ProductDataGrid"]
        CatGrid["CategoryDataGrid"]
    end

    ProdIdx --> ProdDB
    ProdIdx --> ProdIndex
    CatIdx --> CatDB
    CatIdx --> CatIndex
    Reindexer --> ProdIndex
    Reindexer --> CatIndex
    
    ProdGrid --> ProdIndex
    CatGrid --> CatIndex
```

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php](), [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php](), [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php]()

## Indexer Components

The indexing system consists of three main components:

1. **ProductIndexer**: Indexes product data into ElasticSearch
2. **CategoryIndexer**: Indexes category data into ElasticSearch
3. **Reindexer**: Clears existing indices to allow rebuilding from scratch

### ProductIndexer

The `ProductIndexer` is a console command that indexes all products from the database into ElasticSearch. It handles the creation of the index with the appropriate mapping if it doesn't exist, batched processing of products, and cleanup of stale entries.

Key features:
- Processes products in batches (10,000 by default)
- Updates only products that have changed since last indexing
- Removes products from ElasticSearch that no longer exist in the database
- Configures appropriate mappings for product attributes

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php]()

### CategoryIndexer

Similar to the `ProductIndexer`, the `CategoryIndexer` handles the indexing of categories into ElasticSearch. It follows the same pattern of batched processing, selective updates, and cleanup of stale entries.

Key features:
- Processes all categories from the database
- Updates only categories that have changed
- Removes categories from ElasticSearch that no longer exist in the database

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php]()

### Reindexer

The `Reindexer` is a utility command that clears all indices for the current project. This is useful when you want to rebuild indices from scratch or resolve inconsistencies.

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php]()

## Index Structure and Mapping

The indexers define specific mappings for ElasticSearch indices to ensure efficient searching and filtering.

### Product Index Mapping

The product index includes mappings for:
- Basic product fields (id, sku, status, type, updated_at, etc.)
- Attribute family information
- Values specific to different locales and channels
- Text normalization for efficient searching

```mermaid
graph TD
    subgraph "Product Index Mapping"
        Basic["Basic Fields<br>id, sku, status, type"]
        AF["Attribute Family<br>id, code, name"]
        Values["Product Values"]
        
        Values --> Common["Common Values"]
        Values --> Locale["Locale-Specific Values"]
        Values --> Channel["Channel-Specific Values"]
        Values --> ChanLoc["Channel-Locale-Specific Values"]
    end
```

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php:260-372]()

## Indexer Commands

The indexers are implemented as Artisan commands that can be run from the command line:

1. **Index Products**:
   ```bash
   php artisan unopim:product:index
   ```

2. **Index Categories**:
   ```bash
   php artisan unopim:category:index
   ```

3. **Clear All Indices**:
   ```bash
   php artisan unopim:elastic:clear
   ```

These commands are also run automatically during system installation to ensure that ElasticSearch is properly configured and populated with initial data.

Sources: [packages/Webkul/Installer/src/Console/Commands/Installer.php:135-144]()

## Integration with DataGrids

The ElasticSearch indices are primarily used by the DataGrid components in the Admin interface. The `ProductDataGrid` and `CategoryDataGrid` classes handle the construction of ElasticSearch queries based on user filtering, searching, and sorting actions.

### How DataGrids Use ElasticSearch

When ElasticSearch is enabled, the DataGrids:
1. Convert user filters into ElasticSearch queries
2. Execute the queries against ElasticSearch
3. Retrieve a list of matching IDs
4. Fetch the complete records from the database using those IDs
5. Apply any additional processing and formatting
6. Return the results for display

```mermaid
sequenceDiagram
    participant A as "Admin UI"
    participant DG as "DataGrid"
    participant ES as "ElasticSearch"
    participant DB as "Database"

    A->>DG: Request data with filters/sort
    activate DG
    DG->>ES: Construct and execute query
    activate ES
    ES-->>DG: Return matching IDs
    deactivate ES
    DG->>DB: Fetch full records by IDs
    activate DB
    DB-->>DG: Return complete records
    deactivate DB
    DG->>DG: Format and process data
    DG-->>A: Return formatted results
    deactivate DG
```

Sources: [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:252-344](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:161-218]()

## ElasticSearch Configuration

The ElasticSearch integration in UnoPim is highly configurable through the `.env` file and the `elasticsearch.php` configuration file.

Key configuration options:

| Option | Purpose | Default |
|--------|---------|---------|
| `ELASTICSEARCH_ENABLED` | Enable/disable ElasticSearch integration | `false` |
| `ELASTICSEARCH_CONNECTION` | Connection type (default, api, cloud) | `default` |
| `ELASTICSEARCH_HOST` | ElasticSearch server host | `http://localhost:9200` |
| `ELASTICSEARCH_USER` | Username for authentication | `null` |
| `ELASTICSEARCH_PASS` | Password for authentication | `null` |
| `ELASTICSEARCH_API_KEY` | API key for authentication | `null` |
| `ELASTICSEARCH_CLOUD_ID` | Elastic Cloud ID | `null` |
| `ELASTICSEARCH_INDEX_PREFIX` | Prefix for index names | APP_NAME |

These options can be set during the installation process or modified later in the `.env` file.

Sources: [config/elasticsearch.php](), [packages/Webkul/Installer/src/Console/Commands/Installer.php:326-376]()

## Indexing Process in Detail

The indexing process follows a specific workflow to efficiently update ElasticSearch indices:

```mermaid
flowchart TD
    Start["Start Indexing"] --> CheckES{"ElasticSearch<br>Enabled?"}
    CheckES -->|No| End["Exit"]
    CheckES -->|Yes| FetchData["Fetch Data from Database"]
    FetchData --> CheckIndex{"Index<br>Exists?"}
    CheckIndex -->|No| CreateIndex["Create Index with Mapping"]
    CheckIndex -->|Yes| CompareData["Compare with Existing Data"]
    CreateIndex --> ProcessBatch["Process Data in Batches"]
    CompareData --> ProcessBatch
    ProcessBatch --> UpdateIndex["Update Changed Records"]
    UpdateIndex --> CheckStale["Check for Stale Records"]
    CheckStale --> DeleteStale["Delete Stale Records"]
    DeleteStale --> End
```

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php:26-193](), [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php:26-182]()

### Batch Processing

To efficiently process large datasets, the indexers use batch processing with a default batch size of 10,000 records. This approach:

1. Reduces memory usage
2. Improves performance
3. Allows for better error handling

The batch size is defined as a constant in each indexer:

```php
const BATCH_SIZE = 10000;
```

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php:15](), [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php:15]()

## Index Maintenance

The indexers also handle maintenance tasks to ensure data consistency:

1. **Index Creation**: If an index doesn't exist, it's created with the proper mapping and settings
2. **Selective Updates**: Only records that have changed are updated in ElasticSearch
3. **Stale Record Cleanup**: Records that exist in ElasticSearch but not in the database are removed

The comparison between database and ElasticSearch is based on the `updated_at` timestamp:

```php
if (
    (
        isset($elasticProduct[$productId]) 
        && $elasticProduct[$productId] != Carbon::parse($product->updated_at)->setTimezone('UTC')->format('Y-m-d\TH:i:s.u\Z')
    )
    || ! isset($elasticProduct[$productId])
) {
    // Update the record in ElasticSearch
}
```

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php:100-107]()

## Conclusion

The Indexers in UnoPim provide a robust foundation for ElasticSearch integration, enabling efficient searching, filtering, and sorting in the Admin interface. They handle the complexities of creating indices with appropriate mappings, populating them with data, and maintaining synchronization with the database.

By using batch processing, selective updates, and stale record cleanup, the indexers ensure optimal performance and data consistency. Combined with the Observers system (covered in [Observers](#3.2)), they provide a complete solution for keeping ElasticSearch in sync with the database.

---

# Page: Observers

# Observers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/elasticsearch.php](config/elasticsearch.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php)
- [packages/Webkul/Core/src/ElasticSearch.php](packages/Webkul/Core/src/ElasticSearch.php)
- [packages/Webkul/DataGrid/src/DataGrid.php](packages/Webkul/DataGrid/src/DataGrid.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php](packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php](packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php](packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php)
- [packages/Webkul/ElasticSearch/src/Observers/Category.php](packages/Webkul/ElasticSearch/src/Observers/Category.php)
- [packages/Webkul/ElasticSearch/src/Observers/Product.php](packages/Webkul/ElasticSearch/src/Observers/Product.php)
- [packages/Webkul/Installer/src/Console/Commands/Installer.php](packages/Webkul/Installer/src/Console/Commands/Installer.php)

</details>



This document details how UnoPim implements and uses observers to automatically maintain synchronization between the database and ElasticSearch. Observers monitor database changes to products and categories, ensuring the search index stays up-to-date with minimal manual intervention.

For information about the indexing process itself, see [Indexers](#3.1).

## Overview of the Observer Pattern in UnoPim

The observer pattern in UnoPim monitors model events (create, update, delete) and executes corresponding actions in ElasticSearch. This ensures search results reflect the current state of the database at all times.

```mermaid
flowchart TD
    subgraph "Database Events"
        Create["Create Event"]
        Update["Update Event"]
        Delete["Delete Event"]
    end

    subgraph "Observers"
        PO["Product\nObserver"]
        CO["Category\nObserver"]
    end

    subgraph "ElasticSearch"
        Index["Indexing Operations"]
        Delete2["Delete Operations"]
    end

    Create --> PO & CO
    Update --> PO & CO
    Delete --> PO & CO
    
    PO --> Index
    PO --> Delete2
    CO --> Index
    CO --> Delete2
```

Sources: [packages/Webkul/ElasticSearch/src/Observers/Product.php](), [packages/Webkul/ElasticSearch/src/Observers/Category.php]()

## Product Observer

The Product Observer monitors all product model events and performs corresponding operations in ElasticSearch:

1. **Created Event**: When a new product is created in the database, the observer indexes it in ElasticSearch
2. **Updated Event**: When a product is updated, the observer updates its corresponding document in ElasticSearch
3. **Deleted Event**: When a product is deleted, the observer removes it from the ElasticSearch index

```mermaid
classDiagram
    class Product {
        +created(Products $product)
        +updated(Products $product)
        +deleted(Products $product)
        -indexPrefix: string
    }

    note for Product "Observer that syncs product\ndata with ElasticSearch"
```

The Product Observer checks if ElasticSearch is enabled before performing any operations, making it safe to use even when ElasticSearch is disabled.

### Implementation Details

The Product Observer is registered in the application's service provider, listening for events on the `Webkul\Product\Models\Product` model. When events occur:

1. For creation and updates, it converts the product model to an array and indexes it in ElasticSearch
2. For deletions, it removes the corresponding document from ElasticSearch using the product ID
3. All operations are wrapped in try-catch blocks to handle ElasticSearch exceptions gracefully

Sources: [packages/Webkul/ElasticSearch/src/Observers/Product.php]()

## Category Observer

Similar to the Product Observer, the Category Observer monitors all category model events:

1. **Created Event**: Indexes new categories in ElasticSearch
2. **Updated Event**: Updates existing category documents in ElasticSearch
3. **Deleted Event**: Removes categories from the ElasticSearch index

```mermaid
classDiagram
    class Category {
        +created(Categories $category)
        +updated(Categories $category)
        +deleted(Categories $category)
        -indexPrefix: string
    }

    note for Category "Observer that syncs category\ndata with ElasticSearch"
```

The Category Observer also checks if ElasticSearch is enabled before performing any operations.

### Implementation Details

The Category Observer listens for events on the `Webkul\Category\Models\Category` model and:

1. Indexes the entire category data as a document in ElasticSearch for creation and updates
2. Removes the document from ElasticSearch when a category is deleted
3. Handles ElasticSearch exceptions with logging for troubleshooting

Sources: [packages/Webkul/ElasticSearch/src/Observers/Category.php]()

## Observer Integration with DataGrids

Observers play a crucial role in ensuring that the DataGrid components in the admin interface have accurate, up-to-date search results. The `ProductDataGrid` and `CategoryDataGrid` classes use ElasticSearch for efficient searching, filtering, and sorting.

```mermaid
flowchart LR
    subgraph "Admin UI"
        ProdGrid["ProductDataGrid"]
        CatGrid["CategoryDataGrid"]
    end

    subgraph "Database"
        ProdDB[(Products)]
        CatDB[(Categories)]
    end

    subgraph "Observers"
        ProdObs["Product\nObserver"]
        CatObs["Category\nObserver"]
    end

    subgraph "ElasticSearch"
        ES[("ElasticSearch\nIndices")]
    end

    ProdDB -- "Create/Update/Delete" --> ProdObs
    CatDB -- "Create/Update/Delete" --> CatObs
    
    ProdObs --> ES
    CatObs --> ES
    
    ProdGrid --> ES
    CatGrid --> ES
```

Sources: [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php]()

## ElasticSearch Configuration and Integration

### Configuration

The observers use the ElasticSearch configuration from `config/elasticsearch.php`, with these key settings:

- `enabled`: Determines whether ElasticSearch integration is active
- `prefix`: Used to namespace indices for multi-tenant environments or separate environments
- `connection`: The type of connection to use (default, api, cloud)

If ElasticSearch is disabled, the observers will not perform any operations, allowing the application to function without ElasticSearch.

### Index Naming Convention

The observers use a specific naming convention for indices:

- Products: `{prefix}_products`
- Categories: `{prefix}_categories`

Where `{prefix}` is the value from the configuration, defaulting to the application name.

Sources: [config/elasticsearch.php](), [packages/Webkul/ElasticSearch/src/Observers/Product.php:17-22](), [packages/Webkul/ElasticSearch/src/Observers/Category.php:17-22]()

## Full Indexing Process

While observers handle real-time synchronization, the system also provides commands for full indexing and reindexing:

```mermaid
flowchart TD
    subgraph "CLI Commands"
        PI["unopim:product:index"]
        CI["unopim:category:index"]
        RI["unopim:elastic:clear"]
    end

    subgraph "Database"
        ProdDB[(Products)]
        CatDB[(Categories)]
    end

    subgraph "ElasticSearch"
        ProdIndex["Product\nIndices"]
        CatIndex["Category\nIndices"]
    end

    PI --> ProdDB
    PI --> ProdIndex
    
    CI --> CatDB
    CI --> CatIndex
    
    RI --> ProdIndex
    RI --> CatIndex
    
    subgraph "Installation"
        Install["unopim:install"]
    end
    
    Install --> PI
    Install --> CI
    Install --> RI
```

These commands are used during:

1. **Initial Setup**: During installation, all products and categories are indexed
2. **Data Recovery**: After data migrations or imports
3. **Index Corruption**: To rebuild indices if they become corrupted

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php](), [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php](), [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php](), [packages/Webkul/Installer/src/Console/Commands/Installer.php]()

## Complete Observer System Architecture

The following diagram illustrates the complete architecture of the observer system and its integration with ElasticSearch:

```mermaid
graph TD
    subgraph "Model Layer"
        ProductModel["Webkul\Product\Models\Product"]
        CategoryModel["Webkul\Category\Models\Category"]
    end

    subgraph "Observer Layer"
        ProductObserver["Webkul\ElasticSearch\Observers\Product"]
        CategoryObserver["Webkul\ElasticSearch\Observers\Category"]
    end

    subgraph "ElasticSearch Service"
        ESClient["Webkul\Core\ElasticSearch"]
        ESFacade["Webkul\Core\Facades\ElasticSearch"]
    end

    subgraph "Command Layer"
        ProdIndexer["ProductIndexer"]
        CatIndexer["CategoryIndexer"]
        Reindexer["Reindexer"]
    end

    subgraph "Admin UI"
        ProdDataGrid["ProductDataGrid"]
        CatDataGrid["CategoryDataGrid"]
    end

    ProductModel -- "created()" --> ProductObserver
    ProductModel -- "updated()" --> ProductObserver
    ProductModel -- "deleted()" --> ProductObserver
    
    CategoryModel -- "created()" --> CategoryObserver
    CategoryModel -- "updated()" --> CategoryObserver
    CategoryModel -- "deleted()" --> CategoryObserver
    
    ProductObserver --> ESFacade
    CategoryObserver --> ESFacade
    
    ESFacade --> ESClient
    
    ProdIndexer --> ESFacade
    CatIndexer --> ESFacade
    Reindexer --> ESFacade
    
    ProdDataGrid --> ESFacade
    CatDataGrid --> ESFacade
    
    ESClient -- "API" --> ElasticSearchServer["External ElasticSearch Server"]
```

Sources: [packages/Webkul/ElasticSearch/src/Observers/Product.php](), [packages/Webkul/ElasticSearch/src/Observers/Category.php](), [packages/Webkul/Core/src/ElasticSearch.php](), [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php]()

## Error Handling

The observers implement robust error handling to prevent application failures when ElasticSearch operations fail:

1. **Exception Catching**: All ElasticSearch operations are wrapped in try-catch blocks
2. **Structured Logging**: Exceptions are logged with context for troubleshooting
3. **Graceful Degradation**: The application continues functioning even if ElasticSearch operations fail

```mermaid
flowchart TD
    Start["Observer Event"]
    CheckEnabled{"ElasticSearch\nEnabled?"}
    ESOperation["Perform\nElasticSearch\nOperation"]
    Success["Log Success"]
    Error["Log Error"]
    End["End Process"]
    
    Start --> CheckEnabled
    CheckEnabled -- "Yes" --> ESOperation
    CheckEnabled -- "No" --> End
    
    ESOperation -- "Success" --> Success
    ESOperation -- "Exception" --> Error
    
    Success --> End
    Error --> End
```

Sources: [packages/Webkul/ElasticSearch/src/Observers/Product.php:37-41](), [packages/Webkul/ElasticSearch/src/Observers/Product.php:54-58](), [packages/Webkul/ElasticSearch/src/Observers/Product.php:70-74]()

## Integration with Admin DataGrids

The observers ensure that the DataGrids in the admin UI have accurate data. When ElasticSearch is enabled, the DataGrids use it for:

1. **Searching**: Fast full-text search across products and categories
2. **Filtering**: Efficient filtering by various attributes
3. **Sorting**: Fast sorting of results

DataGrids fall back to database queries when ElasticSearch is disabled or encounters errors.

| DataGrid Component | ElasticSearch Integration |
|-------------------|---------------------------|
| ProductDataGrid   | Uses ElasticSearch for searching, filtering, and sorting products |
| CategoryDataGrid  | Uses ElasticSearch for searching, filtering, and sorting categories |

Sources: [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:253-343](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:161-218]()

## Conclusion

The Observer pattern in UnoPim provides real-time synchronization between the database and ElasticSearch, ensuring that search results always reflect the current state of products and categories. This implementation offers several benefits:

1. **Real-time Updates**: Changes to products and categories are immediately reflected in search results
2. **Decoupled Architecture**: The core application logic remains separated from search functionality
3. **Graceful Degradation**: The application functions even when ElasticSearch is unavailable
4. **Simplified Search Implementation**: Admin UI components can leverage ElasticSearch without complex integration code

Understanding how observers work is essential for developers working with product and category data, as it ensures that changes are properly propagated to the search system.

---

# Page: Admin Interface

# Admin Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/NotificationController.php](packages/Webkul/Admin/src/Http/Controllers/NotificationController.php)
- [packages/Webkul/Admin/src/Resources/assets/css/app.css](packages/Webkul/Admin/src/Resources/assets/css/app.css)
- [packages/Webkul/Admin/src/Resources/assets/js/plugins/tribute.js](packages/Webkul/Admin/src/Resources/assets/js/plugins/tribute.js)
- [packages/Webkul/Admin/src/Resources/lang/ar_AE/app.php](packages/Webkul/Admin/src/Resources/lang/ar_AE/app.php)
- [packages/Webkul/Admin/src/Resources/lang/de_DE/app.php](packages/Webkul/Admin/src/Resources/lang/de_DE/app.php)
- [packages/Webkul/Admin/src/Resources/lang/en_US/app.php](packages/Webkul/Admin/src/Resources/lang/en_US/app.php)
- [packages/Webkul/Admin/src/Resources/lang/es_ES/app.php](packages/Webkul/Admin/src/Resources/lang/es_ES/app.php)
- [packages/Webkul/Admin/src/Resources/lang/fr_FR/app.php](packages/Webkul/Admin/src/Resources/lang/fr_FR/app.php)
- [packages/Webkul/Admin/src/Resources/lang/hi_IN/app.php](packages/Webkul/Admin/src/Resources/lang/hi_IN/app.php)
- [packages/Webkul/Admin/src/Resources/lang/id_ID/app.php](packages/Webkul/Admin/src/Resources/lang/id_ID/app.php)
- [packages/Webkul/Admin/src/Resources/lang/ja_JP/app.php](packages/Webkul/Admin/src/Resources/lang/ja_JP/app.php)
- [packages/Webkul/Admin/src/Resources/lang/mn_MN/app.php](packages/Webkul/Admin/src/Resources/lang/mn_MN/app.php)
- [packages/Webkul/Admin/src/Resources/lang/nl_NL/app.php](packages/Webkul/Admin/src/Resources/lang/nl_NL/app.php)
- [packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php](packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/notifications/index.blade.php](packages/Webkul/Admin/src/Resources/views/notifications/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/users/reset-password/create.blade.php](packages/Webkul/Admin/src/Resources/views/users/reset-password/create.blade.php)
- [packages/Webkul/Admin/src/Routes/notification-routes.php](packages/Webkul/Admin/src/Routes/notification-routes.php)
- [packages/Webkul/Notification/src/Events/CreateNotification.php](packages/Webkul/Notification/src/Events/CreateNotification.php)
- [public/themes/admin/default/build/assets/app-45486464.js](public/themes/admin/default/build/assets/app-45486464.js)
- [public/themes/admin/default/build/assets/app-aeb73760.css](public/themes/admin/default/build/assets/app-aeb73760.css)
- [public/themes/admin/default/build/manifest.json](public/themes/admin/default/build/manifest.json)

</details>



The Admin Interface in UnoPim is the primary web-based control panel that enables users to manage product information, categories, attributes, and other PIM (Product Information Management) data. This document provides a comprehensive overview of the Admin Interface, including its structure, components, and key functionalities.

For information about the API used for programmatic access to the system, see [API](#8).

## Overview

The Admin Interface serves as the central management console for UnoPim, providing a user-friendly environment for catalog management tasks. It includes:

- Authentication system with secure login and password recovery
- Multi-language support with localization capabilities
- Responsive dashboard with system overview metrics
- Comprehensive notification system
- Dark/light theme support
- Modular design with reusable components

Sources:
- [packages/Webkul/Admin/src/Resources/lang/en_US/app.php:1-1463]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:1-177]()

## Interface Layout

The Admin Interface follows a clean, modern layout with several key structural elements:

```mermaid
graph TD
    subgraph "Admin UI Layout"
        AdminUI["Admin Interface"]
        Header["Header Component"]
        Sidebar["Sidebar Navigation"]
        Content["Content Area"]
        
        AdminUI --> Header
        AdminUI --> Sidebar
        AdminUI --> Content
    end
    
    subgraph "Header Elements"
        Header --> Logo["Logo/Brand"]
        Header --> DarkMode["Dark Mode Toggle"]
        Header --> Notif["Notifications"]
        Header --> Profile["Admin Profile"]
    end
    
    subgraph "Sidebar Elements"
        Sidebar --> MenuItems["Dynamic Menu Items"]
    end
    
    subgraph "Content Area"
        Content --> PageTitle["Page Title & Controls"]
        Content --> MainContent["Main Content (DataGrids, Forms, etc.)"]
    end
```

The header contains the system logo, dark mode toggle, notifications icon, and user profile dropdown. The sidebar provides navigation through the system, while the content area displays the active module's interface.

Sources:
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:5-114]()
- [packages/Webkul/Admin/src/Resources/assets/css/app.css:1-105]()

## Authentication System

The Admin Interface implements a secure authentication system with the following features:

```mermaid
sequenceDiagram
    participant User
    participant LoginPage as "Login Page"
    participant AuthSystem as "Authentication System"
    participant ResetFlow as "Password Reset Flow"
    
    User->>LoginPage: Enter credentials
    LoginPage->>AuthSystem: Process login
    
    alt Valid Credentials
        AuthSystem->>User: Create session & redirect to dashboard
    else Invalid Credentials
        AuthSystem->>LoginPage: Display error message
    end
    
    User->>LoginPage: Click "Forget Password"
    LoginPage->>ResetFlow: Request password reset
    ResetFlow->>User: Send reset email with token
    User->>ResetFlow: Access reset page with token
    User->>ResetFlow: Submit new password
    ResetFlow->>AuthSystem: Update credentials
    AuthSystem->>LoginPage: Redirect to login
```

The system includes:
- Login with email/password
- Password recovery via email
- Password reset functionality
- Session management
- Error handling and validation

Sources:
- [packages/Webkul/Admin/src/Resources/lang/en_US/app.php:4-40]()
- [packages/Webkul/Admin/src/Resources/views/users/reset-password/create.blade.php:1-84]()

## Header Component

The header component provides essential global functionality and navigation tools:

### Logo and Branding
The system logo appears in the top-left corner and links to the dashboard. It dynamically changes between light and dark mode versions based on the user's theme preference.

### Dark Mode Toggle
Users can switch between light and dark themes using the toggle button, which updates the UI colors and swaps icons appropriately.

### Notification System
The notification icon displays unread notification count and opens a dropdown with recent notifications when clicked.

### User Profile
The profile section shows the user's avatar (or initial letter if no image is set) and provides access to account settings and logout functions.

Sources:
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:5-114]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:179-376]()

## Notification System

The notification system provides real-time alerts and updates to administrators:

```mermaid
graph TD
    subgraph "Notification Components"
        NotifIcon["Notification Icon"]
        NotifDropdown["Notification Dropdown"]
        NotifPage["Notifications Page"]
        NotifController["NotificationController"]
        NotifRepo["NotificationRepository"]
        NotifDB[(Database)]
        NotifEvents["Notification Events"]
    end
    
    NotifIcon -->|"Click"| NotifDropdown
    NotifDropdown -->|"View All"| NotifPage
    NotifDropdown -->|"Mark as Read"| NotifController
    NotifPage -->|"AJAX Requests"| NotifController
    
    NotifController -->|"getNotifications()"| NotifRepo
    NotifController -->|"readAllNotifications()"| NotifRepo
    NotifController -->|"viewedNotifications(id)"| NotifRepo
    
    NotifRepo --> NotifDB
    NotifEvents -->|"CreateNotification"| NotifDB
```

Key notification system features:
- Real-time notification counter
- List of recent notifications with timestamp
- Mark single notification as read
- Mark all notifications as read
- Notification detail view with routing to relevant sections
- AJAX-based updates without page reload

Sources:
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:181-258]()
- [packages/Webkul/Admin/src/Resources/views/notifications/index.blade.php:1-84]()
- [packages/Webkul/Admin/src/Http/Controllers/NotificationController.php:1-119]()
- [packages/Webkul/Admin/src/Routes/notification-routes.php:1-20]()
- [packages/Webkul/Notification/src/Events/CreateNotification.php:1-47]()

## Internationalization

The Admin Interface supports multiple languages with a comprehensive localization system:

```mermaid
graph LR
    subgraph "Localization Architecture"
        User["User"]
        LangSetting["UI Locale Setting"]
        LangFiles["Language Files"]
        UI["Admin Interface"]
    end
    
    User -->|"Set Preference"| LangSetting
    LangSetting -->|"Load Translation"| LangFiles
    LangFiles -->|"Render Text"| UI
    
    subgraph "Supported Languages"
        EN["English (en_US)"]
        ZH["Chinese (zh_CN)"]
        FR["French (fr_FR)"]
        DE["German (de_DE)"]
        ES["Spanish (es_ES)"]
        ID["Indonesian (id_ID)"]
        JP["Japanese (ja_JP)"]
        NL["Dutch (nl_NL)"]
        MN["Mongolian (mn_MN)"]
        AR["Arabic (ar_AE)"]
        HI["Hindi (hi_IN)"]
    end
```

The system supports:
- Multiple languages through language files
- User-selectable UI locale preference
- Translations for all UI elements
- Right-to-left (RTL) support for languages like Arabic

Sources:
- [packages/Webkul/Admin/src/Resources/lang/en_US/app.php:1-100]()
- [packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php:1-100]()
- [packages/Webkul/Admin/src/Resources/lang/fr_FR/app.php:1-100]()
- [packages/Webkul/Admin/src/Resources/lang/de_DE/app.php:1-100]()
- [packages/Webkul/Admin/src/Resources/lang/es_ES/app.php:1-100]()

## UI Components

The Admin Interface uses a modular component architecture built with:

### Core UI Components
- Forms and input controls
- Data grids for tabular data (see [DataGrids](#4.2))
- Modal dialogs and drawers
- Dropdowns and selectors
- Buttons and action elements
- Cards and panels

### Styling and Theming
The interface uses a custom styling system with:
- Tailwind CSS for utility classes
- Custom icon font (unopim-admin)
- Dark and light theme support
- Responsive design for different screen sizes

Sources:
- [packages/Webkul/Admin/src/Resources/assets/css/app.css:1-105]()
- [public/themes/admin/default/build/manifest.json:1-107]()
- [public/themes/admin/default/build/assets/app-aeb73760.css:1-76275]()
- [public/themes/admin/default/build/assets/app-45486464.js:1-497509]()

## JavaScript Functionality

The Admin Interface leverages modern JavaScript frameworks and libraries:

### Vue.js Integration
Many interactive components are built as Vue components, providing:
- Reactive data binding
- Component-based architecture
- Event-driven interactions

### Special Features
- TributeJS for @mentions and autocomplete functionality
- WYSIWYG editor integration
- Form validation
- AJAX-based interactions
- Dark mode support with theme switching

Sources:
- [packages/Webkul/Admin/src/Resources/assets/js/plugins/tribute.js:1-33]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:260-375]()

## Dashboard

The dashboard provides an overview of key metrics and quick access to major system functions:

- Catalog details (products, categories, attributes, families)
- Settings information (locales, currencies, channels)
- User-specific greeting and context
- Quick access to important functions

The dashboard serves as the landing page after login and provides a central hub for navigation.

Sources:
- [packages/Webkul/Admin/src/Resources/lang/en_US/app.php:80-96]()

## Account Management

Administrators can manage their own account settings through the Admin UI:

- Update profile information
- Change password
- Upload profile image
- Set UI locale preference
- Set timezone preference

Sources:
- [packages/Webkul/Admin/src/Resources/lang/en_US/app.php:59-77]()

## Technical Implementation

The Admin Interface is built using:

- Laravel PHP framework for backend logic
- Vue.js for interactive components
- Tailwind CSS for styling
- Blade templates for views
- Custom icon font for iconography

The architecture follows a modular approach with:
- Controllers handling HTTP requests
- Blade views for templating
- Vue components for interactive elements
- Language files for internationalization
- Route definitions for navigation

Sources:
- [packages/Webkul/Admin/src/Http/Controllers/NotificationController.php:1-78]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:1-377]()
- [packages/Webkul/Admin/src/Routes/notification-routes.php:1-20]()

## Summary

The Admin Interface provides a comprehensive solution for managing product information within the UnoPim system. Its modular design, responsive layout, and rich feature set deliver a user-friendly experience for administrators, while its technical implementation ensures performance, security, and scalability.

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/NotificationController.php](packages/Webkul/Admin/src/Http/Controllers/NotificationController.php)
- [packages/Webkul/Admin/src/Resources/assets/css/app.css](packages/Webkul/Admin/src/Resources/assets/css/app.css)
- [packages/Webkul/Admin/src/Resources/assets/js/plugins/tribute.js](packages/Webkul/Admin/src/Resources/assets/js/plugins/tribute.js)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/export/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/export/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php](packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/notifications/index.blade.php](packages/Webkul/Admin/src/Resources/views/notifications/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/data-transfer/tracker/import.blade.php](packages/Webkul/Admin/src/Resources/views/settings/data-transfer/tracker/import.blade.php)
- [packages/Webkul/Admin/src/Resources/views/users/reset-password/create.blade.php](packages/Webkul/Admin/src/Resources/views/users/reset-password/create.blade.php)
- [packages/Webkul/Admin/src/Routes/notification-routes.php](packages/Webkul/Admin/src/Routes/notification-routes.php)
- [packages/Webkul/Admin/src/Routes/settings-routes.php](packages/Webkul/Admin/src/Routes/settings-routes.php)
- [packages/Webkul/DataTransfer/src/Config/quick_exporters.php](packages/Webkul/DataTransfer/src/Config/quick_exporters.php)
- [packages/Webkul/DataTransfer/src/Helpers/Export.php](packages/Webkul/DataTransfer/src/Helpers/Export.php)
- [packages/Webkul/DataTransfer/src/Providers/DataTransferServiceProvider.php](packages/Webkul/DataTransfer/src/Providers/DataTransferServiceProvider.php)
- [packages/Webkul/Notification/src/Events/CreateNotification.php](packages/Webkul/Notification/src/Events/CreateNotification.php)
- [public/themes/admin/default/build/assets/app-45486464.js](public/themes/admin/default/build/assets/app-45486464.js)
- [public/themes/admin/default/build/assets/app-aeb73760.css](public/themes/admin/default/build/assets/app-aeb73760.css)
- [public/themes/admin/default/build/manifest.json](public/themes/admin/default/build/manifest.json)

</details>



This page documents the reusable UI components available in the UnoPim admin interface. These components provide a consistent design language across the application while encapsulating complex functionality. For information about DataGrids specifically, see [DataGrids](#4.2).

## Overview of UI Component Architecture

UnoPim's admin interface uses a hybrid component architecture that leverages both Laravel Blade components and Vue.js components. This approach provides server-side rendering efficiency combined with client-side interactivity.

```mermaid
flowchart TD
    subgraph "Component Architecture"
        BC["Blade Components"]
        VC["Vue Components"]
        
        BC -->|"Wraps"| VC
        BC -->|"Server-side rendering"| HP["HTML Presentation"]
        VC -->|"Client-side interaction"| IR["Interactive Functionality"]
    end
    
    subgraph "Component Categories"
        FC["Form Controls"]
        LC["Layout Components"]
        NC["Navigation Components"]
        DC["Data Display Components"]
        UC["Utility Components"]
    end
    
    BC --> FC & LC & NC & DC & UC
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php](), [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php]()

## Form Controls

Form controls are the most extensive category of UI components in UnoPim, handling all aspects of data input. These components provide consistent styling, validation, and behavior.

### Form Control Types

The following diagram shows the available form control types:

```mermaid
flowchart TD
    FC["Form Controls"]
    
    FC --> TI["Text Inputs"]
    FC --> SI["Select Inputs"]
    FC --> CI["Checkbox/Radio"]
    FC --> FI["File Inputs"]
    FC --> DI["Date Inputs"]
    FC --> RT["Rich Text"]
    
    TI --> T["text"]
    TI --> E["email"]
    TI --> P["password"]
    TI --> N["number"]
    TI --> PR["price"]
    
    SI --> S["select"]
    SI --> MS["multiselect"]
    SI --> AS["async-select"]
    SI --> TG["tagging"]
    SI --> TS["taggingselect"]
    
    CI --> CB["checkbox"]
    CI --> RB["radio"]
    CI --> SW["switch"]
    
    FI --> F["file"]
    FI --> I["image"]
    
    DI --> D["date"]
    DI --> DT["datetime"]
    
    RT --> TA["textarea"]
    RT --> TM["tinymce"]
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:7-361]()

### Text Input Components

All text input components (text, email, password, number) use the `v-field` Vue component for validation and field management. They have consistent styling with error state handling.

Example usage:
```php
<x-admin::form.control-group.control
    type="text"
    name="product_name"
    :value="old('product_name')"
    :label="trans('admin::app.catalog.products.name')"
    :placeholder="trans('admin::app.catalog.products.name')"
    rules="required"
/>
```

### Select Components 

UnoPim provides several select components with different capabilities:

| Component Type | Handler | Purpose |
|----------------|---------|---------|
| `select` | `v-select-handler` | Standard dropdown selection |
| `multiselect` | `v-multiselect-handler` | Select multiple values |
| `async-select` | `v-async-select-handler` | Load options from API |
| `tagging` | `v-tagging-handler` | Create and select tags |
| `taggingselect` | `v-taggingselect-handler` | Tag selection with search |

Sources: [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:158-253]()

The select handlers provide functionality like:
- JSON parsing of options
- Value management
- Option filtering and searching
- Async loading from API endpoints

### Checkbox and Radio Components

These components provide toggles and option selection:

```php
<x-admin::form.control-group.control
    type="checkbox"
    name="featured"
    :value="1"
    :checked="old('featured')"
/>

<x-admin::form.control-group.control
    type="radio"
    name="status"
    value="active"
    :checked="old('status', 'active') == 'active'"
/>

<x-admin::form.control-group.control
    type="switch"
    name="enabled"
    :value="1"
    :checked="old('enabled', 1)"
/>
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:254-346]()

### Date and DateTime Components

Date inputs use FlatPicker for consistent date selection:

```php
<x-admin::form.control-group.control
    type="date"
    name="published_at"
    :value="old('published_at')"
/>

<x-admin::form.control-group.control
    type="datetime"
    name="scheduled_at"
    :value="old('scheduled_at')"
/>
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:121-156]()

### Rich Text Editor

The textarea component can integrate with TinyMCE for rich text editing:

```php
<x-admin::form.control-group.control
    type="textarea"
    name="description"
    :value="old('description')"
    tinymce="true"
    :prompt="'Write a detailed product description'"
    entity-name="product"
/>
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:93-117]()

## Layout and Navigation Components

### Header Component

The header component provides the top navigation bar in the admin interface.

```mermaid
flowchart TD
    subgraph "Header Component"
        Logo["Logo Section"]
        Actions["Actions Section"]
        
        Actions --> DMT["Dark Mode Toggle"]
        Actions --> NT["Notifications Component"]
        Actions --> PD["Profile Dropdown"]
        
        DMT --> vDark["v-dark Component"]
        NT --> vNotifications["v-notifications Component"]
        PD --> xDropdown["x-admin::dropdown Component"]
    end
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:5-115]()

#### Dark Mode Toggle

The dark mode toggle (`v-dark` component) provides theme switching functionality:

1. Stores preferences in a cookie with expiry
2. Updates the document class to `dark`
3. Switches between sun/moon icons
4. Emits events for other components to react to theme changes

Sources: [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:313-376]()

#### Notification Component

The notification component (`v-notifications`) displays system alerts and messages:

```mermaid
flowchart TD
    subgraph "v-notifications Component"
        NB["Notification Badge"]
        ND["Notification Dropdown"]
        
        NB --> Count["Unread Count"]
        ND --> Items["Notification Items"]
        ND --> ViewAll["View All Link"]
        ND --> ReadAll["Mark All Read Link"]
        
        Items --> Title["Title"]
        Items --> Description["Description"]
        Items --> Time["Timestamp"]
    end
    
    subgraph "API Interaction"
        NF["get_notification Route"]
        RA["read_all Route"]
        VN["viewed_notification Route"]
        
        v-notifications -->|"Fetches notifications"| NF
        v-notifications -->|"Marks all as read"| RA
        Items -->|"Mark as read & redirect"| VN
    end
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:259-309](), [packages/Webkul/Admin/src/Http/Controllers/NotificationController.php]()

### Dropdown Component

The dropdown component (`x-admin::dropdown`) is a versatile UI element used for menus, selections, and more:

```php
<x-admin::dropdown position="bottom-right">
    <x-slot:toggle>
        <!-- Toggle element (button, icon, etc.) -->
    </x-slot:toggle>
    
    <x-slot:content>
        <!-- Dropdown content -->
    </x-slot:content>
</x-admin::dropdown>
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:55-113]()

## Data Display Components

### Export Component

The export component (`v-datagrid-export`) provides functionality to export data in various formats:

```mermaid
flowchart TD
    subgraph "v-datagrid-export Component"
        EB["Export Button"]
        EM["Export Modal"]
        
        EB -->|"Opens"| EM
        EM --> FS["Format Selection"]
        EM --> MO["Media Option"]
        EM --> XB["Export Button"]
        
        FS --> FormatList["Supported Formats"]
        FormatList --> CSV["CSV"]
        FormatList --> XLS["XLS"]
        FormatList --> XLSX["XLSX"]
        FormatList --> Custom["Custom Formats"]
        
        XB -->|"Triggers"| DL["Download Logic"]
    end
    
    subgraph "Export Process"
        DL -->|"Data collection"| DP["Prepare Export Parameters"]
        DP -->|"API request"| EP["Export Processing"]
        EP -->|"Generate file"| FD["File Download"]
    end
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/datagrid/export/index.blade.php:1-265]()

The export component leverages the data transfer subsystem to:
1. Collect filtered data from the current DataGrid
2. Format it according to the selected export type
3. Optionally include media files
4. Generate and download the resulting file

## Progress Indicators

UnoPim includes several progress indicator components for tracking operations:

```php
<!-- Simple progress bar -->
<div class="w-full bg-green-200 rounded-sm h-5 dark:bg-green-700">
    <div
        class="bg-green-600 h-5 rounded-sm"
        :style="{ 'width': stats.progress + '%' }"
    ></div>
</div>
```

These progress indicators are used extensively in the data transfer tracking interface:

Sources: [packages/Webkul/Admin/src/Resources/views/settings/data-transfer/tracker/import.blade.php:264-269]()

## Component Integration Patterns

### Using Form Controls in Control Groups

Form controls are typically wrapped in control groups for consistent layout and validation:

```php
<x-admin::form.control-group>
    <x-admin::form.control-group.label>
        @lang('admin::app.catalog.products.name')
    </x-admin::form.control-group.label>

    <x-admin::form.control-group.control
        type="text"
        name="name"
        :value="old('name')"
        rules="required"
    />

    <x-admin::form.control-group.error control-name="name" />
</x-admin::form.control-group>
```

### Component Communication

Components communicate through different mechanisms:

1. **Props and Attributes** - Basic parent-to-child communication
2. **Events** - Using Vue's event system for child-to-parent communication
3. **Global Emitter** - Cross-component communication:
   ```js
   this.$emitter.emit('add-flash', { 
       type: 'success', 
       message: 'Operation completed successfully' 
   });
   ```

### Component Styling

UI components use consistent styling defined in `app.css`:

| Component Type | CSS Classes |
|----------------|-------------|
| Buttons | `primary-button`, `secondary-button`, `transparent-button`, `danger-button` |
| Status Labels | `label-pending`, `label-processing`, `label-completed`, `label-active` |
| Icons | `icon-*` classes (e.g., `icon-product`, `icon-notification`) |

Sources: [packages/Webkul/Admin/src/Resources/assets/css/app.css:97-112]()

## Asset Management

UI components rely on assets managed in the `manifest.json` file, including:

- Fonts: `unopim-admin.woff`
- Images: Logo, icons, placeholders
- CSS: Compiled from TailwindCSS
- JavaScript: Compiled Vue components and utilities

Sources: [public/themes/admin/default/build/manifest.json]()

## Best Practices for Using Components

1. **Consistent Form Structure**: Always wrap form controls in control groups
2. **Validation**: Use the rules attribute for client-side validation
3. **Error Handling**: Include error components for form fields
4. **Internationalization**: Use `@lang` or `trans()` for all text labels
5. **Dark Mode**: Ensure components have appropriate dark mode styling
6. **Responsive Design**: Use responsive utility classes for mobile compatibility

---

# Page: DataGrids

# DataGrids

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/elasticsearch.php](config/elasticsearch.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php)
- [packages/Webkul/Admin/src/Http/Middleware/EnsureChannelLocaleIsValid.php](packages/Webkul/Admin/src/Http/Middleware/EnsureChannelLocaleIsValid.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar.blade.php)
- [packages/Webkul/Admin/src/Routes/catalog-routes.php](packages/Webkul/Admin/src/Routes/catalog-routes.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Catalog/ProductAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Catalog/ProductAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductTest.php](packages/Webkul/Admin/tests/Feature/Catalog/ProductTest.php)
- [packages/Webkul/Core/src/ElasticSearch.php](packages/Webkul/Core/src/ElasticSearch.php)
- [packages/Webkul/DataGrid/src/DataGrid.php](packages/Webkul/DataGrid/src/DataGrid.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php](packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php](packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php](packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php)
- [packages/Webkul/ElasticSearch/src/Observers/Category.php](packages/Webkul/ElasticSearch/src/Observers/Category.php)
- [packages/Webkul/ElasticSearch/src/Observers/Product.php](packages/Webkul/ElasticSearch/src/Observers/Product.php)
- [packages/Webkul/Installer/src/Console/Commands/Installer.php](packages/Webkul/Installer/src/Console/Commands/Installer.php)

</details>



DataGrids in UnoPim provide a standardized way to display, filter, and manage tabular data across the admin interface. They power critical parts of the system, including product listings, category management, and other data-heavy interfaces where users need to efficiently navigate and manipulate collections of records.

## Purpose and Scope

This document explains the DataGrid system architecture, its core components, how it integrates with ElasticSearch, and how DataGrids are implemented in UnoPim. For information about ElasticSearch integration specifically, see [ElasticSearch Integration](#3).

## Overview

DataGrids are a core UI component in UnoPim that provide a consistent interface for displaying and interacting with tabular data. They offer powerful features including:

- Filtering and searching
- Column sorting
- Pagination
- Row-level actions
- Mass actions (operations on multiple selected rows)
- Export functionality
- ElasticSearch integration for high-performance data retrieval

```mermaid
flowchart TD
  subgraph "DataGrid System"
    BaseClass["Abstract DataGrid Class"]
    ProductDG["ProductDataGrid"]
    CategoryDG["CategoryDataGrid"]
    ESIntegration["ElasticSearch Integration"]
    UI["DataGrid UI Components"]
  end

  subgraph "Data Sources"
    DB[(Database)]
    ES[(ElasticSearch)]
  end

  BaseClass --> ProductDG
  BaseClass --> CategoryDG
  ProductDG --> ESIntegration
  CategoryDG --> ESIntegration
  ESIntegration --> ES
  ProductDG --> DB
  CategoryDG --> DB
  ProductDG --> UI
  CategoryDG --> UI

  classDef default fill:#fff,stroke:#000;
```

Sources: [packages/Webkul/DataGrid/src/DataGrid.php](), [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php]()

## Architecture

The DataGrid system follows an object-oriented architecture with a base abstract class and specialized implementations for different data types.

### Core Classes

```mermaid
classDiagram
  DataGrid <|-- ProductDataGrid
  DataGrid <|-- CategoryDataGrid
  DataGrid : #$primaryColumn
  DataGrid : #$sortColumn
  DataGrid : #$sortOrder
  DataGrid : #$itemsPerPage
  DataGrid : #$columns[]
  DataGrid : #$actions[]
  DataGrid : #$massActions[]
  DataGrid : +prepareQueryBuilder()
  DataGrid : +prepareColumns()
  DataGrid : +prepareActions()
  DataGrid : +prepareMassActions()
  DataGrid : +processRequest()
  DataGrid : +toJson()
  ProductDataGrid : +processRequest()
  ProductDataGrid : -getElasticFilters()
  ProductDataGrid : -getElasticSort()
  CategoryDataGrid : +processRequest()
  CategoryDataGrid : -getElasticFilters()
  CategoryDataGrid : -getElasticSort()
  
  class ExportableInterface {
    <<interface>>
    +getExportableData()
  }
  
  DataGrid <|.. ExportableInterface
  ProductDataGrid ..|> ExportableInterface
```

Sources: [packages/Webkul/DataGrid/src/DataGrid.php](), [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php]()

### Request Processing Flow

When a DataGrid is requested, it follows this flow:

```mermaid
sequenceDiagram
    participant C as Controller
    participant DG as DataGrid
    participant DB as Database
    participant ES as ElasticSearch
    participant UI as Frontend

    C->>DG: Instantiate
    C->>DG: toJson()
    DG->>DG: prepare()
    DG->>DG: prepareColumns()
    DG->>DG: prepareActions()
    DG->>DG: prepareMassActions()
    DG->>DG: setQueryBuilder()
    DG->>DG: processRequest()
    
    alt ElasticSearch Enabled
        DG->>ES: Search with filters/sorting
        ES->>DG: Return IDs of matching records
        DG->>DB: Query with matched IDs
    else ElasticSearch Disabled
        DG->>DB: Direct Query with filters/sorting
    end
    
    DG->>DG: formatData()
    DG->>UI: Return JSON response
```

Sources: [packages/Webkul/DataGrid/src/DataGrid.php:331-360](), [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:253-344](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:161-219]()

## Core Components

### Base DataGrid Class

The abstract `DataGrid` class in `packages/Webkul/DataGrid/src/DataGrid.php` provides the foundation for all DataGrids in the system. It defines:

- Abstract methods that must be implemented by subclasses
- Core functionality for processing requests, filtering, sorting, and pagination
- Methods for exporting data
- Structure for columns, actions, and mass actions

Key properties:

| Property | Description |
|----------|-------------|
| `$primaryColumn` | Primary identifier column (default: 'id') |
| `$sortColumn` | Default column for sorting |
| `$sortOrder` | Default sort order (default: 'desc') |
| `$itemsPerPage` | Default number of items per page (default: 10) |
| `$columns` | Array of column definitions |
| `$actions` | Array of row-level actions |
| `$massActions` | Array of mass actions |

Key methods that must be implemented by subclasses:

```php
abstract public function prepareQueryBuilder();
abstract public function prepareColumns();
```

Optional methods that can be overridden:

```php
public function prepareActions() {}
public function prepareMassActions() {}
```

Sources: [packages/Webkul/DataGrid/src/DataGrid.php:18-47](), [packages/Webkul/DataGrid/src/DataGrid.php:95-112]()

### DataGrid UI Components

The DataGrid UI is implemented using Vue.js components. The main components are:

- `v-datagrid` - Main component that handles data rendering and interactions
- DataGrid toolbar - Contains search, filters, and pagination controls
- DataGrid table - Renders the data in tabular format

The UI components handle:
- Displaying data in a tabular format
- Pagination controls
- Column sorting
- Filtering and searching
- Selection of rows for mass actions
- Executing row actions and mass actions

Sources: [packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php](), [packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar.blade.php]()

## ElasticSearch Integration

DataGrids in UnoPim have deep integration with ElasticSearch for high-performance data retrieval, particularly for large datasets. When ElasticSearch is enabled, the DataGrid uses it for filtering and sorting before querying the database for the actual records.

### ElasticSearch Flow

```mermaid
flowchart TD
    A["DataGrid.processRequest()"] --> B{"ElasticSearch Enabled?"}
    B -->|Yes| C["Search in ElasticSearch"]
    B -->|No| D["Use regular DB query"]
    C --> E["Get matching IDs"]
    E --> F["Query DB with IDs"]
    D --> G["Format data and respond"]
    F --> G
```

Sources: [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:253-344](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:161-219]()

### Implementing ElasticSearch in DataGrids

ProductDataGrid and CategoryDataGrid both implement specialized methods for ElasticSearch:

1. `processRequest()` - Overrides the base implementation to use ElasticSearch
2. `getElasticFilters()` - Converts standard filters to ElasticSearch queries
3. `getElasticSort()` - Handles sorting in ElasticSearch
4. `getFilterValue()` - Processes specific filter types for ElasticSearch

The implementation follows this pattern:

1. If ElasticSearch is enabled, use it to search and get matching IDs
2. Query the database with these IDs to get the actual records
3. Preserve the order from ElasticSearch in the database query using a custom `FIELD()` function

Sources: [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:253-344](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:161-219]()

### Indexing Data for DataGrids

To ensure DataGrids can use ElasticSearch effectively, UnoPim provides indexers for products and categories:

1. `ProductIndexer` - Indexes all products into ElasticSearch
2. `CategoryIndexer` - Indexes all categories into ElasticSearch
3. `Reindexer` - Clears all indexes for fresh indexing

These indexers are run during installation and can be manually triggered using console commands:

```bash
php artisan unopim:product:index
php artisan unopim:category:index
php artisan unopim:elastic:clear
```

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php](), [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php](), [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php]()

## DataGrid Examples

### ProductDataGrid

The ProductDataGrid is a comprehensive example of a DataGrid implementation. It shows:

1. Basic setup with primary column and constructor
2. Query builder preparation with table joins
3. Column definitions with various types (string, dropdown, etc.)
4. Actions with permission checks
5. Mass actions for bulk operations
6. ElasticSearch integration
7. Export functionality

Key features of ProductDataGrid:

- Uses ElasticSearch for improved performance
- Implements the `ExportableInterface` for CSV/Excel exports
- Contains complex filters and joins
- Provides detailed product information

Example column definition:

```php
$this->addColumn([
    'index'      => 'sku',
    'label'      => trans('admin::app.catalog.products.index.datagrid.sku'),
    'type'       => 'string',
    'searchable' => true,
    'filterable' => true,
    'sortable'   => true,
]);
```

Source: [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:80-87]()

### CategoryDataGrid

The CategoryDataGrid demonstrates:

1. Custom sorting and filtering behavior
2. Handling hierarchical data (parent-child relationships)
3. Complex query construction with subqueries
4. ElasticSearch integration for category search
5. Recursive queries for displaying category paths

Key features of CategoryDataGrid:

- Displays categories with their full hierarchical path
- Uses a recursive query to build category names with parent names
- Implements custom ElasticSearch filter handling for locale-specific content
- Handles category-specific actions and permissions

Source: [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php]()

## Creating Custom DataGrids

To create a custom DataGrid in UnoPim, follow these steps:

1. Create a new class that extends the `Webkul\DataGrid\DataGrid` abstract class
2. Implement the required methods:
   - `prepareQueryBuilder()` - Set up the database query
   - `prepareColumns()` - Define the columns to display
   - Optionally implement `prepareActions()` and `prepareMassActions()`
3. Implement `ExportableInterface` if you need export functionality
4. Implement ElasticSearch integration if needed
5. Use the DataGrid in a controller by returning its `toJson()` method in an AJAX response

### Example Implementation Pattern

```mermaid
flowchart TB
    A["Create class extending DataGrid"] --> B["Implement prepareQueryBuilder()"]
    B --> C["Implement prepareColumns()"]
    C --> D["Add optional prepareActions()"]
    D --> E["Add optional prepareMassActions()"]
    E --> F["Implement ElasticSearch support if needed"]
    F --> G["Implement ExportableInterface if needed"]
    G --> H["Use in controller with toJson()"]
```

Sources: [packages/Webkul/DataGrid/src/DataGrid.php](), [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php](), [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php:47]()

## Summary

DataGrids in UnoPim provide a powerful and flexible way to display and interact with tabular data. They combine robust backend functionality with a rich user interface to deliver features like filtering, sorting, pagination, and mass actions. The ElasticSearch integration enhances performance for large datasets, making DataGrids suitable for managing substantial product and category inventories.

The architecture allows for easy extension and customization, enabling developers to create specialized DataGrids for different data types while maintaining a consistent user experience throughout the admin interface.

---

# Page: Product Management

# Product Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php)
- [packages/Webkul/Admin/src/Http/Middleware/EnsureChannelLocaleIsValid.php](packages/Webkul/Admin/src/Http/Middleware/EnsureChannelLocaleIsValid.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar.blade.php)
- [packages/Webkul/Admin/src/Routes/catalog-routes.php](packages/Webkul/Admin/src/Routes/catalog-routes.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Catalog/ProductAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Catalog/ProductAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductTest.php](packages/Webkul/Admin/tests/Feature/Catalog/ProductTest.php)
- [packages/Webkul/DataTransfer/src/Helpers/Exporters/Product/Exporter.php](packages/Webkul/DataTransfer/src/Helpers/Exporters/Product/Exporter.php)
- [packages/Webkul/DataTransfer/src/Helpers/Importers/Category/Importer.php](packages/Webkul/DataTransfer/src/Helpers/Importers/Category/Importer.php)
- [packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php](packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php)
- [packages/Webkul/HistoryControl/src/Presenters/BooleanPresenter.php](packages/Webkul/HistoryControl/src/Presenters/BooleanPresenter.php)
- [packages/Webkul/Product/src/Models/Product.php](packages/Webkul/Product/src/Models/Product.php)

</details>



This document details the Product Management module of UnoPim, a core component that handles all product-related operations including creation, modification, categorization, and attribute management. For information about configurable products specifically, see [Product Types](#5.1).

## 1. Product Management Architecture

The Product Management module allows users to create, update, search, and manage products through both the Admin UI and API interfaces. It integrates with several other UnoPim components including Category Management, Attribute Management, and ElasticSearch.

```mermaid
flowchart TB
    subgraph "Admin Interface"
        AdminUI["Admin UI"]
        ProductDataGrid["Product DataGrid"]
        ProductForms["Product Forms"]
    end

    subgraph "Product Management Core"
        ProductController["ProductController"]
        ProductRepository["ProductRepository"]
        ProductValidator["ProductValuesValidator"]
        ProductModel["Product Model"]
        ProductType["Product Type Classes"]
    end

    subgraph "Supporting Systems"
        AttributeFamily["Attribute Family"]
        ES["ElasticSearch"]
        ImportExport["Data Transfer"]
        Categories["Category Management"]
    end

    AdminUI --> ProductDataGrid
    AdminUI --> ProductForms
    ProductDataGrid --> ProductController
    ProductForms --> ProductController
    
    ProductController --> ProductRepository
    ProductController --> ProductValidator
    ProductRepository --> ProductModel
    ProductModel --> ProductType
    
    ProductModel --> AttributeFamily
    ProductModel <--> ES
    ProductRepository <--> ImportExport
    ProductModel <--> Categories
```

Sources: 
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php:1-389]()
- [packages/Webkul/Product/src/Models/Product.php:1-333]()

## 2. Product Data Structure

Products in UnoPim are designed with a flexible attribute system, allowing for different product types and variations.

```mermaid
classDiagram
    class Product {
        +id: int
        +type: string
        +attribute_family_id: int
        +sku: string
        +parent_id: int
        +status: boolean
        +values: array
        +created_at: datetime
        +updated_at: datetime
    }
    
    class AttributeFamily {
        +id: int
        +code: string
        +name: string
    }
    
    class Attribute {
        +id: int
        +code: string
        +name: string
        +type: string
        +validation: string
    }
    
    class SuperAttribute {
        +product_id: int
        +attribute_id: int
    }
    
    class ProductImage {
        +id: int
        +product_id: int
        +path: string
        +position: int
    }
    
    Product "1" --> "1" AttributeFamily: belongs to
    Product "1" --> "0..1" Product: parent
    Product "1" --> "*" Product: variants
    Product "1" --> "*" ProductImage: has
    Product "*" --> "*" Attribute: super_attributes
    SuperAttribute --* Product: belongs to
    SuperAttribute --* Attribute: references
```

Sources: 
- [packages/Webkul/Product/src/Models/Product.php:32-333]()
- [packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php:23-49]()

### 2.1 Product Types

UnoPim supports multiple product types, each with different behaviors and attributes:

| Type | Description | Characteristics |
|------|-------------|-----------------|
| Simple | Basic product type | Standard product with no variants |
| Configurable | Products with variants | Has child products as variants, with super attributes |
| Virtual | Non-physical items | Similar to simple but without shipping requirements |
| Downloadable | Digital products | Includes downloadable files |

The type system is extensible through configuration in `product_types`.

Sources:
- [packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php:32-59]()
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php:242-252]()

### 2.2 Product Values Structure

Product attributes and values are stored in a structured format that handles:

- Common values (shared across all channels and locales)
- Channel-specific values
- Locale-specific values
- Channel-locale-specific values

```mermaid
flowchart TD
    ProductValues["Product Values"]
    
    CommonValues["Common Values"]
    ChannelValues["Channel Specific Values"]
    LocaleValues["Locale Specific Values"]
    ChannelLocaleValues["Channel-Locale Specific Values"]
    
    ProductValues --> CommonValues
    ProductValues --> ChannelValues
    ProductValues --> LocaleValues
    ProductValues --> ChannelLocaleValues
    
    subgraph "Example"
        Common["name: 'Basic T-Shirt'
        sku: 'BTS-001'
        status: true"]
        
        Channel["price: 
        - USD: 19.99 (default_channel)
        - USD: 24.99 (alternate_channel)"]
        
        Locale["description:
        - 'Cotton T-Shirt...' (en)
        - 'Camiseta de algodón...' (es)"]
    end
    
    CommonValues -.-> Common
    ChannelValues -.-> Channel
    LocaleValues -.-> Locale
```

Sources:
- [packages/Webkul/DataTransfer/src/Helpers/Exporters/Product/Exporter.php:215-278]()
- [packages/Webkul/Product/src/Models/Product.php:184-241]()

## 3. Product Management Operations

### 3.1 Creating Products

Creating a product in UnoPim involves multiple steps:

1. Selecting a product type (simple, configurable, etc.)
2. Selecting an attribute family
3. Providing a unique SKU
4. For configurable products, selecting super attributes
5. Creating the base product, then filling in attribute values

The creation process differs based on the product type, with configurable products requiring additional steps to define variants.

```mermaid
sequenceDiagram
    participant User
    participant AdminUI as Admin UI
    participant Controller as ProductController
    participant Repo as ProductRepository
    
    User->>AdminUI: Select product type & family
    User->>AdminUI: Enter SKU
    
    alt Is Configurable Product
        AdminUI->>Controller: Request configurable attributes
        Controller->>AdminUI: Return available attributes
        User->>AdminUI: Select configurable attributes
    end
    
    User->>AdminUI: Submit create form
    AdminUI->>Controller: store() request
    Controller->>Repo: create() with basic data
    Repo-->>Controller: Return new product
    Controller-->>AdminUI: Redirect to edit page
    AdminUI->>User: Display edit form for details
```

Sources:
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php:73-145]()
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php:194-384]()

### 3.2 Updating Products

The update process includes:

1. Validation of product data
2. Checking uniqueness constraints for configurable variants
3. Special handling for different product types
4. Updating associated data (images, variants, etc.)

For configurable products, the system validates that variant attribute combinations are unique.

Sources:
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php:160-226]()
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php:1-545]()

### 3.3 Product Search and Listing

Products are displayed and managed through a DataGrid component that provides:

- Pagination
- Sorting
- Filtering
- Mass actions (deletion, status update)
- Export functionality

ElasticSearch integration provides efficient searching and filtering capabilities.

Sources:
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php:1-62]()
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php:34-189]()

## 4. Product Import/Export

UnoPim provides robust import and export functionality for products through the Data Transfer module.

### 4.1 Product Import

The import process handles:

1. Parsing of CSV/Excel data
2. Validation of product data
3. Creation of new products or updating existing ones
4. Handling of configurable products and their variants
5. Error reporting

```mermaid
flowchart TB
    Import["Import File"]
    Validation["Data Validation"]
    Batching["Batching"]
    Processing["Batch Processing"]
    Products["Product Database"]
    
    Import --> Validation
    Validation --> Batching
    Batching --> Processing
    Processing --> Products
    
    subgraph "Validation Steps"
        ValidateSKU["Validate SKU"]
        ValidateType["Validate Product Type"]
        ValidateFamily["Validate Attribute Family"]
        ValidateAttributes["Validate Attributes"]
        ValidateUniqueness["Validate Uniqueness"]
    end
    
    Validation --> ValidateSKU
    Validation --> ValidateType
    Validation --> ValidateFamily
    Validation --> ValidateAttributes
    Validation --> ValidateUniqueness
```

Sources:
- [packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php:216-901]()

### 4.2 Product Export

The export process:

1. Retrieves products with related data
2. Formats data according to export options
3. Handles multi-locale and multi-channel data
4. Includes attribute values, category information, and product relationships
5. Generates downloadable files

Sources:
- [packages/Webkul/DataTransfer/src/Helpers/Exporters/Product/Exporter.php:51-319]()

## 5. Product Management UI

The Admin UI provides a comprehensive interface for managing products:

### 5.1 Product Listing

The product listing page shows:
- Product ID, SKU, and attribute family
- Product type and status
- Action buttons for edit, copy, and delete operations
- Mass action capabilities (delete, status update)
- Filter and search functionality

Sources:
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php:1-400]()

### 5.2 Product Creation Form

The product creation form includes:
1. Product type selection
2. Attribute family selection
3. SKU input with validation
4. For configurable products, selection of configurable attributes

Sources:
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php:194-377]()

### 5.3 Product Edit Form

The product edit interface varies by product type:

- For simple products: Basic attribute form
- For configurable products: Variant management interface
- For all products: Shared sections (categories, attributes, images)

For configurable products, the UI allows:
- Creating new variants
- Editing variant attributes
- Mass updating variants
- Removing variants

Sources:
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php:1-545]()

## 6. API Endpoints

The system provides REST API endpoints for product management:

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/admin/catalog/products` | List products |
| POST | `/admin/catalog/products/create` | Create a product |
| GET | `/admin/catalog/products/edit/{id}` | Get product for editing |
| PUT | `/admin/catalog/products/edit/{id}` | Update a product |
| DELETE | `/admin/catalog/products/edit/{id}` | Delete a product |
| POST | `/admin/catalog/products/copy/{id}` | Copy a product |
| POST | `/admin/catalog/products/mass-update` | Update multiple products |
| POST | `/admin/catalog/products/mass-delete` | Delete multiple products |
| GET | `/admin/catalog/products/search` | Search products |
| POST | `/admin/catalog/products/check-variant` | Check variant uniqueness |

Sources:
- [packages/Webkul/Admin/src/Routes/catalog-routes.php:139-159]()
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php:337-388]()

## 7. Security and Permissions

Product management operations are protected by permissions:

- `catalog.products`: View products
- `catalog.products.create`: Create products
- `catalog.products.edit`: Edit products
- `catalog.products.delete`: Delete products
- `catalog.products.copy`: Copy products

Access control checks are performed on all product management routes.

Sources:
- [packages/Webkul/Admin/tests/Feature/Acl/Catalog/ProductAclTest.php:3-99]()
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php:17-27]()

## 8. Integration with Other Systems

The Product Management module integrates with several other UnoPim components:

### 8.1 Category Integration

Products can be assigned to multiple categories. The system maintains relationships between products and categories.

### 8.2 Attribute Management Integration

Products use attribute families and attribute sets defined in the Attribute Management system. Product validation and structure depend on these attributes.

### 8.3 ElasticSearch Integration

Products are indexed in ElasticSearch for efficient searching and filtering. The system maintains synchronization between the database and the search index.

### 8.4 Channel and Locale Integration

Product data supports multiple channels and locales, with specific values for each combination as needed.

```mermaid
flowchart TD
    ProductMgmt["Product Management"]
    
    CategoryMgmt["Category Management"]
    AttributeMgmt["Attribute Management"]
    ElasticSearch["ElasticSearch"]
    ChannelMgmt["Channel Management"]
    LocaleMgmt["Locale Management"]
    DataTransfer["Data Transfer"]
    
    ProductMgmt <--> CategoryMgmt
    ProductMgmt <--> AttributeMgmt
    ProductMgmt <--> ElasticSearch
    ProductMgmt <--> ChannelMgmt
    ProductMgmt <--> LocaleMgmt
    ProductMgmt <--> DataTransfer
    
    subgraph "Integration Points"
        CatAssignment["Category Assignment"]
        AttrValidation["Attribute Validation"]
        SearchIndex["Search Indexing"]
        LocalizedContent["Localized Content"]
        ChannelPricing["Channel-specific Pricing"]
        ImportExport["Import/Export"]
    end
    
    ProductMgmt --> CatAssignment
    ProductMgmt --> AttrValidation
    ProductMgmt --> SearchIndex
    ProductMgmt --> LocalizedContent
    ProductMgmt --> ChannelPricing
    ProductMgmt --> ImportExport
```

Sources:
- [packages/Webkul/Admin/src/Http/Middleware/EnsureChannelLocaleIsValid.php:1-48]()
- [packages/Webkul/DataTransfer/src/Helpers/Exporters/Product/Exporter.php:215-278]()

---

# Page: Product Types

# Product Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php)
- [packages/Webkul/Admin/src/Http/Middleware/EnsureChannelLocaleIsValid.php](packages/Webkul/Admin/src/Http/Middleware/EnsureChannelLocaleIsValid.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar.blade.php)
- [packages/Webkul/Admin/src/Routes/catalog-routes.php](packages/Webkul/Admin/src/Routes/catalog-routes.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Catalog/ProductAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Catalog/ProductAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductTest.php](packages/Webkul/Admin/tests/Feature/Catalog/ProductTest.php)
- [packages/Webkul/DataTransfer/src/Helpers/Exporters/Product/Exporter.php](packages/Webkul/DataTransfer/src/Helpers/Exporters/Product/Exporter.php)
- [packages/Webkul/DataTransfer/src/Helpers/Importers/Category/Importer.php](packages/Webkul/DataTransfer/src/Helpers/Importers/Category/Importer.php)
- [packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php](packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php)
- [packages/Webkul/HistoryControl/src/Presenters/BooleanPresenter.php](packages/Webkul/HistoryControl/src/Presenters/BooleanPresenter.php)
- [packages/Webkul/Product/src/Models/Product.php](packages/Webkul/Product/src/Models/Product.php)

</details>



This page documents the different product types supported in the UnoPim system, exploring their implementation, characteristics, and how they're managed within the codebase. This document focuses particularly on configurable products and their variant management.

## Supported Product Types

UnoPim implements several product types to support different business needs:

| Product Type | Description | Common Use Cases |
|-------------|-------------|-----------------|
| Simple | Basic standalone product | Standard physical goods |
| Virtual | Non-physical product with no shipping | Services, subscriptions |
| Downloadable | Digital product that can be downloaded | Software, e-books, music |
| Configurable | Product with variants based on attributes | Clothing with different sizes/colors |
| Bundle | Collection of simple products sold together | Gift baskets, computer packages |
| Grouped | Related products presented together | Furniture sets, matched accessories |

Sources: [packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php:33-59](). [packages/Webkul/Admin/tests/Feature/Catalog/ProductTest.php:64-139]()

## Product Type Implementation

### Type Constants

The system defines string constants for product types that are used throughout the codebase:

```php
const PRODUCT_TYPE_SIMPLE = 'simple';
const PRODUCT_TYPE_VIRTUAL = 'virtual';
const PRODUCT_TYPE_DOWNLOADABLE = 'downloadable';
const PRODUCT_TYPE_CONFIGURABLE = 'configurable';
const PRODUCT_TYPE_BUNDLE = 'bundle';
const PRODUCT_TYPE_GROUPED = 'grouped';
```

Sources: [packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php:33-59]()

### Product Type Hierarchy

Product types in UnoPim follow an inheritance pattern with an abstract base class:

```mermaid
graph TD
    AbstractType["AbstractType<br>(Base class)"]
    SimpleType["SimpleType"]
    VirtualType["VirtualType"]
    DownloadableType["DownloadableType"]
    ConfigurableType["ConfigurableType"]
    BundleType["BundleType"]
    GroupedType["GroupedType"]
    
    AbstractType -->|"extends"| SimpleType
    AbstractType -->|"extends"| VirtualType
    AbstractType -->|"extends"| DownloadableType
    AbstractType -->|"extends"| ConfigurableType
    AbstractType -->|"extends"| BundleType
    AbstractType -->|"extends"| GroupedType
    
    ProductModel["Product Model<br>(getTypeInstance())"]
    ProductModel -->|"instantiates"| AbstractType
```

When a product is loaded, the system instantiates the appropriate type class based on the product's `type` field using the `getTypeInstance()` method:

Sources: [packages/Webkul/Product/src/Models/Product.php:108-123]()

## Simple Products

Simple products are the most basic product type in the system. They are standalone products with their own SKU, price, and inventory.

Key characteristics:
- Independent product with a unique SKU
- Used for standard physical products that don't need variants
- Created with `'type' => 'simple'` parameter

Sources: [packages/Webkul/Admin/tests/Feature/Catalog/ProductTest.php:64-77]()

## Configurable Products

Configurable products are a more complex type that represents products with multiple variants. Each variant is a unique combination of attribute values (like size, color, material).

### Structure of Configurable Products

```mermaid
graph TD
    ConfigProduct["Configurable Product<br>(type='configurable')"]
    SuperAttr1["Super Attribute 1<br>(e.g., color)"]
    SuperAttr2["Super Attribute 2<br>(e.g., size)"]
    
    Variant1["Variant 1<br>(parent_id=ConfigProduct.id)"]
    Variant2["Variant 2<br>(parent_id=ConfigProduct.id)"]
    Variant3["Variant 3<br>(parent_id=ConfigProduct.id)"]
    
    ConfigProduct -->|"super_attributes()"| SuperAttr1
    ConfigProduct -->|"super_attributes()"| SuperAttr2
    ConfigProduct -->|"variants()"| Variant1
    ConfigProduct -->|"variants()"| Variant2
    ConfigProduct -->|"variants()"| Variant3
    
    Variant1 -->|"values.common[attribute_code]"| Attr1Value1["Value A"]
    Variant1 -->|"values.common[attribute_code]"| Attr2Value1["Value X"]
    
    Variant2 -->|"values.common[attribute_code]"| Attr1Value2["Value B"]
    Variant2 -->|"values.common[attribute_code]"| Attr2Value2["Value X"]
    
    Variant3 -->|"values.common[attribute_code]"| Attr1Value3["Value A"]
    Variant3 -->|"values.common[attribute_code]"| Attr2Value3["Value Y"]
```

Sources: [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php:1-152]()

### Database Representation

In the database, configurable products are represented by:

1. A parent product record with `type = 'configurable'` and `parent_id = null`
2. Multiple variant product records with `parent_id` pointing to the parent
3. Entries in the `product_super_attributes` table linking the configurable product to the attributes used for variation

Sources: [packages/Webkul/Product/src/Models/Product.php:60-92]()

### Creating Configurable Products

Creating a configurable product involves:

1. Creating the parent product with `type = 'configurable'`
2. Defining the configurable attributes ("super attributes")
3. Creating variant products for each combination of attribute values

```mermaid
sequenceDiagram
    participant Admin as "Admin User"
    participant Controller as "ProductController"
    participant Repository as "ProductRepository"
    
    Admin->>Controller: Create configurable product (POST)
    Controller->>Controller: validate(request)
    
    alt Missing super_attributes
        Controller->>Controller: configurableFamily.getConfigurableAttributes()
        Controller->>Admin: Return attributes for selection
    else With super_attributes
        Controller->>Repository: create(data)
        Repository->>Controller: Return product
        Controller->>Admin: Redirect to edit page
    end
    
    Admin->>Controller: Add/edit variants
    Controller->>Controller: Validate variant uniqueness
    Controller->>Repository: update(data, id)
    Repository->>Controller: Return updated product
    Controller->>Admin: Return success
```

Sources: [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php:78-144]()

### Variant Management

The system provides a comprehensive UI for managing variants, including:

1. Adding new variants
2. Editing variant properties (price, weight, status, etc.)
3. Mass-updating variant properties
4. Removing variants

Key features of variant management:

- Validation to ensure each variant has a unique combination of attribute values
- Interface for batch editing variant properties
- Support for variant-specific images

The UI component for variant management is implemented in:
[packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php:1-547]()

### Validation for Configurable Products

When creating or updating configurable products, the system validates:

1. Presence of configurable attributes
2. Uniqueness of variant combinations
3. Attribute family compatibility between parent and variants

Example validation from the controller:
[packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php:164-189]()

## Import/Export of Product Types

The system includes functionality to import and export all product types, with special handling for configurable products and their variants.

### Import Process for Product Types

During import, the system:

1. Validates product type existence
2. Checks attribute family compatibility
3. For configurable products:
   - Validates super attributes
   - Verifies variant combinations
   - Ensures family compatibility

```mermaid
graph TD
    ImportData["Import Data"]
    ValidateType["Validate Product Type"]
    ValidateFamily["Validate Attribute Family"]
    
    ImportData --> ValidateType
    ImportData --> ValidateFamily
    
    subgraph "Configurable Product Validation"
        ValidateSuperAttrs["Validate Super Attributes"]
        ValidateVariants["Validate Variant Combinations"]
        ValidateFamilyMatch["Validate Family Match"]
    end
    
    ValidateType --> ValidateSuperAttrs
    ValidateFamily --> ValidateFamilyMatch
    ValidateSuperAttrs --> ValidateVariants
```

Sources: [packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php:332-396](), [packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php:424-472]()

## Creating and Editing Products

The system provides a workflow for creating and editing all product types through the admin interface:

1. Select product type and attribute family
2. Enter basic information (SKU, etc.)
3. For configurable products, select configurable attributes
4. Create and manage variants as needed

The controller handling product creation is:
[packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php:72-144]()

The admin UI for managing products is:
[packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php:1-250]()

### Configurable Products UI

The configurable products UI includes:

- Interface for selecting configurable attributes
- Variant creation and management
- Mass actions for variants (edit prices, weights, status)
- Variant image management

Sources: [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php:1-547]()

## Product Type Registration

Product types are registered in the system configuration:

```php
// In config/product_types.php
'simple' => [
    'class' => 'Webkul\Product\Type\Simple',
    'name' => 'admin::app.catalog.products.product-types.simple',
],
'configurable' => [
    'class' => 'Webkul\Product\Type\Configurable',
    'name' => 'admin::app.catalog.products.product-types.configurable',
],
// Additional product types...
```

The system instantiates the appropriate type class dynamically based on the product's type attribute.

Sources: [packages/Webkul/Product/src/Models/Product.php:108-123]()

## API Routes for Product Management

The system provides API routes for managing products, including specific routes for configurable products:

```php
// Product creation and management routes
Route::post('create', 'store')->name('admin.catalog.products.store');
Route::get('edit/{id}', 'edit')->name('admin.catalog.products.edit');
Route::put('edit/{id}', 'update')->name('admin.catalog.products.update');

// Specific route for checking variant uniqueness
Route::post('check-variant', 'checkVariantUniqueness')->name('admin.catalog.products.check-variant');
```

Sources: [packages/Webkul/Admin/src/Routes/catalog-routes.php:139-159]()

## Conclusion

UnoPim's product type system provides a flexible foundation for managing diverse product catalogs. The configurable product type offers robust support for products with variants, including comprehensive validation and management interfaces.

For more information about product validation, see [Product Validation](#5.2).

---

# Page: Product Validation

# Product Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/Catalog/CategoryController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/CategoryController.php)
- [packages/Webkul/Admin/src/Http/Requests/UserForm.php](packages/Webkul/Admin/src/Http/Requests/UserForm.php)
- [packages/Webkul/Admin/src/Resources/views/settings/users/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/users/index.blade.php)
- [packages/Webkul/Admin/tests/Feature/Catalog/CategoryValuesTest.php](packages/Webkul/Admin/tests/Feature/Catalog/CategoryValuesTest.php)
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php](packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php)
- [packages/Webkul/AdminApi/src/Config/api-acl.php](packages/Webkul/AdminApi/src/Config/api-acl.php)
- [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryFieldTest.php](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryFieldTest.php)
- [packages/Webkul/Attribute/src/Models/Attribute.php](packages/Webkul/Attribute/src/Models/Attribute.php)
- [packages/Webkul/Category/src/Models/CategoryField.php](packages/Webkul/Category/src/Models/CategoryField.php)
- [packages/Webkul/Core/src/Resources/lang/en_US/validation.php](packages/Webkul/Core/src/Resources/lang/en_US/validation.php)
- [packages/Webkul/Core/src/Rules/FileMimeExtensionMatch.php](packages/Webkul/Core/src/Rules/FileMimeExtensionMatch.php)
- [packages/Webkul/Core/src/Rules/FileOrImageValidValue.php](packages/Webkul/Core/src/Rules/FileOrImageValidValue.php)

</details>



This document describes the validation system for product attributes in UnoPim. Product validation ensures data integrity and consistency when creating or updating products through both the Admin UI and API interfaces.

## Overview of Product Validation

The UnoPim system implements a comprehensive validation framework for product attributes that enforces data integrity across various attribute types. Validation rules are determined based on attribute configuration, including type, requirements, uniqueness constraints, and other specific validations.

```mermaid
flowchart TD
    subgraph "Product Data Input"
        A["Admin UI Form"]
        B["API Request"]
        C["Import Process"]
    end

    subgraph "Validation Layer"
        D["Attribute Validation"]
        E["File/Media Validation"]
        F["Uniqueness Validation"]
    end

    subgraph "Attribute Model"
        G["Attribute Type Rules"]
        H["Channel/Locale Rules"]
        I["Custom Validation Rules"]
    end

    A --> D
    B --> D
    C --> D
    D --> G
    D --> H
    D --> I
    D --> E
    D --> F
```

Sources:
- [packages/Webkul/Attribute/src/Models/Attribute.php:107-146]()
- [packages/Webkul/Attribute/src/Models/Attribute.php:152-188]()

## Attribute Validation Rules Framework

The validation system leverages Laravel's validation framework while adding custom rules specific to product attributes. At its core, the `Attribute` model is responsible for generating appropriate validation rules based on the attribute's configuration.

```mermaid
classDiagram
    class Attribute {
        +getValidationRules()
        +fieldTypeValidations()
        +getValidationsOnlyMedia()
        +isLocaleBasedAttribute()
        +isChannelBasedAttribute()
    }
    
    class FileOrImageValidValue {
        +validate()
        +validateFileOrPath()
        +validateMimeAndExtension()
    }
    
    class BooleanString {
        +validate()
    }
    
    class AttributeOptionRule {
        +validate()
    }
    
    class FileMimeExtensionMatch {
        +validate()
    }
    
    Attribute --> FileOrImageValidValue : uses
    Attribute --> BooleanString : uses
    Attribute --> AttributeOptionRule : uses
    Attribute --> FileMimeExtensionMatch : uses
```

Sources:
- [packages/Webkul/Attribute/src/Models/Attribute.php:385-425]()
- [packages/Webkul/Core/src/Rules/FileOrImageValidValue.php:12-95]()
- [packages/Webkul/Core/src/Rules/FileMimeExtensionMatch.php:11-53]()

## Validation Rules by Attribute Type

Each attribute type has specific validation rules. The `fieldTypeValidations()` method in the `Attribute` model returns the appropriate validation rules based on the attribute type.

| Attribute Type | Validation Rules |
|----------------|------------------|
| Boolean | Must be a boolean string ("true" or "false") |
| Datetime | Must be formatted as Y-m-d H:i:s |
| Date | Must be a valid date formatted as Y-m-d |
| Select | Must match one of the defined options |
| Multiselect | Must match one or more of the defined options (comma-separated) |
| Checkbox | Must match one or more of the defined options |
| File | Must be a valid file with supported extension |
| Image | Must be a valid image with supported extension |
| Price | Must be a valid decimal number |

For example, validation for a boolean attribute:

```php
// In Attribute::fieldTypeValidations()
case self::BOOLEAN_FIELD_TYPE:
    $rules[] = new BooleanString;
    break;
```

Sources:
- [packages/Webkul/Attribute/src/Models/Attribute.php:385-425]()
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php:375-403]()

## Required and Unique Validation

Products can be validated for required fields and uniqueness constraints.

### Required Validation

If an attribute is marked as required (`is_required = 1`), the validation system will enforce the presence of a value:

```php
// In Attribute::getValidationRules()
$validations[] = $this->is_required ? 'required' : 'nullable';
```

### Unique Validation

Unique validation ensures that a product attribute value is unique across all products:

```mermaid
flowchart LR
    A["Attribute with is_unique=1"] --> B{Scope}
    B -->|"Common"| C["Validate unique in common"]
    B -->|"Locale-specific"| D["Validate unique in locale_specific"]
    B -->|"Channel-specific"| E["Validate unique in channel_specific"]
    B -->|"Locale+Channel"| F["Validate unique in channel_locale_specific"]
```

Sources:
- [packages/Webkul/Attribute/src/Models/Attribute.php:152-188]()
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php:174-204]()
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php:206-252]()

## File and Image Validation

The system implements comprehensive validation for file and image attributes.

### Allowed File Types

- **Images**: jpg, jpeg, png, gif, bmp, svg, webp
- **Files**: pdf

### Size Validation

File size validation is configurable through system settings:

```php
// For images
$retVal = core()->getConfigData('catalog.products.attribute.image_attribute_upload_size') ?? '2048';
// For files
$retVal = core()->getConfigData('catalog.products.attribute.file_attribute_upload_size') ?? '2048';
```

### Extension and MIME Type Validation

The system validates that the file extension matches the MIME type to prevent security issues:

```mermaid
flowchart TD
    A["File Upload"] --> B{"Valid Extension?"}
    B -->|"Yes"| C{"MIME Type Matches?"}
    B -->|"No"| E["Validation Error"]
    C -->|"Yes"| D["Valid File"]
    C -->|"No"| E
```

Sources:
- [packages/Webkul/Core/src/Rules/FileOrImageValidValue.php:16-18]()
- [packages/Webkul/Core/src/Rules/FileOrImageValidValue.php:75-94]()
- [packages/Webkul/Core/src/Rules/FileMimeExtensionMatch.php:16-41]()
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php:683-715]()

## Channel and Locale-Specific Validation

UnoPim supports validation for attributes that have values specific to channels and/or locales. The validation system handles this by determining the correct path in the product's JSON value structure.

```mermaid
flowchart TD
    A["Product Value"] --> B{"Locale & Channel?"}
    B -->|"Yes"| C["values.channel_locale_specific.{channel}.{locale}.{code}"]
    B -->|"No"| D{"Channel Only?"}
    D -->|"Yes"| E["values.channel_specific.{channel}.{code}"]
    D -->|"No"| F{"Locale Only?"}
    F -->|"Yes"| G["values.locale_specific.{locale}.{code}"]
    F -->|"No"| H["values.common.{code}"]
```

Examples of unique validations for different scopes:

- **Common Attribute**: `unique:products,values->common->{code}`
- **Locale Specific**: `unique:products,values->locale_specific->{locale}->{code}`
- **Channel Specific**: `unique:products,values->channel_specific->{channel}->{code}`
- **Both**: `unique:products,values->channel_locale_specific->{channel}->{locale}->{code}`

Sources:
- [packages/Webkul/Attribute/src/Models/Attribute.php:232-259]()
- [packages/Webkul/Attribute/src/Models/Attribute.php:327-342]()
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php:11-68]()
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php:70-121]()
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php:123-172]()

## Validation Implementation

The validation rules are implemented as a combination of Laravel's built-in rules and custom rule classes.

### Core Validation Rules Classes

UnoPim implements several custom validation rule classes:

1. **BooleanString**: Validates boolean values represented as "true" or "false"
2. **FileOrImageValidValue**: Validates file and image values
3. **FileMimeExtensionMatch**: Ensures file extensions match MIME types
4. **AttributeOptionRule**: Validates that selected options exist for select/multiselect attributes
5. **Decimal**: Validates decimal values

### Validation Process Flow

```mermaid
sequenceDiagram
    participant C as Controller
    participant A as Attribute
    participant V as Validator
    participant R as CustomRules
    
    C->>A: getValidationRules(channel, locale)
    A->>A: fieldTypeValidations()
    A->>A: Add required/nullable rules
    A->>A: Add unique validation if needed
    A->>A: Add custom validation rules
    A-->>C: Return validation rules array
    C->>V: Validate input using rules
    V->>R: Apply custom validation rules
    R-->>V: Return validation result
    V-->>C: Return validation result
```

Sources:
- [packages/Webkul/Attribute/src/Models/Attribute.php:152-188]()
- [packages/Webkul/Attribute/src/Models/Attribute.php:385-425]()
- [packages/Webkul/Core/src/Rules/FileOrImageValidValue.php:42-58]()

## Validation Testing

The system includes comprehensive tests to ensure validation works correctly for all attribute types and scenarios.

### Testing Different Attribute Types

Tests verify that validation works correctly for:
- Boolean attributes
- Select/Multiselect attributes
- Date/Datetime attributes
- Price attributes
- File/Image attributes
- Text/Textarea attributes
- Checkbox attributes

### Testing Uniqueness Constraints

Tests verify that unique constraints are enforced correctly for different attribute scopes:
- Common attributes
- Locale-specific attributes
- Channel-specific attributes
- Channel and locale-specific attributes

Sources:
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php:341-625]()
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php:174-338]()

## Conclusion

The UnoPim product validation system provides robust validation for all product attributes, ensuring data integrity and consistency. The validation system is flexible and extensible, supporting various attribute types, unique constraints, and media validations. It integrates seamlessly with Laravel's validation framework while adding custom rules specific to product attributes.

For more information about product types, including how product attributes are defined for different product types, see [Product Types](#5.1).

---

# Page: Category Management

# Category Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/elasticsearch.php](config/elasticsearch.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/CategoryController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/CategoryController.php)
- [packages/Webkul/Admin/tests/Feature/Catalog/CategoryValuesTest.php](packages/Webkul/Admin/tests/Feature/Catalog/CategoryValuesTest.php)
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php](packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php)
- [packages/Webkul/AdminApi/src/Config/api-acl.php](packages/Webkul/AdminApi/src/Config/api-acl.php)
- [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryFieldTest.php](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryFieldTest.php)
- [packages/Webkul/Core/src/ElasticSearch.php](packages/Webkul/Core/src/ElasticSearch.php)
- [packages/Webkul/DataGrid/src/DataGrid.php](packages/Webkul/DataGrid/src/DataGrid.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php](packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php](packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php](packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php)
- [packages/Webkul/ElasticSearch/src/Observers/Category.php](packages/Webkul/ElasticSearch/src/Observers/Category.php)
- [packages/Webkul/ElasticSearch/src/Observers/Product.php](packages/Webkul/ElasticSearch/src/Observers/Product.php)
- [packages/Webkul/Installer/src/Console/Commands/Installer.php](packages/Webkul/Installer/src/Console/Commands/Installer.php)

</details>



The Category Management system in UnoPim enables the creation, organization, and management of hierarchical product categories. This document covers the structure of categories, their storage, associated fields, and integration with ElasticSearch for efficient searching and filtering.

For information about products and how they relate to categories, see [Product Management](#5).

## Overview

Categories in UnoPim provide the organizational structure for products with the following key features:

- Hierarchical tree structure with unlimited nesting levels
- Custom category fields for storing additional metadata
- Locale-specific category information for multilingual support
- ElasticSearch integration for high-performance search
- Administrative interface through CategoryDataGrid

## Category Data Model

Categories are structured hierarchically, with each category optionally having a parent category, creating a tree structure.

### Category Structure Diagram

```mermaid
graph TD
    Category -->|"parent_id"| Category
    Category -->|"has"| AdditionalData["additional_data (JSON)"]
    AdditionalData -->|"contains"| LocaleSpecific["locale_specific values"]
    AdditionalData -->|"contains"| Common["common values"]
    Category -->|"uses"| CategoryField["CategoryField"]
    CategoryField -->|"has"| FieldOptions["CategoryFieldOption"]
```

Sources:
- `packages/Webkul/Admin/tests/Feature/Catalog/CategoryValuesTest.php`

### Category Data Storage

Category data is stored in several related tables:

| Table | Purpose |
|-------|---------|
| categories | Core category data (ID, code, parent ID, additional_data) |
| category_fields | Custom fields that can be added to categories |
| category_field_options | Options for select-type category fields |
| category_field_translations | Translated names for category fields |
| category_field_option_translations | Translated labels for field options |

The `additional_data` column in the categories table is a JSON field with the following structure:

```json
{
  "common": {
    "field_code_1": "value",
    "field_code_2": "value"
  },
  "locale_specific": {
    "en_US": {
      "name": "English Name",
      "field_code_3": "English Value"
    },
    "fr_FR": {
      "name": "French Name",
      "field_code_3": "French Value"
    }
  }
}
```

Sources:
- `packages/Webkul/Admin/tests/Feature/Catalog/CategoryValuesTest.php:1-46`

## Category Fields

Category fields allow administrators to define custom attributes for categories, similar to product attributes but specific to categories.

### Supported Field Types

UnoPim supports multiple field types for categories:

| Field Type | Description |
|------------|-------------|
| text | Single-line text field |
| textarea | Multi-line text field (with optional WYSIWYG) |
| boolean | True/false field |
| select | Dropdown selection field with options |
| multiselect | Multiple selection field with options |
| datetime | Date and time field |
| date | Date-only field |
| image | Image upload field |
| file | File upload field |
| checkbox | Multiple checkbox field with options |

### Field Configuration Options

Each category field can be configured with the following properties:

- `code`: Unique identifier for the field
- `type`: Field type from the supported types
- `validation`: Optional validation rules (email, number, url, decimal, regex)
- `regex_pattern`: Custom regex pattern when validation is set to "regex"
- `is_required`: Whether the field is required
- `is_unique`: Whether the field value must be unique across categories
- `value_per_locale`: Whether the field stores different values per locale
- `enable_wysiwyg`: For textarea fields, enables rich text editing
- `section`: Where to display the field in the admin UI (left or right)

Sources:
- `packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryFieldTest.php:133-159`
- `packages/Webkul/Admin/tests/Feature/Catalog/CategoryValuesTest.php:92-246`

## Category DataGrid

The CategoryDataGrid provides the interface for viewing and managing categories in the admin UI, offering:

- Tabular display of categories
- Search functionality by name or code
- Filtering and sorting capabilities
- Actions for editing and deleting categories
- Mass actions for bulk operations

### DataGrid Implementation

The CategoryDataGrid is configured with the following properties:

```php
protected $primaryColumn = 'category_id';
protected $sortColumn = 'name';
protected $sortOrder = 'asc';
protected $extraFilters = ['locales'];
```

The grid displays three main columns:
- Display name (showing full hierarchical path)
- Category name
- Category code

Sources:
- `packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:12-107`
- `packages/Webkul/DataGrid/src/DataGrid.php`

## ElasticSearch Integration

Categories are indexed in ElasticSearch for improved search performance, especially with large category sets.

### Category ElasticSearch Integration Flow

```mermaid
graph TD
    CategoryController -->|"create/update/delete"| CategoryRepository
    CategoryRepository -->|"save"| CategoryModel["Category Model"]
    CategoryModel -->|"fires events"| CategoryObserver
    CategoryObserver -->|"index document"| ElasticSearch["ElasticSearch Index"]
    IndexCommand["unopim:category:index"] -->|"rebuild index"| ElasticSearch
    ClearCommand["unopim:elastic:clear"] -->|"delete index"| ElasticSearch
    CategoryDataGrid -->|"search"| ElasticSearch
    ElasticSearch -->|"results"| CategoryDataGrid
```

Sources:
- `packages/Webkul/ElasticSearch/src/Observers/Category.php`
- `packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php`
- `packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php`

### Indexing Process

Categories are indexed in ElasticSearch through three mechanisms:

1. **Automatic Indexing**: When categories are created, updated, or deleted, observers automatically update the ElasticSearch index
2. **Bulk Indexing**: The `unopim:category:index` command performs full indexing of all categories
3. **Index Clearing**: The `unopim:elastic:clear` command removes existing indices

The ElasticSearch category index includes:
- Basic category data (id, code)
- Locale-specific category names
- Additional data in the correct structure for efficient searching
- Parent-child relationships

Sources:
- `packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php:25-249`
- `packages/Webkul/ElasticSearch/src/Observers/Category.php:10-73`

### Search Implementation

When ElasticSearch is enabled, the CategoryDataGrid uses it for searching and filtering:

```php
public function processRequest(): void
{
    if (! config('elasticsearch.enabled')) {
        parent::processRequest();
        return;
    }
    
    // ElasticSearch query processing
    // ...
}
```

The implementation provides:
- Filtering by category name and code
- Full-text search capability
- Proper handling of locale-specific data
- Fallback to database queries when ElasticSearch is disabled

Sources:
- `packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:160-219`
- `packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:224-335`

## Category Management Operations

### Database Operations

The CategoryController (`CategoryController.php`) handles all CRUD operations:

- **List Categories**: `index()` method displays the category DataGrid
- **Create Category**: `create()` and `store()` methods handle category creation
- **Edit Category**: `edit()` and `update()` methods handle category editing
- **Delete Category**: `destroy()` method handles single category deletion
- **Mass Delete**: `massDestroy()` method handles bulk deletion

### Category Validation

Categories are validated during creation and updates with these rules:

- Category codes must be unique
- Required fields must have values
- Field values must match their validation rules
- Unique fields must have unique values across categories
- Locale-specific values are properly stored and don't overwrite values in other locales
- File and image uploads must meet security requirements
- Root categories for channels cannot be deleted or have parents changed

Sources:
- `packages/Webkul/Admin/src/Http/Controllers/Catalog/CategoryController.php:32-255`
- `packages/Webkul/Admin/tests/Feature/Catalog/CategoryValuesTest.php:48-67`

## Command Line Tools

UnoPim provides several CLI commands for category management:

| Command | Purpose |
|---------|---------|
| `unopim:category:index` | Index all categories into ElasticSearch |
| `unopim:elastic:clear` | Clear the ElasticSearch index |
| `unopim:install` | Initial setup including category indexing |

Sources:
- `packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php:17-252`
- `packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php:11-87`
- `packages/Webkul/Installer/src/Console/Commands/Installer.php:139-144`

## API Integration

Category Management provides API endpoints with access controlled by the ACL system:

| Permission | Description |
|------------|-------------|
| `api.catalog.categories` | General category access |
| `api.catalog.categories.create` | Create categories |
| `api.catalog.categories.edit` | Edit categories |

Sources:
- `packages/Webkul/AdminApi/src/Config/api-acl.php:86-98`

## Configuration

ElasticSearch integration is configured through environment variables and the `elasticsearch.php` configuration file:

```php
'enabled'    => env('ELASTICSEARCH_ENABLED', false) == 'true' ? true : false,
'prefix'     => env('ELASTICSEARCH_INDEX_PREFIX', env('APP_NAME')),
```

When enabled, category operations automatically use ElasticSearch for improved performance.

Sources:
- `config/elasticsearch.php:1-77`
- `packages/Webkul/Core/src/ElasticSearch.php`

The Category Management system provides a flexible and powerful way to organize products, with support for hierarchical structures, custom fields, multi-language content, and efficient search capabilities through ElasticSearch integration.

---

# Page: Attribute Management

# Attribute Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php)
- [packages/Webkul/Admin/src/Http/Requests/UserForm.php](packages/Webkul/Admin/src/Http/Requests/UserForm.php)
- [packages/Webkul/Admin/src/Resources/views/settings/users/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/users/index.blade.php)
- [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php)
- [packages/Webkul/Attribute/src/Models/Attribute.php](packages/Webkul/Attribute/src/Models/Attribute.php)
- [packages/Webkul/Category/src/Models/CategoryField.php](packages/Webkul/Category/src/Models/CategoryField.php)
- [packages/Webkul/Core/src/Config/visitor.php](packages/Webkul/Core/src/Config/visitor.php)
- [packages/Webkul/Core/src/Resources/lang/en_US/validation.php](packages/Webkul/Core/src/Resources/lang/en_US/validation.php)
- [packages/Webkul/Core/src/Rules/FileMimeExtensionMatch.php](packages/Webkul/Core/src/Rules/FileMimeExtensionMatch.php)
- [packages/Webkul/Core/src/Rules/FileOrImageValidValue.php](packages/Webkul/Core/src/Rules/FileOrImageValidValue.php)

</details>



The Attribute Management system in UnoPim provides the foundation for defining and organizing product characteristics. Attributes are the building blocks that describe product features such as name, description, price, color, size, material, and many other properties. This page documents how attributes are structured, managed, and utilized within the UnoPim system.

For information about product management that uses these attributes, see [Product Management](#5).

## Core Concepts

Attributes in UnoPim are structured properties that define what kind of data can be stored for products. Each attribute has a specific type (text, select, boolean, etc.) and validation rules. Attributes are organized into groups, which are then assigned to attribute families. Products are created based on these attribute families.

```mermaid
graph TD
    subgraph "Attribute Management Structure"
        AF["Attribute Family"]
        AG["Attribute Group"]
        A["Attribute"]
        AO["Attribute Option"]
        
        AF -->|"contains"| AG
        AG -->|"contains"| A
        A -->|"may have"| AO
    end
    
    subgraph "Product Usage"
        P["Product"]
        PV["Product Value"]
        
        P -->|"belongs to"| AF
        P -->|"has values for"| A
        A -->|"defines"| PV
    end
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php](), [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php]()

## Attribute Model

The core of the attribute system is the `Attribute` model which defines the structure and behavior of product attributes.

```mermaid
classDiagram
    class Attribute {
        +string code
        +string type
        +boolean enable_wysiwyg
        +integer position
        +boolean is_required
        +boolean is_unique
        +string validation
        +string regex_pattern
        +boolean value_per_locale
        +boolean value_per_channel
        +attributeTypeFields
        +getValidationRules()
        +fieldTypeValidations()
        +isLocaleBasedAttribute()
        +isChannelBasedAttribute()
        +isLocaleAndChannelBasedAttribute()
    }
    class AttributeOption {
        +integer attribute_id
        +integer position
        +string admin_name
    }
    Attribute "1" -- "*" AttributeOption : has
    note for Attribute "TranslatableModel with name as translatable field"
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php:20-426]()

## Attribute Types

UnoPim supports a wide range of attribute types to handle different kinds of product data. Each type maps to a specific database value field.

| Attribute Type | Database Field | Description |
|----------------|----------------|-------------|
| text | text_value | Simple text input |
| textarea | text_value | Multi-line text input |
| price | float_value | Price values with decimal validation |
| boolean | boolean_value | True/false values |
| select | integer_value | Single selection from predefined options |
| multiselect | text_value | Multiple selections from predefined options |
| datetime | datetime_value | Date and time values |
| date | date_value | Date values only |
| file | text_value | File uploads with validation |
| image | text_value | Image uploads with validation |
| checkbox | text_value | Multiple boolean values |

These mappings are defined in the `attributeTypeFields` property of the Attribute model:

```php
public $attributeTypeFields = [
    'text'        => 'text_value',
    'textarea'    => 'text_value',
    'price'       => 'float_value',
    'boolean'     => 'boolean_value',
    'select'      => 'integer_value',
    'multiselect' => 'text_value',
    'datetime'    => 'datetime_value',
    'date'        => 'date_value',
    'file'        => 'text_value',
    'image'       => 'text_value',
    'checkbox'    => 'text_value',
];
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php:61-73]()

## Attribute Families and Groups

Attributes are organized into logical groups (like Basic Information, Media, Pricing, etc.) and these groups are combined into attribute families. Products are created based on attribute families, which determine what attributes a product will have.

```mermaid
graph TD
    subgraph "Attribute Organization"
        AF["AttributeFamily (e.g., Clothing)"]
        AG1["AttributeGroup (e.g., Basic Info)"]
        AG2["AttributeGroup (e.g., Media)"]
        AG3["AttributeGroup (e.g., Pricing)"]
        
        A1["Attribute: name (text)"]
        A2["Attribute: description (textarea)"]
        A3["Attribute: images (image)"]
        A4["Attribute: price (price)"]
        A5["Attribute: color (select)"]
        
        AF -->|"contains"| AG1
        AF -->|"contains"| AG2
        AF -->|"contains"| AG3
        
        AG1 -->|"contains"| A1
        AG1 -->|"contains"| A2
        AG1 -->|"contains"| A5
        AG2 -->|"contains"| A3
        AG3 -->|"contains"| A4
    end
```

Sources: [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php:65-163]()

## Validation System

UnoPim provides robust validation for attribute values based on the attribute type and configuration. The validation framework uses Laravel's validation system extended with custom rules.

### Basic Validation Rules

Validation rules are generated through the `getValidationRules()` method, which combines:

1. Type-specific validations
2. Required validation if `is_required` is true
3. Unique validation if `is_unique` is true
4. Custom validation based on the `validation` property

```php
public function getValidationRules(?string $currentChannelCode = null, ?string $currentLocaleCode = null, ?int $id = null, bool $withUniqueValidation = true)
{
    $validations = $this->fieldTypeValidations();
    
    $validations[] = $this->is_required ? 'required' : 'nullable';
    
    // Additional rules based on type and configuration...
    
    return $validations;
}
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php:152-188]()

### Type-Specific Validations

The `fieldTypeValidations()` method provides type-specific validation rules:

```mermaid
graph TD
    subgraph "Type-Specific Validation Rules"
        AT["Attribute Type"]
        
        BT["Boolean Type"]
        DT["Datetime Type"]
        DateT["Date Type"]
        ST["Select Type"]
        MST["Multiselect Type"]
        CT["Checkbox Type"]
        FT["File Type"]
        IT["Image Type"]
        GT["Gallery Type"]
        
        AT -->|"boolean"| BT["BooleanString rule"]
        AT -->|"datetime"| DT["date_format:Y-m-d H:i:s"]
        AT -->|"date"| DateT["date & date_format:Y-m-d"]
        AT -->|"select/multiselect"| ST["AttributeOptionRule"]
        AT -->|"checkbox"| CT["AttributeOptionRule"]
        AT -->|"file"| FT["FileOrImageValidValue"]
        AT -->|"image/gallery"| IT["FileOrImageValidValue with isImage=true"]
    end
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php:385-425]()

### File and Image Validation

File and image attributes have specialized validation rules:

1. Size limits configurable in system settings
2. Mime type validation
3. Extension validation using `FileMimeExtensionMatch` rule
4. File existence checks for stored paths

```php
// Example of file/image validation rules generation
public function getValidationsOnlyMedia(): array
{
    $validations = [];

    if ($this->is_required) {
        $validations[] = 'required';
    }

    if ($this->type === 'file') {
        $validations[] = 'file';
        $validations[] = 'max:'.(core()->getConfigData('catalog.products.attribute.file_attribute_upload_size') ?? '2048');
    }

    if ($this->type === 'image') {
        $validations[] = 'file';
        $validations[] = 'mimes:bmp,jpeg,jpg,png';
        $retVal = core()->getConfigData('catalog.products.attribute.image_attribute_upload_size') ?? '2048';

        if ($retVal) {
            $validations[] = 'max:'.$retVal.'';
        }
    }

    $validations[] = new FileOrImageValidValue(isImage: $this->type != AttributeTypes::FILE_ATTRIBUTE_TYPE, isMultiple: $this->type === AttributeTypes::GALLERY_ATTRIBUTE_TYPE);

    return $validations;
}
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php:193-219](), [packages/Webkul/Core/src/Rules/FileOrImageValidValue.php:12-95]()

## Locale and Channel Support

Attributes can be configured to have different values based on:

1. **Locale** - Different values for different languages
2. **Channel** - Different values for different sales channels
3. **Both** - Different values for each locale-channel combination

This is controlled by the `value_per_locale` and `value_per_channel` flags in the Attribute model.

```mermaid
graph TD
    A["Attribute"]
    A -->|"value_per_locale=false<br>value_per_channel=false"| C["Common Value<br>(Same across all locales/channels)"]
    A -->|"value_per_locale=true<br>value_per_channel=false"| L["Locale-Specific Values<br>(Different per language)"]
    A -->|"value_per_locale=false<br>value_per_channel=true"| CH["Channel-Specific Values<br>(Different per channel)"]
    A -->|"value_per_locale=true<br>value_per_channel=true"| LCH["Channel-Locale Specific Values<br>(Different per channel-locale combination)"]
```

The Attribute model provides helper methods to determine attribute scope:

```php
public function isLocaleBasedAttribute(): bool
{
    return (bool) $this->value_per_locale;
}

public function isChannelBasedAttribute(): bool
{
    return (bool) $this->value_per_channel;
}

public function isLocaleAndChannelBasedAttribute(): bool
{
    return (bool) ($this->isLocaleBasedAttribute() && $this->isChannelBasedAttribute());
}
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php:232-259]()

## Product Value Storage

Product values are stored in a structured JSON format in the database. The attribute system provides methods to access and set values in this structure based on the attribute's configuration.

### Value Storage Structure

```mermaid
graph TD
    PV["Product Values (JSON)"]
    
    C["common: {...}"]
    LS["locale_specific: {...}"]
    CS["channel_specific: {...}"]
    CLS["channel_locale_specific: {...}"]
    
    PV --> C
    PV --> LS
    PV --> CS
    PV --> CLS
    
    LS --> L1["en_US: { attr1: value, ... }"]
    LS --> L2["fr_FR: { attr1: value, ... }"]
    
    CS --> CH1["web: { attr2: value, ... }"]
    CS --> CH2["mobile: { attr2: value, ... }"]
    
    CLS --> CL1["web: { en_US: { attr3: value }, fr_FR: { attr3: value } }"]
    CLS --> CL2["mobile: { en_US: { attr3: value }, fr_FR: { attr3: value } }"]
```

### Value Access and Manipulation

The Attribute model provides helper methods for accessing and setting values:

1. `getValueFromProductValues()` - Retrieves a value from the product values structure
2. `setProductValue()` - Sets a value in the product values structure
3. `getFlatAttributeName()` - Gets the flat name for the attribute in forms
4. `getAttributeInputFieldName()` - Gets the formatted input name for forms
5. `getJsonPath()` - Gets the path used to access the value in JSON column 

```php
// Example of how attribute values are retrieved based on scope
public function getValueFromProductValues(
    array $values,
    string $currentChannelCode,
    string $currentLocaleCode
): mixed {
    if ($this->isLocaleAndChannelBasedAttribute()) {
        return $values['channel_locale_specific'][$currentChannelCode][$currentLocaleCode][$this->code] ?? null;
    }

    if ($this->isChannelBasedAttribute()) {
        return $values['channel_specific'][$currentChannelCode][$this->code] ?? null;
    }

    if ($this->isLocaleBasedAttribute()) {
        return $values['locale_specific'][$currentLocaleCode][$this->code] ?? null;
    }

    return $values['common'][$this->code] ?? null;
}
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php:264-342]()

## Integration with Other Components

The attribute system integrates with various other components of the UnoPim system:

1. **Product Management** - Products are based on attribute families and store values for attributes
2. **Category Management** - Similar attribute concept is used for category fields
3. **ElasticSearch** - Attributes are indexed for efficient searching
4. **DataGrid** - Attributes can be configured to be usable in product data grids
5. **API** - Attributes are exposed through the API layer

The system also supports localization using the `astrotomic/laravel-translatable` package to provide multilingual capabilities for attribute names.

## Conclusion

The Attribute Management system provides a flexible and powerful foundation for defining product characteristics in UnoPim. By supporting various types of data, complex validation rules, and multi-locale/multi-channel scenarios, it enables the creation of rich product information structures that can meet diverse business requirements.

---

# Page: API

# API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php)
- [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php)
- [packages/Webkul/AdminApi/src/Config/api.php](packages/Webkul/AdminApi/src/Config/api.php)
- [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php)
- [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ConfigurableProductController.php](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ConfigurableProductController.php)
- [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ProductController.php](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ProductController.php)
- [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php)
- [packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php](packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php)
- [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php](packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php)
- [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryTest.php](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryTest.php)
- [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiConfigurableProductTest.php](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiConfigurableProductTest.php)
- [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiProductTest.php](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiProductTest.php)
- [packages/Webkul/Product/src/Validator/ProductValuesValidator.php](packages/Webkul/Product/src/Validator/ProductValuesValidator.php)
- [packages/Webkul/Product/src/Validator/Rule/AttributeValueRule.php](packages/Webkul/Product/src/Validator/Rule/AttributeValueRule.php)

</details>



This page documents the REST API of the UnoPim system, which provides programmatic access to manage product information, categories, attributes, and other resources. The API follows RESTful practices and uses JSON for request and response formats.

For information about the Admin UI interface, see [Admin Interface](#4).

## API Architecture

The UnoPim API is built using a layered architecture that provides a clear separation of concerns and promotes maintainability. The API follows a controller-datasource-repository pattern where controllers handle HTTP requests, data sources manage data transformation, and repositories interact with the database.

```mermaid
graph TD
    subgraph "API Clients"
        Client["External Client"]
    end

    subgraph "API Layer"
        Router["Laravel Router"]
        Middleware["API Middleware<br/>- Authentication<br/>- JSON Acceptance<br/>- Locale"]
        Controllers["API Controllers<br/>(SimpleProductController,<br/>CategoryController, etc.)"]
    end

    subgraph "Data Processing"
        DataSources["ApiDataSource Classes<br/>(SimpleProductDataSource,<br/>CategoryDataSource, etc.)"]
        Validators["Validators<br/>(ProductValuesValidator,<br/>AttributeValueRule, etc.)"]
    end

    subgraph "Data Access"
        Repositories["Repositories<br/>(ProductRepository,<br/>CategoryRepository, etc.)"]
        Models["Models<br/>(Product, Category, etc.)"]
        DB[("Database")]
    end

    Client --> Router
    Router --> Middleware
    Middleware --> Controllers
    Controllers --> DataSources
    Controllers --> Validators
    DataSources --> Repositories
    Validators --> Repositories
    Repositories --> Models
    Models --> DB
```

Sources: [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php](packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php), [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ProductController.php](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ProductController.php), [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php)

### API Request Flow

1. **Client sends request**: External systems make HTTP requests to the API endpoints
2. **Middleware processing**: Requests pass through middleware for authentication, JSON validation, and locale handling
3. **Controller action**: The appropriate controller method processes the request
4. **Validation**: Input data is validated using custom validators
5. **Data retrieval/manipulation**: Controllers use repositories to interact with database models
6. **Response formatting**: Data is formatted by data sources and returned as JSON

## Authentication

The UnoPim API uses OAuth 2.0 via Laravel Passport for authentication. API clients need to obtain access tokens to make authenticated requests.

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Auth as "OAuth Server"
    participant API as "API Endpoints"
    
    Client->>Auth: Request access token with credentials
    Auth->>Client: Return access_token and refresh_token
    Client->>API: Request with Authorization: Bearer {access_token}
    API->>Client: Return requested resource
    
    Note over Client, API: When token expires
    
    Client->>Auth: Request new token with refresh_token
    Auth->>Client: Return new access_token
```

Token configuration is defined in the environment settings:

- `ACCESS_TOKEN_TTL`: Default 3600 seconds (1 hour)
- `REFRESH_TOKEN_TTL`: Default 3600 seconds (1 hour)

Sources: [.env.example:63-64](.env.example:63-64), [packages/Webkul/AdminApi/src/Config/api.php](packages/Webkul/AdminApi/src/Config/api.php), [packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php:103-117](packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php:103-117)

## API Resources and Endpoints

The API provides access to various resources through dedicated endpoints. All endpoints are prefixed with `/api` and require authentication.

### Catalog Resources

| Resource | Description |
|----------|-------------|
| Products | Manage simple and configurable products |
| Categories | Manage product categories |
| Attributes | Manage product attributes |
| Attribute Families | Manage attribute families |
| Attribute Groups | Manage attribute groups |
| Category Fields | Manage category fields and options |
| Media Files | Upload and manage product and category media |

### Product Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products` | List simple products |
| GET | `/api/products/{code}` | Get a simple product by SKU |
| POST | `/api/products` | Create a simple product |
| PUT | `/api/products/{code}` | Update a simple product |
| PATCH | `/api/products/{sku}` | Partially update a simple product |
| DELETE | `/api/products/{code}` | Delete a simple product |
| GET | `/api/configrable-products` | List configurable products |
| GET | `/api/configrable-products/{code}` | Get a configurable product by SKU |
| POST | `/api/configrable-products` | Create a configurable product |
| PUT | `/api/configrable-products/{code}` | Update a configurable product |
| PATCH | `/api/configrable-products/{code}` | Partially update a configurable product |

### Category Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/categories` | List categories |
| GET | `/api/categories/{code}` | Get a category by code |
| POST | `/api/categories` | Create a category |
| PUT | `/api/categories/{code}` | Update a category |
| PATCH | `/api/categories/{code}` | Partially update a category |
| DELETE | `/api/categories/{code}` | Delete a category |

Sources: [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:81-89](packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:81-89), [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:59-66](packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:59-66), [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:93-99](packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:93-99)

## Request and Response Format

### Request Format

Requests to the API should use JSON format and include the appropriate HTTP headers:

```
Accept: application/json
Content-Type: application/json
Authorization: Bearer {access_token}
```

### Response Format

API responses are in JSON format and follow a consistent structure:

#### Success Response

```json
{
  "success": true,
  "message": "Operation successful message",
  "data": { ... }  // For GET requests
}
```

#### Error Response

```json
{
  "success": false,
  "message": "Error message",
  "errors": { ... }  // Validation errors
}
```

#### Pagination

List endpoints return paginated results with metadata:

```json
{
  "data": [ ... ],
  "current_page": 1,
  "last_page": 10,
  "total": 100,
  "links": {
    "first": "...",
    "last": "...",
    "next": "...",
    "prev": "..."
  }
}
```

## Working with Products

The API allows for managing different product types, primarily simple products and configurable products (with variants).

### Product Data Structure

```mermaid
graph TD
    subgraph "Product Structure"
        Product["Product"]
        sku["sku: string"]
        status["status: boolean"]
        type["type: string<br/>(simple, configurable)"]
        family["family: string<br/>(attribute family code)"]
        values["values: object"]
        additional["additional: object"]
    end
    
    subgraph "Product Values"
        common["common: object<br/>(sku, name, etc.)"]
        categories["categories: array"]
        locale_specific["locale_specific: object"]
        channel_specific["channel_specific: object"]
        channel_locale_specific["channel_locale_specific: object"]
        associations["associations: object"]
    end
    
    Product --> sku
    Product --> status
    Product --> type
    Product --> family
    Product --> values
    Product --> additional
    
    values --> common
    values --> categories
    values --> locale_specific
    values --> channel_specific
    values --> channel_locale_specific
    values --> associations
```

Sources: [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php:235-257](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php:235-257), [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiProductTest.php:18-64](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiProductTest.php:18-64)

### Creating a Simple Product

To create a simple product, send a POST request to `/api/products` with the product data:

```json
{
  "status": true,
  "family": "default",
  "values": {
    "common": {
      "sku": "simple-product-123",
      "name": "Simple Product",
      "price": {
        "USD": "19.99"
      }
    },
    "categories": ["category-code-1", "category-code-2"]
  }
}
```

### Working with Configurable Products

Configurable products have multiple variants with different attribute combinations:

```json
{
  "status": true,
  "family": "default",
  "values": {
    "common": {
      "sku": "config-product-123",
      "name": "Configurable Product"
    }
  },
  "super_attributes": ["size", "color"]
}
```

Once the configurable product is created, you can add variants to it:

```json
{
  "parent": "config-product-123",
  "family": "default",
  "values": {
    "common": {
      "sku": "variant-123"
    }
  },
  "variant": {
    "attributes": {
      "size": "small",
      "color": "blue"
    }
  }
}
```

Sources: [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php:69-136](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php:69-136), [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ConfigurableProductController.php:44-100](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ConfigurableProductController.php:44-100)

## Working with Categories

The API provides endpoints to manage product categories, which can be hierarchical.

### Category Data Structure

```mermaid
graph TD
    subgraph "Category Structure"
        Category["Category"]
        code["code: string"]
        parent["parent: string<br/>(parent category code)"]
        additional_data["additional_data: object"]
    end
    
    subgraph "Additional Data"
        common["common: object"]
        locale_specific["locale_specific: object<br/>{locale_code: {name: string, ...}}"]
    end
    
    Category --> code
    Category --> parent
    Category --> additional_data
    
    additional_data --> common
    additional_data --> locale_specific
```

Sources: [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php:54-65](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php:54-65), [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryTest.php:14-39](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryTest.php:14-39)

### Creating a Category

To create a category, send a POST request to `/api/categories` with the category data:

```json
{
  "code": "new-category",
  "parent": "parent-category-code",
  "additional_data": {
    "locale_specific": {
      "en_US": {
        "name": "New Category"
      }
    }
  }
}
```

### Updating a Category

To update a category, send a PUT request to `/api/categories/{code}` with the updated data. For partial updates, use PATCH:

```json
{
  "parent": "new-parent-category",
  "additional_data": {
    "locale_specific": {
      "en_US": {
        "name": "Updated Category Name"
      }
    }
  }
}
```

Sources: [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:97-132](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:97-132), [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:206-264](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:206-264)

## Validation

The API uses validation to ensure data integrity. Validation errors are returned with appropriate error messages.

### Product Validation

Products are validated for:
- Required fields (SKU, attribute family)
- Unique fields (SKU, other unique attributes)
- Attribute-specific validations (data types, formats)
- Super attributes (for configurable products)

### Category Validation

Categories are validated for:
- Required fields (code)
- Unique fields (code)
- Parent-child relationships (preventing circular references)
- Root category constraints (categories linked to channels)

```mermaid
graph TD
    subgraph "Validation Process"
        Request["API Request"]
        Controller["Controller"]
        Validation["Validation Layer"]
        ValidationRules["Validation Rules<br/>- Required Fields<br/>- Unique Values<br/>- Type Checking<br/>- Relationships"]
        Repository["Repository"]
        
        Request --> Controller
        Controller --> Validation
        Validation --> ValidationRules
        Validation -->|Valid| Repository
        Validation -->|Invalid| ErrorResponse["Error Response<br/>(422 Unprocessable Entity)"]
    end
```

Sources: [packages/Webkul/Product/src/Validator/ProductValuesValidator.php](packages/Webkul/Product/src/Validator/ProductValuesValidator.php), [packages/Webkul/Product/src/Validator/Rule/AttributeValueRule.php](packages/Webkul/Product/src/Validator/Rule/AttributeValueRule.php)

## Error Handling

The API uses standard HTTP status codes and consistent error responses:

| Status Code | Description |
|-------------|-------------|
| 200 | OK - Request succeeded |
| 201 | Created - Resource was successfully created |
| 400 | Bad Request - Invalid request format or parameters |
| 401 | Unauthorized - Authentication failure |
| 404 | Not Found - Resource not found |
| 422 | Unprocessable Entity - Validation errors |
| 500 | Internal Server Error - Server-side error |

Error responses include detailed messages to help diagnose and fix issues:

```json
{
  "success": false,
  "message": "The given data was invalid.",
  "errors": {
    "values.common.sku": ["The sku field is required."],
    "family": ["The selected family is invalid."]
  }
}
```

Sources: [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php:22-36](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php:22-36), [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:56-88](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:56-88)

## Filtering and Pagination

The API supports filtering data by various parameters and paginating results for list endpoints.

### Filtering

The data sources implement filtering capabilities through the `operatorByFilter` method, which supports various operators:

- Equals (`=`)
- In List (`IN`)
- Not In List (`NOT IN`)

Filters can be applied to different fields depending on the resource.

### Pagination

List endpoints return paginated results with metadata for navigation:

```json
{
  "data": [...],
  "current_page": 1,
  "last_page": 5,
  "total": 100,
  "links": {
    "first": "...",
    "last": "...",
    "next": "...",
    "prev": "..."
  }
}
```

Sources: [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php:148-168](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php:148-168), [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php:113-138](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php:113-138)

---

# Page: Catalog API

# Catalog API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php)
- [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php)
- [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php)
- [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ConfigurableProductController.php](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ConfigurableProductController.php)
- [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ProductController.php](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ProductController.php)
- [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php)
- [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php](packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php)
- [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryTest.php](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryTest.php)
- [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiConfigurableProductTest.php](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiConfigurableProductTest.php)
- [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiProductTest.php](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiProductTest.php)
- [packages/Webkul/Product/src/Validator/ProductValuesValidator.php](packages/Webkul/Product/src/Validator/ProductValuesValidator.php)
- [packages/Webkul/Product/src/Validator/Rule/AttributeValueRule.php](packages/Webkul/Product/src/Validator/Rule/AttributeValueRule.php)

</details>



The Catalog API provides programmatic access to manage products and categories within the UnoPim system. It allows external systems to create, retrieve, update, and delete catalog data using standard HTTP methods.

For information about API authentication, see [Authentication](#8.2).

## Overview

The Catalog API is part of the broader API architecture in UnoPim, serving as the interface for managing product and category data. It follows RESTful principles with JSON requests and responses.

```mermaid
graph TD
    subgraph "API Clients"
        ExtSys["External Systems"]
        Mobile["Mobile Apps"]
        WebApps["Web Applications"]
    end

    subgraph "Catalog API Layer"
        Auth["Authentication Middleware"]
        Routes["API Routes"]
        ProdCtrl["Product Controllers"]
        CatCtrl["Category Controller"]
        DataSrc["Data Sources"]
    end

    subgraph "Core Services"
        Repos["Repositories"]
        Validators["Validators"]
        Models["Data Models"]
    end

    subgraph "Storage"
        DB[("Database")]
        ES["ElasticSearch"]
    end

    ExtSys & Mobile & WebApps --> Auth
    Auth --> Routes
    Routes --> ProdCtrl & CatCtrl
    
    ProdCtrl & CatCtrl --> DataSrc
    DataSrc --> Repos
    ProdCtrl & CatCtrl --> Validators
    
    Repos --> Models
    Models <--> DB
    Models <--> ES
```

Sources: [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:13-101]()

## API Endpoints

The Catalog API provides the following main endpoint groups:

| Resource Type | Base Path | Description |
|---------------|-----------|-------------|
| Products | `/products` | Manage simple products |
| Configurable Products | `/configrable-products` | Manage configurable products with variants |
| Categories | `/categories` | Manage product categories |

All API routes are protected by authentication middleware and follow a consistent URL pattern.

Sources: [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:59-66](), [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:82-89](), [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:93-99]()

## Product API

The Product API handles two main product types:
- Simple products (standalone products)
- Configurable products (products with variants)

```mermaid
classDiagram
    class ProductController {
        +updateProduct()
        +sanitizeData()
        +patchProduct()
        +findProductOr404()
        +findFamilyOr404()
    }
    
    class SimpleProductController {
        +index()
        +get()
        +store()
        +update()
        +partialUpdate()
        +delete()
    }
    
    class ConfigurableProductController {
        +index()
        +get()
        +store()
        +update()
        +partialUpdate()
    }
    
    ProductController <|-- SimpleProductController
    ProductController <|-- ConfigurableProductController
    
    class ProductDataSource {
        +prepareApiQueryBuilder()
        +formatData()
        +getByCode()
        +operatorByFilter()
        +normalizeProduct()
    }
    
    SimpleProductController --> ProductDataSource
    ConfigurableProductController --> ProductDataSource
```

Sources: [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ProductController.php:13-434](), [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php:13-242](), [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ConfigurableProductController.php:13-209]()

### Product API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/products` | List all simple products |
| GET | `/products/{code}` | Get a specific simple product by SKU |
| POST | `/products` | Create a new simple product |
| PUT | `/products/{code}` | Update a simple product |
| PATCH | `/products/{sku}` | Partially update a simple product |
| DELETE | `/products/{code}` | Delete a simple product |
| GET | `/configrable-products` | List all configurable products |
| GET | `/configrable-products/{code}` | Get a specific configurable product by SKU |
| POST | `/configrable-products` | Create a new configurable product |
| PUT | `/configrable-products/{code}` | Update a configurable product |
| PATCH | `/configrable-products/{code}` | Partially update a configurable product |

Sources: [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:82-89](), [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:93-99]()

### Product Data Structure

The product data structure in requests and responses includes:

```json
{
  "sku": "product-sku",
  "status": true,
  "parent": null,
  "family": "attribute-family-code",
  "type": "simple",
  "additional": {},
  "values": {
    "common": {
      "sku": "product-sku",
      "name": "Product Name",
      "price": {...}
    },
    "locale_specific": {...},
    "channel_specific": {...},
    "channel_locale_specific": {...},
    "categories": ["category-code1", "category-code2"],
    "associations": {
      "related_products": ["related-sku1", "related-sku2"],
      "cross_sells": [...],
      "up_sells": [...]
    }
  }
}
```

For configurable products, additional fields exist:

```json
{
  "super_attributes": ["color", "size"],
  "variants": [
    {
      "sku": "variant-sku",
      "attributes": {
        "color": "red",
        "size": "medium"
      }
    }
  ]
}
```

Sources: [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiProductTest.php:16-64](), [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiConfigurableProductTest.php:13-66]()

### Product API Implementation

The Product API is implemented using a controller hierarchy where `ProductController` provides common functionality, while `SimpleProductController` and `ConfigurableProductController` handle type-specific operations.

Data retrieval is abstracted through DataSource classes that prepare database queries, apply filters, and format responses:

```mermaid
sequenceDiagram
    participant Client
    participant Routes as "API Routes"
    participant Controller as "ProductController"
    participant DataSource as "ProductDataSource"
    participant Validator as "ProductValuesValidator"
    participant Repo as "ProductRepository"
    participant DB as "Database"

    Client->>Routes: GET /products/{code}
    Routes->>Controller: get(code)
    Controller->>DataSource: getByCode(code)
    DataSource->>Repo: findByField('sku', code)
    Repo->>DB: Query
    DB-->>Repo: Product Data
    Repo-->>DataSource: Product Model
    DataSource-->>Controller: Formatted Product
    Controller-->>Client: JSON Response
    
    Client->>Routes: POST /products
    Routes->>Controller: store()
    Controller->>Validator: validate(data)
    Validator-->>Controller: Validation Result
    Controller->>Repo: create(data)
    Repo->>DB: Insert
    DB-->>Repo: Result
    Repo-->>Controller: Product Model
    Controller-->>Client: Success Response
```

Sources: [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php:18-37](), [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php:30-257]()

## Category API

The Category API allows management of product categories, including their hierarchical structure.

```mermaid
classDiagram
    class CategoryController {
        +index()
        +get()
        +store()
        +update()
        +partialUpdate()
        +delete()
        +sanitizeInput()
        +isRelatedToChannel()
        +getParentIdByCode()
    }
    
    class CategoryDataSource {
        +prepareApiQueryBuilder()
        +formatData()
        +getByCode()
        +operatorByFilter()
    }
    
    CategoryController --> CategoryDataSource
    
    class CategoryValidator {
        +validate()
    }
    
    CategoryController --> CategoryValidator
```

Sources: [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:16-275](), [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php:9-160]()

### Category API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/categories` | List all categories |
| GET | `/categories/{code}` | Get a specific category by code |
| POST | `/categories` | Create a new category |
| PUT | `/categories/{code}` | Update a category |
| PATCH | `/categories/{code}` | Partially update a category |
| DELETE | `/categories/{code}` | Delete a category |

Sources: [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:59-66]()

### Category Data Structure

The category data in requests and responses follows this format:

```json
{
  "code": "category-code",
  "parent": "parent-category-code",
  "additional_data": {
    "locale_specific": {
      "en": {
        "name": "Category Name",
        "description": "Category Description"
      }
    },
    "common": {
      "status": true,
      "other_field": "value"
    }
  }
}
```

Sources: [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryTest.php:17-39](), [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryTest.php:67-88]()

### Category API Implementation

The Category API follows a similar architecture to the Product API, using a controller to handle HTTP requests and a data source to abstract database operations.

```mermaid
sequenceDiagram
    participant Client
    participant Routes as "API Routes"
    participant Controller as "CategoryController"
    participant Validator as "CategoryValidator"
    participant DataSource as "CategoryDataSource"
    participant Repo as "CategoryRepository"
    participant DB as "Database"

    Client->>Routes: GET /categories
    Routes->>Controller: index()
    Controller->>DataSource: toJson()
    DataSource->>Repo: queryBuilder()
    Repo->>DB: Query
    DB-->>Repo: Categories
    Repo-->>DataSource: Collection
    DataSource-->>Controller: Formatted Data
    Controller-->>Client: JSON Response
    
    Client->>Routes: POST /categories
    Routes->>Controller: store()
    Controller->>Validator: validate(data)
    Validator-->>Controller: Validation Result
    Controller->>Controller: sanitizeInput(data)
    Controller->>Repo: create(data)
    Repo->>DB: Insert
    DB-->>Repo: Result
    Repo-->>Controller: Category Model
    Controller-->>Client: Success Response
```

Sources: [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:32-37](), [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:98-132]()

## Data Validation

Both product and category API requests undergo validation before processing. This ensures data integrity and consistency.

### Product Validation

Product validation is handled by the `ProductValuesValidator` and related classes, which validate different sections of product data:

- Common values (non-channel, non-locale specific)
- Channel-specific values
- Locale-specific values
- Channel and locale specific values
- Category associations
- Product associations

The validator checks data types, required fields, and business rules like uniqueness.

```mermaid
graph TD
    subgraph "Product Validation"
        ProdVal["ProductValuesValidator"]
        SectionVal["SectionsValidator"]
        CommonVal["CommonValuesValidator"]
        ChanLocVal["ChannelLocaleValuesValidator"]
        ChanVal["ChannelValuesValidator"]
        LocVal["LocaleValuesValidator"]
        CatVal["ProductCategoriesValidator"]
        AssocVal["ProductAssociationsValidator"]
    end

    ProdVal --> SectionVal
    ProdVal --> CommonVal
    ProdVal --> ChanLocVal
    ProdVal --> ChanVal
    ProdVal --> LocVal
    ProdVal --> CatVal
    ProdVal --> AssocVal
    
    subgraph "Attribute Validation"
        AttrValRule["AttributeValueRule"]
        AttrService["AttributeService"]
    end
    
    CommonVal & ChanLocVal & ChanVal & LocVal --> AttrValRule
    AttrValRule --> AttrService
```

Sources: [packages/Webkul/Product/src/Validator/ProductValuesValidator.php:10-167](), [packages/Webkul/Product/src/Validator/Rule/AttributeValueRule.php:10-115]()

### Category Validation

Category validation is simpler than product validation but still ensures data integrity:

- Validates category codes are unique
- Checks parent-child relationships
- Validates that channel root categories cannot be edited to have parents
- Sanitizes input for secure storage

Sources: [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:113-116](), [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:156-160](), [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:177-201]()

## Error Handling

The API uses standard HTTP status codes and consistent error response formats. Common error responses include:

| Status Code | Error Type | Description |
|-------------|------------|-------------|
| 401 | Unauthenticated | Authentication required |
| 404 | Not Found | Resource not found |
| 422 | Validation Error | Request data failed validation |
| 500 | Server Error | Unexpected server error |

Example error response:

```json
{
  "success": false,
  "message": "Validation failed",
  "errors": {
    "values.common.sku": ["The sku field is required"]
  }
}
```

Success responses include:

```json
{
  "success": true,
  "message": "Product created successfully"
}
```

Sources: [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiProductTest.php:85-92](), [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiProductTest.php:142-149](), [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryTest.php:54-62]()

## Data Flow and Processing

The following diagram illustrates the complete request processing flow for the Catalog API:

```mermaid
flowchart TD
    Request[/"API Request"/] --> Auth{Authentication}
    Auth -- Fail --> Unauthorized[/"401 Unauthorized"/]
    Auth -- Success --> Route["Route Resolution"]
    Route --> Controller["Controller Method"]
    Controller --> Validation{Validation}
    Validation -- Fail --> ValidationError[/"422 Validation Error"/]
    Validation -- Success --> Processing["Process Request"]
    
    Processing --> FindResource{Find Resource?}
    FindResource -- Yes --> Update["Update Resource"]
    FindResource -- No --> Create["Create Resource"]
    FindResource -- Delete --> Delete["Delete Resource"]
    
    Update --> SaveToDB["Save to Database"]
    Create --> SaveToDB
    Delete --> RemoveFromDB["Remove from Database"]
    
    SaveToDB --> FormatResponse["Format Response"]
    RemoveFromDB --> FormatResponse
    
    FormatResponse --> Response[/"API Response"/]
```

Sources: [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php:69-135](), [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:98-132]()

## Conclusion

The Catalog API provides a comprehensive interface for managing products and categories in the UnoPim system. It follows RESTful principles, with consistent endpoints, request/response formats, and error handling. The API is designed to be used by external systems, mobile apps, and web applications that need to integrate with the UnoPim catalog.

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/ChannelAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/ChannelAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/CurrencyAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/CurrencyAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/LocaleAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/LocaleAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php)
- [packages/Webkul/AdminApi/src/Config/api.php](packages/Webkul/AdminApi/src/Config/api.php)
- [packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php](packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php)
- [packages/Webkul/User/src/Database/Factories/AdminFactory.php](packages/Webkul/User/src/Database/Factories/AdminFactory.php)
- [packages/Webkul/User/tests/Feature/RoleTest.php](packages/Webkul/User/tests/Feature/RoleTest.php)
- [packages/Webkul/User/tests/Feature/UserTest.php](packages/Webkul/User/tests/Feature/UserTest.php)

</details>



This document describes the authentication and authorization mechanisms used in the UnoPim system's API. It focuses on how clients authenticate with the API, how tokens are managed, and how permissions are enforced. For information about user management, see [User Management](#11).

## Overview

The UnoPim API employs a token-based authentication system built on Laravel Passport for secure API access. The system uses OAuth 2.0 for authentication and a comprehensive Access Control List (ACL) system for authorization.

```mermaid
flowchart TD
    subgraph "Authentication Flow"
        Client["API Client"]
        Auth["OAuth Authentication"]
        Token["Access Token"]
        API["Protected API Endpoints"]
        Refresh["Refresh Token Flow"]
        
        Client -->|"Login Request"| Auth
        Auth -->|"Issues"| Token
        Token -->|"Authorizes"| API
        Token -->|"Expires"| Refresh
        Refresh -->|"Issues New"| Token
    end
```

Sources: [packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php:104-114](), [.env.example:63-64]()

## API Authentication

UnoPim implements OAuth 2.0 authentication via Laravel Passport, allowing API clients to obtain access tokens through a standardized authorization flow.

### Token Configuration

The system issues two types of tokens:

| Token Type    | Default Lifetime | Environment Variable |
|---------------|------------------|----------------------|
| Access Token  | 3600 seconds (1 hour) | ACCESS_TOKEN_TTL   |
| Refresh Token | 3600 seconds (1 hour) | REFRESH_TOKEN_TTL  |

These values can be configured in the environment settings to adjust token lifetimes according to security requirements.

Sources: [.env.example:63-64](), [packages/Webkul/AdminApi/src/Config/api.php:1-6]()

### Authentication Setup

The authentication system is configured in the AdminApiServiceProvider, which:

1. Loads OAuth keys from a secure location
2. Enables password grant authentication
3. Uses a custom Client model
4. Sets token expiration times based on configuration

```mermaid
flowchart TD
    subgraph "Authentication Components"
        AdminApiProvider["AdminApiServiceProvider"]
        PassportConfig["Passport Configuration"]
        ClientModel["Client Model"]
        TokenSettings["Token Settings"]
        Middleware["Authentication Middleware"]
        
        AdminApiProvider -->|"configures"| PassportConfig
        AdminApiProvider -->|"registers"| Middleware
        PassportConfig -->|"uses"| ClientModel
        PassportConfig -->|"applies"| TokenSettings
        Middleware -->|"enforces"| PassportConfig
    end
```

Sources: [packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php:103-117]()

### Authentication Middleware

The system uses several middleware components to secure API requests:

- `accept.json`: Ensures requests are expecting JSON responses
- `request.locale`: Handles localization for API requests
- `api.scope`: Verifies API access scopes and permissions

Sources: [packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php:20-24]()

## Authorization

After authentication, the system enforces authorization through a comprehensive Access Control List (ACL) system.

### Role-Based Access Control

Access to API endpoints is controlled through roles and permissions. Each admin user is assigned a role that determines what actions they can perform.

```mermaid
flowchart TD
    subgraph "Authorization System"
        User["Admin User"]
        Role["Role"]
        Permissions["Permissions"]
        ACLSystem["ACL System"]
        APIEndpoint["API Endpoint"]
        
        User -->|"has"| Role
        Role -->|"contains"| Permissions
        APIEndpoint -->|"requires"| Permissions
        ACLSystem -->|"checks"| Permissions
        ACLSystem -->|"grants/denies access to"| APIEndpoint
    end
```

Sources: [packages/Webkul/User/tests/Feature/RoleTest.php:45-78](), [packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php:151-180]()

### Permission Types

The UnoPim system supports two types of permission configurations:

1. **All**: Grants access to all system resources
2. **Custom**: Allows granular permission selection for specific operations

When creating or editing roles, administrators can choose the permission type and, if using Custom, select individual permissions.

Sources: [packages/Webkul/User/tests/Feature/RoleTest.php:45-78]()

### ACL Implementation

The ACL system is implemented as a tree structure that defines all available permissions. The API checks these permissions before allowing access to protected endpoints.

```mermaid
flowchart TD
    subgraph "ACL Verification Flow"
        Request["API Request"]
        AuthMiddleware["Authentication Middleware"]
        ACLMiddleware["ACL Middleware"]
        Controller["API Controller"]
        Response["API Response"]
        
        Request -->|"passes through"| AuthMiddleware
        AuthMiddleware -->|"validates token"| ACLMiddleware
        ACLMiddleware -->|"checks permissions"| Controller
        Controller -->|"returns"| Response
    end
```

Sources: [packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php:151-180](), [packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php:1-75]()

## Testing Authentication

The system includes comprehensive tests for authentication and authorization. These tests verify:

1. User login functionality
2. Token issuance and validation
3. Permission checks for protected routes
4. Role assignment and management

Sources: [packages/Webkul/User/tests/Feature/UserTest.php:1-399](), [packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php:1-75]()

## Authentication Environment Configuration

Authentication settings can be configured through environment variables:

```
ACCESS_TOKEN_TTL=3600
REFRESH_TOKEN_TTL=3600
```

These settings determine how long tokens remain valid before requiring renewal.

Sources: [.env.example:63-64]()

## Practical Implementation

When implementing a client that needs to access the UnoPim API:

1. Obtain client credentials or use password grant authentication
2. Request an access token
3. Include the token in all API requests as a Bearer token
4. Implement token refresh logic to maintain sessions
5. Handle permission errors appropriately

When the token expires, use the refresh token to obtain a new access token without requiring the user to log in again.

---

# Page: Magic AI

# Magic AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Config/system.php](packages/Webkul/Admin/src/Config/system.php)
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php](packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php)
- [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php](packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/edit.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/field-type.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/field-type.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/magic-ai/field/model.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/magic-ai/field/model.blade.php)
- [packages/Webkul/Admin/src/Routes/rest-routes.php](packages/Webkul/Admin/src/Routes/rest-routes.php)
- [packages/Webkul/Core/src/Traits/CoreConfigField.php](packages/Webkul/Core/src/Traits/CoreConfigField.php)
- [packages/Webkul/MagicAI/src/MagicAI.php](packages/Webkul/MagicAI/src/MagicAI.php)
- [packages/Webkul/MagicAI/src/Services/AIModel.php](packages/Webkul/MagicAI/src/Services/AIModel.php)

</details>



Magic AI is an integrated feature in UnoPim that provides AI-powered content and image generation capabilities to enhance product information management. This system leverages various AI providers (OpenAI, Groq, and Ollama) to automatically generate product descriptions, category content, and product images based on user prompts.

For information about specific implementations of content generation, see [Content Generation](#9.1). For details on image generation capabilities, see [Image Generation](#9.2).

## Architecture Overview

The Magic AI system integrates with the Admin UI and Product/Category Management systems to provide AI generation capabilities throughout the UnoPim platform.

```mermaid
graph TD
    subgraph "Admin UI"
        TinyMCE["TinyMCE Editor"]
        MediaUpload["Media Upload"]
        AIButton["AI Generation Button"]
    end

    subgraph "Magic AI System"
        AIController["MagicAIController"]
        MagicAIService["MagicAI Service"]
        PromptService["Prompt Service"]
        ModelService["AIModel Service"]
        
        subgraph "AI Provider Adapters"
            OpenAIAdapter["OpenAI Service"]
            GroqAdapter["Groq Service"]
            OllamaAdapter["Ollama Service"]
        end
    end

    subgraph "External AI APIs"
        OpenAIAPI["OpenAI API"]
        GroqAPI["Groq API"]
        OllamaAPI["Ollama API"]
    end

    subgraph "UnoPim Core"
        ProductMgmt["Product Management"]
        CategoryMgmt["Category Management"]
        AttributeMgmt["Attribute Management"]
    end

    TinyMCE -- "Text generation" --> AIButton
    MediaUpload -- "Image generation" --> AIButton
    AIButton --> AIController
    
    AIController --> MagicAIService
    AIController --> PromptService
    AIController --> ModelService
    
    PromptService --> ProductMgmt
    PromptService --> CategoryMgmt
    PromptService --> AttributeMgmt
    
    MagicAIService --> OpenAIAdapter
    MagicAIService --> GroqAdapter
    MagicAIService --> OllamaAdapter
    
    OpenAIAdapter --> OpenAIAPI
    GroqAdapter --> GroqAPI
    OllamaAdapter --> OllamaAPI
```

Sources: [packages/Webkul/MagicAI/src/MagicAI.php](), [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php](), [packages/Webkul/MagicAI/src/Services/AIModel.php]()

## Components and Services

### MagicAI Service

The core service responsible for interacting with AI providers. It provides a unified interface for making requests to different AI platforms.

Key capabilities:
- Set AI platform (OpenAI, Groq, Ollama)
- Set model for generation
- Set prompts for content or image generation
- Generate text content through the `ask()` method
- Generate images through the `images()` method

```mermaid
classDiagram
    class MagicAI {
        +MAGIC_OPEN_AI: "openai"
        +MAGIC_GROQ_AI: "groq"
        +MAGIC_OLLAMA_AI: "ollama"
        +setPlatForm(platform): self
        +setModel(model): self
        +setPrompt(prompt, fieldType): self
        +setTemperature(temperature): self
        +ask(): string
        +images(options): array
        -getModelInstance(): Provider
    }
    
    class OpenAI {
        +ask(): string
        +images(options): array
    }
    
    class Groq {
        +ask(): string
    }
    
    class Ollama {
        +ask(): string
    }
    
    MagicAI --> OpenAI: creates
    MagicAI --> Groq: creates
    MagicAI --> Ollama: creates
```

Sources: [packages/Webkul/MagicAI/src/MagicAI.php:10-183]()

### AIModel Service

This service is responsible for retrieving and managing AI model information. Key capabilities include:

- Fetching available AI models from providers
- Validating API credentials
- Formatting model information for the UI
- Providing default models when API access is unavailable

Sources: [packages/Webkul/MagicAI/src/Services/AIModel.php:1-202]()

### Magic AI Controller

Handles HTTP requests for AI operations through a set of RESTful API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/magic-ai/model` | GET | Retrieve all supported AI models |
| `/magic-ai/validate-credential` | GET | Validate API credentials |
| `/magic-ai/available-model` | GET | Get models available for current platform |
| `/magic-ai/suggestion-values` | GET | Get attribute suggestions for prompts |
| `/magic-ai/content` | POST | Generate AI content |
| `/magic-ai/image` | POST | Generate AI images |
| `/magic-ai/default-prompt` | GET | Get default prompts |

Sources: [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:1-194](), [packages/Webkul/Admin/src/Routes/rest-routes.php:38-52]()

## Content Generation Flow

The content generation process involves several components working together to produce AI-generated text:

```mermaid
sequenceDiagram
    participant User
    participant TinyMCE as "TinyMCE Editor"
    participant AIModal as "Magic AI Modal"
    participant Controller as "MagicAIController"
    participant PromptSvc as "Prompt Service"
    participant MagicAI as "MagicAI Service"
    participant AIProvider as "AI Provider API"

    User->>TinyMCE: Click Magic AI button
    TinyMCE->>AIModal: Open modal
    User->>AIModal: Select model
    User->>AIModal: Enter prompt
    User->>AIModal: Submit
    AIModal->>Controller: POST /magic-ai/content
    Controller->>PromptSvc: getPrompt(prompt, resourceId, resourceType)
    PromptSvc->>Controller: Enhanced prompt with context
    Controller->>MagicAI: setModel(model)
    Controller->>MagicAI: setPlatForm(platform)
    Controller->>MagicAI: setPrompt(prompt)
    MagicAI->>AIProvider: Request content generation
    AIProvider->>MagicAI: Return generated content
    MagicAI->>Controller: Return formatted content
    Controller->>AIModal: Display generated content
    User->>AIModal: Review and click Apply
    AIModal->>TinyMCE: Insert content into editor
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:1-517](), [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:94-124]()

## Image Generation Flow

The image generation process specifically leverages OpenAI's DALL-E models:

```mermaid
sequenceDiagram
    participant User
    participant MediaUpload as "Media Upload"
    participant AIModal as "Magic AI Image Modal"
    participant Controller as "MagicAIController"
    participant PromptSvc as "Prompt Service"
    participant MagicAI as "MagicAI Service"
    participant OpenAI as "OpenAI API"

    User->>MediaUpload: Click Generate with AI
    MediaUpload->>AIModal: Open modal
    User->>AIModal: Select DALL-E model (2 or 3)
    User->>AIModal: Configure parameters (size, quality, count)
    User->>AIModal: Enter prompt
    User->>AIModal: Submit
    AIModal->>Controller: POST /magic-ai/image
    Controller->>PromptSvc: getPrompt(prompt, resourceId, resourceType)
    PromptSvc->>Controller: Enhanced prompt
    Controller->>MagicAI: setModel(model)
    Controller->>MagicAI: setPlatForm("openai")
    Controller->>MagicAI: setPrompt(prompt)
    MagicAI->>OpenAI: Request image generation with options
    OpenAI->>MagicAI: Return generated images
    MagicAI->>Controller: Return image data
    Controller->>AIModal: Display generated images
    User->>AIModal: Select desired image(s)
    User->>AIModal: Click Apply
    AIModal->>MediaUpload: Add selected images to upload
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:1-760](), [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:126-176]()

## Configuration and Setup

Magic AI requires configuration before use. Settings are available in the Admin UI under Configuration > General > Magic AI.

### Configuration Options

| Section | Field | Description |
|---------|-------|-------------|
| Settings | Enabled | Enable/disable Magic AI functionality |
| Settings | AI Platform | Select AI provider (OpenAI, Groq, Ollama) |
| Settings | API Key | API key for the selected platform |
| Settings | Organization | Organization ID (for OpenAI) |
| Settings | API Domain | API domain endpoint |
| Settings | API Model | Select available models for use |
| Image Generation | Enabled | Enable/disable AI image generation |

### Model Configuration

The system supports different models based on the selected AI platform:

1. **OpenAI Models**: GPT models for text (gpt-4o, gpt-3.5-turbo, etc.) and DALL-E models for images
2. **Groq Models**: Various LLM models including Llama, Mistral, etc.
3. **Ollama Models**: Open-source models for local deployment

Model validation occurs through the `/magic-ai/validate-credential` API endpoint, which tests the provided credentials against the platform's API.

Sources: [packages/Webkul/Admin/src/Config/system.php:15-77](), [packages/Webkul/Admin/src/Resources/views/configuration/magic-ai/field/model.blade.php:1-145]()

## UI Integration

### TinyMCE Integration

Magic AI integrates with the TinyMCE editor through a custom button in the toolbar that opens the AI generation modal:

1. A "Magic" button is added to the TinyMCE toolbar
2. Clicking the button opens a modal for AI content generation
3. The modal provides model selection, default prompts, and custom prompt input
4. Generated content can be reviewed and applied to the editor

Sources: [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:1-517]()

### Media Upload Integration

Image generation is integrated into the media upload component:

1. The upload button shows an option to "Generate with AI"
2. Selecting this opens the AI image generation modal
3. The modal allows selection of DALL-E models and configuration options
4. Generated images can be previewed, selected, and applied to the product

Sources: [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:1-760]()

## Enhanced Prompting

Magic AI includes features to enhance prompts with contextual information:

1. **Attribute Suggestions**: Users can insert product or category attributes into prompts using the `@` symbol
2. **Default Prompts**: Predefined prompts for common content generation needs
3. **Context-Aware Prompting**: The prompt service enhances user input with product or category context

This creates more relevant generated content by including specific product or category information in the prompts.

Sources: [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:77-103](), [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:238-264]()

## AI Provider Support

### OpenAI Integration

Full support for:
- Text generation with GPT models
- Image generation with DALL-E 2 and DALL-E 3
- Model selection and validation

### Groq Integration

Support for:
- Text generation with various LLM models
- Model selection and validation

### Ollama Integration

Support for:
- Text generation with open-source models
- Local deployment options

Each provider is implemented through a dedicated service class that handles the specific API requirements of that platform.

Sources: [packages/Webkul/MagicAI/src/MagicAI.php:146-174]()

## Usage in UnoPim

Magic AI is primarily used in the following contexts within UnoPim:

1. **Product Management**: Generate product descriptions, features, specifications, and images
2. **Category Management**: Generate category descriptions and promotional content
3. **Marketing Content**: Generate SEO descriptions, meta tags, and promotional copy

The integration with both product and category management allows for consistent AI-enhanced content across the product information management system.

---

# Page: Content Generation

# Content Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Config/system.php](packages/Webkul/Admin/src/Config/system.php)
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php](packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php)
- [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php](packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/edit.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/field-type.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/field-type.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/magic-ai/field/model.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/magic-ai/field/model.blade.php)
- [packages/Webkul/Admin/src/Routes/rest-routes.php](packages/Webkul/Admin/src/Routes/rest-routes.php)
- [packages/Webkul/Core/src/Traits/CoreConfigField.php](packages/Webkul/Core/src/Traits/CoreConfigField.php)
- [packages/Webkul/MagicAI/src/MagicAI.php](packages/Webkul/MagicAI/src/MagicAI.php)
- [packages/Webkul/MagicAI/src/Services/AIModel.php](packages/Webkul/MagicAI/src/Services/AIModel.php)

</details>



This document describes the AI-powered text content generation feature in UnoPim, which enables automatic creation of product descriptions, category texts, and other textual content. For information about AI-powered image generation, see [Image Generation](#9.2).

## Purpose and Overview

The Content Generation feature integrates Large Language Models (LLMs) directly into the admin interface, allowing users to automatically generate high-quality textual content for product descriptions, category details, and other text fields. This reduces the manual effort required for content creation while maintaining quality and consistency.

Key capabilities:
- Seamless integration with the TinyMCE editor
- Support for multiple AI providers (OpenAI, Groq, Ollama)
- Customizable prompts with entity metadata integration
- Default prompt templates for common use cases

```mermaid
flowchart TD
    A["User edits text field"] --> B["Clicks Magic AI button"]
    B --> C["Selects model & enters prompt"]
    C --> D["System enhances prompt with context"]
    D --> E["Request sent to AI provider"]
    E --> F["AI generates content"]
    F --> G["Content displayed for review"]
    G --> H["User applies content to field"]
```

Sources:
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:1-516]()
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:95-124]()

## System Architecture

The Content Generation feature is built on a modular architecture that supports multiple AI providers and integrates with the TinyMCE editor used throughout the admin interface.

```mermaid
graph TD
    subgraph "Admin UI"
        TinyMCE["TinyMCE Editor"]
        AIButton["Magic AI Button"]
        AIModal["AI Modal"]
        PromptField["Prompt Input"]
        ModelSelector["Model Selector"]
    end

    subgraph "Controller Layer"
        MagicAIController["MagicAIController"]
    end

    subgraph "Service Layer"
        MagicAIFacade["MagicAI Facade"]
        PromptService["Prompt Service"]
        AIModelService["AIModel Service"]
    end

    subgraph "Provider Services"
        OpenAIService["OpenAI Service"]
        GroqService["Groq Service"]
        OllamaService["Ollama Service"]
    end

    subgraph "External APIs"
        OpenAIAPI["OpenAI API"]
        GroqAPI["Groq API"]
        OllamaAPI["Ollama API"]
    end

    TinyMCE --> AIButton
    AIButton --> AIModal
    AIModal --> PromptField
    AIModal --> ModelSelector
    
    AIModal --> MagicAIController
    
    MagicAIController --> MagicAIFacade
    MagicAIController --> PromptService
    MagicAIController --> AIModelService
    
    MagicAIFacade --> OpenAIService
    MagicAIFacade --> GroqService
    MagicAIFacade --> OllamaService
    
    OpenAIService --> OpenAIAPI
    GroqService --> GroqAPI
    OllamaService --> OllamaAPI
```

Sources:
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:14-183]()
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:1-194]()
- [packages/Webkul/MagicAI/src/MagicAI.php:1-183]()
- [packages/Webkul/MagicAI/src/Services/AIModel.php:1-202]()

## Configuration

Before using the Content Generation feature, you need to configure the AI provider settings:

1. Navigate to **Configuration > General > Magic AI**
2. Enable Magic AI by toggling the switch
3. Select an AI Platform:
   - OpenAI (requires API key)
   - Groq (requires API key)
   - Ollama (requires local deployment)
4. Enter your API Key and other credentials
5. Configure which AI models to make available
6. Save the configuration

### Configuration Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| Enabled | Enable/disable the Magic AI features | true |
| AI Platform | The AI provider to use | openai, groq, ollama |
| API Key | Authentication key for the provider | sk-... |
| Organization | Organization ID (for OpenAI) | org-... |
| API Domain | Custom domain for the API | api.openai.com |
| API Models | Available models to use | gpt-4, gpt-3.5-turbo |

Sources:
- [packages/Webkul/Admin/src/Config/system.php:15-64]()
- [packages/Webkul/Admin/src/Resources/views/configuration/magic-ai/field/model.blade.php:1-144]()

## Using Content Generation

The Content Generation feature is available in any TinyMCE editor throughout the admin interface, including product descriptions, category descriptions, and other rich text fields.

### Step-by-Step Usage

1. Open a text field that uses the TinyMCE editor
2. Click the Magic AI button in the editor toolbar (wand icon)
3. In the Magic AI modal:
   - Select an AI model from the dropdown
   - Choose a default prompt template (optional)
   - Enter your prompt, describing the content you want
   - Use @ mentions to reference entity attributes
4. Click Generate
5. Review the generated content in the preview area
6. Click Apply to insert the content into the editor
7. Edit the content as needed and save

```mermaid
sequenceDiagram
    participant User
    participant TinyMCE as "TinyMCE Editor"
    participant AIModal as "Magic AI Modal"
    participant Controller as "MagicAIController"
    participant API as "AI Provider API"

    User->>TinyMCE: Open editor
    User->>TinyMCE: Click Magic AI button
    TinyMCE->>AIModal: Open modal
    AIModal->>User: Display model options & prompt field
    
    User->>AIModal: Select model
    User->>AIModal: Enter prompt
    User->>AIModal: Click Generate
    
    AIModal->>Controller: Send request (generate method)
    Controller->>API: Process request with enhanced prompt
    API->>Controller: Return generated content
    Controller->>AIModal: Display content
    
    User->>AIModal: Review content
    User->>AIModal: Click Apply
    AIModal->>TinyMCE: Insert content
    TinyMCE->>User: Display updated content
```

Sources:
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:20-183]()
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:352-419]()
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:457-491]()

## Prompt Engineering

The prompt system is designed to help users create effective prompts that generate high-quality content. It includes default prompt templates and support for dynamic entity properties through @ mentions.

### Default Prompt Templates

The system provides pre-defined prompt templates for common content generation scenarios, which you can select from the dropdown in the AI modal. These templates are defined in the system configuration and translated for the current locale.

```php
// From MagicAIController.php
public function defaultPrompt()
{
    $prompts = config('default_prompts');
    $translatedPrompts = [];

    foreach ($prompts as $value) {
        $translatedPrompts[] = [
            'prompt' => trans($value['prompt']),
            'title'  => trans($value['title']),
        ];
    }

    return new JsonResponse([
        'prompts' => $translatedPrompts,
    ]);
}
```

### Dynamic Entity Properties with @ Mentions

You can include metadata about the current entity in your prompts using @ mentions:

1. In the prompt field, type @ to see available properties
2. Select a property to include it in your prompt
3. The system will replace these with actual values when processing the prompt

Example attributes that can be referenced:
- `@name` - The product/category name
- `@price` - The product price
- `@sku` - The product SKU
- `@brand` - The product brand
- `@description` - The existing description

This allows for highly contextual prompt generation that takes into account the specific details of the product or category being edited.

Sources:
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:93-101]()
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:409-418]()
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:71-90]()
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:178-193]()

## Supported AI Providers and Models

The Content Generation feature supports multiple AI providers and models through a flexible integration architecture.

### Provider Support

| Provider | Description | Integration Method |
|----------|-------------|-------------------|
| OpenAI   | Cloud-based commercial LLMs | API with authentication |
| Groq     | Fast inference for open models | API with authentication |
| Ollama   | Self-hosted open-source models | Local API endpoint |

### Default Models

The system includes support for the following models by default, with actual availability dependent on your provider:

- GPT-4o
- GPT-4o-mini
- GPT-3.5-turbo
- Llama3
- Mistral
- Starling
- Llama2
- Dolphin-phi
- Other provider-specific models

The `AIModel` service is responsible for fetching the available models from the configured provider and filtering them appropriately for text generation.

Sources:
- [packages/Webkul/MagicAI/src/Services/AIModel.php:24-41]()
- [packages/Webkul/MagicAI/src/MagicAI.php:147-165]()
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:61-66]()

## Technical Implementation

### Request Flow

1. The TinyMCE editor includes a Magic AI button added through the editor setup:
   ```javascript
   editor.ui.registry.addButton('aibutton', {
       text: "@lang('admin::app.components.tinymce.ai-btn-tile')",
       icon: 'magic',
       enabled: self.ai.enabled,
       onAction: function () {
           // Open AI modal
       }
   });
   ```

2. The modal form submits to the MagicAIController through axios:
   ```javascript
   this.$axios.post("{{ route('admin.magic_ai.content') }}", {
       prompt: params['prompt'],
       model: params['model'],
       resource_id: this.resourceId,
       resource_type: this.getResourceType(),
       field_type: 'tinymce',
       locale: "{{ core()->getRequestedLocaleCode() }}",
       channel: "{{ core()->getRequestedChannelCode() }}",
   })
   ```

3. The controller processes the request, enriches the prompt, and forwards to the appropriate service:
   ```php
   $prompt = $this->promptService->getPrompt(
       request()->input('prompt'),
       request()->input('resource_id'),
       request()->input('resource_type')
   );

   $response = MagicAI::setModel(request()->input('model'))
       ->setPlatForm(core()->getConfigData('general.magic_ai.settings.ai_platform'))
       ->setPrompt($prompt)
       ->ask();
   ```

4. The response is returned and displayed in the modal, where the user can apply it to the editor.

### HTML Formatting

The system automatically formats generated content appropriately for the field type. For TinyMCE fields, it generates HTML-formatted content with proper paragraph tags, lists, and other HTML elements by appending special instructions to the prompt:

```php
// From MagicAI.php
public function setPrompt(string $prompt, string $fieldType = 'tinymce'): self
{
    $this->prompt = $fieldType == 'tinymce' ? 
        $prompt.' '.self::SUFFIX_HTML_PROMPT : 
        $prompt.' '.self::SUFFIX_TEXT_PROMPT;

    return $this;
}

// Constants defining the formatting instructions
const SUFFIX_HTML_PROMPT = 'Generate a response using HTML formatting only. Do not include Markdown or any non-HTML syntax.';
const SUFFIX_TEXT_PROMPT = 'Generate a response in plain text only, avoiding Markdown or any other formatting.';
```

Sources:
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:352-369]()
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:95-117]()
- [packages/Webkul/MagicAI/src/MagicAI.php:120-125]()
- [packages/Webkul/MagicAI/src/MagicAI.php:18-20]()

## Troubleshooting

Common issues and their solutions:

### API Authentication Errors
- Check that your API key is correct in the configuration
- Verify your organization ID if using OpenAI
- Ensure the API domain is correct for your provider

### Model Not Available
- Verify the model is supported by your selected provider
- Check if the model is included in your API access level
- Refresh the model list by validating credentials in the configuration

### Poor Content Quality
- Improve your prompt by being more specific
- Include more context using @ mentions
- Try a different model or adjust the configuration
- Break complex content into smaller generations

Sources:
- [packages/Webkul/Admin/src/Resources/views/configuration/magic-ai/field/model.blade.php:107-130]()
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:117-122]()

## API Reference

The content generation feature exposes several API endpoints in the MagicAIController:

| Route | Method | Description |
|-------|--------|-------------|
| `admin.magic_ai.model` | GET | Get list of available AI models |
| `admin.magic_ai.validate_credential` | GET | Validate API credentials |
| `admin.magic_ai.available_model` | GET | Get filtered list of available models |
| `admin.magic_ai.suggestion_values` | GET | Get available entity attributes for @ mentions |
| `admin.magic_ai.content` | POST | Generate text content |
| `admin.magic_ai.default_prompt` | GET | Get default prompt templates |

Sources:
- [packages/Webkul/Admin/src/Routes/rest-routes.php:38-52]()
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:12-194]()

---

# Page: Image Generation

# Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Config/system.php](packages/Webkul/Admin/src/Config/system.php)
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php](packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php)
- [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php](packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/edit.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/field-type.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/field-type.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/magic-ai/field/model.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/magic-ai/field/model.blade.php)
- [packages/Webkul/Admin/src/Routes/rest-routes.php](packages/Webkul/Admin/src/Routes/rest-routes.php)
- [packages/Webkul/Core/src/Traits/CoreConfigField.php](packages/Webkul/Core/src/Traits/CoreConfigField.php)
- [packages/Webkul/MagicAI/src/MagicAI.php](packages/Webkul/MagicAI/src/MagicAI.php)
- [packages/Webkul/MagicAI/src/Services/AIModel.php](packages/Webkul/MagicAI/src/Services/AIModel.php)

</details>



## Purpose and Overview

The Image Generation feature in UnoPim allows administrators to create AI-generated images directly within the product and category management interfaces. This feature leverages OpenAI's DALL-E models to generate high-quality images based on text prompts, eliminating the need for external image creation tools or designers for many common product visualization needs.

This document covers the configuration, usage, and technical implementation of the AI image generation capability. For information about AI-powered text content generation, see [Content Generation](#9.1).

Sources: [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:32-46](), [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:126-176]()

## Configuration

Before using the Image Generation feature, it must be properly configured in the system settings.

### Prerequisites

1. OpenAI API key with access to DALL-E models
2. Magic AI module enabled in system configuration

### System Configuration Steps

1. Navigate to Configuration > General > Magic AI
2. Enable the Magic AI module
3. Set AI Platform to "OpenAI" (Image generation is currently only supported with OpenAI)
4. Enter your OpenAI API key and Organization ID (if applicable)
5. Enable Image Generation in the Image Generation section

```mermaid
flowchart TD
    subgraph "Configuration Path"
        A["Admin Dashboard"] --> B["Configuration"]
        B --> C["General"]
        C --> D["Magic AI"]
        D --> E["Settings"]
        E --> F["Enable Magic AI: Yes"]
        E --> G["AI Platform: OpenAI"]
        E --> H["API Key: ****"]
        D --> I["Image Generation"]
        I --> J["Enable Image Generation: Yes"]
    end
```

The configuration settings are stored in the core_config_data table and can be accessed via the following configuration keys:
- `general.magic_ai.settings.enabled`
- `general.magic_ai.settings.ai_platform`
- `general.magic_ai.settings.api_key`
- `general.magic_ai.settings.organization`
- `general.magic_ai.image_generation.enabled`

Sources: [packages/Webkul/Admin/src/Config/system.php:15-77](), [packages/Webkul/Admin/src/Resources/views/configuration/magic-ai/field/model.blade.php:1-144]()

## User Interface and Workflow

### Image Generation Interface

The image generation feature is integrated into the standard media upload component, allowing AI-generated images to be used anywhere product or category images are required.

```mermaid
sequenceDiagram
    participant User as "Admin User"
    participant UI as "Image Upload Component"
    participant Modal as "AI Generation Modal"
    participant API as "Magic AI API"
    participant OpenAI as "OpenAI DALL-E API"
    
    User->>UI: Click upload image
    UI->>User: Show upload options
    User->>UI: Select "Generate with AI"
    UI->>Modal: Open AI image generation modal
    User->>Modal: Enter prompt
    User->>Modal: Configure settings (model, size, quality)
    User->>Modal: Click "Generate"
    Modal->>API: Send generation request
    API->>OpenAI: Forward request to DALL-E
    OpenAI->>API: Return generated images
    API->>Modal: Display generated images
    User->>Modal: Select desired images
    User->>Modal: Click "Apply"
    Modal->>UI: Add selected images to media library
```

### Available Models and Options

The image generation component supports the following configuration options:

| Option | Description | Available Values |
|--------|-------------|------------------|
| Model | The AI model used for generation | DALL-E 2, DALL-E 3 |
| Number of Images | Number of images to generate (DALL-E 2 only) | 1-10 |
| Size | Dimensions of generated images | 1024x1024, 1024x1792, 1792x1024 |
| Quality | Image quality setting (DALL-E 3 only) | standard, hd |

Sources: [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:166-346]()

### Prompt Enhancement

The prompt input field includes a special feature that allows inserting product or category attributes using the `@` symbol. This helps create more relevant and detailed prompts by incorporating actual product data.

```mermaid
flowchart LR
    subgraph "Prompt Enhancement"
        A["Prompt Field"] --> B["User types '@'"]
        B --> C["Suggestion dropdown appears"]
        C --> D["User selects attribute"]
        D --> E["Attribute token added to prompt"]
        E --> F["Token replaced with actual value"]
        F --> G["Complete prompt sent to AI"]
    end
```

Example prompt with attribute tokens:
```
Create a product image showing a @product_name in @color against a white background
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:243-260](), [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:68-90]()

## Backend Architecture

The Image Generation feature follows a layered architecture pattern that separates concerns between the UI components, controllers, and service classes.

```mermaid
classDiagram
    class VMediaImages {
        -images
        -ai
        -aiModels
        +toggleImageAIModal()
        +fetchModels()
        +fetchSuggestionValues()
        +generate()
        +apply()
    }
    
    class MagicAIController {
        +model()
        +validateCredential()
        +availableModel()
        +suggestionValues()
        +content()
        +image()
        +defaultPrompt()
    }
    
    class MagicAI {
        -platform
        -model
        -prompt
        +setModel()
        +setPlatForm()
        +setPrompt()
        +ask()
        +images()
    }
    
    class OpenAI {
        +ask()
        +images()
    }
    
    class AIModel {
        +getModels()
        +validate()
        +getAvailableModels()
    }
    
    VMediaImages --> MagicAIController: HTTP Request
    MagicAIController --> MagicAI: Uses
    MagicAI --> OpenAI: Delegates to
    MagicAI --> AIModel: Uses
```

### Key Components

1. **Vue Component (`v-media-images`)**:
   - Handles UI interaction
   - Manages image upload and selection
   - Communicates with the backend API

2. **MagicAIController**:
   - Processes API requests
   - Validates input
   - Coordinates between frontend and AI services

3. **MagicAI Service**:
   - Central service for AI operations
   - Routes requests to appropriate platform services
   - Manages configuration settings

4. **Platform-specific Services** (OpenAI, Groq, Ollama):
   - Implement the actual API communication
   - Format requests and responses for specific vendors

Sources: [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:486-757](), [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:1-194](), [packages/Webkul/MagicAI/src/MagicAI.php:1-183]()

## API Integration

The image generation feature makes API calls to OpenAI's DALL-E service. This section details the API request flow and parameters.

### Request Flow

```mermaid
flowchart TD
    A["Vue Component"] --> |"POST /admin/magic-ai/image"| B["MagicAIController::image()"]
    B --> C["Validate Request"]
    C --> D["Process Prompt"]
    D --> E["MagicAI::images()"]
    E --> F["Platform Service (OpenAI)"]
    F --> |"API Request"| G["OpenAI DALL-E API"]
    G --> |"Generated Images"| F
    F --> E
    E --> B
    B --> |"JSON Response"| A
```

### Request Parameters

The image endpoint (`/admin/magic-ai/image`) accepts the following parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| prompt | string | Yes | Text description of the desired image |
| model | string | Yes | AI model (dall-e-2 or dall-e-3) |
| n | integer | Yes (for dall-e-2) | Number of images to generate (1-10) |
| size | string | Yes | Image dimensions (1024x1024, 1024x1792, 1792x1024) |
| quality | string | Yes (for dall-e-3) | Image quality (standard or hd) |
| resource_id | integer | No | ID of the associated product or category |
| resource_type | string | No | Type of resource (product or category) |
| field_type | string | No | Type of field (always "image" for this endpoint) |

### Response Format

The API returns a JSON response with the following structure:

```json
{
  "images": [
    {
      "url": "data:image/png;base64,...",
      "selected": false
    },
    ...
  ]
}
```

Sources: [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:126-176](), [packages/Webkul/Admin/src/Routes/rest-routes.php:38-52]()

## Implementation Details

### Prompt Processing

Prompts can include dynamic tokens that reference product or category attributes. The `getPrompt()` method in the `Prompt` service processes these tokens and replaces them with actual values from the database.

For example, a prompt like "Show a @product_name in @color" would be transformed to "Show a Premium T-Shirt in Red" before being sent to the AI service.

### Image Format and Storage

Images generated by the AI are returned as base64-encoded data URLs. When the user selects and applies an image, the Vue component converts the base64 data to a File object, which is then handled by the standard image upload process.

```javascript
// Base64 to File conversion
getBase64ToFile(base64, filename) {
    var arr = base64.split(','),
        mime = arr[0].match(/:(.*?);/)[1],
        bstr = atob(arr[arr.length - 1]), 
        n = bstr.length, 
        u8arr = new Uint8Array(n);

    while (n--) {
        u8arr[n] = bstr.charCodeAt(n);
    }

    return new File([u8arr], filename, {type:mime});
}
```

### OpenAI Integration Limitations

Currently, image generation is only supported with OpenAI's DALL-E models. If a different AI platform is selected in the system configuration, the image generation feature will display an error message.

Sources: [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:735-756](), [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:144-148]()

## Example Usage Scenarios

### Product Hero Images

Generate the main product images based on product attributes. Example prompt:
```
A professional product photograph of a @product_name in @color on a white background with soft shadows
```

### Category Banner Images

Create category banners or header images. Example prompt:
```
A stylish banner image for @category_name category showing lifestyle usage of the products
```

### Variant Visualization

Generate images for product variants that don't have specific photographs. Example prompt:
```
The same @product_name but in @color color variant, matching the existing product photo style
```

## Conclusion

The AI Image Generation feature provides a powerful tool for quickly creating product and category images without requiring external design tools or third-party services. By integrating directly with the product management workflow, it streamlines the process of maintaining a complete and visually appealing product catalog.

For more advanced AI capabilities, including text content generation, refer to the [Magic AI](#9) section.

---

# Page: Data Transfer

# Data Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lang/en_US/validation.php](lang/en_US/validation.php)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/export/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/export/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php](packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/data-transfer/tracker/import.blade.php](packages/Webkul/Admin/src/Resources/views/settings/data-transfer/tracker/import.blade.php)
- [packages/Webkul/Admin/src/Routes/settings-routes.php](packages/Webkul/Admin/src/Routes/settings-routes.php)
- [packages/Webkul/Admin/tests/Feature/DataTransfer/ImportTest.php](packages/Webkul/Admin/tests/Feature/DataTransfer/ImportTest.php)
- [packages/Webkul/DataTransfer/src/Config/quick_exporters.php](packages/Webkul/DataTransfer/src/Config/quick_exporters.php)
- [packages/Webkul/DataTransfer/src/Helpers/Export.php](packages/Webkul/DataTransfer/src/Helpers/Export.php)
- [packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php](packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php)
- [packages/Webkul/DataTransfer/src/Helpers/Import.php](packages/Webkul/DataTransfer/src/Helpers/Import.php)
- [packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php](packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php)
- [packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php](packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php)
- [packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php](packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php)
- [packages/Webkul/DataTransfer/src/Providers/DataTransferServiceProvider.php](packages/Webkul/DataTransfer/src/Providers/DataTransferServiceProvider.php)
- [packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php](packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php)
- [packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php](packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php)
- [packages/Webkul/MagicAI/src/Config/default_prompts.php](packages/Webkul/MagicAI/src/Config/default_prompts.php)
- [packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php](packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php)
- [packages/Webkul/Notification/src/Listeners/SendNotificationListener.php](packages/Webkul/Notification/src/Listeners/SendNotificationListener.php)
- [packages/Webkul/Notification/src/Repositories/NotificationRepository.php](packages/Webkul/Notification/src/Repositories/NotificationRepository.php)

</details>



The Data Transfer module in UnoPim provides robust functionality for importing and exporting product and category data. This system enables administrators to transfer product information between UnoPim and external systems through structured files, with comprehensive validation, processing, tracking, and error reporting capabilities.

For information about AI-powered content generation, see [Magic AI](#9).

## Purpose and Scope

The Data Transfer system handles:
- Importing product and category data from CSV, XLS, and XLSX files
- Exporting data in various formats (CSV, XLS, XLSX)
- Validating data against business rules
- Batch processing for efficient handling of large datasets
- Progress tracking and status monitoring
- Error handling and reporting
- Notifications upon job completion or failure

Sources: `packages/Webkul/DataTransfer/src/Helpers/Import.php`, `packages/Webkul/DataTransfer/src/Helpers/Export.php`

## System Architecture

### Data Transfer in UnoPim

```mermaid
graph TD
    subgraph "Admin UI"
        ImportUI["Import Interface"]
        ExportUI["Export Interface"]
        TrackerUI["Job Tracker Interface"]
    end

    subgraph "Controllers"
        ImportC["ImportController"]
        ExportC["ExportController"]
        TrackerC["TrackerController"]
    end

    subgraph "Core Services"
        ImportH["Import Helper"]
        ExportH["Export Helper"]
        ErrorH["Error Helper"]
    end

    subgraph "Implementation"
        PImp["Product Importer"]
        CImp["Category Importer"]
        PExp["Product Exporter"]
        CExp["Category Exporter"]
    end

    subgraph "Job Processing"
        Queue["Queue System"]
        Batches["Batch Processing"]
    end

    subgraph "Storage"
        DB[(Database)]
        FileS["File Storage"]
    end

    subgraph "Notification"
        NotifS["Notification System"]
    end

    ImportUI --> ImportC
    ExportUI --> ExportC
    TrackerUI --> TrackerC
    
    ImportC --> ImportH
    ExportC --> ExportH
    
    ImportH --> ErrorH
    ExportH --> ErrorH
    
    ImportH --> PImp
    ImportH --> CImp
    ExportH --> PExp
    ExportH --> CExp
    
    PImp & CImp & PExp & CExp --> Queue
    Queue --> Batches
    
    Batches --> DB
    Batches --> FileS
    
    ImportH & ExportH --> NotifS
```

Sources: `packages/Webkul/DataTransfer/src/Providers/DataTransferServiceProvider.php`, `packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php`, `packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ExportController.php`

### Core Domain Model

```mermaid
classDiagram
    class JobInstances {
        +id: integer
        +code: string
        +entity_type: string
        +type: string
        +action: string
        +validation_strategy: string
        +allowed_errors: integer
        +field_separator: string
        +file_path: string
        +images_directory_path: string
        +filters: json
    }

    class JobTrack {
        +id: integer
        +job_instances_id: integer
        +user_id: integer
        +state: string
        +validation_strategy: string
        +allowed_errors: integer
        +field_separator: string
        +file_path: string
        +error_file_path: string
        +processed_rows_count: integer
        +invalid_rows_count: integer
        +errors_count: integer
        +errors: json
        +meta: json
        +summary: json
        +started_at: datetime
        +completed_at: datetime
    }

    class JobTrackBatch {
        +id: integer
        +job_track_id: integer
        +data: json
        +state: string
        +summary: json
    }

    JobInstances "1" -- "many" JobTrack: tracks
    JobTrack "1" -- "many" JobTrackBatch: processes
```

Sources: `packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php`, `packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php`

## Import System

The import system processes external data files and loads them into the PIM database, with validation, error checking, and comprehensive tracking.

### Import Process Flow

```mermaid
flowchart TD
    A["Start"] --> B["File Upload"]
    B --> C["Validate Configuration"]
    C --> D["Create JobTrack"]
    D --> E["Queue ImportTrackBatch"]
    E --> F["Validate File Data"]
    
    F --> G{"Validation\nSuccessful?"}
    G -->|No| H["Show Errors"]
    G -->|Yes| I["Process Data"]
    
    I --> J["Batch Processing"]
    J --> K{"Linking\nRequired?"}
    
    K -->|Yes| L["Link Entities"]
    K -->|No| M{"Indexing\nRequired?"}
    
    L --> M
    
    M -->|Yes| N["Update Search Index"]
    M -->|No| O["Complete Job"]
    
    N --> O
    O --> P["Send Notification"]
    H --> Q["End"]
    P --> Q
```

Sources: `packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php`, `packages/Webkul/DataTransfer/src/Helpers/Import.php`

### Job States and Transitions

```mermaid
stateDiagram-v2
    [*] --> pending: Create job
    pending --> validating: Start validation
    validating --> validated: Validation passed
    validating --> failed: Validation failed
    
    validated --> processing: Start processing
    processing --> processed: Processing complete
    processing --> failed: Processing error
    
    processed --> linking: Start linking
    linking --> linked: Linking complete
    linking --> failed: Linking error
    
    linked --> indexing: Start indexing
    indexing --> indexed: Indexing complete
    indexing --> failed: Indexing error
    
    indexed --> completed: All steps completed
    processed --> completed: No linking/indexing needed
    
    completed --> [*]
    failed --> [*]
```

Sources: `packages/Webkul/DataTransfer/src/Helpers/Import.php`, `packages/Webkul/Admin/src/Resources/views/settings/data-transfer/tracker/import.blade.php`

### Validation Process

The import process performs two levels of validation:

1. **Job Configuration Validation**: Validates the import job settings like entity type, field separator, and file format
   - Uses `ProductJobValidator` and `CategoryJobValidator` classes
   - Checks for required fields and proper values

2. **Data Validation**: Validates the actual content of the import file
   - Checks for required columns
   - Validates column headers and data types
   - Verifies referential integrity
   - Generates a detailed error report for invalid data

Sources: `packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php`, `packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php`

## Export System

The export system retrieves data from the PIM database and generates structured files in various formats.

### Export Process Flow

```mermaid
flowchart TD
    A["Start"] --> B["Configure Export Job"]
    B --> C["Validate Configuration"]
    C --> D["Create JobTrack"]
    D --> E["Queue ExportTrackBatch"]
    E --> F["Initialize Export"]
    
    F --> G["Retrieve Data"]
    G --> H["Create Batches"]
    
    H --> I["Process Batches"]
    I --> J["Generate File"]
    
    J --> K{"Include\nMedia?"}
    K -->|Yes| L["Package Media Files"]
    K -->|No| M["Complete Job"]
    
    L --> M
    M --> N["Send Notification"]
    N --> O["End"]
```

Sources: `packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php`, `packages/Webkul/DataTransfer/src/Helpers/Export.php`

### Export Formats

The system supports exporting data in multiple formats:

| Format | Description | Implementation |
|--------|-------------|----------------|
| CSV | Comma-Separated Values | Field separator can be configured (comma, tab, semicolon) |
| XLS | Excel 97-2003 Spreadsheet | Uses Spout library for file generation |
| XLSX | Excel 2007+ Spreadsheet | Uses Spout library for file generation |

Sources: `packages/Webkul/DataTransfer/src/Config/quick_exporters.php`, `packages/Webkul/Admin/src/Resources/views/components/datagrid/export/index.blade.php`

## Job Tracking and Monitoring

The tracking system provides visibility into the progress and status of import/export jobs.

### Tracker Interface

The tracker UI displays:
- Current job state with visual indicators
- Progress percentage and batch statistics
- Detailed counts of created, updated, and skipped records
- Error messages and links to download error reports
- Options to download generated files

Sources: `packages/Webkul/Admin/src/Resources/views/settings/data-transfer/tracker/import.blade.php`

### Batch Processing

Jobs are processed in batches to efficiently handle large datasets:

```mermaid
graph TD
    subgraph "Job Tracking"
        JobTrack["JobTrack Record"]
    end
    
    subgraph "Batch Processing"
        B1["Batch 1"]
        B2["Batch 2"]
        B3["..."]
        Bn["Batch n"]
    end
    
    subgraph "Batch States"
        BS1["pending"]
        BS2["processing"]
        BS3["processed"]
        BS4["linked"]
        BS5["indexed"]
    end
    
    JobTrack --> B1 & B2 & B3 & Bn
    B1 & B2 & B3 & Bn --> BS1 --> BS2 --> BS3 --> BS4 --> BS5
```

Each batch tracks its own state and statistics, which are aggregated to provide overall job progress.

Sources: `packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php:69`, `packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php:68`

## Error Handling

The system provides comprehensive error handling for import and export processes.

### Error Reporting

When validation or processing errors occur, the system:
1. Records error messages in the `JobTrack` model
2. Generates an error report file containing problematic rows and error details
3. Provides a download link for the error report
4. Displays error messages in the tracker UI

### Validation Strategies

Two validation strategies are supported:
- **stop-on-errors**: Stops the import if the number of errors exceeds the allowed limit
- **skip-errors**: Continues the import, skipping rows with errors

Sources: `packages/Webkul/DataTransfer/src/Helpers/Import.php:78-85`

## Notification System

When import or export jobs complete or fail, the system sends notifications to users.

### Notification Integration

```mermaid
sequenceDiagram
    participant JT as Job Track
    participant JL as SendNotificationListener
    participant NE as NotificationEvent
    participant NS as Notification System
    participant US as User

    JT->>JL: Send completion event
    JL->>NE: Dispatch notification event
    NE->>NS: Create notification
    NS->>US: Deliver notification
```

The notification includes:
- Job type (import/export)
- Entity type (products/categories)
- Job state (completed/failed)
- Link to the tracker interface

Sources: `packages/Webkul/Notification/src/Listeners/SendNotificationListener.php`

## Integration with Other Systems

The Data Transfer module integrates with several other components of UnoPim.

### Product and Category Management

The import system updates products and categories in the core catalog management system.

### ElasticSearch Integration

For products and categories, the import process includes an indexing step to update ElasticSearch indices for search functionality.

### Queue System

The system uses Laravel's queue for background processing, with custom job classes:
- `ImportTrackBatch`
- `ExportTrackBatch`
- `ImportBatch`
- `ExportBatch`
- `LinkBatch`
- `IndexBatch`

Sources: `packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php`, `packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php`

## API and Routes

The Data Transfer module exposes several routes for managing imports and exports.

### Main Routes

| Route | Description | Controller |
|-------|-------------|------------|
| `admin.settings.data_transfer.imports.index` | List import jobs | ImportController@index |
| `admin.settings.data_transfer.imports.create` | Create import job | ImportController@create |
| `admin.settings.data_transfer.imports.validate` | Validate import | ImportController@validateImport |
| `admin.settings.data_transfer.exports.index` | List export jobs | ExportController@index |
| `admin.settings.data_transfer.tracker.view` | View job status | TrackerController@view |
| `admin.settings.data_transfer.tracker.download` | Download export file | TrackerController@download |

Sources: `packages/Webkul/Admin/src/Routes/settings-routes.php:115-201`

## Implementation Details

### File Handling

The system uses Laravel's Storage facade to manage file uploads, downloads, and temporary storage:
- Import files are stored in the `imports` directory
- Export files are stored in the `exports` directory
- Error reports are stored with timestamp prefixes

### Validators

Job validators ensure that imported data meets business requirements:
- `ProductJobValidator`: Validates product import configurations
- `CategoryJobValidator`: Validates category import configurations

Sources: `packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php`, `packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php`

### Logging

The system provides detailed logging for each import/export job to aid troubleshooting:
- Standard application logs
- Job-specific logs accessible via the tracker interface
- Detailed validation error messages

Sources: `packages/Webkul/DataTransfer/src/Services/JobLogger.php`

## Conclusion

The Data Transfer system in UnoPim provides a powerful and flexible mechanism for importing and exporting product and category data. With its robust validation, efficient batch processing, comprehensive tracking, and detailed error reporting, it ensures data integrity while providing visibility and control throughout the transfer process.

Sources: `packages/Webkul/DataTransfer/src/Helpers/Import.php`, `packages/Webkul/DataTransfer/src/Helpers/Export.php`, `packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php`, `packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ExportController.php`

---

# Page: Import

# Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lang/en_US/validation.php](lang/en_US/validation.php)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php)
- [packages/Webkul/Admin/tests/Feature/DataTransfer/ImportTest.php](packages/Webkul/Admin/tests/Feature/DataTransfer/ImportTest.php)
- [packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php](packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php)
- [packages/Webkul/DataTransfer/src/Helpers/Import.php](packages/Webkul/DataTransfer/src/Helpers/Import.php)
- [packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php](packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php)
- [packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php](packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php)
- [packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php](packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php)
- [packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php](packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php)
- [packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php](packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php)
- [packages/Webkul/MagicAI/src/Config/default_prompts.php](packages/Webkul/MagicAI/src/Config/default_prompts.php)
- [packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php](packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php)
- [packages/Webkul/Notification/src/Listeners/SendNotificationListener.php](packages/Webkul/Notification/src/Listeners/SendNotificationListener.php)
- [packages/Webkul/Notification/src/Repositories/NotificationRepository.php](packages/Webkul/Notification/src/Repositories/NotificationRepository.php)

</details>



This document provides a comprehensive technical overview of the Import system in UnoPim. The Import functionality is part of the broader Data Transfer module, enabling users to batch import products and categories using CSV, Excel, or other supported file formats. For information about exporting data, see [Export](#10.2).

## 1. Overview

The Import system provides a structured workflow for importing large datasets into UnoPim, with support for validation, error handling, batch processing, and asynchronous execution through a queue-based architecture.

```mermaid
flowchart TD
    subgraph "Import Flow"
        Upload["File Upload"]
        Validate["Validation"]
        Process["Processing"]
        Link["Linking (Optional)"]
        Index["Indexing (Optional)"]
        Complete["Completion"]
    end

    subgraph "States"
        S1["STATE_PENDING"]
        S2["STATE_VALIDATED"]
        S3["STATE_PROCESSING"]
        S4["STATE_PROCESSED"]
        S5["STATE_LINKING"]
        S6["STATE_LINKED"]
        S7["STATE_INDEXING"]
        S8["STATE_INDEXED"]
        S9["STATE_COMPLETED"]
        S10["STATE_FAILED"]
    end

    Upload --> Validate
    Validate --> Process
    Process --> Link
    Link --> Index
    Index --> Complete

    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
    S6 --> S7
    S7 --> S8
    S8 --> S9
    S3 -.-> S10
    S5 -.-> S10
    S7 -.-> S10
```

Sources: [packages/Webkul/DataTransfer/src/Helpers/Import.php:27-74](), [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php:16-22]()

## 2. Import Configuration

Before importing data, users must configure the import job with several important parameters:

| Parameter | Description | Required |
|-----------|-------------|----------|
| Code | Unique identifier for the import job | Yes |
| Entity Type | Type of data being imported (products/categories) | Yes |
| Action | `append` (create/update) or `delete` (remove records) | Yes |
| Validation Strategy | `stop-on-errors` or `skip-errors` | Yes |
| Allowed Errors | Maximum number of errors before failing import | Yes |
| Field Separator | Character used to separate fields in CSV files | Yes |
| File | The file containing data to import (.csv, .xlsx, .xls) | Yes |

Sources: [packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php:29-33](), [packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php:29-33]()

## 3. Import Architecture

The import system is built around a core set of components that handle different aspects of the import process:

```mermaid
classDiagram
    class ImportController {
        +index()
        +create()
        +store()
        +edit()
        +update()
        +importView()
        +importNow()
        +validateImport()
        +start()
        +link()
        +indexData()
        +stats()
    }
    
    class ImportHelper {
        +validate()
        +start()
        +link()
        +index()
        +started()
        +linking()
        +indexing()
        +completed()
        +stats()
    }
    
    class AbstractImporter {
        +validateRow()
        +importBatch()
        +linkData()
        +indexData()
        +isLinkingRequired()
        +isIndexingRequired()
    }
    
    class ImportTrackBatch {
        +handle()
    }
    
    class JobValidator {
        +getRules()
        +validate()
    }
    
    ImportController --> ImportHelper
    ImportHelper --> AbstractImporter
    ImportTrackBatch --> ImportHelper
    ImportController --> JobValidator
```

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php](), [packages/Webkul/DataTransfer/src/Helpers/Import.php](), [packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php](), [packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php]()

## 4. Import Workflow

### 4.1 Creating an Import Job

The import process begins with creating an import job configuration:

```mermaid
sequenceDiagram
    participant User
    participant Controller as "ImportController"
    participant Validator as "JobValidator"
    participant Repository as "JobInstancesRepository"
    
    User->>Controller: Submit import configuration
    Controller->>Validator: validate()
    Validator-->>Controller: Validation result
    Controller->>Repository: create()
    Repository-->>Controller: New import job instance
    Controller-->>User: Redirect to import view
```

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php:66-125]()

### 4.2 Validation Phase

When an import job is initiated, the system first validates the file structure and content:

1. The file format is verified (.csv, .xlsx, .xls)
2. Column headers are checked against expected fields
3. Required columns are verified
4. For each row, data is validated against business rules
5. Errors are tracked and categorized

The `validate()` method in `ImportHelper` processes the file and creates batches of valid rows for processing:

```mermaid
flowchart TD
    Start["Start Validation"] --> ReadFile["Read File"]
    ReadFile --> ValidateStructure["Validate File Structure"]
    ValidateStructure --> ValidateRows["Validate Individual Rows"]
    ValidateRows --> CreateBatches["Create Processing Batches"]
    CreateBatches --> ErrorCheck{"Errors > Allowed?"}
    ErrorCheck -->|Yes| Failed["Set STATE_FAILED"]
    ErrorCheck -->|No| Validated["Set STATE_VALIDATED"]
    Validated --> End["End Validation"]
    Failed --> End
```

Sources: [packages/Webkul/DataTransfer/src/Helpers/Import.php:202-247](), [packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php:242-276]()

### 4.3 Processing Phase

Once validated, the import process continues with actual data processing:

1. The state changes to `STATE_PROCESSING`
2. Batches are submitted to the queue for processing
3. Each batch is processed asynchronously
4. For products/categories, records are created, updated, or deleted
5. Progress is tracked and reported

```mermaid
flowchart TD
    Start["Start Processing"] --> State["Set STATE_PROCESSING"]
    State --> Queue["Queue Batch Jobs"]
    Queue --> ProcessBatch["Process Each Batch"]
    ProcessBatch --> UpdateState["Update Batch State"]
    UpdateState --> UpdateStats["Update Statistics"]
    UpdateStats --> AllDone{"All Batches Done?"}
    AllDone -->|No| ProcessBatch
    AllDone -->|Yes| Next{"Linking Required?"}
    Next -->|Yes| Linking["STATE_LINKING"]
    Next -->|No| IndexReq{"Indexing Required?"}
    IndexReq -->|Yes| Indexing["STATE_INDEXING"]
    IndexReq -->|No| Complete["STATE_COMPLETED"]
    Linking --> Complete
    Indexing --> Complete
```

Sources: [packages/Webkul/DataTransfer/src/Helpers/Import.php:284-305](), [packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php:331-377]()

### 4.4 Optional Phases: Linking and Indexing

Depending on the entity type, additional phases may be required:

- **Linking**: Creates associations between imported entities (e.g., linking products to categories)
- **Indexing**: Updates search indexes in ElasticSearch to make imported data searchable

```mermaid
sequenceDiagram
    participant Controller as "ImportController"
    participant Helper as "ImportHelper"
    participant Importer as "TypeImporter"
    participant ES as "ElasticSearch"
    
    Controller->>Helper: link() / index()
    Helper->>Importer: linkData() / indexData()
    Importer->>ES: Update indexes
    Importer-->>Helper: Result
    Helper-->>Controller: Updated import status
```

Sources: [packages/Webkul/DataTransfer/src/Helpers/Import.php:312-363](), [packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php:391-406]()

## 5. Queue-Based Processing

Import jobs are processed asynchronously using Laravel's queue system. This approach allows for handling large datasets without blocking the web interface:

```mermaid
flowchart TD
    Init["ImportNow()"] --> Track["Create JobTrack Instance"]
    Track --> Dispatch["Dispatch ImportTrackBatch"]
    
    subgraph "Job Queue"
        Dispatch --> Validate["Validate"]
        Validate --> ProcessBatches["Process Batches"]
        ProcessBatches --> LinkBatches["Link Batches (if needed)"]
        LinkBatches --> IndexBatches["Index Batches (if needed)"]
        IndexBatches --> Complete["Mark Completed"]
    end
    
    Complete --> Notify["Send Notification"]
```

The `ImportTrackBatch` job serves as the main orchestrator that:
1. Validates the import
2. Creates and dispatches individual batch jobs
3. Handles transitions between states
4. Manages completion or failure notifications

Sources: [packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php:34-107](), [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php:259-299]()

## 6. Error Handling

The Import system provides comprehensive error handling capabilities:

1. **Validation Errors**: Pre-import validation identifies structural issues
2. **Data Errors**: Row-level validation captures business rule violations
3. **Error Reporting**: Detailed error logs with row and column references
4. **Error Thresholds**: Configure allowed error counts before failing
5. **Downloadable Error Reports**: Export error details for offline analysis

```mermaid
flowchart TD
    Error["Error Detection"] --> Type{"Error Type"}
    Type -->|Structure| FailImport["Fail Import"]
    Type -->|Data| Strategy{"Validation Strategy"}
    
    Strategy -->|Stop on Errors| CheckThreshold{"Errors > Threshold?"}
    Strategy -->|Skip Errors| MarkRow["Mark Row as Invalid"]
    
    CheckThreshold -->|Yes| FailImport
    CheckThreshold -->|No| MarkRow
    
    MarkRow --> Continue["Continue Processing"]
    FailImport --> Report["Generate Error Report"]
    Continue --> Report
```

The error reporting system captures:
- Error code/type
- Affected row number
- Affected column name
- Detailed error message
- Summary statistics

Sources: [packages/Webkul/DataTransfer/src/Helpers/Import.php:481-500](), [packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php:427-440]()

## 7. Import User Interface

The Admin UI provides several screens for managing imports:

1. **Import Job List**: Displays all import jobs with status and options
2. **Create/Edit Form**: Configure import parameters and upload files
3. **Import View**: Start and monitor the import process
4. **Import Tracker**: Real-time progress tracking with statistics

The import tracker communicates with the backend via AJAX requests to update progress and display statistics as batches are processed:

```mermaid
sequenceDiagram
    participant AdminUI as "Admin UI"
    participant API as "ImportController API"
    participant Backend as "Import System"
    
    AdminUI->>API: Request import status
    API->>Backend: stats() call
    Backend-->>API: Current progress and statistics
    API-->>AdminUI: Update UI with progress data
    
    Note over AdminUI,Backend: Polling continues until import is complete
    
    AdminUI->>API: Request next step (start/link/index)
    API->>Backend: Execute next step
    Backend-->>API: Updated state
    API-->>AdminUI: Refresh view with new state
```

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php:502-527]()

## 8. Notifications

The Import system integrates with UnoPim's notification system to alert users about import completion or failures:

```mermaid
flowchart TD
    ImportJob["Import Job"] --> Completion{"State"}
    Completion -->|Completed| SuccessNotification["Create Success Notification"]
    Completion -->|Failed| FailureNotification["Create Failure Notification"]
    
    SuccessNotification --> Notify["Notify User"]
    FailureNotification --> Notify
    
    Notify --> Email["Send Email (if configured)"]
    Notify --> UI["Admin UI Notification"]
```

When an import completes or fails, the system:
1. Creates a notification record
2. Routes it to the appropriate user(s)
3. Sends an email if mail is configured
4. Displays it in the Admin UI notification section

Sources: [packages/Webkul/Notification/src/Listeners/SendNotificationListener.php:26-58]()

## 9. Supported Entity Types

The Import system currently supports importing:

1. **Products** - With all associated attributes and configurations
2. **Categories** - With hierarchical relationships

Each entity type has specific validation rules and import behaviors defined in dedicated validator and importer classes.

### 9.1 Product Import

Product imports support various attributes, including:
- Basic details (name, SKU, price, etc.)
- Attribute values
- Images and media
- Inventory information
- Category associations

### 9.2 Category Import

Category imports handle:
- Category hierarchy
- Category attributes
- URLs and slugs
- Visibility settings

Sources: [packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php](), [packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php]()

## 10. Technical Considerations

### 10.1 Performance

For optimal performance when importing large datasets:
- Use batch sizes appropriate for your server's memory constraints
- Consider increasing PHP memory limits and execution time
- Ensure queue workers are properly configured
- Monitor database performance during imports

### 10.2 Security

The import system implements several security measures:
- File type validation to prevent malicious uploads
- Proper validation of all imported data
- Authentication and authorization checks
- Separation between upload storage and public assets

## 11. Extending the Import System

The Import system is designed to be extensible, allowing for the addition of new entity types or customization of existing import behaviors by:

1. Creating a new importer class that extends `AbstractImporter`
2. Creating a validator class that extends `JobValidator`
3. Registering the new importer in the configuration

```mermaid
flowchart TD
    subgraph "Extension Points"
        Importer["Create Custom Importer"]
        Validator["Create Custom Validator"]
        Config["Register in importers config"]
    end
    
    Importer --> AbstractImporter["Extend AbstractImporter"]
    Validator --> JobValidator["Extend JobValidator"]
    
    AbstractImporter --> Implement["Implement Required Methods:
    - validateRow()
    - importBatch()
    - etc."]
    
    JobValidator --> Rules["Define Validation Rules"]
    
    Implement --> Config
    Rules --> Config
```

Sources: [packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php:18-152]()

---

# Page: Export

# Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/views/components/datagrid/export/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/export/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php](packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/data-transfer/tracker/import.blade.php](packages/Webkul/Admin/src/Resources/views/settings/data-transfer/tracker/import.blade.php)
- [packages/Webkul/Admin/src/Routes/settings-routes.php](packages/Webkul/Admin/src/Routes/settings-routes.php)
- [packages/Webkul/DataTransfer/src/Config/quick_exporters.php](packages/Webkul/DataTransfer/src/Config/quick_exporters.php)
- [packages/Webkul/DataTransfer/src/Helpers/Export.php](packages/Webkul/DataTransfer/src/Helpers/Export.php)
- [packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php](packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php)
- [packages/Webkul/DataTransfer/src/Helpers/Import.php](packages/Webkul/DataTransfer/src/Helpers/Import.php)
- [packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php](packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php)
- [packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php](packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php)
- [packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php](packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php)
- [packages/Webkul/DataTransfer/src/Providers/DataTransferServiceProvider.php](packages/Webkul/DataTransfer/src/Providers/DataTransferServiceProvider.php)
- [packages/Webkul/MagicAI/src/Config/default_prompts.php](packages/Webkul/MagicAI/src/Config/default_prompts.php)
- [packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php](packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php)
- [packages/Webkul/Notification/src/Listeners/SendNotificationListener.php](packages/Webkul/Notification/src/Listeners/SendNotificationListener.php)
- [packages/Webkul/Notification/src/Repositories/NotificationRepository.php](packages/Webkul/Notification/src/Repositories/NotificationRepository.php)

</details>



## Purpose and Scope

This document details the Export functionality in UnoPim, which allows users to export product and category data in various formats. The Export system is part of the Data Transfer module and provides a robust, asynchronous approach to extracting data from the system. For information about importing data, see [Import](#10.1).

## Export Architecture Overview

The Export system uses a job-based architecture with batch processing to handle potentially large datasets efficiently. Export jobs are queued, tracked, and processed asynchronously with real-time progress reporting.

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["Export Button"] --> EM["Export Modal"]
        EM --> FormatSelector["Format Selector"]
        EM --> MediaOption["With Media Option"]
        EM --> ExportButton["Export Button"]
    end

    subgraph "Export Process"
        ExportButton --> JobCreation["Job Creation"]
        JobCreation --> QueueJob["Queue Job"]
        QueueJob --> BatchProcessor["Batch Processor"]
        BatchProcessor --> ExportBatches["Process Batches"]
        ExportBatches --> GenerateFile["Generate File"]
        GenerateFile --> CompleteJob["Complete Job"]
    end

    subgraph "Notification System"
        CompleteJob --> Notification["Send Notification"]
        Notification --> Download["File Available for Download"]
    end
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/datagrid/export/index.blade.php:1-266](), [packages/Webkul/DataTransfer/src/Helpers/Export.php:1-342](), [packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php:1-90]()

## Key Components

```mermaid
classDiagram
    class AbstractExporter {
        +exportData()
        +initializeBatches()
        +exportBatch()
        +getFileName()
        +updateSummary()
    }
    
    class Export {
        +start()
        +started()
        +completed()
        +stats()
        +uploadFile()
    }
    
    class ExportBatchJob {
        +handle()
    }
    
    class CompletedJob {
        +handle()
    }
    
    class UploadFileJob {
        +handle()
    }
    
    AbstractExporter <-- "uses" Export
    Export --> ExportBatchJob : dispatches
    Export --> CompletedJob : dispatches
    Export --> UploadFileJob : dispatches
```

Sources: [packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php:1-535](), [packages/Webkul/DataTransfer/src/Helpers/Export.php:1-342]()

## Export Process

### 1. Export Initialization

When a user triggers an export from the UI, the system:

1. Creates a job track record
2. Initializes the appropriate exporter implementation
3. Processes the source data into batches
4. Dispatches jobs for batch processing

```mermaid
sequenceDiagram
    participant User
    participant DataGrid
    participant ExportController
    participant Export as "Export Helper"
    participant Exporter as "Type Exporter"
    participant Queue
    
    User->>DataGrid: Click Export
    DataGrid->>ExportController: Send Export Request
    ExportController->>Export: Create Export Job
    Export->>Exporter: Initialize
    Exporter->>Exporter: Initialize Batches
    Exporter->>Queue: Dispatch Export Jobs
    Queue-->>User: Notify "Export Started"
```

Sources: [packages/Webkul/DataTransfer/src/Helpers/Export.php:167-235](), [packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php:44-88]()

### 2. Batch Processing

The export data is processed in batches to handle large datasets efficiently:

1. Each batch is processed independently
2. Data is transformed into the requested format (CSV, XLS, XLSX)
3. Progress is tracked and reported
4. Files are consolidated when all batches complete

The default batch size is defined as a constant in `AbstractExporter`:

```
public const BATCH_SIZE = 100;
```

Sources: [packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php:68](), [packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php:301-415]()

### 3. File Generation

Once all batches have been processed, the system:

1. Collects all processed data
2. Generates the final export file in the selected format
3. Uploads the file to storage
4. Updates the job status to "completed"
5. Sends a completion notification

For exports that include media files, the system will create an archive containing both the data file and all associated media.

Sources: [packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php:298-317](), [packages/Webkul/DataTransfer/src/Helpers/Export.php:312-319]()

## Export Formats

The system supports the following export formats:

| Format | Description | Configuration |
|--------|-------------|--------------|
| CSV | Comma-Separated Values | Field separator configurable |
| XLS | Excel 97-2003 Workbook | Standard Excel format |
| XLSX | Excel Workbook | Modern Excel format |

These formats are configured in the `quick_exporters.php` configuration file:

Sources: [packages/Webkul/DataTransfer/src/Config/quick_exporters.php:1-16](), [packages/Webkul/DataTransfer/src/Providers/DataTransferServiceProvider.php:33]()

## User Interface

The export interface is implemented as a modal dialog accessible from the DataGrid. The modal allows users to:

1. Select the export format (CSV, XLS, XLSX)
2. Choose whether to include media files (for supported export types)
3. Trigger the export process

The Export button appears as part of the DataGrid actions:

```mermaid
flowchart TD
    DataGrid["DataGrid View"] --> ExportButton["Export Button"]
    ExportButton --> ExportModal["Export Modal"]
    ExportModal --> FormatSelect["Format Selection"]
    ExportModal --> MediaOption["Media Files Option"]
    ExportModal --> Submit["Export Button"]
    Submit --> Process["Process Export"]
    Process --> Notification["Completion Notification"]
    Notification --> Download["Download File"]
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/datagrid/export/index.blade.php:1-266]()

### DataGrid Integration

The export functionality is directly integrated with the DataGrid component, allowing users to export the currently filtered and sorted data. The export process captures the following DataGrid state:

1. Current filters
2. Sort order
3. Selected items (for mass actions)
4. Pagination state

This integration ensures that the exported data matches what the user is currently viewing in the DataGrid.

Key code path: [packages/Webkul/Admin/src/Resources/views/components/datagrid/export/index.blade.php:155-183]()

## Export Tracking

The system provides comprehensive tracking of export jobs:

1. Progress reporting (percentage complete)
2. Batch statistics (total, completed, remaining)
3. Summary of processed, created, and skipped items
4. Error reporting
5. Log file access

```mermaid
flowchart TD
    JobInitiated["Job Initiated"] --> Pending["Pending State"]
    Pending --> Processing["Processing State"]
    Processing --> |"All Batches Completed"| Completed["Completed State"]
    Processing --> |"Error Occurred"| Failed["Failed State"]
    
    subgraph "Tracking View"
        TrackingUI["Tracking UI"]
        ProgressBar["Progress Bar"]
        Statistics["Statistics"]
        DownloadOptions["Download Options"]
    end
    
    Processing --> TrackingUI
```

Sources: [packages/Webkul/Admin/src/Resources/views/settings/data-transfer/tracker/import.blade.php:30-463](), [packages/Webkul/DataTransfer/src/Helpers/Export.php:273-307]()

## Notification System

The export system integrates with the notification system to alert users when:

1. An export job starts
2. An export job completes
3. An export job fails
4. An export file is ready for download

Notifications are sent both within the application UI and via email (if email is configured).

The notification contains:
- Export type (e.g., "Product Export")
- Export ID
- Status (completed, failed)
- Link to the tracking view

Sources: [packages/Webkul/Notification/src/Listeners/SendNotificationListener.php:26-58](), [packages/Webkul/Notification/src/Repositories/NotificationRepository.php:1-61]()

## Key Classes and Interfaces

### Core Components

| Class/Interface | Purpose |
|-----------------|---------|
| `AbstractExporter` | Base class for all exporters with common functionality |
| `Export` | Main helper class coordinating the export process |
| `ExportTrackBatch` | Job class for processing export tracking |
| `ExportBatch` | Job class for processing individual export batches |
| `UploadFile` | Job class for handling file uploads after export |
| `Completed` | Job class for finalizing the export process |

### Export Controller and Routes

The export functionality is exposed through several routes in the `ExportController`:

- `admin.settings.data_transfer.exports.index` - List of export profiles
- `admin.settings.data_transfer.exports.create` - Create a new export profile
- `admin.settings.data_transfer.exports.edit` - Edit an existing export profile
- `admin.settings.data_transfer.exports.export-view` - View export details
- `admin.settings.data_transfer.exports.start` - Start an export job
- `admin.settings.data_transfer.exports.stats` - Get export statistics
- `admin.settings.data_transfer.exports.download` - Download an export file

Sources: [packages/Webkul/Admin/src/Routes/settings-routes.php:164-199]()

## Error Handling and Logging

The export system includes robust error handling and logging:

1. All export jobs maintain detailed log files
2. Errors are captured and reported
3. Export jobs can be retried if they fail
4. Summary statistics include counts of skipped items and errors

Common error codes defined in `AbstractExporter` include:

- `ERROR_CODE_SYSTEM_EXCEPTION`
- `ERROR_CODE_COLUMN_NOT_FOUND`
- `ERROR_CODE_COLUMN_EMPTY_HEADER`
- `ERROR_CODE_COLUMN_NAME_INVALID`
- `ERROR_CODE_INVALID_ATTRIBUTE`
- `ERROR_CODE_WRONG_QUOTES`
- `ERROR_CODE_COLUMNS_NUMBER`

Sources: [packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php:20-66](), [packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php:62-76]()

## Conclusion

The Export functionality in UnoPim provides a powerful and flexible way to extract product and category data from the system. Its batch-based approach allows for efficient processing of large datasets, while the comprehensive tracking and notification systems keep users informed of export progress and completion.

---

# Page: User Management

# User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lang/en_US/validation.php](lang/en_US/validation.php)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/ChannelAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/ChannelAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/CurrencyAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/CurrencyAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/LocaleAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/LocaleAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php)
- [packages/Webkul/Admin/tests/Feature/DataTransfer/ImportTest.php](packages/Webkul/Admin/tests/Feature/DataTransfer/ImportTest.php)
- [packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php](packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php)
- [packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php](packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php)
- [packages/Webkul/User/src/Database/Factories/AdminFactory.php](packages/Webkul/User/src/Database/Factories/AdminFactory.php)
- [packages/Webkul/User/tests/Feature/RoleTest.php](packages/Webkul/User/tests/Feature/RoleTest.php)
- [packages/Webkul/User/tests/Feature/UserTest.php](packages/Webkul/User/tests/Feature/UserTest.php)

</details>



The User Management system in UnoPim is responsible for managing administrator accounts, roles, and permissions that control access to the admin interface. This system enables secure authentication and granular authorization through a role-based access control (RBAC) model.

For information about the API authentication system, see [API Authentication](#8.2).

## Core Components

The User Management system consists of several key components that work together to provide comprehensive user administration capabilities.

```mermaid
graph TD
    subgraph "User Management Components"
        AdminModel["Admin Model"]
        RoleModel["Role Model"]
        ACLSystem["ACL System"]
        UserController["User Controller"]
        RoleController["Role Controller"]
    end

    subgraph "UI Components"
        UserDataGrid["User DataGrid"]
        UserForm["User Form"]
        RoleForm["Role Form"]
        AccountSettings["Account Settings"]
    end

    subgraph "Security Components"
        AuthMiddleware["Auth Middleware"]
        ACLMiddleware["ACL Middleware"]
        Validation["Validation Rules"]
    end

    AdminModel --> RoleModel
    ACLSystem --> RoleModel
    
    UserController --> AdminModel
    UserController --> RoleModel
    RoleController --> RoleModel
    
    UserDataGrid --> AdminModel
    UserForm --> AdminModel
    RoleForm --> RoleModel
    AccountSettings --> AdminModel
    
    AuthMiddleware --> AdminModel
    ACLMiddleware --> ACLSystem
    Validation --> UserForm
    Validation --> RoleForm
```

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:17-29](), [packages/Webkul/User/tests/Feature/RoleTest.php:1-9]()

## Admin Model

The Admin model represents administrator users who can access the UnoPim admin interface. Each admin account is associated with a role that determines their access permissions.

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| name | string | The administrator's display name |
| email | string | Email address used for login (unique) |
| password | string | Hashed password for authentication |
| role_id | integer | Foreign key to the assigned role |
| status | boolean | Whether the account is active (1) or inactive (0) |
| timezone | string | User's preferred timezone |
| ui_locale_id | integer | Foreign key to UI language preference |
| image | string | Path to profile image (optional) |
| api_token | string | Token for API authentication |

Sources: [packages/Webkul/User/src/Database/Factories/AdminFactory.php:24-33](), [packages/Webkul/User/tests/Feature/UserTest.php:6]()

## Role and Permission System

UnoPim implements a role-based access control system where each administrator is assigned a role that defines their permissions.

### Role Types

Roles can have one of two permission types:

1. **All**: Grants complete access to all system functionality
2. **Custom**: Allows specific permissions to be assigned to the role

Custom roles contain an array of specific permission codes that control access to different parts of the admin interface.

```mermaid
graph TD
    subgraph "Role-Permission System"
        Admin["Admin User"]
        Role["Role"]
        PermissionType["Permission Type<br>- All<br>- Custom"]
        Permissions["Permissions Array<br>(for Custom type)"]
        
        ACLMiddleware["ACL Middleware"]
        Route["Admin Routes"]
    end
    
    Admin -->|"has one"| Role
    Role -->|"has"| PermissionType
    PermissionType -->|"if Custom"| Permissions
    
    ACLMiddleware -->|"checks"| Role
    ACLMiddleware -->|"guards"| Route
    
    Permissions -->|"controls access to"| Route
```

Sources: [packages/Webkul/User/tests/Feature/RoleTest.php:44-62](), [packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php]()

### Permission Structure

Permissions are organized hierarchically, with parent permissions granting access to child permissions. For example, a user with the `settings` permission can access all settings modules, while a user with only `settings.users` can only access user management.

Sources: [packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php:12-18](), [packages/Webkul/Admin/tests/Feature/Acl/Settings/UserAclTest.php]()

## User Management Operations

The UserController handles all operations related to administrator accounts.

### Listing Users

Users are displayed in a DataGrid with filtering and sorting capabilities:

```mermaid
sequenceDiagram
    participant Client
    participant UserController
    participant UserDataGrid
    participant AdminRepository

    Client->>UserController: GET /admin/settings/users
    UserController->>UserDataGrid: app(UserDataGrid::class)->toJson()
    UserDataGrid->>AdminRepository: Query users
    AdminRepository-->>UserDataGrid: Return users collection
    UserDataGrid-->>UserController: Return formatted JSON
    UserController-->>Client: Return DataGrid view
```

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:35-44](), [packages/Webkul/User/tests/Feature/UserTest.php:29-45]()

### Creating Users

New admin users are created with:

1. Basic information (name, email)
2. Password (hashed using bcrypt)
3. Role assignment
4. UI locale and timezone
5. Status (active/inactive)
6. Optional profile image

The system also generates an API token for new users.

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:49-86](), [packages/Webkul/User/tests/Feature/UserTest.php:47-66]()

### Updating Users

User information can be updated, with special validation to ensure:

1. Critical users (those with "All" permission type) aren't deactivated if they're the last admin with full access
2. The last admin with "All" access doesn't have their role changed

Profile images can be:
- Uploaded new
- Kept unchanged
- Removed entirely

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:111-150](), [packages/Webkul/User/tests/Feature/UserTest.php:68-94]()

### Deleting Users

Users can be deleted unless:

1. They are the last admin user in the system
2. They are attempting to delete themselves

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:157-187](), [packages/Webkul/User/tests/Feature/UserTest.php:190-205]()

## Account Management

Administrators can manage their own account settings, including:

1. Personal information (name, email)
2. Password changes
3. Timezone and locale preferences
4. Profile image

Account updates require current password verification for security.

Sources: [packages/Webkul/User/tests/Feature/UserTest.php:262-399]()

## Security Mechanisms

The User Management system implements several security measures:

### Validation Rules

Strict validation is enforced for:
- Email format
- Password confirmation
- Name requirements
- Required fields

```mermaid
flowchart TD
    UserInput["User Input"]
    ValidationRules["Validation Rules"]
    UserController["User Controller"]
    Database["Database"]
    
    UserInput -->|"submitted to"| ValidationRules
    ValidationRules -->|"if valid"| UserController
    ValidationRules -->|"if invalid"| ErrorResponse["Error Response"]
    UserController -->|"creates/updates"| Database
```

Sources: [packages/Webkul/User/tests/Feature/UserTest.php:207-225](), [lang/en_US/validation.php]()

### System Integrity Protection

Several safeguards prevent system lockout:

1. Cannot delete the last admin user
2. Cannot deactivate the last admin with full access
3. Self-deletion is prevented
4. Role changes are restricted if it would remove all admins with full access

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:250-289](), [packages/Webkul/User/tests/Feature/UserTest.php:254-260]()

## ACL (Access Control List) System

The ACL system controls which parts of the admin interface users can access based on their role's permissions.

### Permission Checking Flow

```mermaid
flowchart TD
    Request["Admin Request"]
    AuthMiddleware["Auth Middleware"]
    ACLMiddleware["ACL Middleware"]
    AdminUser["Admin User"]
    Role["User's Role"]
    RoutePermission["Required Permission for Route"]
    
    Request -->|"passes through"| AuthMiddleware
    AuthMiddleware -->|"authenticated as"| AdminUser
    AdminUser -->|"has"| Role
    Request -->|"passes through"| ACLMiddleware
    ACLMiddleware -->|"checks"| Role
    ACLMiddleware -->|"against"| RoutePermission
    
    RoutePermission -->|"if allowed"| AllowAccess["Allow Access"]
    RoutePermission -->|"if denied"| DenyAccess["Return 401 Unauthorized"]
```

The ACL system is used throughout the admin interface to limit access to specific functionalities. For example, a user with the `settings.users` permission can view the users list but without `settings.users.create` they cannot create new users.

Sources: [packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php](), [packages/Webkul/Admin/tests/Feature/Acl/Settings/ChannelAclTest.php](), [packages/Webkul/Admin/tests/Feature/Acl/Settings/LocaleAclTest.php](), [packages/Webkul/Admin/tests/Feature/Acl/Settings/CurrencyAclTest.php]()

## Event System Integration

The User Management system triggers events at key points to allow other components to respond to user-related actions:

1. Before and after user creation: `user.admin.create.before`, `user.admin.create.after`
2. Before and after user updates: `user.admin.update.before`, `user.admin.update.after`
3. Before and after user deletion: `user.admin.delete.before`, `user.admin.delete.after`
4. After password updates: `admin.password.update.after`

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:68-81](), [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:123-145]()

## Integration with Other Components

The User Management system interacts with several other UnoPim components:

1. **File Storage**: For handling profile images
2. **Localization**: For managing UI language preferences
3. **Data Transfer**: User ID is tracked with import/export jobs
4. **Notification System**: Users receive notifications for system events

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php:266-286]()

## Best Practices for User Management

When administering the UnoPim system, follow these best practices:

1. **Principle of Least Privilege**: Assign users only the permissions they need to perform their job functions
2. **Regular Audits**: Periodically review user accounts and remove unnecessary access
3. **Strong Passwords**: Enforce strong password policies
4. **Role-Based Administration**: Create roles that align with job functions rather than creating permissions for individual users
5. **Deactivation vs. Deletion**: Consider deactivating accounts rather than deleting them to maintain audit history

---

# Page: ACL System

# ACL System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/tests/Feature/Acl/Settings/ChannelAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/ChannelAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/CurrencyAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/CurrencyAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/LocaleAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/LocaleAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php)
- [packages/Webkul/User/src/Database/Factories/AdminFactory.php](packages/Webkul/User/src/Database/Factories/AdminFactory.php)
- [packages/Webkul/User/tests/Feature/RoleTest.php](packages/Webkul/User/tests/Feature/RoleTest.php)
- [packages/Webkul/User/tests/Feature/UserTest.php](packages/Webkul/User/tests/Feature/UserTest.php)

</details>



## Purpose and Scope

This document details the Access Control List (ACL) system used within UnoPim to manage admin user permissions. The ACL system controls which administrative users can access specific features and perform certain actions within the application. It works through a combination of roles, permissions, and middleware to enforce access restrictions across both the Admin UI and API interfaces. For information about general user management features, see [User Management](#11).

## ACL System Overview

The ACL system in UnoPim provides fine-grained permission control for admin users through a hierarchical permission structure. It allows system administrators to create specific roles with customized permissions and assign these roles to admin users.

```mermaid
flowchart TD
    subgraph "ACL System Components"
        A["Admin User"] -- "is assigned" --> B["Role"]
        B -- "has" --> C["Permissions"]
        D["ACLMiddleware"] -- "validates" --> C
        D -- "restricts access to" --> E["Admin Routes/Resources"]
    end
```

Sources: 
- `packages/Webkul/User/tests/Feature/RoleTest.php`
- `packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php`

## Role and Permission Model

The ACL system is built around two primary entities: Roles and Permissions. Roles are collections of permissions that can be assigned to admin users. Each admin user is assigned exactly one role, which determines what actions they can perform within the system.

```mermaid
classDiagram
    class Admin {
        +id
        +name
        +email
        +password
        +role_id
        +status
        +ui_locale_id
        +image
    }

    class Role {
        +id
        +name
        +description
        +permission_type
        +permissions
    }

    class Permission {
        +key
        +description
    }

    Admin "many" --> "1" Role : has
    Role --> Permission : contains
```

Sources:
- `packages/Webkul/User/Database/Factories/AdminFactory.php`
- `packages/Webkul/User/tests/Feature/RoleTest.php`
- `packages/Webkul/User/tests/Feature/UserTest.php`

## Permission Types

The ACL system supports two types of permissions:

1. **All**: Grants full access to all system functions
2. **Custom**: Allows specific permissions to be assigned to a role

When using custom permissions, they are structured in a hierarchical format using dot notation (e.g., `settings.roles.create`).

| Permission Type | Description | Example |
|-----------------|-------------|---------|
| All | Full system access | Administrator role with complete access |
| Custom | Selective access to specific functions | Content editor with access only to product management |

Sources:
- `packages/Webkul/User/tests/Feature/RoleTest.php`

## Permission Structure

Permissions in UnoPim follow a hierarchical structure using dot notation to represent parent-child relationships. This structure allows for logical grouping of permissions and simplifies permission management.

```mermaid
graph TD
    subgraph "Permission Hierarchy Example"
        settings["settings"] --> channels["settings.channels"]
        settings --> roles["settings.roles"]
        settings --> currencies["settings.currencies"]
        settings --> locales["settings.locales"]
        
        channels --> channelsCreate["settings.channels.create"]
        channels --> channelsEdit["settings.channels.edit"]
        channels --> channelsDelete["settings.channels.delete"]
        
        roles --> rolesCreate["settings.roles.create"]
        roles --> rolesEdit["settings.roles.edit"]
        roles --> rolesDelete["settings.roles.delete"]
    end
```

Sources:
- `packages/Webkul/Admin/tests/Feature/Acl/Settings/ChannelAclTest.php`
- `packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php`
- `packages/Webkul/Admin/tests/Feature/Acl/Settings/CurrencyAclTest.php`
- `packages/Webkul/Admin/tests/Feature/Acl/Settings/LocaleAclTest.php`

## ACL Enforcement

The ACL system is enforced primarily through middleware that intercepts HTTP requests to protected routes. The ACLMiddleware checks if the authenticated user has the required permissions to access the requested resource.

```mermaid
sequenceDiagram
    participant "Admin User" as User
    participant "Admin UI/API" as UI
    participant "ACLMiddleware" as ACL
    participant "Route Handler" as Route
    
    User->>UI: Access resource/route
    UI->>ACL: Intercept request
    ACL->>ACL: Get user's role
    ACL->>ACL: Check required permissions
    alt Has permission
        ACL->>Route: Allow access
        Route->>User: Return resource
    else No permission
        ACL->>User: Return "Unauthorized" (403)
    end
```

Sources:
- `packages/Webkul/Admin/tests/Feature/Acl/Settings/ChannelAclTest.php`
- `packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php`

## Role Management

The system provides a complete interface for managing roles, allowing administrators to:

1. View and search existing roles
2. Create new roles with custom permissions
3. Edit existing roles to change permissions
4. Delete roles (if not assigned to users)

When creating or editing a role, administrators can select the permission type (All or Custom) and, for custom permissions, select specific permissions from the available list.

### Role Creation Process

```mermaid
flowchart LR
    A["Admin accesses\nRole Management"] --> B["Create New Role"]
    B --> C{"Select Permission Type"}
    C -- "All" --> D["Save Role\nwith full access"]
    C -- "Custom" --> E["Select specific\npermissions"]
    E --> F["Save Role with\nselected permissions"]
```

Sources:
- `packages/Webkul/User/tests/Feature/RoleTest.php`
- `packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php`

## User-Role Assignment

Each admin user in UnoPim is assigned exactly one role. This assignment happens when creating a new admin user or when editing an existing user. The role assignment determines what actions the user can perform within the system.

| User Field | Description |
|------------|-------------|
| role_id | Foreign key reference to the role assigned to this user |

Sources:
- `packages/Webkul/User/Database/Factories/AdminFactory.php`
- `packages/Webkul/User/tests/Feature/UserTest.php`

## Common ACL Checks in the System

The ACL system performs access checks for various administrative functions, including:

1. **Settings Management**:
   - Channel management (view, create, edit, delete)
   - Role management (view, create, edit, delete)
   - Currency management (view, edit, delete)
   - Locale management (view, create, edit, delete)

2. **User Management**:
   - User listing and management
   - User creation and editing

3. **Core System Functions**:
   - Dashboard access
   - Product management
   - Category management
   - And other essential features

Sources:
- `packages/Webkul/Admin/tests/Feature/Acl/Settings/ChannelAclTest.php`
- `packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php`
- `packages/Webkul/Admin/tests/Feature/Acl/Settings/CurrencyAclTest.php`
- `packages/Webkul/Admin/tests/Feature/Acl/Settings/LocaleAclTest.php`

## Integration with the Authentication System

The ACL system is tightly integrated with the authentication system. When a user logs in, their role and associated permissions are loaded as part of their session. These permissions are then used by the ACLMiddleware to enforce access controls across the application.

```mermaid
flowchart TD
    A["User Login"] --> B["Authentication"]
    B --> C["Load User Role"]
    C --> D["Load Permissions"]
    D --> E["Store in Session"]
    E --> F["Apply ACL Restrictions\non subsequent requests"]
```

Sources:
- `packages/Webkul/User/tests/Feature/UserTest.php`

## Best Practices for ACL Implementation

1. **Role Granularity**: Create roles with appropriate permission levels rather than giving all users full access
2. **Principle of Least Privilege**: Assign the minimum permissions necessary for users to perform their job functions
3. **Regular Review**: Periodically review and audit roles and permissions to ensure they remain appropriate
4. **Testing**: Always test ACL restrictions to ensure they are properly enforced

## Conclusion

The ACL system in UnoPim provides a robust framework for managing user permissions and access control. Through its hierarchical permission structure and role-based approach, it enables administrators to implement precise access controls that align with organizational requirements and security best practices.

---

# Page: Notifications

# Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/NotificationController.php](packages/Webkul/Admin/src/Http/Controllers/NotificationController.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/emails/data-transfer/index.blade.php](packages/Webkul/Admin/src/Resources/views/emails/data-transfer/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/notifications/index.blade.php](packages/Webkul/Admin/src/Resources/views/notifications/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/users/reset-password/create.blade.php](packages/Webkul/Admin/src/Resources/views/users/reset-password/create.blade.php)
- [packages/Webkul/Admin/src/Routes/notification-routes.php](packages/Webkul/Admin/src/Routes/notification-routes.php)
- [packages/Webkul/Admin/tests/Feature/Notification/UserNotifyTest.php](packages/Webkul/Admin/tests/Feature/Notification/UserNotifyTest.php)
- [packages/Webkul/Notification/src/Events/CreateNotification.php](packages/Webkul/Notification/src/Events/CreateNotification.php)
- [packages/Webkul/Notification/src/Listeners/NotificationListener.php](packages/Webkul/Notification/src/Listeners/NotificationListener.php)
- [packages/Webkul/Notification/src/Mail/UserNotify.php](packages/Webkul/Notification/src/Mail/UserNotify.php)
- [packages/Webkul/Notification/src/Models/Notification.php](packages/Webkul/Notification/src/Models/Notification.php)
- [packages/Webkul/Notification/src/Providers/NotificationServiceProvider.php](packages/Webkul/Notification/src/Providers/NotificationServiceProvider.php)

</details>



## Purpose and Scope

This document describes the notification system in UnoPim, which provides a way to inform administrators about important events within the application. The notification system includes an in-app notification center, real-time notifications, and email capabilities. This document focuses on the technical implementation of notifications; for details about specific event types that trigger notifications, see [Event System](#2.2).

## Overview

The notification system in UnoPim provides a centralized way to notify admin users about system events such as completed imports/exports, process completions, errors, and other administrative alerts. Notifications appear in the admin interface header and can be viewed in detail on a dedicated notifications page.

```mermaid
graph TD
    subgraph "Notification Flow"
        A["System Event"] --> B["NotificationEvent"]
        B --> C["NotificationListener"]
        C --> D["Database: notifications"]
        C --> E["Email Notification\n(Optional)"]
        C --> F["CreateNotification\n(Broadcast)"]
        F -->|"Channel: notification"| G["Real-time UI Update"]
    end
```

Sources: [packages/Webkul/Notification/src/Listeners/NotificationListener.php:19-49](), [packages/Webkul/Notification/src/Events/CreateNotification.php:11-45]()

## Core Components

The notification system consists of several interconnected components that work together to create, store, and display notifications.

```mermaid
classDiagram
    class NotificationEvent {
        +notificationData: array
    }
    
    class NotificationListener {
        +handle(event: NotificationEventInterface)
    }
    
    class Notification {
        +type: string
        +route: string
        +route_params: array
        +title: string
        +description: string
        +context: array
        +created_at: timestamp
        +userNotifications()
        +getCreatedAtHumanAttribute()
    }
    
    class UserNotification {
        +notification_id: int
        +admin_id: int
        +read: boolean
    }
    
    class UserNotify {
        +recipients: array
        +emailSubject: string
        +emailTemplate: string
        +templateData: mixed
        +envelope()
        +content()
    }
    
    class NotificationController {
        +index()
        +getNotifications()
        +viewedNotifications(id)
        +readAllNotifications()
    }
    
    NotificationEvent --> NotificationListener: dispatches
    NotificationListener --> Notification: creates
    Notification "1" --o "many" UserNotification: has
    NotificationListener --> UserNotify: sends email
    NotificationController --> Notification: retrieves
    NotificationController --> UserNotification: updates
```

Sources: [packages/Webkul/Notification/src/Models/Notification.php:8-41](), [packages/Webkul/Notification/src/Listeners/NotificationListener.php:12-50](), [packages/Webkul/Notification/src/Mail/UserNotify.php:12-50](), [packages/Webkul/Admin/src/Http/Controllers/NotificationController.php:7-99]()

### Notification Model

The `Notification` model represents a system notification and contains the core information displayed to users.

Key fields include:
- `type`: The notification type (e.g., "export", "import", etc.)
- `route`: The admin route to navigate to when a notification is clicked
- `route_params`: Parameters for the route
- `title`: The notification title
- `description`: The notification body/description
- `context`: Additional context data stored as JSON

Each notification can be associated with multiple users through the `userNotifications` relationship.

Sources: [packages/Webkul/Notification/src/Models/Notification.php:10-22]()

### Notification Event & Listener

The notification system uses an event-driven architecture. When a notification-worthy event occurs, a `NotificationEvent` is dispatched with the notification data.

The `NotificationListener` handles the event by:
1. Creating a notification record in the database
2. Associating it with the specified users
3. Optionally sending an email notification
4. Broadcasting a `CreateNotification` event for real-time updates

Sources: [packages/Webkul/Notification/src/Listeners/NotificationListener.php:19-49](), [packages/Webkul/Admin/tests/Feature/Notification/UserNotifyTest.php:6-41]()

### Email Notifications

When configured, the system can send email notifications alongside in-app notifications. The `UserNotify` mailable class is used to send these emails.

Sources: [packages/Webkul/Notification/src/Mail/UserNotify.php:12-50](), [packages/Webkul/Admin/src/Resources/views/emails/data-transfer/index.blade.php:1-11]()

## User Interface Components

The notification system includes two main UI components:

### Header Notification Dropdown

A notification dropdown in the admin header displays recent notifications and shows a count of unread notifications.

Features:
- Displays a badge with the count of unread notifications
- Shows recent notifications in a dropdown
- Allows marking all notifications as read
- Links to the full notification listing

Sources: [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:44-52](), [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:181-258]()

### Notification Listing Page

A dedicated page that displays all notifications with pagination.

Features:
- Lists all notifications with their title, description, and time
- Supports pagination
- Shows notifications in chronological order
- Clicking a notification marks it as read and navigates to the associated route if available

Sources: [packages/Webkul/Admin/src/Resources/views/notifications/index.blade.php:1-169]()

## API and Routes

The notification system exposes several routes for interacting with notifications:

| Route | Method | Description |
|-------|--------|-------------|
| `admin.notification.index` | GET | Displays the notification listing page |
| `admin.notification.get_notification` | GET | API endpoint to fetch notifications (supports filtering and pagination) |
| `admin.notification.viewed_notification` | GET | Marks a notification as viewed and redirects to its associated route |
| `admin.notification.read_all` | POST | Marks all notifications as read |

Sources: [packages/Webkul/Admin/src/Routes/notification-routes.php:1-20](), [packages/Webkul/Admin/src/Http/Controllers/NotificationController.php:7-99]()

## Creating Notifications

To create a notification in the system, you need to dispatch a `NotificationEvent` with the notification data:

```mermaid
sequenceDiagram
    participant A as "System Process"
    participant B as "NotificationEvent"
    participant C as "NotificationListener"
    participant D as "Notification Model"
    participant E as "UserNotification Model"
    participant F as "Email Service"
    participant G as "Real-time Broadcast"
    
    A->>B: dispatch(notificationData)
    B->>C: handle(event)
    C->>D: create(notification data)
    D->>E: createMany(userNotificationsData)
    C->>G: event(CreateNotification)
    
    alt mailable is true
        C->>F: Mail::queue(UserNotify)
    end
```

The notification data structure should include:

| Field | Description |
|-------|-------------|
| `type` | The notification type (e.g., "export", "import") |
| `route` | (Optional) The admin route to navigate to when clicked |
| `route_params` | (Optional) Parameters for the route |
| `title` | The notification title |
| `description` | The notification body/description |
| `context` | (Optional) Additional context data |
| `user_ids` | Array of admin user IDs to receive the notification |
| `mailable` | (Optional) Whether to send an email notification |
| `user_emails` | (Optional) Array of email addresses when mailable is true |
| `templateName` | (Optional) Email template name when mailable is true |
| `templateData` | (Optional) Email template data when mailable is true |

Example:

```php
$notificationData = [
    'type'         => 'export',
    'route'        => 'admin.settings.data_transfer.tracker.view',
    'route_params' => ['batch_id' => $exportData->id],
    'title'        => 'Export Process Started',
    'description'  => 'The export process for your data has started successfully.',
    'user_ids'     => [$userId],
    'mailable'     => true,
    'user_emails'  => [$userEmail],
    'templateName' => 'admin::emails.data-transfer.index',
    'templateData' => [
        'export' => $exportData,
    ],
];

NotificationEvent::dispatch($notificationData);
```

Sources: [packages/Webkul/Admin/tests/Feature/Notification/UserNotifyTest.php:6-41](), [packages/Webkul/Notification/src/Listeners/NotificationListener.php:19-49]()

## Real-time Notifications

The notification system supports real-time updates through broadcasting. When a new notification is created, the `CreateNotification` event is broadcast on the `notification` channel with the event name `create-notification`.

This enables the notification UI to update in real-time when new notifications are created, without requiring a page refresh.

Sources: [packages/Webkul/Notification/src/Events/CreateNotification.php:11-45]()

## Integration with Other Systems

The notification system is integrated with several other components in UnoPim:

1. **Data Transfer**: Import/export processes notify users of completion or errors
2. **User Management**: Notifications are associated with specific admin users
3. **Admin UI**: Notifications appear in the admin header and have a dedicated page

```mermaid
graph TD
    subgraph "Key Systems Integration"
        A["Data Transfer System"] -->|"Triggers"| B["Notification System"]
        C["User Management"] -->|"Associates with"| B
        B -->|"Displays in"| D["Admin UI"]
        B -->|"Can email via"| E["Email System"]
    end
```

Sources: [packages/Webkul/Admin/tests/Feature/Notification/UserNotifyTest.php:6-41](), [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:44-52]()

---

# Page: Installation & Deployment

# Installation & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [dockerfiles/q-entrypoint.sh](dockerfiles/q-entrypoint.sh)
- [dockerfiles/q.Dockerfile](dockerfiles/q.Dockerfile)
- [dockerfiles/web-entrypoint.sh](dockerfiles/web-entrypoint.sh)
- [dockerfiles/web.Dockerfile](dockerfiles/web.Dockerfile)
- [packages/Webkul/ElasticSearch/src/Client/Fake/FakeElasticClient.php](packages/Webkul/ElasticSearch/src/Client/Fake/FakeElasticClient.php)
- [packages/Webkul/Installer/src/Console/Commands/DefaultUser.php](packages/Webkul/Installer/src/Console/Commands/DefaultUser.php)
- [packages/Webkul/Installer/src/Console/Commands/PurgeUnusedImages.php](packages/Webkul/Installer/src/Console/Commands/PurgeUnusedImages.php)
- [packages/Webkul/Installer/src/Providers/InstallerServiceProvider.php](packages/Webkul/Installer/src/Providers/InstallerServiceProvider.php)
- [packages/Webkul/Installer/tests/Feature/CommandTest.php](packages/Webkul/Installer/tests/Feature/CommandTest.php)
- [packages/Webkul/Installer/tests/UserCreateCommandTestCase.php](packages/Webkul/Installer/tests/UserCreateCommandTestCase.php)
- [phpunit.xml](phpunit.xml)
- [tests/Pest.php](tests/Pest.php)

</details>



This page provides comprehensive instructions for installing and deploying the UnoPim Product Information Management system. It covers system requirements, installation methods (traditional and Docker-based), and post-installation maintenance commands. For information about configuring the system after installation, refer to relevant sections in the [Core Components](#2.1) and [Admin Interface](#4) pages.

## System Requirements

Before installing UnoPim, ensure your server meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Server    | Apache 2    |
| RAM       | 8GB or more |
| Node.js   | 18.17.1 LTS or higher |
| PHP       | 8.2 or higher |
| Composer  | 2.5 or higher |
| MySQL     | 8.0.32 or higher |

Sources: [README.md:15-22]()

## Installation Methods

UnoPim can be installed using either traditional installation methods or Docker containers.

### Traditional Installation

Follow these steps to install UnoPim using Composer:

1. **Project Setup**:
   ```bash
   composer create-project unopim/unopim
   cd unopim
   ```

2. **Run Installer**:
   ```bash
   php artisan unopim:install
   ```

3. **Start the Application**:
   ```bash
   php artisan serve
   ```

4. **Access UnoPim**:
   Open your browser and navigate to `http://localhost:8000`.

5. **Start Queue Worker** (required for import/export operations):
   ```bash
   php artisan queue:work
   ```

Sources: [README.md:84-109]()

### Docker Installation

If you prefer using Docker, follow these steps:

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/unopim/unopim.git
   cd unopim
   ```

2. **Start Docker Containers**:
   ```bash
   docker-compose up -d
   ```

3. **Access the Application**:
   - Web Application: `http://localhost:8000`
   - MySQL Database: `localhost:3306`
   - Mailpit (for email testing): `http://localhost:8025`

> **Note**: If MySQL is already running on your system, you may need to modify the port in the `docker-compose.yml` and `.env` files.

Sources: [README.md:115-136](), [docker-compose.yml:1-49]()

## Docker Deployment Architecture

### Docker Container Architecture

```mermaid
graph TD
    subgraph "UnoPim Docker Environment"
        A["unopim-web"]
        B["unopim-mysql"]
        C["unopim-q"]
        D["unopim-mailpit"]
        E[("unopim-mysql-disk")]
    end

    A -->|"depends on"| B
    C -->|"depends on"| B
    B -->|"persists data to"| E
    
    A -->|"runs"| F["web-entrypoint.sh"]
    C -->|"runs"| G["q-entrypoint.sh"]
    
    F -->|"executes"| H["php artisan unopim:install -n"]
    G -->|"executes"| I["php artisan queue:listen"]
    
    subgraph "Exposed Ports"
        J["8000:80 (Web Application)"]
        K["3306:3306 (MySQL)"]
        L["8025:8025 (Mail Testing)"]
    end
    
    A --> J
    B --> K
    D --> L
```

The Docker setup includes:

1. **unopim-web**: Web application container that runs Apache and serves the application
2. **unopim-mysql**: MySQL database container for persistent data storage
3. **unopim-q**: Queue worker container that processes background tasks
4. **unopim-mailpit**: Mail testing container for capturing outgoing emails

The web container automatically runs the installation process on first launch and serves the application. The queue container continuously processes background jobs such as imports, exports, and notifications.

Sources: [docker-compose.yml:1-49](), [dockerfiles/web-entrypoint.sh:1-17](), [dockerfiles/q-entrypoint.sh:1-4]()

## Command-line Tools

UnoPim provides several command-line tools to manage and maintain the system.

### User Management

The `unopim:user:create` command allows you to create new users with specific roles and permissions:

```bash
php artisan unopim:user:create [options]
```

Available options:

| Option | Description |
|--------|-------------|
| `--name=` | The name of the user |
| `--email=` | The email address of the user |
| `--password=` | The password for the user |
| `--ui_locale=` | The UI locale (e.g., en_US) |
| `--timezone=` | The timezone of the user |
| `--admin` | Specify if the user is an admin |

Example for creating an admin user:

```bash
php artisan unopim:user:create --name="Admin User" --email=admin@example.com --password=securepassword --ui_locale=en_US --timezone=UTC --admin
```

If any options are omitted, the command will prompt you to provide them interactively.

Sources: [packages/Webkul/Installer/src/Console/Commands/DefaultUser.php:21-28](), [packages/Webkul/Installer/src/Console/Commands/DefaultUser.php:296-351]()

### System Maintenance

#### Image Management

The `unopim:images:purge-unused` command helps you identify and remove unused product images to free up storage space:

```bash
php artisan unopim:images:purge-unused [--dry-run]
```

Options:
- `--dry-run`: Lists unused images without deleting them

This command scans all product data, identifies images stored in the system that are no longer referenced by any product, and removes them. The dry-run option allows you to preview what would be deleted.

Sources: [packages/Webkul/Installer/src/Console/Commands/PurgeUnusedImages.php:16-191]()

## Installation Process Flow

```mermaid
flowchart TD
    A["Start Installation"] --> B{["Installation Method"]}
    
    B -->|"Traditional"| C["Run composer create-project unopim/unopim"]
    B -->|"Docker"| K["Run docker-compose up -d"]
    
    C --> D["php artisan unopim:install"]
    D --> E["Database Migration"]
    E --> F["Default User Setup"]
    F --> G["Initial Configuration"]
    G --> H["Publish Assets"]
    H --> I["php artisan serve"]
    I --> J["Access http://localhost:8000"]
    
    K --> L["Container Setup"]
    L --> M["Automatic Installation via entrypoint.sh"]
    M --> N["Database Setup in unopim-mysql"]
    N --> O["Access http://localhost:8000"]
    
    J & O --> P["Post-Installation Configuration"]
    P --> Q["Create Additional Users"]
    Q --> R["Configure Channels & Locales"]
    R --> S["Setup Products & Categories"]
```

This diagram illustrates the flow of both installation methods, from initiation to post-installation configuration.

Sources: [README.md:84-109](), [dockerfiles/web-entrypoint.sh:1-17]()

## Post-Installation Steps

After successful installation, regardless of the method used, you should:

1. **Set Up Additional Users**: Create users with appropriate roles and permissions.
   ```bash
   php artisan unopim:user:create
   ```

2. **Configure the Queue Worker**: For production use, set up a persistent queue worker using Supervisor or a similar tool.
   ```bash
   # Development environment
   php artisan queue:work
   
   # Production environment
   # Use Supervisor or systemd to keep the queue running
   ```

3. **Set Up ElasticSearch** (if needed): Configure ElasticSearch for improved product and category searching.

Sources: [README.md:105-109]()

## Troubleshooting

### Common Installation Issues

1. **Database Connection Issues**:
   - Verify database credentials in `.env` file
   - Ensure MySQL server is running and accessible

2. **Permission Problems**:
   - Ensure storage and bootstrap/cache directories are writable by the web server
   - For Docker: `chown -R 1001:1001 /var/www/html` is run automatically, but may need manual adjustment in some environments

3. **Queue Worker Not Processing Jobs**:
   - Verify queue worker is running (`php artisan queue:work`)
   - Check for errors in the Laravel log files

4. **Docker Port Conflicts**:
   - If port 8000 or 3306 is already in use, modify port mappings in `docker-compose.yml`

Sources: [dockerfiles/web-entrypoint.sh:1-17](), [README.md:134-136]()

## Testing the Installation

UnoPim includes a test suite to verify system functionality:

```bash
# Run all tests
php artisan test

# Run specific test suites
php artisan test --testsuite="Installer Test"
```

The Installer test suite specifically tests the installation and user creation commands to ensure they function correctly.

Sources: [phpunit.xml:32-34](), [packages/Webkul/Installer/tests/Feature/CommandTest.php:1-167]()

---

# Page: Docker Setup

# Docker Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [dockerfiles/q-entrypoint.sh](dockerfiles/q-entrypoint.sh)
- [dockerfiles/q.Dockerfile](dockerfiles/q.Dockerfile)
- [dockerfiles/web-entrypoint.sh](dockerfiles/web-entrypoint.sh)
- [dockerfiles/web.Dockerfile](dockerfiles/web.Dockerfile)

</details>



This page documents the Docker-based deployment of UnoPim. Docker provides a standardized way to deploy UnoPim with all its dependencies in isolated containers, ensuring consistency across different environments. For information about installation using other methods, see [Installation & Deployment](#13).

## Overview

UnoPim's Docker configuration uses multiple containers to create a complete application environment:

1. **Web Application Container** - Runs the main UnoPim application with Apache
2. **MySQL Database Container** - Stores all application data
3. **Queue Worker Container** - Processes background jobs for imports/exports and other asynchronous tasks
4. **Mail Testing Container** - Captures outgoing emails for testing purposes

The Docker setup automatically handles installation and configuration of the application, making deployment simple and reproducible.

Sources: [README.md:111-136](), [docker-compose.yml:1-49]()

## Architecture

Below is a diagram showing how the Docker containers interact in the UnoPim system:

```mermaid
graph TD
    subgraph "Docker Environment"
        U["unopim-web
        (Apache/PHP)"] --> M["unopim-mysql
        (MySQL 8)"]
        U <--> V["Mounted Volume
        (Application Code)"]
        Q["unopim-q
        (Queue Worker)"] --> M
        Q <--> V
        U <-.-> MP["unopim-mailpit
        (Mail Testing)"]
    end
    
    subgraph "Host Machine"
        Browser["Web Browser"] --> |"http://localhost:8000"| U
        MailClient["Mail Client"] --> |"http://localhost:8025"| MP
        DB["Database Client"] --> |"localhost:3306"| M
    end
```

This architecture separates concerns by running different components in dedicated containers while sharing the application codebase through mounted volumes.

Sources: [docker-compose.yml:1-49]()

## Container Services

### Web Application Container (unopim-web)

The web container runs the main UnoPim application with Apache and PHP. It handles HTTP requests and serves the application's web interface.

```mermaid
flowchart TD
    A["Docker Build"] --> B["Base Image:
    webkul/unopim:1.0.1"]
    B --> C["web-entrypoint.sh"]
    C --> D{"Lock file
    exists?"}
    D -->|"No"| E["Run initial setup:
    - composer install
    - npm install
    - php artisan unopim:install -n
    - Create lock file"]
    D -->|"Yes"| F["Skip initial setup"]
    E --> G["Set file permissions"]
    F --> G
    G --> H["Start Apache"]
```

The entrypoint script checks for a lock file to determine if initial setup is needed, then starts Apache to serve the application.

Sources: [dockerfiles/web.Dockerfile:1-4](), [dockerfiles/web-entrypoint.sh:1-17](), [docker-compose.yml:3-14]()

### Queue Worker Container (unopim-q)

The queue worker container runs Laravel's queue worker to process background jobs such as imports, exports, and other asynchronous tasks.

```mermaid
flowchart TD
    A["Docker Build"] --> B["Base Image:
    webkul/unopim:1.0.1"]
    B --> C["q-entrypoint.sh"]
    C --> D["Run queue:listen command"]
    D --> E["Process jobs from queue"]
```

This container runs continuously and processes jobs from the queue as they are added.

Sources: [dockerfiles/q.Dockerfile:1-4](), [dockerfiles/q-entrypoint.sh:1-4](), [docker-compose.yml:28-37]()

### MySQL Container (unopim-mysql)

The MySQL container runs the database server that stores all application data. It uses a persistent volume to ensure data is retained even when containers are stopped or restarted.

Key configuration:
- Image: `mysql:8`
- Persistent volume: `unopim-mysql-disk`
- Port mapping: `3306:3306`
- Environment variables:
  - `MYSQL_ROOT_PASSWORD: password`
  - `MYSQL_DATABASE: unopim`

Sources: [docker-compose.yml:16-27]()

### Mail Testing Container (unopim-mailpit)

The Mailpit container captures outgoing emails from the application for testing purposes. It provides a web interface to view sent emails without actually delivering them to recipients.

Key configuration:
- Image: `axllent/mailpit:latest`
- Port mapping: `8025:8025` (web interface)

Sources: [docker-compose.yml:39-44]()

## Setup Instructions

### Prerequisites

Before setting up UnoPim with Docker, ensure you have:

1. Docker and Docker Compose installed on your system
2. Git installed (to clone the repository)
3. Port 8000, 3306, and 8025 available on your host machine

### Step-by-Step Setup

1. **Clone the repository**:
   ```bash
   # Using HTTPS
   git clone https://github.com/unopim/unopim.git
   
   # OR using SSH
   git clone git@github.com:unopim/unopim.git
   ```

2. **Enter the project directory**:
   ```bash
   cd unopim
   ```

3. **Start the Docker containers**:
   ```bash
   docker-compose up -d
   ```

4. **Wait for initialization to complete**:
   The first time you run the containers, the web container will:
   - Install PHP dependencies with Composer
   - Install Node.js dependencies with NPM
   - Run the UnoPim installer
   
   This process may take several minutes depending on your system.

5. **Access the application**:
   - UnoPim application: http://localhost:8000
   - Mail testing interface: http://localhost:8025
   - MySQL database: localhost:3306 (for direct database connections)

Sources: [README.md:111-136](), [docker-compose.yml:1-49]()

## Docker Compose Configuration

The Docker Compose file defines all the services, volumes, and networks used by the application. Below is a detailed explanation of the `docker-compose.yml` file:

| Service | Description | Base Image | Ports | Volumes | Dependencies |
|---------|-------------|------------|-------|---------|--------------|
| unopim-web | Main web application | webkul/unopim:1.0.1 | 8000:80 | .:/var/www/html | unopim-mysql |
| unopim-mysql | Database server | mysql:8 | 3306:3306 | unopim-mysql-disk:/var/lib/mysql | None |
| unopim-q | Queue worker | webkul/unopim:1.0.1 | None | .:/var/www/html | unopim-mysql |
| unopim-mailpit | Mail testing | axllent/mailpit:latest | 8025:8025 | None | None |

The configuration uses a named volume (`unopim-mysql-disk`) to persist database data between container restarts.

Sources: [docker-compose.yml:1-49]()

## Customization

### Changing MySQL Port

If you already have MySQL running on port 3306, you can change the port mapping in the `docker-compose.yml` file:

1. Edit the `docker-compose.yml` file
2. Change the ports configuration for the unopim-mysql service:
   ```yaml
   ports:
     - "3307:3306"  # Change 3306 to another port like 3307
   ```
3. Update the database connection in the `.env` file to use the new port
4. Restart the containers with `docker-compose up -d`

### Persistent Storage

The Docker setup uses named volumes to persist data:

```mermaid
graph TD
    subgraph "Docker Volumes"
        V1["unopim-mysql-disk"] --> |"Stores"| D1["Database Files"]
    end
    
    subgraph "Bind Mounts"
        H["Host Directory (.)"] --> |"Mounted to"| A["/var/www/html in containers"]
    end
```

This ensures that:
1. Database data persists even when containers are stopped or removed
2. Application code changes on the host are immediately reflected in the containers

Sources: [docker-compose.yml:9-10](), [docker-compose.yml:19-20](), [docker-compose.yml:34-35](), [docker-compose.yml:47-48]()

## Maintenance Operations

### Viewing Logs

To view logs from the containers:

```bash
# View logs from all containers
docker-compose logs

# View logs from a specific container
docker-compose logs unopim-web

# Follow log output
docker-compose logs -f unopim-web
```

### Running Commands in Containers

To run commands inside the containers:

```bash
# Run a command in the web container
docker-compose exec unopim-web php artisan list

# Access a shell in the web container
docker-compose exec unopim-web bash

# Run a MySQL command
docker-compose exec unopim-mysql mysql -uroot -ppassword unopim
```

### Stopping and Removing Containers

```bash
# Stop containers
docker-compose stop

# Stop and remove containers
docker-compose down

# Stop and remove containers, volumes, and networks
docker-compose down -v
```

## Troubleshooting

### Common Issues

1. **Port conflicts**: If you see an error like "port is already allocated," change the port mapping in `docker-compose.yml`.

2. **Permission issues**: If you encounter permission errors, you may need to adjust file permissions:
   ```bash
   docker-compose exec unopim-web chown -R 1001:1001 /var/www/html
   ```

3. **Container not starting**: Check the logs for errors:
   ```bash
   docker-compose logs unopim-web
   ```

4. **Database connection issues**: Ensure the MySQL container is running and the `.env` file has the correct database connection settings:
   ```
   DB_HOST=unopim-mysql
   DB_PORT=3306
   DB_DATABASE=unopim
   DB_USERNAME=root
   DB_PASSWORD=password
   ```

Sources: [README.md:134-136](), [docker-compose.yml:1-49](), [dockerfiles/web-entrypoint.sh:1-17]()

## Container Initialization Process

The initialization process for the containers is managed by entrypoint scripts:

```mermaid
sequenceDiagram
    participant User
    participant Docker
    participant Web as unopim-web
    participant DB as unopim-mysql
    participant Queue as unopim-q
    
    User->>Docker: docker-compose up -d
    Docker->>DB: Start database container
    Docker->>Web: Start web container
    Docker->>Queue: Start queue container
    
    Web->>Web: Check for lock file
    
    alt Lock file does not exist
        Web->>Web: composer install
        Web->>Web: npm install
        Web->>DB: Connect to database
        Web->>Web: php artisan unopim:install -n
        Web->>Web: Create lock file
    end
    
    Web->>Web: Set file permissions
    Web->>Web: Start Apache
    
    Queue->>Queue: Start queue listener
    Queue->>DB: Connect to database
    
    User->>Web: Access application
```

This process ensures that the application is properly initialized only on the first run, with subsequent runs skipping the installation steps.

Sources: [dockerfiles/web-entrypoint.sh:1-17](), [dockerfiles/q-entrypoint.sh:1-4]()

---

# Page: Installer Commands

# Installer Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/ElasticSearch/src/Client/Fake/FakeElasticClient.php](packages/Webkul/ElasticSearch/src/Client/Fake/FakeElasticClient.php)
- [packages/Webkul/Installer/src/Console/Commands/DefaultUser.php](packages/Webkul/Installer/src/Console/Commands/DefaultUser.php)
- [packages/Webkul/Installer/src/Console/Commands/PurgeUnusedImages.php](packages/Webkul/Installer/src/Console/Commands/PurgeUnusedImages.php)
- [packages/Webkul/Installer/src/Providers/InstallerServiceProvider.php](packages/Webkul/Installer/src/Providers/InstallerServiceProvider.php)
- [packages/Webkul/Installer/tests/Feature/CommandTest.php](packages/Webkul/Installer/tests/Feature/CommandTest.php)
- [packages/Webkul/Installer/tests/UserCreateCommandTestCase.php](packages/Webkul/Installer/tests/UserCreateCommandTestCase.php)
- [phpunit.xml](phpunit.xml)
- [tests/Pest.php](tests/Pest.php)

</details>



## Overview

This document details the command-line tools provided by the UnoPim system for installation and maintenance tasks. The installer commands facilitate user management and system maintenance operations, making them essential for both initial setup and ongoing administration.

For information about Docker-based deployment, see [Docker Setup](#13.1).

## Available Commands

UnoPim provides several command-line utilities that can be executed through the Laravel Artisan CLI. These commands are registered in the installer service provider.

```mermaid
graph TD
    subgraph "Installer Command Registration"
        ISP["InstallerServiceProvider"]
        RC["registerCommands()"]
        CMD["Commands Array"]
        
        ISP --> RC
        RC --> CMD
        
        CMD --> UC["unopim:user:create"]
        CMD --> PUI["unopim:images:purge-unused"]
    end
    
    subgraph "Command Execution Flow"
        CLI["CLI Input"]
        ART["Artisan Kernel"]
        
        CLI --> ART
        ART --> UC
        ART --> PUI
        
        UC --> UH["User Command Handler"]
        PUI --> PH["Purge Handler"]
    end
```

Sources: [packages/Webkul/Installer/src/Providers/InstallerServiceProvider.php:56-65]()

## User Management Command

### unopim:user:create

This command allows administrators to create new users from the command line. It can create both administrator and regular users with custom settings.

#### Command Signature

```
unopim:user:create 
        {--name= : The name of the user}
        {--email= : The email address of the user}
        {--password= : The password for the user}
        {--ui_locale= : The UI locale (e.g., en_US) of the user}
        {--timezone= : The timezone of the user}
        {--admin : Specify if the user is an admin}
```

Sources: [packages/Webkul/Installer/src/Console/Commands/DefaultUser.php:21-27]()

#### Description

The command creates a new user in the system with the specified attributes. If any required attributes are not provided via command-line options, the command will interactively prompt for input.

#### Parameters

| Option | Description | Required | Default |
|--------|-------------|----------|---------|
| `--name` | User's full name | No (prompts if omitted) | "Admin" for admin users, "User" for regular users |
| `--email` | User's email address | No (prompts if omitted) | "admin@example.com" for admin users, "user@example.com" for regular users |
| `--password` | User's login password | No (prompts if omitted) | "admin@123" for admin users, "user@123" for regular users |
| `--ui_locale` | User interface language | No (prompts if omitted) | Based on environment variable APP_LOCALE |
| `--timezone` | User's timezone | No (prompts if omitted) | Based on environment variable APP_LOCALE |
| `--admin` | Flag to create an admin user | No | false |

Sources: [packages/Webkul/Installer/src/Console/Commands/DefaultUser.php:34-73]()

#### Input Validation

The command performs validation on inputs to ensure they meet the system requirements:

- Names must contain only alphanumeric characters and spaces
- Email addresses must be valid and not already in use
- Passwords must be at least 6 characters long
- UI locale must be one of the supported locales
- Timezone must be valid

Sources: [packages/Webkul/Installer/src/Console/Commands/DefaultUser.php:405-527]()

#### Execution Flow

```mermaid
flowchart TD
    Start["Command Start"] --> CheckInput["Check Input Parameters"]
    CheckInput --> Missing{"Missing\nParameters?"}
    Missing -- "Yes" --> Prompt["Prompt for Input"]
    Missing -- "No" --> Validate["Validate All Parameters"]
    Prompt --> Validate
    
    Validate --> Valid{"All Valid?"}
    Valid -- "No" --> Prompt
    Valid -- "Yes" --> Admin{"Is Admin\nUser?"}
    
    Admin -- "Yes" --> AdminRole["Set Admin Role"]
    Admin -- "No" --> UserRole["Set User Role"]
    
    AdminRole --> Create["Create User in Database"]
    UserRole --> Create
    
    Create --> Success{"Success?"}
    Success -- "Yes" --> ShowSuccess["Display Success Message"]
    Success -- "No" --> ShowError["Display Error Message"]
    
    ShowSuccess --> End["Command End"]
    ShowError --> End
```

Sources: [packages/Webkul/Installer/src/Console/Commands/DefaultUser.php:296-351]()

#### Example Usage

Create an admin user with all options specified:

```bash
php artisan unopim:user:create --name="Admin User" --email=admin@example.com --password=secure123 --ui_locale=en_US --timezone=UTC --admin
```

Create a regular user with interactive prompts:

```bash
php artisan unopim:user:create
```

Sources: [packages/Webkul/Installer/tests/Feature/CommandTest.php:104-136]()

## System Maintenance Commands

### unopim:images:purge-unused

This command identifies and removes unused product images from the system storage, helping to optimize disk space.

#### Command Signature

```
unopim:images:purge-unused {--dry-run : List unused images without deleting them}
```

Sources: [packages/Webkul/Installer/src/Console/Commands/PurgeUnusedImages.php:16]()

#### Description

The command scans the product image storage, identifies which images are referenced in product attributes, and determines which images are no longer in use. These unused images can then be listed (with the `--dry-run` option) or permanently deleted.

#### Parameters

| Option | Description | Required | Default |
|--------|-------------|----------|---------|
| `--dry-run` | List unused images without deleting them | No | false |

Sources: [packages/Webkul/Installer/src/Console/Commands/PurgeUnusedImages.php:16]()

#### Execution Flow

```mermaid
flowchart TD
    Start["Command Start"] --> GetAttrs["Get Image Attributes"]
    GetAttrs --> GetAllImages["Get All Images from Storage"]
    GetAllImages --> GetUsed["Get Used Images from Database"]
    
    GetUsed --> FindUnused["Identify Unused Images"]
    FindUnused --> HasUnused{"Found Unused\nImages?"}
    
    HasUnused -- "No" --> NoUnused["Display 'No unused images'"]
    HasUnused -- "Yes" --> CountUnused["Display Count of Unused Images"]
    
    CountUnused --> IsDry{"Dry Run\nMode?"}
    IsDry -- "Yes" --> ListImages["List Unused Images"]
    IsDry -- "No" --> Delete["Delete Unused Images"]
    
    Delete --> CleanDirs["Clean Empty Directories"]
    
    NoUnused --> End["Command End"]
    ListImages --> End
    CleanDirs --> End
```

Sources: [packages/Webkul/Installer/src/Console/Commands/PurgeUnusedImages.php:30-75]()

#### How It Works

The command performs these steps:

1. Identifies all image and gallery-type attributes in the system
2. Retrieves all image files from the product storage directory
3. Scans the product database to determine which images are in use
4. Compares the two lists to identify unused images
5. Either lists or deletes the unused images based on the `--dry-run` flag
6. Removes empty directories after deletion

The image detection process is thorough, examining all product attributes including:
- Common attributes
- Locale-specific attributes
- Channel-specific attributes
- Channel-locale-specific attributes

Sources: [packages/Webkul/Installer/src/Console/Commands/PurgeUnusedImages.php:77-190]()

#### Example Usage

List all unused images without deleting them:

```bash
php artisan unopim:images:purge-unused --dry-run
```

Delete all unused images:

```bash
php artisan unopim:images:purge-unused
```

## Integration with System Architecture

The installer commands are integrated with UnoPim's core architecture as shown below:

```mermaid
graph TD
    subgraph "Command Line Interface"
        ART["Artisan CLI"]
        UC["unopim:user:create"]
        PUI["unopim:images:purge-unused"]
    end

    subgraph "Core Infrastructure"
        DB[(Database)]
        FS["File Storage"]
        RM["Role Management"]
        LM["Locale Management"]
    end

    subgraph "Admin System"
        AM["Admin Models"]
        PM["Product Models"]
        UI["Admin UI"]
    end

    ART --> UC
    ART --> PUI
    
    UC --> AM
    UC --> RM
    UC --> LM
    UC --> DB
    
    PUI --> PM
    PUI --> FS
    PM --> DB
    
    AM --> UI
```

Sources: [packages/Webkul/Installer/src/Providers/InstallerServiceProvider.php:48-65](), [packages/Webkul/Installer/src/Console/Commands/DefaultUser.php:296-351](), [packages/Webkul/Installer/src/Console/Commands/PurgeUnusedImages.php:30-75]()

## Best Practices

When using the installer commands, consider these best practices:

1. **User Creation**:
   - Create admin users with strong passwords for production environments
   - Use specific locale and timezone settings that match your server configuration
   - Verify user creation by checking the success message and trying to log in

2. **Image Management**:
   - Run the purge command with `--dry-run` first to review what will be deleted
   - Schedule regular purges as part of system maintenance to keep storage optimized
   - Perform image purges during low-traffic periods to minimize impact on performance

3. **Automation**:
   - These commands can be included in deployment scripts or scheduled tasks
   - For creating users in scripts, provide all parameters to avoid interactive prompts
   - Log command outputs when running as scheduled tasks to track results

Sources: [packages/Webkul/Installer/src/Console/Commands/DefaultUser.php:296-351](), [packages/Webkul/Installer/src/Console/Commands/PurgeUnusedImages.php:30-75]()