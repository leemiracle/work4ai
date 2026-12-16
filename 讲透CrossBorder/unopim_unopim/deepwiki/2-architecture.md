<!-- source: DeepWiki mcp.deepwiki.com · repo unopim/unopim · page 2 Architecture · fetched 2026-11-17 -->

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

