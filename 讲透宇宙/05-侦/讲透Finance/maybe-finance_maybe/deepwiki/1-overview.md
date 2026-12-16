<!-- source: DeepWiki mcp.deepwiki.com · repo maybe-finance/maybe · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.ruby-version](.ruby-version)
- [Dockerfile](Dockerfile)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [README.md](README.md)
- [docs/hosting/docker.md](docs/hosting/docker.md)

</details>



Maybe is an open-source personal finance application that provides comprehensive financial management capabilities including account aggregation, transaction tracking, investment monitoring, and multi-currency support. Built with Ruby on Rails, it offers both self-hosted and managed deployment options.

This document provides a technical overview of the Maybe application architecture, key features, and core functionality. It serves as an entry point for developers to understand how the system is designed and how its various components interact.

For detailed setup instructions, see [Setup and Deployment](#2).

## What is Maybe?

Maybe is an open-source personal finance application originally developed as a commercial product with over $1 million in development investment. After the commercial venture ended in 2023, the codebase was open-sourced to enable individuals to manage their finances using a sophisticated, feature-rich platform.

The application provides:

- **Multi-tenant family-based architecture** - Central organizational structure around families
- **Multi-currency support** - Powered by Synth Finance API for exchange rates
- **Financial institution integration** - Plaid API for US/EU bank connections
- **Manual data management** - CSV imports and manual entry capabilities  
- **Investment tracking** - Securities data and portfolio management
- **Self-hosting capabilities** - Complete Docker-based deployment stack

### Deployment Options

| Option | Description | Access |
|--------|-------------|---------|
| **Self-hosted** | Docker Compose deployment | Open to everyone |
| **Managed service** | Hosted by Maybe team | Alpha invites via Discord |

The self-hosted option provides complete control over your financial data, while the managed service offers convenience without infrastructure management.

Sources: [README.md:9-23](), [docs/hosting/docker.md:1-7]()
</old_str>

<old_str>
## Core Data Model and Multi-Tenancy

The data model implements a multi-tenant architecture centered around the `Family` model. Each family serves as an isolated tenant with complete ownership of their financial data, users, and configurations.

### Data Model Entity Relationships

```mermaid
erDiagram
    Family ||--o{ User : "belongs_to"
    Family ||--o{ Account : "belongs_to"
    Family ||--o{ PlaidItem : "belongs_to"
    Family ||--o{ Category : "belongs_to"
    Family ||--o{ Merchant : "belongs_to"
    Family ||--o{ Tag : "belongs_to"
    Family ||--o{ Import : "belongs_to"
    Family ||--o{ Budget : "belongs_to"
    
    Account ||--|| Accountable : "polymorphic"
    Account ||--o{ Entry : "belongs_to"
    Account ||--o{ Balance : "belongs_to"
    
    Entry ||--|| Entryable : "polymorphic"
    Entry }o--|| Category : "categorized_by"
    Entry }o--|| Merchant : "merchant"
    Entry }o--o{ Tag : "tagged_through"
    
    PlaidItem ||--o{ PlaidAccount : "has_many"
    PlaidAccount }o--|| Account : "linked_account"
    
    Accountable ||--|{ Depository : "inheritance"
    Accountable ||--|{ Investment : "inheritance"
    Accountable ||--|{ CreditCard : "inheritance"
    Accountable ||--|{ Loan : "inheritance"
    Accountable ||--|{ Property : "inheritance"
    Accountable ||--|{ OtherAsset : "inheritance"
    Accountable ||--|{ OtherLiability : "inheritance"
    
    Entryable ||--|{ Transaction : "inheritance"
    Entryable ||--|{ Valuation : "inheritance"
    Entryable ||--|{ Trade : "inheritance"
    
    Family {
        uuid id PK
        string name
        string currency
        string locale
        string timezone
        boolean data_enrichment_enabled
        datetime latest_sync_completed_at
    }
    
    Account {
        uuid id PK
        string accountable_type
        uuid accountable_id
        decimal balance
        string currency
        string classification
        boolean is_active
    }
```

### Multi-Tenant Architecture Features

| Component | Multi-Tenancy Implementation |
|-----------|------------------------------|
| **Data Isolation** | All models scope through `family_id` foreign key |
| **User Access** | Users belong to families, access scoped to family data |
| **Currency Support** | Each family can set default currency and locale |
| **Configuration** | Family-level settings for sync preferences and enrichment |
| **Data Enrichment** | Optional per-family external data enhancement |

The `Family` model serves as the root tenant entity, ensuring complete data isolation between different family units while allowing multiple users within a single family to share access to the same financial data.

Sources: [app/models/family.rb](), [app/models/account.rb](), [app/models/entry.rb]()
</old_str>
<new_str>
## System Architecture Overview

Maybe implements a Rails 7.2 application with specialized subsystems for financial data management, external integrations, and multi-tenant organization. The architecture is built around the `Family` model as the central aggregate root and tenant boundary.

### Application Infrastructure

```mermaid
graph TB
    subgraph "Application Infrastructure"
        RAILS["Rails Application<br/>Port 3000"]
        DOCKER["Docker Containers<br/>Multi-stage Build"]
        CICD["GitHub Actions<br/>CI/CD Pipeline"]
        CONFIG["Environment Config<br/>.env, database.yml"]
    end
    
    subgraph "Core Domain Models"
        FAMILY["Family<br/>Root Aggregate"]
        USER["User<br/>Authentication"]
        ACCOUNT["Account<br/>Polymorphic"]
        TRANSACTION["Transaction/Entry<br/>Financial Events"]
    end
    
    subgraph "External Integrations"
        PLAID["Plaid API<br/>Bank Connections"]
        SYNTH["Synth Finance<br/>Security Data"]
        GITHUB["GitHub API<br/>Release Notes"]
    end
    
    subgraph "User Interface"
        LAYOUT["Application Layout<br/>Navigation & Sidebar"]
        DASHBOARD["Financial Dashboard<br/>Net Worth Charts"]
        FORMS["Transaction Forms<br/>Account Management"]
    end
    
    subgraph "Background Processing"
        SIDEKIQ["Sidekiq Workers<br/>Background Jobs"]
        SYNC["Sync System<br/>Data Reconciliation"]
        IMPORT["CSV Import<br/>Data Processing"]
    end
    
    RAILS --> FAMILY
    RAILS --> USER
    FAMILY --> ACCOUNT
    FAMILY --> TRANSACTION
    USER --> FAMILY
    ACCOUNT --> TRANSACTION
    
    PLAID --> FAMILY
    SYNTH --> ACCOUNT
    GITHUB --> RAILS
    
    LAYOUT --> DASHBOARD
    DASHBOARD --> ACCOUNT
    FORMS --> TRANSACTION
    
    SIDEKIQ --> SYNC
    SYNC --> FAMILY
    IMPORT --> ACCOUNT
    
    DOCKER --> RAILS
    CICD --> DOCKER
    CONFIG --> RAILS
```

### Financial Data Management Core

```mermaid
graph TD
    subgraph "Family Domain"
        FAMILY["Family<br/>Currency, Locale"]
        USER["Users<br/>Admin/Member Roles"]
        SETTINGS["Settings<br/>Auto-sync, Preferences"]
    end
    
    subgraph "Account System"
        ACCOUNT["Account<br/>Polymorphic Base"]
        DEPOSITORY["Depository<br/>Bank Accounts"]
        INVESTMENT["Investment<br/>Brokerage"]
        PROPERTY["Property<br/>Real Estate"]
        CREDIT["Credit Card<br/>Liabilities"]
        LOAN["Loan<br/>Mortgages"]
    end
    
    subgraph "Transaction System"
        ENTRY["Entry<br/>Base Class"]
        TRANSACTION["Transaction<br/>Income/Expense"]
        TRADE["Trade<br/>Security Trading"]
        VALUATION["Valuation<br/>Balance Anchors"]
        TRANSFER["Transfer<br/>Between Accounts"]
    end
    
    subgraph "External Data"
        PLAID_ITEM["PlaidItem<br/>Bank Connection"]
        PLAID_ACCOUNT["PlaidAccount<br/>Linked Account"]
        SECURITY["Security<br/>Stocks/ETFs"]
        PROVIDER["External Providers<br/>Synth, Plaid"]
    end
    
    subgraph "Data Processing"
        SYNC_SYSTEM["Sync System<br/>Hierarchical State"]
        BALANCE_CALC["Balance Calculation<br/>LOCF, Currency Convert"]
        IMPORT_SYSTEM["Import System<br/>CSV Processing"]
    end
    
    FAMILY ||--o{ USER : "has many"
    FAMILY ||--o{ ACCOUNT : "owns"
    FAMILY ||--o{ PLAID_ITEM : "connects"
    
    ACCOUNT ||--|| DEPOSITORY : "accountable"
    ACCOUNT ||--|| INVESTMENT : "accountable"  
    ACCOUNT ||--|| PROPERTY : "accountable"
    ACCOUNT ||--|| CREDIT : "accountable"
    ACCOUNT ||--|| LOAN : "accountable"
    
    ACCOUNT ||--o{ ENTRY : "contains"
    ENTRY ||--|| TRANSACTION : "entryable"
    ENTRY ||--|| TRADE : "entryable"
    ENTRY ||--|| VALUATION : "entryable"
    
    PLAID_ITEM ||--o{ PLAID_ACCOUNT : "has many"
    PLAID_ACCOUNT ||--|| ACCOUNT : "maps to"
    
    TRADE }o--|| SECURITY : "references"
    SECURITY }o--|| PROVIDER : "data from"
    
    SYNC_SYSTEM --> FAMILY
    SYNC_SYSTEM --> PLAID_ITEM
    SYNC_SYSTEM --> ACCOUNT
    
    BALANCE_CALC --> ACCOUNT
    IMPORT_SYSTEM --> ACCOUNT
```

The system follows a domain-driven design with `Family` as the aggregate root, implementing multi-tenancy through family-scoped data access. All financial data (accounts, transactions, imports) belongs to a family, ensuring complete data isolation between tenants.

Sources: [app/models/family.rb](), [app/models/account.rb](), [app/models/entry.rb](), [app/models/plaid_item.rb](), [Gemfile:5-11](), [Gemfile.lock:409-422]()

## External Integrations and Data Flow

Maybe integrates with multiple external services for financial data aggregation, market data, and additional functionality. The provider system abstracts external API communications through a unified interface.

### External Services Integration

```mermaid
graph LR
    subgraph "External Services"
        PLAID_API["Plaid API<br/>Banking Data"]
        SYNTH_API["Synth Finance<br/>Security Prices"]
        GITHUB_API["GitHub API<br/>Release Notes"]
        SMTP["SMTP Server<br/>Email Delivery"]
    end
    
    subgraph "Application Core"
        RAILS_APP["Rails Application<br/>Business Logic"]
        POSTGRES["PostgreSQL<br/>Primary Database"]
        REDIS["Redis<br/>Cache & Jobs"]
        SIDEKIQ["Sidekiq<br/>Background Workers"]
    end
    
    subgraph "Provider Layer"
        PLAID_PROVIDER["Provider::Plaid<br/>API Client"]
        SYNTH_PROVIDER["Provider::Synth<br/>API Client"]
        GITHUB_PROVIDER["Provider::Github<br/>API Client"]
    end
    
    subgraph "Data Processing"
        WEBHOOK_PROCESSOR["Webhook Processor<br/>Plaid Events"]
        SYNC_JOBS["Sync Jobs<br/>Data Reconciliation"]
        IMPORT_JOBS["Import Jobs<br/>CSV Processing"]
        SECURITY_JOBS["Security Jobs<br/>Price Updates"]
    end
    
    PLAID_API <--> PLAID_PROVIDER
    SYNTH_API <--> SYNTH_PROVIDER
    GITHUB_API <--> GITHUB_PROVIDER
    
    PLAID_PROVIDER --> RAILS_APP
    SYNTH_PROVIDER --> RAILS_APP
    GITHUB_PROVIDER --> RAILS_APP
    
    RAILS_APP --> POSTGRES
    RAILS_APP --> REDIS
    REDIS --> SIDEKIQ
    
    PLAID_API --> WEBHOOK_PROCESSOR
    WEBHOOK_PROCESSOR --> SYNC_JOBS
    SIDEKIQ --> SYNC_JOBS
    SIDEKIQ --> IMPORT_JOBS
    SIDEKIQ --> SECURITY_JOBS
    
    SYNC_JOBS --> POSTGRES
    IMPORT_JOBS --> POSTGRES
    SECURITY_JOBS --> POSTGRES
    
    RAILS_APP --> SMTP
```

### Multi-Currency and Financial Data Management

The application provides comprehensive multi-currency support and financial data processing through several integrated systems:

| System Component | Implementation |
|------------------|----------------|
| **Provider System** | `app/models/providers/` - Abstracted API clients |
| **Sync System** | `app/models/sync/` - Hierarchical sync state management |
| **Exchange Rates** | Synth Finance API integration for real-time rates |
| **Security Pricing** | Automated security price updates via background jobs |
| **Balance Calculation** | LOCF (Last Observation Carried Forward) algorithm |
| **Currency Conversion** | Family-level default currency with account-level overrides |

### Plaid Integration Architecture

```mermaid
sequenceDiagram
    participant User
    participant PlaidController["PlaidController"]
    participant PlaidService["PlaidService"]
    participant PlaidAPI["Plaid API"]
    participant SyncWorker["SyncWorker"]
    participant Family["Family Model"]
    
    User->>PlaidController: "Connect Bank"
    PlaidController->>PlaidService: "create_link_token"
    PlaidService->>PlaidAPI: "LinkTokenCreate"
    PlaidAPI->>User: "Plaid Link UI"
    User->>PlaidAPI: "Bank Auth"
    PlaidAPI->>PlaidController: "public_token"
    PlaidController->>PlaidService: "exchange_public_token"
    PlaidService->>PlaidAPI: "ItemPublicTokenExchange"
    PlaidAPI->>PlaidService: "access_token"
    PlaidService->>Family: "Create PlaidItem"
    PlaidController->>SyncWorker: "perform_async"
    
    loop "Periodic Sync"
        SyncWorker->>PlaidAPI: "AccountsGet"
        PlaidAPI->>SyncWorker: "accounts[]"
        SyncWorker->>Family: "Update Account models"
        SyncWorker->>PlaidAPI: "TransactionsGet"
        PlaidAPI->>SyncWorker: "transactions[]"
        SyncWorker->>Family: "Create Entry models"
    end
```

The integration uses the `PlaidItem` model as the connection entity, mapping Plaid accounts to polymorphic `Account` models (Depository, Investment, Credit, etc.) and Plaid transactions to `Entry` models with polymorphic `entryable` associations.

Sources: [app/models/plaid_item.rb](), [app/controllers/plaid_controller.rb](), [app/services/plaid_service.rb](), [app/workers/sync_worker.rb](), [app/models/providers/]()

## Deployment and Infrastructure

Maybe supports multiple deployment scenarios with Docker as the primary self-hosting mechanism and a managed service option for hosted deployments.

### Self-Hosting with Docker

```mermaid
graph TB
    subgraph "Development"
        DEV_CONTAINER[".devcontainer<br/>Development Setup"]
        LOCAL_DB["Local PostgreSQL<br/>Development Data"]
        LOCAL_REDIS["Local Redis<br/>Cache & Jobs"]
    end
    
    subgraph "CI/CD Pipeline"
        GITHUB_ACTIONS["GitHub Actions<br/>Automated Testing"]
        SECURITY_SCAN["Security Scanning<br/>Ruby & JS"]
        CODE_QUALITY["Code Quality<br/>Linting & Tests"]
        DOCKER_BUILD["Docker Build<br/>Multi-stage"]
    end
    
    subgraph "Production Deployment"
        DOCKER_COMPOSE["Docker Compose<br/>compose.yml"]
        WEB_SERVICE["Web Service<br/>Puma Server"]
        WORKER_SERVICE["Worker Service<br/>Sidekiq"]
        POSTGRES_SERVICE["PostgreSQL<br/>Database"]
        REDIS_SERVICE["Redis<br/>Cache & Jobs"]
    end
    
    subgraph "Configuration Management"
        ENV_TEMPLATE[".env.local.example<br/>Environment Template"]
        DOCKER_ENTRYPOINT["bin/docker-entrypoint<br/>Container Init"]
        DATABASE_YML["config/database.yml<br/>DB Configuration"]
    end
    
    DEV_CONTAINER --> GITHUB_ACTIONS
    GITHUB_ACTIONS --> SECURITY_SCAN
    GITHUB_ACTIONS --> CODE_QUALITY
    GITHUB_ACTIONS --> DOCKER_BUILD
    
    DOCKER_BUILD --> DOCKER_COMPOSE
    DOCKER_COMPOSE --> WEB_SERVICE
    DOCKER_COMPOSE --> WORKER_SERVICE
    DOCKER_COMPOSE --> POSTGRES_SERVICE
    DOCKER_COMPOSE --> REDIS_SERVICE
    
    ENV_TEMPLATE --> DOCKER_ENTRYPOINT
    DOCKER_ENTRYPOINT --> WEB_SERVICE
    DATABASE_YML --> POSTGRES_SERVICE
```

### Deployment Configuration Files

| File | Purpose | Location |
|------|---------|----------|
| `Dockerfile` | Multi-stage production build | [Dockerfile:1-67]() |
| `compose.example.yml` | Docker Compose template | Referenced in [docs/hosting/docker.md:41-43]() |
| `.devcontainer/Dockerfile` | Development container setup | [.devcontainer/Dockerfile:1-27]() |
| `bin/docker-entrypoint` | Container initialization script | Referenced in [Dockerfile:62]() |
| `.env.local.example` | Environment variable template | Referenced in [README.md:65]() |

### Deployment Options

**Self-Hosted Deployment**
- Complete data sovereignty and privacy control
- Docker Compose orchestration with PostgreSQL and Redis
- Configurable through environment variables
- Support for external API integrations (Plaid, Synth)

**Managed Service**
- Hosted by Maybe Finance team
- Access through Discord community invitations
- Shared infrastructure with managed updates
- Same feature set as self-hosted version

### Monitoring and Observability

The application includes comprehensive monitoring through multiple integrated services:

```mermaid
graph LR
    subgraph "Application Monitoring"
        APP["Rails Application"]
        SENTRY["Sentry Error Tracking"]
        SKYLIGHT["Skylight Performance"]
        LOGTAIL["Logtail Logging"]
    end
    
    subgraph "Development Tools"
        RACK_PROFILER["Rack Mini Profiler"]
        VERNIER["Vernier Profiler"]
        STACKPROF["Stackprof"]
        BENCHMARKS["Derailed Benchmarks"]
    end
    
    APP --> SENTRY
    APP --> SKYLIGHT
    APP --> LOGTAIL
    APP --> RACK_PROFILER
    
    RACK_PROFILER --> VERNIER
    VERNIER --> STACKPROF
    STACKPROF --> BENCHMARKS
```

Sources: [Dockerfile:1-67](), [.devcontainer/Dockerfile:1-27](), [docs/hosting/docker.md:1-195](), [README.md:25-30](), [Gemfile:38-44]()

## Technology Stack

Maybe Finance is built on the following core technologies:

| Component | Technology |
|-----------|------------|
| Backend Framework | Ruby on Rails 7.2 |
| Ruby Version | 3.4.1 |
| Database | PostgreSQL |
| Caching/Job Queue | Redis |
| Background Jobs | Sidekiq |
| Frontend | Hotwire (Stimulus, Turbo) |
| CSS Framework | Tailwind CSS |
| Deployment | Docker |

The application also uses several gems for specific functionality:

- `plaid` - Plaid API integration
- `ruby-openai` - OpenAI API integration
- `activerecord-import` - Bulk data import
- `sidekiq` - Background job processing
- `pagy` - Pagination
- `logtail-rails`, `sentry-rails` - Logging and error tracking

Sources: [Gemfile:1-92](), [Gemfile.lock:597-598]()

---

