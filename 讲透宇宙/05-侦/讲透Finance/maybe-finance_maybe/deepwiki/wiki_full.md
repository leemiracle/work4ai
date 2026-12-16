# Page: Overview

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

# Page: Setup and Deployment

# Setup and Deployment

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



This document provides an overview of the different deployment scenarios available for the Maybe finance application and guides you through choosing the appropriate setup method for your needs. It covers self-hosting options, development environment setup, and production deployment strategies.

For detailed development environment setup instructions, see [Development Environment](#2.1). For production Docker deployment and CI/CD pipeline details, see [Docker and Production Deployment](#2.2). For comprehensive configuration and environment variable management, see [Configuration and Environment Variables](#2.3).

## Deployment Options Overview

Maybe offers multiple deployment paths depending on your use case and technical requirements:

| Deployment Method | Use Case | Complexity | Cost |
|------------------|----------|------------|------|
| **Managed Hosting** | End users wanting hosted solution | Low | Subscription fee |
| **Self-hosting with Docker** | Users wanting control over their data | Medium | Infrastructure costs |
| **Development Setup** | Contributors and developers | High | Development time |

### Managed Hosting (Alpha)

The easiest way to use Maybe is through the managed hosting option, currently in alpha. Users can request access through the Discord community and receive a fully managed instance without any technical setup required.

Sources: [README.md:25-30]()

### Self-hosting with Docker

Self-hosting allows complete control over your financial data and infrastructure. The recommended approach uses Docker Compose with the official container images published to GitHub Container Registry (GHCR).

The application supports two primary container image tags:
- `ghcr.io/maybe-finance/maybe:latest` - Latest development builds
- `ghcr.io/maybe-finance/maybe:stable` - Latest stable releases

Sources: [docs/hosting/docker.md:140-149](), [README.md:30-31]()

## Deployment Architecture

### Container Architecture Overview

```mermaid
graph TB
    subgraph "Docker Deployment"
        COMPOSE["docker-compose.yml<br/>Orchestration"]
        WEB["Web Container<br/>Rails Application"]
        WORKER["Worker Container<br/>Sidekiq Background Jobs"]
        POSTGRES["PostgreSQL Container<br/>Primary Database"]
        REDIS["Redis Container<br/>Cache & Job Queue"]
    end
    
    subgraph "External Dependencies"
        GHCR["GitHub Container Registry<br/>ghcr.io/maybe-finance/maybe"]
        VOLUMES["Docker Volumes<br/>Data Persistence"]
    end
    
    subgraph "Application Runtime"
        RAILS["Rails Application<br/>Port 3000"]
        SIDEKIQ["Sidekiq Workers<br/>Background Processing"]
        DATABASE["PostgreSQL Database<br/>maybe_production"]
    end
    
    COMPOSE --> WEB
    COMPOSE --> WORKER
    COMPOSE --> POSTGRES
    COMPOSE --> REDIS
    
    GHCR --> WEB
    GHCR --> WORKER
    
    WEB --> RAILS
    WORKER --> SIDEKIQ
    POSTGRES --> DATABASE
    
    VOLUMES --> POSTGRES
    REDIS --> SIDEKIQ
    DATABASE --> RAILS
```

Sources: [docs/hosting/docker.md:141-144](), [Dockerfile:1-67]()

### Development vs Production Environments

```mermaid
graph LR
    subgraph "Development Environment"
        DEV_CONTAINER[".devcontainer/Dockerfile<br/>VS Code Dev Container"]
        LOCAL_SETUP["bin/setup<br/>Local Development"]
        DEV_DB["Local PostgreSQL<br/>Development Database"]
        LIVE_RELOAD["hotwire-livereload<br/>Hot Reloading"]
    end
    
    subgraph "Production Environment"
        PROD_DOCKERFILE["Dockerfile<br/>Multi-stage Build"]
        PROD_IMAGE["Production Image<br/>Ruby 3.4.4 Slim"]
        PROD_DB["PostgreSQL Container<br/>Persistent Storage"]
        ENTRYPOINT["docker-entrypoint<br/>Database Migration"]
    end
    
    subgraph "CI/CD Pipeline"
        GITHUB_ACTIONS["GitHub Actions<br/>Automated Testing"]
        GHCR_PUSH["Container Registry<br/>Image Publishing"]
    end
    
    DEV_CONTAINER --> LOCAL_SETUP
    LOCAL_SETUP --> DEV_DB
    DEV_DB --> LIVE_RELOAD
    
    PROD_DOCKERFILE --> PROD_IMAGE
    PROD_IMAGE --> ENTRYPOINT
    ENTRYPOINT --> PROD_DB
    
    GITHUB_ACTIONS --> GHCR_PUSH
    GHCR_PUSH --> PROD_IMAGE
```

Sources: [.devcontainer/Dockerfile:1-27](), [Dockerfile:1-67](), [README.md:49-94]()

## Core Dependencies and Runtime Requirements

The application has specific version requirements and dependencies that must be satisfied across all deployment scenarios:

### Ruby Runtime
- **Ruby Version**: 3.4.4 (specified in [.ruby-version:1]())
- **Rails Framework**: 7.2.2 ([Gemfile:6]())

### Database Requirements
- **PostgreSQL**: Version >9.3 (latest stable recommended)
- **Redis**: Version 5.4+ for caching and background jobs

### Container Runtime
- **Base Image**: `ruby:3.4.4-slim` for production builds
- **System Packages**: postgresql-client, libvips, curl, libyaml-0-2
- **Build Dependencies**: build-essential, libpq-dev, git, pkg-config

Sources: [Dockerfile:4-12](), [Gemfile:9-10](), [README.md:58-59]()

## Environment Configuration

### Production Environment Variables

The application requires several environment variables for proper operation:

| Variable | Purpose | Required | Default |
|----------|---------|----------|---------|
| `SECRET_KEY_BASE` | Rails application secret | Yes | None |
| `POSTGRES_PASSWORD` | Database authentication | Yes | None |
| `RAILS_ENV` | Application environment | No | "production" |
| `BUNDLE_DEPLOYMENT` | Bundler deployment mode | No | "1" |

### Security Configuration

For production deployments, proper secret management is critical:

```bash
# Generate secure secret key
openssl rand -hex 64

# Alternative without openssl
head -c 64 /dev/urandom | od -An -tx1 | tr -d ' \n'
```

Sources: [docs/hosting/docker.md:70-82](), [Dockerfile:14-20]()

## Application Bootstrap Process

### Docker Container Initialization

```mermaid
sequenceDiagram
    participant User
    participant Docker as "Docker Compose"
    participant Web as "Web Container"
    participant DB as "PostgreSQL"
    participant Entry as "docker-entrypoint"
    
    User->>Docker: docker compose up
    Docker->>DB: Start PostgreSQL container
    Docker->>Web: Start web container
    Web->>Entry: Execute entrypoint script
    Entry->>DB: Run database migrations
    Entry->>Web: Start Rails application
    Web->>User: Application ready (port 3000)
```

The container initialization process follows these steps:

1. **Image Pull**: Download latest image from GHCR
2. **Database Startup**: Initialize PostgreSQL with persistent volume
3. **Migration Execution**: Run pending database migrations via `docker-entrypoint`
4. **Application Launch**: Start Rails server on port 3000
5. **Background Workers**: Initialize Sidekiq for background job processing

Sources: [Dockerfile:61-66](), [docs/hosting/docker.md:97-109]()

### Development Bootstrap Process

For local development, the setup process uses Rails conventions:

```bash
# Standard Rails setup sequence
bin/setup          # Install dependencies, setup database
bin/dev           # Start development server with live reload
rake demo_data:default  # Optional: Load demonstration data
```

The `bin/setup` script handles:
- Bundle installation from [Gemfile:1-117]()
- Database creation and migration
- Seed data loading
- Asset precompilation for development

Sources: [README.md:61-71]()

## Update and Maintenance Procedures

### Self-hosted Instance Updates

Self-hosted deployments require manual updates using Docker Compose:

```bash
# Navigate to deployment directory
cd ~/docker-apps/maybe

# Pull latest image and restart services
docker compose pull
docker compose build
docker compose up --no-deps -d web worker
```

### Version Pinning

Users can pin their deployment to specific versions by modifying the image tag in `compose.yml`:

```yaml
# Pin to stable releases
image: ghcr.io/maybe-finance/maybe:stable

# Pin to specific version
image: ghcr.io/maybe-finance/maybe:v1.0.0
```

Sources: [docs/hosting/docker.md:154-175]()

## Common Deployment Issues

### Database Connection Problems

The most common issue for first-time deployments is database connection errors, typically caused by:

1. **Existing Volume Conflicts**: Previous PostgreSQL data with different credentials
2. **Environment Variable Mismatch**: Incorrect `POSTGRES_PASSWORD` configuration
3. **Network Connectivity**: Docker network isolation issues

**Resolution**: Reset the database volume and restart:

```bash
docker compose down
docker volume rm maybe_postgres-data
docker compose up
```

### Port Conflicts

The application expects port 3000 to be available. Conflicts can be resolved by:
- Stopping other services using port 3000
- Modifying the port mapping in `compose.yml`
- Using reverse proxy for multiple applications

Sources: [docs/hosting/docker.md:178-194]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [README.md](README.md)
- [app/models/provider/github.rb](app/models/provider/github.rb)
- [app/views/categories/_badge.html.erb](app/views/categories/_badge.html.erb)
- [app/views/impersonation_sessions/_approval_bar.html.erb](app/views/impersonation_sessions/_approval_bar.html.erb)
- [app/views/impersonation_sessions/_super_admin_bar.html.erb](app/views/impersonation_sessions/_super_admin_bar.html.erb)
- [config/database.yml](config/database.yml)
- [config/locales/views/categories/en.yml](config/locales/views/categories/en.yml)
- [docs/hosting/docker.md](docs/hosting/docker.md)
- [test/controllers/sessions_controller_test.rb](test/controllers/sessions_controller_test.rb)
- [test/vcr_cassettes/git_repository_provider/fetch_latest_release_notes.yml](test/vcr_cassettes/git_repository_provider/fetch_latest_release_notes.yml)

</details>



This document provides detailed instructions for setting up the local development environment for the Maybe Finance application. The recommended approach uses VS Code dev containers with Docker Compose to provide a consistent, isolated development environment. An alternative native setup is also provided for developers who prefer direct installation.

## Development Architecture Overview

Maybe Finance uses a containerized development architecture with Docker Compose orchestrating multiple services. The following diagram shows the container-based development environment:

```mermaid
flowchart TD
    subgraph "Host System"
        VSCode["VS Code with Remote-Containers"]
        DevcontainerJson[".devcontainer/devcontainer.json"]
        DockerComposeYml[".devcontainer/docker-compose.yml"]
    end

    subgraph "Docker Environment"
        AppContainer["app service\n(Rails + Ruby 3.4.1)"]
        WorkerContainer["worker service\n(bundle exec sidekiq)"]
        DBContainer["db service\n(postgres:latest)"]
        RedisContainer["redis service\n(redis:latest)"]
    end

    subgraph "Persistent Volumes"
        PostgresData["postgres-data"]
        RedisData["redis-data"]  
        BundleCache["bundle_cache"]
    end

    VSCode -->|"reads config"| DevcontainerJson
    DevcontainerJson -->|"references"| DockerComposeYml
    DockerComposeYml -->|"defines services"| AppContainer
    DockerComposeYml -->|"defines services"| WorkerContainer
    DockerComposeYml -->|"defines services"| DBContainer
    DockerComposeYml -->|"defines services"| RedisContainer
    
    AppContainer -->|"connects to"| DBContainer
    AppContainer -->|"connects to"| RedisContainer
    WorkerContainer -->|"connects to"| DBContainer
    WorkerContainer -->|"connects to"| RedisContainer
    
    DBContainer -->|"mounts"| PostgresData
    RedisContainer -->|"mounts"| RedisData
    AppContainer -->|"mounts"| BundleCache
    WorkerContainer -->|"mounts"| BundleCache
```

Sources: [.devcontainer/devcontainer.json:1-22](), [.devcontainer/docker-compose.yml:1-68]()

## Requirements

The development environment setup depends on your chosen approach:

### For Dev Container Setup (Recommended)
| Requirement | Version | Notes |
|-------------|---------|-------|
| Docker Desktop | Latest stable | Required for container orchestration |
| VS Code | Latest stable | With Remote-Containers extension |
| Remote-Containers Extension | Latest | For VS Code dev container support |

### For Native Setup (Alternative)
| Requirement | Version | Notes |
|-------------|---------|-------|
| Ruby | 3.4.1 | Specified in `.ruby-version` |
| PostgreSQL | >9.3 (latest recommended) | Required for database |
| Node.js | Latest stable | For frontend assets |
| Redis | Latest stable | For caching and background jobs |

Sources: [README.md:48-51](), [README.md:94](), [.devcontainer/devcontainer.json:1-22]()

## Development Container Setup (Recommended)

The dev container provides a fully configured development environment with all dependencies pre-installed. This approach ensures consistency across different development machines and eliminates environment-specific issues.

### Container Architecture

The dev container setup uses Docker Compose to orchestrate multiple services defined in `.devcontainer/docker-compose.yml`:

```mermaid
flowchart LR
    subgraph "Service Configuration"
        AppService["app service"]
        WorkerService["worker service"] 
        DBService["db service"]
        RedisService["redis service"]
    end
    
    subgraph "Environment Variables"
        DBEnv["db_env:\nPOSTGRES_USER=postgres\nPOSTGRES_DB=postgres\nPOSTGRES_PASSWORD=postgres"]
        RailsEnv["rails_env:\nDB_HOST=db\nREDIS_URL=redis://redis:6379/1\nBUNDLE_PATH=/bundle"]
    end
    
    subgraph "Port Mappings"
        Port3000["3000:3000 (Rails)"]
        Port6379["6379:6379 (Redis)"]
        Port5432["5432:5432 (PostgreSQL)"]
    end
    
    AppService -->|"uses"| RailsEnv
    WorkerService -->|"uses"| RailsEnv
    DBService -->|"uses"| DBEnv
    RedisService -->|"exposes"| Port6379
    AppService -->|"exposes"| Port3000
    DBService -->|"exposes"| Port5432
```

Sources: [.devcontainer/docker-compose.yml:1-13](), [.devcontainer/docker-compose.yml:29-30](), [.devcontainer/docker-compose.yml:24-25]()

### Setup Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/maybe-finance/maybe.git
   cd maybe
   ```

2. **Open in VS Code:**
   ```bash
   code .
   ```

3. **Start dev container:**
   - VS Code will detect the `.devcontainer/devcontainer.json` configuration
   - Click "Reopen in Container" when prompted
   - Wait for the container to build and start

4. **Initialize the application:**
   ```bash
   # The postCreateCommand runs automatically: bundle install && npm install
   bin/setup
   bin/dev
   ```

5. **Access the application:**
   - Open http://localhost:3000 in your browser
   - Use demo credentials: `user@maybe.local` / `password`

Sources: [.devcontainer/devcontainer.json:13](), [README.md:53-66]()

## Environment Configuration

Both development approaches use the same underlying configuration system based on environment variables and Rails configuration files.

### Database Configuration Mapping

The `config/database.yml` file maps environment variables to database connections:

```mermaid
flowchart LR
    subgraph "Environment Variables"
        DBHost["DB_HOST"]
        DBPort["DB_PORT"] 
        PostgresUser["POSTGRES_USER"]
        PostgresPassword["POSTGRES_PASSWORD"]
        PostgresDB["POSTGRES_DB"]
    end
    
    subgraph "config/database.yml"
        DefaultConfig["default: &default\nadapter: postgresql\nencoding: unicode"]
        DevConfig["development:\n<<: *default\ndatabase: maybe_development"]
        TestConfig["test:\n<<: *default\ndatabase: maybe_test"]
    end
    
    DBHost -->|"host:"| DefaultConfig
    DBPort -->|"port:"| DefaultConfig
    PostgresUser -->|"user:"| DefaultConfig
    PostgresPassword -->|"password:"| DefaultConfig
    PostgresDB -->|"database:"| DevConfig
```

Sources: [config/database.yml:1-21]()

### Container vs Native Environment Variables

| Variable | Container Value | Native Value | Purpose |
|----------|----------------|--------------|---------|
| `DB_HOST` | `db` | `127.0.0.1` | PostgreSQL hostname |
| `DB_PORT` | `5432` | `5432` | PostgreSQL port |
| `POSTGRES_USER` | `postgres` | System user | Database username |
| `POSTGRES_PASSWORD` | `postgres` | System password | Database password |
| `REDIS_URL` | `redis://redis:6379/1` | Default | Redis connection |
| `BUNDLE_PATH` | `/bundle` | Local path | Gem installation path |

Sources: [.devcontainer/docker-compose.yml:6-12](), [config/database.yml:5-8]()

### Multi-Currency Support Configuration

For multi-currency functionality, configure the Synth Finance API:

1. Sign up for an API key at [Synth](https://synthfinance.com)
2. Add to your environment configuration:
   ```bash
   # For native setup: add to .env.local
   # For containers: add to .devcontainer/docker-compose.yml environment
   SYNTH_API_KEY=your_api_key_here
   ```

Sources: [README.md:81-87]()

## Development Workflow and Commands

### Common Development Commands

| Command | Purpose | Environment |
|---------|---------|-------------|
| `bin/setup` | Initialize database and dependencies | Both |
| `bin/dev` | Start Rails server and Sidekiq worker | Both |
| `bin/rails console` | Access Rails console | Both |
| `bin/rails db:reset` | Reset database to clean state | Both |
| `rake demo_data:reset` | Load sample data for testing | Both |
| `docker compose up` | Start dev container services | Container only |
| `docker compose down` | Stop dev container services | Container only |

Sources: [README.md:62-70]()

### VS Code Dev Container Extensions

The dev container automatically installs helpful VS Code extensions:

```mermaid
flowchart TD
    subgraph "devcontainer.json"
        ExtensionConfig["customizations.vscode.extensions"]
    end
    
    subgraph "Installed Extensions"
        Biome["biomejs.biome\n(Code formatting)"]
        EditorConfig["EditorConfig.EditorConfig\n(Editor configuration)"]
    end
    
    ExtensionConfig -->|"installs"| Biome
    ExtensionConfig -->|"installs"| EditorConfig
```

Sources: [.devcontainer/devcontainer.json:14-21]()

## Native Development Setup (Alternative)

For developers who prefer a native setup without containers, follow these steps:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Repo as "Local Repository"
    participant Setup as "bin/setup"
    participant Rails as "bin/dev"
    participant Demo as "demo_data:reset"
    
    Dev->>Repo: "git clone + cd maybe"
    Dev->>Repo: "cp .env.local.example .env.local"
    Dev->>Setup: "bundle install + db:setup"
    Setup-->>Dev: "Dependencies installed"
    Dev->>Rails: "Starts Rails server + Sidekiq"
    Rails-->>Dev: "http://localhost:3000 available"
    Dev->>Demo: "rake demo_data:reset"
    Demo-->>Dev: "Sample data loaded"
```

Sources: [README.md:53-66]()

### Native Setup Steps

1. **Clone and configure:**
   ```bash
   git clone https://github.com/maybe-finance/maybe.git
   cd maybe
   cp .env.local.example .env.local
   ```

2. **Install dependencies and setup:**
   ```bash
   bin/setup
   ```

3. **Start the development server:**
   ```bash
   bin/dev
   ```

4. **Load demo data (optional):**
   ```bash
   rake demo_data:reset
   ```

5. **Access the application:**
   - Open http://localhost:3000
   - Login with `user@maybe.local` / `password`

Sources: [README.md:53-71]()

## Container Service Dependencies

The dev container orchestrates multiple services that work together to provide a complete development environment:

```mermaid
flowchart TD
    subgraph "Docker Compose Services"
        AppSvc["app\n(Rails application)"]
        WorkerSvc["worker\n(bundle exec sidekiq)"]
        RedisSvc["redis\n(redis:latest)"]
        DBSvc["db\n(postgres:latest)"]
    end
    
    subgraph "Service Dependencies"
        AppDeps["app.depends_on:\n- db\n- redis"]
        WorkerDeps["worker.depends_on:\n- redis"]
    end
    
    subgraph "Shared Volumes"
        WorkspaceVol["..:/workspace:cached"]
        BundleCacheVol["bundle_cache:/bundle"]
    end
    
    AppSvc -->|"connects to"| DBSvc
    AppSvc -->|"connects to"| RedisSvc
    WorkerSvc -->|"connects to"| RedisSvc
    AppDeps -->|"defines"| AppSvc
    WorkerDeps -->|"defines"| WorkerSvc
    
    AppSvc -->|"mounts"| WorkspaceVol
    AppSvc -->|"mounts"| BundleCacheVol
    WorkerSvc -->|"mounts"| BundleCacheVol
```

Sources: [.devcontainer/docker-compose.yml:32-34](), [.devcontainer/docker-compose.yml:44-45](), [.devcontainer/docker-compose.yml:20-22]()

## Troubleshooting

### Database Connection Issues

If you encounter database connection errors:
- Ensure PostgreSQL is running
- Verify your database credentials in `.env.local`
- Check that the database exists (`bin/rails db:create`)

### Redis Connection Issues

If Sidekiq or caching features don't work:
- Ensure Redis is running
- Check your Redis connection settings

### Missing Dependencies

If you encounter missing gem errors:
- Run `bundle install` to install Ruby dependencies
- If using dev containers, ensure the container was built with the correct Dockerfile

Sources: [README.md:81-86]()

---

# Page: Docker and Production Deployment

# Docker and Production Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.ruby-version](.ruby-version)
- [Dockerfile](Dockerfile)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [config/initializers/version.rb](config/initializers/version.rb)
- [db/migrate/20240206031739_replace_money_field.rb](db/migrate/20240206031739_replace_money_field.rb)
- [db/migrate/20240209174912_redo_money_storage.rb](db/migrate/20240209174912_redo_money_storage.rb)

</details>



This document covers the Docker-based deployment architecture for the Maybe personal finance application, including production Docker images, self-hosting with Docker Compose, and the CI/CD pipeline for image publishing. For local development environment setup, see [Development Environment](#2.1). For detailed environment configuration, see [Configuration and Environment Variables](#2.3).

## Docker Architecture Overview

The Maybe application uses a multi-stage Docker build process to create optimized production images. The architecture supports both self-hosting through Docker Compose and managed hosting through container orchestration platforms.

### Production Docker Image Architecture

```mermaid
graph TB
    subgraph "Multi-Stage Docker Build"
        BASE["base"<br/>"Ruby 3.4.4 slim + system deps"]
        BUILD["build"<br/>"Compile gems & assets"]
        FINAL["final"<br/>"Runtime-only image"]
    end
    
    subgraph "Build Inputs"
        DOCKERFILE["Dockerfile"]
        GEMFILE["Gemfile & Gemfile.lock"]
        RUBY_VERSION[".ruby-version"]
        SOURCE_CODE["Application Source"]
    end
    
    subgraph "Build Outputs"
        GHCR_IMAGE["ghcr.io/maybe-finance/maybe"]
        MULTI_ARCH["linux/amd64<br/>linux/arm64"]
    end
    
    subgraph "Runtime Components"
        PUMA["Puma Web Server"]
        RAILS_APP["Rails Application"]
        SIDEKIQ_WORKER["Sidekiq Workers"]
        ENTRYPOINT["bin/docker-entrypoint"]
    end
    
    DOCKERFILE --> BASE
    RUBY_VERSION --> BASE
    GEMFILE --> BUILD
    SOURCE_CODE --> BUILD
    BASE --> BUILD
    BUILD --> FINAL
    
    FINAL --> GHCR_IMAGE
    GHCR_IMAGE --> MULTI_ARCH
    
    FINAL --> PUMA
    FINAL --> RAILS_APP
    FINAL --> SIDEKIQ_WORKER
    FINAL --> ENTRYPOINT
```

Sources: [Dockerfile:1-67](), [.ruby-version:1-2](), [Gemfile:1-117]()

The Docker build process uses three distinct stages to optimize the final image size and security:

| Stage | Purpose | Key Components |
|-------|---------|----------------|
| `base` | System dependencies and runtime environment | Ruby 3.4.4, PostgreSQL client, libvips, production environment variables |
| `build` | Compilation and asset generation | Build tools, gem installation, asset precompilation, bootsnap precompilation |
| `final` | Production runtime | Compiled artifacts, non-root user, minimal attack surface |

### Self-Hosting Docker Compose Architecture

```mermaid
graph TB
    subgraph "Docker Compose Services"
        WEB["web"<br/>"maybe app container"]
        WORKER["worker"<br/>"sidekiq background jobs"]
        POSTGRES_SVC["postgres"<br/>"PostgreSQL database"]
        REDIS_SVC["redis"<br/>"Cache & job queue"]
    end
    
    subgraph "Persistent Storage"
        PG_VOLUME["postgres-data volume"]
        REDIS_VOLUME["redis-data volume"]
    end
    
    subgraph "Configuration"
        COMPOSE_YML["compose.yml"]
        ENV_FILE[".env file"]
        SECRET_KEY_BASE["SECRET_KEY_BASE"]
        POSTGRES_PASSWORD["POSTGRES_PASSWORD"]
    end
    
    subgraph "Network Access"
        LOCALHOST_3000["localhost:3000"]
        DOCKER_NETWORK["maybe_default network"]
    end
    
    COMPOSE_YML --> WEB
    COMPOSE_YML --> WORKER
    COMPOSE_YML --> POSTGRES_SVC
    COMPOSE_YML --> REDIS_SVC
    
    ENV_FILE --> SECRET_KEY_BASE
    ENV_FILE --> POSTGRES_PASSWORD
    
    SECRET_KEY_BASE --> WEB
    SECRET_KEY_BASE --> WORKER
    POSTGRES_PASSWORD --> POSTGRES_SVC
    
    POSTGRES_SVC --> PG_VOLUME
    REDIS_SVC --> REDIS_VOLUME
    
    WEB --> POSTGRES_SVC
    WEB --> REDIS_SVC
    WORKER --> POSTGRES_SVC
    WORKER --> REDIS_SVC
    
    WEB --> LOCALHOST_3000
    DOCKER_NETWORK --> WEB
    DOCKER_NETWORK --> WORKER
    DOCKER_NETWORK --> POSTGRES_SVC
    DOCKER_NETWORK --> REDIS_SVC
```

Sources: [docs/hosting/docker.md:36-50](), [docs/hosting/docker.md:140-149]()

## Production Docker Image Build Process

The production Docker image is built using a carefully orchestrated multi-stage process that optimizes for both security and performance.

### Build Stage Configuration

The build process is defined in the main `Dockerfile` with the following key characteristics:

- **Base Image**: `ruby:3.4.4-slim` for minimal attack surface
- **Build Context**: Full application source code and dependencies
- **Security**: Non-root user execution (`rails:rails` with UID/GID 1000)
- **Optimization**: Multi-stage build to exclude development dependencies

Key build arguments and environment variables:

| Variable | Purpose | Stage |
|----------|---------|-------|
| `RUBY_VERSION` | Ruby version specification | base |
| `BUILD_COMMIT_SHA` | Git commit identifier for versioning | base |
| `RAILS_ENV=production` | Rails environment configuration | base |
| `BUNDLE_DEPLOYMENT=1` | Production bundle deployment | base |
| `BUNDLE_WITHOUT=development` | Exclude development gems | base |

### Asset Compilation and Optimization

The build stage performs several optimization steps:

1. **Gem Installation**: [Dockerfile:28-30]()
2. **Bootsnap Precompilation**: [Dockerfile:34](), [Dockerfile:40]()
3. **Asset Precompilation**: [Dockerfile:43]() using `SECRET_KEY_BASE_DUMMY=1`
4. **Bundle Cleanup**: [Dockerfile:32]() removes cache and git repositories

Sources: [Dockerfile:14-43]()

## CI/CD Pipeline and Image Publishing

The application uses GitHub Actions for automated Docker image building and publishing to GitHub Container Registry (GHCR).

### Publish Workflow Architecture

```mermaid
graph TD
    subgraph "Trigger Events"
        MANUAL_DISPATCH["workflow_dispatch"]
        TAG_PUSH["push: tags v*"]
        MAIN_PUSH["push: main branch"]
    end
    
    subgraph "CI Pipeline"
        CI_JOB["ci job"]
        SECURITY_SCAN["Security scanning"]
        CODE_LINT["Code linting"]
        TESTS["Test execution"]
    end
    
    subgraph "Build Process"
        CHECKOUT["actions/checkout@v4"]
        BUILDX_SETUP["docker/setup-buildx-action@v3"]
        QEMU_SETUP["docker/setup-qemu-action@v3"]
        BUILD_PUSH["docker/build-push-action@v6"]
    end
    
    subgraph "Image Registry"
        GHCR["ghcr.io/maybe-finance/maybe"]
        TAG_LATEST["latest"]
        TAG_STABLE["stable"]
        TAG_SHA["sha-{commit}"]
    end
    
    subgraph "Multi-Architecture"
        AMD64["linux/amd64"]
        ARM64["linux/arm64"]
    end
    
    MANUAL_DISPATCH --> CI_JOB
    TAG_PUSH --> CI_JOB
    MAIN_PUSH --> CI_JOB
    
    CI_JOB --> SECURITY_SCAN
    CI_JOB --> CODE_LINT
    CI_JOB --> TESTS
    
    CI_JOB --> CHECKOUT
    CHECKOUT --> BUILDX_SETUP
    BUILDX_SETUP --> QEMU_SETUP
    QEMU_SETUP --> BUILD_PUSH
    
    BUILD_PUSH --> GHCR
    GHCR --> TAG_LATEST
    GHCR --> TAG_STABLE
    GHCR --> TAG_SHA
    
    BUILD_PUSH --> AMD64
    BUILD_PUSH --> ARM64
```

Sources: [.github/workflows/publish.yml:1-86](), [.github/workflows/ci.yml:1-134]()

### Image Tagging Strategy

The CI/CD pipeline implements a comprehensive tagging strategy:

| Tag Pattern | Trigger | Purpose |
|-------------|---------|---------|
| `latest` | Push to main branch | Latest development version |
| `stable` | Version tag push (`v*`) | Latest stable release |
| `sha-{commit}` | Any build | Specific commit reference |
| Semantic version | Version tag | Specific version (e.g., `v0.5.0`) |

The tagging configuration is defined in [.github/workflows/publish.yml:65-69]().

## Self-Hosting with Docker Compose

The Maybe application provides a comprehensive Docker Compose setup for self-hosting, designed for easy deployment and maintenance.

### Service Configuration

The Docker Compose setup includes four primary services:

- **web**: Main Rails application server running Puma
- **worker**: Sidekiq background job processor
- **postgres**: PostgreSQL database with persistent storage
- **redis**: Redis cache and job queue

### Environment Configuration Requirements

Essential environment variables for self-hosting:

| Variable | Purpose | Generation Method |
|----------|---------|-------------------|
| `SECRET_KEY_BASE` | Rails application secret | `openssl rand -hex 64` |
| `POSTGRES_PASSWORD` | Database authentication | User-defined secure password |

The Docker Compose file is distributed as `compose.example.yml` and should be copied to `compose.yml` for deployment as described in [docs/hosting/docker.md:36-50]().

### Update Procedures

Self-hosted instances can be updated using the following command sequence:

```bash
docker compose pull
docker compose build
docker compose up --no-deps -d web worker
```

This process pulls the latest image, rebuilds containers, and restarts services without affecting the database.

Sources: [docs/hosting/docker.md:154-159]()

## Multi-Architecture Support

The production Docker images support multiple CPU architectures to accommodate diverse deployment environments.

### Supported Platforms

The build process creates images for:
- `linux/amd64` (x86_64)
- `linux/arm64` (aarch64)

This multi-architecture support is enabled through:
- **QEMU Setup**: [.github/workflows/publish.yml:46-47]()
- **Docker Buildx**: [.github/workflows/publish.yml:49-50]()
- **Platform Specification**: [.github/workflows/publish.yml:79]()

The Gemfile.lock includes platform-specific gems for both architectures: [Gemfile.lock:611-619]()

## Development Containers

For development environments, the application provides a separate development container configuration optimized for local development workflows.

### Development Container Features

The development container [.devcontainer/Dockerfile:1-27]() includes:

- **Base**: Ruby 3.4.4 slim Debian Bullseye
- **Development Tools**: Build tools, git, vim, imagemagick
- **Node.js**: Version 20 for frontend asset processing
- **Database Client**: PostgreSQL client for database operations
- **Ruby Tools**: Bundler and Foreman pre-installed

This container is designed for use with VS Code dev containers and provides a consistent development environment across different host systems.

Sources: [.devcontainer/Dockerfile:1-27]()

---

# Page: Configuration and Environment Variables

# Configuration and Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.env.example](.env.example)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/provider/github.rb](app/models/provider/github.rb)
- [app/views/categories/_badge.html.erb](app/views/categories/_badge.html.erb)
- [app/views/impersonation_sessions/_approval_bar.html.erb](app/views/impersonation_sessions/_approval_bar.html.erb)
- [app/views/impersonation_sessions/_super_admin_bar.html.erb](app/views/impersonation_sessions/_super_admin_bar.html.erb)
- [config/application.rb](config/application.rb)
- [config/database.yml](config/database.yml)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/initializers/active_record_encryption.rb](config/initializers/active_record_encryption.rb)
- [config/locales/views/categories/en.yml](config/locales/views/categories/en.yml)
- [config/storage.yml](config/storage.yml)
- [test/controllers/sessions_controller_test.rb](test/controllers/sessions_controller_test.rb)
- [test/controllers/settings/hostings_controller_test.rb](test/controllers/settings/hostings_controller_test.rb)
- [test/vcr_cassettes/git_repository_provider/fetch_latest_release_notes.yml](test/vcr_cassettes/git_repository_provider/fetch_latest_release_notes.yml)

</details>



This document covers the comprehensive configuration system for the Maybe finance application, including environment variables, Rails configuration, and deployment options. It details the configuration required for both self-hosted and managed deployments, external service integrations, and environment-specific settings.

For information about setting up the development environment, see [Development Environment](#2.1). For production deployment specifics, see [Docker and Production Deployment](#2.2).

## Configuration Architecture

The Maybe application uses a hierarchical configuration system that supports both self-hosted and managed deployment modes. Configuration is primarily handled through environment variables that are processed by Rails configuration files.

```mermaid
graph TB
    subgraph "Configuration Sources"
        ENV_FILE[".env files"]
        ENV_VARS["Environment Variables"]
        RAILS_CREDS["Rails Credentials"]
        DEFAULT_VALS["Default Values"]
    end
    
    subgraph "Rails Configuration Layer"
        APP_CONFIG["config/application.rb"]
        ENV_CONFIGS["Environment Configs"]
        DB_CONFIG["config/database.yml"]
        STORAGE_CONFIG["config/storage.yml"]
    end
    
    subgraph "Application Components"
        APP_MODE["Application Mode"]
        DB_CONN["Database Connection"]
        EXTERNAL_SVCS["External Services"]
        ENCRYPTION["Encryption System"]
        STORAGE_SVC["Storage Service"]
    end
    
    ENV_FILE --> ENV_VARS
    ENV_VARS --> APP_CONFIG
    ENV_VARS --> ENV_CONFIGS
    ENV_VARS --> DB_CONFIG
    ENV_VARS --> STORAGE_CONFIG
    RAILS_CREDS --> APP_CONFIG
    DEFAULT_VALS --> APP_CONFIG
    
    APP_CONFIG --> APP_MODE
    DB_CONFIG --> DB_CONN
    ENV_CONFIGS --> EXTERNAL_SVCS
    APP_CONFIG --> ENCRYPTION
    STORAGE_CONFIG --> STORAGE_SVC
```

Sources: [.env.example:1-86](), [config/application.rb:9-45](), [config/environments/production.rb:1-113]()

## Application Mode Configuration

The application operates in two primary modes: `self_hosted` and `managed`. This fundamental configuration affects feature availability and default behaviors throughout the system.

| Environment Variable | Purpose | Default | Required |
|---------------------|---------|---------|----------|
| `SELF_HOSTED` | Enables self-hosting features | `false` | Yes for self-hosting |
| `SELF_HOSTING_ENABLED` | Alternative flag for self-hosting | `false` | No |

The application mode is determined in [config/application.rb:30]():

```ruby
config.app_mode = (ENV["SELF_HOSTED"] == "true" || ENV["SELF_HOSTING_ENABLED"] == "true" ? "self_hosted" : "managed").inquiry
```

Sources: [config/application.rb:30](), [.env.example:10-11]()

## Required Configuration Variables

For self-hosted deployments, these environment variables are mandatory:

### Core Security Configuration

| Variable | Purpose | Example | Notes |
|----------|---------|---------|-------|
| `SECRET_KEY_BASE` | Rails encryption key | `openssl rand -hex 64` | Must be 64+ character random string |
| `SELF_HOSTED` | Enable self-hosting mode | `true` | Required for self-hosted features |

### Database Configuration

| Variable | Purpose | Default | Environment Context |
|----------|---------|---------|-------------------|
| `DB_HOST` | Database hostname | `localhost` | Use `db` for containers |
| `DB_PORT` | Database port | `5432` | PostgreSQL default |
| `POSTGRES_USER` | Database username | `postgres` | Must match database setup |
| `POSTGRES_PASSWORD` | Database password | `postgres` | Must match database setup |
| `POSTGRES_DB` | Database name | Environment-specific | Auto-generated per environment |

Sources: [.env.example:14-15](), [.env.example:41-45](), [config/database.yml:1-21]()

## Optional Configuration Variables

### External Service Integration

#### SMTP Email Configuration
Required only if email functionality is needed (password resets, reports):

| Variable | Purpose | Default | Notes |
|----------|---------|---------|-------|
| `SMTP_ADDRESS` | SMTP server hostname | - | Required for email |
| `SMTP_PORT` | SMTP server port | `465` | Standard SSL port |
| `SMTP_USERNAME` | SMTP authentication username | - | Service-specific |
| `SMTP_PASSWORD` | SMTP authentication password | - | Service-specific |
| `SMTP_TLS_ENABLED` | Enable TLS encryption | `true` | Recommended |
| `EMAIL_SENDER` | From address for emails | - | Required for email |

#### Financial Data Services
| Variable | Purpose | Provider | Required |
|----------|---------|----------|----------|
| `SYNTH_API_KEY` | Market data and exchange rates | Synth Finance | No |

### Application Customization

| Variable | Purpose | Default | Notes |
|----------|---------|---------|-------|
| `PORT` | Application port | `3000` | Useful for multi-service setups |
| `APP_DOMAIN` | Public domain name | - | Required for email links |
| `DISABLE_SSL` | Disable SSL enforcement | `false` | Development only |

Sources: [.env.example:20-50](), [config/environments/production.rb:78-86]()

## Environment-Specific Configuration

### Production Environment Configuration

The production environment applies specific security and performance optimizations:

```mermaid
graph LR
    subgraph "Production Configuration"
        SSL_FORCE["Force SSL"]
        SSL_ASSUME["Assume SSL"]
        CACHE_CONFIG["Cache Configuration"]
        LOG_CONFIG["Logging Configuration"]
        MAIL_CONFIG["Mail Configuration"]
    end
    
    subgraph "Environment Variables"
        RAILS_FORCE_SSL["RAILS_FORCE_SSL"]
        RAILS_ASSUME_SSL["RAILS_ASSUME_SSL"]
        CACHE_REDIS_URL["CACHE_REDIS_URL"]
        LOGTAIL_API_KEY["LOGTAIL_API_KEY"]
        SMTP_VARS["SMTP_* Variables"]
    end
    
    RAILS_FORCE_SSL --> SSL_FORCE
    RAILS_ASSUME_SSL --> SSL_ASSUME
    CACHE_REDIS_URL --> CACHE_CONFIG
    LOGTAIL_API_KEY --> LOG_CONFIG
    SMTP_VARS --> MAIL_CONFIG
```

Key production configurations from [config/environments/production.rb:44-86]():

- SSL enforcement via `RAILS_FORCE_SSL` (default: `true`)
- SSL assumption via `RAILS_ASSUME_SSL` (default: `true`) 
- Redis caching via `CACHE_REDIS_URL`
- Structured logging via Logtail integration
- SMTP configuration for email delivery

### Development Environment Configuration

Development mode provides debugging features and simplified configuration:

- Local file storage for Active Storage
- Letter opener for email testing
- Verbose query logging
- Hot reloading enabled
- Host restrictions disabled

Sources: [config/environments/production.rb:44-86](), [config/environments/development.rb:36-53]()

## Encryption Configuration

The application supports automatic encryption key generation for self-hosted instances:

```mermaid
graph TD
    subgraph "Encryption Key Sources"
        ENV_KEYS["Environment Variables"]
        SECRET_BASE["SECRET_KEY_BASE"]
        RAILS_CREDS["Rails Credentials"]
    end
    
    subgraph "Key Types"
        PRIMARY["PRIMARY_KEY"]
        DETERMINISTIC["DETERMINISTIC_KEY"]
        DERIVATION["KEY_DERIVATION_SALT"]
    end
    
    subgraph "Generation Process"
        CHECK_MISSING["Check Missing Keys"]
        GENERATE_KEYS["Generate from SECRET_KEY_BASE"]
        CONFIGURE_AR["Configure ActiveRecord"]
    end
    
    ENV_KEYS --> CHECK_MISSING
    RAILS_CREDS --> CHECK_MISSING
    CHECK_MISSING --> GENERATE_KEYS
    SECRET_BASE --> GENERATE_KEYS
    GENERATE_KEYS --> PRIMARY
    GENERATE_KEYS --> DETERMINISTIC
    GENERATE_KEYS --> DERIVATION
    PRIMARY --> CONFIGURE_AR
    DETERMINISTIC --> CONFIGURE_AR
    DERIVATION --> CONFIGURE_AR
```

The encryption system automatically generates keys from `SECRET_KEY_BASE` if not explicitly provided via:
- `ACTIVE_RECORD_ENCRYPTION_PRIMARY_KEY`
- `ACTIVE_RECORD_ENCRYPTION_DETERMINISTIC_KEY`  
- `ACTIVE_RECORD_ENCRYPTION_KEY_DERIVATION_SALT`

This ensures consistent encryption across container restarts for self-hosted deployments.

Sources: [config/initializers/active_record_encryption.rb:1-26](), [.env.example:54-60]()

## Storage Configuration

Active Storage supports multiple backends configured via environment variables:

### Local Storage (Default)
```yaml
local:
  service: Disk
  root: <%= Rails.root.join("storage") %>
```

### Amazon S3 Configuration
| Variable | Purpose | Default |
|----------|---------|---------|
| `ACTIVE_STORAGE_SERVICE` | Set to `amazon` | `local` |
| `S3_ACCESS_KEY_ID` | AWS access key | - |
| `S3_SECRET_ACCESS_KEY` | AWS secret key | - |
| `S3_REGION` | AWS region | `us-east-1` |
| `S3_BUCKET` | S3 bucket name | - |

### Cloudflare R2 Configuration
| Variable | Purpose | Required |
|----------|---------|----------|
| `ACTIVE_STORAGE_SERVICE` | Set to `cloudflare` | Yes |
| `CLOUDFLARE_ACCOUNT_ID` | Account identifier | Yes |
| `CLOUDFLARE_ACCESS_KEY_ID` | Access key | Yes |
| `CLOUDFLARE_SECRET_ACCESS_KEY` | Secret key | Yes |
| `CLOUDFLARE_BUCKET` | Bucket name | Yes |

Sources: [config/storage.yml:1-26](), [.env.example:62-85]()

## Container and Development Configuration

### Docker Compose Environment Variables

The development container setup uses shared environment variable definitions:

```mermaid
graph TB
    subgraph "Docker Compose Configuration"
        DB_ENV["Database Environment"]
        RAILS_ENV["Rails Environment"]
        SERVICES["Service Definitions"]
    end
    
    subgraph "Environment Variable Groups"
        POSTGRES_VARS["POSTGRES_* Variables"]
        RAILS_VARS["Rails Application Variables"]
        REDIS_VARS["Redis Configuration"]
    end
    
    subgraph "Services"
        APP_SVC["app service"]
        WORKER_SVC["worker service"]
        DB_SVC["db service"]
        REDIS_SVC["redis service"]
    end
    
    POSTGRES_VARS --> DB_ENV
    RAILS_VARS --> RAILS_ENV
    REDIS_VARS --> RAILS_ENV
    
    DB_ENV --> DB_SVC
    RAILS_ENV --> APP_SVC
    RAILS_ENV --> WORKER_SVC
    REDIS_SVC --> WORKER_SVC
```

Key container environment variables from [.devcontainer/docker-compose.yml:1-13]():

```yaml
x-db-env: &db_env
  POSTGRES_USER: postgres
  POSTGRES_DB: postgres
  POSTGRES_PASSWORD: postgres

x-rails-env: &rails_env
  DB_HOST: db
  POSTGRES_USER: postgres
  POSTGRES_PASSWORD: postgres
  REDIS_URL: redis://redis:6379/1
```

### Development Container Integration

The devcontainer configuration supports environment variable passthrough for development:

- `GITHUB_TOKEN` and `GITHUB_USER` for GitHub API access
- Path modifications for workspace-specific tooling
- Automatic dependency installation

Sources: [.devcontainer/docker-compose.yml:1-68](), [.devcontainer/devcontainer.json:6-12]()

## Configuration Validation and Testing

The application includes test coverage for configuration scenarios, particularly around self-hosting mode toggles. The hosting settings controller validates configuration states and provides management interfaces for self-hosted instances.

Key validation points:
- Self-hosting mode enforcement in administrative features
- API key validation for external services
- Cache management capabilities for self-hosted instances

Sources: [test/controllers/settings/hostings_controller_test.rb:22-47](), [app/controllers/concerns/store_location.rb:1-41]()

---

# Page: Core Data Model

# Core Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/models/account.rb](app/models/account.rb)
- [app/models/concerns/syncable.rb](app/models/concerns/syncable.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/models/plaid_item.rb](app/models/plaid_item.rb)
- [app/models/sync.rb](app/models/sync.rb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/locales/views/users/en.yml](config/locales/views/users/en.yml)
- [config/routes.rb](config/routes.rb)
- [db/migrate/20241227142333_add_error_trace_to_syncs.rb](db/migrate/20241227142333_add_error_trace_to_syncs.rb)
- [db/schema.rb](db/schema.rb)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/controllers/users_controller_test.rb](test/controllers/users_controller_test.rb)
- [test/interfaces/syncable_interface_test.rb](test/interfaces/syncable_interface_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)
- [test/models/plaid_item_test.rb](test/models/plaid_item_test.rb)
- [test/models/sync_test.rb](test/models/sync_test.rb)

</details>



This document covers the foundational data structures and relationships that form the core of the Maybe finance application. It focuses on the primary domain models, their polymorphic relationships, and the synchronization infrastructure that keeps data consistent across external integrations.

For information about specific financial entry types and transaction processing, see [Financial Entries System](#3.3). For external service integrations and data providers, see [Provider System Architecture](#7.1). For synchronization mechanisms and state management, see [Synchronization System](#3.2).

## Family as Aggregate Root

The `Family` model serves as the aggregate root that owns and organizes all financial data within the application. Every user, account, transaction, and financial entity belongs to a single family, providing clear data boundaries and multi-tenancy.

```mermaid
graph TB
    Family[Family<br/>id, name, currency, locale] 
    
    User[User<br/>family_id, email, role]
    Account[Account<br/>family_id, accountable_type]
    Category[Category<br/>family_id, name, classification]
    Tag[Tag<br/>family_id, name, color]
    Merchant[Merchant<br/>family_id, name]
    Budget[Budget<br/>family_id, start_date, end_date]
    Rule[Rule<br/>family_id, resource_type]
    Import[Import<br/>family_id, type, status]
    PlaidItem[PlaidItem<br/>family_id, access_token]
    
    Family ||--o{ User : "has_many"
    Family ||--o{ Account : "has_many"
    Family ||--o{ Category : "has_many"
    Family ||--o{ Tag : "has_many"
    Family ||--o{ Merchant : "has_many"
    Family ||--o{ Budget : "has_many"
    Family ||--o{ Rule : "has_many"
    Family ||--o{ Import : "has_many"
    Family ||--o{ PlaidItem : "has_many"
```

**Family Core Attributes and Responsibilities**

| Attribute | Purpose | Default |
|-----------|---------|---------|
| `currency` | Base currency for financial calculations | "USD" |
| `locale` | Localization and formatting preferences | "en" |
| `date_format` | Date display format for the family | "%m-%d-%Y" |
| `country` | Country for regulatory and feature customization | "US" |
| `timezone` | Time zone for date/time calculations | nil |
| `auto_sync_on_login` | Whether to automatically sync data when users log in | true |

The Family model includes several key behaviors for managing financial data aggregation and cache invalidation. The `build_cache_key` method [app/models/family.rb:95-106]() creates cache keys that automatically invalidate when account data changes, ensuring consistent financial reporting across the application.

**Sources:** [db/schema.rb:242-257](), [app/models/family.rb:1-119]()

## Account Polymorphism System

The Account model uses Rails' `delegated_type` pattern to support multiple account types while maintaining a unified interface. This design allows different account types to have specialized attributes while sharing common financial behaviors.

```mermaid
graph TB
    Account[Account<br/>id, family_id, accountable_type, accountable_id]
    
    subgraph "Asset Account Types"
        Depository[Depository<br/>locked_attributes]
        Investment[Investment<br/>locked_attributes]
        Property[Property<br/>year_built, area_value]
        Vehicle[Vehicle<br/>year, make, model, mileage_value]
        Crypto[Crypto<br/>locked_attributes]
        OtherAsset[OtherAsset<br/>locked_attributes]
    end
    
    subgraph "Liability Account Types"
        CreditCard[CreditCard<br/>available_credit, apr, annual_fee]
        Loan[Loan<br/>interest_rate, term_months]
        OtherLiability[OtherLiability<br/>locked_attributes]
    end
    
    Entry[Entry<br/>account_id, entryable_type]
    Balance[Balance<br/>account_id, date, balance]
    Holding[Holding<br/>account_id, security_id, qty]
    
    Account ||--|| Depository : "accountable"
    Account ||--|| Investment : "accountable"
    Account ||--|| Property : "accountable"
    Account ||--|| Vehicle : "accountable"
    Account ||--|| Crypto : "accountable"
    Account ||--|| OtherAsset : "accountable"
    Account ||--|| CreditCard : "accountable"
    Account ||--|| Loan : "accountable"
    Account ||--|| OtherLiability : "accountable"
    
    Account ||--o{ Entry : "has_many"
    Account ||--o{ Balance : "has_many"
    Account ||--o{ Holding : "has_many"
```

**Account State Machine**

Accounts use the AASM gem to manage their lifecycle states:

| State | Description | Transitions |
|-------|-------------|-------------|
| `active` | Normal operational state (initial) | → `disabled`, `pending_deletion` |
| `draft` | Newly created, not yet activated | → `active`, `disabled` |
| `disabled` | Temporarily deactivated | → `active`, `pending_deletion` |
| `pending_deletion` | Scheduled for background deletion | Terminal state |

The Account model includes a virtual `classification` column [db/schema.rb:32]() that automatically categorizes accounts as either "asset" or "liability" based on their `accountable_type`. This classification drives balance sheet calculations and financial reporting.

**Account Balance Types**

The `balance_type` method [app/models/account.rb:151-162]() categorizes accounts by their balance composition:

- **Cash**: Liquid accounts (Depository, CreditCard)
- **Non-cash**: Illiquid accounts (Property, Vehicle, OtherAsset, Loan, OtherLiability)  
- **Investment**: Mixed liquidity (Investment, Crypto) - includes both cash balances and holdings

**Sources:** [db/schema.rb:22-48](), [app/models/account.rb:1-163](), [app/models/account.rb:29]()

## Entry Polymorphism for Financial Events

The Entry model serves as a unified interface for all financial events within an account. Using polymorphic associations, it can represent transactions, trades, valuations, and other financial activities while maintaining consistent data access patterns.

```mermaid
graph TB
    Account[Account<br/>id, family_id, balance]
    Entry[Entry<br/>id, account_id, entryable_type, entryable_id, amount, date, name]
    
    subgraph "Entry Types"
        Transaction[Transaction<br/>category_id, merchant_id, kind]
        Trade[Trade<br/>security_id, qty, price, currency]
        Valuation[Valuation<br/>kind: reconciliation]
    end
    
    Category[Category<br/>family_id, name, classification]
    Merchant[Merchant<br/>family_id, name]
    Security[Security<br/>ticker, name, exchange_operating_mic]
    Import[Import<br/>family_id, type, status]
    
    Account ||--o{ Entry : "has_many"
    Entry ||--|| Transaction : "entryable"
    Entry ||--|| Trade : "entryable"
    Entry ||--|| Valuation : "entryable"
    
    Transaction }o--|| Category : "belongs_to"
    Transaction }o--|| Merchant : "belongs_to"
    Trade }o--|| Security : "belongs_to"
    Entry }o--|| Import : "belongs_to"
```

**Entry Common Attributes**

| Attribute | Purpose | Constraints |
|-----------|---------|-------------|
| `amount` | Financial amount (precision: 19, scale: 4) | Required |
| `currency` | Currency code for the entry | Inherited from account if not set |
| `date` | Date of the financial event | Required |
| `name` | Description or label for the entry | Required |
| `excluded` | Whether to exclude from calculations | Default: false |
| `notes` | Additional details or metadata | Optional |

The Entry model includes specialized query scopes and associations based on entry type:

```ruby
# Accessing entries by type through account
account.transactions  # through entries where entryable_type = "Transaction"
account.trades        # through entries where entryable_type = "Trade"  
account.valuations    # through entries where entryable_type = "Valuation"
```

**Import Integration**

Entries can be associated with Import records [db/schema.rb:217](), allowing bulk operations and rollback functionality. The `import_id` foreign key enables tracking which entries were created through CSV imports or external data synchronization.

**Sources:** [db/schema.rb:207-228](), [app/models/account.rb:10-13]()

## Synchronization Infrastructure

The synchronization system provides a hierarchical state machine for managing data consistency across external integrations and background processing. It uses the Syncable concern to provide uniform sync behavior across different domain models.

```mermaid
graph TB
    Sync[Sync<br/>id, syncable_type, syncable_id, status, parent_id]
    
    subgraph "Syncable Models"
        Family[Family<br/>includes Syncable]
        Account[Account<br/>includes Syncable]
        PlaidItem[PlaidItem<br/>includes Syncable]
    end
    
    subgraph "Sync States"
        Pending[pending<br/>initial state]
        Syncing[syncing<br/>work in progress]  
        Completed[completed<br/>success]
        Failed[failed<br/>error occurred]
        Stale[stale<br/>timed out]
    end
    
    SyncJob[SyncJob<br/>background worker]
    
    Sync ||--|| Family : "syncable"
    Sync ||--|| Account : "syncable"
    Sync ||--|| PlaidItem : "syncable"
    Sync ||--o| Sync : "parent (hierarchical)"
    
    Pending --> Syncing : "start!"
    Syncing --> Completed : "complete!"
    Syncing --> Failed : "fail!"
    Pending --> Stale : "mark_stale!"
    Syncing --> Stale : "mark_stale!"
    
    SyncJob --> Sync : "processes"
```

**Sync State Transitions**

The Sync model uses AASM to manage state transitions [app/models/sync.rb:27-52]():

| Event | From States | To State | Purpose |
|-------|-------------|----------|---------|
| `start` | pending | syncing | Begin synchronization work |
| `complete` | syncing | completed | Mark successful completion |
| `fail` | syncing | failed | Mark error condition |
| `mark_stale` | pending, syncing | stale | Handle timeout/abandonment |

**Hierarchical Sync Management**

The sync system supports parent-child relationships [app/models/sync.rb:15-16]() where parent syncs wait for all children to complete before finalizing. This enables complex multi-step synchronization workflows:

1. Family sync creates PlaidItem child syncs
2. PlaidItem sync creates Account child syncs
3. Child completion propagates success/failure up the hierarchy

**Sync Window Management**

Syncs can specify date windows [db/schema.rb:680-681]() to limit the scope of data synchronization. The `expand_window_if_needed` method [app/models/sync.rb:107-127]() allows pending syncs to widen their date range when new sync requests overlap.

**Syncable Interface**

The Syncable concern [app/models/concerns/syncable.rb]() provides a uniform interface across models:

- `sync_later(parent_sync:, window_start_date:, window_end_date:)` - Schedule background sync
- `perform_sync(sync)` - Execute synchronization logic
- `perform_post_sync` - Cleanup and notification after sync completion

**Sources:** [db/schema.rb:667-685](), [app/models/sync.rb:1-197](), [app/models/concerns/syncable.rb:1-73]()

## Database Schema Overview

The application uses PostgreSQL with UUIDs as primary keys and several custom enum types. The schema includes sophisticated indexing for performance and data integrity constraints.

```mermaid
erDiagram
    families {
        uuid id PK
        string name
        string currency
        string locale
        string date_format
        timestamp latest_sync_completed_at
    }
    
    users {
        uuid id PK
        uuid family_id FK
        string email
        string role
        boolean active
    }
    
    accounts {
        uuid id PK
        uuid family_id FK
        string accountable_type
        uuid accountable_id FK
        decimal balance
        string currency
        string classification
        string status
    }
    
    entries {
        uuid id PK
        uuid account_id FK
        string entryable_type
        uuid entryable_id FK
        decimal amount
        date date
        string name
        boolean excluded
    }
    
    syncs {
        uuid id PK
        string syncable_type
        uuid syncable_id FK
        uuid parent_id FK
        string status
        date window_start_date
        date window_end_date
    }
    
    families ||--o{ users : ""
    families ||--o{ accounts : ""
    accounts ||--o{ entries : ""
    families ||--o{ syncs : ""
    accounts ||--o{ syncs : ""
    syncs ||--o| syncs : "parent"
```

**Key Schema Features**

- **UUID Primary Keys**: All tables use UUIDs for globally unique identifiers
- **PostgreSQL Extensions**: Enables `pgcrypto` for UUID generation and `plpgsql` for stored procedures
- **Custom Enums**: `account_status` enum for standardized status values [db/schema.rb:20]()
- **Polymorphic Indexes**: Optimized indexes for polymorphic associations [db/schema.rb:38-39]()
- **Precision Decimals**: Financial amounts use `precision: 19, scale: 4` for accuracy

**Virtual Columns**

The schema includes computed columns like the `classification` virtual column [db/schema.rb:32]() that automatically categorizes accounts based on their type, improving query performance for financial reporting.

**Sources:** [db/schema.rb:13-851]()

---

# Page: Family and Account Structure

# Family and Account Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/models/account.rb](app/models/account.rb)
- [app/models/concerns/syncable.rb](app/models/concerns/syncable.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/models/plaid_item.rb](app/models/plaid_item.rb)
- [app/models/sync.rb](app/models/sync.rb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/locales/views/users/en.yml](config/locales/views/users/en.yml)
- [config/routes.rb](config/routes.rb)
- [db/migrate/20241227142333_add_error_trace_to_syncs.rb](db/migrate/20241227142333_add_error_trace_to_syncs.rb)
- [db/schema.rb](db/schema.rb)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/controllers/users_controller_test.rb](test/controllers/users_controller_test.rb)
- [test/interfaces/syncable_interface_test.rb](test/interfaces/syncable_interface_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)
- [test/models/plaid_item_test.rb](test/models/plaid_item_test.rb)
- [test/models/sync_test.rb](test/models/sync_test.rb)

</details>



This document covers the multi-tenant family-based data architecture and polymorphic account system that forms the core of Maybe's financial data model. It explains how families serve as the tenant boundary, how accounts are structured using polymorphic associations, and how the classification system distinguishes between assets and liabilities.

For information about the synchronization system that keeps account data up-to-date, see [Synchronization System](#3.2). For details about financial entries and transactions within accounts, see [Financial Entries System](#3.3).

## Multi-Tenant Family Architecture

Maybe uses a family-based multi-tenant architecture where each `Family` serves as the root tenant entity that owns all financial data within the system.

### Family as Tenant Root

```mermaid
graph TD
    Family["Family (Tenant Root)"] --> Users["Users"]
    Family --> Accounts["Accounts"] 
    Family --> Categories["Categories"]
    Family --> Tags["Tags"]
    Family --> Merchants["FamilyMerchants"]
    Family --> Rules["Rules"]
    Family --> Budgets["Budgets"]
    Family --> Imports["Imports"]
    Family --> PlaidItems["PlaidItems"]
    
    Accounts --> Entries["Entries"]
    Accounts --> Balances["Balances"]
    Accounts --> Holdings["Holdings"]
    
    Users --> Sessions["Sessions"]
    Users --> Invitations["Invitations (as inviter)"]
    Family --> InvitationsReceived["Invitations (received)"]
    
    PlaidItems --> PlaidAccounts["PlaidAccounts"]
    PlaidAccounts --> Accounts
```

The `Family` model centralizes configuration and acts as the scope boundary for all financial operations. Each family maintains its own currency, locale, timezone, and data enrichment preferences.

**Sources:** [db/schema.rb:241-256](), [app/models/family.rb:16-34]()

### Family Configuration and Settings

| Setting | Purpose | Default Value |
|---------|---------|---------------|
| `currency` | Base currency for family accounts | "USD" |
| `locale` | Language/localization preference | "en" |
| `timezone` | Timezone for date calculations | nil |
| `date_format` | Display format for dates | "%m-%d-%Y" |
| `country` | Geographic region (affects provider selection) | "US" |
| `data_enrichment_enabled` | Whether to fetch external data | false |
| `auto_sync_on_login` | Automatic sync trigger on user login | true |

**Sources:** [db/schema.rb:245-255](), [app/models/family.rb:4-14]()

### User Roles and Access Control

Users belong to families and have role-based permissions:

```mermaid
graph LR
    Family --> User1["User (super_admin)"]
    Family --> User2["User (admin)"] 
    Family --> User3["User (member)"]
    
    User1 --> FullAccess["Full System Access"]
    User2 --> FamilyAdmin["Family Administration"]
    User3 --> StandardAccess["Standard Family Access"]
```

- `super_admin`: System-wide administrative access
- `admin`: Family-level administrative privileges (can manage users, settings)
- `member`: Standard access to family financial data

**Sources:** [db/schema.rb:761](), [app/models/user.rb:23](), [app/controllers/settings/profiles_controller.rb:11-15]()

## Polymorphic Account System

Accounts in Maybe use Rails' `delegated_type` pattern to support different account types while maintaining a unified interface. Each account has a lifecycle managed through an AASM state machine.

### Account Polymorphic Structure

```mermaid
graph TD
    Account["Account (id, family_id, balance, currency)"] --> AccountableType{"accountable_type"}
    
    AccountableType --> Depository["Depository"]
    AccountableType --> Investment["Investment"] 
    AccountableType --> Property["Property"]
    AccountableType --> Vehicle["Vehicle"]
    AccountableType --> Crypto["Crypto"]
    AccountableType --> OtherAsset["OtherAsset"]
    
    AccountableType --> CreditCard["CreditCard"]
    AccountableType --> Loan["Loan"]
    AccountableType --> OtherLiability["OtherLiability"]
    
    Account --> Classification{"classification (virtual)"}
    Classification --> Asset["asset"]
    Classification --> Liability["liability"]
    
    Account --> BalanceType{"balance_type"}
    BalanceType --> Cash["cash (liquid)"]
    BalanceType --> NonCash["non_cash (illiquid)"]
    BalanceType --> Investment["investment (mixed)"]
```

The `Account` model uses `delegated_type :accountable, types: Accountable::TYPES` to delegate behavior to specific account type models while maintaining shared attributes and relationships.

**Sources:** [app/models/account.rb:29](), [db/schema.rb:22-48](), [app/models/account.rb:151-162]()

### Account State Management

Accounts follow a state machine pattern using AASM:

```mermaid
stateDiagram-v2
    [*] --> active : initial
    draft --> active : activate
    disabled --> active : enable
    active --> disabled : disable
    draft --> disabled : disable
    active --> pending_deletion : mark_for_deletion
    draft --> pending_deletion : mark_for_deletion
    disabled --> pending_deletion : mark_for_deletion
    pending_deletion --> [*] : destroy
```

| State | Description | Transitions |
|-------|-------------|-------------|
| `active` | Account is operational and visible | Initial state, from draft/disabled |
| `draft` | Account created but not yet activated | To active or disabled |
| `disabled` | Account temporarily hidden from views | To active or pending_deletion |
| `pending_deletion` | Account scheduled for background deletion | Final state before destruction |

**Sources:** [app/models/account.rb:34-55](), [db/schema.rb:37]()

### Account Classification and Balance Types

Account classification as asset or liability is determined by a virtual database column using SQL logic:

```sql
CASE
    WHEN accountable_type IN ('Loan', 'CreditCard', 'OtherLiability') 
    THEN 'liability'
    ELSE 'asset'
END
```

This classification drives balance sheet presentation and affects how balances are interpreted (positive vs negative).

Additionally, accounts have a `balance_type` method that determines how balance components are tracked:

| Account Type | Balance Type | Description |
|-------------|-------------|-------------|
| `Depository`, `CreditCard` | `:cash` | Fully liquid balances |
| `Property`, `Vehicle`, `OtherAsset`, `Loan`, `OtherLiability` | `:non_cash` | Illiquid asset/liability values |
| `Investment`, `Crypto` | `:investment` | Mixed cash and holdings |

Investment accounts maintain separate `balance` (total value) and `cash_balance` (liquid portion) fields to distinguish between cash positions and security holdings.

**Sources:** [db/schema.rb:32](), [app/models/account.rb:19](), [app/models/account.rb:151-162](), [db/schema.rb:35]()

### Account Type Routing and Controllers

Each accountable type has its own controller and routes, accessed through polymorphic routing:

```mermaid
graph LR
    AccountPath["account_path(account)"] --> RouterLogic{"Polymorphic Router"}
    
    RouterLogic --> DepositoryPath["depository_path(account)"]
    RouterLogic --> InvestmentPath["investment_path(account)"]
    RouterLogic --> PropertyPath["property_path(account)"]
    RouterLogic --> VehiclePath["vehicle_path(account)"]
    RouterLogic --> CreditCardPath["credit_card_path(account)"]
    RouterLogic --> LoanPath["loan_path(account)"]
```

The routing system automatically maps `account_path(account)` to the specific accountable type path using Rails' direct routing.

**Sources:** [config/routes.rb:160-165](), [config/routes.rb:167-175]()

## Account Relationships and Data Flow

### Core Account Associations

```mermaid
erDiagram
    Family ||--o{ Account : "family_id"
    Account ||--|| Accountable : "polymorphic"
    Account ||--o{ Entry : "account_id"
    Account ||--o{ Balance : "account_id"
    Account ||--o{ Holding : "account_id"
    Account }o--o| PlaidAccount : "plaid_account_id"
    Account }o--o| Import : "import_id"
    
    Entry ||--|| Entryable : "polymorphic"
    Entry ||--|| Transaction : "entryable_type"
    Entry ||--|| Trade : "entryable_type"
    Entry ||--|| Valuation : "entryable_type"
    
    Account {
        uuid id PK
        uuid family_id FK
        string accountable_type
        uuid accountable_id
        decimal balance
        decimal cash_balance
        string currency
        string classification
        string status
        uuid plaid_account_id
        uuid import_id
        jsonb locked_attributes
    }
```

Accounts serve as containers for financial entries, maintaining both current balance and historical balance snapshots through the `Balance` model.

**Sources:** [app/models/account.rb:6-15](), [db/schema.rb:110-121](), [db/schema.rb:22-48]()

### Account Balance Management

Account balances are managed through multiple mechanisms:

1. **Current Balance**: Stored directly on the account record
2. **Historical Balances**: Tracked in separate `Balance` records by date
3. **Cash Balance**: Separate field for accounts with investment holdings

```mermaid
graph TD
    Account --> CurrentBalance["balance (current)"]
    Account --> CashBalance["cash_balance (liquid portion)"]
    Account --> HistoricalBalances["balances (by date)"]
    
    HistoricalBalances --> BalanceRecord1["Balance (date: 2024-01-01)"]
    HistoricalBalances --> BalanceRecord2["Balance (date: 2024-01-02)"]
    HistoricalBalances --> BalanceRecordN["Balance (date: today)"]
```

**Sources:** [db/schema.rb:30,37](), [db/schema.rb:108-118](), [app/models/account.rb:17]()

### Account Creation and Initialization

When creating new accounts, the system automatically establishes baseline data:

```mermaid
sequenceDiagram
    participant Client
    participant Account
    participant Entry
    participant Valuation
    participant Sync
    
    Client->>Account: create_and_sync(attributes)
    Account->>Entry: build initial balance entry
    Entry->>Valuation: create current valuation
    Account->>Entry: build historical entry  
    Entry->>Valuation: create initial valuation
    Account->>Account: save!
    Account->>Sync: sync_later
```

The `create_and_sync` method ensures new accounts have both current and historical valuation entries for immediate chart display.

**Sources:** [app/models/account.rb:34-61]()

### Family-Level Account Operations

Families provide aggregated views and operations across all their accounts:

- **Balance Sheet**: Aggregated asset and liability view via `family.balance_sheet`
- **Income Statement**: Revenue and expense analysis via `family.income_statement`  
- **Auto-categorization**: Bulk transaction categorization via `auto_categorize_transactions_later`
- **Merchant Detection**: Automatic merchant assignment via `auto_detect_transaction_merchants_later`

**Sources:** [app/models/family.rb:43-57](), [app/models/family.rb:59-65]()

### Data Provider Requirements

Families determine their need for external data providers based on account complexity:

```mermaid
flowchart TD
    Family --> HasTrades{"Has trades?"}
    HasTrades -->|Yes| NeedsProvider["Requires data provider"]
    HasTrades -->|No| CheckCurrency{"Multi-currency accounts?"}
    
    CheckCurrency -->|Yes| NeedsProvider
    CheckCurrency -->|No| CheckEntries{"Multi-currency entries?"}
    
    CheckEntries -->|Yes| NeedsProvider  
    CheckEntries -->|No| NoProvider["No provider needed"]
```

This logic drives whether families need securities pricing and exchange rate data from external providers.

**Sources:** [app/models/family.rb:71-84]()

---

# Page: Synchronization System

# Synchronization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/concerns/syncable.rb](app/models/concerns/syncable.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/models/plaid_item.rb](app/models/plaid_item.rb)
- [app/models/sync.rb](app/models/sync.rb)
- [config/locales/views/users/en.yml](config/locales/views/users/en.yml)
- [db/migrate/20241227142333_add_error_trace_to_syncs.rb](db/migrate/20241227142333_add_error_trace_to_syncs.rb)
- [test/controllers/users_controller_test.rb](test/controllers/users_controller_test.rb)
- [test/interfaces/syncable_interface_test.rb](test/interfaces/syncable_interface_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)
- [test/models/plaid_item_test.rb](test/models/plaid_item_test.rb)
- [test/models/sync_test.rb](test/models/sync_test.rb)

</details>



The synchronization system provides a hierarchical, state-machine-driven framework for coordinating data updates across the Maybe finance application. It manages sync operations for financial data from external providers like Plaid, ensuring data consistency and proper error handling through a parent-child sync relationship model.

For information about the underlying data models that are synchronized, see [Family and Account Structure](#3.1). For details about external provider integrations that trigger syncs, see [Provider System Architecture](#7.1).

## Core Components

The synchronization system consists of three primary components: the `Sync` model that manages individual sync operations, the `Syncable` concern that provides sync capabilities to domain models, and the hierarchical sync orchestration that coordinates complex multi-level data updates.

### Sync Model and State Machine

The `Sync` model implements a state machine using the AASM gem to track sync lifecycle:

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> syncing : start!
    syncing --> completed : complete!
    syncing --> failed : fail!
    pending --> stale : mark_stale!
    syncing --> stale : mark_stale!
    completed --> [*]
    failed --> [*]
    stale --> [*]
```

**Sync State Machine Flow**

Each `Sync` record tracks a sync operation with the following key attributes:

| Attribute | Purpose |
|-----------|---------|
| `syncable` | Polymorphic association to the object being synced |
| `parent_id` | Reference to parent sync for hierarchical operations |
| `window_start_date` | Start date for sync window (optional) |
| `window_end_date` | End date for sync window (optional) |
| `status` | Current state (pending, syncing, completed, failed, stale) |
| `error` | Error message for failed syncs |

Sources: [app/models/sync.rb:1-197]()

### Syncable Concern

The `Syncable` concern provides sync capabilities to domain models through a standardized interface:

```mermaid
classDiagram
    class Syncable {
        +sync_later(parent_sync, window_start_date, window_end_date)
        +perform_sync(sync)
        +perform_post_sync()
        +broadcast_sync_complete()
        +syncing?()
        +last_synced_at()
        +sync_error()
    }
    
    class Family {
        +includes Syncable
    }
    
    class PlaidItem {
        +includes Syncable  
    }
    
    class Account {
        +includes Syncable
    }
    
    class Sync {
        +belongs_to syncable
        +belongs_to parent
        +has_many children
    }
    
    Syncable <|-- Family
    Syncable <|-- PlaidItem  
    Syncable <|-- Account
    Sync --> Syncable : polymorphic
```

**Syncable Interface and Implementations**

The `Syncable` concern delegates actual sync logic to syncer classes following the pattern `ClassName::Syncer` (e.g., `Family::Syncer`, `Account::Syncer`).

Sources: [app/models/concerns/syncable.rb:1-74](), [app/models/family.rb:1-119](), [app/models/plaid_item.rb:1-120]()

## Hierarchical Sync Structure

The sync system supports hierarchical operations where a parent sync coordinates multiple child syncs. This is commonly used for complex operations like syncing a family's complete financial data:

```mermaid
graph TD
    FamilySync["Family::Sync<br/>syncable: Family"] --> PlaidItemSync1["PlaidItem::Sync<br/>syncable: PlaidItem#1"]
    FamilySync --> PlaidItemSync2["PlaidItem::Sync<br/>syncable: PlaidItem#2"]
    
    PlaidItemSync1 --> AccountSync1["Account::Sync<br/>syncable: Account#1"]
    PlaidItemSync1 --> AccountSync2["Account::Sync<br/>syncable: Account#2"]
    
    PlaidItemSync2 --> AccountSync3["Account::Sync<br/>syncable: Account#3"]
    
    FamilySync --> SecuritySync["Security::Sync<br/>syncable: Security"]
```

**Hierarchical Sync Tree Example**

### Parent-Child Coordination

Parent syncs wait for all children to complete before finalizing their own status. The `finalize_if_all_children_finalized` method implements this coordination:

- Parent sync starts and transitions to `syncing`
- Child syncs are created with `parent_id` reference
- When a child completes, it triggers parent finalization check
- Parent only completes when all children are finalized
- Failures propagate up the hierarchy

Sources: [app/models/sync.rb:82-104]()

## Sync Execution Flow

Sync execution follows a standardized pattern managed by the `SyncJob` background job:

```mermaid
sequenceDiagram
    participant Client
    participant Syncable
    participant Sync
    participant SyncJob
    participant Syncer
    
    Client->>Syncable: sync_later()
    Syncable->>Sync: create!(pending)
    Syncable->>SyncJob: perform_later(sync)
    
    SyncJob->>Sync: perform()
    Sync->>Sync: start!() → syncing
    Sync->>Syncable: perform_sync(sync)
    Syncable->>Syncer: perform_sync(sync)
    
    alt Success
        Syncer-->>Sync: success
        Sync->>Sync: complete!() → completed
        Sync->>Syncable: perform_post_sync()
        Sync->>Syncable: broadcast_sync_complete()
    else Failure
        Syncer-->>Sync: exception
        Sync->>Sync: fail!() → failed
        Sync->>Sync: update(error: message)
    end
    
    Sync->>Sync: finalize_if_all_children_finalized()
```

**Sync Execution Sequence**

### Window Management

Syncs support optional time windows (`window_start_date`, `window_end_date`) to limit the scope of data synchronization. If a sync is already pending and a new sync request arrives, the system expands the existing window rather than creating duplicate syncs:

```ruby
# Example from sync_later method
sync.expand_window_if_needed(window_start_date, window_end_date)
```

Sources: [app/models/concerns/syncable.rb:14-35](), [app/models/sync.rb:60-80](), [app/models/sync.rb:107-127]()

## Error Handling and Recovery

The sync system includes comprehensive error handling and monitoring:

### Error Propagation

- Individual sync failures are captured in the `error` field
- Failed child syncs cause parent syncs to fail
- Parent failures don't override child success states
- Post-sync processing runs regardless of success/failure

### Stale Sync Detection

The system includes cleanup mechanisms for abandoned syncs:

- Syncs older than 24 hours (`STALE_AFTER`) are marked as stale
- `Sync.clean` method identifies and marks stale syncs
- Prevents accumulation of incomplete syncs from server restarts

### Sync Visibility

Syncs are only visible in the UI for 5 minutes (`VISIBLE_FOR`) to avoid cluttering the interface with historical sync status.

Sources: [app/models/sync.rb:2-8](), [app/models/sync.rb:134-166](), [test/models/sync_test.rb:182-201]()

## Integration Points

### Background Job Integration

Syncs are executed asynchronously using `SyncJob` to avoid blocking user interactions:

```ruby
SyncJob.perform_later(sync)
```

### Cache Invalidation

The `Family` model includes sync-aware cache invalidation using `latest_sync_completed_at` timestamp:

```ruby
def build_cache_key(key, invalidate_on_data_updates: false)
  data_invalidation_key = invalidate_on_data_updates ? latest_sync_completed_at : nil
  # ...
end
```

### Real-time Updates

Completed syncs trigger `broadcast_sync_complete` for real-time UI updates via ActionCable or similar mechanisms.

Sources: [app/models/family.rb:94-106](), [app/models/sync.rb:175-178](), [app/models/concerns/syncable.rb:45-47]()

---

# Page: Financial Entries System

# Financial Entries System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/controllers/transactions_controller.rb](app/controllers/transactions_controller.rb)
- [app/javascript/controllers/bulk_select_controller.js](app/javascript/controllers/bulk_select_controller.js)
- [app/models/account.rb](app/models/account.rb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [app/views/transactions/_selection_bar.html.erb](app/views/transactions/_selection_bar.html.erb)
- [app/views/transactions/index.html.erb](app/views/transactions/index.html.erb)
- [app/views/transactions/show.html.erb](app/views/transactions/show.html.erb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/locales/views/transactions/en.yml](config/locales/views/transactions/en.yml)
- [config/routes.rb](config/routes.rb)
- [db/schema.rb](db/schema.rb)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/controllers/transactions_controller_test.rb](test/controllers/transactions_controller_test.rb)

</details>



## Purpose and Scope

The Financial Entries System is the core transactional data layer of the Maybe personal finance application. It manages all financial activity through a polymorphic `Entry` model that can represent transactions, trades, and valuations. This system handles the creation, modification, and querying of financial entries, providing the foundation for account balance tracking, transaction categorization, and financial reporting.

For information about account management and structure, see [Family and Account Structure](#3.1). For details about external data synchronization, see [Synchronization System](#3.2). For securities and investment tracking, see [Securities and Investments](#3.4).

## Architecture Overview

The system uses a polymorphic design where the `Entry` model serves as the central hub for all financial activity, with specific implementations for different types of financial events.

### Entry Polymorphic Architecture

```mermaid
erDiagram
    entries ||--|| accounts : "account_id"
    entries ||--o| transactions : "entryable_type=Transaction"
    entries ||--o| trades : "entryable_type=Trade" 
    entries ||--o| valuations : "entryable_type=Valuation"
    
    transactions }o--|| categories : "category_id"
    transactions }o--|| merchants : "merchant_id"
    transactions }o--o{ tags : "through taggings"
    
    trades }o--|| securities : "security_id"
    
    accounts ||--|| families : "family_id"
    
    entries {
        uuid id PK
        uuid account_id FK
        string entryable_type
        uuid entryable_id FK
        decimal amount
        string currency
        date date
        string name
        boolean excluded
        text notes
        uuid import_id FK
        string plaid_id
        jsonb locked_attributes
    }
    
    transactions {
        uuid id PK
        uuid category_id FK
        uuid merchant_id FK
        jsonb locked_attributes
        string kind
    }
    
    trades {
        uuid id PK
        uuid security_id FK
        decimal qty
        decimal price
        string currency
        jsonb locked_attributes
    }
    
    valuations {
        uuid id PK
        jsonb locked_attributes
        string kind
    }
```

**Sources:** [db/schema.rb:207-228](), [db/schema.rb:730-740](), [db/schema.rb:719-728](), [db/schema.rb:787-792]()

### Entry Processing Flow

```mermaid
flowchart TD
    UI["transactions/show.html.erb"] --> TC["TransactionsController"]
    CSV["Import::Upload"] --> IS["ImportsController"]
    PLAID["PlaidItemsController"] --> SS["SyncJob"]
    
    TC --> create["create action"]
    IS --> EP["Import::EntryProcessor"]
    SS --> EP
    
    create --> account["account.entries.new"]
    EP --> account
    
    account --> entry_save["entry.save"]
    entry_save --> poly_create["Polymorphic entryable creation"]
    
    poly_create --> transaction_create["Transaction.create"]
    poly_create --> trade_create["Trade.create"] 
    poly_create --> valuation_create["Valuation.create"]
    
    transaction_create --> sync_later["entry.sync_account_later"]
    trade_create --> sync_later
    valuation_create --> sync_later
    
    sync_later --> SyncJob["SyncJob.perform_later"]
    
    subgraph "Entryable Types"
        transaction_create
        trade_create
        valuation_create
    end
    
    subgraph "Background Processing"
        SyncJob --> balance_calc["Account balance calculation"]
        SyncJob --> rules_apply["Rule application"]
        SyncJob --> lock_attrs["lock_saved_attributes!"]
    end
```

**Sources:** [app/controllers/transactions_controller.rb:56-74](), [config/routes.rb:134-140](), [app/models/account.rb:10-14]()

## Core Models and Relationships

### Entry Model

The `Entry` model is the central entity that represents any financial activity within an account. It uses polymorphic associations to support different types of financial events.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `account_id` | `uuid` | Links entry to specific account |
| `entryable_type` | `string` | Polymorphic type (Transaction, Trade, Valuation) |
| `entryable_id` | `uuid` | Polymorphic foreign key |
| `amount` | `decimal(19,4)` | Entry amount in account currency |
| `currency` | `string` | Currency code |
| `date` | `date` | Transaction date |
| `name` | `string` | Display name/description |
| `excluded` | `boolean` | Exclude from budgets/reports |
| `notes` | `text` | User notes |
| `locked_attributes` | `jsonb` | Attributes locked from modification |

**Sources:** [db/schema.rb:204-226]()

### Transaction Implementation

Transactions represent standard financial activity like purchases, payments, and transfers.

```mermaid
classDiagram
    class Transaction {
        +uuid id
        +uuid category_id
        +uuid merchant_id
        +jsonb locked_attributes
        +string kind
        +belongs_to category
        +belongs_to merchant
        +has_many taggings
        +has_many tags
        +has_one entry
        +transfer?() boolean
        +eligible_for_category_rule?() boolean
        +one_time?() boolean
        +standard?() boolean
    }
    
    class Entry {
        +uuid account_id
        +string entryable_type
        +uuid entryable_id
        +belongs_to entryable
        +belongs_to account
        +sync_account_later()
        +lock_saved_attributes!()
    }
    
    class Category {
        +string name
        +string classification
        +string color
        +belongs_to family
    }
    
    class Merchant {
        +string name
        +string type
        +belongs_to family
    }
    
    Transaction ||--|| Entry : "as entryable"
    Transaction }o--|| Category : "category_id"
    Transaction }o--|| Merchant : "merchant_id"
```

**Sources:** [db/schema.rb:730-740](), [app/controllers/transactions_controller.rb:116-126](), [app/models/account.rb:11]()

### Trade Implementation

Trades represent investment transactions involving securities with quantity and price information.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `security_id` | `uuid` | References Security being traded |
| `qty` | `decimal(19,4)` | Quantity traded |
| `price` | `decimal(19,4)` | Price per unit |
| `currency` | `string` | Trading currency |

**Sources:** [db/schema.rb:720-729]()

### Valuation Implementation  

Valuations represent periodic asset valuations for tracking account values over time without specific transaction details.

**Sources:** [db/schema.rb:785-789]()

## Entry Lifecycle and Processing

### Creation Process

The entry creation process follows a consistent pattern across all entry types:

1. **Account Resolution**: Find account via `Current.family.accounts.find(params.dig(:entry, :account_id))`
2. **Entry Building**: Create new entry via `account.entries.new(entry_params)`
3. **Nature Processing**: Convert nature (`inflow`/`outflow`) to signed amount
4. **Polymorphic Assignment**: Set `entryable_type` and build `entryable_attributes`
5. **Validation**: Model validations and business rules
6. **Balance Impact**: Account balance automatically recalculated
7. **Async Processing**: `entry.sync_account_later` triggers `SyncJob`
8. **Attribute Locking**: `entry.lock_saved_attributes!` protects synced data

**Sources:** [app/controllers/transactions_controller.rb:56-74](), [app/controllers/transactions_controller.rb:128-142]()

### Update and Modification

Entry updates support partial modifications while maintaining data integrity:

```mermaid
sequenceDiagram
    participant UI as "transactions/show.html.erb"
    participant TC as "TransactionsController"
    participant E as "Entry"
    participant T as "Transaction"
    participant RN as "needs_rule_notification?"
    participant SJ as "SyncJob"
    
    UI->>TC: "PATCH /transactions/:id"
    TC->>E: "update(entry_params)"
    E->>T: "update entryable_attributes"
    T-->>E: "validation success"
    E-->>TC: "update successful"
    
    alt Category changed
        TC->>RN: "saved_change_to_category_id?"
        RN-->>TC: "flash[:cta] category_rule"
    end
    
    TC->>E: "sync_account_later"
    E->>SJ: "SyncJob.perform_later"
    TC->>E: "lock_saved_attributes!"
    TC->>T: "lock_attr!(:tag_ids)"
    TC-->>UI: "turbo_stream.replace"
```

**Sources:** [app/controllers/transactions_controller.rb:76-109](), [app/controllers/transactions_controller.rb:116-126]()

### Data Integrity Features

The system implements several data integrity mechanisms:

- **Locked Attributes**: `locked_attributes` jsonb field prevents modification of synced data
- **Validation Rules**: Model-level validations ensure data consistency  
- **Exclusion Flag**: `excluded` boolean allows filtering from calculations
- **Async Sync**: Background jobs handle related updates without blocking user interactions

**Sources:** [app/controllers/transactions_controller.rb:137-140](), [app/controllers/transactions_controller.rb:165-166]()

## User Interface and Controllers

### Transaction Management

The `TransactionsController` provides the primary interface for transaction entry management:

#### Key Actions

| Action | Route | Purpose |
|--------|-------|---------|
| `index` | `GET /transactions` | List and filter transactions |
| `show` | `GET /transactions/:id` | View/edit transaction details |
| `create` | `POST /transactions` | Create new transaction |
| `update` | `PATCH /transactions/:id` | Update existing transaction |
| `destroy` | `DELETE /transactions/:id` | Delete transaction |
| `clear_filter` | `DELETE /transactions/clear_filter` | Remove search filters |

Additional routes for bulk operations:
- `POST /transactions/bulk_deletion` - Bulk delete transactions
- `GET /transactions/bulk_update/new` - Bulk edit form  
- `POST /transactions/bulk_update` - Execute bulk updates

**Sources:** [config/routes.rb:118-130](), [app/controllers/transactions_controller.rb]()

#### Advanced Filtering and Search System

The transaction index implements sophisticated filtering through the `Transaction::Search` class:

```mermaid
flowchart TD
    REQ["GET /transactions"] --> store_params["store_params!"]
    store_params --> search_params["search_params"]
    search_params --> TSearch["Transaction::Search.new"]
    
    TSearch --> transactions_scope["transactions_scope"]
    transactions_scope --> reverse_chron["reverse_chronological"] 
    reverse_chron --> includes["includes associations"]
    includes --> pagy["pagy pagination"]
    
    subgraph "Search Parameters"
        start_date["start_date"]
        end_date["end_date"]
        search_text["search"]
        amount["amount + amount_operator"]
        account_ids["account_ids[]"]
        categories["categories[]"]
        merchants["merchants[]"]
        types["types[]"]
        tags["tags[]"]
        active_accounts["active_accounts_only"]
    end
    
    search_params --> start_date
    search_params --> end_date
    search_params --> search_text
    search_params --> amount
    search_params --> account_ids
    search_params --> categories
    search_params --> merchants
    search_params --> types
    search_params --> tags
    search_params --> active_accounts
    
    subgraph "Session Persistence"
        session["Current.session"]
        prev_params["prev_transaction_page_params"]
        session --> prev_params
    end
    
    store_params --> session
```

**Sources:** [app/controllers/transactions_controller.rb:12-25](), [app/controllers/transactions_controller.rb:144-163](), [app/controllers/transactions_controller.rb:165-192]()

#### Bulk Operations Support

The interface supports bulk selection and operations through JavaScript controllers:

- **Bulk Selection**: Multi-select transactions using checkboxes
- **Bulk Edit**: Update multiple transactions simultaneously  
- **Bulk Delete**: Remove multiple transactions at once

**Sources:** [app/javascript/controllers/bulk_select_controller.js](), [app/views/transactions/_selection_bar.html.erb]()

### Entry Form Processing and UI Components

Transaction forms handle polymorphic entry creation with sophisticated form processing:

```mermaid
flowchart TD
    FORM["transactions/show.html.erb"] --> auto_submit["auto-submit-form"]
    auto_submit --> entry_params["entry_params method"]
    entry_params --> nature_proc["Nature Processing"]
    
    nature_proc -->|"inflow"| neg_amount["signed_amount = -amount"]
    nature_proc -->|"outflow"| pos_amount["signed_amount = +amount"]
    
    neg_amount --> merge["entry_params.merge"]
    pos_amount --> merge
    
    merge --> entryable_attrs["entryable_attributes"]
    entryable_attrs --> create["account.entries.new"]
    
    create --> validate["entry.save"]
    validate --> sync_later["entry.sync_account_later"]
    validate --> lock["entry.lock_saved_attributes!"]
    
    subgraph "Form Fields"
        name_field["name text_field"]
        date_field["date date_field"] 
        nature_select["nature select"]
        amount_field["amount money_field"]
        category_select["category_id collection_select"]
        merchant_select["merchant_id collection_select"]
        tag_select["tag_ids select multiple"]
        notes_area["notes text_area"]
        excluded_toggle["excluded toggle"]
    end
    
    subgraph "Entryable Attributes"
        category_id["category_id"]
        merchant_id["merchant_id"] 
        tag_ids["tag_ids[]"]
        kind["kind"]
    end
    
    entryable_attrs --> category_id
    entryable_attrs --> merchant_id
    entryable_attrs --> tag_ids
    entryable_attrs --> kind
```

**Sources:** [app/controllers/transactions_controller.rb:128-142](), [app/views/transactions/show.html.erb:14-47](), [app/views/transactions/show.html.erb:69-88]()

## Performance and Caching

### Query Optimization

The system implements several performance optimizations:

- **Eager Loading**: Includes related associations in single queries
- **Result Caching**: Caches expensive query results with invalidation
- **Index Usage**: Database indexes on common query patterns
- **Default Periods**: Limits initial queries to recent data

**Sources:** [app/controllers/transactions_controller.rb:49-75](), [app/controllers/transactions_controller.rb:245-260]()

### Background Processing

Entry operations trigger asynchronous processing to maintain responsiveness:

- **Account Sync**: Balance recalculation via `SyncJob`
- **Rules Processing**: Automatic categorization and rule application
- **Data Enrichment**: External data fetching and enhancement

**Sources:** [app/controllers/transactions_controller.rb:137](), [app/controllers/transactions_controller.rb:164]()

---

# Page: Securities and Investments

# Securities and Investments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/provider/security_concept.rb](app/models/provider/security_concept.rb)
- [app/models/provider/synth.rb](app/models/provider/synth.rb)
- [app/models/security.rb](app/models/security.rb)
- [app/models/security/provided.rb](app/models/security/provided.rb)
- [app/models/security/synth_combobox_option.rb](app/models/security/synth_combobox_option.rb)
- [app/views/securities/_combobox_security.turbo_stream.erb](app/views/securities/_combobox_security.turbo_stream.erb)
- [test/test_helper.rb](test/test_helper.rb)

</details>



## Purpose and Scope

This document covers the securities and investments system in Maybe, which manages individual securities (stocks, ETFs, bonds, etc.), their metadata, pricing data, and integration with external financial data providers. The system enables users to track investment positions, fetch real-time and historical prices, and search for securities across global exchanges.

For information about investment account management and trade processing, see [Financial Entries System](#3.3). For account-level investment tracking, see [Account Management](#6.1).

## Security Model Architecture

The `Security` model serves as the central entity for representing tradeable securities, with support for global exchanges and external data provider integration.

```mermaid
graph TB
    subgraph "Security Domain"
        Security["Security<br/>ticker, name, logo_url<br/>exchange_operating_mic"]
        SecurityPrice["Security::Price<br/>date, price, currency"]
        Trade["Trade<br/>Investment transactions"]
    end
    
    subgraph "Provider Integration"
        SecurityProvided["Security::Provided<br/>External data fetching"]
        ProviderSynth["Provider::Synth<br/>Synth Finance API"]
        SecurityConcept["Provider::SecurityConcept<br/>Interface definition"]
    end
    
    subgraph "UI Components"
        ComboboxOption["Security::SynthComboboxOption<br/>Search display model"]
        ComboboxView["_combobox_security.turbo_stream.erb<br/>Search result template"]
    end
    
    Security ||--o{ SecurityPrice : "has_many :prices"
    Security ||--o{ Trade : "has_many :trades"
    Security --|> SecurityProvided : "includes"
    
    SecurityProvided --> ProviderSynth : "uses"
    ProviderSynth --|> SecurityConcept : "implements"
    
    Security --> ComboboxOption : "to_combobox_option"
    ComboboxOption --> ComboboxView : "rendered_by"
```

The `Security` model includes core attributes for identification and display:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `ticker` | String | Security symbol (e.g., "AAPL") |
| `name` | String | Full security name |
| `logo_url` | String | Company/fund logo for UI |
| `exchange_operating_mic` | String | Market Identifier Code for exchange |
| `country_code` | String | ISO country code |
| `offline` | Boolean | Whether security is available for trading |

Sources: [app/models/security.rb:1-35]()

## Provider System Integration

The securities system uses a provider architecture to fetch external data through the `Security::Provided` concern and `Provider::SecurityConcept` interface.

```mermaid
graph LR
    subgraph "Provider Registry"
        Registry["Provider::Registry<br/>for_concept(:securities)"]
        SynthProvider["Provider::Synth<br/>api_key, base_url"]
    end
    
    subgraph "Security Operations"
        SearchSecurities["search_securities()<br/>symbol, country, exchange"]
        FetchInfo["fetch_security_info()<br/>name, logo, description"]
        FetchPrice["fetch_security_price()<br/>single date price"]
        FetchPrices["fetch_security_prices()<br/>date range prices"]
    end
    
    subgraph "Response Models"
        SecurityData["Security Data<br/>symbol, name, logo_url"]
        SecurityInfo["SecurityInfo Data<br/>detailed metadata"]
        PriceData["Price Data<br/>date, price, currency"]
    end
    
    Registry --> SynthProvider
    SynthProvider --> SearchSecurities
    SynthProvider --> FetchInfo
    SynthProvider --> FetchPrice
    SynthProvider --> FetchPrices
    
    SearchSecurities --> SecurityData
    FetchInfo --> SecurityInfo
    FetchPrice --> PriceData
    FetchPrices --> PriceData
```

The provider system defines standard interfaces through data structures:

- `Provider::SecurityConcept::Security` - Basic security information
- `Provider::SecurityConcept::SecurityInfo` - Detailed metadata 
- `Provider::SecurityConcept::Price` - Price point data

Sources: [app/models/provider/security_concept.rb:1-23](), [app/models/security/provided.rb:6-37]()

## Security Data Management

### Price Fetching and Caching

The system implements intelligent price fetching with local caching to minimize external API calls:

```mermaid
graph TD
    subgraph "Price Request Flow"
        Request["find_or_fetch_price()<br/>date, cache"]
        CheckLocal["prices.find_by(date)"]
        CheckProvider["provider.present?"]
        FetchExternal["provider.fetch_security_price()"]
        CreatePrice["Security::Price.find_or_create_by!()"]
    end
    
    subgraph "Price Import Flow"
        ImportRequest["import_provider_prices()<br/>start_date, end_date"]
        PriceImporter["Security::Price::Importer<br/>bulk import process"]
        BatchFetch["fetch_security_prices()<br/>date range"]
    end
    
    Request --> CheckLocal
    CheckLocal -->|"found"| ReturnPrice["Return cached price"]
    CheckLocal -->|"not found"| CheckProvider
    CheckProvider -->|"available"| FetchExternal
    FetchExternal --> CreatePrice
    CreatePrice --> ReturnPrice
    
    ImportRequest --> PriceImporter
    PriceImporter --> BatchFetch
    BatchFetch --> CreatePrice
```

Key methods for price management:

- `find_or_fetch_price(date:, cache:)` - Single price retrieval with caching [app/models/security/provided.rb:39-62]()
- `import_provider_prices(start_date:, end_date:, clear_cache:)` - Bulk price import [app/models/security/provided.rb:93-106]()
- `import_provider_details(clear_cache:)` - Security metadata import [app/models/security/provided.rb:64-91]()

Sources: [app/models/security/provided.rb:39-106]()

### Security Information Management

The system maintains both local and provider-sourced metadata:

| Local Fields | Provider Fields | Purpose |
|--------------|-----------------|---------|
| `ticker` | `symbol` | Security identifier |
| `name` | `name` | Display name |
| `logo_url` | `logo_url` | Brand imagery |
| `exchange_operating_mic` | `exchange_operating_mic` | Exchange identification |

The `import_provider_details` method updates local fields from provider data, with conditional fetching to avoid unnecessary API calls when data already exists locally.

Sources: [app/models/security/provided.rb:64-91]()

## Search and Selection Interface

### Security Search Implementation

The system provides real-time security search through the provider system:

```mermaid
graph TB
    subgraph "Search Request"
        SearchCall["Security.search_provider()<br/>symbol, country_code, exchange_mic"]
        ProviderSearch["provider.search_securities()"]
        SynthAPI["Synth API<br/>/tickers/search"]
    end
    
    subgraph "Response Processing"
        MapResponse["Map provider_security data"]
        CreateSecurity["Security.new()<br/>domain model"]
        ComboboxOption["to_combobox_option()"]
    end
    
    subgraph "UI Display"
        ComboboxView["_combobox_security.turbo_stream.erb"]
        SecurityDisplay["Logo + Name + Ticker<br/>Exchange + Country Flag"]
    end
    
    SearchCall --> ProviderSearch
    ProviderSearch --> SynthAPI
    SynthAPI --> MapResponse
    MapResponse --> CreateSecurity
    CreateSecurity --> ComboboxOption
    ComboboxOption --> ComboboxView
    ComboboxView --> SecurityDisplay
```

The search flow creates temporary `Security` instances for display without persisting them to the database, allowing users to browse available securities before selection.

Sources: [app/models/security/provided.rb:12-36](), [app/models/security/synth_combobox_option.rb:1-13]()

### Combobox Integration

The `Security::SynthComboboxOption` model provides a clean interface for UI integration:

```ruby
# Example combobox option structure
{
  id: "AAPL|XNAS",                    # symbol|exchange_mic
  symbol: "AAPL",
  name: "Apple Inc.",
  logo_url: "https://example.com/logo.png",
  exchange_operating_mic: "XNAS",
  country_code: "US"
}
```

The UI template renders each option with logo, name, ticker, exchange, and country flag for visual identification.

Sources: [app/models/security/synth_combobox_option.rb:1-13](), [app/views/securities/_combobox_security.turbo_stream.erb:1-24]()

## External Data Sources

### Synth Finance Provider

The primary external provider is Synth Finance, implemented in `Provider::Synth` with the following capabilities:

| API Endpoint | Purpose | Parameters |
|--------------|---------|------------|
| `/tickers/search` | Security search | name, country_code, mic_code |
| `/tickers/{symbol}` | Security details | symbol, operating_mic |
| `/tickers/{symbol}/open-close` | Price data | symbol, start_date, end_date |
| `/user` | API usage/health | - |

```mermaid
graph LR
    subgraph "Synth API Integration"
        SynthClient["Faraday HTTP Client<br/>Bearer token auth"]
        RetryLogic["Retry Logic<br/>max: 2, backoff"]
        ErrorHandling["Provider::Synth::Error<br/>Exception wrapping"]
    end
    
    subgraph "API Methods"
        SearchAPI["search_securities()<br/>25 result limit"]
        InfoAPI["fetch_security_info()<br/>detailed metadata"]
        PriceAPI["fetch_security_prices()<br/>paginated results"]
        UsageAPI["usage()<br/>API limits"]
    end
    
    subgraph "Data Processing"
        Pagination["paginate()<br/>handle multi-page"]
        DataMapping["Map JSON to Data objects"]
        ErrorLogging["Rails.logger + Sentry"]
    end
    
    SynthClient --> SearchAPI
    SynthClient --> InfoAPI
    SynthClient --> PriceAPI
    SynthClient --> UsageAPI
    
    SearchAPI --> DataMapping
    InfoAPI --> DataMapping
    PriceAPI --> Pagination
    Pagination --> DataMapping
    
    ErrorHandling --> ErrorLogging
```

The provider includes robust error handling with Sentry integration for monitoring API failures and data quality issues.

Sources: [app/models/provider/synth.rb:1-250]()

### Configuration and Environment

The Synth provider is configured through environment variables:

- `SYNTH_API_KEY` - Authentication token
- `SYNTH_URL` - API base URL (defaults to production)

Provider health and usage monitoring is available through the `healthy?` and `usage()` methods for operational monitoring.

Sources: [app/models/provider/synth.rb:13-37](), [test/test_helper.rb:31]()

---

# Page: User Interface and Frontend

# User Interface and Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/helpers/application_helper.rb](app/helpers/application_helper.rb)
- [app/javascript/controllers/hotkey_controller.js](app/javascript/controllers/hotkey_controller.js)
- [app/javascript/controllers/list_keyboard_navigation_controller.js](app/javascript/controllers/list_keyboard_navigation_controller.js)
- [app/views/accounts/new.html.erb](app/views/accounts/new.html.erb)
- [app/views/layouts/application.html.erb](app/views/layouts/application.html.erb)
- [config/locales/models/account/en.yml](config/locales/models/account/en.yml)
- [config/locales/views/layout/en.yml](config/locales/views/layout/en.yml)

</details>



This document covers the frontend architecture, responsive design system, and user interface components of the Maybe personal finance application. The frontend is built using Ruby on Rails views with ERB templates, Stimulus controllers for JavaScript behavior, and Tailwind CSS for styling.

For detailed information about specific UI subsystems, see [Application Layout and Navigation](#4.1), [Dashboard and Financial Visualization](#4.2), and [Forms and UI Components](#4.3).

## Frontend Architecture Overview

The Maybe application uses a server-rendered architecture with progressive enhancement through Stimulus controllers. The frontend follows a component-based approach with reusable UI elements and a consistent design system.

```mermaid
graph TB
    subgraph "Layout System"
        APP_LAYOUT["application.html.erb"]
        SHARED_LAYOUT["layouts/shared/htmldoc"]
        MOBILE_NAV["Mobile Navigation"]
        DESKTOP_NAV["Desktop Navigation"]
        SIDEBAR_LEFT["Left Sidebar"]
        SIDEBAR_RIGHT["Right Sidebar (AI Chat)"]
    end
    
    subgraph "Component Architecture"
        BUTTON_COMP["ButtonComponent"]
        ICON_COMP["FilledIconComponent"]
        LINK_COMP["LinkComponent"]
        FORM_BUILDER["StyledFormBuilder"]
        PARTIALS["View Partials"]
    end
    
    subgraph "Helper System"
        APP_HELPER["ApplicationHelper"]
        ICON_HELPER["icon() method"]
        MONEY_HELPER["format_money()"]
        DATE_HELPER["format_date()"]
        FORM_HELPER["styled_form_with()"]
    end
    
    subgraph "Asset Pipeline"
        TAILWIND["Tailwind CSS"]
        LUCIDE["Lucide Icons"]
        CUSTOM_SVG["Custom SVG Icons"]
        LOGO_ASSETS["Logo Assets"]
    end
    
    subgraph "JavaScript Layer"
        STIMULUS["Stimulus Controllers"]
        APP_LAYOUT_CTRL["app-layout_controller"]
        CHAT_CTRL["chat_controller"]
        HOTKEY_CTRL["hotkey_controller"]
        LIST_NAV_CTRL["list-keyboard-navigation_controller"]
    end
    
    APP_LAYOUT --> MOBILE_NAV
    APP_LAYOUT --> DESKTOP_NAV
    APP_LAYOUT --> SIDEBAR_LEFT
    APP_LAYOUT --> SIDEBAR_RIGHT
    
    APP_HELPER --> ICON_HELPER
    APP_HELPER --> MONEY_HELPER
    APP_HELPER --> DATE_HELPER
    APP_HELPER --> FORM_HELPER
    
    ICON_HELPER --> LUCIDE
    ICON_HELPER --> CUSTOM_SVG
    ICON_HELPER --> BUTTON_COMP
    
    FORM_HELPER --> FORM_BUILDER
    
    APP_LAYOUT --> STIMULUS
    STIMULUS --> APP_LAYOUT_CTRL
    STIMULUS --> CHAT_CTRL
    STIMULUS --> HOTKEY_CTRL
    STIMULUS --> LIST_NAV_CTRL
```

**Sources:** [app/views/layouts/application.html.erb:1-164](), [app/helpers/application_helper.rb:1-123]()

## Responsive Layout System

The application uses a flexible layout system that adapts between mobile and desktop experiences with different navigation patterns and sidebar behaviors.

```mermaid
graph TB
    subgraph "Mobile Layout (lg:hidden)"
        MOBILE_TOP["Top Navigation Bar"]
        MOBILE_SIDEBAR["Slide-out Sidebar"]
        MOBILE_CONTENT["Main Content"]
        MOBILE_BOTTOM["Bottom Tab Navigation"]
    end
    
    subgraph "Desktop Layout (hidden lg:block)"
        DESKTOP_LEFT_NAV["Left Navigation (84px)"]
        DESKTOP_LEFT_SIDEBAR["Left Sidebar (320px max)"]
        DESKTOP_CONTENT["Main Content (max-w-5xl)"]
        DESKTOP_RIGHT_SIDEBAR["Right Sidebar (400px max)"]
    end
    
    subgraph "Navigation Items"
        NAV_HOME["Home (pie-chart icon)"]
        NAV_TRANSACTIONS["Transactions (credit-card icon)"]
        NAV_BUDGETS["Budgets (map icon)"]
        NAV_ASSISTANT["Assistant (icon-assistant, mobile only)"]
    end
    
    subgraph "Sidebar Content"
        ACCOUNT_TABS["Account Sidebar Tabs"]
        TRIAL_BANNER["Trial Status Banner"]
        CHAT_FRAME["AI Chat Interface"]
        USER_MENU["User Menu"]
    end
    
    MOBILE_TOP --> NAV_HOME
    MOBILE_TOP --> NAV_TRANSACTIONS
    MOBILE_BOTTOM --> NAV_ASSISTANT
    
    DESKTOP_LEFT_NAV --> NAV_HOME
    DESKTOP_LEFT_NAV --> NAV_TRANSACTIONS
    DESKTOP_LEFT_NAV --> NAV_BUDGETS
    
    DESKTOP_LEFT_SIDEBAR --> ACCOUNT_TABS
    DESKTOP_LEFT_SIDEBAR --> TRIAL_BANNER
    DESKTOP_RIGHT_SIDEBAR --> CHAT_FRAME
    
    MOBILE_SIDEBAR --> ACCOUNT_TABS
```

**Sources:** [app/views/layouts/application.html.erb:1-8](), [app/views/layouts/application.html.erb:34-43](), [app/views/layouts/application.html.erb:45-72](), [app/views/layouts/application.html.erb:157-162]()

## Component System and UI Elements

The application uses a combination of Rails components and view partials to create reusable UI elements with consistent styling and behavior.

| Component Type | Implementation | Purpose |
|----------------|----------------|---------|
| `ButtonComponent` | Ruby component class | Standardized buttons with variants (icon, primary, etc.) |
| `FilledIconComponent` | Ruby component class | Icons with colored backgrounds |
| `LinkComponent` | Ruby component class | Styled navigation links |
| `StyledFormBuilder` | Form builder class | Consistent form styling |
| View Partials | ERB templates | Reusable UI fragments |

### Icon System

The icon system provides flexible icon rendering with multiple sources and styling options:

```mermaid
graph LR
    ICON_METHOD["icon() helper method"]
    
    subgraph "Icon Sources"
        LUCIDE_ICONS["Lucide Icons (lucide_icon)"]
        CUSTOM_SVG["Custom SVG (inline_svg_tag)"]
    end
    
    subgraph "Icon Variants"
        REGULAR_ICON["Regular Icon"]
        BUTTON_ICON["Button Icon (as_button: true)"]
    end
    
    subgraph "Icon Properties"
        SIZES["Sizes: xs, sm, md, lg, xl, 2xl"]
        COLORS["Colors: default, white, success, warning, destructive"]
        CUSTOM_FLAG["Custom flag for SVG files"]
    end
    
    ICON_METHOD --> LUCIDE_ICONS
    ICON_METHOD --> CUSTOM_SVG
    ICON_METHOD --> REGULAR_ICON
    ICON_METHOD --> BUTTON_ICON
    
    ICON_METHOD --> SIZES
    ICON_METHOD --> COLORS
    ICON_METHOD --> CUSTOM_FLAG
```

**Sources:** [app/helpers/application_helper.rb:9-28]()

## Data Formatting and Localization

The application provides comprehensive helpers for formatting financial data and dates according to user preferences and localization settings.

### Money and Currency Formatting

```mermaid
graph TB
    subgraph "Money Formatting System"
        FORMAT_MONEY["format_money() helper"]
        MONEY_CLASS["Money.new() object"]
        TOTALS_BY_CURRENCY["totals_by_currency() helper"]
    end
    
    subgraph "Currency Operations"
        GROUP_BY_CURRENCY["Group by currency"]
        CALCULATE_TOTAL["calculate_total() private method"]
        NEGATE_OPTION["Negate option for totals"]  
    end
    
    subgraph "Display Options"
        MONEY_FORMAT["Money#format() options"]
        SEPARATOR["Separator (default: ' | ')"]
        COLLECTION_HANDLING["Collection processing"]
    end
    
    FORMAT_MONEY --> MONEY_CLASS
    FORMAT_MONEY --> MONEY_FORMAT
    
    TOTALS_BY_CURRENCY --> GROUP_BY_CURRENCY
    TOTALS_BY_CURRENCY --> CALCULATE_TOTAL
    TOTALS_BY_CURRENCY --> SEPARATOR
    
    CALCULATE_TOTAL --> NEGATE_OPTION
    CALCULATE_TOTAL --> COLLECTION_HANDLING
```

**Sources:** [app/helpers/application_helper.rb:65-76](), [app/helpers/application_helper.rb:112-116]()

### Date Formatting

The date formatting system supports both I18n localization and custom family-specific date formats:

```mermaid
graph LR
    FORMAT_DATE["format_date() helper"]
    
    subgraph "Format Sources"
        FAMILY_FORMAT["Current.family.date_format"]
        I18N_FORMAT["I18n.l() localization"]
        STRFTIME["Date#strftime()"]
    end
    
    subgraph "Format Options"
        FORMAT_PARAM["format parameter"]
        FORMAT_CODE["format_code option"]
        DEFAULT_FORMAT["default format"]
    end
    
    FORMAT_DATE --> FAMILY_FORMAT
    FORMAT_DATE --> I18N_FORMAT
    FORMAT_DATE --> STRFTIME
    
    FORMAT_DATE --> FORMAT_PARAM
    FORMAT_DATE --> FORMAT_CODE
    FORMAT_DATE --> DEFAULT_FORMAT
```

**Sources:** [app/helpers/application_helper.rb:52-63]()

## Account Type Selection Interface

The account creation interface demonstrates the component-based approach with reusable account type selection components:

```mermaid
graph TB
    subgraph "Account Type Selection"
        NEW_ACCOUNT_VIEW["accounts/new.html.erb"]
        CONTAINER_LAYOUT["accounts/new/container layout"]
        ACCOUNT_TYPE_PARTIAL["_account_type.html.erb partial"]
    end
    
    subgraph "Account Types"
        ASSETS["Asset Accounts"]
        LIABILITIES["Liability Accounts"]
        IMPORT_OPTION["Import Accounts Option"]
    end
    
    subgraph "Asset Account Types"
        DEPOSITORY["Depository"]
        INVESTMENT["Investment"] 
        CRYPTO["Crypto"]
        PROPERTY["Property"]
        VEHICLE["Vehicle"]
        OTHER_ASSET["OtherAsset"]
    end
    
    subgraph "Liability Account Types"
        CREDIT_CARD["CreditCard"]
        LOAN["Loan"]
        OTHER_LIABILITY["OtherLiability"]
    end
    
    subgraph "Account Type Component"
        FILLED_ICON["FilledIconComponent"]
        ACCOUNTABLE_ICON["accountable.icon"]
        ACCOUNTABLE_COLOR["accountable.color"]
        DISPLAY_NAME["accountable.display_name"]
        POLYMORPHIC_PATH["new_polymorphic_path"]
    end
    
    NEW_ACCOUNT_VIEW --> CONTAINER_LAYOUT
    NEW_ACCOUNT_VIEW --> ACCOUNT_TYPE_PARTIAL
    
    NEW_ACCOUNT_VIEW --> ASSETS
    NEW_ACCOUNT_VIEW --> LIABILITIES
    NEW_ACCOUNT_VIEW --> IMPORT_OPTION
    
    ASSETS --> DEPOSITORY
    ASSETS --> INVESTMENT
    ASSETS --> CRYPTO
    ASSETS --> PROPERTY
    ASSETS --> VEHICLE
    ASSETS --> OTHER_ASSET
    
    LIABILITIES --> CREDIT_CARD
    LIABILITIES --> LOAN
    LIABILITIES --> OTHER_LIABILITY
    
    ACCOUNT_TYPE_PARTIAL --> FILLED_ICON
    ACCOUNT_TYPE_PARTIAL --> ACCOUNTABLE_ICON
    ACCOUNT_TYPE_PARTIAL --> ACCOUNTABLE_COLOR
    ACCOUNT_TYPE_PARTIAL --> DISPLAY_NAME
    ACCOUNT_TYPE_PARTIAL --> POLYMORPHIC_PATH
```

**Sources:** [app/views/accounts/new.html.erb:1-37](), [app/views/accounts/_account_type.html.erb:1-11]()

## Utility Functions and Page Management

The helper system includes several utility functions for page state management and content rendering:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `title()` | Set page title | `content_for(:title)` |
| `header_title()` | Set header title | `content_for(:header_title)` |
| `header_description()` | Set header description | `content_for(:header_description)` |
| `page_active?()` | Check active navigation | Path matching logic |
| `markdown()` | Render Markdown content | Redcarpet with HTML renderer |

The `page_active?()` method provides intelligent navigation highlighting:

```mermaid
graph LR
    PAGE_ACTIVE["page_active?(path)"]
    
    subgraph "Active State Logic"
        CURRENT_PAGE["current_page?(path)"]
        PATH_STARTS_WITH["request.path.start_with?(path)"]
        ROOT_EXCEPTION["path != '/' exception"]
    end
    
    PAGE_ACTIVE --> CURRENT_PAGE
    PAGE_ACTIVE --> PATH_STARTS_WITH
    PAGE_ACTIVE --> ROOT_EXCEPTION
```

**Sources:** [app/helpers/application_helper.rb:36-50](), [app/helpers/application_helper.rb:86-109]()

---

# Page: Application Layout and Navigation

# Application Layout and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/helpers/application_helper.rb](app/helpers/application_helper.rb)
- [app/javascript/controllers/hotkey_controller.js](app/javascript/controllers/hotkey_controller.js)
- [app/javascript/controllers/list_keyboard_navigation_controller.js](app/javascript/controllers/list_keyboard_navigation_controller.js)
- [app/views/accounts/new.html.erb](app/views/accounts/new.html.erb)
- [app/views/layouts/application.html.erb](app/views/layouts/application.html.erb)
- [config/locales/models/account/en.yml](config/locales/models/account/en.yml)
- [config/locales/views/layout/en.yml](config/locales/views/layout/en.yml)

</details>



This document covers the main application layout structure, navigation patterns, sidebar management, and responsive design implementation. It focuses on the primary layout template, navigation components, and the interactive behaviors that control layout state and user navigation throughout the application.

For information about specific UI components and form elements, see [Forms and UI Components](#4.3). For dashboard-specific layout and visualization components, see [Dashboard and Financial Visualization](#4.2).

## Layout Structure Overview

The Maybe finance application uses a responsive layout architecture built around a main layout template that adapts between mobile and desktop experiences. The layout is structured as a flex container with conditional sidebars and a central content area.

### Main Layout Architecture

```mermaid
graph TB
    subgraph "application.html.erb"
        AppLayout["app-layout Stimulus Controller<br/>data-controller='app-layout'"]
        
        subgraph "Mobile Layout (lg:hidden)"
            MobileNav["Mobile Top Navigation<br/>Panel Toggle + Logo + User Menu"]
            MobileSidebar["Mobile Sidebar Overlay<br/>data-app-layout-target='mobileSidebar'"]
            MobileBottomNav["Mobile Bottom Navigation<br/>Nav Items Array"]
        end
        
        subgraph "Desktop Layout (hidden lg:block)"
            DesktopNavbar["Desktop Left Navbar<br/>w-[84px] fixed width"]
            LeftSidebar["Left Sidebar<br/>data-app-layout-target='leftSidebar'"]
            RightSidebar["Right Sidebar<br/>data-app-layout-target='rightSidebar'"]
        end
        
        subgraph "Shared Components"
            MainContent["Main Content Area<br/>data-app-layout-target='content'"]
            Breadcrumbs["Breadcrumbs Component<br/>layouts/shared/breadcrumbs"]
            UserMenu["User Menu Component<br/>users/user_menu"]
        end
    end
    
    AppLayout --> MobileNav
    AppLayout --> DesktopNavbar
    AppLayout --> LeftSidebar
    AppLayout --> RightSidebar
    AppLayout --> MainContent
    
    MobileNav --> UserMenu
    DesktopNavbar --> UserMenu
    MainContent --> Breadcrumbs
    
    MobileSidebar -.-> AccountSidebarTabs["accounts/account_sidebar_tabs"]
    LeftSidebar -.-> AccountSidebarTabs
```

Sources: [app/views/layouts/application.html.erb:1-164]()

### Content Structure and Responsive Behavior

The layout employs a mobile-first responsive design with distinct layouts for different screen sizes:

| Component | Mobile (< lg) | Desktop (≥ lg) | Purpose |
|-----------|---------------|----------------|---------|
| Top Navigation | Visible | Hidden | Mobile hamburger menu, logo, user menu |
| Left Navbar | Hidden | Fixed 84px width | Primary navigation icons |
| Left Sidebar | Overlay | Toggleable width | Account navigation and filters |
| Right Sidebar | Hidden | Toggleable width | AI chat interface |
| Bottom Navigation | Visible | Hidden | Mobile tab navigation |
| Main Content | Full width | Center with max-width | Primary content area |

The layout uses CSS classes and Stimulus controllers to manage state transitions and responsive behavior.

Sources: [app/views/layouts/application.html.erb:13-18](), [app/views/layouts/application.html.erb:75-78](), [app/views/layouts/application.html.erb:135-138]()

## Navigation Components and Hierarchy

The navigation system is built around configurable navigation item arrays and reusable components that adapt to different contexts.

### Navigation Item Configuration

```mermaid
graph LR
    subgraph "Navigation Configuration"
        MobileNavItems["mobile_nav_items Array<br/>Lines 1-6"]
        DesktopNavItems["desktop_nav_items Array<br/>Line 8"]
        
        subgraph "Nav Item Structure"
            NavItemProps["name: String<br/>path: String<br/>icon: String<br/>icon_custom: Boolean<br/>active: Boolean<br/>mobile_only: Boolean"]
        end
    end
    
    subgraph "Navigation Components"
        NavItemPartial["layouts/shared/nav_item<br/>Partial Component"]
        AccountSidebarTabs["accounts/account_sidebar_tabs<br/>Sidebar Navigation"]
        UserMenuComponent["users/user_menu<br/>User Actions"]
    end
    
    subgraph "Helper Functions"
        PageActiveHelper["page_active? Helper<br/>application_helper.rb:48-50"]
        IconHelper["icon Helper<br/>application_helper.rb:9-28"]
    end
    
    MobileNavItems --> NavItemPartial
    DesktopNavItems --> NavItemPartial
    NavItemProps --> PageActiveHelper
    NavItemPartial --> IconHelper
    
    MobileNavItems -.-> DesktopNavItems
```

The navigation items are defined as arrays with structured properties:

- **Home**: Root path with pie-chart icon
- **Transactions**: Transaction list with credit-card icon  
- **Budgets**: Budget management with map icon
- **Assistant**: AI chat interface (mobile-only)

Sources: [app/views/layouts/application.html.erb:1-8](), [app/helpers/application_helper.rb:48-50](), [app/helpers/application_helper.rb:9-28]()

### Navigation Rendering and State Management

```mermaid
graph TB
    subgraph "Desktop Navigation Flow"
        DesktopNavbar["Desktop Left Navbar<br/>lines 46-72"]
        DesktopNavList["Navigation List<br/>lines 54-60"]
        NavItemLoop["nav_item Loop<br/>lines 55-59"]
        NavItemPartial["layouts/shared/nav_item<br/>Rendered Component"]
    end
    
    subgraph "Mobile Navigation Flow"
        MobileTopNav["Mobile Top Navigation<br/>lines 35-43"]
        MobileBottomNav["Mobile Bottom Navigation<br/>lines 158-162"]
        MobileSidebarOverlay["Mobile Sidebar Overlay<br/>lines 19-32"]
    end
    
    subgraph "State Management"
        AppLayoutController["app-layout Stimulus Controller"]
        SidebarToggle["Sidebar Toggle Actions<br/>openMobileSidebar<br/>closeMobileSidebar<br/>toggleLeftSidebar<br/>toggleRightSidebar"]
        UserPreferences["Current.user.show_sidebar?<br/>Current.user.show_ai_sidebar?"]
    end
    
    DesktopNavbar --> DesktopNavList
    DesktopNavList --> NavItemLoop
    NavItemLoop --> NavItemPartial
    
    AppLayoutController --> SidebarToggle
    SidebarToggle --> UserPreferences
    
    MobileTopNav -.-> AppLayoutController
    MobileSidebarOverlay -.-> AppLayoutController
```

Sources: [app/views/layouts/application.html.erb:46-72](), [app/views/layouts/application.html.erb:35-43](), [app/views/layouts/application.html.erb:158-162]()

## Sidebar Management System

The application implements a dual-sidebar system with different content and behavior patterns for left and right sidebars.

### Left Sidebar (Account Navigation)

The left sidebar primarily contains account navigation and is controlled by user preferences:

```mermaid
graph TB
    subgraph "Left Sidebar State"
        UserPref["Current.user.show_sidebar?"]
        ExpandedClass["expanded_sidebar_class<br/>'w-full'"]
        CollapsedClass["collapsed_sidebar_class<br/>'w-0'"]
        SidebarContent["Default: account_sidebar_tabs<br/>Custom: yield :sidebar"]
    end
    
    subgraph "Account Navigation"
        AccountSidebarTabs["accounts/account_sidebar_tabs"]
        FamilyAccounts["Current.family accounts"]
        AccountGroupTab["@account_group_tab filter"]
    end
    
    subgraph "Trial Banner"
        TrialCheck["Current.family.trialing?"]
        SelfHostedCheck["!self_hosted?"]
        TrialBanner["Free Trial Banner<br/>Days Remaining<br/>Upgrade Link"]
    end
    
    UserPref --> ExpandedClass
    UserPref --> CollapsedClass
    SidebarContent --> AccountSidebarTabs
    AccountSidebarTabs --> FamilyAccounts
    AccountSidebarTabs --> AccountGroupTab
    
    TrialCheck --> TrialBanner
    SelfHostedCheck --> TrialBanner
```

The left sidebar supports custom content through Rails' `content_for` mechanism, defaulting to account navigation when no custom content is provided.

Sources: [app/views/layouts/application.html.erb:74-110](), [app/views/layouts/application.html.erb:80-86](), [app/views/layouts/application.html.erb:88-107]()

### Right Sidebar (AI Chat Interface)

The right sidebar is dedicated to the AI chat system and includes conditional access controls:

```mermaid
graph TB
    subgraph "Right Sidebar Structure"
        RightSidebarContainer["Right Sidebar Container<br/>max-w-[400px]"]
        ChatContainer["chat-container<br/>data-controller='chat hotkey'<br/>data-turbo_permanent='true'"]
        ChatFrame["Turbo Frame<br/>chat_frame with lazy loading"]
    end
    
    subgraph "AI Access Control"
        AIEnabled["Current.user.ai_enabled?"]
        ConsentOverlay["AI Consent Overlay<br/>chats/ai_consent"]
        BackdropBlur["backdrop-blur-lg overlay"]
    end
    
    subgraph "State Management"
        ShowAISidebar["Current.user.show_ai_sidebar?"]
        RightSidebarToggle["toggleRightSidebar action"]
    end
    
    RightSidebarContainer --> ChatContainer
    ChatContainer --> ChatFrame
    
    AIEnabled --> ConsentOverlay
    ConsentOverlay --> BackdropBlur
    
    ShowAISidebar --> RightSidebarContainer
    RightSidebarToggle --> ShowAISidebar
```

Sources: [app/views/layouts/application.html.erb:134-155](), [app/views/layouts/application.html.erb:140-147](), [app/views/layouts/application.html.erb:149-153]()

## Responsive Design Patterns

The layout implements several responsive design patterns to provide optimal experiences across device types.

### Breakpoint Strategy

The application uses Tailwind CSS's `lg:` breakpoint as the primary responsive boundary:

| Screen Size | Navigation Pattern | Sidebar Behavior | Content Layout |
|-------------|-------------------|------------------|----------------|
| Mobile (< 1024px) | Top bar + Bottom tabs | Overlay modal | Full width |
| Desktop (≥ 1024px) | Fixed left navbar | Side panels | Centered with sidebars |

### Mobile-Specific Components

```mermaid
graph LR
    subgraph "Mobile Navigation Stack"
        MobileTopBar["Mobile Top Bar<br/>Hamburger + Logo + User"]
        MobileSidebarModal["Mobile Sidebar Modal<br/>Overlay with backdrop"]
        MobileBottomTabs["Mobile Bottom Tabs<br/>Primary actions"]
    end
    
    subgraph "Mobile Interactions"
        HamburgerAction["openMobileSidebar<br/>data-action"]
        CloseAction["closeMobileSidebar<br/>X button"]
        SafeAreaInsets["env(safe-area-inset-*)<br/>iOS notch support"]
    end
    
    MobileTopBar --> HamburgerAction
    MobileSidebarModal --> CloseAction
    MobileBottomTabs --> SafeAreaInsets
    
    HamburgerAction -.-> MobileSidebarModal
    CloseAction -.-> MobileTopBar
```

Sources: [app/views/layouts/application.html.erb:35-43](), [app/views/layouts/application.html.erb:19-32](), [app/views/layouts/application.html.erb:158-162]()

## Interactive Components and Controllers

The layout relies on Stimulus controllers and helper functions to manage interactive behavior and state transitions.

### Layout Controller Integration

The `app-layout` Stimulus controller manages sidebar visibility and responsive behaviors:

- **Data attributes**: Configure expanded/collapsed CSS classes
- **Targets**: Define sidebar and content elements for manipulation
- **Actions**: Handle toggle and open/close operations for different sidebars
- **User context**: Integrates with `Current.user.id` for personalization

### Helper Function Integration

The layout leverages several application helpers for dynamic behavior:

```mermaid
graph TB
    subgraph "Application Helpers"
        PageActiveHelper["page_active?(path)<br/>Navigation state detection"]
        IconHelper["icon(key, options)<br/>Icon rendering with variants"]
        ContentForHelper["content_for(:sidebar)<br/>Custom sidebar content"]
    end
    
    subgraph "Navigation State"
        CurrentPageCheck["current_page?(path)"]
        PathStartsWithCheck["request.path.start_with?(path)"]
        ActiveClassApplication["Active state styling"]
    end
    
    subgraph "Icon Rendering"
        LucideIcons["lucide_icon for standard icons"]
        CustomSVG["inline_svg_tag for custom icons"]
        ButtonWrapper["DS::Button for icon buttons"]
    end
    
    PageActiveHelper --> CurrentPageCheck
    PageActiveHelper --> PathStartsWithCheck
    PageActiveHelper --> ActiveClassApplication
    
    IconHelper --> LucideIcons
    IconHelper --> CustomSVG
    IconHelper --> ButtonWrapper
```

Sources: [app/helpers/application_helper.rb:48-50](), [app/helpers/application_helper.rb:9-28](), [app/views/layouts/application.html.erb:80-82]()

### Keyboard Navigation Support

The layout includes keyboard navigation capabilities through the hotkey controller integration, supporting standard navigation patterns and accessibility requirements.

Sources: [app/views/layouts/application.html.erb:140](), [app/javascript/controllers/hotkey_controller.js:1-17](), [app/javascript/controllers/list_keyboard_navigation_controller.js:1-40]()

---

# Page: Dashboard and Financial Visualization

# Dashboard and Financial Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/accountable_sparklines_controller.rb](app/controllers/accountable_sparklines_controller.rb)
- [app/controllers/application_controller.rb](app/controllers/application_controller.rb)
- [app/controllers/pages_controller.rb](app/controllers/pages_controller.rb)
- [app/helpers/accounts_helper.rb](app/helpers/accounts_helper.rb)
- [app/javascript/controllers/time_series_chart_controller.js](app/javascript/controllers/time_series_chart_controller.js)
- [app/javascript/controllers/turbo_frame_timeout_controller.js](app/javascript/controllers/turbo_frame_timeout_controller.js)
- [app/models/account/chartable.rb](app/models/account/chartable.rb)
- [app/models/assistant/function/get_accounts.rb](app/models/assistant/function/get_accounts.rb)
- [app/models/assistant/function/get_balance_sheet.rb](app/models/assistant/function/get_balance_sheet.rb)
- [app/models/balance/chart_series_builder.rb](app/models/balance/chart_series_builder.rb)
- [app/models/balance_sheet.rb](app/models/balance_sheet.rb)
- [app/models/period.rb](app/models/period.rb)
- [app/views/accountable_sparklines/show.html.erb](app/views/accountable_sparklines/show.html.erb)
- [app/views/accounts/_accountable_group.html.erb](app/views/accounts/_accountable_group.html.erb)
- [app/views/accounts/show/_header.html.erb](app/views/accounts/show/_header.html.erb)
- [app/views/accounts/sparkline.html.erb](app/views/accounts/sparkline.html.erb)
- [app/views/pages/dashboard.html.erb](app/views/pages/dashboard.html.erb)
- [app/views/pages/dashboard/_balance_sheet.html.erb](app/views/pages/dashboard/_balance_sheet.html.erb)
- [app/views/pages/dashboard/_group_weight.html.erb](app/views/pages/dashboard/_group_weight.html.erb)
- [app/views/pages/dashboard/_net_worth_chart.html.erb](app/views/pages/dashboard/_net_worth_chart.html.erb)
- [app/views/shared/_trend_change.html.erb](app/views/shared/_trend_change.html.erb)
- [config/locales/views/pages/en.yml](config/locales/views/pages/en.yml)
- [test/controllers/accountable_sparklines_controller_test.rb](test/controllers/accountable_sparklines_controller_test.rb)
- [test/models/account/chartable_test.rb](test/models/account/chartable_test.rb)
- [test/models/balance/chart_series_builder_test.rb](test/models/balance/chart_series_builder_test.rb)

</details>



This document covers the financial dashboard interface and visualization components that provide users with graphical representations of their financial data. The dashboard serves as the main entry point for viewing net worth trends, account balances, and cash flow patterns through interactive charts and summary displays.

For information about the underlying data models and account management, see [Account Management](#6.1). For details about form components and UI patterns, see [Forms and UI Components](#4.3).

## Dashboard Architecture Overview

The dashboard system is built around a central controller that coordinates multiple visualization components, each responsible for specific aspects of financial data presentation.

```mermaid
graph TB
    PagesController["PagesController#dashboard"] --> BalanceSheet["BalanceSheet model"]
    PagesController --> CashflowData["Cashflow Sankey Data"]
    PagesController --> Period["Period configuration"]
    
    BalanceSheet --> NetWorthChart["Net Worth Chart"]
    BalanceSheet --> BalanceSheetView["Balance Sheet View"]
    
    CashflowData --> CashflowSankey["Cashflow Sankey Diagram"]
    
    NetWorthChart --> TimeSeriesController["time_series_chart_controller.js"]
    BalanceSheetView --> SparklineComponents["Sparkline Components"]
    
    TimeSeriesController --> D3Library["D3.js Visualization"]
    SparklineComponents --> AccountableSparklines["AccountableSparklines"]
    
    subgraph "Chart Data Pipeline"
        ChartSeriesBuilder["Balance::ChartSeriesBuilder"]
        NetWorthSeriesBuilder["NetWorthSeriesBuilder"]
        AccountTotals["AccountTotals"]
    end
    
    BalanceSheet --> ChartSeriesBuilder
    NetWorthChart --> NetWorthSeriesBuilder
    BalanceSheetView --> AccountTotals
```

**Sources:** [app/controllers/pages_controller.rb:6-28](), [app/views/pages/dashboard.html.erb:26-51](), [app/models/balance_sheet.rb:1-64]()

## Main Dashboard Components

The dashboard is composed of three primary sections that provide different perspectives on financial data:

### Net Worth Chart Section

The net worth chart displays historical trends with period selection controls and trend indicators.

```mermaid
graph LR
    NetWorthSection["net_worth_chart partial"] --> SeriesData["Net Worth Series Data"]
    NetWorthSection --> PeriodSelector["Period Selection Form"]
    NetWorthSection --> TrendDisplay["Trend Change Display"]
    
    SeriesData --> TimeSeriesChart["time-series-chart controller"]
    TimeSeriesChart --> D3Visualization["D3.js Line Chart"]
    
    D3Visualization --> InteractiveTooltip["Interactive Tooltip"]
    D3Visualization --> GradientFill["Gradient Fill Area"]
    D3Visualization --> TrendlineSplit["Trendline Color Split"]
```

The chart controller handles mouse interactions, tooltip display, and responsive resizing through a comprehensive D3.js implementation.

**Sources:** [app/views/pages/dashboard/_net_worth_chart.html.erb:1-46](), [app/javascript/controllers/time_series_chart_controller.js:1-570]()

### Balance Sheet Section

The balance sheet provides a hierarchical view of assets and liabilities with visual weight indicators and expandable account groups.

```mermaid
graph TB
    BalanceSheetPartial["balance_sheet partial"] --> ClassificationGroups["Classification Groups"]
    
    ClassificationGroups --> Assets["Assets Group"]
    ClassificationGroups --> Liabilities["Liabilities Group"]
    
    Assets --> AccountGroups["Account Groups"]
    Liabilities --> AccountGroups
    
    AccountGroups --> WeightIndicators["Visual Weight Bars"]
    AccountGroups --> ExpandableDetails["Expandable Details"]
    AccountGroups --> AccountSparklines["Account Sparklines"]
    
    WeightIndicators --> GroupWeight["group_weight partial"]
    AccountSparklines --> SparklineFrames["Turbo Frame Sparklines"]
```

Each account group displays percentage allocations through visual weight bars and individual account sparklines for trend visualization.

**Sources:** [app/views/pages/dashboard/_balance_sheet.html.erb:1-134](), [app/views/pages/dashboard/_group_weight.html.erb:1-13]()

### Cashflow Sankey Section

The cashflow visualization uses a Sankey diagram to show income and expense flow patterns through category hierarchies.

| Component | Purpose | Data Source |
|-----------|---------|-------------|
| Income Nodes | Top-level income categories | `income_totals.category_totals` |
| Central Node | Cash flow aggregation point | Combined income/expense totals |
| Expense Nodes | Top-level expense categories | `expense_totals.category_totals` |
| Surplus Node | Remaining cash after expenses | Calculated difference |

**Sources:** [app/controllers/pages_controller.rb:60-154](), [app/views/pages/dashboard.html.erb:38-45]()

## Financial Visualization System

### Chart Data Pipeline

The visualization system uses a multi-layered approach to transform raw financial data into chart-ready formats:

```mermaid
graph TD
    RawData["Account Balances & Transactions"] --> ChartSeriesBuilder["Balance::ChartSeriesBuilder"]
    
    ChartSeriesBuilder --> BalanceQuery["Complex SQL Balance Query"]
    BalanceQuery --> TimeSeriesData["Time Series Data Points"]
    
    TimeSeriesData --> SeriesValues["Series::Value objects"]
    SeriesValues --> TrendCalculation["Trend Calculation"]
    
    TrendCalculation --> FormattedSeries["Formatted Chart Series"]
    FormattedSeries --> JSONOutput["JSON for Frontend"]
    
    subgraph "Data Processing Features"
        LOCF["Last Observation Carried Forward"]
        CurrencyConversion["Currency Conversion"]
        SignMultiplier["Sign Multiplier for Liabilities"]
        GapFilling["Date Gap Filling"]
    end
    
    BalanceQuery --> LOCF
    BalanceQuery --> CurrencyConversion
    BalanceQuery --> SignMultiplier
    BalanceQuery --> GapFilling
```

The `Balance::ChartSeriesBuilder` implements sophisticated data processing including Last Observation Carried Forward (LOCF) for missing data points and dynamic currency conversion.

**Sources:** [app/models/balance/chart_series_builder.rb:1-153](), [app/models/account/chartable.rb:1-33]()

### Sparkline System

Sparklines provide compact trend visualizations for individual accounts and account groups:

```mermaid
graph LR
    SparklineRequest["Sparkline Request"] --> TurboFrame["Turbo Frame Load"]
    TurboFrame --> AccountableController["AccountableSparklinesController"]
    
    AccountableController --> CacheCheck["HTTP ETag Cache Check"]
    CacheCheck --> SeriesBuilder["Balance::ChartSeriesBuilder"]
    
    SeriesBuilder --> MiniChart["Mini Chart Rendering"]
    MiniChart --> PercentageDisplay["Trend Percentage"]
    
    subgraph "Caching Strategy"
        ETags["HTTP ETags"]
        RailsCache["Rails.cache"]
        TimeoutHandling["Timeout Error Handling"]
    end
    
    CacheCheck --> ETags
    SeriesBuilder --> RailsCache
    TurboFrame --> TimeoutHandling
```

**Sources:** [app/controllers/accountable_sparklines_controller.rb:1-42](), [app/views/accountable_sparklines/show.html.erb:1-12](), [app/javascript/controllers/turbo_frame_timeout_controller.js:1-42]()

## Interactive Features

### Time Series Chart Controller

The D3.js-based chart controller provides rich interactivity including hover tooltips, trend line splitting, and responsive scaling:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Mouse Tracking | `_trackMouseForShowingTooltip()` | Show data point values on hover |
| Trendline Split | `_setTrendlineSplitAt()` | Visual distinction between historical/current data |
| Gradient Fill | `_drawGradientBelowTrendline()` | Enhanced visual appeal |
| Responsive Resize | `ResizeObserver` | Maintain chart proportions |
| Empty State | `_drawEmpty()` | Handle insufficient data gracefully |

The controller implements sophisticated D3.js patterns including custom gradients, clipping paths, and dynamic scaling algorithms.

**Sources:** [app/javascript/controllers/time_series_chart_controller.js:274-573]()

### Period Selection and Auto-Submit

Dashboard charts support multiple time periods through an auto-submitting form that updates visualizations without full page reloads:

```mermaid
graph LR
    PeriodSelector["Period Select Dropdown"] --> AutoSubmitForm["auto-submit-form controller"]
    AutoSubmitForm --> FormSubmission["Automatic Form Submission"]
    FormSubmission --> ControllerUpdate["PagesController#dashboard"]
    ControllerUpdate --> ChartRefresh["Chart Data Refresh"]
    
    subgraph "Available Periods"
        LastDay["Last Day (1D)"]
        Last7Days["Last 7 Days"]
        Last30Days["Last 30 Days (default)"]
        Last90Days["Last 90 Days"]
        CurrentYear["Current Year (YTD)"]
        Last5Years["Last 5 Years"]
    end
```

**Sources:** [app/views/pages/dashboard/_net_worth_chart.html.erb:24-31](), [app/models/period.rb:12-67]()

### Turbo Frame Integration

The dashboard leverages Turbo Frames for seamless partial updates, particularly for sparklines and the cashflow section, enabling fast loading without blocking the main interface.

**Sources:** [app/views/pages/dashboard.html.erb:38-45](), [app/views/pages/dashboard/_balance_sheet.html.erb:16-21]()

---

# Page: Forms and UI Components

# Forms and UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/helpers/styled_form_builder.rb](app/helpers/styled_form_builder.rb)
- [app/models/concerns/accountable.rb](app/models/concerns/accountable.rb)
- [app/models/property.rb](app/models/property.rb)
- [app/views/accounts/_account.html.erb](app/views/accounts/_account.html.erb)
- [app/views/accounts/_form.html.erb](app/views/accounts/_form.html.erb)
- [app/views/shared/_money_field.html.erb](app/views/shared/_money_field.html.erb)
- [app/views/trades/_trade.html.erb](app/views/trades/_trade.html.erb)
- [app/views/transactions/_form.html.erb](app/views/transactions/_form.html.erb)
- [app/views/transactions/_transaction.html.erb](app/views/transactions/_transaction.html.erb)
- [app/views/transactions/_transfer_match.html.erb](app/views/transactions/_transfer_match.html.erb)
- [app/views/valuations/_valuation.html.erb](app/views/valuations/_valuation.html.erb)
- [test/system/accounts_test.rb](test/system/accounts_test.rb)
- [test/system/transactions_test.rb](test/system/transactions_test.rb)

</details>



This document covers the frontend form system, UI components, and user interface patterns used throughout the Maybe finance application. It focuses on the form builder architecture, reusable components for financial data entry and display, and the interactive elements that enable users to manage their financial information.

For information about the overall application layout and navigation structure, see [Application Layout and Navigation](#4.1). For details about financial visualization components and charts, see [Dashboard and Financial Visualization](#4.2).

## Form Builder Architecture

The application uses a custom `StyledFormBuilder` class that extends Rails' built-in form helpers to provide consistent styling, validation indicators, and enhanced functionality across all forms.

```mermaid
classDiagram
    class ActionView_FormBuilder {
        +text_field()
        +select()
        +collection_select()
        +submit()
    }
    
    class StyledFormBuilder {
        +text_field_helpers[]
        +money_field()
        +toggle()
        +build_field()
        +build_label()
        +build_tooltip()
    }
    
    class MoneyFieldComponent {
        +amount_method
        +currency_method
        +currency_symbol
        +validation
    }
    
    class ToggleComponent {
        +DS_Toggle
        +checked_value
        +unchecked_value
    }
    
    ActionView_FormBuilder <|-- StyledFormBuilder
    StyledFormBuilder --> MoneyFieldComponent : renders
    StyledFormBuilder --> ToggleComponent : renders
    
    note for StyledFormBuilder "Dynamically generates styled versions\nof all Rails form helpers"
```

The `StyledFormBuilder` automatically wraps form fields with consistent styling classes and provides enhanced features like tooltips, required field indicators, and validation states. It dynamically generates styled versions of all standard Rails form helpers using metaprogramming.

**Sources:** [app/helpers/styled_form_builder.rb:1-138]()

## Core Form Components

### Money Field Component

The money field is a specialized input component that handles monetary values with currency selection and proper formatting:

```mermaid
graph TD
    MoneyFieldPartial["shared/_money_field.html.erb"] --> CurrencySymbol["Currency Symbol Display"]
    MoneyFieldPartial --> AmountInput["Number Input Field"]
    MoneyFieldPartial --> CurrencySelect["Currency Dropdown"]
    
    MoneyFieldPartial --> StimulusController["money-field Stimulus Controller"]
    StimulusController --> CurrencyChange["handleCurrencyChange()"]
    CurrencyChange --> SymbolUpdate["Update Currency Symbol"]
    
    MoneyFieldPartial --> ValidationState["Required Field Validation"]
    MoneyFieldPartial --> Tooltip["Optional Label Tooltip"]
```

The money field component supports:
- Dynamic currency symbol updates
- Precision formatting based on currency
- Min/max value constraints  
- Auto-submit functionality
- Disabled state for read-only fields

**Sources:** [app/views/shared/_money_field.html.erb:1-85](), [app/helpers/styled_form_builder.rb:38-45]()

### Transaction Forms

Transaction forms handle the creation and editing of financial transactions with support for income/expense categorization:

```mermaid
graph TD
    TransactionForm["transactions/_form.html.erb"] --> TypeTabs["Transaction Type Tabs"]
    TransactionForm --> HiddenFields["nature, entryable_type"]
    TransactionForm --> NameField["Description Text Field"]
    TransactionForm --> AccountSelect["Account Collection Select"]
    TransactionForm --> AmountField["Money Field Component"]
    TransactionForm --> CategorySelect["Category Collection Select"]
    TransactionForm --> DateField["Date Field with Constraints"]
    
    TransactionForm --> DetailsDisclosure["DS::Disclosure for Details"]
    DetailsDisclosure --> TagSelection["Multi-select Tags"]
    DetailsDisclosure --> NotesArea["Notes Text Area"]
    
    TypeTabs --> IncomeCategories["Income Categories"]
    TypeTabs --> ExpenseCategories["Expense Categories"]
```

The transaction form dynamically switches between income and expense categories based on the selected transaction type, and uses a disclosure component to hide optional fields by default.

**Sources:** [app/views/transactions/_form.html.erb:1-53]()

### Account Forms

Account forms use polymorphic rendering to handle different account types with specialized fields:

```mermaid
graph TD
    AccountForm["accounts/_form.html.erb"] --> ErrorDisplay["DS::Alert for Errors"]
    AccountForm --> HiddenFields["accountable_type, return_to"]
    AccountForm --> NameField["Account Name Field"]
    AccountForm --> BalanceField["Money Field (if manual)"]
    AccountForm --> YieldBlock["Polymorphic Fields Block"]
    
    YieldBlock --> PropertyFields["Property-specific Fields"]
    YieldBlock --> CreditCardFields["Credit Card Fields"]
    YieldBlock --> LoanFields["Loan Fields"]
    YieldBlock --> VehicleFields["Vehicle Fields"]
```

The account form uses a `yield` block to allow different account types to inject their specific fields while maintaining a consistent base structure.

**Sources:** [app/views/accounts/_form.html.erb:1-22]()

## Entry Display Components

The application uses polymorphic components to display different types of financial entries (transactions, trades, valuations) with consistent layouts but type-specific details.

### Transaction Display Component

```mermaid
graph TD
    TransactionComponent["transactions/_transaction.html.erb"] --> TurboFrames["Nested Turbo Frames"]
    TransactionComponent --> BulkSelection["Bulk Select Checkbox"]
    TransactionComponent --> MerchantLogo["Merchant Logo or Icon"]
    TransactionComponent --> EntryDetails["Entry Name and Account"]
    TransactionComponent --> CategoryBadge["Transaction Category"]
    TransactionComponent --> AmountDisplay["Formatted Amount"]
    
    TransactionComponent --> TransferMatch["Transfer Match Component"]
    TransactionComponent --> OneTimeIndicator["One-time Transaction Icon"]
    TransactionComponent --> ExcludedState["Opacity for Excluded Entries"]
    
    BulkSelection --> StimulusTarget["bulk-select-target='row'"]
    TransferMatch --> TransferStatus["confirmed/pending/rejected"]
```

Transaction components include special handling for transfers, one-time transactions, and merchant logos with fallback to generated icons.

**Sources:** [app/views/transactions/_transaction.html.erb:1-103]()

### Valuation and Trade Components

```mermaid
graph TD
    ValuationComponent["valuations/_valuation.html.erb"] --> OpeningAnchor["Opening Anchor Styling"]
    ValuationComponent --> IconColor["Dynamic Icon Color"]
    ValuationComponent --> BulkSelect["Bulk Selection Checkbox"]
    
    TradeComponent["trades/_trade.html.erb"] --> TradeCategory["Trade Category Badge"]
    TradeComponent --> ExcludedStyling["Excluded State Styling"]
    TradeComponent --> AmountFormatting["Negative Amount Display"]
```

Both components follow the same grid layout pattern but with specialized styling and data display appropriate to their entry types.

**Sources:** [app/views/valuations/_valuation.html.erb:1-33](), [app/views/trades/_trade.html.erb:1-43]()

## Interactive Elements

### Bulk Selection System

The application implements a hierarchical bulk selection system that allows users to select individual entries, groups of entries by date, or all entries on a page:

```mermaid
graph TD
    BulkSelectController["bulk-select Stimulus Controller"] --> AllCheckbox["Page-level Selection"]
    BulkSelectController --> DateCheckbox["Date Group Selection"]
    BulkSelectController --> RowCheckbox["Individual Row Selection"]
    
    AllCheckbox --> OverrideInner["Override Date/Row Selections"]
    DateCheckbox --> OverrideRows["Override Individual Selections"]
    RowCheckbox --> IndividualToggle["Toggle Single Selection"]
    
    BulkSelectController --> SelectionBar["Entry Selection Bar"]
    SelectionBar --> BulkActions["Edit/Delete Actions"]
```

The bulk selection system uses data attributes to coordinate between different selection levels and maintains selection state across Turbo frame updates.

**Sources:** [app/views/transactions/_transaction.html.erb:10-17](), [test/system/transactions_test.rb:142-181]()

### Turbo Frame Integration

Forms and components extensively use Turbo frames for partial page updates:

```mermaid
graph TD
    TurboFrame["turbo_frame_tag"] --> DomId["dom_id(entry)"]
    TurboFrame --> NestedFrames["Nested Frame Structure"]
    TurboFrame --> DrawerTarget["turbo_frame='drawer'"]
    TurboFrame --> ModalTarget["turbo_frame='modal'"]
    
    FormSubmission["Form Submission"] --> TurboSubmitsWithe["turbo_submits_with message"]
    FormSubmission --> AutoSubmit["auto-submit-form controller"]
    FormSubmission --> ValidationResponse["In-place Error Display"]
```

Turbo frames enable seamless updates without full page reloads, particularly for entry editing, account management, and form submissions.

**Sources:** [app/views/transactions/_transaction.html.erb:5-6](), [app/views/accounts/_account.html.erb:51-58]()

## Testing Patterns

The application uses comprehensive system tests to verify form functionality and user interactions:

### Account Creation Flow Testing

```mermaid
sequenceDiagram
    participant Test as System Test
    participant UI as User Interface
    participant Form as Account Form
    participant DB as Database
    
    Test->>UI: open_new_account_modal()
    Test->>UI: click_link(accountable_type)
    Test->>Form: fill_in("Account name*")
    Test->>Form: fill_in("account[balance]")
    Test->>Form: Fill type-specific fields
    Test->>Form: click_button("Create Account")
    UI->>DB: Account.create!
    Test->>UI: Verify account appears in sidebar
    Test->>UI: Verify account detail page
```

System tests cover the complete user journey for each account type, including multi-step forms for complex account types like properties.

**Sources:** [test/system/accounts_test.rb:13-96]()

### Transaction Management Testing

The transaction system tests verify search, filtering, bulk selection, and CRUD operations:

```mermaid
graph TD
    TransactionTests["Transactions System Tests"] --> SearchTest["Search Functionality"]
    TransactionTests --> FilterTest["Multi-filter Application"]
    TransactionTests --> BulkSelectTest["Hierarchical Selection"]
    TransactionTests --> CrudTest["Create/Edit Operations"]
    
    SearchTest --> SearchInput["Search input field"]
    SearchTest --> FilterChips["Search filter chips"]
    
    FilterTest --> FilterMenu["Filter dropdown menu"]
    FilterTest --> MultiSelect["Multiple filter types"]
    FilterTest --> EmptyState["No results state"]
    
    BulkSelectTest --> PageSelection["Select all on page"]
    BulkSelectTest --> DateGroupSelection["Select by date group"]
    BulkSelectTest --> IndividualSelection["Individual row selection"]
```

Tests ensure the complex filtering and selection interactions work correctly across different scenarios and edge cases.

**Sources:** [test/system/transactions_test.rb:32-253]()

---

# Page: User Management and Authentication

# User Management and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/images/icn-check.svg](app/assets/images/icn-check.svg)
- [app/controllers/settings/billings_controller.rb](app/controllers/settings/billings_controller.rb)
- [app/controllers/settings/profiles_controller.rb](app/controllers/settings/profiles_controller.rb)
- [app/models/user.rb](app/models/user.rb)
- [app/views/layouts/auth.html.erb](app/views/layouts/auth.html.erb)
- [app/views/password_resets/edit.html.erb](app/views/password_resets/edit.html.erb)
- [app/views/password_resets/new.html.erb](app/views/password_resets/new.html.erb)
- [app/views/passwords/edit.html.erb](app/views/passwords/edit.html.erb)
- [app/views/registrations/new.html.erb](app/views/registrations/new.html.erb)
- [app/views/sessions/new.html.erb](app/views/sessions/new.html.erb)
- [app/views/settings/billings/show.html.erb](app/views/settings/billings/show.html.erb)
- [app/views/settings/profiles/show.html.erb](app/views/settings/profiles/show.html.erb)
- [config/locales/models/user/en.yml](config/locales/models/user/en.yml)
- [config/locales/views/settings/en.yml](config/locales/views/settings/en.yml)
- [test/controllers/settings/profiles_controller_test.rb](test/controllers/settings/profiles_controller_test.rb)

</details>



This document covers the user authentication system, user profile management, role-based access control, and multi-factor authentication within the Maybe finance application. It focuses on the core `User` model, authentication flows, and user settings interfaces.

For information about family and household management features, see [User Settings and Preferences](#5.2). For details about external authentication integrations, see [External Services and Integrations](#7).

## User Model Architecture

The `User` model serves as the central entity for authentication and profile management in the application. It implements a comprehensive user management system with role-based permissions, MFA support, and family-based organization.

```mermaid
graph TB
    subgraph "User Model Structure"
        User["User"]
        Family["Family"]
        Session["Session"]
        ApiKey["ApiKey"]
        MobileDevice["MobileDevice"]
        Invitation["Invitation"]
        ImpersonationSession["ImpersonationSession"]
        Chat["Chat"]
    end
    
    subgraph "Authentication Features"
        SecurePassword["has_secure_password"]
        EmailValidation["email validation"]
        PasswordTokens["password reset tokens"]
        EmailConfirmation["email confirmation tokens"]
    end
    
    subgraph "Profile Features"
        ProfileImage["profile_image attachment"]
        DisplayName["display_name method"]
        UserRoles["role enum"]
        UserPreferences["preferences"]
    end
    
    subgraph "MFA Features"
        OtpSecret["otp_secret"]
        BackupCodes["otp_backup_codes"]
        TotpVerification["verify_otp? method"]
        MfaSetup["setup_mfa! method"]
    end
    
    User --> Family
    User --> Session
    User --> ApiKey
    User --> MobileDevice
    User --> Invitation
    User --> ImpersonationSession
    User --> Chat
    
    User --> SecurePassword
    User --> EmailValidation
    User --> PasswordTokens
    User --> EmailConfirmation
    
    User --> ProfileImage
    User --> DisplayName
    User --> UserRoles
    User --> UserPreferences
    
    User --> OtpSecret
    User --> BackupCodes
    User --> TotpVerification
    User --> MfaSetup
```

**Sources:** [app/models/user.rb:1-211]()

The `User` model implements several key features:

| Feature | Implementation | Purpose |
|---------|---------------|----------|
| Authentication | `has_secure_password` | Password-based authentication |
| Email Management | `initiate_email_change`, `unconfirmed_email` | Email change workflow with confirmation |
| Role System | `enum :role` with member/admin/super_admin | Permission-based access control |
| MFA Support | TOTP with backup codes | Two-factor authentication |
| Profile Management | `profile_image` attachment, display methods | User profile customization |
| Family Association | `belongs_to :family` | Multi-user household organization |

**Sources:** [app/models/user.rb:1-23](), [app/models/user.rb:65-67](), [app/models/user.rb:124-156]()

## Authentication Flow

The authentication system provides login, registration, and password management capabilities through a dedicated auth layout and controller structure.

```mermaid
graph TB
    subgraph "Authentication Routes"
        LoginPage["/sessions/new"]
        RegisterPage["/registrations/new"]
        PasswordResetPage["/password_resets/new"]
        PasswordEditPage["/password_resets/:token/edit"]
    end
    
    subgraph "Authentication Controllers"
        SessionsController["SessionsController"]
        RegistrationsController["RegistrationsController"]
        PasswordResetsController["PasswordResetsController"]
    end
    
    subgraph "Authentication Views"
        AuthLayout["layouts/auth.html.erb"]
        SessionsNew["sessions/new.html.erb"]
        RegistrationsNew["registrations/new.html.erb"]
        PasswordResetsNew["password_resets/new.html.erb"]
        PasswordResetsEdit["password_resets/edit.html.erb"]
    end
    
    subgraph "User Model Methods"
        GeneratesTokenFor["generates_token_for :password_reset"]
        EmailConfirmationToken["generates_token_for :email_confirmation"]
        HasSecurePassword["has_secure_password"]
    end
    
    LoginPage --> SessionsController
    RegisterPage --> RegistrationsController
    PasswordResetPage --> PasswordResetsController
    PasswordEditPage --> PasswordResetsController
    
    SessionsController --> AuthLayout
    RegistrationsController --> AuthLayout
    PasswordResetsController --> AuthLayout
    
    AuthLayout --> SessionsNew
    AuthLayout --> RegistrationsNew
    AuthLayout --> PasswordResetsNew
    AuthLayout --> PasswordResetsEdit
    
    SessionsController --> HasSecurePassword
    PasswordResetsController --> GeneratesTokenFor
    RegistrationsController --> EmailConfirmationToken
```

**Sources:** [app/views/layouts/auth.html.erb:1-47](), [app/views/sessions/new.html.erb:1-16](), [app/views/registrations/new.html.erb:1-96](), [app/views/password_resets/new.html.erb:1-12](), [app/views/password_resets/edit.html.erb:1-11]()

### Registration Process

The registration system supports both standard user registration and invitation-based family member registration. The form includes password validation with visual feedback for security requirements.

```mermaid
graph LR
    subgraph "Registration Flow"
        EmailInput["email field"]
        InviteCode["invite_code field"]
        PasswordInput["password field with validation"]
        PasswordValidator["password-validator controller"]
        PasswordVisibility["password-visibility controller"]
        Submit["form submission"]
    end
    
    subgraph "Password Requirements"
        Length["8+ characters"]
        Case["upper/lowercase letters"]
        Number["numeric character"]
        Special["special character"]
    end
    
    subgraph "Registration States"
        StandardReg["standard registration"]
        InvitationReg["invitation-based registration"]
        FirstLogin["self-hosted first login"]
    end
    
    EmailInput --> PasswordInput
    PasswordInput --> PasswordValidator
    PasswordValidator --> Length
    PasswordValidator --> Case
    PasswordValidator --> Number
    PasswordValidator --> Special
    PasswordInput --> PasswordVisibility
    PasswordValidator --> Submit
    
    Submit --> StandardReg
    Submit --> InvitationReg
    Submit --> FirstLogin
```

**Sources:** [app/views/registrations/new.html.erb:27-95](), [app/views/registrations/new.html.erb:5-18]()

### Password Reset Flow

Password resets use secure token generation with expiration handling:

- Tokens expire in 15 minutes: [app/models/user.rb:32-34]()
- Token validation uses password salt: [app/models/user.rb:32-34]()
- Email confirmation tokens expire in 1 day: [app/models/user.rb:36-38]()

**Sources:** [app/models/user.rb:32-38]()

## User Roles and Permissions

The application implements a three-tier role system with hierarchical permissions:

| Role | Access Level | Key Permissions |
|------|-------------|-----------------|
| `member` | Basic access | View family data, manage own profile |
| `admin` | Family management | Invite/remove members, manage family settings, reset account data |
| `super_admin` | System administration | Impersonation, system-wide access |

```mermaid
graph TB
    subgraph "Role Hierarchy"
        SuperAdmin["super_admin"]
        Admin["admin"]
        Member["member"]
    end
    
    subgraph "Admin Permissions"
        InviteMembers["invite family members"]
        RemoveMembers["remove family members"]
        ManageFamily["manage family settings"]
        ResetAccount["reset account data"]
    end
    
    subgraph "Super Admin Permissions"
        Impersonation["user impersonation"]
        SystemAccess["system-wide access"]
    end
    
    subgraph "Member Permissions"
        ViewData["view family financial data"]
        ManageProfile["manage own profile"]
        CreateTransactions["create transactions"]
    end
    
    SuperAdmin --> Admin
    Admin --> Member
    
    SuperAdmin --> Impersonation
    SuperAdmin --> SystemAccess
    
    Admin --> InviteMembers
    Admin --> RemoveMembers
    Admin --> ManageFamily
    Admin --> ResetAccount
    
    Member --> ViewData
    Member --> ManageProfile
    Member --> CreateTransactions
```

**Sources:** [app/models/user.rb:23](), [app/models/user.rb:65-67]()

The `admin?` method provides convenience access checking: [app/models/user.rb:65-67](). Admin users cannot deactivate their account if other family members exist: [app/models/user.rb:105-109]().

## Multi-Factor Authentication

The MFA system uses Time-based One-Time Passwords (TOTP) with backup codes for account security.

```mermaid
graph TB
    subgraph "MFA Setup Flow"
        SetupMfa["setup_mfa!"]
        GenerateSecret["generate otp_secret"]
        DisableMfa["otp_required = false"]
        EmptyBackupCodes["otp_backup_codes = []"]
    end
    
    subgraph "MFA Enable Flow"
        EnableMfa["enable_mfa!"]
        EnableRequired["otp_required = true"]
        GenerateBackupCodes["generate_backup_codes"]
    end
    
    subgraph "MFA Verification"
        VerifyOtp["verify_otp?"]
        CheckTotp["totp.verify(code)"]
        CheckBackupCode["verify_backup_code?"]
        ProvisioningUri["provisioning_uri"]
    end
    
    subgraph "MFA Disable Flow"
        DisableMfaMethod["disable_mfa!"]
        ClearSecret["otp_secret = nil"]
        DisableRequired["otp_required = false"]
        ClearBackupCodes["otp_backup_codes = []"]
    end
    
    SetupMfa --> GenerateSecret
    SetupMfa --> DisableMfa
    SetupMfa --> EmptyBackupCodes
    
    EnableMfa --> EnableRequired
    EnableMfa --> GenerateBackupCodes
    
    VerifyOtp --> CheckTotp
    VerifyOtp --> CheckBackupCode
    VerifyOtp --> ProvisioningUri
    
    DisableMfaMethod --> ClearSecret
    DisableMfaMethod --> DisableRequired
    DisableMfaMethod --> ClearBackupCodes
```

**Sources:** [app/models/user.rb:124-156](), [app/models/user.rb:190-210]()

### MFA Implementation Details

- **TOTP Library**: Uses `ROTP::TOTP` with "Maybe Finance" as issuer: [app/models/user.rb:190-192]()
- **Backup Codes**: 8 hex codes generated, single-use: [app/models/user.rb:208-210]()
- **Verification**: 15-second drift tolerance for time sync issues: [app/models/user.rb:150]()
- **Backup Code Consumption**: Codes are removed after use: [app/models/user.rb:194-206]()

## Profile Management

User profile management is handled through the Settings interface, providing control over personal information, family settings, and account lifecycle.

```mermaid
graph TB
    subgraph "Profile Settings Controller"
        ProfilesController["Settings::ProfilesController"]
        ShowAction["show action"]
        DestroyAction["destroy action"]
    end
    
    subgraph "Profile Data"
        UserProfile["@user = Current.user"]
        FamilyUsers["@users = family.users"]
        PendingInvitations["@pending_invitations"]
    end
    
    subgraph "Profile Form Fields"
        ProfileImage["profile_image upload"]
        EmailField["email field with confirmation"]
        NameFields["first_name, last_name"]
        FamilyNameField["family.name field"]
    end
    
    subgraph "Household Management"
        UserList["family users list"]
        InvitationList["pending invitations"]
        RemoveMembers["remove member buttons"]
        InviteLink["invite member link"]
    end
    
    subgraph "Danger Zone Actions"
        ResetAccount["reset account data"]
        DeleteAccount["delete account"]
    end
    
    ProfilesController --> ShowAction
    ProfilesController --> DestroyAction
    
    ShowAction --> UserProfile
    ShowAction --> FamilyUsers
    ShowAction --> PendingInvitations
    
    UserProfile --> ProfileImage
    UserProfile --> EmailField
    UserProfile --> NameFields
    UserProfile --> FamilyNameField
    
    FamilyUsers --> UserList
    PendingInvitations --> InvitationList
    UserList --> RemoveMembers
    InvitationList --> InviteLink
    
    ShowAction --> ResetAccount
    ShowAction --> DeleteAccount
```

**Sources:** [app/controllers/settings/profiles_controller.rb:1-35](), [app/views/settings/profiles/show.html.erb:1-164]()

### Profile Image Management

The profile image system supports JPEG and PNG uploads with size validation and automatic variant generation:

- **File Validation**: JPEG/PNG only, 10MB max: [app/models/user.rb:167-188]()
- **Variants**: Thumbnail (300x300) and small (72x72) with WebP conversion: [app/models/user.rb:25-28]()
- **Display Methods**: `display_name`, `initial`, `initials` for UI rendering: [app/models/user.rb:69-83]()

**Sources:** [app/models/user.rb:25-30](), [app/models/user.rb:167-188](), [app/models/user.rb:69-83]()

### Email Change Workflow

Email changes require confirmation in hosted environments but can be immediate in self-hosted mode:

```mermaid
graph LR
    subgraph "Email Change Process"
        InitiateChange["initiate_email_change(new_email)"]
        CheckDuplicate["check if email already used"]
        SelfHostedCheck["check if self-hosted mode"]
        DirectUpdate["update email directly"]
        ConfirmationFlow["set unconfirmed_email"]
        SendEmail["send confirmation email"]
    end
    
    InitiateChange --> CheckDuplicate
    CheckDuplicate --> SelfHostedCheck
    SelfHostedCheck --> DirectUpdate
    SelfHostedCheck --> ConfirmationFlow
    ConfirmationFlow --> SendEmail
```

**Sources:** [app/models/user.rb:44-58](), [app/views/settings/profiles/show.html.erb:10-14]()

## Account Lifecycle Management

The application provides comprehensive account lifecycle management including deactivation and deletion with appropriate safeguards.

### Deactivation Process

User deactivation includes validation rules and cleanup procedures:

- **Admin Validation**: Admins cannot deactivate if other users exist: [app/models/user.rb:105-109]()
- **Email Anonymization**: Email is prefixed with deactivated UUID: [app/models/user.rb:180-182]()
- **Async Cleanup**: `UserPurgeJob` handles data cleanup: [app/models/user.rb:111-113]()

```mermaid
graph TB
    subgraph "Deactivation Flow"
        DeactivateCall["deactivate method"]
        UpdateActive["active = false"]
        AnonymizeEmail["email = deactivated_email"]
        PurgeLater["purge_later callback"]
        UserPurgeJob["UserPurgeJob.perform_later"]
    end
    
    subgraph "Purge Process"
        PurgeMethod["purge method"]
        CheckLastUser["last_user_in_family?"]
        DestroyFamily["family.destroy"]
        DestroyUser["destroy user"]
    end
    
    DeactivateCall --> UpdateActive
    DeactivateCall --> AnonymizeEmail
    UpdateActive --> PurgeLater
    PurgeLater --> UserPurgeJob
    
    UserPurgeJob --> PurgeMethod
    PurgeMethod --> CheckLastUser
    CheckLastUser --> DestroyFamily
    CheckLastUser --> DestroyUser
```

**Sources:** [app/models/user.rb:101-121](), [app/models/user.rb:176-182]()

### Member Removal

Family admins can remove other members through the profile settings interface:

- **Authorization**: Only admins can remove members: [app/controllers/settings/profiles_controller.rb:11-15]()
- **Self-Protection**: Users cannot remove themselves: [app/controllers/settings/profiles_controller.rb:19-23]()
- **Cleanup**: Associated invitations are also destroyed: [app/controllers/settings/profiles_controller.rb:26-27]()

**Sources:** [app/controllers/settings/profiles_controller.rb:10-34](), [test/controllers/settings/profiles_controller_test.rb:15-66]()

---

# Page: Authentication System

# Authentication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [app/assets/images/icn-check.svg](app/assets/images/icn-check.svg)
- [app/models/provider/github.rb](app/models/provider/github.rb)
- [app/views/categories/_badge.html.erb](app/views/categories/_badge.html.erb)
- [app/views/impersonation_sessions/_approval_bar.html.erb](app/views/impersonation_sessions/_approval_bar.html.erb)
- [app/views/impersonation_sessions/_super_admin_bar.html.erb](app/views/impersonation_sessions/_super_admin_bar.html.erb)
- [app/views/layouts/auth.html.erb](app/views/layouts/auth.html.erb)
- [app/views/password_resets/edit.html.erb](app/views/password_resets/edit.html.erb)
- [app/views/password_resets/new.html.erb](app/views/password_resets/new.html.erb)
- [app/views/passwords/edit.html.erb](app/views/passwords/edit.html.erb)
- [app/views/registrations/new.html.erb](app/views/registrations/new.html.erb)
- [app/views/sessions/new.html.erb](app/views/sessions/new.html.erb)
- [config/database.yml](config/database.yml)
- [config/locales/views/categories/en.yml](config/locales/views/categories/en.yml)
- [test/controllers/sessions_controller_test.rb](test/controllers/sessions_controller_test.rb)
- [test/vcr_cassettes/git_repository_provider/fetch_latest_release_notes.yml](test/vcr_cassettes/git_repository_provider/fetch_latest_release_notes.yml)

</details>



## Purpose and Scope

The Authentication System provides secure user authentication, session management, and access control for the Maybe personal finance application. This system handles user registration, login/logout, multi-factor authentication (MFA), password management, and session-based authorization across the application.

This document covers the core authentication mechanics and user identity management. For information about user settings and profile management, see page 5.2.

## Core Authentication Architecture

The authentication system is built around a session-based architecture with cookie storage, implemented primarily through the `Authentication` concern that is included in the base `ApplicationController`.

### Authentication Flow Overview

```mermaid
graph TD
    Request["HTTP Request"] --> AuthConcern["Authentication Concern"]
    AuthConcern --> FindSession["find_session_by_cookie()"]
    FindSession --> CookieCheck{"session_token cookie exists?"}
    
    CookieCheck -->|Yes| SessionLookup["Session.find_by(id: cookie_value)"]
    CookieCheck -->|No| CheckFirstLogin{"self_hosted_first_login?()"}
    
    SessionLookup --> SessionExists{"Session found?"}
    SessionExists -->|Yes| SetCurrent["Current.session = session_record"]
    SessionExists -->|No| CheckFirstLogin
    
    CheckFirstLogin -->|Yes| RedirectRegister["redirect_to new_registration_url"]
    CheckFirstLogin -->|No| RedirectLogin["redirect_to new_session_url"]
    
    SetCurrent --> SetSentry["set_sentry_user()"]
    SetSentry --> Authorized["Request Authorized"]
```

The `Authentication` concern provides the core authentication logic through the `authenticate_user!` method, which runs as a `before_action` on all controllers unless explicitly skipped.

**Sources:** [app/controllers/concerns/authentication.rb:1-67]()

### Session Management Architecture

```mermaid
graph TB
    subgraph "Session Creation"
        CreateSession["create_session_for(user)"] --> NewSession["user.sessions.create!"]
        NewSession --> SetCookie["cookies.signed.permanent[:session_token]"]
        SetCookie --> HttpOnly["httponly: true"]
    end
    
    subgraph "Session Storage"
        SignedCookie["Signed Cookie"] --> CookieValue["session_token"]
        CookieValue --> SessionModel["Session Model"]
        SessionModel --> UserAssociation["belongs_to :user"]
    end
    
    subgraph "Current Context"
        CurrentSession["Current.session"] --> CurrentUser["Current.user"]
        CurrentUser --> CurrentFamily["Current.family"]
        CurrentSession --> Impersonation["Current.impersonated_user"]
    end
    
    SignedCookie --> FindSession["find_session_by_cookie()"]
    FindSession --> CurrentSession
```

The system uses Rails signed cookies to store session tokens securely, with the actual session data stored in the database via the `Session` model.

**Sources:** [app/controllers/concerns/authentication.rb:30-44](), [app/models/current.rb:1-19]()

## User Registration Flow

The registration system supports both open registration and invitation-based registration, with special handling for self-hosted deployments.

### Registration Process and UI Components

```mermaid
graph TD
    registrations_new["registrations/new.html.erb"] --> StimulusControllers["password-validator & password-visibility"]
    StimulusControllers --> PasswordInput["password field with validation"]
    PasswordInput --> ValidationBlocks["4 validation blocks (length, case, number, special)"]
    
    registrations_new --> CheckInvitation{"@invitation present?"}
    CheckInvitation -->|Yes| PrefilledEmail["email field disabled, invitation token hidden field"]
    CheckInvitation -->|No| InviteCodeField{"invite_code_required?"}
    
    InviteCodeField -->|Yes| InviteCodeInput["invite_code text field"]
    InviteCodeField -->|No| EmailInput["email field enabled"]
    
    registrations_new --> WelcomeCheck{"self_hosted_first_login?"}
    WelcomeCheck -->|Yes| WelcomeMessage["welcome banner with title and body"]
    WelcomeCheck -->|No| StandardForm["standard registration form"]
    
    ValidationBlocks --> FormSubmit["styled_form_with submit"]
    FormSubmit --> RegistrationsController["RegistrationsController#create"]
```

**Password Requirements and UI Validation:**
- Minimum 8 characters
- Upper and lowercase letters 
- At least one number (0-9)
- At least one special character (!@#$%^&*(),.?":{}|<>)

The registration form includes real-time client-side validation using Stimulus controllers:
- `password-validator` controller validates requirements and updates visual blocks
- `password-visibility` controller toggles password field visibility with eye icons
- Four colored validation blocks show completion status for each requirement type

**UI Features:**
- Welcome banner for self-hosted first login scenarios
- Pre-filled and disabled email field for invitation-based registration
- Conditional invite code field based on `invite_code_required?` helper
- Password visibility toggle with `eye` and `eye-off` icons
- Visual password strength indicators

**Sources:** [app/views/registrations/new.html.erb:1-96]()

## Login Flow with Multi-Factor Authentication

The login system supports optional multi-factor authentication using TOTP (Time-based One-Time Passwords).

### Authentication Layout and Navigation

```mermaid
graph TD
    auth_layout["layouts/auth.html.erb"] --> LogoHeader["Maybe logo image"]
    auth_layout --> NavigationTabs["mobile navigation tabs"]
    NavigationTabs --> LoginTab["Sign In tab"]
    NavigationTabs --> SignUpTab["Sign Up tab"]
    
    auth_layout --> DesktopLinks["desktop text links"]
    DesktopLinks --> NoAccount["No account? Sign up link"]
    DesktopLinks --> ExistingAccount["Existing account? Sign in link"]
    
    auth_layout --> MainContent["yield main content"]
    MainContent --> sessions_new["sessions/new.html.erb"]
    MainContent --> registrations_new["registrations/new.html.erb"]
```

### Login and MFA Flow

```mermaid
graph TD
    sessions_new["sessions/new.html.erb"] --> LoginForm["email and password fields"]
    LoginForm --> ForgotPasswordLink["link to new_password_reset_path"]
    LoginForm --> SessionsCreate["SessionsController#create"]
    
    SessionsCreate --> Authenticate["User.authenticate_by(email, password)"]
    Authenticate --> AuthSuccess{"Authentication successful?"}
    
    AuthSuccess -->|No| InvalidCredentials["flash alert: Invalid email or password"]
    AuthSuccess -->|Yes| CheckMFA{"user.otp_required?"}
    
    CheckMFA -->|No| CreateSession["create_session_for(user)"]
    CheckMFA -->|Yes| StoreMFAUser["session[:mfa_user_id] = user.id"]
    
    StoreMFAUser --> RedirectMFA["redirect_to verify_mfa_path"]
    CreateSession --> RedirectHome["redirect_to root_url"]
    
    subgraph "MFA Verification"
        MFAForm["MFA Code Form"] --> VerifyCode["user.verify_otp?(params[:code])"]
        VerifyCode --> CodeValid{"Code valid?"}
        CodeValid -->|Yes| ClearMFASession["session.delete(:mfa_user_id)"]
        CodeValid -->|No| InvalidCode["flash: invalid_code"]
        ClearMFASession --> CreateMFASession["create_session_for(@user)"]
    end
```

The MFA system supports both TOTP codes and backup codes. Users can set up MFA through the `MfaController` which generates QR codes for authenticator apps.

**Sources:** [app/views/layouts/auth.html.erb:1-47](), [app/views/sessions/new.html.erb:1-15](), [test/controllers/sessions_controller_test.rb:40-50]()

### MFA Setup and Management

```mermaid
graph TB
    MFASetup["new_mfa_path"] --> CheckExisting{"user.otp_required?"}
    CheckExisting -->|Yes| RedirectHome["redirect_to root_path"]
    CheckExisting -->|No| SetupMFA["user.setup_mfa!"]
    
    SetupMFA --> GenerateSecret["Generate OTP secret"]
    GenerateSecret --> QRCode["Display QR code"]
    QRCode --> VerifySetup["User enters verification code"]
    
    VerifySetup --> ValidSetup{"user.verify_otp?(code)"}
    ValidSetup -->|Yes| EnableMFA["user.enable_mfa!"]
    ValidSetup -->|No| DisableMFA["user.disable_mfa!"]
    
    EnableMFA --> GenerateBackupCodes["Generate backup codes"]
    GenerateBackupCodes --> DisplayCodes["Show backup codes to user"]
```

**Sources:** [app/controllers/mfa_controller.rb:6-19](), [app/helpers/mfa_helper.rb:1-20]()

## Password Management

The system includes both password reset functionality for forgotten passwords and password change functionality for authenticated users.

### Password Reset Flow

```mermaid
graph TD
    ForgotPassword["Forgot Password Form"] --> EnterEmail["Enter email address"]
    EnterEmail --> FindUser["User.find_by(email: params[:email])"]
    FindUser --> UserExists{"User found?"}
    
    UserExists -->|No| SilentSuccess["Redirect (silent success)"]
    UserExists -->|Yes| GenerateToken["user.generate_token_for(:password_reset)"]
    
    GenerateToken --> SendEmail["PasswordMailer.password_reset.deliver_later"]
    SendEmail --> RedirectPending["redirect_to new_password_reset_path(step: 'pending')"]
    
    subgraph "Reset Email Link"
        EmailLink["Email link clicked"] --> ValidateToken["User.find_by_token_for(:password_reset, token)"]
        ValidateToken --> TokenValid{"Token valid?"}
        TokenValid -->|No| InvalidToken["redirect with alert"]
        TokenValid -->|Yes| ResetForm["Password reset form"]
        ResetForm --> UpdatePassword["@user.update(password_params)"]
        UpdatePassword --> RedirectLogin["redirect_to new_session_path"]
    end
```

The password reset system uses Rails' built-in `generates_token_for` feature to create secure, time-limited reset tokens.

**Sources:** [app/controllers/password_resets_controller.rb:1-44](), [app/views/password_resets/new.html.erb:1-11](), [app/views/password_resets/edit.html.erb:1-10]()

## Security Features

### Current User Context

The `Current` class provides thread-safe access to the current user, session, and family context throughout the application:

| Attribute | Purpose |
|-----------|---------|
| `Current.session` | Current user session |
| `Current.user` | Current authenticated user (with impersonation support) |
| `Current.family` | Current user's family (multi-tenant context) |
| `Current.impersonated_user` | User being impersonated (admin feature) |
| `Current.true_user` | Actual logged-in user (when impersonating) |

### Admin Impersonation System

The application includes a sophisticated impersonation system for admin users and support staff:

```mermaid
graph TD
    super_admin_bar["impersonation_sessions/_super_admin_bar.html.erb"] --> AdminControls["Super Admin interface"]
    AdminControls --> JobsLink["link to Sidekiq web interface"]
    AdminControls --> ImpersonationForm["form to request impersonation by UUID"]
    AdminControls --> JoinSessionSelect["dropdown to join existing sessions"]
    
    approval_bar["impersonation_sessions/_approval_bar.html.erb"] --> UserApproval["User approval interface"]
    UserApproval --> PendingSession["Pending session approval/rejection"]
    UserApproval --> InProgressSession["Active session termination"]
    
    AdminControls --> LeaveButton["Leave impersonation button"]
    AdminControls --> TerminateButton["Terminate impersonation button"]
```

**Impersonation Features:**
- Super admin bar with black background and red alert triangle
- Request impersonation by user UUID
- Join existing in-progress sessions
- User approval workflow with pending/in-progress states
- Session audit logging and security tracking
- Quick access to Sidekiq job monitoring

**Sources:** [app/models/current.rb:1-19](), [app/views/impersonation_sessions/_super_admin_bar.html.erb:1-39](), [app/views/impersonation_sessions/_approval_bar.html.erb:1-21]()

### Session Security

The authentication system implements several security measures:

- **Signed Cookies**: Session tokens are stored in signed cookies to prevent tampering
- **HttpOnly Cookies**: Session cookies are marked `httponly: true` to prevent XSS access
- **Permanent Sessions**: Uses `cookies.signed.permanent` for long-lived sessions
- **Request Tracking**: Captures user agent and IP address for each request
- **Sentry Integration**: Automatically sets user context for error reporting

**Sources:** [app/controllers/concerns/authentication.rb:40-66]()

### Self-Hosted First Login

For self-hosted deployments, the system includes special logic to detect when no users exist and redirect to registration instead of login:

```ruby
def self_hosted_first_login?
  Rails.application.config.app_mode.self_hosted? && User.count.zero?
end
```

This ensures that the first user on a self-hosted instance can create an account without needing an invitation.

**Sources:** [app/controllers/concerns/authentication.rb:46-48](), [app/views/registrations/new.html.erb:5-9]()

---

# Page: User Settings and Preferences

# User Settings and Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/settings/billings_controller.rb](app/controllers/settings/billings_controller.rb)
- [app/controllers/settings/profiles_controller.rb](app/controllers/settings/profiles_controller.rb)
- [app/models/user.rb](app/models/user.rb)
- [app/views/settings/billings/show.html.erb](app/views/settings/billings/show.html.erb)
- [app/views/settings/profiles/show.html.erb](app/views/settings/profiles/show.html.erb)
- [config/locales/models/user/en.yml](config/locales/models/user/en.yml)
- [config/locales/views/settings/en.yml](config/locales/views/settings/en.yml)
- [test/controllers/settings/profiles_controller_test.rb](test/controllers/settings/profiles_controller_test.rb)

</details>



This document covers the user settings and preferences system in Maybe Finance, including user profile management, family/household administration, role-based permissions, multi-factor authentication, and account lifecycle management. For authentication flows and login mechanics, see [Authentication System](#5.1). For billing and subscription management details, see the billing section in the settings interface.

## User Settings System Architecture

The user settings system is built around the `User` model as the central entity, with strong integration to the `Family` aggregate root for household management and role-based access control.

```mermaid
graph TB
    subgraph "Settings Controllers"
        ProfilesController["Settings::ProfilesController<br/>User profile management"]
        BillingsController["Settings::BillingsController<br/>Subscription management"]
        PreferencesController["Settings::PreferencesController<br/>User preferences"]
    end
    
    subgraph "Core Models"
        User["User<br/>Profile, roles, MFA"]
        Family["Family<br/>Household aggregate"]
        Session["Session<br/>Authentication state"]
        Invitation["Invitation<br/>Member invites"]
    end
    
    subgraph "Settings Views"
        ProfileView["profiles/show.html.erb<br/>Profile & household UI"]
        BillingView["billings/show.html.erb<br/>Subscription UI"]
        SettingsLayout["settings layout<br/>Navigation structure"]
    end
    
    subgraph "User Features"
        MFA["Multi-Factor Auth<br/>TOTP & backup codes"]
        ProfileImage["Profile Image<br/>Avatar upload"]
        EmailChange["Email Change<br/>Confirmation flow"]
        AccountLifecycle["Account Lifecycle<br/>Deactivation & deletion"]
    end
    
    ProfilesController --> User
    ProfilesController --> Family
    ProfilesController --> Invitation
    BillingsController --> Family
    
    User --> Family
    User --> Session
    User --> MFA
    User --> ProfileImage
    User --> EmailChange
    User --> AccountLifecycle
    
    ProfileView --> ProfilesController
    BillingView --> BillingsController
    SettingsLayout --> ProfileView
    SettingsLayout --> BillingView
```

Sources: [app/controllers/settings/profiles_controller.rb:1-35](), [app/models/user.rb:1-211](), [app/views/settings/profiles/show.html.erb:1-165]()

## User Model and Core Attributes

The `User` model serves as the foundation for all user settings and preferences, containing both profile data and system-level preferences.

```mermaid
classDiagram
    class User {
        +String email
        +String first_name
        +String last_name
        +String unconfirmed_email
        +String role
        +String default_period
        +Boolean active
        +Boolean ai_enabled
        +Boolean show_ai_sidebar
        +Boolean otp_required
        +String otp_secret
        +Array otp_backup_codes
        +DateTime onboarded_at
        +display_name()
        +initials()
        +admin?()
        +setup_mfa!()
        +enable_mfa!()
        +disable_mfa!()
        +verify_otp?(code)
        +initiate_email_change(email)
        +deactivate()
        +purge()
    }
    
    class Family {
        +String name
        +String currency
        +String country
        +users()
        +invitations()
    }
    
    class Session {
        +belongs_to user
        +authentication_state
    }
    
    class Invitation {
        +String email
        +String role
        +String token
        +DateTime expires_at
        +belongs_to family
        +belongs_to inviter
    }
    
    User ||--|| Family : belongs_to
    User ||--o{ Session : has_many
    Family ||--o{ Invitation : has_many
    User ||--o{ Invitation : inviter
```

| Attribute | Purpose | Validation |
|-----------|---------|------------|
| `email` | Primary identifier and login | Unique, valid email format |
| `first_name`, `last_name` | Display name components | Stripped, optional |
| `role` | Access level (`member`, `admin`, `super_admin`) | Enum validation |
| `default_period` | Default time period for financial views | Must be valid Period |
| `ai_enabled` | AI features toggle | Boolean |
| `show_ai_sidebar` | AI sidebar visibility | Boolean |
| `otp_required` | MFA enforcement status | Boolean |

Sources: [app/models/user.rb:1-29](), [app/models/user.rb:65-96]()

## Profile Management

### Basic Profile Information

Users can update their profile information including name, email, and profile image through the settings interface.

```mermaid
sequenceDiagram
    participant U as User
    participant PC as ProfilesController
    participant UM as User Model
    participant EM as EmailConfirmationMailer
    
    U->>PC: Update profile (PATCH /users/:id)
    PC->>UM: Update attributes
    
    alt Email change requested
        UM->>UM: Set unconfirmed_email
        UM->>EM: Send confirmation email
        EM-->>U: Email confirmation sent
    else Regular update
        UM->>UM: Update attributes directly
    end
    
    PC-->>U: Redirect with success/error
```

### Profile Image Management

The system supports profile image uploads with automatic variant generation and validation.

| Feature | Implementation | Validation |
|---------|---------------|------------|
| Upload format | JPEG, PNG only | Content type validation |
| File size | 10MB maximum | Byte size validation |
| Variants | `thumbnail` (300x300), `small` (72x72) | Active Storage variants |
| Processing | WebP conversion with quality optimization | Automatic preprocessing |

Sources: [app/models/user.rb:25-28](), [app/models/user.rb:167-188](), [app/views/settings/profiles/show.html.erb:4-26]()

### Email Change Flow

Email changes require confirmation in hosted environments but can be immediate in self-hosted setups.

```mermaid
flowchart TD
    A["User requests email change"] --> B{Self-hosted mode?}
    B -->|Yes| C{Email confirmation required?}
    B -->|No| D["Set unconfirmed_email"]
    C -->|No| E["Update email immediately"]
    C -->|Yes| D
    D --> F["Send confirmation email"]
    F --> G["User clicks confirmation link"]
    G --> H["Update email from unconfirmed_email"]
    E --> I["Complete"]
    H --> I
```

Sources: [app/models/user.rb:44-58](), [app/views/settings/profiles/show.html.erb:10-14]()

## Family and Household Management

### Family Structure and Roles

The family system enables shared financial management with role-based access control.

| Role | Permissions | Restrictions |
|------|-------------|--------------|
| `admin` | Full family management, invite/remove members | Cannot remove self while other users exist |
| `member` | View family data, manage own profile | Cannot manage other family members |
| `super_admin` | System-level administration | Development/support role |

```mermaid
graph LR
    subgraph "Family Aggregate"
        F["Family<br/>name, currency, locale"]
        U1["Admin User<br/>Full permissions"]
        U2["Member User<br/>Limited permissions"]
        U3["Member User<br/>Limited permissions"]
    end
    
    subgraph "Invitation System"
        I1["Pending Invitation<br/>email, role, token"]
        I2["Pending Invitation<br/>email, role, token"]
    end
    
    F --> U1
    F --> U2
    F --> U3
    F --> I1
    F --> I2
    U1 --> I1
    U1 --> I2
```

Sources: [app/models/user.rb:23](), [app/models/user.rb:65-67](), [app/views/settings/profiles/show.html.erb:28-123]()

### Member Invitation System

Admins can invite new family members through email invitations with role assignment.

```mermaid
sequenceDiagram
    participant A as Admin
    participant PC as ProfilesController
    participant I as Invitation
    participant E as Email System
    participant N as New User
    
    A->>PC: Create invitation
    PC->>I: Generate invitation with token
    I->>E: Send invitation email
    E-->>N: Invitation email with link
    N->>PC: Accept invitation (GET /invitations/:token)
    PC->>I: Mark invitation as accepted
    PC->>PC: Create user account
    PC->>I: Delete invitation
```

For self-hosted environments, invitation links are displayed directly rather than sent via email, allowing manual sharing of the invitation URL.

Sources: [app/views/settings/profiles/show.html.erb:65-122](), [test/controllers/settings/profiles_controller_test.rb:48-66]()

### Member Removal

Admins can remove family members with automatic cleanup of associated invitations.

| Validation | Behavior |
|------------|----------|
| Admin cannot remove self | Returns error if attempting self-removal |
| Must be admin to remove others | Authorization check before removal |
| Cascade deletion | Removes associated invitation if exists |
| Final user cleanup | If last user, entire family is destroyed |

Sources: [app/controllers/settings/profiles_controller.rb:10-34](), [app/models/user.rb:115-121]()

## Multi-Factor Authentication (MFA)

### MFA Setup and Management

The system implements TOTP-based MFA with backup codes for account recovery.

```mermaid
stateDiagram-v2
    [*] --> MFA_Disabled
    MFA_Disabled --> MFA_Setup : setup_mfa!()
    MFA_Setup --> MFA_Enabled : enable_mfa!()
    MFA_Enabled --> MFA_Disabled : disable_mfa!()
    
    state MFA_Setup {
        [*] --> Generate_Secret
        Generate_Secret --> Display_QR
        Display_QR --> Verify_Code
        Verify_Code --> [*]
    }
    
    state MFA_Enabled {
        [*] --> Active
        Active --> Backup_Used : verify_backup_code
        Backup_Used --> Active
    }
```

### MFA Implementation Details

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Secret generation | `ROTP::Base32.random(32)` | Creates unique TOTP secret |
| QR code provisioning | `totp.provisioning_uri(email)` | For authenticator app setup |
| Backup codes | 8 random hex codes | Account recovery mechanism |
| Verification | TOTP with 15-second drift | Login code validation |
| Code cleanup | Single-use backup codes | Security best practice |

Sources: [app/models/user.rb:124-145](), [app/models/user.rb:147-156](), [app/models/user.rb:190-210]()

## Account Lifecycle Management

### Account Deactivation

User accounts can be deactivated while preserving data, with automatic cleanup processes.

```mermaid
flowchart TD
    A["User requests deactivation"] --> B{Is admin?}
    B -->|Yes| C{Other users in family?}
    B -->|No| F["Deactivate account"]
    C -->|Yes| D["Cannot deactivate<br/>Remove other users first"]
    C -->|No| F
    F --> G["Set active = false"]
    G --> H["Anonymize email"]
    H --> I["Schedule purge job"]
    I --> J{Last user in family?}
    J -->|Yes| K["Destroy entire family"]
    J -->|No| L["Destroy user only"]
```

### Account Deletion and Reset

The system provides both account reset (data deletion) and full account deletion options.

| Operation | Scope | Preservation |
|-----------|-------|--------------|
| Account reset | All financial data | User profile remains |
| Account deletion | Everything | Nothing preserved |
| Family deletion | Triggered when last user leaves | Cascades to all related data |

### Validation Rules

```mermaid
graph TD
    V1["Admin with other users"] --> E1["Cannot deactivate"]
    V2["User requesting self-removal"] --> E2["Cannot remove self via member removal"]
    V3["Non-admin removing others"] --> E3["Authorization error"]
    V4["Valid deactivation"] --> S1["Success - schedule cleanup"]
```

Sources: [app/models/user.rb:98-121](), [app/views/settings/profiles/show.html.erb:125-164](), [config/locales/models/user/en.yml:17-19]()

## User Preferences and Settings

### Application Preferences

Users can configure various application-level preferences that affect their experience across the platform.

| Preference | Type | Purpose | Default |
|------------|------|---------|---------|
| `default_period` | String | Default time period for financial views | Configurable |
| `ai_enabled` | Boolean | Enable AI features | `false` |
| `show_ai_sidebar` | Boolean | Display AI sidebar | `false` |

### Preference Validation and Behavior

The `default_period` setting integrates with the `Period` system to ensure valid time ranges are selected.

```mermaid
graph LR
    A["User Preference"] --> B{ai_available?}
    B -->|Yes| C["AI features enabled"]
    B -->|No| D["AI features disabled"]
    C --> E["show_ai_sidebar setting respected"]
    D --> F["AI sidebar hidden regardless"]
```

AI features are only available when either in hosted mode or when `OPENAI_ACCESS_TOKEN` is present in self-hosted environments.

Sources: [app/models/user.rb:17](), [app/models/user.rb:85-95]()

---

# Page: Financial Data Management

# Financial Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/controllers/transactions_controller.rb](app/controllers/transactions_controller.rb)
- [app/javascript/controllers/bulk_select_controller.js](app/javascript/controllers/bulk_select_controller.js)
- [app/models/account.rb](app/models/account.rb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [app/views/transactions/_selection_bar.html.erb](app/views/transactions/_selection_bar.html.erb)
- [app/views/transactions/index.html.erb](app/views/transactions/index.html.erb)
- [app/views/transactions/show.html.erb](app/views/transactions/show.html.erb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/locales/views/transactions/en.yml](config/locales/views/transactions/en.yml)
- [config/routes.rb](config/routes.rb)
- [db/schema.rb](db/schema.rb)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/controllers/transactions_controller_test.rb](test/controllers/transactions_controller_test.rb)

</details>



## Purpose and Scope

This document covers the core financial data management systems within the Maybe finance application, including account management, transaction processing, and financial data operations. It provides an overview of how financial entities are modeled, stored, and manipulated within the system.

For detailed information about specific subsystems, see:
- Account management operations: [Account Management](#6.1)
- Transaction creation and processing: [Transaction Processing](#6.2)  
- Balance calculations and reconciliation: [Valuations and Balance Reconciliation](#6.3)
- CSV data import workflows: [Data Import System](#6.4)
- Bank connectivity via Plaid: [Plaid Integration](#6.5)

## Core Financial Data Architecture

The financial data management system is built around a hierarchical structure with `Family` as the aggregate root. All financial data belongs to a family and is organized through polymorphic account and entry systems.

### Financial Data Entity Hierarchy

```mermaid
graph TD
    Family["Family<br/>(Aggregate Root)"]
    Account["Account<br/>(Polymorphic)"]
    Entry["Entry<br/>(Polymorphic)"]
    
    subgraph "Account Types"
        Depository["Depository"]
        Investment["Investment"] 
        Property["Property"]
        CreditCard["CreditCard"]
        Loan["Loan"]
        OtherAsset["OtherAsset"]
        OtherLiability["OtherLiability"]
        Vehicle["Vehicle"]
        Crypto["Crypto"]
    end
    
    subgraph "Entry Types"
        Transaction["Transaction"]
        Trade["Trade"]
        Valuation["Valuation"]
    end
    
    subgraph "Supporting Data"
        Balance["Balance"]
        Holding["Holding"]
        Category["Category"]
        Tag["Tag"]
        Merchant["Merchant"]
    end
    
    Family -->|"has_many"| Account
    Family -->|"has_many"| Category
    Family -->|"has_many"| Tag
    Family -->|"has_many"| Merchant
    
    Account -->|"accountable"| Depository
    Account -->|"accountable"| Investment
    Account -->|"accountable"| Property
    Account -->|"accountable"| CreditCard
    Account -->|"accountable"| Loan
    Account -->|"accountable"| OtherAsset
    Account -->|"accountable"| OtherLiability
    Account -->|"accountable"| Vehicle
    Account -->|"accountable"| Crypto
    
    Account -->|"has_many"| Entry
    Account -->|"has_many"| Balance
    Account -->|"has_many"| Holding
    
    Entry -->|"entryable"| Transaction
    Entry -->|"entryable"| Trade
    Entry -->|"entryable"| Valuation
    
    Transaction -->|"belongs_to"| Category
    Transaction -->|"belongs_to"| Merchant
    Transaction -->|"has_many"| Tag
```

**Sources:** [db/schema.rb:242-257](), [db/schema.rb:22-48](), [db/schema.rb:207-228](), [app/models/account.rb:6-32]()

### Account Polymorphism and State Management

The `Account` model uses Rails' delegated types pattern to support different account types while maintaining a unified interface. Each account has a status managed through an AASM state machine.

```mermaid
stateDiagram-v2
    [*] --> active : initialize
    active --> draft : activate
    draft --> active : activate
    active --> disabled : disable
    disabled --> active : enable
    draft --> disabled : disable
    active --> pending_deletion : mark_for_deletion
    disabled --> pending_deletion : mark_for_deletion
    draft --> pending_deletion : mark_for_deletion
    pending_deletion --> [*] : destroy
```

**Account State Machine Methods:**
- `activate!` - transitions from draft/disabled to active
- `disable!` - transitions to disabled state  
- `enable!` - reactivates disabled account
- `mark_for_deletion!` - prepares account for background deletion
- `destroy_later` - schedules asynchronous deletion via `DestroyJob`

**Sources:** [app/models/account.rb:34-55](), [app/models/account.rb:91-104]()

## Data Access Patterns

### Account and Transaction Controllers

The system provides RESTful interfaces for financial data management through dedicated controllers that handle CRUD operations, search, and bulk operations.

```mermaid
graph LR
    subgraph "HTTP Layer"
        AccountsController["AccountsController"]
        TransactionsController["TransactionsController"]
    end
    
    subgraph "Model Layer"
        Account["Account"]
        Entry["Entry"]
        Transaction["Transaction"]
        Search["Transaction::Search"]
    end
    
    subgraph "Background Jobs"
        SyncJob["SyncJob"]
        DestroyJob["DestroyJob"]
    end
    
    AccountsController -->|"find, sync, destroy"| Account
    TransactionsController -->|"create, update, search"| Entry
    TransactionsController -->|"filter, paginate"| Search
    
    Account -->|"sync_later"| SyncJob
    Account -->|"destroy_later"| DestroyJob
    
    Entry -->|"has_one"| Transaction
    Entry -->|"sync_account_later"| SyncJob
```

**Key Controller Actions:**
- `AccountsController#show` - displays account details with activity feed
- `AccountsController#sync` - triggers account synchronization
- `TransactionsController#index` - searchable, paginated transaction list
- `TransactionsController#create` - creates new transaction entries
- `TransactionsController#clear_filter` - manages search filter state

**Sources:** [app/controllers/accounts_controller.rb:12-21](), [app/controllers/accounts_controller.rb:23-29](), [app/controllers/transactions_controller.rb:12-25](), [app/controllers/transactions_controller.rb:56-74]()

### Search and Filtering System

Transaction search is handled by a dedicated `Transaction::Search` class that builds complex queries with multiple filter types and provides summary totals.

```mermaid
graph TD
    SearchParams["Search Parameters"]
    TransactionSearch["Transaction::Search"]
    BaseScope["Base Query Scope"]
    FilteredScope["Filtered Scope"]
    Totals["Search Totals"]
    
    SearchParams -->|"filters hash"| TransactionSearch
    TransactionSearch -->|"transactions_scope"| BaseScope
    BaseScope -->|"apply filters"| FilteredScope
    TransactionSearch -->|"totals"| Totals
    
    subgraph "Available Filters"
        DateRange["start_date, end_date"]
        AccountFilter["accounts, account_ids"]
        CategoryFilter["categories"]
        MerchantFilter["merchants"]
        TagFilter["tags"]
        TypeFilter["types (income/expense/transfer)"]
        AmountFilter["amount, amount_operator"]
        TextSearch["search (name matching)"]
    end
    
    FilteredScope -->|"includes associations"| SearchResults["Paginated Results"]
```

**Search Features:**
- Date range filtering with default 30-day window
- Multi-select filters for accounts, categories, merchants, tags
- Amount filtering with operators (equal, greater than, less than)
- Text search across transaction names
- Filter state persistence in session
- Bulk selection and operations

**Sources:** [app/controllers/transactions_controller.rb:144-163](), [app/controllers/transactions_controller.rb:27-54](), [app/controllers/transactions_controller.rb:165-183]()

## User Interface Integration

### Account Management Interface

The account management interface provides both list and detail views with real-time balance tracking and activity feeds.

```mermaid
graph TD
    AccountsIndex["accounts/index.html.erb"]
    AccountShow["accounts/show.html.erb"]
    AccountPage["UI::AccountPage"]
    ActivityFeed["Account::ActivityFeedData"]
    
    AccountsIndex -->|"renders"| ManualAccounts["Manual Accounts List"]
    AccountsIndex -->|"renders"| PlaidItems["Connected Bank Items"]
    
    AccountShow -->|"uses"| AccountPage
    AccountPage -->|"with_activity_feed"| ActivityFeed
    
    subgraph "Account Detail Features"
        ChartView["Balance/Holdings Charts"]
        EntryList["Paginated Entry List"]
        SearchBox["Transaction Search"]
        SyncButton["Manual Sync Trigger"]
        Sparkline["Balance Trend Sparkline"]
    end
    
    AccountPage --> ChartView
    AccountPage --> EntryList
    AccountPage --> SearchBox
    AccountPage --> SyncButton
    AccountPage --> Sparkline
```

**Interface Components:**
- Account list with manual and connected account sections
- Account detail page with tabbed interface
- Real-time balance charts and sparklines
- Searchable transaction activity feed
- Manual sync triggers for connected accounts

**Sources:** [app/views/accounts/index.html.erb:1-28](), [app/views/accounts/show.html.erb:1-8](), [app/controllers/accounts_controller.rb:12-21]()

### Transaction Management Interface

The transaction interface supports both individual and bulk operations with advanced filtering and search capabilities.

```mermaid
graph LR
    TransactionsIndex["transactions/index.html.erb"]
    BulkSelect["bulk_select_controller.js"]
    SelectionBar["Selection Bar"]
    
    subgraph "Transaction Operations"
        NewTransaction["New Transaction Form"]
        EditTransaction["Edit Transaction Drawer"]
        BulkEdit["Bulk Edit Operations"]
        BulkDelete["Bulk Delete Operations"]
        FilterControls["Advanced Search Filters"]
    end
    
    TransactionsIndex -->|"data-controller"| BulkSelect
    BulkSelect -->|"shows/hides"| SelectionBar
    
    SelectionBar -->|"links to"| BulkEdit
    SelectionBar -->|"submits to"| BulkDelete
    
    TransactionsIndex --> NewTransaction
    TransactionsIndex --> EditTransaction
    TransactionsIndex --> FilterControls
```

**Bulk Operation Features:**
- Multi-select checkboxes with page-level selection
- Floating selection bar with operation counts
- Bulk edit drawer for mass updates
- Bulk delete with confirmation dialogs
- Selection state management via Stimulus controller

**Sources:** [app/views/transactions/index.html.erb:48-96](), [app/javascript/controllers/bulk_select_controller.js:34-44](), [app/views/transactions/_selection_bar.html.erb:1-23]()

## Database Schema Overview

The financial data is stored across several interconnected tables with careful attention to data integrity and performance optimization.

| Table | Primary Key | Purpose | Key Relationships |
|-------|-------------|---------|-------------------|
| `families` | uuid | Aggregate root for all financial data | Root entity |
| `accounts` | uuid | Polymorphic account container | `belongs_to :family`, `delegated_type :accountable` |
| `entries` | uuid | Base financial event record | `belongs_to :account`, `delegated_type :entryable` |
| `transactions` | uuid | Income/expense specific data | `has_one :entry, as: :entryable` |
| `balances` | uuid | Point-in-time account balances | `belongs_to :account` |
| `holdings` | uuid | Investment position data | `belongs_to :account, :security` |
| `categories` | uuid | Transaction categorization | `belongs_to :family` |
| `tags` | uuid | Transaction tagging system | `belongs_to :family` |
| `merchants` | uuid | Transaction merchant data | `belongs_to :family` |

**Key Database Features:**
- UUID primary keys for all tables
- Polymorphic associations via `accountable_type`/`accountable_id`
- Monetization support with `precision: 19, scale: 4`
- Comprehensive indexing for performance
- Foreign key constraints for data integrity

**Sources:** [db/schema.rb:22-48](), [db/schema.rb:207-228](), [db/schema.rb:730-740](), [db/schema.rb:110-121]()

---

# Page: Account Management

# Account Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/concerns/accountable_resource.rb](app/controllers/concerns/accountable_resource.rb)
- [app/controllers/properties_controller.rb](app/controllers/properties_controller.rb)
- [app/helpers/styled_form_builder.rb](app/helpers/styled_form_builder.rb)
- [app/models/account/anchorable.rb](app/models/account/anchorable.rb)
- [app/models/account/current_balance_manager.rb](app/models/account/current_balance_manager.rb)
- [app/models/account/reconcileable.rb](app/models/account/reconcileable.rb)
- [app/models/account/reconciliation_manager.rb](app/models/account/reconciliation_manager.rb)
- [app/models/balance/base_calculator.rb](app/models/balance/base_calculator.rb)
- [app/models/concerns/accountable.rb](app/models/concerns/accountable.rb)
- [app/models/plaid_account/processor.rb](app/models/plaid_account/processor.rb)
- [app/models/property.rb](app/models/property.rb)
- [app/views/accounts/_account.html.erb](app/views/accounts/_account.html.erb)
- [app/views/accounts/_form.html.erb](app/views/accounts/_form.html.erb)
- [app/views/shared/_money_field.html.erb](app/views/shared/_money_field.html.erb)
- [app/views/transactions/_form.html.erb](app/views/transactions/_form.html.erb)
- [test/controllers/properties_controller_test.rb](test/controllers/properties_controller_test.rb)
- [test/interfaces/accountable_resource_interface_test.rb](test/interfaces/accountable_resource_interface_test.rb)
- [test/models/account/current_balance_manager_test.rb](test/models/account/current_balance_manager_test.rb)
- [test/models/account/reconciliation_manager_test.rb](test/models/account/reconciliation_manager_test.rb)
- [test/system/accounts_test.rb](test/system/accounts_test.rb)

</details>



This document covers the account management system in Maybe, which handles the creation, updating, and maintenance of financial accounts within the multi-tenant family structure. The system supports both manual account entry and external account synchronization through services like Plaid.

For transaction-level operations within accounts, see [Transaction Processing](6.2). For balance reconciliation and valuation management, see [Valuations and Balance Reconciliation](6.3). For CSV data import, see [Data Import System](6.4). For external bank account connections, see [Plaid Integration](6.5).

## Account Architecture Overview

The account system is built around a polymorphic architecture using the `Accountable` concern pattern that supports multiple account types while maintaining a consistent interface for balance tracking, synchronization, and financial operations.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Controller Layer"
        AccountsController["AccountsController"]
        AccountableResource["AccountableResource concern"]
        DepositoryController["DepositoryController"]
        PropertyController["PropertiesController"]
        OtherControllers["Other Type Controllers"]
    end
    
    subgraph "Account Core"
        Account["Account model"]
        Accountable["Accountable concern"]
        BalanceManagers["Balance Management"]
    end
    
    subgraph "Polymorphic Account Types"
        Depository["Depository"]
        Investment["Investment"] 
        CreditCard["CreditCard"]
        Loan["Loan"]
        Property["Property"]
        Vehicle["Vehicle"]
        Crypto["Crypto"]
        OtherAsset["OtherAsset"]
        OtherLiability["OtherLiability"]
    end
    
    subgraph "Balance Management System"
        CurrentBalanceManager["Account::CurrentBalanceManager"]
        ReconciliationManager["Account::ReconciliationManager"]
        OpeningBalanceManager["Account::OpeningBalanceManager"]
    end
    
    subgraph "External Integration"
        PlaidProcessor["PlaidAccount::Processor"]
        PlaidAccount["PlaidAccount"]
    end
    
    AccountableResource --> DepositoryController
    AccountableResource --> PropertyController
    AccountableResource --> OtherControllers
    
    Account --> Accountable
    Accountable --> Depository
    Accountable --> Investment
    Accountable --> CreditCard
    Accountable --> Loan
    Accountable --> Property
    Accountable --> Vehicle
    Accountable --> Crypto
    Accountable --> OtherAsset
    Accountable --> OtherLiability
    
    Account --> BalanceManagers
    BalanceManagers --> CurrentBalanceManager
    BalanceManagers --> ReconciliationManager
    BalanceManagers --> OpeningBalanceManager
    
    PlaidProcessor --> Account
    PlaidAccount --> Account
```

**Sources:** [app/controllers/concerns/accountable_resource.rb:1-87](), [app/models/concerns/accountable.rb:1-94](), [app/models/account/current_balance_manager.rb:1-141](), [app/models/account/reconciliation_manager.rb:1-89](), [app/models/plaid_account/processor.rb:31-61]()

## Core Account Model and Polymorphic Architecture

The `Account` model serves as the central entity for all financial accounts in the system, using a polymorphic `accountable` association to support multiple account types while maintaining type safety through the `Accountable` concern.

### Account Types and Classification

The system defines nine distinct account types through the `Accountable::TYPES` constant:

```ruby
TYPES = %w[Depository Investment Crypto Property Vehicle OtherAsset CreditCard Loan OtherLiability]
```

Each account type implements the `Accountable` concern and provides specific attributes and behaviors:

| Account Type | Classification | Examples | Special Features |
|--------------|----------------|----------|------------------|
| `Depository` | Asset | Checking, Savings | Basic cash accounts |
| `Investment` | Asset | Brokerage, 401k | Holdings tracking |
| `Crypto` | Asset | Bitcoin, Ethereum | Digital currencies |
| `Property` | Asset | Houses, Real Estate | Address management |
| `Vehicle` | Asset | Cars, Boats | Make/model tracking |
| `OtherAsset` | Asset | Art, Collectibles | Generic assets |
| `CreditCard` | Liability | Credit Cards | Credit limits, APR |
| `Loan` | Liability | Mortgages, Personal | Interest rates, terms |
| `OtherLiability` | Liability | Other Debts | Generic liabilities |

### Accountable Concern Pattern

The `Accountable` concern defines the interface that all account types must implement:

```mermaid
graph TB
    subgraph "Accountable Interface"
        AccountableConcern["Accountable concern"]
        ClassificationMethod["classification()"]
        IconMethod["icon()"]
        ColorMethod["color()"]
        DisplayMethod["display_name()"]
        SubtypeSystem["SUBTYPES system"]
    end
    
    subgraph "Required Implementations"
        AssetClass["Asset Classification"]
        LiabilityClass["Liability Classification"] 
        IconDef["Icon Definition"]
        ColorDef["Color Definition"]
        SubtypeDef["Subtype Definitions"]
    end
    
    subgraph "Example: Property"
        PropertyModel["Property model"]
        PropertyIcon["icon: 'home'"]
        PropertyColor["color: '#06AED4'"]
        PropertyClass["classification: 'asset'"]
        PropertySubtypes["SUBTYPES hash"]
    end
    
    AccountableConcern --> ClassificationMethod
    AccountableConcern --> IconMethod
    AccountableConcern --> ColorMethod
    AccountableConcern --> DisplayMethod
    AccountableConcern --> SubtypeSystem
    
    ClassificationMethod --> AssetClass
    ClassificationMethod --> LiabilityClass
    IconMethod --> IconDef
    ColorMethod --> ColorDef
    SubtypeSystem --> SubtypeDef
    
    PropertyModel --> PropertyIcon
    PropertyModel --> PropertyColor
    PropertyModel --> PropertyClass
    PropertyModel --> PropertySubtypes
```

**Sources:** [app/models/concerns/accountable.rb:1-94](), [app/models/property.rb:19-31]()

### Balance Management Architecture

The Account model includes sophisticated balance management through specialized manager classes:

```mermaid
graph TB
    subgraph "Account Balance Management"
        Account["Account model"]
        Anchorable["Account::Anchorable concern"]
        Reconcileable["Account::Reconcileable concern"]
    end
    
    subgraph "Balance Managers"
        CurrentBalanceManager["Account::CurrentBalanceManager"]
        ReconciliationManager["Account::ReconciliationManager"]
        OpeningBalanceManager["Account::OpeningBalanceManager"]
    end
    
    subgraph "Balance Operations"
        SetCurrentBalance["set_current_balance()"]
        CreateReconciliation["create_reconciliation()"]
        SetOpeningBalance["set_opening_anchor_balance()"]
    end
    
    subgraph "Valuation Types"
        CurrentAnchor["current_anchor valuations"]
        Reconciliation["reconciliation valuations"]
        OpeningAnchor["opening_anchor valuations"]
    end
    
    Account --> Anchorable
    Account --> Reconcileable
    
    Anchorable --> CurrentBalanceManager
    Anchorable --> OpeningBalanceManager
    Reconcileable --> ReconciliationManager
    
    CurrentBalanceManager --> SetCurrentBalance
    ReconciliationManager --> CreateReconciliation
    OpeningBalanceManager --> SetOpeningBalance
    
    SetCurrentBalance --> CurrentAnchor
    CreateReconciliation --> Reconciliation
    SetOpeningBalance --> OpeningAnchor
```

**Sources:** [app/models/account/anchorable.rb:3-56](), [app/models/account/reconcileable.rb:1-20](), [app/models/account/current_balance_manager.rb:1-141](), [app/models/account/reconciliation_manager.rb:1-89]()

## Account Creation and Management

### AccountableResource Controller Pattern

The system uses the `AccountableResource` concern to provide a consistent interface for managing different account types through polymorphic controllers. Each account type has its own controller that includes this concern.

```mermaid
flowchart TD
    subgraph "Account Creation Flow"
        NewAction["new action"]
        BuildAccount["Build account with accountable"]
        ShowForm["Show creation form"]
        CreateAction["create action"]
        CreateAndSync["Family.accounts.create_and_sync"]
        LockAttributes["Lock saved attributes"]
        RedirectSuccess["Redirect to account or return_to"]
    end
    
    subgraph "Multi-Step Creation (Property Example)"
        PropertyNew["Properties#new"]
        PropertyCreate["Properties#create (draft)"]
        BalancesStep["Properties#balances"]
        AddressStep["Properties#address"]
        ActivateAccount["Activate account"]
    end
    
    NewAction --> BuildAccount
    BuildAccount --> ShowForm
    ShowForm --> CreateAction
    CreateAction --> CreateAndSync
    CreateAndSync --> LockAttributes
    LockAttributes --> RedirectSuccess
    
    PropertyNew --> PropertyCreate
    PropertyCreate --> BalancesStep
    BalancesStep --> AddressStep
    AddressStep --> ActivateAccount
```

**Sources:** [app/controllers/concerns/accountable_resource.rb:18-41](), [app/controllers/properties_controller.rb:6-78]()

### Account Creation Implementation

The `AccountableResource` concern standardizes account creation across all account types:

```ruby
def new
  @account = Current.family.accounts.build(
    currency: Current.family.currency,
    accountable: accountable_type.new
  )
end

def create
  @account = Current.family.accounts.create_and_sync(account_params.except(:return_to))
  @account.lock_saved_attributes!

  redirect_to account_params[:return_to].presence || @account, 
              notice: t("accounts.create.success", type: accountable_type.name.underscore.humanize)
end
```

**Sources:** [app/controllers/concerns/accountable_resource.rb:18-41]()

### Draft Account System

Some account types (like Property) use a multi-step creation process with draft status:

```ruby
def create
  @account = Current.family.accounts.create!(
    property_params.merge(currency: Current.family.currency, balance: 0, status: "draft")
  )

  redirect_to balances_property_path(@account)
end
```

**Sources:** [app/controllers/properties_controller.rb:10-16]()

### Balance Update Strategies

The balance management system implements different strategies for manual vs. linked accounts:

```mermaid
sequenceDiagram
    participant User
    participant AccountableResource
    participant CurrentBalanceManager
    participant ReconciliationManager
    participant Account
    
    User->>AccountableResource: Update account balance
    AccountableResource->>CurrentBalanceManager: set_current_balance(balance)
    
    alt Manual Account with Reconciliations
        CurrentBalanceManager->>ReconciliationManager: reconcile_balance()
        ReconciliationManager->>Account: Create/update reconciliation valuation
    else Manual Cash Account (no reconciliations)
        CurrentBalanceManager->>Account: Adjust opening balance with delta
    else Linked Account
        CurrentBalanceManager->>Account: Update current_anchor valuation
    end
    
    CurrentBalanceManager->>Account: Update cached balance field
    CurrentBalanceManager->>Account: sync_later
```

**Sources:** [app/controllers/concerns/accountable_resource.rb:44-65](), [app/models/account/current_balance_manager.rb:69-103]()

### Balance Update Implementation

The `AccountableResource` concern handles balance updates through the account's balance management system:

```ruby
def update
  # Handle balance update if provided
  if account_params[:balance].present?
    result = @account.set_current_balance(account_params[:balance].to_d)
    unless result.success?
      @error_message = result.error_message
      render :edit, status: :unprocessable_entity
      return
    end
    @account.sync_later
  end

  # Update remaining account attributes
  update_params = account_params.except(:return_to, :balance, :currency)
  unless @account.update(update_params)
    @error_message = @account.errors.full_messages.join(", ")
    render :edit, status: :unprocessable_entity
    return
  end
end
```

**Sources:** [app/controllers/concerns/accountable_resource.rb:44-65]()

## Balance Reconciliation System

The account management system includes a sophisticated balance reconciliation system that handles manual balance updates and maintains audit trails through valuation entries.

### Reconciliation Manager Architecture

```mermaid
graph TB
    subgraph "Reconciliation Components"
        ReconciliationManager["Account::ReconciliationManager"]
        ReconciliationResult["ReconciliationResult struct"]
        PrepareReconciliation["prepare_reconciliation()"]
        DeriveBalance["derive_cash_balance()"]
    end
    
    subgraph "Reconciliation Types"
        NewReconciliation["New reconciliation"]
        UpdateExisting["Update existing reconciliation"]
        DateConflict["Handle date conflicts"]
        DryRun["Dry run validation"]
    end
    
    subgraph "Balance Components"
        TotalBalance["Total balance"]
        CashBalance["Cash balance"]
        NonCashBalance["Non-cash balance (holdings)"]
        OldComponents["Old balance components"]
    end
    
    ReconciliationManager --> ReconciliationResult
    ReconciliationManager --> PrepareReconciliation
    ReconciliationManager --> DeriveBalance
    
    PrepareReconciliation --> NewReconciliation
    PrepareReconciliation --> UpdateExisting
    PrepareReconciliation --> DateConflict
    PrepareReconciliation --> DryRun
    
    DeriveBalance --> TotalBalance
    DeriveBalance --> CashBalance
    DeriveBalance --> NonCashBalance
    DeriveBalance --> OldComponents
```

**Sources:** [app/models/account/reconciliation_manager.rb:1-89](), [test/models/account/reconciliation_manager_test.rb:1-102]()

### Current Balance Management Strategies

The `CurrentBalanceManager` implements different strategies based on account type and existing data:

| Strategy | Condition | Implementation | Purpose |
|----------|-----------|----------------|---------|
| **Reconciliation Append** | Account has existing reconciliations | Create new reconciliation valuation | Track value changes over time |
| **Transaction Adjustment** | Cash account with no reconciliations | Adjust opening balance by delta | Maintain transaction integrity |
| **Current Anchor Update** | Linked accounts | Update current_anchor valuation | Sync with external data |

**Sources:** [app/models/account/current_balance_manager.rb:69-103](), [test/models/account/current_balance_manager_test.rb:14-129]()

## Account Type-Specific Features

Each account type implements specific functionality through the `Accountable` concern while sharing common account management features.

### Property Account Example

The Property account type demonstrates the full polymorphic pattern with multi-step creation and address management:

```mermaid
graph TB
    subgraph "Property-Specific Features"
        PropertyModel["Property model"]
        PropertySubtypes["Property subtypes"]
        AddressManagement["Address management"]
        PropertyController["PropertiesController"]
    end
    
    subgraph "Property Creation Flow"
        CreateDraft["Create draft property"]
        BalancesStep["Set property balance"]
        AddressStep["Set property address"]
        ActivateProperty["Activate property"]
    end
    
    subgraph "Property Attributes"
        YearBuilt["year_built"]
        AreaValue["area_value"]
        AreaUnit["area_unit"]
        PropertyType["Property type (subtype)"]
        AddressFields["Address fields"]
    end
    
    PropertyModel --> PropertySubtypes
    PropertyModel --> AddressManagement
    PropertyModel --> PropertyController
    
    PropertyController --> CreateDraft
    CreateDraft --> BalancesStep
    BalancesStep --> AddressStep
    AddressStep --> ActivateProperty
    
    PropertyModel --> YearBuilt
    PropertyModel --> AreaValue
    PropertyModel --> AreaUnit
    PropertyModel --> PropertyType
    AddressManagement --> AddressFields
```

**Sources:** [app/models/property.rb:1-57](), [app/controllers/properties_controller.rb:1-99](), [test/controllers/properties_controller_test.rb:11-35]()

### Property Subtypes System

Property accounts implement a sophisticated subtype system:

```ruby
SUBTYPES = {
  "single_family_home" => { short: "Single Family Home", long: "Single Family Home" },
  "multi_family_home" => { short: "Multi-Family Home", long: "Multi-Family Home" },
  "condominium" => { short: "Condo", long: "Condominium" },
  "townhouse" => { short: "Townhouse", long: "Townhouse" },
  "investment_property" => { short: "Investment Property", long: "Investment Property" },
  "second_home" => { short: "Second Home", long: "Second Home" }
}.freeze
```

**Sources:** [app/models/property.rb:4-11]()

### System Test Coverage for Account Types

The system provides comprehensive test coverage for all account types:

| Account Type | Test Features | Special Validations |
|--------------|---------------|-------------------|
| `Depository` | Basic creation | Name and balance required |
| `Investment` | Basic creation | Balance tracking |
| `Crypto` | Basic creation | Digital currency support |
| `Property` | Multi-step creation | Address required for activation |
| `Vehicle` | Make/model fields | Vehicle-specific attributes |
| `CreditCard` | Credit limit, APR | Available credit, minimum payment |
| `Loan` | Interest rate, term | Principal balance tracking |
| `OtherAsset` | Basic creation | Generic asset handling |
| `OtherLiability` | Basic creation | Generic liability handling |

**Sources:** [test/system/accounts_test.rb:13-96]()

## Plaid Account Integration

The account system integrates with Plaid through the `PlaidAccount::Processor` which handles automatic account creation and synchronization.

### Plaid Account Processing Flow

```mermaid
sequenceDiagram
    participant PlaidAPI
    participant PlaidProcessor
    participant AccountCreation
    participant BalanceManager
    participant Database
    
    PlaidAPI->>PlaidProcessor: Process Plaid account data
    PlaidProcessor->>AccountCreation: find_or_initialize_by(plaid_account_id)
    PlaidProcessor->>AccountCreation: enrich_attributes(name, subtype)
    PlaidProcessor->>AccountCreation: assign_attributes(accountable, balance)
    AccountCreation->>Database: save!
    PlaidProcessor->>BalanceManager: set_current_balance(balance)
    BalanceManager->>Database: Create current_anchor valuation
    
    PlaidProcessor->>PlaidProcessor: process_transactions
    PlaidProcessor->>PlaidProcessor: process_investments
    PlaidProcessor->>PlaidProcessor: process_liabilities
```

**Sources:** [app/models/plaid_account/processor.rb:31-62]()

### Plaid Account Creation

The `PlaidAccount::Processor` creates or updates accounts based on Plaid data:

```ruby
def process_account!
  PlaidAccount.transaction do
    account = family.accounts.find_or_initialize_by(
      plaid_account_id: plaid_account.id
    )

    # Name and subtype are the only attributes a user can override for Plaid accounts
    account.enrich_attributes(
      {
        name: plaid_account.name,
        subtype: map_subtype(plaid_account.plaid_type, plaid_account.plaid_subtype)
      },
      source: "plaid"
    )

    account.assign_attributes(
      accountable: map_accountable(plaid_account.plaid_type),
      balance: balance_calculator.balance,
      currency: plaid_account.currency,
      cash_balance: balance_calculator.cash_balance
    )

    account.save!

    # Create or update the current balance anchor valuation for event-sourced ledger
    account.set_current_balance(balance_calculator.balance)
  end
end
```

**Sources:** [app/models/plaid_account/processor.rb:31-62]()

## Account UI Components and Form System

The account management interface uses a sophisticated form builder system with polymorphic forms for different account types.

### Form Builder Architecture

```mermaid
graph TB
    subgraph "Form Builder System"
        StyledFormBuilder["StyledFormBuilder"]
        MoneyFieldPartial["shared/_money_field.html.erb"]
        AccountForm["accounts/_form.html.erb"]
        TypeSpecificForms["Type-specific forms"]
    end
    
    subgraph "Form Field Types"
        MoneyField["money_field()"]
        TextField["text_field()"]
        SelectField["collection_select()"]
        ToggleField["toggle()"]
        SubmitButton["submit()"]
    end
    
    subgraph "Account Creation UI"
        NewAccountModal["New account modal"]
        TypeSelection["Account type selection"]
        BalanceEntry["Balance entry options"]
        TypeSpecificFields["Type-specific field sets"]
    end
    
    subgraph "Stimulus Controllers"
        MoneyFieldController["money-field controller"]
        AutoSubmitController["auto-submit-form controller"]
        TooltipController["tooltip controller"]
    end
    
    StyledFormBuilder --> MoneyField
    StyledFormBuilder --> TextField
    StyledFormBuilder --> SelectField
    StyledFormBuilder --> ToggleField
    StyledFormBuilder --> SubmitButton
    
    MoneyField --> MoneyFieldPartial
    AccountForm --> StyledFormBuilder
    AccountForm --> TypeSpecificForms
    
    NewAccountModal --> TypeSelection
    TypeSelection --> BalanceEntry
    BalanceEntry --> TypeSpecificFields
    
    MoneyFieldPartial --> MoneyFieldController
    StyledFormBuilder --> AutoSubmitController
    StyledFormBuilder --> TooltipController
```

**Sources:** [app/helpers/styled_form_builder.rb:1-138](), [app/views/shared/_money_field.html.erb:1-86](), [app/views/accounts/_form.html.erb:1-22]()

### Money Field Implementation

The money field component supports multi-currency input with real-time symbol updates:

```erb
<div class="flex items-center gap-1">
  <div class="flex items-center grow gap-1">
    <span class="text-subdued text-sm" data-money-field-target="symbol">
      <%= currency.symbol %>
    </span>

    <%= form.number_field amount_method,
      class: "form-field__input",
      step: currency.step,
      data: {
        "money-field-target": "amount",
        "auto-submit-form-target": ("auto" if options[:auto_submit])
      }.compact %>
  </div>

  <% unless options[:hide_currency] %>
    <%= form.select currency_method,
                  Money::Currency.as_options.map(&:iso_code),
                  { selected: currency.iso_code },
                  {
                    class: "w-fit pr-5 disabled:text-subdued form-field__input",
                    data: {
                      "money-field-target": "currency",
                      action: "change->money-field#handleCurrencyChange"
                    }
                  } %>
  <% end %>
</div>
```

**Sources:** [app/views/shared/_money_field.html.erb:40-82]()

### Account List Interface

The account display system shows accounts grouped by type with status indicators:

```mermaid
graph LR
    subgraph "Account Display Components"
        AccountPartial["accounts/_account.html.erb"]
        AccountLogo["accounts/_logo"]
        StatusIndicators["Status indicators"]
        BalanceDisplay["Balance display"]
    end
    
    subgraph "Account States"
        ActiveAccount["Active account"]
        DraftAccount["Draft account"]
        SyncingAccount["Syncing account"]
        DeletingAccount["Pending deletion"]
    end
    
    subgraph "Actions"
        EditLink["Edit account link"]
        ToggleActive["Active/inactive toggle"]
        CompleteSetup["Complete setup button"]
        MenuActions["Account menu actions"]
    end
    
    AccountPartial --> AccountLogo
    AccountPartial --> StatusIndicators
    AccountPartial --> BalanceDisplay
    
    StatusIndicators --> ActiveAccount
    StatusIndicators --> DraftAccount
    StatusIndicators --> SyncingAccount
    StatusIndicators --> DeletingAccount
    
    AccountPartial --> EditLink
    AccountPartial --> ToggleActive
    AccountPartial --> CompleteSetup
    AccountPartial --> MenuActions
```

**Sources:** [app/views/accounts/_account.html.erb:1-62]()

## Integration Points

The account management system integrates with several other subsystems:

| Integration | Purpose | Implementation |
|-------------|---------|----------------|
| **Family Multi-tenancy** | Account isolation by family | `belongs_to :family` |
| **Entry System** | Transaction and valuation tracking | `has_many :entries` |
| **Plaid Integration** | External bank account sync | `PlaidAccount` association |
| **Import System** | CSV data import | `belongs_to :import, optional: true` |
| **Background Jobs** | Asynchronous processing | `SyncJob`, `DestroyJob` |

**Sources:** [app/models/account.rb:6-15]()

---

# Page: Transaction Processing

# Transaction Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/transactions_controller.rb](app/controllers/transactions_controller.rb)
- [app/javascript/controllers/bulk_select_controller.js](app/javascript/controllers/bulk_select_controller.js)
- [app/views/trades/_trade.html.erb](app/views/trades/_trade.html.erb)
- [app/views/transactions/_selection_bar.html.erb](app/views/transactions/_selection_bar.html.erb)
- [app/views/transactions/_transaction.html.erb](app/views/transactions/_transaction.html.erb)
- [app/views/transactions/_transfer_match.html.erb](app/views/transactions/_transfer_match.html.erb)
- [app/views/transactions/index.html.erb](app/views/transactions/index.html.erb)
- [app/views/transactions/show.html.erb](app/views/transactions/show.html.erb)
- [app/views/valuations/_valuation.html.erb](app/views/valuations/_valuation.html.erb)
- [config/locales/views/transactions/en.yml](config/locales/views/transactions/en.yml)
- [test/controllers/transactions_controller_test.rb](test/controllers/transactions_controller_test.rb)
- [test/system/transactions_test.rb](test/system/transactions_test.rb)

</details>



This document covers the transaction processing system in Maybe Finance, including transaction creation, categorization, search and filtering, and bulk operations. Transactions represent financial events like income and expenses that flow through accounts.

For account-level operations and balance management, see [Account Management](#6.1). For data import workflows, see [Data Import System](#6.4). For investment-specific transaction types (trades), see [Securities and Investments](#3.4).

## Transaction Creation Workflow

The transaction creation process follows Rails conventions with additional business logic for financial data integrity and account synchronization.

```mermaid
flowchart TD
    USER["User"] --> NEW_FORM["new_transaction_path"]
    NEW_FORM --> CONTROLLER["TransactionsController#new"]
    CONTROLLER --> CATEGORIES["Load income/expense categories"]
    CATEGORIES --> FORM_RENDER["Render transaction form"]
    
    FORM_RENDER --> SUBMIT["Form submission"]
    SUBMIT --> CREATE["TransactionsController#create"]
    CREATE --> FIND_ACCOUNT["Find family account"]
    FIND_ACCOUNT --> BUILD_ENTRY["Build Entry with Transaction"]
    BUILD_ENTRY --> VALIDATE["Validate entry_params"]
    
    VALIDATE -->|Valid| SAVE["@entry.save"]
    VALIDATE -->|Invalid| ERROR_RENDER["Render :new with errors"]
    
    SAVE --> SYNC_ACCOUNT["@entry.sync_account_later"]
    SYNC_ACCOUNT --> LOCK_ATTRS["Lock saved attributes"]
    LOCK_ATTRS --> REDIRECT["Redirect to account"]
    
    ERROR_RENDER --> FORM_RENDER
```

**Sources**: [app/controllers/transactions_controller.rb:6-10](), [app/controllers/transactions_controller.rb:56-74]()

The controller loads income and expense categories for the form and processes the nature (inflow/outflow) to determine the correct amount sign. Each successful creation triggers account synchronization and attribute locking to prevent unintended modifications.

## Transaction Listing and Search System

Transaction listing combines search, filtering, and pagination through a dedicated search class and parameter management system.

```mermaid
flowchart TD
    INDEX_REQUEST["transactions_path"] --> STORE_PARAMS["store_params!"]
    STORE_PARAMS --> CHECK_RESTORE["should_restore_params?"]
    CHECK_RESTORE -->|Yes| RESTORE["Redirect with stored params"]
    CHECK_RESTORE -->|No| CONTINUE["Continue processing"]
    
    CONTINUE --> SEARCH_PARAMS["search_params"]
    SEARCH_PARAMS --> TRANSACTION_SEARCH["Transaction::Search.new"]
    TRANSACTION_SEARCH --> BASE_SCOPE["@search.transactions_scope"]
    
    BASE_SCOPE --> INCLUDES["Add includes for associations"]
    INCLUDES --> PAGY["pagy(base_scope, limit: per_page)"]
    PAGY --> RENDER_INDEX["Render index with @transactions"]
    
    RESTORE --> INDEX_REQUEST
    
    SEARCH_FILTERS["Search filters"] --> SEARCH_PARAMS
    SEARCH_FILTERS --> CLEAR_FILTER["clear_filter action"]
    CLEAR_FILTER --> UPDATE_SESSION["Update session params"]
    UPDATE_SESSION --> REDIRECT_FILTERED["Redirect with updated params"]
```

**Sources**: [app/controllers/transactions_controller.rb:12-25](), [app/controllers/transactions_controller.rb:144-163](), [app/controllers/transactions_controller.rb:165-183]()

The system maintains search state in the user session and supports parameter restoration when returning to the transaction list. Default filters include a 30-day lookback unless explicitly cleared.

### Search Parameters and Filtering

The search system accepts multiple filter types through the `search_params` method:

| Filter Type | Parameter | Description |
|-------------|-----------|-------------|
| Date Range | `start_date`, `end_date` | Date boundaries for transaction search |
| Text Search | `search` | Full-text search across transaction names |
| Amount | `amount`, `amount_operator` | Numeric filtering with comparison operators |
| Accounts | `accounts`, `account_ids` | Filter by specific accounts |
| Categories | `categories` | Filter by transaction categories |
| Merchants | `merchants` | Filter by merchant associations |
| Types | `types` | Filter by transaction type (income/expense/transfer) |
| Tags | `tags` | Filter by assigned tags |

**Sources**: [app/controllers/transactions_controller.rb:144-163]()

## Transaction Display and Categorization

Individual transactions are rendered with category information, merchant details, and transfer status indicators.

```mermaid
flowchart LR
    TRANSACTION_PARTIAL["_transaction.html.erb"] --> ENTRY_DATA["entry.entryable"]
    ENTRY_DATA --> CHECKBOX["Bulk selection checkbox"]
    ENTRY_DATA --> MERCHANT_LOGO["Merchant logo or icon"]
    ENTRY_DATA --> TRANSACTION_LINK["Link to transaction detail"]
    ENTRY_DATA --> CATEGORY_DISPLAY["Category badge"]
    ENTRY_DATA --> AMOUNT_DISPLAY["Formatted amount"]
    
    TRANSACTION_LINK --> SHOW_DRAWER["Transaction detail drawer"]
    MERCHANT_LOGO --> MERCHANT_INFO["Merchant name and logo"]
    CATEGORY_DISPLAY --> CATEGORY_INFO["Category name and styling"]
    AMOUNT_DISPLAY --> MONEY_FORMAT["Currency-formatted display"]
    
    TRANSFER_CHECK{"Is Transfer?"} --> TRANSFER_MATCH["Transfer match indicator"]
    TRANSFER_CHECK --> REGULAR_FLOW["Regular transaction flow"]
```

**Sources**: [app/views/transactions/_transaction.html.erb:1-103]()

Transactions display merchant logos when available, falling back to generated icons. Transfer transactions show special matching indicators and different account display logic.

## Bulk Operations System

The bulk operations system enables multi-selection and batch processing of transactions through JavaScript controllers and form handling.

```mermaid
flowchart TD
    BULK_SELECT_CONTROLLER["bulk_select_controller.js"] --> SELECTION_TARGETS["Row/Group/SelectionBar targets"]
    SELECTION_TARGETS --> TOGGLE_SELECTION["toggleRowSelection()"]
    TOGGLE_SELECTION --> UPDATE_SELECTED_IDS["selectedIdsValue array"]
    
    UPDATE_SELECTED_IDS --> UPDATE_VIEW["_updateView()"]
    UPDATE_VIEW --> UPDATE_SELECTION_BAR["_updateSelectionBar()"]
    UPDATE_VIEW --> UPDATE_GROUPS["_updateGroups()"]
    UPDATE_VIEW --> UPDATE_ROWS["_updateRows()"]
    
    SELECTION_BAR["Selection bar UI"] --> BULK_EDIT["Bulk edit drawer"]
    SELECTION_BAR --> BULK_DELETE["Bulk delete form"]
    
    BULK_EDIT --> SUBMIT_BULK["submitBulkRequest()"]
    SUBMIT_BULK --> ADD_HIDDEN_INPUTS["Add entry_ids[] inputs"]
    ADD_HIDDEN_INPUTS --> FORM_SUBMIT["form.requestSubmit()"]
    
    PAGE_SELECTION["togglePageSelection()"] --> SELECT_ALL["_selectAll()"]
    GROUP_SELECTION["toggleGroupSelection()"] --> GROUP_ROWS["Process group rows"]
```

**Sources**: [app/javascript/controllers/bulk_select_controller.js:1-166](), [app/views/transactions/_selection_bar.html.erb:1-24]()

The bulk selection system maintains state in JavaScript and dynamically adds hidden form inputs for selected transaction IDs when submitting bulk operations.

### Bulk Selection Hierarchy

The system supports three levels of selection hierarchy:

1. **Page-level**: Select/deselect all visible transactions
2. **Group-level**: Select/deselect transactions grouped by date
3. **Individual**: Select/deselect specific transactions

**Sources**: [app/javascript/controllers/bulk_select_controller.js:46-72]()

## Transaction Detail Management

The transaction detail view provides comprehensive editing capabilities through auto-submitting forms and sectioned organization.

```mermaid
flowchart TD
    TRANSACTION_SHOW["show.html.erb"] --> OVERVIEW_SECTION["Overview section"]
    TRANSACTION_SHOW --> DETAILS_SECTION["Details section"]
    TRANSACTION_SHOW --> SETTINGS_SECTION["Settings section"]
    
    OVERVIEW_SECTION --> NAME_FIELD["Name field"]
    OVERVIEW_SECTION --> DATE_FIELD["Date field"]
    OVERVIEW_SECTION --> NATURE_SELECT["Income/Expense select"]
    OVERVIEW_SECTION --> AMOUNT_FIELD["Amount field"]
    OVERVIEW_SECTION --> CATEGORY_SELECT["Category select"]
    
    DETAILS_SECTION --> ACCOUNT_DISPLAY["Account (read-only)"]
    DETAILS_SECTION --> MERCHANT_SELECT["Merchant select"]
    DETAILS_SECTION --> TAGS_SELECT["Tags multi-select"]
    DETAILS_SECTION --> NOTES_AREA["Notes textarea"]
    
    SETTINGS_SECTION --> EXCLUDED_TOGGLE["Excluded toggle"]
    SETTINGS_SECTION --> ONE_TIME_TOGGLE["One-time toggle"]
    SETTINGS_SECTION --> TRANSFER_MATCHER["Transfer matcher link"]
    SETTINGS_SECTION --> DELETE_BUTTON["Delete button"]
    
    AUTO_SUBMIT["auto-submit-form controller"] --> FIELD_UPDATES["Field change detection"]
    FIELD_UPDATES --> FORM_SUBMISSION["Automatic form submission"]
```

**Sources**: [app/views/transactions/show.html.erb:1-173]()

All form fields use auto-submission for immediate persistence, with specific handling for linked transactions that may have restricted editability.

## Transfer Processing Integration

Transactions can be part of transfer relationships, requiring special handling in the UI and business logic.

```mermaid
flowchart LR
    TRANSACTION_DISPLAY["Transaction display"] --> TRANSFER_CHECK{"Is transfer?"}
    TRANSFER_CHECK -->|Yes| TRANSFER_INDICATORS["Transfer indicators"]
    TRANSFER_CHECK -->|No| REGULAR_DISPLAY["Regular transaction display"]
    
    TRANSFER_INDICATORS --> TRANSFER_LINK["Link to transfer detail"]
    TRANSFER_INDICATORS --> MATCH_STATUS["Match status display"]
    TRANSFER_INDICATORS --> SPECIAL_AMOUNT["Special amount formatting"]
    
    MATCH_STATUS --> CONFIRMED_ICON["Confirmed link icon"]
    MATCH_STATUS --> PENDING_BADGE["Auto-matched badge"]
    MATCH_STATUS --> CONFIRM_BUTTON["Confirm match button"]
    MATCH_STATUS --> REJECT_BUTTON["Reject match button"]
    
    TRANSFER_MATCHER["Transfer matcher"] --> NEW_TRANSFER_MATCH["new_transaction_transfer_match_path"]
```

**Sources**: [app/views/transactions/_transaction.html.erb:38-83](), [app/views/transactions/_transfer_match.html.erb:1-29]()

Transfer transactions display differently in global views, showing "+/-" amounts and linking to transfer detail pages rather than individual transaction pages.

## Form Parameter Processing

Transaction forms handle complex parameter processing including amount signing and nested attributes for the polymorphic relationship.

```mermaid
flowchart TD
    ENTRY_PARAMS["entry_params method"] --> PERMIT_PARAMS["Permit allowed parameters"]
    PERMIT_PARAMS --> EXTRACT_NATURE["Extract nature parameter"]
    EXTRACT_NATURE --> AMOUNT_PRESENT{"Amount present?"}
    
    AMOUNT_PRESENT -->|Yes| SIGN_AMOUNT["Apply inflow/outflow signing"]
    AMOUNT_PRESENT -->|No| MERGE_PARAMS["Merge parameters"]
    
    SIGN_AMOUNT --> INFLOW_CHECK{"Nature == inflow?"}
    INFLOW_CHECK -->|Yes| NEGATIVE_AMOUNT["amount = -amount"]
    INFLOW_CHECK -->|No| POSITIVE_AMOUNT["amount = +amount"]
    
    NEGATIVE_AMOUNT --> MERGE_PARAMS
    POSITIVE_AMOUNT --> MERGE_PARAMS
    MERGE_PARAMS --> RETURN_PARAMS["Return processed params"]
    
    ENTRYABLE_ATTRIBUTES["entryable_attributes"] --> CATEGORY_ID["category_id"]
    ENTRYABLE_ATTRIBUTES --> MERCHANT_ID["merchant_id"]
    ENTRYABLE_ATTRIBUTES --> TAG_IDS["tag_ids array"]
    ENTRYABLE_ATTRIBUTES --> KIND["kind (one_time/standard)"]
```

**Sources**: [app/controllers/transactions_controller.rb:128-142]()

The parameter processing converts UI-friendly "nature" values (inflow/outflow) into the correct amount signs for database storage, ensuring consistent financial calculation throughout the system.

---

# Page: Valuations and Balance Reconciliation

# Valuations and Balance Reconciliation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/valuations_controller.rb](app/controllers/valuations_controller.rb)
- [app/models/investment.rb](app/models/investment.rb)
- [app/views/entries/_selection_bar.html.erb](app/views/entries/_selection_bar.html.erb)
- [app/views/valuations/_confirmation_contents.html.erb](app/views/valuations/_confirmation_contents.html.erb)
- [app/views/valuations/confirm_create.html.erb](app/views/valuations/confirm_create.html.erb)
- [app/views/valuations/confirm_update.html.erb](app/views/valuations/confirm_update.html.erb)
- [app/views/valuations/new.html.erb](app/views/valuations/new.html.erb)
- [app/views/valuations/show.html.erb](app/views/valuations/show.html.erb)
- [test/controllers/valuations_controller_test.rb](test/controllers/valuations_controller_test.rb)

</details>



This document covers the valuation and balance reconciliation system in Maybe Finance, which allows users to manually update account balances and reconcile them with actual values. The system handles balance anchoring, recalculation of dependent transactions, and account-specific reconciliation logic for different financial account types.

For information about the broader transaction processing system, see [Transaction Processing](#6.2). For details about account management and polymorphic account types, see [Account Management](#6.1).

## Purpose and Scope

The valuation system enables users to:
- Manually set account balances at specific dates (balance anchoring)
- Reconcile account values with real-world balances
- Handle complex investment account reconciliation with holdings and cash components
- Automatically recalculate all subsequent transaction balances
- Maintain data consistency across the financial timeline

## System Overview

The valuation system is built around the `Valuation` model, which is a polymorphic entry type that represents manual balance updates. When a valuation is created or updated, the system performs a reconciliation that adjusts the account's balance timeline.

```mermaid
graph TD
    User["User Input"] --> ValuationForm["ValuationForm"]
    ValuationForm --> ConfirmStep["Confirmation Step"]
    ConfirmStep --> Reconciliation["Account Reconciliation"]
    Reconciliation --> SyncJob["SyncJob"]
    
    subgraph "Entry System"
        Entry["Entry (Base)"]
        Valuation["Valuation"]
        Entry --> Valuation
    end
    
    subgraph "Account Types"
        Investment["Investment Account"]
        Depository["Depository Account"]
        CreditCard["Credit Card"]
        Property["Property"]
        Other["Other Assets/Liabilities"]
    end
    
    Reconciliation --> Investment
    Reconciliation --> Depository
    Reconciliation --> CreditCard
    Reconciliation --> Property
    Reconciliation --> Other
    
    Investment --> HoldingsCalc["Holdings + Cash Calculation"]
    Depository --> SimpleBalance["Simple Balance Update"]
    CreditCard --> SimpleBalance
    Property --> SimpleBalance
    Other --> SimpleBalance
    
    HoldingsCalc --> TimelineUpdate["Balance Timeline Update"]
    SimpleBalance --> TimelineUpdate
    TimelineUpdate --> SyncJob
```

Sources: [app/controllers/valuations_controller.rb:1-89](), [app/models/investment.rb:1-31](), [test/controllers/valuations_controller_test.rb:1-53]()

## Reconciliation Process Flow

The reconciliation process follows a two-phase approach: confirmation and execution. This ensures users understand the impact of their changes before committing them.

```mermaid
sequenceDiagram
    participant User
    participant ValuationsController
    participant Account
    participant Entry
    participant SyncJob
    
    User->>ValuationsController: POST /valuations/confirm_create
    ValuationsController->>Account: create_reconciliation(dry_run: true)
    Account-->>ValuationsController: ReconciliationDryRun
    ValuationsController-->>User: Show confirmation dialog
    
    User->>ValuationsController: POST /valuations (confirm)
    ValuationsController->>Account: create_reconciliation(balance, date)
    Account->>Entry: Create Valuation entry
    Entry-->>Account: Success
    Account-->>ValuationsController: Success result
    ValuationsController->>SyncJob: Enqueue sync
    ValuationsController-->>User: Redirect to account
```

Sources: [app/controllers/valuations_controller.rb:4-48](), [app/views/valuations/confirm_create.html.erb:1-19]()

### Controller Actions

The `ValuationsController` implements the following key actions:

| Action | Purpose | HTTP Method | Route |
|--------|---------|-------------|-------|
| `confirm_create` | Shows dry run of new reconciliation | POST | `/valuations/confirm_create` |
| `create` | Executes the reconciliation | POST | `/valuations` |
| `confirm_update` | Shows dry run of reconciliation update | POST | `/valuations/:id/confirm_update` |
| `update` | Updates existing reconciliation | PATCH | `/valuations/:id` |

Each action uses the account's reconciliation methods with optional `dry_run: true` for preview functionality.

Sources: [app/controllers/valuations_controller.rb:4-83]()

## Account-Specific Reconciliation Logic

Different account types require specialized reconciliation handling, particularly investment accounts which must balance holdings value against cash positions.

### Investment Account Reconciliation

Investment accounts have complex reconciliation logic that separates total account value into holdings value and brokerage cash:

```mermaid
graph LR
    TotalValue["Total Account Value"] --> Holdings["Holdings Value"]
    TotalValue --> BrokerageCash["Brokerage Cash"]
    
    Holdings --> Stocks["Stock Positions"]
    Holdings --> Bonds["Bond Positions"]
    Holdings --> ETFs["ETF Positions"]
    
    BrokerageCash --> PositiveCash["Available Cash"]
    BrokerageCash --> NegativeCash["Margin/Overdraft"]
    
    subgraph "Display Logic"
        Holdings --> HoldingsDisplay["Holdings: $X,XXX"]
        PositiveCash --> CashDisplay["Cash: +$XXX"]
        NegativeCash --> MarginDisplay["Cash: -$XXX (red)"]
    end
```

Sources: [app/views/valuations/_confirmation_contents.html.erb:4-23]()

The investment reconciliation shows:
- Total account value (user input)
- Calculated holdings value (total minus cash)
- Brokerage cash balance (can be negative for margin accounts)

### Non-Investment Account Reconciliation

For other account types, reconciliation is simpler and updates the account balance directly:

- **Depository accounts**: Account balance
- **Credit cards**: Credit card balance  
- **Loans**: Loan balance
- **Property**: Property value
- **Vehicles**: Vehicle value
- **Crypto**: Crypto balance
- **Other assets/liabilities**: Asset/liability value

Sources: [app/views/valuations/_confirmation_contents.html.erb:24-48]()

## User Interface Flow

The valuation UI implements a multi-step workflow with confirmation dialogs to prevent accidental balance changes.

### Creation Flow

```mermaid
flowchart TD
    NewButton["New Valuation Button"] --> NewForm["new.html.erb"]
    NewForm --> DateAmount["Enter Date & Amount"]
    DateAmount --> ConfirmCreate["confirm_create.html.erb"]
    ConfirmCreate --> Preview["Preview Changes"]
    Preview --> Decision{User Confirms?}
    Decision -->|Yes| Create["Create Reconciliation"]
    Decision -->|No| NewForm
    Create --> AccountPage["Redirect to Account"]
```

Sources: [app/views/valuations/new.html.erb:1-19](), [app/views/valuations/confirm_create.html.erb:1-19]()

### Update Flow

```mermaid
flowchart TD
    ShowEntry["show.html.erb"] --> EditForm["Edit Date/Amount"]
    EditForm --> ConfirmUpdate["confirm_update.html.erb"]
    ConfirmUpdate --> PreviewUpdate["Preview Changes"]
    PreviewUpdate --> Decision{User Confirms?}
    Decision -->|Yes| Update["Update Reconciliation"]
    Decision -->|No| ShowEntry
    Update --> AccountPage["Return to Account"]
    
    ShowEntry --> NotesEdit["Edit Notes (auto-submit)"]
    NotesEdit --> AutoSave["Auto-save Notes"]
    AutoSave --> ShowEntry
```

Sources: [app/views/valuations/show.html.erb:1-75](), [app/views/valuations/confirm_update.html.erb:1-18]()

### Key UI Components

The valuation forms use several specialized components:

- `money_field` with `disable_currency: true` for amount input
- `date_field` with min/max validation 
- `auto-submit-form` controller for notes editing
- Confirmation dialogs showing reconciliation previews
- Account-specific balance breakdown displays

Sources: [app/views/valuations/show.html.erb:17-53]()

## Technical Implementation

### Entry Polymorphism Integration

Valuations inherit from the `Entry` polymorphic system and implement the `EntryableResource` interface:

```mermaid
classDiagram
    class Entry {
        +entryable_type: string
        +entryable_id: integer
        +amount: decimal
        +date: date
        +account_id: integer
    }
    
    class Valuation {
        +id: integer
    }
    
    class ValuationsController {
        +confirm_create()
        +create()
        +confirm_update() 
        +update()
    }
    
    Entry ||--|| Valuation : entryable
    ValuationsController --> Entry : manages
    ValuationsController --> Valuation : creates
```

Sources: [test/controllers/valuations_controller_test.rb:4-4](), [app/controllers/valuations_controller.rb:2-2]()

### Reconciliation Methods

The reconciliation logic is implemented on the `Account` model with these key methods:

- `create_reconciliation(balance:, date:, dry_run: false)` - Creates new balance anchor
- `update_reconciliation(entry, balance:, date:, dry_run: false)` - Updates existing anchor

Both methods return result objects with `success?` and `error_message` properties for error handling.

Sources: [app/controllers/valuations_controller.rb:8-27](), [app/controllers/valuations_controller.rb:35-48]()

### Sync Integration

All reconciliation operations trigger the `SyncJob` to recalculate dependent balances and maintain data consistency across the account timeline:

```mermaid
graph LR
    Reconciliation["Reconciliation"] --> SyncJob["SyncJob.perform_later"]
    SyncJob --> RecalcBalance["Recalculate Balances"]
    RecalcBalance --> UpdateTimeline["Update Balance Timeline"]
    UpdateTimeline --> PropagateChanges["Propagate to Related Accounts"]
```

Sources: [test/controllers/valuations_controller_test.rb:29-29](), [test/controllers/valuations_controller_test.rb:45-45]()

### Error Handling

The system includes comprehensive error handling:

- Validation errors displayed in forms
- Reconciliation failures with descriptive error messages  
- Confirmation dialogs prevent accidental changes
- Turbo frame updates for seamless UX

Sources: [app/controllers/valuations_controller.rb:46-48](), [app/controllers/valuations_controller.rb:79-82](), [app/views/valuations/show.html.erb:9-13]()

---

# Page: Data Import System

# Data Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/imports_controller.rb](app/controllers/imports_controller.rb)
- [app/models/import.rb](app/models/import.rb)
- [config/locales/views/imports/en.yml](config/locales/views/imports/en.yml)
- [test/controllers/imports_controller_test.rb](test/controllers/imports_controller_test.rb)
- [test/fixtures/imports.yml](test/fixtures/imports.yml)
- [test/jobs/import_job_test.rb](test/jobs/import_job_test.rb)

</details>



## Purpose and Scope

The Data Import System provides CSV-based bulk data import functionality for financial data in the Maybe application. It supports importing transactions, trades, accounts, and specialized Mint export files through a multi-step workflow that includes file upload, configuration, data cleaning, mapping validation, and background processing.

For information about real-time bank data synchronization, see [Plaid Integration](#6.5). For manual transaction entry, see [Transaction Processing](#6.2).

## System Overview

The import system implements a multi-step wizard workflow that guides users through uploading, configuring, cleaning, and publishing CSV data. The system uses background jobs for processing large datasets and maintains detailed state tracking throughout the import lifecycle.

### Import Workflow

```mermaid
flowchart TD
    Start[Create Import] --> Upload[Upload CSV File]
    Upload --> Configure[Configure Column Mappings]
    Configure --> Clean[Clean and Validate Data]
    Clean --> Confirm[Confirm Mappings]
    Confirm --> Publish[Publish Import]
    Publish --> Processing[Background Processing]
    Processing --> Complete[Import Complete]
    
    Complete --> Revert[Revert Import]
    Revert --> RevertProcessing[Background Revert]
    RevertProcessing --> Pending[Back to Pending]
    
    Processing --> Failed[Import Failed]
    RevertProcessing --> RevertFailed[Revert Failed]
```

Sources: [app/models/import.rb:24-31](), [app/controllers/imports_controller.rb:33-38](), [config/locales/views/imports/en.yml:47-89]()

## Import Types and Data Model

The system uses Single Table Inheritance (STI) to support different import types, each with specialized column mappings and processing logic.

### Import Class Hierarchy

```mermaid
classDiagram
    class Import {
        +String type
        +String status
        +String raw_file_str
        +String col_sep
        +String number_format
        +String signage_convention
        +belongs_to family
        +belongs_to account
        +has_many rows
        +has_many mappings
        +has_many accounts
        +has_many entries
        +publish_later()
        +revert_later()
        +generate_rows_from_csv()
        +sync_mappings()
    }
    
    class TransactionImport {
        +String date_col_label
        +String amount_col_label
        +String name_col_label
        +String category_col_label
        +String tags_col_label
    }
    
    class TradeImport {
        +String ticker_col_label
        +String qty_col_label
        +String price_col_label
        +String exchange_operating_mic_col_label
    }
    
    class AccountImport {
        +String entity_type_col_label
        +String account_col_label
    }
    
    class MintImport {
        +String date_format
        +specialized_mint_processing()
    }
    
    Import <|-- TransactionImport
    Import <|-- TradeImport
    Import <|-- AccountImport
    Import <|-- MintImport
    
    Import ||--o{ ImportRow : "has many"
    Import ||--o{ ImportMapping : "has many"
```

Sources: [app/models/import.rb:4](), [app/models/import.rb:17-18](), [app/models/import.rb:39-42]()

### Supported Import Types

| Import Type | Purpose | Key Columns | Target Entities |
|-------------|---------|-------------|-----------------|
| `TransactionImport` | Income/expense transactions | date, amount, name, category, tags | Transaction entries |
| `TradeImport` | Investment trades | ticker, qty, price, exchange | Trade entries |  
| `AccountImport` | Account creation | account, entity_type | Account records |
| `MintImport` | Mint.com exports | All transaction fields with Mint-specific formatting | Transactions and accounts |

Sources: [app/models/import.rb:4](), [config/locales/views/imports/en.yml:78-82]()

## CSV Processing Pipeline

The system provides flexible CSV parsing with configurable separators, number formats, and data cleaning capabilities.

### CSV Configuration Options

```mermaid
graph LR
    subgraph "CSV Parsing"
        ColSep["Column Separators<br/>Comma (,)<br/>Semicolon (;)"]
        NumFormat["Number Formats<br/>1,234.56 (US/UK)<br/>1.234,56 (Europe)<br/>1 234,56 (French)<br/>1,234 (Zero decimal)"]
        Signage["Signage Conventions<br/>inflows_positive<br/>inflows_negative"]
    end
    
    subgraph "Data Processing"
        Sanitize["sanitize_number()"]
        Parse["CSV.parse()"]
        Validate["Row Validation"]
    end
    
    ColSep --> Parse
    NumFormat --> Sanitize
    Signage --> Validate
    Parse --> Sanitize
    Sanitize --> Validate
```

Sources: [app/models/import.rb:5-16](), [app/models/import.rb:253-285](), [app/models/import.rb:45-53]()

### Number Format Handling

The system supports international number formats through the `sanitize_number` method:

- **US/UK Format (`1,234.56`)**: Comma delimiter, period separator
- **European Format (`1.234,56`)**: Period delimiter, comma separator  
- **French Format (`1 234,56`)**: Space delimiter, comma separator
- **Zero-decimal (`1,234`)**: Comma delimiter, no decimal separator

Sources: [app/models/import.rb:8-13](), [app/models/import.rb:253-285]()

## Row Generation and Mapping System

The import system converts CSV data into standardized row format and provides mapping interfaces for data normalization.

### Data Row Processing

```mermaid
sequenceDiagram
    participant CSV as "CSV File"
    participant Import as "Import Model"
    participant Rows as "Import Rows"
    participant Mappings as "Import Mappings"
    
    CSV->>Import: raw_file_str
    Import->>Import: parse_csv_str()
    Import->>Rows: generate_rows_from_csv()
    Rows->>Import: standardized row data
    Import->>Mappings: sync_mappings()
    Mappings->>Import: validated mappings
```

Sources: [app/models/import.rb:132-154](), [app/models/import.rb:156-172]()

### Mapping Types

The system provides mapping functionality for the following entities:

| Mapping Type | Purpose | Creation Behavior |
|--------------|---------|-------------------|
| `Import::CategoryMapping` | Map CSV categories to existing/new categories | Creates new categories when empty |
| `Import::TagMapping` | Map CSV tags to existing/new tags | Creates new tags when empty |
| `Import::AccountMapping` | Map CSV accounts to existing/new accounts | Creates new accounts when empty |

Sources: [app/models/import.rb:112-122](), [app/models/import.rb:156-172]()

## State Management and Validation

The import system implements a comprehensive state machine with validation at each step of the workflow.

### Import State Machine

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> importing : publish_later()
    importing --> complete : import success
    importing --> failed : import error
    complete --> reverting : revert_later()
    reverting --> pending : revert success  
    reverting --> revert_failed : revert error
    revert_failed --> reverting : retry revert
    failed --> pending : reset import
```

Sources: [app/models/import.rb:24-31](), [app/models/import.rb:56-96]()

### Validation Workflow

The system enforces a strict validation workflow ensuring data quality:

1. **Uploaded State**: `raw_file_str.present?`
2. **Configured State**: `uploaded? && rows.any?`  
3. **Cleaned State**: `configured? && rows.all?(&:valid?)`
4. **Publishable State**: `cleaned? && mappings.all?(&:valid?)`

Sources: [app/models/import.rb:178-196]()

## Background Processing

The system uses Sidekiq background jobs for processing large imports and revert operations to avoid blocking the web interface.

### Job Processing Flow

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant Controller as "ImportsController"
    participant Import as "Import Model"
    participant Job as "ImportJob"
    participant Family as "Family Sync"
    
    UI->>Controller: publish import
    Controller->>Import: publish_later()
    Import->>Import: update status: importing
    Import->>Job: ImportJob.perform_later(self)
    Job->>Import: publish()
    Import->>Import: import!()
    Import->>Family: sync_later()
    Import->>Import: update status: complete
```

Sources: [app/models/import.rb:56-75](), [app/controllers/imports_controller.rb:4-10](), [test/jobs/import_job_test.rb:4-9]()

### Row Count Limits

The system enforces a maximum row count limit to prevent performance issues:

- **Maximum Rows**: 10,000 per import
- **Error Handling**: Raises `Import::MaxRowCountExceededError`
- **Validation**: Checked before publishing and during publish

Sources: [app/models/import.rb:228-234](), [app/models/import.rb:57-67](), [app/controllers/imports_controller.rb:8-9]()

## Template System

The import system provides template functionality to simplify recurring imports by reusing previous configurations.

### Template Application

```mermaid
graph TD
    CurrentImport[Current Import] --> FindTemplate[Find Suggested Template]
    FindTemplate --> Template[Previous Import of Same Type]
    Template --> ApplyConfig[Apply Column Mappings]
    ApplyConfig --> ApplyFormats[Apply Number/Date Formats]
    ApplyFormats --> ConfiguredImport[Pre-configured Import]
    
    Template --> TemplateFields["Template Fields:<br/>• Column Labels<br/>• Date Format<br/>• Number Format<br/>• Signage Convention"]
```

Sources: [app/models/import.rb:207-226](), [app/controllers/imports_controller.rb:46-52]()

The template system copies configuration from the most recent completed import of the same type and account, including all column mappings and format settings.

---

# Page: Plaid Integration

# Plaid Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/concerns/auto_sync.rb](app/controllers/concerns/auto_sync.rb)
- [app/controllers/plaid_items_controller.rb](app/controllers/plaid_items_controller.rb)
- [app/controllers/webhooks_controller.rb](app/controllers/webhooks_controller.rb)
- [app/javascript/controllers/plaid_controller.js](app/javascript/controllers/plaid_controller.js)
- [app/models/family/plaid_connectable.rb](app/models/family/plaid_connectable.rb)
- [app/models/plaid_item/webhook_processor.rb](app/models/plaid_item/webhook_processor.rb)
- [app/models/provider/plaid.rb](app/models/provider/plaid.rb)
- [app/models/provider/plaid_sandbox.rb](app/models/provider/plaid_sandbox.rb)
- [app/views/plaid_items/_plaid_item.html.erb](app/views/plaid_items/_plaid_item.html.erb)
- [db/migrate/20250518181619_add_auto_sync_preference_to_family.rb](db/migrate/20250518181619_add_auto_sync_preference_to_family.rb)
- [test/controllers/concerns/auto_sync_test.rb](test/controllers/concerns/auto_sync_test.rb)
- [test/controllers/plaid_items_controller_test.rb](test/controllers/plaid_items_controller_test.rb)

</details>



## Purpose and Scope

The Plaid integration enables automatic connectivity with banking institutions to import account balances, transactions, and investment holdings. This system handles the secure authentication flow with banks, ongoing data synchronization, and webhook processing for real-time updates.

This document covers the Plaid-specific integration layer, authentication flows, and data synchronization mechanisms. For broader external service architecture patterns, see [Provider System Architecture](#7.1). For general account management beyond Plaid-connected accounts, see [Account Management](#6.1).

## System Architecture

The Plaid integration follows a layered architecture with clear separation between the API client, domain models, webhook processing, and user interface components.

### Core Integration Architecture

```mermaid
graph TB
    subgraph "External Services"
        PLAID_API["Plaid API"]
        PLAID_WEBHOOKS["Plaid Webhooks"]
    end
    
    subgraph "Provider Layer"
        PLAID_PROVIDER["Provider::Plaid"]
        PLAID_SANDBOX["Provider::PlaidSandbox"]
        REGISTRY["Provider::Registry"]
    end
    
    subgraph "Domain Models"
        FAMILY["Family"]
        PLAID_ITEM["PlaidItem"]
        ACCOUNT["Account"]
        ENTRY["Entry"]
    end
    
    subgraph "Processing Layer"
        WEBHOOK_PROCESSOR["PlaidItem::WebhookProcessor"]
        SYNC_JOBS["Sync Jobs"]
    end
    
    subgraph "Controller Layer"
        PLAID_CONTROLLER["PlaidItemsController"]
        WEBHOOKS_CONTROLLER["WebhooksController"]
    end
    
    subgraph "Frontend"
        PLAID_JS["plaid_controller.js"]
        PLAID_VIEWS["Plaid Views"]
    end
    
    PLAID_API <--> PLAID_PROVIDER
    PLAID_WEBHOOKS --> WEBHOOKS_CONTROLLER
    REGISTRY --> PLAID_PROVIDER
    REGISTRY --> PLAID_SANDBOX
    
    PLAID_PROVIDER --> FAMILY
    FAMILY --> PLAID_ITEM
    PLAID_ITEM --> ACCOUNT
    ACCOUNT --> ENTRY
    
    WEBHOOKS_CONTROLLER --> WEBHOOK_PROCESSOR
    WEBHOOK_PROCESSOR --> PLAID_ITEM
    PLAID_ITEM --> SYNC_JOBS
    
    PLAID_CONTROLLER --> FAMILY
    PLAID_JS --> PLAID_CONTROLLER
    PLAID_VIEWS --> PLAID_ITEM
```

Sources: [app/models/provider/plaid.rb:1-212](), [app/models/plaid_item/webhook_processor.rb:1-56](), [app/controllers/plaid_items_controller.rb:1-75](), [app/controllers/webhooks_controller.rb:1-57]()

## Core Components

### Provider::Plaid API Client

The `Provider::Plaid` class serves as the primary interface to the Plaid API, handling authentication, data retrieval, and webhook validation.

```mermaid
graph LR
    subgraph "Provider::Plaid Methods"
        GET_LINK_TOKEN["get_link_token()"]
        EXCHANGE_TOKEN["exchange_public_token()"]
        GET_TRANSACTIONS["get_transactions()"]
        GET_INVESTMENTS["get_item_investments()"]
        GET_LIABILITIES["get_item_liabilities()"]
        VALIDATE_WEBHOOK["validate_webhook!()"]
    end
    
    subgraph "Plaid API Endpoints"
        LINK_CREATE["/link/token/create"]
        TOKEN_EXCHANGE["/item/public_token/exchange"]
        TRANSACTIONS_SYNC["/transactions/sync"]
        INVESTMENTS_GET["/investments/holdings/get"]
        LIABILITIES_GET["/liabilities/get"]
    end
    
    GET_LINK_TOKEN --> LINK_CREATE
    EXCHANGE_TOKEN --> TOKEN_EXCHANGE
    GET_TRANSACTIONS --> TRANSACTIONS_SYNC
    GET_INVESTMENTS --> INVESTMENTS_GET
    GET_LIABILITIES --> LIABILITIES_GET
```

The provider supports multiple Plaid products with regional variations:

| Product | US Support | EU Support | Purpose |
|---------|------------|------------|---------|
| `transactions` | ✓ | ✓ | Bank account transactions |
| `investments` | ✓ | ✗ | Investment holdings and trades |
| `liabilities` | ✓ | ✗ | Credit cards and loans |

Sources: [app/models/provider/plaid.rb:4-5](), [app/models/provider/plaid.rb:182-211]()

### PlaidItem Domain Model

The `PlaidItem` represents a connected financial institution and manages the relationship between Plaid's external item concept and the application's account structure.

**Key Responsibilities:**
- Store Plaid access tokens and metadata
- Track synchronization status and errors
- Manage connection lifecycle (creation, updates, deletion)
- Coordinate data synchronization with child accounts

**Status Management:**
- `active` - Normal operational state
- `requires_update` - Credentials need updating via Plaid Link
- `syncing` - Currently performing data synchronization
- `scheduled_for_deletion` - Marked for removal

Sources: [app/views/plaid_items/_plaid_item.html.erb:26-45](), [app/models/plaid_item/webhook_processor.rb:26-28]()

### Webhook Processing System

The webhook processor handles real-time notifications from Plaid about data changes and connection status updates.

```mermaid
graph TD
    WEBHOOK_REQUEST["Webhook Request"]
    VERIFY["validate_webhook!()"]
    PARSE["Parse webhook_type & webhook_code"]
    
    subgraph "Webhook Types"
        TRANSACTIONS["TRANSACTIONS:SYNC_UPDATES_AVAILABLE"]
        INVESTMENTS["INVESTMENTS_TRANSACTIONS:DEFAULT_UPDATE"]
        HOLDINGS["HOLDINGS:DEFAULT_UPDATE"]
        ITEM_ERROR["ITEM:ERROR"]
    end
    
    SYNC_LATER["plaid_item.sync_later"]
    UPDATE_STATUS["Update status to requires_update"]
    
    WEBHOOK_REQUEST --> VERIFY
    VERIFY --> PARSE
    PARSE --> TRANSACTIONS
    PARSE --> INVESTMENTS
    PARSE --> HOLDINGS
    PARSE --> ITEM_ERROR
    
    TRANSACTIONS --> SYNC_LATER
    INVESTMENTS --> SYNC_LATER
    HOLDINGS --> SYNC_LATER
    ITEM_ERROR --> UPDATE_STATUS
```

Sources: [app/models/plaid_item/webhook_processor.rb:18-31](), [app/controllers/webhooks_controller.rb:5-19]()

## Authentication and Connection Flow

### Link Token Generation

The connection process begins with generating a Plaid Link token that authorizes the frontend to initiate bank connections.

```mermaid
sequenceDiagram
    participant User
    participant Controller
    participant Family
    participant PlaidProvider
    participant PlaidAPI
    
    User->>Controller: GET /plaid_items/new
    Controller->>Family: get_link_token()
    Family->>PlaidProvider: get_link_token()
    PlaidProvider->>PlaidAPI: POST /link/token/create
    PlaidAPI-->>PlaidProvider: link_token
    PlaidProvider-->>Family: link_token
    Family-->>Controller: link_token
    Controller-->>User: Render form with link_token
```

The link token request includes:
- **User identification**: Family ID as `client_user_id`
- **Webhook configuration**: Endpoint for real-time updates
- **Product selection**: Based on account type being connected
- **Regional settings**: US or EU compliance requirements

Sources: [app/controllers/plaid_items_controller.rb:8-14](), [app/models/provider/plaid.rb:45-66](), [app/models/family/plaid_connectable.rb:32-42]()

### Public Token Exchange and Item Creation

After successful authentication through Plaid Link, the public token is exchanged for persistent access credentials.

```mermaid
sequenceDiagram
    participant PlaidLink
    participant JavaScript
    participant Controller
    participant Family
    participant PlaidProvider
    participant PlaidAPI
    
    PlaidLink->>JavaScript: onSuccess(public_token, metadata)
    JavaScript->>Controller: POST /plaid_items
    Controller->>Family: create_plaid_item!()
    Family->>PlaidProvider: exchange_public_token()
    PlaidProvider->>PlaidAPI: POST /item/public_token/exchange
    PlaidAPI-->>PlaidProvider: access_token, item_id
    PlaidProvider-->>Family: access_token, item_id
    Family->>Family: Create PlaidItem record
    Family->>Family: Trigger initial sync
```

Sources: [app/javascript/controllers/plaid_controller.js:28-43](), [app/controllers/plaid_items_controller.rb:25-33](), [app/models/family/plaid_connectable.rb:17-30]()

## Data Synchronization

### Synchronization Triggers

Data synchronization occurs through multiple trigger mechanisms:

| Trigger Type | Source | Frequency | Purpose |
|--------------|--------|-----------|---------|
| Initial Sync | Item creation | Once | Import historical data |
| Webhook Sync | Plaid webhooks | Real-time | Process updates |
| Manual Sync | User action | On-demand | Force refresh |
| Auto Sync | Login | Daily | Scheduled updates |

Sources: [app/models/family/plaid_connectable.rb:27](), [app/models/plaid_item/webhook_processor.rb:20-24](), [app/controllers/plaid_items_controller.rb:41-43](), [app/controllers/concerns/auto_sync.rb:9-21]()

### Data Retrieval Process

The synchronization process retrieves different data types based on the connected account types and available Plaid products.

```mermaid
graph LR
    subgraph "Sync Process"
        START["Start Sync"]
        GET_ACCOUNTS["get_item_accounts()"]
        GET_TRANSACTIONS["get_transactions()"]
        GET_INVESTMENTS["get_item_investments()"]
        GET_LIABILITIES["get_item_liabilities()"]
    end
    
    subgraph "Data Processing"
        PROCESS_ACCOUNTS["Create/Update Accounts"]
        PROCESS_ENTRIES["Create Entry Records"]
        PROCESS_SECURITIES["Update Securities"]
    end
    
    START --> GET_ACCOUNTS
    GET_ACCOUNTS --> GET_TRANSACTIONS
    GET_ACCOUNTS --> GET_INVESTMENTS
    GET_ACCOUNTS --> GET_LIABILITIES
    
    GET_TRANSACTIONS --> PROCESS_ENTRIES
    GET_INVESTMENTS --> PROCESS_SECURITIES
    GET_LIABILITIES --> PROCESS_ACCOUNTS
```

**Transaction Synchronization**: Uses Plaid's incremental sync API to efficiently retrieve only new, modified, or removed transactions since the last sync cursor.

**Investment Data**: Combines holdings snapshots with transaction history to maintain accurate position tracking.

**Liability Tracking**: Imports current balances and terms for credit cards and loans.

Sources: [app/models/provider/plaid.rb:91-117](), [app/models/provider/plaid.rb:119-127](), [app/models/provider/plaid.rb:129-133]()

## Regional Support

The system supports both US and EU Plaid deployments with region-specific configuration and compliance requirements.

### Regional Configuration

```mermaid
graph TB
    subgraph "US Region"
        US_PROVIDER["Provider::Plaid (US)"]
        US_PRODUCTS["transactions, investments, liabilities"]
        US_COUNTRIES["US, CA"]
        US_WEBHOOK["/webhooks/plaid"]
    end
    
    subgraph "EU Region"
        EU_PROVIDER["Provider::Plaid (EU)"]
        EU_PRODUCTS["transactions only"]
        EU_COUNTRIES["ES, NL, FR, IE, DE, IT, PL, DK, NO, SE, EE, LT, LV, PT, BE"]
        EU_WEBHOOK["/webhooks/plaid_eu"]
    end
    
    REGISTRY["Provider::Registry"]
    REGISTRY --> US_PROVIDER
    REGISTRY --> EU_PROVIDER
```

**Regional Differences:**
- **Product Availability**: EU region only supports transactions, not investments or liabilities
- **Country Codes**: Different supported country lists for compliance
- **Webhook Endpoints**: Separate endpoints for each region
- **API Configuration**: Different Plaid environment configurations

Sources: [app/models/provider/plaid.rb:195-211](), [app/controllers/webhooks_controller.rb:5-35](), [app/controllers/plaid_items_controller.rb:64-74]()

### Auto-Sync Functionality

The system includes intelligent automatic synchronization that triggers on user login when certain conditions are met:

**Auto-Sync Conditions:**
1. Family has active Plaid-connected accounts
2. No sync has occurred today
3. Auto-sync preference is enabled (`auto_sync_on_login`)

**Implementation Note**: Auto-sync functionality is currently disabled in the codebase but the infrastructure remains in place for future activation.

Sources: [app/controllers/concerns/auto_sync.rb:13-21](), [test/controllers/concerns/auto_sync_test.rb:12-13](), [db/migrate/20250518181619_add_auto_sync_preference_to_family.rb:3]()

---

# Page: External Services and Integrations

# External Services and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/concerns/auto_sync.rb](app/controllers/concerns/auto_sync.rb)
- [app/controllers/plaid_items_controller.rb](app/controllers/plaid_items_controller.rb)
- [app/controllers/webhooks_controller.rb](app/controllers/webhooks_controller.rb)
- [app/javascript/controllers/plaid_controller.js](app/javascript/controllers/plaid_controller.js)
- [app/models/family/plaid_connectable.rb](app/models/family/plaid_connectable.rb)
- [app/models/plaid_item/webhook_processor.rb](app/models/plaid_item/webhook_processor.rb)
- [app/models/provider/plaid.rb](app/models/provider/plaid.rb)
- [app/models/provider/plaid_sandbox.rb](app/models/provider/plaid_sandbox.rb)
- [app/models/provider/security_concept.rb](app/models/provider/security_concept.rb)
- [app/models/provider/synth.rb](app/models/provider/synth.rb)
- [app/models/security.rb](app/models/security.rb)
- [app/models/security/provided.rb](app/models/security/provided.rb)
- [app/models/security/synth_combobox_option.rb](app/models/security/synth_combobox_option.rb)
- [app/views/plaid_items/_plaid_item.html.erb](app/views/plaid_items/_plaid_item.html.erb)
- [app/views/securities/_combobox_security.turbo_stream.erb](app/views/securities/_combobox_security.turbo_stream.erb)
- [db/migrate/20250518181619_add_auto_sync_preference_to_family.rb](db/migrate/20250518181619_add_auto_sync_preference_to_family.rb)
- [test/controllers/concerns/auto_sync_test.rb](test/controllers/concerns/auto_sync_test.rb)
- [test/controllers/plaid_items_controller_test.rb](test/controllers/plaid_items_controller_test.rb)
- [test/test_helper.rb](test/test_helper.rb)

</details>



This document covers the external service integrations and provider architecture in the Maybe Finance application. It details how the application connects to third-party services for financial data, including bank account connectivity through Plaid, security pricing data through Synth Finance, and payment processing through Stripe.

For information about the synchronization mechanisms that coordinate data from these external services, see [Synchronization System](#3.2). For details about how external data is processed and stored, see [Financial Data Management](#6).

## Provider Architecture Overview

The application uses a provider abstraction layer to integrate with multiple external services. Each provider implements specific concepts (securities, exchange rates, payments) through a standardized interface.

### Provider System Structure

```mermaid
graph TB
    subgraph "Provider Registry"
        REGISTRY[Provider::Registry]
        CONCEPT_REGISTRY[ConceptRegistry]
    end
    
    subgraph "Provider Concepts"
        SECURITY_CONCEPT[SecurityConcept]
        EXCHANGE_CONCEPT[ExchangeRateConcept] 
        PAYMENT_CONCEPT[PaymentConcept]
    end
    
    subgraph "Provider Implementations"
        PLAID[Provider::Plaid]
        PLAID_SANDBOX[Provider::PlaidSandbox]
        SYNTH[Provider::Synth]
        STRIPE[Provider::Stripe]
    end
    
    subgraph "Domain Models"
        SECURITY[Security]
        PLAID_ITEM[PlaidItem]
        EXCHANGE_RATE[ExchangeRate]
    end
    
    REGISTRY --> CONCEPT_REGISTRY
    CONCEPT_REGISTRY --> SECURITY_CONCEPT
    CONCEPT_REGISTRY --> EXCHANGE_CONCEPT
    CONCEPT_REGISTRY --> PAYMENT_CONCEPT
    
    SYNTH --> SECURITY_CONCEPT
    SYNTH --> EXCHANGE_CONCEPT
    PLAID --> PAYMENT_CONCEPT
    PLAID_SANDBOX --> PAYMENT_CONCEPT
    STRIPE --> PAYMENT_CONCEPT
    
    SECURITY --> SECURITY_CONCEPT
    PLAID_ITEM --> PLAID
    EXCHANGE_RATE --> EXCHANGE_CONCEPT
```

Sources: [app/models/provider/synth.rb:1-10](), [app/models/provider/security_concept.rb:1-24](), [app/models/security/provided.rb:7-10]()

### Provider Concepts

The provider system uses concept modules to define standard interfaces that providers must implement:

| Concept | Purpose | Key Methods |
|---------|---------|-------------|
| `SecurityConcept` | Security data and pricing | `search_securities`, `fetch_security_info`, `fetch_security_price` |
| `ExchangeRateConcept` | Currency exchange rates | `fetch_exchange_rate`, `fetch_exchange_rates` |
| `PaymentConcept` | Payment processing | Stripe integration methods |

Sources: [app/models/provider/security_concept.rb:8-22](), [app/models/provider/synth.rb:2]()

## Plaid Integration

Plaid provides bank account connectivity, enabling users to link their financial institutions and automatically import transaction data.

### Plaid Provider Architecture

```mermaid
graph TB
    subgraph "Plaid Infrastructure"
        PLAID_API[Plaid API]
        PLAID_WEBHOOKS[Plaid Webhooks]
    end
    
    subgraph "Provider Layer"
        PLAID_PROVIDER[Provider::Plaid]
        PLAID_SANDBOX[Provider::PlaidSandbox]
        PROVIDER_REGISTRY[Provider::Registry]
    end
    
    subgraph "Application Layer"
        FAMILY[Family]
        PLAID_ITEM[PlaidItem]
        WEBHOOK_PROCESSOR[PlaidItem::WebhookProcessor]
        PLAID_CONTROLLER[PlaidItemsController]
    end
    
    subgraph "Frontend"
        PLAID_JS[plaid_controller.js]
        LINK_UI[Plaid Link UI]
    end
    
    subgraph "Background Processing"
        SYNC_JOBS[Sync Jobs]
        WEBHOOK_JOBS[Webhook Jobs]
    end
    
    PLAID_API --> PLAID_PROVIDER
    PLAID_API --> PLAID_SANDBOX
    PROVIDER_REGISTRY --> PLAID_PROVIDER
    
    FAMILY --> PLAID_ITEM
    PLAID_ITEM --> PLAID_PROVIDER
    PLAID_CONTROLLER --> PLAID_ITEM
    
    PLAID_JS --> LINK_UI
    LINK_UI --> PLAID_API
    PLAID_CONTROLLER --> PLAID_JS
    
    PLAID_WEBHOOKS --> WEBHOOK_PROCESSOR
    WEBHOOK_PROCESSOR --> PLAID_ITEM
    WEBHOOK_PROCESSOR --> SYNC_JOBS
    
    PLAID_ITEM --> SYNC_JOBS
```

Sources: [app/models/provider/plaid.rb:1-212](), [app/models/family/plaid_connectable.rb:1-48](), [app/models/plaid_item/webhook_processor.rb:1-56]()

### Plaid Connection Flow

The Plaid integration supports both US and EU regions with different product configurations:

1. **Link Token Generation**: Creates secure tokens for Plaid Link UI
2. **Public Token Exchange**: Converts public tokens to access tokens
3. **Account Discovery**: Retrieves linked accounts and metadata
4. **Data Synchronization**: Pulls transactions, investments, and liabilities
5. **Webhook Processing**: Handles real-time updates from Plaid

```mermaid
sequenceDiagram
    participant U as User
    participant C as PlaidItemsController
    participant F as Family
    participant P as Provider::Plaid
    participant API as Plaid API
    participant W as WebhookProcessor
    
    U->>C: Request new connection
    C->>F: get_link_token()
    F->>P: get_link_token()
    P->>API: LinkTokenCreateRequest
    API-->>P: link_token
    P-->>F: link_token
    F-->>C: link_token
    C-->>U: Plaid Link UI
    
    U->>API: Complete Link flow
    API->>U: public_token
    U->>C: Submit public_token
    C->>F: create_plaid_item!()
    F->>P: exchange_public_token()
    P->>API: ItemPublicTokenExchangeRequest
    API-->>P: access_token + item_id
    P-->>F: access_token + item_id
    F->>F: Create PlaidItem
    F->>F: sync_later()
    
    API->>W: Webhook notification
    W->>W: process()
    W->>F: sync_later()
```

Sources: [app/controllers/plaid_items_controller.rb:1-75](), [app/models/family/plaid_connectable.rb:17-30](), [app/javascript/controllers/plaid_controller.js:1-80]()

### Plaid Product Support

The application supports different Plaid products based on account types:

| Account Type | Primary Product | Additional Products |
|--------------|----------------|-------------------|
| `Depository` | `transactions` | `investments`, `liabilities` |
| `Investment` | `investments` | `transactions`, `liabilities` |
| `CreditCard`, `Loan` | `liabilities` | `transactions`, `investments` |

Sources: [app/models/provider/plaid.rb:182-199]()

### Webhook Processing

Plaid webhooks provide real-time notifications for account updates:

```mermaid
graph LR
    subgraph "Webhook Types"
        TRANSACTIONS["TRANSACTIONS:SYNC_UPDATES_AVAILABLE"]
        INVESTMENTS["INVESTMENTS_TRANSACTIONS:DEFAULT_UPDATE"]
        HOLDINGS["HOLDINGS:DEFAULT_UPDATE"]
        ITEM_ERROR["ITEM:ERROR"]
    end
    
    subgraph "Processing"
        WEBHOOK_CONTROLLER[WebhooksController]
        PROCESSOR[PlaidItem::WebhookProcessor]
        VALIDATION[JWT Validation]
    end
    
    subgraph "Actions"
        SYNC_LATER[sync_later()]
        UPDATE_STATUS[Update PlaidItem status]
        ERROR_HANDLING[Error handling]
    end
    
    TRANSACTIONS --> PROCESSOR
    INVESTMENTS --> PROCESSOR
    HOLDINGS --> PROCESSOR
    ITEM_ERROR --> PROCESSOR
    
    WEBHOOK_CONTROLLER --> VALIDATION
    VALIDATION --> PROCESSOR
    
    PROCESSOR --> SYNC_LATER
    PROCESSOR --> UPDATE_STATUS
    PROCESSOR --> ERROR_HANDLING
```

Sources: [app/controllers/webhooks_controller.rb:5-19](), [app/models/plaid_item/webhook_processor.rb:18-31]()

## Synth Finance Integration

Synth Finance provides security pricing data and exchange rates for investment tracking and multi-currency support.

### Synth Provider Implementation

```mermaid
graph TB
    subgraph "Synth API"
        SEARCH_API["/tickers/search"]
        INFO_API["/tickers/{symbol}"]
        PRICE_API["/tickers/{symbol}/open-close"]
        RATES_API["/rates/historical"]
        USER_API["/user"]
    end
    
    subgraph "Provider::Synth"
        SEARCH_METHOD[search_securities()]
        INFO_METHOD[fetch_security_info()]
        PRICE_METHOD[fetch_security_prices()]
        RATE_METHOD[fetch_exchange_rates()]
        HEALTH_METHOD[healthy()]
    end
    
    subgraph "Domain Integration"
        SECURITY_PROVIDED[Security::Provided]
        PRICE_IMPORTER[Security::Price::Importer]
        EXCHANGE_RATE[ExchangeRate]
    end
    
    subgraph "UI Components"
        COMBOBOX[Security Combobox]
        PRICE_DISPLAY[Price Display]
    end
    
    SEARCH_API --> SEARCH_METHOD
    INFO_API --> INFO_METHOD
    PRICE_API --> PRICE_METHOD
    RATES_API --> RATE_METHOD
    USER_API --> HEALTH_METHOD
    
    SEARCH_METHOD --> SECURITY_PROVIDED
    INFO_METHOD --> SECURITY_PROVIDED
    PRICE_METHOD --> PRICE_IMPORTER
    RATE_METHOD --> EXCHANGE_RATE
    
    SECURITY_PROVIDED --> COMBOBOX
    PRICE_IMPORTER --> PRICE_DISPLAY
```

Sources: [app/models/provider/synth.rb:91-186](), [app/models/security/provided.rb:12-36]()

### Security Data Flow

The security data integration provides search, metadata, and pricing:

1. **Security Search**: Real-time search for securities by symbol
2. **Metadata Import**: Company names, logos, and descriptions
3. **Price Import**: Historical and current pricing data
4. **Caching**: Local storage of frequently accessed data

```mermaid
sequenceDiagram
    participant UI as Security Combobox
    participant S as Security
    participant P as Provider::Synth
    participant API as Synth API
    participant DB as Database
    
    UI->>S: search_provider("AAPL")
    S->>P: search_securities("AAPL")
    P->>API: GET /tickers/search
    API-->>P: Search results
    P-->>S: Security objects
    S-->>UI: Combobox options
    
    UI->>S: Select security
    S->>S: find_or_fetch_price()
    S->>DB: Check cached price
    alt Price not cached
        S->>P: fetch_security_price()
        P->>API: GET /tickers/AAPL/open-close
        API-->>P: Price data
        P-->>S: Price object
        S->>DB: Cache price
    end
    S-->>UI: Display price
```

Sources: [app/models/security/provided.rb:39-62](), [app/models/provider/synth.rb:136-144]()

### Synth API Features

| Feature | Method | API Endpoint | Purpose |
|---------|--------|--------------|---------|
| Security Search | `search_securities` | `/tickers/search` | Find securities by symbol/name |
| Security Info | `fetch_security_info` | `/tickers/{symbol}` | Get company metadata |
| Price Data | `fetch_security_prices` | `/tickers/{symbol}/open-close` | Historical pricing |
| Exchange Rates | `fetch_exchange_rates` | `/rates/historical-range` | Currency conversion |
| Usage Monitoring | `usage` | `/user` | API quota tracking |

Sources: [app/models/provider/synth.rb:20-37](), [app/models/provider/synth.rb:91-186]()

## Configuration and Environment

### Provider Registry Configuration

The provider registry manages provider instances and concept mappings:

```mermaid
graph TB
    subgraph "Configuration"
        ENV_VARS[Environment Variables]
        RAILS_CONFIG[Rails Configuration]
        PROVIDER_CONFIG[Provider Config]
    end
    
    subgraph "Registry"
        REGISTRY[Provider::Registry]
        CONCEPT_MAP[Concept Mapping]
        PROVIDER_CACHE[Provider Cache]
    end
    
    subgraph "Providers"
        PLAID_US[Plaid US]
        PLAID_EU[Plaid EU]
        SYNTH[Synth Finance]
        STRIPE[Stripe]
    end
    
    ENV_VARS --> RAILS_CONFIG
    RAILS_CONFIG --> PROVIDER_CONFIG
    PROVIDER_CONFIG --> REGISTRY
    
    REGISTRY --> CONCEPT_MAP
    REGISTRY --> PROVIDER_CACHE
    
    CONCEPT_MAP --> PLAID_US
    CONCEPT_MAP --> PLAID_EU
    CONCEPT_MAP --> SYNTH
    CONCEPT_MAP --> STRIPE
```

Sources: [app/models/security/provided.rb:7-10](), [app/models/family/plaid_connectable.rb:45-47]()

### Environment Variables

Key environment variables for external service configuration:

| Service | Variables | Purpose |
|---------|-----------|---------|
| Plaid | `PLAID_CLIENT_ID`, `PLAID_SECRET`, `PLAID_ENV` | API authentication and environment |
| Synth | `SYNTH_API_KEY`, `SYNTH_URL` | API access and endpoint |
| Stripe | `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET` | Payment processing |
| Webhooks | `DEV_WEBHOOKS_URL` | Development webhook endpoints |

Sources: [test/test_helper.rb:12-15](), [app/models/provider/synth.rb:191-192](), [app/controllers/plaid_items_controller.rb:64-74]()

### Error Handling and Monitoring

All providers implement comprehensive error handling with Sentry integration:

- **Provider-specific errors**: Each provider defines custom error classes
- **Rate limiting**: Automatic retry with exponential backoff
- **Webhook validation**: JWT signature verification for security
- **Missing data handling**: Graceful degradation when services are unavailable

Sources: [app/models/provider/synth.rb:5-7](), [app/models/provider/synth.rb:74-90](), [app/controllers/webhooks_controller.rb:16-18]()

---

# Page: Provider System Architecture

# Provider System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/concerns/auto_sync.rb](app/controllers/concerns/auto_sync.rb)
- [app/controllers/plaid_items_controller.rb](app/controllers/plaid_items_controller.rb)
- [app/controllers/webhooks_controller.rb](app/controllers/webhooks_controller.rb)
- [app/javascript/controllers/plaid_controller.js](app/javascript/controllers/plaid_controller.js)
- [app/models/family/plaid_connectable.rb](app/models/family/plaid_connectable.rb)
- [app/models/plaid_item/webhook_processor.rb](app/models/plaid_item/webhook_processor.rb)
- [app/models/provider/plaid.rb](app/models/provider/plaid.rb)
- [app/models/provider/plaid_sandbox.rb](app/models/provider/plaid_sandbox.rb)
- [app/models/provider/security_concept.rb](app/models/provider/security_concept.rb)
- [app/models/provider/synth.rb](app/models/provider/synth.rb)
- [app/models/security.rb](app/models/security.rb)
- [app/models/security/provided.rb](app/models/security/provided.rb)
- [app/models/security/synth_combobox_option.rb](app/models/security/synth_combobox_option.rb)
- [app/views/plaid_items/_plaid_item.html.erb](app/views/plaid_items/_plaid_item.html.erb)
- [app/views/securities/_combobox_security.turbo_stream.erb](app/views/securities/_combobox_security.turbo_stream.erb)
- [db/migrate/20250518181619_add_auto_sync_preference_to_family.rb](db/migrate/20250518181619_add_auto_sync_preference_to_family.rb)
- [test/controllers/concerns/auto_sync_test.rb](test/controllers/concerns/auto_sync_test.rb)
- [test/controllers/plaid_items_controller_test.rb](test/controllers/plaid_items_controller_test.rb)
- [test/test_helper.rb](test/test_helper.rb)

</details>



This document covers the provider abstraction layer that enables integration with external financial data services. The provider system creates a uniform interface for different third-party APIs, including security price data, exchange rates, and banking connectivity.

For information about specific integrations like Plaid bank connections, see [Plaid Integration](#6.5). For data enrichment workflows, see [Data Enrichment Services](#7.2).

## Provider Abstraction Layer

The provider system implements a pluggable architecture where external services are accessed through standardized provider classes. Each provider implements specific concepts (interfaces) that define the required functionality for different types of financial data.

```mermaid
graph TB
    subgraph "Provider Registry"
        Registry["Provider::Registry"]
    end
    
    subgraph "Provider Base Classes"
        Provider["Provider"]
        PlaidProvider["Provider::Plaid"]
        SynthProvider["Provider::Synth"]
        PlaidSandbox["Provider::PlaidSandbox"]
    end
    
    subgraph "Provider Concepts"
        SecurityConcept["Provider::SecurityConcept"]
        ExchangeRateConcept["Provider::ExchangeRateConcept"]
    end
    
    subgraph "Domain Models"
        Security["Security::Provided"]
        Family["Family::PlaidConnectable"]
    end
    
    subgraph "External APIs"
        SynthAPI["Synth Finance API"]
        PlaidAPI["Plaid API"]
    end
    
    Registry --> PlaidProvider
    Registry --> SynthProvider
    Registry --> PlaidSandbox
    
    PlaidProvider --> PlaidAPI
    SynthProvider --> SynthAPI
    SynthProvider --> SecurityConcept
    SynthProvider --> ExchangeRateConcept
    PlaidSandbox --> PlaidAPI
    
    Security --> Registry
    Family --> Registry
    
    SecurityConcept --> SynthAPI
    ExchangeRateConcept --> SynthAPI
```

**Sources:** [app/models/provider/synth.rb:1-251](), [app/models/provider/plaid.rb:1-212](), [app/models/provider/plaid_sandbox.rb:1-52](), [app/models/security/provided.rb:7-10]()

## Provider Registry System

The `Provider::Registry` serves as a central factory and configuration point for all providers. It manages provider instances based on concepts and regions, ensuring consistent access patterns across the application.

```mermaid
graph LR
    subgraph "Registry Access Patterns"
        GetProvider["registry.get_provider(:synth)"]
        PlaidUS["Provider::Registry.plaid_provider_for_region(:us)"]
        PlaidEU["Provider::Registry.plaid_provider_for_region(:eu)"]
        ForConcept["Provider::Registry.for_concept(:securities)"]
    end
    
    subgraph "Provider Instances"
        SynthInstance["Provider::Synth"]
        PlaidUSInstance["Provider::Plaid (US)"]
        PlaidEUInstance["Provider::Plaid (EU)"]
    end
    
    GetProvider --> SynthInstance
    PlaidUS --> PlaidUSInstance
    PlaidEU --> PlaidEUInstance
    ForConcept --> SynthInstance
```

The registry supports concept-based provider lookup, allowing domain models to access providers without knowing implementation details:

| Access Pattern | Usage | Example |
|---|---|---|
| `get_provider(:synth)` | Direct provider access | Webhook processing |
| `plaid_provider_for_region(region)` | Regional Plaid access | Banking connections |
| `for_concept(:securities)` | Concept-based lookup | Security price fetching |

**Sources:** [app/models/security/provided.rb:7-10](), [app/controllers/webhooks_controller.rb:9](), [app/controllers/webhooks_controller.rb:25](), [app/models/family/plaid_connectable.rb:45-46]()

## Security Data Provider Architecture

The security provider system enables fetching financial market data through the Synth Finance API. The `Security::Provided` concern integrates provider functionality into the `Security` model.

```mermaid
graph TB
    subgraph "Security Model Layer"
        SecurityModel["Security"]
        ProvidedConcern["Security::Provided"]
        SynthCombobox["Security::SynthComboboxOption"]
    end
    
    subgraph "Provider Interface"
        SearchSecurities["search_provider(symbol)"]
        FetchPrice["find_or_fetch_price(date)"]
        ImportDetails["import_provider_details()"]
        ImportPrices["import_provider_prices()"]
    end
    
    subgraph "Synth Provider"
        SynthProvider["Provider::Synth"]
        SearchAPI["search_securities()"]
        FetchPriceAPI["fetch_security_price()"]
        FetchInfoAPI["fetch_security_info()"]
        FetchPricesAPI["fetch_security_prices()"]
    end
    
    subgraph "Data Structures"
        SecurityData["SecurityConcept::Security"]
        PriceData["SecurityConcept::Price"]
        SecurityInfo["SecurityConcept::SecurityInfo"]
    end
    
    SecurityModel --> ProvidedConcern
    ProvidedConcern --> SearchSecurities
    ProvidedConcern --> FetchPrice
    ProvidedConcern --> ImportDetails
    ProvidedConcern --> ImportPrices
    
    SearchSecurities --> SearchAPI
    FetchPrice --> FetchPriceAPI
    ImportDetails --> FetchInfoAPI
    ImportPrices --> FetchPricesAPI
    
    SearchAPI --> SecurityData
    FetchPriceAPI --> PriceData
    FetchInfoAPI --> SecurityInfo
    FetchPricesAPI --> PriceData
    
    SecurityData --> SynthCombobox
```

### Security Search and Selection

The provider system supports dynamic security search for trade entry and security selection:

```mermaid
graph LR
    subgraph "Search Flow"
        UserInput["User types symbol"]
        SearchProvider["Security.search_provider()"]
        SynthAPI["Synth search API"]
        ComboboxOptions["SynthComboboxOption[]"]
        UserSelection["User selects security"]
    end
    
    UserInput --> SearchProvider
    SearchProvider --> SynthAPI
    SynthAPI --> ComboboxOptions
    ComboboxOptions --> UserSelection
```

**Sources:** [app/models/security/provided.rb:12-36](), [app/models/security/synth_combobox_option.rb:1-13](), [app/views/securities/_combobox_security.turbo_stream.erb:1-24]()

## Banking Provider Architecture

The Plaid provider system handles bank account connectivity and financial data synchronization. It supports multiple regions and provides webhook validation for real-time updates.

```mermaid
graph TB
    subgraph "Plaid Integration Flow"
        LinkToken["get_link_token()"]
        PublicToken["exchange_public_token()"]
        AccessToken["Access Token"]
        ItemData["get_item_accounts()"]
        Transactions["get_transactions()"]
        Investments["get_item_investments()"]
    end
    
    subgraph "Provider Classes"
        PlaidProvider["Provider::Plaid"]
        PlaidSandbox["Provider::PlaidSandbox"]
        PlaidConfig["Plaid::Configuration"]
    end
    
    subgraph "Webhook System"
        WebhookValidation["validate_webhook!()"]
        WebhookProcessor["PlaidItem::WebhookProcessor"]
        SyncTrigger["plaid_item.sync_later"]
    end
    
    subgraph "Data Structures"
        TransactionSync["TransactionSyncResponse"]
        InvestmentsResponse["InvestmentsResponse"]
        ItemAccounts["Plaid Account Data"]
    end
    
    LinkToken --> PublicToken
    PublicToken --> AccessToken
    AccessToken --> ItemData
    AccessToken --> Transactions
    AccessToken --> Investments
    
    PlaidProvider --> LinkToken
    PlaidProvider --> PublicToken
    PlaidProvider --> WebhookValidation
    PlaidSandbox --> PlaidProvider
    
    WebhookValidation --> WebhookProcessor
    WebhookProcessor --> SyncTrigger
    
    Transactions --> TransactionSync
    Investments --> InvestmentsResponse
    ItemData --> ItemAccounts
```

### Regional Support

Plaid provider supports both US and EU regions with different configuration and capabilities:

| Region | Country Codes | Products | Webhook URL |
|---|---|---|---|
| US | US, CA | transactions, investments, liabilities | `/webhooks/plaid` |
| EU | ES, NL, FR, IE, DE, IT, etc. | transactions only | `/webhooks/plaid_eu` |

**Sources:** [app/models/provider/plaid.rb:182-211](), [app/controllers/webhooks_controller.rb:5-35](), [app/controllers/plaid_items_controller.rb:64-74]()

## Provider Concepts and Interfaces

Provider concepts define standardized interfaces that providers must implement. This ensures consistent behavior across different external services.

```mermaid
graph TB
    subgraph "SecurityConcept Interface"
        SearchSecurities["search_securities(symbol)"]
        FetchSecurityInfo["fetch_security_info(symbol, mic)"]
        FetchSecurityPrice["fetch_security_price(symbol, mic, date)"]
        FetchSecurityPrices["fetch_security_prices(symbol, mic, dates)"]
    end
    
    subgraph "ExchangeRateConcept Interface"
        FetchExchangeRate["fetch_exchange_rate(from, to, date)"]
        FetchExchangeRates["fetch_exchange_rates(from, to, dates)"]
    end
    
    subgraph "Data Models"
        SecurityData["Security(symbol, name, logo_url, mic, country)"]
        SecurityInfoData["SecurityInfo(symbol, name, description, kind)"]
        PriceData["Price(symbol, date, price, currency, mic)"]
        RateData["Rate(date, from, to, rate)"]
    end
    
    subgraph "Implementation"
        SynthProvider["Provider::Synth"]
    end
    
    SearchSecurities --> SecurityData
    FetchSecurityInfo --> SecurityInfoData
    FetchSecurityPrice --> PriceData
    FetchSecurityPrices --> PriceData
    FetchExchangeRate --> RateData
    FetchExchangeRates --> RateData
    
    SynthProvider --> SearchSecurities
    SynthProvider --> FetchSecurityInfo
    SynthProvider --> FetchSecurityPrice
    SynthProvider --> FetchSecurityPrices
    SynthProvider --> FetchExchangeRate
    SynthProvider --> FetchExchangeRates
```

**Sources:** [app/models/provider/security_concept.rb:1-23](), [app/models/provider/synth.rb:2]()

## Error Handling and Response Patterns

Providers implement consistent error handling and response wrapping to ensure reliable operation and proper error reporting.

### Provider Response Wrapping

```mermaid
graph LR
    subgraph "Response Flow"
        APICall["External API Call"]
        WithProviderResponse["with_provider_response()"]
        SuccessResponse["ProviderResponse.success(data)"]
        ErrorResponse["ProviderResponse.error(message)"]
    end
    
    subgraph "Error Types"
        ProviderError["Provider::Error"]
        SynthError["Provider::Synth::Error"]
        InvalidRateError["InvalidExchangeRateError"]
        InvalidPriceError["InvalidSecurityPriceError"]
    end
    
    APICall --> WithProviderResponse
    WithProviderResponse --> SuccessResponse
    WithProviderResponse --> ErrorResponse
    
    ErrorResponse --> ProviderError
    ProviderError --> SynthError
    SynthError --> InvalidRateError
    SynthError --> InvalidPriceError
```

### Error Monitoring and Logging

The provider system includes comprehensive error monitoring with Sentry integration for tracking provider failures:

| Error Scenario | Action | Context |
|---|---|---|
| Invalid rate data | Log warning + Sentry capture | Currency pair, date |
| Invalid price data | Log warning + Sentry capture | Security symbol, date |
| Missing security info | Sentry capture with context | Security ID, provider error |
| Webhook validation failure | Sentry capture + HTTP 400 | Webhook type, verification |

**Sources:** [app/models/provider/synth.rb:74-89](), [app/models/provider/synth.rb:168-175](), [app/models/security/provided.rb:85-90](), [app/controllers/webhooks_controller.rb:16-18]()

## Integration Patterns

### Lazy Loading with Caching

Providers support lazy loading of data with optional caching to optimize performance:

```mermaid
graph TB
    subgraph "Price Fetch Flow"
        CheckCache["prices.find_by(date)"]
        CacheHit["Return cached price"]
        CacheMiss["Fetch from provider"]
        ProviderCall["provider.fetch_security_price()"]
        SaveCache["Security::Price.find_or_create_by!()"]
        ReturnPrice["Return price"]
    end
    
    CheckCache --> CacheHit
    CheckCache --> CacheMiss
    CacheMiss --> ProviderCall
    ProviderCall --> SaveCache
    SaveCache --> ReturnPrice
```

### Background Processing Integration

Providers integrate with background job processing for bulk operations and webhook handling:

```mermaid
graph LR
    subgraph "Sync Operations"
        WebhookReceived["Webhook received"]
        SyncLater["plaid_item.sync_later"]
        BackgroundJob["Sync job execution"]
        ProviderAPI["Provider API calls"]
    end
    
    subgraph "Import Operations"
        ImportPrices["import_provider_prices()"]
        PriceImporter["Security::Price::Importer"]
        BulkFetch["Bulk price fetching"]
    end
    
    WebhookReceived --> SyncLater
    SyncLater --> BackgroundJob
    BackgroundJob --> ProviderAPI
    
    ImportPrices --> PriceImporter
    PriceImporter --> BulkFetch
```

**Sources:** [app/models/security/provided.rb:39-62](), [app/models/security/provided.rb:93-106](), [app/models/plaid_item/webhook_processor.rb:18-31]()

---

# Page: Data Enrichment Services

# Data Enrichment Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/provider/security_concept.rb](app/models/provider/security_concept.rb)
- [app/models/provider/synth.rb](app/models/provider/synth.rb)
- [app/models/security.rb](app/models/security.rb)
- [app/models/security/provided.rb](app/models/security/provided.rb)
- [app/models/security/synth_combobox_option.rb](app/models/security/synth_combobox_option.rb)
- [app/views/securities/_combobox_security.turbo_stream.erb](app/views/securities/_combobox_security.turbo_stream.erb)
- [test/test_helper.rb](test/test_helper.rb)

</details>



## Purpose and Scope

Data Enrichment Services provide external financial data integration capabilities for securities, exchange rates, and market information. This system fetches real-time and historical data from third-party financial data providers to supplement the application's locally stored financial information.

This page covers the data enrichment functionality and provider integration patterns. For the broader provider system architecture and abstraction layer, see [Provider System Architecture](#7.1).

## Data Enrichment Overview

The data enrichment system operates through a provider-based architecture that fetches external financial data to enhance the application's core financial models. The system supports multiple types of financial data enrichment:

```mermaid
graph TD
    Security["Security Model"] --> SecurityProvided["Security::Provided"]
    SecurityProvided --> ProviderRegistry["Provider::Registry"]
    ProviderRegistry --> SynthProvider["Provider::Synth"]
    
    SynthProvider --> SecurityConcept["SecurityConcept"]
    SynthProvider --> ExchangeRateConcept["ExchangeRateConcept"]
    
    SecurityConcept --> SecuritySearch["search_securities()"]
    SecurityConcept --> SecurityInfo["fetch_security_info()"]
    SecurityConcept --> SecurityPrices["fetch_security_prices()"]
    
    ExchangeRateConcept --> ExchangeRates["fetch_exchange_rates()"]
    ExchangeRateConcept --> SingleRate["fetch_exchange_rate()"]
    
    SecuritySearch --> SecurityUI["Combobox Security Search"]
    SecurityInfo --> SecurityEnrichment["Security Details"]
    SecurityPrices --> PriceImport["Price Import System"]
```

**Sources:** [app/models/security/provided.rb:1-112](), [app/models/provider/synth.rb:1-251](), [app/models/provider/security_concept.rb:1-24]()

## Security Data Enrichment

### Security Information Enrichment

The `Security::Provided` concern enables securities to fetch enriched metadata from external providers:

| Method | Purpose | Data Retrieved |
|--------|---------|----------------|
| `import_provider_details` | Fetch security metadata | Name, logo URL, description |
| `search_provider` | Search for securities | Symbol, name, exchange info |
| `find_or_fetch_price` | Get current/historical prices | Price, currency, date |
| `import_provider_prices` | Bulk price import | Historical price ranges |

```mermaid
sequenceDiagram
    participant S as "Security"
    participant SP as "Security::Provided"
    participant PR as "Provider::Registry"
    participant PS as "Provider::Synth"
    participant API as "Synth API"
    
    S->>SP: import_provider_details()
    SP->>PR: for_concept(:securities)
    PR->>SP: get_provider(:synth)
    SP->>PS: fetch_security_info(symbol, exchange_mic)
    PS->>API: GET /tickers/{symbol}
    API->>PS: Security metadata JSON
    PS->>SP: SecurityInfo data object
    SP->>S: update(name, logo_url)
```

**Sources:** [app/models/security/provided.rb:64-91](), [app/models/provider/synth.rb:116-134]()

### Price Data Integration

Securities can fetch current and historical price data on-demand with automatic caching:

```mermaid
graph TD
    FindOrFetchPrice["find_or_fetch_price()"] --> CheckLocalPrice["prices.find_by(date)"]
    CheckLocalPrice --> |"price exists"| ReturnPrice["Return cached price"]
    CheckLocalPrice --> |"no price"| CheckProvider["provider.present?"]
    CheckProvider --> |"no provider"| ReturnNil["Return nil"]
    CheckProvider --> |"has provider"| FetchPrice["provider.fetch_security_price()"]
    FetchPrice --> CreatePrice["Security::Price.find_or_create_by!()"]
    CreatePrice --> ReturnPrice
```

**Sources:** [app/models/security/provided.rb:39-62]()

### Security Search Integration

The system provides real-time security search capabilities for user interfaces:

```mermaid
graph LR
    UserInput["User Input"] --> SearchProvider["search_provider(symbol)"]
    SearchProvider --> SynthAPI["Provider::Synth.search_securities()"]
    SynthAPI --> SecurityObjects["Array of Security objects"]
    SecurityObjects --> ComboboxOption["SynthComboboxOption"]
    ComboboxOption --> UIDisplay["Combobox Display"]
    
    ComboboxOption --> IDFormat["`symbol|exchange_mic`"]
    ComboboxOption --> DisplayFormat["`symbol - name (mic)`"]
```

**Sources:** [app/models/security/provided.rb:12-36](), [app/models/security/synth_combobox_option.rb:1-14]()

## Exchange Rate Data Enrichment

The Synth provider implements exchange rate fetching for currency conversions:

| Method | Time Range | Use Case |
|--------|------------|----------|
| `fetch_exchange_rate` | Single date | Point-in-time conversion |
| `fetch_exchange_rates` | Date range | Historical rate analysis |

```mermaid
graph TB
    ExchangeRateRequest["Exchange Rate Request"] --> SynthProvider["Provider::Synth"]
    SynthProvider --> |"single date"| HistoricalEndpoint["/rates/historical"]
    SynthProvider --> |"date range"| RangeEndpoint["/rates/historical-range"]
    
    HistoricalEndpoint --> SingleRate["Rate object"]
    RangeEndpoint --> PaginatedRates["Paginated Rate objects"]
    
    SingleRate --> RateValidation["Validate rate data"]
    PaginatedRates --> RateValidation
    RateValidation --> |"invalid"| LogWarning["Log warning + Sentry"]
    RateValidation --> |"valid"| ReturnRates["Return Rate objects"]
```

**Sources:** [app/models/provider/synth.rb:43-85]()

## Provider Integration Patterns

### Error Handling and Resilience

The provider system implements comprehensive error handling with monitoring:

```mermaid
graph TD
    ProviderCall["Provider API Call"] --> WithProviderResponse["with_provider_response()"]
    WithProviderResponse --> APISuccess["API Success"]
    WithProviderResponse --> APIError["API Error"]
    
    APIError --> ProviderError["Provider::Error"]
    ProviderError --> LogError["Rails.logger.warn()"]
    LogError --> SentryCapture["Sentry.capture_exception()"]
    
    APISuccess --> DataValidation["Validate Response Data"]
    DataValidation --> |"invalid"| InvalidDataError["InvalidSecurityPriceError"]
    DataValidation --> |"valid"| ReturnData["Return Data Objects"]
    
    InvalidDataError --> LogError
```

**Sources:** [app/models/provider/synth.rb:169-175](), [app/models/security/provided.rb:85-90]()

### Caching and Performance

The system implements multiple caching layers to optimize performance:

| Cache Level | Implementation | Purpose |
|-------------|----------------|---------|
| Database cache | `Security::Price` records | Persistent price storage |
| Request cache | `@current_price` instance variable | Single-request optimization |
| Conditional fetching | `clear_cache` parameter | Force refresh capability |

**Sources:** [app/models/security/provided.rb:39-62](), [app/models/security.rb:14-18]()

### Pagination and Bulk Operations

The Synth provider implements pagination for large data sets:

```mermaid
graph LR
    BulkRequest["Bulk Data Request"] --> Paginate["paginate() method"]
    Paginate --> FetchPage["fetch_page(url, page, params)"]
    FetchPage --> ParseResponse["JSON.parse(response.body)"]
    ParseResponse --> ExtractData["yield(body) block"]
    ExtractData --> CheckPaging["Check paging metadata"]
    CheckPaging --> |"more pages"| FetchPage
    CheckPaging --> |"complete"| PaginatedData["PaginatedData object"]
```

**Sources:** [app/models/provider/synth.rb:223-249]()

## Data Validation and Quality

The enrichment system includes data validation to ensure quality:

```mermaid
graph TD
    DataResponse["External API Response"] --> RequiredFields["Check required fields"]
    RequiredFields --> |"missing date/price"| InvalidData["Log warning"]
    RequiredFields --> |"valid"| CreateDataObject["Create domain object"]
    
    InvalidData --> SentryAlert["Sentry exception"]
    InvalidData --> FilterOut["Filter from results"]
    
    CreateDataObject --> |"Price"| PriceObject["Price.new()"]
    CreateDataObject --> |"Rate"| RateObject["Rate.new()"]
    CreateDataObject --> |"Security"| SecurityObject["Security.new()"]
```

**Sources:** [app/models/provider/synth.rb:168-175](), [app/models/provider/synth.rb:73-83]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [app/models/account_import.rb](app/models/account_import.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/trade.rb](app/models/trade.rb)
- [app/models/trade/create_form.rb](app/models/trade/create_form.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/models/valuation/name.rb](app/models/valuation/name.rb)
- [config/initializers/version.rb](config/initializers/version.rb)
- [db/migrate/20240206031739_replace_money_field.rb](db/migrate/20240206031739_replace_money_field.rb)
- [db/migrate/20240209174912_redo_money_storage.rb](db/migrate/20240209174912_redo_money_storage.rb)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [test/models/trade_test.rb](test/models/trade_test.rb)
- [test/models/valuation/name_test.rb](test/models/valuation/name_test.rb)
- [test/system/trades_test.rb](test/system/trades_test.rb)

</details>



This page covers the development tools, testing infrastructure, and contribution guidelines for the Maybe Finance project. For detailed information on setting up the development environment itself, please refer to [Development Environment](#2.1).

## Demo Data Generation

Maybe Finance includes a comprehensive demo data generation system built around the `Demo::Generator` class. This system creates realistic financial scenarios for development and testing, with deterministic data generation capabilities.

### Demo Data Generation Architecture

```mermaid
flowchart TD
    subgraph "Demo Data System"
        rake["lib/tasks/demo_data.rake"]
        generator["Demo::Generator"]
        cleaner["Demo::DataCleaner"]
        
        rake -->|"instantiates"| generator
        generator -->|"uses"| cleaner
    end
    
    subgraph "Generation Methods"
        empty["generate_empty_data!()"]
        newUser["generate_new_user_data!()"]
        default["generate_default_data!()"]
        
        generator -->|"implements"| empty
        generator -->|"implements"| newUser
        generator -->|"implements"| default
    end
    
    subgraph "Data Creation Pipeline"
        family["create_family_and_users!()"]
        categories["create_realistic_categories!()"]
        accounts["create_realistic_accounts!()"]
        transactions["create_realistic_transactions!()"]
        budget["generate_budget_auto_fill!()"]
        
        default -->|"calls"| family
        default -->|"calls"| categories
        default -->|"calls"| accounts
        default -->|"calls"| transactions
        default -->|"calls"| budget
    end
    
    subgraph "Safety & Performance"
        seeding["Deterministic PRNG Seeding"]
        timing["Performance Monitoring"]
        safety["Environment Safety Checks"]
        
        generator -->|"includes"| seeding
        generator -->|"includes"| timing
        cleaner -->|"enforces"| safety
    end
```

Sources: [app/models/demo/generator.rb](), [lib/tasks/demo_data.rake](), [app/models/demo/data_cleaner.rb]()

### Available Rake Tasks

The demo data system provides three main rake tasks for different development scenarios:

| Rake Task | Description | Generated Data | Use Case |
|-----------|-------------|----------------|----------|
| `demo_data:empty` | Creates family with no financial data | Family, 2 users (admin + member), onboarded and subscribed | Testing user flows, empty state UI |
| `demo_data:new_user` | Creates family needing onboarding | Family, 2 users, not onboarded or subscribed | Testing onboarding flow |
| `demo_data:default` | Creates comprehensive realistic dataset | Full financial portfolio with 12+ years of data | General development, testing features |

### Deterministic Data Generation

The `Demo::Generator` uses a seeded PRNG for reproducible datasets:

```mermaid
flowchart LR
    subgraph "Seeding System"
        envSeed["ENV['DEMO_DATA_SEED']"]
        randomSeed["Random.new_seed"]
        prng["@rng = Random.new(@seed)"]
        globalSeed["srand(@seed)"]
        
        envSeed -->|"if present"| prng
        randomSeed -->|"if not present"| prng
        prng -->|"seeds global RNG"| globalSeed
    end
    
    subgraph "Usage"
        rand["rand()"]
        arrayMethods["Array#sample"]
        kernelRand["Kernel.rand"]
        
        prng -->|"overrides"| rand
        globalSeed -->|"affects"| arrayMethods
        globalSeed -->|"affects"| kernelRand
    end
```

Sources: [app/models/demo/generator.rb:11-27](), [lib/tasks/demo_data.rake:25-28]()

### Using Demo Data Generator

Run these rake tasks in your development environment to generate demo data:

```bash
# Empty family (for testing UI flows)
bin/rails demo_data:empty

# New user family (for testing onboarding)
bin/rails demo_data:new_user

# Full realistic dataset (for general development)
bin/rails demo_data:default

# Use specific seed for reproducible data
DEMO_DATA_SEED=12345 bin/rails demo_data:default
```

### Generated Financial Data

The `generate_default_data!` method creates a comprehensive financial portfolio:

#### Account Types and Structure
| Account Type | Examples | Currency Support |
|-------------|----------|------------------|
| Depository | Chase Checking, Ally Checking, Marcus Savings | USD, EUR |
| Credit Cards | Amex Gold, Chase Sapphire Reserve | USD |
| Investment | Vanguard 401k, Schwab Brokerage, Fidelity Roth IRA | USD, GBP |
| Property | Primary Residence | USD |
| Vehicles | Honda Accord, Tesla Model 3 | USD |
| Loans | Home Mortgage, Car Loan, Student Loan | USD |
| Crypto | Coinbase USDC | USD |

#### Transaction Generation Overview
```mermaid
flowchart TD
    subgraph "Transaction Generation Pipeline"
        salary["generate_salary_history!()"]
        housing["generate_housing_transactions!()"]
        food["generate_food_transactions!()"]
        transport["generate_transportation_transactions!()"]
        investment["generate_investment_transactions!()"]
        transfers["generate_transfers_and_payments!()"]
        reconcile["reconcile_balances!()"]
        
        salary -->|"bi-weekly payroll"| housing
        housing -->|"monthly utilities"| food
        food -->|"groceries, restaurants"| transport
        transport -->|"gas, car payments"| investment
        investment -->|"401k, brokerage trades"| transfers
        transfers -->|"credit card cycles"| reconcile
    end
    
    subgraph "Supporting Data"
        categories["create_realistic_categories!()"]
        accounts["create_realistic_accounts!()"]
        securities["load_securities!()"]
        
        categories -->|"13 top-level categories"| salary
        accounts -->|"16 accounts across types"| salary  
        securities -->|"VTI, other securities"| investment
    end
```

Sources: [app/models/demo/generator.rb:63-84](), [app/models/demo/generator.rb:233-291](), [app/models/demo/generator.rb:156-188]()

### Data Safety and Performance

#### Environment Safety
The `Demo::DataCleaner` enforces safety constraints to prevent accidental data loss:

```mermaid
flowchart TD
    subgraph "Safety System"
        cleaner["Demo::DataCleaner"]
        safeEnvs["SAFE_ENVIRONMENTS = ['development', 'test']"]
        check["ensure_safe_environment!()"]
        
        cleaner -->|"initializes with"| check
        check -->|"validates against"| safeEnvs
    end
    
    subgraph "Data Clearing Operations"
        familyCount["family_count = Family.count"]
        threshold["if family_count > 50"]
        error["raise 'Too much data'"]
        destroy["Demo::DataCleaner.destroy_everything!"]
        
        familyCount -->|"checks"| threshold
        threshold -->|"true"| error
        threshold -->|"false"| destroy
    end
```

#### Performance Monitoring
The generator includes timing and validation systems:

```mermaid
flowchart LR
    subgraph "Performance System"
        timing["with_timing()"]
        maxSeconds["max_seconds parameter"]
        validation["validate_demo_data!()"]
        
        timing -->|"monitors duration"| maxSeconds
        timing -->|"after generation"| validation
    end
    
    subgraph "Validation Metrics"
        totalEntries["Total entries: 8k-12k"]
        tradeEntries["Trade entries: 500-1000"]
        categorization["Categorization: >=75%"]
        
        validation -->|"checks"| totalEntries
        validation -->|"checks"| tradeEntries
        validation -->|"checks"| categorization
    end
```

Sources: [app/models/demo/data_cleaner.rb:3-28](), [app/models/demo/generator.rb:92-103](), [lib/tasks/demo_data.rake:40-62]()

## Contributing and Issue Management

Maybe Finance uses a structured approach to issue management with specific templates and workflows for different types of contributions.

### Issue Template System

```mermaid
flowchart TD
    subgraph "Issue Types"
        bugIssue["Bug Report Issue"]
        otherIssue["Other Issue"]
        featureDiscussion["Feature Request Discussion"]
        dockerDiscussion["Docker Discussion"]
    end
    
    subgraph "Templates"
        bugTemplate[".github/ISSUE_TEMPLATE/bug_report.md"]
        otherTemplate[".github/ISSUE_TEMPLATE/other.md"]
        
        bugIssue -->|"uses"| bugTemplate
        otherIssue -->|"uses"| otherTemplate
    end
    
    subgraph "Routing Logic"
        isBug["Is this broken functionality?"]
        isFeature["Is this a feature request?"]
        isDocker["Is this Docker/hosting?"]
        isSensitive["Contains sensitive info?"]
        
        isBug -->|"yes"| bugIssue
        isFeature -->|"yes"| featureDiscussion
        isDocker -->|"yes"| dockerDiscussion
        isSensitive -->|"yes (paying user)"| intercom["Intercom Support"]
    end
```

### Bug Report Requirements

The bug report template requires comprehensive information for effective triage:

#### Pre-submission Checklist
- Personal/sensitive data removed from screenshots
- Search existing issues and discussions for duplicates
- Identify usage type (paying customer vs self-hosted)

#### Self-hosted User Requirements
| Field | Required Information |
|-------|---------------------|
| Commit SHA | Found in user menu, must be latest version |
| Hosting Platform | Render, Docker Compose, Umbrel, or Other |
| Reproduction Steps | Specific step-by-step instructions |
| Expected Behavior | Clear description of intended functionality |
| Evidence | Screenshots and/or recordings recommended |

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:11-62]()

### Issue Routing and Support Channels

#### Feature Requests → GitHub Discussions
Feature requests are handled through GitHub Discussions to enable community collaboration:

1. Check existing roadmap for planned features
2. Search feature request discussions for duplicates  
3. Open new discussion in "Feature Requests" category

#### Self-Hosting Support → Multiple Channels
Docker and hosting issues have dedicated support paths:

| Issue Type | Recommended Channel |
|------------|-------------------|
| Docker configuration | Docker Discussion category |
| General self-hosting | Docker hosting guide documentation |
| Dockerfile bugs | GitHub Issues (after bug identification) |

#### Sensitive Information → Intercom
Paying Maybe customers can use Intercom for support requests containing sensitive information.

Sources: [.github/ISSUE_TEMPLATE/other.md:20-34]()

### Development Workflow Integration

#### Environment Configuration
The project includes comprehensive development environment configuration:

```mermaid
flowchart TD
    subgraph "Development Files"
        gitignore[".gitignore"]
        devcontainer[".devcontainer/"]
        compose["compose-dev.yaml"]
        
        gitignore -->|"excludes"| compose
        gitignore -->|"excludes"| devcontainer
    end
    
    subgraph "Ignored Artifacts"
        logs["logs/, *.log"]
        env[".env files"]
        build["app/assets/builds/"]
        storage["storage/, tmp/"]
        coverage["coverage/"]
        
        gitignore -->|"ignores"| logs
        gitignore -->|"ignores"| env  
        gitignore -->|"ignores"| build
        gitignore -->|"ignores"| storage
        gitignore -->|"ignores"| coverage
    end
    
    subgraph "IDE Support"
        vscode[".vscode/ settings"]
        idea[".idea/ (Jetbrains)"]
        cursor[".cursor/ rules"]
        
        gitignore -->|"ignores"| vscode
        gitignore -->|"ignores"| idea
        gitignore -->|"ignores"| cursor
    end
```

Sources: [.gitignore:1-108]()

## Development Best Practices

When developing features or fixing bugs for Maybe Finance, consider the following best practices:

1. **Generate appropriate demo data** for the feature you're working on
2. **Test with multiple families** if your feature affects multi-user functionality
3. **Test with multi-currency data** if your feature deals with financial data
4. **Clear existing data** before generating new demo data to avoid conflicts
5. **Reference existing demo data generation methods** when creating new demo data generators

For specific development environment setup instructions, refer to [Development Environment](#2.1).

Sources: [app/models/demo/generator.rb](), [lib/tasks/demo_data.rake]()

---

# Page: Demo Data Generation

# Demo Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/account_import.rb](app/models/account_import.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/trade.rb](app/models/trade.rb)
- [app/models/trade/create_form.rb](app/models/trade/create_form.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/models/valuation/name.rb](app/models/valuation/name.rb)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [test/models/trade_test.rb](test/models/trade_test.rb)
- [test/models/valuation/name_test.rb](test/models/valuation/name_test.rb)
- [test/system/trades_test.rb](test/system/trades_test.rb)

</details>



The demo data generation system provides tools for creating realistic financial datasets for development, testing, and demonstration purposes. The system generates deterministic, reproducible financial scenarios with thousands of transactions across multiple currencies and account types.

## Purpose and Overview

The demo data generator creates comprehensive financial datasets that mirror production data patterns, enabling:

- Development and testing with realistic financial scenarios
- Demonstration of Maybe's multi-currency and investment capabilities  
- Performance testing with large transaction volumes (8k-12k entries)
- Reproducible datasets for debugging and development

The system uses seeded random number generation to ensure deterministic output while maintaining realistic financial patterns.

Sources: [app/models/demo/generator.rb:1-84]()

## Generator Architecture

The demo data generation system centers around the `Demo::Generator` class, which uses seeded random number generation to create deterministic, realistic financial datasets.

### Core Generator Class

```mermaid
classDiagram
    class Demo_Generator {
        +initialize(seed)
        +generate_empty_data!(skip_clear)
        +generate_new_user_data!(skip_clear)
        +generate_default_data!(skip_clear, email)
        -with_timing(label, max_seconds)
        -clear_all_data!()
        -create_family_and_users!(name, email, onboarded, subscribed)
        -create_realistic_categories!(family)
        -create_realistic_accounts!(family)
        -create_realistic_transactions!(family)
        -generate_budget_auto_fill!(family)
        -reconcile_balances!(family)
        -sync_family_accounts!(family)
    }

    class Demo_DataCleaner {
        +initialize()
        +destroy_everything!()
        -ensure_safe_environment!()
    }

    class RakeTasks {
        +empty
        +new_user  
        +default
        +validate_demo_data!()
    }

    Demo_Generator --> Demo_DataCleaner : uses
    RakeTasks --> Demo_Generator : invokes
```

### Seeded Random Generation

```mermaid
flowchart TD
    A["Demo::Generator.new(seed)"] --> B["Random.new(@seed)"]
    B --> C["srand(@seed)"]
    C --> D["Deterministic transaction generation"]
    D --> E["Reproducible datasets"]
    
    F["ENV['DEMO_DATA_SEED']"] --> A
    G["Random.new_seed"] --> A
```

Sources: [app/models/demo/generator.rb:1-109](), [app/models/demo/data_cleaner.rb:1-28](), [lib/tasks/demo_data.rake:1-63]()

## Data Generation Methods

The generator provides three primary methods for creating different levels of demo data:

### 1. Empty Family Setup

`generate_empty_data!` creates a family with users but no financial data:

```mermaid
flowchart TD
    A["generate_empty_data!"] --> B{skip_clear?}
    B -->|false| C["clear_all_data!"]
    B -->|true| D["create_family_and_users!"]
    C --> D
    D --> E["Demo Family with 2 users"]
    E --> F["onboarded: true, subscribed: true"]
```

### 2. New User Setup  

`generate_new_user_data!` creates an unboarded family for testing onboarding flows:

```mermaid
flowchart TD
    A["generate_new_user_data!"] --> B{skip_clear?}
    B -->|false| C["clear_all_data!"] 
    B -->|true| D["create_family_and_users!"]
    C --> D
    D --> E["Demo Family with 2 users"]
    E --> F["onboarded: false, subscribed: false"]
```

### 3. Comprehensive Financial Data

`generate_default_data!` creates a complete realistic financial dataset with 12 years of history:

```mermaid
flowchart TD
    A["generate_default_data!"] --> B{skip_clear?}
    B -->|false| C["clear_all_data!"]
    B -->|true| D["create_family_and_users!"]
    C --> D
    D --> E["create_realistic_categories!"]
    E --> F["create_realistic_accounts!"]
    F --> G["create_realistic_transactions!"]
    G --> H["generate_budget_auto_fill!"]
    H --> I["reconcile_balances!"]
    I --> J["sync_family_accounts!"]
    
    subgraph "Transaction Generation"
        G --> G1["generate_salary_history! (3 years)"]
        G --> G2["generate_housing_transactions!"]
        G --> G3["generate_investment_transactions!"]
        G --> G4["generate_credit_card_cycles!"]
        G --> G5["generate_loan_payments!"]
        G --> G6["generate_legacy_transactions!"]
    end
```

Sources: [app/models/demo/generator.rb:33-84](), [app/models/demo/generator.rb:233-291]()

## Generated Data Structure

The demo data generator creates a comprehensive multi-currency financial dataset spanning multiple years:

### Account Types and Currencies

```mermaid
flowchart TD
    A["Family (USD base)"] --> B["2 Users (admin, member)"]
    A --> C["Categories (15+ with subcategories)"]
    A --> D["Accounts by Type"]
    
    D --> D1["Depository Accounts"]
    D --> D2["Credit Cards"]  
    D --> D3["Investment Accounts"]
    D --> D4["Properties"]
    D --> D5["Loans"]
    D --> D6["Vehicles"]
    D --> D7["Other Assets/Liabilities"]
    
    D1 --> D1A["Chase Premier Checking (USD)"]
    D1 --> D1B["Ally Online Checking (USD)"]
    D1 --> D1C["Marcus High-Yield Savings (USD)"]
    D1 --> D1D["Deutsche Bank EUR Account (EUR)"]
    
    D2 --> D2A["Amex Gold Card (USD)"]
    D2 --> D2B["Chase Sapphire Reserve (USD)"]
    
    D3 --> D3A["Vanguard 401k (USD)"]
    D3 --> D3B["Charles Schwab Brokerage (USD)"]
    D3 --> D3C["Fidelity Roth IRA (USD)"]
    D3 --> D3D["Vanguard UK ISA (GBP)"]
```

### Transaction Volume and Types

| Category | Transaction Count | Time Period |
|----------|------------------|-------------|
| Salary History | 78 bi-weekly deposits | 3 years |
| Investment Trades | 500-1000 trades | 36 months |
| Credit Card Transactions | ~1,400 charges | 36 months |
| Housing Transactions | Monthly mortgage/utilities | 3 years |
| Food & Dining | 300+ transactions | Recent-weighted |
| Transportation | Gas, car payments | 3-6 years |
| Micro-transactions | 1,000+ small purchases | Recent-weighted |
| **Total Entries** | **8,000-12,000** | **Mixed periods** |

Sources: [app/models/demo/generator.rb:156-231](), [app/models/demo/generator.rb:343-391](), [lib/tasks/demo_data.rake:49-55]()

## Using the Demo Data Generator

### Available Rake Tasks

| Rake Task | Description | Generated Data | Performance |
|-----------|-------------|----------------|-------------|
| `demo_data:empty` | Empty family setup | Family + 2 users only | < 1 second |
| `demo_data:new_user` | Unboarded family | Family + 2 users (not onboarded) | < 1 second |
| `demo_data:default` | Full realistic dataset | 8k-12k entries, multi-currency | < 1000 seconds |

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `DEMO_DATA_SEED` | Seed for deterministic generation | Random seed |
| `SEED` | Alternative seed parameter for rake tasks | Random seed |

### Data Validation

The system automatically validates generated data:

```mermaid
flowchart TD
    A["validate_demo_data!"] --> B["Count total entries"]
    B --> C["Count trade entries"]
    C --> D["Check transaction categorization"]
    
    D --> E{Total entries 8k-12k?}
    E -->|No| F["Raise validation error"]
    E -->|Yes| G{Trade entries 500-1000?}
    G -->|No| F
    G -->|Yes| H{Categorization >= 75%?}
    H -->|No| F
    H -->|Yes| I["Validation passed"]
```

Sources: [lib/tasks/demo_data.rake:1-63]()

### Demo Data Generation Process

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Rake as "rake demo_data:default"
    participant Gen as "Demo::Generator"
    participant Clean as "Demo::DataCleaner"
    participant DB as "PostgreSQL"
    
    Dev->>Rake: Execute with optional SEED
    Rake->>Gen: new(seed: ENV['SEED'])
    Gen->>Gen: Random.new(@seed), srand(@seed)
    Rake->>Gen: generate_default_data!
    
    Gen->>Clean: clear_all_data!
    Clean->>DB: Family.destroy_all
    Clean->>DB: Security.destroy_all
    
    Gen->>Gen: with_timing("create_family_and_users!")
    Gen->>DB: Create Family, 2 Users
    
    Gen->>Gen: with_timing("create_realistic_categories!")
    Gen->>DB: Create 15+ categories with subcategories
    
    Gen->>Gen: with_timing("create_realistic_accounts!")
    Gen->>DB: Create 18 accounts (USD/EUR/GBP)
    
    Gen->>Gen: with_timing("create_realistic_transactions!")
    Gen->>Gen: generate_salary_history! (78 deposits)
    Gen->>Gen: generate_investment_transactions! (500+ trades)
    Gen->>Gen: generate_credit_card_cycles! (1400+ charges)
    Gen->>Gen: reconcile_balances!
    
    Gen->>Gen: sync_family_accounts!
    Gen->>Rake: Completion with timing stats
    Rake->>Rake: validate_demo_data!
    Rake->>Dev: Success with performance metrics
```

Sources: [app/models/demo/generator.rb:86-103](), [lib/tasks/demo_data.rake:22-35](), [app/models/demo/data_cleaner.rb:10-18]()

## Demo Data Components

### Families and Users

The generator creates a single demo family with:

| Attribute | Value |
|-----------|-------|
| Family Name | "Demo Family" |
| Currency | "USD" |
| Locale | "en" |
| Country | "US" |
| Timezone | "America/New_York" |

**Users Created:**
- **Admin User**: `user@maybe.local` (or custom email), password: `password`
- **Member User**: `partner_{email}`, password: `password`

Both users can be configured as onboarded/subscribed or not based on the generation method.

Sources: [app/models/demo/generator.rb:121-154]()

### Financial Accounts

The generator creates 18 accounts across multiple currencies and account types:

#### Depository Accounts
| Account | Currency | Purpose |
|---------|----------|---------|
| Chase Premier Checking | USD | Primary checking with salary deposits |
| Ally Online Checking | USD | Secondary checking with monthly transfers |
| Marcus High-Yield Savings | USD | Emergency fund with auto-save transfers |
| Deutsche Bank EUR Account | EUR | European transactions and FX transfers |

#### Investment Accounts  
| Account | Currency | Trading Pattern |
|---------|----------|-----------------|
| Vanguard 401(k) | USD | Bi-weekly payroll contributions |
| Charles Schwab Brokerage | USD | Monthly investment purchases |
| Fidelity Roth IRA | USD | Monthly retirement contributions |
| Fidelity HSA Investment | USD | Quarterly health savings |
| Vanguard UK ISA | GBP | UK investment account |

#### Credit and Loan Accounts
| Account | Currency | Transaction Pattern |
|---------|----------|-------------------|
| Amex Gold Card | USD | Food/travel focus, 90-95% payment rate |
| Chase Sapphire Reserve | USD | Travel/dining focus, 90-95% payment rate |
| Home Mortgage | USD | Monthly principal/interest payments |
| Car Loan | USD | 36-month payment history |
| Student Loan | USD | Monthly payments with interest |

Sources: [app/models/demo/generator.rb:190-231]()

### Securities and Investment Transactions

The generator creates realistic investment portfolios with:

#### Securities Created
| Ticker | Name | Country |
|--------|------|---------|
| VTI | Vanguard Total Stock Market ETF | US |
| VXUS | Vanguard Total International Stock ETF | US |
| BND | Vanguard Total Bond Market ETF | US |

#### Investment Transaction Patterns
| Account | Trade Count | Pattern | Investment Amount |
|---------|-------------|---------|------------------|
| Vanguard 401(k) | 180 trades | Bi-weekly (employee + employer match) | $1,200 + $300 |
| Schwab Brokerage | 144 trades | 4 trades/month for 36 months | $400-$1,000 |
| Fidelity Roth IRA | 108 trades | 3 trades/month (split $500) | ~$167 each |
| UK ISA | 108 trades | 3 trades/month | ~$133 each |

All trades use realistic price ranges and calculate appropriate quantities based on investment amounts.

Sources: [app/models/demo/generator.rb:573-648](), [app/models/demo/generator.rb:897-905]()

### Transaction Generation Patterns

The generator creates realistic spending patterns across multiple categories:

#### Income Transactions
| Type | Pattern | Amount Range |
|------|---------|--------------|
| Salary | Bi-weekly for 3 years | $8,500 per paycheck |
| Freelance | Random dates | $800-$4,000 |
| Investment Dividends | Quarterly | $800-$1,500 |
| Side Income | Random | $200-$800 |

#### Expense Categories with Realistic Patterns
| Category | Frequency | Typical Amounts |
|----------|-----------|-----------------|
| Housing (Rent/Mortgage) | Monthly | $2,800 |
| Utilities | Monthly | $60-$300 |
| Groceries | Weekly | $60-$180 |
| Restaurants | Frequent | $25-$65 |
| Gas | Regular | $35-$75 |
| Entertainment | Monthly subscriptions + events | $8-$60 |
| Healthcare | Irregular | $150-$350 |

#### Credit Card Usage Patterns
- **Amex Gold**: Food, travel, everyday spending
- **Chase Sapphire**: Travel, dining, larger purchases  
- **Payment Strategy**: 90-95% of balance paid monthly, leaving small carrying balance

Sources: [app/models/demo/generator.rb:343-391](), [app/models/demo/generator.rb:425-555](), [app/models/demo/generator.rb:750-850]()

## Implementation Details

### Helper Methods

The `Demo::Generator` class includes several helper methods for creating different types of financial data:

- `create_transaction!`: Creates a transaction entry with appropriate attributes
- `create_valuation!`: Creates a valuation entry for an account
- `category_for_merchant`: Maps merchants to appropriate categories
- `tag_for_merchant`: Assigns tags to transactions based on merchant

Sources: [app/models/demo/generator.rb:446-509]()

### Data Consistency

The generator maintains data consistency by:
- Creating income transactions before expenses to ensure positive balances
- Making transfers between accounts match in amount and approximate timing
- Assigning appropriate categories and tags based on merchant names
- Creating valuations with realistic value progressions over time

Sources: [app/models/demo/generator.rb:246-322]()

---

# Page: Contributing and Issue Management

# Contributing and Issue Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [README.md](README.md)
- [config/initializers/version.rb](config/initializers/version.rb)
- [db/migrate/20240206031739_replace_money_field.rb](db/migrate/20240206031739_replace_money_field.rb)
- [db/migrate/20240209174912_redo_money_storage.rb](db/migrate/20240209174912_redo_money_storage.rb)
- [docs/hosting/docker.md](docs/hosting/docker.md)

</details>



This document covers the development workflow, continuous integration pipeline, testing practices, and contribution guidelines for the Maybe finance application. It explains how code contributions are validated, tested, and deployed through automated CI/CD processes.

For information about setting up the local development environment, see [Development Environment](#2.1). For production deployment specifics, see [Docker and Production Deployment](#2.2).

## Development Workflow Overview

The Maybe project follows a GitHub-based development workflow with automated quality checks and testing. All contributions go through a standardized pipeline that ensures code quality, security, and functionality.

```mermaid
graph TD
    DEV_SETUP["Local Development Setup"] --> LOCAL_WORK["Local Development Work"]
    LOCAL_WORK --> PR_CREATE["Create Pull Request"]
    PR_CREATE --> CI_PIPELINE["CI Pipeline (.github/workflows/pr.yml)"]
    CI_PIPELINE --> CODE_REVIEW["Code Review"]
    CODE_REVIEW --> MERGE_MAIN["Merge to main"]
    MERGE_MAIN --> PUBLISH_PIPELINE["Publish Pipeline (.github/workflows/publish.yml)"]
    PUBLISH_PIPELINE --> DOCKER_REGISTRY["GitHub Container Registry"]
    
    subgraph "Local Setup Commands"
        SETUP_CMD["bin/setup"]
        DEV_CMD["bin/dev"]
        DEMO_CMD["rake demo_data:default"]
    end
    
    subgraph "CI Jobs"
        SECURITY_SCAN["Security Scanning"]
        LINT_CHECK["Code Linting"]
        UNIT_TESTS["Unit Tests"]
        SYSTEM_TESTS["System Tests"]
    end
    
    DEV_SETUP --> SETUP_CMD
    CI_PIPELINE --> SECURITY_SCAN
    CI_PIPELINE --> LINT_CHECK
    CI_PIPELINE --> UNIT_TESTS
    CI_PIPELINE --> SYSTEM_TESTS
```

**Sources:** [README.md:32-39](), [.github/workflows/pr.yml:1-8](), [.github/workflows/publish.yml:1-16]()

## CI/CD Pipeline Architecture

The project uses GitHub Actions with three main workflow files that handle different aspects of the development lifecycle.

### Workflow Structure

```mermaid
graph LR
    subgraph "Trigger Events"
        PR["Pull Request"]
        PUSH_MAIN["Push to main"]
        TAG_PUSH["Tag Push (v*)"]
        MANUAL["Manual Dispatch"]
    end
    
    subgraph "Workflow Files"
        PR_WORKFLOW[".github/workflows/pr.yml"]
        CI_WORKFLOW[".github/workflows/ci.yml"]
        PUBLISH_WORKFLOW[".github/workflows/publish.yml"]
    end
    
    subgraph "CI Jobs"
        SCAN_RUBY["scan_ruby (Brakeman)"]
        SCAN_JS["scan_js (Importmap audit)"]
        LINT_RUBY["lint (RuboCop)"]
        LINT_JS["lint_js (npm lint)"]
        TEST_SUITE["test (Rails tests)"]
    end
    
    subgraph "Publish Jobs"
        BUILD_JOB["build (Docker)"]
        REGISTRY["GitHub Container Registry"]
    end
    
    PR --> PR_WORKFLOW
    PR_WORKFLOW --> CI_WORKFLOW
    
    PUSH_MAIN --> PUBLISH_WORKFLOW
    TAG_PUSH --> PUBLISH_WORKFLOW
    MANUAL --> PUBLISH_WORKFLOW
    
    CI_WORKFLOW --> SCAN_RUBY
    CI_WORKFLOW --> SCAN_JS
    CI_WORKFLOW --> LINT_RUBY
    CI_WORKFLOW --> LINT_JS
    CI_WORKFLOW --> TEST_SUITE
    
    PUBLISH_WORKFLOW --> CI_WORKFLOW
    PUBLISH_WORKFLOW --> BUILD_JOB
    BUILD_JOB --> REGISTRY
```

**Sources:** [.github/workflows/pr.yml:1-8](), [.github/workflows/ci.yml:1-134](), [.github/workflows/publish.yml:1-86]()

## Testing Infrastructure

The testing infrastructure runs comprehensive checks including unit tests, integration tests, and system tests with real browser automation.

### Test Environment Configuration

| Component | Configuration | Purpose |
|-----------|---------------|----------|
| PostgreSQL | `postgres:postgres@localhost:5432` | Database for test data |
| Redis | `redis://localhost:6379` | Cache and background jobs |
| Chrome | Google Chrome Stable | System test browser |
| Rails Environment | `RAILS_ENV=test` | Test-specific configuration |

### Test Execution Pipeline

```mermaid
graph TD
    subgraph "Test Setup"
        INSTALL_DEPS["Install System Dependencies"]
        CHECKOUT["Checkout Code"]
        SETUP_RUBY["Setup Ruby Environment"]
        SETUP_SERVICES["Start PostgreSQL & Redis"]
    end
    
    subgraph "Database Preparation"
        DB_CREATE["bin/rails db:create"]
        DB_SCHEMA["bin/rails db:schema:load"]
        DB_SEED["bin/rails db:seed"]
    end
    
    subgraph "Test Execution"
        UNIT_TESTS["bin/rails test"]
        SYSTEM_TESTS["bin/rails test:system"]
        SCREENSHOT_CAPTURE["Screenshot Capture on Failure"]
    end
    
    INSTALL_DEPS --> CHECKOUT
    CHECKOUT --> SETUP_RUBY
    SETUP_RUBY --> SETUP_SERVICES
    SETUP_SERVICES --> DB_CREATE
    DB_CREATE --> DB_SCHEMA
    DB_SCHEMA --> DB_SEED
    DB_SEED --> UNIT_TESTS
    UNIT_TESTS --> SYSTEM_TESTS
    SYSTEM_TESTS --> SCREENSHOT_CAPTURE
```

**Sources:** [.github/workflows/ci.yml:75-134]()

### Test Commands and Configuration

The test suite uses specific commands and environment variables:

- **Unit and Integration Tests**: `bin/rails test` [.github/workflows/ci.yml:122]()
- **System Tests**: `DISABLE_PARALLELIZATION=true bin/rails test:system` [.github/workflows/ci.yml:125]()
- **Database Setup**: `bin/rails db:create`, `bin/rails db:schema:load`, `bin/rails db:seed` [.github/workflows/ci.yml:116-119]()

**Sources:** [.github/workflows/ci.yml:79-84](), [.github/workflows/ci.yml:115-125]()

## Code Quality and Security Scanning

The project implements multiple layers of code quality and security checks that run on every pull request.

### Security Scanning Tools

```mermaid
graph LR
    subgraph "Ruby Security"
        BRAKEMAN["Brakeman Scanner"]
        RUBY_DEPS["Ruby Dependencies"]
        BRAKEMAN_CMD["bin/brakeman --no-pager"]
    end
    
    subgraph "JavaScript Security"
        IMPORTMAP["Importmap Audit"]
        JS_DEPS["JavaScript Dependencies"]
        AUDIT_CMD["bin/importmap audit"]
    end
    
    subgraph "Code Quality"
        RUBOCOP["RuboCop Linter"]
        JS_LINT["ESLint/Prettier"]
        RUBOCOP_CMD["bin/rubocop -f github"]
        NPM_LINT["npm run lint"]
    end
    
    RUBY_DEPS --> BRAKEMAN
    BRAKEMAN --> BRAKEMAN_CMD
    
    JS_DEPS --> IMPORTMAP
    IMPORTMAP --> AUDIT_CMD
    
    RUBOCOP --> RUBOCOP_CMD
    JS_LINT --> NPM_LINT
```

**Sources:** [.github/workflows/ci.yml:7-22](), [.github/workflows/ci.yml:23-38](), [.github/workflows/ci.yml:39-54](), [.github/workflows/ci.yml:55-74]()

### Quality Check Jobs

| Job Name | Tool | Command | Timeout |
|----------|------|---------|---------|
| `scan_ruby` | Brakeman | `bin/brakeman --no-pager` | 10 minutes |
| `scan_js` | Importmap | `bin/importmap audit` | 10 minutes |
| `lint` | RuboCop | `bin/rubocop -f github` | 10 minutes |
| `lint_js` | npm lint | `npm run lint` | 10 minutes |

**Sources:** [.github/workflows/ci.yml:21](), [.github/workflows/ci.yml:37](), [.github/workflows/ci.yml:53](), [.github/workflows/ci.yml:73]()

## Contribution Process

The contribution process follows GitHub best practices with automated validation and performance monitoring.

### Performance Monitoring

The project uses Skylight for performance monitoring with a public dashboard:
- **Dashboard URL**: `https://oss.skylight.io/app/applications/XDpPIXEX52oi/recent/6h/endpoints`
- **Purpose**: Track problematic requests and performance bottlenecks

**Sources:** [README.md:41-48]()

### Development Setup Requirements

| Requirement | Source | Notes |
|-------------|--------|-------|
| Ruby Version | `.ruby-version` file | Specific version required |
| PostgreSQL | `>9.3` (latest stable recommended) | Primary database |
| Environment File | `.env.local.example` → `.env.local` | Local configuration |

### Setup Commands

```bash
cd maybe
cp .env.local.example .env.local
bin/setup
bin/dev
rake demo_data:default  # Optional demo data
```

**Sources:** [README.md:56-71]()

### Multi-currency Configuration

For multi-currency support, additional setup is required:
1. Sign up for Synth Finance API key
2. Add API key to `.env` file

**Sources:** [README.md:81-88]()

## Release and Deployment Pipeline

The deployment pipeline automatically builds and publishes Docker images to GitHub Container Registry when code is merged or tagged.

### Docker Image Publishing

```mermaid
graph TD
    subgraph "Trigger Conditions"
        MAIN_PUSH["Push to main branch"]
        TAG_PUSH["Tag push (v*)"]
        MANUAL_TRIGGER["Manual workflow_dispatch"]
    end
    
    subgraph "Build Process"
        CI_PASS["CI Pipeline Success"]
        DOCKER_BUILD["Docker Build & Push"]
        MULTI_ARCH["Multi-architecture (amd64, arm64)"]
    end
    
    subgraph "Image Tags"
        LATEST_TAG["latest (main branch)"]
        STABLE_TAG["stable (version tags)"]
        SHA_TAG["SHA-based tags"]
        VERSION_TAG["Semantic version tags"]
    end
    
    subgraph "Registry"
        GHCR["GitHub Container Registry"]
        IMAGE_PATH["ghcr.io/maybe-finance/maybe"]
    end
    
    MAIN_PUSH --> CI_PASS
    TAG_PUSH --> CI_PASS
    MANUAL_TRIGGER --> CI_PASS
    
    CI_PASS --> DOCKER_BUILD
    DOCKER_BUILD --> MULTI_ARCH
    MULTI_ARCH --> LATEST_TAG
    MULTI_ARCH --> STABLE_TAG
    MULTI_ARCH --> SHA_TAG
    MULTI_ARCH --> VERSION_TAG
    
    LATEST_TAG --> GHCR
    STABLE_TAG --> GHCR
    SHA_TAG --> GHCR
    VERSION_TAG --> GHCR
    GHCR --> IMAGE_PATH
```

**Sources:** [.github/workflows/publish.yml:11-16](), [.github/workflows/publish.yml:65-70](), [.github/workflows/publish.yml:71-86]()

### Version Management

The application version is managed through the `Maybe.version` system:

- **Version Definition**: `config/initializers/version.rb` contains the semantic version
- **Current Version**: `"0.5.0"` [config/initializers/version.rb:17]()
- **Commit SHA**: Retrieved from `BUILD_COMMIT_SHA` environment variable in production or `git rev-parse HEAD` in development

**Sources:** [config/initializers/version.rb:1-21](), [.github/workflows/publish.yml:85]()

### Image Tagging Strategy

| Tag Type | Pattern | Example | When Applied |
|----------|---------|---------|--------------|
| Latest | `latest` | `ghcr.io/maybe-finance/maybe:latest` | Main branch push |
| Stable | `stable` | `ghcr.io/maybe-finance/maybe:stable` | Version tag push |
| SHA | `sha-<commit>` | `ghcr.io/maybe-finance/maybe:sha-abc123...` | All builds |
| Semantic | `v<version>` | `ghcr.io/maybe-finance/maybe:v0.5.0` | Version tags |

**Sources:** [.github/workflows/publish.yml:65-70]()