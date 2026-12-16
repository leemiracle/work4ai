<!-- source: DeepWiki mcp.deepwiki.com · repo invoiceninja/invoiceninja · page 3 Backend Core · fetched 2026-11-17 -->

# Backend Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION.txt](VERSION.txt)
- [app/Casts/ClientSyncCast.php](app/Casts/ClientSyncCast.php)
- [app/Casts/InvoiceSyncCast.php](app/Casts/InvoiceSyncCast.php)
- [app/Casts/PaymentSyncCast.php](app/Casts/PaymentSyncCast.php)
- [app/Casts/ProductSyncCast.php](app/Casts/ProductSyncCast.php)
- [app/Http/Controllers/ActivityController.php](app/Http/Controllers/ActivityController.php)
- [app/Http/Controllers/CreditController.php](app/Http/Controllers/CreditController.php)
- [app/Http/Controllers/InvoiceController.php](app/Http/Controllers/InvoiceController.php)
- [app/Http/Controllers/PaymentController.php](app/Http/Controllers/PaymentController.php)
- [app/Http/Controllers/ProductController.php](app/Http/Controllers/ProductController.php)
- [app/Http/Controllers/PurchaseOrderController.php](app/Http/Controllers/PurchaseOrderController.php)
- [app/Http/Controllers/QuoteController.php](app/Http/Controllers/QuoteController.php)
- [app/Http/Controllers/RecurringInvoiceController.php](app/Http/Controllers/RecurringInvoiceController.php)
- [app/Http/Controllers/RecurringQuoteController.php](app/Http/Controllers/RecurringQuoteController.php)
- [app/Jobs/Ninja/AdjustEmailQuota.php](app/Jobs/Ninja/AdjustEmailQuota.php)
- [app/Jobs/Ninja/MailWebhookSync.php](app/Jobs/Ninja/MailWebhookSync.php)
- [app/Jobs/Util/UploadAvatar.php](app/Jobs/Util/UploadAvatar.php)
- [app/Listeners/Mail/MailSentListener.php](app/Listeners/Mail/MailSentListener.php)
- [app/Models/Activity.php](app/Models/Activity.php)
- [app/Models/Backup.php](app/Models/Backup.php)
- [app/Models/StaticModel.php](app/Models/StaticModel.php)
- [app/Providers/EventServiceProvider.php](app/Providers/EventServiceProvider.php)
- [app/Repositories/InvoiceRepository.php](app/Repositories/InvoiceRepository.php)
- [app/Services/Credit/CreditService.php](app/Services/Credit/CreditService.php)
- [app/Services/Credit/MarkSent.php](app/Services/Credit/MarkSent.php)
- [app/Services/PurchaseOrder/MarkSent.php](app/Services/PurchaseOrder/MarkSent.php)
- [app/Services/Quickbooks/Models/QbProduct.php](app/Services/Quickbooks/Models/QbProduct.php)
- [app/Services/Quote/MarkSent.php](app/Services/Quote/MarkSent.php)
- [app/Services/Quote/QuoteService.php](app/Services/Quote/QuoteService.php)
- [app/Services/Recurring/RecurringService.php](app/Services/Recurring/RecurringService.php)
- [app/Transformers/ActivityTransformer.php](app/Transformers/ActivityTransformer.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/database.php](config/database.php)
- [config/filesystems.php](config/filesystems.php)
- [config/hashing.php](config/hashing.php)
- [config/ninja.php](config/ninja.php)
- [database/migrations/2023_04_27_045639_add_kmher_language.php](database/migrations/2023_04_27_045639_add_kmher_language.php)
- [routes/api.php](routes/api.php)
- [routes/web.php](routes/web.php)

</details>



The Backend Core section documents the server-side architecture of Invoice Ninja, focusing on the fundamental components that power the application. This page covers the key architectural patterns, code organization, configuration system, controller structure, and event handling mechanisms that form the backbone of the system.

For information about the frontend architecture, see [Frontend (Web Application)](#2).

## Architecture Overview

Invoice Ninja's backend follows a layered architecture with clear separation of concerns. The application is built on Laravel and implements several design patterns including Repository, Service, and Event-based patterns to maintain clean, maintainable code.

```mermaid
flowchart TD
    subgraph "API Layer"
        Routes["API Routes"]
        Controllers["Controllers"]
        Requests["Form Requests"]
    end

    subgraph "Business Logic Layer"
        Services["Service Classes"]
        Repositories["Repositories"]
        Events["Events"]
        Listeners["Listeners"]
    end

    subgraph "Data Layer"
        Models["Eloquent Models"]
        DB["Database"]
    end

    subgraph "Configuration"
        Config["Configuration Files"]
        Environment["Environment Settings"]
    end

    Routes --> Controllers
    Controllers --> Requests
    Controllers --> Repositories
    Controllers --> Services
    Services --> Repositories
    Services --> Events
    Repositories --> Models
    Models --> DB
    Events --> Listeners
    Config --> Environment
    Environment --> Services
    Environment --> Repositories
```

Sources:
- [app/Http/Controllers/InvoiceController.php:52-77]()
- [app/Http/Controllers/QuoteController.php:53-80]()
- [app/Repositories/InvoiceRepository.php:21-123]()
- [app/Services/Quote/QuoteService.php:29-37]()
- [config/ninja.php:1-268]()
- [app/Providers/EventServiceProvider.php:289-298]()

## Request Lifecycle

The diagram below shows how a typical API request flows through the Invoice Ninja system.

```mermaid
sequenceDiagram
    participant Client
    participant Routes as "API Routes"
    participant Middleware
    participant Controller
    participant Request as "Form Request"
    participant Service
    participant Repository
    participant Model
    participant DB as "Database"
    participant Events

    Client->>Routes: HTTP Request
    Routes->>Middleware: Route Match
    Middleware->>Request: Validation
    Middleware->>Controller: Handle Request
    Controller->>Request: Get Validated Data
    Controller->>Repository: Call Repository Method
    Controller->>Service: Call Service Method
    Service->>Repository: Data Operations
    Repository->>Model: Query Builder
    Model->>DB: SQL Query
    DB->>Model: Results
    Model->>Repository: Model Instance
    Repository->>Service: Processed Data
    Service->>Events: Dispatch Event
    Service->>Controller: Return Result
    Controller->>Client: JSON Response
```

Sources:
- [routes/api.php:1-570]()
- [app/Http/Controllers/InvoiceController.php:117-126]()
- [app/Http/Controllers/InvoiceController.php:224-251]()

## Configuration System

Invoice Ninja uses a configuration system based on Laravel's standard pattern but extends it with additional custom configurations. The primary configuration file is `config/ninja.php`, which contains essential settings for the application.

Configuration values are accessed through Laravel's `config()` helper or the `env()` function for environment-specific values.

### Key Configuration Files

| File | Purpose |
|------|---------|
| `config/ninja.php` | Invoice Ninja specific settings, features, and defaults |
| `config/app.php` | Core application settings including providers and middleware |
| `config/database.php` | Database connection settings with support for multi-tenant |
| `config/filesystems.php` | File storage configuration for documents, backups, etc. |

### Multi-Database Support

Invoice Ninja supports multi-database architecture through configuration:

```mermaid
flowchart TD
    MDB["MultiDBProvider"]
    App["Application"]
    DBC["Database Connections"]
    Tenant1["Company1 Database"]
    Tenant2["Company2 Database"]
    Main["Main Database"]

    App --> MDB
    MDB --> DBC
    DBC --> Main
    DBC --> Tenant1
    DBC --> Tenant2
```

Sources:
- [config/ninja.php:1-268]()
- [config/app.php:1-210]()
- [config/database.php:1-100]()
- [config/filesystems.php:1-43]()

## Controller Structure

Controllers follow a RESTful pattern with standard CRUD operations. Each controller extends `BaseController` and typically works with a related repository and service layer.

### Controller Inheritance Hierarchy

```mermaid
classDiagram
    BaseController <|-- EntityControllers
    EntityControllers <|-- InvoiceController
    EntityControllers <|-- QuoteController
    EntityControllers <|-- PaymentController
    EntityControllers <|-- CreditController
    EntityControllers <|-- RecurringInvoiceController
    EntityControllers <|-- PurchaseOrderController
    
    class BaseController {
        +listResponse()
        +itemResponse()
        +errorResponse()
    }
    
    class EntityControllers {
        #entity_type
        #entity_transformer
        +index()
        +create()
        +store()
        +show()
        +edit()
        +update()
        +destroy()
    }
    
    class InvoiceController {
        -invoice_repo
        +index()
        +create()
        +store()
        +show()
        +edit()
        +update()
        +destroy()
        +bulk()
    }
```

### Standard Controller Methods

A typical entity controller implements these standard methods:

| Method | Purpose | API Endpoint |
|--------|---------|--------------|
| `index()` | List resources | GET /api/v1/{entity} |
| `create()` | Show form for creating | GET /api/v1/{entity}/create |
| `store()` | Create new resource | POST /api/v1/{entity} |
| `show()` | Show specific resource | GET /api/v1/{entity}/{id} |
| `edit()` | Edit form for resource | GET /api/v1/{entity}/{id}/edit |
| `update()` | Update resource | PUT /api/v1/{entity}/{id} |
| `destroy()` | Delete resource | DELETE /api/v1/{entity}/{id} |
| `bulk()` | Perform bulk operations | POST /api/v1/{entity}/bulk |

Sources:
- [app/Http/Controllers/InvoiceController.php:53-592]()
- [app/Http/Controllers/QuoteController.php:53-442]()
- [app/Http/Controllers/CreditController.php:50-335]()
- [routes/api.php:130-400]()

## Repository Pattern

The application uses the repository pattern to abstract database interactions. Repositories handle CRUD operations and query construction.

```mermaid
flowchart TD
    Controller["Controller"]
    Repository["Repository"]
    Model["Eloquent Model"]
    DB["Database"]
    
    Controller -->|"save(), delete(), restore()"| Repository
    Repository -->|"query(), create(), update()"| Model
    Model -->|"SQL queries"| DB
    DB -->|"results"| Model
    Model -->|"model instances"| Repository
    Repository -->|"processed data"| Controller
```

### Base Repository Implementation

All repositories extend a base repository class that implements common methods. Entity-specific repositories add specialized methods for their domain.

Examples of specialized repositories:
- `InvoiceRepository`
- `QuoteRepository`
- `PaymentRepository`
- `CreditRepository`

Sources:
- [app/Repositories/InvoiceRepository.php:21-123]()
- [app/Http/Controllers/InvoiceController.php:63-77]()
- [app/Http/Controllers/QuoteController.php:75-80]()

## Service Pattern

Services encapsulate business logic and operations that span multiple repositories or require complex processing. Each entity typically has its own service class.

```mermaid
flowchart TD
    Controller["Controller"]
    Service["Service Class"]
    Repository["Repository"]
    Event["Events"]
    
    Controller -->|"calls"| Service
    Service -->|"business operations"| Repository
    Service -->|"dispatches"| Event
    Service -->|"returns processed data"| Controller
```

### Service Implementation Examples

Services are structured to provide fluent interfaces through method chaining:

```php
$invoice->service()
        ->markSent()
        ->adjustInventory()
        ->triggeredActions($request)
        ->save();
```

Key service classes include:
- `QuoteService`
- `CreditService`
- `InvoiceService`
- `RecurringService`

Sources:
- [app/Services/Quote/QuoteService.php:26-448]()
- [app/Services/Credit/CreditService.php:26-238]()
- [app/Services/Recurring/RecurringService.php:25-65]()

## Event System

Invoice Ninja uses Laravel's event system extensively for decoupled communication between components. Events are fired for significant state changes and listeners respond to these events.

```mermaid
flowchart TD
    subgraph "Events"
        InvoiceCreated["InvoiceWasCreated"]
        InvoiceUpdated["InvoiceWasUpdated"]
        QuoteCreated["QuoteWasCreated"]
        PaymentCreated["PaymentWasCreated"]
    end
    
    subgraph "Listeners"
        CreateActivity["CreateInvoiceActivity"]
        EmailNotification["InvoiceCreatedNotification"]
        UpdateActivity["UpdateInvoiceActivity"]
        QuoteActivity["CreatedQuoteActivity"]
    end
    
    Controller -->|"dispatches"| InvoiceCreated
    Service -->|"dispatches"| InvoiceUpdated
    InvoiceCreated --> CreateActivity
    InvoiceCreated --> EmailNotification
    InvoiceUpdated --> UpdateActivity
    QuoteCreated --> QuoteActivity
```

### Event Registration

Events and their listeners are registered in `app/Providers/EventServiceProvider.php`. The system defines events for all major entities including:

- Invoice events (created, updated, sent, paid)
- Quote events (created, approved, sent)
- Payment events (created, refunded, voided)
- Credit events (created, applied)
- Recurring invoice events

### Activity Logging

The event system is tightly integrated with an activity logging system that records user and system actions:

```mermaid
flowchart LR
    subgraph "Events"
        EntityEvent["Entity Event"]
    end
    
    subgraph "Activity System"
        ActivityListener["Activity Listener"]
        ActivityModel["Activity Model"]
        BackupModel["Backup Model"]
    end
    
    EntityEvent --> ActivityListener
    ActivityListener -->|"creates"| ActivityModel
    ActivityModel -->|"stores previous state"| BackupModel
```

The `Activity` model stores records of all significant actions in the system with defined constants for different types of activities.

Sources:
- [app/Http/Controllers/InvoiceController.php:238]()
- [app/Providers/EventServiceProvider.php:289-487]()
- [app/Models/Activity.php:72-360]()
- [app/Http/Controllers/ActivityController.php:40-117]()

## API Routes

Invoice Ninja exposes a RESTful API for all core functionality. Routes are defined in `routes/api.php` and follow consistent patterns.

```mermaid
flowchart TD
    APIRoutes["API Routes"]
    RouteGroups["Route Groups (Middleware)"]
    EntityRoutes["Entity-specific Routes"]
    
    APIRoutes --> RouteGroups
    RouteGroups --> EntityRoutes
    
    subgraph "Authentication"
        TokenAuth["Token Authentication"]
        EmailVerification["Email Verification"]
        PasswordProtection["Password Protection"]
    end
    
    RouteGroups --> TokenAuth
    TokenAuth --> EmailVerification
    EmailVerification --> PasswordProtection
```

### Route Groups

Routes are organized into groups with specific middleware:
- Authentication routes (`/api/v1/login`, `/api/v1/reset_password`)
- API routes (protected by `token_auth` middleware)
- Special routes for file downloads and webhooks

### Rate Limiting

API endpoints are protected by rate limiting middleware to prevent abuse:
- Standard API operations: `throttle:api`
- Login attempts: `throttle:login`
- Refresh token: `throttle:refresh`

Sources:
- [routes/api.php:130-220]()
- [routes/api.php:271-340]()
- [routes/web.php:1-63]()

## File Storage and Management

Invoice Ninja manages various types of files including PDFs, documents, and backups using Laravel's filesystem abstraction.

```mermaid
flowchart TD
    subgraph "Storage Drivers"
        Local["Local Storage"]
        S3["AWS S3"]
        Other["Other Drivers"]
    end
    
    subgraph "Document Types"
        Invoices["Invoice PDFs"]
        Quotes["Quote PDFs"]
        Credits["Credit PDFs"]
        Backups["Backup Files"]
        Attachments["Document Attachments"]
    end
    
    Service -->|"generates"| Invoices
    Service -->|"generates"| Quotes
    Service -->|"generates"| Credits
    FileSystem["Laravel Filesystem"]
    
    Invoices --> FileSystem
    Quotes --> FileSystem
    Credits --> FileSystem
    Backups --> FileSystem
    Attachments --> FileSystem
    
    FileSystem --> Local
    FileSystem --> S3
    FileSystem --> Other
```

The storage system is configured in `config/filesystems.php` and can be customized to use different drivers based on environment needs.

Sources:
- [config/filesystems.php:1-43]()
- [app/Models/Backup.php:1-40]()
- [app/Utils/Traits/MakesHash.php]() (referenced but not shown in detail)
- [app/Utils/Traits/SavesDocuments.php]() (referenced but not shown in detail)

## Conclusion

The Backend Core of Invoice Ninja is built on Laravel with a focus on clean architecture, separation of concerns, and maintainable code. The system uses repositories for data access, services for business logic, and an extensive event system for decoupled operations.

This architecture allows for flexibility in extending the system while maintaining a consistent pattern for development. The API-first approach ensures that all functionality is accessible through both the web interface and programmatic clients.

Sources:
- [composer.json:1-229]()
- [VERSION.txt:1]()
- [app/Http/Controllers/BaseController.php]() (referenced but not shown in detail)

---

