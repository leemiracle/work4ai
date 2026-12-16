<!-- source: DeepWiki mcp.deepwiki.com · repo invoiceninja/invoiceninja · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION.txt](VERSION.txt)
- [app/Casts/ClientSyncCast.php](app/Casts/ClientSyncCast.php)
- [app/Casts/InvoiceSyncCast.php](app/Casts/InvoiceSyncCast.php)
- [app/Casts/PaymentSyncCast.php](app/Casts/PaymentSyncCast.php)
- [app/Casts/ProductSyncCast.php](app/Casts/ProductSyncCast.php)
- [app/DataMapper/ClientSettings.php](app/DataMapper/ClientSettings.php)
- [app/DataMapper/CompanySettings.php](app/DataMapper/CompanySettings.php)
- [app/Http/Controllers/ActivityController.php](app/Http/Controllers/ActivityController.php)
- [app/Http/Controllers/Auth/LoginController.php](app/Http/Controllers/Auth/LoginController.php)
- [app/Http/Controllers/BaseController.php](app/Http/Controllers/BaseController.php)
- [app/Http/Controllers/ConnectedAccountController.php](app/Http/Controllers/ConnectedAccountController.php)
- [app/Http/Controllers/OpenAPI/CompanyGatewaySchema.php](app/Http/Controllers/OpenAPI/CompanyGatewaySchema.php)
- [app/Http/Controllers/OpenAPI/CompanySettingsSchema.php](app/Http/Controllers/OpenAPI/CompanySettingsSchema.php)
- [app/Http/Middleware/QueryLogging.php](app/Http/Middleware/QueryLogging.php)
- [app/Http/Requests/Company/StoreCompanyRequest.php](app/Http/Requests/Company/StoreCompanyRequest.php)
- [app/Http/Requests/Company/UpdateCompanyRequest.php](app/Http/Requests/Company/UpdateCompanyRequest.php)
- [app/Http/Requests/Token/UpdateTokenRequest.php](app/Http/Requests/Token/UpdateTokenRequest.php)
- [app/Http/ValidationRules/Company/ValidExpenseMailbox.php](app/Http/ValidationRules/Company/ValidExpenseMailbox.php)
- [app/Jobs/Ninja/AdjustEmailQuota.php](app/Jobs/Ninja/AdjustEmailQuota.php)
- [app/Jobs/Ninja/MailWebhookSync.php](app/Jobs/Ninja/MailWebhookSync.php)
- [app/Jobs/Util/UploadAvatar.php](app/Jobs/Util/UploadAvatar.php)
- [app/Listeners/Mail/MailSentListener.php](app/Listeners/Mail/MailSentListener.php)
- [app/Models/Activity.php](app/Models/Activity.php)
- [app/Models/Backup.php](app/Models/Backup.php)
- [app/Models/Client.php](app/Models/Client.php)
- [app/Models/Company.php](app/Models/Company.php)
- [app/Models/CompanyUser.php](app/Models/CompanyUser.php)
- [app/Models/GroupSetting.php](app/Models/GroupSetting.php)
- [app/Models/StaticModel.php](app/Models/StaticModel.php)
- [app/Models/User.php](app/Models/User.php)
- [app/Policies/BankTransactionPolicy.php](app/Policies/BankTransactionPolicy.php)
- [app/Providers/EventServiceProvider.php](app/Providers/EventServiceProvider.php)
- [app/Services/Quickbooks/Models/QbProduct.php](app/Services/Quickbooks/Models/QbProduct.php)
- [app/Transformers/AccountTransformer.php](app/Transformers/AccountTransformer.php)
- [app/Transformers/ActivityTransformer.php](app/Transformers/ActivityTransformer.php)
- [app/Transformers/CompanyTransformer.php](app/Transformers/CompanyTransformer.php)
- [app/Transformers/CompanyUserTransformer.php](app/Transformers/CompanyUserTransformer.php)
- [app/Transformers/UserTransformer.php](app/Transformers/UserTransformer.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/database.php](config/database.php)
- [config/filesystems.php](config/filesystems.php)
- [config/hashing.php](config/hashing.php)
- [config/ninja.php](config/ninja.php)
- [database/migrations/2014_10_13_000000_create_users_table.php](database/migrations/2014_10_13_000000_create_users_table.php)
- [database/migrations/2023_04_27_045639_add_kmher_language.php](database/migrations/2023_04_27_045639_add_kmher_language.php)
- [resources/views/index/index.blade.php](resources/views/index/index.blade.php)
- [routes/api.php](routes/api.php)
- [routes/web.php](routes/web.php)
- [tests/Feature/ClientModelTest.php](tests/Feature/ClientModelTest.php)
- [tests/Integration/CompanyLedgerTest.php](tests/Integration/CompanyLedgerTest.php)
- [tests/MockAccountData.php](tests/MockAccountData.php)
- [tests/Unit/CompareObjectTest.php](tests/Unit/CompareObjectTest.php)
- [tests/Unit/GroupTest.php](tests/Unit/GroupTest.php)
- [tests/Unit/PermissionsTest.php](tests/Unit/PermissionsTest.php)

</details>



Invoice Ninja is an open-source invoicing, expenses, and time-tracking application built with Laravel (PHP) and Flutter for the web interface. This repository contains the complete codebase that powers both self-hosted and cloud-hosted versions of the application. 

This document provides a comprehensive overview of the Invoice Ninja architecture, its core components, and how they interact with each other. For more specific information about individual subsystems, please refer to their respective wiki pages.

## System Purpose and Scope

Invoice Ninja is designed to help businesses and freelancers manage their invoicing workflows, track expenses, handle payments, and manage client relationships. The system supports a multi-tenant architecture where each account can have multiple companies, and each company can have multiple users with different permission levels.

```mermaid
flowchart TD
    subgraph "Invoice Ninja System"
        Account["Account"] --> Company1["Company 1"]
        Account --> Company2["Company 2"]
        Company1 --> User1["User (Owner)"]
        Company1 --> User2["User (Admin)"]
        Company1 --> User3["User (Standard)"]
        Company1 --> Clients["Clients"]
        Clients --> Invoices["Invoices"]
        Clients --> Quotes["Quotes"]
        Clients --> Credits["Credits"]
        Clients --> Payments["Payments"]
    end
```

Sources: [app/Models/User.php]()), [app/Models/Company.php]()), [app/Models/Account.php](), [app/DataMapper/CompanySettings.php]()

## Core Architecture

The application follows a multi-tier architecture with clear separation between the backend (Laravel) and frontend (Flutter Web). The system uses a RESTful API approach to enable communication between these components.

```mermaid
flowchart TD
    subgraph "Client Side"
        Flutter["Flutter Web Application"]
        FlutterEngine["Flutter Web Engine"]
        ClientPortal["Client Portal Interface"]
    end
    
    subgraph "Server Side"
        API["API Controllers"]
        Middleware["Middleware"]
        Models["Data Models"]
        Services["Services"]
        subgraph "Core Systems"
            PDFSystem["PDF Generation"]
            EmailSystem["Email System"]
            PaymentSystem["Payment Processing"]
            LocalizationSystem["Localization"]
        end
        DB[(Database)]
    end
    
    Flutter <--> API
    API <--> Middleware
    Middleware <--> Models
    Models <--> DB
    Models <--> Services
    Services <--> Core Systems
    ClientPortal <--> API
```

Sources: [config/ninja.php]()), [routes/api.php]()), [app/Http/Controllers/BaseController.php]()

## Authentication and User Management

Invoice Ninja uses a token-based authentication system, allowing for both traditional email/password login and OAuth providers (Google, Microsoft, Apple). The system maintains a complex relationship between Accounts, Companies, and Users, where a User can belong to multiple Companies under the same Account.

```mermaid
classDiagram
    class Account {
        +id
        +plan
        +default_company_id
        +companies()
    }
    class Company {
        +id
        +account_id
        +settings
        +users()
        +clients()
    }
    class User {
        +id
        +account_id
        +email
        +companies()
        +tokens()
    }
    class CompanyUser {
        +user_id
        +company_id
        +permissions
        +is_admin
        +is_owner
    }
    class CompanyToken {
        +user_id
        +company_id
        +token
        +name
    }
    
    Account "1" -- "many" Company
    User "many" -- "1" Account
    User "many" -- "many" Company
    CompanyUser "connects" -- User
    CompanyUser "connects" -- Company
    User "1" -- "many" CompanyToken
    Company "1" -- "many" CompanyToken
```

The authentication flow processes login requests through the `LoginController`, which validates credentials, handles 2FA if enabled, and generates access tokens for API requests.

Sources: [app/Http/Controllers/Auth/LoginController.php]()), [app/Models/User.php]()), [app/Models/CompanyUser.php](), [app/Http/Middleware/TokenAuth.php]()

## Data Model Overview

At the core of Invoice Ninja is a robust data model that manages business entities:

| Entity | Purpose | Key Relationships |
|--------|---------|-------------------|
| Account | Top-level entity representing a subscription | Has many Companies |
| Company | Business entity with its own clients, invoices, etc. | Belongs to Account, has many Users, Clients |
| User | Application user | Belongs to Account, belongs to many Companies |
| Client | Customer for a Company | Belongs to Company, has many Invoices, Quotes, Payments |
| Invoice | Bill sent to Clients | Belongs to Client, has many InvoiceItems |
| Quote | Proposal sent to Clients | Belongs to Client, can convert to Invoice |
| Payment | Record of Client payments | Belongs to Client, can link to multiple Invoices |
| Credit | Credit note for a Client | Belongs to Client, can apply to Invoices |

Sources: [app/Models/Client.php]()), [app/Models/Company.php]()), [app/Models/User.php](), [database/migrations/2014_10_13_000000_create_users_table.php]()

## Configuration System

Invoice Ninja uses a hierarchical configuration system:

1. **Global Configuration** - Defined in `config/ninja.php` and other Laravel config files
2. **Company Settings** - Stored in the database as JSON and managed through `CompanySettings`
3. **Client Settings** - Can override Company settings for specific clients
4. **Group Settings** - Allow configuration for groups of clients

The `CompanySettings` class defines over 200 configurable settings ranging from email templates to invoice numbering patterns.

```mermaid
flowchart TD
    subgraph "Configuration Hierarchy"
        GlobalConfig["Global Configuration<br>config/ninja.php"] --> CompanySettings["Company Settings<br>CompanySettings"]
        CompanySettings --> GroupSettings["Group Settings<br>GroupSettings"]
        GroupSettings --> ClientSettings["Client Settings<br>ClientSettings"]
    end
```

Sources: [config/ninja.php]()), [app/DataMapper/CompanySettings.php]()), [app/DataMapper/ClientSettings.php]()

## API Structure

Invoice Ninja exposes a comprehensive RESTful API that serves both the Flutter frontend and external integrations. The API follows Laravel's routing conventions with resource controllers for each entity.

```mermaid
flowchart TD
    subgraph "API Request Flow"
        Request["HTTP Request"] --> Middleware["Middleware<br>(Authentication, Rate Limiting)"]
        Middleware --> Controller["API Controller"]
        Controller --> Validation["Request Validation"]
        Validation --> BusinessLogic["Business Logic<br>(Services)"]
        BusinessLogic --> Response["JSON Response<br>(Transformers)"]
    end
```

Key API routes include:

- **Authentication**: Login, refresh tokens, password reset
- **Company Management**: CRUD operations for companies and settings
- **Client Management**: Client creation, update, and related operations
- **Document Management**: Invoices, quotes, credits, payments
- **Payment Processing**: Integration with payment gateways

Sources: [routes/api.php]()), [app/Http/Controllers/BaseController.php]()), [app/Transformers/CompanyTransformer.php]()

## Flutter Web Frontend

The frontend is built using Flutter for Web, which provides a responsive, cross-platform UI. The frontend communicates with the backend exclusively through API calls.

```mermaid
flowchart LR
    subgraph "Flutter Web Architecture"
        ServiceWorker["flutter_service_worker.js"] --> MainDart["main.dart.js"]
        MainDart <--> FlutterEngine["Flutter Web Engine"]
        FlutterEngine <--> CanvasKit["CanvasKit (WebAssembly)"]
        FlutterEngine <--> WebRendering["Web Rendering Pipeline"]
        FlutterEngine <--> BrowserIntegration["Browser Integration"]
    end
    
    BrowserIntegration <--> API["Laravel Backend API"]
```

Sources: [resources/views/index/index.blade.php]()), [routes/web.php]()

## Payment Processing System

Invoice Ninja supports multiple payment gateways through a driver-based architecture, allowing businesses to accept payments via various methods including credit cards, ACH, and other digital payment solutions.

```mermaid
flowchart TD
    subgraph "Payment System Architecture"
        PaymentController["PaymentController"] --> BaseDriver["BaseDriver"]
        BaseDriver --> GatewayDrivers["Payment Gateway Drivers"]
        GatewayDrivers --> Stripe["StripePaymentDriver"]
        GatewayDrivers --> Authorize["AuthorizePaymentDriver"]
        GatewayDrivers --> PayPal["PayPalExpressPaymentDriver"]
        GatewayDrivers --> OtherGateways["Other Payment Drivers"]
        
        BaseDriver --> PaymentService["PaymentService"]
        PaymentService --> InvoiceService["InvoiceService"]
        InvoiceService --> MarkPaid["Mark Invoice as Paid"]
    end
```

The payment system handles:
- Multiple payment gateways configuration
- Payment processing and verification
- Invoice status updates
- Payment application to invoices
- Partial payments and overpayments
- Credit balance management

Sources: [routes/api.php]()), [composer.json]()

## Document Generation

The system provides sophisticated document generation capabilities, primarily for invoices, quotes, and credits.

```mermaid
flowchart TD
    subgraph "Document Generation"
        DocumentController["Document Controllers<br>(Invoice, Quote, Credit)"] --> PdfService["PDF Generation Service"]
        PdfService --> Design["Design Templates"]
        PdfService --> TemplateParser["Template Parser"]
        PdfService --> PdfMaker["PDF Maker Implementation"]
        PdfMaker --> SnapPDF["SnapPDF (Chromium-based)"]
        PdfMaker --> PhantomJS["PhantomJS (Legacy)"]
        PdfMaker --> InvoiceNinjaPDF["Hosted PDF Service"]
    end
```

Documents can be customized through:
- Design templates
- Custom CSS and variables
- Translated text with localization
- Company and client-specific settings

Sources: [composer.json]()), [config/ninja.php]()

## Localization and Internationalization

Invoice Ninja supports multiple languages, currencies, and date formats through a comprehensive localization system.

```mermaid
flowchart TD
    subgraph "Localization System"
        Settings["Company/Client Settings"] --> Locale["Locale Selection"]
        Locale --> Language["Language Files"]
        Locale --> CurrencyFormat["Currency Formatting"]
        Locale --> DateFormat["Date Formatting"]
        Locale --> NumberFormat["Number Formatting"]
    end
```

Localization settings include:
- Language selection
- Date and number formats
- Currency display preferences
- Custom translations for email templates and PDF documents

Sources: [config/ninja.php:67-80]()), [app/Models/Client.php:458-465]()

## Multi-Tenancy Model

Invoice Ninja implements multi-tenancy at multiple levels:

```mermaid
flowchart TD
    subgraph "Multi-Tenancy Architecture"
        User["User"] --> Account["Account"]
        Account --> Company1["Company 1"]
        Account --> Company2["Company 2"]
        Account --> CompanyN["Company N"]
        
        Company1 --> C1Data["Company 1 Data<br>(Clients, Invoices, etc.)"]
        Company2 --> C2Data["Company 2 Data<br>(Clients, Invoices, etc.)"]
        CompanyN --> CNData["Company N Data<br>(Clients, Invoices, etc.)"]
    end
```

The multi-tenancy system allows:
- A single user to access multiple companies
- Different permission levels across companies
- Isolation of company data
- Shared resources at the account level

Sources: [app/Models/Account.php]()), [app/Models/Company.php]()), [app/Models/User.php]()

## Extension and Integration Points

Invoice Ninja provides several mechanisms for extending functionality and integrating with external systems:

- **Payment Gateways**: Extensible architecture for adding payment providers
- **OAuth Providers**: Support for various authentication providers
- **Webhooks**: For event-driven integrations
- **API**: Comprehensive RESTful API for third-party integrations
- **E-Invoice Standards**: Support for various electronic invoicing standards

Sources: [composer.json:33-117]()), [app/Providers/EventServiceProvider.php]()

## Deployment Options

Invoice Ninja can be deployed in several ways:

1. **Self-hosted**: Running on your own infrastructure
2. **Cloud-hosted**: Using Invoice Ninja's hosted service
3. **Docker**: Containerized deployment
4. **Laravel Forge/Vapor**: Managed PHP hosting options

The application detects its environment through configuration values like `NINJA_ENVIRONMENT` and adjusts functionality accordingly.

Sources: [config/ninja.php:45]()), [config/app.php]()

## Summary

Invoice Ninja provides a comprehensive solution for business invoicing, payments, expense tracking, and client management through a modern architecture that separates concerns between the Laravel backend and Flutter frontend. The system's multi-tenant design enables flexible deployment options while maintaining security and performance.

---

