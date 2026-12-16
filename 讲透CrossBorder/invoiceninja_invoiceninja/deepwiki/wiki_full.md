# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION.txt](VERSION.txt)
- [app/Http/Controllers/ClientPortal/PaymentController.php](app/Http/Controllers/ClientPortal/PaymentController.php)
- [app/Jobs/Ledger/UpdateLedger.php](app/Jobs/Ledger/UpdateLedger.php)
- [app/Jobs/Ninja/AdjustEmailQuota.php](app/Jobs/Ninja/AdjustEmailQuota.php)
- [app/Jobs/Ninja/MailWebhookSync.php](app/Jobs/Ninja/MailWebhookSync.php)
- [app/Jobs/Util/UploadAvatar.php](app/Jobs/Util/UploadAvatar.php)
- [app/Listeners/Mail/MailSentListener.php](app/Listeners/Mail/MailSentListener.php)
- [app/Models/Credit.php](app/Models/Credit.php)
- [app/Models/Expense.php](app/Models/Expense.php)
- [app/Models/Invoice.php](app/Models/Invoice.php)
- [app/Models/Payment.php](app/Models/Payment.php)
- [app/Models/Product.php](app/Models/Product.php)
- [app/Models/PurchaseOrder.php](app/Models/PurchaseOrder.php)
- [app/Models/Quote.php](app/Models/Quote.php)
- [app/Models/RecurringInvoice.php](app/Models/RecurringInvoice.php)
- [app/Models/RecurringQuote.php](app/Models/RecurringQuote.php)
- [app/Models/Task.php](app/Models/Task.php)
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php](app/PaymentDrivers/Authorize/AuthorizeCreditCard.php)
- [app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php](app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php)
- [app/PaymentDrivers/AuthorizePaymentDriver.php](app/PaymentDrivers/AuthorizePaymentDriver.php)
- [app/PaymentDrivers/BaseDriver.php](app/PaymentDrivers/BaseDriver.php)
- [app/Services/Credit/ApplyPayment.php](app/Services/Credit/ApplyPayment.php)
- [app/Services/Invoice/AddGatewayFee.php](app/Services/Invoice/AddGatewayFee.php)
- [app/Services/Invoice/ApplyPayment.php](app/Services/Invoice/ApplyPayment.php)
- [app/Services/Invoice/ApplyPaymentAmount.php](app/Services/Invoice/ApplyPaymentAmount.php)
- [app/Services/Invoice/AutoBillInvoice.php](app/Services/Invoice/AutoBillInvoice.php)
- [app/Services/Invoice/InvoiceService.php](app/Services/Invoice/InvoiceService.php)
- [app/Services/Invoice/MarkPaid.php](app/Services/Invoice/MarkPaid.php)
- [app/Services/Invoice/MarkSent.php](app/Services/Invoice/MarkSent.php)
- [app/Services/Payment/UpdateInvoicePayment.php](app/Services/Payment/UpdateInvoicePayment.php)
- [app/Transformers/CreditTransformer.php](app/Transformers/CreditTransformer.php)
- [app/Transformers/ExpenseTransformer.php](app/Transformers/ExpenseTransformer.php)
- [app/Transformers/InvoiceTransformer.php](app/Transformers/InvoiceTransformer.php)
- [app/Transformers/PaymentTransformer.php](app/Transformers/PaymentTransformer.php)
- [app/Transformers/ProductTransformer.php](app/Transformers/ProductTransformer.php)
- [app/Transformers/PurchaseOrderTransformer.php](app/Transformers/PurchaseOrderTransformer.php)
- [app/Transformers/QuoteTransformer.php](app/Transformers/QuoteTransformer.php)
- [app/Transformers/RecurringInvoiceTransformer.php](app/Transformers/RecurringInvoiceTransformer.php)
- [app/Transformers/RecurringQuoteTransformer.php](app/Transformers/RecurringQuoteTransformer.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/database.php](config/database.php)
- [config/filesystems.php](config/filesystems.php)
- [config/hashing.php](config/hashing.php)
- [config/ninja.php](config/ninja.php)
- [database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php](database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php)
- [public/assets/AssetManifest.json](public/assets/AssetManifest.json)
- [public/assets/FontManifest.json](public/assets/FontManifest.json)
- [public/assets/LICENSE](public/assets/LICENSE)
- [public/assets/NOTICES](public/assets/NOTICES)
- [public/assets/assets/google_fonts/Roboto-Regular.ttf](public/assets/assets/google_fonts/Roboto-Regular.ttf)
- [public/assets/assets/images/google-icon.png](public/assets/assets/images/google-icon.png)
- [public/assets/assets/images/google_logo.png](public/assets/assets/images/google_logo.png)
- [public/assets/assets/images/logo.png](public/assets/assets/images/logo.png)
- [public/assets/assets/images/logo_dark.png](public/assets/assets/images/logo_dark.png)
- [public/assets/assets/images/logo_light.png](public/assets/assets/images/logo_light.png)
- [public/assets/fonts/MaterialIcons-Regular.otf](public/assets/fonts/MaterialIcons-Regular.otf)
- [public/assets/fonts/MaterialIcons-Regular.ttf](public/assets/fonts/MaterialIcons-Regular.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-brands-400.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-brands-400.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-regular-400.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-regular-400.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-solid-900.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-solid-900.ttf)
- [public/assets/packages/material_design_icons_flutter/lib/fonts/materialdesignicons-webfont.ttf](public/assets/packages/material_design_icons_flutter/lib/fonts/materialdesignicons-webfont.ttf)
- [public/assets/shaders/ink_sparkle.frag](public/assets/shaders/ink_sparkle.frag)
- [public/canvaskit/canvaskit.js](public/canvaskit/canvaskit.js)
- [public/canvaskit/canvaskit.wasm](public/canvaskit/canvaskit.wasm)
- [public/canvaskit/chromium/canvaskit.js](public/canvaskit/chromium/canvaskit.js)
- [public/canvaskit/chromium/canvaskit.wasm](public/canvaskit/chromium/canvaskit.wasm)
- [public/canvaskit/profiling/canvaskit.js](public/canvaskit/profiling/canvaskit.js)
- [public/canvaskit/profiling/canvaskit.wasm](public/canvaskit/profiling/canvaskit.wasm)
- [public/canvaskit/skwasm.js](public/canvaskit/skwasm.js)
- [public/canvaskit/skwasm.wasm](public/canvaskit/skwasm.wasm)
- [public/flutter.js](public/flutter.js)
- [public/flutter_service_worker.js](public/flutter_service_worker.js)
- [public/main.dart.js](public/main.dart.js)
- [public/main.dart.js.map](public/main.dart.js.map)
- [public/manifest.json](public/manifest.json)
- [public/version.json](public/version.json)
- [resources/js/clients/payment_methods/authorize-authorize-card.js](resources/js/clients/payment_methods/authorize-authorize-card.js)
- [resources/js/clients/payments/authorize-credit-card-payment.js](resources/js/clients/payments/authorize-credit-card-payment.js)
- [routes/api.php](routes/api.php)
- [routes/web.php](routes/web.php)

</details>



This document provides an overview of the Invoice Ninja system architecture, explaining the core components, their relationships, and how they interact to provide invoicing, payment processing, and client management functionality. This architecture document focuses on the backend systems, data flow, and key service interactions that power the application.

For information about specific frontend implementations, see [Frontend Architecture](#2).

## High-Level Architecture Overview

Invoice Ninja follows a modern web application architecture with a clear separation between the frontend and backend components. The system uses Laravel as its backend framework with a Flutter web application for the frontend user interface.

```mermaid
flowchart TB
    subgraph "Client Side"
        Flutter["Flutter Web Application"]
        ClientPortal["Client Portal UI"]
    end
    
    subgraph "Server Side Core"
        Laravel["Laravel Framework"]
        Config["Configuration System"]
        Router["API Routes"]
        Controllers["API Controllers"]
    end
    
    subgraph "Business Logic Layer"
        InvoiceService["Invoice Services"]
        PaymentService["Payment Services"]
        ClientService["Client Services"]
        PDFService["PDF Generation"]
        EmailService["Email System"]
    end
    
    subgraph "Data Layer"
        Models["Data Models"]
        DB["Database"]
    end
    
    subgraph "External Integrations"
        PaymentGateways["Payment Gateways"]
        EmailProviders["Email Providers"]
        CloudStorage["Storage Services"]
    end
    
    Flutter <--> Router
    ClientPortal <--> Router
    Router <--> Controllers
    Controllers <--> Business Logic Layer
    Business Logic Layer <--> Models
    Models <--> DB
    PaymentService <--> PaymentGateways
    EmailService <--> EmailProviders
    PDFService <--> CloudStorage
```

Sources: [config/ninja.php:1-267](), [app/PaymentDrivers/BaseDriver.php:1-100](), [routes/api.php:1-150](), [composer.json:1-229]()

## Technology Stack

The Invoice Ninja application is built using the following core technologies:

| Component | Technology |
|-----------|------------|
| Backend Framework | Laravel 11.x |
| Frontend UI | Flutter Web |
| Database | MySQL/PostgreSQL |
| API | RESTful API |
| Payment Processing | Multiple gateways including Stripe, Authorize.net, PayPal |
| PDF Generation | Custom PDF generation system |
| Email | Multiple provider integrations (SendGrid, Mailgun, etc.) |
| Caching | Redis |
| Full-text Search | Laravel Scout with Elastic Driver |

Sources: [composer.json:31-118](), [config/app.php:1-10](), [config/ninja.php:5-26]()

## Core Data Models

The system is built around several key data models that represent the business entities:

```mermaid
classDiagram
    Client "1" -- "*" Invoice: has
    Client "1" -- "*" Quote: has
    Client "1" -- "*" Credit: has
    Client "1" -- "*" RecurringInvoice: has
    Client "1" -- "*" ClientGatewayToken: has
    
    Invoice "*" -- "*" Payment: through Paymentable
    Invoice -- InvoiceInvitation: has
    
    Quote -- QuoteInvitation: has
    Quote -- Invoice: converts to
    
    RecurringInvoice -- Invoice: generates
    
    Payment -- ClientGatewayToken: uses
    Payment -- PaymentHash: references
    
    CompanyGateway -- ClientGatewayToken: creates
    
    class Client {
        +String name
        +Float balance
        +Array settings
        +contacts()
        +invoices()
    }
    
    class Invoice {
        +Int status_id
        +Float amount
        +Float balance
        +Array line_items
        +Date date
        +Date due_date
        +markPaid()
        +markSent()
    }
    
    class Payment {
        +Float amount
        +Int client_id
        +Int company_id
        +Int status_id
        +String transaction_reference
        +applyPayment()
    }
    
    class Quote {
        +Int status_id
        +Float amount
        +Array line_items
        +convertToInvoice()
    }
    
    class RecurringInvoice {
        +Int frequency_id
        +Date next_send_date
        +Int remaining_cycles
    }
    
    class ClientGatewayToken {
        +String token
        +Int company_gateway_id
        +Int gateway_type_id
    }
```

Sources: [app/Models/Invoice.php:140-242](), [app/Models/Payment.php:1-30](), [app/Models/Quote.php:1-65](), [app/Models/RecurringInvoice.php:1-90](), [app/Models/Credit.php:1-15]()

## Payment Processing Architecture

The payment system is one of the most complex components of Invoice Ninja, supporting multiple payment gateways through a unified driver-based architecture:

```mermaid
flowchart TB
    subgraph "Payment Controllers"
        PaymentController["PaymentController"]
        ClientPortalPayment["ClientPortal\nPaymentController"]
        PaymentWebhookController["PaymentWebhookController"]
    end
    
    subgraph "Core Payment System"
        BaseDriver["BaseDriver"]
        PaymentHash["PaymentHash"]
        ClientGatewayToken["ClientGatewayToken"]
    end
    
    subgraph "Payment Drivers"
        AuthorizeDriver["AuthorizePaymentDriver"]
        StripeDriver["StripePaymentDriver"]
        PayPalDriver["PayPalExpressPaymentDriver"]
        OtherDrivers["Other Payment Drivers"]
    end
    
    subgraph "Payment Methods"
        CreditCard["Credit Card Processing"]
        BankTransfer["Bank Transfer"]
        ACH["ACH Processing"]
    end
    
    subgraph "Invoice Services"
        InvoiceService["InvoiceService"]
        AutoBillInvoice["AutoBillInvoice"]
        MarkPaid["MarkPaid"]
        AddGatewayFee["AddGatewayFee"]
    end
    
    PaymentController --> BaseDriver
    ClientPortalPayment --> BaseDriver
    
    BaseDriver --> AuthorizeDriver
    BaseDriver --> StripeDriver
    BaseDriver --> PayPalDriver
    BaseDriver --> OtherDrivers
    
    AuthorizeDriver --> CreditCard
    StripeDriver --> CreditCard
    StripeDriver --> BankTransfer
    PayPalDriver --> CreditCard
    
    BaseDriver --> PaymentHash
    BaseDriver --> ClientGatewayToken
    
    PaymentHash --> InvoiceService
    
    InvoiceService --> AutoBillInvoice
    InvoiceService --> MarkPaid
    InvoiceService --> AddGatewayFee
```

Sources: [app/PaymentDrivers/BaseDriver.php:1-597](), [app/PaymentDrivers/AuthorizePaymentDriver.php:1-40](), [app/Http/Controllers/ClientPortal/PaymentController.php:1-100](), [app/Services/Invoice/AutoBillInvoice.php:1-165]()

## Invoice Lifecycle

The invoice lifecycle is managed through a series of services and state transitions:

```mermaid
stateDiagram-v2
    [*] --> DRAFT: Create Invoice
    DRAFT --> SENT: markSent()
    SENT --> PARTIAL: Partial Payment
    SENT --> PAID: Full Payment/markPaid()
    SENT --> OVERDUE: Due Date Passed
    PARTIAL --> PAID: Remaining Payment
    PARTIAL --> OVERDUE: Due Date Passed
    OVERDUE --> PARTIAL: Partial Payment
    OVERDUE --> PAID: Full Payment
    PAID --> [*]
    
    state DRAFT {
        [*] --> Created
        Created --> Ready: Add Line Items
        Ready --> [*]: Save Draft
    }
    
    state SENT {
        [*] --> EmailSent
        EmailSent --> Viewed: Client Views
        Viewed --> [*]
    }
    
    state "Payment Processing" as PP {
        [*] --> InitiatePayment
        InitiatePayment --> ProcessPayment
        ProcessPayment --> UpdateInvoice
        UpdateInvoice --> [*]
    }
```

Sources: [app/Models/Invoice.php:230-242](), [app/Services/Invoice/InvoiceService.php:34-165](), [app/Services/Invoice/MarkPaid.php:1-65](), [app/Services/Invoice/MarkSent.php:1-25]()

## Service Layer Architecture

Invoice Ninja implements a service-oriented architecture pattern within its backend to handle complex business logic:

```mermaid
flowchart TB
    subgraph "Controllers Layer"
        InvoiceController["InvoiceController"]
        PaymentController["PaymentController"]
        ClientController["ClientController"]
        QuoteController["QuoteController"]
    end
    
    subgraph "Service Layer"
        InvoiceService["InvoiceService"]
        PaymentService["PaymentService"]
        ClientService["ClientService"]
        QuoteService["QuoteService"]
        PDFService["PDF Generation Service"]
        EmailService["Email Service"]
    end
    
    subgraph "Service Components"
        MarkPaid["MarkPaid"]
        AddGatewayFee["AddGatewayFee"]
        AutoBillInvoice["AutoBillInvoice"]
        ApplyPayment["ApplyPayment"]
        CreateInvitations["CreateInvitations"]
        MarkSent["MarkSent"]
    end
    
    subgraph "Model Layer"
        Invoice["Invoice Model"]
        Payment["Payment Model"]
        Client["Client Model"]
        Quote["Quote Model"]
    end
    
    InvoiceController --> InvoiceService
    PaymentController --> PaymentService
    ClientController --> ClientService
    QuoteController --> QuoteService
    
    InvoiceService --> MarkPaid
    InvoiceService --> AddGatewayFee
    InvoiceService --> AutoBillInvoice
    InvoiceService --> ApplyPayment
    InvoiceService --> CreateInvitations
    InvoiceService --> MarkSent
    InvoiceService --> PDFService
    InvoiceService --> EmailService
    
    MarkPaid --> Invoice
    AddGatewayFee --> Invoice
    AutoBillInvoice --> Invoice
    ApplyPayment --> Invoice
    ApplyPayment --> Payment
    CreateInvitations --> Invoice
    MarkSent --> Invoice
    
    PaymentService --> Payment
    ClientService --> Client
    QuoteService --> Quote
```

Sources: [app/Services/Invoice/InvoiceService.php:1-200](), [app/Services/Invoice/MarkPaid.php:1-65](), [app/Services/Invoice/AutoBillInvoice.php:1-165](), [app/Services/Invoice/AddGatewayFee.php:1-30]()

## API Architecture

The Invoice Ninja API is organized around RESTful principles, with versioned endpoints that handle various business functions:

```mermaid
flowchart TB
    subgraph "API Router"
        ApiRoutes["API Routes"]
    end
    
    subgraph "API Controllers"
        InvoiceAPI["InvoiceController"]
        ClientAPI["ClientController"]
        PaymentAPI["PaymentController"]
        QuoteAPI["QuoteController"]
        DocumentAPI["DocumentController"]
        ReportAPI["Report Controllers"]
    end
    
    subgraph "Middleware"
        Auth["Authentication"]
        Throttle["Rate Limiting"]
        Validation["Request Validation"]
    end
    
    subgraph "Transformers"
        InvoiceTransformer["InvoiceTransformer"]
        ClientTransformer["ClientTransformer"]
        PaymentTransformer["PaymentTransformer"]
    end
    
    Client["API Client"] --> ApiRoutes
    ApiRoutes --> Middleware
    Middleware --> API Controllers
    InvoiceAPI --> InvoiceTransformer
    ClientAPI --> ClientTransformer
    PaymentAPI --> PaymentTransformer
    
    API Controllers --> Services
    
    subgraph "Services"
        BusinessLogic["Business Logic"]
    end
```

Sources: [routes/api.php:1-129](), [app/Transformers/InvoiceTransformer.php:1-35](), [app/Http/Controllers/InvoiceController.php]()

## Event-Driven Architecture

The system uses events and listeners for decoupled communication between components:

```mermaid
flowchart LR
    subgraph "Invoice Events"
        InvoiceCreated["InvoiceWasCreated"]
        InvoiceSent["InvoiceWasSent"]
        InvoicePaid["InvoiceWasPaid"]
        InvoiceEmailed["InvoiceWasEmailed"]
    end
    
    subgraph "Payment Events"
        PaymentCreated["PaymentWasCreated"]
        PaymentRefunded["PaymentWasRefunded"]
        PaymentFailed["PaymentFailed"]
    end
    
    subgraph "Listeners"
        UpdateLedger["Update Company Ledger"]
        CreateActivity["Create Activity Record"]
        SendNotification["Send Notifications"]
        ApplyCredits["Apply Credits"]
        UpdateClientBalance["Update Client Balance"]
    end
    
    InvoicePaid --> UpdateLedger
    InvoicePaid --> CreateActivity
    InvoicePaid --> SendNotification
    
    PaymentCreated --> ApplyCredits
    PaymentCreated --> UpdateClientBalance
    PaymentCreated --> UpdateLedger
```

Sources: [app/Services/Invoice/InvoiceService.php:175-195](), [app/Services/Invoice/MarkPaid.php:35-50](), [app/PaymentDrivers/BaseDriver.php:275-295]()

## Configuration System

Invoice Ninja uses a comprehensive configuration system that controls various aspects of the application:

```mermaid
flowchart TB
    subgraph "Configuration Files"
        NinjaConfig["ninja.php"]
        LaravelConfig["Laravel Configs"]
    end
    
    subgraph "Settings Hierarchy"
        CompanySettings["Company Settings"]
        GroupSettings["Group Settings"]
        ClientSettings["Client Settings"]
        UserSettings["User Settings"]
    end
    
    subgraph "Feature Configuration"
        PaymentGateways["Payment Gateway Settings"]
        EmailSettings["Email Configuration"]
        PDFSettings["PDF Generation Settings"]
        TaxSettings["Tax Configuration"]
    end
    
    NinjaConfig --> CompanySettings
    CompanySettings --> GroupSettings
    GroupSettings --> ClientSettings
    
    CompanySettings --> PaymentGateways
    CompanySettings --> EmailSettings
    CompanySettings --> PDFSettings
    CompanySettings --> TaxSettings
```

Sources: [config/ninja.php:1-267]()

## Data Flow: Invoice Creation to Payment

This diagram illustrates the complete flow from invoice creation to payment processing:

```mermaid
sequenceDiagram
    participant User
    participant InvoiceController
    participant InvoiceService
    participant Client
    participant InvoiceModel
    participant PaymentController
    participant PaymentDriver
    participant Gateway
    participant InvoiceEvents
    
    User->>InvoiceController: Create Invoice
    InvoiceController->>InvoiceService: createInvoice()
    InvoiceService->>InvoiceModel: save()
    InvoiceModel-->>InvoiceController: Invoice Created
    InvoiceController-->>User: Return Invoice
    
    User->>InvoiceController: Send Invoice
    InvoiceController->>InvoiceService: markSent()
    InvoiceService->>InvoiceModel: Update Status
    InvoiceService->>Client: Send Email
    
    User->>PaymentController: Process Payment
    PaymentController->>PaymentDriver: processPayment()
    PaymentDriver->>Gateway: Charge Card/ACH
    Gateway-->>PaymentDriver: Payment Response
    
    alt Payment Successful
        PaymentDriver->>InvoiceService: applyPayment()
        InvoiceService->>InvoiceModel: Update Balance
        InvoiceService->>InvoiceEvents: InvoiceWasPaid
    else Payment Failed
        PaymentDriver->>InvoiceEvents: PaymentFailed
    end
    
    InvoiceEvents-->>User: Payment Notification
```

Sources: [app/PaymentDrivers/BaseDriver.php:250-350](), [app/Services/Invoice/InvoiceService.php:40-100](), [app/Http/Controllers/ClientPortal/PaymentController.php:100-130]()

## Recurring Invoice and Auto-Billing

One of the key features of Invoice Ninja is the ability to create recurring invoices and automatically process payments:

```mermaid
flowchart TB
    subgraph "Recurring Invoice Process"
        RecurringInvoice["RecurringInvoice"]
        Scheduler["Scheduler"]
        CreateInvoice["Create Invoice"]
        InvoiceService["InvoiceService"]
        AutoBill["AutoBillInvoice"]
        ClientGatewayToken["ClientGatewayToken"]
        PaymentGateway["Payment Gateway"]
    end
    
    RecurringInvoice --> Scheduler
    Scheduler --> CreateInvoice
    CreateInvoice --> InvoiceService
    InvoiceService --> AutoBill
    AutoBill --> ClientGatewayToken
    ClientGatewayToken --> PaymentGateway
    
    PaymentGateway -- "Success" --> MarkPaid["Mark Invoice Paid"]
    PaymentGateway -- "Failure" --> FailureNotification["Send Failure Notification"]
```

Sources: [app/Models/RecurringInvoice.php:1-95](), [app/Services/Invoice/AutoBillInvoice.php:1-165]()

## System Integration Points

Invoice Ninja integrates with numerous external systems to provide comprehensive functionality:

| Integration Type | Purpose | Implementation |
|------------------|---------|----------------|
| Payment Gateways | Process payments | Driver-based architecture with BaseDriver |
| Email Providers | Send notifications and invoices | Configurable email services |
| PDF Generation | Create invoice PDFs | Custom PDF generation system |
| Cloud Storage | Store documents | Integration with S3, local storage |
| OAuth Providers | User authentication | Social authentication integration |
| Tax Calculation | Calculate taxes on invoices | Built-in tax calculation system |
| E-Invoice | Generate electronic invoices | E-Invoice system for regulatory compliance |

Sources: [composer.json:41-117](), [config/ninja.php:50-65](), [app/PaymentDrivers/BaseDriver.php:1-50]()

## Conclusion

The Invoice Ninja architecture follows a modern web application design with a clear separation of concerns. The system is built using Laravel on the backend with a Flutter web frontend, connecting through a comprehensive REST API. 

The application's core functionality is implemented through specialized services that handle various aspects of business logic, from invoice management to payment processing. This service-oriented architecture allows for better maintainability and extensibility of the codebase.

The payment system is particularly sophisticated, with a driver-based architecture that supports multiple payment gateways through a consistent interface. This design allows for easy addition of new payment providers while maintaining a consistent user experience.

Event-driven communication between components helps maintain loose coupling and enables complex workflows to be implemented in a maintainable way.

---

# Page: Technologies Used

# Technologies Used

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION.txt](VERSION.txt)
- [app/Jobs/Ninja/AdjustEmailQuota.php](app/Jobs/Ninja/AdjustEmailQuota.php)
- [app/Jobs/Ninja/MailWebhookSync.php](app/Jobs/Ninja/MailWebhookSync.php)
- [app/Jobs/Util/UploadAvatar.php](app/Jobs/Util/UploadAvatar.php)
- [app/Listeners/Mail/MailSentListener.php](app/Listeners/Mail/MailSentListener.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/database.php](config/database.php)
- [config/filesystems.php](config/filesystems.php)
- [config/hashing.php](config/hashing.php)
- [config/ninja.php](config/ninja.php)
- [public/assets/AssetManifest.json](public/assets/AssetManifest.json)
- [public/assets/FontManifest.json](public/assets/FontManifest.json)
- [public/assets/LICENSE](public/assets/LICENSE)
- [public/assets/NOTICES](public/assets/NOTICES)
- [public/assets/assets/google_fonts/Roboto-Regular.ttf](public/assets/assets/google_fonts/Roboto-Regular.ttf)
- [public/assets/assets/images/google-icon.png](public/assets/assets/images/google-icon.png)
- [public/assets/assets/images/google_logo.png](public/assets/assets/images/google_logo.png)
- [public/assets/assets/images/logo.png](public/assets/assets/images/logo.png)
- [public/assets/assets/images/logo_dark.png](public/assets/assets/images/logo_dark.png)
- [public/assets/assets/images/logo_light.png](public/assets/assets/images/logo_light.png)
- [public/assets/fonts/MaterialIcons-Regular.otf](public/assets/fonts/MaterialIcons-Regular.otf)
- [public/assets/fonts/MaterialIcons-Regular.ttf](public/assets/fonts/MaterialIcons-Regular.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-brands-400.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-brands-400.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-regular-400.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-regular-400.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-solid-900.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-solid-900.ttf)
- [public/assets/packages/material_design_icons_flutter/lib/fonts/materialdesignicons-webfont.ttf](public/assets/packages/material_design_icons_flutter/lib/fonts/materialdesignicons-webfont.ttf)
- [public/assets/shaders/ink_sparkle.frag](public/assets/shaders/ink_sparkle.frag)
- [public/canvaskit/canvaskit.js](public/canvaskit/canvaskit.js)
- [public/canvaskit/canvaskit.wasm](public/canvaskit/canvaskit.wasm)
- [public/canvaskit/chromium/canvaskit.js](public/canvaskit/chromium/canvaskit.js)
- [public/canvaskit/chromium/canvaskit.wasm](public/canvaskit/chromium/canvaskit.wasm)
- [public/canvaskit/profiling/canvaskit.js](public/canvaskit/profiling/canvaskit.js)
- [public/canvaskit/profiling/canvaskit.wasm](public/canvaskit/profiling/canvaskit.wasm)
- [public/canvaskit/skwasm.js](public/canvaskit/skwasm.js)
- [public/canvaskit/skwasm.wasm](public/canvaskit/skwasm.wasm)
- [public/flutter.js](public/flutter.js)
- [public/flutter_service_worker.js](public/flutter_service_worker.js)
- [public/main.dart.js](public/main.dart.js)
- [public/main.dart.js.map](public/main.dart.js.map)
- [public/main.foss.dart.js](public/main.foss.dart.js)
- [public/main.foss.dart.js.map](public/main.foss.dart.js.map)
- [public/main.html.dart.js](public/main.html.dart.js)
- [public/main.last.dart.js](public/main.last.dart.js)
- [public/main.next.dart.js](public/main.next.dart.js)
- [public/main.profile.dart.js](public/main.profile.dart.js)
- [public/main.wasm.dart.js](public/main.wasm.dart.js)
- [public/manifest.json](public/manifest.json)
- [public/version.json](public/version.json)
- [routes/api.php](routes/api.php)
- [routes/web.php](routes/web.php)

</details>



This document outlines the core technologies, frameworks, and libraries that power the Invoice Ninja application. It provides developers with an understanding of the system's technical architecture and implementation details. For information about setting up a development environment, see [Development Setup](#3.1) or for deployment information, see [Deployment](#3.2).

## 1. Technology Stack Overview

Invoice Ninja is built using a modern web application architecture that combines a Laravel PHP backend with a Flutter web frontend. The system uses a RESTful API design pattern that allows for clear separation between the frontend and backend.

```mermaid
flowchart TD
    subgraph "Client Side"
        Flutter["Flutter Web Application"]
        ServiceWorker["Flutter Service Worker<br>(flutter_service_worker.js)"]
        Rendering["Web Rendering Pipeline"]
    end
    
    subgraph "Server Side"
        Laravel["Laravel PHP Framework<br>(v11.x)"]
        API["RESTful API<br>(routes/api.php)"]
        Controllers["API Controllers"]
        Models["Database Models"]
        Services["Business Services"]
    end
    
    subgraph "Storage"
        MySQL["MySQL/MariaDB"]
        S3["AWS S3/Other Storage"]
    end
    
    subgraph "External Services"
        Payment["Payment Gateways<br>(25+ Integrations)"]
        Email["Email Services"]
        PDF["PDF Generation"]
    end
    
    Flutter <--> ServiceWorker
    Flutter <--> Rendering
    Flutter <--> API
    
    API <--> Controllers
    Controllers <--> Models
    Controllers <--> Services
    
    Models <--> MySQL
    Services <--> S3
    
    Services <--> Payment
    Services <--> Email
    Services <--> PDF
```

Sources: [composer.json:19-117](), [config/ninja.php:4-267](), [public/flutter_service_worker.js:1-478]()

## 2. Backend Technologies

### 2.1 PHP & Laravel Framework

Invoice Ninja is built on Laravel 11, a modern PHP framework that provides an elegant MVC architecture.

Key Laravel components utilized:
- Eloquent ORM for database interactions
- Laravel Middleware for request/response filtering
- Laravel's routing system for API endpoints
- Laravel's validation system
- Laravel Queue for background processing
- Laravel Events & Listeners for system events

```mermaid
flowchart TD
    Request["HTTP Request"] --> Middleware["Laravel Middleware"]
    Middleware --> Router["API Router<br>(routes/api.php)"]
    Router --> Controller["Controller<br>(e.g. InvoiceController)"]
    Controller --> Model["Model<br>(e.g. Invoice Model)"]
    Controller --> Service["Service<br>(e.g. InvoiceService)"]
    Model <--> Database["MySQL Database"]
    Service --> Response["HTTP Response"]
    
    Service --> Event["Events<br>(e.g. InvoiceWasPaid)"]
    Event --> Listener["Listeners<br>(e.g. MailSentListener)"]
    Listener --> ExternalService["External Services"]
```

Sources: [composer.json:71-76](), [routes/api.php:1-120](), [app/Listeners/Mail/MailSentListener.php:1-25]()

### 2.2 Database

The system primarily uses MySQL/MariaDB for data storage, with support for other database systems through Laravel's database abstraction layer.

Key database configuration:
- Default connection configured in `config/database.php`
- Multi-database support using the custom MultiDB library
- Migration system for database schema management
- Database indexing and optimization for performance

Sources: [config/database.php:1-28](), [config/ninja.php:63-66]()

### 2.3 API Architecture

The application is built around a RESTful API architecture defined in `routes/api.php`. This enables:

- Clean separation between frontend and backend
- Multiple clients (web, mobile, third-party) to interact with the system
- Stateless authentication using JWT tokens and OAuth
- Versioned API endpoints

The API routes cover all major business functions including:
- Invoices, quotes, and credit management
- Client and vendor management
- Payment processing
- User authentication and authorization
- Document generation
- Reporting

Sources: [routes/api.php:1-119](), [routes/web.php:1-32]()

## 3. Frontend Technologies

### 3.1 Flutter Web

The frontend is built using Flutter for web, Google's UI toolkit for building natively compiled applications from a single codebase.

Key Flutter components:
- Dart language for frontend logic
- Flutter widgets for UI components
- Service worker for offline capabilities and caching
- Web rendering pipeline for performance optimization

Multiple compiled JavaScript bundles are available for different environments:
- `main.dart.js` - Primary bundle
- `main.foss.dart.js` - Open-source version
- `main.html.dart.js` - HTML renderer version
- `main.wasm.dart.js` - WebAssembly version
- `main.next.dart.js` - Next-gen features version

```mermaid
flowchart TD
    subgraph "Flutter Web Architecture"
        Entry["Entry Point<br>(main.dart.js)"]
        ServiceWorker["Service Worker<br>(flutter_service_worker.js)"]
        CanvasKit["CanvasKit/Skia Rendering"]
        StateManagement["State Management"]
        UIWidgets["UI Widget Tree"]
    end
    
    subgraph "API Communication"
        HttpClient["HTTP Client"]
        APIService["API Service Layer"]
        Models["Data Models"]
        Serialization["JSON Serialization"]
    end
    
    Entry --> ServiceWorker
    Entry --> CanvasKit
    Entry --> StateManagement
    StateManagement --> UIWidgets
    
    StateManagement <--> APIService
    APIService <--> HttpClient
    APIService <--> Models
    Models <--> Serialization
    HttpClient <--> Backend["Laravel Backend API"]
```

Sources: [public/flutter_service_worker.js:1-478](), [public/main.dart.js:1-200](), [public/version.json:1]()

### 3.2 Asset Management

Flutter web assets are managed through the standard Flutter asset system, with key assets including:
- Font files (MaterialIcons, Google fonts)
- Image assets (logos, payment icons)
- Configuration files

The asset manifest is defined in `AssetManifest.json` and loaded by the Flutter engine at runtime.

Sources: [public/assets/AssetManifest.json:1](), [public/flutter_service_worker.js:6-291]()

## 4. Payment Processing

### 4.1 Payment Gateway Integrations

Invoice Ninja integrates with over 25 payment gateways, including:

| Gateway | SDK/Library | Features |
|---------|-------------|----------|
| Stripe | stripe/stripe-php | Credit cards, ACH, internationalization |
| PayPal | paypal/rest-api-sdk | Express checkout, standard payments |
| Authorize.net | authorizenet/authorizenet | Direct charges, recurring billing |
| Braintree | braintree/braintree_php | Credit cards, PayPal integration |
| GoCardless | gocardless/gocardless-pro | Direct debit payments |
| Mollie | mollie/mollie-api-php | European payment methods |
| Square | square/square | In-person and online payments |
| Checkout.com | checkout/checkout-sdk-php | International payments |
| Razorpay | razorpay/razorpay | Indian payment methods |

```mermaid
flowchart TD
    subgraph "Payment Processing Flow"
        Invoice["Invoice Entity"] --> PaymentRequest["Payment Request"]
        PaymentRequest --> GatewaySelection["Gateway Selection<br>(CompanyGateway)"]
        GatewaySelection --> GatewayDriver["Payment Driver<br>(BaseDriver)"]
        GatewayDriver --> ExternalGateway["External Gateway API"]
        ExternalGateway --> GatewayResponse["Gateway Response"]
        GatewayResponse --> PaymentProcessing["Payment Processing"]
        PaymentProcessing --> PaymentRecord["Payment Record"]
        PaymentRecord --> InvoiceUpdate["Invoice Update"]
    end
    
    subgraph "Payment Drivers"
        BaseDriver["BaseDriver"]
        StripeDriver["StripePaymentDriver"]
        PayPalDriver["PayPalPaymentDriver"]
        AuthorizeDriver["AuthorizePaymentDriver"]
        MollieDriver["MolliePaymentDriver"]
        SquareDriver["SquarePaymentDriver"]
        OtherDrivers["Other Payment Drivers"]
    end
    
    BaseDriver --- StripeDriver
    BaseDriver --- PayPalDriver
    BaseDriver --- AuthorizeDriver
    BaseDriver --- MollieDriver
    BaseDriver --- SquareDriver
    BaseDriver --- OtherDrivers
    
    GatewayDriver --> BaseDriver
```

Sources: [composer.json:42-106](), [config/ninja.php:85-92](), [routes/api.php:67-81]()

### 4.2 Payment Webhook Processing

The system handles asynchronous payment notifications through webhook endpoints that process gateway callbacks:

- Webhook controllers for each payment gateway
- Event-driven architecture for payment status updates
- Security verification for incoming webhook requests
- Idempotent processing to prevent duplicate transactions

Sources: [routes/api.php:80](), [routes/web.php:12-16]()

## 5. Document Generation

### 5.1 PDF Generation

Invoice Ninja uses multiple PDF generation libraries for creating invoices, quotes, and other documents:

- Beganovich/SnappDF: Headless Chrome-based PDF generation
- FPDF/FPDI: PHP-based PDF generation
- Various libraries for specialized document formats (ZUGFeRD, UBL, etc.)

The system also supports:
- Custom PDF templates and designs
- Multi-language document generation
- Digital signatures and compliance features for e-invoicing
- PDF attachments and merging

```mermaid
flowchart TD
    subgraph "PDF Generation Flow"
        Document["Document Entity<br>(Invoice/Quote)"] --> TemplateSelection["Template Selection"]
        TemplateSelection --> HtmlGeneration["HTML Generation"]
        HtmlGeneration --> CssApplied["CSS Styling Applied"]
        CssApplied --> PdfLibrary["PDF Library<br>(SnappDF/FPDF)"]
        PdfLibrary --> PdfDocument["Final PDF Document"]
    end
    
    subgraph "Storage Options"
        PdfDocument --> LocalStorage["Local Storage"]
        PdfDocument --> CloudStorage["Cloud Storage<br>(S3/etc)"]
        PdfDocument --> EmailAttachment["Email Attachment"]
        PdfDocument --> Download["Direct Download"]
    end
```

Sources: [composer.json:47-98](), [config/ninja.php:160-162](), [config/ninja.php:174-176]()

### 5.2 Email System

The application includes a sophisticated email system with support for:

- Multiple mail providers (SMTP, Mailgun, Postmark, Brevo)
- HTML email templates
- Email tracking and history
- Queue-based email delivery
- Email attachment handling

The system uses Laravel's mail framework with additional custom functionality for business document delivery.

Sources: [composer.json:83-108](), [config/ninja.php:125-128](), [app/Listeners/Mail/MailSentListener.php:1-25]()

## 6. File Storage

Invoice Ninja supports multiple file storage backends:

| Storage Backend | Configuration | Use Case |
|-----------------|---------------|----------|
| Local Filesystem | Default for self-hosted deployments | Document storage, backup files |
| Amazon S3 | Configured in filesystems.php | Cloud document storage, scalability |
| Other Flysystem Adapters | Custom configuration | Alternative storage options |

The storage system handles:
- Invoice and quote PDFs
- Client uploaded documents
- System backups
- Company logos and user avatars
- Temporary files

Sources: [config/filesystems.php:1-28](), [config/ninja.php:51-54](), [app/Jobs/Util/UploadAvatar.php:1-4]()

## 7. Additional Technologies

### 7.1 Email Service Providers

The system integrates with multiple email service providers:
- SMTP (generic)
- Mailgun
- Postmark
- Brevo (SendinBlue)
- AWS SES (via SMTP)

### 7.2 Authentication & Authorization

- Laravel's built-in authentication system
- JWT tokens for API authentication
- OAuth providers (Google, Microsoft, Apple)
- Two-factor authentication
- Role-based access control
- Company-based multi-tenancy

### 7.3 Queue Processing

- Laravel queue for background job processing
- Support for multiple queue drivers (database, Redis, etc.)
- Scheduled tasks for recurring operations
- Event-driven architecture

### 7.4 Development & Testing

- PHPUnit for backend testing
- Cypress for frontend testing
- Laravel Debugbar for development
- Laravel IDE Helper for improved IDE support
- PHP CS Fixer for code styling
- PHPStan for static analysis

Sources: [composer.json:119-132]()

## 8. System Requirements

The application requires:
- PHP 8.2+ with required extensions
- MySQL/MariaDB database
- Web server (Apache/Nginx)
- Node.js for frontend development
- Composer for PHP dependency management

For production deployments, additional recommendations include:
- Redis for caching and queue processing
- Scheduled task runner for recurring jobs
- SSL certificate for secure communications
- Adequate storage for document generation

Sources: [composer.json:34-40](), [config/app.php:1-40]()

This document provides an overview of the key technologies used in Invoice Ninja. For more detailed information about specific components, please refer to the corresponding documentation sections.

---

# Page: Frontend (Web Application)

# Frontend (Web Application)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/AssetManifest.json](public/assets/AssetManifest.json)
- [public/assets/FontManifest.json](public/assets/FontManifest.json)
- [public/assets/LICENSE](public/assets/LICENSE)
- [public/assets/NOTICES](public/assets/NOTICES)
- [public/assets/assets/google_fonts/Roboto-Regular.ttf](public/assets/assets/google_fonts/Roboto-Regular.ttf)
- [public/assets/assets/images/google-icon.png](public/assets/assets/images/google-icon.png)
- [public/assets/assets/images/google_logo.png](public/assets/assets/images/google_logo.png)
- [public/assets/assets/images/logo.png](public/assets/assets/images/logo.png)
- [public/assets/assets/images/logo_dark.png](public/assets/assets/images/logo_dark.png)
- [public/assets/assets/images/logo_light.png](public/assets/assets/images/logo_light.png)
- [public/assets/fonts/MaterialIcons-Regular.otf](public/assets/fonts/MaterialIcons-Regular.otf)
- [public/assets/fonts/MaterialIcons-Regular.ttf](public/assets/fonts/MaterialIcons-Regular.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-brands-400.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-brands-400.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-regular-400.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-regular-400.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-solid-900.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-solid-900.ttf)
- [public/assets/packages/material_design_icons_flutter/lib/fonts/materialdesignicons-webfont.ttf](public/assets/packages/material_design_icons_flutter/lib/fonts/materialdesignicons-webfont.ttf)
- [public/assets/shaders/ink_sparkle.frag](public/assets/shaders/ink_sparkle.frag)
- [public/canvaskit/canvaskit.js](public/canvaskit/canvaskit.js)
- [public/canvaskit/canvaskit.wasm](public/canvaskit/canvaskit.wasm)
- [public/canvaskit/chromium/canvaskit.js](public/canvaskit/chromium/canvaskit.js)
- [public/canvaskit/chromium/canvaskit.wasm](public/canvaskit/chromium/canvaskit.wasm)
- [public/canvaskit/profiling/canvaskit.js](public/canvaskit/profiling/canvaskit.js)
- [public/canvaskit/profiling/canvaskit.wasm](public/canvaskit/profiling/canvaskit.wasm)
- [public/canvaskit/skwasm.js](public/canvaskit/skwasm.js)
- [public/canvaskit/skwasm.wasm](public/canvaskit/skwasm.wasm)
- [public/flutter.js](public/flutter.js)
- [public/flutter_service_worker.js](public/flutter_service_worker.js)
- [public/main.dart.js](public/main.dart.js)
- [public/main.dart.js.map](public/main.dart.js.map)
- [public/main.foss.dart.js](public/main.foss.dart.js)
- [public/main.foss.dart.js.map](public/main.foss.dart.js.map)
- [public/main.html.dart.js](public/main.html.dart.js)
- [public/main.last.dart.js](public/main.last.dart.js)
- [public/main.next.dart.js](public/main.next.dart.js)
- [public/main.profile.dart.js](public/main.profile.dart.js)
- [public/main.wasm.dart.js](public/main.wasm.dart.js)
- [public/manifest.json](public/manifest.json)
- [public/version.json](public/version.json)

</details>



This document provides a technical overview of Invoice Ninja's frontend web application architecture. The frontend is built with Flutter for web, enabling cross-platform compatibility while providing a responsive user interface for invoice management, client interactions, and payment processing.

For information on backend systems, please refer to [Backend Core](#3). For payment-specific implementation details, see [Payment System](#5).

## Overview

The Invoice Ninja frontend is a Flutter web application that serves as the primary user interface for the entire system. It handles rendering UI components, managing client-side state, processing user input, and communicating with backend services via API calls.

Key responsibilities include:
- Rendering the user interface and handling user interactions
- Managing client-side state and validation
- Connecting to the backend API for data persistence
- Enabling offline functionality through service worker caching
- Processing payments through various payment gateways
- Supporting responsive layouts for different device types

Sources: [public/flutter_service_worker.js:1-12](), [public/main.dart.js:1-10](), [public/version.json:1-1]()

## Flutter Web Architecture

The Flutter web application uses a combination of compiled Dart code (converted to JavaScript) and web-specific integration components to deliver a seamless user experience in the browser.

### Architecture Diagram
```mermaid
graph TD
    main_dart_js["main.dart.js"]
    service_worker["flutter_service_worker.js"]
    canvaskit["CanvasKit.wasm"]
    flutter_engine["Flutter Web Engine"]
    web_rendering["Web Rendering Pipeline"]
    browser_integration["Browser Integration"]
    assets["AssetManifest.json"]
    
    api_controllers["API Controllers"]
    auth["Authentication"]
    data_models["Data Models"]
    
    main_dart_js --- service_worker
    main_dart_js --- flutter_engine
    service_worker --- assets
    flutter_engine --- canvaskit
    flutter_engine --- web_rendering
    flutter_engine --- browser_integration
    flutter_engine --- assets
    
    browser_integration --- api_controllers
    api_controllers --- auth
    api_controllers --- data_models
```

Sources: [public/flutter_service_worker.js:1-478](), [public/main.dart.js:1-30](), [public/canvaskit/canvaskit.js:1-5](), [public/canvaskit/canvaskit.wasm:1-5]()

### Key Components

#### Compiled Application Code
- **main.dart.js**: The primary application entry point containing compiled Dart code. This file includes all UI components, business logic, state management, routing, and API client implementations.

#### Service Worker
- **flutter_service_worker.js**: Manages caching and offline capabilities for the application. It handles resource caching (lines 6-312), defines core files needed for startup (lines 315-317), and implements service worker lifecycle events (install, activate, fetch).

```javascript
// Core files that must be cached before service worker can start
const CORE = ["main.dart.js",
"assets/AssetManifest.bin.json",
"assets/FontManifest.json"];
```

#### Rendering Engine
- **CanvasKit**: A WebAssembly-based Skia graphics implementation used for high-fidelity rendering. This enables the application to maintain visual consistency across platforms.
- **Web Rendering Pipeline**: Handles DOM manipulation and rendering Flutter widgets to the browser.

#### Assets
- **AssetManifest.json**: Contains metadata about application assets including images, fonts, and other resources.
- **FontManifest.json**: Defines font resources used by the application.
- **MaterialIcons**: Icon fonts used throughout the UI.

Sources: [public/flutter_service_worker.js:313-318](), [public/assets/FontManifest.json:1-1](), [public/assets/AssetManifest.json:1-1]()

## Client-Side Payment Processing

Invoice Ninja includes a sophisticated client-side payment system that integrates with multiple payment gateways to process transactions.

### Payment System Architecture
```mermaid
graph TD
    payment_controller["PaymentController"]
    client_portal_ui["Client Portal UI"]
    payment_method_controller["PaymentMethodController"]
    
    base_driver["BaseDriver"]
    company_gateway["CompanyGateway"]
    payment_hash["PaymentHash"]
    payment_service["PaymentService"]
    
    stripe_driver["StripePaymentDriver"]
    authorize_driver["AuthorizePaymentDriver"]
    paypal_driver["PayPalExpressPaymentDriver"]
    other_drivers["Other Payment Drivers"]
    
    invoice_service["InvoiceService"]
    auto_bill_invoice["AutoBillInvoice"]
    mark_paid["MarkPaid"]
    add_gateway_fee["AddGatewayFee"]
    
    payment_controller --- base_driver
    payment_method_controller --- base_driver
    client_portal_ui --- payment_controller
    
    base_driver --- stripe_driver
    base_driver --- authorize_driver
    base_driver --- paypal_driver
    base_driver --- other_drivers
    
    base_driver --- payment_hash
    base_driver --- invoice_service
    base_driver --- company_gateway
    
    invoice_service --- auto_bill_invoice
    invoice_service --- mark_paid
    invoice_service --- add_gateway_fee
    
    stripe_driver --- payment_service
    authorize_driver --- payment_service
    paypal_driver --- payment_service
```

Sources: [public/flutter_service_worker.js:275-289]() (payment type images references)

### Payment Components

#### Payment Controllers
- **PaymentController**: Orchestrates the overall payment process, handling payment submission, validation, and response processing.
- **PaymentMethodController**: Manages different payment methods and their configurations.
- **Client Portal UI**: User interface components for payment entry and processing in the client portal.

#### Payment Gateway Integrations
The system includes drivers for multiple payment gateways:
- **StripePaymentDriver**: Integration with Stripe payments
- **AuthorizePaymentDriver**: Integration with Authorize.net
- **PayPalExpressPaymentDriver**: Integration with PayPal Express Checkout
- Other payment gateway drivers for different providers

#### Core Payment System
- **BaseDriver**: Abstract base class that defines the common interface for all payment drivers.
- **CompanyGateway**: Manages company-specific payment gateway configurations.
- **PaymentHash**: Stores and manages payment transaction data.
- **PaymentService**: Core service handling common payment functionality.

#### Invoice Services
- **InvoiceService**: Manages invoice-related operations during payment processing.
- **AutoBillInvoice**: Handles automatic billing for invoices.
- **MarkPaid**: Updates invoice status when payments are completed.
- **AddGatewayFee**: Manages the addition of gateway fees to transactions.

### Payment Workflow

The typical payment workflow consists of these steps:
1. Client selects a payment method in the UI
2. Frontend collects payment details through secure forms
3. Payment request is submitted to the appropriate payment gateway driver
4. Transaction is processed through the payment gateway
5. Response is received and processed
6. Invoice status is updated based on payment result
7. Client is presented with appropriate confirmation or error message

## Frontend-Backend Communication

The frontend communicates with backend systems through REST API calls, maintaining a clear separation of concerns between presentation and business logic.

### API Communication Pattern

1. **API Client**: The frontend includes centralized API client services that handle communication with backend endpoints.

2. **Authentication**: 
   - Token-based authentication is used to secure API requests
   - Authentication state is maintained client-side
   - Authentication tokens are included in API request headers

3. **Data Flow**:
   - Frontend sends HTTP requests to backend API controllers
   - Backend processes requests and returns JSON responses
   - Frontend deserializes JSON into model objects
   - UI is updated to reflect the latest data

4. **Error Handling**:
   - Network errors are caught and handled appropriately
   - API error responses include structured error data
   - User-friendly error messages are displayed

### API Structure

The frontend interacts with these primary API endpoints:
- Authentication (login, register, password reset)
- Company management
- Client management
- Invoice operations (create, read, update, delete)
- Quote and credit note management
- Payment processing
- Dashboard metrics

## Assets and Resources

The frontend includes various assets to support the user interface:

### Image Assets
- **Logo files**: Logo variations for dark and light themes
- **Payment type icons**: Visual representations of payment methods
- **Other UI assets**: Icons and graphics used throughout the interface

```
assets/images/payment_types/ach.png
assets/images/payment_types/amex.png
assets/images/payment_types/visa.png
assets/images/payment_types/mastercard.png
...
```

### Font Resources
- **Roboto**: Primary application font
- **MaterialIcons**: Icon font for standard material icons
- **Material Design Icons**: Extended icon set

Sources: [public/flutter_service_worker.js:273-291](), [public/assets/fonts/MaterialIcons-Regular.otf:1-5](), [public/assets/google_fonts/Roboto-Regular.ttf:1-1]()

## Offline Capabilities

The service worker implementation enables offline functionality:

- **Resource Caching**: Application resources are cached during initial load
- **Cache-First Strategy**: Requests try cache first, falling back to network
- **Background Sync**: Changes made offline can be synchronized when connectivity is restored
- **Cache Management**: Outdated caches are cleaned up during service worker activation

Sources: [public/flutter_service_worker.js:319-477]()

This architecture allows Invoice Ninja to function as a Progressive Web App (PWA), providing a better user experience in unstable network conditions.

---

# Page: Flutter Web Architecture

# Flutter Web Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/AssetManifest.json](public/assets/AssetManifest.json)
- [public/assets/FontManifest.json](public/assets/FontManifest.json)
- [public/assets/LICENSE](public/assets/LICENSE)
- [public/assets/NOTICES](public/assets/NOTICES)
- [public/assets/assets/google_fonts/Roboto-Regular.ttf](public/assets/assets/google_fonts/Roboto-Regular.ttf)
- [public/assets/assets/images/google-icon.png](public/assets/assets/images/google-icon.png)
- [public/assets/assets/images/google_logo.png](public/assets/assets/images/google_logo.png)
- [public/assets/assets/images/logo.png](public/assets/assets/images/logo.png)
- [public/assets/assets/images/logo_dark.png](public/assets/assets/images/logo_dark.png)
- [public/assets/assets/images/logo_light.png](public/assets/assets/images/logo_light.png)
- [public/assets/fonts/MaterialIcons-Regular.otf](public/assets/fonts/MaterialIcons-Regular.otf)
- [public/assets/fonts/MaterialIcons-Regular.ttf](public/assets/fonts/MaterialIcons-Regular.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-brands-400.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-brands-400.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-regular-400.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-regular-400.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-solid-900.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-solid-900.ttf)
- [public/assets/packages/material_design_icons_flutter/lib/fonts/materialdesignicons-webfont.ttf](public/assets/packages/material_design_icons_flutter/lib/fonts/materialdesignicons-webfont.ttf)
- [public/assets/shaders/ink_sparkle.frag](public/assets/shaders/ink_sparkle.frag)
- [public/canvaskit/canvaskit.js](public/canvaskit/canvaskit.js)
- [public/canvaskit/canvaskit.wasm](public/canvaskit/canvaskit.wasm)
- [public/canvaskit/chromium/canvaskit.js](public/canvaskit/chromium/canvaskit.js)
- [public/canvaskit/chromium/canvaskit.wasm](public/canvaskit/chromium/canvaskit.wasm)
- [public/canvaskit/profiling/canvaskit.js](public/canvaskit/profiling/canvaskit.js)
- [public/canvaskit/profiling/canvaskit.wasm](public/canvaskit/profiling/canvaskit.wasm)
- [public/canvaskit/skwasm.js](public/canvaskit/skwasm.js)
- [public/canvaskit/skwasm.wasm](public/canvaskit/skwasm.wasm)
- [public/flutter.js](public/flutter.js)
- [public/flutter_service_worker.js](public/flutter_service_worker.js)
- [public/main.dart.js](public/main.dart.js)
- [public/main.dart.js.map](public/main.dart.js.map)
- [public/main.foss.dart.js](public/main.foss.dart.js)
- [public/main.foss.dart.js.map](public/main.foss.dart.js.map)
- [public/main.html.dart.js](public/main.html.dart.js)
- [public/main.last.dart.js](public/main.last.dart.js)
- [public/main.next.dart.js](public/main.next.dart.js)
- [public/main.profile.dart.js](public/main.profile.dart.js)
- [public/main.wasm.dart.js](public/main.wasm.dart.js)
- [public/manifest.json](public/manifest.json)
- [public/version.json](public/version.json)

</details>



This page provides a detailed explanation of the Flutter web architecture used within the Invoice Ninja application. It focuses on how the client-side web application is structured, how it renders to the browser, and how it integrates with the backend API. For information about the backend API and server-side components, see [API Controllers](#3.3).

## 1. Overview of Flutter Web in Invoice Ninja

Invoice Ninja uses Flutter Web to deliver its client-side experience. Flutter Web compiles Dart code into JavaScript, enabling the application to run in modern web browsers while maintaining a similar codebase to its mobile counterparts. The implementation leverages the CanvasKit renderer for high-quality graphics rendering through WebAssembly.

```mermaid
flowchart TD
    subgraph "Client Side"
        ServiceWorker["flutter_service_worker.js<br>Caching & offline support"]
        MainDartJS["main.dart.js<br>Compiled application code"]
        CanvasKit["CanvasKit (WebAssembly)<br>High-fidelity rendering"]
        
        subgraph "Flutter Web Engine"
            WebRendering["Web Rendering Pipeline"]
            BrowserIntegration["Browser Integration"]
        end
        
        MainDartJS <--> ServiceWorker
        MainDartJS <--> WebRendering
        WebRendering <--> CanvasKit
        BrowserIntegration <--> WebRendering
    end
    
    subgraph "Server Side API"
        APIControllers["API Controllers"]
        Authentication["Authentication"]
        Models["Data Models"]
    end
    
    BrowserIntegration <--> APIControllers
    APIControllers <--> Authentication
    APIControllers <--> Models
```

Sources:
- [public/flutter_service_worker.js:1-478]()
- [public/main.dart.js:1-60]()
- [public/main.dart.js.map:1-6]()

## 2. Core Components

### 2.1 Flutter Service Worker

The service worker is responsible for caching application assets and enabling offline capabilities. It manages the installation process, caching core files like `main.dart.js` and asset manifests. During activation, it efficiently handles cache updates by comparing resource hashes with the previous version.

```mermaid
flowchart TD
    Install["Install Event"] --> TempCache["Create TEMP cache"]
    TempCache --> CacheCore["Cache core files<br>(main.dart.js, assets)"]
    
    Activate["Activate Event"] --> ManifestCheck["Check manifest changes"]
    ManifestCheck --> |"Resources unchanged"| KeepCache["Keep cached resources"]
    ManifestCheck --> |"Resources changed"| UpdateCache["Update cache"]
    
    Fetch["Fetch Event"] --> CacheCheck["Check cache"]
    CacheCheck --> |"Found in cache"| ServeCache["Serve from cache"]
    CacheCheck --> |"Not in cache"| FetchNetwork["Fetch from network"]
    FetchNetwork --> UpdateCache2["Update cache"]
```

The service worker implements an "online-first" strategy, attempting to fetch resources from the network before falling back to the cache when offline.

Sources:
- [public/flutter_service_worker.js:318-478]()

### 2.2 Main Dart JavaScript Bundle

The `main.dart.js` file is the compiled Dart application code. It contains all the business logic, UI components, and state management for the application. The file is automatically generated during the Flutter build process and includes:

- Application initialization code
- Widget tree construction and management
- State management logic
- API communication
- Event handling

Sources:
- [public/main.dart.js:1-479]()

### 2.3 CanvasKit Renderer

Invoice Ninja uses the CanvasKit renderer, which is a WebAssembly build of Skia (the same graphics engine that powers Flutter on other platforms). This approach provides several benefits:

- Consistent rendering behavior across platforms
- High-fidelity graphics
- Better performance for complex UI
- Support for advanced graphical effects

The CanvasKit initialization and setup can be observed in several parts of the codebase:

```mermaid
flowchart TD
    InitApp["App Initialization"] --> LoadCanvasKit["Load CanvasKit"]
    LoadCanvasKit --> InitRenderer["Initialize Renderer"]
    InitRenderer --> CreateSurface["Create Canvas Surface"]
    CreateSurface --> RenderUI["Render UI"]
    
    subgraph "CanvasKit Components"
        Skia["Skia Graphics Engine"]
        WebGL["WebGL Acceleration"]
        Canvas["Canvas Element"]
    end
    
    RenderUI --> Skia
    Skia --> WebGL
    WebGL --> Canvas
```

Sources:
- [public/canvaskit/canvaskit.js:1-4]()
- [public/canvaskit/canvaskit.wasm]()
- [public/main.dart.js:551-571]()

## 3. Rendering Pipeline

Flutter Web uses a sophisticated rendering pipeline to translate the widget tree into pixels on the screen. The rendering process involves multiple stages:

```mermaid
flowchart LR
    subgraph "Flutter App"
        Widgets["Widget Tree"]
        Elements["Element Tree"]
        RenderObjects["Render Object Tree"]
    end
    
    subgraph "Web Engine"
        CanvasKit["CanvasKit Interface"]
        Skia["Skia Engine (WASM)"]
        DomCanvas["DOM Canvas Element"]
    end
    
    Widgets --> Elements
    Elements --> RenderObjects
    RenderObjects --> CanvasKit
    CanvasKit --> Skia
    Skia --> DomCanvas
```

### 3.1 Widget to Pixels

1. **Widget Building**: The application creates a tree of widgets
2. **Element Tree**: Widgets are inflated into an element tree
3. **Render Object Tree**: Elements create render objects that handle layout and painting
4. **CanvasKit Rendering**: Render objects use CanvasKit to paint to the canvas
5. **WebGL/DOM**: Final rendering to the browser's Canvas element

The rendering process involves several key methods like `performResize`, `performLayout`, `paint`, and `compositeFrame` which transform the abstract widget descriptions into visual elements.

Sources:
- [public/main.dart.js:400-500]()
- [public/flutter.js:1-4]()

### 3.2 Browser Integration

Flutter Web interfaces with browser APIs for functionality that requires native browser capabilities:

- **DOM Access**: For text input fields, clipboard operations, etc.
- **Browser History API**: For navigation and deep linking
- **Web Storage**: For persistent data storage
- **Network Requests**: For API communication

This integration allows the Flutter application to feel like a native web application while maintaining the Flutter development model.

Sources:
- [public/main.dart.js:550-600]()

## 4. Asset Management

The Flutter web application manages its assets through a combination of pre-loading and on-demand loading. Assets are declared in the `AssetManifest.json` file and can include:

- Images and icons
- Fonts
- Localization files
- Other resources

```mermaid
flowchart TD
    AssetManifest["AssetManifest.json<br>Asset declarations"] --> ServiceWorker["Service Worker<br>Cache management"]
    ServiceWorker --> Cache["Browser Cache"]
    
    App["Flutter Application"] --> AssetManager["Asset Manager"]
    AssetManager --> ServiceWorker
    AssetManager --> NetworkFetch["Network Fetch<br>(if not cached)"]
```

The service worker plays a crucial role in asset management by caching assets for offline use and faster loading times.

Sources:
- [public/assets/AssetManifest.json:1]()
- [public/flutter_service_worker.js:6-307]()

## 5. API Communication

The Flutter web application communicates with the backend API using HTTP requests, typically through RESTful endpoints.

```mermaid
flowchart LR
    subgraph "Flutter Web App"
        APIService["API Service"]
        Models["Data Models"]
        StateManagement["State Management"]
    end
    
    subgraph "Server API"
        Controllers["API Controllers"]
        Authentication["Authentication"]
        BusinessLogic["Business Logic"]
    end
    
    APIService --> |"HTTP Requests"| Controllers
    Controllers --> |"HTTP Responses"| APIService
    APIService --> Models
    Models --> StateManagement
```

The API communication layer handles:
- Authentication with JWT tokens
- Request/response serialization
- Error handling
- Retry logic
- Caching strategies

Sources:
- [public/main.dart.js:700-800]()

## 6. Performance Optimizations

Invoice Ninja's Flutter web implementation includes several performance optimizations:

### 6.1 Service Worker Caching

The service worker implements sophisticated caching strategies to improve load times and enable offline functionality:

1. Core assets are cached during installation
2. Resources are served from cache when possible
3. Cached resources are efficiently updated when new versions are available

Sources:
- [public/flutter_service_worker.js:318-478]()

### 6.2 Rendering Optimizations

The CanvasKit renderer is configured for optimal performance:

1. **WebGL Acceleration**: Hardware acceleration for graphics rendering
2. **Efficient Paint Operations**: Minimizing repaints and layout calculations
3. **Asset Pre-loading**: Critical assets are loaded early in the application lifecycle

Sources:
- [public/main.dart.js:550-600]()

## 7. Progressive Web App Features

Invoice Ninja is implemented as a Progressive Web App (PWA), providing an app-like experience in the browser with features like:

### 7.1 Installability

The application can be installed on devices through the browser, with metadata defined in `manifest.json`:

```
{
    "name": "Invoice Ninja",
    "short_name": "Invoice Ninja",
    "start_url": ".",
    "display": "standalone",
    "background_color": "#0175C2",
    "theme_color": "#0175C2",
    "description": "Invoice Clients, Track Work-Time, Get Paid Online.",
    "orientation": "portrait-primary"
}
```

### 7.2 Offline Capability

The service worker implementation enables offline functionality by:
- Caching core application assets
- Storing data locally when offline
- Syncing with the server when connectivity is restored

Sources:
- [public/manifest.json:1-10]()
- [public/flutter_service_worker.js:318-478]()

## 8. Build and Deployment

The Flutter web application is compiled from Dart to JavaScript using the Flutter web compiler. The build process generates several key files:

```mermaid
flowchart TD
    FlutterBuild["Flutter Build Web<br>Command"] --> MainDartJS["main.dart.js<br>Bundled JS code"]
    FlutterBuild --> ServiceWorker["flutter_service_worker.js<br>Offline support"]
    FlutterBuild --> IndexHTML["index.html<br>Entry point"]
    FlutterBuild --> AssetManifest["AssetManifest.json<br>Asset declarations"]
    FlutterBuild --> Manifest["manifest.json<br>PWA metadata"]
    FlutterBuild --> Assets["Assets<br>(images, fonts, etc.)"]
    
    MainDartJS --> |"References"| CanvasKit["canvaskit.js/wasm<br>WebAssembly renderer"]
```

These build artifacts are then deployed to a web server, where they can be served to clients.

Sources:
- [public/flutter_service_worker.js:1-5]()
- [public/main.dart.js:1-50]()
- [public/manifest.json:1-10]()

## Conclusion

The Flutter web architecture in Invoice Ninja represents a sophisticated implementation that balances performance, capability, and code reuse. By leveraging the CanvasKit renderer, service worker caching, and progressive web app features, the application delivers a responsive, reliable experience across browsers and devices while maintaining a shared codebase with mobile platforms.

---

# Page: Client-Side Payment Processing

# Client-Side Payment Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/ClientPortal/PaymentMethodController.php](app/Http/Controllers/ClientPortal/PaymentMethodController.php)
- [app/PaymentDrivers/Stripe/ACH.php](app/PaymentDrivers/Stripe/ACH.php)
- [app/PaymentDrivers/Stripe/BrowserPay.php](app/PaymentDrivers/Stripe/BrowserPay.php)
- [app/PaymentDrivers/Stripe/Charge.php](app/PaymentDrivers/Stripe/Charge.php)
- [app/PaymentDrivers/Stripe/CreditCard.php](app/PaymentDrivers/Stripe/CreditCard.php)
- [app/PaymentDrivers/StripePaymentDriver.php](app/PaymentDrivers/StripePaymentDriver.php)
- [public/css/app.css](public/css/app.css)
- [public/js/app.js](public/js/app.js)
- [public/js/clients/invoices/action-selectors.js](public/js/clients/invoices/action-selectors.js)
- [public/js/clients/invoices/payment.js](public/js/clients/invoices/payment.js)
- [public/js/clients/payment_methods/authorize-authorize-card.js](public/js/clients/payment_methods/authorize-authorize-card.js)
- [public/js/clients/payments/authorize-credit-card-payment.js](public/js/clients/payments/authorize-credit-card-payment.js)
- [public/js/clients/payments/stripe-browserpay.js](public/js/clients/payments/stripe-browserpay.js)
- [public/js/clients/payments/wepay-credit-card.js](public/js/clients/payments/wepay-credit-card.js)
- [public/js/clients/quotes/action-selectors.js](public/js/clients/quotes/action-selectors.js)
- [public/js/clients/quotes/approve.js](public/js/clients/quotes/approve.js)
- [public/js/clients/shared/pdf.js](public/js/clients/shared/pdf.js)
- [public/js/setup/setup.js](public/js/setup/setup.js)
- [public/mix-manifest.json](public/mix-manifest.json)
- [resources/js/clients/payments/stripe-browserpay.js](resources/js/clients/payments/stripe-browserpay.js)
- [resources/js/clients/payments/wepay-credit-card.js](resources/js/clients/payments/wepay-credit-card.js)
- [resources/views/portal/ninja2020/gateways/stripe/browser_pay/pay.blade.php](resources/views/portal/ninja2020/gateways/stripe/browser_pay/pay.blade.php)
- [resources/views/portal/ninja2020/gateways/wepay/authorize/bank_transfer.blade.php](resources/views/portal/ninja2020/gateways/wepay/authorize/bank_transfer.blade.php)
- [tests/Unit/EncryptionSettingsTest.php](tests/Unit/EncryptionSettingsTest.php)

</details>



## Purpose and Scope

This document describes how payment processing works from the client's perspective in Invoice Ninja. It covers the technical implementation of payment forms, client-side validation, interaction with payment gateways, and how payment information flows between the frontend and backend systems. For details about server-side payment processing and integration with payment gateways, see [Payment Processing Architecture](#5.1) and [Payment Gateways Integration](#5.2).

## Architecture Overview

Client-side payment processing in Invoice Ninja uses a combination of server-rendered forms, JavaScript components, and direct interaction with payment gateway APIs to securely process payments without sensitive card data touching the Invoice Ninja servers.

### Client-Side Payment Processing Flow

```mermaid
flowchart TD
    subgraph "Client Browser"
        PaymentForm["Payment Form UI"]
        JS["Gateway-specific JS"]
        TokenizedData["Tokenized Payment Data"]
    end
    
    subgraph "Payment Gateway"
        GatewayAPI["Gateway API"]
        TokenService["Tokenization Service"]
        PaymentProcessing["Payment Processing"]
    end
    
    subgraph "Invoice Ninja Server"
        Controllers["PaymentMethodController"]
        PaymentDrivers["StripePaymentDriver/etc."]
        PaymentMethod["Payment Method Classes"]
        PaymentHash["PaymentHash"]
    end
    
    PaymentForm -->|"1. User enters payment details"| JS
    Controllers -->|"2. Initializes with client secret"| JS
    JS -->|"3. Sends card details directly"| TokenService
    TokenService -->|"4. Returns payment token"| JS
    JS -->|"5. Submits payment token"| Controllers
    Controllers -->|"6. Processes token"| PaymentDrivers
    PaymentDrivers -->|"7. Completes payment"| PaymentProcessing
    PaymentDrivers -->|"8. Creates payment record"| PaymentHash
```

Sources:
- [app/PaymentDrivers/StripePaymentDriver.php:424-427]()
- [app/PaymentDrivers/Stripe/CreditCard.php:89-97]()
- [app/Http/Controllers/ClientPortal/PaymentMethodController.php:53-68]()

## Payment Driver Architecture

Invoice Ninja uses a driver-based architecture for payment processing that allows for easy integration with multiple payment gateways.

```mermaid
classDiagram
    class BaseDriver {
        +processPaymentView(array data)
        +processPaymentResponse(Request request)
        +tokenBilling(ClientGatewayToken, PaymentHash)
    }
    
    class StripePaymentDriver {
        +init()
        +createPaymentIntent(array data)
        +getSetupIntent()
        +findOrCreateCustomer()
        +getPublishableKey()
    }
    
    class PaymentMethodImplementation {
        +authorizeView(array data)
        +authorizeResponse(Request request)
        +paymentView(array data)
        +paymentResponse(Request request)
    }
    
    BaseDriver <|-- StripePaymentDriver
    StripePaymentDriver --> PaymentMethodImplementation : uses
    
    note for StripePaymentDriver "Handles communication with Stripe API"
    note for PaymentMethodImplementation "Specific payment method implementations:\n- CreditCard\n- ACH\n- BrowserPay\n- etc."
```

Sources:
- [app/PaymentDrivers/StripePaymentDriver.php:65-93]()
- [app/PaymentDrivers/Stripe/CreditCard.php:28-42]()
- [app/PaymentDrivers/Stripe/ACH.php:39-47]()

## Payment Method Types

Invoice Ninja supports various payment methods through a flexible gateway system:

```mermaid
graph TD
    subgraph "Gateway Types"
        CreditCard["GatewayType::CREDIT_CARD"]
        ACH["GatewayType::BANK_TRANSFER"]
        ApplePay["GatewayType::APPLE_PAY"]
        SEPA["GatewayType::SEPA"]
        SOFORT["GatewayType::SOFORT"]
        Alipay["GatewayType::ALIPAY"]
        Other["Other Gateway Types..."]
    end
    
    subgraph "Implementation Classes"
        direction LR
        StripeCreditCard["Stripe\CreditCard"]
        StripeACH["Stripe\ACH"]
        StripeBrowserPay["Stripe\BrowserPay"]
        StripeSepa["Stripe\SEPA"]
        AuthorizeCreditCard["Authorize\CreditCard"]
        WePayCreditCard["WePay\CreditCard"]
    end
    
    CreditCard --> StripeCreditCard
    CreditCard --> AuthorizeCreditCard
    CreditCard --> WePayCreditCard
    ACH --> StripeACH
    ApplePay --> StripeBrowserPay
    SEPA --> StripeSepa
```

Sources:
- [app/PaymentDrivers/StripePaymentDriver.php:87-105]()
- [app/PaymentDrivers/StripePaymentDriver.php:156-289]()

## Client-Side Payment Flow

### 1. Payment Method Selection

Clients first select a payment method from available options based on their country, currency, and the configured payment gateways.

```mermaid
flowchart TD
    Start["Client clicks Pay Now"] --> SelectMethod["Select payment method"]
    SelectMethod --> StoredToken["Use saved payment method?"]
    
    StoredToken -->|"Yes"| TokenPayment["Pay with stored token"]
    StoredToken -->|"No"| NewMethod["Enter new payment details"]
    
    NewMethod --> GatewaySpecific["Gateway-specific form"]
    GatewaySpecific --> ValidateAndSubmit["Validate and submit"]
    TokenPayment --> ValidateAndSubmit
```

Sources:
- [app/Http/Controllers/ClientPortal/PaymentMethodController.php:42-45]()
- [public/js/clients/invoices/action-selectors.js]()

### 2. Form Rendering and JavaScript Initialization

When a payment method is selected, the appropriate form is rendered and the gateway-specific JavaScript initializes:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant PaymentGateway
    
    Client->>Server: Select payment method
    Server->>Client: Render payment form with gateway config
    Client->>Client: Initialize gateway JavaScript
    Client->>PaymentGateway: Initialize JS SDK (Stripe/Authorize.net/etc.)
    PaymentGateway->>Client: SDK ready
    Client->>Client: Display payment form
```

Sources:
- [app/PaymentDrivers/Stripe/CreditCard.php:96-97]()
- [public/js/clients/payments/stripe-credit-card.js]()
- [resources/views/portal/ninja2020/gateways/stripe/browser_pay/pay.blade.php]()

### 3. Client-Side Processing

The client-side JavaScript handles validation and direct communication with the payment gateway:

```mermaid
flowchart TD
    FormSubmit["Submit payment form"] --> ValidateForm["Validate form data"]
    ValidateForm -->|"Invalid"| ShowErrors["Show validation errors"]
    ValidateForm -->|"Valid"| ProcessWithGateway["Process with gateway API"]
    
    ProcessWithGateway -->|"Tokenize card data"| GatewayAPI["Gateway API"]
    GatewayAPI -->|"Return token/nonce"| SubmitToServer["Submit token to Invoice Ninja"]
    
    SubmitToServer -->|"Process payment"| Complete["Complete payment"]
    
    ShowErrors --> FormSubmit
```

Sources:
- [public/js/clients/payments/wepay-credit-card.js:40-70]()
- [app/PaymentDrivers/Stripe/CreditCard.php:104-135]()

## Payment Method Implementation Examples

### Credit Card Processing

For credit card processing, Invoice Ninja uses tokenization to ensure that no card data is stored on the server:

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant Stripe as Stripe.js
    participant StripeAPI as Stripe API
    participant Server
    
    User->>Browser: Enter card details
    Browser->>Stripe: Pass card details to Stripe.js
    Stripe->>StripeAPI: Create Payment Method/Intent
    StripeAPI->>Stripe: Return payment token
    Stripe->>Browser: Return payment token
    Browser->>Server: Submit token with form
    Server->>StripeAPI: Complete payment with token
    StripeAPI->>Server: Payment result
    Server->>Browser: Redirect to confirmation page
```

Sources:
- [app/PaymentDrivers/Stripe/CreditCard.php:104-135]()
- [public/js/clients/payments/stripe-credit-card.js]()

### Apple Pay / Google Pay (Browser Pay)

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant PaymentRequest as Payment Request API
    participant Stripe as Stripe API
    participant Server
    
    User->>Browser: Click Apple/Google Pay button
    Browser->>PaymentRequest: Open payment sheet
    User->>PaymentRequest: Confirm payment
    PaymentRequest->>Stripe: Process payment
    Stripe->>Browser: Payment result
    Browser->>Server: Submit payment result
    Server->>Browser: Redirect to confirmation page
```

Sources:
- [app/PaymentDrivers/Stripe/BrowserPay.php:61-107]()
- [resources/js/clients/payments/stripe-browserpay.js:61-151]()

## Token Billing and Stored Payment Methods

Invoice Ninja allows clients to save payment methods for future use through tokenization:

```mermaid
flowchart TD
    AddPaymentMethod["Add payment method"] --> AuthorizeMethod["Authorize method"]
    AuthorizeMethod --> CreateToken["Create token"]
    CreateToken --> StoreToken["Store token"]
    
    subgraph "Future Payments"
        SelectSavedMethod["Select saved method"]
        UseToken["Use token for payment"]
        ProcessPayment["Process payment"]
    end
    
    StoreToken --> SelectSavedMethod
    SelectSavedMethod --> UseToken
    UseToken --> ProcessPayment
```

Sources:
- [app/PaymentDrivers/Stripe/CreditCard.php:154-164]()
- [app/PaymentDrivers/Stripe/Charge.php:48-179]()
- [app/Http/Controllers/ClientPortal/PaymentMethodController.php:132-169]()

## Gateway-Specific Implementations

Invoice Ninja supports multiple payment gateways with specific implementations for each:

### Stripe Payment Flow

```mermaid
flowchart TD
    subgraph "Client Side"
        direction LR
        StripeElements["Stripe Elements UI"]
        StripeJS["stripe.js"]
        ClientForm["Payment Form"]
    end
    
    subgraph "Server Side"
        direction LR
        StripeDriver["StripePaymentDriver"]
        CreditCardMethod["CreditCard Method"]
        ACHMethod["ACH Method"]
        BrowserPayMethod["BrowserPay Method"]
    end
    
    subgraph "Stripe API"
        direction LR
        PaymentIntentsAPI["Payment Intents API"]
        SetupIntentsAPI["Setup Intents API"]
        CustomersAPI["Customers API"]
    end
    
    ClientForm -->|"User input"| StripeElements
    StripeElements -->|"Tokenize"| StripeJS
    StripeJS -->|"Create payment method"| PaymentIntentsAPI
    
    StripeDriver -->|"Initialize"| PaymentIntentsAPI
    StripeDriver -->|"Create customer"| CustomersAPI
    StripeDriver -->|"Process methods"| CreditCardMethod
    StripeDriver -->|"Process methods"| ACHMethod
    StripeDriver -->|"Process methods"| BrowserPayMethod
    
    PaymentIntentsAPI -->|"Return result"| StripeJS
    StripeJS -->|"Submit token"| StripeDriver
```

Sources:
- [app/PaymentDrivers/StripePaymentDriver.php:468-485]()
- [app/PaymentDrivers/Stripe/CreditCard.php:69-97]()

### WePay Implementation

```mermaid
flowchart TD
    subgraph "Client Side"
        WePayJS["WePay.js"]
        WePayForm["WePay Form"]
    end
    
    subgraph "Server Side"
        WePayDriver["WePayDriver"]
        WePayCreditCard["WePayCreditCard Method"]
    end
    
    subgraph "WePay API"
        CreditCardAPI["Credit Card API"]
        CheckoutAPI["Checkout API"]
    end
    
    WePayForm -->|"User input"| WePayJS
    WePayJS -->|"Create credit card"| CreditCardAPI
    CreditCardAPI -->|"Return credit card ID"| WePayJS
    WePayJS -->|"Submit credit card ID"| WePayDriver
    WePayDriver -->|"Process payment"| CheckoutAPI
```

Sources:
- [public/js/clients/payments/wepay-credit-card.js:20-196]()
- [resources/js/clients/payments/wepay-credit-card.js:12-201]()

## Security Considerations

Client-side payment processing is designed with security in mind:

1. **Tokenization**: Card data is tokenized by the payment gateway and never stored on Invoice Ninja servers
2. **Direct API Communication**: Sensitive card data is sent directly from the client to the payment gateway
3. **PCI Compliance**: Using tokenization and direct API communication helps maintain PCI compliance
4. **HTTPS**: All communication happens over secure HTTPS connections
5. **Input Validation**: Client-side validation prevents common input errors and attacks

Sources:
- [app/PaymentDrivers/Stripe/CreditCard.php:78-86]()
- [app/PaymentDrivers/StripePaymentDriver.php:537-592]()

## Client-Side Components

### JavaScript Files

The following JavaScript files handle client-side payment processing:

| File | Purpose |
|------|---------|
| stripe-credit-card.js | Handles Stripe credit card payments |
| stripe-ach.js | Handles Stripe ACH direct debit payments |
| stripe-browserpay.js | Handles Apple Pay and Google Pay payments |
| authorize-credit-card-payment.js | Handles Authorize.net credit card payments |
| wepay-credit-card.js | Handles WePay credit card payments |

Sources:
- [public/mix-manifest.json:1-50]()
- [public/js/clients/payments/stripe-credit-card.js]()
- [public/js/clients/payments/wepay-credit-card.js:20-196]()

### Example: Stripe Credit Card Implementation

The Stripe Credit Card implementation shows how the system securely handles payment data:

1. The server initializes a Payment Intent via the Stripe API
2. The client-side JavaScript loads Stripe Elements for secure card input
3. When the user submits the form, Stripe.js tokenizes the card data
4. The token is submitted to the Invoice Ninja server
5. The server completes the payment using the token

Sources:
- [app/PaymentDrivers/Stripe/CreditCard.php:69-97]()
- [app/PaymentDrivers/Stripe/CreditCard.php:104-135]()

## Error Handling

Client-side payment processing includes robust error handling:

```mermaid
flowchart TD
    PaymentAttempt["Payment Attempt"] --> ValidationCheck["Validation Check"]
    ValidationCheck -->|"Invalid"| ValidationErrors["Show Validation Errors"]
    ValidationCheck -->|"Valid"| GatewayProcess["Process with Gateway"]
    
    GatewayProcess -->|"Success"| CompletePayment["Complete Payment"]
    GatewayProcess -->|"Failure"| GatewayError["Gateway Error"]
    
    GatewayError --> LogError["Log Error Details"]
    GatewayError --> DisplayMessage["Display User-Friendly Message"]
    GatewayError --> RetryOption["Offer Retry Option"]
```

Sources:
- [app/PaymentDrivers/Stripe/CreditCard.php:187-206]()
- [public/js/clients/payments/wepay-credit-card.js:92-102]()

## Conclusion

The client-side payment processing system in Invoice Ninja provides a secure, flexible way to handle payments across multiple gateways. By leveraging gateway-specific JavaScript libraries and direct API communication, the system ensures that sensitive payment data never touches the Invoice Ninja servers while still providing a seamless user experience.

For implementation details of specific payment gateways, see [Payment Gateways Integration](#5.2).

---

# Page: Backend Core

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

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION.txt](VERSION.txt)
- [app/DataMapper/ClientSettings.php](app/DataMapper/ClientSettings.php)
- [app/DataMapper/CompanySettings.php](app/DataMapper/CompanySettings.php)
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
- [app/Models/Client.php](app/Models/Client.php)
- [app/Models/Company.php](app/Models/Company.php)
- [app/Models/CompanyUser.php](app/Models/CompanyUser.php)
- [app/Models/GroupSetting.php](app/Models/GroupSetting.php)
- [app/Models/User.php](app/Models/User.php)
- [app/Policies/BankTransactionPolicy.php](app/Policies/BankTransactionPolicy.php)
- [app/Transformers/AccountTransformer.php](app/Transformers/AccountTransformer.php)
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



The Configuration System in Invoice Ninja provides a hierarchical approach to managing application settings at different levels, from global environment configurations to company-specific settings. This system enables flexible customization of the application's behavior while maintaining sensible defaults.

## Overview

Invoice Ninja employs a multi-layered configuration architecture that combines:

1. **Environment Configuration**: Standard Laravel-based `.env` file and environment variables
2. **Application Configuration**: PHP config files in the `/config` directory
3. **Company Settings**: Company-specific settings stored in the database
4. **Client Settings**: Client-specific settings that can override company defaults
5. **User Preferences**: Individual user settings

This page focuses on how these configuration layers interact and how they're implemented in the codebase.

Sources:
- [config/ninja.php:1-267]()
- [config/app.php:1-44]()
- [app/DataMapper/CompanySettings.php:1-20]()

## Configuration Hierarchy

The configuration system follows a hierarchical structure where more specific settings override more general ones.

```mermaid
flowchart TD
    A["Environment Variables (.env)"] --> B["Application Config Files"]
    B --> C["Company Settings"]
    C --> D["Client Settings"]
    C --> E["User Preferences"]
    
    A0["⚙️ .env"] --> A
    B0["⚙️ config/*.php"] --> B
    C0["⚙️ CompanySettings in DB"] --> C
    D0["⚙️ ClientSettings in DB"] --> D
    E0["⚙️ User Settings in DB"] --> E
```

Sources:
- [config/ninja.php:1-267]()
- [app/DataMapper/CompanySettings.php:1-20]()
- [app/DataMapper/ClientSettings.php:1-22]()

## Core Configuration Files

The primary configuration file is `config/ninja.php`, which defines application-wide defaults and references environment variables.

### Key Configuration Files

| File | Purpose |
|------|---------|
| `config/ninja.php` | Primary Invoice Ninja-specific configuration |
| `config/app.php` | Standard Laravel application configuration |
| `config/database.php` | Database connection configurations |
| `config/filesystems.php` | File storage configuration |

Sources:
- [config/ninja.php:1-267]()
- [config/app.php:1-44]()
- [config/database.php:1-16]() 
- [config/filesystems.php:1-8]()

### Configuration Structure in ninja.php

The `config/ninja.php` file contains an extensive array of configuration values organized into logical sections:

```mermaid
flowchart TD
    Config["ninja.php Configuration"]
    Config --> BasicSettings["Basic Settings\n(app_name, version, etc.)"]
    Config --> SystemPaths["System Paths\n(web_url, app_url, etc.)"]
    Config --> ApiSettings["API Settings\n(api_secret, etc.)"]
    Config --> Internationalization["i18n Settings\n(timezone, currency, etc.)"]
    Config --> Features["Feature Toggles\n(enable_modules, etc.)"]
    Config --> Integration["Integration Settings\n(Google, O365, etc.)"]
    Config --> Payment["Payment Gateway Settings"]
    Config --> Email["Email Configuration"]
    Config --> PDF["PDF Generation Settings"]
    Config --> Quotas["Plan Quotas\n(free, pro, enterprise)"]
```

Sources:
- [config/ninja.php:3-267]()

## Company Settings

The most extensive configuration layer is implemented through the `CompanySettings` class, which defines settings that can be customized per company. These settings affect:

- Invoice appearance and behavior
- Email templates and behaviors
- Client portal features
- Payment terms and methods
- Tax configurations
- Document handling
- And many more aspects of the system

### CompanySettings Data Structure

```mermaid
classDiagram
    class CompanySettings {
        +boolean auto_archive_invoice
        +string lock_invoices
        +boolean enable_client_portal
        +string timezone_id
        +string date_format_id
        +boolean military_time
        +string language_id
        +string currency_id
        +string email_sending_method
        +string invoice_design_id
        +string quote_design_id
        +string credit_design_id
        +string[] casts
        +static defaults()
    }
    
    class BaseSettings {
        +set(string $property, $value)
        +get(string $property)
    }
    
    BaseSettings <|-- CompanySettings
```

Sources:
- [app/DataMapper/CompanySettings.php:20-897]()

### Access and Usage

Company settings are stored in the `settings` column of the `companies` table as a JSON object. They can be accessed through the `Company` model:

```mermaid
flowchart LR
    A["Company Model"] --> B["Settings Property (JSON)"]
    B --> C["CompanySettings Object"]
    
    D["Controller"] --> |"$company->getSetting('invoice_design_id')"| A
    E["View"] --> |"Access settings"| A
```

Sources:
- [app/Models/Company.php:163-165]()
- [app/Http/Requests/Company/UpdateCompanyRequest.php:50-60]()

## Configuration Loading Flow

The following diagram shows how the configuration is loaded and applied during a request:

```mermaid
sequenceDiagram
    participant Request
    participant Middleware
    participant Controller
    participant Model
    participant DB
    
    Request->>Middleware: Request with company token
    Middleware->>DB: Load user & company data
    DB->>Middleware: Return data
    Middleware->>Controller: Authenticated request
    Controller->>Model: Load company settings
    Model->>DB: Query settings
    DB->>Model: Return settings
    Model->>Controller: Hydrated model with settings
    Controller->>Request: Response with applied settings
```

Sources:
- [app/Http/Controllers/Auth/LoginController.php:119-160]()
- [app/Http/Controllers/BaseController.php:185-225]()

## Environment Variables

Invoice Ninja uses numerous environment variables that can be set in the `.env` file. These variables control critical aspects of the application's behavior.

### Key Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `APP_URL` | Application URL | - |
| `APP_ENV` | Environment (production, staging, etc.) | `selfhosted` |
| `DB_CONNECTION` | Database type | `mysql` |
| `MAIL_MAILER` | Mail driver | - |
| `NINJA_ENVIRONMENT` | Deployment type | `selfhost` |
| `PDF_GENERATOR` | PDF generation method | `false` |
| `API_SECRET` | Secret for API authentication | `false` |

Sources:
- [config/ninja.php:5-267]()
- [config/app.php:18-44]()

## Setting Validation

Company settings are validated when they're updated through the API using the `ValidSettingsRule` class:

```mermaid
flowchart TD
    A["API Request"] --> B["UpdateCompanyRequest"]
    B --> C["ValidSettingsRule"]
    C --> D{Valid?}
    D -->|Yes| E["Save Settings"]
    D -->|No| F["Return Validation Error"]
```

Sources:
- [app/Http/Requests/Company/UpdateCompanyRequest.php:49-90]()
- [app/Http/Requests/Company/StoreCompanyRequest.php:40-47]()

## Configuration Usage in the Application

The configuration system is used throughout the application to determine behavior and appearance:

```mermaid
flowchart TD
    Config["Configuration System"]
    
    Config --> A["Invoice Generation\n(templates, numbering)"]
    Config --> B["Email System\n(templates, settings)"]
    Config --> C["Client Portal\n(features, appearance)"]
    Config --> D["Payment Processing\n(gateways, settings)"]
    Config --> E["User Interface\n(theme, localization)"]
    Config --> F["PDF Generation\n(appearance, settings)"]
    Config --> G["API Behavior\n(limits, security)"]
```

Sources:
- [app/Http/Middleware/QueryLogging.php:34-91]()
- [app/Http/Controllers/BaseController.php:195-235]()
- [app/Models/Client.php:458-475]()

## Company Settings vs Client Settings

Client settings can override company settings for specific clients. This allows for client-specific customization while maintaining company-wide defaults.

### Relationship between settings

```mermaid
flowchart LR
    A["CompanySettings"] --> B["Default values for all clients"]
    B --> C["ClientSettings"]
    C --> D["Client-specific overrides"]
    
    E["Company Entity"] --> |"has"| A
    F["Client Entity"] --> |"has"| C
```

Sources:
- [app/DataMapper/CompanySettings.php:20-50]()
- [app/DataMapper/ClientSettings.php:1-22]()
- [app/Models/Client.php:458-470]()

## Configuration and the Truth Source Pattern

Invoice Ninja implements a "Truth Source" pattern for accessing configuration, which helps maintain consistency and reduce redundant database queries.

```mermaid
flowchart TD
    subgraph "Application Code"
        A["Controllers"] --> TS
        B["Services"] --> TS
        C["Models"] --> TS
    end
    
    subgraph "TruthSource"
        TS["TruthSource Class"] --> User
        TS --> Company
        TS --> CompanyUser
        TS --> CompanyToken
    end
    
    User["User Entity"]
    Company["Company Entity\n(with settings)"]
    CompanyUser["CompanyUser Entity"]
    CompanyToken["CompanyToken Entity"]
```

Sources:
- [app/Http/Controllers/Auth/LoginController.php:398-416]()
- [app/Models/User.php:227-272]()

## Multi-Database Configuration

The system supports running with multiple databases through the `MultiDB` feature, which is configured in the `database.php` configuration file.

```mermaid
flowchart LR
    A["Request"] --> B["MultiDB Middleware"]
    B --> C{"Multi-DB Enabled?"}
    C -->|Yes| D["Determine DB from domain"]
    C -->|No| E["Use default connection"]
    D --> F["Switch connection"]
    E --> F
    F --> G["Continue request"]
```

Sources:
- [config/ninja.php:63-66]()
- [config/database.php:16-17]()
- [app/Http/Controllers/Auth/LoginController.php:278-297]()

## Developer Integration Points

For developers extending Invoice Ninja, there are several key integration points with the configuration system:

1. **Environment Variables**: Add custom environment variables for your module
2. **Config Files**: Extend existing config files or add new ones
3. **Company Settings**: Add fields to the `CompanySettings` class
4. **Client Settings**: Add fields to the `ClientSettings` class
5. **Settings Validation**: Extend the validation rules

Sources:
- [app/Http/Requests/Company/UpdateCompanyRequest.php:57-90]()
- [app/DataMapper/CompanySettings.php:531-719]()

## Related Documentation

- For detailed information about user authentication settings, see [Authentication System](#3.4)
- For client-specific settings management, see [Client Management](#4.1)
- For payment gateway configuration, see [Payment System](#5.1)

---

# Page: Database Models

# Database Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/DataMapper/ClientSettings.php](app/DataMapper/ClientSettings.php)
- [app/DataMapper/CompanySettings.php](app/DataMapper/CompanySettings.php)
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
- [app/Models/Client.php](app/Models/Client.php)
- [app/Models/Company.php](app/Models/Company.php)
- [app/Models/CompanyUser.php](app/Models/CompanyUser.php)
- [app/Models/Credit.php](app/Models/Credit.php)
- [app/Models/Expense.php](app/Models/Expense.php)
- [app/Models/GroupSetting.php](app/Models/GroupSetting.php)
- [app/Models/Invoice.php](app/Models/Invoice.php)
- [app/Models/Payment.php](app/Models/Payment.php)
- [app/Models/Product.php](app/Models/Product.php)
- [app/Models/PurchaseOrder.php](app/Models/PurchaseOrder.php)
- [app/Models/Quote.php](app/Models/Quote.php)
- [app/Models/RecurringInvoice.php](app/Models/RecurringInvoice.php)
- [app/Models/RecurringQuote.php](app/Models/RecurringQuote.php)
- [app/Models/Task.php](app/Models/Task.php)
- [app/Models/User.php](app/Models/User.php)
- [app/Policies/BankTransactionPolicy.php](app/Policies/BankTransactionPolicy.php)
- [app/Transformers/AccountTransformer.php](app/Transformers/AccountTransformer.php)
- [app/Transformers/CompanyTransformer.php](app/Transformers/CompanyTransformer.php)
- [app/Transformers/CompanyUserTransformer.php](app/Transformers/CompanyUserTransformer.php)
- [app/Transformers/CreditTransformer.php](app/Transformers/CreditTransformer.php)
- [app/Transformers/ExpenseTransformer.php](app/Transformers/ExpenseTransformer.php)
- [app/Transformers/InvoiceTransformer.php](app/Transformers/InvoiceTransformer.php)
- [app/Transformers/PaymentTransformer.php](app/Transformers/PaymentTransformer.php)
- [app/Transformers/ProductTransformer.php](app/Transformers/ProductTransformer.php)
- [app/Transformers/PurchaseOrderTransformer.php](app/Transformers/PurchaseOrderTransformer.php)
- [app/Transformers/QuoteTransformer.php](app/Transformers/QuoteTransformer.php)
- [app/Transformers/RecurringInvoiceTransformer.php](app/Transformers/RecurringInvoiceTransformer.php)
- [app/Transformers/RecurringQuoteTransformer.php](app/Transformers/RecurringQuoteTransformer.php)
- [app/Transformers/UserTransformer.php](app/Transformers/UserTransformer.php)
- [database/migrations/2014_10_13_000000_create_users_table.php](database/migrations/2014_10_13_000000_create_users_table.php)
- [database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php](database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php)
- [resources/views/index/index.blade.php](resources/views/index/index.blade.php)
- [tests/Feature/ClientModelTest.php](tests/Feature/ClientModelTest.php)
- [tests/Integration/CompanyLedgerTest.php](tests/Integration/CompanyLedgerTest.php)
- [tests/MockAccountData.php](tests/MockAccountData.php)
- [tests/Unit/CompareObjectTest.php](tests/Unit/CompareObjectTest.php)
- [tests/Unit/GroupTest.php](tests/Unit/GroupTest.php)
- [tests/Unit/PermissionsTest.php](tests/Unit/PermissionsTest.php)

</details>



This page documents the database structure, models, relationships, and data flow within the Invoice Ninja application. The database architecture follows Laravel's Eloquent ORM pattern, with models representing database tables and their relationships to each other.

For information about the configuration system that determines application behavior, see [Configuration System](#3.1).

## Core Database Architecture

The Invoice Ninja database is built around a multi-tenant architecture where an `Account` can have multiple `Company` entities, and users can belong to multiple companies with different permissions. This architecture supports both the self-hosted version and the SaaS version of the application.

```mermaid
graph TD
    subgraph "Multi-Tenant Architecture"
        Account["Account"]
        Company["Company"]
        CompanyUser["CompanyUser"]
        User["User"]
        
        Account -->|"has many"| Company
        Company <-->|"many-to-many"| User
        CompanyUser -->|"belongs to"| Company
        CompanyUser -->|"belongs to"| User
        
        Client["Client"]
        Company -->|"has many"| Client
        Client -->|"has many"| ClientContact["ClientContact"]
    end
    
    subgraph "Business Documents"
        Invoice["Invoice"]
        RecurringInvoice["RecurringInvoice"]
        Quote["Quote"]
        Credit["Credit"]
        Payment["Payment"]
        Task["Task"]
        Expense["Expense"]
        
        Client -->|"has many"| Invoice
        Client -->|"has many"| Quote
        Client -->|"has many"| Credit
        Client -->|"has many"| RecurringInvoice
        Client -->|"has many"| Payment
    end
    
    subgraph "Settings & Configuration"
        CompanySettings["CompanySettings (object)"]
        ClientSettings["ClientSettings (object)"]
        GroupSettings["GroupSetting"]
        
        Company -->|"has"| CompanySettings
        Client -->|"has"| ClientSettings
        Client -.->|"may have"| GroupSettings
    end
```

Sources:
- [app/Models/Company.php:465-473](app/Models/Company.php:465-473)
- [app/Models/User.php:213-216](app/Models/User.php:213-216)
- [app/Models/User.php:249-252](app/Models/User.php:249-252)
- [app/Models/Client.php:342-345](app/Models/Client.php:342-345)
- [database/migrations/2014_10_13_000000_create_users_table.php:106-137](database/migrations/2014_10_13_000000_create_users_table.php:106-137)
- [database/migrations/2014_10_13_000000_create_users_table.php:139-199](database/migrations/2014_10_13_000000_create_users_table.php:139-199)

## Primary Models

### Account and Company

The `Account` model is the top-level entity in the system. An account can have multiple companies, and one company is designated as the default company for the account.

The `Company` model represents a business entity within an account. It stores company information, settings, and acts as the container for all business data including clients, invoices, and payments.

Key Company attributes:
- Settings (stored as JSON in the `settings` column)
- Tax configuration
- Email settings
- Portal configuration

Sources:
- [app/Models/Company.php:30-234](app/Models/Company.php:30-234)
- [database/migrations/2014_10_13_000000_create_users_table.php:106-137](database/migrations/2014_10_13_000000_create_users_table.php:106-137)

### User and Authentication

The `User` model manages user accounts across multiple companies. A user can belong to multiple companies with different permission levels, which is managed through the `CompanyUser` pivot model.

```mermaid
classDiagram
    class User {
        +id
        +account_id
        +email
        +first_name
        +last_name
        +password
        +oauth_user_id
        +oauth_provider_id
        +google_2fa_secret
        +setCompany(Company)
        +getCompany(): Company
        +companyId(): int
    }
    
    class CompanyUser {
        +id
        +user_id
        +company_id
        +permissions: string
        +settings: object
        +is_owner: bool
        +is_admin: bool
    }
    
    class CompanyToken {
        +id
        +user_id
        +company_id
        +token: string
        +name
        +is_system: bool
    }
    
    User "1" --o "many" CompanyUser : has
    User "1" --o "many" CompanyToken : has
    CompanyUser "1" -- "1" Company : belongs to
    CompanyToken "1" -- "1" Company : belongs to
```

Authentication is primarily token-based, using `CompanyToken` entries for API authentication. The system utilizes both traditional authentication and OAuth providers (Google, Microsoft, Apple).

Sources:
- [app/Models/User.php:117-216](app/Models/User.php:117-216)
- [app/Models/User.php:223-242](app/Models/User.php:223-242)
- [app/Http/Controllers/Auth/LoginController.php:95-176](app/Http/Controllers/Auth/LoginController.php:95-176)
- [app/Models/User.php:249-285](app/Models/User.php:249-285)

### Clients and Contacts

The `Client` model represents customers in the system:

```mermaid
classDiagram
    class Client {
        +id
        +company_id
        +user_id
        +name
        +balance
        +credit_balance
        +paid_to_date
        +settings: object
        +group_settings: object
        +getSetting(string): mixed
        +getSettingEntity(string)
        +getMergedSettings(): object
    }
    
    class ClientContact {
        +id
        +client_id
        +first_name
        +last_name
        +email
        +phone
        +is_primary: bool
    }
    
    class Company {
        +id
        +settings: object
    }
    
    class GroupSetting {
        +id
        +settings: object
    }
    
    Client "1" --o "many" ClientContact : has
    Client "*" -- "1" Company : belongs to
    Client "many" -- "0..1" GroupSetting : may have
```

Clients have a sophisticated settings system that cascades from Company settings to Group settings to Client-specific settings. This allows for customizing client behavior while inheriting default settings.

Sources:
- [app/Models/Client.php:118-227](app/Models/Client.php:118-227)
- [app/Models/Client.php:362-370](app/Models/Client.php:362-370)
- [app/Models/Client.php:504-553](app/Models/Client.php:504-553)
- [app/DataMapper/ClientSettings.php:1-73](app/DataMapper/ClientSettings.php:1-73)

### Document Models (Invoices, Quotes, Credits)

The primary document models follow a similar pattern, with `Invoice`, `Quote`, `Credit`, and `RecurringInvoice` sharing many traits and behaviors:

```mermaid
graph TD
    subgraph "Core Document Models"
        Invoice["Invoice"]
        Quote["Quote"]
        Credit["Credit"]
        RecurringInvoice["RecurringInvoice"]
    end
    
    subgraph "Common Attributes"
        LineItems["line_items: JSON"]
        Status["status_id: integer"]
        Date["date: date"]
        DueDate["due_date: date"]
        Number["number: string"]
        Total["amount: float"]
        Balance["balance: float"]
        TaxRates["tax_rate1, tax_rate2, tax_rate3"]
    end
    
    subgraph "Related Models"
        Client["Client"]
        User["User"]
        Company["Company"]
        Invitation["Invitations (Invoice/Quote/etc)"]
        Document["Documents (Attachments)"]
        Payment["Payment"]
    end
    
    Invoice --> LineItems
    Quote --> LineItems
    Credit --> LineItems
    RecurringInvoice --> LineItems
    
    Invoice --> Status
    Quote --> Status
    Credit --> Status
    RecurringInvoice --> Status
    
    Invoice -.->|"belongs to"| Client
    Quote -.->|"belongs to"| Client
    Credit -.->|"belongs to"| Client
    RecurringInvoice -.->|"belongs to"| Client
    
    Invoice -.->|"has many"| Invitation
    Quote -.->|"has many"| Invitation
    Credit -.->|"has many"| Invitation
    RecurringInvoice -.->|"has many"| Invitation
    
    Invoice -.->|"morph to many"| Payment
    
    Invoice -.->|"morph many"| Document
    Quote -.->|"morph many"| Document
    Credit -.->|"morph many"| Document
    RecurringInvoice -.->|"morph many"| Document
```

Key features of document models:
- Line items stored as JSON
- Status tracking (draft, sent, paid, etc.)
- Polymorphic relationships for documents (attachments)
- Invitation system for sharing with clients

Sources:
- [app/Models/Invoice.php:140-240](app/Models/Invoice.php:140-240)
- [app/Models/Invoice.php:298-435](app/Models/Invoice.php:298-435)
- [app/Models/RecurringInvoice.php:129-250](app/Models/RecurringInvoice.php:129-250)
- [app/Models/Quote.php:30-130](app/Models/Quote.php:30-130)
- [app/Models/Credit.php:30-130](app/Models/Credit.php:30-130)

### Payments and Financial Records

The `Payment` model tracks financial transactions that can be applied to invoices, credits, and other documents using a polymorphic relationship:

```mermaid
classDiagram
    class Payment {
        +id
        +client_id
        +company_id
        +amount
        +applied
        +refunded
        +transaction_reference
        +paymentable: morphToMany
    }
    
    class Invoice {
        +id
        +client_id
        +balance
        +payments(): morphToMany
    }
    
    class Credit {
        +id
        +client_id
        +balance
        +payments(): morphToMany
    }
    
    Payment "many" --o "many" Invoice : applied to
    Payment "many" --o "many" Credit : applied to
```

Sources:
- [app/Models/Payment.php:25-69](app/Models/Payment.php:25-69)
- [app/Models/Invoice.php:363-366](app/Models/Invoice.php:363-366)

## Settings Management

The system uses a sophisticated settings management approach where settings are stored as JSON objects at different levels:

```mermaid
flowchart TD
    CompanySettings["CompanySettings (Default)"]
    GroupSettings["GroupSettings (Optional)"]
    ClientSettings["ClientSettings (Override)"]
    
    CompanySettings -->|"cascade to"| GroupSettings
    GroupSettings -->|"cascade to"| ClientSettings
    
    subgraph "Settings Access"
        Client["Client.getSetting(key)"]
        
        Client -->|"Check client settings"| A{"Has setting?"}
        A -->|"Yes"| B["Return client setting"]
        A -->|"No"| C{"Has group setting?"}
        C -->|"Yes"| D["Return group setting"]
        C -->|"No"| E{"Has company setting?"}
        E -->|"Yes"| F["Return company setting"]
        E -->|"No"| G["Return default value"]
    end
```

The `CompanySettings` class defines all available settings and their default values. Settings include items like email templates, invoice design, payment terms, and tax configurations.

Sources:
- [app/DataMapper/CompanySettings.php:20-788](app/DataMapper/CompanySettings.php:20-788)
- [app/Models/Client.php:504-553](app/Models/Client.php:504-553)
- [app/DataMapper/ClientSettings.php:1-73](app/DataMapper/ClientSettings.php:1-73)

## Additional Models

### Task and Project Models

The system includes `Task` and `Project` models for tracking billable work:

```mermaid
classDiagram
    class Task {
        +id
        +client_id
        +company_id
        +project_id
        +time_log: JSON
        +rate: float
        +status_id
        +description
        +is_running: bool
        +calculateDuration()
    }
    
    class Project {
        +id
        +client_id
        +company_id
        +name
        +tasks(): hasMany
    }
    
    class TaskStatus {
        +id
        +company_id
        +name
        +color
        +sort_order
    }
    
    Task "many" -- "0..1" Project : belongs to
    Task "many" -- "1" TaskStatus : has status
    Project "many" -- "1" Client : belongs to
```

Sources:
- [app/Models/Task.php:20-54](app/Models/Task.php:20-54)

### Expense and RecurringExpense Models

The system tracks business expenses with the ability to bill them to clients:

```mermaid
classDiagram
    class Expense {
        +id
        +client_id
        +company_id
        +vendor_id
        +amount
        +exchange_rate
        +foreign_amount
        +should_be_invoiced: bool
        +invoice_id
    }
    
    class RecurringExpense {
        +id
        +client_id
        +company_id
        +frequency_id
        +next_send_date
        +remaining_cycles
    }
    
    class ExpenseCategory {
        +id
        +company_id
        +name
    }
    
    Expense "many" -- "0..1" ExpenseCategory : belongs to
    RecurringExpense "many" -- "0..1" ExpenseCategory : belongs to
    Expense "many" -- "0..1" Invoice : may be billed to
```

Sources:
- [app/Models/Expense.php:19-28](app/Models/Expense.php:19-28)

## Common Model Traits

Most models in the system use several common traits:

1. **MakesHash** - Provides hashing functionality for obfuscating IDs in API responses
2. **SoftDeletes** - Adds soft delete capability instead of permanent deletion
3. **Filterable** - Adds query filtering capabilities
4. **Searchable** - Laravel Scout integration for search functionality

Sources:
- [app/Models/Invoice.php:142-149](app/Models/Invoice.php:142-149)
- [app/Models/Client.php:120-128](app/Models/Client.php:120-128)
- [app/Models/User.php:118-127](app/Models/User.php:118-127)

## Database Migrations

The initial database schema is established in the migration files. The core tables are created in the `create_users_table.php` migration which, despite its name, creates many fundamental tables:

- `countries`
- `languages`
- `timezones`
- `currencies` 
- `payment_types`
- `industries`
- `sizes`
- `gateways`
- `accounts`
- `companies`
- `users`
- `clients`

Sources:
- [database/migrations/2014_10_13_000000_create_users_table.php:23-198](database/migrations/2014_10_13_000000_create_users_table.php:23-198)

## Entity-Relationship Diagram

This diagram shows the core entity relationships in the database:

```mermaid
erDiagram
    Account ||--o{ Company : has
    Company ||--o{ Client : has
    Company ||--o{ User : "belongs to many"
    User ||--o{ CompanyUser : has
    CompanyUser }o--|| Company : "belongs to"
    
    Client ||--o{ Invoice : has
    Client ||--o{ Quote : has
    Client ||--o{ Credit : has
    Client ||--o{ RecurringInvoice : has
    Client ||--o{ ClientContact : has
    
    Invoice ||--o{ InvoiceInvitation : has
    Quote ||--o{ QuoteInvitation : has
    Credit ||--o{ CreditInvitation : has
    RecurringInvoice ||--o{ RecurringInvoiceInvitation : has
    
    Payment }o--o{ Invoice : "applied to"
    
    Client }o--o| GroupSetting : "may have"
    
    Company ||--o{ Product : has
    Company ||--o{ TaxRate : has
    Company ||--o{ Task : has
    Company ||--o{ Expense : has
```

Sources:
- [app/Models/Company.php:298-394](app/Models/Company.php:298-394)
- [app/Models/Client.php:342-423](app/Models/Client.php:342-423)
- [app/Models/Invoice.php:298-435](app/Models/Invoice.php:298-435)
- [app/Models/User.php:213-252](app/Models/User.php:213-252)
- [tests/MockAccountData.php:203-696](tests/MockAccountData.php:203-696)

## Database Query Optimization

The system includes query logging middleware that monitors database performance. This is used in hosted environments to detect potentially problematic queries and improve system performance.

Key performance considerations:
- Eager loading relationships to avoid N+1 issues
- Scoping queries appropriately for multi-tenant isolation
- Tracking query counts and execution times

Sources:
- [app/Http/Middleware/QueryLogging.php:34-94](app/Http/Middleware/QueryLogging.php:34-94)
- [app/Http/Controllers/BaseController.php:332-533](app/Http/Controllers/BaseController.php:332-533)

## Database Transformers

The system uses transformer classes to convert database models into API responses:

```mermaid
flowchart TD
    Model["Eloquent Model"]
    Transformer["EntityTransformer"]
    APIResponse["JSON API Response"]
    
    Model -->|"transform()"| Transformer
    Transformer -->|"include relationships"| Transformer
    Transformer -->|"format data"| APIResponse
    
    subgraph "Key Transformers"
        CompanyTransformer["CompanyTransformer"]
        InvoiceTransformer["InvoiceTransformer"]
        ClientTransformer["ClientTransformer"]
        UserTransformer["UserTransformer"]
    end
```

These transformers handle converting model attributes to API-friendly formats, including relationship management and data obfuscation.

Sources:
- [app/Transformers/CompanyTransformer.php:56-227](app/Transformers/CompanyTransformer.php:56-227)
- [app/Transformers/InvoiceTransformer.php:25-50](app/Transformers/InvoiceTransformer.php:25-50)
- [app/Http/Controllers/BaseController.php:195-225](app/Http/Controllers/BaseController.php:195-225)

---

# Page: API Controllers

# API Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION.txt](VERSION.txt)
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
- [app/Repositories/InvoiceRepository.php](app/Repositories/InvoiceRepository.php)
- [app/Services/Credit/CreditService.php](app/Services/Credit/CreditService.php)
- [app/Services/Credit/MarkSent.php](app/Services/Credit/MarkSent.php)
- [app/Services/PurchaseOrder/MarkSent.php](app/Services/PurchaseOrder/MarkSent.php)
- [app/Services/Quote/MarkSent.php](app/Services/Quote/MarkSent.php)
- [app/Services/Quote/QuoteService.php](app/Services/Quote/QuoteService.php)
- [app/Services/Recurring/RecurringService.php](app/Services/Recurring/RecurringService.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/database.php](config/database.php)
- [config/filesystems.php](config/filesystems.php)
- [config/hashing.php](config/hashing.php)
- [config/ninja.php](config/ninja.php)
- [routes/api.php](routes/api.php)
- [routes/web.php](routes/web.php)

</details>



## Purpose and Scope

This page documents the API controllers in the Invoice Ninja codebase. API controllers are responsible for handling HTTP requests to the API endpoints, processing them, and returning appropriate responses. They serve as the entry point for all API interactions and implement RESTful principles for managing resources like invoices, quotes, payments, and more.

For information about API routes and configuration, see [Backend Core](#3). For details about the database models these controllers interact with, see [Database Models](#3.2).

## Architecture Overview

API controllers in Invoice Ninja follow a consistent architectural pattern based on Laravel's controller structure with additional patterns specific to the application.

```mermaid
graph TD
    A["API Routes"] --> B["Middleware"]
    B --> C["API Controllers"]
    C --> D["Repositories"]
    D --> E["Models"]
    C --> F["Services"]
    F --> D
    C --> G["Transformers"]
    G --> H["API Response"]
```

Sources: [routes/api.php:1-139](), [app/Http/Controllers/InvoiceController.php:1-77]()

### Controller Hierarchy and Common Traits

All API controllers extend the `BaseController` class and typically use the following traits:
- `MakesHash` - For encoding/decoding IDs
- `SavesDocuments` - For document management functionality

```mermaid
classDiagram
    BaseController <|-- InvoiceController
    BaseController <|-- QuoteController
    BaseController <|-- CreditController
    BaseController <|-- PaymentController
    BaseController <|-- PurchaseOrderController
    BaseController <|-- RecurringInvoiceController
    BaseController <|-- ProductController
    
    class BaseController {
        +__construct()
        #listResponse()
        #itemResponse()
    }
    
    class InvoiceController {
        #entity_type: String
        #entity_transformer: String
        +__construct(InvoiceRepository)
        +index(InvoiceFilters)
        +create(CreateInvoiceRequest)
        +store(StoreInvoiceRequest)
        +show(ShowInvoiceRequest, Invoice)
        +edit(EditInvoiceRequest, Invoice)
        +update(UpdateInvoiceRequest, Invoice)
        +destroy(DestroyInvoiceRequest, Invoice)
        +bulk(BulkInvoiceRequest)
    }
```

Sources: [app/Http/Controllers/InvoiceController.php:53-56](), [app/Http/Controllers/QuoteController.php:53-57](), [app/Http/Controllers/CreditController.php:50-53]()

## Request Handling Flow

A typical API request follows this flow through the application:

```mermaid
sequenceDiagram
    participant Client
    participant Routes as API Routes
    participant Middleware
    participant Controller
    participant Repository
    participant Service
    participant Model
    participant Transformer
    
    Client->>Routes: HTTP Request
    Routes->>Middleware: Route to Controller
    Middleware->>Controller: Authenticated Request
    
    alt GET Collection
        Controller->>Repository: filter(Filters)
        Repository->>Model: query()
        Model-->>Repository: Collection
        Repository-->>Controller: Collection
        Controller->>Transformer: transform(Collection)
        Transformer-->>Controller: Transformed Data
    else GET Single Resource
        Controller->>Repository: show(id)
        Repository->>Model: find(id)
        Model-->>Repository: Instance
        Repository-->>Controller: Instance
        Controller->>Transformer: transform(Instance)
        Transformer-->>Controller: Transformed Data
    else POST/PUT Resource
        Controller->>Repository: save(data)
        Repository->>Model: save()
        Model-->>Repository: Instance
        Repository-->>Controller: Instance
        Controller->>Service: process(Instance)
        Service-->>Controller: Processed Instance
        Controller->>Transformer: transform(Instance)
        Transformer-->>Controller: Transformed Data
    end
    
    Controller-->>Client: JSON Response
```

Sources: [app/Http/Controllers/InvoiceController.php:117-124](), [app/Http/Controllers/InvoiceController.php:224-251](), [app/Repositories/InvoiceRepository.php:33-36]()

## API Middleware Stack

API requests in Invoice Ninja pass through several middleware layers before reaching the controllers:

```mermaid
graph LR
    Request --> A["throttle:api"] --> B["api_secret_check"] --> C["api_db"] --> D["token_auth"] --> E["locale"] --> Controller
```

Sources: [routes/api.php:130-140]()

## Core API Controllers

The system includes numerous API controllers for different entities. Here are the most important ones:

| Controller | Purpose | Entity | Key Operations |
|------------|---------|--------|----------------|
| InvoiceController | Manages invoices | Invoice | create, send, mark paid, apply payments |
| QuoteController | Manages quotes | Quote | create, send, convert to invoice, approve |
| CreditController | Manages credits | Credit | create, apply to invoices |
| PaymentController | Manages payments | Payment | record, refund, apply to invoices |
| PurchaseOrderController | Manages purchase orders | PurchaseOrder | create, send, mark accepted |
| RecurringInvoiceController | Manages recurring invoices | RecurringInvoice | create, start, stop |
| ProductController | Manages products catalog | Product | create, update inventory |

Sources: [routes/api.php:178-290](), [routes/api.php:270-328](), [routes/api.php:220-328](), [routes/api.php:315-320]()

### Controller Method Structure

Each controller typically implements these RESTful methods:

- `index()` - List resources (GET /resource)
- `create()` - Return form for creating resource (GET /resource/create)
- `store()` - Store new resource (POST /resource)
- `show()` - Display specific resource (GET /resource/{id})
- `edit()` - Return form for editing resource (GET /resource/{id}/edit)
- `update()` - Update resource (PUT/PATCH /resource/{id})
- `destroy()` - Delete resource (DELETE /resource/{id})
- `bulk()` - Perform operations on multiple resources (POST /resource/bulk)

Additionally, specialized methods exist for specific entity operations.

Sources: [app/Http/Controllers/InvoiceController.php:117-124](), [app/Http/Controllers/InvoiceController.php:164-180](), [app/Http/Controllers/InvoiceController.php:224-251]()

## Request-Response Pattern

### Request Validation

Each controller action has a corresponding request class that handles validation:

```mermaid
graph TD
    A["InvoiceController::store()"] --> B["StoreInvoiceRequest"]
    B --> C["ValidationRules"]
    C --> D["Validated Request Data"]
    D --> A
```

Sources: [app/Http/Controllers/InvoiceController.php:224-227]()

### Response Transformation

Responses are transformed through entity-specific transformers:

```mermaid
graph TD
    A["Controller"] --> B["Raw Entity Data"]
    B --> C["EntityTransformer"]
    C --> D["Standardized JSON Response"]
```

Sources: [app/Http/Controllers/InvoiceController.php:59-60](), [app/Http/Controllers/QuoteController.php:60-61]()

## Controller-Service-Repository Pattern

Invoice Ninja implements a layered architecture with controllers delegating to services and repositories:

```mermaid
graph TD
    A["InvoiceController"] -->|"uses"| B["InvoiceRepository"]
    A -->|"uses"| C["InvoiceService"]
    B -->|"performs CRUD on"| D["Invoice Model"]
    C -->|"implements business logic"| E["Invoice Operations"]
    C -->|"uses"| B
```

Sources: [app/Http/Controllers/InvoiceController.php:72-76](), [app/Http/Controllers/InvoiceController.php:230-236](), [app/Repositories/InvoiceRepository.php:33-36]()

### Example: Creating an Invoice

The controller delegates to the repository and service:

```mermaid
sequenceDiagram
    participant Controller as InvoiceController
    participant Repository as InvoiceRepository
    participant Service as InvoiceService
    participant Model as Invoice
    
    Controller->>Repository: save(request_data, new_invoice)
    Repository->>Model: save()
    Model-->>Repository: saved_invoice
    Repository-->>Controller: saved_invoice
    Controller->>Service: fillDefaults()
    Service->>Service: triggeredActions()
    Service->>Service: adjustInventory()
    Service->>Service: save()
    Service-->>Controller: processed_invoice
```

Sources: [app/Http/Controllers/InvoiceController.php:230-236](), [app/Services/Quote/QuoteService.php:186-211]()

## Common Controller Operations

### CRUD Operations

Standard CRUD operations are implemented across all controllers with consistent patterns.

### Bulk Operations

Controllers support bulk operations for performing actions on multiple resources:

```php
public function bulk(BulkInvoiceRequest $request)
{
    $action = $request->input('action');
    $ids = $request->input('ids');
    
    // Process bulk action based on $action type
    // (bulk_download, download, bulk_print, etc.)
}
```

Sources: [app/Http/Controllers/InvoiceController.php:494-588]()

### PDF Generation

Controllers handle PDF generation through services:

```mermaid
flowchart TD
    A["Controller"] --> B["PDF Generation Request"]
    B --> C["GetEntityPdf Service"]
    C --> D["PdfMaker"]
    D --> E["PDF File"]
    E --> F["Download or Email Response"]
```

Sources: [app/Http/Controllers/InvoiceController.php:529-548]()

### Email Sending

Controllers can trigger email sending:

```mermaid
flowchart TD
    A["Controller Bulk Action"] --> B["Email Request"]
    B --> C["SendEmail Service"]
    C --> D["Mailer Job"]
    D --> E["Email Sent"]
```

Sources: [app/Services/Quote/QuoteService.php:93-97](), [app/Services/Credit/CreditService.php:82-86]()

## Event System

Controllers dispatch events when significant actions occur:

```mermaid
flowchart TD
    A["Controller Action"] --> B["Database Operation"]
    B --> C["Event Dispatch"]
    C --> D["Event Listeners"]
    D --> E["Webhooks"]
    D --> F["Notifications"]
    D --> G["Other System Actions"]
```

Examples of events:
- `InvoiceWasCreated`
- `InvoiceWasUpdated`
- `QuoteWasApproved`
- `PaymentWasCreated`

Sources: [app/Http/Controllers/InvoiceController.php:238](), [app/Http/Controllers/InvoiceController.php:430](), [app/Services/Quote/QuoteService.php:144]()

## API Documentation

Controllers use OpenAPI annotations for documentation:

```php
/**
 * @OA\Get(
 *      path="/api/v1/invoices",
 *      operationId="getInvoices",
 *      tags={"invoices"},
 *      summary="Gets a list of invoices",
 *      description="Lists invoices, search and filters allow fine grained lists to be generated.",
 *      @OA\Parameter(ref="#/components/parameters/X-API-TOKEN"),
 *      @OA\Response(
 *          response=200,
 *          description="A list of invoices",
 *          @OA\JsonContent(ref="#/components/schemas/Invoice"),
 *       ),
 *     )
 */
public function index(InvoiceFilters $filters)
{
    // Implementation
}
```

Sources: [app/Http/Controllers/InvoiceController.php:86-116](), [app/Http/Controllers/QuoteController.php:89-119]()

## API Routes

API routes are defined in `routes/api.php` and are grouped by middleware for security:

```php
Route::group(['middleware' => ['throttle:api', 'api_db', 'token_auth', 'locale'], 'prefix' => 'api/v1', 'as' => 'api.'], function () {
    Route::resource('invoices', InvoiceController::class);
    Route::resource('quotes', QuoteController::class);
    // Other routes...
});
```

Sources: [routes/api.php:140-178](), [routes/api.php:178-328]()

## Advanced Controller Features

### Specialized Entity Actions

Controllers implement specialized actions for their entities:

```mermaid
flowchart TD
    subgraph "InvoiceController"
        A["markSent"] --> B["Updates status"]
        C["markPaid"] --> D["Records payment"]
        E["convertQuote"] --> F["Creates invoice from quote"]
    end
    
    subgraph "QuoteController"
        G["approve"] --> H["Changes status & optionally converts"]
        I["convert"] --> J["Creates invoice"]
    end
    
    subgraph "PaymentController"
        K["refund"] --> L["Creates refund transaction"]
        M["apply"] --> N["Applies to invoices"]
    end
```

Sources: [app/Services/Quote/QuoteService.php:127-146](), [app/Services/Credit/CreditService.php:111-159]()

### Custom Response Formatting

Controllers use transformers to standardize response formats:

```php
protected $entity_transformer = InvoiceTransformer::class;

public function index(InvoiceFilters $filters)
{
    $invoices = Invoice::filter($filters);
    return $this->listResponse($invoices);
}

public function show(ShowInvoiceRequest $request, Invoice $invoice)
{
    return $this->itemResponse($invoice);
}
```

Sources: [app/Http/Controllers/InvoiceController.php:59-60](), [app/Http/Controllers/InvoiceController.php:117-124](), [app/Http/Controllers/InvoiceController.php:303-306]()

## Summary

API controllers in Invoice Ninja serve as the primary interface between clients and the application's business logic. They follow RESTful design principles, implement robust authentication and validation, and leverage services and repositories for clean separation of concerns. The controller layer provides a comprehensive API for managing all aspects of the invoicing system.

Sources: [config/ninja.php:1-267](), [routes/api.php:1-597](), [app/Http/Controllers/InvoiceController.php:1-77]()

---

# Page: Event System and Activity Logging

# Event System and Activity Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_ide_helper_custom.php](_ide_helper_custom.php)
- [app/Casts/ClientSyncCast.php](app/Casts/ClientSyncCast.php)
- [app/Casts/InvoiceSyncCast.php](app/Casts/InvoiceSyncCast.php)
- [app/Casts/PaymentSyncCast.php](app/Casts/PaymentSyncCast.php)
- [app/Casts/ProductSyncCast.php](app/Casts/ProductSyncCast.php)
- [app/DataMapper/Settings/SettingsData.php](app/DataMapper/Settings/SettingsData.php)
- [app/Http/Controllers/ActivityController.php](app/Http/Controllers/ActivityController.php)
- [app/Http/Controllers/VendorPortal/DocumentController.php](app/Http/Controllers/VendorPortal/DocumentController.php)
- [app/Jobs/Mail/NinjaMailerJob.php](app/Jobs/Mail/NinjaMailerJob.php)
- [app/Jobs/Mail/NinjaMailerObject.php](app/Jobs/Mail/NinjaMailerObject.php)
- [app/Models/Account.php](app/Models/Account.php)
- [app/Models/Activity.php](app/Models/Activity.php)
- [app/Models/Backup.php](app/Models/Backup.php)
- [app/Models/StaticModel.php](app/Models/StaticModel.php)
- [app/Providers/AppServiceProvider.php](app/Providers/AppServiceProvider.php)
- [app/Providers/EventServiceProvider.php](app/Providers/EventServiceProvider.php)
- [app/Services/Email/AdminEmail.php](app/Services/Email/AdminEmail.php)
- [app/Services/Email/Email.php](app/Services/Email/Email.php)
- [app/Services/Email/EmailDefaults.php](app/Services/Email/EmailDefaults.php)
- [app/Services/Email/EmailMailable.php](app/Services/Email/EmailMailable.php)
- [app/Services/Email/EmailObject.php](app/Services/Email/EmailObject.php)
- [app/Services/Quickbooks/Models/QbProduct.php](app/Services/Quickbooks/Models/QbProduct.php)
- [app/Transformers/ActivityTransformer.php](app/Transformers/ActivityTransformer.php)
- [config/services.php](config/services.php)
- [database/migrations/2023_04_27_045639_add_kmher_language.php](database/migrations/2023_04_27_045639_add_kmher_language.php)
- [resources/views/portal/ninja2020/components/entity-documents.blade.php](resources/views/portal/ninja2020/components/entity-documents.blade.php)
- [resources/views/portal/ninja2020/documents/vendor_show.blade.php](resources/views/portal/ninja2020/documents/vendor_show.blade.php)

</details>



This page documents the event system and activity logging mechanisms in Invoice Ninja. The event system enables decoupled communication between different parts of the application, while the activity logging system records important user and system actions for auditing and historical purposes.

For more information about general system architecture, see [Architecture](#1.1).

## Overview

Invoice Ninja implements a comprehensive event system built on Laravel's event broadcasting framework, coupled with a detailed activity logging system. This combination allows the application to track and respond to important actions, maintain audit trails, and provide users with a history of changes across the system.

```mermaid
flowchart TD
    subgraph "Event System"
        Event["Event Classes\n(InvoiceWasCreated, PaymentWasCreated, etc.)"]
        Listener["Event Listeners\n(CreateInvoiceActivity, PaymentEmailedActivity, etc.)"]
        Dispatcher["Event Dispatcher"]
    end

    subgraph "Activity Logging"
        ActivityModel["Activity Model\n(Types, Relations)"]
        Backup["Backup Model\n(Historical Data)"]
        ActivityLogging["ActivityController\n(Display and Management)"]
    end

    subgraph "User Interface"
        AdminUI["Admin Interface\nActivity Timeline"]
        ClientPortal["Client Portal\nActivity History"]
    end

    Action["System Action\n(Create Invoice, Send Email, etc.)"] --> Dispatcher
    Dispatcher --> Event
    Event --> Listener
    Listener --> ActivityModel
    ActivityModel --> Backup
    ActivityModel --> AdminUI
    ActivityModel --> ClientPortal
```

Sources:
- [app/Providers/EventServiceProvider.php:289-718]()
- [app/Models/Activity.php:1-542]()
- [app/Models/Backup.php:1-137]()
- [app/Http/Controllers/ActivityController.php:1-271]()

## Event System Architecture

The event system is based on the observer pattern and consists of:

1. **Events**: Classes that represent something that happened in the system
2. **Listeners**: Classes that respond to specific events
3. **EventServiceProvider**: Registers event-listener mappings

### Event Registration

Events and listeners are registered in the `EventServiceProvider`, which maps each event to one or more listeners. When an event is dispatched, all registered listeners for that event are executed.

```mermaid
classDiagram
    class EventServiceProvider {
        +$listen: array
        +$subscribe: array
        +boot()
    }
    
    class Event {
        +dispatch()
    }
    
    class Listener {
        +handle(Event $event)
    }
    
    class InvoiceWasCreated {
    }
    
    class CreateInvoiceActivity {
        +handle(InvoiceWasCreated $event)
    }
    
    class InvoiceCreatedNotification {
        +handle(InvoiceWasCreated $event)
    }
    
    Event <|-- InvoiceWasCreated
    Listener <|-- CreateInvoiceActivity
    Listener <|-- InvoiceCreatedNotification
    EventServiceProvider --> Event: registers
    EventServiceProvider --> Listener: maps
    InvoiceWasCreated --> CreateInvoiceActivity: triggers
    InvoiceWasCreated --> InvoiceCreatedNotification: triggers
```

Sources:
- [app/Providers/EventServiceProvider.php:289-718]()

### Common Events

The system defines numerous event types for various entities and actions:

| Entity Type | Common Events |
|-------------|---------------|
| Invoice     | InvoiceWasCreated, InvoiceWasUpdated, InvoiceWasEmailed, InvoiceWasViewed, InvoiceWasPaid |
| Quote       | QuoteWasCreated, QuoteWasEmailed, QuoteWasViewed, QuoteWasApproved |
| Payment     | PaymentWasCreated, PaymentWasRefunded, PaymentWasVoided |
| Client      | ClientWasCreated, ClientWasUpdated, ClientWasArchived |
| User        | UserWasCreated, UserLoggedIn |

The EventServiceProvider registers a comprehensive list of these events with their corresponding listeners. For example:

```php
protected $listen = [
    InvoiceWasCreated::class => [
        CreateInvoiceActivity::class,
        InvoiceCreatedNotification::class,
    ],
    PaymentWasCreated::class => [
        PaymentCreatedActivity::class,
        PaymentNotification::class,
        PaymentBalanceActivity::class,
    ],
];
```

Sources:
- [app/Providers/EventServiceProvider.php:295-666]()

### Email Notifications

Many events trigger email notifications. The system uses specialized mailer classes:

1. `NinjaMailerJob`: Processes email sending tasks
2. `Email`: A newer implementation for email handling
3. `EmailObject`: Contains all data needed to send an email

When email sending fails, additional events like `InvoiceWasEmailedAndFailed` or `PaymentWasEmailedAndFailed` are dispatched to handle the failure case.

Sources:
- [app/Jobs/Mail/NinjaMailerJob.php:1-867]()
- [app/Services/Email/Email.php:1-877]()
- [app/Services/Email/EmailObject.php:1-128]()

## Activity Logging System

The activity logging system records important actions and changes in the system through the `Activity` model. Each activity is associated with a specific entity (invoice, client, etc.) and has a type that indicates the action performed.

### Activity Model

The `Activity` model is the cornerstone of the logging system, defining constants for various action types and relationships to related entities.

```mermaid
classDiagram
    class Activity {
        +id: int
        +user_id: int
        +company_id: int
        +client_id: int
        +invoice_id: int
        +payment_id: int
        +credit_id: int
        +quote_id: int
        +activity_type_id: int
        +notes: string
        +ip: string
        +is_system: bool
        +created_at: timestamp
        +getEntityType()
        +backup(): HasOne
        +history(): HasOne
        +user(): BelongsTo
        +client(): BelongsTo
        +invoice(): BelongsTo
        +payment(): BelongsTo
        +activity_string()
    }
    
    class Backup {
        +id: int
        +activity_id: int
        +json_backup: string
        +filename: string
        +disk: string
        +activity(): BelongsTo
        +getFile()
        +storeRemotely()
        +deleteFile()
    }
    
    class User {
    }
    
    class Client {
    }
    
    class Invoice {
    }
    
    class Payment {
    }

    Activity --> Backup: hasOne
    Activity --> User: belongsTo
    Activity --> Client: belongsTo
    Activity --> Invoice: belongsTo
    Activity --> Payment: belongsTo
```

Sources:
- [app/Models/Activity.php:1-542]()
- [app/Models/Backup.php:1-137]()

### Activity Types

The `Activity` model defines numerous constants representing different types of actions:

```php
public const CREATE_CLIENT = 1;
public const ARCHIVE_CLIENT = 2;
public const DELETE_CLIENT = 3;
public const CREATE_INVOICE = 4;
public const UPDATE_INVOICE = 5;
public const EMAIL_INVOICE = 6;
// ... and many more
```

These constants are used to categorize activities and determine how they should be displayed in the UI.

Sources:
- [app/Models/Activity.php:76-281]()

### Historical Data Backup

The `Backup` model is used to store historical versions of entities. When an entity is modified or deleted, a backup of its previous state can be stored, allowing for restoration or comparison.

The backup data is typically stored as HTML or JSON in a file, which can be retrieved using the `getFile()` method.

Sources:
- [app/Models/Backup.php:1-137]()

## Integration: How Events Create Activities

When a significant action occurs in the system, the following flow typically happens:

1. An action triggers an event (e.g., saving an invoice dispatches `InvoiceWasCreated`)
2. The event listener (e.g., `CreateInvoiceActivity`) creates a new `Activity` record
3. The activity record is stored with relevant metadata (entity ID, user ID, IP address, etc.)
4. If configured, a backup of the entity's state is created and associated with the activity

```mermaid
sequenceDiagram
    participant Controller
    participant Model
    participant Event as Event System
    participant Listener
    participant Activity as Activity Model
    participant Backup as Backup Model
    
    Controller->>Model: save()
    Model->>Event: dispatch(InvoiceWasCreated)
    Event->>Listener: handle(InvoiceWasCreated)
    Listener->>Activity: create(type=CREATE_INVOICE)
    Activity->>Backup: storeRemotely(html_snapshot)
    Activity-->>Controller: return
```

Sources:
- [app/Providers/EventServiceProvider.php:289-718]()
- [app/Models/Activity.php:1-542]()

### Example: Invoice Creation Flow

1. Invoice is created and saved
2. `InvoiceWasCreated` event is dispatched
3. `CreateInvoiceActivity` listener handles the event
4. The listener creates a new `Activity` record with `activity_type_id = Activity::CREATE_INVOICE`
5. The activity record includes references to the invoice, client, user, and other relevant data
6. If historical data is needed, a backup of the invoice state is created

Sources:
- [app/Providers/EventServiceProvider.php:455-456]()

## Accessing Activity Data

### API and Controllers

The `ActivityController` handles API requests related to activities and provides methods for:

1. Listing activities (`index`)
2. Retrieving entity-specific activities (`entityActivity`)
3. Downloading historical entity versions (`downloadHistoricalEntity`)
4. Adding user notes as activities (`note`)

Sources:
- [app/Http/Controllers/ActivityController.php:1-271]()

### Activity Transformers

The `ActivityTransformer` converts activity records to API-friendly formats, including transforming associated entities like invoices, clients, and payments.

Sources:
- [app/Transformers/ActivityTransformer.php:1-249]()

### Activity Display

Activities are displayed in various parts of the application:

1. Admin dashboard activity timeline
2. Entity detail pages (e.g., invoice history)
3. Client portal activity history

The `activity_string()` method in the `Activity` model formats activities for display, replacing placeholders like `:invoice` and `:client` with links to the relevant entities.

Sources:
- [app/Models/Activity.php:403-498]()

## Document Attachments and Handling

The system supports associating documents with activities and entities. These documents can be viewed and downloaded from both the admin interface and client portal.

```mermaid
flowchart TD
    subgraph "Document Flow"
        doc["Document Upload"] --> store["Store in Filesystem"]
        store --> ent["Associate with Entity"]
        ent --> act["Include in Activity Log"]
        act --> email["Attach to Emails"]
        email --> portal["View in Portal"]
    end
    
    subgraph "Document Relations"
        Entity["Entity\n(Invoice, Quote, etc.)"] --> Document
        Document --> Activity
        Document --> EmailAttachment["Email Attachment"]
    end
```

Sources:
- [app/Services/Email/EmailDefaults.php:299-396]()
- [resources/views/portal/ninja2020/components/entity-documents.blade.php:1-102]()
- [app/Services/Email/EmailMailable.php:95-116]()

## Extending the System

### Creating Custom Events

To create a custom event:

1. Create a new event class extending Laravel's Event
2. Register the event and its listeners in `EventServiceProvider`
3. Dispatch the event when needed using `event(new YourCustomEvent(...))`

### Creating Custom Activity Types

To create a custom activity type:

1. Add a new constant to the `Activity` model
2. Create a listener for the relevant event that creates activities with the new type
3. Update the translation files with a string for the new activity type

## Best Practices

1. **Always use events for important actions** to ensure proper activity logging and decoupled code
2. **Create meaningful activity types** that clearly describe the action performed
3. **Include relevant context data** in activities (entities, users, etc.)
4. **Consider backup needs** for sensitive operations that might require historical versions
5. **Use the activity system for auditing** to track who did what and when

Sources:
- [app/Providers/EventServiceProvider.php:289-718]()
- [app/Models/Activity.php:1-542]()

## Email Error Handling

When email notifications fail, the system logs the failure and may trigger additional events:

```mermaid
flowchart TD
    EmailSend["Attempt to Send Email"] -->|Success| Success["Log Success\nUpdate Activity"]
    EmailSend -->|Failure| Failure["Log Failure"]
    Failure --> FailEvent["Dispatch Failure Event\n(InvoiceWasEmailedAndFailed)"]
    FailEvent --> FailActivity["Create Failure Activity"]
    FailEvent --> Retry["Queue for Retry\n(With Backoff)"]
```

Sources:
- [app/Jobs/Mail/NinjaMailerJob.php:157-273]()
- [app/Services/Email/Email.php:284-406]()

---

# Page: Business Features

# Business Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/CreditController.php](app/Http/Controllers/CreditController.php)
- [app/Http/Controllers/InvoiceController.php](app/Http/Controllers/InvoiceController.php)
- [app/Http/Controllers/PaymentController.php](app/Http/Controllers/PaymentController.php)
- [app/Http/Controllers/ProductController.php](app/Http/Controllers/ProductController.php)
- [app/Http/Controllers/PurchaseOrderController.php](app/Http/Controllers/PurchaseOrderController.php)
- [app/Http/Controllers/QuoteController.php](app/Http/Controllers/QuoteController.php)
- [app/Http/Controllers/RecurringInvoiceController.php](app/Http/Controllers/RecurringInvoiceController.php)
- [app/Http/Controllers/RecurringQuoteController.php](app/Http/Controllers/RecurringQuoteController.php)
- [app/Models/Credit.php](app/Models/Credit.php)
- [app/Models/Expense.php](app/Models/Expense.php)
- [app/Models/Invoice.php](app/Models/Invoice.php)
- [app/Models/Payment.php](app/Models/Payment.php)
- [app/Models/Product.php](app/Models/Product.php)
- [app/Models/PurchaseOrder.php](app/Models/PurchaseOrder.php)
- [app/Models/Quote.php](app/Models/Quote.php)
- [app/Models/RecurringInvoice.php](app/Models/RecurringInvoice.php)
- [app/Models/RecurringQuote.php](app/Models/RecurringQuote.php)
- [app/Models/Task.php](app/Models/Task.php)
- [app/Repositories/InvoiceRepository.php](app/Repositories/InvoiceRepository.php)
- [app/Services/Credit/CreditService.php](app/Services/Credit/CreditService.php)
- [app/Services/Credit/MarkSent.php](app/Services/Credit/MarkSent.php)
- [app/Services/PurchaseOrder/MarkSent.php](app/Services/PurchaseOrder/MarkSent.php)
- [app/Services/Quote/MarkSent.php](app/Services/Quote/MarkSent.php)
- [app/Services/Quote/QuoteService.php](app/Services/Quote/QuoteService.php)
- [app/Services/Recurring/RecurringService.php](app/Services/Recurring/RecurringService.php)
- [app/Transformers/CreditTransformer.php](app/Transformers/CreditTransformer.php)
- [app/Transformers/ExpenseTransformer.php](app/Transformers/ExpenseTransformer.php)
- [app/Transformers/InvoiceTransformer.php](app/Transformers/InvoiceTransformer.php)
- [app/Transformers/PaymentTransformer.php](app/Transformers/PaymentTransformer.php)
- [app/Transformers/ProductTransformer.php](app/Transformers/ProductTransformer.php)
- [app/Transformers/PurchaseOrderTransformer.php](app/Transformers/PurchaseOrderTransformer.php)
- [app/Transformers/QuoteTransformer.php](app/Transformers/QuoteTransformer.php)
- [app/Transformers/RecurringInvoiceTransformer.php](app/Transformers/RecurringInvoiceTransformer.php)
- [app/Transformers/RecurringQuoteTransformer.php](app/Transformers/RecurringQuoteTransformer.php)
- [database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php](database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php)

</details>



This document provides a comprehensive overview of the core business features of Invoice Ninja. It covers the fundamental business objects and processes that make up the system, including invoicing, quotes, credits, payments, recurring billing, and more. For information on implementation details, see [Backend Core](#3) and for frontend components, see [Frontend (Web Application)](#2).

## Core Business Entities

Invoice Ninja revolves around several primary business entities that interact to form a complete invoicing and billing system.

```mermaid
classDiagram
    Client --> Company
    Invoice --> Client
    Quote --> Client
    Credit --> Client
    Payment --> Client
    Payment --> Invoice
    RecurringInvoice --> Client
    RecurringInvoice --> Invoice
    PurchaseOrder --> Vendor
    Task --> Project
    Project --> Client
    Expense --> Client
    Expense --> Invoice
    Invoice --> Task
    Invoice --> Expense
    
    class Invoice {
        +number: string
        +status_id: int
        +amount: float
        +balance: float
        +date: date
        +due_date: date
        +line_items: object
    }
    
    class Client {
        +name: string
        +contacts: array
        +balance: float
        +paid_to_date: float
    }
    
    class Quote {
        +number: string
        +status_id: int
        +amount: float
        +date: date
        +valid_until: date
        +line_items: object
    }
    
    class Credit {
        +number: string
        +status_id: int
        +amount: float
        +balance: float
        +date: date
        +line_items: object
    }
    
    class Payment {
        +number: string
        +status_id: int
        +amount: float
        +date: date
        +type_id: int
    }
    
    class RecurringInvoice {
        +number: string
        +status_id: int
        +amount: float
        +frequency_id: int
        +next_send_date: date
        +remaining_cycles: int
    }
```

Sources: 
- [app/Models/Invoice.php](app/Models/Invoice.php)
- [app/Models/Quote.php](app/Models/Quote.php)
- [app/Models/Credit.php](app/Models/Credit.php)
- [app/Models/Payment.php](app/Models/Payment.php)
- [app/Models/RecurringInvoice.php](app/Models/RecurringInvoice.php)

## Invoice Management

Invoices are the central entity in the system, representing billable items sent to clients.

### Invoice Statuses and Lifecycle

Invoices progress through various statuses during their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Sent: markSent()
    Sent --> Partial: Partial payment received
    Sent --> Paid: Full payment received
    Sent --> Overdue: Due date passed
    Partial --> Paid: Remaining payment received
    Partial --> Overdue: Due date passed with balance
    Paid --> [*]
    Draft --> Cancelled: cancel()
    Sent --> Cancelled: cancel()
    Partial --> Cancelled: cancel()
    Cancelled --> [*]
```

Status definitions:
- **Draft (1)**: Initial state, not yet sent to client
- **Sent (2)**: Sent to client, awaiting payment
- **Partial (3)**: Partially paid
- **Paid (4)**: Fully paid
- **Cancelled (5)**: Cancelled, no longer valid
- **Reversed (6)**: Reserved for accounting purposes
- **Overdue (-1)**: Past due date with unpaid balance
- **Unpaid (-2)**: Not fully paid (internal calculation)

Sources:
- [app/Models/Invoice.php:230-242](app/Models/Invoice.php:230-242)
- [app/Models/Invoice.php:456-472](app/Models/Invoice.php:456-472)

### Invoice Actions

Invoices support various actions through the API and UI:

| Action | Description | Implementation |
|--------|-------------|----------------|
| Create | Create new invoice | `InvoiceController::store()` |
| Edit | Modify invoice | `InvoiceController::update()` |
| Send | Send to client, mark as sent | `Invoice::markInvitationsSent()` |
| Mark Paid | Mark as paid without payment | `InvoiceService::markPaid()` |
| Download | Get PDF | `InvoiceController::downloadPdf()` |
| Clone | Create copy | `CloneInvoiceFactory::create()` |
| Convert to Quote | Create quote from invoice | `CloneInvoiceToQuoteFactory::create()` |
| Auto-bill | Charge client's stored payment method | `AutoBill::dispatch()` |
| Archive/Delete | Hide/remove invoice | `InvoiceRepository::delete()` |

Sources:
- [app/Http/Controllers/InvoiceController.php:213-250](app/Http/Controllers/InvoiceController.php:213-250)
- [app/Http/Controllers/InvoiceController.php:720-805](app/Http/Controllers/InvoiceController.php:720-805)

### Bulk Actions

The system supports performing operations on multiple invoices simultaneously:

```php
public function bulk(BulkInvoiceRequest $request)
{
    $action = $request->input('action');
    $ids = $request->input('ids');
    
    // Actions include: bulk_download, download, bulk_print, template, 
    // set_payment_link, email, mark_paid, mark_sent, restore, archive, delete
}
```

Sources:
- [app/Http/Controllers/InvoiceController.php:494-645](app/Http/Controllers/InvoiceController.php:494-645)

## Quote Management

Quotes represent price offers to clients that can be converted to invoices once approved.

### Quote Statuses and Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Sent: markSent()
    Sent --> Approved: approve()
    Sent --> Expired: Due date passed
    Approved --> Converted: convert()
    Converted --> [*]
    Expired --> [*]
```

Status definitions:
- **Draft (1)**: Initial creation state
- **Sent (2)**: Sent to client, pending approval
- **Approved (3)**: Client has approved the quote
- **Converted (4)**: Converted to invoice 
- **Expired (-1)**: Past valid_until date, no longer valid

Sources:
- [app/Models/Quote.php:186-194](app/Models/Quote.php:186-194)
- [app/Models/Quote.php:350-366](app/Models/Quote.php:350-366)

### Quote to Invoice Conversion

One of the key features is the ability to convert an approved quote to an invoice:

```mermaid
sequenceDiagram
    participant Client
    participant Quote
    participant QuoteService
    participant ConvertQuote
    participant Invoice
    
    Client->>Quote: approve()
    Quote->>QuoteService: approve()
    QuoteService->>QuoteService: setStatus(APPROVED)
    Note over QuoteService: Check auto_convert_quote setting
    QuoteService->>ConvertQuote: convert()
    ConvertQuote->>Invoice: Create new invoice
    ConvertQuote->>Quote: Update status_id to CONVERTED
    ConvertQuote->>Quote: Set invoice_id reference
    QuoteService->>Invoice: markSent()
    QuoteService-->>Client: Return updated quote
```

Sources:
- [app/Services/Quote/QuoteService.php:127-147](app/Services/Quote/QuoteService.php:127-147)
- [app/Services/Quote/QuoteService.php:164-171](app/Services/Quote/QuoteService.php:164-171)

## Credit Management

Credits represent amounts owed to clients, which can be applied to invoices or refunded.

### Credit Statuses and Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Sent: markSent()
    Sent --> Partial: Partially applied
    Sent --> Applied: Fully applied
    Partial --> Applied: Remaining amount applied
    Applied --> [*]
```

Status definitions:
- **Draft (1)**: Initial creation state
- **Sent (2)**: Finalized and visible to client
- **Partial (3)**: Partially applied to invoices
- **Applied (4)**: Fully applied to invoices

Sources:
- [app/Models/Credit.php:218-226](app/Models/Credit.php:218-226)
- [app/Services/Credit/CreditService.php:89-97](app/Services/Credit/CreditService.php:89-97)

### Applying Credits

Credits can be applied to invoices to reduce the invoice balance:

```mermaid
sequenceDiagram
    participant CreditService
    participant Credit
    participant Invoice
    participant Client
    
    CreditService->>CreditService: applyPayment(invoice, amount)
    CreditService->>Credit: adjustBalance(-amount)
    CreditService->>Invoice: adjustBalance(-amount)
    CreditService->>Client: updatePaidToDate(amount)
    CreditService->>Credit: setCalculatedStatus()
```

Sources:
- [app/Services/Credit/CreditService.php:168-175](app/Services/Credit/CreditService.php:168-175)
- [app/Services/Credit/CreditService.php:89-97](app/Services/Credit/CreditService.php:89-97)

## Payment Processing

The payment system records and manages all payments made against invoices.

### Payment Statuses

- **Pending (1)**: Payment initiated but not completed
- **Cancelled (2)**: Payment was cancelled
- **Failed (3)**: Payment attempt failed
- **Completed (4)**: Payment successfully processed
- **Partially Refunded (5)**: Part of payment was refunded
- **Refunded (6)**: Fully refunded

Sources:
- [app/Models/Payment.php:105-117](app/Models/Payment.php:105-117)
- [app/Models/Payment.php:318-344](app/Models/Payment.php:318-344)

### Payment Types

The system supports various payment methods:

```php
// Payment Types
const TYPE_CREDIT_CARD = 1;
const TYPE_BANK_TRANSFER = 2;
const TYPE_PAYPAL = 3;
const TYPE_CRYPTO = 4;
const TYPE_DWOLLA = 5;
const TYPE_CUSTOM1 = 6;
const TYPE_ALIPAY = 7;
const TYPE_SOFORT = 8;
const TYPE_SEPA = 9;
const TYPE_GOCARDLESS = 10;
const TYPE_APPLE_PAY = 11;
```

Sources:
- [app/Models/Payment.php:117-141](app/Models/Payment.php:117-141)

### Payment Application to Invoices

Payments are linked to invoices using a many-to-many relationship with a pivot table:

```mermaid
erDiagram
    Payments ||--o{ Paymentable : "has many"
    Paymentable }o--|| Invoice : "belongs to"
    Paymentable }o--|| Credit : "belongs to"
    
    Payments {
        id integer PK
        client_id integer FK
        amount float
        applied float
        refunded float
        date date
        status_id integer
        type_id integer
    }
    
    Paymentable {
        payment_id integer FK
        paymentable_id integer FK
        paymentable_type string
        amount float
        refunded float
    }
    
    Invoice {
        id integer PK
        client_id integer FK
        amount float
        balance float
        paid_to_date float
    }
```

Sources:
- [app/Models/Payment.php:225-236](app/Models/Payment.php:225-236)
- [app/Models/Invoice.php:364-375](app/Models/Invoice.php:364-375)

## Recurring Invoices

Recurring invoices automate the creation and sending of invoices on a scheduled basis.

### Recurrence Settings

Recurring invoices offer multiple frequency options:

| Frequency ID | Description | Implemented As |
|--------------|-------------|----------------|
| 1 | Daily | Add 1 day |
| 2 | Weekly | Add 1 week |
| 3 | Two Weeks | Add 2 weeks |
| 4 | Four Weeks | Add 4 weeks |
| 5 | Monthly | Add 1 month |
| 6 | Two Months | Add 2 months |
| 7 | Three Months | Add 3 months |
| 8 | Four Months | Add 4 months |
| 9 | Six Months | Add 6 months |
| 10 | Annually | Add 1 year |
| 11 | Two Years | Add 2 years |
| 12 | Three Years | Add 3 years |

Sources:
- [app/Models/RecurringInvoice.php:156-176](app/Models/RecurringInvoice.php:156-176)
- [app/Models/RecurringInvoice.php:425-468](app/Models/RecurringInvoice.php:425-468)

### Recurring Invoice Statuses

- **Draft (1)**: Initial setup, not active
- **Active (2)**: Actively generating invoices
- **Paused (3)**: Temporarily paused
- **Completed (4)**: All cycles complete
- **Pending (-1)**: Active but next date is in future

Sources:
- [app/Models/RecurringInvoice.php:143-150](app/Models/RecurringInvoice.php:143-150)
- [app/Models/RecurringInvoice.php:391-423](app/Models/RecurringInvoice.php:391-423)

### Recurring Invoice Cycle

```mermaid
sequenceDiagram
    participant RecurringJob
    participant RecurringInvoice
    participant Invoice
    participant Client
    
    RecurringJob->>RecurringInvoice: Process due recurring invoices
    RecurringInvoice->>Invoice: Generate new invoice
    RecurringInvoice->>RecurringInvoice: Calculate next_send_date
    RecurringInvoice->>RecurringInvoice: Decrement remaining_cycles
    Note over RecurringInvoice: If remaining_cycles == 0, mark completed
    Invoice->>Client: Send invoice
```

Sources:
- [app/Models/RecurringInvoice.php:596-602](app/Models/RecurringInvoice.php:596-602)
- [app/Services/Recurring/RecurringService.php:34-37](app/Services/Recurring/RecurringService.php:34-37)

## Purchase Orders

Purchase orders represent orders sent to vendors for goods or services.

### Purchase Order Statuses

- **Draft**: Initial creation state
- **Sent**: Sent to vendor
- **Accepted**: Vendor has accepted
- **Received**: Items/services received
- **Cancelled**: Cancelled before fulfillment
- **Completed**: Fully processed
- **Expired**: Past valid date

Sources:
- [app/Models/PurchaseOrder.php](app/Models/PurchaseOrder.php)

## Task Management

Tasks can be tracked and billed to clients by adding them to invoices.

### Task Integration with Invoicing

```mermaid
flowchart TD
    Task["Task
    - description
    - duration
    - rate"]
    Project["Project
    - client_id"]
    Invoice["Invoice
    - line_items
    - client_id"]
    
    Task -->|belongs to| Project
    Task -->|can be added to| Invoice
    Project -->|belongs to| Client
    Invoice -->|belongs to| Client
```

Tasks can:
- Be assigned to projects
- Track time with start/stop functionality
- Be converted to invoice line items
- Include documents that can be attached to invoices

Sources:
- [app/Models/Task.php:102-138](app/Models/Task.php:102-138)
- [app/Models/Task.php:198-214](app/Models/Task.php:198-214)
- [app/Models/Task.php:249-271](app/Models/Task.php:249-271)

## Expense Management

Expenses can be recorded and optionally rebilled to clients.

### Expense Properties

- Category assignment
- Tax rates and tax amount calculations
- Vendor association
- Currency conversion with exchange rates
- Document attachment
- Invoice inclusion flag (`should_be_invoiced`)

Sources:
- [app/Models/Expense.php](app/Models/Expense.php)

### Expense to Invoice Flow

```mermaid
sequenceDiagram
    participant Expense
    participant InvoiceService
    participant Invoice
    
    Expense->>Expense: Set should_be_invoiced = true
    InvoiceService->>Expense: Get billable expenses
    InvoiceService->>Invoice: Create line item for expense
    InvoiceService->>Expense: Set invoice_id
    Note over Expense: If invoice_documents = true
    Expense->>Invoice: Attach expense documents
```

Sources:
- [app/Models/Invoice.php:692-708](app/Models/Invoice.php:692-708)

## Document Management

The system includes a flexible document system that allows files to be attached to various entities.

### Document Polymorphic Association

```mermaid
classDiagram
    Document <|-- Invoice: morphMany
    Document <|-- Quote: morphMany
    Document <|-- Credit: morphMany
    Document <|-- Payment: morphMany
    Document <|-- Task: morphMany
    Document <|-- Expense: morphMany
    
    class Document {
        +documentable_type: string
        +documentable_id: int
        +user_id: int
        +path: string
        +name: string
        +type: string
        +size: int
        +is_public: bool
    }
```

Sources:
- [app/Models/Invoice.php:356-359](app/Models/Invoice.php:356-359)
- [app/Models/Quote.php:305-308](app/Models/Quote.php:305-308)
- [app/Models/Task.php:159-162](app/Models/Task.php:159-162)
- [database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php](database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php)

## API Transformers

The system uses transformer classes to standardize API responses for all business entities:

| Entity | Transformer |
|--------|-------------|
| Invoice | InvoiceTransformer |
| Quote | QuoteTransformer |
| Credit | CreditTransformer |
| Payment | PaymentTransformer |
| RecurringInvoice | RecurringInvoiceTransformer |
| Expense | ExpenseTransformer |
| Product | ProductTransformer |
| PurchaseOrder | PurchaseOrderTransformer |

These transformers handle:
- Primary and foreign key encoding
- Date formatting
- Proper type casting
- Including related entities
- Calculated fields

Sources:
- [app/Transformers/InvoiceTransformer.php](app/Transformers/InvoiceTransformer.php)
- [app/Transformers/QuoteTransformer.php](app/Transformers/QuoteTransformer.php)
- [app/Transformers/RecurringInvoiceTransformer.php](app/Transformers/RecurringInvoiceTransformer.php)
- [app/Transformers/PaymentTransformer.php](app/Transformers/PaymentTransformer.php)

---

# Page: Company and User Management

# Company and User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [database/migrations/2014_10_13_000000_create_users_table.php](database/migrations/2014_10_13_000000_create_users_table.php)
- [database/migrations/2023_04_27_045639_add_kmher_language.php](database/migrations/2023_04_27_045639_add_kmher_language.php)
- [resources/views/index/index.blade.php](resources/views/index/index.blade.php)
- [tests/Feature/ClientModelTest.php](tests/Feature/ClientModelTest.php)
- [tests/Integration/CompanyLedgerTest.php](tests/Integration/CompanyLedgerTest.php)
- [tests/MockAccountData.php](tests/MockAccountData.php)
- [tests/Unit/CompareObjectTest.php](tests/Unit/CompareObjectTest.php)
- [tests/Unit/GroupTest.php](tests/Unit/GroupTest.php)
- [tests/Unit/PermissionsTest.php](tests/Unit/PermissionsTest.php)

</details>



This document outlines the company and user management system in Invoice Ninja, explaining the hierarchical structure, user roles, authentication mechanisms, and permission management. For information about specific business features like invoice management, see [Invoice Management](#4.2), and for configuration details, see [Configuration System](#3.1).

## Account Structure Overview

Invoice Ninja uses a multi-layered organizational structure with accounts, companies, and users. This design supports multi-company scenarios while maintaining clear permission boundaries.

```mermaid
graph TD
    subgraph "Account Level"
        Account["Account"]
        Account -- "contains" --> DefaultCompany["Default Company"]
        Account -- "contains" --> AdditionalCompanies["Additional Companies"]
    end

    subgraph "Company Level"
        DefaultCompany -- "has" --> CompanySettings["Company Settings"]
        DefaultCompany -- "has" --> Users["Users"]
        DefaultCompany -- "has" --> Clients["Clients"]
        AdditionalCompanies -- "has" --> MoreSettings["Company Settings"]
        AdditionalCompanies -- "has" --> MoreUsers["Users"]
    end

    subgraph "User-Company Relationship"
        Users -- "connected via" --> CompanyUser["CompanyUser"]
        CompanyUser -- "contains" --> Permissions["Permissions"]
        CompanyUser -- "contains" --> UserRole["Role (Owner/Admin/Regular)"]
    end
```

Sources: [app/Models/Account.php](https://github.com/invoiceninja/invoiceninja/blob/main/app/Models/Account.php), [app/Models/Company.php](https://github.com/invoiceninja/invoiceninja/blob/main/app/Models/Company.php), [app/Models/CompanyUser.php](https://github.com/invoiceninja/invoiceninja/blob/main/app/Models/CompanyUser.php)

## Entity Relationships

The following diagram represents the primary relationships between key entities in the company and user management system:

```mermaid
erDiagram
    Account ||--o{ Company : "has many"
    Company ||--o{ CompanyUser : "has many"
    User ||--o{ CompanyUser : "has many" 
    CompanyUser {
        string permissions
        bool is_owner
        bool is_admin
        bool is_locked
        object settings
    }
    Company ||--o{ Client : "has many"
    Company ||--o{ CompanyToken : "has many"
    User ||--o{ CompanyToken : "has many"
    CompanyToken {
        string token
        bool is_system
    }
    Company ||--o{ GroupSetting : "has many"
    GroupSetting ||--o{ Client : "groups many"
```

Sources: [app/Models/User.php:248-252](https://github.com/invoiceninja/invoiceninja/blob/main/app/Models/User.php), [app/Models/Company.php:157-162](https://github.com/invoiceninja/invoiceninja/blob/main/app/Models/Company.php)

## Account and Company Structure

### Account
An account is the top-level container that can have multiple companies. Each account has:
- A default company (identified by the `default_company_id` field)
- Plan information (free, pro, enterprise)
- General account settings

### Company
Companies represent business entities with distinct:
- Settings (stored as JSON in the `settings` column)
- Users (through the CompanyUser relationship)
- Clients, invoices, and other business data

Each company has its own subdomain or custom domain for client portal access, controlled by:
- `portal_mode` setting (subdomain, domain, iframe)
- `subdomain` or `portal_domain` fields

### CompanyUser
The CompanyUser model is a pivot table that connects users to companies and contains:
- Permissions (as a comma-separated string)
- Role flags (`is_owner`, `is_admin`)
- User-specific settings for the company

Sources: [app/Models/CompanyUser.php:18-38](https://github.com/invoiceninja/invoiceninja/blob/main/app/Models/CompanyUser.php), [app/Models/Account.php:106-137](https://github.com/invoiceninja/invoiceninja/blob/main/app/Models/Account.php)

## User Management

### User Properties
The User model (`app/Models/User.php`) represents individual system users and contains:
- Basic information (name, email, etc.)
- Authentication information (password, OAuth provider details)
- Relationships to companies via CompanyUser

### User Roles
Users can have different roles within companies:
- **Owner**: Full access, indicated by `is_owner = true` in CompanyUser
- **Admin**: Administrative access, indicated by `is_admin = true`
- **Regular User**: Access based on assigned permissions

A company must have at least one owner. Multiple users can be owners or admins of the same company.

### Company Context
Users can belong to multiple companies with different roles in each. When interacting with the system, users operate in a specific company context:

```mermaid
flowchart TD
    UserLogin["User Login"] --> SetCompany["Set Company Context"]
    SetCompany --> ThroughToken["Via Company Token"]
    SetCompany --> ThroughSession["Via Session"]
    SetCompany --> ThroughDefault["Via Default Company"]
    
    ThroughToken --> TruthSource["TruthSource\n(Single Source of Truth)"]
    ThroughSession --> TruthSource
    ThroughDefault --> TruthSource
    
    TruthSource --> CompanyContext["Company Context\nEstablished"]
    CompanyContext --> PermissionCheck["Permission Checks\nRespect Current Context"]
```

The TruthSource class provides a centralized way to access the current company, user, and token throughout the application.

Sources: [app/Models/User.php:260-285](https://github.com/invoiceninja/invoiceninja/blob/main/app/Models/User.php), [app/Utils/TruthSource.php](https://github.com/invoiceninja/invoiceninja/blob/main/app/Utils/TruthSource.php)

## Authentication System

### Login Methods
Invoice Ninja supports multiple authentication methods:

1. **Standard Login**: Email and password
2. **OAuth Authentication**: Google, Microsoft, Apple
3. **API Token Authentication**: For API access

### Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant LoginController as "LoginController"
    participant DB as "Database"
    participant TokenManager as "Token Manager"
    
    User->>LoginController: Login Request (credentials)
    LoginController->>DB: Validate Credentials
    
    alt Valid Credentials
        DB->>LoginController: Success
        LoginController->>TokenManager: Create/Get Company Token
        LoginController->>LoginController: Set User Company
        LoginController->>User: Return User, Companies & Token
    else Invalid Credentials
        DB->>LoginController: Failure
        LoginController->>User: Return Error
    end
```

### OAuth Integration
The system supports OAuth login through:
- Google (`handleGoogleOauth` method)
- Microsoft (`handleMicrosoftOauth` method)
- Apple (`handleSocialiteLogin` method)

When a user logs in with OAuth:
1. The system verifies the token with the provider
2. For existing users: updates OAuth details if needed
3. For new users: creates an account with a default company
4. Returns authentication tokens and user information

### Token Authentication
CompanyToken entities store authentication tokens for API access. Tokens are associated with both a user and a company, enforcing the company context for all API requests.

Sources: [app/Http/Controllers/Auth/LoginController.php:95-175](https://github.com/invoiceninja/invoiceninja/blob/main/app/Http/Controllers/Auth/LoginController.php), [app/Http/Controllers/Auth/LoginController.php:230-376](https://github.com/invoiceninja/invoiceninja/blob/main/app/Http/Controllers/Auth/LoginController.php)

## Permission System

### Permission Storage
Permissions are stored as comma-separated strings in the `permissions` column of the CompanyUser model. Examples include:
- `view_invoice`
- `edit_invoice`
- `view_client`
- `view_all`
- `edit_all`

### Permission Checking Logic

The permission system supports both specific and wildcard permissions:

```mermaid
flowchart TD
    Start["Check Permission\n(e.g., view_invoice)"] --> IsSuperUser{"Is Owner\nor Admin?"}
    IsSuperUser -->|Yes| GrantAccess["Grant Access"]
    IsSuperUser -->|No| CheckExact{"Has Exact\nPermission?"}
    
    CheckExact -->|Yes| GrantAccess
    CheckExact -->|No| CheckWildcard{"Has Wildcard\nPermission?\n(e.g., view_all)"}
    
    CheckWildcard -->|Yes| GrantAccess
    CheckWildcard -->|No| CheckEditEntity{"Has Edit Permission\nfor Entity?\n(e.g., edit_invoice)"}
    
    CheckEditEntity -->|Yes| GrantAccess
    CheckEditEntity -->|No| CheckEditAll{"Has edit_all\nPermission?"}
    
    CheckEditAll -->|Yes| GrantAccess
    CheckEditAll -->|No| DenyAccess["Deny Access"]
```

Permission checks are performed through User methods:
- `hasPermission(string $permission)`: Checks for permission access
- `isSuperUser()`: Checks if user is an owner or admin
- `hasExactPermissionAndAll(string $permission)`: Checks for exact permission match

Sources: [app/Models/User.php:439-472](https://github.com/invoiceninja/invoiceninja/blob/main/app/Models/User.php)

## Company Settings

Company settings are stored as a JSON object in the `settings` column of the Company model. These settings are defined in the `CompanySettings` class and include categories for:

| Category | Description | Examples |
|----------|-------------|----------|
| **Company Information** | Basic company details | Name, address, contact info |
| **Invoice Settings** | Invoice configuration | Number formats, terms, footer text |
| **Email Settings** | Email configuration | Templates, subjects, settings |
| **Client Portal** | Client portal settings | Custom CSS, allowed actions |
| **Tax Settings** | Tax configuration | Rates, names, inclusive/exclusive |
| **Product Settings** | Product handling | Costs, quantities, inventory |
| **Task Settings** | Task configuration | Hourly rates, date handling |
| **Payment Settings** | Payment configuration | Terms, gateway IDs, auto-billing |

### Settings Inheritance
Client settings follow a hierarchical inheritance pattern:

```mermaid
flowchart TD
    CompanySettings["CompanySettings\n(Default Values)"] --> GroupSettings["GroupSettings\n(Optional Override)"]
    GroupSettings --> ClientSettings["ClientSettings\n(Optional Override)"]
    ClientSettings --> EntitySettings["Entity Settings\n(e.g., Invoice-specific)"]
```

The system resolves settings by checking:
1. Entity-specific setting (if applicable)
2. Client-specific setting
3. Group setting (if client belongs to a group)
4. Company-level setting
5. Default CompanySettings value

Sources: [app/DataMapper/CompanySettings.php:20-788](https://github.com/invoiceninja/invoiceninja/blob/main/app/DataMapper/CompanySettings.php), [app/Models/Client.php:498-553](https://github.com/invoiceninja/invoiceninja/blob/main/app/Models/Client.php)

## Activity Logging

The system tracks user activities in the Activity model, recording:
- Authentication events (login, logout)
- Entity changes (create, update, delete)
- System actions (emails, payments)

Each activity is linked to:
- The user who performed the action
- The company context
- The relevant entity (invoice, client, etc.)
- Timestamp and IP address

This provides an audit trail for security and troubleshooting purposes.

Sources: [app/Models/Activity.php:72-585](https://github.com/invoiceninja/invoiceninja/blob/main/app/Models/Activity.php), [app/Http/Controllers/ActivityController.php:40-87](https://github.com/invoiceninja/invoiceninja/blob/main/app/Http/Controllers/ActivityController.php)

## Company Creation and Management

Companies can be created through:
1. Account creation (initial default company)
2. Company API endpoints for existing accounts
3. OAuth signup flows

Company validation rules include:
- Subdomain uniqueness and format validation
- Settings validation
- Company limits based on account plan

The company creation process automatically generates:
- Default settings
- Document storage directories
- Required system entities (task statuses, etc.)

Sources: [app/Http/Requests/Company/StoreCompanyRequest.php:40-58](https://github.com/invoiceninja/invoiceninja/blob/main/app/Http/Requests/Company/StoreCompanyRequest.php), [app/Http/Requests/Company/UpdateCompanyRequest.php:49-112](https://github.com/invoiceninja/invoiceninja/blob/main/app/Http/Requests/Company/UpdateCompanyRequest.php)

## Connected Accounts

Users can connect OAuth providers to their existing accounts through:
1. The connected accounts API endpoint
2. OAuth redirects and callbacks

This allows for:
- Seamless OAuth login for existing accounts
- Secure token-based authentication
- Integration with Google, Microsoft, and Apple services

Sources: [app/Http/Controllers/ConnectedAccountController.php:24-211](https://github.com/invoiceninja/invoiceninja/blob/main/app/Http/Controllers/ConnectedAccountController.php)

---

# Page: Invoice Management

# Invoice Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/CreditController.php](app/Http/Controllers/CreditController.php)
- [app/Http/Controllers/InvoiceController.php](app/Http/Controllers/InvoiceController.php)
- [app/Http/Controllers/PaymentController.php](app/Http/Controllers/PaymentController.php)
- [app/Http/Controllers/ProductController.php](app/Http/Controllers/ProductController.php)
- [app/Http/Controllers/PurchaseOrderController.php](app/Http/Controllers/PurchaseOrderController.php)
- [app/Http/Controllers/QuoteController.php](app/Http/Controllers/QuoteController.php)
- [app/Http/Controllers/RecurringInvoiceController.php](app/Http/Controllers/RecurringInvoiceController.php)
- [app/Http/Controllers/RecurringQuoteController.php](app/Http/Controllers/RecurringQuoteController.php)
- [app/Models/Credit.php](app/Models/Credit.php)
- [app/Models/Expense.php](app/Models/Expense.php)
- [app/Models/Invoice.php](app/Models/Invoice.php)
- [app/Models/Payment.php](app/Models/Payment.php)
- [app/Models/Product.php](app/Models/Product.php)
- [app/Models/PurchaseOrder.php](app/Models/PurchaseOrder.php)
- [app/Models/Quote.php](app/Models/Quote.php)
- [app/Models/RecurringInvoice.php](app/Models/RecurringInvoice.php)
- [app/Models/RecurringQuote.php](app/Models/RecurringQuote.php)
- [app/Models/Task.php](app/Models/Task.php)
- [app/Repositories/InvoiceRepository.php](app/Repositories/InvoiceRepository.php)
- [app/Services/Credit/CreditService.php](app/Services/Credit/CreditService.php)
- [app/Services/Credit/MarkSent.php](app/Services/Credit/MarkSent.php)
- [app/Services/PurchaseOrder/MarkSent.php](app/Services/PurchaseOrder/MarkSent.php)
- [app/Services/Quote/MarkSent.php](app/Services/Quote/MarkSent.php)
- [app/Services/Quote/QuoteService.php](app/Services/Quote/QuoteService.php)
- [app/Services/Recurring/RecurringService.php](app/Services/Recurring/RecurringService.php)
- [app/Transformers/CreditTransformer.php](app/Transformers/CreditTransformer.php)
- [app/Transformers/ExpenseTransformer.php](app/Transformers/ExpenseTransformer.php)
- [app/Transformers/InvoiceTransformer.php](app/Transformers/InvoiceTransformer.php)
- [app/Transformers/PaymentTransformer.php](app/Transformers/PaymentTransformer.php)
- [app/Transformers/ProductTransformer.php](app/Transformers/ProductTransformer.php)
- [app/Transformers/PurchaseOrderTransformer.php](app/Transformers/PurchaseOrderTransformer.php)
- [app/Transformers/QuoteTransformer.php](app/Transformers/QuoteTransformer.php)
- [app/Transformers/RecurringInvoiceTransformer.php](app/Transformers/RecurringInvoiceTransformer.php)
- [app/Transformers/RecurringQuoteTransformer.php](app/Transformers/RecurringQuoteTransformer.php)
- [database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php](database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php)

</details>



## Purpose and Scope

This document details the invoice management system in Invoice Ninja, covering the lifecycle of invoices from creation to payment. It explains the data structure, states, operations, and relationships with other entities such as quotes, credits, and payments. For information about recurring invoices, see [Subscription Management](#4.4). For details on payment processing, see [Payment Processing Architecture](#5.1).

## Invoice Data Model

The `Invoice` model is central to the invoicing system, representing a billable document sent to clients. 

```mermaid
classDiagram
    class Invoice {
        +id: int
        +client_id: int
        +user_id: int
        +company_id: int
        +status_id: int
        +number: string
        +amount: float
        +balance: float
        +date: date
        +due_date: date
        +line_items: object
        +isLocked(): bool
        +getBalanceDueAttribute(): float
        +getTotalAttribute(): float
        +calc(): InvoiceSum
        +service(): InvoiceService
    }
    
    class InvoiceStatus {
        +STATUS_DRAFT: int = 1
        +STATUS_SENT: int = 2
        +STATUS_PARTIAL: int = 3
        +STATUS_PAID: int = 4
        +STATUS_CANCELLED: int = 5
        +STATUS_REVERSED: int = 6
        +STATUS_OVERDUE: int = -1
        +STATUS_UNPAID: int = -2
    }
    
    class Client {
        +id: int
        +company_id: int
        +name: string
    }
    
    class InvoiceInvitation {
        +id: int
        +invoice_id: int
        +contact_id: int
        +key: string
        +sent_date: date
    }

    Invoice "1" -- "1" Client: belongs to
    Invoice "1" -- "*" InvoiceInvitation: has many
    Invoice -- InvoiceStatus: has status
```

Sources:
- [app/Models/Invoice.php:140-826](app/Models/Invoice.php:140-826)
- [app/Models/Invoice.php:230-244](app/Models/Invoice.php:230-244)
- [app/Models/Invoice.php:456-472](app/Models/Invoice.php:456-472)

### Key Fields and Relationships

The `Invoice` model contains various attributes including:

| Field | Type | Description |
|-------|------|-------------|
| id | int | Primary key |
| client_id | int | Foreign key to Client |
| number | string | Invoice number |
| status_id | int | Current status (1-6) |
| amount | float | Total invoice amount |
| balance | float | Remaining unpaid amount |
| date | date | Invoice date |
| due_date | date | Payment due date |
| line_items | object | JSON containing line items |
| is_deleted | bool | Soft deletion flag |
| uses_inclusive_taxes | bool | Whether taxes are inclusive |
| paid_to_date | float | Amount paid so far |

Key relationships:

```mermaid
erDiagram
    Invoice ||--o{ InvoiceInvitation : "has many"
    Invoice ||--|| Client : "belongs to"
    Invoice ||--o{ Payment : "has many through pivot"
    Invoice ||--o{ Credit : "has many"
    Invoice ||--o{ Document : "has many"
    Invoice ||--o{ CompanyLedger : "has many"
    Invoice ||--|| User : "belongs to"
    Invoice ||--o| Project : "may belong to"
    Invoice ||--o| RecurringInvoice : "may be created from"
```

Sources:
- [app/Models/Invoice.php:155-202](app/Models/Invoice.php:155-202)
- [app/Models/Invoice.php:298-435](app/Models/Invoice.php:298-435)

## Invoice Lifecycle

Invoices progress through various states from creation to payment:

```mermaid
stateDiagram-v2
    [*] --> STATUS_DRAFT: Created
    STATUS_DRAFT --> STATUS_SENT: markSent()
    STATUS_SENT --> STATUS_PARTIAL: Partial Payment
    STATUS_SENT --> STATUS_PAID: Full Payment
    STATUS_SENT --> STATUS_OVERDUE: Due Date Passed
    STATUS_PARTIAL --> STATUS_PAID: Remaining Payment
    STATUS_PARTIAL --> STATUS_OVERDUE: Due Date Passed
    STATUS_PAID --> [*]
    STATUS_SENT --> STATUS_CANCELLED: Cancel
    STATUS_PARTIAL --> STATUS_CANCELLED: Cancel
    STATUS_DRAFT --> STATUS_CANCELLED: Cancel
```

Sources:
- [app/Models/Invoice.php:230-244](app/Models/Invoice.php:230-244)
- [app/Models/Invoice.php:456-472](app/Models/Invoice.php:456-472)

### Status Definitions

| Status ID | Constant | Description |
|-----------|----------|-------------|
| 1 | STATUS_DRAFT | Created but not sent to client |
| 2 | STATUS_SENT | Sent to client, payment pending |
| 3 | STATUS_PARTIAL | Partially paid |
| 4 | STATUS_PAID | Fully paid |
| 5 | STATUS_CANCELLED | Cancelled (no payment expected) |
| 6 | STATUS_REVERSED | Payment reversed |
| -1 | STATUS_OVERDUE | Past due date and unpaid |
| -2 | STATUS_UNPAID | Not paid (used in filters/queries) |

Sources:
- [app/Models/Invoice.php:230-244](app/Models/Invoice.php:230-244)

## Invoice Management Operations

### Creation

Invoices can be created via the API or from other entities like quotes and recurring invoices:

```mermaid
flowchart TD
    API["API Request"] --> InvoiceController["InvoiceController::store()"]
    InvoiceController --> InvoiceFactory["InvoiceFactory::create()"]
    InvoiceFactory --> InvoiceRepo["InvoiceRepository::save()"]
    InvoiceRepo --> Invoice["New Invoice"]
    Invoice --> FillDefaults["service()->fillDefaults()"]
    FillDefaults --> Actions["service()->triggeredActions()"]
    Actions --> AdjustInventory["service()->adjustInventory()"]
    AdjustInventory --> Save["service()->save()"]
    Save --> Event["InvoiceWasCreated Event"]
    
    Convert["QuoteController::convert()"] --> InvoiceRepo
    RecurringSystem["Recurring Invoice System"] --> InvoiceRepo
```

Sources:
- [app/Http/Controllers/InvoiceController.php:224-250](app/Http/Controllers/InvoiceController.php:224-250)
- [app/Http/Controllers/QuoteController.php:560-568](app/Http/Controllers/QuoteController.php:560-568)

### API Endpoints

The `InvoiceController` provides these key endpoints:

| HTTP Method | Endpoint | Action | Description |
|-------------|----------|--------|-------------|
| GET | /api/v1/invoices | index | List invoices with filters |
| GET | /api/v1/invoices/create | create | Get new invoice template |
| POST | /api/v1/invoices | store | Create new invoice |
| GET | /api/v1/invoices/{id} | show | Get invoice details |
| PUT | /api/v1/invoices/{id} | update | Update invoice |
| DELETE | /api/v1/invoices/{id} | destroy | Delete invoice |
| GET | /api/v1/invoices/{id}/{action} | action | Perform specific action |
| POST | /api/v1/invoices/bulk | bulk | Bulk actions on invoices |

Sources:
- [app/Http/Controllers/InvoiceController.php:87-809](app/Http/Controllers/InvoiceController.php:87-809)

### Common Actions

```mermaid
flowchart TD
    Invoice["Invoice"] --> Actions["Available Actions"]
    
    Actions --> A1["mark_sent: Mark as sent to client"]
    Actions --> A2["mark_paid: Mark as paid (without payment)"]
    Actions --> A3["download: Generate and download PDF"]
    Actions --> A4["email: Send email to client"]
    Actions --> A5["clone_to_invoice: Duplicate to new invoice"]
    Actions --> A6["clone_to_quote: Create quote from invoice"]
    Actions --> A7["archive: Archive the invoice"]
    Actions --> A8["delete: Delete the invoice"]
    Actions --> A9["restore: Restore a deleted invoice"]
    Actions --> A10["cancel: Cancel the invoice"]
    
    A1 --> S1["Sets status_id = 2"]
    A3 --> PDF["Generates PDF with invoice design"]
    A5 --> Clone["Creates duplicate with new number"]
```

Sources:
- [app/Http/Controllers/InvoiceController.php:715-805](app/Http/Controllers/InvoiceController.php:715-805)

## Invoice Calculations and Processing

The invoice system uses dedicated calculator classes to handle tax calculations and totals:

```mermaid
flowchart TD
    Invoice["Invoice"] --> Calc["calc()"]
    Calc --> Decision{"uses_inclusive_taxes?"}
    Decision -- true --> Inclusive["InvoiceSumInclusive"]
    Decision -- false --> Regular["InvoiceSum"]
    Inclusive --> Build["build()"]
    Regular --> Build
    Build --> Result["Calculated totals, taxes, etc."]
```

Sources:
- [app/Models/Invoice.php:572-583](app/Models/Invoice.php:572-583)

### The Invoice Service

The `InvoiceService` class provides methods for common operations on invoices:

```mermaid
classDiagram
    class InvoiceService {
        +fillDefaults()
        +markSent()
        +markPaid()
        +sendEmail()
        +handleCancellation()
        +adjustInventory()
        +triggeredActions()
        +getInvoicePdf()
    }
    
    InvoiceService -- Invoice: operates on
```

Sources:
- [app/Models/Invoice.php:442-445](app/Models/Invoice.php:442-445)
- [app/Http/Controllers/InvoiceController.php:232-236](app/Http/Controllers/InvoiceController.php:232-236)

## Integration with Other Entities

Invoices integrate with several other entities in the system:

### Quotes to Invoices

Quotes can be converted to invoices through the quote controller:

```mermaid
flowchart LR
    Quote["Quote"] --> Convert["QuoteService::convert()"]
    Convert --> NewInvoice["New Invoice"]
    Quote -- "Sets reference to" --> NewInvoice
    Quote -- "Status changes to CONVERTED" --> Quote
```

Sources:
- [app/Services/Quote/QuoteService.php:58-76](app/Services/Quote/QuoteService.php:58-76)
- [app/Services/Quote/QuoteService.php:164-171](app/Services/Quote/QuoteService.php:164-171)

### Payments on Invoices

Payments are linked to invoices through a many-to-many relationship with a pivot table:

```mermaid
flowchart TD
    Payment["Payment"] -->|"morphToMany"| Invoice["Invoice"]
    Invoice -->|"morphToMany"| Payment
    Payment -- "Pivot stores amount applied" --> Invoice
    Payment -- "Reduces invoice balance" --> Invoice
    Payment -- "May apply to multiple invoices" --> Invoice
```

Sources:
- [app/Models/Invoice.php:364-367](app/Models/Invoice.php:364-367)
- [app/Models/Payment.php:225-228](app/Models/Payment.php:225-228)

### Credits and Invoices

Credits can be applied to reduce invoice balances:

```mermaid
flowchart TD
    Credit["Credit"] --> Apply["CreditService::applyPayment()"]
    Apply --> Invoice["Invoice"]
    Apply -- "Reduces credit balance" --> Credit
    Apply -- "Reduces invoice balance" --> Invoice
    Apply -- "Creates payment record" --> PaymentRecord["Payment record"]
```

Sources:
- [app/Services/Credit/CreditService.php:168-175](app/Services/Credit/CreditService.php:168-175)

## Email and PDF Generation

Invoices can be emailed to clients and generated as PDFs:

```mermaid
flowchart TD
    Invoice["Invoice"] --> Email["sendEmail()"]
    Email --> PDF["getInvoicePdf()"]
    PDF --> Template["Uses invoice design template"]
    PDF --> Generate["Generates PDF document"]
    Email --> Send["Sends to client contacts"]
    Email --> Record["Records sent date"]
    Email --> Event["Triggers InvoiceWasEmailed event"]
```

Sources:
- [app/Http/Controllers/InvoiceController.php:620-628](app/Http/Controllers/InvoiceController.php:620-628)
- [app/Http/Controllers/InvoiceController.php:768-773](app/Http/Controllers/InvoiceController.php:768-773)

## Recurring Invoices

Recurring invoices serve as templates to automatically generate regular invoices:

```mermaid
flowchart TD
    RecurringInvoice["RecurringInvoice"] --> Schedule["next_send_date"]
    Schedule --> Status{"status_id == ACTIVE?"}
    Status -- Yes --> Generate["Generate new invoice"]
    Status -- No --> Skip["Skip generation"]
    Generate --> NewInvoice["New Invoice"]
    Generate --> Update["Update next_send_date"]
    Generate --> Reduce["Reduce remaining_cycles"]
```

Sources:
- [app/Models/RecurringInvoice.php:143-151](app/Models/RecurringInvoice.php:143-151)
- [app/Models/RecurringInvoice.php:425-471](app/Models/RecurringInvoice.php:425-471)
- [app/Services/Recurring/RecurringService.php:33-35](app/Services/Recurring/RecurringService.php:33-35)

### Frequency Options

Recurring invoices support various frequency options:

| ID | Constant | Description |
|----|----------|-------------|
| 1 | FREQUENCY_DAILY | Every day |
| 2 | FREQUENCY_WEEKLY | Every week |
| 3 | FREQUENCY_TWO_WEEKS | Every two weeks |
| 5 | FREQUENCY_MONTHLY | Every month |
| 10 | FREQUENCY_ANNUALLY | Every year |
| etc. | ... | Various other options |

Sources:
- [app/Models/RecurringInvoice.php:156-177](app/Models/RecurringInvoice.php:156-177)

## Invoice Reminders

The system can send automatic reminders for unpaid invoices based on client settings:

```mermaid
flowchart TD
    Invoice["Invoice"] --> CheckStatus{"status_id = SENT/PARTIAL?"}
    CheckStatus -- Yes --> CheckDate{"due_date approaching/passed?"}
    CheckDate -- Yes --> CheckSettings{"reminders enabled?"}
    CheckSettings -- Yes --> SendReminder["Send reminder email"]
    SendReminder --> RecordReminder["Record reminder sent date"]
```

Sources:
- [app/Models/Invoice.php:772-825](app/Models/Invoice.php:772-825)

## Summary

The Invoice Management system in Invoice Ninja provides comprehensive functionality for managing the complete lifecycle of invoices, from creation to payment. It integrates closely with quotes, payments, credits, and recurring invoices to provide a complete billing solution.

Key components include:
- The `Invoice` model defining the data structure
- Status management through the invoice lifecycle
- Integration with payments, quotes, and credits
- PDF generation and email sending capabilities
- Recurring invoice functionality
- Reminder system for unpaid invoices

This system provides the foundation for the application's core billing functionality and integrates with numerous other components across the application.

---

# Page: Quote and Credit Management

# Quote and Credit Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/CreditController.php](app/Http/Controllers/CreditController.php)
- [app/Http/Controllers/InvoiceController.php](app/Http/Controllers/InvoiceController.php)
- [app/Http/Controllers/PaymentController.php](app/Http/Controllers/PaymentController.php)
- [app/Http/Controllers/ProductController.php](app/Http/Controllers/ProductController.php)
- [app/Http/Controllers/PurchaseOrderController.php](app/Http/Controllers/PurchaseOrderController.php)
- [app/Http/Controllers/QuoteController.php](app/Http/Controllers/QuoteController.php)
- [app/Http/Controllers/RecurringInvoiceController.php](app/Http/Controllers/RecurringInvoiceController.php)
- [app/Http/Controllers/RecurringQuoteController.php](app/Http/Controllers/RecurringQuoteController.php)
- [app/Models/Credit.php](app/Models/Credit.php)
- [app/Models/Expense.php](app/Models/Expense.php)
- [app/Models/Invoice.php](app/Models/Invoice.php)
- [app/Models/Payment.php](app/Models/Payment.php)
- [app/Models/Product.php](app/Models/Product.php)
- [app/Models/PurchaseOrder.php](app/Models/PurchaseOrder.php)
- [app/Models/Quote.php](app/Models/Quote.php)
- [app/Models/RecurringInvoice.php](app/Models/RecurringInvoice.php)
- [app/Models/RecurringQuote.php](app/Models/RecurringQuote.php)
- [app/Models/Task.php](app/Models/Task.php)
- [app/Repositories/InvoiceRepository.php](app/Repositories/InvoiceRepository.php)
- [app/Services/Credit/CreditService.php](app/Services/Credit/CreditService.php)
- [app/Services/Credit/MarkSent.php](app/Services/Credit/MarkSent.php)
- [app/Services/PurchaseOrder/MarkSent.php](app/Services/PurchaseOrder/MarkSent.php)
- [app/Services/Quote/MarkSent.php](app/Services/Quote/MarkSent.php)
- [app/Services/Quote/QuoteService.php](app/Services/Quote/QuoteService.php)
- [app/Services/Recurring/RecurringService.php](app/Services/Recurring/RecurringService.php)
- [app/Transformers/CreditTransformer.php](app/Transformers/CreditTransformer.php)
- [app/Transformers/ExpenseTransformer.php](app/Transformers/ExpenseTransformer.php)
- [app/Transformers/InvoiceTransformer.php](app/Transformers/InvoiceTransformer.php)
- [app/Transformers/PaymentTransformer.php](app/Transformers/PaymentTransformer.php)
- [app/Transformers/ProductTransformer.php](app/Transformers/ProductTransformer.php)
- [app/Transformers/PurchaseOrderTransformer.php](app/Transformers/PurchaseOrderTransformer.php)
- [app/Transformers/QuoteTransformer.php](app/Transformers/QuoteTransformer.php)
- [app/Transformers/RecurringInvoiceTransformer.php](app/Transformers/RecurringInvoiceTransformer.php)
- [app/Transformers/RecurringQuoteTransformer.php](app/Transformers/RecurringQuoteTransformer.php)
- [database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php](database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php)

</details>



This document describes the Quote and Credit Management system in Invoice Ninja, covering their lifecycles, data structures, and interactions with other parts of the system. For information about invoices, see [Invoice Management](#4.2). For subscription management, see [Subscription Management](#4.4).

## 1. Overview

The Quote and Credit Management system allows businesses to:
- Create, send, and track quotes before converting them to invoices
- Issue and apply credits for refunds, overpayments, or corrections
- Convert approved quotes to invoices
- Apply credits to invoices or issue refunds

```mermaid
flowchart TD
    subgraph "Quote Management"
        Q_Draft["Draft Quote"]
        Q_Sent["Sent Quote"]
        Q_Approved["Approved Quote"]
        Q_Converted["Converted Quote"]
        Q_Expired["Expired Quote"]

        Q_Draft --> Q_Sent
        Q_Sent --> Q_Approved
        Q_Sent --> Q_Expired
        Q_Approved --> Q_Converted
    end

    subgraph "Credit Management"
        C_Draft["Draft Credit"]
        C_Sent["Sent Credit"]
        C_Partial["Partially Applied"]
        C_Applied["Fully Applied"]

        C_Draft --> C_Sent
        C_Sent --> C_Partial
        C_Partial --> C_Applied
        C_Sent --> C_Applied
    end

    Q_Converted -.-> Invoice
    C_Partial -.-> Invoice
    C_Applied -.-> Invoice
    Payment -.-> C_Applied
```

Sources:
- [app/Models/Quote.php:186-194](app/Models/Quote.php:186-194)
- [app/Models/Credit.php:142-145](app/Models/Credit.php:142-145)
- [app/Services/Quote/QuoteService.php:164-171](app/Services/Quote/QuoteService.php:164-171)
- [app/Services/Credit/CreditService.php:89-97](app/Services/Credit/CreditService.php:89-97)

## 2. Quote Management

### 2.1 Quote Data Model

Quotes in Invoice Ninja are represented by the `Quote` model and share many structural similarities with invoices.

```mermaid
classDiagram
    class Quote {
        +id: int
        +client_id: int
        +user_id: int
        +company_id: int
        +status_id: int
        +number: string
        +date: date
        +due_date: date
        +amount: float
        +balance: float
        +line_items: array
        +footer: string
        +public_notes: string
        +private_notes: string
        +terms: string
        +isApproved(): bool
        +markSent(): void
        +sendEmail(): void
        +service(): QuoteService
    }

    Quote "1" --> "1" Client
    Quote "1" --> "1" Company
    Quote "1" --> "1" User 
    Quote "1" --> "0..1" Invoice: can be converted
    Quote "1" --> "*" QuoteInvitation
    Quote "1" --> "*" Document
```

Sources:
- [app/Models/Quote.php:118-131](app/Models/Quote.php:118-131)
- [app/Models/Quote.php:132-178](app/Models/Quote.php:132-178)
- [app/Models/Quote.php:277-300](app/Models/Quote.php:277-300)
- [app/Models/Quote.php:341-346](app/Models/Quote.php:341-346)

### 2.2 Quote Status Workflow

Quotes have five primary statuses that represent their lifecycle:

| Status ID | Name | Description |
|-----------|------|-------------|
| 1 | Draft | Initial state, not yet sent to client |
| 2 | Sent | Delivered to client, awaiting response |
| 3 | Approved | Client has approved the quote |
| 4 | Converted | Quote has been converted to an invoice |
| -1 | Expired | Due date has passed without approval |

The status transitions are managed through the `QuoteService` class methods.

Sources:
- [app/Models/Quote.php:186-194](app/Models/Quote.php:186-194)
- [app/Models/Quote.php:350-383](app/Models/Quote.php:350-383)
- [app/Models/Quote.php:392-399](app/Models/Quote.php:392-399)
- [app/Services/Quote/QuoteService.php:113-125](app/Services/Quote/QuoteService.php:113-125)

### 2.3 Quote Operations

#### Creating and Sending Quotes

Quotes are created via the `QuoteController` and managed through the `QuoteService`. The lifecycle typically begins with:

1. Quote creation (draft status)
2. Applying a quote number 
3. Creating invitations for client contacts
4. Marking as sent and optionally sending via email

```mermaid
sequenceDiagram
    participant C as Client
    participant QC as QuoteController
    participant QS as QuoteService
    participant Q as Quote Model
    participant DB as Database

    C->>QC: POST /api/v1/quotes
    QC->>QS: save() & fillDefaults()
    QS->>Q: applyNumber()
    QS->>Q: createInvitations()
    QS->>DB: save Quote
    QC->>C: Return Quote data

    C->>QC: POST /api/v1/quotes/{id}/email
    QC->>QS: sendEmail()
    QS->>Q: markSent()
    QS->>Q: Send email to client
    QS->>DB: Update status
    QC->>C: Confirmation
```

Sources:
- [app/Http/Controllers/QuoteController.php:215-230](app/Http/Controllers/QuoteController.php:215-230)
- [app/Services/Quote/QuoteService.php:44-48](app/Services/Quote/QuoteService.php:44-48)
- [app/Services/Quote/QuoteService.php:93-98](app/Services/Quote/QuoteService.php:93-98)
- [app/Services/Quote/QuoteService.php:104-111](app/Services/Quote/QuoteService.php:104-111)

#### Quote Approval and Conversion

When a client approves a quote, it can be automatically or manually converted to an invoice:

```mermaid
flowchart TD
    A["Client Approves Quote"] --> B{"Auto-convert setting enabled?"}
    B -->|Yes| C["Convert to Invoice"]
    B -->|No| D["Mark as Approved"]
    D --> E["Manual Conversion"]
    C --> F["Send Invoice"]
    E --> F
```

Sources:
- [app/Services/Quote/QuoteService.php:127-162](app/Services/Quote/QuoteService.php:127-162)
- [app/Services/Quote/QuoteService.php:164-171](app/Services/Quote/QuoteService.php:164-171)
- [app/Http/Controllers/QuoteController.php:557-568](app/Http/Controllers/QuoteController.php:557-568)

## 3. Credit Management

### 3.1 Credit Data Model

The `Credit` model represents credits issued to clients, which can be applied to invoices or refunded.

```mermaid
classDiagram
    class Credit {
        +id: int
        +client_id: int
        +user_id: int
        +company_id: int
        +status_id: int
        +invoice_id: int
        +number: string
        +date: date
        +amount: float
        +balance: float
        +line_items: array
        +public_notes: string
        +private_notes: string
        +service(): CreditService
        +markSent(): void
        +apply(): void
        +markPaid(): void
    }

    Credit "1" --> "1" Client
    Credit "1" --> "1" Company
    Credit "1" --> "1" User
    Credit "1" --> "0..1" Invoice: origin invoice
    Credit "1" --> "*" CreditInvitation
    Credit "*" --> "*" Payment: through paymentables
    Credit "*" --> "*" Invoice: applications
```

Sources:
- [app/Models/Credit.php:131-141](app/Models/Credit.php:131-141)
- [app/Models/Credit.php:142-179](app/Models/Credit.php:142-179)
- [app/Models/Credit.php:343-357](app/Models/Credit.php:343-357)

### 3.2 Credit Status Workflow

Credits have four primary statuses:

| Status ID | Name | Description |
|-----------|------|-------------|
| 1 | Draft | Initial state, not yet sent to client |
| 2 | Sent | Delivered to client |
| 3 | Partial | Partially applied to invoices |
| 4 | Applied | Fully applied to invoices |

Sources:
- [app/Models/Credit.php:142-145](app/Models/Credit.php:142-145)
- [app/Models/Credit.php:371-392](app/Models/Credit.php:371-392)
- [app/Services/Credit/CreditService.php:89-97](app/Services/Credit/CreditService.php:89-97)

### 3.3 Credit Operations

#### Creating and Sending Credits

Credits can be created in two main ways:
1. Manually through the `CreditController`
2. Automatically when creating a refund from a payment

```mermaid
sequenceDiagram
    participant U as User
    participant CC as CreditController
    participant CS as CreditService
    participant C as Credit Model
    participant DB as Database

    U->>CC: POST /api/v1/credits
    CC->>CS: save() & fillDefaults()
    CS->>C: applyNumber()
    CS->>C: createInvitations()
    CS->>DB: save Credit
    CC->>U: Return Credit data

    U->>CC: POST /api/v1/credits/{id}/email
    CC->>CS: sendEmail()
    CS->>C: markSent()
    CS->>C: Send email to client
    CS->>DB: Update status
    CC->>U: Confirmation
```

Sources:
- [app/Http/Controllers/CreditController.php:201-222](app/Http/Controllers/CreditController.php:201-222)
- [app/Services/Credit/CreditService.php:61-66](app/Services/Credit/CreditService.php:61-66)
- [app/Services/Credit/CreditService.php:82-87](app/Services/Credit/CreditService.php:82-87)
- [app/Services/Credit/CreditService.php:161-165](app/Services/Credit/CreditService.php:161-165)

#### Applying Credits

Credits can be applied to invoices to reduce the invoice balance:

```mermaid
flowchart TD
    A["Select Credit to Apply"] --> B["Choose Invoice"]
    B --> C["Specify Amount to Apply"]
    C --> D["Apply Credit"]
    D --> E{"Full Credit Amount Applied?"}
    E -->|Yes| F["Mark Credit as Applied"]
    E -->|No| G["Mark Credit as Partially Applied"]
```

When credits are applied, the system:
1. Reduces the credit balance
2. Reduces the invoice balance
3. Creates a payment record linking the credit and invoice
4. Updates credit status based on remaining balance

Sources:
- [app/Services/Credit/CreditService.php:168-175](app/Services/Credit/CreditService.php:168-175)
- [app/Services/Credit/CreditService.php:111-159](app/Services/Credit/CreditService.php:111-159)

#### Credit Refunds

For accounting purposes, credits can be marked as "paid" which generates a negative payment record. This is particularly useful for recording actual money refunded to clients:

```mermaid
sequenceDiagram
    participant U as User
    participant CS as CreditService
    participant C as Credit Model
    participant P as Payment Model
    participant Cl as Client Model

    U->>CS: markPaid()
    CS->>C: markSent()
    CS->>C: updateBalance(adjustment)
    CS->>C: updatePaidToDate(adjustment)
    CS->>C: setStatus(STATUS_APPLIED)
    CS->>P: Create negative payment
    P->>C: Attach credit to payment
    CS->>Cl: updatePaidToDate(adjustment)
    CS->>Cl: adjustCreditBalance()
```

Sources:
- [app/Services/Credit/CreditService.php:111-159](app/Services/Credit/CreditService.php:111-159)
- [app/Http/Controllers/CreditController.php:667-676](app/Http/Controllers/CreditController.php:667-676)

## 4. Integration with Other Components

### 4.1 Quote-to-Invoice Conversion

When a quote is converted to an invoice, the system:

1. Creates a new invoice based on the quote data
2. Links the invoice to the quote
3. Sets the quote status to "Converted"
4. Optionally sends the new invoice to the client

```mermaid
flowchart LR
    subgraph "Quote Entity"
        Q_Data["Quote Data"]
        Q_Status["Status = Quote::STATUS_CONVERTED"]
        Q_Invoice["invoice_id = new_invoice_id"]
    end

    subgraph "Invoice Entity"
        I_Data["Invoice Data copied from Quote"]
        I_Quote["quote_id = quote_id"]
        I_Status["Status = Invoice::STATUS_DRAFT/SENT"]
    end

    Q_Data --> I_Data
    I_Quote --> Q_Invoice
    ConversionProcess["QuoteService::convert()"] --> Q_Status
```

Sources:
- [app/Services/Quote/QuoteService.php:58-76](app/Services/Quote/QuoteService.php:58-76)
- [app/Services/Quote/QuoteService.php:164-171](app/Services/Quote/QuoteService.php:164-171)
- [app/Factory/CloneQuoteToInvoiceFactory.php](app/Factory/CloneQuoteToInvoiceFactory.php)

### 4.2 Credit-to-Payment Integration

When credits are applied to invoices, the system creates payment records to track the application:

```mermaid
flowchart TD
    subgraph "Credit Application"
        C["Credit"]
        I["Invoice"]
        P["Payment Record"]
        
        C -->|"reduces balance"| C
        I -->|"reduces balance"| I
        P -->|"links"| C
        P -->|"links"| I
    end

    subgraph "Models & Tables"
        Credit["Credit Model"]
        Invoice["Invoice Model"]
        Payment["Payment Model"]
        Paymentable["Paymentable Pivot"]
        
        Credit --- Paymentable
        Invoice --- Paymentable
        Payment --- Paymentable
    end
```

Sources:
- [app/Models/Payment.php:232-236](app/Models/Payment.php:232-236)
- [app/Services/Credit/CreditService.php:168-175](app/Services/Credit/CreditService.php:168-175)

## 5. Common Operations and Examples

### 5.1 Creating a Quote

The quote creation process involves:

1. Creating a quote record with client information and line items
2. Applying a quote number
3. Creating invitations for client contacts
4. Optionally sending the quote to the client

Sources:
- [app/Http/Controllers/QuoteController.php:215-230](app/Http/Controllers/QuoteController.php:215-230)
- [app/Services/Quote/QuoteService.php:104-111](app/Services/Quote/QuoteService.php:104-111)

### 5.2 Approving and Converting a Quote

When a client approves a quote:

1. The quote status is updated to "Approved"
2. If auto-convert is enabled, the quote is converted to an invoice
3. Otherwise, it can be manually converted later

Sources:
- [app/Services/Quote/QuoteService.php:127-147](app/Services/Quote/QuoteService.php:127-147)
- [app/Http/Controllers/QuoteController.php:557-568](app/Http/Controllers/QuoteController.php:557-568)

### 5.3 Creating and Applying Credits

Credits can be created manually or from refunds and then applied to invoices:

1. Create a credit record with client information and line items
2. Apply the credit to one or more invoices
3. The credit status updates based on the remaining balance

Sources:
- [app/Http/Controllers/CreditController.php:201-222](app/Http/Controllers/CreditController.php:201-222)
- [app/Services/Credit/CreditService.php:168-175](app/Services/Credit/CreditService.php:168-175)

### 5.4 Processing Refunds with Credits

When refunding a client:

1. Create a credit (or use an existing one)
2. Mark the credit as "paid" to record the actual refund
3. This creates a negative payment record for accounting purposes

Sources:
- [app/Services/Credit/CreditService.php:111-159](app/Services/Credit/CreditService.php:111-159)
- [app/Http/Controllers/CreditController.php:667-676](app/Http/Controllers/CreditController.php:667-676)

## 6. Summary

The Quote and Credit Management system provides a robust framework for handling pre-sale quotes and post-sale credits in the invoicing workflow. Quotes can be seamlessly converted to invoices when approved, while credits provide flexibility for handling refunds, overpayments, and adjustments to invoices.

---

# Page: Subscription Management

# Subscription Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/DataMapper/Billing/WebhookConfiguration.php](app/DataMapper/Billing/WebhookConfiguration.php)
- [app/Http/Controllers/ClientPortal/PaymentController.php](app/Http/Controllers/ClientPortal/PaymentController.php)
- [app/Http/Controllers/ClientPortal/SubscriptionPlanSwitchController.php](app/Http/Controllers/ClientPortal/SubscriptionPlanSwitchController.php)
- [app/Http/Middleware/ValidateSignature.php](app/Http/Middleware/ValidateSignature.php)
- [app/Http/Requests/ClientPortal/Subscriptions/ShowPlanSwitchRequest.php](app/Http/Requests/ClientPortal/Subscriptions/ShowPlanSwitchRequest.php)
- [app/Jobs/Ledger/UpdateLedger.php](app/Jobs/Ledger/UpdateLedger.php)
- [app/Jobs/Subscription/CleanStaleInvoiceOrder.php](app/Jobs/Subscription/CleanStaleInvoiceOrder.php)
- [app/Livewire/BillingPortalPurchase.php](app/Livewire/BillingPortalPurchase.php)
- [app/Livewire/BillingPortalPurchasev2.php](app/Livewire/BillingPortalPurchasev2.php)
- [app/Mail/Ninja/StripeConnectFailed.php](app/Mail/Ninja/StripeConnectFailed.php)
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php](app/PaymentDrivers/Authorize/AuthorizeCreditCard.php)
- [app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php](app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php)
- [app/PaymentDrivers/AuthorizePaymentDriver.php](app/PaymentDrivers/AuthorizePaymentDriver.php)
- [app/PaymentDrivers/BaseDriver.php](app/PaymentDrivers/BaseDriver.php)
- [app/Services/Credit/ApplyPayment.php](app/Services/Credit/ApplyPayment.php)
- [app/Services/Invoice/AddGatewayFee.php](app/Services/Invoice/AddGatewayFee.php)
- [app/Services/Invoice/ApplyPayment.php](app/Services/Invoice/ApplyPayment.php)
- [app/Services/Invoice/ApplyPaymentAmount.php](app/Services/Invoice/ApplyPaymentAmount.php)
- [app/Services/Invoice/AutoBillInvoice.php](app/Services/Invoice/AutoBillInvoice.php)
- [app/Services/Invoice/InvoiceService.php](app/Services/Invoice/InvoiceService.php)
- [app/Services/Invoice/MarkPaid.php](app/Services/Invoice/MarkPaid.php)
- [app/Services/Invoice/MarkSent.php](app/Services/Invoice/MarkSent.php)
- [app/Services/Payment/UpdateInvoicePayment.php](app/Services/Payment/UpdateInvoicePayment.php)
- [app/Services/Subscription/SubscriptionService.php](app/Services/Subscription/SubscriptionService.php)
- [app/Services/Subscription/ZeroCostProduct.php](app/Services/Subscription/ZeroCostProduct.php)
- [database/migrations/2021_03_23_233844_add_nullable_constraint_to_recurring_invoice_id.php](database/migrations/2021_03_23_233844_add_nullable_constraint_to_recurring_invoice_id.php)
- [resources/js/clients/payment_methods/authorize-authorize-card.js](resources/js/clients/payment_methods/authorize-authorize-card.js)
- [resources/js/clients/payments/authorize-credit-card-payment.js](resources/js/clients/payments/authorize-credit-card-payment.js)
- [resources/views/billing-portal/purchase.blade.php](resources/views/billing-portal/purchase.blade.php)
- [resources/views/billing-portal/purchasev2.blade.php](resources/views/billing-portal/purchasev2.blade.php)
- [resources/views/errors/guest.blade.php](resources/views/errors/guest.blade.php)
- [resources/views/portal/ninja2020/components/livewire/billing-portal-purchase.blade.php](resources/views/portal/ninja2020/components/livewire/billing-portal-purchase.blade.php)
- [resources/views/portal/ninja2020/components/livewire/billing-portal-purchasev2.blade.php](resources/views/portal/ninja2020/components/livewire/billing-portal-purchasev2.blade.php)
- [resources/views/portal/ninja2020/components/livewire/subscription-plan-switch.blade.php](resources/views/portal/ninja2020/components/livewire/subscription-plan-switch.blade.php)
- [resources/views/portal/ninja2020/subscriptions/switch.blade.php](resources/views/portal/ninja2020/subscriptions/switch.blade.php)

</details>



## Purpose and Scope

This document describes the Subscription Management system in Invoice Ninja, which enables recurring billing through configurable subscription plans. This system allows for creating and managing subscription plans, processing subscription purchases, handling free trials, applying promo codes, and managing plan changes (upgrades/downgrades). For information about payment processing in general, see [Payment System](#5) and [Payment Processing Architecture](#5.1).

## Overview

The Subscription Management system provides a way for businesses to offer recurring services to their clients. Clients can purchase subscriptions, which will generate recurring invoices at specified intervals. The system supports various features such as:

- One-time and recurring product offerings
- Free trials with configurable durations
- Promo codes and discounts
- Per-seat pricing with quantity selection
- Plan switching with prorated credits/charges
- Automatic billing with saved payment methods

Sources: [app/Services/Subscription/SubscriptionService.php:52-93](), [app/Services/Invoice/InvoiceService.php:31-36]()

## Subscription Components

### Subscription Model

A Subscription represents a service plan template that can be purchased by clients. It contains:

- Basic details (name, description)
- Product configuration (one-time and recurring products)
- Pricing information
- Trial settings
- Promo code settings
- Auto-billing preferences

### Diagram: Subscription Entity Relationships

```mermaid
graph TD
    Subscription["Subscription"] -->|"generates"| RecurringInvoice
    RecurringInvoice -->|"produces"| Invoice
    Invoice -->|"receives"| Payment
    Client -->|"subscribes to"| Subscription
    Subscription -->|"contains"| Product["Products (one-time/recurring)"]
    Payment -->|"tracked by"| PaymentHash
    PaymentHash -->|"references"| Invoice
    Credit -->|"applied to"| Invoice
    Payment -->|"can use"| Credit
    ClientGatewayToken -->|"used for"| Payment
    RecurringInvoice -->|"stores"| SubscriptionId["subscription_id"]
    Invoice -->|"may have"| SubscriptionId
```

Sources: [app/Services/Subscription/SubscriptionService.php:52-93](), [app/Models/Subscription.php (implied)](), [app/PaymentDrivers/BaseDriver.php:370-386]()

## Subscription Purchase Flow

When a client purchases a subscription, the system follows a defined workflow to process the purchase and establish the recurring billing relationship.

### Diagram: Subscription Purchase Workflow

```mermaid
sequenceDiagram
    participant Client
    participant BillingPortal["Billing Portal Component"]
    participant SubscriptionService
    participant InvoiceService
    participant PaymentProcessor
    
    Client->>BillingPortal: Select subscription plan
    Note over BillingPortal: Livewire component handles UI
    BillingPortal->>Client: Request authentication or registration
    Client->>BillingPortal: Provide credentials
    Note over BillingPortal: Validates required fields
    BillingPortal->>BillingPortal: Calculate final price
    
    alt Payment Required
        BillingPortal->>PaymentProcessor: Process payment
        PaymentProcessor->>SubscriptionService: completePurchase(payment_hash)
        
        alt Payment Successful
            SubscriptionService->>InvoiceService: Create/update invoice
            
            alt Recurring Products Exist
                SubscriptionService->>SubscriptionService: convertInvoiceToRecurring()
                SubscriptionService->>SubscriptionService: Start recurring cycle
            end
            
            SubscriptionService->>BillingPortal: Return confirmation
            BillingPortal->>Client: Show success page
        else Payment Failed
            PaymentProcessor->>BillingPortal: Return error
            BillingPortal->>Client: Show error message
        end
    else Trial or Zero-Cost
        BillingPortal->>SubscriptionService: startTrial() or handlePaymentNotRequired()
        SubscriptionService->>SubscriptionService: Create recurring invoice
        SubscriptionService->>BillingPortal: Return confirmation
        BillingPortal->>Client: Show success page
    end
```

Sources: [app/Services/Subscription/SubscriptionService.php:82-162](), [app/PaymentDrivers/BaseDriver.php:370-386](), [app/Livewire/BillingPortalPurchase.php](), [resources/views/portal/ninja2020/components/livewire/billing-portal-purchase.blade.php]()

## Subscription Lifecycle Management

### Starting a Trial

The system supports offering trial periods for subscriptions, where clients can experience the service before being charged:

1. A recurring invoice is created with next_send_date set to now + trial_duration
2. The invoice is marked with backup = 'is_trial' for tracking
3. A webhook event is triggered to notify external systems
4. The client is redirected to the recurring invoice page

Sources: [app/Services/Subscription/SubscriptionService.php:252-308]()

### Converting One-Time Purchases to Recurring

When a subscription includes recurring products, the system generates a recurring invoice template from the initial invoice:

```php
// Simplified example of conversion logic
$recurring_invoice = new RecurringInvoice();
$recurring_invoice->client_id = $client_id;
$recurring_invoice->line_items = $products;
$recurring_invoice->auto_bill = $this->subscription->auto_bill;
$recurring_invoice->auto_bill_enabled = ($this->subscription->auto_bill == 'always' || $this->subscription->auto_bill == 'optout');

// Start the recurring service
$recurring_invoice->service()->start()->save();
```

Sources: [app/Services/Subscription/SubscriptionService.php:100-135]()

### Plan Changes (Upgrades/Downgrades)

The subscription system supports changing between plans with proration of costs:

#### Diagram: Plan Change Workflow

```mermaid
flowchart TD
    Start["Client requests plan change"] --> CalcPrice["Calculate price difference"]
    CalcPrice --> Decision{"Upgrade or Downgrade?"}
    
    Decision -->|"Upgrade (Pay more)"| CreateInvoice["Create invoice for difference"]
    Decision -->|"Downgrade (Pay less)"| CreateCredit["Create credit for unused portion"]
    
    CreateInvoice --> ProcessPayment["Process payment"]
    CreateCredit --> ApplyCredit["Apply credit to new invoice"]
    
    ProcessPayment --> CreateNewRecurring["Create new recurring invoice"]
    ApplyCredit --> CreateNewRecurring
    
    CreateNewRecurring --> TriggerWebhook["Trigger webhook event"]
    TriggerWebhook --> Redirect["Redirect client to confirmation"]
```

The system uses the `calculateUpgradePriceV2()` method to determine the cost difference between plans, considering:
- Remaining value of current subscription
- Any outstanding credits
- The new plan's price

For downgrades (moving to a less expensive plan), the system creates a credit for the unused portion of the current subscription and applies it to the new plan.

Sources: [app/Services/Subscription/SubscriptionService.php:321-347](), [app/Services/Subscription/SubscriptionService.php:589-664]()

### Prorating Refunds and Charges

When changing plans, the system calculates prorated amounts based on time remaining:

```php
// Simplified example of proration calculation
$start_date = Carbon::parse($invoice->date);
$current_date = now();
$days_of_subscription_used = intval(abs($start_date->diffInDays($current_date)));
$days_in_frequency = $this->getDaysInFrequency();
$pro_rata_refund = round((($days_in_frequency - $days_of_subscription_used) / $days_in_frequency) * $amount, 2);
```

Sources: [app/Services/Subscription/SubscriptionService.php:418-446]()

## Auto-Billing System

The auto-billing system automatically charges clients for recurring subscriptions when they become due.

### Diagram: Auto-Billing Process

```mermaid
flowchart TD
    Start["Recurring invoice due"] --> CheckPayable{"Is invoice payable?"}
    
    CheckPayable -->|"No"| End["End process"]
    CheckPayable -->|"Yes"| MarkSent["Mark invoice as sent"]
    
    MarkSent --> CheckCredits{"Client has credits?"}
    CheckCredits -->|"Yes"| ApplyCredits["Apply credits to invoice"]
    CheckCredits -->|"No"| CheckUnapplied{"Client has unapplied payments?"}
    
    ApplyCredits --> CheckBalance{"Invoice balance = 0?"}
    CheckBalance -->|"Yes"| MarkPaid["Mark invoice as paid"] --> End
    CheckBalance -->|"No"| CheckUnapplied
    
    CheckUnapplied -->|"Yes"| ApplyUnapplied["Apply unapplied payments"]
    CheckUnapplied -->|"No"| CheckPaymentMethod{"Client has payment method?"}
    
    ApplyUnapplied --> CheckBalance2{"Invoice balance = 0?"}
    CheckBalance2 -->|"Yes"| MarkPaid
    CheckBalance2 -->|"No"| CheckPaymentMethod
    
    CheckPaymentMethod -->|"No"| SendReminder["Send payment reminder"] --> End
    CheckPaymentMethod -->|"Yes"| AddGatewayFee["Add gateway fee if applicable"]
    
    AddGatewayFee --> CreatePaymentHash["Create payment hash"]
    CreatePaymentHash --> ProcessPayment["Process payment with token"]
    
    ProcessPayment --> PaymentResult{"Payment successful?"}
    PaymentResult -->|"Yes"| FinalizePayment["Finalize payment & update invoice"]
    PaymentResult -->|"No"| HandleFailure["Log failure & notify client"]
    
    FinalizePayment --> End
    HandleFailure --> End
```

The auto-billing system performs several checks before attempting to charge a client:

1. Verifies the invoice is payable (not draft, not deleted)
2. Checks for and applies available credits
3. Checks for and applies unapplied payments
4. Retrieves a suitable payment method
5. Adds any applicable gateway fees
6. Processes the payment via the appropriate gateway

If a payment fails after three attempts, auto-billing is disabled for the invoice.

Sources: [app/Services/Invoice/AutoBillInvoice.php:45-184](), [app/PaymentDrivers/BaseDriver.php:236-239]()

## Payment Processing for Subscriptions

### Integration with Payment Gateways

Subscriptions integrate with the payment system through `ClientGatewayToken` objects, which store payment method information for recurring billing:

```php
// Simplified example of token billing
public function tokenBilling(ClientGatewayToken $cgt, PaymentHash $payment_hash)
{
    $amount = array_sum(array_column($payment_hash->invoices(), 'amount')) + $payment_hash->fee_total;
    
    // Process the payment through the gateway
    $payment = $this->createPayment([
        'amount' => $amount,
        'transaction_reference' => $transaction_id,
        'gateway_type_id' => $cgt->gateway_type_id
    ]);
    
    return $payment;
}
```

Sources: [app/PaymentDrivers/BaseDriver.php:236-239](), [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:151-203]()

### Handling Successful Purchases

When a subscription purchase is successful, the system:

1. Generates the appropriate invoice(s)
2. Creates a recurring invoice if needed
3. Associates the invoice with the subscription
4. Triggers webhook events for external integrations
5. Redirects the client to a confirmation page

Sources: [app/Services/Subscription/SubscriptionService.php:82-161](), [app/Http/Controllers/ClientPortal/PaymentController.php:193-217]()

## Frontend Components

The subscription purchase flow is primarily handled by Livewire components that manage the client-side interaction:

### BillingPortalPurchase Component

This component handles the subscription purchase UI and workflow:

1. Displays subscription details and pricing
2. Handles user authentication/registration
3. Collects required client information
4. Presents payment method options
5. Manages the payment processing flow

Sources: [app/Livewire/BillingPortalPurchase.php](), [resources/views/portal/ninja2020/components/livewire/billing-portal-purchase.blade.php]()

### SubscriptionPlanSwitch Component

This component facilitates changing between subscription plans:

1. Shows comparison between current and target plan
2. Calculates price differences
3. Manages credits for downgrades
4. Handles payment processing for upgrades

Sources: [app/Http/Controllers/ClientPortal/SubscriptionPlanSwitchController.php](), [resources/views/portal/ninja2020/components/livewire/subscription-plan-switch.blade.php]()

## Technical Implementation Details

### Key Methods in SubscriptionService

| Method | Purpose |
|--------|---------|
| `completePurchase()` | Finalizes subscription purchase after payment |
| `startTrial()` | Creates a trial subscription with deferred billing |
| `calculateUpgradePriceV2()` | Calculates cost difference between plans |
| `createChangePlanCreditV2()` | Generates credits when downgrading plans |
| `createChangePlanInvoice()` | Creates invoices for plan upgrades |
| `calculateProRataRefund()` | Calculates refunds for unused subscription time |
| `getDaysInFrequency()` | Determines billing period length in days |

Sources: [app/Services/Subscription/SubscriptionService.php]()

### Webhook Integration

The subscription system includes webhook functionality to notify external systems about subscription events:

```php
// Webhook context for subscription events
$context = [
    'context' => 'recurring_purchase',
    'recurring_invoice' => $recurring_invoice->hashed_id,
    'invoice' => $this->encodePrimaryKey($payment_hash->fee_invoice_id),
    'client' => $recurring_invoice->client->hashed_id,
    'subscription' => $this->subscription->hashed_id,
    'contact' => $contact_id,
    'account_key' => $recurring_invoice->client->custom_value2,
];

// Trigger the webhook with the context
$this->triggerWebhook($context);
```

Events that trigger webhooks include:
- Subscription purchases
- Trial starts
- Plan changes
- Subscription cancellations

Sources: [app/Services/Subscription/SubscriptionService.php:126-140](), [app/Utils/Traits/SubscriptionHooker.php (implied)]()

## Handling Special Cases

### Subscription with Zero Cost

When a subscription has no cost (e.g., free tier), the system:
1. Skips the payment process
2. Creates the necessary recurring invoice
3. Sets the appropriate status and schedules
4. Handles webhook notifications

Sources: [app/Services/Subscription/ZeroCostProduct.php]()

### Cleaning Up Stale Subscription Invoices

A background job manages cleanup of stale subscription-related invoices:

1. Deletes proforma invoices that haven't been paid
2. Removes unpaid gateway fees from invoices
3. Corrects fee status for partially paid invoices

Sources: [app/Jobs/Subscription/CleanStaleInvoiceOrder.php:42-158]()

## Conclusion

The Subscription Management system in Invoice Ninja provides a comprehensive solution for recurring billing. It handles the entire subscription lifecycle from initial purchase through renewal and plan changes, with support for trials, promo codes, and automatic billing. The system integrates closely with the payment processing, invoice, and client modules to provide a seamless experience for both businesses and their clients.

---

# Page: Data Migration

# Data Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Commands/HostedMigrations.php](app/Console/Commands/HostedMigrations.php)
- [app/Console/Commands/ImportMigrations.php](app/Console/Commands/ImportMigrations.php)
- [app/Console/Commands/MobileLocalization.php](app/Console/Commands/MobileLocalization.php)
- [app/Console/Commands/TranslationsExport.php](app/Console/Commands/TranslationsExport.php)
- [app/Exceptions/MigrationValidatorFailed.php](app/Exceptions/MigrationValidatorFailed.php)
- [app/Exceptions/NonExistingMigrationFile.php](app/Exceptions/NonExistingMigrationFile.php)
- [app/Exceptions/ProcessingMigrationArchiveFailed.php](app/Exceptions/ProcessingMigrationArchiveFailed.php)
- [app/Exceptions/ResourceDependencyMissing.php](app/Exceptions/ResourceDependencyMissing.php)
- [app/Exceptions/ResourceNotAvailableForMigration.php](app/Exceptions/ResourceNotAvailableForMigration.php)
- [app/Http/Controllers/MigrationController.php](app/Http/Controllers/MigrationController.php)
- [app/Http/Requests/Migration/UploadMigrationFileRequest.php](app/Http/Requests/Migration/UploadMigrationFileRequest.php)
- [app/Jobs/Util/Import.php](app/Jobs/Util/Import.php)
- [app/Jobs/Util/StartMigration.php](app/Jobs/Util/StartMigration.php)
- [app/Mail/BouncedEmail.php](app/Mail/BouncedEmail.php)
- [app/Mail/DownloadInvoices.php](app/Mail/DownloadInvoices.php)
- [app/Mail/ExistingMigration.php](app/Mail/ExistingMigration.php)
- [app/Mail/MigrationCompleted.php](app/Mail/MigrationCompleted.php)
- [app/Mail/MigrationFailed.php](app/Mail/MigrationFailed.php)
- [app/Mail/TestMailServer.php](app/Mail/TestMailServer.php)
- [app/Models/Credit.php](app/Models/Credit.php)
- [app/Models/Expense.php](app/Models/Expense.php)
- [app/Models/Invoice.php](app/Models/Invoice.php)
- [app/Models/Payment.php](app/Models/Payment.php)
- [app/Models/Product.php](app/Models/Product.php)
- [app/Models/PurchaseOrder.php](app/Models/PurchaseOrder.php)
- [app/Models/Quote.php](app/Models/Quote.php)
- [app/Models/RecurringInvoice.php](app/Models/RecurringInvoice.php)
- [app/Models/RecurringQuote.php](app/Models/RecurringQuote.php)
- [app/Models/Task.php](app/Models/Task.php)
- [app/Repositories/Migration/InvoiceMigrationRepository.php](app/Repositories/Migration/InvoiceMigrationRepository.php)
- [app/Repositories/Migration/PaymentMigrationRepository.php](app/Repositories/Migration/PaymentMigrationRepository.php)
- [app/Transformers/CreditTransformer.php](app/Transformers/CreditTransformer.php)
- [app/Transformers/ExpenseTransformer.php](app/Transformers/ExpenseTransformer.php)
- [app/Transformers/InvoiceTransformer.php](app/Transformers/InvoiceTransformer.php)
- [app/Transformers/PaymentTransformer.php](app/Transformers/PaymentTransformer.php)
- [app/Transformers/ProductTransformer.php](app/Transformers/ProductTransformer.php)
- [app/Transformers/PurchaseOrderTransformer.php](app/Transformers/PurchaseOrderTransformer.php)
- [app/Transformers/QuoteTransformer.php](app/Transformers/QuoteTransformer.php)
- [app/Transformers/RecurringInvoiceTransformer.php](app/Transformers/RecurringInvoiceTransformer.php)
- [app/Transformers/RecurringQuoteTransformer.php](app/Transformers/RecurringQuoteTransformer.php)
- [database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php](database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php)
- [database/migrations/2023_07_06_063512_update_designs.php](database/migrations/2023_07_06_063512_update_designs.php)
- [resources/views/email/migration/failed.blade.php](resources/views/email/migration/failed.blade.php)
- [tests/Feature/MigrationTest.php](tests/Feature/MigrationTest.php)
- [tests/Unit/Migration/ImportTest.php](tests/Unit/Migration/ImportTest.php)
- [tests/Unit/Migration/migration.json](tests/Unit/Migration/migration.json)
- [tests/Unit/Migration/migration.zip](tests/Unit/Migration/migration.zip)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the data migration system in Invoice Ninja. It explains how data from other sources (particularly previous versions of Invoice Ninja) can be imported into the current system. This includes the migration workflow, key components, supported entity types, and process details.

For information about subscription migration specifically, see [Subscription Management](#4.4).

## Migration System Overview

The data migration system allows users to import data from external sources, particularly from previous versions of Invoice Ninja, into the current application. The system uses a standardized JSON file format contained in a ZIP archive to transfer data between systems.

### Key Concepts

- **Migration File**: A ZIP archive containing a JSON file with structured data for import
- **Migration Job**: Background process that handles extracting and processing the migration file
- **Entity Types**: Different types of data that can be migrated (clients, invoices, payments, etc.)
- **Transformations**: Processes to convert external data into the format expected by the current system

## Architecture

```mermaid
graph TD
    subgraph "User Interface"
        A["Migration Upload Form"]
    end

    subgraph "Controller Layer"
        B["MigrationController"]
    end

    subgraph "Job Queue"
        C["StartMigration Job"]
        D["Import Job"]
    end

    subgraph "Repositories"
        E["InvoiceMigrationRepository"]
        F["PaymentMigrationRepository"]
    end

    subgraph "Database"
        G["Company Data"]
        H["Client Data"]
        I["Invoice Data"]
        J["Payment Data"]
        K["Other Entities"]
    end

    A -->|"Upload ZIP"| B
    B -->|"Dispatch"| C
    C -->|"Extract & Process"| D
    D -->|"Process Invoices"| E
    D -->|"Process Payments"| F
    E -->|"Save"| I
    F -->|"Save"| J
    D -->|"Save Company"| G
    D -->|"Save Clients"| H
    D -->|"Save Other Data"| K
```

Sources:
- [app/Jobs/Util/Import.php:198-283]()
- [app/Jobs/Util/StartMigration.php:81-167]()
- [app/Http/Controllers/MigrationController.php:216-460]()

## Migration Workflow

The migration process follows these steps:

1. **Upload Migration File**: User uploads a ZIP archive containing a migration.json file
2. **Validate & Initialize**: System validates the file and initializes the migration process
3. **Queue Migration Job**: A background job is created to handle the migration
4. **Extract Archive**: The ZIP file is extracted to access the JSON data
5. **Process Entities**: Each entity type is processed in a specific order to maintain data integrity
6. **Create Records**: New records are created in the database
7. **Process Relationships**: Relationships between entities are established
8. **Complete Migration**: Cleanup is performed and notification is sent

```mermaid
sequenceDiagram
    participant User
    participant Controller as MigrationController
    participant StartJob as StartMigration Job
    participant ImportJob as Import Job
    participant DB as Database

    User->>Controller: Upload migration ZIP
    Controller->>Controller: Validate & prepare
    Controller->>StartJob: Dispatch job
    StartJob->>StartJob: Extract archive
    StartJob->>ImportJob: Process migration.json
    ImportJob->>ImportJob: Process account settings
    ImportJob->>ImportJob: Process company data
    ImportJob->>ImportJob: Process users
    ImportJob->>ImportJob: Process clients
    ImportJob->>ImportJob: Process products
    ImportJob->>ImportJob: Process invoices
    ImportJob->>ImportJob: Process payments
    ImportJob->>ImportJob: Process other entities
    ImportJob->>DB: Save all data
    ImportJob->>User: Send completion email
```

Sources:
- [app/Http/Controllers/MigrationController.php:216-294]()
- [app/Jobs/Util/StartMigration.php:81-167]()
- [app/Jobs/Util/Import.php:198-283]()

## Key Components

### Import Job

The `Import` job is the core component responsible for processing the migration data. It iterates through each entity type and calls the appropriate method to process and save the data.

The `Import` class defines an array of available imports, which determines what entity types can be migrated and in what order:

```php
private $available_imports = [
    'account',
    'company',
    'users',
    'payment_terms',
    'tax_rates',
    'clients',
    'company_gateways',
    'client_gateway_tokens',
    'vendors',
    'projects',
    'products',
    'credits',
    'recurring_invoices',
    'invoices',
    'quotes',
    'payments',
    'expense_categories',
    'task_statuses',
    'expenses',
    'recurring_expenses',
    'tasks',
    'documents',
    'activities',
];
```

For each entity type, there is a corresponding method in the `Import` class that handles the specific processing and transformation needed for that entity.

Sources:
- [app/Jobs/Util/Import.php:118-142]()
- [app/Jobs/Util/Import.php:198-283]()

### StartMigration Job

The `StartMigration` job is responsible for initiating the migration process. It:

1. Extracts the ZIP archive
2. Validates the migration file
3. Calls the `Import` job to process the data
4. Handles exceptions and sends notifications

The job includes error handling for various migration-related exceptions such as:
- `ClientHostedMigrationException`
- `NonExistingMigrationFile`
- `ProcessingMigrationArchiveFailed`
- `ResourceNotAvailableForMigration`
- `MigrationValidatorFailed`
- `ResourceDependencyMissing`

Sources:
- [app/Jobs/Util/StartMigration.php:81-167]()

### MigrationController

The `MigrationController` provides HTTP endpoints for migration operations. The main endpoints include:

1. `startMigration`: Initiates the migration process
2. `purgeCompany`: Removes a company and all its data
3. `purgeCompanySaveSettings`: Removes company data but preserves settings

When handling migration requests, the controller performs several checks:
- Validates the company count limit (max 10 companies)
- Checks for existing companies with the same company key
- Handles force flags for overwriting existing data

Sources:
- [app/Http/Controllers/MigrationController.php:81-108]()
- [app/Http/Controllers/MigrationController.php:176-214]()
- [app/Http/Controllers/MigrationController.php:216-460]()

### Migration Repositories

Specialized repositories handle the migration of specific entity types:

1. **InvoiceMigrationRepository**: Handles invoices, recurring invoices, and quotes
2. **PaymentMigrationRepository**: Processes payments and related data

These repositories contain custom logic for handling the specific requirements of each entity type, including transforming data formats and maintaining relationships.

Sources:
- [app/Repositories/Migration/InvoiceMigrationRepository.php]()
- [app/Repositories/Migration/PaymentMigrationRepository.php:55-72]()

## Supported Entities for Migration

The system can migrate the following entity types:

| Entity Type | Description | Primary Model | Related Models |
|-------------|-------------|---------------|----------------|
| Account | User account settings | Account | - |
| Company | Company information and settings | Company | - |
| Users | System users | User | UserCompany |
| Payment Terms | Standard payment terms | PaymentTerm | - |
| Tax Rates | Tax configurations | TaxRate | - |
| Clients | Customer records | Client | ClientContact |
| Company Gateways | Payment gateway configurations | CompanyGateway | - |
| Vendors | Supplier records | Vendor | VendorContact |
| Projects | Project information | Project | - |
| Products | Product catalog | Product | - |
| Credits | Credit notes | Credit | CreditInvitation |
| Recurring Invoices | Recurring billing templates | RecurringInvoice | RecurringInvoiceInvitation |
| Invoices | Invoice records | Invoice | InvoiceInvitation |
| Quotes | Quote/proposal records | Quote | QuoteInvitation |
| Payments | Payment records | Payment | Paymentable |
| Expenses | Expense records | Expense | - |
| Tasks | Task records | Task | - |
| Documents | File attachments | Document | - |

Sources:
- [app/Jobs/Util/Import.php:118-142]()
- [app/Models/Invoice.php:140-828]()
- [app/Models/RecurringInvoice.php:129-759]()
- [app/Models/Quote.php:118-506]()
- [app/Models/Payment.php:97-511]()
- [app/Models/Credit.php:131-714]()
- [app/Models/Task.php:102-450]()

## Entity Relationships

The migration system must maintain the relationships between different entities. This diagram shows the key relationships:

```mermaid
graph TD
    subgraph "Core Entities"
        Company["Company"]
        Client["Client"]
        User["User"]
        Vendor["Vendor"]
    end

    subgraph "Financial Documents"
        Invoice["Invoice"]
        RecurringInvoice["RecurringInvoice"]
        Quote["Quote"]
        Credit["Credit"]
        Payment["Payment"]
    end

    subgraph "Supporting Entities"
        Product["Product"]
        Task["Task"]
        Project["Project"]
        Expense["Expense"]
        Document["Document"]
    end

    Company -->|"has many"| Client
    Company -->|"has many"| User
    Company -->|"has many"| Invoice
    Company -->|"has many"| Quote
    Company -->|"has many"| Credit
    Company -->|"has many"| Payment
    Company -->|"has many"| Product
    Company -->|"has many"| Vendor
    
    Client -->|"has many"| Invoice
    Client -->|"has many"| Quote
    Client -->|"has many"| Credit
    Client -->|"has many"| Payment
    
    Invoice -->|"has many"| Document
    Invoice -->|"has many"| Payment
    Invoice <-->|"may have"| Quote
    
    Task -->|"belongs to"| Project
    Expense -->|"may belong to"| Invoice
    
    RecurringInvoice -->|"generates"| Invoice
```

Sources:
- [app/Models/Invoice.php:298-435]()
- [app/Models/RecurringInvoice.php:331-385]()
- [app/Models/Quote.php:244-307]()
- [app/Models/Payment.php:187-258]()
- [app/Models/Credit.php:251-313]()
- [app/Models/Task.php:154-210]()

## Migration Process In Detail

### Pre-Migration Checks

Before the migration begins, the system performs several checks:

1. Validate the ZIP file format
2. Check company limits (max 10 companies in hosted version)
3. Check for existing companies with the same company key
4. Validate migration force flag if overwriting existing data

Sources:
- [app/Http/Controllers/MigrationController.php:260-346]()

### Processing Order

The migration follows a specific processing order to ensure data integrity:

1. Account settings
2. Company information
3. Users
4. Tax rates and payment terms
5. Clients and vendors
6. Products and projects
7. Financial documents (invoices, quotes, credits)
8. Payments and expenses
9. Supporting data (tasks, documents, activities)

This order ensures that dependent entities are created before the entities that reference them.

Sources:
- [app/Jobs/Util/Import.php:118-142]()
- [app/Jobs/Util/Import.php:218-228]()

### ID Mapping

During migration, the system maintains a mapping between original entity IDs and newly created entity IDs. This is crucial for maintaining relationships between entities.

```php
// Example of ID mapping in the Import class
$this->ids['clients'][$key] = [
    'old' => $resource['id'],
    'new' => $client->id,
];
```

This mapping is used when processing related entities to ensure correct relationships are maintained.

Sources:
- [app/Jobs/Util/Import.php:802-807]()
- [app/Jobs/Util/Import.php:1075-1087]()

### Handling Company Data

Company data migration includes:

1. Basic company information
2. Company settings (invoice design, email settings, etc.)
3. Custom fields
4. Company logo

The system performs transformations to ensure compatibility with the current version, such as updating field names and formats.

Sources:
- [app/Jobs/Util/Import.php:408-487]()
- [app/Jobs/Util/Import.php:528-566]()

### Client Migration

Client migration includes:

1. Client basic information
2. Client contacts
3. Client settings
4. Custom fields
5. Client-specific metadata

The system ensures unique client numbers and establishes the primary contact relationship.

Sources:
- [app/Jobs/Util/Import.php:730-824]()

### Financial Document Migration

Invoice, quote, and credit migration includes:

1. Document headers and line items
2. Document settings and metadata
3. Document invitations
4. Related documents and files
5. Document status and balances

The system properly handles document status, dates, and calculations.

Sources:
- [app/Jobs/Util/Import.php:1099-1178]()
- [app/Repositories/Migration/InvoiceMigrationRepository.php]()

### Payment Processing

Payment migration includes:

1. Payment basic information
2. Payment methods and metadata
3. Applied amounts to invoices or credits
4. Payment status and related transactions

The system ensures payments are correctly linked to invoices and credits.

Sources:
- [app/Jobs/Util/Import.php:2047-2108]()
- [app/Repositories/Migration/PaymentMigrationRepository.php:55-72]()

## Post-Migration Tasks

After the migration is complete, the system performs several tasks:

1. Set initial company ledger balances
2. Update client balances
3. Create default task statuses
4. Send notification email
5. Cleanup temporary files

Sources:
- [app/Jobs/Util/Import.php:253-282]()
- [app/Jobs/Util/Import.php:320-337]()

## Troubleshooting

Common issues during migration include:

1. **Missing Dependencies**: When a referenced entity is not available in the migration data
2. **Validation Failures**: When imported data doesn't meet validation rules
3. **Incompatible Data Formats**: When data format differences exist between versions
4. **Duplicate Constraints**: When unique constraints are violated

The system logs detailed error information and sends email notifications when migrations fail, with specifics about the failure reason.

Sources:
- [app/Jobs/Util/StartMigration.php:137-162]()
- [app/Mail/MigrationFailed.php]()

## Conclusion

The data migration system provides a robust mechanism for importing data from previous Invoice Ninja versions or other systems. By following a structured approach with proper dependency handling, the system maintains data integrity throughout the migration process.

---

# Page: Payment System

# Payment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/ClientPortal/PaymentController.php](app/Http/Controllers/ClientPortal/PaymentController.php)
- [app/Http/Controllers/ClientPortal/PaymentMethodController.php](app/Http/Controllers/ClientPortal/PaymentMethodController.php)
- [app/Jobs/Ledger/UpdateLedger.php](app/Jobs/Ledger/UpdateLedger.php)
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php](app/PaymentDrivers/Authorize/AuthorizeCreditCard.php)
- [app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php](app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php)
- [app/PaymentDrivers/AuthorizePaymentDriver.php](app/PaymentDrivers/AuthorizePaymentDriver.php)
- [app/PaymentDrivers/BaseDriver.php](app/PaymentDrivers/BaseDriver.php)
- [app/PaymentDrivers/Stripe/ACH.php](app/PaymentDrivers/Stripe/ACH.php)
- [app/PaymentDrivers/Stripe/BrowserPay.php](app/PaymentDrivers/Stripe/BrowserPay.php)
- [app/PaymentDrivers/Stripe/Charge.php](app/PaymentDrivers/Stripe/Charge.php)
- [app/PaymentDrivers/Stripe/CreditCard.php](app/PaymentDrivers/Stripe/CreditCard.php)
- [app/PaymentDrivers/StripePaymentDriver.php](app/PaymentDrivers/StripePaymentDriver.php)
- [app/Services/Credit/ApplyPayment.php](app/Services/Credit/ApplyPayment.php)
- [app/Services/Invoice/AddGatewayFee.php](app/Services/Invoice/AddGatewayFee.php)
- [app/Services/Invoice/ApplyPayment.php](app/Services/Invoice/ApplyPayment.php)
- [app/Services/Invoice/ApplyPaymentAmount.php](app/Services/Invoice/ApplyPaymentAmount.php)
- [app/Services/Invoice/AutoBillInvoice.php](app/Services/Invoice/AutoBillInvoice.php)
- [app/Services/Invoice/InvoiceService.php](app/Services/Invoice/InvoiceService.php)
- [app/Services/Invoice/MarkPaid.php](app/Services/Invoice/MarkPaid.php)
- [app/Services/Invoice/MarkSent.php](app/Services/Invoice/MarkSent.php)
- [app/Services/Payment/UpdateInvoicePayment.php](app/Services/Payment/UpdateInvoicePayment.php)
- [public/js/clients/payments/stripe-browserpay.js](public/js/clients/payments/stripe-browserpay.js)
- [resources/js/clients/payment_methods/authorize-authorize-card.js](resources/js/clients/payment_methods/authorize-authorize-card.js)
- [resources/js/clients/payments/authorize-credit-card-payment.js](resources/js/clients/payments/authorize-credit-card-payment.js)
- [resources/js/clients/payments/stripe-browserpay.js](resources/js/clients/payments/stripe-browserpay.js)
- [resources/views/portal/ninja2020/gateways/stripe/browser_pay/pay.blade.php](resources/views/portal/ninja2020/gateways/stripe/browser_pay/pay.blade.php)
- [tests/Unit/EncryptionSettingsTest.php](tests/Unit/EncryptionSettingsTest.php)

</details>



The Payment System in Invoice Ninja manages the entire lifecycle of payment processing, from offering payment options to clients through handling transactions with various payment gateways and ensuring invoices are properly updated after payments. This page covers the architecture and key components of the payment system, payment flows, gateway integrations, and core processes.

For information about specific invoice operations, see [Invoice Management](#4.2), and for subscription-related payments, see [Subscription Management](#4.4).

## Architecture Overview

The Payment System is built on a flexible driver-based architecture that allows for easy integration with different payment gateways. Each payment gateway is implemented as a driver with specific implementations for different payment methods.

```mermaid
graph TD
    subgraph "Client Interfaces"
        ClientPortal["Client Portal Interface"]
        AdminPanel["Admin Panel"]
    end
    
    subgraph "Controllers"
        PaymentController["PaymentController"]
        PaymentMethodController["PaymentMethodController"]
    end
    
    subgraph "Payment Drivers"
        BaseDriver["BaseDriver"]
        StripeDriver["StripePaymentDriver"]
        AuthorizeDriver["AuthorizePaymentDriver"]
    end
    
    subgraph "Payment Methods"
        CreditCard["CreditCard"]
        ACH["ACH"]
        BrowserPay["BrowserPay/ApplePay"]
        SEPA["SEPA"]
    end
    
    subgraph "Invoice Services"
        InvoiceService["InvoiceService"]
        MarkPaid["MarkPaid"]
        AddGatewayFee["AddGatewayFee"]
        AutoBillInvoice["AutoBillInvoice"]
    end
    
    subgraph "Gateway APIs"
        StripeAPI["Stripe API"]
        AuthorizeAPI["Authorize.net API"]
    end
    
    ClientPortal --> PaymentController
    AdminPanel --> PaymentController
    ClientPortal --> PaymentMethodController
    
    PaymentController --> BaseDriver
    PaymentMethodController --> BaseDriver
    
    BaseDriver --> StripeDriver
    BaseDriver --> AuthorizeDriver
    
    StripeDriver --> CreditCard
    StripeDriver --> ACH
    StripeDriver --> BrowserPay
    StripeDriver --> SEPA
    AuthorizeDriver --> CreditCard
    
    PaymentController --> InvoiceService
    StripeDriver --> StripeAPI
    AuthorizeDriver --> AuthorizeAPI
    
    InvoiceService --> MarkPaid
    InvoiceService --> AddGatewayFee
    InvoiceService --> AutoBillInvoice
```

Sources:
- [app/PaymentDrivers/BaseDriver.php]()
- [app/PaymentDrivers/StripePaymentDriver.php]()
- [app/PaymentDrivers/AuthorizePaymentDriver.php]()
- [app/Http/Controllers/ClientPortal/PaymentController.php]()
- [app/Http/Controllers/ClientPortal/PaymentMethodController.php]()

## Core Components

### BaseDriver

The `BaseDriver` class serves as the foundation for all payment drivers and provides common functionality for payment processing, error handling, and gateway interactions.

```mermaid
classDiagram
    class BaseDriver {
        +company_gateway: CompanyGateway
        +client: Client
        +invitation: Invitation
        +payment_hash: PaymentHash
        +helpers: Helpers
        +refundable: bool
        +token_billing: bool
        +can_authorise_credit_card: bool
        +payment_method
        +init()
        +updateCustomer()
        +authorizeView(data)
        +authorizeResponse(request)
        +processPaymentView(data)
        +processPaymentResponse(request)
        +refund(Payment, amount, return_client_response)
        +tokenBilling(ClientGatewayToken, PaymentHash)
        +detach(ClientGatewayToken)
        +setPaymentMethod(payment_method_id)
        +createPayment(data, status)
        +confirmGatewayFee(data)
        +unWindGatewayFees(PaymentHash)
        +getContact()
        +storeGatewayToken(data, additional)
        +processInternallyFailedPayment(gateway, e)
        +sendFailureMail(error)
    }
```

Sources:
- [app/PaymentDrivers/BaseDriver.php:47-99]()
- [app/PaymentDrivers/BaseDriver.php:304-386]()

### Payment Drivers

Payment drivers extend the `BaseDriver` class and implement gateway-specific logic for interacting with payment gateways.

#### StripePaymentDriver

The Stripe Payment Driver handles all interactions with the Stripe API.

```mermaid
classDiagram
    class StripePaymentDriver {
        +stripe: StripeClient
        +stripe_connect: bool
        +stripe_connect_auth: array
        +init()
        +setPaymentMethod(payment_method_id)
        +gatewayTypes(): array
        +createPaymentIntent(data): PaymentIntent
        +getPaymentIntent(payment_intent_id): PaymentIntent
        +getSetupIntent(): SetupIntent
        +getPublishableKey(): string
        +getCustomer(customer_id): Customer
        +findOrCreateCustomer(): Customer
        +refund(Payment, amount, return_client_response)
        +processWebhookRequest(request)
        +tokenBilling(ClientGatewayToken, PaymentHash)
    }
    
    BaseDriver <|-- StripePaymentDriver
```

Sources:
- [app/PaymentDrivers/StripePaymentDriver.php:65-138]()
- [app/PaymentDrivers/StripePaymentDriver.php:468-485]()

#### AuthorizePaymentDriver

The Authorize.net Payment Driver handles all interactions with the Authorize.net API.

```mermaid
classDiagram
    class AuthorizePaymentDriver {
        +merchant_authentication: MerchantAuthenticationType
        +token_billing: bool
        +can_authorise_credit_card: bool
        +init()
        +setPaymentMethod(payment_method_id)
        +gatewayTypes(): array
        +getClientRequiredFields(): array
        +authorizeView(payment_method)
        +authorizeResponse(request)
        +processPaymentView(data)
        +processPaymentResponse(request)
        +refund(Payment, refund_amount, return_client_response)
        +tokenBilling(ClientGatewayToken, PaymentHash)
        +getPublicClientKey()
        +mode()
    }
    
    BaseDriver <|-- AuthorizePaymentDriver
```

Sources:
- [app/PaymentDrivers/AuthorizePaymentDriver.php:32-149]()
- [app/PaymentDrivers/AuthorizePaymentDriver.php:175-206]()

### Payment Methods

Payment methods are specific implementations for handling different types of payments (credit card, ACH, etc.) through a particular gateway.

#### Stripe Credit Card

```mermaid
classDiagram
    class CreditCard {
        +stripe: StripePaymentDriver
        +constructor(StripePaymentDriver)
        +authorizeView(data)
        +authorizeResponse(request)
        +paymentData(data): array
        +paymentView(data)
        +livewirePaymentView(data): string
        +paymentResponse(request)
        +processSuccessfulPayment()
        +processUnsuccessfulPayment(response)
        +storePaymentMethod(method, payment_method_id, customer)
    }
```

Sources:
- [app/PaymentDrivers/Stripe/CreditCard.php:28-105]()
- [app/PaymentDrivers/Stripe/CreditCard.php:104-228]()

#### Stripe ACH

```mermaid
classDiagram
    class ACH {
        +stripe: StripePaymentDriver
        +constructor(StripePaymentDriver)
        +authorizeView(data)
        +authorizeResponse(request)
        +verificationView(ClientGatewayToken)
        +processVerification(request, ClientGatewayToken)
        +paymentView(data)
        +livewirePaymentView(data): string
        +tokenBilling(ClientGatewayToken, PaymentHash)
    }
```

Sources:
- [app/PaymentDrivers/Stripe/ACH.php:39-213]()

### Payment Processing Services

Several services handle different aspects of payment processing and invoice updating.

#### InvoiceService

The `InvoiceService` is responsible for managing invoice operations related to payments.

```mermaid
classDiagram
    class InvoiceService {
        -invoice: Invoice
        +markPaid(reference): self
        +applyPaymentAmount(amount, reference): self
        +applyNumber(): self
        +setExchangeRate(force = false): self
        +applyPayment(Payment, amount): self
        +addGatewayFee(CompanyGateway, gateway_type_id, amount, payment_hash_string): self
        +updateBalance(balance_adjustment, is_draft = false): self
        +updatePaidToDate(adjustment): self
        +markSent(fire_event = false): self
        +toggleFeesPaid(payment_hash_string): self
        +removeUnpaidGatewayFees(): self
        +checkReminderStatus(): self
        +workFlow(): self
        +save(): Invoice
    }
```

Sources:
- [app/Services/Invoice/InvoiceService.php:35-152]()
- [app/Services/Invoice/InvoiceService.php:380-411]()
- [app/Services/Invoice/InvoiceService.php:455-494]()

#### MarkPaid

`MarkPaid` is a service that marks an invoice as paid and creates a payment record.

```mermaid
classDiagram
    class MarkPaid {
        -invoice: Invoice
        -reference: string
        -payable_balance
        +run(): Invoice
    }
```

Sources:
- [app/Services/Invoice/MarkPaid.php:25-152]()

#### AutoBillInvoice

`AutoBillInvoice` handles automatic billing of invoices using saved payment methods.

```mermaid
classDiagram
    class AutoBillInvoice {
        -invoice: Invoice
        -db: string
        -client: Client
        -used_credit: array
        -is_partial_amount: bool
        +run()
        -finalizePaymentUsingCredits(): Invoice
        +applyCreditPayment(): self
        +applyUnappliedPayment(): self
        +getGateway(amount): ClientGatewayToken|bool
    }
```

Sources:
- [app/Services/Invoice/AutoBillInvoice.php:36-477]()

#### AddGatewayFee

`AddGatewayFee` adds payment gateway fees to invoices when processing payments.

```mermaid
classDiagram
    class AddGatewayFee {
        -company_gateway: CompanyGateway
        -gateway_type_id: int
        -invoice: Invoice
        -amount: float
        -payment_hash_string: string
        +run(): Invoice
        -processGatewayFee(gateway_fee): Invoice
        -processGatewayDiscount(gateway_fee): Invoice
    }
```

Sources:
- [app/Services/Invoice/AddGatewayFee.php:24-134]()

## Payment Flows

The Payment System supports several payment flows to accommodate different payment scenarios.

### Client Portal Payment Flow

This flow occurs when a client makes a payment through the client portal.

```mermaid
sequenceDiagram
    participant Client
    participant PaymentController
    participant PaymentDriver
    participant Gateway
    participant InvoiceService
    
    Client->>PaymentController: Select invoice(s) and payment method
    PaymentController->>PaymentController: Create PaymentHash
    PaymentController->>PaymentDriver: Initialize driver for selected method
    PaymentDriver->>Gateway: Create payment intent/transaction
    Gateway-->>PaymentDriver: Return payment intent/transaction
    PaymentDriver-->>PaymentController: Return payment view
    PaymentController-->>Client: Display payment form
    Client->>PaymentController: Submit payment
    PaymentController->>PaymentDriver: Process payment response
    PaymentDriver->>Gateway: Complete payment
    Gateway-->>PaymentDriver: Payment result
    alt Payment Successful
        PaymentDriver->>InvoiceService: Create payment and update invoice
        InvoiceService->>PaymentDriver: Return updated invoice
        PaymentDriver-->>PaymentController: Return success response
        PaymentController-->>Client: Redirect to payment confirmation
    else Payment Failed
        PaymentDriver-->>PaymentController: Return error
        PaymentController-->>Client: Display error message
    end
```

Sources:
- [app/Http/Controllers/ClientPortal/PaymentController.php:108-218]()
- [app/PaymentDrivers/Stripe/CreditCard.php:104-206]()

### Auto-Bill Payment Flow

This flow is triggered automatically for invoices configured for auto-billing.

```mermaid
sequenceDiagram
    participant System
    participant AutoBillInvoice
    participant PaymentDriver
    participant Gateway
    participant InvoiceService
    
    System->>AutoBillInvoice: Process invoice for auto-billing
    AutoBillInvoice->>AutoBillInvoice: Apply available credits
    AutoBillInvoice->>AutoBillInvoice: Apply unapplied payments
    
    alt Credits/Unapplied covered full amount
        AutoBillInvoice->>InvoiceService: Update invoice status
        InvoiceService-->>AutoBillInvoice: Return updated invoice
    else Need to charge payment method
        AutoBillInvoice->>AutoBillInvoice: Find suitable saved payment method
        AutoBillInvoice->>InvoiceService: Add gateway fee
        InvoiceService-->>AutoBillInvoice: Return invoice with fee
        AutoBillInvoice->>PaymentDriver: Token billing with saved method
        PaymentDriver->>Gateway: Process payment
        Gateway-->>PaymentDriver: Payment result
        alt Payment Successful
            PaymentDriver->>InvoiceService: Create payment and update invoice
            InvoiceService-->>PaymentDriver: Return updated invoice
        else Payment Failed
            PaymentDriver->>AutoBillInvoice: Increment auto_bill_tries
            AutoBillInvoice->>InvoiceService: Log failure
        end
    end
```

Sources:
- [app/Services/Invoice/AutoBillInvoice.php:52-189]()
- [app/Services/Invoice/AutoBillInvoice.php:292-366]()
- [app/Services/Invoice/AutoBillInvoice.php:374-434]()

### Token Billing Flow

Token billing is the process of charging a previously saved payment method (token).

```mermaid
sequenceDiagram
    participant Initiator
    participant PaymentDriver
    participant Charge
    participant Gateway
    participant PaymentHash
    
    Initiator->>PaymentDriver: Token billing request
    PaymentDriver->>Charge: Process charge
    Charge->>Gateway: Create payment intent/transaction
    Gateway-->>Charge: Return result
    alt Payment Successful
        Charge->>PaymentHash: Update with payment data
        Charge->>PaymentDriver: Create payment record
        PaymentDriver-->>Initiator: Return success
    else Payment Failed
        Charge->>PaymentDriver: Handle error
        PaymentDriver->>PaymentDriver: Send failure notification
        PaymentDriver-->>Initiator: Return error
    end
```

Sources:
- [app/PaymentDrivers/Stripe/Charge.php:49-178]()
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:151-201]()

## Payment Hash and Tracking

The Payment System uses `PaymentHash` to track payment attempts and store metadata about payments being processed.

```mermaid
classDiagram
    class PaymentHash {
        +hash: string
        +data: object
        +fee_total: float
        +fee_invoice_id: int
        +payment_id: int
        +invoices(): array
        +credits_total(): float
        +amount_with_fee(): float
    }
```

Payment hash is created when a payment is initiated and is used throughout the payment process to:
1. Track which invoices are being paid
2. Store gateway fees
3. Link the payment attempt to the final payment record
4. Store gateway-specific metadata

Sources:
- [app/PaymentDrivers/BaseDriver.php:304-386]()
- [app/Http/Controllers/ClientPortal/PaymentController.php:122-175]()
- [app/Services/Invoice/AutoBillInvoice.php:139-154]()

## Gateway Fee Handling

Gateway fees are additional charges added to invoices to cover payment processing costs.

```mermaid
flowchart TD
    A["Payment Initiated"] --> B["Calculate Gateway Fee"]
    B --> C{"Fee > 0?"}
    C -->|Yes| D["Add as Surcharge"]
    C -->|No| E["Add as Discount"]
    D --> F["Add Line Item to Invoice"]
    E --> F
    F --> G["Recalculate Invoice Totals"]
    G --> H["Update Client Balance"]
```

Fees are added as line items to invoices with type_id = 3 (unpaid fee) and later updated to type_id = 4 (paid fee) after successful payment.

Sources:
- [app/Services/Invoice/AddGatewayFee.php:40-94]()
- [app/Services/Invoice/InvoiceService.php:380-411]()
- [app/PaymentDrivers/BaseDriver.php:394-480]()

## Credit Application

Before charging a payment method, the system checks for available credits that can be applied to the invoice.

```mermaid
flowchart TD
    A["AutoBill Process"] --> B["Check for Available Credits"]
    B --> C{"Credits Available?"}
    C -->|Yes| D["Calculate Applicable Amount"]
    C -->|No| J["Proceed to Payment Method"]
    D --> E["Apply to Partial First"]
    E --> F["Apply to Balance"]
    F --> G["Update Credit Balance"]
    G --> H["Create Payment Record"]
    H --> I["Update Invoice Status"]
    I --> K{"Invoice Fully Paid?"}
    K -->|Yes| L["Complete Process"]
    K -->|No| J
```

Sources:
- [app/Services/Invoice/AutoBillInvoice.php:374-434]()
- [app/Services/Invoice/AutoBillInvoice.php:191-281]()

## Client Payment Method Management

The system allows clients to save and manage payment methods for future use.

```mermaid
flowchart TD
    A["Client Adds Payment Method"] --> B["PaymentMethodController"]
    B --> C["Determine Available Gateways"]
    C --> D["Initialize Payment Driver"]
    D --> E["Display Authorization Form"]
    E --> F["Client Submits Card Details"]
    F --> G["Process with Gateway"]
    G --> H["Create Token"]
    H --> I["Store ClientGatewayToken"]
    I --> J["Verify if Required"]
    J -->|Verification Required| K["Verification Process"]
    J -->|No Verification| L["Payment Method Ready"]
    K --> L
```

Sources:
- [app/Http/Controllers/ClientPortal/PaymentMethodController.php:52-188]()
- [app/PaymentDrivers/Stripe/CreditCard.php:37-67]()
- [app/PaymentDrivers/Stripe/ACH.php:53-123]()

## Webhook Handling

Payment gateways send webhooks to notify the system about payment status changes and other events.

```mermaid
flowchart TD
    A["Gateway Sends Webhook"] --> B["Process Webhook Request"]
    B --> C{"Identify Event Type"}
    C -->|payment_intent.succeeded| D["Update Payment Status"]
    C -->|payment_intent.processing| E["Mark Payment as Processing"]
    C -->|payment_intent.payment_failed| F["Handle Payment Failure"]
    C -->|charge.refunded| G["Process Refund"]
    C -->|source.chargeable| H["Create Charge"]
    C -->|mandate.updated| I["Update Mandate Status"]
    D --> J["Update Invoice Status"]
    E --> J
    F --> K["Send Failure Notification"]
    G --> L["Update Payment Record"]
    H --> J
    I --> M["Update Payment Method"]
```

Sources:
- [app/PaymentDrivers/StripePaymentDriver.php:706-858]()

## Error Handling

The Payment System includes robust error handling for payment failures and gateway errors.

```mermaid
flowchart TD
    A["Payment Error Occurs"] --> B["Unwind Gateway Fees"]
    B --> C["Create Error Message"]
    C --> D["Log Error in System Log"]
    D --> E["Send Failure Email"]
    E --> F["Throw PaymentFailed Exception"]
```

The system provides several methods for handling errors:
- `processInternallyFailedPayment`: Handles internal failures
- `sendFailureMail`: Sends failure notifications to clients
- `clientPaymentFailureMailer`: Sends detailed failure reports

Sources:
- [app/PaymentDrivers/BaseDriver.php:544-570]()
- [app/PaymentDrivers/BaseDriver.php:573-611]()
- [app/PaymentDrivers/BaseDriver.php:629-673]()

## JavaScript Client Components

The Payment System includes client-side JavaScript components that facilitate payment form interaction.

### Stripe Browser Pay Integration

```mermaid
flowchart TD
    A["Initialize StripeBrowserPay"] --> B["Set up Stripe with publishable key"]
    B --> C["Create Payment Request"]
    C --> D["Create Payment Request Button"]
    D --> E["Mount Button to DOM"]
    E --> F["Listen for Payment Events"]
    F --> G["Create Payment Method"]
    G --> H["Submit Form with Payment Data"]
```

This component enables Apple Pay, Google Pay, and other browser-based payment methods.

Sources:
- [resources/js/clients/payments/stripe-browserpay.js:13-41]()
- [resources/views/portal/ninja2020/gateways/stripe/browser_pay/pay.blade.php:1-32]()

### Authorize.net Credit Card Integration

```mermaid
flowchart TD
    A["Initialize AuthorizeAuthorizeCard"] --> B["Set up Accept.js"]
    B --> C["Mount Card Form Fields"]
    C --> D["Handle Authorization Request"]
    D --> E["Validate Card Data"]
    E --> F["Generate Payment Nonce"]
    F --> G["Submit Form with Payment Data"]
```

This component handles secure credit card data collection for Authorize.net.

Sources:
- [resources/js/clients/payments/authorize-credit-card-payment.js:13-57]()
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:69-103]()

## Security Considerations

The Payment System is designed with security in mind:

1. Card data is never stored on the server
2. All payment data is transmitted securely to gateways
3. Tokens are used instead of direct payment details
4. Payment attempts are throttled to prevent abuse
5. Sensitive data is stored encrypted when necessary

## Extending the Payment System

The Payment System can be extended by:

1. Adding new payment drivers for additional gateways
2. Implementing new payment methods for existing drivers
3. Creating custom payment flows for specific business needs
4. Adding webhook handlers for additional gateway events

Any new payment driver must extend `BaseDriver` and implement the required methods to handle authorization, payment processing, and other operations.

Sources:
- [app/PaymentDrivers/BaseDriver.php:47-99]()
- [app/PaymentDrivers/StripePaymentDriver.php:87-105]()

---

# Page: Payment Processing Architecture

# Payment Processing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/ClientPortal/PaymentController.php](app/Http/Controllers/ClientPortal/PaymentController.php)
- [app/Http/Controllers/CreditController.php](app/Http/Controllers/CreditController.php)
- [app/Http/Controllers/InvoiceController.php](app/Http/Controllers/InvoiceController.php)
- [app/Http/Controllers/PaymentController.php](app/Http/Controllers/PaymentController.php)
- [app/Http/Controllers/ProductController.php](app/Http/Controllers/ProductController.php)
- [app/Http/Controllers/PurchaseOrderController.php](app/Http/Controllers/PurchaseOrderController.php)
- [app/Http/Controllers/QuoteController.php](app/Http/Controllers/QuoteController.php)
- [app/Http/Controllers/RecurringInvoiceController.php](app/Http/Controllers/RecurringInvoiceController.php)
- [app/Http/Controllers/RecurringQuoteController.php](app/Http/Controllers/RecurringQuoteController.php)
- [app/Jobs/Ledger/UpdateLedger.php](app/Jobs/Ledger/UpdateLedger.php)
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php](app/PaymentDrivers/Authorize/AuthorizeCreditCard.php)
- [app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php](app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php)
- [app/PaymentDrivers/AuthorizePaymentDriver.php](app/PaymentDrivers/AuthorizePaymentDriver.php)
- [app/PaymentDrivers/BaseDriver.php](app/PaymentDrivers/BaseDriver.php)
- [app/Repositories/InvoiceRepository.php](app/Repositories/InvoiceRepository.php)
- [app/Services/Credit/ApplyPayment.php](app/Services/Credit/ApplyPayment.php)
- [app/Services/Credit/CreditService.php](app/Services/Credit/CreditService.php)
- [app/Services/Credit/MarkSent.php](app/Services/Credit/MarkSent.php)
- [app/Services/Invoice/AddGatewayFee.php](app/Services/Invoice/AddGatewayFee.php)
- [app/Services/Invoice/ApplyPayment.php](app/Services/Invoice/ApplyPayment.php)
- [app/Services/Invoice/ApplyPaymentAmount.php](app/Services/Invoice/ApplyPaymentAmount.php)
- [app/Services/Invoice/AutoBillInvoice.php](app/Services/Invoice/AutoBillInvoice.php)
- [app/Services/Invoice/InvoiceService.php](app/Services/Invoice/InvoiceService.php)
- [app/Services/Invoice/MarkPaid.php](app/Services/Invoice/MarkPaid.php)
- [app/Services/Invoice/MarkSent.php](app/Services/Invoice/MarkSent.php)
- [app/Services/Payment/UpdateInvoicePayment.php](app/Services/Payment/UpdateInvoicePayment.php)
- [app/Services/PurchaseOrder/MarkSent.php](app/Services/PurchaseOrder/MarkSent.php)
- [app/Services/Quote/MarkSent.php](app/Services/Quote/MarkSent.php)
- [app/Services/Quote/QuoteService.php](app/Services/Quote/QuoteService.php)
- [app/Services/Recurring/RecurringService.php](app/Services/Recurring/RecurringService.php)
- [resources/js/clients/payment_methods/authorize-authorize-card.js](resources/js/clients/payment_methods/authorize-authorize-card.js)
- [resources/js/clients/payments/authorize-credit-card-payment.js](resources/js/clients/payments/authorize-credit-card-payment.js)

</details>



This document describes the payment processing architecture in Invoice Ninja, focusing on how payments are handled from initiation to completion, including gateway integrations, token billing, and fee management. For information about payment gateways integration specifics, see [Payment Gateways Integration](#5.2). For details about recurring billing, see [Billing and Subscription Handling](#5.3).

## Overview

The Invoice Ninja payment system enables processing payments through multiple payment gateways while maintaining a consistent workflow. It handles credit card payments, bank transfers, credits, and supports features like auto-billing, partial payments, and gateway fees.

```mermaid
graph TD
    subgraph "Client Side"
        ClientPortal["Client Portal"]
        PaymentUI["Payment UI"]
    end

    subgraph "Controllers"
        PaymentController["PaymentController"]
        ClientPortalPaymentController["ClientPortal\nPaymentController"]
    end

    subgraph "Core Payment System"
        BaseDriver["BaseDriver"]
        AbstractPaymentDriver["AbstractPaymentDriver"]
        PaymentHash["PaymentHash"]
        CompanyGateway["CompanyGateway"]
    end

    subgraph "Payment Gateways"
        AuthorizeDriver["AuthorizePaymentDriver"]
        StripeDriver["StripePaymentDriver"]
        OtherDrivers["Other Payment Drivers"]
    end

    subgraph "Invoice Services"
        InvoiceService["InvoiceService"]
        MarkPaid["MarkPaid"]
        AutoBillInvoice["AutoBillInvoice"]
        AddGatewayFee["AddGatewayFee"]
    end

    ClientPortal --> ClientPortalPaymentController
    PaymentUI --> ClientPortalPaymentController
    ClientPortalPaymentController --> BaseDriver
    PaymentController --> BaseDriver
    BaseDriver --> CompanyGateway
    BaseDriver --> PaymentHash
    BaseDriver --> AuthorizeDriver
    BaseDriver --> StripeDriver
    BaseDriver --> OtherDrivers
    BaseDriver --> InvoiceService
    InvoiceService --> MarkPaid
    InvoiceService --> AutoBillInvoice
    InvoiceService --> AddGatewayFee
```

Sources:
- [app/PaymentDrivers/BaseDriver.php]()
- [app/Http/Controllers/ClientPortal/PaymentController.php]()
- [app/Services/Invoice/InvoiceService.php]()
- [app/Services/Invoice/AutoBillInvoice.php]()

## Core Components

### BaseDriver

The `BaseDriver` class is the foundation of the payment processing system, providing core functionality that all payment drivers utilize.

Key responsibilities:
- Creating payment records
- Handling payment success/failure
- Managing gateway tokens
- Processing gateway fees
- Error handling and logging

```mermaid
classDiagram
    class BaseDriver {
        +company_gateway: CompanyGateway
        +client: Client
        +payment_hash: PaymentHash
        +refundable: boolean
        +token_billing: boolean
        +createPayment(data, status)
        +attachInvoices(payment, payment_hash)
        +confirmGatewayFee(data)
        +tokenBilling(cgt, payment_hash)
        +storeGatewayToken(data)
        +sendFailureMail(error)
    }
    class AbstractPaymentDriver {
        <<abstract>>
    }
    class AuthorizePaymentDriver {
        +merchant_authentication
        +init()
        +mode()
        +refund(payment, amount)
    }
    class CompanyGateway {
        +company_id
        +gateway_key
        +config
        +getConfigField(field)
        +fees_and_limits
    }
    class PaymentHash {
        +hash
        +data
        +fee_total
        +fee_invoice_id
        +invoices()
    }

    AbstractPaymentDriver <|-- BaseDriver
    BaseDriver <|-- AuthorizePaymentDriver
    BaseDriver --> CompanyGateway
    BaseDriver --> PaymentHash
```

Sources:
- [app/PaymentDrivers/BaseDriver.php:48-911]()
- [app/PaymentDrivers/AuthorizePaymentDriver.php:32-199]()

### Payment Hash

The `PaymentHash` model serves as a container for payment-related data throughout the payment process.

Key features:
- Stores invoice IDs and amounts to be paid
- Manages gateway fees
- Maintains payment state during multi-step payment flows
- Links to the resulting payment after completion

Sources:
- [app/PaymentDrivers/BaseDriver.php:267-273]()
- [app/PaymentDrivers/BaseDriver.php:347-348]()
- [app/Services/Invoice/AutoBillInvoice.php:139-154]()

### Company Gateway

The `CompanyGateway` model configures payment gateways for a company, including:
- Gateway credentials
- Fee structures
- Limits and requirements
- Gateway-specific configuration

Sources:
- [app/PaymentDrivers/BaseDriver.php:94-101]()
- [app/Services/Invoice/AddGatewayFee.php:29-31]()

## Payment Flow

The payment processing flow involves several steps from initiation to completion:

```mermaid
sequenceDiagram
    participant Client as Client
    participant Controller as PaymentController
    participant Driver as BaseDriver
    participant Gateway as Payment Gateway
    participant PaymentSvc as Payment Service
    participant InvoiceSvc as Invoice Service

    Client->>Controller: Initiate Payment
    Controller->>Driver: processPaymentView()
    Driver->>Controller: Return Payment Form
    Client->>Controller: Submit Payment
    Controller->>Driver: processPaymentResponse()
    Driver->>Gateway: Process Payment
    Gateway->>Driver: Payment Result
    
    alt Payment Success
        Driver->>PaymentSvc: createPayment()
        PaymentSvc->>InvoiceSvc: attachInvoices()
        InvoiceSvc->>InvoiceSvc: updateInvoicePayment()
        Driver->>Client: Payment Confirmation
    else Payment Failure
        Driver->>Driver: sendFailureMail()
        Driver->>Client: Error Response
    end
```

Sources:
- [app/Http/Controllers/ClientPortal/PaymentController.php:122-164]()
- [app/PaymentDrivers/BaseDriver.php:203-216]()
- [app/PaymentDrivers/BaseDriver.php:303-386]()

### Client-Side Payment Initiation

1. Client selects invoices to pay in the client portal
2. System creates a payment hash with invoice details
3. Payment form is displayed with available payment methods
4. Client enters payment details or selects saved payment method
5. Payment is submitted to the server

Sources:
- [app/Http/Controllers/ClientPortal/PaymentController.php:107-125]()
- [resources/js/clients/payments/authorize-credit-card-payment.js]()

### Server-Side Payment Processing

1. The appropriate payment driver processes the payment request
2. Payment is sent to the external payment gateway
3. Gateway response is processed
4. On success, a payment record is created
5. Invoices are updated and marked as paid/partial
6. Client is redirected to payment confirmation page

```php
// Creating a payment record
$payment = PaymentFactory::create($this->client->company->id, $this->client->user->id);
$payment->client_id = $this->client->id;
$payment->company_gateway_id = $this->company_gateway->id;
$payment->status_id = $status;
$payment->currency_id = $this->client->getSetting('currency_id');
$payment->date = Carbon::now()->addSeconds($this->client->company->utc_offset())->format('Y-m-d');
$payment->gateway_type_id = $data['gateway_type_id'];
```

Sources:
- [app/PaymentDrivers/BaseDriver.php:304-340]()
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:148-323]()
- [app/Services/Invoice/UpdateInvoicePayment.php:38-178]()

### Token Billing

The system can process payments using saved payment methods (tokens):

1. Client token is retrieved from the database
2. Token is validated against gateway requirements
3. Gateway processes payment using the token
4. Payment is created and invoices are updated

Sources:
- [app/PaymentDrivers/BaseDriver.php:236-238]()
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:151-200]()
- [app/Services/Invoice/AutoBillInvoice.php:444-477]()

## Gateway Fee Handling

The system can apply gateway fees to invoice payments:

```mermaid
flowchart TD
    A["Invoice Payment Initiated"] --> B{"Gateway Has Fees?"}
    B -->|"Yes"| C["Calculate Fee Amount"]
    B -->|"No"| G["Process Payment"]
    C --> D["Add Fee Line Item to Invoice"]
    D --> E["Recalculate Invoice Total"]
    E --> F["Update Client Balance"]
    F --> G
    G --> H["Create Payment Record"]
    H --> I["Update Invoice Status"]
```

Sources:
- [app/Services/Invoice/AddGatewayFee.php:28-89]()
- [app/Services/Invoice/AutoBillInvoice.php:117-133]()
- [app/PaymentDrivers/BaseDriver.php:393-480]()

The fee addition process:

1. Gateway fee is calculated based on payment amount
2. A line item is added to the invoice with the fee amount
3. Invoice is recalculated with the new total
4. Client balance is adjusted to reflect the fee
5. Fee is tracked in the payment hash

Sources:
- [app/Services/Invoice/AddGatewayFee.php]()
- [app/PaymentDrivers/BaseDriver.php:393-480]()

## Auto-Billing

The system supports automatic billing of invoices:

```mermaid
flowchart TD
    A["AutoBill Initiated"] --> B{"Client Has Credits?"}
    B -->|"Yes"| C["Apply Credits"]
    B -->|"No"| E
    C --> D{"Invoice Fully Paid?"}
    D -->|"Yes"| J["Done"]
    D -->|"No"| E{"Client Has Unapplied Payments?"}
    E -->|"Yes"| F["Apply Unapplied Payments"]
    E -->|"No"| G
    F --> H{"Invoice Fully Paid?"}
    H -->|"Yes"| J
    H -->|"No"| G["Get Client Payment Token"]
    G --> I["Process Token Payment"]
    I --> J
```

Sources:
- [app/Services/Invoice/AutoBillInvoice.php:45-133]()
- [app/Http/Controllers/InvoiceController.php:729-731]()

Key components of auto-billing:

1. **Credit Application**: Applies available client credits to the invoice
2. **Unapplied Payment Application**: Uses existing unapplied payments
3. **Token Billing**: Charges saved payment method for remaining balance
4. **Gateway Fee Handling**: Adds appropriate gateway fees
5. **Error Handling**: Manages failed payments and notifications

Sources:
- [app/Services/Invoice/AutoBillInvoice.php:292-366]()
- [app/Services/Invoice/AutoBillInvoice.php:374-434]()
- [app/Services/Invoice/AutoBillInvoice.php:444-477]()

## Payment Status Management

Payments have different statuses that change throughout their lifecycle:

| Status ID | Description | When Applied |
|-----------|-------------|--------------|
| 1 | Pending | When payment is initialized but not yet confirmed |
| 2 | Completed | When payment is successfully processed |
| 3 | Failed | When payment processing fails |
| 4 | Partially Refunded | When part of the payment has been refunded |
| 5 | Refunded | When the entire payment has been refunded |
| 6 | Cancelled | When payment is cancelled before processing |

The system automatically updates invoice statuses based on payment applications:

1. **Paid**: When payment covers the entire invoice balance
2. **Partial**: When payment covers part of the invoice balance
3. **Sent**: Default status when an invoice has an outstanding balance

Sources:
- [app/Services/Invoice/InvoiceService.php:350-377]()
- [app/Services/Invoice/MarkPaid.php:25-152]()

## Error Handling

The payment system includes robust error handling:

1. **Gateway Errors**: Captured and logged from payment gateway responses
2. **Payment Failed Exception**: Thrown when payment processing fails
3. **Client Notification**: Emails sent to clients on payment failure
4. **System Logging**: Detailed logs maintained for debugging

```php
// Error handling for failed payments
public function processInternallyFailedPayment($gateway, $e)
{
    if (! is_null($this->payment_hash)) {
        $this->unWindGatewayFees($this->payment_hash);
    }

    $error = $e->getMessage();

    $this->sendFailureMail($error);

    SystemLogger::dispatch(
        $gateway->payment_hash,
        SystemLog::CATEGORY_GATEWAY_RESPONSE,
        SystemLog::EVENT_GATEWAY_ERROR,
        $gateway::SYSTEM_LOG_TYPE,
        $gateway->client,
        $gateway->client->company,
    );

    throw new PaymentFailed($error, $e->getCode());
}
```

Sources:
- [app/PaymentDrivers/BaseDriver.php:544-570]()
- [app/PaymentDrivers/BaseDriver.php:572-611]()
- [app/PaymentDrivers/BaseDriver.php:629-673]()
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:259-323]()

## Integration with Other Systems

The payment system integrates with several other components:

### Invoice Integration
- Marks invoices as paid or partial
- Updates invoice balances
- Triggers invoice-related events
- Manages invoice reminders

Sources:
- [app/Services/Invoice/MarkPaid.php:25-152]()
- [app/Services/Invoice/UpdateInvoicePayment.php:38-178]()

### Client Integration
- Updates client balances
- Adjusts client paid-to-date amounts
- Manages client credit balances

Sources:
- [app/Services/Invoice/UpdateInvoicePayment.php:65-75]()
- [app/Services/Invoice/AutoBillInvoice.php:200-266]()

### Event System
- Fires payment-related events
- Triggers notifications and emails
- Enables webhook integrations

Sources:
- [app/PaymentDrivers/BaseDriver.php:368-369]()
- [app/Services/Invoice/MarkPaid.php:125-126]()

## Database Structure

The payment system involves several key database entities:

```mermaid
erDiagram
    PAYMENT {
        id string PK
        client_id string FK
        company_gateway_id string FK
        status_id integer
        amount decimal
        applied decimal
        refunded decimal
        date date
        transaction_reference string
        gateway_type_id integer
    }
    CLIENT {
        id string PK
        name string
        balance decimal
        paid_to_date decimal
    }
    COMPANY_GATEWAY {
        id string PK
        company_id string FK
        gateway_key string
        config json
    }
    PAYMENT_HASH {
        id string PK
        hash string
        data json
        fee_total decimal
        fee_invoice_id string FK
        payment_id string FK
    }
    CLIENT_GATEWAY_TOKEN {
        id string PK
        client_id string FK
        company_gateway_id string FK
        token string
        gateway_type_id integer
        meta json
        is_default boolean
    }
    INVOICE {
        id string PK
        client_id string FK
        number string
        balance decimal
        status_id integer
        partial decimal
        paid_to_date decimal
    }
    
    PAYMENT }|--|| CLIENT : "belongs to"
    PAYMENT }|--|| COMPANY_GATEWAY : "processed by"
    PAYMENT ||--o{ INVOICE : "applies to"
    PAYMENT_HASH ||--o{ INVOICE : "contains"
    PAYMENT_HASH ||--o| PAYMENT : "results in"
    CLIENT_GATEWAY_TOKEN }|--|| CLIENT : "belongs to"
    CLIENT_GATEWAY_TOKEN }|--|| COMPANY_GATEWAY : "references"
    INVOICE }|--|| CLIENT : "belongs to"
```

Sources:
- [app/PaymentDrivers/BaseDriver.php:302-340]()
- [app/Services/Invoice/AutoBillInvoice.php:139-154]()

## Refund Processing

The payment system supports refunding transactions through payment gateways:

1. Refund request is initiated
2. Payment gateway processes the refund
3. Payment record is updated with refunded amount
4. Invoice balances are adjusted
5. Client balances are updated

Sources:
- [app/PaymentDrivers/BaseDriver.php:226-228]()
- [app/PaymentDrivers/AuthorizePaymentDriver.php:133-134]()

## Security Considerations

The payment system implements several security measures:

1. **Tokenization**: Payment details are tokenized rather than stored
2. **Gateway Authentication**: Secure authentication with payment gateways
3. **Validation**: Input validation for payment data
4. **Error Handling**: Secure error responses
5. **Activity Logging**: Comprehensive logging of payment activities

Sources:
- [app/PaymentDrivers/BaseDriver.php:518-542]()
- [app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php]()
- [app/PaymentDrivers/AuthorizePaymentDriver.php:145-151]()

## Conclusion

The Invoice Ninja payment processing architecture provides a flexible, extensible system for handling various payment types through multiple gateways. The modular design allows for easy addition of new payment gateways and methods while maintaining a consistent internal workflow.

---

# Page: Payment Gateways Integration

# Payment Gateways Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/ClientPortal/PaymentController.php](app/Http/Controllers/ClientPortal/PaymentController.php)
- [app/Http/Controllers/ClientPortal/PaymentMethodController.php](app/Http/Controllers/ClientPortal/PaymentMethodController.php)
- [app/Jobs/Ledger/UpdateLedger.php](app/Jobs/Ledger/UpdateLedger.php)
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php](app/PaymentDrivers/Authorize/AuthorizeCreditCard.php)
- [app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php](app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php)
- [app/PaymentDrivers/AuthorizePaymentDriver.php](app/PaymentDrivers/AuthorizePaymentDriver.php)
- [app/PaymentDrivers/BaseDriver.php](app/PaymentDrivers/BaseDriver.php)
- [app/PaymentDrivers/Stripe/ACH.php](app/PaymentDrivers/Stripe/ACH.php)
- [app/PaymentDrivers/Stripe/BrowserPay.php](app/PaymentDrivers/Stripe/BrowserPay.php)
- [app/PaymentDrivers/Stripe/Charge.php](app/PaymentDrivers/Stripe/Charge.php)
- [app/PaymentDrivers/Stripe/CreditCard.php](app/PaymentDrivers/Stripe/CreditCard.php)
- [app/PaymentDrivers/StripePaymentDriver.php](app/PaymentDrivers/StripePaymentDriver.php)
- [app/Services/Credit/ApplyPayment.php](app/Services/Credit/ApplyPayment.php)
- [app/Services/Invoice/AddGatewayFee.php](app/Services/Invoice/AddGatewayFee.php)
- [app/Services/Invoice/ApplyPayment.php](app/Services/Invoice/ApplyPayment.php)
- [app/Services/Invoice/ApplyPaymentAmount.php](app/Services/Invoice/ApplyPaymentAmount.php)
- [app/Services/Invoice/AutoBillInvoice.php](app/Services/Invoice/AutoBillInvoice.php)
- [app/Services/Invoice/InvoiceService.php](app/Services/Invoice/InvoiceService.php)
- [app/Services/Invoice/MarkPaid.php](app/Services/Invoice/MarkPaid.php)
- [app/Services/Invoice/MarkSent.php](app/Services/Invoice/MarkSent.php)
- [app/Services/Payment/UpdateInvoicePayment.php](app/Services/Payment/UpdateInvoicePayment.php)
- [public/css/app.css](public/css/app.css)
- [public/js/app.js](public/js/app.js)
- [public/js/clients/invoices/action-selectors.js](public/js/clients/invoices/action-selectors.js)
- [public/js/clients/invoices/payment.js](public/js/clients/invoices/payment.js)
- [public/js/clients/payment_methods/authorize-authorize-card.js](public/js/clients/payment_methods/authorize-authorize-card.js)
- [public/js/clients/payments/authorize-credit-card-payment.js](public/js/clients/payments/authorize-credit-card-payment.js)
- [public/js/clients/payments/stripe-browserpay.js](public/js/clients/payments/stripe-browserpay.js)
- [public/js/clients/payments/wepay-credit-card.js](public/js/clients/payments/wepay-credit-card.js)
- [public/js/clients/quotes/action-selectors.js](public/js/clients/quotes/action-selectors.js)
- [public/js/clients/quotes/approve.js](public/js/clients/quotes/approve.js)
- [public/js/clients/shared/pdf.js](public/js/clients/shared/pdf.js)
- [public/js/setup/setup.js](public/js/setup/setup.js)
- [public/mix-manifest.json](public/mix-manifest.json)
- [resources/js/clients/payment_methods/authorize-authorize-card.js](resources/js/clients/payment_methods/authorize-authorize-card.js)
- [resources/js/clients/payments/authorize-credit-card-payment.js](resources/js/clients/payments/authorize-credit-card-payment.js)
- [resources/js/clients/payments/stripe-browserpay.js](resources/js/clients/payments/stripe-browserpay.js)
- [resources/js/clients/payments/wepay-credit-card.js](resources/js/clients/payments/wepay-credit-card.js)
- [resources/views/portal/ninja2020/gateways/stripe/browser_pay/pay.blade.php](resources/views/portal/ninja2020/gateways/stripe/browser_pay/pay.blade.php)
- [resources/views/portal/ninja2020/gateways/wepay/authorize/bank_transfer.blade.php](resources/views/portal/ninja2020/gateways/wepay/authorize/bank_transfer.blade.php)
- [tests/Unit/EncryptionSettingsTest.php](tests/Unit/EncryptionSettingsTest.php)

</details>



## Overview

This documentation covers the Payment Gateways Integration system in Invoice Ninja which enables processing payments through various payment providers such as Stripe, Authorize.net, and others. The architecture follows a driver-based design pattern, allowing for easy extension with new payment gateways and payment methods.

For information about the overall payment system architecture, see [Payment System](#5), and for details on billing and subscription handling, see [Billing and Subscription Handling](#5.3).

## Architecture

The payment gateway integration follows a hierarchical architecture with several key components working together to process payments:

```mermaid
flowchart TD
    subgraph "Client-Side"
        ClientPortal["Client Portal UI"]
        PaymentForms["Payment Forms"]
        GatewayJS["Gateway JS Libraries\n(Stripe.js, Accept.js, etc)"]
    end
    
    subgraph "Controllers"
        PaymentController["PaymentController"]
        PaymentMethodController["PaymentMethodController"]
    end
    
    subgraph "Payment Driver System"
        BaseDriver["BaseDriver"]
        StripeDriver["StripePaymentDriver"]
        AuthorizeDriver["AuthorizePaymentDriver"]
        OtherDrivers["Other Payment Drivers"]
    end
    
    subgraph "Payment Methods"
        CreditCard["Credit Card Handlers"]
        ACH["Bank Transfer Handlers"]
        SEPA["SEPA Handler"]
        BACS["BACS Handler"]
        OtherMethods["Other Payment Methods"]
    end
    
    subgraph "Invoice Processing"
        InvoiceService["InvoiceService"]
        MarkPaid["MarkPaid Service"]
        AddGatewayFee["AddGatewayFee Service"]
        UpdateInvoicePayment["UpdateInvoicePayment"]
    end
    
    ClientPortal --> PaymentForms
    PaymentForms --> GatewayJS
    GatewayJS --> PaymentController
    
    PaymentController --> BaseDriver
    PaymentMethodController --> BaseDriver
    
    BaseDriver --> StripeDriver
    BaseDriver --> AuthorizeDriver
    BaseDriver --> OtherDrivers
    
    StripeDriver --> CreditCard
    StripeDriver --> ACH
    StripeDriver --> SEPA
    StripeDriver --> BACS
    StripeDriver --> OtherMethods
    AuthorizeDriver --> CreditCard
    
    CreditCard --> InvoiceService
    ACH --> InvoiceService
    SEPA --> InvoiceService
    
    InvoiceService --> MarkPaid
    InvoiceService --> AddGatewayFee
    InvoiceService --> UpdateInvoicePayment
```

Sources: 
- [app/PaymentDrivers/BaseDriver.php:45-107](app/PaymentDrivers/BaseDriver.php:45-107)
- [app/PaymentDrivers/StripePaymentDriver.php:64-95](app/PaymentDrivers/StripePaymentDriver.php:64-95)
- [app/Http/Controllers/ClientPortal/PaymentController.php:38-67](app/Http/Controllers/ClientPortal/PaymentController.php:38-67)

## Driver System

### BaseDriver

The `BaseDriver` class serves as the foundation for all payment gateway drivers. It implements common payment gateway functionality including:

- Payment creation and processing
- Gateway fee calculation and application
- Token billing for saved payment methods
- Error handling and logging
- Client field validation

```mermaid
classDiagram
    class AbstractPaymentDriver {
        <<abstract>>
    }
    
    class BaseDriver {
        +company_gateway
        +client
        +invitation
        +payment_hash
        +helpers
        +required_fields[]
        +init()
        +updateCustomer()
        +getClientRequiredFields()
        +createPayment()
        +confirmGatewayFee()
        +unWindGatewayFees()
        +storeGatewayToken()
        +sendFailureMail()
        +processUnsuccessfulTransaction()
    }
    
    class StripePaymentDriver {
        +refundable
        +token_billing
        +can_authorise_credit_card
        +stripe
        +stripe_connect
        +payment_method
        +init()
        +gatewayTypes()
        +setPaymentMethod()
        +createPaymentIntent()
        +getSetupIntent()
        +processWebhookRequest()
    }
    
    class AuthorizePaymentDriver {
        +merchant_authentication
        +token_billing
        +can_authorise_credit_card
        +payment_method
        +init()
        +gatewayTypes()
        +setPaymentMethod()
        +getPublicClientKey()
        +refund()
    }
    
    AbstractPaymentDriver <|-- BaseDriver
    BaseDriver <|-- StripePaymentDriver
    BaseDriver <|-- AuthorizePaymentDriver
```

Sources:
- [app/PaymentDrivers/BaseDriver.php:48-97](app/PaymentDrivers/BaseDriver.php:48-97)
- [app/PaymentDrivers/StripePaymentDriver.php:65-104](app/PaymentDrivers/StripePaymentDriver.php:65-104)
- [app/PaymentDrivers/AuthorizePaymentDriver.php:32-45](app/PaymentDrivers/AuthorizePaymentDriver.php:32-45)

### Gateway Drivers

#### StripePaymentDriver

The `StripePaymentDriver` implements Stripe-specific functionality:

- Initializes the Stripe API
- Supports various payment methods (credit cards, ACH, SEPA, etc.)
- Handles Stripe webhooks
- Manages customer creation and updates
- Processes refunds

Key methods:
- `init()`: Sets up the Stripe API with proper configuration
- `gatewayTypes()`: Returns supported payment methods based on client configuration
- `setPaymentMethod()`: Initializes the specific payment method handler
- `createPaymentIntent()`: Creates a payment intent with Stripe
- `getSetupIntent()`: Creates a setup intent for saving payment methods
- `processWebhookRequest()`: Handles Stripe webhook notifications

Sources:
- [app/PaymentDrivers/StripePaymentDriver.php:119-141](app/PaymentDrivers/StripePaymentDriver.php:119-141)
- [app/PaymentDrivers/StripePaymentDriver.php:156-290](app/PaymentDrivers/StripePaymentDriver.php:156-290)
- [app/PaymentDrivers/StripePaymentDriver.php:706-859](app/PaymentDrivers/StripePaymentDriver.php:706-859)

#### AuthorizePaymentDriver

The `AuthorizePaymentDriver` handles integration with Authorize.net:

- Initializes the Authorize.net SDK
- Processes credit card payments
- Manages customer profiles and payment methods
- Handles token billing

Key methods:
- `init()`: Sets up the Authorize.net API
- `gatewayTypes()`: Returns supported payment types (primarily credit cards)
- `authorizeView()`: Renders payment method authorization view
- `setPaymentMethod()`: Sets the payment method handler
- `refund()`: Processes refunds

Sources:
- [app/PaymentDrivers/AuthorizePaymentDriver.php:46-65](app/PaymentDrivers/AuthorizePaymentDriver.php:46-65)
- [app/PaymentDrivers/AuthorizePaymentDriver.php:111-119](app/PaymentDrivers/AuthorizePaymentDriver.php:111-119)

## Payment Methods

Each payment gateway supports multiple payment methods, implemented as separate handler classes:

### Stripe Credit Card

The `CreditCard` class for Stripe handles credit card payments:

- Renders payment forms with Stripe Elements
- Processes payments through Stripe API
- Handles payment responses
- Manages saved credit cards

Key methods:
- `authorizeView()`: Renders form for saving a payment method
- `paymentView()`: Renders payment form
- `paymentResponse()`: Processes payment response
- `tokenBilling()`: Processes payments with saved tokens

Sources:
- [app/PaymentDrivers/Stripe/CreditCard.php:37-60](app/PaymentDrivers/Stripe/CreditCard.php:37-60)
- [app/PaymentDrivers/Stripe/CreditCard.php:92-102](app/PaymentDrivers/Stripe/CreditCard.php:92-102)
- [app/PaymentDrivers/Stripe/CreditCard.php:104-185](app/PaymentDrivers/Stripe/CreditCard.php:104-185)

### Stripe ACH (Bank Transfer)

The `ACH` class for Stripe handles ACH bank transfers:

- Bank account verification process
- ACH payment authorization
- Webhook handling for ACH payments
- Handling pending/delayed payments

Key methods:
- `authorizeView()`: Renders form for saving a bank account
- `verificationView()`: Handles bank account verification
- `paymentView()`: Renders payment form
- `tokenBilling()`: Processes payments with saved bank accounts

Sources:
- [app/PaymentDrivers/Stripe/ACH.php:52-93](app/PaymentDrivers/Stripe/ACH.php:52-93)
- [app/PaymentDrivers/Stripe/ACH.php:111-165](app/PaymentDrivers/Stripe/ACH.php:111-165)
- [app/PaymentDrivers/Stripe/ACH.php:213-255](app/PaymentDrivers/Stripe/ACH.php:213-255)

### Authorize.net Credit Card

The `AuthorizeCreditCard` class handles credit card payments through Authorize.net:

- Renders payment forms with Accept.js
- Processes payments through Authorize.net API
- Handles payment responses
- Manages saved credit cards

Key methods:
- `processPaymentView()`: Renders payment form
- `processPaymentResponse()`: Processes payment response
- `tokenBilling()`: Processes payments with saved tokens

Sources:
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:45-59](app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:45-59)
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:68-102](app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:68-102)
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:151-201](app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:151-201)

## Payment Processing Flow

### Standard Payment Flow

```mermaid
sequenceDiagram
    participant Client
    participant PaymentForm
    participant PaymentController
    participant Driver as PaymentDriver
    participant Method as PaymentMethod
    participant Gateway as Gateway API
    participant InvoiceService
    
    Client->>PaymentForm: Select payment method
    PaymentForm->>Client: Show payment form
    Client->>PaymentForm: Enter payment details
    PaymentForm->>PaymentController: Submit payment (process)
    PaymentController->>Driver: processPaymentView()
    Driver->>Method: paymentView()
    Method->>Gateway: Create payment intent/transaction
    Gateway->>Method: Return intent/transaction details
    Method->>PaymentForm: Render confirmation form
    
    Client->>PaymentForm: Confirm payment
    PaymentForm->>PaymentController: Process confirmation (response)
    PaymentController->>Driver: processPaymentResponse()
    Driver->>Method: paymentResponse()
    Method->>Gateway: Complete payment
    Gateway->>Method: Payment result
    Method->>Driver: Create payment record
    Driver->>InvoiceService: Apply payment to invoice
    InvoiceService->>Driver: Update invoice status
    Driver->>PaymentController: Return payment result
    PaymentController->>Client: Redirect to confirmation page
```

Sources:
- [app/Http/Controllers/ClientPortal/PaymentController.php:107-164](app/Http/Controllers/ClientPortal/PaymentController.php:107-164)
- [app/PaymentDrivers/BaseDriver.php:304-386](app/PaymentDrivers/BaseDriver.php:304-386)
- [app/Services/Invoice/InvoiceService.php:119-135](app/Services/Invoice/InvoiceService.php:119-135)

### Auto-Billing Flow

```mermaid
flowchart TD
    subgraph "Auto-Billing System"
        AutoBill["AutoBillInvoice"]
        CheckInvoices["Check eligible invoices"]
        ApplyCredits["Apply available credits"]
        GetToken["Get payment token"]
        AddFee["Add gateway fee"]
        ProcessPayment["Process payment"]
        UpdateInvoice["Update invoice status"]
        NotifyResult["Send success/failure notification"]
    end
    
    subgraph "Payment Processing"
        TokenBilling["Driver.tokenBilling()"]
        GatewayAPI["Payment Gateway API"]
        CreatePayment["Create Payment record"]
    end
    
    subgraph "Invoice Processing"
        ApplyPayment["Apply payment to invoice"]
        MarkPaid["Mark invoice as paid"]
        UpdateBalances["Update balances"]
    end
    
    AutoBill --> CheckInvoices
    CheckInvoices --> ApplyCredits
    ApplyCredits --> GetToken
    GetToken --> AddFee
    AddFee --> ProcessPayment
    ProcessPayment --> UpdateInvoice
    UpdateInvoice --> NotifyResult
    
    ProcessPayment --> TokenBilling
    TokenBilling --> GatewayAPI
    GatewayAPI --> CreatePayment
    
    CreatePayment --> ApplyPayment
    ApplyPayment --> MarkPaid
    MarkPaid --> UpdateBalances
```

Sources:
- [app/Services/Invoice/AutoBillInvoice.php:45-187](app/Services/Invoice/AutoBillInvoice.php:45-187)
- [app/PaymentDrivers/Stripe/Charge.php:49-179](app/PaymentDrivers/Stripe/Charge.php:49-179)
- [app/Services/Invoice/MarkPaid.php:31-152](app/Services/Invoice/MarkPaid.php:31-152)

## Gateway Fee Processing

The system can automatically add gateway fees to invoices when processing payments:

```mermaid
flowchart LR
    subgraph "Gateway Fee Flow"
        Payment["Process Payment"]
        CalcFee["Calculate Gateway Fee"]
        AddFee["Add Fee Line Item"]
        UpdateBalance["Update Invoice Balance"]
        NotifyClient["Update Client Balance"]
    end
    
    subgraph "Fee Components"
        CompanyGateway["CompanyGateway"]
        GatewayType["Gateway Type"]
        FeeConfig["Fee Configuration"]
        TaxRates["Tax Rates"]
    end
    
    Payment --> CalcFee
    CalcFee --> AddFee
    AddFee --> UpdateBalance
    UpdateBalance --> NotifyClient
    
    CompanyGateway --> FeeConfig
    GatewayType --> FeeConfig
    FeeConfig --> CalcFee
    TaxRates --> AddFee
```

Key components:
- `AddGatewayFee` service: Adds gateway fees to invoices
- `CompanyGateway.calcGatewayFee()`: Calculates fee amount
- `FeesAndLimits`: Configuration for fees by gateway type
- Gateway fees can include tax rates

Sources:
- [app/Services/Invoice/AddGatewayFee.php:28-37](app/Services/Invoice/AddGatewayFee.php:28-37)
- [app/Services/Invoice/InvoiceService.php:128-135](app/Services/Invoice/InvoiceService.php:128-135)
- [app/Services/Invoice/AutoBillInvoice.php:117-136](app/Services/Invoice/AutoBillInvoice.php:117-136)

## Token Billing System

Token billing enables saving payment methods for future use:

### Saving Payment Methods

```mermaid
flowchart TD
    subgraph "Client Portal"
        AddPM["Add Payment Method"]
        AuthorizeForm["Payment Method Form"]
        SubmitAuth["Submit Authorization"]
    end
    
    subgraph "Server Processing"
        MethodController["PaymentMethodController"]
        Driver["Payment Driver"]
        Gateway["Payment Gateway API"]
        TokenStorage["Store Token"]
    end
    
    AddPM --> MethodController
    MethodController --> AuthorizeForm
    AuthorizeForm --> SubmitAuth
    SubmitAuth --> MethodController
    MethodController --> Driver
    Driver --> Gateway
    Gateway --> Driver
    Driver --> TokenStorage
```

Sources:
- [app/Http/Controllers/ClientPortal/PaymentMethodController.php:52-88](app/Http/Controllers/ClientPortal/PaymentMethodController.php:52-88)
- [app/PaymentDrivers/BaseDriver.php:518-542](app/PaymentDrivers/BaseDriver.php:518-542)

### Using Saved Tokens

The `tokenBilling()` method processes payments using saved payment method tokens:

1. Payment driver receives token and payment hash
2. Driver initializes the appropriate payment method handler
3. Payment method handler processes payment through gateway
4. Payment is recorded and applied to invoice
5. Invoice status is updated

Sources:
- [app/PaymentDrivers/Stripe/Charge.php:49-65](app/PaymentDrivers/Stripe/Charge.php:49-65)
- [app/PaymentDrivers/Stripe/CreditCard.php:103-185](app/PaymentDrivers/Stripe/CreditCard.php:103-185)
- [app/Services/Invoice/AutoBillInvoice.php:436-476](app/Services/Invoice/AutoBillInvoice.php:436-476)

## Gateway Types Support

The `StripePaymentDriver` supports numerous payment methods based on client configuration:

```mermaid
flowchart TD
    Stripe["StripePaymentDriver"]
    --> GatewayTypes["gatewayTypes()"]
    
    GatewayTypes --> CC["Credit Card\n(Always Available)"]
    GatewayTypes --> AP["Apple Pay\n(Always Available)"]
    
    GatewayTypes --> SOFORT["SOFORT\n(EU Countries)"]
    GatewayTypes --> ACH["Bank Transfer\n(USA or existing token)"]
    GatewayTypes --> ALIPAY["Alipay\n(Supported Currencies)"]
    GatewayTypes --> SEPA["SEPA\n(EUR + EU Countries)"]
    GatewayTypes --> P24["Przelewy24\n(Poland)"]
    GatewayTypes --> GIROPAY["Giropay\n(Germany + EUR)"]
    GatewayTypes --> IDEAL["iDeal\n(Netherlands + EUR)"]
    GatewayTypes --> EPS["EPS\n(Austria + EUR)"]
    GatewayTypes --> FPX["FPX\n(Malaysia + MYR)"]
    GatewayTypes --> BANCONTACT["Bancontact\n(Belgium + EUR)"]
    GatewayTypes --> BECS["BECS\n(Australia + AUD)"]
    GatewayTypes --> ACSS["ACSS\n(Canada/USA + CAD/USD)"]
    GatewayTypes --> BACS["BACS\n(UK + GBP)"]
    GatewayTypes --> KLARNA["Klarna\n(Supported Countries)"]
    GatewayTypes --> DD["Direct Debit\n(Supported Countries)"]
```

Sources:
- [app/PaymentDrivers/StripePaymentDriver.php:156-289](app/PaymentDrivers/StripePaymentDriver.php:156-289)
- [app/PaymentDrivers/AuthorizePaymentDriver.php:58-65](app/PaymentDrivers/AuthorizePaymentDriver.php:58-65)

## Webhook Handling

Payment gateways use webhooks to notify the system of payment status changes:

```mermaid
flowchart TD
    Webhook["Webhook Request"]
    --> PaymentDriver["StripePaymentDriver.processWebhookRequest()"]
    
    PaymentDriver --> EventType{"Event Type?"}
    
    EventType -->|"payment_intent.succeeded"| Success["PaymentIntentWebhook Job"]
    EventType -->|"payment_intent.processing"| Processing["PaymentIntentProcessingWebhook Job"]
    EventType -->|"payment_intent.payment_failed"| Failed["PaymentIntentFailureWebhook Job"]
    EventType -->|"charge.refunded"| Refunded["ChargeRefunded Job"]
    EventType -->|"customer.source.updated"| UpdateSource["Update Bank Account"]
    EventType -->|"charge.succeeded"| UpdateCharge["Update Payment Status"]
    EventType -->|"source.chargeable"| ChargeSource["Create Charge"]
    EventType -->|"mandate.updated"| UpdateMandate["Update Payment Method"]
    
    Success --> UpdatePayment["Update Payment Status"]
    Processing --> MarkProcessing["Mark as Processing"]
    Failed --> MarkFailed["Mark as Failed"]
    Refunded --> ProcessRefund["Process Refund"]
```

Sources:
- [app/PaymentDrivers/StripePaymentDriver.php:706-859](app/PaymentDrivers/StripePaymentDriver.php:706-859)

## Error Handling

The system includes robust error handling for payment gateway interactions:

1. Exceptions from payment gateways are caught
2. `processInternallyFailedPayment()` handles failed payments
3. `sendFailureMail()` notifies clients of payment failures
4. System logs errors for debugging
5. Invoice status is reverted when payments fail
6. Gateway fees are removed when payments fail

Sources:
- [app/PaymentDrivers/BaseDriver.php:544-591](app/PaymentDrivers/BaseDriver.php:544-591)
- [app/PaymentDrivers/BaseDriver.php:629-673](app/PaymentDrivers/BaseDriver.php:629-673)
- [app/Services/Invoice/InvoiceService.php:455-493](app/Services/Invoice/InvoiceService.php:455-493)

## Client-Side Components

The client-side integration consists of JavaScript files that handle payment form submission and interaction with payment gateway APIs:

- Stripe JavaScript: [public/js/clients/payments/stripe-credit-card.js]()
- Authorize.net: [public/js/clients/payments/authorize-credit-card-payment.js]()
- Saved payment methods: [public/js/clients/payment_methods/authorize-authorize-card.js]()

These files handle:
- Loading gateway libraries (Stripe.js, Accept.js)
- Creating payment forms
- Validating payment details
- Tokenizing payment information
- Submitting tokens to the server
- Handling success/error responses

Sources:
- [public/mix-manifest.json:15-22](public/mix-manifest.json:15-22)
- [public/js/clients/payments/stripe-browserpay.js:1-6729](public/js/clients/payments/stripe-browserpay.js:1-6729)

## Extending with New Gateways

To add a new payment gateway, you need to:

1. Create a new driver class extending `BaseDriver`
2. Implement required methods:
   - `init()`: Initialize the gateway SDK
   - `gatewayTypes()`: Return supported payment types
   - `setPaymentMethod()`: Initialize payment method handlers
   - `processPaymentView()`: Render payment forms
   - `processPaymentResponse()`: Process payment responses

3. Create payment method classes for each supported payment type
4. Add client-side JavaScript for payment form handling
5. Register the gateway in the system configuration

For examples, refer to existing implementations like `StripePaymentDriver` and `AuthorizePaymentDriver`.

Sources:
- [app/PaymentDrivers/StripePaymentDriver.php:65-107](app/PaymentDrivers/StripePaymentDriver.php:65-107)
- [app/PaymentDrivers/AuthorizePaymentDriver.php:32-65](app/PaymentDrivers/AuthorizePaymentDriver.php:32-65)

## Invoice Integration

Payment gateways integrate with the invoice system to update invoice status and balances:

### MarkPaid Service

The `MarkPaid` service marks an invoice as paid:

```mermaid
flowchart TD
    Start["MarkPaid.run()"]
    --> CheckStatus{"Is already paid?"}
    
    CheckStatus -->|Yes| ReturnInvoice["Return Invoice"]
    CheckStatus -->|No| MarkSent["Mark as sent if draft"]
    
    MarkSent --> UpdateBalance["Update balance"]
    UpdateBalance --> SetStatus["Set status to PAID"]
    SetStatus --> CreatePayment["Create payment record"]
    CreatePayment --> AttachPayment["Attach payment to invoice"]
    AttachPayment --> UpdateClient["Update client balance"]
    UpdateClient --> SendEmail["Send email notification"]
    SendEmail --> TriggerEvents["Trigger payment events"]
    TriggerEvents --> Return["Return updated invoice"]
```

Sources:
- [app/Services/Invoice/MarkPaid.php:31-131](app/Services/Invoice/MarkPaid.php:31-131)

### UpdateInvoicePayment Service

The `UpdateInvoicePayment` service applies a payment to invoices:

1. Gets invoices from payment hash
2. For each invoice:
   - Applies payment amount
   - Updates invoice balance and paid_to_date
   - Updates invoice status
   - Handles proforma invoices
   - Updates client balance

Sources:
- [app/Services/Payment/UpdateInvoicePayment.php:37-179](app/Services/Payment/UpdateInvoicePayment.php:37-179)

## Conclusion

The Payment Gateways Integration system in Invoice Ninja provides a flexible, extensible framework for processing payments through various gateways. The driver-based architecture allows for easy addition of new payment gateways and methods, while the robust error handling ensures reliable payment processing.

By following the patterns established in the existing gateway drivers, developers can extend the system to support additional payment providers and methods to meet their specific needs.

---

# Page: Billing and Subscription Handling

# Billing and Subscription Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/DataMapper/Billing/WebhookConfiguration.php](app/DataMapper/Billing/WebhookConfiguration.php)
- [app/Http/Controllers/ClientPortal/PaymentController.php](app/Http/Controllers/ClientPortal/PaymentController.php)
- [app/Http/Controllers/ClientPortal/SubscriptionPlanSwitchController.php](app/Http/Controllers/ClientPortal/SubscriptionPlanSwitchController.php)
- [app/Http/Middleware/ValidateSignature.php](app/Http/Middleware/ValidateSignature.php)
- [app/Http/Requests/ClientPortal/Subscriptions/ShowPlanSwitchRequest.php](app/Http/Requests/ClientPortal/Subscriptions/ShowPlanSwitchRequest.php)
- [app/Jobs/Ledger/UpdateLedger.php](app/Jobs/Ledger/UpdateLedger.php)
- [app/Jobs/Subscription/CleanStaleInvoiceOrder.php](app/Jobs/Subscription/CleanStaleInvoiceOrder.php)
- [app/Livewire/BillingPortalPurchase.php](app/Livewire/BillingPortalPurchase.php)
- [app/Livewire/BillingPortalPurchasev2.php](app/Livewire/BillingPortalPurchasev2.php)
- [app/Mail/Ninja/StripeConnectFailed.php](app/Mail/Ninja/StripeConnectFailed.php)
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php](app/PaymentDrivers/Authorize/AuthorizeCreditCard.php)
- [app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php](app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php)
- [app/PaymentDrivers/AuthorizePaymentDriver.php](app/PaymentDrivers/AuthorizePaymentDriver.php)
- [app/PaymentDrivers/BaseDriver.php](app/PaymentDrivers/BaseDriver.php)
- [app/Services/Credit/ApplyPayment.php](app/Services/Credit/ApplyPayment.php)
- [app/Services/Invoice/AddGatewayFee.php](app/Services/Invoice/AddGatewayFee.php)
- [app/Services/Invoice/ApplyPayment.php](app/Services/Invoice/ApplyPayment.php)
- [app/Services/Invoice/ApplyPaymentAmount.php](app/Services/Invoice/ApplyPaymentAmount.php)
- [app/Services/Invoice/AutoBillInvoice.php](app/Services/Invoice/AutoBillInvoice.php)
- [app/Services/Invoice/InvoiceService.php](app/Services/Invoice/InvoiceService.php)
- [app/Services/Invoice/MarkPaid.php](app/Services/Invoice/MarkPaid.php)
- [app/Services/Invoice/MarkSent.php](app/Services/Invoice/MarkSent.php)
- [app/Services/Payment/UpdateInvoicePayment.php](app/Services/Payment/UpdateInvoicePayment.php)
- [app/Services/Subscription/SubscriptionService.php](app/Services/Subscription/SubscriptionService.php)
- [app/Services/Subscription/ZeroCostProduct.php](app/Services/Subscription/ZeroCostProduct.php)
- [database/migrations/2021_03_23_233844_add_nullable_constraint_to_recurring_invoice_id.php](database/migrations/2021_03_23_233844_add_nullable_constraint_to_recurring_invoice_id.php)
- [resources/js/clients/payment_methods/authorize-authorize-card.js](resources/js/clients/payment_methods/authorize-authorize-card.js)
- [resources/js/clients/payments/authorize-credit-card-payment.js](resources/js/clients/payments/authorize-credit-card-payment.js)
- [resources/views/billing-portal/purchase.blade.php](resources/views/billing-portal/purchase.blade.php)
- [resources/views/billing-portal/purchasev2.blade.php](resources/views/billing-portal/purchasev2.blade.php)
- [resources/views/errors/guest.blade.php](resources/views/errors/guest.blade.php)
- [resources/views/portal/ninja2020/components/livewire/billing-portal-purchase.blade.php](resources/views/portal/ninja2020/components/livewire/billing-portal-purchase.blade.php)
- [resources/views/portal/ninja2020/components/livewire/billing-portal-purchasev2.blade.php](resources/views/portal/ninja2020/components/livewire/billing-portal-purchasev2.blade.php)
- [resources/views/portal/ninja2020/components/livewire/subscription-plan-switch.blade.php](resources/views/portal/ninja2020/components/livewire/subscription-plan-switch.blade.php)
- [resources/views/portal/ninja2020/subscriptions/switch.blade.php](resources/views/portal/ninja2020/subscriptions/switch.blade.php)

</details>



This document provides a detailed overview of the billing and subscription system in Invoice Ninja. It covers how recurring payments, subscription lifecycle management, and automatic billing processes work. For information about payment processing architecture, see [Payment Processing Architecture](#5.1), and for details on integrating with specific payment gateways, see [Payment Gateways Integration](#5.2).

## Overview

The Invoice Ninja billing system manages recurring subscriptions, automatic payments, and subscription plan changes. It integrates with payment gateways to process payments and handles credit application, pro-rata calculations, and invoice management for subscription services.

```mermaid
flowchart TB
    subgraph "Subscription Management"
        SubscriptionService["SubscriptionService"]
        ZeroCostProduct["ZeroCostProduct"]
    end

    subgraph "Invoice Processing"
        InvoiceService["InvoiceService"]
        MarkPaid["MarkPaid"]
        AddGatewayFee["AddGatewayFee"]
        UpdateInvoicePayment["UpdateInvoicePayment"]
    end

    subgraph "Automatic Billing"
        AutoBillInvoice["AutoBillInvoice"]
        ApplyPayment["ApplyPayment"]
        ApplyCredit["ApplyCredit"]
    end

    subgraph "Payment Processing"
        BaseDriver["BaseDriver"]
        GatewayTokenBilling["Gateway Token Billing"]
        CreatePayment["CreatePayment"]
    end

    subgraph "Client Portal"
        PaymentController["PaymentController"]
        BillingPortal["BillingPortalPurchase"]
        PlanSwitch["SubscriptionPlanSwitch"]
    end

    Client["Client"] --> BillingPortal
    Client --> PlanSwitch
    
    BillingPortal --> SubscriptionService
    PlanSwitch --> SubscriptionService
    
    SubscriptionService --> InvoiceService
    SubscriptionService --> BaseDriver
    
    AutoBillInvoice --> BaseDriver
    AutoBillInvoice --> ApplyCredit
    
    BaseDriver --> GatewayTokenBilling
    BaseDriver --> CreatePayment
    
    InvoiceService --> MarkPaid
    InvoiceService --> AddGatewayFee
    InvoiceService --> UpdateInvoicePayment

    PaymentController --> BaseDriver
```

Sources:
- app/Services/Subscription/SubscriptionService.php
- app/Services/Invoice/InvoiceService.php
- app/Services/Invoice/AutoBillInvoice.php
- app/PaymentDrivers/BaseDriver.php
- app/Http/Controllers/ClientPortal/PaymentController.php

## Subscription Lifecycle

The subscription system manages the entire lifecycle of a subscription, from initial purchase through recurring billing to cancellation or plan changes.

```mermaid
stateDiagram-v2
    [*] --> Trial: startTrial()
    [*] --> Purchase: completePurchase()
    Trial --> Active: Trial period ends
    Purchase --> Active
    Active --> PlanChange: handlePlanChange()
    Active --> Cancelled: cancel()
    PlanChange --> Active
    Cancelled --> [*]
```

### Subscription Purchase Process

When a client purchases a subscription, the following process occurs:

1. Client selects a subscription plan through the billing portal
2. The system creates an invoice for the initial payment
3. Client completes payment through a payment gateway
4. The system creates a recurring invoice for future billing
5. Webhook events may be triggered to external systems

The key method handling this flow is `completePurchase()` in the SubscriptionService:

```mermaid
sequenceDiagram
    participant Client
    participant BillingPortal as "Billing Portal"
    participant PaymentController
    participant SubscriptionService
    participant Gateway as "Payment Gateway"
    participant Invoice as "Invoice System"
    
    Client->>BillingPortal: Select plan
    BillingPortal->>PaymentController: Process payment
    PaymentController->>Gateway: Process transaction
    Gateway-->>PaymentController: Payment success
    PaymentController->>SubscriptionService: completePurchase(paymentHash)
    SubscriptionService->>Invoice: Create recurring invoice
    SubscriptionService->>Invoice: Mark invoice paid
    SubscriptionService-->>Client: Redirect to success page
```

Sources:
- app/Services/Subscription/SubscriptionService.php:82-162
- app/Http/Controllers/ClientPortal/PaymentController.php:127-164
- app/Livewire/BillingPortalPurchase.php

### Trial Subscriptions

The system supports trial periods for subscriptions. Trials are managed through the `startTrial()` method in the SubscriptionService:

```php
// Creating a trial subscription
$recurring_invoice->next_send_date = now()->addSeconds($this->subscription->trial_duration);
$recurring_invoice->next_send_date_client = now()->addSeconds($this->subscription->trial_duration);
$recurring_invoice->backup = 'is_trial';
```

When a trial is initiated, the system:
1. Creates a recurring invoice with a future billing date
2. Sets trial-specific metadata
3. Applies any promo codes or discounts
4. Sends trial start notifications

Sources:
- app/Services/Subscription/SubscriptionService.php:252-307

## Automatic Billing

The automatic billing system is a core component that handles recurring payments for subscriptions.

### Auto-Billing Process

```mermaid
flowchart TD
    Start["AutoBillInvoice::run()"] --> CheckInvoice{"Is invoice\npayable?"}
    CheckInvoice -->|No| End["Return invoice"]
    CheckInvoice -->|Yes| MarkSent["Mark invoice as sent"]
    MarkSent --> CheckZeroBalance{"Is balance\nzero?"}
    CheckZeroBalance -->|Yes| MarkPaid["Mark invoice as paid"]
    CheckZeroBalance -->|No| ApplyCredits{"Use credits\nfor payment?"}
    
    ApplyCredits -->|Yes| UseCredits["applyCreditPayment()"]
    UseCredits --> CheckBalance{"Balance\nremaining?"}
    ApplyCredits -->|No| CheckUnapplied{"Use unapplied\npayments?"}
    
    CheckUnapplied -->|Yes| UseUnapplied["applyUnappliedPayment()"]
    UseUnapplied --> CheckBalance
    CheckUnapplied -->|No| CheckBalance
    
    CheckBalance -->|No| End
    CheckBalance -->|Yes| GetPaymentMethod["Retrieve client's\npayment method"]
    
    GetPaymentMethod --> PaymentMethodFound{"Payment\nmethod found?"}
    PaymentMethodFound -->|No| ThrowException["Throw exception"]
    PaymentMethodFound -->|Yes| AddGatewayFee["Add gateway fee to invoice"]
    
    AddGatewayFee --> CreatePaymentHash["Create payment hash"]
    CreatePaymentHash --> ProcessPayment["Process payment through gateway"]
    
    ProcessPayment --> PaymentSuccess{"Payment\nsuccessful?"}
    PaymentSuccess -->|Yes| LogSuccess["Log success and send notifications"]
    PaymentSuccess -->|No| LogFailure["Log failure and send notifications"]
    
    LogSuccess --> End
    LogFailure --> IncrementTries["Increment auto_bill_tries"]
    IncrementTries --> CheckMaxTries{"Reached max\ntries?"}
    CheckMaxTries -->|Yes| DisableAutoBill["Disable auto-billing"]
    CheckMaxTries -->|No| End
    DisableAutoBill --> End
```

The `AutoBillInvoice` class is responsible for automatically billing invoices with stored payment methods. Key steps in this process:

1. Verify the invoice is payable (not paid, not deleted)
2. Apply any available credits to the invoice
3. Apply any unapplied payments to the invoice
4. Retrieve the client's stored payment methods
5. Select an appropriate payment method based on amount and limits
6. Add gateway fees if applicable
7. Process the payment through the selected gateway
8. Handle success or failure cases

Sources:
- app/Services/Invoice/AutoBillInvoice.php:42-207
- app/Services/Invoice/AddGatewayFee.php:24-134

### Credit Application

Before charging a payment method, the system first attempts to apply available credits to the invoice:

```php
// Apply credits to invoice payment
public function applyCreditPayment(): self
{
    // Get available credits
    $available_credits = Credit::query()
        ->where('client_id', $this->client->id)
        ->where('is_deleted', false)
        ->where('balance', '>', 0)
        ->orderBy('created_at')
        ->get();

    // Apply credits to invoice
    // ...
    
    $this->finalizePaymentUsingCredits();

    return $this;
}
```

This approach minimizes unnecessary payment processing by using available credits first.

Sources:
- app/Services/Invoice/AutoBillInvoice.php:374-434
- app/Services/Credit/ApplyPayment.php:22-153

## Gateway Integration for Recurring Billing

The system supports token billing (recurring payments) through various payment gateways. The `BaseDriver` class provides the foundation for all payment gateway integrations.

```mermaid
flowchart TD
    subgraph "Payment Gateway Framework"
        BaseDriver["BaseDriver"]
        AbstractPaymentDriver["AbstractPaymentDriver"]
        
        BaseDriver -->|extends| AbstractPaymentDriver
    end
    
    subgraph "Gateway Implementations"
        AuthorizePaymentDriver["AuthorizePaymentDriver"]
        StripePaymentDriver["StripePaymentDriver"]
        OtherGateways["Other Gateway Drivers"]
        
        AuthorizePaymentDriver -->|extends| BaseDriver
        StripePaymentDriver -->|extends| BaseDriver
        OtherGateways -->|extends| BaseDriver
    end
    
    subgraph "Token Billing Process"
        TokenBilling["tokenBilling()"]
        CreatePayment["createPayment()"]
        AttachInvoices["attachInvoices()"]
        
        TokenBilling -->|uses| CreatePayment
        CreatePayment -->|calls| AttachInvoices
    end
    
    BaseDriver --> TokenBilling
    
    subgraph "Client Data"
        ClientGatewayToken["ClientGatewayToken"]
        PaymentHash["PaymentHash"]
        
        TokenBilling -->|requires| ClientGatewayToken
        TokenBilling -->|requires| PaymentHash
    end
```

### Token Billing Process

Token billing is used for automatic recurring payments. The process:

1. Retrieves a stored payment method (ClientGatewayToken)
2. Uses the payment hash to track payment details (invoices, amounts)
3. Processes the payment through the appropriate gateway
4. Creates a payment record and attaches it to invoices
5. Updates balances on invoices and the client

The key method is `tokenBilling()` in gateway drivers, which handles gateway-specific logic for processing stored payment methods.

Sources:
- app/PaymentDrivers/BaseDriver.php:236-238
- app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:151-201

### Gateway Fee Handling

When processing payments, the system can add gateway fees to cover transaction costs:

```php
// Add gateway fee to invoice
public function addGatewayFee(CompanyGateway $company_gateway, $gateway_type_id, float $amount, string $payment_hash_string)
{
    $this->removeUnpaidGatewayFees();

    $this->invoice = (new AddGatewayFee($company_gateway, $gateway_type_id, $this->invoice, $amount, $payment_hash_string))->run();

    return $this;
}
```

Fees can be calculated as fixed amounts or percentages based on the gateway configuration. The system marks fees with a special line item type (type_id = 3 for unpaid fees, type_id = 4 for paid fees).

Sources:
- app/Services/Invoice/InvoiceService.php:128-135
- app/Services/Invoice/AddGatewayFee.php:24-134

## Plan Changes and Upgrades

The system supports customers switching between subscription plans with pro-rated billing.

```mermaid
sequenceDiagram
    participant Client
    participant PlanSwitchController as "SubscriptionPlanSwitchController"
    participant SubscriptionService
    participant Invoice as "Invoice System"
    participant Credit as "Credit System"
    
    Client->>PlanSwitchController: Request plan change
    PlanSwitchController->>SubscriptionService: calculateUpgradePriceV2()
    SubscriptionService->>SubscriptionService: calculateProRataRefund()
    PlanSwitchController->>Client: Display change options
    
    Client->>PlanSwitchController: Confirm plan change
    alt Payment required
        PlanSwitchController->>SubscriptionService: createChangePlanInvoice()
        SubscriptionService->>Invoice: Create invoice for price difference
        Client->>Invoice: Pay invoice
    else No payment required
        PlanSwitchController->>SubscriptionService: createChangePlanCreditV2()
        SubscriptionService->>Credit: Create credit for unused portion
        SubscriptionService->>Invoice: Create new recurring invoice
    end
    
    SubscriptionService->>SubscriptionService: createNewRecurringInvoice()
    SubscriptionService-->>Client: Redirect to new subscription
```

### Pro-Rata Calculations

When switching plans, the system performs pro-rata calculations to determine credits or charges:

```php
// Calculate pro-rata refund for switching plans
private function calculateProRataRefundForSubscription($invoice): float
{
    if (!$invoice || !$invoice->date || $invoice->status_id != Invoice::STATUS_PAID) {
        return 0;
    }

    /*Remove previous refunds from the calculation*/
    $invoice->line_items = collect($invoice->line_items)->filter(function ($item) {
        return $item->product_key != ctrans("texts.refund");
    })->toArray();

    $amount = $invoice->calc()->getTotal();
    $start_date = Carbon::parse($invoice->date);
    $current_date = now();
    $days_of_subscription_used = intval(abs($start_date->diffInDays($current_date)));
    $days_in_frequency = $this->getDaysInFrequency();
    $pro_rata_refund = round((($days_in_frequency - $days_of_subscription_used) / $days_in_frequency) * $amount, 2);

    return max(0, $pro_rata_refund);
}
```

This ensures customers only pay for the portion of a subscription they've used when upgrading or downgrading plans.

Sources:
- app/Services/Subscription/SubscriptionService.php:321-446
- app/Http/Controllers/ClientPortal/SubscriptionPlanSwitchController.php:20-45

## Client Portal User Experience

The billing portal provides the client-facing interface for subscription management.

### Billing Portal Components

```mermaid
flowchart LR
    subgraph "Client Portal Components"
        BillingPortalPurchase["BillingPortalPurchase (Livewire)"]
        SubscriptionPlanSwitch["SubscriptionPlanSwitch (Livewire)"]
        PaymentController["PaymentController"]
    end
    
    subgraph "Views"
        PurchaseView["billing-portal/purchase.blade.php"]
        PlanSwitchView["subscriptions/switch.blade.php"]
        PaymentMethodView["payments/show.blade.php"]
    end
    
    BillingPortalPurchase --> PurchaseView
    SubscriptionPlanSwitch --> PlanSwitchView
    PaymentController --> PaymentMethodView
    
    subgraph "JavaScript"
        AuthorizeCardJs["authorize-credit-card-payment.js"]
        AuthorizeAuthJs["authorize-authorize-card.js"]
    end
    
    PurchaseView --> AuthorizeCardJs
    PlanSwitchView --> AuthorizeAuthJs
```

The billing portal uses Livewire components for reactive user interfaces, handling:

1. Authentication/registration
2. Product selection
3. Optional add-ons
4. Promo code application
5. Payment method selection and processing

Sources:
- resources/views/portal/ninja2020/components/livewire/billing-portal-purchase.blade.php
- resources/views/portal/ninja2020/components/livewire/billing-portal-purchasev2.blade.php
- resources/views/billing-portal/purchase.blade.php
- app/Livewire/BillingPortalPurchase.php

### Payment Processing Flow

When a client makes a payment through the portal:

1. The client selects a payment method
2. The appropriate gateway view is presented
3. Payment information is securely collected
4. The payment is processed through the gateway
5. On success, invoices are marked as paid
6. The client is redirected to a confirmation page

```php
// Process payment response
public function response(PaymentResponseRequest $request)
{
    $gateway = CompanyGateway::findOrFail($request->input('company_gateway_id'));
    $payment_hash = PaymentHash::with('fee_invoice')->where('hash', $request->payment_hash)->firstOrFail();
    
    $invoice = $payment_hash->fee_invoice;
    $client = $invoice ? $invoice->client : auth()->guard('contact')->user()->client;
    
    // Check if invoice is already paid
    if ($invoice && $invoice->status_id == Invoice::STATUS_PAID) {
        // Return invoice view
    }
    
    return $gateway
        ->driver($client)
        ->setPaymentMethod($request->input('payment_method_id'))
        ->setPaymentHash($payment_hash)
        ->checkRequirements()
        ->processPaymentResponse($request);
}
```

Sources:
- app/Http/Controllers/ClientPortal/PaymentController.php:127-164
- resources/js/clients/payments/authorize-credit-card-payment.js

## Error Handling and Notifications

The system includes comprehensive error handling for payment failures:

```php
// Handle failed payment
public function processInternallyFailedPayment($gateway, $e)
{
    if (!is_null($this->payment_hash)) {
        $this->unWindGatewayFees($this->payment_hash);
    }

    $error = $e->getMessage();

    if (!$this->payment_hash) {
        throw new PaymentFailed($error, $e->getCode());
    }

    $this->sendFailureMail($error);

    SystemLogger::dispatch(
        $gateway->payment_hash,
        SystemLog::CATEGORY_GATEWAY_RESPONSE,
        SystemLog::EVENT_GATEWAY_ERROR,
        $gateway::SYSTEM_LOG_TYPE,
        $gateway->client,
        $gateway->client->company,
    );

    throw new PaymentFailed($error, $e->getCode());
}
```

When payments fail, the system:
1. Removes any gateway fees that were added
2. Logs the failure
3. Sends failure notifications to clients and administrators
4. For auto-billing, tracks failure attempts and may disable auto-billing after repeated failures

Sources:
- app/PaymentDrivers/BaseDriver.php:544-592
- app/Services/Invoice/AutoBillInvoice.php:164-180

## Conclusion

The Invoice Ninja billing and subscription system provides a comprehensive solution for managing recurring payments, subscription lifecycle events, and integration with payment gateways. The system handles complex scenarios like pro-rated billing for plan changes, applying credits, and automatic payment processing.

The architecture separates concerns between subscription management, invoice processing, payment handling, and the client-facing interface, allowing for flexibility and extensibility while maintaining a consistent user experience.

---

# Page: Document Generation

# Document Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Commands/DesignUpdate.php](app/Console/Commands/DesignUpdate.php)
- [app/Http/Controllers/PreviewController.php](app/Http/Controllers/PreviewController.php)
- [app/Jobs/Util/ProcessBulk.php](app/Jobs/Util/ProcessBulk.php)
- [app/Models/Credit.php](app/Models/Credit.php)
- [app/Models/Expense.php](app/Models/Expense.php)
- [app/Models/Invoice.php](app/Models/Invoice.php)
- [app/Models/Payment.php](app/Models/Payment.php)
- [app/Models/Product.php](app/Models/Product.php)
- [app/Models/PurchaseOrder.php](app/Models/PurchaseOrder.php)
- [app/Models/Quote.php](app/Models/Quote.php)
- [app/Models/RecurringInvoice.php](app/Models/RecurringInvoice.php)
- [app/Models/RecurringQuote.php](app/Models/RecurringQuote.php)
- [app/Models/Task.php](app/Models/Task.php)
- [app/Services/Client/Statement.php](app/Services/Client/Statement.php)
- [app/Services/Pdf/DesignExtractor.php](app/Services/Pdf/DesignExtractor.php)
- [app/Services/Pdf/PdfBuilder.php](app/Services/Pdf/PdfBuilder.php)
- [app/Services/Pdf/PdfConfiguration.php](app/Services/Pdf/PdfConfiguration.php)
- [app/Services/Pdf/PdfMock.php](app/Services/Pdf/PdfMock.php)
- [app/Services/Pdf/PdfService.php](app/Services/Pdf/PdfService.php)
- [app/Services/Pdf/Purify.php](app/Services/Pdf/Purify.php)
- [app/Services/PdfMaker/Design.php](app/Services/PdfMaker/Design.php)
- [app/Services/PdfMaker/Designs/Utilities/DesignHelpers.php](app/Services/PdfMaker/Designs/Utilities/DesignHelpers.php)
- [app/Services/PdfMaker/PdfMaker.php](app/Services/PdfMaker/PdfMaker.php)
- [app/Services/PdfMaker/PdfMakerUtilities.php](app/Services/PdfMaker/PdfMakerUtilities.php)
- [app/Services/Template/TemplateMock.php](app/Services/Template/TemplateMock.php)
- [app/Services/Template/TemplateService.php](app/Services/Template/TemplateService.php)
- [app/Transformers/CreditTransformer.php](app/Transformers/CreditTransformer.php)
- [app/Transformers/ExpenseTransformer.php](app/Transformers/ExpenseTransformer.php)
- [app/Transformers/InvoiceTransformer.php](app/Transformers/InvoiceTransformer.php)
- [app/Transformers/PaymentTransformer.php](app/Transformers/PaymentTransformer.php)
- [app/Transformers/ProductTransformer.php](app/Transformers/ProductTransformer.php)
- [app/Transformers/PurchaseOrderTransformer.php](app/Transformers/PurchaseOrderTransformer.php)
- [app/Transformers/QuoteTransformer.php](app/Transformers/QuoteTransformer.php)
- [app/Transformers/RecurringInvoiceTransformer.php](app/Transformers/RecurringInvoiceTransformer.php)
- [app/Transformers/RecurringQuoteTransformer.php](app/Transformers/RecurringQuoteTransformer.php)
- [app/Utils/Traits/BulkOptions.php](app/Utils/Traits/BulkOptions.php)
- [app/Utils/Traits/GeneratesConvertedQuoteCounter.php](app/Utils/Traits/GeneratesConvertedQuoteCounter.php)
- [app/Utils/Traits/GeneratesCounter.php](app/Utils/Traits/GeneratesCounter.php)
- [app/Utils/Traits/Pdf/PdfMaker.php](app/Utils/Traits/Pdf/PdfMaker.php)
- [database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php](database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php)
- [database/seeders/DesignSeeder.php](database/seeders/DesignSeeder.php)
- [tests/Feature/Template/TemplateTest.php](tests/Feature/Template/TemplateTest.php)
- [tests/Pdf/PdfServiceTest.php](tests/Pdf/PdfServiceTest.php)
- [tests/Pdf/PdfmockTest.php](tests/Pdf/PdfmockTest.php)
- [tests/Unit/GeneratesCounterTest.php](tests/Unit/GeneratesCounterTest.php)

</details>



The Invoice Ninja system provides comprehensive document generation capabilities, allowing users to create professional-looking invoices, quotes, credits, purchase orders, statements, and delivery notes as PDFs. This page explains the architecture, components, and workflow of the document generation system.

For information on Email Templates, see [Email Templating System](#7.1). For information on PDF customization options, see [Custom Designs](#6.3).

## Overview

The document generation system transforms data from the application's models (invoices, quotes, etc.) into formatted PDF documents using customizable templates. The system handles various document types and supports features such as custom designs, localization, and dynamic content generation.

```mermaid
flowchart TB
    subgraph "Document Generation System"
        PdfService["PdfService"]
        PdfConfig["PdfConfiguration"]
        PdfDesigner["PdfDesigner"]
        PdfBuilder["PdfBuilder"]
        TemplateService["TemplateService"]
        HtmlEngine["HtmlEngine"]
    end

    subgraph "Input"
        Models["Entity Models\n(Invoice, Quote, Credit, etc.)"]
        Designs["Design Templates"]
        Settings["Company/Client Settings"]
    end

    subgraph "Output"
        PDF["PDF Document"]
        HTMLOutput["HTML Output"]
    end

    Models --> PdfService
    Designs --> PdfDesigner
    Settings --> PdfConfig

    PdfService --> PdfConfig
    PdfService --> PdfDesigner
    PdfService --> PdfBuilder
    PdfDesigner --> PdfBuilder
    PdfBuilder --> HTMLOutput
    HTMLOutput --> PDF
    TemplateService --> HTMLOutput
    HtmlEngine --> TemplateService
```

Sources: [app/Services/Pdf/PdfService.php:60-81](app/Services/Pdf/PdfService.php:60-81), [app/Services/Pdf/PdfBuilder.php:70-81](app/Services/Pdf/PdfBuilder.php:70-81)

## Core Components

The document generation system consists of several key components that work together to produce the final PDF document.

### PdfService

The central service that orchestrates the PDF generation process. It initializes other components, processes the HTML, and generates the final PDF.

### PdfConfiguration

Responsible for configuring the PDF generation settings, including entity details, design templates, currency formats, and other visual aspects.

### PdfDesigner

Handles the design aspects of the document, including building from template partials and arranging document sections.

### PdfBuilder

Builds the HTML document structure by processing template sections, parsing variables, and organizing content.

### TemplateService

Used for template processing, including variable replacement, Twig template rendering, and HTML-to-PDF conversion.

```mermaid
classDiagram
    class PdfService {
        +invitation
        +company
        +config
        +builder
        +designer
        +html_variables
        +document_type
        +options
        +boot()
        +getPdf()
        +getHtml()
        +init()
    }
    
    class PdfBuilder {
        +service
        +sections
        +document
        +build()
        +getCompiledHTML()
        +getTemplate()
        +parseTwigElements()
        +removeEmptyElements()
        +buildSections()
    }
    
    class PdfDesigner {
        +service
        +template
        +build()
        +buildFromPartials()
    }
    
    class PdfConfiguration {
        +service
        +entity
        +entity_string
        +client
        +vendor
        +design
        +settings
        +init()
        +setPdfVariables()
        +setCountry()
        +setCurrency()
    }
    
    class TemplateService {
        +template
        +document
        +twig
        +build()
        +compose()
        +getHtml()
        +getPdf()
        +parseNinjaBlocks()
        +parseVariables()
    }
    
    PdfService --> PdfConfiguration
    PdfService --> PdfDesigner
    PdfService --> PdfBuilder
    PdfBuilder --> TemplateService
```

Sources: [app/Services/Pdf/PdfService.php:32-58](app/Services/Pdf/PdfService.php:32-58), [app/Services/Pdf/PdfBuilder.php:26-57](app/Services/Pdf/PdfBuilder.php:26-57), [app/Services/Template/TemplateService.php:48-83](app/Services/Template/TemplateService.php:48-83)

## Document Generation Process

The document generation process follows a specific workflow, from initializing the service to producing the final PDF.

```mermaid
sequenceDiagram
    participant Controller
    participant PdfService
    participant PdfConfig as PdfConfiguration
    participant PdfDesigner
    participant PdfBuilder
    participant TemplateService
    participant PdfEngine as "PDF Engine (Snappdf)"
    
    Controller->>PdfService: Create(invitation, document_type, options)
    Controller->>PdfService: boot()
    PdfService->>PdfConfig: init()
    PdfConfig-->>PdfService: configured service
    
    PdfService->>PdfDesigner: build() or buildFromPartials()
    PdfDesigner-->>PdfService: template design
    
    PdfService->>PdfBuilder: build()
    PdfBuilder->>PdfBuilder: getTemplate()
    PdfBuilder->>PdfBuilder: buildSections()
    PdfBuilder->>PdfBuilder: parseTwigElements()
    PdfBuilder->>PdfBuilder: removeEmptyElements()
    PdfBuilder-->>PdfService: built document
    
    Controller->>PdfService: getPdf()
    PdfService->>PdfService: getHtml()
    PdfService->>PdfEngine: generate(html)
    PdfEngine-->>PdfService: pdf document
    PdfService-->>Controller: return pdf
```

Sources: [app/Services/Pdf/PdfService.php:74-116](app/Services/Pdf/PdfService.php:74-116), [app/Http/Controllers/PreviewController.php:84-105](app/Http/Controllers/PreviewController.php:84-105)

## Supported Document Types

The system supports several document types, each with its own specific requirements and configurations:

| Document Type | Description | Main Entity | Controller |
|---------------|-------------|-------------|------------|
| Invoice | Standard billing document | Invoice | InvoiceController |
| Quote | Pre-sale document that can be converted to invoice | Quote | QuoteController |
| Credit | Document for issuing credit to clients | Credit | CreditController |
| Purchase Order | Document for ordering from vendors | PurchaseOrder | PurchaseOrderController |
| Statement | Summary of client transactions | N/A (Uses Invoice) | ClientController |
| Delivery Note | Document for product shipments | N/A (Uses Invoice) | N/A |
| Recurring Invoice | Template for recurring invoices | RecurringInvoice | RecurringInvoiceController |

Sources: [app/Services/Pdf/PdfService.php:56-59](app/Services/Pdf/PdfService.php:56-59), [app/Models/Invoice.php:140-145](app/Models/Invoice.php:140-145), [app/Models/Quote.php:118-128](app/Models/Quote.php:118-128), [app/Models/Credit.php:30-40](app/Models/Credit.php:30-40), [app/Models/RecurringInvoice.php:129-137](app/Models/RecurringInvoice.php:129-137)

## Design Templates

Document designs are managed through the `Design` model. Each design consists of HTML templates for different sections:

- **Header**: Contains company information, logo, and document title
- **Body**: The main content including tables for products/services
- **Footer**: Document notes, terms, and additional information
- **Includes**: CSS styles and other resources

Templates can be customized and created through the UI, with changes stored in the database. The system provides several built-in design templates.

```mermaid
flowchart TD
    subgraph "Design Structure"
        Header["Header Section"]
        Body["Body Section"]
        Footer["Footer Section"]
        Includes["Includes (CSS/JS)"]
    end
    
    subgraph "Content Sections"
        CompanyDetails["Company Details"]
        ClientDetails["Client Details"]
        EntityDetails["Entity Details (Invoice, Quote, etc.)"]
        ProductTable["Product/Service Table"]
        TaskTable["Task Table"]
        TableTotals["Table Totals"]
    end
    
    Header --> CompanyDetails
    Header --> ClientDetails
    Body --> EntityDetails
    Body --> ProductTable
    Body --> TaskTable
    Body --> TableTotals
    
    Design["Design Object"] --> Header
    Design --> Body
    Design --> Footer
    Design --> Includes
```

Sources: [app/Services/PdfMaker/Design.php:76-87](app/Services/PdfMaker/Design.php:76-87), [app/Services/Template/TemplateService.php:433-477](app/Services/Template/TemplateService.php:433-477)

## HTML Generation and Processing

The system generates HTML before converting it to PDF. This involves several steps:

1. **Template Composition**: Combining design sections (header, body, footer)
2. **Variable Replacement**: Replacing placeholders with actual data
3. **Twig Template Processing**: Rendering Twig templates for dynamic content
4. **HTML Cleaning**: Ensuring the HTML is valid and secure

The HTML generation leverages the Twig templating engine for powerful template features including conditionals, loops, and filters.

Sources: [app/Services/Template/TemplateService.php:173-182](app/Services/Template/TemplateService.php:173-182), [app/Services/Pdf/PdfBuilder.php:194-230](app/Services/Pdf/PdfBuilder.php:194-230)

## PDF Conversion

The final HTML is converted to PDF using one of several available engines:

1. **Snappdf**: Default PDF engine using Chromium headless browser
2. **Ninja PDF**: Hosted PDF service (for InvoiceNinja hosted version)

The PDF conversion process includes additional features like page numbering and handling special document types like e-invoices.

Sources: [app/Utils/Traits/Pdf/PdfMaker.php:29-104](app/Utils/Traits/Pdf/PdfMaker.php:29-104), [app/Services/Template/TemplateService.php:277-292](app/Services/Template/TemplateService.php:277-292)

## Variable System

The document generation system uses a sophisticated variable system to populate templates with dynamic data. Variables are prefixed with a dollar sign (e.g., `$invoice.number`, `$client.name`).

The main categories of variables include:

- **Entity Variables**: Specific to the document type (invoice, quote, etc.)
- **Client Variables**: Client information and settings
- **Company Variables**: Company details and settings
- **Product/Task Variables**: Line item details
- **Custom Variables**: User-defined custom fields

Variables are processed and replaced during HTML generation, allowing for highly customizable document designs.

```mermaid
flowchart LR
    subgraph "Variable Sources"
        EntityData["Entity Data\n(Invoice, Quote, etc.)"]
        ClientData["Client Data"]
        CompanyData["Company Data"]
        LineItems["Line Items\n(Products/Tasks)"]
        Settings["Settings"]
    end
    
    subgraph "Variable Processing"
        HtmlEngine["HtmlEngine/\nVendorHtmlEngine"]
        VariableGeneration["generateLabelsAndValues()"]
        VariableReplacement["Variable Replacement"]
    end
    
    EntityData --> HtmlEngine
    ClientData --> HtmlEngine
    CompanyData --> HtmlEngine
    LineItems --> HtmlEngine
    Settings --> HtmlEngine
    
    HtmlEngine --> VariableGeneration
    VariableGeneration --> VariableReplacement
    VariableReplacement --> Template["Template with\nReplaced Variables"]
```

Sources: [app/Services/Template/TemplateService.php:487-513](app/Services/Template/TemplateService.php:487-513), [app/Services/PdfMaker/Design.php:141-224](app/Services/PdfMaker/Design.php:141-224)

## Special Document Types

### Statements

Statements are special documents that summarize a client's financial activity over a period. They include:

- Invoice history
- Payment history
- Credit history
- Aging information (outstanding balances by time period)
- Unapplied credits and payments

Statements require additional processing to gather and organize the relevant data before generating the PDF.

Sources: [app/Services/Client/Statement.php:46-125](app/Services/Client/Statement.php:46-125), [app/Services/Pdf/PdfBuilder.php:328-391](app/Services/Pdf/PdfBuilder.php:328-391)

### Delivery Notes

Delivery notes focus on product shipment information rather than financial details. They typically include:

- Shipping address
- Product details without prices
- Quantity information
- Custom product fields

Delivery notes use a simplified template that omits financial information such as totals, taxes, and payment terms.

Sources: [app/Services/PdfMaker/Design.php:432-467](app/Services/PdfMaker/Design.php:432-467)

## PDF Preview and Generation

The system provides functionality for previewing documents before finalizing them, which is useful for design customization. The preview function generates temporary PDFs based on:

1. **Live data**: Using actual entity data
2. **Mock data**: Using placeholder data for design previews

The `PreviewController` handles different preview scenarios, including design previews and template customization.

Sources: [app/Http/Controllers/PreviewController.php:57-107](app/Http/Controllers/PreviewController.php:57-107), [app/Http/Controllers/PreviewController.php:117-138](app/Http/Controllers/PreviewController.php:117-138)

## Number Generation

Document numbers are generated using the `GeneratesCounter` trait, which provides methods for generating sequential and formatted document numbers. This includes support for:

- Customizable number formats with variables and counters
- Client-specific counters
- Company-wide counters
- Pattern-based formatting

Numbers can include date components, prefixes, and dynamic counter values.

Sources: [app/Utils/Traits/GeneratesCounter.php:42-94](app/Utils/Traits/GeneratesCounter.php:42-94), [app/Utils/Traits/GeneratesCounter.php:174-179](app/Utils/Traits/GeneratesCounter.php:174-179)

## Integration with Other Systems

The document generation system integrates with several other components of the Invoice Ninja platform:

1. **Email System**: For sending generated documents
2. **Payment System**: For including payment links and information
3. **Client Portal**: For displaying documents to clients
4. **Custom Fields**: For including user-defined data in documents
5. **Localization**: For translating document content

These integrations provide a comprehensive document management solution within the broader Invoice Ninja platform.

## Technical Implementation

### Key Files

- **PdfService**: `app/Services/Pdf/PdfService.php` - Main service orchestrating PDF generation
- **PdfBuilder**: `app/Services/Pdf/PdfBuilder.php` - Builds the PDF document structure
- **Design**: `app/Services/PdfMaker/Design.php` - Handles design template components
- **TemplateService**: `app/Services/Template/TemplateService.php` - Manages template rendering
- **PreviewController**: `app/Http/Controllers/PreviewController.php` - Handles PDF previews

### Key Methods

- `PdfService::boot()`: Initializes the PDF generation process
- `PdfService::getPdf()`: Generates the final PDF
- `PdfBuilder::build()`: Constructs the document structure
- `TemplateService::parseVariables()`: Processes and replaces template variables
- `Design::elements()`: Defines document section elements

## Conclusion

The Document Generation system in Invoice Ninja provides a powerful and flexible way to create professional PDFs for various business documents. Its modular architecture allows for extensive customization while maintaining consistency and quality across different document types.

---

# Page: PDF Generation System

# PDF Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Commands/DesignUpdate.php](app/Console/Commands/DesignUpdate.php)
- [app/Http/Controllers/PreviewController.php](app/Http/Controllers/PreviewController.php)
- [app/Jobs/Util/ProcessBulk.php](app/Jobs/Util/ProcessBulk.php)
- [app/Models/Credit.php](app/Models/Credit.php)
- [app/Models/Expense.php](app/Models/Expense.php)
- [app/Models/Invoice.php](app/Models/Invoice.php)
- [app/Models/Payment.php](app/Models/Payment.php)
- [app/Models/Product.php](app/Models/Product.php)
- [app/Models/PurchaseOrder.php](app/Models/PurchaseOrder.php)
- [app/Models/Quote.php](app/Models/Quote.php)
- [app/Models/RecurringInvoice.php](app/Models/RecurringInvoice.php)
- [app/Models/RecurringQuote.php](app/Models/RecurringQuote.php)
- [app/Models/Task.php](app/Models/Task.php)
- [app/Services/Client/Statement.php](app/Services/Client/Statement.php)
- [app/Services/Pdf/DesignExtractor.php](app/Services/Pdf/DesignExtractor.php)
- [app/Services/Pdf/PdfBuilder.php](app/Services/Pdf/PdfBuilder.php)
- [app/Services/Pdf/PdfConfiguration.php](app/Services/Pdf/PdfConfiguration.php)
- [app/Services/Pdf/PdfMock.php](app/Services/Pdf/PdfMock.php)
- [app/Services/Pdf/PdfService.php](app/Services/Pdf/PdfService.php)
- [app/Services/Pdf/Purify.php](app/Services/Pdf/Purify.php)
- [app/Services/PdfMaker/Design.php](app/Services/PdfMaker/Design.php)
- [app/Services/PdfMaker/Designs/Utilities/DesignHelpers.php](app/Services/PdfMaker/Designs/Utilities/DesignHelpers.php)
- [app/Services/PdfMaker/PdfMaker.php](app/Services/PdfMaker/PdfMaker.php)
- [app/Services/PdfMaker/PdfMakerUtilities.php](app/Services/PdfMaker/PdfMakerUtilities.php)
- [app/Services/Template/TemplateMock.php](app/Services/Template/TemplateMock.php)
- [app/Services/Template/TemplateService.php](app/Services/Template/TemplateService.php)
- [app/Transformers/CreditTransformer.php](app/Transformers/CreditTransformer.php)
- [app/Transformers/ExpenseTransformer.php](app/Transformers/ExpenseTransformer.php)
- [app/Transformers/InvoiceTransformer.php](app/Transformers/InvoiceTransformer.php)
- [app/Transformers/PaymentTransformer.php](app/Transformers/PaymentTransformer.php)
- [app/Transformers/ProductTransformer.php](app/Transformers/ProductTransformer.php)
- [app/Transformers/PurchaseOrderTransformer.php](app/Transformers/PurchaseOrderTransformer.php)
- [app/Transformers/QuoteTransformer.php](app/Transformers/QuoteTransformer.php)
- [app/Transformers/RecurringInvoiceTransformer.php](app/Transformers/RecurringInvoiceTransformer.php)
- [app/Transformers/RecurringQuoteTransformer.php](app/Transformers/RecurringQuoteTransformer.php)
- [app/Utils/Traits/BulkOptions.php](app/Utils/Traits/BulkOptions.php)
- [app/Utils/Traits/GeneratesConvertedQuoteCounter.php](app/Utils/Traits/GeneratesConvertedQuoteCounter.php)
- [app/Utils/Traits/GeneratesCounter.php](app/Utils/Traits/GeneratesCounter.php)
- [app/Utils/Traits/Pdf/PdfMaker.php](app/Utils/Traits/Pdf/PdfMaker.php)
- [database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php](database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php)
- [database/seeders/DesignSeeder.php](database/seeders/DesignSeeder.php)
- [tests/Feature/Template/TemplateTest.php](tests/Feature/Template/TemplateTest.php)
- [tests/Pdf/PdfServiceTest.php](tests/Pdf/PdfServiceTest.php)
- [tests/Pdf/PdfmockTest.php](tests/Pdf/PdfmockTest.php)
- [tests/Unit/GeneratesCounterTest.php](tests/Unit/GeneratesCounterTest.php)

</details>



This page documents the PDF generation system in Invoice Ninja, which is responsible for converting various entities (invoices, quotes, credits, etc.) into professional PDF documents. For information about specific document templates, see [Document Templates](#6.2).

## Overview

The PDF generation system takes entity data (invoices, quotes, etc.), applies it to HTML templates, processes variables and formatting, then renders the result as a PDF document. The system supports customization through template designs, variable substitution, and formatting options.

```mermaid
flowchart TD
    subgraph "Request Layer"
        ClientRequest["Client Request"]
        PreviewController["PreviewController"]
    end
    
    subgraph "Core PDF Services"
        PdfService["PdfService"]
        PdfConfig["PdfConfiguration"]
        PdfDesigner["PdfDesigner"]
        PdfBuilder["PdfBuilder"]
    end
    
    subgraph "Template Processing"
        TemplateService["TemplateService"]
        DesignTemplates["Design Templates"]
        HtmlEngine["HtmlEngine"]
    end
    
    subgraph "PDF Rendering"
        PdfMaker["PdfMaker Trait"]
        Snappdf["Snappdf"]
        NumberingService["Page Numbering"]
    end
    
    ClientRequest --> PreviewController
    PreviewController --> PdfService
    
    PdfService --> PdfConfig
    PdfService --> PdfDesigner
    PdfService --> PdfBuilder
    PdfService --> PdfMaker
    
    PdfDesigner --> DesignTemplates
    PdfDesigner --> TemplateService
    PdfConfig --> HtmlEngine
    
    PdfBuilder --> TemplateService
    
    PdfMaker --> Snappdf
    PdfMaker --> NumberingService
```

Sources:
- [app/Services/Pdf/PdfService.php](app/Services/Pdf/PdfService.php)
- [app/Http/Controllers/PreviewController.php](app/Http/Controllers/PreviewController.php)
- [app/Services/Pdf/PdfBuilder.php](app/Services/Pdf/PdfBuilder.php)
- [app/Utils/Traits/Pdf/PdfMaker.php](app/Utils/Traits/Pdf/PdfMaker.php)

## Core Components

### PdfService

The `PdfService` class is the main entry point for PDF generation, coordinating all the components involved in the process. It initializes the necessary components, applies configuration, processes templates, and renders the final PDF document.

```mermaid
classDiagram
    class PdfService {
        +invitation
        +company
        +config: PdfConfiguration
        +builder: PdfBuilder
        +designer: PdfDesigner
        +html_variables
        +document_type
        +options
        +boot()
        +getPdf()
        +getHtml()
    }
    
    PdfService --> PdfConfiguration
    PdfService --> PdfBuilder
    PdfService --> PdfDesigner
    PdfService --> "PdfMaker (trait)"
```

Sources:
- [app/Services/Pdf/PdfService.php:61-116](app/Services/Pdf/PdfService.php)

### PdfConfiguration

The `PdfConfiguration` class sets up the configuration for the PDF generation process, including entity-specific settings, design settings, and variables.

Sources:
- [app/Services/Pdf/PdfConfiguration.php](app/Services/Pdf/PdfConfiguration.php)

### PdfDesigner

The `PdfDesigner` class handles the design aspects of the PDF, including layouts, styling, and template composition. It supports both predefined designs and custom designs.

Sources:
- [app/Services/PdfMaker/Design.php](app/Services/PdfMaker/Design.php)

### PdfBuilder

The `PdfBuilder` class is responsible for constructing the PDF document structure. It processes the template, parses special elements (like Ninja blocks), replaces variables, and builds the final HTML document that will be converted to PDF.

```mermaid
flowchart TD
    subgraph "PdfBuilder Process"
        getTemplate["getTemplate()"]
        buildSections["buildSections()"]
        getEmptyElements["getEmptyElements()"]
        updateElementProps["updateElementProperties()"]
        parseTwigElements["parseTwigElements()"]
        updateVariables["updateVariables()"]
        removeEmptyElements["removeEmptyElements()"]
    end
    
    getTemplate --> buildSections
    buildSections --> getEmptyElements
    getEmptyElements --> updateElementProps
    updateElementProps --> parseTwigElements
    parseTwigElements --> updateVariables
    updateVariables --> removeEmptyElements
```

Sources:
- [app/Services/Pdf/PdfBuilder.php:63-82](app/Services/Pdf/PdfBuilder.php)

## Template System

The template system provides the foundation for generating PDF documents. It uses HTML templates with placeholders for dynamic content and special syntax for conditional elements and formatting.

### TemplateService

The `TemplateService` class is the core of the template processing system. It loads template designs, processes template variables, and handles the rendering of dynamic content through Twig templates.

Sources:
- [app/Services/Template/TemplateService.php](app/Services/Template/TemplateService.php)

### Design Templates

The system comes with several predefined design templates:

- BOLD
- BUSINESS
- CLEAN
- CREATIVE
- ELEGANT
- HIPSTER
- MODERN
- PLAIN
- PLAYFUL
- CUSTOM
- CALM

Additionally, there are specialized templates for specific document types:
- DELIVERY_NOTE
- STATEMENT
- PURCHASE_ORDER

Sources:
- [app/Services/PdfMaker/Design.php:76-90](app/Services/PdfMaker/Design.php)

### Template Variables

Templates use variables to inject dynamic content from the entity (invoice, quote, etc.) being converted to PDF. Variables follow a specific syntax with dollar signs (e.g., `$invoice.number`, `$client.name`).

## PDF Generation Process

The PDF generation process follows these steps:

1. Initialize a `PdfService` instance with an entity invitation and document type
2. Boot up the service, which initializes all components
3. Build the PDF document structure using `PdfBuilder`
4. Render the PDF using the `PdfMaker` trait and Snappdf
5. Apply additional processing like page numbering
6. Return the generated PDF

```mermaid
sequenceDiagram
    participant Controller as PreviewController
    participant Service as PdfService
    participant Config as PdfConfiguration
    participant Designer as PdfDesigner
    participant Builder as PdfBuilder
    participant Renderer as PdfMaker/Snappdf
    
    Controller->>Service: new PdfService(invitation, type)
    Controller->>Service: boot()
    Service->>Config: init()
    Service->>Designer: build()
    Service->>Builder: build()
    Controller->>Service: getPdf()
    Service->>Builder: getCompiledHTML()
    Service->>Renderer: makePdf(html)
    Renderer-->>Service: return PDF
    Service-->>Controller: return PDF
```

Sources:
- [app/Http/Controllers/PreviewController.php:84-95](app/Http/Controllers/PreviewController.php)
- [app/Services/Pdf/PdfService.php:74-82](app/Services/Pdf/PdfService.php)
- [app/Services/Pdf/PdfService.php:90-116](app/Services/Pdf/PdfService.php)

## Document Structure

The PDF documents are built using a structured approach where different sections are defined and populated:

### Entity Details Section

Contains details about the specific entity (invoice number, date, due date, etc.)

```
entity-details
├── invoice number
├── date
├── due date
├── balance due
└── ...
```

### Client/Vendor Details Section

Contains information about the client or vendor:

```
client-details / vendor-details
├── name
├── address
├── contact information
└── ...
```

### Product/Task Tables

Tables displaying line items:

```
product-table / task-table
├── header (columns)
│   ├── item
│   ├── description
│   ├── quantity
│   ├── price
│   └── amount
└── body (rows of items)
```

### Totals Section

Displays invoice totals, taxes, and other financial summaries:

```
table-totals
├── subtotal
├── taxes
├── discounts
└── total
```

Sources:
- [app/Services/PdfMaker/Design.php:140-222](app/Services/PdfMaker/Design.php)
- [app/Services/Pdf/PdfBuilder.php:244-393](app/Services/Pdf/PdfBuilder.php)

## Special Document Types

The system handles several specialized document types beyond standard invoices:

### Delivery Note

A simplified document that lists items to be delivered without prices or payment information.

Sources:
- [app/Services/PdfMaker/Design.php:432-466](app/Services/PdfMaker/Design.php)
- [app/Services/Pdf/PdfBuilder.php:298-319](app/Services/Pdf/PdfBuilder.php)

### Statement

A summary of a client's account activity over a period, including invoices, payments, and balance.

Sources:
- [app/Services/Client/Statement.php](app/Services/Client/Statement.php)
- [app/Services/Pdf/PdfBuilder.php:328-392](app/Services/Pdf/PdfBuilder.php)

### Purchase Order

A document sent to vendors to order products or services.

## PDF Rendering

The actual PDF rendering is handled by the `PdfMaker` trait, which uses Snappdf (a wrapper around Chromium's PDF capabilities) to convert HTML to PDF.

```mermaid
flowchart LR
    HTML["HTML Document"] --> Snappdf["Snappdf"]
    Snappdf --> Chrome["Chromium"]
    Chrome --> PDF["PDF Document"]
```

Key settings for PDF rendering include:
- Headless Chrome configuration
- Security settings
- Performance optimizations
- Font rendering settings

Sources:
- [app/Utils/Traits/Pdf/PdfMaker.php:29-105](app/Utils/Traits/Pdf/PdfMaker.php)

## Preview System

The `PreviewController` provides several methods for previewing PDFs before they are finalized:

- `live()`: Generates a live preview of an invoice
- `design()`: Previews a specific design
- `show()`: Shows a preview with custom settings

Sources:
- [app/Http/Controllers/PreviewController.php:57-107](app/Http/Controllers/PreviewController.php)
- [app/Http/Controllers/PreviewController.php:117-138](app/Http/Controllers/PreviewController.php)
- [app/Http/Controllers/PreviewController.php:146-221](app/Http/Controllers/PreviewController.php)

## Mock System for Testing

For testing and development, the system includes a `PdfMock` class that generates sample PDFs without requiring actual entity data.

Sources:
- [app/Services/Pdf/PdfMock.php](app/Services/Pdf/PdfMock.php)

## Example Usage

Here's how the PDF service is typically used in the application:

```php
// Initialize the service with an invitation and document type
$ps = new PdfService($invitation, 'product', [
    'client' => $client,
    'entity' => $entity,
]);

// Boot up the service
$ps->boot();

// Get the PDF
$pdf = $ps->getPdf();

// Return the PDF as a response
return response()->streamDownload(function () use ($pdf) {
    echo $pdf;
}, 'document.pdf', [
    'Content-Type' => 'application/pdf',
]);
```

## Integration with Entity Models

The PDF generation system integrates with various entity models (Invoice, Quote, Credit, etc.) to generate appropriate PDFs for each type.

```mermaid
flowchart TD
    subgraph "Entity Models"
        Invoice["Invoice"]
        Quote["Quote"]
        Credit["Credit"]
        RecurringInvoice["RecurringInvoice"]
        PurchaseOrder["PurchaseOrder"]
    end
    
    subgraph "Invitation Models"
        InvoiceInvitation["InvoiceInvitation"]
        QuoteInvitation["QuoteInvitation"]
        CreditInvitation["CreditInvitation"]
        PurchaseOrderInvitation["PurchaseOrderInvitation"]
    end
    
    subgraph "PDF System"
        PdfService["PdfService"]
    end
    
    Invoice --> InvoiceInvitation
    Quote --> QuoteInvitation
    Credit --> CreditInvitation
    PurchaseOrder --> PurchaseOrderInvitation
    
    InvoiceInvitation --> PdfService
    QuoteInvitation --> PdfService
    CreditInvitation --> PdfService
    PurchaseOrderInvitation --> PdfService
```

Sources:
- [app/Models/Invoice.php](app/Models/Invoice.php)
- [app/Models/Quote.php](app/Models/Quote.php)
- [app/Models/Credit.php](app/Models/Credit.php)
- [app/Models/RecurringInvoice.php](app/Models/RecurringInvoice.php)
- [app/Models/PurchaseOrder.php](app/Models/PurchaseOrder.php)

## Performance Considerations

The PDF generation process can be resource-intensive, especially for large documents. The system includes several optimizations:

1. Document fragment caching
2. Efficient handling of empty elements
3. Optimized HTML-to-PDF conversion with Chrome flags

```
Chrome Flags Used:
- --headless
- --no-sandbox
- --disable-gpu
- --no-margins
- --print-to-pdf-no-header
- --no-pdf-header-footer
```

Sources:
- [app/Utils/Traits/Pdf/PdfMaker.php:33-81](app/Utils/Traits/Pdf/PdfMaker.php)
- [app/Services/Pdf/PdfBuilder.php:92-152](app/Services/Pdf/PdfBuilder.php)

## Custom Designs

The system supports custom PDF designs through the Design entity. Custom designs can be created through the UI and applied to different document types.

Sources:
- [app/Http/Controllers/PreviewController.php:223-292](app/Http/Controllers/PreviewController.php)

## Markdown Support

The system includes support for Markdown in text fields, allowing for rich text formatting in descriptions, notes, and other content areas.

Sources:
- [app/Services/PdfMaker/Designs/Utilities/DesignHelpers.php:94-116](app/Services/PdfMaker/Designs/Utilities/DesignHelpers.php)
- [app/Services/Template/TemplateService.php:107-118](app/Services/Template/TemplateService.php)

## Counter Generation

The system includes functionality for generating sequential document numbers based on configurable patterns and counters.

Sources:
- [app/Utils/Traits/GeneratesCounter.php](app/Utils/Traits/GeneratesCounter.php)

---

# Page: Document Templates

# Document Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Commands/DesignUpdate.php](app/Console/Commands/DesignUpdate.php)
- [app/Http/Controllers/PreviewController.php](app/Http/Controllers/PreviewController.php)
- [app/Jobs/Util/ProcessBulk.php](app/Jobs/Util/ProcessBulk.php)
- [app/Mail/Engine/BaseEmailEngine.php](app/Mail/Engine/BaseEmailEngine.php)
- [app/Mail/Engine/CreditEmailEngine.php](app/Mail/Engine/CreditEmailEngine.php)
- [app/Mail/Engine/EngineInterface.php](app/Mail/Engine/EngineInterface.php)
- [app/Mail/Engine/InvoiceEmailEngine.php](app/Mail/Engine/InvoiceEmailEngine.php)
- [app/Mail/Engine/PaymentEmailEngine.php](app/Mail/Engine/PaymentEmailEngine.php)
- [app/Mail/Engine/PurchaseOrderEmailEngine.php](app/Mail/Engine/PurchaseOrderEmailEngine.php)
- [app/Mail/Engine/QuoteEmailEngine.php](app/Mail/Engine/QuoteEmailEngine.php)
- [app/Mail/TemplateEmail.php](app/Mail/TemplateEmail.php)
- [app/Mail/VendorTemplateEmail.php](app/Mail/VendorTemplateEmail.php)
- [app/Services/Client/Statement.php](app/Services/Client/Statement.php)
- [app/Services/Pdf/DesignExtractor.php](app/Services/Pdf/DesignExtractor.php)
- [app/Services/Pdf/Markdown.php](app/Services/Pdf/Markdown.php)
- [app/Services/Pdf/PdfBuilder.php](app/Services/Pdf/PdfBuilder.php)
- [app/Services/Pdf/PdfConfiguration.php](app/Services/Pdf/PdfConfiguration.php)
- [app/Services/Pdf/PdfMock.php](app/Services/Pdf/PdfMock.php)
- [app/Services/Pdf/PdfService.php](app/Services/Pdf/PdfService.php)
- [app/Services/Pdf/Purify.php](app/Services/Pdf/Purify.php)
- [app/Services/PdfMaker/Design.php](app/Services/PdfMaker/Design.php)
- [app/Services/PdfMaker/Designs/Utilities/BaseDesign.php](app/Services/PdfMaker/Designs/Utilities/BaseDesign.php)
- [app/Services/PdfMaker/Designs/Utilities/DesignHelpers.php](app/Services/PdfMaker/Designs/Utilities/DesignHelpers.php)
- [app/Services/PdfMaker/PdfMaker.php](app/Services/PdfMaker/PdfMaker.php)
- [app/Services/PdfMaker/PdfMakerUtilities.php](app/Services/PdfMaker/PdfMakerUtilities.php)
- [app/Services/Template/TemplateMock.php](app/Services/Template/TemplateMock.php)
- [app/Services/Template/TemplateService.php](app/Services/Template/TemplateService.php)
- [app/Utils/HtmlEngine.php](app/Utils/HtmlEngine.php)
- [app/Utils/Traits/BulkOptions.php](app/Utils/Traits/BulkOptions.php)
- [app/Utils/Traits/GeneratesConvertedQuoteCounter.php](app/Utils/Traits/GeneratesConvertedQuoteCounter.php)
- [app/Utils/Traits/GeneratesCounter.php](app/Utils/Traits/GeneratesCounter.php)
- [app/Utils/Traits/MakesInvoiceHtml.php](app/Utils/Traits/MakesInvoiceHtml.php)
- [app/Utils/Traits/MakesInvoiceValues.php](app/Utils/Traits/MakesInvoiceValues.php)
- [app/Utils/Traits/Pdf/PdfMaker.php](app/Utils/Traits/Pdf/PdfMaker.php)
- [app/Utils/VendorHtmlEngine.php](app/Utils/VendorHtmlEngine.php)
- [database/seeders/DesignSeeder.php](database/seeders/DesignSeeder.php)
- [resources/views/email/template/admin.blade.php](resources/views/email/template/admin.blade.php)
- [resources/views/email/template/client.blade.php](resources/views/email/template/client.blade.php)
- [resources/views/email/template/text.blade.php](resources/views/email/template/text.blade.php)
- [tests/Feature/Template/TemplateTest.php](tests/Feature/Template/TemplateTest.php)
- [tests/Pdf/PdfServiceTest.php](tests/Pdf/PdfServiceTest.php)
- [tests/Pdf/PdfmockTest.php](tests/Pdf/PdfmockTest.php)
- [tests/Unit/GeneratesCounterTest.php](tests/Unit/GeneratesCounterTest.php)

</details>



This document provides a comprehensive overview of the document template system in Invoice Ninja. The template system is responsible for transforming business data into formatted documents such as invoices, quotes, credits, purchase orders, and statements. For information about PDF generation specifically, see [PDF Generation System](#6.1).

## Template System Overview

The document template system in Invoice Ninja allows for highly customizable business documents through a combination of HTML templates, variable substitution, and rendering engines. Templates support various output formats including HTML and PDF, and can be delivered via web view, download, or email.

```mermaid
flowchart TD
    subgraph "Template System"
        TemplateService["TemplateService"]
        Variables["Template Variables"]
        Design["Design Templates"]
        PdfBuilder["PDF Builder"]
        HtmlEngine["HTML Engine"]
    end
    
    subgraph "Source Data"
        Invoice["Invoice"]
        Quote["Quote"]
        Credit["Credit"]
        PurchaseOrder["Purchase Order"]
        Client["Client"]
        Vendor["Vendor"]
    end
    
    subgraph "Output"
        PDFDocument["PDF Document"]
        HTMLView["HTML View"]
        Email["Email with Attachments"]
    end
    
    Source["Source Data"] --> HtmlEngine
    HtmlEngine --> Variables
    TemplateService --> Design
    Variables --> TemplateService
    TemplateService --> PdfBuilder
    PdfBuilder --> PDFDocument
    TemplateService --> HTMLView
    PDFDocument --> Email
    TemplateService --> Email
```

Sources: [app/Services/Template/TemplateService.php:1-477](app/Services/Template/TemplateService.php:1-477), [app/Services/Pdf/PdfBuilder.php:1-152](app/Services/Pdf/PdfBuilder.php:1-152), [app/Utils/HtmlEngine.php:1-80](app/Utils/HtmlEngine.php:1-80)

## Template Architecture

The template system is built around a service-oriented architecture that separates concerns between data processing, template management, and document rendering. The core of this system is the `TemplateService` class, which coordinates the entire template processing workflow.

```mermaid
classDiagram
    class TemplateService {
        +Company company
        +Design template
        +DOMDocument document
        +Environment twig
        +compile_html
        +build()
        +compose()
        +parseNinjaBlocks()
        +parseVariables()
        +getHtml()
        +getPdf()
    }
    
    class HtmlEngine {
        +entity
        +invitation
        +client
        +contact
        +company
        +settings
        +buildEntityDataArray()
        +generateLabelsAndValues()
    }
    
    class PdfBuilder {
        +PdfService service
        +DOMDocument document
        +build()
        +getCompiledHTML()
        +removeEmptyElements()
        +parseTwigElements()
    }
    
    class Design {
        +entity
        +client
        +vendor
        +company
        +design
        +elements()
        +html()
    }
    
    TemplateService --> HtmlEngine: uses
    TemplateService --> PdfBuilder: uses
    TemplateService --> Design: uses
```

Sources: [app/Services/Template/TemplateService.php:48-164](app/Services/Template/TemplateService.php:48-164), [app/Services/Pdf/PdfBuilder.php:25-73](app/Services/Pdf/PdfBuilder.php:25-73), [app/Services/PdfMaker/Design.php:30-93](app/Services/PdfMaker/Design.php:30-93), [app/Utils/HtmlEngine.php:32-91](app/Utils/HtmlEngine.php:32-91)

## Template Variables

Templates use a rich set of variables that get substituted with actual data when a document is generated. The `HtmlEngine` class processes entity data and builds arrays of variables that can be used in templates.

### Variable Categories

1. **Entity Variables** - Document-specific details (invoice number, date, etc.)
2. **Client Variables** - Client contact and billing information
3. **Company Variables** - Company information and branding
4. **Line Item Variables** - Product/service details, quantities, prices
5. **Total Variables** - Subtotals, taxes, discounts, and final amounts

### Variable Processing

The variable processing flow extracts data from the database, formats it according to locale and currency settings, and prepares it for template insertion:

```mermaid
flowchart LR
    Database[(Database)] --> Entity["Entity\n(Invoice/Quote/etc)"]
    Entity --> HtmlEngine["HtmlEngine"]
    HtmlEngine --> EntityDataArray["EntityDataArray"]
    EntityDataArray --> TemplateService["TemplateService"]
    TemplateService --> Template["Template with\nProcessed Variables"]
```

Sources: [app/Utils/HtmlEngine.php:119-531](app/Utils/HtmlEngine.php:119-531), [app/Utils/Traits/MakesInvoiceValues.php:25-86](app/Utils/Traits/MakesInvoiceValues.php:25-86)

### Example Variables

The following table shows some of the most commonly used variables in templates:

| Variable Category | Example Variables |
|-------------------|------------------|
| Entity | `$invoice.number`, `$quote.number`, `$credit.number`, `$due_date`, `$date` |
| Client | `$client.name`, `$client.address1`, `$client.address2`, `$client.postal_code` |
| Company | `$company.name`, `$company.address1`, `$company.website`, `$company.email` |
| Line Items | `$product.quantity`, `$product.cost`, `$product.description`, `$product.line_total` |
| Totals | `$subtotal`, `$total`, `$balance_due`, `$taxes`, `$discount` |

Sources: [app/Utils/HtmlEngine.php:133-527](app/Utils/HtmlEngine.php:133-527)

## Template Designs

Invoice Ninja provides a range of pre-built designs and supports custom-designed templates. Designs control the visual appearance and layout of documents.

### Built-in Designs

The system includes several built-in designs:

```mermaid
graph TD
    DesignSystem["Design System"] --> Bold["Bold Design"]
    DesignSystem --> Business["Business Design"]
    DesignSystem --> Clean["Clean Design"]
    DesignSystem --> Creative["Creative Design"]
    DesignSystem --> Elegant["Elegant Design"]
    DesignSystem --> Hipster["Hipster Design"]
    DesignSystem --> Modern["Modern Design"]
    DesignSystem --> Plain["Plain Design"]
    DesignSystem --> Playful["Playful Design"]
    DesignSystem --> Custom["Custom Design"]
```

Sources: [app/Services/PdfMaker/Design.php:76-86](app/Services/PdfMaker/Design.php:76-86)

### Design Structure

Each design consists of several key sections:

```mermaid
graph TD
    Design["Design"] --> Includes["Includes\n(CSS, Fonts, JavaScript)"]
    Design --> Header["Header\n(Logo, Company Info)"]
    Design --> Body["Body\n(Client Info, Line Items, Totals)"]
    Design --> Footer["Footer\n(Terms, Notes, Page Numbers)"]
    
    Body --> CompanyDetails["Company Details Section"]
    Body --> ClientDetails["Client Details Section"]
    Body --> EntityDetails["Entity Details Section"]
    Body --> ProductTable["Product Table Section"]
    Body --> TaskTable["Task Table Section"]
    Body --> TableTotals["Table Totals Section"]
```

Sources: [app/Services/Template/TemplateService.php:432-448](app/Services/Template/TemplateService.php:432-448), [app/Services/PdfMaker/Design.php:140-223](app/Services/PdfMaker/Design.php:140-223)

## Document Generation Process

The document generation process involves several steps, from data preparation to final output. This process is orchestrated by various services and controllers.

```mermaid
sequenceDiagram
    participant Controller as Controller
    participant HtmlEngine as HtmlEngine
    participant TemplateService as TemplateService
    participant PdfBuilder as PdfBuilder
    participant PdfEngine as PdfEngine
    
    Controller->>HtmlEngine: Initialize with invitation data
    HtmlEngine->>HtmlEngine: Process entity data
    HtmlEngine->>Controller: Return variable arrays
    Controller->>TemplateService: Initialize with template & data
    TemplateService->>TemplateService: compose()
    TemplateService->>TemplateService: processData()
    TemplateService->>TemplateService: parseNinjaBlocks()
    TemplateService->>TemplateService: parseVariables()
    TemplateService->>PdfBuilder: Build PDF structure
    PdfBuilder->>PdfBuilder: buildSections()
    PdfBuilder->>PdfBuilder: parseTwigElements()
    PdfBuilder->>PdfBuilder: removeEmptyElements()
    PdfBuilder->>TemplateService: Return compiled HTML
    TemplateService->>PdfEngine: Generate PDF
    PdfEngine->>Controller: Return final PDF document
```

Sources: [app/Services/Template/TemplateService.php:173-184](app/Services/Template/TemplateService.php:173-184), [app/Services/Pdf/PdfService.php:74-116](app/Services/Pdf/PdfService.php:74-116), [app/Services/Pdf/PdfBuilder.php:71-81](app/Services/Pdf/PdfBuilder.php:71-81), [app/Http/Controllers/PreviewController.php:57-106](app/Http/Controllers/PreviewController.php:57-106)

## Twig Template Engine Integration

Invoice Ninja uses the Twig template engine to process dynamic content within templates. Twig allows for powerful templating features including conditional logic, loops, and filters.

### Twig Features Used in Templates

1. **Conditional Logic** - Showing or hiding elements based on conditions
2. **Loops** - Iterating through line items, invoices, payments, etc.
3. **Filters** - Formatting text, numbers, dates, and currencies
4. **Custom Functions** - Special functions for formatting and calculations

### Security and Sandboxing

The Twig environment is configured with a security sandbox to prevent potentially harmful template code:

```php
$allowedTags = ['if', 'for', 'set', 'filter'];
$allowedFilters = ['capitalize', 'abs', 'date_modify', ...];
$allowedFunctions = ['range', 'cycle', 'constant', 'date', 'img', 't'];
$policy = new \Twig\Sandbox\SecurityPolicy($allowedTags, $allowedFilters, $allowedMethods, $allowedProperties, $allowedFunctions);
$this->twig->addExtension(new \Twig\Extension\SandboxExtension($policy, true));
```

Sources: [app/Services/Template/TemplateService.php:100-161](app/Services/Template/TemplateService.php:100-161)

## Template Variables Processing

The template system uses a comprehensive set of variables that get processed and replaced in the document template. The `HtmlEngine` class handles the creation of these variables.

### Variable Creation Flow

```mermaid
flowchart TD
    Entity["Entity\n(Invoice/Quote/Credit)"] --> Invitation["Entity Invitation"]
    Invitation --> HtmlEngine["HtmlEngine"]
    HtmlEngine --> buildEntityDataArray["buildEntityDataArray()"]
    buildEntityDataArray --> Variables["Processed Variables"]
    Variables --> TemplateService["TemplateService"]
    TemplateService --> ParseVariables["parseVariables()"]
    ParseVariables --> FinalDocument["Final Document"]
```

Sources: [app/Utils/HtmlEngine.php:119-531](app/Utils/HtmlEngine.php:119-531), [app/Services/Template/TemplateService.php:390-412](app/Services/Template/TemplateService.php:390-412)

### Line Item Processing

Line items (products or services) undergo special processing to prepare them for display in document tables:

```mermaid
flowchart LR
    LineItems["Entity Line Items"] --> TransformLineItems["transformLineItems()"]
    TransformLineItems --> ProcessTaxes["Process Taxes"]
    TransformLineItems --> FormatCurrency["Format Currency Values"]
    TransformLineItems --> ProcessCustomFields["Process Custom Fields"]
    TransformLineItems --> ProcessedItems["Processed Line Items for Template"]
```

Sources: [app/Utils/Traits/MakesInvoiceValues.php:263-371](app/Utils/Traits/MakesInvoiceValues.php:263-371)

## Email Integration

Documents can be sent via email, with attachments, custom styling, and branding. The `TemplateEmail` class handles the creation and sending of these emails.

### Email Template Structure

Emails are built using blade templates such as `client.blade.php` and `admin.blade.php`. These templates provide consistent styling and branding for all emails sent from the system.

```mermaid
flowchart TD
    TemplateEmail["TemplateEmail"] --> TemplateName["Template Name\n(light, dark, custom)"]
    TemplateEmail --> Body["Email Body Content"]
    TemplateEmail --> Footer["Email Footer"]
    TemplateEmail --> ViewLink["View Document Link"]
    TemplateEmail --> Signature["Email Signature"]
    TemplateEmail --> Attachments["Document Attachments"]
    
    TemplateName --> EmailTemplate["Final Email Template"]
    Body --> EmailTemplate
    Footer --> EmailTemplate
    ViewLink --> EmailTemplate
    Signature --> EmailTemplate
    Attachments --> EmailTemplate
```

Sources: [app/Mail/TemplateEmail.php:39-212](app/Mail/TemplateEmail.php:39-212), [resources/views/email/template/client.blade.php:1-142](resources/views/email/template/client.blade.php:1-142)

## Customizing Templates

The system supports extensive customization of templates, allowing users to create unique designs tailored to their brand and specific needs.

### Custom Design Components

1. **Custom HTML/CSS** - Full control over the document's appearance
2. **Custom Variables** - Support for custom fields that can be displayed in templates
3. **Custom Sections** - Ability to add, remove, or rearrange document sections
4. **Company Branding** - Logo, colors, fonts, and other visual elements

### Preview and Testing

The `PreviewController` provides functionality for previewing templates before they are used:

```mermaid
flowchart TD
    User["User"] --> DesignEditor["Template Design Editor"]
    DesignEditor --> PreviewController["PreviewController"]
    PreviewController --> MockData["Mock Data Generation"]
    PreviewController --> TemplateProcessing["Template Processing"]
    TemplateProcessing --> PDF["Preview PDF"]
    PDF --> User
```

Sources: [app/Http/Controllers/PreviewController.php:117-292](app/Http/Controllers/PreviewController.php:117-292), [app/Services/Pdf/PdfMock.php:47-97](app/Services/Pdf/PdfMock.php:47-97)

## Counter Generation for Documents

The system includes a sophisticated counter generation system that creates sequential, customizable numbers for various document types (invoices, quotes, credits, etc.).

### Counter Features

1. **Patterns** - Custom number patterns with variables
2. **Prefixes** - Optional prefixes for different document types
3. **Padding** - Zeros or spaces to maintain consistent widths
4. **Client/Group Specific** - Counters can be client or group-specific

```mermaid
flowchart TD
    Entity["Entity Creation"] --> CheckPattern["Check Number Pattern"]
    CheckPattern --> ClientCounter{"Is Client Counter?"}
    ClientCounter -->|Yes| GetClientCounter["Get Client Counter"]
    ClientCounter -->|No| GroupCounter{"Is Group Counter?"}
    GroupCounter -->|Yes| GetGroupCounter["Get Group Counter"]
    GroupCounter -->|No| GetCompanyCounter["Get Company Counter"]
    GetClientCounter --> ApplyPattern["Apply Number Pattern"]
    GetGroupCounter --> ApplyPattern
    GetCompanyCounter --> ApplyPattern
    ApplyPattern --> FormatNumber["Format Number with Padding"]
    FormatNumber --> FinalNumber["Final Document Number"]
    FinalNumber --> IncrementCounter["Increment Counter"]
```

Sources: [app/Utils/Traits/GeneratesCounter.php:42-92](app/Utils/Traits/GeneratesCounter.php:42-92), [app/Utils/Traits/GeneratesCounter.php:344-411](app/Utils/Traits/GeneratesCounter.php:344-411)

## Conclusion

The Document Templates system is a powerful and flexible component of Invoice Ninja that enables the creation of professional, customized business documents. By separating concerns between data processing, template management, and document rendering, the system provides a robust foundation for generating various types of business documents with consistent branding and formatting.

---

# Page: Custom Designs

# Custom Designs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Commands/DesignUpdate.php](app/Console/Commands/DesignUpdate.php)
- [app/Http/Controllers/PreviewController.php](app/Http/Controllers/PreviewController.php)
- [app/Jobs/Util/ProcessBulk.php](app/Jobs/Util/ProcessBulk.php)
- [app/Services/Client/Statement.php](app/Services/Client/Statement.php)
- [app/Services/Pdf/DesignExtractor.php](app/Services/Pdf/DesignExtractor.php)
- [app/Services/Pdf/PdfBuilder.php](app/Services/Pdf/PdfBuilder.php)
- [app/Services/Pdf/PdfConfiguration.php](app/Services/Pdf/PdfConfiguration.php)
- [app/Services/Pdf/PdfMock.php](app/Services/Pdf/PdfMock.php)
- [app/Services/Pdf/PdfService.php](app/Services/Pdf/PdfService.php)
- [app/Services/Pdf/Purify.php](app/Services/Pdf/Purify.php)
- [app/Services/PdfMaker/Design.php](app/Services/PdfMaker/Design.php)
- [app/Services/PdfMaker/Designs/Utilities/DesignHelpers.php](app/Services/PdfMaker/Designs/Utilities/DesignHelpers.php)
- [app/Services/PdfMaker/PdfMaker.php](app/Services/PdfMaker/PdfMaker.php)
- [app/Services/PdfMaker/PdfMakerUtilities.php](app/Services/PdfMaker/PdfMakerUtilities.php)
- [app/Services/Template/TemplateMock.php](app/Services/Template/TemplateMock.php)
- [app/Services/Template/TemplateService.php](app/Services/Template/TemplateService.php)
- [app/Utils/Traits/BulkOptions.php](app/Utils/Traits/BulkOptions.php)
- [app/Utils/Traits/GeneratesConvertedQuoteCounter.php](app/Utils/Traits/GeneratesConvertedQuoteCounter.php)
- [app/Utils/Traits/GeneratesCounter.php](app/Utils/Traits/GeneratesCounter.php)
- [app/Utils/Traits/Pdf/PdfMaker.php](app/Utils/Traits/Pdf/PdfMaker.php)
- [database/seeders/DesignSeeder.php](database/seeders/DesignSeeder.php)
- [lang/ar/texts.php](lang/ar/texts.php)
- [lang/ca/texts.php](lang/ca/texts.php)
- [lang/da/texts.php](lang/da/texts.php)
- [lang/de/texts.php](lang/de/texts.php)
- [lang/en/texts.php](lang/en/texts.php)
- [lang/es/texts.php](lang/es/texts.php)
- [lang/es_ES/texts.php](lang/es_ES/texts.php)
- [lang/fr/texts.php](lang/fr/texts.php)
- [lang/fr_CA/texts.php](lang/fr_CA/texts.php)
- [lang/fr_CH/texts.php](lang/fr_CH/texts.php)
- [lang/he/texts.php](lang/he/texts.php)
- [lang/hu/texts.php](lang/hu/texts.php)
- [lang/it/texts.php](lang/it/texts.php)
- [lang/nl/texts.php](lang/nl/texts.php)
- [lang/pt_BR/texts.php](lang/pt_BR/texts.php)
- [lang/pt_PT/texts.php](lang/pt_PT/texts.php)
- [lang/ro/texts.php](lang/ro/texts.php)
- [lang/sk/texts.php](lang/sk/texts.php)
- [lang/sv/texts.php](lang/sv/texts.php)
- [lang/vi/texts.php](lang/vi/texts.php)
- [lang/zh_TW/texts.php](lang/zh_TW/texts.php)
- [tests/Feature/Template/TemplateTest.php](tests/Feature/Template/TemplateTest.php)
- [tests/Pdf/PdfServiceTest.php](tests/Pdf/PdfServiceTest.php)
- [tests/Pdf/PdfmockTest.php](tests/Pdf/PdfmockTest.php)
- [tests/Unit/GeneratesCounterTest.php](tests/Unit/GeneratesCounterTest.php)

</details>



This page documents the custom design functionality in Invoice Ninja, which allows users to create and modify document templates for invoices, quotes, credits, purchase orders, and other business documents. This system enables complete visual customization of PDF documents that are sent to clients or vendors.

For information about standard PDF Generation, see [PDF Generation System](#6.1). For details about Document Templates, see [Document Templates](#6.2).

## System Overview

The Custom Designs system provides a flexible way to create and modify document templates in Invoice Ninja. It allows for both pre-defined designs and fully customizable templates with advanced formatting options.

```mermaid
flowchart TD
    A["User Interface"] --> B["Design Editor"]
    B --> C["Template Storage"]
    C --> D["Design Service"]
    
    E["Client Data"] --> F["Template Service"]
    G["Document Data"] --> F
    H["Company Settings"] --> F
    
    D --> F
    F --> I["PDF Builder"]
    I --> J["PDF Service"]
    J --> K["Final PDF Document"]
    
    subgraph "Design System"
        B
        C
        D
    end
    
    subgraph "Template Processing"
        F
        I
    end
    
    subgraph "PDF Generation"
        J
        K
    end
```

Sources:
- [app/Services/PdfMaker/Design.php:30-92]()
- [app/Services/Template/TemplateService.php:47-164]()
- [app/Services/Pdf/PdfService.php:31-73]()

## Design Architecture

The custom design system uses a template-based approach with several key components working together to transform design templates into final PDF documents.

```mermaid
classDiagram
    class DesignSystem {
        +Design design
        +PdfService service
        +TemplateService templateService
        +PdfBuilder builder
    }
    
    class Design {
        +String html()
        +Array elements()
        +companyDetails()
        +entityDetails()
        +productTable()
        +taskTable()
    }
    
    class TemplateService {
        +Twig twig
        +Company company
        +build()
        +compose()
        +parseVariables()
        +getHtml()
        +getPdf()
    }
    
    class PdfService {
        +PdfConfiguration config
        +PdfBuilder builder
        +PdfDesigner designer
        +boot()
        +getPdf()
    }
    
    class PdfBuilder {
        +build()
        +getCompiledHTML()
        +parseTwigElements()
    }
    
    DesignSystem --> Design
    DesignSystem --> TemplateService
    DesignSystem --> PdfService
    PdfService --> PdfBuilder
```

Sources:
- [app/Services/PdfMaker/Design.php:30-224]()
- [app/Services/Template/TemplateService.php:47-164]()
- [app/Services/Pdf/PdfService.php:31-73]()
- [app/Services/Pdf/PdfBuilder.php:25-152]()

## Available Design Types

Invoice Ninja provides several built-in design templates along with the ability to create fully custom designs.

| Design Type | Description |
|-------------|-------------|
| BOLD | Bold, modern design with strong typography |
| BUSINESS | Traditional business document layout |
| CLEAN | Minimalist design with clean layout |
| CREATIVE | Stylish design with creative elements |
| ELEGANT | Sophisticated design with refined typography |
| HIPSTER | Modern, trendy design |
| MODERN | Contemporary design with clean lines |
| PLAIN | Simple, straightforward design |
| PLAYFUL | Fun design with playful elements |
| CUSTOM | Fully customizable design |
| CALM | Understated, professional design |

The system also supports specialized document types:

| Document Type | Description |
|---------------|-------------|
| DELIVERY_NOTE | Template for delivery documentation |
| STATEMENT | Client account statement template |
| PURCHASE_ORDER | Template for purchase orders |

Sources:
- [app/Services/PdfMaker/Design.php:76-90]()

## Custom Design Components

Custom designs in Invoice Ninja are broken down into several key components that can each be customized independently.

```mermaid
flowchart TD
    A["Custom Design"] --> B["Header"]
    A --> C["Body"]
    A --> D["Footer"]
    A --> E["Includes"]
    
    B --> F["Company Information"]
    B --> G["Logo"]
    B --> H["Document Title"]
    
    C --> I["Client Details"]
    C --> J["Document Details"]
    C --> K["Product/Task Tables"]
    C --> L["Dynamic Sections"]
    
    D --> M["Terms & Conditions"]
    D --> N["Payment Information"]
    D --> O["Company Footer"]
    
    E --> P["CSS Styles"]
    E --> Q["Custom JavaScript"]
    E --> R["Custom Fonts"]
```

Sources:
- [app/Services/Template/TemplateService.php:432-475]()
- [app/Services/PdfMaker/Design.php:140-223]()

## Template Variables and Replacement

The system uses a dynamic variable replacement system to populate templates with actual data. Variables are enclosed in dollar signs (e.g., `$client.name`).

### Available Variables

The system provides numerous variables grouped into different categories:

1. **Company Details**:
   - `$company.name`, `$company.address1`, `$company.website`, etc.

2. **Client Details**:
   - `$client.name`, `$client.address1`, `$client.email`, etc.

3. **Invoice Details**:
   - `$invoice.number`, `$invoice.po_number`, `$invoice.date`, `$invoice.due_date`, etc.

4. **Product/Task Lines**:
   - `$product.item`, `$product.description`, `$product.unit_cost`, `$product.quantity`, etc.
   - `$task.service`, `$task.description`, `$task.rate`, `$task.hours`, etc.

5. **Totals and Calculations**:
   - `$subtotal`, `$tax`, `$total`, etc.

### Variable Processing Flow

```mermaid
sequenceDiagram
    participant User as "Template"
    participant TS as "TemplateService"
    participant HTML as "HTML Engine"
    participant PDF as "PDF Builder"
    
    User->>TS: Template with variables
    TS->>HTML: Process variables
    HTML->>TS: Return variable values
    TS->>TS: Replace variables in template
    TS->>TS: Parse Twig elements
    TS->>PDF: Process completed HTML
    PDF->>User: Return final PDF
```

Sources:
- [app/Services/Template/TemplateService.php:390-410]()
- [app/Services/PdfMaker/Design.php:242-266]()
- [app/Services/Pdf/PdfBuilder.php:194-211]()

## Creating Custom Designs

Creating a custom design involves defining the HTML structure along with placeholders for dynamic content.

### Custom Design Structure

A custom design consists of four main sections:

```
1. Includes (CSS, JS, etc.)
2. Header (Company info, logo, etc.)
3. Body (Client details, product tables, etc.)
4. Footer (Terms, payment info, etc.)
```

When creating a custom design, these sections are combined to form the complete template.

### Design Preview System

The system provides a live preview feature that allows users to see their design changes immediately applied to sample data.

```mermaid
flowchart TD
    A["Design Editor"] --> B["Preview Request"]
    B --> C["PreviewController"]
    C --> D["Template Data"]
    D --> E["PdfMock/Template Service"]
    E --> F["PDF/HTML Preview"]
    F --> G["Preview Display"]
    G --> A
```

Sources:
- [app/Http/Controllers/PreviewController.php:57-106]()
- [app/Http/Controllers/PreviewController.php:146-216]()
- [app/Services/Pdf/PdfMock.php:47-121]()

## Customizing Tables and Dynamic Content

The system allows for extensive customization of product and service tables, as well as other dynamic content like payment histories or client information.

### Table Structure Elements

Tables are constructed dynamically based on the available data and settings. Key elements include:

| Element | Description |
|---------|-------------|
| product-table | Table for product line items |
| task-table | Table for task line items |
| delivery-note-table | Table for delivery note items |
| statement-invoice-table | Table for statement invoices |
| statement-payment-table | Table for statement payments |
| statement-aging-table | Table for aging analysis |

### Dynamic Element Sections

```mermaid
flowchart TD
    A["Design Template"] --> B["company-details"]
    A --> C["client-details"]
    A --> D["entity-details"]
    A --> E["product-table"]
    A --> F["task-table"]
    A --> G["table-totals"]
    
    B --> B1["Company Information Elements"]
    C --> C1["Client Information Elements"]
    D --> D1["Invoice/Quote Details"]
    E --> E1["Product Headers"]
    E --> E2["Product Line Items"]
    F --> F1["Task Headers"]
    F --> F2["Task Line Items"]
    G --> G1["Subtotals"]
    G --> G2["Taxes"]
    G --> G3["Grand Total"]
```

Sources:
- [app/Services/PdfMaker/Design.php:140-224]()
- [app/Services/Pdf/PdfBuilder.php:252-390]()

## Internationalization Support

The custom design system includes robust support for internationalization, allowing templates to adapt to different languages and formatting requirements.

### Language Variable System

The system automatically translates key terms using language files, making designs work across all supported languages.

```mermaid
flowchart TD
    A["Template with Translation Keys"] --> B["Template Service"]
    B --> C["Language Detection"]
    C --> D["Load Language File"]
    D --> E["Replace Translation Keys"]
    E --> F["Localized Document"]
    
    D --> Lang["Language Files"]
    Lang --> EN["English"]
    Lang --> FR["French"]
    Lang --> DE["German"]
    Lang --> ES["Spanish"]
    Lang --> Other["Other Languages"]
```

Sources:
- [lang/en/texts.php:1-400]()
- [lang/fr/texts.php:1-20]()
- [lang/de/texts.php:1-25]()
- [app/Services/Template/TemplateService.php:131-134]()

## Template Processing and Rendering

The template processing workflow involves several stages from loading the initial template to rendering the final PDF.

### Processing Flow

1. Load the template structure
2. Process data for variables
3. Replace variables with actual values
4. Parse Twig elements and evaluate expressions
5. Process dynamic sections
6. Compile HTML
7. Generate PDF

### HTML Processing Details

```mermaid
sequenceDiagram
    participant User as "User"
    participant Controller as "PreviewController"
    participant Service as "PdfService"
    participant Designer as "PdfDesigner"
    participant Builder as "PdfBuilder"
    participant Template as "TemplateService"
    
    User->>Controller: Request PDF preview
    Controller->>Service: Initialize service
    Service->>Service: Boot()
    Service->>Designer: Build()
    Designer->>Template: Process template
    Template->>Template: Parse variables
    Template->>Template: Process Twig blocks
    Template->>Builder: Provide HTML
    Builder->>Builder: Build elements
    Builder->>Builder: Parse Twig elements
    Builder->>Builder: Remove empty elements
    Builder->>Service: Return compiled HTML
    Service->>Controller: Return PDF
    Controller->>User: Return preview
```

Sources:
- [app/Services/Pdf/PdfService.php:74-116]()
- [app/Services/Pdf/PdfBuilder.php:71-151]()
- [app/Services/Template/TemplateService.php:172-230]()

## Security and Sanitization

The system includes robust security measures to prevent potential injection attacks and ensure safe rendering of templates.

### HTML Purification

All HTML content is purified before rendering to remove potentially dangerous elements and attributes. This is handled through the `Purify` class which maintains a whitelist of allowed elements.

### Twig Sandbox Mode

The Twig template engine runs in sandbox mode with restricted access to functions and methods, preventing execution of unsafe code.

Sources:
- [app/Services/Pdf/Purify.php:7-40]()
- [app/Services/Template/TemplateService.php:151-162]()

## Advanced Customization

Beyond the basic template customization, advanced users can implement more complex customizations through various techniques.

### Custom JavaScript and CSS

Templates can include custom JavaScript and CSS to enhance the appearance and behavior of the generated PDFs.

### Conditional Elements

Using Twig's conditional statements, elements can be shown or hidden based on document properties:

```
{% if invoice.balance > 0 %}
    <div class="balance-due">Balance due: {{ invoice.balance }}</div>
{% endif %}
```

### Custom Functions

The template system supports several custom functions to enhance documents:

- `img()` - For embedding images
- `t()` - For translations
- Date formatting functions
- Currency formatting functions

Sources:
- [app/Services/Template/TemplateService.php:120-130]()
- [app/Services/Template/TemplateService.php:135-143]()

## Integration with Other Systems

The custom design system integrates with various other components of Invoice Ninja.

```mermaid
flowchart TD
    A["Custom Designs"] --> B["PDF Generation System"]
    A --> C["Email System"]
    A --> D["Client Portal"]
    A --> E["Payment System"]
    
    B --> PDF["PDF Documents"]
    C --> Email["Email Templates"]
    D --> Portal["Client Facing Documents"]
    E --> Receipt["Payment Receipts"]
    
    subgraph "Entity Documents"
        Invoice["Invoices"]
        Quote["Quotes"]
        Credit["Credits"]
        PO["Purchase Orders"]
        Statement["Statements"]
    end
    
    A --> Invoice
    A --> Quote
    A --> Credit
    A --> PO
    A --> Statement
```

Sources:
- [app/Services/Pdf/PdfService.php:31-62]()
- [app/Services/Pdf/PdfBuilder.php:25-40]()

## Best Practices for Custom Designs

When creating custom designs, consider the following best practices:

1. **Test across devices**: Ensure your designs look good on various screen sizes and when printed
2. **Keep it simple**: Overly complex designs may cause rendering issues
3. **Use variables consistently**: Make sure all required variables are present in your template
4. **Consider localization**: Design with translation in mind for international clients
5. **Include all required information**: Make sure legal requirements for invoices are met
6. **Optimize for PDF**: Some web design techniques may not work well in PDFs

## Troubleshooting

Common issues with custom designs and their solutions:

| Issue | Potential Solution |
|-------|-------------------|
| Missing variables | Check that all variables are correctly formatted with `$` prefix |
| Rendering issues | Simplify complex HTML or CSS that might not render properly in PDF |
| Empty sections | Ensure content conditions are met for conditional sections |
| Formatting problems | Verify CSS is compatible with PDF rendering engine |
| Size issues | Check that image sizes are appropriate and tables aren't too wide |

Sources:
- [app/Services/PdfMaker/PdfMakerUtilities.php:23-168]()
- [app/Services/Pdf/PdfBuilder.php:92-151]()

## Conclusion

The Custom Designs system in Invoice Ninja provides a powerful and flexible way to create personalized document templates. By understanding the template structure, available variables, and rendering process, users can create professional-looking documents that match their brand identity while ensuring all necessary business information is included.

---

# Page: Communication System

# Communication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_ide_helper_custom.php](_ide_helper_custom.php)
- [app/DataMapper/Settings/SettingsData.php](app/DataMapper/Settings/SettingsData.php)
- [app/Http/Controllers/VendorPortal/DocumentController.php](app/Http/Controllers/VendorPortal/DocumentController.php)
- [app/Jobs/Mail/NinjaMailerJob.php](app/Jobs/Mail/NinjaMailerJob.php)
- [app/Jobs/Mail/NinjaMailerObject.php](app/Jobs/Mail/NinjaMailerObject.php)
- [app/Mail/Engine/BaseEmailEngine.php](app/Mail/Engine/BaseEmailEngine.php)
- [app/Mail/Engine/CreditEmailEngine.php](app/Mail/Engine/CreditEmailEngine.php)
- [app/Mail/Engine/EngineInterface.php](app/Mail/Engine/EngineInterface.php)
- [app/Mail/Engine/InvoiceEmailEngine.php](app/Mail/Engine/InvoiceEmailEngine.php)
- [app/Mail/Engine/PaymentEmailEngine.php](app/Mail/Engine/PaymentEmailEngine.php)
- [app/Mail/Engine/PurchaseOrderEmailEngine.php](app/Mail/Engine/PurchaseOrderEmailEngine.php)
- [app/Mail/Engine/QuoteEmailEngine.php](app/Mail/Engine/QuoteEmailEngine.php)
- [app/Mail/TemplateEmail.php](app/Mail/TemplateEmail.php)
- [app/Mail/VendorTemplateEmail.php](app/Mail/VendorTemplateEmail.php)
- [app/Models/Account.php](app/Models/Account.php)
- [app/Providers/AppServiceProvider.php](app/Providers/AppServiceProvider.php)
- [app/Services/Email/AdminEmail.php](app/Services/Email/AdminEmail.php)
- [app/Services/Email/Email.php](app/Services/Email/Email.php)
- [app/Services/Email/EmailDefaults.php](app/Services/Email/EmailDefaults.php)
- [app/Services/Email/EmailMailable.php](app/Services/Email/EmailMailable.php)
- [app/Services/Email/EmailObject.php](app/Services/Email/EmailObject.php)
- [app/Services/Pdf/Markdown.php](app/Services/Pdf/Markdown.php)
- [app/Services/PdfMaker/Designs/Utilities/BaseDesign.php](app/Services/PdfMaker/Designs/Utilities/BaseDesign.php)
- [app/Utils/HtmlEngine.php](app/Utils/HtmlEngine.php)
- [app/Utils/Traits/MakesInvoiceHtml.php](app/Utils/Traits/MakesInvoiceHtml.php)
- [app/Utils/Traits/MakesInvoiceValues.php](app/Utils/Traits/MakesInvoiceValues.php)
- [app/Utils/VendorHtmlEngine.php](app/Utils/VendorHtmlEngine.php)
- [config/services.php](config/services.php)
- [resources/views/email/template/admin.blade.php](resources/views/email/template/admin.blade.php)
- [resources/views/email/template/client.blade.php](resources/views/email/template/client.blade.php)
- [resources/views/email/template/text.blade.php](resources/views/email/template/text.blade.php)
- [resources/views/portal/ninja2020/components/entity-documents.blade.php](resources/views/portal/ninja2020/components/entity-documents.blade.php)
- [resources/views/portal/ninja2020/documents/vendor_show.blade.php](resources/views/portal/ninja2020/documents/vendor_show.blade.php)

</details>



The Communication System in Invoice Ninja enables automated message delivery to clients, vendors, and users. It primarily handles email notifications for invoices, quotes, payments, and other business documents. The system provides flexible templating, variable replacement, and integrates with multiple email delivery services.

For information about document generation, see [Document Generation](#6).

## System Overview

The Communication System has several key components that work together to create, format, and deliver emails:

```mermaid
flowchart TD
    subgraph "Communication System"
        HtmlEngine["HtmlEngine"]
        EmailDefaults["EmailDefaults"]
        TemplateEmail["TemplateEmail"]
        EmailMailable["EmailMailable"]
        NinjaMailerJob["NinjaMailerJob"]
        EmailEngine["Entity-specific Email Engines"]
    end

    subgraph "Triggering Events"
        InvoiceEvents["Invoice Events"]
        QuoteEvents["Quote Events"]
        PaymentEvents["Payment Events"]
        ManualNotification["Manual Notification"]
    end

    subgraph "Email Templates"
        ClientTemplate["Client Templates"]
        AdminTemplate["Admin Templates"]
        CustomTemplate["Custom Templates"]
    end

    subgraph "Mail Providers"
        DefaultMailer["Laravel Default"]
        SMTP["SMTP"]
        MailGun["Mailgun"]
        PostMark["Postmark"]
        Gmail["Gmail API"]
        Office365["Office365 API"]
        Brevo["Brevo"]
    end

    InvoiceEvents --> HtmlEngine
    QuoteEvents --> HtmlEngine
    PaymentEvents --> HtmlEngine
    ManualNotification --> HtmlEngine
    
    HtmlEngine --> EmailDefaults
    EmailDefaults --> TemplateEmail
    TemplateEmail --> EmailMailable
    EmailEngine --> EmailMailable
    EmailMailable --> NinjaMailerJob
    
    ClientTemplate --> TemplateEmail
    AdminTemplate --> TemplateEmail
    CustomTemplate --> TemplateEmail
    
    NinjaMailerJob --> DefaultMailer
    NinjaMailerJob --> SMTP
    NinjaMailerJob --> MailGun
    NinjaMailerJob --> PostMark
    NinjaMailerJob --> Gmail
    NinjaMailerJob --> Office365
    NinjaMailerJob --> Brevo
```

Sources:
- [app/Utils/HtmlEngine.php]()
- [app/Jobs/Mail/NinjaMailerJob.php]()
- [app/Mail/TemplateEmail.php]()
- [app/Services/Email/EmailDefaults.php]()
- [app/Services/Email/Email.php]()
- [app/Mail/Engine/BaseEmailEngine.php]()

## Email Component Architecture

The email system is organized around several key components that handle different aspects of the email generation and delivery process:

```mermaid
classDiagram
    class HtmlEngine {
        +buildEntityDataArray()
        +makeValues()
        +makeLabels()
    }
    
    class VendorHtmlEngine {
        +buildEntityDataArray()
        +makeValues()
        +makeLabels()
    }
    
    class BaseEmailEngine {
        +setTemplate()
        +setBody()
        +setSubject()
        +setFooter()
        +setAttachments()
    }
    
    class InvoiceEmailEngine {
        +build()
    }
    
    class QuoteEmailEngine {
        +build()
    }
    
    class PaymentEmailEngine {
        +build()
        +makePaymentVariables()
    }
    
    class NinjaMailerJob {
        +handle()
        +setMailDriver()
        +preFlightChecksFail()
        +entityEmailFailed()
    }
    
    class TemplateEmail {
        +build()
    }
    
    class EmailObject {
        +to
        +from
        +cc
        +bcc
        +subject
        +body
        +template
    }
    
    BaseEmailEngine <|-- InvoiceEmailEngine
    BaseEmailEngine <|-- QuoteEmailEngine
    BaseEmailEngine <|-- PaymentEmailEngine
    BaseEmailEngine <|-- CreditEmailEngine
    BaseEmailEngine <|-- PurchaseOrderEmailEngine
    
    NinjaMailerJob --> TemplateEmail : sends
    EmailObject --> NinjaMailerJob : configures
    HtmlEngine --> TemplateEmail : provides data for
    VendorHtmlEngine --> TemplateEmail : provides data for
```

Sources:
- [app/Utils/HtmlEngine.php]()
- [app/Utils/VendorHtmlEngine.php]()
- [app/Jobs/Mail/NinjaMailerJob.php]()
- [app/Mail/Engine/BaseEmailEngine.php]()
- [app/Mail/Engine/InvoiceEmailEngine.php]()
- [app/Mail/Engine/QuoteEmailEngine.php]()
- [app/Mail/Engine/PaymentEmailEngine.php]()
- [app/Mail/Engine/CreditEmailEngine.php]()
- [app/Services/Email/EmailObject.php]()

## Email Generation Process

The email generation process follows a consistent flow regardless of the entity type (invoice, quote, payment, etc.):

```mermaid
sequenceDiagram
    participant Event as Trigger Event
    participant Engine as Entity Email Engine
    participant HtmlEngine as HTML Engine
    participant Template as Email Template
    participant Job as NinjaMailerJob
    participant Provider as Mail Provider
    
    Event->>Engine: Initiate email for entity
    Engine->>HtmlEngine: Generate data variables
    HtmlEngine->>Engine: Return processed variables
    Engine->>Template: Apply variables to template
    Template->>Engine: Return populated template
    Engine->>Job: Create email job with content
    Job->>Job: Select appropriate mail driver
    Job->>Job: Apply pre-flight checks
    Job->>Provider: Send email
    Provider-->>Job: Delivery status
    Job-->>Event: Success/failure notification
```

Sources:
- [app/Services/Email/Email.php]()
- [app/Mail/Engine/InvoiceEmailEngine.php]()
- [app/Jobs/Mail/NinjaMailerJob.php]()
- [app/Utils/HtmlEngine.php]()

## HTML Engine

The `HtmlEngine` class is a critical component that transforms entity data into variables that can be used in email templates. It handles variable preparation for invoices, quotes, credits, and other document types.

### Key Functions

- **Variable Generation**: Creates an array of variables to be used in templates based on entity data
- **Label Generation**: Generates labels for entity data fields
- **Tax Calculations**: Computes tax information for display in emails
- **Formatting**: Applies proper number and date formatting based on client locale

### Sample Variable Generation

The HTML Engine creates a structured array of variables in the format:

```
$data['$variable_name'] = [
    'value' => 'Actual value to display',
    'label' => 'Label to display for this field'
]
```

Sources:
- [app/Utils/HtmlEngine.php:120-893]()
- [app/Utils/Traits/MakesInvoiceValues.php]()

## Template System

The template system provides flexible email templates with variable placeholders that are replaced with actual data during email generation.

### Template Types

| Template Type | Purpose | File Location |
|---------------|---------|--------------|
| Client | Default client-facing email template | resources/views/email/template/client.blade.php |
| Admin | Template for administrative notifications | resources/views/email/template/admin.blade.php |
| Plain | Simple plain-text template | resources/views/email/template/plain.blade.php |
| Custom | User-defined custom templates | Stored in company settings |

### Template Styles

- **Light**: Default light theme
- **Dark**: Dark theme with inverted colors
- **Custom**: User-defined HTML template with variable placeholders

### Template Customization

Templates can be customized at several levels:

1. **Company Level**: Default templates set in company settings
2. **Client Level**: Client-specific templates
3. **Per Email**: Custom templates for specific emails

Sources:
- [resources/views/email/template/client.blade.php]()
- [resources/views/email/template/admin.blade.php]()
- [app/Mail/TemplateEmail.php]()
- [app/Services/Email/EmailDefaults.php]()

## Mail Delivery System

The mail delivery system handles the actual sending of emails through various providers and manages retries, errors, and quotas.

```mermaid
flowchart TD
    subgraph "NinjaMailerJob"
        Handle["handle()"]
        SetMailDriver["setMailDriver()"]
        PreFlightChecks["preFlightChecksFail()"]
        SendEmail["Send Email"]
        HandleError["Error Handling"]
        LogError["logMailError()"]
    end
    
    subgraph "Mail Providers"
        DefaultProvider["Default Laravel Mail"]
        SMTP["SMTP"]
        Mailgun["Mailgun API"]
        Postmark["Postmark API"]
        Gmail["Gmail OAuth"]
        Office365["Office365 OAuth"]
        Brevo["Brevo API"]
    end
    
    Handle --> SetMailDriver
    SetMailDriver --> PreFlightChecks
    PreFlightChecks -- "Pass" --> SendEmail
    PreFlightChecks -- "Fail" --> LogError
    SendEmail -- "Success" --> Success
    SendEmail -- "Error" --> HandleError
    HandleError --> Retry
    HandleError --> LogError
    
    SendEmail --> DefaultProvider
    SendEmail --> SMTP
    SendEmail --> Mailgun
    SendEmail --> Postmark
    SendEmail --> Gmail
    SendEmail --> Office365
    SendEmail --> Brevo
    
    Retry --> Handle
```

### Mail Provider Configuration

The system supports multiple mail providers that can be configured at the company level:

1. **Default**: Uses the system's default mail configuration
2. **SMTP**: Custom SMTP server configuration
3. **Mailgun**: Mailgun API integration
4. **Postmark**: Postmark API integration
5. **Gmail**: Gmail API with OAuth integration
6. **Office365**: Microsoft Office 365 with OAuth integration
7. **Brevo**: Brevo (formerly Sendinblue) API integration

### Error Handling and Retries

The mail delivery system includes sophisticated error handling and retry mechanisms:

- **Retry Strategy**: Exponential backoff with randomized intervals
- **Error Logging**: Detailed error logging to system logs
- **Failure Notifications**: Entity-specific failure notifications
- **Quota Management**: Email quota tracking and enforcement on hosted plans

Sources:
- [app/Jobs/Mail/NinjaMailerJob.php:76-280]()
- [app/Jobs/Mail/NinjaMailerJob.php:319-614]()
- [app/Providers/AppServiceProvider.php:91-147]()
- [config/services.php]()
- [app/Models/Account.php:496-570]()

## Email Content Processing

### Variable Replacement

The system replaces placeholders in templates with actual data using a replacement process:

1. HtmlEngine or appropriate Engine class generates variables
2. Variables are applied to templates using `strtr()` for string replacement
3. Markdown is processed for formatting (when applicable)
4. Attachments are added to the email

### Markdown Support

The system supports Markdown in email content, which is processed into HTML before sending:

```php
$this->email_object->body = \App\Services\Pdf\Markdown::parse($this->email_object->body);
```

Sources:
- [app/Services/Email/EmailDefaults.php:239-251]()
- [app/Mail/TemplateEmail.php:96-98]()
- [app/Services/Pdf/Markdown.php]()

## Attachments and Documents

The email system can automatically attach relevant documents to emails:

- **PDF Invoices**: Attached when configured in settings
- **Large Documents**: For large files, links are generated instead of attachments
- **UBL Documents**: Structured electronic invoice formats for e-invoicing
- **Custom Attachments**: User-specified attachments

Sources:
- [app/Mail/Engine/InvoiceEmailEngine.php:131-166]()
- [app/Mail/Engine/PaymentEmailEngine.php:102-166]()
- [app/Mail/TemplateEmail.php:153-210]()
- [resources/views/portal/ninja2020/components/entity-documents.blade.php]()

## Email Quota and Limitations

The system includes quota management for the hosted version of Invoice Ninja:

- **Free Plan**: Limited daily email quota (20 emails initially, grows slowly)
- **Paid Plans**: Higher email quotas (300 emails initially, grows faster)
- **Quota Checking**: Pre-flight checks prevent exceeding quota
- **Notification**: Users are notified when approaching quota limits

Sources:
- [app/Models/Account.php:496-570]()
- [app/Jobs/Mail/NinjaMailerJob.php:716-779]()
- [app/Services/Email/Email.php:417-454]()

## Customization Points

The Communication System provides several customization points:

1. **Email Templates**: Custom HTML templates with variable placeholders
2. **Email Styles**: Light, dark, or custom styling
3. **Reply-To Settings**: Configurable reply-to email addresses
4. **Mail Provider**: Selection of preferred mail provider
5. **Company Branding**: Logo and company details in emails
6. **BCC Recipients**: Optional BCC recipients for all emails

Sources:
- [app/DataMapper/Settings/SettingsData.php]()
- [app/Services/Email/EmailDefaults.php:110-117]()
- [app/Services/Email/EmailDefaults.php:216-230]()

## Security and Compliance

The system implements several security measures:

- **Email Validation**: Validates email addresses before sending
- **Rate Limiting**: Prevents abuse through rate limiting
- **OAuth Security**: Secure authentication for Gmail and Office 365
- **Token Refresh**: Automatic refresh of expired OAuth tokens
- **Suppression Handling**: Handles suppressed email addresses to maintain deliverability

Sources:
- [app/Jobs/Mail/NinjaMailerJob.php:168-184]()
- [app/Jobs/Mail/NinjaMailerJob.php:619-707]()
- [app/Services/Email/Email.php:303-361]()

---

# Page: Email Templating System

# Email Templating System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Mail/Engine/BaseEmailEngine.php](app/Mail/Engine/BaseEmailEngine.php)
- [app/Mail/Engine/CreditEmailEngine.php](app/Mail/Engine/CreditEmailEngine.php)
- [app/Mail/Engine/EngineInterface.php](app/Mail/Engine/EngineInterface.php)
- [app/Mail/Engine/InvoiceEmailEngine.php](app/Mail/Engine/InvoiceEmailEngine.php)
- [app/Mail/Engine/PaymentEmailEngine.php](app/Mail/Engine/PaymentEmailEngine.php)
- [app/Mail/Engine/PurchaseOrderEmailEngine.php](app/Mail/Engine/PurchaseOrderEmailEngine.php)
- [app/Mail/Engine/QuoteEmailEngine.php](app/Mail/Engine/QuoteEmailEngine.php)
- [app/Mail/TemplateEmail.php](app/Mail/TemplateEmail.php)
- [app/Mail/VendorTemplateEmail.php](app/Mail/VendorTemplateEmail.php)
- [app/Services/Pdf/Markdown.php](app/Services/Pdf/Markdown.php)
- [app/Services/PdfMaker/Designs/Utilities/BaseDesign.php](app/Services/PdfMaker/Designs/Utilities/BaseDesign.php)
- [app/Utils/HtmlEngine.php](app/Utils/HtmlEngine.php)
- [app/Utils/Traits/MakesInvoiceHtml.php](app/Utils/Traits/MakesInvoiceHtml.php)
- [app/Utils/Traits/MakesInvoiceValues.php](app/Utils/Traits/MakesInvoiceValues.php)
- [app/Utils/VendorHtmlEngine.php](app/Utils/VendorHtmlEngine.php)
- [lang/ar/texts.php](lang/ar/texts.php)
- [lang/ca/texts.php](lang/ca/texts.php)
- [lang/da/texts.php](lang/da/texts.php)
- [lang/de/texts.php](lang/de/texts.php)
- [lang/en/texts.php](lang/en/texts.php)
- [lang/es/texts.php](lang/es/texts.php)
- [lang/es_ES/texts.php](lang/es_ES/texts.php)
- [lang/fr/texts.php](lang/fr/texts.php)
- [lang/fr_CA/texts.php](lang/fr_CA/texts.php)
- [lang/fr_CH/texts.php](lang/fr_CH/texts.php)
- [lang/he/texts.php](lang/he/texts.php)
- [lang/hu/texts.php](lang/hu/texts.php)
- [lang/it/texts.php](lang/it/texts.php)
- [lang/nl/texts.php](lang/nl/texts.php)
- [lang/pt_BR/texts.php](lang/pt_BR/texts.php)
- [lang/pt_PT/texts.php](lang/pt_PT/texts.php)
- [lang/ro/texts.php](lang/ro/texts.php)
- [lang/sk/texts.php](lang/sk/texts.php)
- [lang/sv/texts.php](lang/sv/texts.php)
- [lang/vi/texts.php](lang/vi/texts.php)
- [lang/zh_TW/texts.php](lang/zh_TW/texts.php)
- [resources/views/email/template/admin.blade.php](resources/views/email/template/admin.blade.php)
- [resources/views/email/template/client.blade.php](resources/views/email/template/client.blade.php)
- [resources/views/email/template/text.blade.php](resources/views/email/template/text.blade.php)

</details>



The Email Templating System in Invoice Ninja provides a comprehensive framework for generating and sending customizable emails for various business communications including invoices, quotes, payments, and credits. This system allows for dynamic content generation, multilingual support, and extensive customization options.

For information about email delivery mechanisms, see [Email Delivery](#7.2).

## System Architecture

The Email Templating System follows a modular architecture with specialized components for different types of communications:

```mermaid
graph TD
    subgraph "Email Engines"
        IE["InvoiceEmailEngine"]
        PE["PaymentEmailEngine"]
        QE["QuoteEmailEngine"]
        CE["CreditEmailEngine"]
        VE["VendorEmailEngine"]
    end
    
    subgraph "Core Components"
        TE["TemplateEmail"]
        HE["HtmlEngine"]
        BE["BaseEmailEngine"]
    end
    
    subgraph "Templates"
        CT["Client Template"]
        AT["Admin Template"]
        PT["Premium Template"]
        CUT["Custom Template"]
    end
    
    subgraph "Data Sources"
        ED["Entity Data"]
        CD["Client Data"]
        COD["Company Data"]
        UD["User Data"]
    end
    
    IE --> BE
    PE --> BE
    QE --> BE
    CE --> BE
    VE --> BE
    
    BE --> TE
    HE --> TE
    
    CT --> TE
    AT --> TE
    PT --> TE
    CUT --> TE
    
    ED --> HE
    CD --> HE
    COD --> HE
    UD --> HE
```

Sources: [app/Mail/Engine/InvoiceEmailEngine.php](), [app/Mail/Engine/PaymentEmailEngine.php](), [app/Mail/TemplateEmail.php](), [app/Utils/HtmlEngine.php]()

### Core Components

1. **Email Engines**: Specialized classes for different entity types:
   - `InvoiceEmailEngine`: Processes invoice emails
   - `PaymentEmailEngine`: Handles payment receipts and notifications
   - `QuoteEmailEngine`: Manages quote-related communications
   - `CreditEmailEngine`: Handles credit note emails
   - `VendorEmailEngine`: Manages vendor communications

2. **`TemplateEmail` Class**: The main mailable class that builds emails with processed templates and manages attachments.

3. **`HtmlEngine` Class**: Responsible for building data arrays with entity values for variable substitution.

4. **`BaseEmailEngine` Class**: Parent class for all email engines with common functionality.

5. **Email Templates**: Blade template files defining email structure and appearance.

Sources: [app/Mail/TemplateEmail.php](), [app/Utils/HtmlEngine.php](), [app/Mail/Engine/BaseEmailEngine.php]()

## Email Template Processing Flow

The email generation process follows these steps:

```mermaid
sequenceDiagram
    participant S as "System"
    participant EE as "Email Engine"
    participant HE as "HTML Engine"
    participant TE as "TemplateEmail"
    participant M as "Mail Service"
    
    S->>EE: Request email with entity data
    EE->>EE: Select template based on type and settings
    EE->>HE: Process variables (makeValues)
    HE->>HE: buildEntityDataArray()
    HE->>EE: Return processed data
    EE->>TE: Build email with template and data
    TE->>TE: Set template view and styling
    TE->>TE: Add attachments if needed
    TE->>M: Send email
    M-->>S: Return result
```

Sources: [app/Mail/TemplateEmail.php:69-212](), [app/Utils/HtmlEngine.php:119-446]()

## Variable Substitution System

The system uses a powerful variable replacement mechanism to inject dynamic data into templates. Variables in templates follow the format `$variable_name` or `$entity.property`.

### Variable Processing

```mermaid
graph TD
    T["Template with Variables<br>$invoice.number, $client.name"] -->|Process| HE["HtmlEngine"]
    
    subgraph "Entity Data Sources"
        I["Invoice Data<br>number: INV-001<br>date: 2023-05-01"]
        C["Client Data<br>name: Acme Inc<br>email: info@example.com"]
        CO["Company Data<br>name: Invoice Ninja<br>address: 123 Main St"]
        U["User Data<br>name: John Doe<br>signature: John"]
    end
    
    I --> HE
    C --> HE
    CO --> HE
    U --> HE
    
    HE -->|"buildEntityDataArray()"| DA["Data Array with values and labels"]
    DA -->|"Variable Replacement"| PT["Processed Template<br>Invoice INV-001 for Acme Inc"]
```

Sources: [app/Utils/HtmlEngine.php:119-583](), [app/Utils/Traits/MakesInvoiceValues.php]()

### How Variable Substitution Works

1. The `HtmlEngine` processes entity data (invoice, client, company) through its `buildEntityDataArray()` method
2. It creates a structured array mapping variables to their values and labels
3. The email template is processed by replacing all variables with their corresponding values
4. The result is a personalized email with client-specific content

Sources: [app/Utils/HtmlEngine.php:119-583]()

### Available Variables

The system supports a comprehensive set of variables, including:

| Variable Category | Examples | Description |
|-------------------|----------|-------------|
| Client Variables | `$client.name`, `$client.address1`, `$client.email` | Client contact and business information |
| Invoice Variables | `$invoice.number`, `$invoice.po_number`, `$invoice.date` | Invoice details and dates |
| Company Variables | `$company.name`, `$company.address`, `$company.email` | Company information |
| Payment Variables | `$payment.amount`, `$payment.date`, `$transaction_reference` | Payment details |
| User Variables | `$user.name`, `$user.signature`, `$user.email` | User/sender information |
| Entity-specific Variables | `$entity.terms`, `$entity.public_notes`, `$entity_number` | Dynamic based on entity type |
| Calculated Values | `$subtotal`, `$total`, `$balance_due` | Calculated financial values |

Additional variables are available based on the specific entity type (invoice, quote, credit, etc.).

Sources: [app/Utils/HtmlEngine.php:119-583](), [app/Mail/Engine/PaymentEmailEngine.php:195-269]()

## Email Templates

The system includes several built-in email templates that define the structure and appearance of emails:

### Built-in Templates

1. **Client Template** - Standard template for client communications with support for light/dark modes
2. **Admin Template** - Used for administrative notifications
3. **Premium Template** - Enhanced design option with additional styling
4. **Custom Template** - User-defined template with custom CSS

Sources: [resources/views/email/template/client.blade.php](), [resources/views/email/template/admin.blade.php]()

### Template Structure

Each template provides:
- Responsive design for various devices
- Support for light and dark modes
- Company branding and logos
- Variable content sections (body, signature, footer)
- Attachment display and download links

Sources: [resources/views/email/template/client.blade.php:1-266]()

## Default Email Content Templates

The system provides default content templates for different communication types:

| Email Type | Default Templates | Variables |
|------------|-------------------|-----------|
| Invoice Email | Subject: "New invoice #:number from :account"<br>Body: "To view your invoice for :amount, click the link below" | `$invoice.number`, `$invoice.amount`, etc. |
| Payment Receipt | Subject: "Payment Received"<br>Body: "Thank you for your payment of :amount" | `$payment.amount`, `$payment.date`, etc. |
| Quote Email | Subject: "New quote #:number from :account"<br>Body: "To view your quote for :amount, click the link below" | `$quote.number`, `$quote.amount`, etc. |
| Reminder Email | Various templates for first, second, third reminders | Entity-specific variables |

These default templates are defined in language files and can be overridden with custom content in company settings.

Sources: [lang/en/texts.php:242-257]()

## Customization Options

### Template Content Customization

Users can customize email templates by:
1. Modifying template content in company settings
2. Using available variables to include dynamic data
3. Setting different email styles (light, dark, custom)

### Multilingual Support

The system supports multiple languages through translation files:
- English [lang/en/texts.php]
- French [lang/fr/texts.php]
- German [lang/de/texts.php]
- Spanish [lang/es/texts.php]
- And many more

Emails are automatically sent in the client's preferred language, with appropriate translations for all template text.

Sources: [lang/en/texts.php](), [lang/fr/texts.php](), [lang/de/texts.php](), [app/Utils/HtmlEngine.php:126-129]()

## Integration with Other Systems

The Email Templating System integrates with other Invoice Ninja components:

### PDF Attachment Integration

Invoices, quotes, and other documents can be automatically attached as PDFs. The system checks company settings to determine whether to include PDF attachments.

```php
if ($this->client->getSetting('pdf_email_attachment') !== false 
    && $this->invoice->company->account->hasFeature(Account::FEATURE_PDF_ATTACHMENT)) {
    $pdf = ((new CreateRawPdf($this->invitation))->handle());
    // Attach PDF to email
}
```

Sources: [app/Mail/Engine/InvoiceEmailEngine.php:131-139]()

### Document Management Integration

Client and company documents can be attached to emails, with large files delivered via secure links:

```php
$this->invoice->documents()->where('is_public', true)->cursor()->each(function ($document) {
    if ($document->size > $this->max_attachment_size) {
        // Create secure link for large document
        $this->setAttachmentLinks([...]);
    } else {
        // Attach document directly
        $this->setAttachments([...]);
    }
});
```

Sources: [app/Mail/Engine/InvoiceEmailEngine.php:142-178]()

### Payment Link Integration

Invoices include payment links to facilitate online payments:

```php
$data['$payment_button'] = ['value' => $this->buildViewButton($this->invitation->getPaymentLink(), 
    ctrans('texts.pay_now')), 'label' => ctrans('texts.pay_now')];
$data['$payment_link'] = ['value' => $this->invitation->getPaymentLink(), 
    'label' => ctrans('texts.pay_now')];
```

Sources: [app/Utils/HtmlEngine.php:182-186]()

## Usage Examples

### Example: Sending an Invoice Email

```php
// Create email engine with invitation and template settings
$email_engine = new InvoiceEmailEngine($invitation, 'invoice', []);
$email = $email_engine->build();

// Send email using TemplateEmail
Mail::to($invitation->contact->email)
    ->send(new TemplateEmail($email, $invitation->contact, $invitation));
```

### Example: Customizing a Template

```php
// Update company settings with custom template
$company->settings->email_template_invoice = 'Thank you for your business. Your invoice #$invoice.number for $invoice.amount is attached.';
$company->settings->email_subject_invoice = 'Invoice #$invoice.number from $company.name';
$company->save();
```

Sources: [app/Mail/TemplateEmail.php:39-68](), [app/Mail/Engine/InvoiceEmailEngine.php:44-69]()

## Security and Error Handling

The Email Templating System includes several security features and error handling mechanisms:

1. Email bouncing notification handling
2. HTML sanitization for user-provided content
3. Rate limiting for email sending
4. Secure handling of document attachments
5. Signed URLs for large document downloads

Sources: [lang/en/texts.php:695-698]()

The Email Templating System provides a flexible and powerful way to communicate with clients and vendors through customizable, dynamic email templates that integrate with all aspects of Invoice Ninja.

Sources: [app/Mail/TemplateEmail.php](), [app/Utils/HtmlEngine.php](), [app/Mail/Engine/InvoiceEmailEngine.php]()

---

# Page: Email Delivery

# Email Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_ide_helper_custom.php](_ide_helper_custom.php)
- [app/DataMapper/Settings/SettingsData.php](app/DataMapper/Settings/SettingsData.php)
- [app/Http/Controllers/VendorPortal/DocumentController.php](app/Http/Controllers/VendorPortal/DocumentController.php)
- [app/Jobs/Mail/NinjaMailerJob.php](app/Jobs/Mail/NinjaMailerJob.php)
- [app/Jobs/Mail/NinjaMailerObject.php](app/Jobs/Mail/NinjaMailerObject.php)
- [app/Mail/Engine/BaseEmailEngine.php](app/Mail/Engine/BaseEmailEngine.php)
- [app/Mail/Engine/CreditEmailEngine.php](app/Mail/Engine/CreditEmailEngine.php)
- [app/Mail/Engine/EngineInterface.php](app/Mail/Engine/EngineInterface.php)
- [app/Mail/Engine/InvoiceEmailEngine.php](app/Mail/Engine/InvoiceEmailEngine.php)
- [app/Mail/Engine/PaymentEmailEngine.php](app/Mail/Engine/PaymentEmailEngine.php)
- [app/Mail/Engine/PurchaseOrderEmailEngine.php](app/Mail/Engine/PurchaseOrderEmailEngine.php)
- [app/Mail/Engine/QuoteEmailEngine.php](app/Mail/Engine/QuoteEmailEngine.php)
- [app/Mail/TemplateEmail.php](app/Mail/TemplateEmail.php)
- [app/Mail/VendorTemplateEmail.php](app/Mail/VendorTemplateEmail.php)
- [app/Models/Account.php](app/Models/Account.php)
- [app/Providers/AppServiceProvider.php](app/Providers/AppServiceProvider.php)
- [app/Services/Email/AdminEmail.php](app/Services/Email/AdminEmail.php)
- [app/Services/Email/Email.php](app/Services/Email/Email.php)
- [app/Services/Email/EmailDefaults.php](app/Services/Email/EmailDefaults.php)
- [app/Services/Email/EmailMailable.php](app/Services/Email/EmailMailable.php)
- [app/Services/Email/EmailObject.php](app/Services/Email/EmailObject.php)
- [app/Services/Pdf/Markdown.php](app/Services/Pdf/Markdown.php)
- [app/Services/PdfMaker/Designs/Utilities/BaseDesign.php](app/Services/PdfMaker/Designs/Utilities/BaseDesign.php)
- [app/Utils/HtmlEngine.php](app/Utils/HtmlEngine.php)
- [app/Utils/Traits/MakesInvoiceHtml.php](app/Utils/Traits/MakesInvoiceHtml.php)
- [app/Utils/Traits/MakesInvoiceValues.php](app/Utils/Traits/MakesInvoiceValues.php)
- [app/Utils/VendorHtmlEngine.php](app/Utils/VendorHtmlEngine.php)
- [config/services.php](config/services.php)
- [resources/views/email/template/admin.blade.php](resources/views/email/template/admin.blade.php)
- [resources/views/email/template/client.blade.php](resources/views/email/template/client.blade.php)
- [resources/views/email/template/text.blade.php](resources/views/email/template/text.blade.php)
- [resources/views/portal/ninja2020/components/entity-documents.blade.php](resources/views/portal/ninja2020/components/entity-documents.blade.php)
- [resources/views/portal/ninja2020/documents/vendor_show.blade.php](resources/views/portal/ninja2020/documents/vendor_show.blade.php)

</details>



The Email Delivery system in Invoice Ninja manages the process of sending emails to clients, vendors, users, and other recipients. This includes handling email templates, attachments, delivery methods, error recovery, and quota management. This page documents the architecture, components, and workflow of the email delivery system.

For information about email templating and content, see [Email Templating System](#7.1).

## System Overview

The Invoice Ninja email system is designed to be reliable, flexible, and support multiple delivery methods. It handles various types of business communications including invoices, quotes, credit notes, payment receipts, and system notifications.

```mermaid
flowchart TD
    subgraph "Email Delivery System"
        EmailJob["Email/NinjaMailerJob"]
        EmailObject["EmailObject/NinjaMailerObject"]
        EmailMailable["EmailMailable"]
        EmailDefaults["EmailDefaults"]
        Drivers["Mail Drivers"]
        Templates["Email Templates"]
        ErrorHandling["Error Handling & Retries"]
        
        EmailJob --> EmailObject
        EmailJob --> EmailDefaults
        EmailDefaults --> EmailObject
        EmailObject --> EmailMailable
        EmailJob --> Drivers
        EmailMailable --> Templates
        EmailJob --> ErrorHandling
    end
    
    subgraph "Entity Systems"
        Invoice["Invoice System"]
        Quote["Quote System"]
        Payment["Payment System"]
        Credit["Credit System"]
        PurchaseOrder["Purchase Order System"]
    end
    
    subgraph "Email Templates"
        TemplateEngine["HTML Engine"]
        Variables["Template Variables"]
    end
    
    Invoice --> EmailJob
    Quote --> EmailJob
    Payment --> EmailJob
    Credit --> EmailJob
    PurchaseOrder --> EmailJob
    
    EmailJob --> TemplateEngine
    TemplateEngine --> Variables
```

Sources: [app/Jobs/Mail/NinjaMailerJob.php](app/Jobs/Mail/NinjaMailerJob.php), [app/Services/Email/Email.php](app/Services/Email/Email.php), [app/Services/Email/EmailMailable.php](app/Services/Email/EmailMailable.php), [app/Services/Email/EmailDefaults.php](app/Services/Email/EmailDefaults.php)

## Email Object Structure

The `EmailObject` class serves as the primary data container for all email-related information. It contains not only standard email fields (to, from, subject, body) but also Invoice Ninja-specific information like entity references, templates, and customization options.

```mermaid
classDiagram
    class EmailObject {
        +array to
        +Address from
        +array cc
        +array bcc
        +array reply_to
        +array documents
        +array attachments
        +array attachment_links
        +string body
        +string text_body
        +string subject
        +string footer
        +string view_link
        +string view_text
        +string html_template
        +string email_template_body
        +string email_template_subject
        +string entity_id
        +string entity_class
        +bool override
        +array variables
        +array headers
        +object entity
        +object invitation
        +object client
        +object vendor
        +object settings
        +object company
    }
```

Sources: [app/Services/Email/EmailObject.php](app/Services/Email/EmailObject.php), [app/Jobs/Mail/NinjaMailerObject.php](app/Jobs/Mail/NinjaMailerObject.php)

## Email Delivery Process

The email delivery process is managed by either the `Email` class (newer implementation) or the `NinjaMailerJob` class (older implementation). Both follow a similar workflow:

1. Initialize the database connection (for multi-tenancy)
2. Load the relevant models (client, vendor, entity, invitation)
3. Set email defaults (template, sender, recipient)
4. Configure the mail driver based on settings
5. Perform pre-flight checks (quotas, validity)
6. Attempt to send the email
7. Handle any errors and schedule retries if needed
8. Clean up resources

```mermaid
sequenceDiagram
    participant App as Application
    participant Job as Email/NinjaMailerJob
    participant Object as EmailObject
    participant Defaults as EmailDefaults
    participant Engine as HtmlEngine
    participant Driver as Mail Driver
    
    App->>Job: Dispatch with entity & recipient
    activate Job
    Job->>Job: Set database connection
    Job->>Object: Initialize EmailObject
    Job->>Object: Load models (entities, clients)
    Job->>Defaults: Apply default values
    Job->>Engine: Generate template variables
    Engine-->>Object: Return variable values
    Job->>Object: Build email template
    Job->>Driver: Configure mail driver
    Job->>Job: Perform pre-flight checks
    
    alt Pre-flight checks pass
        Job->>Driver: Send email
        
        alt Email sent successfully
            Driver-->>Job: Success response
            Job->>App: Log success
        else Email sending failed
            Driver-->>Job: Error response
            Job->>Job: Handle error
            Job->>App: Schedule retry (with backoff)
        end
    else Pre-flight checks fail
        Job->>App: Log failure reason
    end
    
    Job->>Job: Clean up resources
    deactivate Job
```

Sources: [app/Services/Email/Email.php:103-124](app/Services/Email/Email.php), [app/Jobs/Mail/NinjaMailerJob.php:77-280](app/Jobs/Mail/NinjaMailerJob.php)

## Email Configuration and Drivers

Invoice Ninja supports multiple email delivery methods, configured through the company settings:

| Method | Description | Configuration |
|--------|-------------|---------------|
| Default | System default mail configuration | Uses Laravel mail config |
| SMTP | Direct SMTP connection | Requires host, port, username, password |
| Gmail | Gmail API integration | Uses OAuth for authentication |
| Office365 | Microsoft 365 integration | Uses OAuth for authentication |
| Mailgun | Mailgun API | Requires API key and domain |
| Postmark | Postmark API | Requires API token |
| Brevo | Brevo API | Requires API key |

The email driver is selected based on the `email_sending_method` setting:

```mermaid
flowchart TD
    Start["SetMailDriver()"]
    Settings["Email Sending Method?"]
    Default["Use Default Mail Config"]
    SMTP["Configure SMTP"]
    Gmail["Setup Gmail OAuth"]
    Office365["Setup Office365 OAuth"]
    Mailgun["Configure Mailgun"]
    Postmark["Configure Postmark"]
    Brevo["Configure Brevo"]
    SelfHost["Setup Self-Hosted Config"]
    
    Start --> Settings
    
    Settings -- default --> Default
    Settings -- smtp --> SMTP
    Settings -- gmail --> Gmail
    Settings -- office365 --> Office365
    Settings -- client_mailgun --> Mailgun
    Settings -- client_postmark --> Postmark
    Settings -- client_brevo --> Brevo
    
    SMTP -- "if invalid" --> Default
    Gmail -- "if invalid" --> Default
    Office365 -- "if invalid" --> Default
    
    Default -- "if self-hosted" --> SelfHost
```

Sources: [app/Jobs/Mail/NinjaMailerJob.php:319-410](app/Jobs/Mail/NinjaMailerJob.php), [app/Services/Email/Email.php:365-409](app/Services/Email/Email.php), [app/Providers/AppServiceProvider.php:93-146](app/Providers/AppServiceProvider.php)

## Email Templates and Customization

The system provides a flexible email templating system supporting three main rendering styles:

1. **Plain**: Simple plain text emails
2. **Light/Dark**: Styled HTML emails with light or dark theme
3. **Custom**: Fully customizable HTML template

Templates can include variables that are replaced with actual values when the email is sent. These variables are prefixed with `$` and can represent entity values, client details, company information, etc.

```mermaid
flowchart TD
    Start["Build Email Content"]
    CheckBody["Check for Custom Body"]
    CheckSettings["Check Settings for Template"]
    UseDefault["Use Default Template"]
    TemplateSource["Email Template Source"]
    ReplaceVariables["Replace Template Variables"]
    ParseMarkdown["Parse Markdown"]
    FinalBody["Final Email Body"]
    
    Start --> CheckBody
    
    CheckBody -- "Custom body provided" --> TemplateSource
    CheckBody -- "No custom body" --> CheckSettings
    
    CheckSettings -- "Template in settings" --> TemplateSource
    CheckSettings -- "No template in settings" --> UseDefault
    
    UseDefault --> TemplateSource
    
    TemplateSource --> ReplaceVariables
    ReplaceVariables --> ParseMarkdown
    ParseMarkdown --> FinalBody
```

Sources: [app/Services/Email/EmailDefaults.php:167-190](app/Services/Email/EmailDefaults.php), [app/Mail/TemplateEmail.php:77-99](app/Mail/TemplateEmail.php), [app/Utils/HtmlEngine.php](app/Utils/HtmlEngine.php)

## HTML Engine and Variable Substitution

The `HtmlEngine` class (and its vendor-specific variant `VendorHtmlEngine`) is responsible for transforming template variables into actual values. It builds a comprehensive array of variables and their values for use in email templates.

The engine handles:
- Company information
- Client/vendor details
- Invoice/quote/credit details
- Payment information
- Formatting of numbers and dates
- Translation of labels

```mermaid
flowchart TD
    subgraph "HTML Engine"
        HtmlEngine["HtmlEngine/VendorHtmlEngine"]
        BuildData["buildEntityDataArray()"]
        MakeValues["makeValues()"]
        MakeLabels["makeLabels()"]
        TransformLineItems["transformLineItems()"]
    end
    
    subgraph "Data Sources"
        Entity["Entity (Invoice/Quote/etc)"]
        Client["Client/Vendor"]
        Company["Company"]
        Settings["Settings"]
    end
    
    Entity --> HtmlEngine
    Client --> HtmlEngine
    Company --> HtmlEngine
    Settings --> HtmlEngine
    
    HtmlEngine --> BuildData
    BuildData --> MakeValues
    BuildData --> MakeLabels
    BuildData --> TransformLineItems
    
    MakeValues --> Variables["Template Variables"]
```

Sources: [app/Utils/HtmlEngine.php:119-534](app/Utils/HtmlEngine.php), [app/Utils/VendorHtmlEngine.php](app/Utils/VendorHtmlEngine.php), [app/Mail/Engine/PaymentEmailEngine.php:195-242](app/Mail/Engine/PaymentEmailEngine.php)

## Email Attachments

The system supports various types of email attachments:

1. **PDF Documents**: Invoice, quote, credit note PDFs
2. **Entity Documents**: Documents attached to entities
3. **UBL/XML Files**: Electronic invoice formats
4. **Large Attachments**: Provided as download links instead of direct attachments

PDFs are generated on-the-fly, while entity documents are retrieved from storage.

```mermaid
flowchart TD
    Start["Set Attachments"]
    CheckFeature["Check PDF Attachment Feature"]
    GeneratePDF["Generate Entity PDF"]
    CheckDocuments["Check for Entity Documents"]
    AddAttachment["Add to Email Attachments"]
    CheckSize["Check Document Size"]
    CreateLink["Create Download Link"]
    
    Start --> CheckFeature
    
    CheckFeature -- "Feature enabled" --> GeneratePDF
    CheckFeature -- "Feature disabled" --> Exit
    
    GeneratePDF --> AddAttachment
    GeneratePDF --> CheckDocuments
    
    CheckDocuments -- "Has documents" --> CheckSize
    CheckDocuments -- "No documents" --> Exit
    
    CheckSize -- "Size <= limit" --> AddAttachment
    CheckSize -- "Size > limit" --> CreateLink
    
    CreateLink --> Exit
    AddAttachment --> Exit
    
    Exit["Return Attachments"]
```

Sources: [app/Services/Email/EmailDefaults.php:300-372](app/Services/Email/EmailDefaults.php), [app/Mail/Engine/InvoiceEmailEngine.php:131-173](app/Mail/Engine/InvoiceEmailEngine.php)

## Pre-Flight Checks and Email Quotas

Before sending an email, the system performs several pre-flight checks to ensure compliance with quotas and policies, particularly important in the hosted version of Invoice Ninja:

1. **Account Status**: Checks if the company is active and not flagged
2. **Email Validity**: Ensures recipient emails are valid
3. **Email Quota**: Verifies the account hasn't exceeded its daily email quota
4. **Account Verification**: Checks if the account is verified

Accounts have different email quotas based on their plan type and age:

| Plan Type | Base Quota | Monthly Increase |
|-----------|------------|------------------|
| Free      | 20         | 1.5              |
| Paid      | 300        | 20-24*           |

*Enterprise accounts get a larger monthly increase (24) compared to Pro accounts (20).

```mermaid
flowchart TD
    Start["Pre-Flight Checks"]
    Override["Check Override Flag"]
    CompanyStatus["Check Company Status"]
    AccountStatus["Check Account Status"]
    EmailValidity["Check Email Validity"]
    EmailMethod["Check Email Method"]
    QuotaCheck["Check Email Quota"]
    VerificationCheck["Check Account Verification"]
    Pass["Checks Pass"]
    Fail["Checks Fail"]
    
    Start --> Override
    
    Override -- "Override = true" --> Pass
    Override -- "Override = false" --> CompanyStatus
    
    CompanyStatus -- "Company disabled" --> Fail
    CompanyStatus -- "Company active" --> AccountStatus
    
    AccountStatus -- "Account flagged" --> Fail
    AccountStatus -- "Account not flagged" --> EmailValidity
    
    EmailValidity -- "Invalid emails" --> Fail
    EmailValidity -- "Valid emails" --> EmailMethod
    
    EmailMethod -- "OAuth methods" --> Pass
    EmailMethod -- "Standard methods" --> QuotaCheck
    
    QuotaCheck -- "Quota exceeded" --> Fail
    QuotaCheck -- "Quota not exceeded" --> VerificationCheck
    
    VerificationCheck -- "Account verified" --> Pass
    VerificationCheck -- "Account not verified" --> Fail
```

Sources: [app/Services/Email/Email.php:418-478](app/Services/Email/Email.php), [app/Jobs/Mail/NinjaMailerJob.php:723-778](app/Jobs/Mail/NinjaMailerJob.php), [app/Models/Account.php:496-534](app/Models/Account.php)

## Error Handling and Retry Logic

The email system includes robust error handling with specific treatments for different types of failures. When an email fails to send, the system logs the error and may schedule a retry with an increasing backoff period.

```mermaid
flowchart TD
    Start["Send Email"]
    TrySend["Attempt to Send"]
    Success["Email Sent Successfully"]
    Error["Error Occurred"]
    
    TransportException["Transport Exception"]
    PostmarkException["Postmark Exception"]
    RfcException["RFC Compliance Exception"]
    GoogleException["Google Rate Limit Exception"]
    GenericException["Generic Exception"]
    
    ResetMethod["Reset to Default Method"]
    LogError["Log Error"]
    NotifyEntity["Notify Entity"]
    ScheduleRetry["Schedule Retry"]
    
    Start --> TrySend
    
    TrySend -- "Success" --> Success
    TrySend -- "Failure" --> Error
    
    Error --> TransportException
    Error --> PostmarkException
    Error --> RfcException
    Error --> GoogleException
    Error --> GenericException
    
    TransportException -- "Invalid SMTP" --> ResetMethod
    TransportException -- "Other" --> LogError
    
    PostmarkException --> LogError
    PostmarkException --> NotifyEntity
    
    RfcException --> LogError
    
    GoogleException --> LogError
    GoogleException --> ScheduleRetry
    
    GenericException -- "Final attempt" --> NotifyEntity
    GenericException --> ScheduleRetry
    
    LogError --> End
    NotifyEntity --> End
    ScheduleRetry --> End
    ResetMethod --> End
    
    End["End Process"]
```

The retry schedule uses an increasing backoff period to avoid overwhelming mail servers:

| Attempt | Backoff Time (seconds) |
|---------|------------------------|
| 1       | 5-29 (random)          |
| 2       | 30-59 (random)         |
| 3       | 61-100 (random)        |
| 4       | 180-500 (random)       |

Sources: [app/Services/Email/Email.php:284-407](app/Services/Email/Email.php), [app/Jobs/Mail/NinjaMailerJob.php:158-273](app/Jobs/Mail/NinjaMailerJob.php)

## Email Template Rendering

The system uses Laravel's Blade templating engine to render email templates. There are several template types available:

1. **Plain**: Simple text emails
2. **Light**: Light-themed HTML emails
3. **Dark**: Dark-themed HTML emails
4. **Custom**: User-defined HTML templates

Templates include sections for:
- Header with company logo
- Email body content
- Footer with signature
- Company information
- Unsubscribe/preferences links

```mermaid
flowchart TD
    BuildEmail["Build Email"]
    CheckTemplate["Check Template Type"]
    
    Plain["Use Plain Template"]
    Light["Use Light Template"]
    Dark["Use Dark Template"]
    Custom["Use Custom Template"]
    
    BuildBody["Build Email Body"]
    ApplyVariables["Apply Template Variables"]
    AddSignature["Add Email Signature"]
    AddAttachments["Add Attachments"]
    FinalEmail["Final Email"]
    
    BuildEmail --> CheckTemplate
    
    CheckTemplate -- "plain" --> Plain
    CheckTemplate -- "light" --> Light
    CheckTemplate -- "dark" --> Dark
    CheckTemplate -- "custom" --> Custom
    
    Plain --> BuildBody
    Light --> BuildBody
    Dark --> BuildBody
    Custom --> BuildBody
    
    BuildBody --> ApplyVariables
    ApplyVariables --> AddSignature
    AddSignature --> AddAttachments
    AddAttachments --> FinalEmail
```

Sources: [app/Mail/TemplateEmail.php:77-212](app/Mail/TemplateEmail.php), [resources/views/email/template/client.blade.php](resources/views/email/template/client.blade.php), [app/Services/Email/EmailDefaults.php:107-118](app/Services/Email/EmailDefaults.php)

## Integration with Entity Systems

The email delivery system integrates with various entity systems (invoices, quotes, payments, etc.) to provide context-specific emails. Each entity type has its own email engine class that handles the specific requirements of that entity.

| Entity Type | Email Engine | Key Features |
|-------------|--------------|-------------|
| Invoice | InvoiceEmailEngine | Invoice PDF attachment, status-specific templates |
| Quote | QuoteEmailEngine | Quote PDF attachment, approval workflows |
| Credit | CreditEmailEngine | Credit PDF attachment, balance information |
| Payment | PaymentEmailEngine | Payment receipt, applied invoices |
| Purchase Order | PurchaseOrderEmailEngine | Vendor-specific templates and data |

Each email engine provides entity-specific variables and attachments for use in templates.

```mermaid
flowchart TD
    EntityAction["Entity Action (Create/Update)"]
    
    subgraph "Entity Types"
        Invoice["Invoice"]
        Quote["Quote"]
        Credit["Credit"]
        Payment["Payment"]
        PurchaseOrder["Purchase Order"]
    end
    
    subgraph "Email Engines"
        InvoiceEmail["InvoiceEmailEngine"]
        QuoteEmail["QuoteEmailEngine"]
        CreditEmail["CreditEmailEngine"]
        PaymentEmail["PaymentEmailEngine"]
        POEmail["PurchaseOrderEmailEngine"]
    end
    
    EmailJob["Email Job"]
    EmailDelivery["Email Delivery System"]
    
    EntityAction --> Invoice
    EntityAction --> Quote
    EntityAction --> Credit
    EntityAction --> Payment
    EntityAction --> PurchaseOrder
    
    Invoice --> InvoiceEmail
    Quote --> QuoteEmail
    Credit --> CreditEmail
    Payment --> PaymentEmail
    PurchaseOrder --> POEmail
    
    InvoiceEmail --> EmailJob
    QuoteEmail --> EmailJob
    CreditEmail --> EmailJob
    PaymentEmail --> EmailJob
    POEmail --> EmailJob
    
    EmailJob --> EmailDelivery
```

Sources: [app/Mail/Engine/InvoiceEmailEngine.php](app/Mail/Engine/InvoiceEmailEngine.php), [app/Mail/Engine/QuoteEmailEngine.php](app/Mail/Engine/QuoteEmailEngine.php), [app/Mail/Engine/CreditEmailEngine.php](app/Mail/Engine/CreditEmailEngine.php), [app/Mail/Engine/PaymentEmailEngine.php](app/Mail/Engine/PaymentEmailEngine.php), [app/Mail/Engine/PurchaseOrderEmailEngine.php](app/Mail/Engine/PurchaseOrderEmailEngine.php)

## Conclusion

The Email Delivery system in Invoice Ninja provides a flexible, reliable mechanism for sending business communications. It supports multiple delivery methods, customizable templates, and robust error handling. The system integrates closely with other components of the application to provide context-specific email content for different entity types.

By allowing companies to configure their preferred email delivery method and customize templates, the system accommodates a wide range of business needs while maintaining reliability through features like quota management and retry logic.

---

# Page: Localization

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Casts/ClientSyncCast.php](app/Casts/ClientSyncCast.php)
- [app/Casts/InvoiceSyncCast.php](app/Casts/InvoiceSyncCast.php)
- [app/Casts/PaymentSyncCast.php](app/Casts/PaymentSyncCast.php)
- [app/Casts/ProductSyncCast.php](app/Casts/ProductSyncCast.php)
- [app/Http/Controllers/ActivityController.php](app/Http/Controllers/ActivityController.php)
- [app/Models/Activity.php](app/Models/Activity.php)
- [app/Models/Backup.php](app/Models/Backup.php)
- [app/Models/StaticModel.php](app/Models/StaticModel.php)
- [app/Providers/EventServiceProvider.php](app/Providers/EventServiceProvider.php)
- [app/Services/Quickbooks/Models/QbProduct.php](app/Services/Quickbooks/Models/QbProduct.php)
- [app/Transformers/ActivityTransformer.php](app/Transformers/ActivityTransformer.php)
- [database/migrations/2023_04_27_045639_add_kmher_language.php](database/migrations/2023_04_27_045639_add_kmher_language.php)
- [lang/ar/texts.php](lang/ar/texts.php)
- [lang/ca/texts.php](lang/ca/texts.php)
- [lang/da/texts.php](lang/da/texts.php)
- [lang/de/texts.php](lang/de/texts.php)
- [lang/en/texts.php](lang/en/texts.php)
- [lang/es/texts.php](lang/es/texts.php)
- [lang/es_ES/texts.php](lang/es_ES/texts.php)
- [lang/fr/texts.php](lang/fr/texts.php)
- [lang/fr_CA/texts.php](lang/fr_CA/texts.php)
- [lang/fr_CH/texts.php](lang/fr_CH/texts.php)
- [lang/he/texts.php](lang/he/texts.php)
- [lang/hu/texts.php](lang/hu/texts.php)
- [lang/it/texts.php](lang/it/texts.php)
- [lang/nl/texts.php](lang/nl/texts.php)
- [lang/pt_BR/texts.php](lang/pt_BR/texts.php)
- [lang/pt_PT/texts.php](lang/pt_PT/texts.php)
- [lang/ro/texts.php](lang/ro/texts.php)
- [lang/sk/texts.php](lang/sk/texts.php)
- [lang/sv/texts.php](lang/sv/texts.php)
- [lang/vi/texts.php](lang/vi/texts.php)
- [lang/zh_TW/texts.php](lang/zh_TW/texts.php)

</details>



This document describes the localization system in Invoice Ninja, which enables the application to be presented in multiple languages and adapt content based on locale settings. The localization system is responsible for translating user interface text, activity messages, and system notifications according to the user's preferred language.

## Overview

Invoice Ninja implements a comprehensive localization system that supports numerous languages through translation files. The system enables both the application interface and generated documents (invoices, quotes, etc.) to be presented in the user's preferred language.

Sources: [lang/en/texts.php:1-785](), [lang/fr_CA/texts.php:1-200](), [lang/de/texts.php:1-200]()

## Localization Architecture

The localization system in Invoice Ninja is built around language files containing key-value pairs that map translation keys to localized strings.

```mermaid
flowchart TD
    subgraph "Language Files"
        EN["en/texts.php"]
        FR["fr/texts.php"]
        ES["es/texts.php"]
        DE["de/texts.php"]
        OtherLangs["Other language files..."]
    end

    subgraph "Translation Functions"
        TransFunc["trans()"]
        CTransFunc["ctrans()"]
    end

    subgraph "Application Code"
        View["View Templates"]
        Controllers["Controllers"]
        Models["Models (Activity, etc.)"]
    end

    User["User with language_id preference"] --> App["Application"]
    App --> LangSelector["Language Selector Logic"]
    LangSelector --> TransFunc
    TransFunc --> LangFiles["Language Files"]
    LangFiles --> EN
    LangFiles --> FR
    LangFiles --> ES
    LangFiles --> DE
    LangFiles --> OtherLangs
    TransFunc --> View
    CTransFunc --> Models
    TransFunc --> Controllers
```

### Language Files Structure

All language files are stored in the `lang/` directory, organized by language code. Each language has a `texts.php` file containing an array of translation keys and their corresponding translated strings.

For example, in English (`lang/en/texts.php`):

```php
$lang = array(
    'organization' => 'Organization',
    'name' => 'Name',
    'website' => 'Website',
    // More translations...
);
```

The same keys in French (`lang/fr/texts.php`):

```php
$lang = array(
    'organization' => 'Organisation',
    'name' => 'Nom',
    'website' => 'Site web',
    // More translations...
);
```

Sources: [lang/en/texts.php:1-10](), [lang/fr/texts.php:1-10](), [lang/de/texts.php:1-10]()

## Supported Languages

Invoice Ninja supports numerous languages out of the box. Each supported language has a corresponding directory in the `lang/` folder:

| Language Code | Language Name |
|---------------|---------------|
| en            | English       |
| fr            | French        |
| fr_CA         | French (Canada) |
| fr_CH         | French (Switzerland) |
| de            | German        |
| es            | Spanish       |
| es_ES         | Spanish (Spain) |
| it            | Italian       |
| pt_BR         | Portuguese (Brazil) |
| pt_PT         | Portuguese (Portugal) |
| ar            | Arabic        |
| he            | Hebrew        |
| nl            | Dutch         |
| da            | Danish        |
| vi            | Vietnamese    |
| ca            | Catalan       |
| hu            | Hungarian     |
| sk            | Slovak        |
| zh_TW         | Chinese (Taiwan) |
| ro            | Romanian      |

Sources: [lang/en/texts.php](), [lang/fr_CA/texts.php](), [lang/de/texts.php](), [lang/fr/texts.php](), [lang/ar/texts.php](), [lang/vi/texts.php]()

## Translation Helper Functions

Invoice Ninja uses two main helper functions for translations:

1. `trans()` - Laravel's default translation function
2. `ctrans()` - Custom translation function that takes into account the current company context

The `ctrans()` function is used extensively throughout the application, especially in models like `Activity` where context-specific translations are required.

Sources: [app/Models/Activity.php:502-504]()

## Language Selection and User Preferences

Users can select their preferred language in their profile settings. This preference is stored in the `language_id` field of the user record.

```mermaid
flowchart TD
    subgraph "User Settings"
        UserProfile["User Profile Page"]
        LanguageDropdown["Language Dropdown"]
        SaveSettings["Save Settings"]
    end

    subgraph "Database Storage"
        UserRecord["User Record"]
        LanguageIDField["language_id Field"]
    end

    subgraph "Session Management"
        UserSession["User Session"]
        LocaleInSession["Locale in Session"]
    end

    subgraph "Application Logic"
        SetLocale["Company->setLocale() Method"]
        ApplyLanguage["Apply Selected Language"]
    end

    UserProfile --> LanguageDropdown
    LanguageDropdown --> SaveSettings
    SaveSettings --> UserRecord
    UserRecord --> LanguageIDField
    
    UserSession --> LocaleInSession
    LanguageIDField --> SetLocale
    LocaleInSession --> SetLocale
    SetLocale --> ApplyLanguage
```

The `setLocale()` method on the Company model is used to apply the selected language.

Sources: [app/Http/Controllers/ActivityController.php:166]()

## Using Localization in Code

### Basic Translation Usage

To use translations in code, use the `trans()` or `ctrans()` functions with the appropriate translation key:

```php
// Using trans
$message = trans('texts.invoice');  // Returns "Invoice" in English

// Using ctrans (company-aware)
$message = ctrans('texts.invoice');  // Returns "Invoice" in the company's selected language
```

### Dynamic Values in Translations

Many translation strings include placeholders for dynamic values. For example:

```php
// Translation key: 'invoice_message'
// Translation value: 'To view your invoice for :amount, click the link below.'

$message = ctrans('texts.invoice_message', ['amount' => '$100.00']);
// Results in: "To view your invoice for $100.00, click the link below."
```

Sources: [lang/en/texts.php:243-244](), [app/Models/Activity.php:429-430]()

## Activity System Integration

The localization system is tightly integrated with the Activity logging system. When activities are recorded, they use localized strings for displaying activity messages.

```mermaid
flowchart TD
    subgraph "Activity Recording"
        Action["User Action (Create Invoice, etc.)"]
        EventListener["Event Listener"]
        CreateActivity["Create Activity Record"]
    end

    subgraph "Activity Display"
        FetchActivity["Fetch Activity"]
        ActivityString["activity_string() Method"]
        ResolveContact["resolveContact() Method"]
        MatchVar["matchVar() Method"]
    end

    subgraph "Translation System"
        TransFunction["ctrans('texts.activity_X')"]
        LangFile["Language File (e.g., en/texts.php)"]
        ActivityTranslation["Activity Message Translation"]
    end

    Action --> EventListener
    EventListener --> CreateActivity
    CreateActivity --> ActivityTypeID["activity_type_id"]
    
    FetchActivity --> ActivityString
    ActivityString --> TransFunction
    ActivityString --> MatchVar
    MatchVar --> ResolveContact
    
    TransFunction --> LangFile
    LangFile --> ActivityTranslation
    ActivityTranslation --> ActivityString
```

The `Activity` model's `activity_string()` method handles the translation of activity messages based on their `activity_type_id`. It uses the `ctrans()` function to translate the activity type into a human-readable message, and then replaces placeholders with actual values.

Sources: [app/Models/Activity.php:404-469](), [app/Http/Controllers/ActivityController.php:109-114]()

### Activity Translation Keys

Activity translations are stored in the language files with keys in the format `activity_X`, where `X` is the `activity_type_id`. For example:

```php
// In lang/en/texts.php
'activity_4' => ':user created invoice :invoice',
'activity_5' => ':user updated invoice :invoice',
'activity_6' => ':user emailed invoice :invoice for :client to :contact',
```

When an activity is displayed, the system:
1. Retrieves the appropriate translation using the activity_type_id
2. Replaces placeholders like `:user`, `:invoice`, `:client`, etc. with actual values
3. Returns a structured array of data for rendering in the UI

Sources: [lang/en/texts.php:732-740](), [app/Models/Activity.php:429-445]()

## Adding New Translations

To add support for a new language:

1. Create a new directory in `lang/` with the appropriate language code
2. Copy `texts.php` from `lang/en/` to your new language directory
3. Translate all values in the array, keeping keys unchanged
4. Update any necessary locale-specific formatting or settings

Sources: [lang/en/texts.php](), [lang/fr/texts.php]()

## Best Practices for Localization

1. **Always use translation functions** instead of hardcoding strings
2. **Keep translations consistent** across similar concepts
3. **Use placeholders** for dynamic values rather than string concatenation
4. **Consider word length variations** between languages when designing UI
5. **Test layouts with longer texts** as some languages may require more space
6. **Respect RTL languages** like Arabic and Hebrew which read from right to left

Sources: [lang/ar/texts.php:1-20](), [lang/he/texts.php:1-20]()

## Backup and Historical Internationalization

The system maintains backups of translated content when generating historical views of documents. This ensures that even when viewing archived documents, the correct translations at the time of creation are preserved.

Sources: [app/Models/Backup.php:97-112](), [app/Http/Controllers/ActivityController.php:128-138]()

## Related Systems

For information about the broader activity tracking system that uses localization extensively, see [Event System and Activity Logging](#3.4).