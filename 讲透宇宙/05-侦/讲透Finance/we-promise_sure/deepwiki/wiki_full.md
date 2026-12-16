# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/.bashrc](.devcontainer/.bashrc)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.ruby-version](.ruby-version)
- [Dockerfile](Dockerfile)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [Procfile.dev](Procfile.dev)
- [README.md](README.md)
- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/jobs/destroy_job.rb](app/jobs/destroy_job.rb)
- [app/jobs/import_job.rb](app/jobs/import_job.rb)
- [app/jobs/sync_job.rb](app/jobs/sync_job.rb)
- [app/jobs/user_purge_job.rb](app/jobs/user_purge_job.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/account.rb](app/models/account.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/depository.rb](app/models/depository.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/accounts/_account.html.erb](app/views/accounts/_account.html.erb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [bin/docker-entrypoint](bin/docker-entrypoint)
- [config/application.rb](config/application.rb)
- [config/database.yml](config/database.yml)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/initializers/codespaces.rb](config/initializers/codespaces.rb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/puma.rb](config/puma.rb)
- [config/routes.rb](config/routes.rb)
- [config/storage.yml](config/storage.yml)
- [db/schema.rb](db/schema.rb)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/fixtures/accounts.yml](test/fixtures/accounts.yml)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/account_test.rb](test/models/account_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)
- [test/models/provider/plaid_test.rb](test/models/provider/plaid_test.rb)
- [test/models/trend_test.rb](test/models/trend_test.rb)

</details>



Sure is a self-hostable personal finance and wealth management application forked from the now-abandoned Maybe Finance project. This page provides a high-level introduction to the application's purpose, history, architecture, and technology stack. It serves as the entry point for understanding the codebase and navigating the rest of this wiki.

For deployment instructions, see **Getting Started**. For architecture deep-dives, see **Core Concepts & Architecture**. For user-facing features, see **Financial Management Features**.

## What is Sure?

Sure is a Rails 8.1 web application that enables individuals and families to manage their complete financial picture in one place [Gemfile:6](). It supports tracking of traditional bank accounts, investment portfolios, cryptocurrency holdings, real estate, vehicles, and other assets and liabilities. The application can operate as a self-hosted instance (free, AGPLv3 licensed) or as a managed service with Stripe billing integration [README.md:115-120]().

**Key Capabilities:**

| Category | Features |
|---|---|
| **Account Management** | Checking, savings, credit cards, loans, mortgages, 401k/IRA, brokerage, crypto wallets, real estate, vehicles, other assets/liabilities |
| **Data Entry** | Manual entry, CSV imports, PDF extraction (AI-powered), automated sync from 20+ providers (e.g. Plaid, SimpleFin, SnapTrade, Coinbase, Mercury, Akahu, Brex, Kraken, IBKR, Up Bank, Questrade, Wise, Trading212, Redbark) |
| **Financial Insights** | Net worth tracking, income/expense reports, investment performance, balance sheets, budget versus actual analysis |
| **Automation** | Rule-based auto-categorization, merchant detection, duplicate detection, transfer matching, recurring transaction tracking |
| **AI Features** | Chat assistant for financial queries, document analysis (PDF/CSV imports), merchant recognition, spending insights |
| **Multi-User** | Family-scoped data with role-based access control (guest, member, admin, super_admin), invitation system |
| **Integrations** | OAuth/SAML/OIDC authentication, Doorkeeper OAuth 2.0 provider for mobile apps, Stripe payments, Sentry/PostHog/Skylight monitoring |

Sources: [README.md:20-42](), [Gemfile:83-85](), [Gemfile:105-108](), [app/controllers/accounts_controller.rb:16-35](), [app/models/account.rb:98-164]()

## Project History

The codebase was originally developed by Maybe Finance Inc. during 2021–2022 with nearly $1 million invested in development. The team built a comprehensive personal finance platform that even featured an “Ask an Advisor” service [README.md:29-35]().

Mid-2023, development ceased and the team open-sourced the app under the AGPLv3 license. The original project was archived. The Sure project emerged as a community-maintained fork to keep the codebase active and provide sustained support [README.md:39-41]().

**Important Compliance Notes:**

- This repository is a fork and is **not affiliated with or endorsed by Maybe Finance Inc.** [README.md:25-28]()
- The “Maybe” trademark belongs to Maybe Finance Inc. and may not be used in forks or logos [README.md:54-56]()
- “Sure” refers explicitly to this community fork and project [README.md:117-120]()
- The original AGPLv3 license governs usage and distribution of all code [README.md:49-54]()

Sources: [README.md:25-56](), [README.md:115-120]()

## System Architecture

**High-Level System Architecture Diagram**

```mermaid
graph TB
    subgraph "Client_Layer"
        Browser["Web Browser<br/>Hotwire/Turbo (Turbo Rails, Stimulus)"]
        MobileApp["Flutter Mobile App<br/>iOS & Android<br/>OAuth API Access via Doorkeeper"]
    end

    subgraph "Application_Layer"
        WebApp["Rails 8.1 Web Application<br/>Puma Server"]
        Workers["Sidekiq Worker Processes<br/>Background Jobs & Syncs"]
        CronJobs["sidekiq-cron<br/>Scheduled Jobs"]
    end

    subgraph "Data_Layer"
        Postgres["PostgreSQL Database<br/>pg gem (ActiveRecord)"]
        Redis["Redis Server<br/>Cache & Sidekiq Job Queue"]
        ActiveStorage["Active Storage<br/>S3/Cloudflare R2/Local Disk"]
    end

    subgraph "External_Services"
        FinanceProviders["Financial Data Providers<br/>Plaid, SimpleFin, Snaptrade, Coinbase, etc."]
        AIServices["AI Services<br/>OpenAI, Anthropic, Langfuse"]
        MarketData["Market Data Providers<br/>TwelveData, Yahoo Finance, Tiingo, etc."]
        Payments["Payment & Subscription<br/>Stripe"]
    end

    subgraph "Infrastructure"
        Sentry["Error Monitoring - Sentry"]
        Skylight["Performance Monitoring - Skylight APM"]
        PostHog["Product Analytics - PostHog"]
        Logtail["Log Aggregation - Logtail"]
    end

    Browser -->|HTTP & Turbo Streams| WebApp
    MobileApp -->|OAuth 2.0 REST API Access| WebApp
    WebApp --> Postgres
    WebApp --> Redis
    WebApp --> ActiveStorage

    Workers --> Postgres
    Workers --> Redis

    Redis --> Workers
    CronJobs --> Workers

    WebApp -->|Sync API Calls| FinanceProviders
    Workers -->|Background Syncs| FinanceProviders
    WebApp -->|AI API Calls| AIServices
    WebApp -->|Subscriptions & Billing| Payments
    WebApp -->|Market Data Feeds| MarketData

    WebApp --> Sentry
    WebApp --> Skylight
    WebApp --> PostHog
    WebApp --> Logtail
```

The system is a Rails monolithic architecture with a clean separation of concerns:

-   **Client Layer:** Users access via browser (Hotwire/Turbo for SPA-like UI) or Flutter mobile clients (via API with OAuth 2.0 authentication) [Gemfile:23-24](), [Gemfile:66]().
-   **Application Layer:** Puma serves HTTP requests through Rails controllers [Gemfile:13](). Background jobs handled by Sidekiq, including syncs and AI tasks [Gemfile:35-37]().
-   **Data Layer:** PostgreSQL hosts app data [Gemfile:9](). Redis manages cache and Sidekiq queues [Gemfile:10]().
-   **Infrastructure:** Monitoring and analytics use Sentry, Skylight, PostHog, and Logtail [Gemfile:42-46]().

Sources: [Gemfile:1-110](), [README.md:73-75](), [config/routes.rb:235-240]()

## Technology Stack

Sure is built on modern Rails 8.1 using Hotwire for interactive UI.

### Core Technologies

| Component | Technology | Version/Details | Key Files |
|---|---|---|---|
| **Application Framework** | Rails | ~> 8.1.0 | [Gemfile:6]() |
| **Database Driver** | pg | ~> 1.5 | [Gemfile:9]() |
| **Cache & Job Queue** | redis | ~> 5.4 | [Gemfile:10]() |
| **Background Job Processing**| Sidekiq | Sidekiq + sidekiq-cron + unique-jobs | [Gemfile:35-37]() |
| **Web Server** | Puma | >= 7.2.1 | [Gemfile:13]() |
| **State Machines** | AASM | 5.5.1 | [Gemfile:101](), [Gemfile.lock:5]() |

### Frontend Stack

| Component | Technology | Key Files |
|---|---|---|
| Hotwire (Turbo) | turbo-rails | [Gemfile:24]() |
| Hotwire (Stimulus) | stimulus-rails | [Gemfile:23]() |
| CSS Framework | Tailwind CSS | [Gemfile:19]() |
| Component System | ViewComponent | [Gemfile:25]() |
| Asset Pipeline | Propshaft | [Gemfile:18]() |
| Icons | Lucide-rails | [Gemfile:20]() |

### Security & Authentication

| Component | Technology | Key Files |
|---|---|---|
| Authorization | Pundit | [Gemfile:69]() |
| OAuth 2.0 Provider | Doorkeeper | [Gemfile:66]() |
| Password Hashing | BCrypt | [Gemfile:60]() |
| MFA (TOTP and WebAuthn)| ROTP, WebAuthn | [Gemfile:85-87]() |
| Rate Limiting | Rack Attack | [Gemfile:67]() |
| SSO Providers | OmniAuth (Google, GitHub, SAML, OIDC) | [Gemfile:93-98]() |

Sources: [Gemfile:1-110](), [Gemfile.lock:1-100]()

## Core Domain Model

The core domain model implements a family-centric multi-tenant system with polymorphic account and ledger entry patterns.

**Entity Relationship Diagram**

```mermaid
erDiagram
    "Family" ||--o{ "User" : "has_many"
    "Family" ||--o{ "Account" : "has_many"
    "Family" ||--o{ "Category" : "has_many"
    "Family" ||--o{ "Goal" : "has_many"
    "Family" ||--o{ "Import" : "has_many"

    "Account" ||--o{ "Entry" : "has_many"
    "Account" ||--o{ "Holding" : "has_many"
    "Account" ||--o{ "AccountProvider" : "has_many"

    "Entry" ||--|| "Entryable" : "polymorphic"
    "Entry" }o--|| "Account" : "belongs_to"

    "Entryable" {
        Transaction Transaction
        Trade Trade
        Valuation Valuation
    }

    "Account" ||--|| "Accountable" : "polymorphic"
    "Accountable" {
        Depository Depository
        Investment Investment
        CreditCard CreditCard
        Loan Loan
    }
```

### Architectural Patterns

1.  **Family-Scoped Multi-Tenancy:** The `Family` model is the root entity organizing all user and financial data [app/models/family.rb:31-54]().
2.  **Polymorphic Entry System:** The `Entry` model records ledger items pointing polymorphically to `entryable` objects such as `Transaction`, `Trade`, or `Valuation` [db/schema.rb:233-248]().
3.  **Account Type Polymorphism:** The `Account` model uses a `delegated_type` for `accountable` to handle different financial instrument types [app/models/account.rb:98-140]().
4.  **AI Integration:** Built-in assistant uses `ruby-openai` and `anthropic` to communicate with LLMs [Gemfile:105-106]().

Sources: [app/models/family.rb:1-54](), [app/models/account.rb:1-164](), [db/schema.rb:13-150](), [Gemfile:105-108]()

## Deployment Options

Sure can be deployed flexibly for self-hosting or managed service operations:

### 1. Docker Compose (Self-Hosting)
Supports a fully self-contained setup comprising Sure Rails web app, PostgreSQL, and Redis services [Dockerfile:1-63]().

### 2. Kubernetes (Helm)
The official Helm chart supports deploying Sure on Kubernetes with optional HA PostgreSQL via CloudNativePG and Redis via Redis Operator.

### 3. One-Click Deployments
Quick deployment supported on PikaPods and Railway [README.md:104-109]().

Sources: [README.md:43-45](), [README.md:104-109](), [Dockerfile:1-63]()

---

This overview serves as a comprehensive introduction to Sure, its origin, technological foundations, and deployment patterns, providing a solid starting point for any engineer engaging with the codebase.

Sources:
- [README.md:20-42]()
- [README.md:25-56]()
- [README.md:73-75]()
- [README.md:104-109]()
- [README.md:115-120]()
- [Gemfile:1-110]()
- [Gemfile.lock:1-100]()
- [Dockerfile:1-63]()
- [app/models/family.rb:1-54]()
- [app/models/account.rb:1-164]()
- [db/schema.rb:13-150]()
- [config/routes.rb:1-255]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.local.example](.env.local.example)
- [.env.test.example](.env.test.example)
- [.github/workflows/pipelock.yml](.github/workflows/pipelock.yml)
- [README.md](README.md)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/controllers/settings/hostings_controller.rb](app/controllers/settings/hostings_controller.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/provider/registry.rb](app/models/provider/registry.rb)
- [app/models/setting.rb](app/models/setting.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/settings/hostings/_openai_settings.html.erb](app/views/settings/hostings/_openai_settings.html.erb)
- [app/views/settings/hostings/show.html.erb](app/views/settings/hostings/show.html.erb)
- [charts/sure/CHANGELOG.md](charts/sure/CHANGELOG.md)
- [charts/sure/README.md](charts/sure/README.md)
- [charts/sure/templates/_env.tpl](charts/sure/templates/_env.tpl)
- [charts/sure/templates/_helpers.tpl](charts/sure/templates/_helpers.tpl)
- [charts/sure/templates/pipelock-configmap.yaml](charts/sure/templates/pipelock-configmap.yaml)
- [charts/sure/templates/pipelock-deployment.yaml](charts/sure/templates/pipelock-deployment.yaml)
- [charts/sure/values.yaml](charts/sure/values.yaml)
- [compose.example.ai.yml](compose.example.ai.yml)
- [compose.example.yml](compose.example.yml)
- [config/application.rb](config/application.rb)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/locales/views/settings/hostings/en.yml](config/locales/views/settings/hostings/en.yml)
- [config/storage.yml](config/storage.yml)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [docs/hosting/ai.md](docs/hosting/ai.md)
- [docs/hosting/docker.md](docs/hosting/docker.md)
- [docs/hosting/hetzner.md](docs/hosting/hetzner.md)
- [docs/hosting/mcp.md](docs/hosting/mcp.md)
- [docs/hosting/pipelock.md](docs/hosting/pipelock.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [pipelock.example.yaml](pipelock.example.yaml)
- [test/controllers/settings/hostings_controller_test.rb](test/controllers/settings/hostings_controller_test.rb)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/snaptrade_item_oauth_test.rb](test/models/snaptrade_item_oauth_test.rb)
- [test/models/trend_test.rb](test/models/trend_test.rb)
- [test/system/settings_test.rb](test/system/settings_test.rb)

</details>



This document provides an overview of deployment options for the Sure personal finance application and guides you through selecting and preparing for your first deployment. It covers prerequisites, deployment architecture choices, and the initial setup workflow.

For detailed step-by-step instructions on specific deployment methods, see the corresponding child pages:
- Docker Compose deployment: [Docker Compose Deployment](#2.1)
- Kubernetes/Helm deployment: [Kubernetes/Helm Deployment](#2.2)
- Initial configuration and first user setup: [Initial Configuration & First Login](#2.3)

For local development setup (contributing to the codebase), see [Local Development Setup](#10.1).

---

## Deployment Options Overview

Sure is a Rails application designed to be containerized and portable. It runs on Ruby 3.4 as specified in the repository configuration [.ruby-version:1-1](). The application is versioned using a semver system [config/initializers/version.rb:19-20]().

### Available Deployment Methods

| Method | Best For | Complexity | High Availability Support |
|---|---|---|---|
| **Docker Compose** | Simple self-hosting on a single server (VPS) | Low | No |
| **Kubernetes/Helm** | Production clusters, scaling, and high availability | Medium-High | Yes |
| **Development** | Contributing, local testing, or PR previews | Low | No |

### Deployment Method Decision Flow

"Natural Language Space" to "Code Entity Space" Mapping:

- **Hetzner Cloud**: A common VPS target for Docker-based deployments [docs/hosting/hetzner.md:1-3]().
- **Docker Compose**: Uses the sample `compose.yml` derived from `compose.example.yml` [docs/hosting/docker.md:41-43]().
- **Helm**: Refers to the official Kubernetes chart in `charts/sure` [charts/sure/values.yaml:1-5]().

```mermaid
graph TD
    Start["Choose Deployment Method"]

    EvalOrProd{"Evaluation or Production?"}
    SelfHostOrManaged{"Self-host or Managed?"}
    K8sAvailable{"Have Kubernetes cluster?"}
    HARequired{"Need High Availability?"}

    Start --> EvalOrProd

    EvalOrProd -->|"Evaluation"| SelfHostOrManaged
    EvalOrProd -->|"Production"| K8sAvailable

    SelfHostOrManaged -->|"Managed"| OneClick["Managed Hosting<br/>(Railway, PikaPods)"]
    SelfHostOrManaged -->|"Self-host"| Docker["Docker Compose<br/>Simple VPS/Hetzner"]

    K8sAvailable -->|"Yes"| HARequired
    K8sAvailable -->|"No, but willing to set up"| Helm["Kubernetes/Helm<br/>Full production stack"]
    K8sAvailable -->|"No, keep simple"| DockerProd["Docker Compose<br/>Production mode"]

    HARequired -->|"Yes"| Helm
    HARequired -->|"No"| DockerProd
```

**Sources:** [docs/hosting/docker.md:1-4](), [docs/hosting/hetzner.md:1-12](), [charts/sure/values.yaml:1-5](), [README.md:106-114]()

---

## Prerequisites

### System Requirements

The Sure application is built on a modern containerized stack:

- **PostgreSQL 16** — Primary relational database [README.md:76-76]().
- **Redis 5.4+** — Required for `Sidekiq` background job queues and caching [README.md:77-77]().
- **Docker Engine** — Required for most deployment methods [docs/hosting/docker.md:9-15]().
- **Memory** — Minimum 4GB RAM recommended for VPS deployments [docs/hosting/hetzner.md:9-9]().

### Essential Environment Variables

At minimum, deploy with these variables to boot the app successfully:

| Variable | Purpose | How to Generate / Notes |
|---|---|---|
| `SECRET_KEY_BASE` | Rails application secret for cookies and encryption | Generate with `openssl rand -hex 64` [docs/hosting/docker.md:73-77]() |
| `POSTGRES_PASSWORD` | Database password access | User-defined string [.env.example:135-135]() |
| `BINDING` | Server bind address | Use `0.0.0.0` for Docker or `::` for IPv6 [docs/hosting/docker.md:142-143]() |

**Sources:** [docs/hosting/docker.md:69-97](), [charts/sure/values.yaml:37-37](), [.env.example:10-18]()

---

## Deployment Architecture Components

### Application Mode Configuration

Sure's behavior is influenced by its environment. The `SELF_HOSTED` environment variable, typically set to `true`, enables self-hosting features [charts/sure/values.yaml:53-53](). The `ONBOARDING_STATE` variable controls user signup, with options like `open`, `closed`, or `invite_only` [charts/sure/values.yaml:54-54]().

### Core Service Dependencies

The application architecture separates the web interface from background processing:

- **Web server (`web`)**: The Rails application server (Puma) [.env.example:117-117]().
- **Background worker (`worker`)**: `Sidekiq` processes background tasks like sync jobs [config/environments/production.rb:113-113]().
- **High Availability**: Helm deployments support `RedisOperator` and `CloudNativePG` for resilient data layers [charts/sure/values.yaml:72-79]().
- **AI Security**: The optional `Pipelock` proxy provides security scanning for LLM interactions [docs/hosting/ai.md:23-23]() [.github/workflows/pipelock.yml:32-35]().

"Natural Language Space" to "Code Entity Space" Mapping:

- **Web Server**: The Puma web server processes HTTP requests [config/environments/production.rb:49-49]().
- **Background Worker**: Managed via the `sidekiq` queue adapter [config/environments/production.rb:113-113]().
- **Database**: PostgreSQL configuration managed via `DB_HOST` and `POSTGRES_USER` [.env.example:133-136]().

```mermaid
graph TD
    subgraph "Sure_Application_Stack"
        Web["Web_Server<br/>(Rails/Puma)"]
        Worker["Background_Worker<br/>(Sidekiq)"]
    end

    subgraph "Data_Stores"
        PG["PostgreSQL_DB<br/>(CloudNativePG)"]
        RedisStore["Redis_Queue<br/>(RedisOperator)"]
    end

    subgraph "AI_Layer"
        Pipelock["Pipelock_Proxy<br/>(Security Scanning)"]
    end

    Web --> PG
    Web --> RedisStore
    Worker --> PG
    Worker --> RedisStore
    
    Web -.-> Pipelock
```

**Sources:** [charts/sure/values.yaml:72-81](), [charts/sure/values.yaml:53-54](), [config/environments/production.rb:112-114](), [docs/hosting/ai.md:18-24]()

---

## Deployment Workflow

### Standard Deployment Sequence

During startup, the system ensures data stores are ready. Deployment tools pull the official image and start the app [docs/hosting/docker.md:164-170]().

```mermaid
sequenceDiagram
    participant User
    participant Deployment as "Docker/Helm"
    participant DB as "PostgreSQL"
    participant Redis as "Redis"
    participant App as "Sure Web/Worker"

    User->>Deployment: Start Containers
    Deployment->>DB: Initialize DB Connection
    Deployment->>Redis: Initialize REDIS_URL
    
    Note over App: rails db:migrate
    
    Deployment->>App: Start Rails/Sidekiq
    App->>User: Serve login page
```

**Sources:** [docs/hosting/docker.md:162-175](), [.env.example:133-141]()

---

## Health Checks and Verification

### Application Connectivity

Container services rely on environment variables to locate dependencies. The app uses `REDIS_URL` for the cache store and job queue [config/environments/production.rb:72-74]().

### Security Configuration

When running in production, ensure the following are configured:

| Variable | Purpose | Notes |
|---|---|---|
| `RAILS_ASSUME_SSL` | Trust proxy SSL headers | Set `true` if behind Nginx/Certbot [config/environments/production.rb:49-49]() |
| `WEBAUTHN_RP_ID` | MFA Domain | Required for `WebAuthn` passkey support [docs/hosting/docker.md:119-123]() |
| `OPENAI_ACCESS_TOKEN` | AI Features | Configurable via environment or UI settings [app/models/setting.rb:9-9]() |
| `SECRET_KEY_BASE` | App Security | Main secret for session encryption [.env.example:18-18]() |

**Sources:** [docs/hosting/docker.md:98-123](), [app/models/setting.rb:8-16](), [docs/hosting/ai.md:1-50]()

---

## Next Steps

1. **Perform Deployment**: Follow [Docker Compose Deployment](#2.1) for a standard setup or [Kubernetes/Helm Deployment](#2.2) for cluster environments.
2. **Initial Setup**: Once the app is running, visit the domain to create the first admin account as described in [Initial Configuration & First Login](#2.3).
3. **AI Configuration**: If using AI features, refer to the LLM Configuration Guide for `Anthropic` or `OpenAI` setup [docs/hosting/ai.md:110-160]().
4. **Demo Data**: For testing purposes, you can load realistic sample data using the demo generator [app/models/demo/generator.rb:87-98]().

---

**Sources:**
- [docs/hosting/docker.md:1-175]()
- [docs/hosting/hetzner.md:1-272]()
- [charts/sure/values.yaml:1-180]()
- [README.md:1-124]()
- [docs/hosting/ai.md:1-170]()
- [app/models/setting.rb:1-155]()
- [config/environments/production.rb:1-114]()

---

# Page: Docker Compose Deployment

# Docker Compose Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/.bashrc](.devcontainer/.bashrc)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.github/workflows/pipelock.yml](.github/workflows/pipelock.yml)
- [.ruby-version](.ruby-version)
- [Dockerfile](Dockerfile)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [Procfile.dev](Procfile.dev)
- [app/jobs/destroy_job.rb](app/jobs/destroy_job.rb)
- [app/jobs/import_job.rb](app/jobs/import_job.rb)
- [app/jobs/sync_job.rb](app/jobs/sync_job.rb)
- [app/jobs/user_purge_job.rb](app/jobs/user_purge_job.rb)
- [bin/docker-entrypoint](bin/docker-entrypoint)
- [charts/sure/CHANGELOG.md](charts/sure/CHANGELOG.md)
- [charts/sure/README.md](charts/sure/README.md)
- [charts/sure/templates/_env.tpl](charts/sure/templates/_env.tpl)
- [charts/sure/templates/_helpers.tpl](charts/sure/templates/_helpers.tpl)
- [charts/sure/templates/pipelock-configmap.yaml](charts/sure/templates/pipelock-configmap.yaml)
- [charts/sure/templates/pipelock-deployment.yaml](charts/sure/templates/pipelock-deployment.yaml)
- [charts/sure/values.yaml](charts/sure/values.yaml)
- [compose.example.ai.yml](compose.example.ai.yml)
- [compose.example.yml](compose.example.yml)
- [config/database.yml](config/database.yml)
- [config/initializers/codespaces.rb](config/initializers/codespaces.rb)
- [config/puma.rb](config/puma.rb)
- [docs/hosting/ai.md](docs/hosting/ai.md)
- [docs/hosting/docker.md](docs/hosting/docker.md)
- [docs/hosting/hetzner.md](docs/hosting/hetzner.md)
- [docs/hosting/mcp.md](docs/hosting/mcp.md)
- [docs/hosting/pipelock.md](docs/hosting/pipelock.md)
- [pipelock.example.yaml](pipelock.example.yaml)
- [test/models/provider/plaid_test.rb](test/models/provider/plaid_test.rb)

</details>



## Purpose and Scope

This document provides instructions for deploying the Sure personal finance application using Docker Compose. This deployment method is the recommended path for simple self-hosting, local development, and testing on a single host. It utilizes a multi-container architecture to isolate the Rails application server, background job processing, and data persistence layers for robustness and ease of management [docs/hosting/docker.md:1-4]().

For advanced deployment scenarios such as Kubernetes with Helm, see **2.2. Kubernetes/Helm Deployment**. For initial post-deployment configuration and user setup, see **2.3. Initial Configuration & First Login**.

---

## Architecture Overview

The Sure application requires multiple cooperating services. The standard Docker Compose deployment uses the configuration defined in the project's `Dockerfile` and example compose files, isolating the following services:

| Service | Role | Image/Base |
|---|---|---|
| **web** | Rails application server running Puma | `ghcr.io/we-promise/sure:stable` [compose.example.yml:77]() |
| **worker**| Background job processor via Sidekiq | `ghcr.io/we-promise/sure:stable` [compose.example.yml:102-103]() |
| **db** | PostgreSQL database storage | `postgres:16` [compose.example.yml:121]() |
| **redis**| Redis server for caching and job queues | `redis:latest` [compose.example.yml:157]() |
| **backup**| (Optional) Automated daily database backups | `prodrigestivill/postgres-backup-local` [compose.example.yml:138]() |

### Key Points

- The **web** service runs the Rails app and listens on port 3000 by default, serving HTTP requests [compose.example.yml:81](). The container uses a non-root user `rails` (UID 1000) for security [Dockerfile:50-52]().
- The **worker** service runs Sidekiq to process asynchronous jobs such as data synchronization, imports, and AI insights generation [compose.example.yml:103]().
- The **db** service hosts the PostgreSQL database. The application user and database name default to `sure_user` and `sure_production` respectively [compose.example.yml:46-48]().
- The **redis** service provides a shared cache and queue backend. Sidekiq is configured to use Redis via the `REDIS_URL` environment variable [compose.example.yml:58]().

---

### Service Dependencies and Data Flow

The following diagram shows the high-level architecture mapping between Docker services and key code/runtime components:

**Diagram: Docker Compose Runtime Architecture**
```mermaid
graph TD
    subgraph "Public Interface"
        web["web [Service]<br/>(Puma Rails Server)<br/>Port 3000"]
    end

    subgraph "Background Processing"
        worker["worker [Service]<br/>(Sidekiq)<br/>Command: 'bundle exec sidekiq'"]
    end

    subgraph "Data Persistence"
        db[("db [Service]<br/>(PostgreSQL 16)<br/>Port 5432")]
        redis[("redis [Service]<br/>(Redis)<br/>Port 6379")]
        volumes_db[("postgres-data<br/>/var/lib/postgresql/data")]
        volumes_redis[("redis-data<br/>/data")]
        volumes_app[("app-storage<br/>/rails/storage")]
    end
    
    web -->|"DB_HOST (env)"| db
    web -->|"REDIS_URL (env)"| redis
    worker -->|"DB_HOST (env)"| db
    worker -->|"REDIS_URL (env)"| redis
    
    db --> volumes_db
    redis --> volumes_redis
    web --> volumes_app
    worker --> volumes_app
    
    web -.->|"depends_on (healthy)"| db
    web -.->|"depends_on (healthy)"| redis
    worker -.->|"depends_on (healthy)"| db
    worker -.->|"depends_on (healthy)"| redis
```

This defines the runtime deployment and connectivity:

- The Rails server and worker processes use environment variables like `DB_HOST` and `REDIS_URL` to connect to infrastructure [compose.example.yml:56-58]().
- Persistent volumes (`app-storage`, `postgres-data`, `redis-data`) ensure data persists across container restarts [compose.example.yml:169-172]().
- The `backup` service (when enabled via the `backup` profile) performs daily dumps of the `db` service to the host at `/opt/sure-data/backups` [compose.example.yml:136-150]().

**Sources:** [compose.example.yml:1-176](), [docs/hosting/docker.md:3-4](), [Dockerfile:50-52]()

---

## Configuration & Environment Variables

Application behavior is driven by environment variables supplied via a `.env` file.

### Core Required Variables

| Variable | Description | Reference |
|---|---|---|
| `SECRET_KEY_BASE` | Encrypts session cookies and credentials. Must be a strong random hex string. | [docs/hosting/docker.md:71-77](), [compose.example.yml:52]() |
| `POSTGRES_PASSWORD`| Password for the PostgreSQL database user. | [docs/hosting/docker.md:95](), [compose.example.yml:47]() |
| `SELF_HOSTED` | Must be set to `"true"` to enable self-hosting logic. | [compose.example.yml:53]() |

### AI and Advanced Configuration

Sure supports optional AI features and local LLM integration via `compose.example.ai.yml` [compose.example.ai.yml:1-4]().

| Variable | Description |
|---|---|
| `RAILS_ASSUME_SSL` | Set to `"true"` if running behind an HTTPS reverse proxy. [docs/hosting/docker.md:111](), [compose.example.yml:55]() |
| `BINDING` | Address where the Rails app listens. Set to `::` for IPv6 dual-stack. [docs/hosting/docker.md:129-143]() |
| `OPENAI_ACCESS_TOKEN` | Enables AI features (chat, rules, categorization). [docs/hosting/ai.md:38-46]() |
| `HTTPS_PROXY` | Route outbound AI traffic through Pipelock (e.g., `http://pipelock:8888`). [compose.example.ai.yml:88]() |
| `VECTOR_STORE_PROVIDER`| Set to `pgvector` to keep embeddings local in PostgreSQL. [compose.example.ai.yml:115]() |
| `WEBAUTHN_RP_ID` | Domain for WebAuthn/passkey MFA. [docs/hosting/docker.md:119]() |

**Sources:** [docs/hosting/docker.md:63-123](), [compose.example.yml:45-65](), [compose.example.ai.yml:71-130](), [docs/hosting/ai.md:38-46]()

---

## Deployment Process

### Step 1: Preparation

Create a directory for your deployment and download the Docker Compose configuration [docs/hosting/docker.md:24-43]():

```bash
mkdir -p ~/docker-apps/sure
cd ~/docker-apps/sure
curl -o compose.yml https://raw.githubusercontent.com/we-promise/sure/main/compose.example.yml
```

### Step 2: Configure Environment

Generate a strong secret key for `SECRET_KEY_BASE` [docs/hosting/docker.md:71-85]():

```bash
openssl rand -hex 64
```

Create a `.env` file by downloading the template and updating the `SECRET_KEY_BASE` and `POSTGRES_PASSWORD` [docs/hosting/docker.md:66-96]():

```bash
curl -o .env https://raw.githubusercontent.com/we-promise/sure/main/.env.example
```

### Step 3: Start Services

Launch the app:

```bash
docker compose up -d
```

Access the app at `http://localhost:3000`. If you need to populate the database with test data, you can use the demo rake task [docs/hosting/docker.md:175]().

**Sources:** [docs/hosting/docker.md:24-175](), [compose.example.yml:76-81]()

---

## Infrastructure and Runtime Details

The following diagram bridges the natural language system components with their respective code entities and configuration:

**Diagram: System-to-Code Entity Mapping**
```mermaid
graph TD
    subgraph "Sure Container (Code Entities)"
        puma["Puma Server [config/puma.rb]"]
        sidekiq["Sidekiq Worker [compose.example.yml:103]"]
        db_config["ActiveRecord DB Config [config/database.yml]"]
    end

    subgraph "Infrastructure & Environment"
        env_openai["OPENAI_ACCESS_TOKEN [compose.example.yml]"]
        env_ssl["RAILS_ASSUME_SSL [docs/hosting/docker.md]"]
        env_db["DB_HOST / POSTGRES_DB [config/database.yml]"]
    end

    sidekiq -->|"Uses"| env_openai
    puma -->|"Uses"| env_ssl
    db_config -->|"Reads"| env_db
```

### Notes:

- **Database Configuration:** The application uses `config/database.yml` to resolve connection details from environment variables like `DB_HOST`, `DB_PORT`, and `POSTGRES_USER` [config/database.yml:5-8]().
- **SSL Termination:** When `RAILS_ASSUME_SSL` is true, the application handles secure cookie headers correctly when behind a reverse proxy [docs/hosting/docker.md:111]().
- **AI Security:** For deployments requiring high security, `compose.example.ai.yml` includes the `pipelock` service, which acts as a forward proxy for outbound AI requests to detect prompt injection and DLP leaks [compose.example.ai.yml:11-22, 134-135]().
- **AI Pipelines:** The app separates conversational chat from background categorization. Both rely on `OPENAI_ACCESS_TOKEN` for structured JSON function calling [docs/hosting/ai.md:25-36]().

**Sources:** [config/database.yml:1-20](), [compose.example.ai.yml:1-154](), [docs/hosting/ai.md:25-36](), [docs/hosting/docker.md:111]()

---

## Troubleshooting

### Viewing Logs

To monitor the Rails server or Sidekiq logs [docs/hosting/docker.md:170]():

```bash
docker compose logs -f web
docker compose logs -f worker
```

### Common Issues

- **IPv6 Connectivity:** If external syncs (like Yahoo Finance) fail due to DNS resolving to IPv6 addresses that the container cannot route, use the `extra_hosts` or custom `dns` settings in `compose.yml` to force IPv4 [compose.example.yml:29-42]().
- **Health Checks:** The `compose.yml` file includes health checks for `db` and `redis` to ensure the `web` and `worker` services only start once dependencies are ready [compose.example.yml:127-131, 161-165]().
- **Production Build:** The `Dockerfile` uses a multi-stage build to reduce image size and precompiles assets and bootsnap code for faster boot times [Dockerfile:24, 41-44]().

**Sources:** [compose.example.yml:29-42, 127-165](), [Dockerfile:24-44](), [docs/hosting/docker.md:170]()

---

# Page: Kubernetes/Helm Deployment

# Kubernetes/Helm Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/chart-ci.yml](.github/workflows/chart-ci.yml)
- [.github/workflows/chart-release.yml](.github/workflows/chart-release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/flutter-build.yml](.github/workflows/flutter-build.yml)
- [.github/workflows/google-play-upload.yml](.github/workflows/google-play-upload.yml)
- [.github/workflows/helm-publish.yml](.github/workflows/helm-publish.yml)
- [.github/workflows/ios-testflight.yml](.github/workflows/ios-testflight.yml)
- [.github/workflows/llm-evals.yml](.github/workflows/llm-evals.yml)
- [.github/workflows/mobile-build.yml](.github/workflows/mobile-build.yml)
- [.github/workflows/mobile-release.yml](.github/workflows/mobile-release.yml)
- [.github/workflows/pipelock.yml](.github/workflows/pipelock.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.sure-version](.sure-version)
- [app/views/users/_user_menu.html.erb](app/views/users/_user_menu.html.erb)
- [charts/sure/CHANGELOG.md](charts/sure/CHANGELOG.md)
- [charts/sure/Chart.yaml](charts/sure/Chart.yaml)
- [charts/sure/README.md](charts/sure/README.md)
- [charts/sure/templates/_env.tpl](charts/sure/templates/_env.tpl)
- [charts/sure/templates/_helpers.tpl](charts/sure/templates/_helpers.tpl)
- [charts/sure/templates/cnpg-cluster.yaml](charts/sure/templates/cnpg-cluster.yaml)
- [charts/sure/templates/pipelock-configmap.yaml](charts/sure/templates/pipelock-configmap.yaml)
- [charts/sure/templates/pipelock-deployment.yaml](charts/sure/templates/pipelock-deployment.yaml)
- [charts/sure/templates/redis-operator-replication.yaml](charts/sure/templates/redis-operator-replication.yaml)
- [charts/sure/templates/redis-operator-sentinel.yaml](charts/sure/templates/redis-operator-sentinel.yaml)
- [charts/sure/tests/cnpg-backup_test.yaml](charts/sure/tests/cnpg-backup_test.yaml)
- [charts/sure/tests/cnpg-plugins_test.yaml](charts/sure/tests/cnpg-plugins_test.yaml)
- [charts/sure/values.yaml](charts/sure/values.yaml)
- [compose.example.ai.yml](compose.example.ai.yml)
- [compose.example.yml](compose.example.yml)
- [config/initializers/version.rb](config/initializers/version.rb)
- [db/migrate/20240206031739_replace_money_field.rb](db/migrate/20240206031739_replace_money_field.rb)
- [db/migrate/20240209174912_redo_money_storage.rb](db/migrate/20240209174912_redo_money_storage.rb)
- [docs/hosting/ai.md](docs/hosting/ai.md)
- [docs/hosting/docker.md](docs/hosting/docker.md)
- [docs/hosting/hetzner.md](docs/hosting/hetzner.md)
- [docs/hosting/mcp.md](docs/hosting/mcp.md)
- [docs/hosting/pipelock.md](docs/hosting/pipelock.md)
- [mobile/assets/icon/app_icon.png](mobile/assets/icon/app_icon.png)
- [pipelock.example.yaml](pipelock.example.yaml)

</details>



## Purpose and Scope

This document provides a comprehensive technical guide for deploying the Sure personal finance application on Kubernetes using the official Helm chart located in `charts/sure/`. The chart orchestrates the deployment of the Sure web application (Rails + Puma), the Sidekiq worker process, and optionally manages in-cluster PostgreSQL via CloudNativePG, Redis via the OT Redis Operator, and the Pipelock AI agent security proxy.

This deployment approach supports a range of Kubernetes environments, from minimal single-node clusters (e.g., k3s) to multi-node, highly available setups.

**Sources:**
[charts/sure/Chart.yaml:1-6](), [charts/sure/values.yaml:1-5]()

---

## Chart Overview

The Sure Helm chart is declared in [charts/sure/Chart.yaml]() with semantic versioning that tracks the Sure application version. The current version is `0.7.4-alpha.10`.

| Property | Value | Description |
|:---|:---|:---|
| API Version | `v2` | Helm 3 chart format |
| App Version | `0.7.4-alpha.10` | Sure app version from `.sure-version` |
| Minimum Kubernetes | `>=1.25.0-0` | Verified supported Kubernetes version |

### Dependencies

The chart supports turnkey deployment with these optional subcharts:

```yaml
dependencies:
  - name: cloudnative-pg          # PostgreSQL operator for HA database
    repository: "https://cloudnative-pg.github.io/charts"
    version: "~0.27"
    condition: cnpg.enabled
  - name: redis-operator          # OT-CONTAINER-KIT Redis Operator for Redis HA
    alias: redisOperator
    repository: "https://ot-container-kit.github.io/helm-charts"
    version: "~0.23.0"
    condition: redisOperator.enabled
```

These dependencies facilitate managing database and caching layers entirely within the Kubernetes cluster, simplifying self-hosted deployment.

**Sources:**
[charts/sure/Chart.yaml:25-34](), [.sure-version:1](), [charts/sure/Chart.yaml:5-6]()

---

## Deployment Architecture

### Resource Topology

This diagram maps the Helm release artifacts and Kubernetes primitives rendered by the chart.

```mermaid
graph TB
    subgraph "Sure_Helm_Chart_[charts/sure/]"
        HR["HelmRelease"]
        W["Deployment:sure-web"]
        WK["Deployment:sure-worker"]
        MIG["Job:sure-migrate"]
        HR --> W
        HR --> WK
        HR --> MIG
    end

    subgraph "Security_Layer_[Pipelock]"
        P_DEP["Deployment:sure-pipelock"]
        P_SVC["Service:sure-pipelock"]
        CM["ConfigMap:sure-pipelock"]
        P_DEP --> P_SVC
        CM -.-> P_DEP
    end

    subgraph "Data_Layer_[Operators]"
        PG_CL["Cluster:sure-db"]
        PG_POD["Pod:Postgres"]
        RD_REP["RedisReplication:sure-redis"]
        RD_POD["Pod:Redis"]
        RD_SENT["RedisSentinel:sure-redis (optional HA)"]
        SENT_POD["Pod:Sentinel"]
        PG_CL -- "Managed_by_CNPG" --> PG_POD
        RD_REP -- "Managed_by_OT_Operator" --> RD_POD
        RD_SENT -- "Optional_HA" --> SENT_POD
    end

    W -.-> P_SVC
    WK -.-> P_SVC

    W -.-> PG_CL
    W -.-> RD_REP
```

This shows:

- The web and worker Deployments managed by Helm.
- The migration Job that runs pre-deploy database migrations.
- The Pipelock AI security proxy component.
- PostgreSQL managed by the CloudNativePG operator.
- Redis instances managed by the Redis Operator with optional Sentinel for HA.

**Sources:**
[charts/sure/values.yaml:76-81](), [charts/sure/templates/pipelock-deployment.yaml:1-20]()

---

## Core Components

### PostgreSQL via CloudNativePG (CNPG)

The chart optionally deploys a PostgreSQL cluster using the CloudNativePG operator with the following features:

- A `Cluster` Custom Resource manages the DB cluster lifecycle [charts/sure/values.yaml:78-80]().
- Supports HA by increasing `cluster.instances` (set to 3+ for HA) and synchronous replication with `minSyncReplicas` [charts/sure/values.yaml:81-153]().
- Backup strategies supported out-of-the-box, including volume snapshots and Barman object storage methods. If a `backup.volumeSnapshot` block is provided, the chart infers the backup method automatically [charts/sure/values.yaml:85-111]().
- Plugin support, for example enabling WAL archiving through the `barman-cloud` plugin [charts/sure/values.yaml:122-140]().
- Securely injects DB credentials and names via Secrets; the default app user and DB are both named "sure" [charts/sure/values.yaml:142-143]().

This enables Kubernetes-native management of the database backend optimized for cloud-native environments.

**Sources:**
[charts/sure/values.yaml:72-152]()

### Redis via OT Redis Operator

Redis is deployed through the OT Redis Operator with configuration options:

- **Replication Mode:** Default master-replica mode, sufficient for most setups [charts/sure/values.yaml:174]().
- **Sentinel Mode:** Advanced HA failover enabled by setting `redisOperator.mode=sentinel` and `redisOperator.sentinel.enabled=true`; renders a RedisSentinel CR and related pods [charts/sure/values.yaml:175-179]().
- Sidekiq integration auto-configures Redis Sentinel environment variables (`REDIS_SENTINEL_HOSTS` and `REDIS_SENTINEL_MASTER`) when Sentinel is enabled. Sentinel master group defaults to `mymaster` [charts/sure/values.yaml:180]().

This arrangement supports HA Redis deployments to ensure robust Sidekiq job queue and cache operations.

**Sources:**
[charts/sure/values.yaml:163-182](), [charts/sure/templates/redis-operator-sentinel.yaml:1-10]()

---

## Security & Pipelock AI Agent Proxy

Pipelock acts as an AI-focused security proxy-layer for both outbound LLM API calls and inbound Model Context Protocol (MCP) traffic from external AI assistants. It protects against secret exfiltration, prompt injection, and tool poisoning.

### Implementation Details

- **Forward Proxy (Port 8888):** Proxies outbound HTTPS requests from Faraday-based clients (like `ruby-openai` library), scanning request bodies and server responses for security threats [compose.example.ai.yml:85-90]().
- **MCP Reverse Proxy (Port 8889):** Serves inbound MCP API calls from external AI agents, scanning requests/responses for prompt injections, tool poisoning, and session binding violations before proxying to the Sure web service at `/mcp` [compose.example.ai.yml:80-84](), [compose.example.ai.yml:122-131]().
- **Flight Recorder:** Signed, hash-chained action receipts that provide a verifiable audit trail of proxied decisions. Requires a writable evidence directory and an Ed25519 signing key [compose.example.ai.yml:142-149]().
- **Configuration:** The proxy behavior is configured using a `pipelock.yaml` file injected through a Kubernetes ConfigMap. The version 3.4.0 is currently used [compose.example.ai.yml:134-141]().

### AI Security Data Flow

```mermaid
graph LR
    subgraph "Sure_Web_[Container:sure-web]"
        Faraday["Faraday_Client 🡒 HTTPS_PROXY:8888"]
    end

    subgraph "Pipelock_[Deployment:sure-pipelock]"
        Forward["Forward Proxy (Port 8888)"]
        MCP_Reverse["MCP Reverse Proxy (Port 8889)"]
        OpenAI["OpenAI API"]
        SureWeb["Sure Web /mcp endpoint (Port 3000)"]

        Faraday --> Forward
        Forward --> OpenAI
        ExternalAgent["External AI Agent 🡒 MCP:8889"] --> MCP_Reverse
        MCP_Reverse --> SureWeb
    end

    style Faraday stroke-dasharray: 5 5
    style ExternalAgent stroke-dasharray: 5 5
```

This diagram highlights how outbound LLM requests and inbound AI agent traffic route through Pipelock for inspection before reaching their destinations.

**Sources:**
[compose.example.ai.yml:85-90](), [compose.example.ai.yml:134-149](), [.github/workflows/pipelock.yml:32-35]()

---

## Environment Variable Injection and Configuration

The Helm templates utilize shared logic to inject environment variables consistently across pods.

Key injected environment variables include:

| Env Variable | Purpose / Source |
|:---|:---|
| `RAILS_ENV` | Deployment environment (default `production`) [charts/sure/values.yaml:19-20]() |
| `SECRET_KEY_BASE` | Rails secret key, from Secret or values file [charts/sure/values.yaml:31-37]() |
| `ACTIVE_RECORD_ENCRYPTION_PRIMARY_KEY` | Keys for Active Record encryption [charts/sure/values.yaml:38-41]() |
| `HTTPS_PROXY`, `HTTP_PROXY`, `NO_PROXY` | Injected to route outbound AI calls through Pipelock [compose.example.ai.yml:85-91]() |
| `EXTERNAL_ASSISTANT_*` | Configuration for delegating chat to external AI assistant [charts/sure/values.yaml:59-70]() |
| `BUILD_COMMIT_SHA` | Injected in production to track the current commit [config/initializers/version.rb:7-15]() |

Additional non-sensitive Rails app settings and custom environment variables can be injected using `rails.extraEnv` and `rails.extraEnvVars` entries [charts/sure/values.yaml:21-24]().

**Sources:**
[charts/sure/values.yaml:19-70](), [config/initializers/version.rb:1-25](), [compose.example.ai.yml:71-131]()

---

## Operational Features & Deployment Considerations

### Database Migrations

- Migrations (`rails db:migrate`) are executed as a Kubernetes Job managed by Helm hooks. This ensures migrations complete successfully before the app starts receiving traffic. The CI pipeline validates these deployment contracts [ .github/workflows/pipelock.yml:58-94]().

### External AI Assistant Integration

- The chart supports delegating the AI chat assistant functionality to an external remote agent accessible via MCP. Relevant configuration options (`EXTERNAL_ASSISTANT_URL`, `agentId`, and session keys) are rendered as environment variables for the Sure web and worker pods [charts/sure/values.yaml:59-70]().
- Pipelock is mandatory for external assistants unless explicitly overridden via `pipelock.requireForExternalAssistant=false` [ .github/workflows/pipelock.yml:101-122]().

### Security Best Practices

- Secrets should be managed externally or through Kubernetes Secrets; embedded secret management within `rails.secret` values is recommended for testing only [charts/sure/values.yaml:31-35]().
- Pipelock scan logic is used in CI (`.github/workflows/pipelock.yml`) to ensure secrets are not committed to the repository and that deployment configurations are valid [ .github/workflows/pipelock.yml:1-122]().

**Sources:**
[charts/sure/values.yaml:31-35](), [.github/workflows/pipelock.yml:1-121]()

---

# Summary Diagram: Sure Helm Deployment Components to Code Entities

```mermaid
graph LR
    subgraph "Sure_App Code Components"
        WebPod["Pod: sure-web"] -->|Runs| RailsServer["Rails Server (app/controllers, services)"]
        WorkerPod["Pod: sure-worker"] -->|Runs| SidekiqProcess["Sidekiq Worker (job processing)"]
        MigrateJob["Job: sure-migrate"] -->|Executes| MigrateTask["db:migrate (lib/tasks/db.rake)"]
    end

    subgraph "Kubernetes Resources via Helm Chart"
        WebDep["Deployment: sure-web"] --> WebPod
        WorkDep["Deployment: sure-worker"] --> WorkerPod
        MigrateJobCr["Job: sure-migrate"] --> MigrateJob
        PipelockDep["Deployment: sure-pipelock"] -.-> PipelockPod["Pod: Pipelock Proxy"]
        PgCluster["Cluster: sure-db"] --> Postgres["PostgreSQL Pods (CloudNativePG)"]
        RedisRep["RedisReplication: sure-redis"] --> RedisPods["Redis Pods (Redis Operator)"]
        RedisSent["RedisSentinel: sure-redis (optional)"] --> SentinelPods["Sentinel Pods"]
    end

    WebPod -.->|env: DATABASE_URL| PgCluster
    WebPod -.->|env: REDIS_URL| RedisRep
    SidekiqEnv["Sidekiq Pods"] -.->|env: REDIS_URL| RedisRep
    WebPod -.->|env: HTTPS_PROXY| PipelockPod
    WorkerPod -.->|env: HTTPS_PROXY| PipelockPod
```

This diagram bridges the natural deployment elements (pods, jobs, and database/clustering) with encapsulated code components running inside pods.

---

This completes the detailed technical guide for deploying Sure on Kubernetes using the Helm chart with its integrated CloudNativePG Postgres cluster, OT Redis Operator for caching, and Pipelock AI security proxy.

**Sources:**
[charts/sure/Chart.yaml:1-34](), [charts/sure/values.yaml:1-200](), [config/initializers/version.rb:1-25](), [compose.example.ai.yml:1-150](), [.github/workflows/pipelock.yml:1-121]()

---

# Page: Initial Configuration & First Login

# Initial Configuration & First Login

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.local.example](.env.local.example)
- [.env.test.example](.env.test.example)
- [app/controllers/concerns/localize.rb](app/controllers/concerns/localize.rb)
- [app/controllers/concerns/onboardable.rb](app/controllers/concerns/onboardable.rb)
- [app/controllers/onboardings_controller.rb](app/controllers/onboardings_controller.rb)
- [app/controllers/settings/hostings_controller.rb](app/controllers/settings/hostings_controller.rb)
- [app/controllers/settings/payments_controller.rb](app/controllers/settings/payments_controller.rb)
- [app/controllers/subscriptions_controller.rb](app/controllers/subscriptions_controller.rb)
- [app/javascript/controllers/onboarding_controller.js](app/javascript/controllers/onboarding_controller.js)
- [app/models/family/subscribeable.rb](app/models/family/subscribeable.rb)
- [app/models/provider/registry.rb](app/models/provider/registry.rb)
- [app/models/provider/stripe.rb](app/models/provider/stripe.rb)
- [app/models/provider/stripe/subscription_event_processor.rb](app/models/provider/stripe/subscription_event_processor.rb)
- [app/models/setting.rb](app/models/setting.rb)
- [app/models/subscription.rb](app/models/subscription.rb)
- [app/views/onboardings/_onboarding_nav.html.erb](app/views/onboardings/_onboarding_nav.html.erb)
- [app/views/onboardings/goals.html.erb](app/views/onboardings/goals.html.erb)
- [app/views/onboardings/preferences.html.erb](app/views/onboardings/preferences.html.erb)
- [app/views/onboardings/show.html.erb](app/views/onboardings/show.html.erb)
- [app/views/onboardings/trial.html.erb](app/views/onboardings/trial.html.erb)
- [app/views/settings/hostings/_openai_settings.html.erb](app/views/settings/hostings/_openai_settings.html.erb)
- [app/views/settings/hostings/show.html.erb](app/views/settings/hostings/show.html.erb)
- [app/views/settings/payments/show.html.erb](app/views/settings/payments/show.html.erb)
- [app/views/subscriptions/upgrade.html.erb](app/views/subscriptions/upgrade.html.erb)
- [config/locales/views/settings/hostings/en.yml](config/locales/views/settings/hostings/en.yml)
- [db/migrate/20260123000000_add_cancel_at_period_end_to_subscriptions.rb](db/migrate/20260123000000_add_cancel_at_period_end_to_subscriptions.rb)
- [test/controllers/concerns/localize_test.rb](test/controllers/concerns/localize_test.rb)
- [test/controllers/concerns/onboardable_test.rb](test/controllers/concerns/onboardable_test.rb)
- [test/controllers/onboardings_controller_test.rb](test/controllers/onboardings_controller_test.rb)
- [test/controllers/settings/hostings_controller_test.rb](test/controllers/settings/hostings_controller_test.rb)
- [test/controllers/settings/payments_controller_test.rb](test/controllers/settings/payments_controller_test.rb)
- [test/controllers/subscriptions_controller_test.rb](test/controllers/subscriptions_controller_test.rb)
- [test/fixtures/families.yml](test/fixtures/families.yml)
- [test/fixtures/subscriptions.yml](test/fixtures/subscriptions.yml)
- [test/fixtures/users.yml](test/fixtures/users.yml)
- [test/models/family/subscribeable_test.rb](test/models/family/subscribeable_test.rb)
- [test/models/provider/stripe/subscription_event_processor_test.rb](test/models/provider/stripe/subscription_event_processor_test.rb)
- [test/models/snaptrade_item_oauth_test.rb](test/models/snaptrade_item_oauth_test.rb)
- [test/system/onboardings_test.rb](test/system/onboardings_test.rb)
- [test/system/settings_test.rb](test/system/settings_test.rb)

</details>



## Purpose and Scope

This page explains the essential steps to configure a newly deployed Sure instance and complete the first login and onboarding process. It details the critical environment variables required for initial configuration, the user registration and role assignment mechanism, the onboarding states, and post-login user account configuration such as profile and family settings. This page complements the deployment guides ([Docker Compose Deployment](2.1) and [Kubernetes/Helm Deployment](2.2)) and the environment variable reference ([9.1 Environment Variables Reference](9.1)).

---

## Required Environment Variables

### Core Self-Hosting Variables

For a self-hosted Sure instance, the following environment variables are mandatory before first use:

| Variable | Required | Default | Description |
|:---------|:---------|:--------|:------------|
| `SELF_HOSTED` | Yes | `true` | Enables self-hosting features, including specific UI routes and flows. [[.env.example:11]]() |
| `ONBOARDING_STATE` | Yes | `open` | Controls user registration state: `open`, `closed`, or `invite_only`. [[.env.example:14]]() |
| `SECRET_KEY_BASE` | Yes | None | A random string used by Rails for encryption and secrets management. [[.env.example:18]]() |
| `APP_DOMAIN` | Yes | None | The domain where Sure is hosted; used for generating links and email redirects. [[.env.example:158]]() |

**Sources:**
- [.env.example:7-18]()
- [.env.example:156-158]()

### Database and Redis Connectivity

Sure requires connection details for PostgreSQL (primary store) and Redis (caching and background jobs):

- **PostgreSQL:** Configuration via `DB_HOST`, `DB_PORT`, `POSTGRES_USER`, and `POSTGRES_PASSWORD`. [[.env.example:133-136]]()
- **Redis:** `REDIS_URL` defines the connection URI. [[.env.example:140]]() For high availability, `REDIS_SENTINEL_HOSTS` and `REDIS_SENTINEL_MASTER` can be used. [[.env.example:144-145]]()

**Sources:**
- [.env.example:132-147]()

---

### Configuration Data Flow for Environment to Application State

```mermaid
graph TB
    subgraph "Environment_Space"
        ENV_FILE[".env File"]
        SYS_ENV["System ENV Variables"]
    end

    subgraph "Code_Entity_Space"
        RAILS_CONFIG["Rails::Application::Configuration"]
        APP_MODE["config.app_mode"]
        SETTING_MODEL["Setting Model (app/models/setting.rb)"]
        HOSTING_CTRL["Settings::HostingsController (app/controllers/settings/hostings_controller.rb)"]
    end

    ENV_FILE --> RAILS_CONFIG
    SYS_ENV --> RAILS_CONFIG

    RAILS_CONFIG --> APP_MODE
    RAILS_CONFIG --> SETTING_MODEL
    RAILS_CONFIG --> HOSTING_CTRL
    SETTING_MODEL --> HOSTING_CTRL
```

Environment variables are loaded into the Rails configuration and propagate to the `Setting` model, which handles dynamic application settings with transparent encryption for sensitive keys. [[app/models/setting.rb:75-125]]() Sensitive fields like `twelve_data_api_key` and `openai_access_token` are automatically encrypted using `ActiveSupport::MessageEncryptor` defined in the `EncryptedSettingFields` module. [[app/models/setting.rb:109-122]]()

**Sources:**
- [.env.example:1-160]()
- [app/models/setting.rb:1-136]()
- [app/controllers/settings/hostings_controller.rb:1-15]()

---

## First Access and Account Creation

### User Registration and Initial Role Assignment

User onboarding occurs via the registration system:

- **Registration Controls:** The `ONBOARDING_STATE` environment variable (or `Setting.onboarding_state`) controls the availability of sign-ups. [[.env.example:14]]() [[app/controllers/settings/hostings_controller.rb:58-62]]()
- **Initial User Role:** The first user created on the instance is assigned `super_admin` status. This user has exclusive access to the Sidekiq Web UI and instance-wide hosting settings. [[.env.example:150-151]]() [[app/controllers/settings/hostings_controller.rb:17]]()
- **Invitation Handling:** Users can be invited to specific families. If `ONBOARDING_STATE` is set to `invite_only`, registration is restricted to those with valid codes. [[config/locales/views/settings/hostings/en.yml:19]]()

### Registration UI Flow

The self-hosting settings page allows `super_admin` users to generate invite codes and manage the onboarding state. [[app/views/settings/hostings/_invite_code_settings.html.erb:1-20]]()

**Sources:**
- [app/controllers/settings/hostings_controller.rb:16-18]()
- [.env.example:13-15]()
- [config/locales/views/settings/hostings/en.yml:5-19]()

---

## First Login & Authentication

Sure supports several authentication methods:

### Local Login
The application handles local email/password authentication. If MFA is enabled, users must complete a second step after the initial password verification. [[.env.example:120]]()

### SSO and OpenID Connect
Sure supports OIDC for development and production. Configuration requires `OIDC_CLIENT_ID`, `OIDC_CLIENT_SECRET`, and `OIDC_ISSUER`. [[.env.local.example:75-78]]()

### Multi-Factor Authentication (MFA)
Supports TOTP and WebAuthn (passkeys). WebAuthn configuration requires `WEBAUTHN_RP_ID` and `WEBAUTHN_ALLOWED_ORIGINS` to be set in the environment. [[.env.local.example:82-83]]()

**Sources:**
- [.env.local.example:74-83]()
- [.env.example:119-121]()

---

## Post-Login Configuration & User Onboarding

After first login, users enter the onboarding flow managed by `OnboardingsController`.

### Onboarding Flow Architecture

The `Onboardable` concern ensures users complete setup before accessing the dashboard. [[app/controllers/concerns/onboardable.rb:1-5]]()

| Step | Controller Action | Description |
|:-----|:------------------|:------------|
| **Preferences** | `show` | Name, locale, and primary currency. [[app/views/onboardings/preferences.html.erb:1-20]]() |
| **Goals** | `goals` | Selection of initial financial goals. [[app/views/onboardings/goals.html.erb:1-10]]() |
| **Trial/Subscription** | `trial` | Setup of trial/Stripe (managed mode only). [[app/views/onboardings/trial.html.erb:1-5]]() |

```mermaid
graph TD
    A["User Logs In"] --> B{"Is Onboarding Complete?"}
    B -- "No" --> C["Redirect to Onboarding"]
    C --> D["Onboarding: Preferences (app/views/onboardings/preferences.html.erb)"]
    D --> E["Onboarding: Goals (app/views/onboardings/goals.html.erb)"]
    E --> F{"Is Managed Mode?"}
    F -- "Yes" --> G["Onboarding: Trial (app/views/onboardings/trial.html.erb)"]
    G --> H["Finalize Onboarding"]
    F -- "No" --> H
    H --> I["Main Dashboard"]
    B -- "Yes" --> I
```

**Sources:**
- [app/controllers/onboardings_controller.rb:1-10]()
- [app/controllers/concerns/onboardable.rb:1-5]()
- [app/views/onboardings/preferences.html.erb:1-20]()

### AI Assistant Configuration

Sure supports builtin (direct LLM) and external (remote agent) AI assistants. [[app/controllers/settings/hostings_controller.rb:16]]()

- **Builtin Mode:** Uses configured providers like OpenAI or Anthropic. [[app/models/setting.rb:9-16]]()
- **External Mode:** Delegates conversation to a remote URL via `EXTERNAL_ASSISTANT_URL`. [[.env.example:82]]() The agent interacts with Sure via the `/mcp` endpoint. [[.env.example:88]]()
- **LLM Token Budget:** Controls batch sizes for auto-categorization and chat context via variables like `LLM_CONTEXT_WINDOW`. [[app/models/setting.rb:22-24]]()
- **Minimums:** `Settings::HostingsController::LLM_NUMERIC_MINIMUMS` enforces minimum budget values (e.g., 256 for context window) to prevent invalid LLM configurations. [[app/controllers/settings/hostings_controller.rb:7-12]]()

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AssistantType["AI Assistant Mode"]
        OpenAIKeys["OpenAI API Keys"]
        LLMBudget["LLM Token Budget"]
    end

    subgraph "Code_Entity_Space"
        EnvVars["ENV Variables (.env.example)"]
        SettingModel["Setting Model (app/models/setting.rb)"]
        Registry["Provider::Registry (app/models/provider/registry.rb)"]
        HostingsController["Settings::HostingsController (app/controllers/settings/hostings_controller.rb)"]
    end

    AssistantType -- "configured by" --> EnvVars
    OpenAIKeys -- "used by" --> Registry
    LLMBudget -- "defined in" --> SettingModel
    
    EnvVars --> SettingModel
    SettingModel --> Registry
    HostingsController -- "updates" --> SettingModel
```

**Sources:**
- [app/models/setting.rb:9-34]()
- [app/controllers/settings/hostings_controller.rb:7-12]()
- [.env.example:23-91]()
- [app/models/provider/registry.rb:79-93]()

---

## Financial Data Provider Setup

During initial configuration, administrators can select and configure market data providers via the `Settings::HostingsController`.

- **Provider Registry:** The `Provider::Registry` class resolves specific implementations for `exchange_rates` and `securities`. [[app/models/provider/registry.rb:6-8]]()
- **Selection Logic:** Users can choose between `twelve_data`, `yahoo_finance`, `tiingo`, and others. [[app/controllers/settings/hostings_controller.rb:26-39]]()
- **Health Monitoring:** Providers like Yahoo Finance report their status (healthy, rate-limited, unavailable) to the UI. [[app/controllers/settings/hostings_controller.rb:47-50]]()
- **Property Valuation:** Integration with `RentCast` and `Realie` is managed through the same hosting settings. [[app/controllers/settings/hostings_controller.rb:52-56]]()

**Sources:**
- [app/controllers/settings/hostings_controller.rb:25-56]()
- [app/models/provider/registry.rb:1-216]()
- [config/locales/views/settings/hostings/en.yml:34-60]()

---

## Summary Diagram: User & Configuration Entities

```mermaid
graph TB
    subgraph "Initial_Configuration"
        ENV["Environment Variables (.env.example)"]
        DB["PostgreSQL"]
        REDIS["Redis"]
        SETTING_MODEL["Setting Model (app/models/setting.rb)"]
    end

    subgraph "User_Onboarding"
        OnboardingCtrl["OnboardingsController"]
        UserModel["User Model (test/fixtures/users.yml)"]
        FamilyModel["Family Model (test/fixtures/families.yml)"]
    end

    subgraph "Security"
        Encrypt["EncryptedSettingFields (app/models/setting.rb)"]
        Auth["SessionsController (app/controllers/sessions_controller.rb)"]
    end

    ENV --> Auth
    ENV --> SETTING_MODEL
    Auth --> DB
    Auth --> OnboardingCtrl
    OnboardingCtrl --> DB
    OnboardingCtrl --> UserModel
    UserModel --> FamilyModel
    SETTING_MODEL --> Encrypt
    SETTING_MODEL --> DB
    UserModel --> DB
    FamilyModel --> DB
```

**Sources:**
- [.env.example:1-160]()
- [app/models/setting.rb:1-136]()
- [app/controllers/onboardings_controller.rb:1-10]()
- [test/fixtures/users.yml:1-132]()

---

# Page: Core Concepts & Architecture

# Core Concepts & Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/controllers/api/v1/accounts_controller.rb](app/controllers/api/v1/accounts_controller.rb)
- [app/controllers/api/v1/balance_sheet_controller.rb](app/controllers/api/v1/balance_sheet_controller.rb)
- [app/controllers/api/v1/transactions_controller.rb](app/controllers/api/v1/transactions_controller.rb)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/controllers/splits_controller.rb](app/controllers/splits_controller.rb)
- [app/controllers/transactions/bulk_updates_controller.rb](app/controllers/transactions/bulk_updates_controller.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/account.rb](app/models/account.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/depository.rb](app/models/depository.rb)
- [app/models/entry.rb](app/models/entry.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/accounts/_account.html.erb](app/views/accounts/_account.html.erb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [app/views/api/v1/accounts/_account.json.jbuilder](app/views/api/v1/accounts/_account.json.jbuilder)
- [app/views/api/v1/accounts/index.json.jbuilder](app/views/api/v1/accounts/index.json.jbuilder)
- [app/views/api/v1/accounts/show.json.jbuilder](app/views/api/v1/accounts/show.json.jbuilder)
- [app/views/api/v1/transactions/_transaction.json.jbuilder](app/views/api/v1/transactions/_transaction.json.jbuilder)
- [app/views/transactions/bulk_updates/new.html.erb](app/views/transactions/bulk_updates/new.html.erb)
- [config/application.rb](config/application.rb)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/routes.rb](config/routes.rb)
- [config/storage.yml](config/storage.yml)
- [db/schema.rb](db/schema.rb)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [mobile/lib/services/balance_sheet_service.dart](mobile/lib/services/balance_sheet_service.dart)
- [spec/requests/api/v1/accounts_spec.rb](spec/requests/api/v1/accounts_spec.rb)
- [spec/requests/api/v1/balance_sheet_spec.rb](spec/requests/api/v1/balance_sheet_spec.rb)
- [spec/requests/api/v1/categories_spec.rb](spec/requests/api/v1/categories_spec.rb)
- [spec/requests/api/v1/chats_spec.rb](spec/requests/api/v1/chats_spec.rb)
- [spec/requests/api/v1/tags_spec.rb](spec/requests/api/v1/tags_spec.rb)
- [spec/requests/api/v1/transactions_spec.rb](spec/requests/api/v1/transactions_spec.rb)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/controllers/api/v1/accounts_controller_test.rb](test/controllers/api/v1/accounts_controller_test.rb)
- [test/controllers/api/v1/balance_sheet_controller_test.rb](test/controllers/api/v1/balance_sheet_controller_test.rb)
- [test/controllers/api/v1/transactions_controller_test.rb](test/controllers/api/v1/transactions_controller_test.rb)
- [test/controllers/splits_controller_test.rb](test/controllers/splits_controller_test.rb)
- [test/controllers/transactions/bulk_updates_controller_test.rb](test/controllers/transactions/bulk_updates_controller_test.rb)
- [test/fixtures/accounts.yml](test/fixtures/accounts.yml)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/account_test.rb](test/models/account_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)
- [test/models/trend_test.rb](test/models/trend_test.rb)

</details>



## Purpose and Scope

This document explains the fundamental architectural patterns, core data models, and technology stack that power the Sure personal finance application. It highlights how Sure uses modern Rails conventions including polymorphic and delegated types, asynchronous background processing, and integration of multiple external provider APIs into a cohesive system.

For detailed technical specifics on each topic, see the corresponding child pages:
- [Family-Centric Data Model](#3.1) — The `Family` entity as the top-level aggregator for users, accounts, and financial data.
- [Entry System (Transactions, Trades, Valuations)](#3.2) — Explain the polymorphic `Entry` model and its relationship to `Transaction`, `Trade`, and `Valuation` entryables.
- [Account Type System & Polymorphism](#3.3) — Detail the polymorphic `Account` model and its various accountable types (Depository, Investment, CreditCard, etc.).
- [Provider Integration Architecture](#3.4) — Explain the `AccountProvider` polymorphic join table pattern and how provider-specific accounts link to the unified `Account` model.
- [Background Job & Sync System](#3.5) — Describe Sidekiq-based background processing, sync jobs, and the async data synchronization architecture.
- [Application Stack & Dependencies](#3.6) — Document the Rails 7.2 stack, key gems (Sidekiq, OmniAuth, ViewComponent, Hotwire), and infrastructure dependencies.
- [Money & Multi-Currency System](#3.7) — Document the custom Money library, currency handling, exchange rate integration, and multi-currency support.

---

## Rails Application Stack

Sure is built on **Rails 7.2** [db/schema.rb:13]() with a Hotwire-driven frontend for seamless server-rendered HTML and progressive interactions. The architecture utilizes Puma for web serving, Sidekiq workers for asynchronous jobs [config/routes.rb:1-2](), and PostgreSQL for data persistence [db/schema.rb:16]().

The frontend uses Stimulus and Turbo from Hotwire, enhanced with ViewComponent and Tailwind CSS for UI components and styling.

### Application Stack Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        [RailsApp] -- "Rails 7.2" --> [PumaServer]
        [RailsApp] -- "ActiveJob" --> [SidekiqWorker]
    end
    
    subgraph "Frontend Stack"
        [RailsApp] -- "Hotwire" --> [Turbo_Stimulus]
        [RailsApp] -- "UI" --> [ViewComponent]
        [RailsApp] -- "Styles" --> [TailwindCSS]
    end
    
    subgraph "Data Layer"
        [RailsApp] -- "PostgreSQL" --> [DB_pgcrypto]
        [RailsApp] -- "Caching/Queue" --> [Redis]
        [SidekiqWorker] -- "Fetch" --> [Redis]
        [RailsApp] -- "Blobs" --> [ActiveStorage]
    end
```
Sources: [db/schema.rb:13-17](), [config/routes.rb:1-4](), [app/models/account.rb:94]()

### Database Schema Highlights

- PostgreSQL is configured with UUID primary keys using `gen_random_uuid()` [db/schema.rb:24]().
- Enabled extensions include `pgcrypto` for cryptographic functions and `plpgsql` [db/schema.rb:15-16]().
- Custom enums defined for state management: `account_status`, `goal_pledge_kind`, and `goal_pledge_status` [db/schema.rb:20-22]().
- Use of virtual columns for `classification` based on delegated types [db/schema.rb:109]().
- JSONB columns for flexible storage, such as `sanitized_parser_output` in `account_statements` [db/schema.rb:69]().

Sources: [db/schema.rb:13-114]()

---

## Family-Centric Data Model

The `Family` model is the core aggregate root that ties together all users, accounts, financial entries, and related entities. Each family encapsulates a group of users who share financial data and resources.

### Key Relationships Diagram

```mermaid
graph TD
    ["Family"] -- "has_many" --> ["User"]
    ["Family"] -- "has_many" --> ["Account"]
    ["Family"] -- "has_many" --> ["Category"]
    ["Family"] -- "has_many" --> ["FamilyMerchant"]
    ["Family"] -- "has_many" --> ["Budget"]
    ["Family"] -- "has_many" --> ["Rule"]
    ["Family"] -- "has_many" --> ["Import"]
    ["Family"] -- "has_many" --> ["Goal"]
    ["Family"] -- "has_many" --> ["AccountStatement"]
    ["Family"] -- "has_many" --> ["ImportSession"]

    ["Account"] -- "has_many" --> ["Entry"]
    ["Account"] -- "has_many" --> ["Balance"]
    ["Account"] -- "has_many" --> ["Holding"]
    ["Account"] -- "has_many" --> ["AccountShare"]
```

This design centralizes financial data ownership and permission boundaries around the `Family` entity [app/models/family.rb:32-55]().

Sources: [app/models/family.rb:31-54](), [app/models/account.rb:14-38](), [db/schema.rb:34-46](), [db/schema.rb:48-97]()

For details, see [Family-Centric Data Model](#3.1).

---

## Polymorphic Account System

The `Account` model uses Rails' `delegated_type` to unify disparate financial instrument types under a single interface while preserving type-specific attributes and behavior [app/models/account.rb:98]().

| Account Type  | Code Entity | Classification |
|---------------|-------------|----------------|
| `Depository`  | `Depository` | Asset |
| `Investment`  | `Investment` | Asset |
| `Crypto`      | `Crypto` | Asset |
| `Property`    | `Property` | Asset |
| `Vehicle`     | `Vehicle` | Asset |
| `CreditCard`  | `CreditCard` | Liability |
| `Loan`        | `Loan` | Liability |

The core `Account` class manages balance, currency, and lifecycle state through an `aasm` state machine with states: `active`, `draft`, `disabled`, and `pending_deletion` [app/models/account.rb:143-164]().

Sources: [app/models/account.rb:98-164](), [db/schema.rb:99-109](), [app/models/account.rb:42]()

For details, see [Account Type System & Polymorphism](#3.3).

---

## Entry System (Transactions, Trades, Valuations)

Financial activities are captured using a polymorphic `Entry` model [db/schema.rb:110]() that points to specific entryables:

- **Transaction**: Regular cash flow entries with merchant and category details [app/models/account.rb:22]().
- **Trade**: Investment transactions involving securities and quantities [app/models/account.rb:24]().
- **Valuation**: Point-in-time assessments of asset values [app/models/account.rb:23]().

The `Entry` model handles logical grouping through `parent_entry_id` for split transactions [app/controllers/accounts_controller.rb:123]().

Sources: [app/models/account.rb:21-24](), [db/schema.rb:110-114](), [app/controllers/accounts_controller.rb:75-126]()

For details, see [Entry System (Transactions, Trades, Valuations)](#3.2).

---

## Provider Integration Architecture

Sure connects to external financial providers via a polymorphic join table, `AccountProvider` [db/schema.rb:24](). This pattern links provider-specific accounts to unified internal `Account` records.

### Provider Linking Diagram

```mermaid
graph LR
    ["Account"] -- "has_many" --> ["AccountProvider"]
    
    ["AccountProvider"] -- "belongs_to" --> ["PlaidAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["SimplefinAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["SnaptradeAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["MercuryAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["CoinbaseAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["BinanceAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["EnableBankingAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["AkahuAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["BrexAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["IbkrAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["UpAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["QuestradeAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["WiseAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["Trading212Account"]
    ["AccountProvider"] -- "belongs_to" --> ["RedbarkAccount"]

    ["Family"] -- "PlaidConnectable" --> ["Plaid_Sync"]
    ["Family"] -- "UpConnectable" --> ["Up_Sync"]
    ["Family"] -- "IbkrConnectable" --> ["Ibkr_Sync"]
    ["Family"] -- "QuestradeConnectable" --> ["Questrade_Sync"]
    ["Family"] -- "WiseConnectable" --> ["Wise_Sync"]
```

Sources: [db/schema.rb:24-32](), [app/models/family.rb:3-9](), [app/controllers/accounts_controller.rb:15-33]()

For details, see [Provider Integration Architecture](#3.4).

---

## Background Job & Sync System

Sure relies on **Sidekiq** for background processing [config/routes.rb:1-2](). The synchronization process is managed through the `Syncable` concern [app/models/account.rb:2]().

- The `Syncable` concern encapsulates sync-related behavior.
- Manual accounts trigger balance materialization via `sync_later` [app/controllers/accounts_controller.rb:142]().
- Linked accounts trigger synchronization for all associated `AccountProvider` items [app/controllers/accounts_controller.rb:136-139]().
- The `sync_all` action allows a user to trigger a family-wide update [app/controllers/accounts_controller.rb:65-68]().

Sources: [app/models/account.rb:2](), [app/controllers/accounts_controller.rb:65-144](), [app/models/family.rb:2]()

For details, see [Background Job & Sync System](#3.5).

---

## Money & Multi-Currency System

Sure uses a custom Money library integrated via the `Monetizable` concern [app/models/account.rb:2]().

- Monetary fields like `balance` and `cash_balance` are wrapped with `monetize` [app/models/account.rb:40]().
- The `Family` model handles currency preferences, including `primary_currency_code` [app/models/family.rb:154-156]().
- Families can normalize enabled currencies and determine defaults based on country [app/models/family.rb:152-170]().
- Multi-currency support is reflected in historical sparklines and conversion warnings [app/controllers/accounts_controller.rb:150-155](), [config/locales/views/accounts/en.yml:80]().

Sources: [app/models/account.rb:40](), [app/models/family.rb:152-171](), [db/schema.rb:108](), [app/controllers/accounts_controller.rb:150-155]()

For details, see [Money & Multi-Currency System](#3.7).

---

# Page: Family-Centric Data Model

# Family-Centric Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/account.rb](app/models/account.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/depository.rb](app/models/depository.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/accounts/_account.html.erb](app/views/accounts/_account.html.erb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [config/application.rb](config/application.rb)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/routes.rb](config/routes.rb)
- [config/storage.yml](config/storage.yml)
- [db/schema.rb](db/schema.rb)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/fixtures/accounts.yml](test/fixtures/accounts.yml)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/account_test.rb](test/models/account_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)
- [test/models/trend_test.rb](test/models/trend_test.rb)

</details>



## Purpose and Scope

This page documents the `Family` model as the root aggregate for multi-tenancy in the Sure application. The Family serves as the central organizational unit that owns all financial data, users, and configuration settings.

For information about specific financial entities (accounts, transactions, trades), see **3.2 Entry System** and **3.3 Account Type System**. For provider integration details, see **3.4 Provider Integration Architecture**. For synchronization mechanics, see **3.5 Background Job & Sync System**.

---

## Family as Root Aggregate

The `Family` model is the foundational entity for data isolation and multi-tenancy. Every piece of financial data in the system belongs to exactly one family, ensuring complete data segregation between different families.

### Natural Language to Code Entity Space: Family Aggregation
This diagram maps high-level financial concepts to the specific Rails models and associations defined in the `Family` class.

```mermaid
graph TB
    subgraph "Natural Language Space"
        People["Family Members"]
        MoneyAccounts["Bank & Investment Accounts"]
        Categorization["Categories & Tags"]
        SpendingPlan["Budgets"]
        ExternalLinks["Bank Connections / Items"]
        FinancialGoals["Savings Goals"]
        Docs["Account Statements"]
        Intelligence["AI Insights"]
    end

    subgraph "Code Entity Space (app/models/family.rb)"
        Family["class Family < ApplicationRecord"]

        Users["has_many :users"]
        Accounts["has_many :accounts"]
        Categories["has_many :categories"]
        Tags["has_many :tags"]
        Merchants["has_many :merchants (FamilyMerchant)"]
        Budgets["has_many :budgets"]
        Goals["has_many :goals"]
        Statements["has_many :account_statements"]
        Insights["has_many :insights"]

        Entries["has_many :entries, through :accounts"]
        Transactions["has_many :transactions, through :accounts"]
        Trades["has_many :trades, through :accounts"]
        Holdings["has_many :holdings, through :accounts"]

        PlaidItems["include PlaidConnectable"]
        SimplefinItems["include SimplefinConnectable"]
        LunchflowItems["include LunchflowConnectable"]
        AkahuItems["include AkahuConnectable"]
        EnableBankingItems["include EnableBankingConnectable"]
        CoinstatsItems["include CoinstatsConnectable"]
        MercuryItems["include MercuryConnectable"]
        BrexItems["include BrexConnectable"]
        CoinbaseItems["include CoinbaseConnectable"]
        SnaptradeItems["include SnaptradeConnectable"]
        IbkrItems["include IbkrConnectable"]
        SophtronItems["include SophtronConnectable"]
        IndexaCapitalItems["include IndexaCapitalConnectable"]
        BinanceItems["include BinanceConnectable"]
        KrakenItems["include KrakenConnectable"]
        UpItems["include UpConnectable"]
        QuestradeItems["include QuestradeConnectable"]
        WiseItems["include WiseConnectable"]
        Trading212Items["include Trading212Connectable"]
        RedbarkItems["include RedbarkConnectable"]

        SyncableConcerns["include Syncable"]
        VectorSearchable["include VectorSearchable"]
    end

    People --> Users
    MoneyAccounts --> Accounts
    Categorization --> Categories
    Categorization --> Tags
    SpendingPlan --> Budgets
    ExternalLinks --> PlaidItems
    ExternalLinks --> SimplefinItems
    ExternalLinks --> LunchflowItems
    ExternalLinks --> AkahuItems
    ExternalLinks --> EnableBankingItems
    ExternalLinks --> CoinstatsItems
    ExternalLinks --> MercuryItems
    ExternalLinks --> BrexItems
    ExternalLinks --> CoinbaseItems
    ExternalLinks --> SnaptradeItems
    ExternalLinks --> IbkrItems
    ExternalLinks --> SophtronItems
    ExternalLinks --> IndexaCapitalItems
    ExternalLinks --> BinanceItems
    ExternalLinks --> KrakenItems
    ExternalLinks --> UpItems
    ExternalLinks --> QuestradeItems
    ExternalLinks --> WiseItems
    ExternalLinks --> Trading212Items
    ExternalLinks --> RedbarkItems
    FinancialGoals --> Goals
    Docs --> Statements
    Intelligence --> Insights

    Accounts --> Entries
    Entries --> Transactions
    Entries --> Trades
    Entries --> Holdings
```

Sources: [app/models/family.rb:1-10](), [app/models/family.rb:32-55](), [app/models/family.rb:117-119]()

---

## Multi-Tenancy Isolation

Every `Family` instance provides complete data isolation. Users can only access data belonging to their family, enforced through database-level `family_id` foreign keys and association scoping.

```mermaid
erDiagram
    FAMILY ||--o{ USER : "owns (family_id)"
    FAMILY ||--o{ ACCOUNT : "owns (family_id)"
    FAMILY ||--o{ CATEGORY : "owns (family_id)"
    FAMILY ||--o{ TAG : "owns (family_id)"
    FAMILY ||--o{ FAMILY_MERCHANT : "owns (family_id)"
    FAMILY ||--o{ BUDGET : "owns (family_id)"
    FAMILY ||--o{ IMPORT : "owns (family_id)"
    FAMILY ||--o{ GOAL : "owns (family_id)"
    FAMILY ||--o{ ACCOUNT_STATEMENT : "owns (family_id)"
    FAMILY ||--o{ INSIGHT : "owns (family_id)"

    ACCOUNT ||--o{ ENTRY : "has (account_id)"
    ENTRY }|--|| TRANSACTION : "polymorphic entryable"
    ENTRY }|--|| TRADE : "polymorphic entryable"
    ENTRY }|--|| VALUATION : "polymorphic entryable"

    FAMILY {
        uuid id PK
        string locale
        string date_format
        string currency
        integer month_start_day
        string moniker
        string assistant_type
        timestamp latest_sync_completed_at
        jsonb enabled_currencies
        string default_account_sharing
        boolean personal_budgets
        boolean household_budget_enabled
    }

    ACCOUNT {
        uuid id PK
        uuid family_id FK
        string name
        decimal balance
        string accountable_type
        uuid accountable_id
    }
```

**Diagram: Family Multi-Tenancy Data Model**

Sources: [db/schema.rb:48-97](), [db/schema.rb:99-109](), [app/models/family.rb:32-55](), [app/models/family.rb:117-119](), [app/models/family.rb:142-150]()

---

## User-Family Relationship

Users belong to exactly one family and have different permission levels managed through roles. The relationship is established via a `family_id` on the `users` table.

### User Roles and Access
The `Account` model provides specific scopes to filter data based on user access within the family context:

*   **`accessible_by(user)`**: Accounts owned by or shared with the user [app/models/account.rb:70-74]().
*   **`writable_by(user)`**: Accounts owned or shared with `full_control` permission [app/models/account.rb:77-81]().
*   **`included_in_finances_for(user)`**: Accounts included in user's financial calculations (owned or shared with `include_in_finances: true`) [app/models/account.rb:84-92]().

These scopes enforce the connection between users and family-owned accounts for security and UI filtering.

Sources: [app/models/account.rb:70-92](), [db/schema.rb:34-46](), [app/models/family.rb:32]()

---

## Family Settings and Configuration

The `Family` model stores system-wide preferences and settings applied to all users and data owned by the family.

### Core Configuration Attributes

| Attribute           | Type       | Purpose                                | Notes / Values                                 |
| :------------------ | :--------- | :----------------------------------- | :--------------------------------------------- |
| `locale`            | `string`   | Default language for the family      | Validates inclusion in `I18n.available_locales` [app/models/family.rb:142]() |
| `date_format`       | `string`   | Preferred date formatting             | From predefined `Family::DATE_FORMATS` [app/models/family.rb:12-25]() |
| `month_start_day`   | `integer`  | Custom budgeting month start day      | Integer between 1 and 28 [app/models/family.rb:144]() |
| `moniker`           | `string`   | UI label for family ("Family" or "Group") | Controls label strings in the UI [app/models/family.rb:145]() |
| `assistant_type`    | `string`   | AI assistant type ("builtin", "external") | Controls the integrated assistant mode [app/models/family.rb:146]() |
| `currency`          | `string`   | Primary currency code (ISO 4217)     | Defaults to "USD" if not set [app/models/family.rb:154-156]() |
| `enabled_currencies`| `jsonb`    | List of enabled currency codes        | Customizable; normalized and deduplicated [app/models/family.rb:152]() |
| `default_account_sharing` | `string` | Default sharing policy | "shared" or "private" [app/models/family.rb:147]() |
| `personal_budgets` | `boolean` | Enable individual user budgets | [app/models/family.rb:148]() |
| `household_budget_enabled` | `boolean` | Enable shared family budget | [app/models/family.rb:149]() |

### Multi-Currency Support
Families can enable multiple currencies for use in their financial accounts and reports. The primary currency is used as the main reference. The family exposes utility methods to get normalized currency codes.

```ruby
def primary_currency_code
  self.class.normalize_currency_code(currency) || "USD"
end
```

Sources: [app/models/family.rb:154-156](), [app/models/family.rb:171-173]()

---

## Special Family Methods

### Financial KPI: Savings Inflow Velocity

The `Family` model provides a method to calculate net inflow velocity into accounts linked to savings goals within a time window, scoped to the family's primary currency. It sums inflows from transactions while excluding internal transfers.

```ruby
def savings_inflow_velocity(range: 30.days.ago.to_date..Date.current, account_ids: nil)
  ids = account_ids || goal_linked_account_ids
  return 0 if ids.empty?

  net = Entry
    .joins("INNER JOIN transactions ON transactions.id = entries.entryable_id AND entries.entryable_type = 'Transaction'")
    .where(account_id: ids, date: range)
    .where(excluded: false)
    .merge(Transaction.excluding_pending)
    .sum(:amount)

  -net.to_d
end
```

Sources: [app/models/family.rb:70-82]()

### Merchant and Category Management
Family has scoped `has_many` associations for merchants (`FamilyMerchant`) and categories, ensuring data is isolated and customized per family. The `investment_contributions_category` method (tested in `FamilyTest`) ensures a standardized category exists for investment flows.

Sources: [app/models/family.rb:49-50](), [test/models/family_test.rb:10-22]()

---

## Data Portability: Export and Import

The `Family` entity acts as the unit of data portability in Sure. The system supports exports and imports of family data.

### Exports
The `Family` model has many `family_exports`, which represent packaged export data sets for the family [app/models/family.rb:39]().

### Imports
The `Family` model manages `imports`, `import_sessions`, and `import_source_mappings` to facilitate data ingestion from CSVs or other sources [app/models/family.rb:36-38]().

Sources: [app/models/family.rb:36-39]()

---

## Synchronization Integration

The `Family` model includes the `Syncable` concern enabling it to trigger and manage synchronization jobs for all associated data.

### Sync Flow: User to Background Job

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAction["User clicks 'Sync All'"]
        Status["Application shows 'Syncing...'"]
    end

    subgraph "Code Entity Space"
        Route["POST /accounts/sync_all"]
        Controller["AccountsController#sync_all"]
        FamilyModel["Family#sync_later"]
        SyncableConcern["Syncable concern included in Family"]
        BackgroundJob["Sidekiq Jobs enqueued"]
    end

    UserAction --> Route
    Route --> Controller
    Controller --> FamilyModel
    FamilyModel --> SyncableConcern
    SyncableConcern --> BackgroundJob
```

In the controller, the `sync_all` action calls `family.sync_later` to enqueue background sync workers that update all connected provider accounts.

Sources: [app/controllers/accounts_controller.rb:65-68](), [app/models/family.rb:1-10]()

---

## Account and Provider Aggregation

The `Family` aggregates all user accounts including manual accounts and provider-linked accounts.

### Account Aggregation Example

In `AccountsController#index`, accounts and various provider items belonging to the family are loaded and prepared for UI display:

```ruby
@manual_accounts = family.accounts
      .listable_manual
      .where(id: @accessible_account_ids)
      .with_attached_logo
      .includes(:accountable, :account_providers, :plaid_account, :simplefin_account)
      .order(:name)
@plaid_items = visible_provider_items(family.plaid_items.ordered.with_attached_logo.includes(:plaid_accounts))
@redbark_items = visible_provider_items(family.redbark_items.ordered.with_attached_logo.includes(:redbark_accounts))
# ... other providers ...
```

Sources: [app/controllers/accounts_controller.rb:8-38](), [app/views/accounts/index.html.erb:13-101]()

### Unlinking Provider Accounts

When unlinking an account from a provider, the system removes the link to the external item. This converts the account into a manual account while preserving its data.

```ruby
# Logic handled via set_manageable_account and destroy in controller
# and association cleanup in Account model
```

Historical data such as transactions and holdings remain intact, ensuring data continuity despite unlinking.

Sources: [app/controllers/accounts_controller.rb:5](), [app/models/account.rb:55-59](), [db/schema.rb:24-32]()

---

# Page: Entry System (Transactions, Trades, Valuations)

# Entry System (Transactions, Trades, Valuations)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/api/v1/accounts_controller.rb](app/controllers/api/v1/accounts_controller.rb)
- [app/controllers/api/v1/balance_sheet_controller.rb](app/controllers/api/v1/balance_sheet_controller.rb)
- [app/controllers/api/v1/transactions_controller.rb](app/controllers/api/v1/transactions_controller.rb)
- [app/controllers/splits_controller.rb](app/controllers/splits_controller.rb)
- [app/controllers/trades_controller.rb](app/controllers/trades_controller.rb)
- [app/controllers/transactions/bulk_updates_controller.rb](app/controllers/transactions/bulk_updates_controller.rb)
- [app/controllers/transactions_controller.rb](app/controllers/transactions_controller.rb)
- [app/helpers/accounts_helper.rb](app/helpers/accounts_helper.rb)
- [app/javascript/controllers/bulk_select_controller.js](app/javascript/controllers/bulk_select_controller.js)
- [app/models/entry.rb](app/models/entry.rb)
- [app/models/security/health_checker.rb](app/models/security/health_checker.rb)
- [app/models/trade.rb](app/models/trade.rb)
- [app/models/trade/create_form.rb](app/models/trade/create_form.rb)
- [app/models/transaction.rb](app/models/transaction.rb)
- [app/views/api/v1/accounts/_account.json.jbuilder](app/views/api/v1/accounts/_account.json.jbuilder)
- [app/views/api/v1/accounts/index.json.jbuilder](app/views/api/v1/accounts/index.json.jbuilder)
- [app/views/api/v1/accounts/show.json.jbuilder](app/views/api/v1/accounts/show.json.jbuilder)
- [app/views/api/v1/transactions/_transaction.json.jbuilder](app/views/api/v1/transactions/_transaction.json.jbuilder)
- [app/views/entries/_selection_bar.html.erb](app/views/entries/_selection_bar.html.erb)
- [app/views/pending_duplicate_merges/new.html.erb](app/views/pending_duplicate_merges/new.html.erb)
- [app/views/trades/_form.html.erb](app/views/trades/_form.html.erb)
- [app/views/trades/_header.html.erb](app/views/trades/_header.html.erb)
- [app/views/trades/_trade.html.erb](app/views/trades/_trade.html.erb)
- [app/views/trades/show.html.erb](app/views/trades/show.html.erb)
- [app/views/transactions/_form.html.erb](app/views/transactions/_form.html.erb)
- [app/views/transactions/_header.html.erb](app/views/transactions/_header.html.erb)
- [app/views/transactions/_mark_recurring.html.erb](app/views/transactions/_mark_recurring.html.erb)
- [app/views/transactions/_selection_bar.html.erb](app/views/transactions/_selection_bar.html.erb)
- [app/views/transactions/_split_parent_row.html.erb](app/views/transactions/_split_parent_row.html.erb)
- [app/views/transactions/_transaction.html.erb](app/views/transactions/_transaction.html.erb)
- [app/views/transactions/_transfer_match.html.erb](app/views/transactions/_transfer_match.html.erb)
- [app/views/transactions/bulk_updates/new.html.erb](app/views/transactions/bulk_updates/new.html.erb)
- [app/views/transactions/index.html.erb](app/views/transactions/index.html.erb)
- [app/views/transactions/show.html.erb](app/views/transactions/show.html.erb)
- [app/views/valuations/_header.html.erb](app/views/valuations/_header.html.erb)
- [app/views/valuations/_valuation.html.erb](app/views/valuations/_valuation.html.erb)
- [config/locales/views/trades/en.yml](config/locales/views/trades/en.yml)
- [config/locales/views/transactions/en.yml](config/locales/views/transactions/en.yml)
- [db/migrate/20260322120702_add_fee_to_trades.rb](db/migrate/20260322120702_add_fee_to_trades.rb)
- [mobile/lib/services/balance_sheet_service.dart](mobile/lib/services/balance_sheet_service.dart)
- [spec/requests/api/v1/accounts_spec.rb](spec/requests/api/v1/accounts_spec.rb)
- [spec/requests/api/v1/balance_sheet_spec.rb](spec/requests/api/v1/balance_sheet_spec.rb)
- [spec/requests/api/v1/categories_spec.rb](spec/requests/api/v1/categories_spec.rb)
- [spec/requests/api/v1/chats_spec.rb](spec/requests/api/v1/chats_spec.rb)
- [spec/requests/api/v1/tags_spec.rb](spec/requests/api/v1/tags_spec.rb)
- [spec/requests/api/v1/transactions_spec.rb](spec/requests/api/v1/transactions_spec.rb)
- [test/controllers/api/v1/accounts_controller_test.rb](test/controllers/api/v1/accounts_controller_test.rb)
- [test/controllers/api/v1/balance_sheet_controller_test.rb](test/controllers/api/v1/balance_sheet_controller_test.rb)
- [test/controllers/api/v1/transactions_controller_test.rb](test/controllers/api/v1/transactions_controller_test.rb)
- [test/controllers/splits_controller_test.rb](test/controllers/splits_controller_test.rb)
- [test/controllers/trades_controller_test.rb](test/controllers/trades_controller_test.rb)
- [test/controllers/transactions/bulk_updates_controller_test.rb](test/controllers/transactions/bulk_updates_controller_test.rb)
- [test/controllers/transactions_controller_test.rb](test/controllers/transactions_controller_test.rb)
- [test/models/trade_test.rb](test/models/trade_test.rb)
- [test/models/transaction_test.rb](test/models/transaction_test.rb)

</details>



## Purpose and Scope

This document details the **Entry System** in Sure, which forms the core abstraction for all financial records involving accounts. It revolves around the polymorphic `Entry` model that integrates three primary financial event types:

- **Transactions**: representing income, expenses, transfers, and payments.
- **Trades**: representing investment activities like purchasing or selling securities.
- **Valuations**: representing point-in-time account balance snapshots used primarily for reconciliation.

The system ensures a unified interface to diverse financial activities while supporting multiple data sources (manual input, provider syncs, CSV imports), and handles complex business rules such as duplicate handling, pending states, and data enrichment.

---

## Architectural Overview

### Polymorphic Delegation Pattern

The `Entry` model leverages Rails’ `delegated_type` to distinguish between generic metadata and type-specific data. Each financial event has a parent `Entry` record which delegates to exactly one `entryable` type (Transaction, Trade, or Valuation) [app/models/entry.rb:23-23]().

| System Concept | Code Entity | File Location |
| :--- | :--- | :--- |
| Entry (generic) | `Entry` class | [app/models/entry.rb:1-1]() |
| Transaction entry | `Transaction` model + `entryable` | [app/models/transaction.rb:1-1]() |
| Trade entry | `Trade` model + `entryable` | [app/models/trade.rb:1-1]() |
| Valuation entry | `Valuation` model + `entryable` | [app/models/entry.rb:23-23]() |

#### Structural relationships:
- `Entry` belongs to an `Account` and optionally to a `Transfer`, `Import`, `parent_entry`, or `AccountStatement` [app/models/entry.rb:11-15]().
- `Entry` has one `entryable` delegated type instance [app/models/entry.rb:23-23]().
- `Entry` supports hierarchical splitting via `parent_entry` and `child_entries` [app/models/entry.rb:14-21]().

**Diagram: Natural Language Space to Code Entity Space**

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        Categorization["User categorizes transactions"]
        PendingData["Provider syncs pending data"]
        InvestmentTrade["User records a stock buy/sell trade"]
        BalanceReconciliation["User reconciles account balance via valuation"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        TransactionsController["TransactionsController<br>(app/controllers/transactions_controller.rb)"]
        EntryModel["Entry Model<br>(app/models/entry.rb)"]
        TransactionModel["Transaction Model<br>(app/models/transaction.rb)"]
        TradeModel["Trade Model<br>(app/models/trade.rb)"]
        ValuationController["ValuationsController<br>(app/controllers/valuations_controller.rb)"]
        PendingScope["Transaction.pending scope<br>(app/models/transaction.rb:109-112)"]
    end

    Categorization -->|HTTP PATCH /transactions/:id| TransactionsController
    TransactionsController -->|Updates| TransactionModel
    PendingData -->|Queries pending entries| PendingScope
    InvestmentTrade -->|Creates entry with trade| EntryModel
    EntryModel -->|Delegates to| TradeModel
    BalanceReconciliation -->|HTTP POST /valuations| ValuationController
    EntryModel -->|Delegates to| TransactionModel
    EntryModel -->|Delegates to| ValuationController
```
Sources: [app/models/entry.rb:1-25](), [app/models/transaction.rb:1-2](), [app/controllers/transactions_controller.rb:157-183](), [app/models/transaction.rb:109-112]()

---

## Entry Model Details

The `Entry` model acts as the canonical entity for all types of financial entries.

### Key Attributes and Validations

- **`amount` and `currency`**: Handled via the `Monetizable` concern to provide currency-aware arithmetic [app/models/entry.rb:2-9]().
- **Date and uniqueness**:
  - `date` must be present and not earlier than a min supported system date [app/models/entry.rb:26-28]().
  - Valuations enforce uniqueness scoped by `date`, `account_id`, and `entryable_type` [app/models/entry.rb:27-27]().
  - Uniqueness of `external_id` scoped by `account_id` and `source` avoids duplicated records from sync providers [app/models/entry.rb:29-29]().
- **Splitting**: Supports hierarchical splitting of transactions via `parent_entry` link [app/models/entry.rb:14-21](). Split children must match the parent's date [app/models/entry.rb:32-32]().

### Scopes and Filters

- **Visibility**: `visible` scope filters entries with account statuses `draft` or `active` [app/models/entry.rb:36-38]().
- **Chronological Ordering**: Custom ordering ensures Valuations are pushed to the end of the day using raw SQL CASE [app/models/entry.rb:40-56]().
- **Pending Transactions**: Managed by filtering entries backed by `Transaction` entries marked pending by providers [app/models/entry.rb:65-69]().
- **Uncategorized Transactions**: The `uncategorized_transactions` scope identifies `Transaction` entries that are not transfers, not excluded, and lack a `category_id` [app/models/entry.rb:104-111]().

Sources: [app/models/entry.rb:1-120](), [app/models/transaction.rb:109-112]()

---

## Transactions: Behavior and Business Rules

The `Transaction` model mixes in several concerns: `Entryable`, `Transferable`, `Ruleable`, and `Splittable` [app/models/transaction.rb:1-2]().

### Transaction Kinds and Budgeting

Transaction kinds define how the transaction behaves in budgeting and analytics [app/models/transaction.rb:70-77]():

| Kind | Description | Budget Included? |
| :--- | :--- | :--- |
| `standard` | Normal income or expense | Yes |
| `funds_movement` | Transfers between accounts | No |
| `cc_payment` | Credit card payment, offsets other expenses | No |
| `loan_payment` | Loan payments, treated as expenses | Yes |
| `one_time` | One-time expenses/incomes, excluded from averages | No |
| `investment_contribution` | Transfer to investment/crypto, treated as expense | Yes |

Sources: [app/models/transaction.rb:70-86]()

### Pending and Duplicate Handling

- **Pending Detection**: The system recognizes pending flags in the `extra` JSONB field from providers like Plaid, SimpleFin, Akahu, Up Bank, and Redbark [app/models/transaction.rb:98-105, 157-164](). The `Transaction::PENDING_CHECK_SQL` constant provides a SQL fragment for efficient querying of pending transactions [app/models/transaction.rb:102-105]().
- **Duplicate Detection**: Potential duplicates between pending and posted transactions are detected by fuzzy matching. The `Entry.reconcile_pending_duplicates` method allows retroactive cleanup of duplicates [app/models/entry.rb:156-172](). The UI displays a warning when a possible duplicate is detected [app/views/transactions/show.html.erb:10-50]().
- **Stale Pending**: The system can automatically exclude pending transactions that never post after a set period (default 8 days) [app/models/entry.rb:131-146]().

### Multi-Currency and Exchange Rates

Transactions optionally store an `exchange_rate` in the `extra` JSONB attribute [app/models/transaction.rb:33-35](). Normalization ensures the rate is a finite numeric value greater than zero [app/models/transaction.rb:37-51, 57-66](). The transaction form includes tabs for manual rate entry or calculation from a destination amount [app/views/transactions/_form.html.erb:48-87]().

### Attachments

Transactions can have multiple file attachments (receipts, invoices) using Active Storage [app/models/transaction.rb:11-16](). These are validated for content type (images, PDFs) and size (up to 10MB each), with a maximum of 10 attachments per transaction [app/models/transaction.rb:19-26](). The UI includes an attachments section for viewing and managing these files [app/views/transactions/show.html.erb:137-139]().

Sources: [app/models/transaction.rb:1-190](), [app/models/entry.rb:131-172](), [app/views/transactions/_form.html.erb:48-87](), [app/views/transactions/show.html.erb:10-50, 137-139]()

---

## Trades and Valuations

### Trades (Investment Events)

Trades represent activities like buying/selling securities.
- **Security Resolution**: Trades link to `Security` records via `security_id` stored in `extra` [app/models/transaction.rb:166-177]().
- **Activity Labels**: Investment activities are categorized using labels such as "Buy", "Sell", "Dividend", etc. [app/models/transaction.rb:89-92]().
- **UI Integration**: The UI allows converting standard transactions into trades for better portfolio tracking [app/views/transactions/show.html.erb:84-86]().

### Valuations (Balance Snapshots)

Valuations serve as manual account balance fixes.
- **Uniqueness**: Only one valuation is permitted per account per day [app/models/entry.rb:27-27]().
- **Ordering**: In chronological lists, valuations are sorted to appear at the end of the day [app/models/entry.rb:40-56]().

Sources: [app/models/transaction.rb:89-177](), [app/models/entry.rb:23-56]()

---

## Search and UI Flow

The `TransactionsController` handles the `index` action, which includes searching via `Transaction::Search`, pagination via `pagy`, and preloading of split parent data to avoid N+1 queries [app/controllers/transactions_controller.rb:20-67]().

**Diagram: Entry Creation Flow**

```mermaid
sequenceDiagram
    participant User as "User / API Client"
    participant Controller as "TransactionsController (app/controllers/transactions_controller.rb)"
    participant EntryModel as "Entry (app/models/entry.rb)"
    participant TransactionModel as "Transaction (app/models/transaction.rb)"
    participant SyncJob as "SyncJob"

    User->>Controller: POST /transactions (entry_params)
    Controller->>EntryModel: new(entry_params)
    EntryModel->>TransactionModel: new(entryable_attributes)
    EntryModel->>EntryModel: save
    EntryModel-->>Controller: success
    Controller->>SyncJob: perform_later (sync_account_later)
    Controller-->>User: Redirect to Account Path
```

Sources: [app/controllers/transactions_controller.rb:124-155](), [app/models/entry.rb:23-24]()

---

## Summary Table of Key Classes

| Class | Responsibility | Key File |
| :--- | :--- | :--- |
| `Entry` | Generic metadata and polymorphic delegation | [app/models/entry.rb]() |
| `Transaction` | Income, expenses, and budgeting logic | [app/models/transaction.rb]() |
| `Trade` | Security buy/sell and investment tracking | [app/models/trade.rb]() |
| `Valuation` | Point-in-time balance reconciliation | [app/models/entry.rb:23-23]() |
| `TransactionsController` | CRUD and search for transactions | [app/controllers/transactions_controller.rb]() |
| `Transaction::Search` | Filtering and searching logic for transactions | [app/controllers/transactions_controller.rb:23-23]() |
| `BulkUpdatesController` | Batch editing of multiple transactions | [app/controllers/transactions/bulk_updates_controller.rb]() |

Sources: [app/models/entry.rb:1-25](), [app/models/transaction.rb:1-2](), [app/controllers/transactions_controller.rb:1-29]()

---

# Page: Account Type System & Polymorphism

# Account Type System & Polymorphism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/controllers/concerns/accountable_resource.rb](app/controllers/concerns/accountable_resource.rb)
- [app/controllers/investments_controller.rb](app/controllers/investments_controller.rb)
- [app/controllers/loans_controller.rb](app/controllers/loans_controller.rb)
- [app/controllers/properties_controller.rb](app/controllers/properties_controller.rb)
- [app/controllers/vehicles_controller.rb](app/controllers/vehicles_controller.rb)
- [app/models/account.rb](app/models/account.rb)
- [app/models/concerns/accountable.rb](app/models/concerns/accountable.rb)
- [app/models/depository.rb](app/models/depository.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/models/investment.rb](app/models/investment.rb)
- [app/models/loan.rb](app/models/loan.rb)
- [app/models/other_asset.rb](app/models/other_asset.rb)
- [app/models/other_liability.rb](app/models/other_liability.rb)
- [app/models/plaid_account/type_mappable.rb](app/models/plaid_account/type_mappable.rb)
- [app/models/property.rb](app/models/property.rb)
- [app/models/vehicle.rb](app/models/vehicle.rb)
- [app/views/accounts/_account.html.erb](app/views/accounts/_account.html.erb)
- [app/views/accounts/_account_type.html.erb](app/views/accounts/_account_type.html.erb)
- [app/views/accounts/_form.html.erb](app/views/accounts/_form.html.erb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/new/_container.html.erb](app/views/accounts/new/_container.html.erb)
- [app/views/accounts/new/_method_selector.html.erb](app/views/accounts/new/_method_selector.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [app/views/accounts/show/_header.html.erb](app/views/accounts/show/_header.html.erb)
- [app/views/credit_cards/new.html.erb](app/views/credit_cards/new.html.erb)
- [app/views/cryptos/_form.html.erb](app/views/cryptos/_form.html.erb)
- [app/views/cryptos/new.html.erb](app/views/cryptos/new.html.erb)
- [app/views/depositories/new.html.erb](app/views/depositories/new.html.erb)
- [app/views/investments/_form.html.erb](app/views/investments/_form.html.erb)
- [app/views/investments/new.html.erb](app/views/investments/new.html.erb)
- [app/views/loans/_form.html.erb](app/views/loans/_form.html.erb)
- [app/views/loans/new.html.erb](app/views/loans/new.html.erb)
- [app/views/plaid_items/edit.html.erb](app/views/plaid_items/edit.html.erb)
- [app/views/plaid_items/new.html.erb](app/views/plaid_items/new.html.erb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/locales/views/cryptos/en.yml](config/locales/views/cryptos/en.yml)
- [config/locales/views/investments/en.yml](config/locales/views/investments/en.yml)
- [config/locales/views/loans/en.yml](config/locales/views/loans/en.yml)
- [config/locales/views/properties/en.yml](config/locales/views/properties/en.yml)
- [config/routes.rb](config/routes.rb)
- [db/migrate/20241122183828_change_loan_interest_rate_precision.rb.rb](db/migrate/20241122183828_change_loan_interest_rate_precision.rb.rb)
- [db/migrate/20250405210514_add_initial_balance_field.rb](db/migrate/20250405210514_add_initial_balance_field.rb)
- [db/schema.rb](db/schema.rb)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/controllers/loans_controller_test.rb](test/controllers/loans_controller_test.rb)
- [test/controllers/properties_controller_test.rb](test/controllers/properties_controller_test.rb)
- [test/fixtures/accounts.yml](test/fixtures/accounts.yml)
- [test/interfaces/accountable_resource_interface_test.rb](test/interfaces/accountable_resource_interface_test.rb)
- [test/models/account_test.rb](test/models/account_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)
- [test/models/investment_test.rb](test/models/investment_test.rb)
- [test/models/loan_test.rb](test/models/loan_test.rb)
- [test/models/plaid_account/type_mappable_test.rb](test/models/plaid_account/type_mappable_test.rb)
- [test/system/accounts_test.rb](test/system/accounts_test.rb)

</details>



The Sure personal finance application employs a polymorphic Account model to represent various types of financial accounts within a unified data structure. These include typical asset accounts such as Depository, Investment, Crypto, Property, and Vehicle accounts as well as liability accounts like CreditCard, Loan, and OtherLiability. This system allows Sure to maintain a consistent interface to accounts while supporting type-specific behaviors and metadata. Polymorphism is implemented using Rails' `delegated_type` feature, enabling seamless delegation of behavior to specialized `accountable` classes.

## Delegated Type Architecture

### Core Pattern

The core polymorphism mechanism uses Rails' `delegated_type` to connect the `Account` model to one of many concrete accountable types. This pattern facilitates the extension of account functionality while preserving a consistent centralized interface.

- The main polymorphic model is `Account` [app/models/account.rb:1]().
- The polymorphic association is declared with `delegated_type :accountable` and limited to predefined types `Accountable::TYPES` [app/models/account.rb:98-99]().
- Concrete accountable classes include asset types like `Depository`, `Investment`, `Crypto`, `Property`, `Vehicle`, and `OtherAsset` as well as liability types such as `CreditCard`, `Loan`, and `OtherLiability` [app/models/concerns/accountable.rb:4-18]().

**Diagram: Account Polymorphism and Delegated Types**

```mermaid
graph TB
    Account["Account Model<br/>(app/models/account.rb)"]

    subgraph "Asset Accountables"
        Depository["Depository<br/>(app/models/depository.rb)"]
        Investment["Investment<br/>(app/models/investment.rb)"]
        Crypto["Crypto<br/>(app/models/crypto.rb)"]
        Property["Property<br/>(app/models/property.rb)"]
        Vehicle["Vehicle<br/>(app/models/vehicle.rb)"]
        OtherAsset["OtherAsset<br/>(app/models/other_asset.rb)"]
    end

    subgraph "Liability Accountables"
        CreditCard["CreditCard<br/>(app/models/credit_card.rb)"]
        Loan["Loan<br/>(app/models/loan.rb)"]
        OtherLiability["OtherLiability<br/>(app/models/other_liability.rb)"]
    end

    Account -->|"accountable_type<br/>accountable_id"| Depository
    Account -->|"accountable_type<br/>accountable_id"| Investment
    Account -->|"accountable_type<br/>accountable_id"| Crypto
    Account -->|"accountable_type<br/>accountable_id"| Property
    Account -->|"accountable_type<br/>accountable_id"| Vehicle
    Account -->|"accountable_type<br/>accountable_id"| OtherAsset
    Account -->|"accountable_type<br/>accountable_id"| CreditCard
    Account -->|"accountable_type<br/>accountable_id"| Loan
    Account -->|"accountable_type<br/>accountable_id"| OtherLiability
```
Sources: [app/models/account.rb:98-99](), [app/models/concerns/accountable.rb:4-18]()

### Database Schema

The `accounts` table stores common fields for all account types including:

| Column | Type | Description |
|---|---|---|
| `id` | `uuid` | Unique identifier [db/schema.rb:99]() |
| `family_id` | `uuid` | Foreign key to owning family [db/schema.rb:101]() |
| `name` | `string` | User-visible account name [db/schema.rb:102]() |
| `balance` | `decimal(19,4)` | The account's current balance [db/schema.rb:107]() |
| `cash_balance` | `decimal(19,4)` | Cash portion of balance (used by investments, etc.) [app/models/account.rb:40]() |
| `currency` | `string` | ISO 4217 currency code (e.g., USD) [db/schema.rb:108]() |
| `classification` | `virtual` | Computed column: "asset" or "liability" [db/schema.rb:109]() |
| `accountable_type` | `string` | Concrete subtype (e.g., "Depository", "Loan") [db/schema.rb:105]() |
| `accountable_id` | `uuid` | Foreign key to subtype-specific table [db/schema.rb:106]() |
| `status` | `account_status` | Enum-backed status state machine [db/schema.rb:20](), [app/models/account.rb:143]() |

Sources: [app/models/account.rb:40](), [db/schema.rb:99-109](), [app/models/concerns/accountable.rb:4-18]()

### Implementation Details in `Account`

- The delegated type association is defined with `types: Accountable::TYPES` and `dependent: :destroy` [app/models/account.rb:98]().
- A custom setter for `subtype` ensures the underlying accountable instance is built before assignment [app/models/account.rb:117-125](). This handles mass-assignment ordering where `subtype` arrives before `accountable_type`.
- The `accountable_type=` setter also handles deferred `subtype` assignments, ensuring that if `subtype` is set before `accountable_type`, it is correctly applied once the `accountable` object can be instantiated [app/models/account.rb:130-138](). This is crucial for form submissions where parameters might arrive in a specific order.
- `accepts_nested_attributes_for :accountable` enables nested attribute updates in forms [app/models/account.rb:140]().

Sources: [app/models/account.rb:98-140](), [app/models/account.rb:117-125](), [app/models/account.rb:130-138]()

## Classification System

### Virtual Column Computation

The classification (asset or liability) is computed within PostgreSQL based on the `accountable_type` field [db/schema.rb:109](). This allows for efficient indexing and querying for assets or liabilities without application overhead. Concrete classes implement this via the `Accountable` concern [app/models/concerns/accountable.rb:21-23]().

### Classification Scopes in Account

The `Account` model defines scopes for easy querying by classification:

```ruby
scope :assets, -> { where(classification: "asset") }
scope :liabilities, -> { where(classification: "liability") }
```
Sources: [app/models/account.rb:52-53]()

## Account State Machine

### Status Management with AASM

The lifecycle of an `Account` is controlled by the `AASM` state machine based on the `status` column [app/models/account.rb:143-164]().

- `active`: The default initial state [app/models/account.rb:144]().
- `draft`: Account is in a setup phase [app/models/account.rb:145]().
- `disabled`: Account is archived or hidden [app/models/account.rb:146]().
- `pending_deletion`: Account is queued for background cleanup [app/models/account.rb:147]().

**Diagram: Account Lifecycle State Machine**

```mermaid
stateDiagram-v2
    [*] --> active: "initial state (status)"
    active --> disabled: "disable()"
    active --> pending_deletion: "mark_for_deletion()"
    disabled --> active: "enable()"
    draft --> active: "activate()"
    draft --> pending_deletion: "mark_for_deletion()"
    disabled --> pending_deletion: "mark_for_deletion()"
    pending_deletion --> [*]: "Background cleanup via destroy_later"
```
Sources: [app/models/account.rb:143-164]()

## Account Creation Patterns

### Manual Account Creation

The method `Account.create_and_sync` encapsulates logic for manually creating an account with correct initialization [app/models/account.rb:172-192]().

1.  **Transaction**: Creation is wrapped in a database transaction [app/models/account.rb:181]().
2.  **Opening Balance**: It uses `Account::OpeningBalanceManager` to establish the initial valuation [app/models/account.rb:184]().
3.  **Sync**: It enqueues a background sync job unless explicitly skipped [app/models/account.rb:172]().

**Diagram: Account Initialization Sequence**

```mermaid
sequenceDiagram
    participant Ctrl as "AccountableResource (Concern)"
    participant Acct as "Account Model"
    participant OBM as "Account::OpeningBalanceManager"
    participant Job as "SyncJob (via Syncable)"

    Ctrl->>Acct: "create_and_sync(params, opening_balance_date)"
    Acct->>Acct: "Account.transaction do"
    Acct->>Acct: "account.save!"
    Acct->>OBM: "set_opening_balance(balance, date)"
    OBM->>Acct: "creates opening valuation entry"
    Acct->>Job: "account.sync_later"
    Job-->>Job: "background balance materialization"
    Acct-->>Ctrl: "returns persisted account"
```
Sources: [app/models/account.rb:172-192](), [app/controllers/concerns/accountable_resource.rb:37-59]()

### Account Creation UI Flow

The account creation flow is initiated from the `AccountsController#new` action [app/controllers/accounts_controller.rb:58-63]() and rendered via `app/views/accounts/new.html.erb`. Users select an account type, which then leads to a form that leverages the polymorphic nature of the `Account` model. The actual creation is handled by controllers that include the `AccountableResource` concern.

**Diagram: Account Creation UI Flow**

```mermaid
graph TD
    A["User navigates to /accounts/new"] --> B["AccountsController#new<br/>(app/controllers/accounts_controller.rb)"];
    B --> C["Render: app/views/accounts/new.html.erb"];
    C --> D["Select Account Type<br/>(e.g., 'Depository', 'Investment', 'Property')"];
    D -- "Submits to specific controller (e.g., PropertiesController#create)" --> E["AccountableResource#create<br/>(app/controllers/concerns/accountable_resource.rb)"];
    E --> F["Account.create_and_sync<br/>(app/models/account.rb)"];
    F --> G["Account saved to DB"];
    G --> H["Account.sync_later<br/>(background job)"];
```
Sources: [app/controllers/accounts_controller.rb:58-63](), [app/controllers/concerns/accountable_resource.rb:37-59]()

## Accountable Subtypes & Metadata

### Investment Subtypes

The `Investment` accountable defines extensive subtype metadata capturing regional variations and tax treatment in `Investment::SUBTYPES` [app/models/investment.rb:9-96]().

-   **US Subtypes**: Includes `401k`, `roth_ira`, `hsa`, `529_plan` [app/models/investment.rb:11-25]().
-   **UK Subtypes**: Includes `isa`, `sipp`, `workplace_pension_uk` [app/models/investment.rb:27-30]().
-   **Canada Subtypes**: Includes `tfsa`, `rrsp`, `fhsa` [app/models/investment.rb:32-47]().
-   **India Subtypes**: Includes `nps`, `ppf`, `ssy`, `sgb` [app/models/investment.rb:58-85]().

### Account Statements & Reconciliation

Accounts are linked to `AccountStatement` records, which represent uploaded bank statements [app/models/account.rb:96](). The application tracks coverage and reconciliation status to ensure the ledger matches the official statements [app/models/account.rb:2](). When an account is destroyed, associated statements are moved back to a general inbox [app/models/account.rb:6-9]().

Sources: [app/models/account.rb:6-9](), [app/models/investment.rb:9-96](), [app/models/account.rb:96]()

---

# Page: Provider Integration Architecture

# Provider Integration Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/UI/account/activity_feed.html.erb](app/components/UI/account/activity_feed.html.erb)
- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/controllers/pending_duplicate_merges_controller.rb](app/controllers/pending_duplicate_merges_controller.rb)
- [app/models/account.rb](app/models/account.rb)
- [app/models/account/provider_import_adapter.rb](app/models/account/provider_import_adapter.rb)
- [app/models/account_provider.rb](app/models/account_provider.rb)
- [app/models/depository.rb](app/models/depository.rb)
- [app/models/enable_banking_account/transactions/processor.rb](app/models/enable_banking_account/transactions/processor.rb)
- [app/models/enable_banking_entry/processor.rb](app/models/enable_banking_entry/processor.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/models/family/onchain_wallet_connectable.rb](app/models/family/onchain_wallet_connectable.rb)
- [app/models/onchain_wallet_item.rb](app/models/onchain_wallet_item.rb)
- [app/models/onchain_wallet_item/wallet_linker.rb](app/models/onchain_wallet_item/wallet_linker.rb)
- [app/views/accounts/_account.html.erb](app/views/accounts/_account.html.erb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [app/views/onchain_wallet_items/_wallet_card.html.erb](app/views/onchain_wallet_items/_wallet_card.html.erb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/locales/views/onchain_wallet_items/en.yml](config/locales/views/onchain_wallet_items/en.yml)
- [config/routes.rb](config/routes.rb)
- [db/migrate/20260405120000_add_aspsp_metadata_to_enable_banking.rb](db/migrate/20260405120000_add_aspsp_metadata_to_enable_banking.rb)
- [db/schema.rb](db/schema.rb)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/controllers/onchain_wallet_items_controller_test.rb](test/controllers/onchain_wallet_items_controller_test.rb)
- [test/fixtures/accounts.yml](test/fixtures/accounts.yml)
- [test/models/account/provider_import_adapter_test.rb](test/models/account/provider_import_adapter_test.rb)
- [test/models/account_test.rb](test/models/account_test.rb)
- [test/models/enable_banking_account/transactions/processor_test.rb](test/models/enable_banking_account/transactions/processor_test.rb)
- [test/models/enable_banking_entry/processor_test.rb](test/models/enable_banking_entry/processor_test.rb)
- [test/models/enable_banking_item/importer_dedup_test.rb](test/models/enable_banking_item/importer_dedup_test.rb)
- [test/models/enable_banking_item/importer_id_less_test.rb](test/models/enable_banking_item/importer_id_less_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)
- [test/models/onchain_wallet_account_test.rb](test/models/onchain_wallet_account_test.rb)
- [test/models/onchain_wallet_item/wallet_linker_test.rb](test/models/onchain_wallet_item/wallet_linker_test.rb)
- [test/models/onchain_wallet_item_test.rb](test/models/onchain_wallet_item_test.rb)
- [test/models/transaction/merge_with_duplicate_test.rb](test/models/transaction/merge_with_duplicate_test.rb)

</details>



This page describes the polymorphic provider integration system that connects Sure's unified `Account` model to external financial data providers. The architecture enables Sure to support numerous financial data sources while maintaining a consistent internal data model and seamless integration.

---

## Polymorphic Join Table Pattern

Sure employs a polymorphic join table pattern via the `AccountProvider` model to link the unified `Account` model with provider-specific account models. This approach avoids cluttering the main `accounts` table with provider-specific foreign keys and allows linking one `Account` to multiple provider accounts if needed.

### AccountProvider Join Table

- The `AccountProvider` model acts as the join table and includes:
  - `account_id`: points to the internal Sure account [db/schema.rb:25]().
  - `provider_type`: the polymorphic provider model class name (e.g., `"PlaidAccount"`, `"SimplefinAccount"`, `"UpAccount"`, `"BrexAccount"`, `"QuestradeAccount"`, `"WiseAccount"`, `"OnchainWalletAccount"`) [db/schema.rb:26]().
  - `provider_id`: the ID of the provider-specific account record [db/schema.rb:27]().
- A composite uniqueness constraint ensures each provider account maps to exactly one internal `Account` [db/schema.rb:30-31]().

This structure allows flexibility to integrate many providers while keeping a clean, scalable schema. For instance, when a provider-specific account is processed, the system ensures an `AccountProvider` link exists to the parent `Account`.

Sources: [db/schema.rb:24-32](), [app/models/account.rb:55-59](), [app/models/account/provider_import_adapter.rb:33-38]()

### AccountProvider Relationship Diagram

```mermaid
erDiagram
    "Account" ||--o{ "AccountProvider" : "has_many"
    "AccountProvider" }o--|| "PlaidAccount" : "provider (polymorphic)"
    "AccountProvider" }o--|| "SimplefinAccount" : "provider (polymorphic)"
    "AccountProvider" }o--|| "UpAccount" : "provider (polymorphic)"
    "AccountProvider" }o--|| "BrexAccount" : "provider (polymorphic)"
    "AccountProvider" }o--|| "QuestradeAccount" : "provider (polymorphic)"
    "AccountProvider" }o--|| "WiseAccount" : "provider (polymorphic)"
    "AccountProvider" }o--|| "OnchainWalletAccount" : "provider (polymorphic)"
    
    "Account" {
        uuid id
        string name
        string accountable_type
    }
    
    "AccountProvider" {
        uuid id
        uuid account_id
        string provider_type
        uuid provider_id
    }
    
    "PlaidAccount" {
        uuid id
        string plaid_account_id
    }
```

Sources: [db/schema.rb:24-32](), [app/models/account.rb:18-38](), [app/models/account/provider_import_adapter.rb:33-38]()

---

## Provider-Specific Data Models

The system models external providers using two primary data entities:

### Provider Item Models

*Items* represent authenticated connections to financial institutions and store API credentials and metadata. They typically include:

- **Encrypted credentials**: sensitive fields like `access_token` are protected via `ActiveRecord` encryption.
- **Synchronization logic**: items include the `Syncable` concern to manage background updates.
- **Institutional metadata**: storage of raw payloads, institution colors, and logos.
- **Associations**: mapping to many provider accounts.

#### Examples of Provider Items:

| Provider | Item Model | Role |
|---|---|---|
| Plaid | `PlaidItem` | Holds access tokens and connection metadata for Plaid |
| SimpleFin | `SimplefinItem` | Manages tokens and institutional data for SimpleFin |
| Up Bank | `UpItem` | Manages API tokens for Australian Up Bank accounts |
| Akahu | `AkahuItem` | New Zealand open banking integration |
| Redbark | `RedbarkItem` | Australian CDR open banking integration [app/models/family.rb:9]() |
| On-chain | `OnchainWalletItem` | Manages crypto wallet addresses and on-chain data [app/models/onchain_wallet_item.rb:1-5]() |

Sources: [app/models/family.rb:3-10](), [app/controllers/accounts_controller.rb:16-37](), [app/models/onchain_wallet_item.rb:1-5]()

---

### Provider Account Models

*Accounts* represent individual financial accounts within a provider item (e.g., bank accounts, credit cards, investment accounts).

- Provider accounts store raw snapshots of external data and identifiers unique to the provider (e.g., `plaid_account_id`).
- Each provider account connects via an `AccountProvider` record to the internal unified `Account` [app/models/account/provider_import_adapter.rb:33-38]().

#### Provider Account Mapping Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        BankConnection["Bank Connection (Item)"]
        RemoteAccount["Remote Provider Account"]
        LocalAccount["Sure Account"]
    end

    subgraph "Code Entity Space"
        PItem["PlaidItem"]
        PAccount["PlaidAccount"]
        AP["AccountProvider (app/models/account_provider.rb)"]
        Acc["Account (app/models/account.rb)"]
    end

    BankConnection --- PItem
    RemoteAccount --- PAccount
    LocalAccount --- Acc

    PItem -- "has_many" --> PAccount
    PAccount -- "has_one :account_provider" --> AP
    AP -- "belongs_to :account" --> Acc
```

Sources: [app/models/account.rb:98-100](), [app/models/account/provider_import_adapter.rb:33-38](), [app/controllers/accounts_controller.rb:16-37]()

---

## Normalization and Import Adapter

To integrate provider-specific transactions into the unified domain, Sure uses the `Account::ProviderImportAdapter`. This adapter serves as the translation layer between raw provider data and the internal `Entry` system.

### Key Transaction Import Flow

1.  **Initialization:** Initialized with a target Sure `Account` [app/models/account/provider_import_adapter.rb:4-7]().
2.  **Deduplication:** Before creating a new record, the adapter searches for manual or CSV entries that match the date, amount, and currency. If found, it "claims" the existing record by assigning the `external_id` and `source` [app/models/account/provider_import_adapter.rb:86-101]().
3.  **Protection Check:** If a transaction has been modified by a user (`user_modified`) or is marked as `import_locked`, the sync will skip overwriting its core attributes, though it may update the "pending" status if the provider now reports it as booked [app/models/account/provider_import_adapter.rb:61-80]().
4.  **Pending Reconciliation:** Handles the transition from pending to posted. It uses provider-specific IDs (like Plaid's `pending_transaction_id`) or exact amount matches to update a pending entry to a "booked" state rather than creating a duplicate [app/models/account/provider_import_adapter.rb:103-133]().

Sources: [app/models/account/provider_import_adapter.rb:29-135]()

---

## Sync Orchestration

Synchronization is managed via the `Sync` model and `Syncable` concern.

1.  **Triggering:** Syncs can be triggered for a whole family, a provider item, or an individual account. Manual accounts just need balance materialization, while linked accounts trigger syncs for their associated provider items [app/controllers/accounts_controller.rb:131-144]().
2.  **State Machine:** The `Account` model uses `AASM` to manage states: `active`, `draft`, `disabled`, or `pending_deletion` [app/models/account.rb:143-164]().
3.  **Hierarchy:** Provider item syncs act as parents. When an individual account is synced, the controller iterates through its `account_providers` and triggers `sync_later` on the parent item adapters [app/controllers/accounts_controller.rb:136-139]().

Sources: [app/models/account.rb:143-164](), [app/controllers/accounts_controller.rb:131-147](), [app/models/family.rb:2-10]()

---

## Provider Implementation Details

### Multi-Provider Dashboard
The `AccountsController#index` builds a comprehensive view of all connected items, including Plaid, SimpleFin, Lunchflow, Redbark, Akahu, Up, Enable Banking, Coinstats, Mercury, Brex, Coinbase, Snaptrade, IBKR, Indexa Capital, Sophtron, On-chain Wallets, Binance, Kraken, Questrade, and Wise [app/controllers/accounts_controller.rb:16-37]().

### On-chain Wallet Integration
On-chain wallets are unique as they aggregate multiple addresses. The `AccountsController` handles visibility logic, ensuring members only see wallet accounts that have been explicitly shared with them [app/controllers/accounts_controller.rb:39-46]().

Sources: [app/controllers/accounts_controller.rb:8-56](), [app/models/family.rb:3-10]()

---

# Summary

The Provider Integration Architecture provides a scalable and extensible layer that:

-   Maps heterogeneous external data to a unified internal model using the `AccountProvider` polymorphic join.
-   Ensures data integrity through the `Account::ProviderImportAdapter`, which handles deduplication, user protection, and pending reconciliation.
-   Orchestrates complex multi-account updates using a centralized controller logic and the `Syncable` concern.
-   Supports a wide array of global and specialized financial providers within a single interface.

Sources: [app/models/account/provider_import_adapter.rb:1-135](), [app/controllers/accounts_controller.rb:1-150](), [app/models/account.rb:1-164]()

---

# Page: Background Job & Sync System

# Background Job & Sync System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/.bashrc](.devcontainer/.bashrc)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.ruby-version](.ruby-version)
- [Dockerfile](Dockerfile)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [Procfile.dev](Procfile.dev)
- [app/controllers/concerns/auto_sync.rb](app/controllers/concerns/auto_sync.rb)
- [app/controllers/plaid_items_controller.rb](app/controllers/plaid_items_controller.rb)
- [app/controllers/webhooks_controller.rb](app/controllers/webhooks_controller.rb)
- [app/javascript/controllers/plaid_controller.js](app/javascript/controllers/plaid_controller.js)
- [app/jobs/application_job.rb](app/jobs/application_job.rb)
- [app/jobs/destroy_job.rb](app/jobs/destroy_job.rb)
- [app/jobs/family_data_export_job.rb](app/jobs/family_data_export_job.rb)
- [app/jobs/identify_recurring_transactions_job.rb](app/jobs/identify_recurring_transactions_job.rb)
- [app/jobs/import_job.rb](app/jobs/import_job.rb)
- [app/jobs/sync_cleaner_job.rb](app/jobs/sync_cleaner_job.rb)
- [app/jobs/sync_job.rb](app/jobs/sync_job.rb)
- [app/jobs/user_purge_job.rb](app/jobs/user_purge_job.rb)
- [app/models/category_import.rb](app/models/category_import.rb)
- [app/models/concerns/syncable.rb](app/models/concerns/syncable.rb)
- [app/models/family/plaid_connectable.rb](app/models/family/plaid_connectable.rb)
- [app/models/family_export.rb](app/models/family_export.rb)
- [app/models/import_session.rb](app/models/import_session.rb)
- [app/models/merchant_import.rb](app/models/merchant_import.rb)
- [app/models/plaid_item.rb](app/models/plaid_item.rb)
- [app/models/plaid_item/webhook_processor.rb](app/models/plaid_item/webhook_processor.rb)
- [app/models/provider/plaid.rb](app/models/provider/plaid.rb)
- [app/models/provider/plaid_sandbox.rb](app/models/provider/plaid_sandbox.rb)
- [app/models/rule_import.rb](app/models/rule_import.rb)
- [app/models/sync.rb](app/models/sync.rb)
- [bin/docker-entrypoint](bin/docker-entrypoint)
- [config/database.yml](config/database.yml)
- [config/initializers/codespaces.rb](config/initializers/codespaces.rb)
- [config/locales/views/plaid_items/en.yml](config/locales/views/plaid_items/en.yml)
- [config/puma.rb](config/puma.rb)
- [config/schedule.yml](config/schedule.yml)
- [db/migrate/20250518181619_add_auto_sync_preference_to_family.rb](db/migrate/20250518181619_add_auto_sync_preference_to_family.rb)
- [test/controllers/concerns/auto_sync_test.rb](test/controllers/concerns/auto_sync_test.rb)
- [test/controllers/plaid_items_controller_test.rb](test/controllers/plaid_items_controller_test.rb)
- [test/interfaces/syncable_interface_test.rb](test/interfaces/syncable_interface_test.rb)
- [test/jobs/application_job_test.rb](test/jobs/application_job_test.rb)
- [test/jobs/destroy_job_test.rb](test/jobs/destroy_job_test.rb)
- [test/jobs/family_data_export_job_test.rb](test/jobs/family_data_export_job_test.rb)
- [test/jobs/identify_recurring_transactions_job_test.rb](test/jobs/identify_recurring_transactions_job_test.rb)
- [test/models/category_import_test.rb](test/models/category_import_test.rb)
- [test/models/family_export_test.rb](test/models/family_export_test.rb)
- [test/models/import_session_test.rb](test/models/import_session_test.rb)
- [test/models/plaid_item_test.rb](test/models/plaid_item_test.rb)
- [test/models/provider/plaid_test.rb](test/models/provider/plaid_test.rb)
- [test/models/rule_import_test.rb](test/models/rule_import_test.rb)
- [test/models/sync_test.rb](test/models/sync_test.rb)

</details>



## Purpose & Scope

This document describes the asynchronous background job infrastructure and the data synchronization architecture in Sure. It covers the Sidekiq-driven job processing framework, the `Sync` lifecycle managed by the `Syncable` concern, provider-specific synchronization logic, and how asynchronous data syncs propagate state and results through parent-child relationships.

---

## Background Job Infrastructure

Sure uses **Sidekiq** for asynchronous job processing. Sidekiq workers handle time-consuming tasks like data synchronization, account imports, recurring transaction detection, data cleanup, and financial insights generation in the background to keep the web application responsive.

### Components

| Component | Role | Code References |
|-----------|------|-----------------|
| **Sidekiq** | Main background job execution engine | [Gemfile:35-35]() |
| **Redis** | Sidekiq's queue and job store backend | [Gemfile:10-10](), [.devcontainer/docker-compose.yml:14-14]() |
| **Sidekiq-Cron** | Scheduling recurring tasks | [Gemfile:36-36](), [config/schedule.yml:1-68]() |
| **PostgreSQL** | Primary application database | [Gemfile:9-9](), [config/database.yml:1-20]() |

The application is configured to use Sidekiq for background processing. The infrastructure is defined in the `Gemfile` with `sidekiq`, `sidekiq-cron`, and `sidekiq-unique-jobs` [Gemfile:35-37](). In containerized development environments, a dedicated `worker` service runs `bundle exec sidekiq` [.devcontainer/docker-compose.yml:36-49]().

### Job Scheduling & Enqueuing

Background jobs are typically enqueued via Rails' `ActiveJob` interface. Recurring tasks are managed via `config/schedule.yml`, including:
- **SyncHourlyJob**: Syncs provider items that opt-in to hourly syncing [config/schedule.yml:22-27]().
- **SyncCleanerJob**: Cleans up stale syncs every hour [config/schedule.yml:10-14]().
- **GenerateInsightsJob**: Daily generation of financial insights [config/schedule.yml:58-63]().
- **SweepExpiredGoalPledgesJob**: Runs every 15 minutes to mark pledges as expired [config/schedule.yml:64-68]().

**Sources:** [Gemfile:33-37](), [config/schedule.yml:1-68](), [.devcontainer/docker-compose.yml:36-49](), [app/models/concerns/syncable.rb:73-73]()

---

## Sync Architecture Overview

Synchronization coordinates pulling external financial data into Sure for accounts, transactions, holdings, and balances. This sync system is modeled to support async execution, hierarchical grouping, and state tracking.

### High-Level Sync Flow

The following diagram maps user-triggered and system-triggered sync invocations through to the async job processor and sync state machine:

```mermaid
graph TB
    subgraph "Triggers"
        SyncHourly["SyncHourlyJob\n(config/schedule.yml:22-27)"]
        UserAction["Manual Sync Action\n(sync_later)"]
        Webhooks["WebhooksController\n(app/controllers/webhooks_controller.rb)"]
    end

    subgraph "Syncable Models"
        Family["Family Model"]
        Account["Account Model"]
        PlaidItem["PlaidItem Model\n(app/models/plaid_item.rb)"]
    end

    subgraph "Code Entities"
        SyncableConcern["Syncable Concern\n(app/models/concerns/syncable.rb)"]
        SyncModel["Sync ActiveRecord Model\n(app/models/sync.rb)"]
        SyncJobEntity["SyncJob"]
        AASM["AASM State Machine\n(app/models/sync.rb:31-56)"]
        PerformSync["Sync#perform\n(app/models/sync.rb:179-223)"]
    end

    SyncHourly -->|sync_later| SyncableConcern
    UserAction -->|sync_later| SyncableConcern
    Webhooks -->|sync_later| SyncableConcern

    Family -->|includes| SyncableConcern
    Account -->|includes| SyncableConcern
    PlaidItem -->|includes| SyncableConcern

    SyncableConcern -->|"creates Sync record"| SyncModel
    SyncableConcern -->|"enqueues"| SyncJobEntity
    SyncJobEntity -->|"calls Sync#perform"| SyncModel
    SyncModel -->|"manages states"| AASM
    SyncModel -->|"delegates to syncable.perform_sync"| PerformSync
```

**Sources:** [app/models/sync.rb:31-56](), [app/models/concerns/syncable.rb:1-121](), [config/schedule.yml:22-27](), [app/models/sync.rb:179-223]()

---

## Syncable Interface

The `Syncable` concern [app/models/concerns/syncable.rb:1-121]() is included by models that support asynchronous syncing. It provides:

- A collection association `syncs` to track sync history [app/models/concerns/syncable.rb:5-5]().
- The `sync_later` method to create or reuse a recent sync, expanding its sync window if needed [app/models/concerns/syncable.rb:53-79]().
- Methods to check the current status, such as `syncing?` [app/models/concerns/syncable.rb:8-19]() and `sync_error` [app/models/concerns/syncable.rb:93-95]().

### Windowed Sync Expansion
To prevent redundant jobs, `sync_later` checks for "visible" syncs (created within the last 5 minutes, defined by `VISIBLE_FOR`) [app/models/sync.rb:7-7](). If one exists, it expands the date window of the existing sync rather than creating a new one [app/models/concerns/syncable.rb:58-65]().

**Sources:** [app/models/concerns/syncable.rb:1-121](), [app/models/sync.rb:6-8](), [app/models/sync.rb:162-164]()

---

## Sync Model & State Machine

The `Sync` model [app/models/sync.rb:1-223]() encapsulates the lifecycle of an asynchronous sync job.

### Sync States & Transitions
The state machine is implemented using **AASM** [app/models/sync.rb:9-9](), [app/models/sync.rb:31-56]().

| State | Description | Transition Event |
| :--- | :--- | :--- |
| `pending` | Initial state upon creation | `start!` |
| `syncing` | Currently being processed by a worker | `complete!` or `fail!` |
| `completed` | Finished successfully | Terminal state |
| `failed` | Encountered an error | Terminal state |
| `stale` | Timed out (older than 24h) | `mark_stale!` |

### Parent-Child Sync Propagation
Syncs are hierarchical [app/models/sync.rb:15-16](). This allows a high-level sync (e.g., a Family sync) to track multiple child syncs (e.g., individual Provider or Account syncs).

- **Hierarchy Support:** A sync can have one `parent` and many `children` [app/models/sync.rb:15-16]().
- **Failure Propagation:** If a child sync fails, the failure can be retrieved via the parent's `sync_error` method [app/models/concerns/syncable.rb:94-94]().
- **Post-Sync Hook:** After a sync completes, it triggers `perform_post_sync` and `broadcast_sync_complete` on the syncable object [app/models/sync.rb:215-217]().

### Automatic Cleanup
A `clean` method marks syncs as `stale` if they remain incomplete for more than 24 hours (`STALE_AFTER`) [app/models/sync.rb:4-4](), [app/models/sync.rb:59-61](). This is executed by the `SyncCleanerJob` [config/schedule.yml:10-14]().

**Sources:** [app/models/sync.rb:1-223](), [app/models/concerns/syncable.rb:93-95](), [config/schedule.yml:10-14]()

---

## Provider-Specific Sync Logic

Each `Syncable` model (e.g., `PlaidItem`) implements specific synchronization logic by defining a `Syncer` class or implementing `perform_sync`.

### Example: PlaidItem Sync

The `PlaidItem` model manages the connection to Plaid and orchestrates data imports.

```mermaid
graph TD
    PlaidItem["PlaidItem\n(app/models/plaid_item.rb)"] -- "includes Syncable" --> SyncableConcern["Syncable Concern"]
    SyncableConcern -- "delegates perform_sync to" --> PlaidItemModel["PlaidItem#perform_sync"]

    PlaidItemModel -- "calls" --> PlaidImporter["PlaidItem::Importer\n(app/models/plaid_item.rb:72-74)"]
    PlaidImporter -- "fetches data from" --> PlaidAPI["Provider::Plaid\n(app/models/provider/plaid.rb)"]

    PlaidImporter -- "updates Account data" --> Account["Account Model"]
    PlaidImporter -- "schedules child syncs" --> AccountSyncs["Account#sync_later\n(app/models/plaid_item.rb:86-94)"]
```

When a `PlaidItem` sync is triggered:
1. `Sync#perform` calls `syncable.perform_sync(self)` [app/models/sync.rb:208-208]().
2. The `PlaidItem` uses `PlaidItem::Importer` to fetch the latest data [app/models/plaid_item.rb:72-74]().
3. It processes accounts via `PlaidAccount::Processor` [app/models/plaid_item.rb:79-83]().
4. Finally, it schedules child syncs for individual accounts to calculate historical balances, passing itself as the `parent_sync` [app/models/plaid_item.rb:86-94]().

**Sources:** [app/models/plaid_item.rb:1-152](), [app/models/sync.rb:179-223](), [app/models/provider/plaid.rb:1-212]()

---

## Data Lifecycle & Maintenance Jobs

The background system handles several critical maintenance tasks governed by `config/schedule.yml`.

- **Market Data Import**: `ImportMarketDataJob` runs daily at market close to fetch security prices [config/schedule.yml:1-9]().
- **Property Valuations**: `SyncPropertyValuationsJob` refreshes AVM data monthly to stay within provider request caps [config/schedule.yml:28-32]().
- **Cleanup Jobs**:
    - `DataCleanerJob`: Daily cleanup of expired merchant associations and archived exports [config/schedule.yml:34-39]().
    - `DebugLogCleanupJob`: Daily deletion of debug logs older than 90 days [config/schedule.yml:40-45]().
    - `SweepExpiredGoalPledgesJob`: Runs every 15 minutes to expire goal pledges past their 7-day window [config/schedule.yml:64-68]().
    - `InactiveFamilyCleanerJob`: Daily archival of expired trials [config/schedule.yml:46-51]().

**Sources:** [config/schedule.yml:1-68](), [app/models/sync.rb:59-61]()

---

## Summary of Key Entities

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `Sync` | `app/models/sync.rb` | Persistence and state machine for sync operations. |
| `Syncable` | `app/models/concerns/syncable.rb` | Mixin providing sync capabilities to models. |
| `SyncJob` | `app/jobs/sync_job.rb` | Sidekiq job that executes `Sync#perform`. |
| `PlaidItem` | `app/models/plaid_item.rb` | Handles data retrieval and processing for Plaid connections. |
| `Provider::Plaid` | `app/models/provider/plaid.rb` | Wrapper for the Plaid API client and specific endpoint logic. |
| `SyncCleanerJob` | `app/jobs/sync_cleaner_job.rb` | Maintenance job to reap lost or hung sync processes. |

**Sources:** [app/models/sync.rb:1-223](), [app/models/concerns/syncable.rb:1-121](), [app/models/plaid_item.rb:1-152](), [app/models/provider/plaid.rb:1-212](), [config/schedule.yml:10-14]()

---

# Page: Application Stack & Dependencies

# Application Stack & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/.bashrc](.devcontainer/.bashrc)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.ruby-version](.ruby-version)
- [Dockerfile](Dockerfile)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [Procfile.dev](Procfile.dev)
- [app/controllers/admin/system_health_controller.rb](app/controllers/admin/system_health_controller.rb)
- [app/controllers/application_controller.rb](app/controllers/application_controller.rb)
- [app/helpers/settings_helper.rb](app/helpers/settings_helper.rb)
- [app/jobs/destroy_job.rb](app/jobs/destroy_job.rb)
- [app/jobs/import_job.rb](app/jobs/import_job.rb)
- [app/jobs/sync_job.rb](app/jobs/sync_job.rb)
- [app/jobs/user_purge_job.rb](app/jobs/user_purge_job.rb)
- [app/models/sidekiq_health.rb](app/models/sidekiq_health.rb)
- [app/views/admin/system_health/show.html.erb](app/views/admin/system_health/show.html.erb)
- [app/views/layouts/shared/_htmldoc.html.erb](app/views/layouts/shared/_htmldoc.html.erb)
- [app/views/settings/_section.html.erb](app/views/settings/_section.html.erb)
- [app/views/settings/_settings_nav.html.erb](app/views/settings/_settings_nav.html.erb)
- [app/views/shared/_sidekiq_health_banner.html.erb](app/views/shared/_sidekiq_health_banner.html.erb)
- [bin/docker-entrypoint](bin/docker-entrypoint)
- [config/database.yml](config/database.yml)
- [config/initializers/codespaces.rb](config/initializers/codespaces.rb)
- [config/locales/views/admin/system_health/en.yml](config/locales/views/admin/system_health/en.yml)
- [config/locales/views/shared/en.yml](config/locales/views/shared/en.yml)
- [config/puma.rb](config/puma.rb)
- [test/controllers/admin/system_health_controller_test.rb](test/controllers/admin/system_health_controller_test.rb)
- [test/models/provider/plaid_test.rb](test/models/provider/plaid_test.rb)

</details>



This page documents the complete technology stack powering the Sure application, including the core Rails 8.1 framework, key Ruby gems, external service integrations, and infrastructure dependencies.

---

## Core Application Framework

Sure is built on **Rails 8.1.0** running **Ruby 3.4.9** (as specified in `.ruby-version`), deployed primarily as containerized applications using Docker multi-architecture images.

### Framework Components

| Component | Version | Purpose |
|---|---|---|
| Ruby | 3.4.9 | Programming language runtime [.ruby-version:1]() |
| Rails | ~> 8.1.0 | Web application framework [Gemfile:6]() |
| Puma | >= 7.2.1 | Multi-threaded web server (default port 3000) [Gemfile:13]() |
| Bootsnap | 1.18.6 | Boot time optimizer to speed up application boot [Gemfile:14](), [Gemfile.lock:136]() |
| PostgreSQL | ~> 1.5 (gem "pg") | PostgreSQL database driver [Gemfile:9]() |
| Redis | ~> 5.4 | Redis client for caching and job queueing [Gemfile:10]() |

### Rails Framework Architecture

The application leverages the full Rails 8.1 stack for data management, background processing, request/response lifecycle, and WebSocket support.

**Rails 8.1 Core Components and Data Flow**

```mermaid
graph TB
    subgraph "Rails_8_1_Framework [Gemfile]"
        ActionCable["actioncable<br/>WebSocket connections"]
        ActionMailer["actionmailer<br/>Email delivery"]
        ActionPack["actionpack<br/>Request/Response handling"]
        ActiveJob["activejob<br/>Background jobs"]
        ActiveRecord["activerecord<br/>ORM & Database"]
        ActiveStorage["activestorage<br/>File uploads"]
    end

    subgraph "Web_Server [puma]"
        Puma["Puma Server<br/>Port 3000"]
    end

    subgraph "Data_Layer"
        PostgreSQL[("PostgreSQL DB<br/>DB_HOST")]
        Redis[("Redis Cache/Queue<br/>REDIS_URL")]
        S3[("Object Storage<br/>ACTIVE_STORAGE_SERVICE")]
    end

    Puma --> ActionPack
    ActionPack --> ActiveRecord
    ActionMailer --> ActiveJob
    ActiveJob --> Redis
    ActiveRecord --> PostgreSQL
    ActiveStorage --> S3
    ActionCable --> Redis
```

- `Puma` listens on port 3000 by default, receives HTTP requests, passing them to `ActionPack` for routing, controllers, and views [Gemfile:13](), [Dockerfile:62-63]().
- Background jobs are orchestrated via `ActiveJob` configured with the `:sidekiq` adapter [Gemfile:35]().
- `ActiveRecord` interacts with PostgreSQL for application data persistence [Gemfile:9](). Connection details are managed via `config/database.yml` [config/database.yml:1-20]().
- Uploaded files are managed by `ActiveStorage` which can store files locally or on cloud services like AWS S3 or Google Cloud Storage [Gemfile:54-55]().
- WebSocket connections use `ActionCable`, with Redis as the backing pub/sub adapter [Gemfile.lock:9-13]().

**Sources:** [Gemfile:6-14](), [Gemfile.lock:9-82](), [config/database.yml:1-20](), [Dockerfile:62-63]()

---

## Frontend Technology Stack

Sure's frontend leverages the **Hotwire** ecosystem (Turbo + Stimulus) combined with server-rendered views and modular UI components using `ViewComponent`.

### Key Frontend Dependencies and Relationships

```mermaid
graph LR
    subgraph "View Layer [app/views]"
        ActionView["actionview<br/>ERB Templates"]
        ViewComponent["view_component<br/>app/components/"]
        Lookbook["lookbook<br/>Component preview tool"]
    end

    subgraph "JavaScript Frontend [Hotwire Ecosystem]"
        TurboRails["turbo-rails<br/>Partial page updates & navigation"]
        StimulusRails["stimulus-rails<br/>Reactive JS controllers"]
        HotwireCombobox["hotwire_combobox<br/>Accessible autocomplete"]
    end

    subgraph "Asset Management"
        TailwindCSS["tailwindcss-rails<br/>Utility-first CSS"]
        Propshaft["propshaft<br/>Asset pipeline replacement"]
        LucideRails["lucide-rails<br/>Icon components"]
        Importmap["importmap-rails<br/>Modern JS bundling"]
    end

    ActionView --> ViewComponent
    ViewComponent --> Lookbook
    TurboRails --> StimulusRails
    TailwindCSS --> Propshaft
    ViewComponent --> LucideRails
```

- `ViewComponent` (located under `app/components/`) provides reusable, encapsulated UI components [Gemfile:25]().
- `Lookbook` gem supports component development previews [Gemfile:29]().
- Styling uses `tailwindcss-rails` and `propshaft` for asset management [Gemfile:18-19]().
- Icons are provided by `lucide-rails` [Gemfile:20]().
- The application uses `importmap-rails` to manage JavaScript dependencies without a build step [Gemfile:17]().
- Navigation and layout preferences are managed in `ApplicationController` via mixed-in concerns like `RestoreLayoutPreferences` and `Breadcrumbable` [app/controllers/application_controller.rb:2-3]().

**Sources:** [Gemfile:17-31](), [Gemfile.lock:47-52](), [app/controllers/application_controller.rb:1-13]()

---

## Background Job Processing

All asynchronous job processing uses **Sidekiq**, integrated with Rails `ActiveJob` framework.

| Gem | Description |
|---|---|
| `sidekiq` | Core background job processing engine [Gemfile:35]() |
| `sidekiq-cron` | Scheduled (cron-style) Sidekiq jobs [Gemfile:36]() |
| `sidekiq-unique-jobs` | Ensures uniqueness of Sidekiq jobs to avoid duplicate runs [Gemfile:37]() |
| `connection_pool` | Provides thread-safe connection pooling for Redis clients [Gemfile:34]() |

The application monitors Sidekiq health via the `SidekiqHealth` model, which checks for Redis connectivity and worker heartbeat [app/models/sidekiq_health.rb:1-50](). A banner is surfaced to super-admins if jobs are not being processed [app/views/layouts/shared/_htmldoc.html.erb:42-56]().

**Sources:** [Gemfile:34-37](), [app/models/sidekiq_health.rb:1-50](), [app/views/layouts/shared/_htmldoc.html.erb:42-56]()

---

## Authentication & API Security Stack

Sure supports local and multiple SSO/OAuth authentication strategies along with secure API access.

### Authentication Components

| Component | Purpose |
|---|---|
| `bcrypt` | Password hashing for local auth [Gemfile:60]() |
| `omniauth` | Middleware for multi-provider SSO [Gemfile:94]() |
| `omniauth-google-oauth2` | Google SSO strategy [Gemfile:97]() |
| `omniauth-github` | Github SSO strategy [Gemfile:98]() |
| `omniauth-saml` | SAML protocol for enterprise SSO [Gemfile:99]() |
| `omniauth_openid_connect` | OpenID Connect strategy [Gemfile:96]() |
| `rotp` | TOTP two-factor authentication [Gemfile:86]() |
| `webauthn` | WebAuthn/FIDO passkeys MFA support [Gemfile:88]() |
| `doorkeeper` | OAuth 2 provider gem for API authentication [Gemfile:67]() |
| `rack-attack` | Rate limiting middleware to protect APIs [Gemfile:68]() |
| `pundit` | Authorization via policies [Gemfile:70]() |

The application supports MFA via both `rotp` for traditional TOTP codes [Gemfile:86]() and `webauthn` for modern passkeys [Gemfile:88](). Authorization is handled by `Pundit`, which is integrated into `ApplicationController` and uses `Current.user` [app/controllers/application_controller.rb:6-13]().

**Sources:** [Gemfile:60-70](), [Gemfile:86-99](), [app/controllers/application_controller.rb:6-13]()

---

## AI & Intelligence Stack

Sure integrates LLM capabilities for features like chat assistants and automated transaction processing.

| Gem | Purpose |
|---|---|
| `ruby-openai` | Integration with OpenAI-compatible APIs [Gemfile:106]() |
| `anthropic` | Integration with Anthropic Claude models [Gemfile:107]() |
| `langfuse-ruby` | Observability and tracing for LLM calls [Gemfile:108]() |

**Sources:** [Gemfile:106-108]()

---

## Monitoring & Observability

Sure integrates a comprehensive suite of monitoring and logging tools for stability and performance.

| Tool | Gem(s) | Purpose |
|---|---|---|
| Sentry | `sentry-ruby`, `sentry-rails`, `sentry-sidekiq` | Error tracking and profiling [Gemfile:42-44]() |
| Skylight | `skylight` | Performance monitoring and APM [Gemfile:47-51]() |
| PostHog | `posthog-ruby` | Product analytics [Gemfile:45]() |
| Logtail | `logtail-rails` | Centralized structured logs [Gemfile:46]() |

System health monitoring is accessible via the `Admin::SystemHealthController` which provides insights into Sidekiq and Redis status [app/controllers/admin/system_health_controller.rb:1-10]().

**Sources:** [Gemfile:42-51](), [app/controllers/admin/system_health_controller.rb:1-10]()

---

## Infrastructure Dependencies

### Docker & Containerization
The application uses a multi-stage `Dockerfile` to produce optimized production images:
- **Base Stage:** Installs runtime dependencies like `libvips`, `postgresql-client`, and `libjemalloc2` [Dockerfile:5-13]().
- **Build Stage:** Installs build tools and precompiles gems and assets [Dockerfile:24-45]().
- **Final Stage:** Copies only necessary artifacts and runs as a non-root `rails` user [Dockerfile:47-56]().

### Development Environment
For local development, Sure provides a `devcontainer` setup and a `docker-compose.yml` that orchestrates the following services:
- `app`: The Rails application [.devcontainer/docker-compose.yml:18-34]()
- `worker`: Sidekiq background processor [.devcontainer/docker-compose.yml:36-48]()
- `db`: PostgreSQL 16 database [.devcontainer/docker-compose.yml:56-65]()
- `redis`: Redis for caching/jobs [.devcontainer/docker-compose.yml:50-54]()
- `selenium`: For standalone chromium testing [.devcontainer/docker-compose.yml:66-76]()

**Sources:** [Dockerfile:1-63](), [.devcontainer/docker-compose.yml:1-80](), [.devcontainer/Dockerfile:1-34]()

---

## Summary Diagram

This diagram bridges the natural language system components to main code entities and dependencies:

```mermaid
graph LR
    subgraph "Sure_Core_Stack [Gemfile]"
        Ruby["Ruby 3.4.9 (.ruby-version)"]
        Rails["Rails 8.1 (Gemfile:6)"]
        Puma["Puma (Gemfile:13)"]
        Postgres["PostgreSQL (Gemfile:9)"]
        Redis["Redis (Gemfile:10)"]
        Sidekiq["Sidekiq (Gemfile:35)"]
    end

    subgraph "Frontend_Stack"
        ViewComponent["ViewComponent (Gemfile:25)"]
        Hotwire["Turbo + Stimulus (Gemfile:24,23)"]
        Tailwind["Tailwind CSS (Gemfile:19)"]
    end

    subgraph "Auth_&_Security"
        BCrypt["bcrypt (Gemfile:60)"]
        OmniAuth["OmniAuth (Gemfile:94)"]
        Doorkeeper["Doorkeeper OAuth (Gemfile:67)"]
        Pundit["Pundit (Gemfile:70)"]
        WebAuthn["WebAuthn (Gemfile:88)"]
    end

    subgraph "AI_Intelligence"
        OpenAI["ruby-openai (Gemfile:106)"]
        Anthropic["anthropic (Gemfile:107)"]
        Langfuse["langfuse (Gemfile:108)"]
    end

    subgraph "Monitoring_Logging"
        Sentry["Sentry (Gemfile:42)"]
        Skylight["Skylight (Gemfile:50)"]
        Logtail["Logtail (Gemfile:46)"]
    end

    Ruby --> Rails
    Rails --> Puma
    Rails --> Postgres
    Rails --> Redis
    Rails --> Sidekiq
    
    Rails --> ViewComponent
    Rails --> Hotwire
    
    Rails --> BCrypt
    Rails --> OmniAuth
    Rails --> Doorkeeper
    Rails --> Pundit
    Rails --> WebAuthn

    Rails --> OpenAI
    Rails --> Anthropic
    OpenAI --> Langfuse

    Rails --> Sentry
    Rails --> Skylight
    Rails --> Logtail
```

**Sources:** [Gemfile:1-150](), [.ruby-version:1](), [app/controllers/application_controller.rb:1-13]()

---

# Page: Money & Multi-Currency System

# Money & Multi-Currency System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/javascript/controllers/time_series_chart_controller.js](app/javascript/controllers/time_series_chart_controller.js)
- [app/models/account/market_data_importer.rb](app/models/account/market_data_importer.rb)
- [app/models/balance_sheet/net_worth_breakdown_series_builder.rb](app/models/balance_sheet/net_worth_breakdown_series_builder.rb)
- [app/models/exchange_rate.rb](app/models/exchange_rate.rb)
- [app/models/exchange_rate/importer.rb](app/models/exchange_rate/importer.rb)
- [app/models/exchange_rate/provided.rb](app/models/exchange_rate/provided.rb)
- [app/models/market_data_importer.rb](app/models/market_data_importer.rb)
- [app/models/provider/base.rb](app/models/provider/base.rb)
- [app/models/provider/twelve_data.rb](app/models/provider/twelve_data.rb)
- [app/models/security/price.rb](app/models/security/price.rb)
- [app/models/security/price/importer.rb](app/models/security/price/importer.rb)
- [app/models/series.rb](app/models/series.rb)
- [app/views/accountable_sparklines/show.html.erb](app/views/accountable_sparklines/show.html.erb)
- [app/views/accounts/sparkline.html.erb](app/views/accounts/sparkline.html.erb)
- [app/views/holdings/_holding.html.erb](app/views/holdings/_holding.html.erb)
- [app/views/reports/_net_worth.html.erb](app/views/reports/_net_worth.html.erb)
- [app/views/reports/print.html.erb](app/views/reports/print.html.erb)
- [lib/money.rb](lib/money.rb)
- [lib/money/formatting.rb](lib/money/formatting.rb)
- [test/fixtures/security/prices.yml](test/fixtures/security/prices.yml)
- [test/interfaces/exchange_rate_provider_interface_test.rb](test/interfaces/exchange_rate_provider_interface_test.rb)
- [test/lib/money_test.rb](test/lib/money_test.rb)
- [test/models/account/market_data_importer_test.rb](test/models/account/market_data_importer_test.rb)
- [test/models/balance_sheet/net_worth_breakdown_series_builder_test.rb](test/models/balance_sheet/net_worth_breakdown_series_builder_test.rb)
- [test/models/exchange_rate/importer_test.rb](test/models/exchange_rate/importer_test.rb)
- [test/models/exchange_rate_test.rb](test/models/exchange_rate_test.rb)
- [test/models/market_data_importer_test.rb](test/models/market_data_importer_test.rb)
- [test/models/security/price/importer_test.rb](test/models/security/price/importer_test.rb)
- [test/models/security/price_test.rb](test/models/security/price_test.rb)
- [test/models/series_test.rb](test/models/series_test.rb)

</details>



The Sure application implements a robust, custom multi-currency engine designed to handle financial data across different global regions. Unlike standard Rails applications that might use a simple `Decimal` column, Sure utilizes a specialized `Money` value object along with an integrated exchange rate system. This ensures accurate reporting and currency conversion across diverse asset classes and account types.

---

## Custom Money Library

At the heart of the multi-currency system is the `Money` class defined in `lib/money.rb`. This class acts as a value object encapsulating a numeric amount paired with a specific currency. Such encapsulation guarantees consistent arithmetic operations and locale-aware formatting throughout the application.

### Implementation & Logic

The `Money` class leverages multiple modules to provide its rich functionality:

- **Arithmetic**: Supports addition, subtraction, multiplication, and division between `Money` objects and numeric types, allowing intuitive financial computations with proper currency awareness [test/lib/money_test.rb:43-59]().
- **Formatting**: Handles the locale-sensitive and currency-specific string representation of money amounts. It includes overrides for European, Scandinavian, and other international formatting conventions, ensuring user-friendly presentation globally [lib/money/formatting.rb:1-74]().
- **Comparable**: Implements comparison methods (`>`, `<`, `==`) that also care for comparing with zero in a type-safe manner [test/lib/money_test.rb:27-41]().

All these modules work together so that the `Money` class is more than just a decimal number–it understands currencies and how to work with them [lib/money.rb:1-97]().

### Currency Conversion & Data Flow

When a `Money` object requires conversion into another currency (for example, when displaying consolidated financial dashboards in a family's base currency), the `exchange_to` method is used. This method wraps the conversion logic:

- It first checks for presence of a direct or provided exchange rate between the source and target currencies [lib/money.rb:55-57]().
- The underlying `ExchangeRate` model is queried as the authoritative store of cached rates [lib/money.rb:62]().
- If no cached rate exists, it fetches live exchange rates from an external provider integrated into the system, optionally using a `custom_rate` argument to override the lookup [lib/money.rb:59-63]().

This flow ensures conversions use the freshest or fallback data available for the requested date [lib/money.rb:51-69](), [app/models/exchange_rate.rb:1-6](), [app/models/exchange_rate/provided.rb:14-54]().

| Code Entity | Role | Source |
|:------------|:-----|:-------|
| `Money#exchange_to` | Converts a Money object into a target currency | [lib/money.rb:51-69]() |
| `ExchangeRate` | Database-backed model caching historic exchange rates | [app/models/exchange_rate.rb:1-6]() |
| `ExchangeRate::Provided` | Concern that fetches exchange rates from provider APIs if not cached | [app/models/exchange_rate/provided.rb:14-54]() |
| `custom_rate` | Optional parameter to override automatic exchange rate fetching | [lib/money.rb:59-60]() |

**Sources:**
[lib/money.rb:1-102](), [app/models/exchange_rate.rb:1-6](), [app/models/exchange_rate/provided.rb:14-54](), [lib/money/formatting.rb:1-74](), [test/lib/money_test.rb:1-178]()

---

## Exchange Rate Integration

The exchange rate mechanism is vital for accurate multi-currency calculations. It fetches and caches currency exchange rates and computes derived values for inverse pairs to optimize API usage.

### Provider Registry & Selection

The system determines the appropriate external exchange rate provider via the `ExchangeRate::Provided` concern, which checks environment variables (`EXCHANGE_RATE_PROVIDER`) or reads from application settings (`Setting.exchange_rate_provider`) [app/models/exchange_rate/provided.rb:5-9](). Providers are retrieved via the `Provider::Registry` for the `:exchange_rates` concept [app/models/exchange_rate/provided.rb:7-8]().

Supported providers include:
- `Provider::TwelveData`: Serves as a rich API for time series and daily exchange rates [app/models/provider/twelve_data.rb:64-128]().

### Rate Cache Lookup & Import Strategy

To minimize redundant API calls and support weekend/holiday gaps in data, the system uses a layered fetching strategy:
1. **Exact Match Lookup**: Queries the database for a rate with the exact currency pair and date [app/models/exchange_rate/provided.rb:14-16]().
2. **Nearest Recent Rate Reuse**: If no exact match, it looks back 5 days (`NEAREST_RATE_LOOKBACK_DAYS`) for a cached recent rate to reuse [app/models/exchange_rate/provided.rb:12-27]().
3. **On-Demand Fetch from Provider**: If not cached and a provider is configured, fetches fresh rates from the external API [app/models/exchange_rate/provided.rb:29-54]().
4. **Batch Import & Gap Filling**: The importer (`ExchangeRate::Importer`) handles date range queries and gap filling through LOCF (Last Observation Carried Forward) strategy for smooth historical sequences [app/models/exchange_rate/importer.rb:16-106]().
5. **Automatic Inverse Rates**: For efficiency, inverse rates (e.g., EUR→USD) are computed and upserted whenever forward rates (USD→EUR) are imported to eliminate redundant provider calls [app/models/exchange_rate/importer.rb:81-94]().
6. **Concurrency Locking**: A Redis-backed distributed lock (`exchange_rate_import:{from}:{to}:{start_date}`) ensures only one import for a currency pair + start date runs concurrently, preventing duplicate fetches and unwanted rate-limit hits [app/models/exchange_rate/provided.rb:115-138]().

### Entity Diagram: Money & Exchange Rate Interaction

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        M["Money (lib/money.rb)"]
        ER["ExchangeRate (app/models/exchange_rate.rb)"]
        ERP["ExchangeRate::Provided (app/models/exchange_rate/provided.rb)"]
        ERI["ExchangeRate::Importer (app/models/exchange_rate/importer.rb)"]
        TD["Provider::TwelveData (app/models/provider/twelve_data.rb)"]
        DB[("PostgreSQL: exchange_rates")]
        LOCK["Rails.cache (Redis Lock)"]
    end

    M -- "exchange_to(target_currency)" --> ERP
    ERP -- "lock_key: exchange_rate_import:..." --> LOCK
    ERP -- "find_by(from_currency, to_currency, date)" --> DB
    ERP -- "find_or_fetch_rate" --> TD
    TD -- "fetch_exchange_rate" --> ERI
    ERI -- "import_provider_rates" --> DB
    ERI -- "upsert_rows" --> DB
```

**Sources:**
[lib/money.rb:1-102](), [app/models/exchange_rate.rb:1-6](), [app/models/exchange_rate/provided.rb:1-140](), [app/models/exchange_rate/importer.rb:1-133](), [app/models/provider/twelve_data.rb:64-128]()

---

## Multi-Currency Account Support

Sure supports accounts denominated in arbitrary currencies. Each family has a base currency, and the application consolidates multi-currency data into this base unit for comprehensive reporting.

### Market Data Import Pipeline

The `Account::MarketDataImporter` orchestrates the synchronization of all necessary market data for an account, including exchange rates and security prices [app/models/account/market_data_importer.rb:1-127]().

Key steps:

1.  **Entry-based exchange rate pairs**: It retrieves all distinct currencies from account entries that differ from the account's currency to gather needed currency conversion rates [app/models/account/market_data_importer.rb:19-27]().
2.  **Account-to-family currency rates**: If the account currency differs from the family's base currency, it fetches exchange rates for that pair, enabling accurate aggregation [app/models/account/market_data_importer.rb:29-33]().
3.  **Security price import**: Collects all security IDs from current holdings and past trades, then imports historical prices for each security over relevant date ranges [app/models/account/market_data_importer.rb:45-54]().

The importer intelligently caps price fetches for historical securities no longer held, avoiding unnecessary API calls, but it also supports reopening positions by extending fetches to the current date as needed [app/models/account/market_data_importer.rb:59-87]().

### System Flow Diagram: Market Data Import for Multi-Currency Accounts

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        DB_ACCT["Account (currency, entries with currencies)"]
        DB_FAM["Family (base currency)"]
        DB_ENTRIES["Entries (multi-currency)"]
    end

    subgraph "Code_Entity_Space"
        MDI["Account::MarketDataImporter (app/models/account/market_data_importer.rb)"]
        EXR["ExchangeRate (app/models/exchange_rate.rb)"]
        SEC["Security (app/models/security.rb)"]
        SP_IMP["Security::Price::Importer (app/models/security/price/importer.rb)"]
    end

    DB_ACCT --> DB_ENTRIES
    DB_ACCT --> DB_FAM
    DB_ENTRIES --> MDI
    DB_FAM --> MDI
    MDI -- "import_exchange_rates()" --> EXR
    MDI -- "import_security_prices()" --> SP_IMP
    SP_IMP --> SEC
```

**Sources:**
[app/models/account/market_data_importer.rb:1-127](), [app/models/security/price/importer.rb:1-149](), [test/models/account/market_data_importer_test.rb:26-63]()

---

## Formatting & Localization

The `Money::Formatting` module provides extensive localization support, customizing currency display according to region-specific conventions.

### Locale Groupings & Overrides

The system classifies locales into groups to apply appropriate formatting overrides:

-   **European style with symbol after number**: Locales like German (`de`), Spanish (`es`), Italian (`it`), Turkish (`tr`), Catalan (`ca`), and Romanian (`ro`) use dots as thousands delimiter, commas as decimal separator, and the symbol placed after the number [lib/money/formatting.rb:5-6, 50-52]().
-   **Space delimiter with symbol after number**: Languages such as Polish (`pl`), Norwegian Bokmål (`nb`), and Hungarian (`hu`) use space as thousands delimiter and comma as decimal separator, with symbol after [lib/money/formatting.rb:7-8, 55-57](). Notably, French (`fr`) uses non-breaking space (`\u00A0`) and a unique format [lib/money/formatting.rb:45-47]().
-   **European style with symbol before number**: Dutch (`nl`) and Brazilian Portuguese (`pt-BR`) locales place the currency symbol before the number, with dot as thousands delimiter and comma as decimal separator [lib/money/formatting.rb:9-10, 60-62]().

### UI Data Flow for Balance Rendering

```mermaid
graph LR
    subgraph "Database_Space"
        DB["Account Table (balance decimal, currency string)"]
    end

    subgraph "Code_Entity_Space"
        MO["Money Object (lib/money.rb)"]
        FMT["Money::Formatting#format (lib/money/formatting.rb)"]
    end

    subgraph "UI_Space"
        VIEW["Account Summary View"]
    end

    DB -- "Read balance and currency" --> MO
    MO -- "format(locale: fr)" --> FMT
    FMT -- "Return localized '1 000,12 €'" --> VIEW
```

**Sources:**
[lib/money/formatting.rb:1-74](), [test/lib/money_test.rb:87-178]()

---

## Security Currencies & Pricing

Security prices are stored and managed in their native currencies. Historical price data enables accurate valuation and currency conversions for investment accounts.

### Security Price Importer

The `Security::Price::Importer` class orchestrates historical price data synchronization:

-   **LOCF Gap-filling**: To handle days without provider data (weekends, holidays), it carries forward the last observed valid price [app/models/security/price/importer.rb:78-112]().
-   **Provisional Prices**: Prices in the recent 7-day window (`PROVISIONAL_LOOKBACK_DAYS`) are flagged provisional, allowing them to be updated with more accurate data later [app/models/security/price/importer.rb:5, 113-118]().
-   **Listing Date Detection**: The importer advances the start date to the earliest available provider price to handle securities that listed after the requested start date [app/models/security/price/importer.rb:41-62, 142-146]().

### Refetching Logic
A scope `refetchable_provisional` is provided to identify prices that were gap-filled (provisional) within a specific lookback window (default 7 days) and should be re-synced once actual market data becomes available [app/models/security/price.rb:11-14]().

**Sources:**
[app/models/security/price/importer.rb:1-149](), [app/models/provider/twelve_data.rb:199-210](), [app/models/security/price.rb:1-15](), [test/models/security/price_test.rb:1-63]()

---

# Page: User Interface & Experience

# User Interface & Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/import/cleans_controller.rb](app/controllers/import/cleans_controller.rb)
- [app/helpers/application_helper.rb](app/helpers/application_helper.rb)
- [app/javascript/application.js](app/javascript/application.js)
- [app/javascript/controllers/app_layout_controller.js](app/javascript/controllers/app_layout_controller.js)
- [app/javascript/controllers/notification_tray_controller.js](app/javascript/controllers/notification_tray_controller.js)
- [app/javascript/controllers/settings_scroll_controller.js](app/javascript/controllers/settings_scroll_controller.js)
- [app/javascript/controllers/sync_toast_controller.js](app/javascript/controllers/sync_toast_controller.js)
- [app/models/balance_sheet/account_totals.rb](app/models/balance_sheet/account_totals.rb)
- [app/models/family/sync_complete_event.rb](app/models/family/sync_complete_event.rb)
- [app/views/accounts/_account_sidebar_tabs.html.erb](app/views/accounts/_account_sidebar_tabs.html.erb)
- [app/views/accounts/_accountable_group.html.erb](app/views/accounts/_accountable_group.html.erb)
- [app/views/accounts/_sync_controls.html.erb](app/views/accounts/_sync_controls.html.erb)
- [app/views/accounts/new.html.erb](app/views/accounts/new.html.erb)
- [app/views/impersonation_sessions/_approval_bar.html.erb](app/views/impersonation_sessions/_approval_bar.html.erb)
- [app/views/impersonation_sessions/_super_admin_bar.html.erb](app/views/impersonation_sessions/_super_admin_bar.html.erb)
- [app/views/import/cleans/show.html.erb](app/views/import/cleans/show.html.erb)
- [app/views/import/confirms/_mappings.html.erb](app/views/import/confirms/_mappings.html.erb)
- [app/views/import/confirms/show.html.erb](app/views/import/confirms/show.html.erb)
- [app/views/import/rows/_form.html.erb](app/views/import/rows/_form.html.erb)
- [app/views/layouts/application.html.erb](app/views/layouts/application.html.erb)
- [app/views/layouts/settings.html.erb](app/views/layouts/settings.html.erb)
- [app/views/shared/notifications/_sync_toast.html.erb](app/views/shared/notifications/_sync_toast.html.erb)
- [app/views/simplefin_items/_replacement_prompt.html.erb](app/views/simplefin_items/_replacement_prompt.html.erb)
- [config/locales/views/accounts/ca.yml](config/locales/views/accounts/ca.yml)
- [config/locales/views/imports/hu.yml](config/locales/views/imports/hu.yml)
- [config/locales/views/imports/pl.yml](config/locales/views/imports/pl.yml)
- [config/locales/views/shared/ca.yml](config/locales/views/shared/ca.yml)
- [db/migrate/20260621000000_add_exclude_from_reports_to_accounts.rb](db/migrate/20260621000000_add_exclude_from_reports_to_accounts.rb)
- [test/controllers/impersonation_sessions_controller_test.rb](test/controllers/impersonation_sessions_controller_test.rb)
- [test/fixtures/impersonation_sessions.yml](test/fixtures/impersonation_sessions.yml)
- [test/helpers/application_helper_test.rb](test/helpers/application_helper_test.rb)
- [test/models/family/sync_complete_event_test.rb](test/models/family/sync_complete_event_test.rb)
- [test/models/impersonation_session_test.rb](test/models/impersonation_session_test.rb)

</details>



This page provides an overview of the UI architecture, layout system, component model, and front-end patterns used across the Sure web application. It covers the shared infrastructure that all pages build on top of — including the layout shells, navigation structure, the design system and theming, core Stimulus controllers, and how user interactions are structured.

For detailed technical information and descriptions for individual major UI areas, please consult the sub-pages:
- [Application Layout & Navigation](#4.1) — Covers the responsive layout system, navigation modes (intro vs. normal), sidebar and mobile menu management, and core Stimulus controllers driving those behaviors.
- [Dashboard System](#4.2) — Details the modular dashboard architecture, sections management, user preferences for ordering and collapsing, and data flows for dynamic widgets.
- [Reports & Analytics](#4.3) — Explains financial statement generation (balance sheet, income statement, investment statement), period selection, and visualization components.
- [Design System & UI Components](#4.4) — Documents the ViewComponent-based design system, Hotwire/Turbo integration, Stimulus controllers, and reusable UI components.

---

## Technology Stack

The Sure UI is built primarily as a server-rendered Rails 7.2 application augmented by Hotwire for SPA-like navigation and realtime features.

| Layer | Library/Framework | Role/Description |
|---|---|---|
| CSS | `tailwindcss-rails` | Utility-first styling based on design tokens. |
| JavaScript Framework | `stimulus-rails` | Lightweight JS controllers for granular UI behavior management. Controllers are attached declaratively with `data-controller` attributes [app/views/layouts/application.html.erb:25](). |
| Navigation & Updates | `turbo-rails` | Enables SPA-like navigation and partial updates with `turbo-frame` and `turbo-stream` [app/javascript/application.js:2-3](). |
| Component System | `view_component` | Server-side reusable UI components encapsulating markup and behavior (e.g. `DS::Link`, `DS::Tabs`) [app/views/accounts/_account_sidebar_tabs.html.erb:22-31](). |
| Iconography | `lucide-rails` & `inline_svg` | Lucide icon set and inline SVG rendering helpers [app/helpers/application_helper.rb:35-56](). |
| Markdown Rendering | `redcarpet` | Converts markdown text to safe HTML used for rendering user-generated or AI-generated content [app/helpers/application_helper.rb:196-218](). |

**Sources:** [app/views/layouts/application.html.erb:25](), [app/javascript/application.js:2-3](), [app/helpers/application_helper.rb:35-56](), [app/helpers/application_helper.rb:196-218](), [app/views/accounts/_account_sidebar_tabs.html.erb:22-31]()

---

## Layout Architecture

The UI layout is structured through a hierarchy of ERB templates combined with Stimulus controllers to provide responsive behavior and dynamic regions.

### Overall Layout Structure

The primary application layout establishes global constraints and mounts three key Stimulus controllers: `app-layout` (manages sidebar visibility), `privacy-mode` (controls masking sensitive data), and `sidebar-resize` (handles desktop sidebar width) [app/views/layouts/application.html.erb:24-25]().

#### Application Layout Structure
```mermaid
flowchart LR
  root["[app/views/layouts/application.html.erb]\n'data-controller=app-layout privacy-mode sidebar-resize'"]
  mobileSidebar["Mobile Account Sidebar (overlay)\n[app/views/accounts/_account_sidebar_tabs.html.erb]"]
  mobileTopNav["Mobile Top Navigation Bar (lg:hidden)\n[app/views/layouts/application.html.erb:50-73]"]
  desktopLeftNav["Desktop Icon-only Navbar (fixed w-[84px])\n[app/views/layouts/application.html.erb:76-103]"]
  desktopLeftSidebar["Desktop Left Sidebar (collapsible/resizable)\n[app/views/layouts/application.html.erb:106-144]"]
  main["[main#main]\nPage content yield"]

  root --> mobileSidebar
  root --> mobileTopNav
  root --> desktopLeftNav
  root --> desktopLeftSidebar
  root --> main
```
**Sources:** [app/views/layouts/application.html.erb:24-148](), [app/views/layouts/application.html.erb:50-73](), [app/views/layouts/application.html.erb:76-103](), [app/views/layouts/application.html.erb:106-144]()

#### Navigation Modes

The application supports two navigation modes based on the user's state:
- **Intro Mode**: For users in an introductory state (`Current.user&.ui_layout_intro?` is true). The homepage defaults to `chats_path` [app/views/layouts/application.html.erb:1-7]().
- **Normal Mode**: The regular UI state rendering the standard navigation for Dashboard, Transactions, Reports, and the Plan hub (Budgets/Goals) [app/views/layouts/application.html.erb:8-17]().

**Sources:** [app/views/layouts/application.html.erb:1-17]()

---

## Component Architecture

Sure's UI components are implemented server-side using `view_component` in Ruby. Generic Design System components are organized under the `DS::` namespace. 

#### Design System Entity Mapping
```mermaid
flowchart TD
  subgraph "Natural Language Space"
    Tabs["Tabbed Navigation Interface"]
    Disclosure["Collapsible Content Section"]
    FilledIcon["Colored Background Icon"]
  end

  subgraph "Code Entity Space"
    DSTabs["DS::Tabs\n[app/views/accounts/_account_sidebar_tabs.html.erb:22]"]
    DSDisclosure["DS::Disclosure\n[app/views/accounts/_accountable_group.html.erb:5]"]
    DSFilledIcon["DS::FilledIcon\n[app/views/accounts/new.html.erb:31]"]
  end

  Tabs --> DSTabs
  Disclosure --> DSDisclosure
  FilledIcon --> DSFilledIcon
```
**Sources:** [app/views/accounts/_account_sidebar_tabs.html.erb:22](), [app/views/accounts/_accountable_group.html.erb:5](), [app/views/accounts/new.html.erb:31]()

---

## Helper Utilities

Implemented in `ApplicationHelper`, these helpers simplify common UI rendering tasks:

| Helper | Description |
|---|---|
| `icon` | Unified helper for rendering Lucide icons or custom SVG icons. Normalizes keys to lowercase [app/helpers/application_helper.rb:35-56](). |
| `format_money` | Formats monetary values respecting currency and locale via the `Money` library [app/helpers/application_helper.rb:147-151](). |
| `plan_nav_item` | Dynamically returns either the "Plan" hub (if preview features are enabled) or the standard "Budgets" link [app/helpers/application_helper.rb:96-115](). |
| `preview_gated_nav_item` | Conditionally shows navigation links based on the `preview_features_enabled?` flag [app/helpers/application_helper.rb:85-88](). |
| `markdown` | Safely renders Markdown to HTML using Redcarpet [app/helpers/application_helper.rb:196-218](). |

**Sources:** [app/helpers/application_helper.rb:35-218]()

---

## Design System & Theming

The design system uses a combination of ViewComponents and Stimulus for interactivity.

- **Sidebar Management**: The `AppLayoutController` handles toggling sidebars and persisting user preferences for `show_sidebar` and `show_ai_sidebar` via `PATCH` requests to the user resource [app/javascript/controllers/app_layout_controller.js:22-61]().
- **Form System**: Styled forms use a custom `StyledFormBuilder` via the `styled_form_with` helper [app/helpers/application_helper.rb:12-15]().
- **Real-time Updates**: `Family::SyncCompleteEvent` broadcasts `turbo-stream` updates to replace the `sync-toast` and `accounts-sync-controls` elements when background synchronization finishes [app/models/family/sync_complete_event.rb:8-37]().
- **Settings Layout**: A specialized layout `layouts/settings.html.erb` provides a two-column interface for configuration pages, utilizing `preserve-scroll` and `settings-scroll` controllers [app/views/layouts/settings.html.erb:1-49]().
- **Account Creation Wizard**: A multi-step interface for adding various account types (Depository, Investment, Crypto, etc.) with support for manual entry or provider linking [app/views/accounts/new.html.erb:1-40]().

**Sources:** [app/javascript/controllers/app_layout_controller.js:22-61](), [app/helpers/application_helper.rb:12-15](), [app/models/family/sync_complete_event.rb:8-37](), [app/views/layouts/settings.html.erb:1-49](), [app/views/accounts/new.html.erb:1-40]()

---

# Summary

This UI & UX architecture chapter situates the major web interface building blocks within the Sure Rails codebase.

#### UI Architecture Overview
```mermaid
flowchart TD
  UI["User Interface & Experience"]
  Nav["Navigation System"]
  Layout["Layout Shell"]
  DesignSys["Design System & Components"]

  Layout -->|ERB & Stimulus| AppLayout["[app/views/layouts/application.html.erb]\n(app-layout, privacy-mode, sidebar-resize)"]
  
  DesignSys --> DS["DS:: Components\n(Tabs, Disclosure, FilledIcon, Link)"]
  DesignSys --> Helpers["ApplicationHelper\n(icon, format_money, markdown)"]

  UI --> Layout
  UI --> Nav
  UI --> DesignSys
```
**Sources:** [app/views/layouts/application.html.erb:23-148](), [app/helpers/application_helper.rb:1-225](), [app/views/accounts/_account_sidebar_tabs.html.erb:22-31]()

Please explore the linked child pages below for focused technical deep-dives:
- [Application Layout & Navigation](#4.1)
- [Dashboard System](#4.2)
- [Reports & Analytics](#4.3)
- [Design System & UI Components](#4.4)

---

# Page: Application Layout & Navigation

# Application Layout & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/import/cleans_controller.rb](app/controllers/import/cleans_controller.rb)
- [app/helpers/application_helper.rb](app/helpers/application_helper.rb)
- [app/javascript/application.js](app/javascript/application.js)
- [app/javascript/controllers/app_layout_controller.js](app/javascript/controllers/app_layout_controller.js)
- [app/javascript/controllers/notification_tray_controller.js](app/javascript/controllers/notification_tray_controller.js)
- [app/javascript/controllers/settings_scroll_controller.js](app/javascript/controllers/settings_scroll_controller.js)
- [app/javascript/controllers/sync_toast_controller.js](app/javascript/controllers/sync_toast_controller.js)
- [app/models/balance_sheet/account_totals.rb](app/models/balance_sheet/account_totals.rb)
- [app/models/family/sync_complete_event.rb](app/models/family/sync_complete_event.rb)
- [app/views/accounts/_account_sidebar_tabs.html.erb](app/views/accounts/_account_sidebar_tabs.html.erb)
- [app/views/accounts/_accountable_group.html.erb](app/views/accounts/_accountable_group.html.erb)
- [app/views/accounts/_sync_controls.html.erb](app/views/accounts/_sync_controls.html.erb)
- [app/views/accounts/new.html.erb](app/views/accounts/new.html.erb)
- [app/views/impersonation_sessions/_approval_bar.html.erb](app/views/impersonation_sessions/_approval_bar.html.erb)
- [app/views/impersonation_sessions/_super_admin_bar.html.erb](app/views/impersonation_sessions/_super_admin_bar.html.erb)
- [app/views/import/cleans/show.html.erb](app/views/import/cleans/show.html.erb)
- [app/views/import/confirms/_mappings.html.erb](app/views/import/confirms/_mappings.html.erb)
- [app/views/import/confirms/show.html.erb](app/views/import/confirms/show.html.erb)
- [app/views/import/rows/_form.html.erb](app/views/import/rows/_form.html.erb)
- [app/views/layouts/application.html.erb](app/views/layouts/application.html.erb)
- [app/views/layouts/settings.html.erb](app/views/layouts/settings.html.erb)
- [app/views/shared/notifications/_sync_toast.html.erb](app/views/shared/notifications/_sync_toast.html.erb)
- [app/views/simplefin_items/_replacement_prompt.html.erb](app/views/simplefin_items/_replacement_prompt.html.erb)
- [config/locales/views/accounts/ca.yml](config/locales/views/accounts/ca.yml)
- [config/locales/views/imports/hu.yml](config/locales/views/imports/hu.yml)
- [config/locales/views/imports/pl.yml](config/locales/views/imports/pl.yml)
- [config/locales/views/layout/ca.yml](config/locales/views/layout/ca.yml)
- [config/locales/views/layout/de.yml](config/locales/views/layout/de.yml)
- [config/locales/views/layout/en.yml](config/locales/views/layout/en.yml)
- [config/locales/views/layout/es.yml](config/locales/views/layout/es.yml)
- [config/locales/views/layout/nb.yml](config/locales/views/layout/nb.yml)
- [config/locales/views/layout/nl.yml](config/locales/views/layout/nl.yml)
- [config/locales/views/layout/pt-BR.yml](config/locales/views/layout/pt-BR.yml)
- [config/locales/views/layout/ro.yml](config/locales/views/layout/ro.yml)
- [config/locales/views/layout/tr.yml](config/locales/views/layout/tr.yml)
- [config/locales/views/shared/ca.yml](config/locales/views/shared/ca.yml)
- [db/migrate/20260621000000_add_exclude_from_reports_to_accounts.rb](db/migrate/20260621000000_add_exclude_from_reports_to_accounts.rb)
- [test/controllers/impersonation_sessions_controller_test.rb](test/controllers/impersonation_sessions_controller_test.rb)
- [test/fixtures/impersonation_sessions.yml](test/fixtures/impersonation_sessions.yml)
- [test/helpers/application_helper_test.rb](test/helpers/application_helper_test.rb)
- [test/models/family/sync_complete_event_test.rb](test/models/family/sync_complete_event_test.rb)
- [test/models/impersonation_session_test.rb](test/models/impersonation_session_test.rb)

</details>



## Purpose & Scope

This document details the responsive layout system and navigation design of the Sure personal finance web application. It covers the two primary UI modes (intro and normal), sidebar management strategies including collapsible panels and mobile overlays, and the Stimulus.js controllers that manage UI behavior and state persistence.

This guide targets developers seeking to understand how the UI adapts dynamically to screen size and user preferences, and how navigation options change based on user roles and onboarding state.

For UI components and design system details, see [Design System & UI Components (4.4)](). For dashboard layout and interactions, see [Dashboard System (4.2)]().

---

## Layout Architecture Overview

The Sure application employs a *responsive multi-panel layout* to provide a rich desktop experience while maintaining usability on mobile devices. The layout is implemented primarily in the main template at `app/views/layouts/application.html.erb`, with support from partials and Stimulus controllers.

### Desktop Layout (≥ 1024px)

- **Left Navbar (fixed 84px width):** Hosts icon-only primary navigation links [app/views/layouts/application.html.erb:76-103]().
- **Left Sidebar (0–320px collapsible):** Shows account navigation grouped by account types [app/views/layouts/application.html.erb:106-144]().
- **Main Content (flexible width):** Primary UI content area [app/views/layouts/application.html.erb:147-168]().
- **Right Sidebar (0–400px collapsible):** Houses AI assistant chat tools when enabled [app/views/layouts/application.html.erb:170-190]().

### Mobile Layout (< 1024px)

- **Top Nav Bar:** Displays logo, sidebar toggle icon, and user menu [app/views/layouts/application.html.erb:50-73]().
- **Mobile Sidebar (overlay):** Slides in for account navigation, covers content [app/views/layouts/application.html.erb:32-47]().
- **Main Content:** Full-width content area, scrollable [app/views/layouts/application.html.erb:147]().
- **Bottom Nav Bar:** Primary navigation in a fixed footer bar [app/views/layouts/application.html.erb:192-198]().

### Layout Structure Diagram

```mermaid
graph TB
    subgraph "Desktop Layout (lg:block)"
        NAV["Left Navbar<br/>(84px fixed)"]
        LEFT["Left Sidebar<br/>(0-320px collapsible)"]
        MAIN["Main Content<br/>(flexible width)"]
        RIGHT["Right Sidebar<br/>(0-400px collapsible)"]
        
        NAV --- LEFT
        LEFT --- MAIN
        MAIN --- RIGHT
    end
    
    subgraph "Mobile Layout (lg:hidden)"
        TOP["Top Nav Bar<br/>(logo + user menu)"]
        MOBILE_SIDE["Mobile Sidebar<br/>data-app-layout-target='mobileSidebar'"]
        MOBILE_MAIN["Main Content<br/>(full width)"]
        BOTTOM["Bottom Nav Bar<br/>(main navigation)"]
        
        TOP --- MOBILE_MAIN
        MOBILE_MAIN --- BOTTOM
        MOBILE_SIDE -.overlay.-> MOBILE_MAIN
    end
```

**Sources:** [app/views/layouts/application.html.erb:23-198]()

---

## Responsive Layout System

### Mobile Layout (< 1024px)

The application adopts a single-column design on mobile devices with fixed top and bottom navigation bars and an overlay sidebar. The top nav includes an icon button that toggles the mobile sidebar [app/views/layouts/application.html.erb:53](). The mobile sidebar overlays the main content and can be dismissed with a close button [app/views/layouts/application.html.erb:37]().

| Component        | Location       | Visibility    | Purpose                               |
|------------------|----------------|---------------|-------------------------------------|
| Top Nav Bar      | Fixed top      | Always        | Logo, mobile sidebar toggle, user menu [app/views/layouts/application.html.erb:50-73]() |
| Mobile Sidebar   | Fixed overlay  | Hidden default| Account navigation overlay panel [app/views/layouts/application.html.erb:32-47]()       |
| Main Content     | Scrollable     | Always        | Application page content [app/views/layouts/application.html.erb:147]()                |
| Bottom Nav Bar   | Fixed bottom   | Always        | Primary navigation menu [app/views/layouts/application.html.erb:192-198]()             |

**Mobile Navigation Flow:**

```mermaid
graph TD
    MOBILE[/"Mobile Viewport"/]
    
    MOBILE --> TOPNAV["Top Nav Bar<br/>(lg:hidden)"]
    MOBILE --> SIDEBAR["Mobile Sidebar<br/>data-app-layout-target='mobileSidebar'"]
    MOBILE --> CONTENT["Main Content<br/>data-app-layout-target='content'"]
    MOBILE --> BOTNAV["Bottom Nav Bar<br/>(lg:hidden)"]
    
    TOPNAV --> TOGGLE["icon('panel-left')<br/>data-action='app-layout#openMobileSidebar'"]
    TOPNAV --> USERMENU["render 'users/user_menu'"]
    
    SIDEBAR --> CLOSE["icon('x')<br/>data-action='app-layout#closeMobileSidebar'"]
    SIDEBAR --> ACCTABS["render 'accounts/account_sidebar_tabs'"]
```

The layout includes careful use of CSS environment variables such as `env(safe-area-inset-top)` and `env(safe-area-inset-bottom)` to support device notches and safe areas on modern phones [app/views/layouts/application.html.erb:50,147,192]().

### Desktop Layout (≥ 1024px)

On larger viewports, the layout expands into three vertical columns flanking a central content pane:

| Component       | Width     | State       | Role                                   |
|-----------------|-----------|-------------|---------------------------------------|
| Left Navbar     | 84px      | Always visible | Iconic primary navigation              |
| Left Sidebar    | 0–320px   | Collapsible  | Account overview and management       |
| Main Content    | Flexible  | Always visible | Main application content               |
| Right Sidebar   | 0–400px   | Collapsible  | AI assistant panel (if enabled)       |

Sidebar states are managed via CSS classes toggled by JavaScript actions to expand and collapse. The user’s preferences (e.g., `show_sidebar?` and `show_ai_sidebar?`) determine which sidebars appear on page load [app/views/layouts/application.html.erb:108-111,171]().

---

## Navigation Modes

Sure supports two UI modes that affect navigation:

- **Intro Mode:** Used for new or guest users during onboarding.
- **Normal Mode:** The standard mode for fully onboarded users.

The mode is controlled by the method `Current.user&.ui_layout_intro?`, checked in the main application layout to conditionally render navigation items and the home path link [app/views/layouts/application.html.erb:1-17]().

### Normal Mode Navigation

Includes links to:
- Home (Dashboard) [app/views/layouts/application.html.erb:10]()
- Transactions [app/views/layouts/application.html.erb:11]()
- Reports [app/views/layouts/application.html.erb:12]()
- Plan (Fronting Budgets and Goals, gated by `preview_features_enabled?`) [app/helpers/application_helper.rb:96-115]()
- Assistant (mobile only) [app/views/layouts/application.html.erb:14]()

These are rendered as vertical navigation icon links in the left navbar [app/views/layouts/application.html.erb:84-90]() and as a bottom navigation bar on mobile [app/views/layouts/application.html.erb:192-198]().

### Intro Mode Navigation

Simplified navigation includes:
- Home (links to `chats_path` for introductory chat [app/views/layouts/application.html.erb:5]())
- Intro (onboarding screens [app/views/layouts/application.html.erb:6]())

This mode hides advanced links and sidebar toggles [app/views/layouts/application.html.erb:35,51]().

### Settings Navigation

Settings are rendered with a specific navigation structure defined in `app/views/settings/_settings_nav.html.erb`. It features:
- **General Section:** Accounts, sync, preferences, appearance, profile, security, and payments.
- **Transactions Section:** Categories, tags, rules, merchants, recurring transactions, and the statement vault.
- **Advanced Section (Admin Only):** AI prompts, LLM usage, API keys, MCP, debug, background jobs, hosting, imports/exports, SSO, and system health.
- **Other:** Guides, changelog, and feedback.

The settings layout (`app/views/layouts/settings.html.erb`) uses a two-column design on medium viewports and larger, featuring a scroll-preserved navigation sidebar [app/views/layouts/settings.html.erb:6-10]().

**Sources:** [app/views/layouts/application.html.erb:1-17](), [app/views/layouts/application.html.erb:84-90](), [app/views/layouts/application.html.erb:192-198](), [app/views/layouts/settings.html.erb:6-10](), [app/helpers/application_helper.rb:85-88](), [app/helpers/application_helper.rb:96-115]()

---

## Sidebar Management

### Left Sidebar (Account Navigation)

- Displays grouped accounts by type using `accounts/account_sidebar_tabs` [app/views/layouts/application.html.erb:119]().
- Toggled on desktop using `app-layout#toggleLeftSidebar` [app/javascript/controllers/app_layout_controller.js:22-26]().
- Exposed on mobile as an overlay via `app-layout#openMobileSidebar` [app/javascript/controllers/app_layout_controller.js:14-16]().
- Contents can be overridden by descendants passing content for the `:sidebar` `content_for` block [app/views/layouts/application.html.erb:115-117]().
- Shows trial banners for non-self-hosted instances [app/views/layouts/application.html.erb:122-141]().
- Uses a `sidebar-resize` controller to manage dynamic width adjustment [app/views/layouts/application.html.erb:112-113]().
- Accounts are grouped into **Assets** and **Debts** panels using `DS::Tabs` [app/views/accounts/_account_sidebar_tabs.html.erb:22-67]().
- Individual account groups (e.g., Depository, Investment) are rendered using the `accounts/accountable_group` partial, which includes sparkline charts [app/views/accounts/_accountable_group.html.erb:3-54]().

### Right Sidebar (AI Assistant)

- Contains AI assistant chat interface [app/views/layouts/application.html.erb:170-190]().
- Only visible if user preference `show_ai_sidebar?` is true [app/views/layouts/application.html.erb:171]().
- Loaded via a Turbo Frame (`chat_frame`) facilitating asynchronous updates [app/views/layouts/application.html.erb:184]().

**Sources:** [app/views/layouts/application.html.erb:106-144,170-190](), [app/views/accounts/_account_sidebar_tabs.html.erb:22-67](), [app/views/accounts/_accountable_group.html.erb:3-54](), [app/javascript/controllers/app_layout_controller.js:14-26]()

---

## Sync Notifications & Overlays

The application uses Turbo Streams and specialized UI components to handle background synchronization and system state.

### Sync Completion Broadcast
When a background sync completes, the `Family::SyncCompleteEvent` broadcasts updates to the UI:
- **Sync Toast:** Replaces the `#sync-toast` slot with a notification. The `sync-toast` Stimulus controller manages the display logic (e.g., deferring if a modal is open) [app/models/family/sync_complete_event.rb:18-22]().
- **Sync Controls:** Replaces `#accounts-sync-controls` to reset the sync icon and "Cancel sync" buttons to their idle state [app/models/family/sync_complete_event.rb:32-37]().

### Global Notification Tray
- Centered at the top of the viewport [app/views/layouts/shared/_htmldoc.html.erb:68]().
- Wired up with `notification-tray` Stimulus controller to be sidebar-aware, ensuring it doesn't overlap the left sidebar when centered [app/views/layouts/shared/_htmldoc.html.erb:68]().

**Sources:** [app/models/family/sync_complete_event.rb:1-46](), [app/views/layouts/shared/_htmldoc.html.erb:68]()

---

## Stimulus Controllers

The UI layout behavior is predominantly controlled by several Stimulus.js controllers:

### app-layout Controller
Central controller handling sidebar show/hide toggles and mobile overlay management. It interacts with data attributes on the main layout container [app/views/layouts/application.html.erb:23-28]().
- `openMobileSidebar()` / `closeMobileSidebar()`: Toggles the `hidden` class on the mobile overlay [app/javascript/controllers/app_layout_controller.js:14-20]().
- `toggleLeftSidebar()` / `toggleRightSidebar()`: Updates the user preference via `fetch` and toggles CSS width classes [app/javascript/controllers/app_layout_controller.js:22-32,49-61]().

### sidebar-resize Controller
This controller manages the resizing of the left sidebar on desktop [app/views/layouts/application.html.erb:25,112-113](). It allows users to drag a handle to adjust the width of the sidebar, which is applied via the `--left-sidebar-width` CSS variable [app/views/layouts/application.html.erb:110]().

### notification-tray Controller
Wires up the notification tray to be sidebar-aware. When `sidebar_aware: true` is passed to the HTML document partial, it attaches this controller to the `<body>` [app/views/layouts/shared/_htmldoc.html.erb:17](). It ensures the notification tray is centered relative to the main content pane rather than the full viewport [app/views/layouts/shared/_htmldoc.html.erb:68]().

**Sources:** [app/javascript/controllers/app_layout_controller.js:1-62](), [app/views/layouts/application.html.erb:23-28,110-113](), [app/views/layouts/shared/_htmldoc.html.erb:17,68]()

---

## Layout Helper Methods

The `ApplicationHelper` defines key helpers for layout and navigation:

| Helper                   | Purpose                                                        |
|--------------------------|----------------------------------------------------------------|
| `icon(key, options)`     | Renders Lucide or custom SVG icons. Handles normalization to lowercase [app/helpers/application_helper.rb:35-56](). |
| `page_active?(path)`     | Determines if navigation link should show active state [app/helpers/application_helper.rb:76-78](). |
| `preview_gated_nav_item(item)` | Conditionally renders navigation items based on `preview_features_enabled?` [app/helpers/application_helper.rb:85-88](). |
| `plan_nav_item`          | Returns the appropriate navigation hash for Budgets/Goals based on feature flags [app/helpers/application_helper.rb:96-115](). |
| `assistant_icon`          | Returns icon key ("claw" vs "ai") based on `ASSISTANT_TYPE` or family settings [app/helpers/application_helper.rb:184-187](). |
| `show_super_admin_bar?`   | Determines visibility of the `impersonation_sessions/super_admin_bar` based on cookie state [app/helpers/application_helper.rb:171-177](). |

**Sources:** [app/helpers/application_helper.rb:35-187]()

---

## Code Entity Mapping

### Navigation and Controller Data Flow

```mermaid
graph LR
    subgraph "View Layer (Ruby templates)"
        LAYOUT["app/views/layouts/application.html.erb"]
        HTML_DOC["app/views/layouts/shared/_htmldoc.html.erb"]
        SETTINGS_LAYOUT["app/views/layouts/settings.html.erb"]
    end

    subgraph "Helper Layer (Ruby methods)"
        APP_HELPER["ApplicationHelper"]
        PAGE_ACTIVE["page_active?(path)"]
        PLAN_NAV["plan_nav_item"]
    end

    subgraph "JS Layer (Stimulus controllers)"
        APP_LAYOUT_CTRL["app-layout"]
        SIDEBAR_RESIZE_CTRL["sidebar-resize"]
        NOTIF_TRAY_CTRL["notification-tray"]
    end

    LAYOUT -- "uses" --> HTML_DOC
    LAYOUT -- "data-controller" --> APP_LAYOUT_CTRL
    LAYOUT -- "data-controller" --> SIDEBAR_RESIZE_CTRL
    HTML_DOC -- "data-controller" --> NOTIF_TRAY_CTRL
    
    LAYOUT -- "calls" --> PAGE_ACTIVE
    LAYOUT -- "calls" --> PLAN_NAV
    PLAN_NAV -- "uses" --> APP_HELPER
    SETTINGS_LAYOUT -- "uses" --> HTML_DOC
```
**Sources:** [app/views/layouts/application.html.erb:23-28](), [app/views/layouts/shared/_htmldoc.html.erb:9-17](), [app/helpers/application_helper.rb:76-115](), [app/views/layouts/settings.html.erb:1-10]()

### Sidebar Content Flow (Mobile & Desktop)

```mermaid
graph TD
    subgraph "Desktop Layout Entities"
        NAVBAR["Left Navbar (84px)"]
        LEFT_SB["Left Sidebar (0–320px)"]
        MAIN_CONTENT["Main Content (Main)"]
        RIGHT_SB["Right Sidebar (AI)"]
    end

    subgraph "Mobile Layout Entities"
        MOBILE_TOP["Top Nav Bar"]
        MOBILE_SIDEBAR["Mobile Sidebar (Overlay)"]
        MOBILE_MAIN["Mobile Main Content"]
        MOBILE_BOTTOM["Bottom Nav Bar"]
    end

    NAVBAR --> LEFT_SB
    LEFT_SB --> MAIN_CONTENT
    MAIN_CONTENT --> RIGHT_SB

    MOBILE_TOP --> MOBILE_MAIN
    MOBILE_BOTTOM --> MOBILE_MAIN
    MOBILE_SIDEBAR -. "data-app-layout-target='mobileSidebar'" .-> MOBILE_MAIN
```

**Sources:** [app/views/layouts/application.html.erb:32-198]()

---

# Page: Dashboard System

# Dashboard System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/concerns/breadcrumbable.rb](app/controllers/concerns/breadcrumbable.rb)
- [app/controllers/pages_controller.rb](app/controllers/pages_controller.rb)
- [app/javascript/controllers/bar_chart_controller.js](app/javascript/controllers/bar_chart_controller.js)
- [app/javascript/controllers/cashflow_expand_controller.js](app/javascript/controllers/cashflow_expand_controller.js)
- [app/javascript/controllers/dashboard_section_controller.js](app/javascript/controllers/dashboard_section_controller.js)
- [app/javascript/controllers/dashboard_sortable_controller.js](app/javascript/controllers/dashboard_sortable_controller.js)
- [app/javascript/controllers/goal_projection_chart_controller.js](app/javascript/controllers/goal_projection_chart_controller.js)
- [app/javascript/controllers/reports_section_controller.js](app/javascript/controllers/reports_section_controller.js)
- [app/javascript/controllers/reports_sortable_controller.js](app/javascript/controllers/reports_sortable_controller.js)
- [app/javascript/controllers/sankey_chart_controller.js](app/javascript/controllers/sankey_chart_controller.js)
- [app/javascript/utils/chart_tooltip.js](app/javascript/utils/chart_tooltip.js)
- [app/javascript/utils/sankey_zoom.mjs](app/javascript/utils/sankey_zoom.mjs)
- [app/javascript/utils/transactions_filter_url.mjs](app/javascript/utils/transactions_filter_url.mjs)
- [app/views/accounts/index/_account_groups.erb](app/views/accounts/index/_account_groups.erb)
- [app/views/budget_categories/_budget_category_donut.html.erb](app/views/budget_categories/_budget_category_donut.html.erb)
- [app/views/budgets/_actuals_summary.html.erb](app/views/budgets/_actuals_summary.html.erb)
- [app/views/layouts/shared/_breadcrumbs.html.erb](app/views/layouts/shared/_breadcrumbs.html.erb)
- [app/views/layouts/shared/_page_header.html.erb](app/views/layouts/shared/_page_header.html.erb)
- [app/views/pages/dashboard.html.erb](app/views/pages/dashboard.html.erb)
- [app/views/pages/dashboard/_balance_sheet.html.erb](app/views/pages/dashboard/_balance_sheet.html.erb)
- [app/views/pages/dashboard/_cashflow_sankey_chart.html.erb](app/views/pages/dashboard/_cashflow_sankey_chart.html.erb)
- [app/views/pages/dashboard/_group_weight.html.erb](app/views/pages/dashboard/_group_weight.html.erb)
- [app/views/pages/dashboard/_money_flow.html.erb](app/views/pages/dashboard/_money_flow.html.erb)
- [app/views/pages/dashboard/_net_worth_chart.html.erb](app/views/pages/dashboard/_net_worth_chart.html.erb)
- [app/views/pages/dashboard/_outflows_donut.html.erb](app/views/pages/dashboard/_outflows_donut.html.erb)
- [app/views/shared/_trend_change.html.erb](app/views/shared/_trend_change.html.erb)
- [config/importmap.rb](config/importmap.rb)
- [config/locales/breadcrumbs/en.yml](config/locales/breadcrumbs/en.yml)
- [config/locales/views/pages/en.yml](config/locales/views/pages/en.yml)
- [test/controllers/pages_controller_test.rb](test/controllers/pages_controller_test.rb)
- [test/javascript/utils/sankey_zoom_test.mjs](test/javascript/utils/sankey_zoom_test.mjs)
- [test/javascript/utils/transactions_filter_url_test.mjs](test/javascript/utils/transactions_filter_url_test.mjs)
- [vendor/javascript/@floating-ui--core.js](vendor/javascript/@floating-ui--core.js)
- [vendor/javascript/@floating-ui--dom.js](vendor/javascript/@floating-ui--dom.js)
- [vendor/javascript/@floating-ui--utils--dom.js](vendor/javascript/@floating-ui--utils--dom.js)
- [vendor/javascript/@floating-ui--utils.js](vendor/javascript/@floating-ui--utils.js)

</details>



## Purpose and Scope

The Dashboard System is the primary landing page for authenticated users in Sure. It delivers a modular, real-time financial overview by aggregating data across all family accounts. The system features multiple interactive widgets such as cashflow visualizations, category outflows, investment summaries, net-worth trends, and balance sheets. Users can customize the layout by reordering and collapsing these sections, with preferences stored persistently on their profile.

This page details the internal structure, data flows, key functions and classes, and the client-side behaviors enabling this modular dashboard experience.

**Sources:** [app/controllers/pages_controller.rb:35-70](), [app/views/pages/dashboard.html.erb:1-40]()

---

## Architecture Overview

The dashboard follows the Rails MVC pattern supplemented by Hotwire technologies (Turbo and Stimulus). Controller actions gather data from domain models primarily via the `Current.family` context and associated statement models:

- `BalanceSheet` [app/models/balance_sheet.rb:1-83]() (referenced in [app/controllers/pages_controller.rb:40]())
- `IncomeStatement` (referenced in [app/controllers/pages_controller.rb:47]())
- `InvestmentStatement` (referenced in [app/controllers/pages_controller.rb:41]())

These statement objects provide the summarized financial data required by each dashboard widget.

The `PagesController#dashboard` action controls the flow:

- Loads family-wide statements and accounts [app/controllers/pages_controller.rb:40-42]().
- Computes cashflow data (income, expense, and net totals) using `IncomeStatement` [app/controllers/pages_controller.rb:47-50]().
- Retrieves insights for the feed if the `preview_features_enabled?` gate is passed [app/controllers/pages_controller.rb:56]().
- Builds data structures for each dashboard section via `build_dashboard_sections` [app/controllers/pages_controller.rb:67]().
- Determines layout dimensions based on `DASHBOARD_SECTION_LAYOUTS` and user preferences [app/controllers/pages_controller.rb:10-22]().

The view (`pages/dashboard.html.erb`) dynamically renders each section as a Turbo Frame with corresponding partials and Stimulus controllers for interactivity [app/views/pages/dashboard.html.erb:32-64]().

### Request Flow Diagram

Title: Dashboard Request and Data Flow
```mermaid
graph TB
    Request["GET / (PagesController#dashboard)"]
    Controller["PagesController"]
    Family["Current.family"]
    BS["BalanceSheet"]
    IS["IncomeStatement"]
    InvS["InvestmentStatement"]
    Build["build_dashboard_sections"]
    View["pages/dashboard.html.erb"]
    
    Request --> Controller
    Controller --> Family
    Controller --> BS
    Controller --> IS
    Controller --> InvS
    Controller --> Build
    Build --> View
    
    IS -- "income_totals" --> Build
    IS -- "expense_totals" --> Build
    BS -- "net_worth_series" --> View
```

**Sources:** [app/controllers/pages_controller.rb:35-70](), [app/views/pages/dashboard.html.erb:32-40]()

---

## Dashboard Sections

The dashboard surface consists of individual sections representing different financial data views. Each section is defined by metadata including a unique key, localized title, partial to render, and layout configuration [app/controllers/pages_controller.rb:147-182]().

### Section Configuration

The section metadata is built in `PagesController#build_dashboard_sections`. It declares all available sections and applies user preferences:

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `key` | String | Unique identifier for ordering and persistence (e.g., `money_flow`) [app/controllers/pages_controller.rb:160]() |
| `title` | i18n Key | Translation key for the section header [app/controllers/pages_controller.rb:161]() |
| `partial` | String | Path to the ERB partial used to render the section [app/controllers/pages_controller.rb:162]() |
| `layout` | Hash | Contains `col_span`, `grow`, and `width_toggle` settings [app/controllers/pages_controller.rb:10-22]() |
| `visible` | Boolean | Conditional flag based on data presence (e.g., `@accounts.any?`) [app/controllers/pages_controller.rb:165]() |

**Sources:** [app/controllers/pages_controller.rb:10-22](), [app/controllers/pages_controller.rb:147-182]()

### Section Types and Code Entity Mapping

Title: Dashboard Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        NW["Net Worth"]
        CF["Cashflow"]
        INV["Investments"]
        MF["Money Flow"]
        INS["Insights Feed"]
    end

    subgraph "Code Entity Space"
        NW --> NW_P["pages/dashboard/_net_worth_chart"]
        CF --> CF_P["pages/dashboard/_cashflow_sankey"]
        INV --> INV_P["pages/dashboard/_investment_summary"]
        MF --> MF_P["pages/dashboard/_money_flow"]
        INS --> INS_P["pages/dashboard/_insights_feed"]
        
        NW_P -.-> BS_M["BalanceSheet model"]
        CF_P -.-> IS_M["IncomeStatement model"]
        MF_P -.-> IS_M
        INS_P -.-> I_M["Insight model"]
    end
```

**Sources:** [app/controllers/pages_controller.rb:133-182](), [app/views/pages/dashboard.html.erb:42-64]()

---

## User Customization & Preferences

Users can personalize the dashboard through several mechanisms:

- **Two-Column Layout:** A grid view enabled via `Current.user.dashboard_two_column?` [app/views/pages/dashboard.html.erb:39-40]().
- **Reordering:** Sections are draggable using the `dashboard-sortable` controller [app/javascript/controllers/dashboard_sortable_controller.js:1-21]().
- **Sizing:** Adjusting widget height presets (`compact`, `auto`, `tall`) and width (`single`, `full`) [app/controllers/pages_controller.rb:28-30](), [app/views/pages/dashboard.html.erb:95-118]().
- **Collapsing:** Toggling section visibility using the `dashboard-section` controller [app/views/pages/dashboard.html.erb:49-51]().

### Preference Persistence

Preferences are updated via `PagesController#update_preferences`, which accepts `collapsed_sections`, `section_order`, and `dashboard_section_layout` [app/controllers/pages_controller.rb:76-82](), [app/controllers/pages_controller.rb:120-127]().

Title: Preferences Update Flow
```mermaid
sequenceDiagram
    participant U as User
    participant S as Stimulus (dashboard-sortable)
    participant C as PagesController#update_preferences
    participant M as User Model
    
    U->>S: Drag & Drop Section
    S->>C: PATCH /dashboard/preferences (section_order)
    C->>M: update_dashboard_preferences
    M-->>C: success
    C-->>S: 200 OK
```

**Sources:** [app/controllers/pages_controller.rb:76-82](), [app/javascript/controllers/dashboard_sortable_controller.js:242-255]()

---

## Section Reordering (Drag & Drop)

The `dashboard_sortable_controller.js` manages reordering logic:

- **Mouse Drag:** Standard `dragstart` and `drop` events [app/javascript/controllers/dashboard_sortable_controller.js:24-76]().
- **Touch Interaction:** Implements a `holdDelay` (default 800ms) to distinguish between scrolling and dragging on mobile [app/javascript/controllers/dashboard_sortable_controller.js:7-9](), [app/javascript/controllers/dashboard_sortable_controller.js:82-107]().
- **Keyboard Accessibility:** Supports reordering via Arrow keys after "grabbing" a section with Enter or Space [app/javascript/controllers/dashboard_sortable_controller.js:205-233]().

**Sources:** [app/javascript/controllers/dashboard_sortable_controller.js:1-255]()

---

## Dashboard Visualizations

### 1. Balance Sheet
- **Data Source:** `BalanceSheet` model [app/views/pages/dashboard/_balance_sheet.html.erb:4]().
- **Structure:** Displays assets and liabilities with weight bars [app/views/pages/dashboard/_balance_sheet.html.erb:21-25]().
- **Logic:** Calculates account weight as a percentage of the classification total [app/views/pages/dashboard/_balance_sheet.html.erb:87-90]().

### 2. Outflows Donut
- **Data Source:** `IncomeStatement#net_category_totals` [app/controllers/pages_controller.rb:50]().
- **Visualization:** Uses the `donut-chart` Stimulus controller [app/views/pages/dashboard/_outflows_donut.html.erb:8-15]().
- **Interaction:** Segments are highlightable and link to filtered transaction views [app/views/pages/dashboard/_outflows_donut.html.erb:92-102]().

### 3. Money Flow
- **Data Source:** `IncomeStatement` data built via `build_money_flow_data` [app/controllers/pages_controller.rb:65]().
- **Config:** Displays the last 6 months of income vs. expenses [app/controllers/pages_controller.rb:26]().
- **Component:** Uses `bar-chart` controller for rendering [app/views/pages/dashboard/_money_flow.html.erb:98-102]().

### 4. Net Worth Chart
- **Data Source:** `BalanceSheet#net_worth_series` [app/views/pages/dashboard/_net_worth_chart.html.erb:4]().
- **Visualization:** Uses the `time-series-chart` Stimulus controller which leverages D3.js [app/views/pages/dashboard/_net_worth_chart.html.erb:23-24]().
- **Features:** Supports trendline splitting and responsive heights via CSS variables [app/views/pages/dashboard/_net_worth_chart.html.erb:22]().

### 5. Cashflow Sankey
- **Data Source:** `PagesController#build_cashflow_sankey_data` [app/controllers/pages_controller.rb:52]().
- **Visualization:** Uses the `sankey-chart` Stimulus controller [app/javascript/controllers/sankey_chart_controller.js:12]().
- **Interaction:** Supports zooming into specific nodes (`#zoomIn`) and navigating to filtered transaction lists for category nodes via `Turbo.visit` [app/javascript/controllers/sankey_chart_controller.js:163-186]().

**Sources:** [app/views/pages/dashboard/_balance_sheet.html.erb:1-130](), [app/views/pages/dashboard/_outflows_donut.html.erb:1-118](), [app/controllers/pages_controller.rb:52-65](), [app/javascript/controllers/sankey_chart_controller.js:1-200](), [app/views/pages/dashboard/_net_worth_chart.html.erb:1-31](), [app/views/pages/dashboard/_money_flow.html.erb:1-135]()

---

# Page: Reports & Analytics

# Reports & Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/reports_controller.rb](app/controllers/reports_controller.rb)
- [app/javascript/controllers/time_series_chart_controller.js](app/javascript/controllers/time_series_chart_controller.js)
- [app/models/balance_sheet/net_worth_breakdown_series_builder.rb](app/models/balance_sheet/net_worth_breakdown_series_builder.rb)
- [app/models/entry_search.rb](app/models/entry_search.rb)
- [app/models/income_statement.rb](app/models/income_statement.rb)
- [app/models/income_statement/category_stats.rb](app/models/income_statement/category_stats.rb)
- [app/models/income_statement/family_stats.rb](app/models/income_statement/family_stats.rb)
- [app/models/income_statement/totals.rb](app/models/income_statement/totals.rb)
- [app/models/series.rb](app/models/series.rb)
- [app/models/transaction/search.rb](app/models/transaction/search.rb)
- [app/views/accountable_sparklines/show.html.erb](app/views/accountable_sparklines/show.html.erb)
- [app/views/accounts/sparkline.html.erb](app/views/accounts/sparkline.html.erb)
- [app/views/pages/dashboard/_investment_summary.html.erb](app/views/pages/dashboard/_investment_summary.html.erb)
- [app/views/reports/_breakdown_table.html.erb](app/views/reports/_breakdown_table.html.erb)
- [app/views/reports/_budget_performance.html.erb](app/views/reports/_budget_performance.html.erb)
- [app/views/reports/_category_row.html.erb](app/views/reports/_category_row.html.erb)
- [app/views/reports/_empty_state.html.erb](app/views/reports/_empty_state.html.erb)
- [app/views/reports/_investment_performance.html.erb](app/views/reports/_investment_performance.html.erb)
- [app/views/reports/_net_worth.html.erb](app/views/reports/_net_worth.html.erb)
- [app/views/reports/_summary_dashboard.html.erb](app/views/reports/_summary_dashboard.html.erb)
- [app/views/reports/_transactions_breakdown.html.erb](app/views/reports/_transactions_breakdown.html.erb)
- [app/views/reports/_trends_insights.html.erb](app/views/reports/_trends_insights.html.erb)
- [app/views/reports/index.html.erb](app/views/reports/index.html.erb)
- [app/views/reports/print.html.erb](app/views/reports/print.html.erb)
- [config/locales/views/reports/en.yml](config/locales/views/reports/en.yml)
- [lib/money.rb](lib/money.rb)
- [lib/money/formatting.rb](lib/money/formatting.rb)
- [test/controllers/reports_controller_test.rb](test/controllers/reports_controller_test.rb)
- [test/lib/money_test.rb](test/lib/money_test.rb)
- [test/models/account/entry_test.rb](test/models/account/entry_test.rb)
- [test/models/balance_sheet/net_worth_breakdown_series_builder_test.rb](test/models/balance_sheet/net_worth_breakdown_series_builder_test.rb)
- [test/models/income_statement_test.rb](test/models/income_statement_test.rb)
- [test/models/series_test.rb](test/models/series_test.rb)
- [test/models/transaction/search_test.rb](test/models/transaction/search_test.rb)

</details>



This document describes the financial reporting and analytics subsystem, which provides structured data views of a family's financial position through statement objects and specialized report controllers. These systems aggregate entry data and account balances into standardized financial reports, including balance sheets, income statements, and investment performance metrics.

## Overview

The reporting system follows a statement-based architecture where the `Family` model acts as a factory for report objects. Each statement type aggregates data from the family's accounts and entries, applying business logic to classify, group, and calculate financial metrics. Reports support time-based filtering through the `Periodable` concern and specialized visualization components.

**Sources:** [app/models/family.rb:118-196](), [app/controllers/reports_controller.rb:1-17]()

## Statement Object Architecture

### Statement Factory Pattern

The `Family` model provides memoized factory methods for each statement type, ensuring efficient instantiation across multiple report accesses within a request.

Title: Reporting Logic Data Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        FamilyNL["Family Entity"]
        BSNL["Balance Sheet"]
        ISNL["Income Statement"]
        IFSNL["Investment Flow Statement"]
    end

    subgraph "Code Entity Space"
        Family["app/models/family.rb"]
        BalanceSheet["app/models/balance_sheet.rb"]
        IncomeStatement["app/models/income_statement.rb"]
        InvestmentFlowStatement["app/models/investment_flow_statement.rb"]
        
        Family -->|"balance_sheet()"| BalanceSheet
        Family -->|"income_statement()"| IncomeStatement
        Family -->|"InvestmentFlowStatement.new(family)"| InvestmentFlowStatement
        
        BalanceSheet -->|"queries"| Accounts["app/models/account.rb"]
        BalanceSheet -->|"queries"| Entries["app/models/entry.rb"]
        
        IncomeStatement -->|"queries"| Transactions["app/models/transaction.rb"]
    end

    FamilyNL --- Family
    BSNL --- BalanceSheet
    ISNL --- IncomeStatement
    IFSNL --- InvestmentFlowStatement
```

- **`BalanceSheet`**: Aggregates account balances organized by classification (Assets, Liabilities). It utilizes `AccountTotals` to fetch current values and `NetWorthSeriesBuilder` for historical trends [app/models/balance_sheet.rb:1-83]().
- **`IncomeStatement`**: Aggregates transactions by category and classification to determine cash flow and savings rates [app/models/income_statement.rb:1-185]().
- **`InvestmentFlowStatement`**: Specifically tracks money flowing in and out of investment accounts via contributions and withdrawals [app/controllers/reports_controller.rb:137]().

**Sources:** [app/models/family.rb:118-124](), [app/controllers/reports_controller.rb:136-137](), [app/models/income_statement.rb:10-13](), [app/models/balance_sheet.rb:58-64]()

### Income Statement Logic

The `IncomeStatement` class handles the calculation of income and expense totals, as well as category-level breakdowns.

- **Transaction Scoping**: By default, it excludes pending transactions to ensure budget totals only reflect posted activity [app/models/income_statement.rb:21-23]().
- **Category Aggregation**: The `net_category_totals` method calculates the net flow for each category, identifying whether it resulted in a net expense or net income for the period [app/models/income_statement.rb:52-113]().
- **Eligible Accounts**: Calculations are restricted to "eligible" accounts—those that are visible, included in reports, and not tax-advantaged (like 401ks), as retirement contributions are not considered daily expenses [app/models/income_statement.rb:133-141]().
- **Statistical Metrics**: Provides `median_expense` and `avg_expense` calculations for both the whole family and specific categories to assist with budget planning [app/models/income_statement.rb:143-157]().

**Sources:** [app/models/income_statement.rb:16-167](), [app/models/transaction/search.rb:51-60]()

## Report Generation and Period Selection

The `ReportsController` manages the lifecycle of a report request, utilizing the `Periodable` concern to handle date ranges [app/controllers/reports_controller.rb:1-2]().

### Period Selection Logic

Users select periods which are parsed into `Period` objects. The system handles several predefined types:

| Period Type | Description | Reference |
| :--- | :--- | :--- |
| `monthly` | Single calendar month | [app/views/reports/index.html.erb:34-35]() |
| `quarterly` | Three-month calendar block | [app/views/reports/index.html.erb:34-35]() |
| `ytd` | Year-to-date starting Jan 1st | [app/views/reports/index.html.erb:34-35]() |
| `last_6_months`| Rolling window of 6 months | [app/views/reports/index.html.erb:34-35]() |
| `custom` | Arbitrary start and end dates | [app/views/reports/index.html.erb:44-66]() |

The `setup_report_data` method initializes all metrics required for the view, including aggregated income/expense totals, trend data, investment metrics, and net worth [app/controllers/reports_controller.rb:101-144]().

**Sources:** [app/controllers/reports_controller.rb:101-144](), [app/views/reports/index.html.erb:31-117](), [app/models/period.rb:12-95]()

### Export & Integrations

- **CSV Export**: `ReportsController#export_transactions` generates a CSV file of the activity breakdown for the selected period [app/controllers/reports_controller.rb:32-71]().
- **Google Sheets**: A dedicated instruction modal provides an `=IMPORTDATA` formula. This formula includes the user's API key (if present) to allow Google's servers to fetch the CSV data directly [app/controllers/reports_controller.rb:73-89]().
- **Print Mode**: A specialized layout is provided via `ReportsController#print` for generating clean paper copies of financial statements [app/controllers/reports_controller.rb:18-22]().

**Sources:** [app/controllers/reports_controller.rb:32-89](), [app/views/reports/_transactions_breakdown.html.erb:15-29]()

## Visualization Components

### Time Series Charts

General trend charts (Net Worth, Account Balances) are powered by Stimulus controllers and specialized builders like `Balance::ChartSeriesBuilder`.

- **Data Aggregation**: `Balance::ChartSeriesBuilder` executes complex SQL queries using `generate_series` to calculate balances (cash, holdings, gains) across arbitrary intervals and currencies [app/models/balance/chart_series_builder.rb:14-62](), [app/models/balance/chart_series_builder.rb:147-160]().
- **Net Worth Chart**: The `net-worth-chart` Stimulus controller initializes the D3 visualization for net worth trends, using JSON data provided by the server [app/views/reports/_net_worth.html.erb:42-51]().
- **Time Series Controller**: The `time-series-chart` Stimulus controller handles generic time-series data, providing trendlines, tooltips, and empty states [app/javascript/controllers/time_series_chart_controller.js:7-130]().
- **Sparklines**: Minimalist charts for individual accounts are generated via `AccountableSparklinesController` [app/controllers/accountable_sparklines_controller.rb:1-15]().

**Sources:** [app/models/balance/chart_series_builder.rb:1-132](), [app/views/reports/_net_worth.html.erb:42-51](), [app/javascript/controllers/time_series_chart_controller.js:7-130](), [app/controllers/accountable_sparklines_controller.rb:1-15]()

### Investment Performance

Reports include specialized views for investment tracking, including portfolio value, total return, and tax treatment breakdown.

- **Holdings Visualization**: The `_investment_performance.html.erb` partial renders top holdings with weight, value, and return metrics [app/views/reports/_investment_performance.html.erb:74-126]().
- **Tax Treatment**: Gains are categorized by tax treatment (e.g., Taxable, Tax-advantaged) using the `tax_treatment_pill_tone` helper to visually distinguish account types [app/views/reports/_investment_performance.html.erb:129-150]().

**Sources:** [app/views/reports/_investment_performance.html.erb:1-150]()

## Data Flow Architecture

The following diagram maps the flow from a user request to the rendered reporting components.

Title: Reports Request and UI Rendering Flow
```mermaid
graph TD
    subgraph "Web Layer"
        RC["ReportsController"]
        RP["Periodable (Concern)"]
        RTB["_transactions_breakdown.html.erb"]
    end

    subgraph "Logic Layer"
        FM["Family (Model)"]
        BS["BalanceSheet (Model)"]
        IS["IncomeStatement (Model)"]
        BCSB["Balance::ChartSeriesBuilder"]
    end

    subgraph "Client Layer"
        NWC["net-worth-chart (Stimulus)"]
        TSC["time-series-chart (Stimulus)"]
        RSC["reports-sortable (Stimulus)"]
        D3["D3.js Library"]
    end

    RC --> RP
    RC --> FM
    FM --> BS
    FM --> IS
    BS --> BCSB
    
    RC -- "JSON Data" --> NWC
    RC -- "JSON Data" --> TSC
    RTB -- "UI Actions" --> RSC
    NWC --> D3
    TSC --> D3
```

- `ReportsController` acts as the orchestrator, fetching data from `BalanceSheet`, `IncomeStatement`, and `InvestmentFlowStatement` [app/controllers/reports_controller.rb:114-138]().
- `Balance::ChartSeriesBuilder` is the primary engine for historical balance data, handling currency conversion and sign inversion for liabilities [app/models/balance/chart_series_builder.rb:142-144]().
- View partials receive this data and initialize Stimulus controllers like `reports-sortable` for UI reordering and `net-worth-chart` for D3 rendering [app/views/reports/index.html.erb:131-152]().

**Sources:** [app/controllers/reports_controller.rb:1-196](), [app/models/balance/chart_series_builder.rb:1-132](), [app/views/reports/index.html.erb:120-152]()

---

# Page: Design System & UI Components

# Design System & UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.erb_lint.yml](.erb_lint.yml)
- [app/assets/tailwind/sure-design-system/_generated.css](app/assets/tailwind/sure-design-system/_generated.css)
- [app/assets/tailwind/sure-design-system/components.css](app/assets/tailwind/sure-design-system/components.css)
- [app/components/DS/alert.html.erb](app/components/DS/alert.html.erb)
- [app/components/DS/alert.rb](app/components/DS/alert.rb)
- [app/components/DS/buttonish.rb](app/components/DS/buttonish.rb)
- [app/components/DS/dialog.html.erb](app/components/DS/dialog.html.erb)
- [app/components/DS/dialog.rb](app/components/DS/dialog.rb)
- [app/components/DS/menu.html.erb](app/components/DS/menu.html.erb)
- [app/components/DS/menu.rb](app/components/DS/menu.rb)
- [app/components/DS/menu_controller.js](app/components/DS/menu_controller.js)
- [app/components/DS/menu_item.html.erb](app/components/DS/menu_item.html.erb)
- [app/components/DS/menu_item.rb](app/components/DS/menu_item.rb)
- [app/components/DS/pill.html.erb](app/components/DS/pill.html.erb)
- [app/components/DS/pill.rb](app/components/DS/pill.rb)
- [app/components/DS/popover.html.erb](app/components/DS/popover.html.erb)
- [app/components/DS/popover.rb](app/components/DS/popover.rb)
- [app/components/DS/popover_controller.js](app/components/DS/popover_controller.js)
- [app/components/DS/select.html.erb](app/components/DS/select.html.erb)
- [app/components/DS/select.rb](app/components/DS/select.rb)
- [app/components/DS/toggle.html.erb](app/components/DS/toggle.html.erb)
- [app/components/DS/toggle.rb](app/components/DS/toggle.rb)
- [app/components/DS/tooltip.html.erb](app/components/DS/tooltip.html.erb)
- [app/components/DS/tooltip.rb](app/components/DS/tooltip.rb)
- [app/components/DS/tooltip_controller.js](app/components/DS/tooltip_controller.js)
- [app/components/provider_sync_summary.html.erb](app/components/provider_sync_summary.html.erb)
- [app/components/provider_sync_summary.rb](app/components/provider_sync_summary.rb)
- [app/controllers/settings/debugs_controller.rb](app/controllers/settings/debugs_controller.rb)
- [app/helpers/styled_form_builder.rb](app/helpers/styled_form_builder.rb)
- [app/javascript/controllers/category_badge_select_controller.js](app/javascript/controllers/category_badge_select_controller.js)
- [app/javascript/controllers/expandable_controller.js](app/javascript/controllers/expandable_controller.js)
- [app/javascript/controllers/select_controller.js](app/javascript/controllers/select_controller.js)
- [app/javascript/controllers/split_transaction_controller.js](app/javascript/controllers/split_transaction_controller.js)
- [app/jobs/debug_log_cleanup_job.rb](app/jobs/debug_log_cleanup_job.rb)
- [app/models/concerns/sync_stats/collector.rb](app/models/concerns/sync_stats/collector.rb)
- [app/models/debug_log_entry.rb](app/models/debug_log_entry.rb)
- [app/views/accounts/show/_activity.html.erb](app/views/accounts/show/_activity.html.erb)
- [app/views/entries/_entry_group.html.erb](app/views/entries/_entry_group.html.erb)
- [app/views/imports/_importing.html.erb](app/views/imports/_importing.html.erb)
- [app/views/imports/_table.html.erb](app/views/imports/_table.html.erb)
- [app/views/pages/dashboard/_cashflow_sankey.html.erb](app/views/pages/dashboard/_cashflow_sankey.html.erb)
- [app/views/redbark_items/_redbark_item.html.erb](app/views/redbark_items/_redbark_item.html.erb)
- [app/views/redbark_items/select_existing_account.html.erb](app/views/redbark_items/select_existing_account.html.erb)
- [app/views/settings/background_jobs/show.html.erb](app/views/settings/background_jobs/show.html.erb)
- [app/views/settings/debugs/_log_table.html.erb](app/views/settings/debugs/_log_table.html.erb)
- [app/views/settings/debugs/show.html.erb](app/views/settings/debugs/show.html.erb)
- [app/views/settings/providers/_redbark_panel.html.erb](app/views/settings/providers/_redbark_panel.html.erb)
- [app/views/simplefin_items/edit.html.erb](app/views/simplefin_items/edit.html.erb)
- [app/views/splits/_category_select.html.erb](app/views/splits/_category_select.html.erb)
- [app/views/splits/edit.html.erb](app/views/splits/edit.html.erb)
- [app/views/splits/new.html.erb](app/views/splits/new.html.erb)
- [app/views/transactions/new.html.erb](app/views/transactions/new.html.erb)
- [app/views/transfers/new.html.erb](app/views/transfers/new.html.erb)
- [config/locales/views/settings/uk.yml](config/locales/views/settings/uk.yml)
- [config/locales/views/settings/zh-TW.yml](config/locales/views/settings/zh-TW.yml)
- [design/tokens/README.md](design/tokens/README.md)
- [design/tokens/sure.tokens.json](design/tokens/sure.tokens.json)
- [test/components/DS/menu_item_test.rb](test/components/DS/menu_item_test.rb)
- [test/components/DS/pill_test.rb](test/components/DS/pill_test.rb)
- [test/components/previews/menu_component_preview.rb](test/components/previews/menu_component_preview.rb)
- [test/components/previews/pill_component_preview.rb](test/components/previews/pill_component_preview.rb)
- [test/controllers/settings/debugs_controller_test.rb](test/controllers/settings/debugs_controller_test.rb)
- [test/system/ds_overlay_morph_test.rb](test/system/ds_overlay_morph_test.rb)

</details>



This page documents the Sure application's design system and reusable UI components. Sure leverages **ViewComponent** for modular UI, **Tailwind CSS v4** for styling driven by a central design token system, and **Hotwire (Turbo/Stimulus)** for reactive client-side behaviors.

---

## Design System CSS Foundation

Sure employs a token-based design system defined in JSON format as the single source of truth for style constants. These tokens are authored in `design/tokens/sure.tokens.json` [design/tokens/sure.tokens.json:1-85]() and compiled into CSS variables for Tailwind v4 via the `npm run tokens:build` pipeline, producing `app/assets/tailwind/sure-design-system/_generated.css` [app/assets/tailwind/sure-design-system/_generated.css:1-130]().

### Design Tokens & Theming
- **Typography**: Uses the `Geist` font family for sans-serif and `Geist Mono` for monospace [design/tokens/sure.tokens.json:6-14](). Weights are standardized to medium (500) and semibold (600) [design/tokens/sure.tokens.json:15-18]().
- **Color Palette**: Defines semantic colors including `success` (green), `warning` (yellow), `destructive` (red), and `info` (blue), alongside a comprehensive grayscale ramp (`gray-25` to `gray-900`) and alpha-transparent overlays [app/assets/tailwind/sure-design-system/_generated.css:10-130]().
- **Dark Mode Support**: Tokens include `sure.dark` extensions to provide alternate values for dark theme variants, ensuring contrast adaptation [design/tokens/sure.tokens.json:21-39]().
- **Focus States**: A canonical keyboard-focus indicator (`--color-focus-ring`) is implemented to provide accessible navigation across components [app/assets/tailwind/sure-design-system/_generated.css:20]().

**Design Tokens Build Pipeline**
```mermaid
graph TD
    JSON["design/tokens/sure.tokens.json"] -- "npm run tokens:build" --> GeneratedCSS["app/assets/tailwind/sure-design-system/_generated.css"]
    GeneratedCSS -- "Defines CSS Variables" --> TailwindEngine["Tailwind CSS v4 Engine"]
    TailwindEngine -- "Creates Utility Classes" --> ViewComponents["DS:: ViewComponents & ERB Templates"]
```
Sources: [design/tokens/sure.tokens.json:1-85](), [app/assets/tailwind/sure-design-system/_generated.css:1-130]()

---

## Core UI Components (`DS::` Namespace)

The `DS::` namespace encapsulates reusable building blocks implemented as `ViewComponent` classes.

### Form Architecture & Styled Builders
Sure uses a custom `StyledFormBuilder` to ensure all standard Rails form helpers automatically apply design system styles [app/helpers/styled_form_builder.rb:1-20]().
- **Automatic Styling**: Methods like `text_field`, `email_field`, and `password_field` are wrapped to inject `form-field` container classes and `form-field__input` Tailwind classes [app/helpers/styled_form_builder.rb:108-135]().
- **Complex Inputs**: The builder integrates specialized components like `DS::Select` for `collection_select` [app/helpers/styled_form_builder.rb:38-64](), `DS::Toggle` for boolean switches [app/helpers/styled_form_builder.rb:75-91](), and `money_field` for currency-aware inputs [app/helpers/styled_form_builder.rb:66-73]().
- **Labels & Tooltips**: Supports mandatory field indicators (asterisks) and contextual help tooltips integrated directly into the field header [app/helpers/styled_form_builder.rb:141-166]().

### Buttons & Links (`DS::Buttonish`)
`DS::Buttonish` serves as an abstract base class for `DS::Button` and `DS::Link`, providing a unified visual language [app/components/DS/buttonish.rb:1-172]().
- **Variants**: Supports `primary`, `secondary`, `destructive`, `outline`, `outline_destructive`, `ghost`, `icon`, and `icon_inverse` variants [app/components/DS/buttonish.rb:2-35]().
- **Sizing**: Implements `sm`, `md`, and `lg` rails. Icon-only buttons include `pointer-coarse` media query overrides to ensure a minimum 44x44px touch target for mobile accessibility [app/components/DS/buttonish.rb:46-65]().

### Dialogs & Drawers (`DS::Dialog`)
The `DS::Dialog` component provides a robust modal and drawer system with native `<dialog>` behavior [app/components/DS/dialog.rb:1-42]().
- **Widths**: Supports `sm`, `md`, `lg`, `full`, and a special `expanded` width (96vw) for charts and diagnostic tables [app/components/DS/dialog.rb:54-60]().
- **Interaction**: Managed by the `DS--dialog` Stimulus controller. It handles `clickOutside` behavior, auto-opening on frame load, and closing via the `Escape` hotkey [app/components/DS/dialog.rb:134-147]().
- **Expansion Pattern**: Diagnostic views like the debug log use an `expandable` controller to reopen cramped tables in an `expanded` dialog variant [app/views/settings/debugs/show.html.erb:56-90]().

### Semantic Pills (`DS::Pill`)
`DS::Pill` handles status badges and category tags using semantic aliases to map to visual tones [app/components/DS/pill.rb:1-17]().
- **Modes**:
    - `marker: true`: Uppercase 10/11px text for stage markers (e.g., "BETA") [app/components/DS/pill.rb:24-27]().
    - `marker: false`: Standard case status badges or category tags [app/components/DS/pill.rb:28-32]().
- **Customization**: Supports `custom_color` for user-defined entities like categories, using `color-mix` to generate subtle backgrounds from a single hex value [app/components/DS/pill.rb:79](), [app/components/DS/pill.rb:110-125]().

**Component Mapping: UI to Code Entities**
```mermaid
graph LR
    subgraph "Natural Language Space"
        ActionButton["Action Button"]
        ActionMenu["Context Menu"]
        SearchSelect["Searchable Select"]
        FormInput["Styled Input"]
        ToggleSwitch["Toggle Switch"]
        StatusPill["Status Badge"]
        ModalWindow["Modal Dialog"]
    end

    subgraph "Code Entity Space"
        ActionButton --> Buttonish["DS::Buttonish"]
        ActionMenu --> MenuComp["DS::Menu"]
        SearchSelect --> SelectComp["DS::Select"]
        FormInput --> FormBuilder["StyledFormBuilder"]
        ToggleSwitch --> ToggleComp["DS::Toggle"]
        StatusPill --> PillComp["DS::Pill"]
        ModalWindow --> DialogComp["DS::Dialog"]
        
        Buttonish -.-> "app/components/DS/buttonish.rb"
        MenuComp -.-> "app/components/DS/menu.rb"
        SelectComp -.-> "app/components/DS/select.rb"
        FormBuilder -.-> "app/helpers/styled_form_builder.rb"
        ToggleComp -.-> "app/components/DS/toggle.rb"
        PillComp -.-> "app/components/DS/pill.rb"
        DialogComp -.-> "app/components/DS/dialog.rb"
    end
```
Sources: [app/components/DS/dialog.rb:1-169](), [app/components/DS/pill.rb:1-125](), [app/helpers/styled_form_builder.rb:1-167](), [app/components/DS/buttonish.rb:1-172]()

---

## Interactive Patterns & Controllers

### Custom Selects
The `DS::Select` component provides a rich alternative to standard browser selects, supporting logos, badges, and search [app/components/DS/select.html.erb:1-110]().
- **Keyboard Navigation**: The `select_controller.js` manages focus between the trigger and the listbox, utilizing `floating-ui` for positioning [app/javascript/controllers/select_controller.js:1-128]().
- **Searchable Mode**: Integrates with the `list-filter` controller to allow users to filter large collections (e.g., account selection) [app/components/DS/select.html.erb:36-47]().
- **Visual Variants**: Supports `:simple`, `:logo` (for accounts/institutions), and `:badge` (for categories/tags) [app/components/DS/select.html.erb:70-105]().

### Action Menus
The `DS::Menu` component implements a strict ARIA action-list pattern [app/components/DS/menu_controller.js:10-15]().
- **Roving Tabindex**: Managed by `menu_controller.js`, allowing keyboard users to navigate items via Arrow Up/Down and activate via Enter/Space [app/components/DS/menu_controller.js:70-112]().
- **Positioning**: Uses `@floating-ui/dom` to handle responsive placement and flip behavior [app/components/DS/menu_controller.js:164-191]().

### List Filtering & Searching
The `list-filter` Stimulus controller provides case- and diacritic-insensitive filtering for lists of items [app/javascript/controllers/list_filter_controller.js:1-177]().
- **Normalization**: Uses `NFD` normalization and `\p{Mark}` regex to strip accents (e.g., "prestecs" matches "Prèstecs") [app/javascript/controllers/list_filter_controller.js:92-97]().
- **Usage**: Employed in account filters for the Money Flow dashboard [app/views/pages/dashboard/_money_flow.html.erb:50-66]() and the debug log category filters [app/views/settings/debugs/show.html.erb:5-21]().

### Data Visualization
- **Bar Charts**: The `bar-chart` Stimulus controller renders income vs. expense bars using Chart.js, supporting currency formatting and privacy-sensitive data masking [app/views/pages/dashboard/_money_flow.html.erb:97-103]().
- **Sankey Charts**: Used for cashflow visualization, including an expansion pattern that moves the chart from a dashboard widget into a full-screen `DS::Dialog` with `width: "expanded"` [app/views/pages/dashboard/_cashflow_sankey.html.erb:2-14]().

---

## Internationalization (i18n)

UI labels, component tooltips, and action texts are managed through dedicated locale files.
- **Component Labels**: Common UI elements like the `period_picker` and `dialog` close buttons are defined in `config/locales/views/components/en.yml` [config/locales/views/components/en.yml:1-104]().
- **Debug & Diagnostics**: Filters for background jobs and debug logs are translated across supported languages including German, Traditional Chinese, and Ukrainian [config/locales/views/settings/de.yml:1-50](), [config/locales/views/settings/zh-TW.yml:1-50](), [config/locales/views/settings/uk.yml:1-50]().

Sources: [app/javascript/controllers/select_controller.js:1-192](), [app/components/DS/select.html.erb:1-110](), [app/views/pages/dashboard/_money_flow.html.erb:1-130](), [app/javascript/controllers/list_filter_controller.js:1-177](), [app/views/settings/debugs/show.html.erb:1-101](), [app/components/DS/menu_controller.js:1-192]()

---

# Page: Financial Management Features

# Financial Management Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/DS/segmented_control.rb](app/components/DS/segmented_control.rb)
- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/javascript/controllers/budget_filter_controller.js](app/javascript/controllers/budget_filter_controller.js)
- [app/models/account.rb](app/models/account.rb)
- [app/models/budget.rb](app/models/budget.rb)
- [app/models/budget/rollover_calculator.rb](app/models/budget/rollover_calculator.rb)
- [app/models/depository.rb](app/models/depository.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/views/accounts/_account.html.erb](app/views/accounts/_account.html.erb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [app/views/api/v1/budget_categories/_budget_category.json.jbuilder](app/views/api/v1/budget_categories/_budget_category.json.jbuilder)
- [app/views/budget_categories/_budget_category.html.erb](app/views/budget_categories/_budget_category.html.erb)
- [app/views/budget_categories/show.html.erb](app/views/budget_categories/show.html.erb)
- [app/views/budgets/_budget_categories.html.erb](app/views/budgets/_budget_categories.html.erb)
- [app/views/budgets/_budget_tabs.html.erb](app/views/budgets/_budget_tabs.html.erb)
- [app/views/budgets/_category_group.html.erb](app/views/budgets/_category_group.html.erb)
- [app/views/budgets/_category_section.html.erb](app/views/budgets/_category_section.html.erb)
- [app/views/budgets/show.html.erb](app/views/budgets/show.html.erb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/locales/views/budgets/ca.yml](config/locales/views/budgets/ca.yml)
- [config/locales/views/budgets/de.yml](config/locales/views/budgets/de.yml)
- [config/routes.rb](config/routes.rb)
- [db/schema.rb](db/schema.rb)
- [test/components/DS/segmented_control_test.rb](test/components/DS/segmented_control_test.rb)
- [test/components/previews/segmented_control_component_preview.rb](test/components/previews/segmented_control_component_preview.rb)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/fixtures/accounts.yml](test/fixtures/accounts.yml)
- [test/models/account_test.rb](test/models/account_test.rb)
- [test/models/budget_test.rb](test/models/budget_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)

</details>



This page provides a high-level overview of the core financial management capabilities within Sure, focusing on the essential domain models, workflows, and user-facing features that enable comprehensive personal finance management. It covers tracking and managing accounts, transactions, investment trades, budgets, imports, categories, recurring transactions, and financial goals.

For deeper dives into each feature area, links to child wiki pages are included after each section. For external data synchronization details, see [Provider Synchronization](#6). For AI-powered automation and categorization, see [Automation & Intelligence](#7).

---

## Core Domain Model

Sure organizes all financial data around a **Family-centric** model (`Family`), which serves as the top-level aggregation unit for users, accounts, transactions, and budgets [app/models/family.rb:1-55](). The key domain entities tied to financial management include:

- **Accounts** — Containers for financial positions, implemented as a polymorphic `Account` model delegating to specialized `accountable` types (Depository, Investment, Credit Card, etc.) [app/models/account.rb:1-98]().
- **Entries** — The universal transaction record, polymorphically representing different `entryable` types like transactions, trades, and valuations [app/models/account.rb:21-24]().
- **Categories** — Hierarchical classifications for grouping income and expenditures [app/models/family.rb:49]().
- **Merchants** — Entities representing payees or vendors, implemented via `FamilyMerchant` [app/models/family.rb:50]().
- **Tags** — Custom labels for flexible transaction organization [app/models/family.rb:48]().
- **Budgets** — Monthly plans broken down by category, supporting allocation and tracking [app/models/family.rb:52-53]().
- **Goals** — Financial objectives linked to accounts with progress tracking and saving pledges [app/models/family.rb:55]().
- **Insights** — AI-generated financial analysis and alerts [app/models/family.rb:119]().

### Entity Relationship Diagram: Natural Language ⇔ Code Entity Mapping

```mermaid
graph TB
    Family["Family (Model)"]
    
    subgraph "Account Domain"
        Account["Account (Model)<br/>(polymorphic container)"]
        Accountable["Accountable (Delegated Types)<br/>Depository, Investment, CreditCard, etc."]
    end
    
    subgraph "Entry Domain"
        Entry["Entry (Model)"]
        Transaction["Transaction (Entryable)"]
        Trade["Trade (Entryable)"]
        Valuation["Valuation (Entryable)"]
        Balance["Balance (Model)"]
        Holding["Holding (Model)"]
    end
    
    subgraph "Organization Domain"
        Category["Category (Model)"]
        Merchant["FamilyMerchant (Model)"]
        Tag["Tag (Model)"]
    end
    
    subgraph "Budget Domain"
        Budget["Budget (Model)"]
        BudgetCategory["BudgetCategory (Model)"]
    end

    subgraph "Goals Domain"
        Goal["Goal (Model)"]
        GoalPledge["GoalPledge (Model)"]
    end
    
    Family -->|"has_many"| Account
    Family -->|"has_many"| Category
    Family -->|"has_many"| Merchant
    Family -->|"has_many"| Tag
    Family -->|"has_many"| Budget
    Family -->|"has_many"| Goal
    Family -->|"has_many"| Insight["Insight (Model)"]
    
    Account -->|"delegated_type"| Accountable
    Account -->|"has_many"| Entry
    Account -->|"has_many"| Balance
    Account -->|"has_many"| Holding
    
    Entry -->|"entryable_type"| Transaction
    Entry -->|"entryable_type"| Trade
    Entry -->|"entryable_type"| Valuation
    
    Transaction -->|"belongs_to"| Category
    Transaction -->|"belongs_to"| Merchant
    Transaction -->|"has_many"| Tag
    
    Budget -->|"has_many"| BudgetCategory
    BudgetCategory -->|"belongs_to"| Category

    Goal -->|"has_many"| GoalPledge
```

**Sources:** [app/models/family.rb:32-55](), [app/models/family.rb:119](), [app/models/account.rb:18-30](), [app/models/account.rb:98]()

---

## Account Types & Polymorphism

The `Account` model acts as a polymorphic container via Rails' delegated types where each `accountable` type (e.g., `Depository`, `Investment`, `CreditCard`) encapsulates specific logic and data relevant to that category [app/models/account.rb:98-140]().

### Account Types Summary

| Accountable Type | Classification | Example Subtypes | Key Attributes / Notes |
|------------------|----------------|------------------|-----------------------|
| `Depository`     | Asset          | checking, savings | Standard cash account [app/models/depository.rb:1-5]() |
| `Investment`     | Asset          | 401k, brokerage   | Tracks `cash_balance` distinct from `balance` [app/models/account.rb:40]() |
| `Crypto`         | Asset          | wallets, exchanges| Multi-currency support [app/models/account.rb:108]() |
| `Property`       | Asset          | primary_residence | Physical asset tracking [app/models/account.rb:98]() |
| `Vehicle`        | Asset          | car, motorcycle  | Basic asset attributes [app/models/account.rb:98]() |
| `CreditCard`     | Liability      | general          | Liability classification [app/models/account.rb:42]() |
| `Loan`           | Liability      | mortgage, auto   | Standard loan logic [config/locales/views/accounts/en.yml:152]() |

Account state is managed via a state machine (`AASM`) with states: `active` (initial), `draft`, `disabled`, and `pending_deletion` [app/models/account.rb:143-164](). Users can also share accounts with specific permissions (`read_only`, `read_write`, `full_control`) using the `AccountShare` model [db/schema.rb:34-46]().

For comprehensive details on account creation, syncing, sharing, and lifecycle management, see [Account Management](#5.1).

**Sources:** [app/models/account.rb:40-42](), [app/models/account.rb:98-164](), [db/schema.rb:34-46]()

---

## Entry System

The `Entry` model serves as the universal financial record associating an `Account` with polymorphic `entryable` types representing different financial events [app/models/account.rb:21-24]().

### Entry Types & Key Attributes

| Entry Type   | Description           | Important Fields / Associations                              | Controller |
|--------------|-----------------------|--------------------------------------------------------------|------------|
| `Transaction`| Income/Expense records | `category_id`, `merchant_id`, `tags`, `attachments`          | `TransactionsController` |
| `Trade`      | Investment trades     | `security_id`, quantity, price                               | `TradesController` |
| `Valuation`  | Snapshot of balances  | Value at a specific date                                     | `ValuationsController` |

### Entry Type Association Diagram

```mermaid
graph LR
    Entry["Entry (Model)"]
    
    Transaction["Transaction (Entryable)"]
    Trade["Trade (Entryable)"]
    Valuation["Valuation (Entryable)"]
    
    Entry -->|"entryable_type: Transaction"| Transaction
    Entry -->|"entryable_type: Trade"| Trade
    Entry -->|"entryable_type: Valuation"| Valuation
    
    Transaction -->|"Attributes"| CategoryField["category_id, merchant_id, tags, attachments"]
    Trade -->|"Attributes"| TradeField["security_id, qty, price"]
```

For detailed functionality on transaction CRUD, filtering, duplicate detection, and transfer matching, refer to [Transaction Management](#5.2). For investment-oriented trade creation and holding tracking, see [Investment Trades & Holdings](#5.3).

**Sources:** [app/models/account.rb:21-24](), [app/controllers/accounts_controller.rb:75-129](), [db/schema.rb:107-130]()

---

## User Workflows

### Account Creation Workflow

Users can add accounts manually or via provider-linked integrations. On manual creation, the `Account.create_and_sync` method initializes the account with opening balance logic and an opening anchor valuation [app/models/account.rb:172-180]().

Accounts linked to providers (e.g., Plaid, SimpleFin, Mercury, Questrade, Wise, Coinbase, etc.) receive syncing via their associated provider items asynchronously [app/controllers/accounts_controller.rb:131-144](). The `AccountsController#index` handles listing accounts grouped by their respective providers [app/controllers/accounts_controller.rb:8-56]().

High-Level Account Creation Flow:

```mermaid
graph TD
    Start["User initiates account creation"]
    ShowForm["GET /accounts/new<br/>AccountsController#new"]
    ManualCreate["Manual Account Creation<br/>Account.create_and_sync"]
    ProviderLink["Provider Linked Account<br/>Provider Integration"]
    SyncLater["Async Sync with Provider or Balance Materialization"]

    Start --> ShowForm
    ShowForm --> ManualCreate
    ShowForm --> ProviderLink
    ManualCreate --> SyncLater
    ProviderLink --> SyncLater
```

For end-to-end details on account creation, linking, and lifecycle handling, see [Account Management](#5.1).

**Sources:** [app/controllers/accounts_controller.rb:8-56](), [app/controllers/accounts_controller.rb:131-147](), [app/models/account.rb:172-180]()

---

## Organization & Classification

### Categories, Tags & Merchants

- **Categories** define spending and income groups scoped to a family to classify transactions [app/models/family.rb:49]().
- **Merchants** represent transaction payees or vendors; these are managed via the `FamilyMerchant` model [app/models/family.rb:50]().
- **Tags** provide flexible, user-defined labels for transactions to complement categories [app/models/family.rb:48]().

### Budget Planning

Sure supports monthly budget creation per family with category allocations:

- Budgets utilize category allocations to track spending [app/models/family.rb:52-53]().
- Budget months can reflect custom start days to match user pay cycles [app/models/family.rb:144]().
- The system supports personal budgets per user or a shared household budget [app/models/budget.rb:64-89]().
- Carry-over of category balances is managed by the `Budget::RolloverCalculator` [app/models/budget.rb:85]().

For full workflows on budget setup, management, and tracking, see [Budget Planning](#5.4). For category and merchant management details, see [Categories, Tags & Merchants](#5.6).

**Sources:** [app/models/family.rb:48-53](), [app/models/budget.rb:64-89](), [app/models/budget.rb:85]()

---

## Import & Statement Management

Sure provides comprehensive import features for integrating transactional data:

- **CSV Import Wizard**: A multi-step UI guides uploading files, mapping columns, and publishing transactions [app/models/family.rb:36-38]().
- **Account Statements**: The `AccountStatement` model supports uploading bank and brokerage statements (PDF, CSV), storing metadata such as `opening_balance`, `closing_balance`, and tracking `parser_confidence` [db/schema.rb:48-72]().
- Statements can be linked to accounts for reconciliation, with `review_status` tracking whether they are `unmatched`, `linked`, or `rejected` [db/schema.rb:68, 94]().
- **Import Sessions**: The `ImportSession` model facilitates chunked programmatic imports [app/models/family.rb:37]().

For details on import workflows, column mapping, AI extraction, and data cleaning, see [Import System](#5.5).

**Sources:** [db/schema.rb:48-97](), [app/models/family.rb:36-40](), [app/controllers/accounts_controller.rb:76-79]()

---

## Goals & Savings Pledges

The platform includes a financial goals system to help families track objectives [app/models/family.rb:55]():

- Goals link to specific depository accounts for progress tracking [app/models/family.rb:106-113]().
- The `GoalPledge` model supports automatic (transfer-based) and manual savings pledges, with statuses such as `open`, `matched`, `cancelled`, and `expired` [db/schema.rb:21-22]().
- The system calculates `savings_inflow_velocity` to track net inflows into accounts linked to goals [app/models/family.rb:70-82]().

For full functionality on goal creation, linking accounts, progress metrics, and pledge workflows, see [Goals & Savings Pledges](#5.8).

**Sources:** [app/models/family.rb:55, 70-113](), [db/schema.rb:21-22]()

---

## Feature Subsections

For detailed documentation and technical information on each core financial management capability, see the following child pages:

- **[Account Management](#5.1)** — Covers manual and provider-linked account creation, state machine lifecycle, syncing, and account sharing.
- **[Transaction Management](#5.2)** — Details transaction CRUD, filtering, duplicate detection, and file attachments.
- **[Investment Trades & Holdings](#5.3)** — Explains trade entry, security resolution, and holdings tracking.
- **[Budget Planning](#5.4)** — Documents monthly budget creation, category allocation, and tracking against actuals.
- **[Import System](#5.5)** — Outlines the multi-step CSV/PDF import process including AI extraction and the Account Statement vault.
- **[Categories, Tags & Merchants](#5.6)** — Describes organization systems for categorizing and tagging financial data.
- **[Recurring Transactions & Transfers](#5.7)** — Covers recurring transaction identification, upcoming projections, and transfer matching.
- **[Goals & Savings Pledges](#5.8)** — Explains goal creation, progress tracking, and the GoalPledge mechanism.
- **[Financial Insights](#5.9)** — Documents the AI-powered financial insights system and built-in anomaly/budget generators.

---

**Sources:**
[app/models/family.rb:1-150](), [app/models/account.rb:1-180](), [db/schema.rb:13-110](), [app/controllers/accounts_controller.rb:1-150](), [app/models/budget.rb:1-200]()

---

# Page: Account Management

# Account Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/controllers/concerns/accountable_resource.rb](app/controllers/concerns/accountable_resource.rb)
- [app/controllers/properties_controller.rb](app/controllers/properties_controller.rb)
- [app/controllers/transfer_matches_controller.rb](app/controllers/transfer_matches_controller.rb)
- [app/models/account.rb](app/models/account.rb)
- [app/models/account/syncer.rb](app/models/account/syncer.rb)
- [app/models/depository.rb](app/models/depository.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/models/family/auto_transfer_matchable.rb](app/models/family/auto_transfer_matchable.rb)
- [app/models/rule/action_executor/set_as_transfer_or_payment.rb](app/models/rule/action_executor/set_as_transfer_or_payment.rb)
- [app/models/rule/condition_filter/transaction_type.rb](app/models/rule/condition_filter/transaction_type.rb)
- [app/models/transaction/transferable.rb](app/models/transaction/transferable.rb)
- [app/views/accounts/_account.html.erb](app/views/accounts/_account.html.erb)
- [app/views/accounts/_account_type.html.erb](app/views/accounts/_account_type.html.erb)
- [app/views/accounts/_form.html.erb](app/views/accounts/_form.html.erb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/new/_container.html.erb](app/views/accounts/new/_container.html.erb)
- [app/views/accounts/new/_method_selector.html.erb](app/views/accounts/new/_method_selector.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [app/views/credit_cards/new.html.erb](app/views/credit_cards/new.html.erb)
- [app/views/cryptos/new.html.erb](app/views/cryptos/new.html.erb)
- [app/views/depositories/new.html.erb](app/views/depositories/new.html.erb)
- [app/views/investments/new.html.erb](app/views/investments/new.html.erb)
- [app/views/loans/new.html.erb](app/views/loans/new.html.erb)
- [app/views/plaid_items/edit.html.erb](app/views/plaid_items/edit.html.erb)
- [app/views/plaid_items/new.html.erb](app/views/plaid_items/new.html.erb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/routes.rb](config/routes.rb)
- [db/migrate/20260531153000_add_transfer_match_lookup_index_to_entries.rb](db/migrate/20260531153000_add_transfer_match_lookup_index_to_entries.rb)
- [db/migrate/20260607071000_tighten_transfer_match_lookup_index.rb](db/migrate/20260607071000_tighten_transfer_match_lookup_index.rb)
- [db/schema.rb](db/schema.rb)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/controllers/properties_controller_test.rb](test/controllers/properties_controller_test.rb)
- [test/controllers/transfer_matches_controller_test.rb](test/controllers/transfer_matches_controller_test.rb)
- [test/fixtures/accounts.yml](test/fixtures/accounts.yml)
- [test/interfaces/accountable_resource_interface_test.rb](test/interfaces/accountable_resource_interface_test.rb)
- [test/models/account/syncer_test.rb](test/models/account/syncer_test.rb)
- [test/models/account_test.rb](test/models/account_test.rb)
- [test/models/family/auto_transfer_matchable_test.rb](test/models/family/auto_transfer_matchable_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)
- [test/system/accounts_test.rb](test/system/accounts_test.rb)

</details>



This document provides an in-depth technical overview of the account management subsystem of Sure, which governs the creation, linkage, synchronization, and lifecycle of financial accounts. Accounts serve as the fundamental containers where financial data (transactions, holdings, valuations, balances) resides. They can be manually created by users or linked to external financial data providers.

For related topics on provider integrations and synchronization, please refer to **6.1 Sync Architecture & State Machine**, and for transaction handling see **5.2 Transaction Management**. Investment-related account details are documented in **5.3 Investment Trades & Holdings**.

---

## Core Account Model

The `Account` model is implemented using Rails' delegated type polymorphism to abstract over multiple financial account types. Each `Account` instance delegates specific behaviors and attributes to its polymorphic `accountable` association, which represents the underlying account subtype (e.g., Depository, Investment, CreditCard, etc.) [app/models/account.rb:98-100]().

### Account Types (Accountable Polymorphism)

```mermaid
graph TB
    Account["Account<br/>(accounts table)"]
    
    subgraph "Asset Types"
        Depository["Depository<br/>(checking, savings)"]
        Investment["Investment<br/>(brokerage, retirement)"]
        Crypto["Crypto<br/>(wallets, exchanges)"]
        Property["Property<br/>(real estate)"]
        Vehicle["Vehicle<br/>(automobile, boat)"]
        OtherAsset["OtherAsset"]
    end
    
    subgraph "Liability Types"
        CreditCard["CreditCard"]
        Loan["Loan<br/>(mortgage, auto loan)"]
        OtherLiability["OtherLiability"]
    end
    
    Account -->|"accountable_type & accountable_id"| Depository
    Account --> Investment
    Account --> Crypto
    Account --> Property
    Account --> Vehicle
    Account --> OtherAsset
    Account --> CreditCard
    Account --> Loan
    Account --> OtherLiability
    
    Account -.->|"classification (virtual column)"| Asset["classification: 'asset'"]
    Account -.-> Liability["classification: 'liability'"]
```

The polymorphic columns `accountable_type` and `accountable_id` point to the subtype records, enabling subtype-specific logic and attributes. The database implements a virtual column `classification` that categorizes accounts automatically as `"asset"` or `"liability"` based on their subtype [db/schema.rb:105-115]().

### Account Database Schema Highlights

| Column              | Type             | Description                                   |
|---------------------|------------------|-----------------------------------------------|
| `id`                | `uuid`           | Primary key                                   |
| `family_id`          | `uuid`           | Owning family (required)                      |
| `name`              | `string`         | User-visible account name                     |
| `balance`           | `decimal(19,4)`  | Current account balance                       |
| `currency`          | `string`         | ISO currency code                            |
| `accountable_type`  | `string`         | Polymorphic subtype class name                |
| `accountable_id`    | `uuid`           | Polymorphic subtype record ID                 |
| `classification`    | virtual `string` | `"asset"` or `"liability"` classification     |
| `status`            | enum/string      | Account lifecycle state machine status        |
| `owner_id`          | `uuid`           | Specific user owner (defaults to creator)     |

More details are defined in the schema [db/schema.rb:99-115]().

**Sources:**  
[app/models/account.rb:1-100](), [db/schema.rb:99-115](), [app/models/concerns/accountable.rb:4-18]()

---

## Account State Machine

Accounts implement a state machine using the `AASM` gem to represent lifecycle states controlling visibility and operations [app/models/account.rb:142-164]().

```mermaid
stateDiagram-v2
    [*] --> active: create
    draft --> active: activate
    disabled --> active: enable
    active --> disabled: disable
    draft --> disabled: disable
    active --> pending_deletion: mark_for_deletion
    draft --> pending_deletion: mark_for_deletion
    disabled --> pending_deletion: mark_for_deletion
    pending_deletion --> [*]: destroy
```

### Account States

| State             | Description                         | Remarks                              |
|-------------------|-----------------------------------|------------------------------------|
| `active`          | Normal operational state           | Included in financial calculations [app/models/account.rb:47-50]() |
| `draft`           | Initial creation, incomplete state | Limited visibility [app/models/account.rb:44]() |
| `disabled`        | Temporarily disabled account       | Excluded from active calculations [app/models/account.rb:45]() |
| `pending_deletion`| Marked for deferred async deletion | Hidden from user interfaces [app/models/account.rb:66]() |

The transitions allow toggling between active and disabled states, activating drafts, and marking accounts for deletion prior to destruction [app/models/account.rb:149-163]().

**Sources:**  
[app/models/account.rb:142-164](), [app/models/account.rb:44-67]()

---

## Account Creation

Accounts can be created manually by users or linked from external providers. The core logic is centralized in the `Account` model and the `AccountableResource` concern.

### Manual Account Creation Flow

Manual accounts are typically created through the UI forms handled by the `AccountableResource` concern, which is included in specific accountable controllers like `PropertiesController` or `LoansController` [app/controllers/properties_controller.rb:1-3]().

```mermaid
sequenceDiagram
    participant User
    participant Controller["AccountableResource (e.g. PropertiesController)"]
    participant Account["Account Model"]
    participant Syncer["Account::Syncer"]
    participant Materializer["Balance::Materializer"]
    
    User->>Controller: POST create manual account
    Controller->>Account: Account.create_and_sync(params)
    Account->>Account: new(params); save!
    Note right of Account: Triggers initial sync
    Account->>Syncer: perform_sync(sync)
    Syncer->>Materializer: materialize_balances(strategy: :forward)
    Materializer-->>Account: entries/balances created
    Account-->>Controller: returns created Account
    Controller-->>User: redirect to account page
```

#### Key Details:
- The `create_and_sync` method ensures the `accountable` polymorphic association is initialized and performs an initial balance materialization [app/models/account.rb:172-200]().
- It creates an "opening anchor" valuation to establish the starting point for balance history [app/models/account.rb:182-192]().
- Subtype handling: If a `subtype` (e.g., "savings") is provided before the `accountable_type` is known, the `Account` model stashes it in `@deferred_subtype` and applies it once the type is set [app/models/account.rb:117-138]().

**Sources:**  
[app/models/account.rb:172-200](), [app/models/account.rb:117-138](), [test/models/account_test.rb:19-100]()

### Provider-Linked Account Creation

The `AccountsController#new` view and `_method_selector.html.erb` partial handle the choice between manual entry or provider linking [app/views/accounts/new/_method_selector.html.erb:1-54]().

- **Provider Selection:** Users can choose from registered providers like Plaid, SimpleFIN, Snaptrade, Coinbase, Mercury, Brex, Wise, or Questrade [app/controllers/accounts_controller.rb:16-37](), [config/routes.rb:5-19]().
- **Multi-Provider Items:** The system tracks provider connections via "Items" (e.g., `PlaidItem`, `MercuryItem`, `BrexItem`, `WiseItem`) which are linked to one or more `Account` records through the `account_providers` join table [db/schema.rb:24-32]().
- **Syncing:** Linked accounts can be synced individually or as part of a "Sync All" operation [app/controllers/accounts_controller.rb:65-68](), [app/controllers/accounts_controller.rb:131-147]().

**Sources:**  
[app/controllers/accounts_controller.rb:16-37](), [app/controllers/accounts_controller.rb:65-68](), [db/schema.rb:24-32](), [app/controllers/accounts_controller.rb:131-147](), [config/routes.rb:5-230]()

---

## Account Lifecycle & Syncing

### Synchronization Engine

Synchronization is orchestrated via the `Syncable` concern. For accounts, this often involves background jobs that update balances and fetch transactions [app/models/account.rb:2]().

- **Sync All:** Users can trigger a global sync for the entire family [app/controllers/accounts_controller.rb:65-68]().
- **Individual Sync:** Manual accounts trigger balance materialization, while linked accounts trigger their respective provider item syncs [app/controllers/accounts_controller.rb:131-147]().

### Unlinking Providers

Users can convert a linked account into a manual account by unlinking it from the provider [app/controllers/accounts_controller.rb:5]().
- Unlinking detaches the provider association by removing entries from the `account_providers` join table [db/schema.rb:24-32]().
- The account is then transitioned to a manual state but retains its existing transaction and balance history [app/models/account.rb:55-59]().

**Sources:**  
[app/controllers/accounts_controller.rb:131-147](), [app/models/account.rb:1-3](), [db/schema.rb:24-32]()

---

## Account Sharing and Family Integration

Sure is built on a family-centric model where accounts can be shared between family members.

### Visibility Scopes
- `accessible_by(user)`: Includes accounts owned by the user plus those shared via `AccountShare` [app/models/account.rb:70-74]().
- `writable_by(user)`: Accounts where the user is the owner or has `full_control` permission via a share [app/models/account.rb:77-81]().
- `included_in_finances_for(user)`: Filters accounts that should contribute to the user's net worth based on the `include_in_finances` flag on the share [app/models/account.rb:84-92]().

### Sharing Logic
The `Family#default_account_sharing` setting determines if new accounts are shared or private by default [app/models/family.rb:147](). Sharing is managed via the `AccountShare` model which defines permissions (`read_only`, `read_write`, `full_control`) [db/schema.rb:34-46]().

- **Permission Constraints:** Permissions are restricted to specific values: `full_control`, `read_write`, or `read_only` [db/schema.rb:45]().
- **Financial Inclusion:** Shares can be toggled to include or exclude the shared account from the recipient's financial totals [db/schema.rb:38]().

**Sources:**  
[app/models/account.rb:70-92](), [app/models/family.rb:147](), [db/schema.rb:34-46]()

---

## Transaction Attachments & Statements

Accounts manage `AccountStatement` records, which represent uploaded bank statements (PDF, CSV, XLSX).

- **Statement Vault:** The `AccountStatement` model tracks metadata like filename, checksum, and detected balances [db/schema.rb:48-72](). It includes hints for institution name and account last 4 digits to aid in matching [db/schema.rb:58-60]().
- **Lifecycle:** When an account is destroyed, associated statements are moved back to the family "inbox" (unlinked state) rather than being deleted [app/models/account.rb:6-9]().
- **Reconciliation:** The `AccountsController#show` view includes a "Statements" tab for managing these uploads and verifying coverage [app/controllers/accounts_controller.rb:76-79](). This tab allows filtering by year and provides a reconciliation status for each month [test/controllers/accounts_controller_test.rb:116-156]().

**Sources:**  
[db/schema.rb:48-72](), [app/models/account.rb:6-9](), [app/controllers/accounts_controller.rb:76-79](), [test/controllers/accounts_controller_test.rb:116-156]()

---

## Summary Diagram: Natural Language to Code Entities

```mermaid
classDiagram
    class Account {
        +uuid id
        +string name
        +decimal balance
        +string status
        +delegated_type accountable
        +create_and_sync()
        +sync_later()
    }

    class AccountableResource {
        <<concern>>
        +new()
        +create()
        +update()
    }

    class AccountProvider {
        +uuid account_id
        +string provider_type
        +uuid provider_id
    }

    class AccountShare {
        +uuid user_id
        +string permission
        +boolean include_in_finances
    }

    class AccountStatement {
        +string filename
        +string review_status
        +decimal opening_balance
    }

    Account "1" *-- "1" Accountable : delegates to
    Account "1" -- "*" AccountProvider : linked via
    Account "1" -- "*" AccountShare : shared via
    Account "1" -- "*" AccountStatement : has statements
    AccountableResource ..> Account : manages lifecycle
```

**Sources:**  
[app/models/account.rb:1-100](), [db/schema.rb:24-46](), [db/schema.rb:48-72](), [app/models/account.rb:98-100]()

---

# Page: Transaction Management

# Transaction Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/UI/account/activity_feed.html.erb](app/components/UI/account/activity_feed.html.erb)
- [app/controllers/pending_duplicate_merges_controller.rb](app/controllers/pending_duplicate_merges_controller.rb)
- [app/controllers/transactions_controller.rb](app/controllers/transactions_controller.rb)
- [app/helpers/accounts_helper.rb](app/helpers/accounts_helper.rb)
- [app/helpers/categories_helper.rb](app/helpers/categories_helper.rb)
- [app/helpers/transactions_helper.rb](app/helpers/transactions_helper.rb)
- [app/javascript/controllers/bulk_select_controller.js](app/javascript/controllers/bulk_select_controller.js)
- [app/models/account/provider_import_adapter.rb](app/models/account/provider_import_adapter.rb)
- [app/models/enable_banking_account/transactions/processor.rb](app/models/enable_banking_account/transactions/processor.rb)
- [app/models/enable_banking_entry/processor.rb](app/models/enable_banking_entry/processor.rb)
- [app/models/transaction.rb](app/models/transaction.rb)
- [app/views/entries/_selection_bar.html.erb](app/views/entries/_selection_bar.html.erb)
- [app/views/trades/_trade.html.erb](app/views/trades/_trade.html.erb)
- [app/views/transactions/_form.html.erb](app/views/transactions/_form.html.erb)
- [app/views/transactions/_mark_recurring.html.erb](app/views/transactions/_mark_recurring.html.erb)
- [app/views/transactions/_selection_bar.html.erb](app/views/transactions/_selection_bar.html.erb)
- [app/views/transactions/_split_parent_row.html.erb](app/views/transactions/_split_parent_row.html.erb)
- [app/views/transactions/_summary.html.erb](app/views/transactions/_summary.html.erb)
- [app/views/transactions/_transaction.html.erb](app/views/transactions/_transaction.html.erb)
- [app/views/transactions/_transfer_match.html.erb](app/views/transactions/_transfer_match.html.erb)
- [app/views/transactions/index.html.erb](app/views/transactions/index.html.erb)
- [app/views/transactions/searches/_form.html.erb](app/views/transactions/searches/_form.html.erb)
- [app/views/transactions/searches/_menu.html.erb](app/views/transactions/searches/_menu.html.erb)
- [app/views/transactions/searches/_search.html.erb](app/views/transactions/searches/_search.html.erb)
- [app/views/transactions/searches/filters/_account_filter.html.erb](app/views/transactions/searches/filters/_account_filter.html.erb)
- [app/views/transactions/searches/filters/_amount_filter.html.erb](app/views/transactions/searches/filters/_amount_filter.html.erb)
- [app/views/transactions/searches/filters/_badge.html.erb](app/views/transactions/searches/filters/_badge.html.erb)
- [app/views/transactions/searches/filters/_category_filter.html.erb](app/views/transactions/searches/filters/_category_filter.html.erb)
- [app/views/transactions/searches/filters/_date_filter.html.erb](app/views/transactions/searches/filters/_date_filter.html.erb)
- [app/views/transactions/searches/filters/_merchant_filter.html.erb](app/views/transactions/searches/filters/_merchant_filter.html.erb)
- [app/views/transactions/searches/filters/_tag_filter.html.erb](app/views/transactions/searches/filters/_tag_filter.html.erb)
- [app/views/transactions/searches/filters/_type_filter.html.erb](app/views/transactions/searches/filters/_type_filter.html.erb)
- [app/views/transactions/show.html.erb](app/views/transactions/show.html.erb)
- [app/views/valuations/_valuation.html.erb](app/views/valuations/_valuation.html.erb)
- [config/locales/views/transactions/en.yml](config/locales/views/transactions/en.yml)
- [db/migrate/20260405120000_add_aspsp_metadata_to_enable_banking.rb](db/migrate/20260405120000_add_aspsp_metadata_to_enable_banking.rb)
- [test/controllers/transactions_controller_test.rb](test/controllers/transactions_controller_test.rb)
- [test/models/account/provider_import_adapter_test.rb](test/models/account/provider_import_adapter_test.rb)
- [test/models/enable_banking_account/transactions/processor_test.rb](test/models/enable_banking_account/transactions/processor_test.rb)
- [test/models/enable_banking_entry/processor_test.rb](test/models/enable_banking_entry/processor_test.rb)
- [test/models/enable_banking_item/importer_dedup_test.rb](test/models/enable_banking_item/importer_dedup_test.rb)
- [test/models/enable_banking_item/importer_id_less_test.rb](test/models/enable_banking_item/importer_id_less_test.rb)
- [test/models/transaction/merge_with_duplicate_test.rb](test/models/transaction/merge_with_duplicate_test.rb)
- [test/models/transaction_test.rb](test/models/transaction_test.rb)
- [test/system/transactions_test.rb](test/system/transactions_test.rb)

</details>



## Purpose & Scope

This document details the transaction management system in Sure, focusing on CRUD operations, search/filtering, duplicate detection, transfer matching, and protection mechanisms. Transactions are a primary type of `Entry` in the system, specifically for recording income, expenses, and movements of funds.

For information about the underlying polymorphic system, see [3.2 Entry System (Transactions, Trades, Valuations)](). For details on synchronization, see [6. Provider Synchronization]().

---

## Transaction Data Model

### Entry-Transaction Relationship

Transactions utilize Rails' polymorphic associations through the `Entry` model. Every transaction consists of an `Entry` record (storing common financial data) and a `Transaction` record (storing transaction-specific metadata).

```mermaid
classDiagram
    class "Entry" as Entry_Model {
        +string name
        +date date
        +decimal amount
        +string currency
        +boolean excluded
        +text notes
        +string entryable_type [Transaction]
        +bigint entryable_id
        +sync_account_later()
        +mark_user_modified!()
    }
    class "Transaction" as Transaction_Model {
        +bigint category_id
        +bigint merchant_id
        +bigint transfer_id
        +string kind
        +jsonb extra
        +pending?()
        +merge_with_duplicate!()
        +attachments
    }
    class "Account" as Account_Model {
        +string name
        +string currency
        +enum status
    }
    Entry_Model "1" *-- "1" Transaction_Model : "entryable"
    Entry_Model "n" o-- "1" Account_Model : "belongs_to"
    Transaction_Model "n" o-- "0..1" Category : "belongs_to"
    Transaction_Model "n" o-- "0..1" Merchant : "belongs_to"
    Transaction_Model "n" o-- "n" Tag : "has_many through taggings"
    Transaction_Model "n" o-- "0..1" Transfer : "belongs_to"
```
Sources: [app/models/entry.rb:11-20](), [app/models/transaction.rb:1-9](), [app/models/transaction.rb:133-135](), [app/controllers/transactions_controller.rb:1-2]()

### Transaction Kinds

The `kind` attribute categorizes transactions for budgeting and reporting. Certain kinds are excluded from standard budget analytics to avoid double-counting.

| Kind | Purpose | Budget Impact |
| :--- | :--- | :--- |
| `standard` | Regular income/expense | Included |
| `funds_movement` | Transfer between accounts | Excluded |
| `cc_payment` | Credit card payment | Excluded |
| `loan_payment` | Payment to a loan | Included (as expense) |
| `one_time` | Non-recurring activity | Excluded from averages |
| `investment_contribution` | Transfer to investment/crypto | Included (as expense) |

Sources: [app/models/transaction.rb:70-86](), [app/views/transactions/_form.html.erb:8-13]()

---

## CRUD Operations & UI

### Manual Creation & Editing

Manual transactions are managed via the `TransactionsController`. The system captures basic entry data and nested `entryable_attributes` for transaction-specific fields.

- **Creation**: `TransactionsController#create` validates account permissions, initializes a new `Entry` on a specific `Account`, saves it, and triggers a background sync via `sync_account_later` [app/controllers/transactions_controller.rb:124-155]().
- **Editing**: The UI uses a drawer-based interface with Hotwire. Updates trigger `lock_saved_attributes!` and `mark_user_modified!` to protect data from provider overwrites [app/controllers/transactions_controller.rb:157-184]().
- **Attachments**: Transactions support up to 10 attachments (receipts, PDFs, etc.) using Active Storage with a 10MB limit per file. Valid types include JPEG, PNG, GIF, WebP, and PDF [app/models/transaction.rb:11-26](), [app/views/transactions/show.html.erb:137-139]().
- **Exchange Rates**: For multi-currency transactions, users can specify an `exchange_rate` via the `transaction-form` Stimulus controller, which is stored in the `extra` JSONB field and validated to ensure it is a finite number greater than zero [app/views/transactions/_form.html.erb:48-87](), [app/models/transaction.rb:32-66]().

### UI Components

The transaction list provides a rich interface with indicators for:
- **Pending Status**: Visual indicators for transactions not yet posted by the bank, identified by provider-specific flags in the `extra` JSONB field (e.g., Plaid, SimpleFin, Akahu, Up, Mercury, Redbark) [app/models/transaction.rb:97-117](), [app/views/transactions/_transaction.html.erb:99-108]().
- **Split Status**: Indicates if a transaction is a parent or child in a split. The `TransactionsController#index` preloads split data to avoid N+1 queries [app/controllers/transactions_controller.rb:52-74](), [app/views/transactions/_transaction.html.erb:131-152]().
- **Merchant Branding**: Displays merchant logos when available in the transaction list using `BrandFetch` transformations [app/views/transactions/_transaction.html.erb:28-32](), [app/views/transactions/show.html.erb:115-121]().

Sources: [app/controllers/transactions_controller.rb:8-93](), [app/models/transaction.rb:11-164](), [app/views/transactions/show.html.erb:1-146](), [app/views/transactions/_transaction.html.erb:1-152]()

---

## Search & Filtering

The search system is powered by `Transaction::Search`, which handles complex filtering logic across the family's transaction history, including permission checks for accessible accounts.

### Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant TC as "TransactionsController"
    participant TS as "Transaction::Search"
    participant DB as "PostgreSQL Database"
    
    User->>TC: GET /transactions?q[search]=Amazon
    Note over TC: store_params! [app/controllers/transactions_controller.rb:6]()
    TC->>TS: Search.new(Current.family, filters: @q, accessible_account_ids: [...]) [app/controllers/transactions_controller.rb:23]()
    TS->>DB: transactions_scope (ActiveRecord) [app/models/transaction/search.rb:27]()
    Note over DB: joins(:account), joins(transactions)
    DB-->>TS: Result Set (Entries + Transactions)
    TS-->>TC: @transactions [app/controllers/transactions_controller.rb:49]()
    TC->>User: Render index.html.erb (Paginated via Pagy)
```
Sources: [app/controllers/transactions_controller.rb:6](), [app/controllers/transactions_controller.rb:23](), [app/controllers/transactions_controller.rb:49](), [app/models/transaction/search.rb:27]()

### Filtering & Totals
The `TransactionsController#index` initializes the search object [app/controllers/transactions_controller.rb:20-23](). Aggregate financial data (Income, Expenses, Inflow, Outflow) is computed for the current search scope, cached by filters, and rendered in the `_summary.html.erb` partial [app/models/transaction/search.rb:53-99](), [app/views/transactions/index.html.erb:49]().

The `Transaction::Search` model defines attributes for various filters such as `search`, `amount`, `types`, `status`, `accounts`, `start_date`, `end_date`, `categories`, `merchants`, and `tags` [app/models/transaction/search.rb:5-17](). The `apply_category_filter` method handles filtering by category, including special handling for "Uncategorized" transactions and parent categories [app/models/transaction/search.rb:123-161]().

Sources: [app/controllers/transactions_controller.rb:20-23](), [app/models/transaction/search.rb:5-17](), [app/models/transaction/search.rb:27-48](), [app/models/transaction/search.rb:53-99](), [app/models/transaction/search.rb:123-161](), [app/views/transactions/index.html.erb:49]()

---

## Duplicate Detection & Sync Adaptation

Sure identifies potential duplicates, typically when a "pending" transaction from a provider matches a "posted" transaction or when a user manually creates a transaction that is later synced.

### Provider Import Logic
The `Account::ProviderImportAdapter` handles the logic for matching incoming provider data to existing records to prevent duplicates.

- **Initial Check**: Before creating a new record, the adapter checks for existing entries by `external_id` and `source` [app/models/account/provider_import_adapter.rb:34-39]().
- **Manual/CSV Match**: If no `external_id` match is found, `find_duplicate_transaction` looks for manual entries with the same date, amount, and currency [app/models/account/provider_import_adapter.rb:86-88]().
- **Pending Reconciliation**: The system reconciles pending transactions to posted ones using either a provider-supplied `pending_transaction_id` (e.g., from Plaid) or an exact amount/date window match [app/models/account/provider_import_adapter.rb:103-122]().

### UI Merging Flow
1. **User Review**: The transaction show page displays a detailed comparison between the current transaction and its potential match [app/views/transactions/show.html.erb:10-50]().
2. **Action**:
   - **Merge**: `merge_duplicate` action in the controller calls `merge_with_duplicate!` on the transaction model [app/controllers/transactions_controller.rb:198-208]().
   - **Dismiss**: Users can keep both as separate transactions via `dismiss_duplicate`, which updates the duplicate metadata [app/controllers/transactions_controller.rb:210-220]().

Sources: [app/models/account/provider_import_adapter.rb:33-122](), [app/controllers/transactions_controller.rb:198-220](), [app/models/transaction.rb:186-200](), [app/views/transactions/show.html.erb:10-50](), [app/views/transactions/_transaction.html.erb:111-129]()

---

## Transfer Matching

Sure includes a system for identifying and matching transfers between accounts within the same family.

### Matching Logic
The system searches for pairs of transactions (one inflow, one outflow) that occur within a specific date window and have opposite amounts. The `Transfer::Creator` service object handles the programmatic creation of these links.

### Transfer Kinds
The system determines the specific transfer kind based on the account type:
- **Loan**: `loan_payment`
- **Credit Card / Liability**: `cc_payment`
- **Investment / Crypto**: `investment_contribution`
- **Other**: `funds_movement`

Sources: [app/models/transaction.rb:70-77](), [app/models/transaction.rb:81](), [app/models/transfer.rb:20-33](), [app/models/transfer.rb:144-176]()

---

## Bulk Operations

Sure supports bulk actions through Stimulus controllers and selection components.

- **Selection**: The `bulk-select` controller manages selection state across rows in the transaction list. Selection is triggered via checkboxes in the `_transaction.html.erb` partial [app/views/transactions/_transaction.html.erb:11-20](). The `bulk_select_controller.js` handles adding hidden form inputs for selected IDs during submission [app/javascript/controllers/bulk_select_controller.js:88-98]().
- **Bulk Update**: Users can edit multiple transactions at once (Category, Date, Merchant, Name, Notes, Tags) via the `Transactions::BulkUpdatesController` [app/controllers/transactions/bulk_updates_controller.rb:1-10]().

Sources: [app/views/transactions/_transaction.html.erb:11-20](), [app/controllers/transactions/bulk_updates_controller.rb:1-10](), [app/javascript/controllers/bulk_select_controller.js:1-193](), [config/locales/views/transactions/en.yml:4-21]()

---

## Protection Mechanisms

To prevent automated provider syncs from overwriting manual user changes, transactions use a locking system.

1. **User Modified Flag**: `mark_user_modified!` is called when a user manually edits a transaction to signal it should not be overwritten [app/controllers/transactions_controller.rb:142, 171]().
2. **Attribute Locking**: `lock_saved_attributes!` records which specific fields were modified to protect them during future syncs [app/controllers/transactions_controller.rb:141, 170]().
3. **Protection Indicator**: A lock icon and protection indicator are displayed in the UI for protected entries [app/controllers/transactions_controller.rb:192-196](), [app/views/transactions/show.html.erb:51]().
4. **Unlocking**: Users can manually "unlock" a transaction via `TransactionsController#unlock` to allow provider updates to take precedence again [app/controllers/transactions_controller.rb:4]().

Sources: [app/controllers/transactions_controller.rb:4](), [app/controllers/transactions_controller.rb:141-142](), [app/controllers/transactions_controller.rb:170-171](), [app/controllers/transactions_controller.rb:192-196](), [app/views/transactions/show.html.erb:51]()

---

# Page: Investment Trades & Holdings

# Investment Trades & Holdings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/controllers/holdings_controller.rb](app/controllers/holdings_controller.rb)
- [app/controllers/securities_controller.rb](app/controllers/securities_controller.rb)
- [app/controllers/trades_controller.rb](app/controllers/trades_controller.rb)
- [app/javascript/controllers/convert_to_trade_controller.js](app/javascript/controllers/convert_to_trade_controller.js)
- [app/javascript/controllers/cost_basis_form_controller.js](app/javascript/controllers/cost_basis_form_controller.js)
- [app/javascript/controllers/drawer_cost_basis_controller.js](app/javascript/controllers/drawer_cost_basis_controller.js)
- [app/models/holding.rb](app/models/holding.rb)
- [app/models/holding/cost_basis_reconciler.rb](app/models/holding/cost_basis_reconciler.rb)
- [app/models/import/row.rb](app/models/import/row.rb)
- [app/models/mint_import.rb](app/models/mint_import.rb)
- [app/models/provider/binance_public.rb](app/models/provider/binance_public.rb)
- [app/models/security.rb](app/models/security.rb)
- [app/models/security/combobox_option.rb](app/models/security/combobox_option.rb)
- [app/models/security/health_checker.rb](app/models/security/health_checker.rb)
- [app/models/security/provided.rb](app/models/security/provided.rb)
- [app/models/security/resolver.rb](app/models/security/resolver.rb)
- [app/models/trade.rb](app/models/trade.rb)
- [app/models/trade/create_form.rb](app/models/trade/create_form.rb)
- [app/models/trade_import.rb](app/models/trade_import.rb)
- [app/models/transaction_import.rb](app/models/transaction_import.rb)
- [app/views/holdings/_cost_basis_cell.html.erb](app/views/holdings/_cost_basis_cell.html.erb)
- [app/views/holdings/index.html.erb](app/views/holdings/index.html.erb)
- [app/views/holdings/show.html.erb](app/views/holdings/show.html.erb)
- [app/views/pending_duplicate_merges/new.html.erb](app/views/pending_duplicate_merges/new.html.erb)
- [app/views/securities/_combobox_security.turbo_stream.erb](app/views/securities/_combobox_security.turbo_stream.erb)
- [app/views/trades/_form.html.erb](app/views/trades/_form.html.erb)
- [app/views/trades/_header.html.erb](app/views/trades/_header.html.erb)
- [app/views/trades/show.html.erb](app/views/trades/show.html.erb)
- [app/views/transactions/_header.html.erb](app/views/transactions/_header.html.erb)
- [app/views/transactions/convert_to_trade.html.erb](app/views/transactions/convert_to_trade.html.erb)
- [app/views/valuations/_header.html.erb](app/views/valuations/_header.html.erb)
- [config/locales/views/holdings/en.yml](config/locales/views/holdings/en.yml)
- [config/locales/views/securities/en.yml](config/locales/views/securities/en.yml)
- [config/locales/views/trades/en.yml](config/locales/views/trades/en.yml)
- [db/migrate/20260322120702_add_fee_to_trades.rb](db/migrate/20260322120702_add_fee_to_trades.rb)
- [test/application_system_test_case.rb](test/application_system_test_case.rb)
- [test/controllers/holdings_controller_test.rb](test/controllers/holdings_controller_test.rb)
- [test/controllers/trades_controller_test.rb](test/controllers/trades_controller_test.rb)
- [test/models/holding/materializer_test.rb](test/models/holding/materializer_test.rb)
- [test/models/holding_test.rb](test/models/holding_test.rb)
- [test/models/mint_import_test.rb](test/models/mint_import_test.rb)
- [test/models/provider/binance_public_test.rb](test/models/provider/binance_public_test.rb)
- [test/models/security/resolver_test.rb](test/models/security/resolver_test.rb)
- [test/models/security_test.rb](test/models/security_test.rb)
- [test/models/trade_import_test.rb](test/models/trade_import_test.rb)
- [test/models/trade_test.rb](test/models/trade_test.rb)
- [test/models/transaction_import_test.rb](test/models/transaction_import_test.rb)
- [test/test_helper.rb](test/test_helper.rb)

</details>



## Purpose and Scope

This page documents the investment trading and portfolio tracking features for Investment and Crypto accounts. It covers:

- **Trade creation and lifecycle**: Manual entry via `Trade::CreateForm`, income trades (dividends/interest), and synthetic cash securities.
- **Security resolution**: Ticker lookup using `Security::Resolver`, concurrent provider search, and exchange mapping.
- **Holdings tracking**: Time-series snapshots, quantity-weighted cost basis, and the materialization pipeline.
- **Convert-to-Trade Workflow**: Transforming generic transactions into detailed trades via a specialized UI and Stimulus controller.

For general account management, see [Account Management](5.1). For CSV/PDF bulk import of trades, see [Import System](5.5). For transaction-level features, see [Transaction Management](5.2).

---

## Core Data Model

### Entity Relationships

```mermaid
graph TB
    Account["Account (Investment/Crypto)"]
    Entry["Entry (Polymorphic)"]
    Trade["Trade (Entryable)"]
    Holding["Holding (Snapshots)"]
    Security["Security (Instrument)"]
    SecurityPrice["Security::Price"]
    TradeCreateForm["Trade::CreateForm"]
    
    Account -- "has_many" --> Entry
    Account -- "has_many" --> Holding
    Entry -- "delegated_type" --> Trade
    Trade -- "belongs_to" --> Security
    Holding -- "belongs_to" --> Security
    Holding -- "belongs_to" --> Account
    Security -- "has_many" --> SecurityPrice
    Security -- "has_many" --> Trade
    TradeCreateForm -- "initializes" --> Trade
    
    subgraph "Natural Language to Code Space"
        "Trade Activity" --> Trade["app/models/trade.rb"]
        "Position/Balance" --> Holding["app/models/holding.rb"]
        "Ticker/Symbol" --> Security["app/models/security.rb"]
        "Market Price" --> SecurityPrice["app/models/security/price.rb"]
        "New Activity Modal" --> TradeCreateForm["app/models/trade/create_form.rb"]
    end
```
**Sources:** [app/models/holding.rb:16-19](), [app/models/trade.rb:7](), [app/models/trade/create_form.rb:1-20]()

### Database Schema

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `entries` | Base financial event | `account_id`, `date`, `amount`, `entryable_type`, `user_modified` |
| `trades` | Investment specifics | `security_id`, `qty`, `price`, `fee`, `investment_activity_label` |
| `holdings` | Time-series positions | `qty`, `price`, `amount`, `cost_basis`, `cost_basis_source`, `cost_basis_locked` |
| `securities` | Financial instruments | `ticker`, `name`, `exchange_operating_mic`, `price_provider` |

**Sources:** [app/models/holding.rb:21-24](), [app/models/trade.rb:4-16](), [app/models/security.rb:37-41]()

---

## Trade Management

### Trade Creation Workflow
Trades are created through the `Trade::CreateForm` service class [app/models/trade/create_form.rb:1-20](), which determines the logic based on the `type` parameter:

- **Buy/Sell**: Calculates `signed_amount` using `qty * price + fee`. Sells use negative quantities [app/models/trade/create_form.rb:48-49]().
- **Income (Dividends/Interest)**: Created as trades with `qty: 0`. Dividends require a specific security [app/models/trade/create_form.rb:75-91](), while interest falls back to a synthetic "Cash" security if none is provided [app/models/security.rb:57-64]().
- **Transfers**: Can be linked (creating a `Transfer`) or unlinked (creating a standard `Transaction` entry) [app/models/trade/create_form.rb:125-160]().

### UI Interaction
The trade form [app/views/trades/_form.html.erb:5-25]() uses a `trade-form` Stimulus controller to toggle inputs. It features a searchable combobox for security lookup [app/views/trades/_form.html.erb:28-36](). The `TradesController` handles persistence, automatically marking manually created trades as `user_modified` to prevent provider sync overwrites [app/controllers/trades_controller.rb:25-29]().

Individual trade entries are rendered via the `trades/show` drawer [app/views/trades/show.html.erb:1-123](), which includes a protection indicator for entries locked from sync [app/views/trades/show.html.erb:12-12](). If a trade's security provider is unavailable, a warning is displayed [app/views/trades/show.html.erb:13-20]().

**Sources:** [app/models/trade/create_form.rb:39-72](), [app/controllers/trades_controller.rb:17-40](), [app/views/trades/_form.html.erb:5-70](), [app/views/trades/show.html.erb:1-123]()

---

## Security Resolution & Search

The system resolves tickers using `Security::Resolver`, which performs a lookup or triggers provider-based discovery.

```mermaid
graph TD
    A[User Input Ticker] --> B{Security::Resolver.resolve};
    B --> C{Check Existing Security};
    C -- Found --> D[Return Existing Security];
    C -- Not Found --> E{Security::Provided.search_provider};
    E -- Concurrent Search --> F[TwelveData];
    E -- Concurrent Search --> G[Tiingo];
    E -- Concurrent Search --> K[Binance Public];
    E --> N{Aggregate & Rank Results};
    N --> O{Create New Security Record};
    O --> D;

    subgraph "Code Entities"
        B[Security::Resolver.resolve]:::code
        E[Security::Provided.search_provider]:::code
        F["Provider::Registry.for_concept(:securities)"]:::code
        K[Provider::BinancePublic]:::code
    end

    classDef code fill:#fff,stroke:#333,stroke-width:2px;
```
**Sources:** [app/models/security/resolver.rb:1-32](), [app/models/security/provided.rb:40-103](), [app/models/security/provided.rb:8-14]()

### Concurrent Provider Search
The `search_provider` method in `Security::Provided` executes searches across all enabled providers concurrently using `Concurrent::Promises.future` [app/models/security/provided.rb:54-58](). It enforces a `PROVIDER_SEARCH_TIMEOUT` of 8 seconds [app/models/security/provided.rb:38-38]() and ranks results based on ticker exact matches, prefixes, and name matches [app/models/security/provided.rb:138-158]().

### Security Attributes
- **MIC Mapping**: ISO 10383 MIC codes are mapped to user-friendly exchange names via `config/exchanges.yml` [app/models/security.rb:7-10]().
- **Logos**: `Security#display_logo_url` serves as the single source of truth, prioritizing Brandfetch crypto icons for crypto assets or website-based icons for standard securities [app/models/security.rb:90-105]().
- **Crypto Detection**: Securities are identified as crypto if they use the Binance MIC [app/models/security.rb:73-75]().

**Sources:** [app/models/security.rb:7-10](), [app/models/security.rb:73-75](), [app/models/security.rb:90-105](), [app/models/security/provided.rb:51-67]()

---

## Convert-to-Trade Workflow

Generic transactions can be transformed into trades via the `convert_to_trade` view [app/views/transactions/convert_to_trade.html.erb:1-15]().

- **Stimulus Integration**: The `convert-to-trade` controller validates user-entered `qty * price` against the immutable transaction `amount` [app/views/transactions/convert_to_trade.html.erb:15-15]().
- **Validation UI**: Displays a warning if the calculated trade value differs from the original transaction total [app/views/transactions/convert_to_trade.html.erb:135-140]().
- **Security Selection**: Uses a searchable combobox if providers are available [app/views/transactions/convert_to_trade.html.erb:36-45](), or a dropdown of existing account holdings with a custom entry option [app/views/transactions/convert_to_trade.html.erb:50-83]().

**Sources:** [app/views/transactions/convert_to_trade.html.erb:15-132](), [app/views/transactions/convert_to_trade.html.erb:135-140]()

---

## Holdings & Portfolio Tracking

### Materialization and Reconciliation
Holdings represent daily snapshots of an account's positions, managed by the `Holding` model and associated materializers.

- **Cost Basis Priority**: The system uses a priority hierarchy defined in `COST_BASIS_SOURCE_PRIORITY`: `manual` (3) > `calculated` (2) > `provider` (1) [app/models/holding.rb:7-12]().
- **Reconciliation**: `Holding#cost_basis_replaceable_by?` determines if an incoming cost basis should overwrite the existing one based on these priorities and whether the basis is `cost_basis_locked` [app/models/holding.rb:103-118]().
- **Manual Overrides**: Users can manually set and lock cost basis via `set_manual_cost_basis!` [app/models/holding.rb:121-127]().

### Average Cost Calculation
`Holding#avg_cost` prioritizes stored values:
1.  **Stored Value**: Returns pre-computed `cost_basis` if locked or positive [app/models/holding.rb:53-57]().
2.  **Calculation Fallback**: If missing, it computes a quantity-weighted average from `account.trades` [app/models/holding.rb:59-61]().

### Security Remapping
Users can remap holdings to a different security instrument [app/views/holdings/show.html.erb:60-81](). `Holding#remap_security!` merges positions if a collision occurs on a specific date and currency, recalculating weighted averages and moving associated trades [app/models/holding.rb:148-186]().

**Sources:** [app/models/holding.rb:49-61](), [app/models/holding.rb:148-186](), [app/views/holdings/show.html.erb:40-82]()

---

## Analytics & Performance

- **Gains and Trends**: `Holding#trend` calculates unrealized gain/loss [app/models/holding.rb:63-65](). It returns `nil` if the cost basis is unknown to avoid misleading "$0 gain" displays [test/models/holding_test.rb:124-128]().
- **Portfolio Weight**: Calculated as `amount_in_account_currency / account.balance * 100` [app/models/holding.rb:37-42]().
- **Day Change**: `Holding#day_change` provides a trend struct based on the previous holding snapshot for the same account and security [app/models/holding.rb:69-82]().
- **UI Details**: The holding drawer [app/views/holdings/show.html.erb:1-17]() displays market price, shares, and weight, with warnings if the price provider is disabled or history is truncated [app/views/holdings/show.html.erb:21-38]().
- **Manual Cost Basis**: Users can manually set and lock cost basis via the `drawer-cost-basis` Stimulus controller [app/views/holdings/show.html.erb:111-125]().

**Sources:** [app/models/holding.rb:33-86](), [test/models/holding_test.rb:15-37](), [app/views/holdings/show.html.erb:111-125]()

---

# Page: Budget Planning

# Budget Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/tailwind/privacy-mode.css](app/assets/tailwind/privacy-mode.css)
- [app/components/DS/segmented_control.rb](app/components/DS/segmented_control.rb)
- [app/controllers/budget_categories_controller.rb](app/controllers/budget_categories_controller.rb)
- [app/helpers/budgets_helper.rb](app/helpers/budgets_helper.rb)
- [app/javascript/controllers/budget_filter_controller.js](app/javascript/controllers/budget_filter_controller.js)
- [app/javascript/controllers/donut_chart_controller.js](app/javascript/controllers/donut_chart_controller.js)
- [app/javascript/controllers/privacy_mode_controller.js](app/javascript/controllers/privacy_mode_controller.js)
- [app/models/budget.rb](app/models/budget.rb)
- [app/models/budget/rollover_calculator.rb](app/models/budget/rollover_calculator.rb)
- [app/models/budget_category.rb](app/models/budget_category.rb)
- [app/views/api/v1/budget_categories/_budget_category.json.jbuilder](app/views/api/v1/budget_categories/_budget_category.json.jbuilder)
- [app/views/budget_categories/_budget_category.html.erb](app/views/budget_categories/_budget_category.html.erb)
- [app/views/budget_categories/_budget_category_form.html.erb](app/views/budget_categories/_budget_category_form.html.erb)
- [app/views/budget_categories/_uncategorized_budget_category_form.html.erb](app/views/budget_categories/_uncategorized_budget_category_form.html.erb)
- [app/views/budget_categories/show.html.erb](app/views/budget_categories/show.html.erb)
- [app/views/budgets/_budget_categories.html.erb](app/views/budgets/_budget_categories.html.erb)
- [app/views/budgets/_budget_donut.html.erb](app/views/budgets/_budget_donut.html.erb)
- [app/views/budgets/_budget_tabs.html.erb](app/views/budgets/_budget_tabs.html.erb)
- [app/views/budgets/_budgeted_summary.html.erb](app/views/budgets/_budgeted_summary.html.erb)
- [app/views/budgets/_category_group.html.erb](app/views/budgets/_category_group.html.erb)
- [app/views/budgets/_category_section.html.erb](app/views/budgets/_category_section.html.erb)
- [app/views/budgets/show.html.erb](app/views/budgets/show.html.erb)
- [app/views/layouts/_privacy_mode_check.html.erb](app/views/layouts/_privacy_mode_check.html.erb)
- [config/locales/views/budgets/ca.yml](config/locales/views/budgets/ca.yml)
- [config/locales/views/budgets/de.yml](config/locales/views/budgets/de.yml)
- [config/locales/views/budgets/en.yml](config/locales/views/budgets/en.yml)
- [config/locales/views/budgets/fr.yml](config/locales/views/budgets/fr.yml)
- [config/locales/views/pages/de.yml](config/locales/views/pages/de.yml)
- [db/migrate/20260823000000_add_rollover_to_budget_categories.rb](db/migrate/20260823000000_add_rollover_to_budget_categories.rb)
- [docs/api/openapi.yaml](docs/api/openapi.yaml)
- [spec/swagger_helper.rb](spec/swagger_helper.rb)
- [test/components/DS/segmented_control_test.rb](test/components/DS/segmented_control_test.rb)
- [test/components/previews/segmented_control_component_preview.rb](test/components/previews/segmented_control_component_preview.rb)
- [test/controllers/api/v1/budget_categories_controller_test.rb](test/controllers/api/v1/budget_categories_controller_test.rb)
- [test/controllers/budget_categories_controller_test.rb](test/controllers/budget_categories_controller_test.rb)
- [test/helpers/budgets_helper_test.rb](test/helpers/budgets_helper_test.rb)
- [test/models/budget_category_test.rb](test/models/budget_category_test.rb)
- [test/models/budget_test.rb](test/models/budget_test.rb)
- [test/views/budgets/budget_donut_view_test.rb](test/views/budgets/budget_donut_view_test.rb)

</details>



This page covers the data model, business logic, and UI flow for the budget planning feature in Sure. Budgets allow a `Family` to set monthly spending targets at both the overall and per-category level, then track actual spending against those targets in real time. The system supports personal budgets for individual users and shared household budgets, including envelope-style rollover functionality.

For information on how `Category` records are structured and classified, see [Categories, Tags & Merchants (5.6)](). For how the underlying transaction data flows in, see [Transaction Management (5.2)](). Budget performance reports are described in [Reports & Analytics (4.3)]().

---

## Data Model Overview

The budget system is built on two primary models: `Budget` and `BudgetCategory`.

**Model: Budget** — [app/models/budget.rb:1-25]()
Each `Budget` record represents a single monthly period. It stores the spending target (`budgeted_spending`) and expected income goal (`expected_income`). A `Budget` belongs to a `Family` and optionally to a `User` [app/models/budget.rb:14-15](). If `user_id` is null, it is considered a shared household budget. It uses the `Monetizable` concern to handle multi-currency attributes [app/models/budget.rb:2]().

**Model: BudgetCategory** — [app/models/budget_category.rb:1-10]()
Each `BudgetCategory` record links a `Budget` to one of the family's `Category` records. It stores a per-category spending limit (`budgeted_spending`), tracks actual spending, and manages the `rolled_over_amount` from previous periods [app/models/budget_category.rb:9-10]().

### Budget System Data Entities
```mermaid
erDiagram
    "Family" ||--o{ "Budget" : "has_many"
    "Family" ||--o{ "Category" : "has_many"
    "User" ||--o{ "Budget" : "personal_budgets"
    "Budget" ||--o{ "BudgetCategory" : "has_many"
    "BudgetCategory" }o--|| "Category" : "belongs_to"

    "Budget" {
        uuid family_id
        uuid user_id
        date start_date
        date end_date
        decimal budgeted_spending
        decimal expected_income
        decimal total_rolled_over
        string currency
    }

    "BudgetCategory" {
        uuid budget_id
        uuid category_id
        decimal budgeted_spending
        decimal rolled_over_amount
        boolean rollover_enabled
        string currency
    }
```

Sources: [app/models/budget.rb:1-25](), [app/models/budget_category.rb:1-10](), [app/models/budget.rb:64-89]()

---

## Personal Budgets and Sharing

Sure supports both shared family budgets and personal budgets for individual members.

### Ownership and Visibility
- **Household Budget**: When `user_id` is `nil`, the budget is visible and editable by every family member. Families can opt-out of the household budget if personal budgets are enabled [app/models/budget.rb:64-66]().
- **Personal Budget**: When `user_id` is present, the budget is owned by that specific user.
- **Access Control**: `BudgetOwnership` (included in controllers) resolves the correct budget based on the `user_id` or `household` parameter [app/controllers/budget_categories_controller.rb:2]().

### Transaction Scoping
Personal budgets only reflect transactions from accounts owned by the budget owner [app/models/budget.rb:171-172](). The household budget scopes transactions based on the accounts accessible to the requesting viewer [app/models/budget.rb:173-175]().

Sources: [app/models/budget.rb:64-89](), [app/models/budget.rb:168-178](), [app/controllers/budget_categories_controller.rb:111-116]()

---

## Budget Periods & Custom Month Start

By default, a budget period is a standard calendar month (`start_date = beginning_of_month`, `end_date = end_of_month`).

Families can opt into a custom month start day by setting `families.month_start_day`. When set, the budget period shifts accordingly. The `Budget` model methods `param_to_date` and `period_for` branch on `family.uses_custom_month_start?` to calculate the correct boundaries [app/models/budget.rb:32-39](), [app/models/budget.rb:47-53]().

**Budget date validity** is enforced by `Budget.budget_date_valid?`. A date is valid if it falls within the allowed historical window (2 years or the oldest entry date) and does not exceed 2 years into the future [app/models/budget.rb:41-45](). The historical boundary is calculated in `oldest_valid_budget_date` [app/models/budget.rb:92-96]().

Sources: [app/models/budget.rb:32-53](), [app/models/budget.rb:92-104](), [test/models/budget_test.rb:8-90]()

---

## Bootstrap & Category Synchronization

Budgets are initialized via `Budget.find_or_bootstrap`. This method:
1. Validates the requested date range [app/models/budget.rb:65]().
2. Resolves whether to return a household or personal budget [app/models/budget.rb:71]().
3. Finds or creates the `Budget` record within a transaction [app/models/budget.rb:73-80]().
4. Calls `sync_budget_categories` to align the budget's categories with the family's current categories [app/models/budget.rb:83]().
5. Triggers `Budget::RolloverCalculator` to compute carry-over balances [app/models/budget.rb:85]().

**`sync_budget_categories`** [app/models/budget.rb:115-137]() performs a set-difference sync:
- Identifies missing categories and those to be removed [app/models/budget.rb:119-121]().
- Inherits rollover flags from the most recent budget for new categories [app/models/budget.rb:124-133]().
- Removes `BudgetCategory` records for categories no longer present in the family [app/models/budget.rb:136]().

### Budget Initialization Flow
```mermaid
flowchart TD
    A["BudgetsController#set_budget"] --> B["Budget.param_to_date(params[:budget_month_year])"]
    B --> C["Budget.find_or_bootstrap(family, start_date:, user:, household:)"]
    C --> D{"budget_date_valid?"}
    D -- "false" --> E["return nil → 404"]
    D -- "true" --> F["Budget.find_or_create_by!(start_date:, end_date:, user:)"]
    F --> G["budget.sync_budget_categories"]
    G --> H["Inherit rollover flags"]
    G --> I["Create/Destroy BudgetCategory records"]
    F --> J["Budget::RolloverCalculator#recompute!"]
    J --> K["@budget ready for view"]
```

Sources: [app/models/budget.rb:64-89](), [app/models/budget.rb:115-137](), [app/controllers/budget_categories_controller.rb:111-116]()

---

## Spending & Rollover Logic

### Budget-level Actuals
The `Budget` model tracks several key metrics via `Monetizable` [app/models/budget.rb:22-25]().

| Method | Description |
|---|---|
| `actual_spending` | Total net expense for the period, netting refunds [app/models/budget.rb:23](). |
| `available_to_spend` | `budgeted_spending - actual_spending + total_rolled_over` [app/models/budget.rb:23](). |
| `available_to_allocate` | `expected_income - allocated_spending` [app/models/budget.rb:23](). |

**Refund netting**: `actual_spending` nets refunds against expenses within the same category. If a category has more refunds than expenses, the spending is floored at zero for that category [test/models/budget_test.rb:148-192](), [test/models/budget_test.rb:194-223]().

### Envelope Rollover
`BudgetCategory` supports optional rollover (`rollover_enabled`). When enabled, unspent funds from the previous month are carried forward into `rolled_over_amount` [app/models/budget_category.rb:10]().
- **Propagation**: Toggling rollover on a category propagates the choice to all future budget months for that category [app/models/budget_category.rb:158-167]().
- **Calculator**: `Budget::RolloverCalculator` performs the multi-month chain recomputation, taking an advisory lock to prevent race conditions [app/models/budget/rollover_calculator.rb]().

Sources: [app/models/budget.rb:22-25](), [app/models/budget_category.rb:9-10](), [app/models/budget_category.rb:158-167](), [test/models/budget_test.rb:148-223]()

---

## Subcategory Budget Hierarchy

`BudgetCategory` supports a two-tier hierarchy. A subcategory inherits its parent's budget pool if its own `budgeted_spending` is zero (marked as "Shared") [app/models/budget_category.rb:105]().

**Shared Pool Logic**:
1. **Ring-fencing**: Subcategories with individual limits subtract their budget from the parent's total pool [app/models/budget_category.rb:104-106]().
2. **Available Calculation**: Inheriting subcategories show the parent's shared pool availability [app/models/budget_category.rb:100-109]().

Sources: [app/models/budget_category.rb:90-109](), [test/models/budget_category_test.rb:52-88]()

---

## UI and Interactions

### Budget Dashboard
The main budget view displays a donut chart and summaries of budgeted vs. actual spending [app/views/budgets/show.html.erb:10-47](). It supports a "budgeted" view for planning and an "actuals" view for tracking [app/views/budgets/show.html.erb:24-41]().

### Allocation & Money Movement
Allocation forms use `auto-submit-form` to save changes instantly [app/views/budget_categories/_budget_category_form.html.erb:33]().
- **Move Allocation**: Users can "roll with the punches" by moving money between envelopes. `BudgetCategory.move_allocation!` handles the atomic transfer between two categories, using deterministic row locking to prevent deadlocks [app/models/budget_category.rb:52-75]().
- **Privacy Mode**: Sensitive financial numbers are wrapped in `.privacy-sensitive` classes for masking [app/views/budget_categories/_budget_category.html.erb:53](), [app/views/budget_categories/_budget_category_form.html.erb:48]().

### Visualization and Drilldown
- **Budget Donut**: Renders segments based on spending targets. If over-allocated, a warning prompt is shown [app/views/budgets/show.html.erb:15-19]().
- **Status Badges**: Categories display status pills (Over, Warning, Good) based on spending relative to the budget [app/views/budget_categories/_budget_category.html.erb:30-37]().
- **Transaction Drilldown**: `BudgetCategoriesController#show` provides a drilldown of recent transactions, excluding transfers (`BUDGET_EXCLUDED_KINDS`) to match budget logic [app/controllers/budget_categories_controller.rb:12-33]().

Sources: [app/views/budgets/show.html.erb:1-85](), [app/models/budget_category.rb:52-75](), [app/views/budget_categories/_budget_category.html.erb:1-126](), [app/controllers/budget_categories_controller.rb:12-33](), [app/views/budget_categories/_budget_category_form.html.erb:1-63]()

---

# Page: Import System

# Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/api/v1/base_controller.rb](app/controllers/api/v1/base_controller.rb)
- [app/controllers/api/v1/imports_controller.rb](app/controllers/api/v1/imports_controller.rb)
- [app/controllers/import/configurations_controller.rb](app/controllers/import/configurations_controller.rb)
- [app/controllers/import/uploads_controller.rb](app/controllers/import/uploads_controller.rb)
- [app/controllers/imports_controller.rb](app/controllers/imports_controller.rb)
- [app/helpers/imports_helper.rb](app/helpers/imports_helper.rb)
- [app/javascript/controllers/auto_submit_form_controller.js](app/javascript/controllers/auto_submit_form_controller.js)
- [app/javascript/controllers/import_controller.js](app/javascript/controllers/import_controller.js)
- [app/jobs/process_pdf_job.rb](app/jobs/process_pdf_job.rb)
- [app/jobs/revert_import_job.rb](app/jobs/revert_import_job.rb)
- [app/models/account_import.rb](app/models/account_import.rb)
- [app/models/account_statement/account_matcher.rb](app/models/account_statement/account_matcher.rb)
- [app/models/family/data_exporter.rb](app/models/family/data_exporter.rb)
- [app/models/family/data_importer.rb](app/models/family/data_importer.rb)
- [app/models/family/vector_searchable.rb](app/models/family/vector_searchable.rb)
- [app/models/family_document.rb](app/models/family_document.rb)
- [app/models/import.rb](app/models/import.rb)
- [app/models/import/preflight.rb](app/models/import/preflight.rb)
- [app/models/pdf_import.rb](app/models/pdf_import.rb)
- [app/models/rule/condition_filter/transaction_tag.rb](app/models/rule/condition_filter/transaction_tag.rb)
- [app/models/sure_import.rb](app/models/sure_import.rb)
- [app/models/sure_import/preflight.rb](app/models/sure_import/preflight.rb)
- [app/models/vector_store/base.rb](app/models/vector_store/base.rb)
- [app/models/vector_store/openai.rb](app/models/vector_store/openai.rb)
- [app/models/vector_store/qdrant.rb](app/models/vector_store/qdrant.rb)
- [app/views/budget_categories/_allocation_progress.erb](app/views/budget_categories/_allocation_progress.erb)
- [app/views/import/configurations/_account_import.html.erb](app/views/import/configurations/_account_import.html.erb)
- [app/views/import/configurations/_mint_import.html.erb](app/views/import/configurations/_mint_import.html.erb)
- [app/views/import/configurations/_trade_import.html.erb](app/views/import/configurations/_trade_import.html.erb)
- [app/views/import/configurations/_transaction_import.html.erb](app/views/import/configurations/_transaction_import.html.erb)
- [app/views/import/uploads/show.html.erb](app/views/import/uploads/show.html.erb)
- [app/views/imports/_import_option.html.erb](app/views/imports/_import_option.html.erb)
- [app/views/imports/_nav.html.erb](app/views/imports/_nav.html.erb)
- [app/views/imports/_pdf_import.html.erb](app/views/imports/_pdf_import.html.erb)
- [app/views/imports/new.html.erb](app/views/imports/new.html.erb)
- [app/views/imports/summary.html.erb](app/views/imports/summary.html.erb)
- [config/locales/models/import/en.yml](config/locales/models/import/en.yml)
- [config/locales/models/sure_import/preflight/en.yml](config/locales/models/sure_import/preflight/en.yml)
- [config/locales/views/imports/en.yml](config/locales/views/imports/en.yml)
- [db/migrate/20250207014022_add_number_format_to_imports.rb](db/migrate/20250207014022_add_number_format_to_imports.rb)
- [db/migrate/20251226091500_add_amount_type_identifier_value_to_imports.rb](db/migrate/20251226091500_add_amount_type_identifier_value_to_imports.rb)
- [db/migrate/20260820120000_add_reconciliation_to_entries.rb](db/migrate/20260820120000_add_reconciliation_to_entries.rb)
- [spec/requests/api/v1/imports_spec.rb](spec/requests/api/v1/imports_spec.rb)
- [test/controllers/api/v1/base_controller_test.rb](test/controllers/api/v1/base_controller_test.rb)
- [test/controllers/api/v1/imports_controller_test.rb](test/controllers/api/v1/imports_controller_test.rb)
- [test/controllers/import/uploads_controller_test.rb](test/controllers/import/uploads_controller_test.rb)
- [test/controllers/imports_controller_test.rb](test/controllers/imports_controller_test.rb)
- [test/fixtures/files/imports/invalid.csv](test/fixtures/files/imports/invalid.csv)
- [test/fixtures/imports.yml](test/fixtures/imports.yml)
- [test/interfaces/import_interface_test.rb](test/interfaces/import_interface_test.rb)
- [test/jobs/process_pdf_job_test.rb](test/jobs/process_pdf_job_test.rb)
- [test/models/account_import_test.rb](test/models/account_import_test.rb)
- [test/models/family/data_exporter_test.rb](test/models/family/data_exporter_test.rb)
- [test/models/family/data_importer_test.rb](test/models/family/data_importer_test.rb)
- [test/models/import_test.rb](test/models/import_test.rb)
- [test/models/pdf_import_test.rb](test/models/pdf_import_test.rb)
- [test/models/sure_import_test.rb](test/models/sure_import_test.rb)
- [test/system/imports_test.rb](test/system/imports_test.rb)

</details>



## Purpose and Scope

The Import System enables users to load financial data into Sure through multiple channels: CSV file uploads, PDF document processing with AI extraction, specialized formats like Mint or Quicken (QIF), and bulk data restoration via NDJSON (`SureImport`). This system handles the complete workflow from file upload through data validation, column mapping, and final publication as financial entries.

For information about automatic provider synchronization, see [Provider Synchronization (6.1)](). For transaction management after import, see [Transaction Management (5.2)]().

**Sources:** [app/models/import.rb:1-42](), [config/locales/views/imports/en.yml:1-160](), [app/controllers/imports_controller.rb:1-100]()

---

## Import Architecture Overview

The system uses a state-machine driven pipeline to transform raw files into structured financial data.

### System Flow and Code Entities

```mermaid
graph TB
    subgraph "Entry Points"
        UI["ImportsController#new"]
        UPLOAD_CTRL["ImportsController#create"]
        API["Api::V1::ImportsController#create"]
    end
    
    subgraph "Import Entities (STI)"
        direction TB
        IMPORT_BASE["Import (Base Model)"]
        TXN_IMP["TransactionImport"]
        TRADE_IMP["TradeImport"]
        ACCT_IMP["AccountImport"]
        MINT_IMP["MintImport"]
        PDF_IMP["PdfImport"]
        QIF_IMP["QifImport"]
        SURE_IMP["SureImport"]
        RULE_IMP["RuleImport"]
        
        IMPORT_BASE --> TXN_IMP
        IMPORT_BASE --> TRADE_IMP
        IMPORT_BASE --> ACCT_IMP
        IMPORT_BASE --> MINT_IMP
        IMPORT_BASE --> PDF_IMP
        IMPORT_BASE --> QIF_IMP
        IMPORT_BASE --> SURE_IMP
        IMPORT_BASE --> RULE_IMP
    end
    
    subgraph "Processing Logic"
        ROW_GEN["generate_rows_from_csv"]
        MAP_SYNC["sync_mappings"]
        PUB["publish_later"]
        REV["revert_later"]
    end
    
    subgraph "Data Storage"
        IMP_ROW["Import::Row"]
        IMP_MAP["Import::Mapping"]
        RAW_STR["raw_file_str (Text)"]
        FILE_ATTACH["ActiveStorage::Attachment"]
        SESSION["ImportSession (Chunked API)"]
    end

    UI --> UPLOAD_CTRL
    API --> SESSION
    SESSION --> IMPORT_BASE
    UPLOAD_CTRL --> IMPORT_BASE
    IMPORT_BASE --> RAW_STR
    IMPORT_BASE --> FILE_ATTACH
    IMPORT_BASE --> ROW_GEN
    ROW_GEN --> IMP_ROW
    IMPORT_BASE --> MAP_SYNC
    MAP_SYNC --> IMP_MAP
    IMPORT_BASE --> PUB
    IMPORT_BASE --> REV
```

**Diagram: Import System Class and Data Flow**

This diagram associates the primary UI and API entry points with the Single Table Inheritance (STI) hierarchy of the `Import` model and its internal processing methods.

**Sources:** [app/models/import.rb:1-42](), [app/controllers/imports_controller.rb:57-111](), [app/models/import.rb:116-119](), [app/models/import.rb:78-81](), [app/controllers/import/configurations_controller.rb:18-19]()

---

## Import Types and Capabilities

Sure supports several specialized import types, defined in `Import::TYPES` [app/models/import.rb:42]().

| Import Type | Class Name | Purpose | Data Source |
|-------------|------------|---------|--------------|
| **Transactions** | `TransactionImport` | Income/Expense entries | CSV |
| **Investments** | `TradeImport` | Buy/Sell security trades | CSV |
| **Accounts** | `AccountImport` | Bulk account creation | CSV |
| **Mint** | `MintImport` | Specialized Mint.com CSV parser | CSV |
| **Quicken** | `QifImport` | .qif file format parsing | QIF File |
| **PDF/AI** | `PdfImport` | AI extraction from statements | PDF File |
| **Sure Export** | `SureImport` | Full backup restoration | NDJSON File |
| **Rules** | `RuleImport` | Automation rule definitions | CSV |

**Sources:** [app/models/import.rb:42](), [app/controllers/imports_controller.rb:80-88]()

---

## The Multi-Step CSV Wizard

CSV-based imports follow a sequential workflow managed across several controllers.

### 1. Upload
Users upload or paste CSV data via `ImportsController#create`. The system validates file size (`MAX_CSV_SIZE` = 10MB) and MIME types [app/models/import.rb:35-37](). Raw data is stored in `Import#raw_file_str` [app/controllers/imports_controller.rb:123]().

**Sources:** [app/models/import.rb:35-37](), [app/controllers/imports_controller.rb:108-125]()

### 2. Configuration
The configuration step maps CSV headers to system attributes via `Import::ConfigurationsController#update`.

*   **Column Mapping:** Users select which CSV header matches `date`, `amount`, `name`, `category`, etc. [app/controllers/import/configurations_controller.rb:33-56]()
*   **Amount Strategy:** Supports `signed_amount` (single column) or `custom_column` (mapping specific values like "debit" or "credit" to inflow/outflow). [app/models/import.rb:76](), [app/views/import/configurations/_transaction_import.html.erb:45-102]()
*   **Number Formats:** Handles global variations (e.g., `1,234.56`, `1.234,56`, `1 234,56`) using `NUMBER_FORMATS`. [app/models/import.rb:53-58]()
*   **Separators:** Supports different column separators like Comma (`,`) or Semicolon (`;`). [app/models/import.rb:44-51]()

**Sources:** [app/controllers/import/configurations_controller.rb:12-26](), [app/models/import.rb:53-58](), [app/views/import/configurations/_transaction_import.html.erb:1-125]()

### 3. Data Cleaning
The `generate_rows_from_csv` method parses the raw string and populates `Import::Row` records [app/controllers/import/configurations_controller.rb:18](). These rows are displayed in an editable table where users can fix invalid data before final processing [config/locales/views/imports/en.yml:30-43]().

**Sources:** [app/controllers/import/configurations_controller.rb:18](), [config/locales/views/imports/en.yml:30-43]()

### 4. Mapping & Confirmation
The `sync_mappings` method identifies unique categories, tags, and accounts in the CSV and creates `Import::Mapping` records to align external data with the internal Sure schema.

**Sources:** [app/controllers/import/configurations_controller.rb:19](), [config/locales/views/imports/en.yml:152-164]()

---

## PDF Import and Account Statement Vault

Sure provides a robust pipeline for handling PDF bank statements using AI extraction and a secure storage vault.

### Implementation Details
*   **AI Extraction:** `PdfImport` triggers AI processing via `process_with_ai_later` [app/controllers/imports_controller.rb:187](). This enqueues a `ProcessPdfJob` [app/jobs/process_pdf_job.rb:1-10]() which uses the preferred LLM provider to extract transaction details.
*   **Account Statement Vault:** Uploaded PDFs are stored as `AccountStatement` records. This vault manages historical bank statements associated with specific accounts, providing a central location for document storage separate from the transaction ledger [app/models/import.rb:80](), [app/models/pdf_import.rb:64-68]().
*   **Duplicate Detection:** To avoid redundant AI processing costs, the system reuses existing `AccountStatement` records if the same file (determined by checksum) is uploaded again [app/models/pdf_import.rb:71-75]().
*   **Vector Store Integration:** If a document is uploaded that is not for direct transaction import, it is sent to the `VectorStore` adapter for RAG (Retrieval-Augmented Generation) processing to enable intelligent querying via the AI Chat assistant [app/controllers/imports_controller.rb:196-202]().

**Sources:** [app/controllers/imports_controller.rb:182-193](), [app/models/import.rb:80](), [app/models/pdf_import.rb:63-85](), [app/jobs/process_pdf_job.rb:1-10]()

---

## Reconciliation System

The reconciliation system matches statement lines to existing entries to prevent duplicates and verify account accuracy.

```mermaid
graph TD
    subgraph "Reconciliation Entities"
        ENTRY["Entry"]
        STATEMENT["AccountStatement"]
        ADAPTER["Account::ProviderImportAdapter"]
    end

    subgraph "Logic Flow"
        MATCH["already_recorded_entry"]
        SYNC["Provider Sync"]
        MANUAL["Manual/CSV Import"]
    end

    ENTRY -- "reconciled_by_statement_id" --> STATEMENT
    ADAPTER -- "find_duplicate_transaction" --> ENTRY
    MATCH -- "Checks" --> ENTRY
    SYNC -- "Uses" --> ADAPTER
```

**Diagram: Reconciliation Logic Association**

*   **Statement Reconciliation:** `PdfImport#import!` uses `already_recorded_entry` to check if an extracted transaction matches an existing entry. If found, the entry is marked as `reconciled_at` and linked to the `AccountStatement` [app/models/pdf_import.rb:124-151]().
*   **Provider Matching:** `Account::ProviderImportAdapter` handles the "claiming" of manual or CSV entries when a provider syncs the same data. It uses `find_duplicate_transaction` to link entries by date and amount [app/models/account/provider_import_adapter.rb:82-101]().
*   **Pending to Posted:** The system automatically reconciles pending transactions to their booked counterparts using `find_pending_transaction` or Plaid's `pending_transaction_id` [app/models/account/provider_import_adapter.rb:103-133]().

**Sources:** [app/models/pdf_import.rb:103-153](), [app/models/account/provider_import_adapter.rb:29-133](), [app/models/entry.rb:15-19]()

---

## Programmatic Imports via ImportSession

For high-volume or automated data ingestion, Sure provides the `ImportSession` API. This allows for chunked, programmatic imports where a large payload can be sent in multiple parts before being finalized.

*   **Metadata Validation:** `Import` validates that session chunks contain valid JSON payloads and consistent metadata (e.g., `client_chunk_id`) [app/models/import.rb:111-113]().
*   **Sequence Management:** Chunks are ordered by a `sequence` attribute to ensure data integrity and correct order during multi-part uploads [app/models/import.rb:89](), [app/models/import.rb:105]().
*   **Session Cleanup:** The `Import.clean` method reaps stuck imports, but session-owned chunks are reconciled within the `ImportSession` flow [app/models/import.rb:131-132]().

**Sources:** [app/models/import.rb:81](), [app/models/import.rb:105-113](), [app/models/import.rb:131-132]()

---

## Publication and Reversion

### Publication Workflow
When a user clicks "Publish", `ImportsController#publish` triggers `Import#publish_later` to commit the rows to the financial ledger [app/controllers/imports_controller.rb:35-38]().

1.  **Status Transition:** The import moves to the `importing` status [app/models/import.rb:94]().
2.  **Stuck Job Recovery:** The system reaps imports stuck in `importing` or `reverting` for more than 6 hours (`STUCK_AFTER`) via `Import.clean` [app/models/import.rb:14](), [app/models/import.rb:133-147]().
3.  **Presumed Lost:** If a job is silent for more than 1 hour (`PRESUMED_LOST_AFTER`), it is considered "wedged". The UI allows the user to force-fail the record to allow retries [app/models/import.rb:10](), [app/controllers/imports_controller.rb:51-57]().

**Sources:** [app/controllers/imports_controller.rb:35-41](), [app/models/import.rb:10-15](), [app/models/import.rb:133-147]()

### Reversion
Imports can be rolled back via `Import#revert_later`. This transitions the status to `reverting` and systematically removes all created entries and mappings [app/models/import.rb:95](), [app/controllers/imports_controller.rb:145-148]().

**Sources:** [app/models/import.rb:95](), [app/controllers/imports_controller.rb:145-148]()

---

## Key Technical Specifications

### File Limits
*   **CSV Max Size:** 10 MB (`MAX_CSV_SIZE`) [app/models/import.rb:35]().
*   **PDF Max Size:** 25 MB (`MAX_PDF_SIZE`) [app/models/import.rb:36]().

### State Machine
The `Import` model uses an enum for status tracking [app/models/import.rb:91-98]():
*   `pending`: Initial state, data being configured or cleaned.
*   `importing`: Background processing or AI extraction is currently running.
*   `complete`: Successfully published to the ledger.
*   `failed`: Error during publication or AI processing.
*   `reverting`: Rollback in progress.
*   `revert_failed`: Error during rollback.

**Sources:** [app/models/import.rb:35-36](), [app/models/import.rb:91-98]()

---

# Page: Categories, Tags & Merchants

# Categories, Tags & Merchants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/images/google-icon.svg](app/assets/images/google-icon.svg)
- [app/assets/tailwind/application.css](app/assets/tailwind/application.css)
- [app/assets/tailwind/date-picker-dark-mode.css](app/assets/tailwind/date-picker-dark-mode.css)
- [app/components/DS/button.html.erb](app/components/DS/button.html.erb)
- [app/components/DS/category_select.html.erb](app/components/DS/category_select.html.erb)
- [app/components/DS/category_select.rb](app/components/DS/category_select.rb)
- [app/controllers/categories_controller.rb](app/controllers/categories_controller.rb)
- [app/controllers/family_merchants_controller.rb](app/controllers/family_merchants_controller.rb)
- [app/controllers/transaction_categories_controller.rb](app/controllers/transaction_categories_controller.rb)
- [app/javascript/controllers/category_select_controller.js](app/javascript/controllers/category_select_controller.js)
- [app/javascript/controllers/color_avatar_controller.js](app/javascript/controllers/color_avatar_controller.js)
- [app/models/category.rb](app/models/category.rb)
- [app/models/category/merger.rb](app/models/category/merger.rb)
- [app/models/family_merchant.rb](app/models/family_merchant.rb)
- [app/views/DS/category_select/_option.html.erb](app/views/DS/category_select/_option.html.erb)
- [app/views/categories/_badge.html.erb](app/views/categories/_badge.html.erb)
- [app/views/categories/_category.html.erb](app/views/categories/_category.html.erb)
- [app/views/categories/_category_list_group.html.erb](app/views/categories/_category_list_group.html.erb)
- [app/views/categories/_category_name_mobile.html.erb](app/views/categories/_category_name_mobile.html.erb)
- [app/views/categories/_color_avatar.html.erb](app/views/categories/_color_avatar.html.erb)
- [app/views/categories/_form.html.erb](app/views/categories/_form.html.erb)
- [app/views/categories/_menu.html.erb](app/views/categories/_menu.html.erb)
- [app/views/categories/index.html.erb](app/views/categories/index.html.erb)
- [app/views/categories/merge.html.erb](app/views/categories/merge.html.erb)
- [app/views/family_merchants/_family_merchant.html.erb](app/views/family_merchants/_family_merchant.html.erb)
- [app/views/family_merchants/_form.html.erb](app/views/family_merchants/_form.html.erb)
- [app/views/family_merchants/_provider_merchant.html.erb](app/views/family_merchants/_provider_merchant.html.erb)
- [app/views/family_merchants/index.html.erb](app/views/family_merchants/index.html.erb)
- [app/views/family_merchants/merge.html.erb](app/views/family_merchants/merge.html.erb)
- [app/views/rules/_category_rule_cta.html.erb](app/views/rules/_category_rule_cta.html.erb)
- [app/views/shared/_color_avatar.html.erb](app/views/shared/_color_avatar.html.erb)
- [app/views/tags/index.html.erb](app/views/tags/index.html.erb)
- [app/views/transactions/_transaction_category.html.erb](app/views/transactions/_transaction_category.html.erb)
- [app/views/transfers/update.turbo_stream.erb](app/views/transfers/update.turbo_stream.erb)
- [config/locales/views/categories/en.yml](config/locales/views/categories/en.yml)
- [config/locales/views/merchants/en.yml](config/locales/views/merchants/en.yml)
- [test/controllers/categories_controller_test.rb](test/controllers/categories_controller_test.rb)
- [test/controllers/category/deletions_controller_test.rb](test/controllers/category/deletions_controller_test.rb)
- [test/controllers/family_merchants_controller_test.rb](test/controllers/family_merchants_controller_test.rb)
- [test/models/category/merger_test.rb](test/models/category/merger_test.rb)
- [test/models/category_test.rb](test/models/category_test.rb)
- [test/models/family_merchant_test.rb](test/models/family_merchant_test.rb)
- [test/views/categories/category_list_group_view_test.rb](test/views/categories/category_list_group_view_test.rb)

</details>



This page describes the organization system for transactions in Sure: the `Category` and `Tag` models for classification, and the `Merchant` system for entity detection and management. It details the data structures, hierarchical rules, automated enrichment via AI, and the UI components that manage these entities.

---

## 1. Categories

Categories provide the primary classification for transactions and support a strict two-level hierarchy. They are scoped to a `Family`.

### 1.1 Data Model & Attributes

The `Category` model is defined in `app/models/category.rb` [app/models/category.rb:1-1]().

| Attribute | Type | Description |
|---|---|---|
| `name` | string | Display name, unique within a family [app/models/category.rb:17-17](). |
| `color` | string | Hex color code, validated for format [app/models/category.rb:15-16](). |
| `lucide_icon` | string | Icon identifier from the Lucide icon set [app/models/category.rb:15-15](). |
| `parent_id` | integer | Foreign key to parent `Category`; `nil` for root categories [app/models/category.rb:13-13](). |
| `family_id` | integer | Owning `Family` [app/models/category.rb:5-5](). |

**Category Entity Relationships:**

```mermaid
erDiagram
    "Category (app/models/category.rb)" {
        string name
        string color
        string lucide_icon
        integer parent_id
    }
    "Family (app/models/family.rb)" ||--o{ "Category (app/models/category.rb)" : "belongs_to"
    "Category (app/models/category.rb)" ||--o{ "Category (app/models/category.rb)" : "has_many subcategories (parent_id)"
    "Category (app/models/category.rb)" ||--o{ "Transaction (app/models/transaction.rb)" : "has_many (dependent: nullify)"
    "Category (app/models/category.rb)" ||--o{ "BudgetCategory (app/models/budget_category.rb)" : "has_many (dependent: destroy)"
    "Category (app/models/category.rb)" ||--o{ "Import::Mapping (app/models/import/mapping.rb)" : "has_many as mappable"
```
Sources: [app/models/category.rb:1-13]()

### 1.2 Hierarchy & Validation Rules
Categories support exactly **two levels** of depth. A subcategory cannot have its own subcategories.
- **Level Limit**: `category_level_limit` prevents nesting beyond two levels [app/models/category.rb:19-19]().
- **Subcategory Depth**: Validations ensure that a parent cannot have more than 2 levels of subcategories [test/models/category_test.rb:60-68]().
- **Color Inheritance**: A `before_save` callback `inherit_color_from_parent` ensures subcategories match their parent's color for visual consistency [app/models/category.rb:21-21]().
- **Group Logic**: The `Category::Group` class organizes root categories and their children for UI presentation [app/models/category.rb:120-137]().
- **Sorting**: Scopes like `alphabetically_by_hierarchy` allow for consistent display of parent categories followed by their subcategories by joining the parent table and ordering by name [app/models/category.rb:25-30]().

### 1.3 Synthetic Categories & Defaults
Sure uses specific color constants and keyword matching for icons:
- `UNCATEGORIZED_COLOR`: `#737373` [app/models/category.rb:38-38]().
- `TRANSFER_COLOR`: `#444CE7` [app/models/category.rb:40-40]().
- `TRADE_COLOR`: `#e99537` [app/models/category.rb:42-42]().

The system includes `ICON_KEYWORDS` to suggest icons based on name strings (e.g., "groceries" maps to "shopping-bag") [app/models/category.rb:44-91]().

### 1.4 Category Management
The `CategoriesController` handles CRUD operations for categories:
- **Index**: Displays all categories for the current family, grouped by parent-child relationships using `Category::Group.for` [app/controllers/categories_controller.rb:6-12]().
- **Create**: Allows creation of new categories, optionally assigning them to a transaction if a `transaction_id` is provided [app/controllers/categories_controller.rb:28-45]().
- **Update**: Modifies existing categories and redirects back to the referer or categories path [app/controllers/categories_controller.rb:72-84]().
- **Destroy**: Deletes a category, nullifying its association with transactions [app/controllers/categories_controller.rb:86-90]().
- **Bootstrap**: Populates the family with a set of default categories [app/controllers/categories_controller.rb:97-101]().
- **Merge**: The `perform_merge` action uses `Category::Merger` to combine multiple categories into a target category, reassigning all associated transactions [app/controllers/categories_controller.rb:103-125]().

Sources: [app/controllers/categories_controller.rb:1-171](), [app/models/category.rb:1-138](), [app/models/category/merger.rb:1-10](), [test/models/category_test.rb:60-68]()

---

## 2. Tags

Tags are a flat, free-form labeling system. Unlike categories, a single transaction can have multiple tags via a many-to-many relationship. They are scoped to a `Family` and carry a name and color.

The UI for tags and categories utilizes the `color_avatar_controller.js` to provide real-time previews of the entity's appearance during creation or editing [app/javascript/controllers/color_avatar_controller.js:1-10]().

Sources: [app/views/shared/_color_avatar.html.erb:1-10](), [app/javascript/controllers/color_avatar_controller.js:1-10]()

---

## 3. Merchants

Merchants represent the entities where transactions occur. The system distinguishes between user-defined merchants and those detected automatically.

### 3.1 Merchant Hierarchy
- **`Merchant`**: The base class for all merchant entities.
- **`FamilyMerchant`**: Custom merchants created by and visible only to a specific family [app/models/family_merchant.rb:1-1]().
- **`ProviderMerchant`**: Global merchants detected by bank connections or AI. These are "assigned" to families via transactions [app/controllers/family_merchants_controller.rb:9-9]().

### 3.2 Merchant Lifecycle & Management
The `FamilyMerchantsController` manages these entities:
- **Conversion**: If a user edits the name of a `ProviderMerchant`, it is converted into a `FamilyMerchant` for that family only via `convert_to_family_merchant_for` to preserve global data integrity [app/controllers/family_merchants_controller.rb:60-67]().
- **Merging**: `Merchant::Merger` allows combining multiple source merchants into a single target, reassigning associated transactions [app/controllers/family_merchants_controller.rb:114-145]().
- **Unlinking**: Deleting a `ProviderMerchant` from a family view calls `unlink_from_family` to remove it from the family's transactions without deleting the global record [app/controllers/family_merchants_controller.rb:91-94]().
- **Recently Unlinked**: The system tracks merchants unlinked within the last 30 days via `FamilyMerchantAssociation.recently_unlinked` [app/controllers/family_merchants_controller.rb:23-26]().

Sources: [app/controllers/family_merchants_controller.rb:1-169](), [app/models/family_merchant.rb:1-1](), [config/locales/views/merchants/en.yml:1-82]()

---

## 4. Automation & Intelligence

Sure leverages LLMs and Rules to automate categorization and merchant detection.

### 4.1 Merchant Enhancement Trigger
Users can manually trigger a batch enhancement for merchants missing metadata:
- **Trigger**: The `enhance` action in `FamilyMerchantsController` [app/controllers/family_merchants_controller.rb:101-112]().
- **Availability Check**: The enhancement button is only shown if `openai` is configured in the `Provider::Registry` [app/controllers/family_merchants_controller.rb:31-31]().
- **Background Processing**: The `EnhanceProviderMerchantsJob` handles the LLM interaction [app/controllers/family_merchants_controller.rb:110-110]().
- **Logo Generation**: Updating the `website_url` triggers `generate_logo_url_from_website!` to fetch branding. `FamilyMerchant` extracts the domain from the URL to construct a BrandFetch CDN URL [app/models/family_merchant.rb:25-33]().

Sources: [app/controllers/family_merchants_controller.rb:101-112](), [app/views/family_merchants/index.html.erb:107-121](), [app/models/family_merchant.rb:25-41]()

---

## 5. UI Components

### 5.1 Category Editor
The category form uses the `color-icon-picker` Stimulus controller to manage:
- **Color Picker**: A custom palette [app/views/categories/_form.html.erb:26-36]() with contrast validation and "auto-adjust" functionality [app/views/categories/_form.html.erb:43-46](). The `Category::COLORS` constant defines the default color options [app/models/category.rb:36-36]().
- **Icon Grid**: A searchable grid of Lucide icons retrieved via `Category.icon_codes` [app/views/categories/_form.html.erb:52-53]().
- **Parent Selection**: Allows assigning a parent category, which triggers color inheritance [app/views/categories/_form.html.erb:64-67]().

### 5.2 Merchant Management Interface
The merchant index provides a unified view of all entities affecting the family's data:
- **Family Merchants**: Custom entities scoped to the family [app/controllers/family_merchants_controller.rb:8-8]().
- **Provider Merchants**: Entities detected via sync or AI, showing their source [app/controllers/family_merchants_controller.rb:9-9]().
- **Merge Tool**: A dedicated interface for selecting a target merchant and multiple source merchants to consolidate data [app/controllers/family_merchants_controller.rb:114-145](), [app/views/family_merchants/index.html.erb:3-9]().

**Merchant Management Logic:**

```mermaid
graph TD
    subgraph "Controllers"
        FMC["FamilyMerchantsController (app/controllers/family_merchants_controller.rb)"]
    end
    subgraph "Models"
        M["Merchant (app/models/merchant.rb)"]
        FM["FamilyMerchant (app/models/family_merchant.rb)"]
        PM["ProviderMerchant (app/models/provider_merchant.rb)"]
        MM["Merchant::Merger (app/models/merchant/merger.rb)"]
        FMA["FamilyMerchantAssociation (app/models/family_merchant_association.rb)"]
    end
    subgraph "Views"
        FMI["family_merchants/index.html.erb"]
        FMF["family_merchants/_form.html.erb"]
    end

    FMC -- "queries" --> FMI
    FMC -- "updates via" --> FMF
    FMC -- "calls" --> MM
    FMC -- "unlinks via" --> PM
    FMC -- "checks" --> FMA
    PM -- "inherits" --> M
    FM -- "inherits" --> M
    FMI -- "renders" --> FM
    FMI -- "renders" --> PM
```
Sources: [app/controllers/family_merchants_controller.rb:1-169](), [app/views/categories/_form.html.erb:1-75](), [app/models/category.rb:36-36](), [app/views/family_merchants/index.html.erb:1-161]()

### 5.3 Custom Select & Dropdowns
The system uses a highly customized selection UI for categories and merchants to support searchability and visual badges.

- **`DS::CategorySelect`**: A specialized ViewComponent for selecting categories, which includes logic for recently used categories and hierarchical display [app/components/DS/category_select.rb:1-10]().
- **Stimulus Integration**: The `category-select-controller.js` manages the interactive behavior of the category dropdown [app/javascript/controllers/category_select_controller.js:1-5]().
- **Usage Tracking**: When a category is manually selected for a transaction, `record_category_usage!` is called to update `last_used_at`, which influences the "Recently Used" section of the picker [app/controllers/transaction_categories_controller.rb:12-12](), [app/models/category.rb:156-160]().

Sources: [app/components/DS/category_select.rb:1-10](), [app/javascript/controllers/category_select_controller.js:1-5](), [app/controllers/transaction_categories_controller.rb:1-69](), [app/models/category.rb:156-160]()

---

# Page: Recurring Transactions & Transfers

# Recurring Transactions & Transfers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/recurring_transactions_controller.rb](app/controllers/recurring_transactions_controller.rb)
- [app/controllers/transfer_matches_controller.rb](app/controllers/transfer_matches_controller.rb)
- [app/controllers/transfers_controller.rb](app/controllers/transfers_controller.rb)
- [app/models/account/syncer.rb](app/models/account/syncer.rb)
- [app/models/family/auto_transfer_matchable.rb](app/models/family/auto_transfer_matchable.rb)
- [app/models/recurring_transaction.rb](app/models/recurring_transaction.rb)
- [app/models/recurring_transaction/cleaner.rb](app/models/recurring_transaction/cleaner.rb)
- [app/models/recurring_transaction/identifier.rb](app/models/recurring_transaction/identifier.rb)
- [app/models/rule/action_executor/set_as_transfer_or_payment.rb](app/models/rule/action_executor/set_as_transfer_or_payment.rb)
- [app/models/rule/condition_filter/transaction_type.rb](app/models/rule/condition_filter/transaction_type.rb)
- [app/models/transaction/transferable.rb](app/models/transaction/transferable.rb)
- [app/models/transfer.rb](app/models/transfer.rb)
- [app/models/transfer/creator.rb](app/models/transfer/creator.rb)
- [app/views/api/v1/transfers/_transfer.json.jbuilder](app/views/api/v1/transfers/_transfer.json.jbuilder)
- [app/views/recurring_transactions/_projected_transaction.html.erb](app/views/recurring_transactions/_projected_transaction.html.erb)
- [app/views/recurring_transactions/index.html.erb](app/views/recurring_transactions/index.html.erb)
- [app/views/transfers/_form.html.erb](app/views/transfers/_form.html.erb)
- [app/views/transfers/show.html.erb](app/views/transfers/show.html.erb)
- [config/locales/models/transfer/en.yml](config/locales/models/transfer/en.yml)
- [config/locales/views/recurring_transactions/en.yml](config/locales/views/recurring_transactions/en.yml)
- [config/locales/views/transfers/en.yml](config/locales/views/transfers/en.yml)
- [db/migrate/20260326112218_add_account_id_to_recurring_transactions.rb](db/migrate/20260326112218_add_account_id_to_recurring_transactions.rb)
- [db/migrate/20260531153000_add_transfer_match_lookup_index_to_entries.rb](db/migrate/20260531153000_add_transfer_match_lookup_index_to_entries.rb)
- [db/migrate/20260607071000_tighten_transfer_match_lookup_index.rb](db/migrate/20260607071000_tighten_transfer_match_lookup_index.rb)
- [test/controllers/transfer_matches_controller_test.rb](test/controllers/transfer_matches_controller_test.rb)
- [test/controllers/transfers_controller_test.rb](test/controllers/transfers_controller_test.rb)
- [test/fixtures/recurring_transactions.yml](test/fixtures/recurring_transactions.yml)
- [test/models/account/syncer_test.rb](test/models/account/syncer_test.rb)
- [test/models/family/auto_transfer_matchable_test.rb](test/models/family/auto_transfer_matchable_test.rb)
- [test/models/recurring_transaction/identifier_test.rb](test/models/recurring_transaction/identifier_test.rb)
- [test/models/recurring_transaction_test.rb](test/models/recurring_transaction_test.rb)
- [test/models/transfer/creator_test.rb](test/models/transfer/creator_test.rb)
- [test/models/transfer_test.rb](test/models/transfer_test.rb)
- [test/support/entries_test_helper.rb](test/support/entries_test_helper.rb)

</details>



The Sure platform includes sophisticated systems for managing the flow of money between accounts and identifying regular financial commitments. This involves two primary subsystems: **Transfer Matching**, which links disparate inflow and outflow entries into a single logical `Transfer` entity, and **Recurring Transaction Identification**, which uses historical data to project future cash flow requirements.

## Recurring Transaction Identification

The recurring transaction system analyzes a family's history to detect patterns in spending and income. It identifies transactions that occur with regularity (e.g., subscriptions, rent, utility bills, or paychecks) and projects their next expected dates.

### Pattern Detection Logic
The `RecurringTransaction::Identifier` class is responsible for scanning the last 3 months of transaction data to find recurring patterns [app/models/recurring_transaction/identifier.rb:10-12]().

1.  **Grouping**: Transactions are grouped by either `merchant_id` (if present) or `name`, combined with the rounded amount, currency, and `account_id` [app/models/recurring_transaction/identifier.rb:27-34]().
2.  **Exclusions**: The system explicitly skips transfer-kind transactions during auto-detection to avoid incoherent patterns; recurring transfers are tracked on a different shape (RecurringTransaction with `destination_account_id`) [app/models/recurring_transaction/identifier.rb:13-22]().
3.  **Frequency Requirements**: A pattern must have at least 3 occurrences to be considered recurring [app/models/recurring_transaction/identifier.rb:39]().
4.  **Recency**: The most recent occurrence must be within the last 45 days to ensure the commitment is still active [app/models/recurring_transaction/identifier.rb:41-43]().
5.  **Temporal Clustering**: The system checks if the transactions occur on similar days of the month using a standard deviation check (`days_cluster_together?`) [app/models/recurring_transaction/identifier.rb:45-49]().

### Data Entity Flow: Detection to Projection
Once a pattern is identified, it is persisted as a `RecurringTransaction` record. This record tracks the `expected_day_of_month` and calculates the `next_expected_date` [app/models/recurring_transaction/identifier.rb:120-126]().

**Recurring Transaction Entity Relationship**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Monthly Netflix Subscription"]
        B["Bi-weekly Paycheck"]
    end

    subgraph "CodeEntitySpace"
        C["RecurringTransaction (Model)"]
        D["Merchant (Model)"]
        E["Family (Model)"]
        F["Transaction (Model)"]
        G["RecurringTransaction::Identifier (Class)"]
        H["IdentifyRecurringTransactionsJob (Worker)"]
    end

    A --> G
    B --> G
    H --> G
    G --> C
    C -->|"belongs_to"| E
    C -->|"belongs_to"| D
    C -.->|"projects"| I["next_expected_date (Attribute)"]
```
Sources: [app/models/recurring_transaction/identifier.rb:1-73](), [app/models/recurring_transaction.rb:1-14](), [app/models/recurring_transaction.rb:89-92]()

### Manual vs. Auto-Detected
Users can create "manual" recurring transactions from existing transactions via `RecurringTransaction.create_from_transaction` [app/models/recurring_transaction.rb:143-182]().
*   **Variance Tracking**: For manual transactions, the system calculates variance (`expected_amount_min`, `expected_amount_max`, and `expected_amount_avg`) based on the last 6 months of matching entries to account for variable bills [app/models/recurring_transaction.rb:148-172]().
*   **Manual Transfers**: Users can mark an existing `Transfer` as recurring via `TransfersController#mark_as_recurring` [app/controllers/transfers_controller.rb:119-176](), which invokes `RecurringTransaction.create_from_transfer` to populate both `account_id` and `destination_account_id` [app/models/recurring_transaction.rb:107-139]().
*   **UI Feedback**: The UI distinguishes manual entries with a badge and provides a projected transactions view [app/views/recurring_transactions/index.html.erb:125-130]().

## Transfer Matching System

Transfers in Sure are links between two existing `Transaction` records (one inflow and one outflow). This maintains the integrity of account balances while allowing the UI to present the movement as a single event.

### The Transfer Model
The `Transfer` model joins an `inflow_transaction` and an `outflow_transaction` [app/models/transfer.rb:2-3]().
*   **Validation**: It ensures the source and destination accounts are different, have opposite amounts, and belong to the same family [app/models/transfer.rb:14-17]().
*   **Date Window**: By default, transactions must be within 4 days of each other to be linked as a transfer, though this window extends to 30 days once confirmed [app/models/transfer.rb:173-176]().
*   **Fees**: Transfers can track both source and destination fees using `fee_transactions` [app/models/transfer.rb:5](). Source fees are derived from transactions on the `from_account` and destination fees from the `to_account` [app/models/transfer.rb:51-57]().

### Auto-Transfer Detection
The `Family::AutoTransferMatchable` module provides the logic for automatically linking transactions that look like transfers. This logic is triggered after an account sync via `Account::Syncer#perform_post_sync` [app/models/account/syncer.rb:15-17]().

**Matching Algorithm Flow**
```mermaid
sequenceDiagram
    participant F as "Family::AutoTransferMatchable"
    participant DB as "PostgreSQL (entries table)"
    participant T as "Transfer (Model)"

    F->>DB: Query "transfer_match_candidates"
    Note over DB: Joins entries on date window (+/- 4 days)<br/>and opposite amounts or exchange tolerance
    DB-->>F: Return potential pairs (inflow_id, outflow_id)
    loop Each Match
        F->>F: Check "used_transaction_ids" (avoid double matching)
        F->>T: "find_or_create_transfer!" (inflow/outflow pair)
        F->>F: Update Transaction "kind"
        Note right of F: inflow: "funds_movement"<br/>outflow: based on destination account type
    end
```
Sources: [app/models/family/auto_transfer_matchable.rb:1-47](), [app/models/family/auto_transfer_matchable.rb:88-108](), [app/models/account/syncer.rb:15-17]()

### Transaction "Kinds" in Transfers
When a transfer is created (either via `Transfer::Creator` or auto-matching), the system updates the `kind` attribute on the underlying `Transaction` records. The `kind` of the outflow is determined by the **destination** (inflow) account type [app/models/transfer.rb:19-32]().

| Destination Account Type | Outflow Transaction Kind | Purpose |
| :--- | :--- | :--- |
| **Investment / Crypto** | `investment_contribution` | Tracks capital infusion into portfolios [app/models/transfer.rb:25-26]() |
| **Credit Card / Liability**| `cc_payment` | Tracks credit card or liability payments [app/models/transfer.rb:23-24]() |
| **Loan** | `loan_payment` | Tracks loan principal/interest payments [app/models/transfer.rb:21-22]() |
| **Depository / Others** | `funds_movement` | Neutral movement between cash accounts [app/models/transfer.rb:30]() |

Sources: [app/models/transfer.rb:19-33](), [app/models/family/auto_transfer_matchable.rb:54-70]()

## Multi-Currency Support
The transfer system supports cross-currency movements. In the manual creation flow, `Transfer::Creator` accepts an `exchange_rate` or fetches one from `ExchangeRate` to calculate the converted inflow amount [app/models/transfer/creator.rb:131-138]().

The UI provides an exchange rate tool in the transfer form [app/views/transfers/_form.html.erb:70-79](). If a custom rate is not provided, the system attempts to fetch the rate for the specific date via the `exchange_rate` logic in the controller [app/controllers/transfers_controller.rb:60-74]().

## Implementation Details

### Key Classes & Controllers
*   **`TransfersController`**: Handles CRUD for transfers, including the `mark_as_recurring` action [app/controllers/transfers_controller.rb:1-177]().
*   **`Transfer::Creator`**: Service object for orchestrating the creation of a transfer, its underlying transactions, and any associated fees [app/models/transfer/creator.rb:1-47]().
*   **`RecurringTransaction::Identifier`**: Logic for scanning family history to find repeating transactions [app/models/recurring_transaction/identifier.rb:1-10]().
*   **`RecurringTransaction::Cleaner`**: Responsible for marking recurring transactions as `inactive` if they stop occurring [app/models/recurring_transaction/cleaner.rb:1-10]().
*   **`Family::AutoTransferMatchable`**: Module containing the `auto_match_transfers!` method for automatic transfer detection [app/models/family/auto_transfer_matchable.rb:28-80]().

### UI & Forms
The transfer show page (`app/views/transfers/show.html.erb`) displays a detailed breakdown of the movement, including source/destination accounts, dates, and fees [app/views/transfers/show.html.erb:21-81](). Users can mark transfers as recurring directly from this view if they have sufficient permissions [app/views/transfers/show.html.erb:105-120]().

**UI to Code Mapping: Transfer Management**
```mermaid
graph LR
    subgraph "UIComponent"
        UI_A["New Transfer Form"]
        UI_B["Transfer Show Drawer"]
        UI_C["Mark Recurring Button"]
        UI_D["Delete Transfer Button"]
    end

    subgraph "CodeEntity"
        C_A["app/views/transfers/_form.html.erb"]
        C_B["app/views/transfers/show.html.erb"]
        C_C["transfers_controller#mark_as_recurring"]
        C_D["transfers_controller#destroy"]
        C_E["Transfer::Creator#create"]
        C_F["Transfer#destroy!"]
    end

    UI_A --> C_A
    UI_B --> C_B
    UI_C --> C_C
    UI_D --> C_D
    C_A --> C_E
    C_D --> C_F
```
Sources: [app/views/transfers/show.html.erb:1-140](), [app/controllers/transfers_controller.rb:1-177](), [app/models/transfer.rb:105-119]()

---

# Page: Goals & Savings Pledges

# Goals & Savings Pledges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/goals_controller.rb](app/controllers/goals_controller.rb)
- [app/models/goal.rb](app/models/goal.rb)
- [app/models/goal_account.rb](app/models/goal_account.rb)
- [app/views/goals/_form.html.erb](app/views/goals/_form.html.erb)
- [app/views/goals/new.html.erb](app/views/goals/new.html.erb)
- [app/views/goals/show.html.erb](app/views/goals/show.html.erb)
- [config/locales/models/goal/en.yml](config/locales/models/goal/en.yml)
- [config/locales/models/goal/fr.yml](config/locales/models/goal/fr.yml)
- [config/locales/models/goal_account/en.yml](config/locales/models/goal_account/en.yml)
- [config/locales/models/goal_account/fr.yml](config/locales/models/goal_account/fr.yml)
- [config/locales/views/goals/en.yml](config/locales/views/goals/en.yml)
- [config/locales/views/goals/fr.yml](config/locales/views/goals/fr.yml)
- [db/migrate/20260824120000_add_lifecycle_to_goals.rb](db/migrate/20260824120000_add_lifecycle_to_goals.rb)
- [test/controllers/goals_controller_test.rb](test/controllers/goals_controller_test.rb)
- [test/fixtures/goal_accounts.yml](test/fixtures/goal_accounts.yml)
- [test/models/assistant/function/create_goal_test.rb](test/models/assistant/function/create_goal_test.rb)
- [test/models/goal_account_test.rb](test/models/goal_account_test.rb)
- [test/models/goal_test.rb](test/models/goal_test.rb)

</details>



The Goals and Savings Pledges system allows users to define specific financial targets, track progress by linking depository or investment accounts, and commit to future savings through a transfer-based pledge mechanism.

> [!IMPORTANT]
> This feature is currently preview-gated and requires `preview_features_enabled` to be active within the application configuration [app/controllers/goals_controller.rb:2]().

## System Overview

The system bridges the gap between static account balances and future financial aspirations. It consists of two primary components:
1.  **Goals**: Defined financial targets with a specific amount, currency, and optional deadline [app/models/goal.rb:31-33]().
2.  **Savings Pledges**: A mechanism for users to "pledge" specific transfers or manual savings toward a goal, which are reconciled against incoming transactions or balance updates [app/models/goal.rb:26-29]().

### Code-to-Entity Mapping: Goal Creation & Management

The following diagram illustrates how natural language concepts map to the underlying Ruby classes and database structures.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Goal["'I want to save $10k for a house'"]
        NL_Link["'Use my Savings Account for this'"]
        NL_Pledge["'I'll save $500 every month'"]
        NL_Earmark["'Only use $2k of this account for the goal'"]
    end

    subgraph "Code_Entity_Space"
        GoalModel["Goal (app/models/goal.rb)"]
        AccountModel["Account (app/models/account.rb)"]
        GoalAccount["GoalAccount (app/models/goal_account.rb)"]
        GoalPledge["GoalPledge (app/models/goal_pledge.rb)"]
    end

    NL_Goal --> GoalModel
    NL_Link --> GoalAccount
    NL_Earmark --> GoalAccount
    GoalAccount -- "has_many / through" --> GoalModel
    GoalAccount -- "belongs_to" --> AccountModel
    NL_Pledge --> GoalPledge
    GoalPledge -- "belongs_to" --> GoalModel
```
**Sources:** [app/models/goal.rb:20-26](), [app/models/goal_account.rb:1-3]()

## Implementation Details

### Goal State Machine
Goals use the `AASM` gem to manage a lifecycle that dictates UI visibility and tracking logic [app/models/goal.rb:2]().
*   **Active**: The initial state where progress is tracked. Displayed first in the UI [app/models/goal.rb:111]().
*   **Paused**: Suspends active tracking; a paused goal keeps its reservation in the shared pool but is sorted after active goals [app/models/goal.rb:80](), [app/models/goal.rb:111]().
*   **Completed**: Target reached. Reaching a goal releases its earmark so it no longer competes with siblings on the same account [app/models/goal.rb:75-77]().
*   **Archived**: Hidden from the main grid and releases its money reservation [app/models/goal.rb:88]().
*   **Deletion**: Goals can be destroyed from any state, which cascades to `goal_accounts` and `goal_pledges` [app/controllers/goals_controller.rb:138-141]().

### Backing & Earmarks
Goals are funded by one or more `linked_accounts` [app/models/goal.rb:25](). Only `Depository` and `Investment` account types are fundable [app/models/goal.rb:72]().

*   **Earmarking**: Users can specify an `allocated_amount` on a `GoalAccount`. If `nil`, the system dedicates the **whole account balance** to the goal [app/models/goal_account.rb:12-19]().
*   **Shared Pool Math**: To prevent double-counting balances when multiple goals link to the same account, the system uses `Goal.pooled_allocations_for` to calculate the shared-pool math in a single query [app/models/goal.rb:119-128]().
*   **Exclusivity Invariant**: A `GoalAccount` validates that a "whole account" link is exclusive; two goals cannot both claim 100% of the same active account [app/models/goal_account.rb:38-61]().
*   **Investment Basis**: For investment accounts, the goal defaults to a `contributions` basis, tracking net capital flows rather than volatile market value [app/models/goal.rb:36](), [test/models/goal_test.rb:150-157]().

### Savings Pledges (GoalPledge)
A `GoalPledge` represents a commitment to move money. Pledges are "open" until they expire or are matched [app/models/goal.rb:27-29]().

| Feature | Implementation |
| :--- | :--- |
| **Matching** | Pledges are reconciled against incoming `Transaction` entries or `Valuation` updates. |
| **Expiry** | `open_pledges` are filtered by `expires_at >= Time.current` [app/models/goal.rb:28](). |
| **Cleanup** | `SweepExpiredGoalPledgesJob` handles the removal of stale commitments. |

**Sources:** [app/models/goal.rb:26-29](), [app/models/goal_account.rb:10-19](), [app/models/goal_account.rb:38-61]()

## Progress & Projection Logic

The system calculates progress based on the `current_balance` relative to the `target_amount` [app/models/goal.rb:32]().

*   **Status Ranks**: Active goals are ranked by status to prioritize what needs attention [app/models/goal.rb:107]():
    1.  `behind` / `depleted`: Needs immediate attention.
    2.  `on_track`: Proceeding as planned.
    3.  `no_target_date`: Open-ended goals.
    4.  `funded`: Target met but not yet "completed".
*   **Currency Locking**: Once a goal is linked to accounts, its currency is locked to prevent data inconsistency [app/models/goal.rb:42](), [config/locales/models/goal/en.yml:27-28]().

### Reconciliation Flow

This diagram shows how a balance update triggers pledge matching.

```mermaid
sequenceDiagram
    participant U as "User/Sync"
    participant RM as "Account::ReconciliationManager"
    participant GP as "GoalPledge::Reconciler"
    participant P as "GoalPledge"
    
    U->>RM: "reconcile_balance(balance, date)"
    RM->>GP: "run(valuation, delta)"
    GP->>P: "find open pledges for account"
    alt is match
        P->>P: "status = 'matched'"
        Note right of P: "Earmark confirmed"
    end
    RM-->>U: "Success"
```
**Sources:** [app/models/goal.rb:27-29](), [app/controllers/goals_controller.rb:30](), [app/models/goal_account.rb:10-11]()

## Visualization & UI Components

### Goal Grid & Filtering
The `GoalsController#index` prepares goals for a filtered grid view [app/controllers/goals_controller.rb:10-33]().
*   **State Filters**: Users can filter by `all`, `active`, `paused`, `completed`, or `archived` [app/controllers/goals_controller.rb:8]().
*   **KPIs**: The dashboard displays "Contributed last 30d", "Needs this month", and "Goals on track" [config/locales/views/goals/en.yml:16-43]().

### UI Components
*   **Progress Ring**: Renders the `current_balance` vs `target_amount` [app/views/goals/show.html.erb:124]().
*   **Lifecycle Panel**: Displays the projection or catch-up delta [app/views/goals/show.html.erb:149]().
*   **Goal Form**: Handles kind selection (`one_off` vs `maintained`), color/icon picking, and account linking with earmark amounts [app/views/goals/_form.html.erb:7-111]().
*   **Status Callouts**: Dynamic banners for `depleted` reserves or `behind` pace goals [config/locales/views/goals/en.yml:122-127]().

**Sources:** [app/controllers/goals_controller.rb:10-33](), [app/views/goals/show.html.erb:122-150](), [app/views/goals/_form.html.erb:25-37](), [config/locales/views/goals/en.yml:122-127]()

---

# Page: Financial Insights

# Financial Insights

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/insights_controller.rb](app/controllers/insights_controller.rb)
- [app/helpers/insights_helper.rb](app/helpers/insights_helper.rb)
- [app/jobs/generate_insights_job.rb](app/jobs/generate_insights_job.rb)
- [app/models/insight.rb](app/models/insight.rb)
- [app/models/insight/generator_registry.rb](app/models/insight/generator_registry.rb)
- [app/models/insight/generators/maintained_goal_depleted_generator.rb](app/models/insight/generators/maintained_goal_depleted_generator.rb)
- [app/views/insights/_insight_card.html.erb](app/views/insights/_insight_card.html.erb)
- [app/views/insights/acknowledge.turbo_stream.erb](app/views/insights/acknowledge.turbo_stream.erb)
- [app/views/insights/unacknowledge.turbo_stream.erb](app/views/insights/unacknowledge.turbo_stream.erb)
- [app/views/layouts/shared/_notification_tray.html.erb](app/views/layouts/shared/_notification_tray.html.erb)
- [app/views/pages/dashboard/_insights_feed.html.erb](app/views/pages/dashboard/_insights_feed.html.erb)
- [config/locales/views/insights/en.yml](config/locales/views/insights/en.yml)
- [config/locales/views/insights/fr.yml](config/locales/views/insights/fr.yml)
- [config/locales/views/insights/pl.yml](config/locales/views/insights/pl.yml)
- [config/locales/views/insights/tr.yml](config/locales/views/insights/tr.yml)
- [test/controllers/insights_controller_test.rb](test/controllers/insights_controller_test.rb)
- [test/helpers/insights_helper_test.rb](test/helpers/insights_helper_test.rb)
- [test/jobs/generate_insights_job_test.rb](test/jobs/generate_insights_job_test.rb)
- [test/models/insight/generators/maintained_goal_depleted_generator_test.rb](test/models/insight/generators/maintained_goal_depleted_generator_test.rb)

</details>



The Financial Insights system in Sure provides automated, AI-driven analysis of a family's financial health. It leverages Large Language Models (LLMs) to transform raw transaction and balance data into actionable prose, surfacing anomalies, milestones, and optimization opportunities directly on the user's dashboard.

## System Architecture

The insights system is built on a "Generator" pattern that separates data extraction from linguistic synthesis. The process flows from background job triggers to specific analytical engines, finally passing through an LLM layer to produce human-readable content.

### Data Flow Overview

The following diagram illustrates the lifecycle of an insight from data analysis to UI rendering:

**Insight Generation and Delivery Pipeline**
```mermaid
graph TD
    subgraph "Scheduling Layer"
        Cron["Sidekiq Scheduler"]
        GJob["GenerateInsightsJob"]
    end

    subgraph "Analytical Layer (Insight::Generator)"
        Registry["Insight::GeneratorRegistry"]
        SA["SpendingAnomalyGenerator"]
        BG["BudgetGenerator"]
        CW["CashFlowWarningGenerator"]
        IC["IdleCashGenerator"]
        NM["NetWorthMilestoneGenerator"]
        SR["SavingsRateGenerator"]
        SAU["SubscriptionAuditGenerator"]
        MG["MaintainedGoalDepletedGenerator"]
    end

    subgraph "Prose Layer"
        BW["Insight::BodyWriter"]
        LLM["LLM Provider (OpenAI/Anthropic)"]
    end

    subgraph "Persistence & UI"
        DB[("Insight Model")]
        ICont["InsightsController"]
        Feed["_insights_feed.html.erb"]
        Turbo["Turbo::Streams Broadcast"]
    end

    Cron -- "nightly" --> GJob
    GJob -- "fan_out" --> GJob
    GJob -- "generate_all" --> Registry
    Registry --> SA & BG & CW & IC & NM & SR & SAU & MG
    SA & BG & CW & IC & NM & SR & SAU & MG -- "GeneratedInsight Struct" --> BW
    BW -- "Prompt" --> LLM
    LLM -- "Prose" --> BW
    BW -- "upsert_insights" --> DB
    DB --> ICont
    ICont --> Feed
    GJob -- "broadcast_feed" --> Turbo
```
**Sources:** [app/jobs/generate_insights_job.rb:1-13](), [app/jobs/generate_insights_job.rb:22-28](), [app/jobs/generate_insights_job.rb:40-47](), [app/models/insight.rb:1-4]()

## Insight Generators

All insights are managed via the `Insight::GeneratorRegistry` [app/models/insight/generator_registry.rb](). Each generator is responsible for querying the database to determine if a specific financial condition is met. The system currently includes several built-in generators.

### Built-in Generators

| Generator | Responsibility | Type Key |
| :--- | :--- | :--- |
| **Spending Anomaly** | Detects spikes in category spending vs historical medians. | `spending_anomaly` |
| **Budget** | Analyzes categories at risk or on track. | `budget_at_risk`, `budget_on_track` |
| **Cash Flow Warning** | Identifies upcoming liquidity issues based on recurring entries. | `cash_flow_warning` |
| **Idle Cash** | Signals high balances in low-yield accounts. | `idle_cash` |
| **Net Worth Milestone** | Celebrates reaching round-number thresholds. | `net_worth_milestone` |
| **Savings Rate Change** | Tracks shifts in monthly savings percentages. | `savings_rate_change` |
| **Subscription Audit** | Identifies missing recurring transactions (possible cancellations). | `subscription_audit` |
| **Maintained Goal** | Detects when a reserve goal drops below its target level. | `maintained_goal_depleted` |

**Sources:** [app/models/insight.rb:20-30](), [app/helpers/insights_helper.rb:2-14](), [app/models/insight/generators/maintained_goal_depleted_generator.rb:1-5]()

## LLM Prose Layer (`Insight::BodyWriter`)

Once a generator identifies a noteworthy event, it passes a `GeneratedInsight` struct to the `Insight::BodyWriter` [app/jobs/generate_insights_job.rb:87-89](). This layer interfaces with the configured LLM provider to generate a concise, helpful body text.

### Logic and Metadata
Insights store rich metadata to support the UI, including:
* **Sentiment:** Determined by `insight_sentiment` (e.g., `:positive`, `:warning`, `:negative`, or `:neutral`) based on metadata like `direction` or `negative` flags [app/helpers/insights_helper.rb:149-162]().
* **Key Figures:** Specific numbers extracted from the `facts` JSON column to be highlighted in the UI (e.g., "$5,000.00" or "62% of budget") [app/helpers/insights_helper.rb:56-85]().
* **Action Links:** Dynamic links that resolve to the relevant account, category, or budget page based on the `metadata` [app/helpers/insights_helper.rb:91-121]().

**Sources:** [app/helpers/insights_helper.rb:56-121](), [test/helpers/insights_helper_test.rb:4-54]()

## User Interface & Feed

Insights are delivered via a dedicated feed and a dashboard widget. The system supports real-time updates and user interactions via Hotwire/Turbo.

### Dashboard Widget
The dashboard includes an `insights-feed` [app/views/pages/dashboard/_insights_feed.html.erb:12](). This section is visible if there are insights to display. The widget layout uses an inset well with uppercase headers and tinted icon circles [app/views/pages/dashboard/_insights_feed.html.erb:13-51]().

### Insights Feed UI
The `InsightsController` manages the feed lifecycle. Viewing the index page marks all active insights for the current family as `read` [app/controllers/insights_controller.rb:13-15]().

**Key UI Features:**
* **Acknowledge/Unacknowledge:** Users can "acknowledge" insights to remove them from the active feed, which sets the status to `dismissed` [app/models/insight.rb:58-60](). They can also "unacknowledge" them to restore them to the feed as `read` [app/models/insight.rb:68-72]().
* **Turbo Stream Updates:** Acknowledging an insight triggers a Turbo Stream response that re-renders the feed and announces the dismissal to screen readers via the `aria-announcer` [app/controllers/insights_controller.rb:18-31](), [test/controllers/insights_controller_test.rb:68-75]().
* **Privacy Mode:** The `insight_privacy_text` helper uses the `INSIGHT_NUMERIC_FRAGMENT` regex to wrap currency amounts and percentages in a `.privacy-sensitive` CSS span to allow blurring [app/helpers/insights_helper.rb:25-42]().

### Insight Interaction Flow
```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant InsightsController
    participant Insight (Model)
    participant DB (PostgreSQL)

    User->>Browser: Clicks "Check" icon (Acknowledge)
    Browser->>InsightsController: PATCH /insights/:id/acknowledge
    InsightsController->>Insight (Model): acknowledge!
    Insight (Model)->>DB: UPDATE insights SET status = 'dismissed', dismissed_at = NOW()
    DB-->>Insight (Model): OK
    InsightsController->>InsightsController: load_widget_feed
    InsightsController-->>Browser: turbo_stream.replace("insights-feed")
    Browser->>User: Feed refreshes (Turbo Stream)
```
**Sources:** [app/controllers/insights_controller.rb:18-31](), [app/models/insight.rb:58-60](), [app/views/pages/dashboard/_insights_feed.html.erb:80-90]()

## Technical Implementation Detail

### Background Job Fan-out
The `GenerateInsightsJob` first runs without arguments to "fan out" one job per family that has `preview_features_enabled` [app/jobs/generate_insights_job.rb:22-28](). This ensures isolation and prevents one large family from delaying insights for others.

### Deduplication and Expiry
The system uses a `dedup_key` (e.g., `idle_cash:account_id:YYYY-MM`) to prevent duplicate insights [app/jobs/generate_insights_job.rb:92-94]().
* **Material Change:** If numbers change materially, the prose is rewritten and the insight is resurfaced [app/jobs/generate_insights_job.rb:109-125]().
* **Stale Insights:** If a condition is no longer met, the insight is marked as `expired` [app/jobs/generate_insights_job.rb:78-84]().

**Sources:** [app/jobs/generate_insights_job.rb:78-147](), [app/models/insight.rb:43-44]()

---

# Page: Provider Synchronization

# Provider Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/concerns/auto_sync.rb](app/controllers/concerns/auto_sync.rb)
- [app/controllers/plaid_items_controller.rb](app/controllers/plaid_items_controller.rb)
- [app/controllers/webhooks_controller.rb](app/controllers/webhooks_controller.rb)
- [app/javascript/controllers/plaid_controller.js](app/javascript/controllers/plaid_controller.js)
- [app/jobs/application_job.rb](app/jobs/application_job.rb)
- [app/jobs/identify_recurring_transactions_job.rb](app/jobs/identify_recurring_transactions_job.rb)
- [app/models/coinbase_item.rb](app/models/coinbase_item.rb)
- [app/models/coinstats_item.rb](app/models/coinstats_item.rb)
- [app/models/concerns/syncable.rb](app/models/concerns/syncable.rb)
- [app/models/enable_banking_item.rb](app/models/enable_banking_item.rb)
- [app/models/family/plaid_connectable.rb](app/models/family/plaid_connectable.rb)
- [app/models/family/syncer.rb](app/models/family/syncer.rb)
- [app/models/indexa_capital_item.rb](app/models/indexa_capital_item.rb)
- [app/models/lunchflow_item.rb](app/models/lunchflow_item.rb)
- [app/models/mercury_item.rb](app/models/mercury_item.rb)
- [app/models/plaid_item.rb](app/models/plaid_item.rb)
- [app/models/plaid_item/webhook_processor.rb](app/models/plaid_item/webhook_processor.rb)
- [app/models/provider/plaid.rb](app/models/provider/plaid.rb)
- [app/models/provider/plaid_sandbox.rb](app/models/provider/plaid_sandbox.rb)
- [app/models/sync.rb](app/models/sync.rb)
- [config/locales/views/plaid_items/en.yml](config/locales/views/plaid_items/en.yml)
- [db/migrate/20250518181619_add_auto_sync_preference_to_family.rb](db/migrate/20250518181619_add_auto_sync_preference_to_family.rb)
- [test/controllers/concerns/auto_sync_test.rb](test/controllers/concerns/auto_sync_test.rb)
- [test/controllers/plaid_items_controller_test.rb](test/controllers/plaid_items_controller_test.rb)
- [test/interfaces/syncable_interface_test.rb](test/interfaces/syncable_interface_test.rb)
- [test/jobs/application_job_test.rb](test/jobs/application_job_test.rb)
- [test/jobs/destroy_job_test.rb](test/jobs/destroy_job_test.rb)
- [test/jobs/identify_recurring_transactions_job_test.rb](test/jobs/identify_recurring_transactions_job_test.rb)
- [test/models/family/syncer_test.rb](test/models/family/syncer_test.rb)
- [test/models/lunchflow_item_test.rb](test/models/lunchflow_item_test.rb)
- [test/models/plaid_item_test.rb](test/models/plaid_item_test.rb)
- [test/models/sync_test.rb](test/models/sync_test.rb)

</details>



## Purpose and Scope

This document explains the provider synchronization system, which enables automatic data fetching from external financial institutions. The system supports multiple providers (Plaid, SimpleFIN, Coinbase, SnapTrade, Mercury, Binance, Up Bank, Questrade, Wise, Trading212, Redbark, etc.) through a unified architecture that connects domain-level `Account` records to external provider accounts.

For details on the `Sync` state machine and hierarchical sync orchestration, see [Sync Architecture & State Machine](#6.1). For provider-specific integration details, see [Supported Provider Integrations](#6.2). For market data and exchange rate providers, see [Market Data & Exchange Rates](#6.3).

This page covers:
- The polymorphic `AccountProvider` join table system
- The sync orchestration flow from Family → Item → Account
- The data processing pipeline (Importer → Processor)
- Configuration and status monitoring of sync providers

---

## AccountProvider Architecture

The system uses a polymorphic join table to link domain `Account` records to provider-specific account records. This allows a single account to sync data from multiple providers (e.g., transactions from Plaid + holdings from SnapTrade).

### Code Entity Mapping: Account to Providers

```mermaid
graph TD
    Account["Account<br/>(Domain Model)"]
    AccountProvider["AccountProvider<br/>(Polymorphic Join)"]
    
    PlaidAccount["PlaidAccount"]
    SimplefinAccount["SimplefinAccount"]
    CoinbaseAccount["CoinbaseAccount"]
    SnaptradeAccount["SnaptradeAccount"]
    MercuryAccount["MercuryAccount"]
    LunchflowAccount["LunchflowAccount"]
    EnableBankingAccount["EnableBankingAccount"]
    IndexaCapitalAccount["IndexaCapitalAccount"]
    AkahuAccount["AkahuAccount"]
    BrexAccount["BrexAccount"]
    KrakenAccount["KrakenAccount"]
    IbkrAccount["IbkrAccount"]
    SophtronAccount["SophtronAccount"]
    UpBankAccount["Up::Account"]
    WiseAccount["Wise::Account"]
    RedbarkAccount["Redbark::Account"]
    
    Account -->|has_many| AccountProvider
    AccountProvider -->|belongs_to| PlaidAccount
    AccountProvider -->|belongs_to| SimplefinAccount
    AccountProvider -->|belongs_to| CoinbaseAccount
    AccountProvider -->|belongs_to| SnaptradeAccount
    AccountProvider -->|belongs_to| MercuryAccount
    AccountProvider -->|belongs_to| LunchflowAccount
    AccountProvider -->|belongs_to| EnableBankingAccount
    AccountProvider -->|belongs_to| IndexaCapitalAccount
    AccountProvider -->|belongs_to| AkahuAccount
    AccountProvider -->|belongs_to| BrexAccount
    AccountProvider -->|belongs_to| KrakenAccount
    AccountProvider -->|belongs_to| IbkrAccount
    AccountProvider -->|belongs_to| SophtronAccount
    AccountProvider -->|belongs_to| UpBankAccount
    AccountProvider -->|belongs_to| RedbarkAccount
```

**Key Implementation Details:**

- **Item Models**: Each provider has a corresponding "Item" model (e.g., `PlaidItem`, `LunchflowItem`) that stores credentials and orchestrates syncs [app/models/plaid_item.rb:1-2](), [app/models/lunchflow_item.rb:1-2]().
- **Data Persistence**: Provider items store cached raw API responses in `raw_payload` columns to facilitate re-processing without re-fetching [app/models/plaid_item.rb:97-105](), [app/models/lunchflow_item.rb:89-95]().
- **Encryption**: Sensitive credentials like `access_token` or `api_key` are protected via `Active Record Encryption` [app/models/plaid_item.rb:7-12](), [app/models/lunchflow_item.rb:8-13]().
- **Syncable Concern**: The `Syncable` concern provides the interface for scheduling background jobs via `sync_later` [app/models/concerns/syncable.rb:53-79]().

**Sources:** [app/models/concerns/syncable.rb:1-5](), [app/models/plaid_item.rb:1-12](), [app/models/lunchflow_item.rb:1-13]()

---

## Provider Item and Account Hierarchy

Each provider follows a hierarchy: **Item** (the connection/credential container) → **Provider Accounts** (individual account metadata).

### Hierarchy Diagram: Provider to Domain

```mermaid
graph TB
    subgraph "Credential Layer (Items)"
        PlaidItem["PlaidItem<br/>access_token"]
        LunchflowItem["LunchflowItem<br/>api_key"]
        UpProvider["Provider::Up<br/>access_token"]
    end
    
    subgraph "Provider Account Layer"
        PA1["PlaidAccount<br/>plaid_id"]
        LFA1["LunchflowAccount<br/>id"]
        UA1["Up::Account<br/>id"]
    end
    
    subgraph "Domain Layer"
        Acc1["Account<br/>name: 'Chase Checking'"]
        Acc2["Account<br/>name: 'Lunchflow Savings'"]
        Acc3["Account<br/>name: 'Up Saver'"]
    end
    
    PlaidItem --> PA1
    LunchflowItem --> LFA1
    UpProvider -->|get_accounts| UA1
    
    PA1 -.->|via AccountProvider| Acc1
    LFA1 -.->|via AccountProvider| Acc2
    UA1 -.->|via AccountProvider| Acc3
```

**Provider Item Responsibilities:**
- **Credential Storage**: Encrypts and stores API keys or tokens [app/models/plaid_item.rb:7-12](), [app/models/lunchflow_item.rb:8-13]().
- **Sync Orchestration**: Triggers syncs for all child accounts via `schedule_account_syncs` [app/models/plaid_item.rb:86-94](), [app/models/lunchflow_item.rb:66-87]().
- **Connection Lifecycle**: Manages statuses like `requires_update` if credentials expire or items are not found [app/models/plaid_item.rb:4-5](), [app/models/lunchflow_item.rb:6]().

**Sources:** [app/models/plaid_item.rb:1-95](), [app/models/lunchflow_item.rb:1-100](), [app/models/provider/up.rb:14-21]()

---

## Synchronization Flow

Synchronization follows a hierarchical pattern: **Family** → **Item** → **Account**. Each level creates child `Sync` records that report completion back to their parent.

### Sync Orchestration Hierarchy

```mermaid
graph TB
    FamilySync["Sync (Family)<br/>status: pending"]
    
    subgraph "Item Level"
        PlaidItemSync["Sync (PlaidItem)<br/>parent_id: FamilySync"]
    end
    
    subgraph "Account Level"
        Acc1Sync["Sync (Account)<br/>parent_id: PlaidItemSync"]
    end
    
    FamilySync -- "1. Family.sync_later" --> FamilySyncJob[("SyncJob<br/>(FamilySync)")]
    FamilySyncJob --> FamilySyncState[("FamilySync<br/>status: syncing")]
    FamilySyncState -- "2. Family.perform_sync" --> PlaidItemSyncCreation[("PlaidItem.sync_later<br/>(parent: FamilySync)")]

    PlaidItemSyncCreation --> PlaidItemSyncJob[("SyncJob<br/>(PlaidItemSync)")]

    PlaidItemSyncJob --> PlaidItemSyncState[("PlaidItemSync<br/>status: syncing")]

    PlaidItemSyncState -- "3. PlaidItem.perform_sync" --> Acc1SyncCreation[("Account.sync_later<br/>(parent: PlaidItemSync)")]

    Acc1SyncCreation --> Acc1SyncJob[("SyncJob<br/>(Acc1Sync)")]

    Acc1SyncJob --> Acc1SyncState[("Acc1Sync<br/>status: syncing")]

    Acc1SyncState -- "4. Account.perform_sync" --> Acc1Complete[("Acc1Sync<br/>status: completed")]

    Acc1Complete -- "5. handle_completion_transition" --> PlaidItemSyncState

    PlaidItemSyncState -- "6. All children finalized" --> PlaidItemComplete[("PlaidItemSync<br/>status: completed")]

    PlaidItemComplete -- "7. handle_completion_transition" --> FamilySyncState

    FamilySyncState -- "8. All children finalized" --> FamilyComplete[("FamilySync<br/>status: completed")]
```

**Sync Logic:**
- **State Machine**: The `Sync` model uses `AASM` to manage transitions from `pending` to `syncing`, and finally `completed` or `failed` [app/models/sync.rb:31-56]().
- **Orchestration**: `Sync#perform` executes `syncable.perform_sync(self)`, which triggers the provider-specific import logic [app/models/sync.rb:179-209](), [app/models/concerns/syncable.rb:81-83]().
- **Family Level**: `Family::Syncer` uses reflection to discover all `*_items` associations that include `Syncable` to fan out child syncs [app/models/family/syncer.rb:33-53]().
- **Completion**: Transitions trigger `handle_completion_transition`, which bubbles up completion to parent syncs once all children are terminal [app/models/sync.rb:44-46](), [test/models/sync_test.rb:46-88](). Failures also propagate up the chain [test/models/sync_test.rb:90-134]().
- **Visibility**: Syncs are typically visible in the UI for 5 minutes (`VISIBLE_FOR`) unless they are requested to be cancelled [app/models/sync.rb:7](), [app/models/sync.rb:22]().
- **Auto-Sync**: The `AutoSync` concern can trigger family-wide syncs on login if the last sync is older than the current date [app/controllers/concerns/auto_sync.rb:1-22]().

**Sources:** [app/models/sync.rb:1-209](), [app/models/concerns/syncable.rb:53-83](), [app/models/family/syncer.rb:1-54](), [test/models/sync_test.rb:46-134](), [app/controllers/concerns/auto_sync.rb:1-22]()

---

## Data Processing Pipeline

Providers implement a two-stage pipeline: **Importer** (fetch and cache raw data) → **Processor** (transform data into domain models).

### Pipeline Architecture

```mermaid
graph LR
    subgraph "External"
        API["Provider API<br/>(Plaid/Lunchflow/Up)"]
    end
    
    subgraph "Importer (Stage 1)"
        Imp["Importer Class<br/>import"]
    end
    
    subgraph "Cache (Stage 2)"
        Raw["raw_payload<br/>(JSON)"]
    end
    
    subgraph "Processor (Stage 3)"
        Proc["Processor Class<br/>process"]
    end
    
    API --> Imp
    Imp --> Raw
    Raw --> Proc
    Proc --> Entry["Entry<br/>(Transaction/Trade)"]
```

**Stage 1: Importer**
- Fetches raw data from external APIs and stores it in provider item snapshots via methods like `upsert_plaid_snapshot!` or `upsert_lunchflow_snapshot!` [app/models/plaid_item.rb:97-105](), [app/models/lunchflow_item.rb:89-95]().
- Importers handle specific provider logic; for Plaid, this includes fetching transactions, holdings, and liabilities [app/models/provider/plaid.rb:91-134]().

**Stage 2: Processor**
- Reads cached raw data and maps it to domain models like `Account` balances and `Entry` records.
- For Plaid, `PlaidAccount::Processor` handles the mapping [app/models/plaid_item.rb:79-83](). For Lunchflow, `LunchflowAccount::Processor` is used [app/models/lunchflow_item.rb:47-64]().

**Sources:** [app/models/plaid_item.rb:72-83](), [app/models/lunchflow_item.rb:34-64](), [app/models/provider/plaid.rb:91-134]()

---

## Provider Status and UI

The UI provides detailed feedback on sync progress and health for each provider item.

- **Status Monitoring**: The `Sync` model tracks states like `failed` or `stale` [app/models/sync.rb:35-36]().
- **Stale Detection**: Syncs that haven't resolved within 24 hours (`STALE_AFTER`) are marked as `stale` by `Sync.clean` [app/models/sync.rb:4](), [app/models/sync.rb:59-61]().
- **Syncing State**: The `syncing?` method on `Syncable` models indicates if a sync is currently in progress, often using `Current.syncing_by_syncable` for performance [app/models/concerns/syncable.rb:8-19]().
- **Error Feedback**: If a sync fails, the error message is captured and can be surfaced via the `sync_error` helper [app/models/concerns/syncable.rb:93-95]().
- **Webhooks**: Providers like Plaid use webhooks to trigger updates, which are validated using provider-specific logic before processing [app/controllers/webhooks_controller.rb:5-37](), [app/models/provider/plaid.rb:14-43]().
- **Plaid Integration**: The frontend `plaid_controller.js` manages the Plaid Link lifecycle, handling success tokens and update modes [app/javascript/controllers/plaid_controller.js:1-167]().

**Sources:** [app/models/sync.rb:1-61](), [app/models/concerns/syncable.rb:8-19](), [app/controllers/webhooks_controller.rb:1-59](), [app/models/provider/plaid.rb:14-43](), [app/javascript/controllers/plaid_controller.js:1-167]()

---

# Page: Sync Architecture & State Machine

# Sync Architecture & State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/concerns/auto_sync.rb](app/controllers/concerns/auto_sync.rb)
- [app/controllers/plaid_items_controller.rb](app/controllers/plaid_items_controller.rb)
- [app/controllers/webhooks_controller.rb](app/controllers/webhooks_controller.rb)
- [app/javascript/controllers/plaid_controller.js](app/javascript/controllers/plaid_controller.js)
- [app/jobs/application_job.rb](app/jobs/application_job.rb)
- [app/jobs/identify_recurring_transactions_job.rb](app/jobs/identify_recurring_transactions_job.rb)
- [app/models/account/anchorable.rb](app/models/account/anchorable.rb)
- [app/models/account/current_balance_manager.rb](app/models/account/current_balance_manager.rb)
- [app/models/balance/balance_data.rb](app/models/balance/balance_data.rb)
- [app/models/balance/base_calculator.rb](app/models/balance/base_calculator.rb)
- [app/models/balance/forward_calculator.rb](app/models/balance/forward_calculator.rb)
- [app/models/balance/linked_investment_series_normalizer.rb](app/models/balance/linked_investment_series_normalizer.rb)
- [app/models/balance/materializer.rb](app/models/balance/materializer.rb)
- [app/models/balance/reverse_calculator.rb](app/models/balance/reverse_calculator.rb)
- [app/models/balance/sync_cache.rb](app/models/balance/sync_cache.rb)
- [app/models/concerns/syncable.rb](app/models/concerns/syncable.rb)
- [app/models/family/plaid_connectable.rb](app/models/family/plaid_connectable.rb)
- [app/models/holding/forward_calculator.rb](app/models/holding/forward_calculator.rb)
- [app/models/holding/gapfillable.rb](app/models/holding/gapfillable.rb)
- [app/models/holding/holding_data.rb](app/models/holding/holding_data.rb)
- [app/models/holding/materializer.rb](app/models/holding/materializer.rb)
- [app/models/holding/portfolio_cache.rb](app/models/holding/portfolio_cache.rb)
- [app/models/holding/reverse_calculator.rb](app/models/holding/reverse_calculator.rb)
- [app/models/plaid_account/processor.rb](app/models/plaid_account/processor.rb)
- [app/models/plaid_item.rb](app/models/plaid_item.rb)
- [app/models/plaid_item/webhook_processor.rb](app/models/plaid_item/webhook_processor.rb)
- [app/models/provider/plaid.rb](app/models/provider/plaid.rb)
- [app/models/provider/plaid_sandbox.rb](app/models/provider/plaid_sandbox.rb)
- [app/models/sync.rb](app/models/sync.rb)
- [config/locales/views/plaid_items/en.yml](config/locales/views/plaid_items/en.yml)
- [db/migrate/20250518181619_add_auto_sync_preference_to_family.rb](db/migrate/20250518181619_add_auto_sync_preference_to_family.rb)
- [lib/tasks/data_migration.rake](lib/tasks/data_migration.rake)
- [test/controllers/concerns/auto_sync_test.rb](test/controllers/concerns/auto_sync_test.rb)
- [test/controllers/plaid_items_controller_test.rb](test/controllers/plaid_items_controller_test.rb)
- [test/interfaces/syncable_interface_test.rb](test/interfaces/syncable_interface_test.rb)
- [test/jobs/application_job_test.rb](test/jobs/application_job_test.rb)
- [test/jobs/destroy_job_test.rb](test/jobs/destroy_job_test.rb)
- [test/jobs/identify_recurring_transactions_job_test.rb](test/jobs/identify_recurring_transactions_job_test.rb)
- [test/models/account/current_balance_manager_test.rb](test/models/account/current_balance_manager_test.rb)
- [test/models/balance/forward_calculator_test.rb](test/models/balance/forward_calculator_test.rb)
- [test/models/balance/linked_investment_series_normalizer_test.rb](test/models/balance/linked_investment_series_normalizer_test.rb)
- [test/models/balance/materializer_test.rb](test/models/balance/materializer_test.rb)
- [test/models/balance/reverse_calculator_test.rb](test/models/balance/reverse_calculator_test.rb)
- [test/models/balance/sync_cache_test.rb](test/models/balance/sync_cache_test.rb)
- [test/models/holding/forward_calculator_test.rb](test/models/holding/forward_calculator_test.rb)
- [test/models/holding/portfolio_cache_test.rb](test/models/holding/portfolio_cache_test.rb)
- [test/models/holding/reverse_calculator_test.rb](test/models/holding/reverse_calculator_test.rb)
- [test/models/plaid_item_test.rb](test/models/plaid_item_test.rb)
- [test/models/sync_test.rb](test/models/sync_test.rb)
- [test/support/ledger_testing_helper.rb](test/support/ledger_testing_helper.rb)

</details>



## Purpose and Scope

This document describes the synchronization architecture used throughout the Sure application to manage data updates from external financial providers and internal balance calculations. It covers the `Syncable` concern, the AASM-based state machine, sync job scheduling, protection from overwrites, and the multi-tier sync architecture that separates provider data fetching from account balance materialization.

## Architecture Overview

The sync system uses a hierarchical architecture. A `Family` sync schedules provider item syncs (e.g., `PlaidItem`) as children, each of which schedules individual `Account` syncs as its own children. All levels are represented by `Sync` records and share a unified state machine.

**Sync Entity Relationship**

```mermaid
flowchart TD
    Family["Family (Syncable)"] -- "has_many" --> SyncF["Sync (syncable_type: 'Family')"]
    SyncF -- "parent_id" --> SyncP["Sync (syncable_type: 'PlaidItem' or 'SimplefinItem')"]
    SyncP -- "parent_id" --> SyncA["Sync (syncable_type: 'Account')"]
    
    SyncA -- "belongs_to" --> Account["Account (Syncable)"]
    SyncP -- "belongs_to" --> PlaidItem["PlaidItem (Syncable)"]
    SyncP -- "belongs_to" --> SimplefinItem["SimplefinItem (Syncable)"]
```
Sources: [app/models/sync.rb:13-16](), [app/models/concerns/syncable.rb:5-6](), [app/models/plaid_item.rb:2]()

## State Machine

The state machine is implemented in `Sync` [app/models/sync.rb:31-56]() using the `aasm` gem. It manages the lifecycle of a synchronization task from creation to finalization.

**Sync AASM State Transitions**

```mermaid
stateDiagram-v2
    [*] --> pending: "Sync.create!"
    pending --> syncing: "start! (SyncJob begins)"
    syncing --> completed: "complete! (Success)"
    syncing --> failed: "fail! (Exception caught)"
    pending --> stale: "mark_stale! (24h timeout)"
    syncing --> stale: "mark_stale! (24h timeout)"
    
    completed --> [*]
    failed --> [*]
    stale --> [*]
```

| State | Logic / Implementation |
| :--- | :--- |
| `pending` | Initial state. `SyncJob` is enqueued but not yet executing [app/models/sync.rb:32](). |
| `syncing` | The job has started. `Sync#perform` calls `start!` [app/models/sync.rb:205](). |
| `completed` | All work and all children syncs finished successfully [app/models/sync.rb:44](). |
| `failed` | Caught exception in `perform_sync` or a child sync failed [app/models/sync.rb:48, 212](). |
| `stale` | Cleaned up by `Sync.clean` if older than 24 hours [app/models/sync.rb:4, 59-61](). |

Sources: [app/models/sync.rb:31-61](), [app/models/sync.rb:205-212]()

## Syncable Concern & Job Flow

The `Syncable` concern [app/models/concerns/syncable.rb]() is mixed into models like `Family`, `Account`, and `PlaidItem`.

1.  **`sync_later`**: Checks for an existing "recent" sync (created within 5 minutes via `visible` scope). If found, it expands the date window of the existing sync rather than creating a duplicate [app/models/concerns/syncable.rb:53-79]().
2.  **`SyncJob`**: A Sidekiq job that calls `Sync#perform`.
3.  **`Sync#perform`**: Guards against deleted records or records scheduled for deletion [app/models/sync.rb:188-203](), calls `start!`, and executes `syncable.perform_sync(self)` [app/models/sync.rb:205-208]().
4.  **Finalization**: Uses `finalize_if_all_children_finalized` to bubble status up the parent chain and trigger post-sync hooks [app/models/sync.rb:262-290]().
5.  **Cancellation**: Supports cooperative cancellation via `request_cancel!`, which marks pending descendants as stale immediately [app/models/sync.rb:228-253]().
6.  **Auto-Sync**: The `AutoSync` concern triggers a family-wide `sync_later` if the family has active accounts and hasn't synced today [app/controllers/concerns/auto_sync.rb:9-21]().

**Sync Execution Logic**

```mermaid
sequenceDiagram
    participant J as "SyncJob"
    participant S as "Sync (app/models/sync.rb)"
    participant M as "Syncable Model (app/models/concerns/syncable.rb)"
    participant P as "Parent Sync"

    J->>S: perform
    S->>S: start! (Transition to syncing)
    S->>M: perform_sync(sync)
    Note over M: Fetch API data / Materialize Balances
    M-->>S: done
    S->>S: finalize_if_all_children_finalized
    alt all children finished
        S->>S: complete! / fail!
        S->>M: perform_post_sync
        S->>P: finalize_if_all_children_finalized
    end
```
Sources: [app/models/sync.rb:179-221](), [app/models/concerns/syncable.rb:53-88](), [app/controllers/concerns/auto_sync.rb:1-22]()

## Account Balance Materialization Pipeline

When an `Account` syncs, it uses `Account::Syncer` to update its financial state.

1.  **Market Data**: `Account::MarketDataImporter` fetches missing exchange rates or security prices [app/models/account/syncer.rb:32-37]().
2.  **Materialization**: `Balance::Materializer` calculates historical balances [app/models/account/syncer.rb:20-23]().
    *   **Linked Accounts**: Use `:reverse` strategy (starting from current balance and working backwards through transactions) [app/models/account/syncer.rb:21-22]().
    *   **Manual Accounts**: Use `:forward` strategy (starting from an opening balance and applying transactions forward) [app/models/account/syncer.rb:21-22]().
3.  **Provider Overrides**: Specific providers (like IBKR) may run custom historical balance syncs after standard materialization [app/models/account/syncer.rb:39-49]().

**Balance Calculation Flow**

```mermaid
graph TD
    A["Account::Syncer#perform_sync (app/models/account/syncer.rb)"] --> B["import_market_data"]
    B --> C["Balance::Materializer#materialize_balances (app/models/balance/materializer.rb)"]
    C --> D["Balance::ForwardCalculator OR Balance::ReverseCalculator"]
    D --> E["Balance::SyncCache (app/models/balance/sync_cache.rb)"]
    E --> F["Balance record creation"]
    F --> G["apply_provider_balance_overrides (e.g. IbkrAccount)"]
```
Sources: [app/models/account/syncer.rb:8-13](), [app/models/account/syncer.rb:20-23](), [app/models/account/syncer.rb:32-37](), [app/models/account/syncer.rb:39-49]()

## Balance & Holding Materializers

The system uses specialized materializers to persist daily balances and holdings.

### Balance Calculators
Both calculators inherit from `Balance::BaseCalculator` [app/models/balance/base_calculator.rb]().

*   **`Balance::ReverseCalculator`**: Used for linked accounts where the current balance is known. It iterates backwards from the `current_anchor_date` to the `calculation_start_date` [app/models/balance/reverse_calculator.rb:12-18](). It uses `reconciliation` valuations as waypoints to reset the balance and prevent drift from missing transactions [app/models/balance/reverse_calculator.rb:34-48]().
*   **`Balance::ForwardCalculator`**: Used for manual accounts, starting from the oldest entry and applying flows forward [app/models/balance/forward_calculator.rb:17-63](). It supports an `incremental?` mode to seed from the last persisted balance if no non-cash components exist [app/models/balance/forward_calculator.rb:74-98]().
*   **`Balance::SyncCache`**: Optimized data retrieval during calculation to avoid redundant database scans for entries, valuations, and holdings [app/models/balance/sync_cache.rb:1-57](). It handles currency conversion of entries in-memory using `Money#exchange_to` [app/models/balance/sync_cache.rb:46-55]().

### Holding Materializer
`Holding::Materializer` [app/models/holding/materializer.rb]() manages the persistence of daily security holdings. It uses a `PERSIST_BATCH_SIZE` of 2,000 to manage memory usage during large syncs [app/models/holding/materializer.rb:7]().

*   **Authoritative Sources**: Provider-sourced holdings (e.g., from Coinbase or SimpleFIN) are never overwritten by calculated holdings [app/models/holding/materializer.rb:77-83]().
*   **Cost Basis Reconciliation**: Uses `Holding::CostBasisReconciler` to decide whether to update cost basis or preserve existing values, especially if they are `locked` [app/models/holding/materializer.rb:85-112]().
*   **Shadow Cleanup**: It removes calculated holdings that collide with authoritative provider snapshots to ensure the data remains clean [app/models/holding/materializer.rb:160-165]().

Sources: [app/models/balance/base_calculator.rb:1-179](), [app/models/balance/forward_calculator.rb:1-159](), [app/models/balance/sync_cache.rb:1-57](), [app/models/holding/materializer.rb:1-165]()

## Protection from Overwrites

Sure implements several mechanisms to protect user-modified data and manually configured attributes from being overwritten by automated provider syncs.

### Sync Coordination & Window Expansion
*   **Sync Window Expansion**: If a sync is already pending, `expand_window_if_needed` (called via `sync_later`) adjusts the start/end dates to cover the union of requested periods rather than starting a new conflicting sync [app/models/concerns/syncable.rb:58-60]().
*   **Stale Protection**: Syncs that do not resolve within 24 hours are marked as `stale` by `Sync.clean` [app/models/sync.rb:4, 59-61]().
*   **Post-Sync Logic**: After data is imported and balances are materialized, `perform_post_sync` triggers `auto_match_transfers!` at the family level to reconcile transfers between accounts [app/models/account/syncer.rb:15-17]().

### Attribute Locking
The system provides granular control over which attributes can be updated by providers.
*   **`cost_basis_locked`**: When true, `Holding::Materializer` preserves the existing `cost_basis` regardless of incoming calculated data [app/models/holding/materializer.rb:102-105]().
*   **Provider Sourcing**: `Holding::Materializer` explicitly skips overwriting any holding that has an `account_provider_id` present, treating the provider as the source of truth [app/models/holding/materializer.rb:77-83]().

Sources: [app/models/sync.rb:2-4](), [app/models/account/syncer.rb:15-17](), [app/models/concerns/syncable.rb:53-79](), [app/models/holding/materializer.rb:77-105]()

---

# Page: Supported Provider Integrations

# Supported Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/api-endpoint-consistency.mdc](.cursor/rules/api-endpoint-consistency.mdc)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.junie/guidelines.md](.junie/guidelines.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [app/controllers/coinstats_items_controller.rb](app/controllers/coinstats_items_controller.rb)
- [app/controllers/concerns/enable_banking_items/maps_helper.rb](app/controllers/concerns/enable_banking_items/maps_helper.rb)
- [app/controllers/enable_banking_items_controller.rb](app/controllers/enable_banking_items_controller.rb)
- [app/controllers/lunchflow_items_controller.rb](app/controllers/lunchflow_items_controller.rb)
- [app/controllers/simplefin_items_controller.rb](app/controllers/simplefin_items_controller.rb)
- [app/controllers/snaptrade_items_controller.rb](app/controllers/snaptrade_items_controller.rb)
- [app/controllers/wise_items_controller.rb](app/controllers/wise_items_controller.rb)
- [app/javascript/controllers/auto_open_controller.js](app/javascript/controllers/auto_open_controller.js)
- [app/javascript/controllers/lazy_load_controller.js](app/javascript/controllers/lazy_load_controller.js)
- [app/javascript/controllers/lunchflow_preload_controller.js](app/javascript/controllers/lunchflow_preload_controller.js)
- [app/javascript/controllers/stale_account_action_controller.js](app/javascript/controllers/stale_account_action_controller.js)
- [app/jobs/simplefin_connection_update_job.rb](app/jobs/simplefin_connection_update_job.rb)
- [app/jobs/snaptrade_activities_fetch_job.rb](app/jobs/snaptrade_activities_fetch_job.rb)
- [app/jobs/snaptrade_connection_cleanup_job.rb](app/jobs/snaptrade_connection_cleanup_job.rb)
- [app/jobs/snaptrade_follow_up_sync_job.rb](app/jobs/snaptrade_follow_up_sync_job.rb)
- [app/models/coinstats_account.rb](app/models/coinstats_account.rb)
- [app/models/coinstats_account/processor.rb](app/models/coinstats_account/processor.rb)
- [app/models/coinstats_account/source_classification.rb](app/models/coinstats_account/source_classification.rb)
- [app/models/coinstats_account/transactions/processor.rb](app/models/coinstats_account/transactions/processor.rb)
- [app/models/coinstats_item/defi_account_manager.rb](app/models/coinstats_item/defi_account_manager.rb)
- [app/models/coinstats_item/importer.rb](app/models/coinstats_item/importer.rb)
- [app/models/coinstats_item/syncer.rb](app/models/coinstats_item/syncer.rb)
- [app/models/coinstats_item/wallet_linker.rb](app/models/coinstats_item/wallet_linker.rb)
- [app/models/concerns/lunchflow_transaction_hash.rb](app/models/concerns/lunchflow_transaction_hash.rb)
- [app/models/enable_banking_item/importer.rb](app/models/enable_banking_item/importer.rb)
- [app/models/enable_banking_item/sync_complete_event.rb](app/models/enable_banking_item/sync_complete_event.rb)
- [app/models/enable_banking_item/syncer.rb](app/models/enable_banking_item/syncer.rb)
- [app/models/family/snaptrade_connectable.rb](app/models/family/snaptrade_connectable.rb)
- [app/models/family/wise_connectable.rb](app/models/family/wise_connectable.rb)
- [app/models/lunchflow_item/importer.rb](app/models/lunchflow_item/importer.rb)
- [app/models/provider/coinstats.rb](app/models/provider/coinstats.rb)
- [app/models/provider/enable_banking.rb](app/models/provider/enable_banking.rb)
- [app/models/provider/lunchflow.rb](app/models/provider/lunchflow.rb)
- [app/models/provider/lunchflow_adapter.rb](app/models/provider/lunchflow_adapter.rb)
- [app/models/provider/snaptrade.rb](app/models/provider/snaptrade.rb)
- [app/models/provider/snaptrade_adapter.rb](app/models/provider/snaptrade_adapter.rb)
- [app/models/provider/wise.rb](app/models/provider/wise.rb)
- [app/models/simplefin/account_type_mapper.rb](app/models/simplefin/account_type_mapper.rb)
- [app/models/simplefin_account/investments/transactions_processor.rb](app/models/simplefin_account/investments/transactions_processor.rb)
- [app/models/simplefin_account/liabilities/credit_processor.rb](app/models/simplefin_account/liabilities/credit_processor.rb)
- [app/models/simplefin_account/liabilities/loan_processor.rb](app/models/simplefin_account/liabilities/loan_processor.rb)
- [app/models/simplefin_item.rb](app/models/simplefin_item.rb)
- [app/models/simplefin_item/importer.rb](app/models/simplefin_item/importer.rb)
- [app/models/snaptrade_account.rb](app/models/snaptrade_account.rb)
- [app/models/snaptrade_account/activities_processor.rb](app/models/snaptrade_account/activities_processor.rb)
- [app/models/snaptrade_account/data_helpers.rb](app/models/snaptrade_account/data_helpers.rb)
- [app/models/snaptrade_account/holdings_processor.rb](app/models/snaptrade_account/holdings_processor.rb)
- [app/models/snaptrade_account/processor.rb](app/models/snaptrade_account/processor.rb)
- [app/models/snaptrade_item.rb](app/models/snaptrade_item.rb)
- [app/models/snaptrade_item/importer.rb](app/models/snaptrade_item/importer.rb)
- [app/models/snaptrade_item/provided.rb](app/models/snaptrade_item/provided.rb)
- [app/models/snaptrade_item/syncer.rb](app/models/snaptrade_item/syncer.rb)
- [app/models/wise_account/transactions/processor.rb](app/models/wise_account/transactions/processor.rb)
- [app/models/wise_entry/processor.rb](app/models/wise_entry/processor.rb)
- [app/models/wise_item/importer.rb](app/models/wise_item/importer.rb)
- [app/models/wise_statement/processor.rb](app/models/wise_statement/processor.rb)
- [app/views/brex_items/_brex_item.html.erb](app/views/brex_items/_brex_item.html.erb)
- [app/views/coinbase_items/_coinbase_item.html.erb](app/views/coinbase_items/_coinbase_item.html.erb)
- [app/views/coinstats_items/_coinstats_item.html.erb](app/views/coinstats_items/_coinstats_item.html.erb)
- [app/views/enable_banking_items/_enable_banking_item.html.erb](app/views/enable_banking_items/_enable_banking_item.html.erb)
- [app/views/ibkr_items/_ibkr_item.html.erb](app/views/ibkr_items/_ibkr_item.html.erb)
- [app/views/indexa_capital_items/_indexa_capital_item.html.erb](app/views/indexa_capital_items/_indexa_capital_item.html.erb)
- [app/views/lunchflow_items/_lunchflow_item.html.erb](app/views/lunchflow_items/_lunchflow_item.html.erb)
- [app/views/lunchflow_items/select_accounts.html.erb](app/views/lunchflow_items/select_accounts.html.erb)
- [app/views/lunchflow_items/select_existing_account.html.erb](app/views/lunchflow_items/select_existing_account.html.erb)
- [app/views/mercury_items/_mercury_item.html.erb](app/views/mercury_items/_mercury_item.html.erb)
- [app/views/plaid_items/_plaid_item.html.erb](app/views/plaid_items/_plaid_item.html.erb)
- [app/views/settings/_user_avatar_field.html.erb](app/views/settings/_user_avatar_field.html.erb)
- [app/views/settings/providers/_enable_banking_panel.html.erb](app/views/settings/providers/_enable_banking_panel.html.erb)
- [app/views/settings/providers/_lunchflow_panel.html.erb](app/views/settings/providers/_lunchflow_panel.html.erb)
- [app/views/settings/providers/_maturity_badge.html.erb](app/views/settings/providers/_maturity_badge.html.erb)
- [app/views/settings/providers/_simplefin_panel.html.erb](app/views/settings/providers/_simplefin_panel.html.erb)
- [app/views/settings/providers/_snaptrade_panel.html.erb](app/views/settings/providers/_snaptrade_panel.html.erb)
- [app/views/settings/providers/_status_pill.html.erb](app/views/settings/providers/_status_pill.html.erb)
- [app/views/simplefin_items/_simplefin_item.html.erb](app/views/simplefin_items/_simplefin_item.html.erb)
- [app/views/simplefin_items/_stale_account_row.html.erb](app/views/simplefin_items/_stale_account_row.html.erb)
- [app/views/simplefin_items/_subtype_select.html.erb](app/views/simplefin_items/_subtype_select.html.erb)
- [app/views/simplefin_items/setup_accounts.html.erb](app/views/simplefin_items/setup_accounts.html.erb)
- [app/views/snaptrade_items/_snaptrade_item.html.erb](app/views/snaptrade_items/_snaptrade_item.html.erb)
- [app/views/snaptrade_items/oauth_device_flow.html.erb](app/views/snaptrade_items/oauth_device_flow.html.erb)
- [app/views/snaptrade_items/setup_accounts.html.erb](app/views/snaptrade_items/setup_accounts.html.erb)
- [app/views/sophtron_items/_sophtron_item.html.erb](app/views/sophtron_items/_sophtron_item.html.erb)
- [config/initializers/filter_parameter_logging.rb](config/initializers/filter_parameter_logging.rb)
- [config/initializers/lunchflow.rb](config/initializers/lunchflow.rb)
- [config/locales/models/coinstats_item/en.yml](config/locales/models/coinstats_item/en.yml)
- [config/locales/views/coinbase_items/en.yml](config/locales/views/coinbase_items/en.yml)
- [config/locales/views/enable_banking_items/ca.yml](config/locales/views/enable_banking_items/ca.yml)
- [config/locales/views/enable_banking_items/en.yml](config/locales/views/enable_banking_items/en.yml)
- [config/locales/views/enable_banking_items/fr.yml](config/locales/views/enable_banking_items/fr.yml)
- [config/locales/views/enable_banking_items/hu.yml](config/locales/views/enable_banking_items/hu.yml)
- [config/locales/views/enable_banking_items/vi.yml](config/locales/views/enable_banking_items/vi.yml)
- [config/locales/views/enable_banking_items/zh-CN.yml](config/locales/views/enable_banking_items/zh-CN.yml)
- [config/locales/views/lunchflow_items/en.yml](config/locales/views/lunchflow_items/en.yml)
- [config/locales/views/simplefin_items/en.yml](config/locales/views/simplefin_items/en.yml)
- [config/locales/views/simplefin_items/update.en.yml](config/locales/views/simplefin_items/update.en.yml)
- [config/locales/views/snaptrade_items/en.yml](config/locales/views/snaptrade_items/en.yml)
- [config/locales/views/wise_items/en.yml](config/locales/views/wise_items/en.yml)
- [config/locales/views/wise_items/fr.yml](config/locales/views/wise_items/fr.yml)
- [config/locales/views/wise_items/pl.yml](config/locales/views/wise_items/pl.yml)
- [config/locales/views/wise_items/tr.yml](config/locales/views/wise_items/tr.yml)
- [db/migrate/20260116090336_add_wallet_address_to_coinstats_accounts.rb](db/migrate/20260116090336_add_wallet_address_to_coinstats_accounts.rb)
- [db/migrate/20260219200003_scope_snaptrade_account_uniqueness_to_item.rb](db/migrate/20260219200003_scope_snaptrade_account_uniqueness_to_item.rb)
- [db/migrate/20260525121841_add_raw_balances_payload_to_snaptrade_accounts.rb](db/migrate/20260525121841_add_raw_balances_payload_to_snaptrade_accounts.rb)
- [mobile/test/widgets/sure_card_test.dart](mobile/test/widgets/sure_card_test.dart)
- [test/api_endpoint_consistency_rule_test.rb](test/api_endpoint_consistency_rule_test.rb)
- [test/controllers/simplefin_items_controller_test.rb](test/controllers/simplefin_items_controller_test.rb)
- [test/controllers/snaptrade_items_controller_test.rb](test/controllers/snaptrade_items_controller_test.rb)
- [test/controllers/wise_items_controller_test.rb](test/controllers/wise_items_controller_test.rb)
- [test/fixtures/snaptrade_items.yml](test/fixtures/snaptrade_items.yml)
- [test/jobs/snaptrade_follow_up_sync_job_test.rb](test/jobs/snaptrade_follow_up_sync_job_test.rb)
- [test/models/account_simplefin_creation_test.rb](test/models/account_simplefin_creation_test.rb)
- [test/models/coinstats_account_test.rb](test/models/coinstats_account_test.rb)
- [test/models/coinstats_item/importer_test.rb](test/models/coinstats_item/importer_test.rb)
- [test/models/coinstats_item/syncer_test.rb](test/models/coinstats_item/syncer_test.rb)
- [test/models/enable_banking_item/importer_balance_test.rb](test/models/enable_banking_item/importer_balance_test.rb)
- [test/models/enable_banking_item/importer_error_handling_test.rb](test/models/enable_banking_item/importer_error_handling_test.rb)
- [test/models/enable_banking_item/importer_pdng_test.rb](test/models/enable_banking_item/importer_pdng_test.rb)
- [test/models/lunchflow_item/importer_balance_test.rb](test/models/lunchflow_item/importer_balance_test.rb)
- [test/models/lunchflow_item/importer_blank_id_test.rb](test/models/lunchflow_item/importer_blank_id_test.rb)
- [test/models/lunchflow_item/importer_orphan_prune_test.rb](test/models/lunchflow_item/importer_orphan_prune_test.rb)
- [test/models/provider/coinstats_test.rb](test/models/provider/coinstats_test.rb)
- [test/models/provider/enable_banking_test.rb](test/models/provider/enable_banking_test.rb)
- [test/models/provider/lunchflow_test.rb](test/models/provider/lunchflow_test.rb)
- [test/models/provider/snaptrade_oauth_test.rb](test/models/provider/snaptrade_oauth_test.rb)
- [test/models/simplefin/account_type_mapper_test.rb](test/models/simplefin/account_type_mapper_test.rb)
- [test/models/simplefin_account/transactions/processor_investment_test.rb](test/models/simplefin_account/transactions/processor_investment_test.rb)
- [test/models/simplefin_item/importer_inactive_test.rb](test/models/simplefin_item/importer_inactive_test.rb)
- [test/models/simplefin_item/importer_orphan_prune_test.rb](test/models/simplefin_item/importer_orphan_prune_test.rb)
- [test/models/simplefin_item/repair_stale_linkages_test.rb](test/models/simplefin_item/repair_stale_linkages_test.rb)
- [test/models/simplefin_item_test.rb](test/models/simplefin_item_test.rb)
- [test/models/snaptrade_account/activities_processor_test.rb](test/models/snaptrade_account/activities_processor_test.rb)
- [test/models/snaptrade_account_processor_test.rb](test/models/snaptrade_account_processor_test.rb)
- [test/models/snaptrade_account_test.rb](test/models/snaptrade_account_test.rb)
- [test/models/snaptrade_data_helpers_test.rb](test/models/snaptrade_data_helpers_test.rb)
- [test/models/snaptrade_item_test.rb](test/models/snaptrade_item_test.rb)
- [test/models/wise_entry/processor_test.rb](test/models/wise_entry/processor_test.rb)
- [test/support/verify_api_endpoint_consistency.rb](test/support/verify_api_endpoint_consistency.rb)

</details>



This page documents the external financial data providers integrated with the Sure platform. It covers the complete list of supported providers, their capabilities, authentication requirements, and integration patterns. For information about the sync state machine and scheduling logic, see [6.1 Sync Architecture & State Machine](). For details about the three-tier provider architecture (Items, Provider Accounts, Application Accounts), see [3.4 Provider Integration Architecture]().

## Overview

Sure supports **20+ external financial data providers** that enable automated synchronization of account balances, transactions, trades, and holdings. Each provider integration follows a consistent pattern with provider-specific adapters that handle authentication, data fetching, and normalization into the application's domain model.

The system uses a dynamic reflection pattern in `Family::Syncer` to identify which provider items participate in family-wide synchronization by checking for the `Syncable` module and `_items` association suffix [app/models/family/syncer.rb:40-49]().

**Sources:** [app/models/family/syncer.rb:8-16](), [app/models/family/syncer.rb:40-49]()

## Supported Providers

The following table lists the supported providers and their integration patterns:

| Provider | Type | Auth Method | Primary Data |
|----------|-------------------|-------------|--------------|
| **Plaid** | Banking Aggregator | OAuth 2.0 (Link Token) | Transactions, Investments, Liabilities |
| **SimpleFIN** | Banking Aggregator | Access URL | Transactions, Balances, Holdings |
| **SnapTrade** | Brokerage Aggregator | OAuth 2.0 / Device Flow | Trades, Holdings, Cost Basis |
| **Questrade** | Canadian Brokerage | OAuth 2.0 | Trades, Holdings, Balances |
| **Trading212** | European Brokerage | API Key | Securities, Dividends, Trades |
| **Coinbase** | Crypto Exchange | API Key + Secret | Crypto Wallets, Native Balances |
| **Mercury** | Business Banking | OAuth 2.0 | Business Checking, Transactions |
| **Binance** | Crypto Exchange | API Key + Secret | Crypto Wallets, Balances |
| **Indexa Capital** | Robo-Advisor | Credentials | Investment Portfolio, Activities |
| **Lunchflow** | Expense Management | API Key + Base URL | Corporate Cards, Transactions |
| **Enable Banking** | Open Banking (PSD2) | OAuth + Client Cert | EU Banking, Transactions |
| **Coinstats** | Crypto Portfolio | API Key | Multi-chain Wallets, Balances |
| **Sophtron** | US Banking Aggregator| API Key | Transactions, Balances (MFA support) |
| **Akahu** | NZ Banking | OAuth 2.0 | New Zealand Accounts, Transactions |
| **Brex** | Business Banking | OAuth 2.0 | Business Accounts, Transactions |
| **Kraken** | Crypto Exchange | API Key + Secret | Crypto Balances, Trades |
| **IBKR** | Brokerage | Flex Query Token | Securities, Trades, Performance |
| **Up Bank** | Neobank (Australia) | OAuth 2.0 | Transactions, Balances |
| **Wise** | International Banking | API Key | Multi-currency Accounts, Transactions |
| **Redbark** | Australian Open Banking | OAuth 2.0 (CDR) | AU Transactions, Balances |

**Sources:** [app/models/family/syncer.rb:40-49](), [app/models/provider/plaid.rb:4-5](), [app/helpers/settings_helper.rb:53-112](), [app/controllers/snaptrade_items_controller.rb:2-16]()

## Provider Data Models

### Three-Tier Architecture Pattern

Each provider follows a tiered architecture to separate credentials from cached provider data and the normalized application domain.

Title: "Provider Integration Tiers"
```mermaid
graph TB
    subgraph "Tier1_Credentials_Items [Item Models]"
        PlaidItem["PlaidItem [app/models/plaid_item.rb]"]
        SimplefinItem["SimplefinItem [app/models/simplefin_item.rb]"]
        SnaptradeItem["SnaptradeItem [app/models/snaptrade_item.rb]"]
        EnableBankingItem["EnableBankingItem [app/models/enable_banking_item.rb]"]
        LunchflowItem["LunchflowItem [app/models/lunchflow_item.rb]"]
    end
    
    subgraph "Tier2_Provider_Accounts_Cached [Cached Metadata]"
        PlaidAccount["PlaidAccount [app/models/plaid_account.rb]"]
        SimplefinAccount["SimplefinAccount [app/models/simplefin_account.rb]"]
        SnaptradeAccount["SnaptradeAccount [app/models/snaptrade_account.rb]"]
        EnableBankingAccount["EnableBankingAccount [app/models/enable_banking_account.rb]"]
        LunchflowAccount["LunchflowAccount [app/models/lunchflow_account.rb]"]
    end
    
    subgraph "Tier3_Application_Domain [Normalized Models]"
        AccountProvider["AccountProvider [app/models/account_provider.rb]"]
        Account["Account [app/models/account.rb]"]
        Adapter["Account::ProviderImportAdapter [app/models/account/provider_import_adapter.rb]"]
    end
    
    PlaidItem --> PlaidAccount
    SimplefinItem --> SimplefinAccount
    SnaptradeItem --> SnaptradeAccount
    EnableBankingItem --> EnableBankingAccount
    LunchflowItem --> LunchflowAccount
    
    PlaidAccount --> AccountProvider
    SimplefinAccount --> AccountProvider
    SnaptradeAccount --> AccountProvider
    EnableBankingAccount --> AccountProvider
    LunchflowAccount --> AccountProvider
    
    AccountProvider --> Account
    Account --> Adapter
```

**Tier 1 (Item Models)** store OAuth tokens, API keys, or access credentials. These models include the `Syncable` module for state machine logic (`good`, `syncing`, `requires_update`) [app/models/snaptrade_item.rb:1-4]().

**Tier 2 (Provider Account Models)** cache metadata and raw API responses. They use `ActiveRecord::Encryption` for sensitive fields like `raw_payload` and `raw_transactions_payload` [app/models/snaptrade_account.rb:6-12]().

**Tier 3 (Application Domain)** uses the polymorphic `AccountProvider` join table to link provider accounts to normalized `Account` records. The `Account::ProviderImportAdapter` handles the actual ingestion of entries into the `Account` model, performing duplicate detection and protection checks [app/models/account/provider_import_adapter.rb:1-29]().

**Sources:** [app/models/account/provider_import_adapter.rb:1-29](), [app/models/snaptrade_item.rb:1-4](), [app/models/snaptrade_account.rb:1-12]()

## Provider-Specific Details

### Plaid

**Authentication:** Uses a Link UI flow. The system exchanges a `public_token` for a permanent `access_token` [app/models/provider/plaid.rb:68-74](). Supports US and EU regions [app/models/provider/plaid.rb:201-211]().

**Implementation:**
- `Provider::Plaid` handles API communication, supporting `transactions`, `investments`, and `liabilities` products [app/models/provider/plaid.rb:4]().
- Supports historical data up to 730 days (90 in development) [app/models/provider/plaid.rb:5]().
- Webhook verification is implemented via `validate_webhook!` using JWT decoding and SHA256 hashing [app/models/provider/plaid.rb:14-43]().

**Sources:** [app/models/provider/plaid.rb:4-74]()

### SimpleFIN

**Authentication:** Uses an access URL, which is claimed via a setup token [app/models/simplefin_item.rb:60-61]().

**Implementation:**
- `SimplefinItem::Importer` supports `import_balances_only` mode for initial discovery [app/models/simplefin_item/importer.rb:67-72]().
- **Linkage Repair:** `repair_stale_linkages` transfers linkages from stale `SimplefinAccount` records to new ones if the user re-adds an institution (matched by name and verified against `upstream_account_ids`) [app/models/simplefin_item.rb:129-152]().
- **Investment Processing:** `SimplefinAccount::Investments::HoldingsProcessor` handles security resolution and cost basis normalization [app/models/simplefin_account/investments/holdings_processor.rb:1-6]().
- **Liability Sign Logic:** Uses `SimplefinAccount::Liabilities::OverpaymentAnalyzer` to determine if a liability balance should be positive or negative based on transaction history [app/models/simplefin_account/processor.rb:108-112]().
- **Rate Limiting:** Captures `SimplefinItem::Importer::RateLimitedError` and persists to `sync_stats` for UI feedback [app/models/simplefin_item/importer.rb:58-63]().

**Sources:** [app/models/simplefin_item.rb:60-152](), [app/models/simplefin_item/importer.rb:58-72](), [app/models/simplefin_account/investments/holdings_processor.rb:1-31](), [app/models/simplefin_account/processor.rb:108-112]()

### SnapTrade & Questrade

**Authentication:** Supports two OAuth 2.0 flows:
1.  **Standard Browser Redirect:** Handled via `oauth_authorize` and `oauth_callback` [app/controllers/snaptrade_items_controller.rb:87-113]().
2.  **Device Code Flow:** RFC 8628 implementation where the user confirms a code on another device. Handled via `start_oauth_device_flow` and `complete_oauth_device_flow` [app/models/snaptrade_item/provided.rb:28-40]().

**Implementation:**
- `SnaptradeItemsController` manages account setup and linking unlinked brokerage accounts [app/controllers/snaptrade_items_controller.rb:70-75]().
- `SnaptradeAccount` normalizes provider types: `DEPOSIT` maps to `Depository`, and `LOC` maps to `CreditCard` or `Loan` [app/models/snaptrade_account.rb:38-47]().
- **Activities & Holdings:** Dedicated processors handle trade history (`ActivitiesProcessor`) and position tracking (`HoldingsProcessor`) [app/models/snaptrade_account/activities_processor.rb:1-10]().

**Sources:** [app/controllers/snaptrade_items_controller.rb:3-113](), [app/models/snaptrade_item/provided.rb:15-40](), [app/models/snaptrade_account.rb:38-47]()

### Enable Banking (PSD2)

**Authentication:** Requires Application ID and client certificate [app/models/provider/enable_banking.rb:19-22]().

**Implementation:**
- `EnableBankingItem::Importer` handles session-based data fetching and manages pagination with `MAX_PAGINATION_PAGES` (100) [app/models/enable_banking_item/importer.rb:4]().
- **Balance Priority:** `BALANCE_TYPE_PRIORITY` prefers `CLBD` (closingBooked) and `ITBD` (interimBooked) to avoid including arranged overdraft facilities [app/models/enable_banking_item/importer.rb:9-15]().
- **Retry Logic:** `Provider::EnableBanking` retries transaction fetches with shorter windows (89, 60, 30 days) if the bank rejects a long historical period (`WRONG_TRANSACTIONS_PERIOD`) [app/models/provider/enable_banking.rb:9-12]().

**Sources:** [app/models/provider/enable_banking.rb:9-22](), [app/models/enable_banking_item/importer.rb:4-15]()

### Lunchflow

**Authentication:** API Key based via `LunchflowProvider`.

**Implementation:**
- `LunchflowItem::Importer` prunes orphaned `LunchflowAccount` records that no longer exist upstream, provided they aren't linked to a Sure account [app/models/lunchflow_item/importer.rb:144-152]().
- **Snapshot Storage:** Raw account data is stored in `upsert_lunchflow_snapshot!` for observability [app/models/lunchflow_item/importer.rb:31-36]().

**Sources:** [app/models/lunchflow_item/importer.rb:31-152]()

### Redbark (Australian CDR)

**Authentication:** Uses OAuth 2.0 based on Australian Consumer Data Right (CDR) standards.

**Implementation:**
- Integrated into the `Family::Syncer` logic for automated updates.
- Follows the standard `AccountProvider` pattern for linking to Australian depository and credit accounts.

**Sources:** [app/helpers/settings_helper.rb:108-112]()

## Normalization and Protection

All providers eventually route transaction data through `Account::ProviderImportAdapter`. This class is responsible for the integrity of the financial ledger.

Title: "Import Normalization Sequence"
```mermaid
sequenceDiagram
    participant P as "Provider_Importer"
    participant A as "Account::ProviderImportAdapter [app/models/account/provider_import_adapter.rb]"
    participant E as "Entry [app/models/entry.rb]"
    participant T as "Transaction [app/models/transaction.rb]"

    P->>A: import_transaction(external_id, amount, ...)
    A->>E: find_or_initialize_by(external_id, source)
    alt is_persisted?
        Note over A: Skip if user_modified or locked
    else is_new_record?
        A->>A: find_duplicate_transaction(...)
    end
    A->>T: assign_attributes(...)
    A->>E: save!
```

1.  **Type Collision Check**: Ensures an `external_id` from a provider doesn't overwrite a different entry type.
2.  **Protection Check**: Skips entries marked as `user_modified`, `excluded`, or `import_locked`.
3.  **Duplicate Detection**: Searches for existing manual or CSV-imported transactions with the same date/amount/currency before creating a new provider record.

**Sources:** [app/models/account/provider_import_adapter.rb:1-29]()

---

# Page: Market Data & Exchange Rates

# Market Data & Exchange Rates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.local.example](.env.local.example)
- [.env.test.example](.env.test.example)
- [app/controllers/settings/hostings_controller.rb](app/controllers/settings/hostings_controller.rb)
- [app/jobs/yahoo_finance_health_check_job.rb](app/jobs/yahoo_finance_health_check_job.rb)
- [app/models/account/market_data_importer.rb](app/models/account/market_data_importer.rb)
- [app/models/exchange_rate.rb](app/models/exchange_rate.rb)
- [app/models/exchange_rate/importer.rb](app/models/exchange_rate/importer.rb)
- [app/models/exchange_rate/provided.rb](app/models/exchange_rate/provided.rb)
- [app/models/market_data_importer.rb](app/models/market_data_importer.rb)
- [app/models/provider/base.rb](app/models/provider/base.rb)
- [app/models/provider/frankfurter.rb](app/models/provider/frankfurter.rb)
- [app/models/provider/registry.rb](app/models/provider/registry.rb)
- [app/models/provider/twelve_data.rb](app/models/provider/twelve_data.rb)
- [app/models/provider/yahoo_finance.rb](app/models/provider/yahoo_finance.rb)
- [app/models/security/price.rb](app/models/security/price.rb)
- [app/models/security/price/importer.rb](app/models/security/price/importer.rb)
- [app/models/setting.rb](app/models/setting.rb)
- [app/views/holdings/_holding.html.erb](app/views/holdings/_holding.html.erb)
- [app/views/settings/hostings/_openai_settings.html.erb](app/views/settings/hostings/_openai_settings.html.erb)
- [app/views/settings/hostings/_provider_selection.html.erb](app/views/settings/hostings/_provider_selection.html.erb)
- [app/views/settings/hostings/_yahoo_finance_settings.html.erb](app/views/settings/hostings/_yahoo_finance_settings.html.erb)
- [app/views/settings/hostings/show.html.erb](app/views/settings/hostings/show.html.erb)
- [config/locales/views/settings/hostings/en.yml](config/locales/views/settings/hostings/en.yml)
- [config/locales/views/settings/hostings/es.yml](config/locales/views/settings/hostings/es.yml)
- [test/controllers/settings/hostings_controller_test.rb](test/controllers/settings/hostings_controller_test.rb)
- [test/fixtures/security/prices.yml](test/fixtures/security/prices.yml)
- [test/interfaces/exchange_rate_provider_interface_test.rb](test/interfaces/exchange_rate_provider_interface_test.rb)
- [test/jobs/yahoo_finance_health_check_job_test.rb](test/jobs/yahoo_finance_health_check_job_test.rb)
- [test/models/account/market_data_importer_test.rb](test/models/account/market_data_importer_test.rb)
- [test/models/exchange_rate/importer_test.rb](test/models/exchange_rate/importer_test.rb)
- [test/models/exchange_rate_test.rb](test/models/exchange_rate_test.rb)
- [test/models/market_data_importer_test.rb](test/models/market_data_importer_test.rb)
- [test/models/provider/frankfurter_test.rb](test/models/provider/frankfurter_test.rb)
- [test/models/provider/yahoo_finance_test.rb](test/models/provider/yahoo_finance_test.rb)
- [test/models/security/price/importer_test.rb](test/models/security/price/importer_test.rb)
- [test/models/security/price_test.rb](test/models/security/price_test.rb)
- [test/models/snaptrade_item_oauth_test.rb](test/models/snaptrade_item_oauth_test.rb)
- [test/system/settings_test.rb](test/system/settings_test.rb)

</details>



This page describes how Sure fetches, stores, and maintains market data — specifically security (stock/crypto) prices, currency exchange rates, and property valuations. It covers the provider abstraction layer, the supported data providers (TwelveData, Yahoo Finance, Tiingo, RentCast, etc.), the import pipeline for market data, and the registry system for provider selection.

For how security prices are used to compute investment holdings and performance, see [Investment Trades & Holdings](5.3). For the broader provider sync architecture, see [Sync Architecture & State Machine](6.1).

---

## Provider Architecture

### The Provider Registry

All market data fetching is routed through `Provider::Registry`. It acts as a factory that instantiates the correct provider class based on configuration. [app/models/provider/registry.rb:1-19]()

**Provider Registry class relationships**

```mermaid
classDiagram
    class ProviderRegistry["Provider::Registry"] {
        +for_concept(concept) Registry
        +get_provider(name) Provider
        -twelve_data() Provider::TwelveData
        -yahoo_finance() Provider::YahooFinance
        -rentcast() Provider::Rentcast
        -realie() Provider::Realie
        -tiingo() Provider::Tiingo
        -eodhd() Provider::Eodhd
        -alpha_vantage() Provider::AlphaVantage
        -tinkoff_invest() Provider::TinkoffInvest
    }
    class ExchangeRateConcept["Provider::ExchangeRateConcept"] {
        +fetch_exchange_rate(from, to, date)
        +fetch_exchange_rates(from, to, start_date, end_date)
    }
    class SecurityConcept["Provider::SecurityConcept"] {
        +search_securities(symbol)
        +fetch_security_price(symbol, exchange, date)
        +fetch_security_prices(symbol, exchange, start, end)
    }
    class ValuationConcept["Provider::ValuationConcept"] {
        +fetch_valuation(address)
        +usage() UsageData
    }
    
    class TwelveData["Provider::TwelveData"]
    class YahooFinance["Provider::YahooFinance"]
    class Rentcast["Provider::Rentcast"]
    class Realie["Provider::Realie"]

    ProviderRegistry --> TwelveData : "instantiates"
    ProviderRegistry --> YahooFinance : "instantiates"
    ProviderRegistry --> Rentcast : "instantiates"
    ProviderRegistry --> Realie : "instantiates"

    TwelveData ..|> ExchangeRateConcept
    TwelveData ..|> SecurityConcept
    YahooFinance ..|> ExchangeRateConcept
    YahooFinance ..|> SecurityConcept
    Rentcast ..|> ValuationConcept
    Realie ..|> ValuationConcept
```

Sources: [app/models/provider/registry.rb:6-15](), [app/models/provider/registry.rb:203-216]()

The registry supports four primary market data concepts: `:exchange_rates`, `:securities`, `:llm`, and `:property_valuations`. [app/models/provider/registry.rb:6-8]()

| Concept | Available Providers |
|---|---|
| `:exchange_rates` | `twelve_data`, `yahoo_finance`, `moex_public`, `frankfurter` |
| `:securities` | `twelve_data`, `yahoo_finance`, `tiingo`, `eodhd`, `alpha_vantage`, `mfapi`, `binance_public`, `moex_public`, `tinkoff_invest` |
| `:property_valuations`| `rentcast`, `realie` |

### Configuration via Settings UI

Users can configure market data providers through the self-hosting settings page (`Settings::HostingsController`). [app/controllers/settings/hostings_controller.rb:1-55]()

**Market Data Provider Configuration Flow**

```mermaid
graph TD
    subgraph "Natural Language UI"
        UI_FX["Exchange Rate Provider Dropdown"]
        UI_SEC["Securities Provider Checklist"]
        UI_KEYS["API Key Fields"]
    end

    subgraph "Code Entity Space"
        CONTROLLER["Settings::HostingsController"]
        MODEL_SETTING["Setting (RailsSettings::Base)"]
        REGISTRY["Provider::Registry"]
    end

    UI_FX -- "selects" --> CONTROLLER
    UI_SEC -- "checks" --> CONTROLLER
    UI_KEYS -- "inputs" --> CONTROLLER

    CONTROLLER -- "updates" --> MODEL_SETTING
    MODEL_SETTING -- "provides keys to" --> REGISTRY
    
    MODEL_SETTING -- "field :exchange_rate_provider" --> MODEL_SETTING
    MODEL_SETTING -- "field :securities_providers" --> MODEL_SETTING
    MODEL_SETTING -- "update_encrypted_setting" --> MODEL_SETTING
```

Sources: [app/controllers/settings/hostings_controller.rb:81-126](), [app/models/setting.rb:59-73](), [app/views/settings/hostings/show.html.erb:21-49]()

---

## Market Data Providers

### Securities & Exchange Rates

- **Twelve Data (`Provider::TwelveData`)**: Requires an API key. Used for both FX and stocks. The system tracks usage and plan restrictions. [app/models/setting.rb:8](), [app/models/setting.rb:59-60](), [app/controllers/settings/hostings_controller.rb:41-45]()
- **Yahoo Finance (`Provider::YahooFinance`)**: Free, zero-config provider. It rotates through a pool of modern browser user-agents to avoid blocking. [app/models/provider/yahoo_finance.rb:47-53](). It includes a health check system that monitors for rate limits and availability, reporting statuses like `:healthy`, `:rate_limited`, or `:unavailable`. [app/models/provider/yahoo_finance.rb:60-69](), [app/jobs/yahoo_finance_health_check_job.rb:1-5]()
- **Regional Providers**:
    - **MFAPI**: Free provider for Indian mutual funds. [app/models/provider/registry.rb:136-138]()
    - **MOEX Public**: Free provider for Russian stocks and RUB exchange rates. [app/models/provider/registry.rb:144-147]()
    - **T-Invest (Tinkoff)**: Requires a token; provides Russian instrument data and brand logos. It is surface-visible even when not enabled for prices due to its logo utility. [app/controllers/settings/hostings_controller.rb:35-38](), [app/models/provider/registry.rb:152-158]()
- **Specialized**:
    - **Binance**: Free crypto pricing (BTC, ETH, etc.). [app/models/provider/registry.rb:140-142]()
    - **Frankfurter**: Open-source FX rates. [app/models/provider/registry.rb:148-150]()
    - **Tiingo / EODHD / Alpha Vantage**: High-fidelity securities providers requiring API keys. [app/models/provider/registry.rb:112-134]()

### Property Valuation (AVM)

Sure integrates with Automated Valuation Models (AVM) to track property values:
- **RentCast**: Requires API key. Provides property valuations and rent estimates. [app/models/setting.rb:72]()
- **Realie**: AVM provider for property valuations. [app/models/setting.rb:73]()

The `Settings::HostingsController` displays usage metrics for these providers against their monthly request caps. [app/controllers/settings/hostings_controller.rb:52-55]()

---

## Data Import & Caching

### Security Prices

The `Security::Price::Importer` class fetches historical price data and gap-fills missing dates using **Last Observation Carried Forward (LOCF)**.

- **Provisional Status**: Prices within the last 7 days are often marked provisional and are eligible for refetching to account for corrections.
- **Provider Status**: If a provider is disabled in settings, securities linked to it are marked as `offline` with reason `provider_disabled` to prevent silent fallback errors. [app/controllers/settings/hostings_controller.rb:106-110]()

### Currency Exchange Rates

`ExchangeRate::Provided` handles global FX logic. [app/models/exchange_rate/provided.rb:1-4]()

- **Lookback Logic**: If an exact date match is missing, the system looks back up to 5 days (`NEAREST_RATE_LOOKBACK_DAYS`) for a cached rate before calling the provider. [app/models/exchange_rate/provided.rb:11-27]()
- **Concurrency Control**: `import_provider_rates` uses a Redis lock (`exchange_rate_import:{pair}:{start_date}`) to prevent redundant API calls during background syncs. [app/models/exchange_rate/provided.rb:117-124]()

**Exchange Rate Data Flow**

```mermaid
sequenceDiagram
    participant App as "Financial Calculation"
    participant ERP as "ExchangeRate::Provided"
    participant Cache as "Redis/DB Cache"
    participant Provider as "Market Provider (e.g. Yahoo)"

    App->>ERP: find_or_fetch_rate(from, to, date)
    ERP->>Cache: find_by(date)
    alt Cache Hit
        Cache-->>ERP: Rate
    else Cache Miss
        ERP->>Cache: find_nearest(date - 5 days)
        alt Nearest Hit
            Cache-->>ERP: Rate
        else Full Miss
            ERP->>Provider: fetch_exchange_rate
            Provider-->>ERP: Rate Data
            ERP->>Cache: find_or_create_by!
        end
    end
    ERP-->>App: Final Rate
```

Sources: [app/models/exchange_rate/provided.rb:11-27](), [app/models/exchange_rate/provided.rb:117-140]()

---

## Brand Logos & Metadata

Sure uses **BrandFetch** to provide high-quality logos for institutions and securities. [app/models/setting.rb:35-36]()

- **Resolution**: Users can toggle high-resolution logos (120x120 vs 40x40). [app/models/setting.rb:38-39]()
- **URL Transformation**: The system rewrites stored BrandFetch URLs on-the-fly to match the current resolution setting via `Setting.transform_brand_fetch_url`. [app/models/setting.rb:51-56]()
- **Encryption**: Sensitive API keys for all providers (TwelveData, Tiingo, RentCast, etc.) are encrypted at rest using `ActiveSupport::MessageEncryptor` via the `EncryptedSettingFields` module. [app/models/setting.rb:82-132]()

Sources: [app/models/setting.rb:35-56](), [app/models/setting.rb:82-132]()

---

## Adding New Securities Price Providers

To add a new provider for securities pricing:

1.  **Create Provider Class**: Create a new class in `app/models/provider/` inheriting from `Provider` and including `SecurityConcept`.
2.  **Implement Concepts**: Implement `search_securities`, `fetch_security_price`, and `fetch_security_prices`.
3.  **Update Registry**: Register the new provider in `Provider::Registry`. [app/models/provider/registry.rb:112-158]()
4.  **Add Settings**: Add the necessary fields (like API keys) to `Setting`. [app/models/setting.rb:66-73]()
5.  **Update UI**: Add the provider to the `securities_providers` selection in the self-hosting settings view. [app/views/settings/hostings/_provider_selection.html.erb]()
6.  **Locales**: Add translations for the provider hint and name. [config/locales/views/settings/hostings/en.yml:43-59]()

Sources: [app/models/provider/registry.rb:112-158](), [app/models/setting.rb:66-73](), [config/locales/views/settings/hostings/en.yml:43-59]()

---

# Page: Automation & Intelligence

# Automation & Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/chats_controller.rb](app/controllers/chats_controller.rb)
- [app/controllers/concerns/oauth_base.rb](app/controllers/concerns/oauth_base.rb)
- [app/controllers/mcp_controller.rb](app/controllers/mcp_controller.rb)
- [app/controllers/oauth/authorizations_controller.rb](app/controllers/oauth/authorizations_controller.rb)
- [app/controllers/oauth_metadata_controller.rb](app/controllers/oauth_metadata_controller.rb)
- [app/controllers/oauth_registration_controller.rb](app/controllers/oauth_registration_controller.rb)
- [app/controllers/settings/mcp_controller.rb](app/controllers/settings/mcp_controller.rb)
- [app/javascript/controllers/clipboard_controller.js](app/javascript/controllers/clipboard_controller.js)
- [app/jobs/assistant_response_job.rb](app/jobs/assistant_response_job.rb)
- [app/jobs/enhance_provider_merchants_job.rb](app/jobs/enhance_provider_merchants_job.rb)
- [app/models/assistant.rb](app/models/assistant.rb)
- [app/models/assistant/base.rb](app/models/assistant/base.rb)
- [app/models/assistant/builtin.rb](app/models/assistant/builtin.rb)
- [app/models/assistant/configurable.rb](app/models/assistant/configurable.rb)
- [app/models/assistant/external.rb](app/models/assistant/external.rb)
- [app/models/assistant/function/get_budget.rb](app/models/assistant/function/get_budget.rb)
- [app/models/assistant/function/month_resolvable.rb](app/models/assistant/function/month_resolvable.rb)
- [app/models/assistant/function/update_budget.rb](app/models/assistant/function/update_budget.rb)
- [app/models/assistant/function/update_transaction.rb](app/models/assistant/function/update_transaction.rb)
- [app/models/assistant/responder.rb](app/models/assistant/responder.rb)
- [app/models/message.rb](app/models/message.rb)
- [app/models/provider/llm_concept.rb](app/models/provider/llm_concept.rb)
- [app/models/provider/openai.rb](app/models/provider/openai.rb)
- [app/models/provider/openai/auto_categorizer.rb](app/models/provider/openai/auto_categorizer.rb)
- [app/models/provider/openai/auto_merchant_detector.rb](app/models/provider/openai/auto_merchant_detector.rb)
- [app/models/provider/openai/provider_merchant_enhancer.rb](app/models/provider/openai/provider_merchant_enhancer.rb)
- [app/models/user_message.rb](app/models/user_message.rb)
- [app/views/budgets/_budget_header.html.erb](app/views/budgets/_budget_header.html.erb)
- [app/views/budgets/_picker.html.erb](app/views/budgets/_picker.html.erb)
- [app/views/invite_codes/_invite_code.html.erb](app/views/invite_codes/_invite_code.html.erb)
- [app/views/invite_codes/index.html.erb](app/views/invite_codes/index.html.erb)
- [app/views/reports/_period_picker.html.erb](app/views/reports/_period_picker.html.erb)
- [app/views/settings/hostings/_assistant_settings.html.erb](app/views/settings/hostings/_assistant_settings.html.erb)
- [app/views/settings/mcp/show.html.erb](app/views/settings/mcp/show.html.erb)
- [config/locales/defaults/en.yml](config/locales/defaults/en.yml)
- [config/locales/views/invite_codes/en.yml](config/locales/views/invite_codes/en.yml)
- [db/migrate/20260218120001_add_assistant_type_to_families.rb](db/migrate/20260218120001_add_assistant_type_to_families.rb)
- [test/controllers/mcp_controller_test.rb](test/controllers/mcp_controller_test.rb)
- [test/controllers/oauth_registration_controller_test.rb](test/controllers/oauth_registration_controller_test.rb)
- [test/models/assistant/function/get_budget_test.rb](test/models/assistant/function/get_budget_test.rb)
- [test/models/assistant/function/get_transactions_test.rb](test/models/assistant/function/get_transactions_test.rb)
- [test/models/assistant/function/update_budget_test.rb](test/models/assistant/function/update_budget_test.rb)
- [test/models/assistant/function/update_transaction_test.rb](test/models/assistant/function/update_transaction_test.rb)
- [test/models/assistant_test.rb](test/models/assistant_test.rb)
- [test/models/provider/openai_test.rb](test/models/provider/openai_test.rb)
- [test/models/provider/registry_test.rb](test/models/provider/registry_test.rb)
- [test/vcr_cassettes/openai/chat/basic_response.yml](test/vcr_cassettes/openai/chat/basic_response.yml)
- [test/vcr_cassettes/openai/chat/basic_streaming_response.yml](test/vcr_cassettes/openai/chat/basic_streaming_response.yml)
- [test/vcr_cassettes/openai/chat/function_calls.yml](test/vcr_cassettes/openai/chat/function_calls.yml)
- [test/vcr_cassettes/openai/chat/streaming_function_calls.yml](test/vcr_cassettes/openai/chat/streaming_function_calls.yml)

</details>



This page documents the automation and intelligence features that reduce manual data entry and improve financial insights. These features include rule-based automation for transaction categorization, AI-powered classification, a natural language chat interface supporting multiple backends, and external agents via the Model Context Protocol (MCP).

For details on specific rule configurations and auto-categorization behavior, see [Rules & Auto-Categorization](#7.1). For AI chat assistant capabilities, Langfuse observability, and the wealth agent harness, see [AI Chat Assistant](#7.2). For vector store and document processing, see [Vector Store & Document Intelligence](#7.3). For the proactive insight generation system, see [Financial Insights](#5.9).

## Overview

The application provides two layers of automation:

1.  **Rule-based automation**: Deterministic pattern matching for transaction categorization, merchant detection, and data modification based on user-defined rules [app/models/rule.rb:1-10]().
2.  **AI-powered features**: Machine learning classification via LLMs (OpenAI/Anthropic), a natural language chat interface, and document intelligence for processing bank statements.

Both systems utilize the `Enrichable` concern to manage data updates, ensuring that user-modified attributes are "locked" and never overwritten by automated processes [app/models/concerns/enrichable.rb:1-12]().

## Automation Architecture

The automation system processes transactions through a pipeline that applies rules and optionally invokes AI-based classification. Rules are evaluated against a `matching_resources_scope` defined in the `Rule` model [app/models/rule.rb:131-145](). AI tasks like categorization and merchant detection are routed through the `Provider::Registry` [app/models/provider/registry.rb:1-30]().

### High-Level Automation Flow

The following diagram illustrates how a transaction moves from creation to classification, highlighting the transition from the "Natural Language Space" (descriptions/AI logic) to "Code Entity Space" (Jobs/Models).

```mermaid
graph TB
    NEW_TXN["New Transaction<br/>(Entry Model)"]
    RULE_CHECK{"Rules<br/>Exist?"}
    APPLY_RULES["Rule#apply<br/>(app/models/rule.rb)"]
    AUTO_CAT_JOB["AutoCategorizeJob<br/>(Background Job)"]
    AUTO_CAT["Provider::Openai#auto_categorize<br/>(app/models/provider/openai.rb)"]
    MERCHANT_JOB["AutoDetectMerchantsJob<br/>(Background Job)"]
    MERCHANT_DETECT["Provider::Openai#auto_detect_merchants<br/>(app/models/provider/openai.rb)"]
    COMPLETE["Transaction<br/>Classified"]

    NEW_TXN --> RULE_CHECK
    RULE_CHECK -->|"Yes"| APPLY_RULES
    RULE_CHECK -->|"No"| AUTO_CAT_JOB
    APPLY_RULES --> MERCHANT_JOB
    AUTO_CAT_JOB --> AUTO_CAT
    AUTO_CAT --> MERCHANT_JOB
    MERCHANT_JOB --> MERCHANT_DETECT
    MERCHANT_DETECT --> COMPLETE
```

**Sources:** [app/models/rule.rb:78-103](), [app/models/rule.rb:131-145](), [app/models/provider/openai.rb:132-166]()

## Rule System

Rules allow users to automate actions (like setting categories or tags) based on conditions. Rules are managed via the `RulesController` [app/controllers/rules_controller.rb:1]() and utilize `Rule::ConditionFilter` and `Rule::ActionExecutor` registries to define behavior.

### Rule Components

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Rule** | `Rule` | Top-level container for logic and resource type [app/models/rule.rb:1](). |
| **Condition** | `Rule::Condition` | Criteria for matching (e.g., `transaction_name`) [app/models/rule/condition.rb:1](). |
| **Action** | `Rule::Action` | Operation to perform (e.g., `set_transaction_category`) [app/models/rule/action.rb:1](). |
| **Run** | `RuleRun` | Execution history tracking processed counts [app/controllers/rules_controller.rb:17-23](). |

The system supports compound logic (AND/OR) for complex filtering [app/models/rule.rb:162-172]() and provides cost estimations for AI-based rule actions before they are applied [app/controllers/rules_controller.rb:74-79]().

**Sources:** [app/models/rule.rb:1-170](), [app/controllers/rules_controller.rb:66-81]()

## AI Chat Assistant & MCP

The AI chat assistant provides conversational financial insights and can be extended to external agents via the Model Context Protocol (MCP).

### Assistant Implementation & MCP Integration

The system uses an assistant implementation determined by the `Assistant` module's registry [app/models/assistant.rb:4-7](). External agents (like Claude Desktop) can connect via the `McpController`, which implements the JSON-RPC 2.0 protocol [app/controllers/mcp_controller.rb:18-38](). Dynamic client registration for MCP is handled by `OauthRegistrationController` [app/controllers/oauth_registration_controller.rb:17-77]().

```mermaid
classDiagram
    class Assistant {
        <<module>>
        +for_chat(chat)
        +function_classes(user)
    }
    class Assistant_Function ["Assistant::Function"] {
        +GetTransactions
        +GetAccounts
        +ImportBankStatement
        +CreateGoal
    }
    class McpController {
        +handle()
        +handle_tools_list()
        +handle_tools_call()
    }
    class OauthRegistrationController {
        +create()
    }
    Assistant --> Assistant_Function : "defines tools for"
    McpController --> Assistant : "queries function_classes"
    McpController ..> Doorkeeper : "authenticates via OAuth"
    OauthRegistrationController ..> Doorkeeper : "registers dynamic clients"
```

**Sources:** [app/models/assistant.rb:1-77](), [app/controllers/oauth_registration_controller.rb:1-94](), [app/controllers/mcp_controller.rb:1-116]()

### Function Calling & Tools
The assistant executes specific tools to interact with the ledger. These tools are shared between the built-in chat and the `/mcp` endpoint [app/models/assistant.rb:38-42]().
*   **Standard Tools**: `GetTransactions`, `GetAccounts`, `GetBudget`, `ImportBankStatement`, `CreateGoal` [app/models/assistant.rb:43-63]().
*   **Preview Tools**: `UploadAccountStatement`, `RecordValuation`, `GetInsights` (gated by `preview_features_enabled?`) [app/models/assistant.rb:14-22]().
*   **External Access**: Authentication is handled via Doorkeeper bearer tokens [app/controllers/mcp_controller.rb:128-138]() or the `MCP_API_TOKEN` environment variable [app/controllers/mcp_controller.rb:140-157]().

**Sources:** [app/models/assistant.rb:38-67](), [app/controllers/mcp_controller.rb:82-112](), [test/models/assistant_test.rb:6-20]()

## Usage & Cost Monitoring

The application tracks LLM usage to provide transparency into costs and token consumption across different operations (chat, auto-categorization, insights).

*   **Token Budgeting**: Providers like OpenAI calculate context windows and max response tokens to prevent API truncation [app/models/provider/openai.rb:71-96]().
*   **Batch Processing**: Operations like `auto_categorize` slice transaction lists to fit within LLM input token limits [app/models/provider/openai.rb:124-130]().
*   **Observability**: Langfuse traces are created for core AI operations to monitor input/output and performance [app/models/provider/openai.rb:142-162]().

**Sources:** [app/models/provider/openai.rb:71-166](), [app/models/assistant/responder.rb:27-57]()

## Configuration

### LLM & Assistant Settings
Users can configure AI behavior via environment variables or the application settings UI.

| Setting | Source | Description |
| :--- | :--- | :--- |
| **Assistant Type** | `ASSISTANT_TYPE` | Choice between `builtin` or `external` [app/models/assistant.rb:73](). |
| **MCP Token** | `MCP_API_TOKEN` | Bearer token for environment-based agent access [app/controllers/mcp_controller.rb:141](). |
| **MCP User** | `MCP_USER_EMAIL` | Maps external agent requests to a specific user [app/controllers/mcp_controller.rb:148](). |
| **OpenAI Model** | `OPENAI_MODEL` | The effective model used for OpenAI calls [app/models/provider/openai.rb:13-15](). |

**Sources:** [app/models/assistant.rb:71-76](), [app/controllers/mcp_controller.rb:118-157](), [app/models/provider/openai.rb:7-15]()

---

# Page: Rules & Auto-Categorization

# Rules & Auto-Categorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/rules_controller.rb](app/controllers/rules_controller.rb)
- [app/jobs/auto_categorize_job.rb](app/jobs/auto_categorize_job.rb)
- [app/jobs/auto_detect_merchants_job.rb](app/jobs/auto_detect_merchants_job.rb)
- [app/jobs/clear_ai_cache_job.rb](app/jobs/clear_ai_cache_job.rb)
- [app/jobs/rule_job.rb](app/jobs/rule_job.rb)
- [app/models/concerns/enrichable.rb](app/models/concerns/enrichable.rb)
- [app/models/family/auto_categorizer.rb](app/models/family/auto_categorizer.rb)
- [app/models/family/auto_merchant_detector.rb](app/models/family/auto_merchant_detector.rb)
- [app/models/rule.rb](app/models/rule.rb)
- [app/models/rule/action_executor/exclude_transaction.rb](app/models/rule/action_executor/exclude_transaction.rb)
- [app/models/rule/action_executor/set_investment_activity_label.rb](app/models/rule/action_executor/set_investment_activity_label.rb)
- [app/models/rule/action_executor/set_transaction_category.rb](app/models/rule/action_executor/set_transaction_category.rb)
- [app/models/rule/action_executor/set_transaction_merchant.rb](app/models/rule/action_executor/set_transaction_merchant.rb)
- [app/models/rule/action_executor/set_transaction_name.rb](app/models/rule/action_executor/set_transaction_name.rb)
- [app/models/rule/action_executor/set_transaction_tags.rb](app/models/rule/action_executor/set_transaction_tags.rb)
- [app/models/rule/condition.rb](app/models/rule/condition.rb)
- [app/models/rule/condition_filter.rb](app/models/rule/condition_filter.rb)
- [app/models/rule/condition_filter/transaction_account.rb](app/models/rule/condition_filter/transaction_account.rb)
- [app/models/rule/condition_filter/transaction_merchant.rb](app/models/rule/condition_filter/transaction_merchant.rb)
- [app/models/rule/condition_filter/unsupported.rb](app/models/rule/condition_filter/unsupported.rb)
- [app/models/rule/registry/transaction_resource.rb](app/models/rule/registry/transaction_resource.rb)
- [app/models/rule_run.rb](app/models/rule_run.rb)
- [app/views/accounts/_logo.html.erb](app/views/accounts/_logo.html.erb)
- [app/views/rules/_rule.html.erb](app/views/rules/_rule.html.erb)
- [app/views/rules/confirm.html.erb](app/views/rules/confirm.html.erb)
- [app/views/rules/index.html.erb](app/views/rules/index.html.erb)
- [app/views/settings/ai_prompts/show.html.erb](app/views/settings/ai_prompts/show.html.erb)
- [app/views/settings/hostings/_brand_fetch_settings.html.erb](app/views/settings/hostings/_brand_fetch_settings.html.erb)
- [app/views/settings/llm_usages/show.html.erb](app/views/settings/llm_usages/show.html.erb)
- [config/locales/models/rule/en.yml](config/locales/models/rule/en.yml)
- [config/locales/views/rules/ca.yml](config/locales/views/rules/ca.yml)
- [config/locales/views/rules/de.yml](config/locales/views/rules/de.yml)
- [config/locales/views/rules/en.yml](config/locales/views/rules/en.yml)
- [config/locales/views/rules/es.yml](config/locales/views/rules/es.yml)
- [config/locales/views/rules/nb.yml](config/locales/views/rules/nb.yml)
- [config/locales/views/rules/ro.yml](config/locales/views/rules/ro.yml)
- [config/locales/views/rules/tr.yml](config/locales/views/rules/tr.yml)
- [db/migrate/20260616120000_normalize_rule_condition_types.rb](db/migrate/20260616120000_normalize_rule_condition_types.rb)
- [test/controllers/rules_controller_test.rb](test/controllers/rules_controller_test.rb)
- [test/jobs/auto_categorize_job_test.rb](test/jobs/auto_categorize_job_test.rb)
- [test/jobs/auto_detect_merchants_job_test.rb](test/jobs/auto_detect_merchants_job_test.rb)
- [test/jobs/clear_ai_cache_job_test.rb](test/jobs/clear_ai_cache_job_test.rb)
- [test/jobs/rule_job_test.rb](test/jobs/rule_job_test.rb)
- [test/models/family/auto_categorizer_test.rb](test/models/family/auto_categorizer_test.rb)
- [test/models/family/auto_merchant_detector_test.rb](test/models/family/auto_merchant_detector_test.rb)
- [test/models/rule/action_test.rb](test/models/rule/action_test.rb)
- [test/models/rule/condition_test.rb](test/models/rule/condition_test.rb)
- [test/models/rule_run_test.rb](test/models/rule_run_test.rb)
- [test/models/rule_test.rb](test/models/rule_test.rb)
- [test/system/rules_test.rb](test/system/rules_test.rb)
- [test/system/settings/ai_prompts_test.rb](test/system/settings/ai_prompts_test.rb)

</details>



## Purpose and Scope

This document details Sure's rule-based automation system, which enables automatic categorization, merchant detection, and metadata assignment for transactions. The system uses a flexible pattern-matching engine to reduce manual data entry by applying user-defined logic to incoming financial data.

For information about manual transaction management, see [Transaction Management (5.2)](). For the underlying data structures, see [Entry System (3.2)]().

---

## System Architecture

The rule system is built on a decoupled architecture consisting of a central `Rule` model, condition filters for matching, and action executors for modification.

### Key Components

| Component | Class / Namespace | Responsibility |
| :--- | :--- | :--- |
| **Rule Model** | `Rule` | Persistence of rule configuration, conditions, and actions. [app/models/rule.rb:1-37]() |
| **Registry** | `Rule::Registry` | Defines the valid universe of filters and actions for a resource. [app/models/rule/registry/transaction_resource.rb:1-50]() |
| **Conditions** | `Rule::Condition` | Logic for matching transactions using operators (e.g., `=`, `like`, `>`). [app/models/rule/condition.rb:1-15]() |
| **Actions** | `Rule::Action` | Logic for modifying transactions via specific executors. [app/models/rule/action.rb:1-12]() |
| **Execution** | `RuleJob` / `RuleRun` | Background processing via Sidekiq and historical tracking of modifications. [app/models/rule.rb:105-107](), [app/models/rule_run.rb:1-10]() |

### Data Flow: Rule Application

The following diagram illustrates how a `Rule` interacts with `Entry` and `Transaction` entities during execution.

**Rule Execution Pipeline**

```mermaid
graph TD
    subgraph "RuleEngine[app/models/rule.rb]"
        Rule["Rule Instance"]
        Registry["Rule::Registry::TransactionResource"]
        Scope["matching_resources_scope"]
    end

    subgraph "ConditionLogic[app/models/rule/condition.rb]"
        Cond["Rule::Condition"]
        Filter["Rule::ConditionFilter"]
    end

    subgraph "ActionLogic[app/models/rule/action.rb]"
        Action["Rule::Action"]
        Executor["Rule::ActionExecutor"]
    end

    subgraph "DataEntities[app/models/transaction.rb]"
        Entry["Entry Record"]
        Txn["Transaction (Entryable)"]
        Enrichable["Enrichable Concern"]
    end

    Rule --> Registry
    Registry --> Scope
    Scope --> Cond
    Cond --> Filter
    Filter -- "SQL Query" --> Entry
    
    Rule --> Action
    Action --> Executor
    Executor -- "enrich_attributes" --> Txn
    Txn -- "uses" --> Enrichable
```
**Sources:** [app/models/rule.rb:30-37](), [app/models/rule/registry/transaction_resource.rb:1-44](), [app/models/rule/action.rb:1-30](), [app/models/concerns/enrichable.rb:12-15]()

---

## Rule Definition

### Resource Scoping
Rules are currently implemented for the `transaction` resource type. The scope of a rule is defined by its `effective_date` and visibility. It excludes split parent transactions via `Entry.excluding_split_parents` and filters by the family's transactions starting from the `effective_date`. [app/models/rule/registry/transaction_resource.rb:18-20]()

**Sources:** [app/models/rule/registry/transaction_resource.rb:18-20]()

### Condition Filters
Conditions use `Rule::ConditionFilter` subclasses to generate SQL fragments. Supported filters include:
- **Transaction Attributes**: Name, Amount, Type (Income/Expense/Transfer), Details (JSON `extra` payload), Notes. [app/models/rule/registry/transaction_resource.rb:2-12]()
- **Relational Attributes**: Merchant, Category, Account, Tag. [app/models/rule/registry/transaction_resource.rb:6-11]()

Compound conditions (AND/OR) are supported but cannot be nested. [app/models/rule.rb:161-172](), [test/models/rule/condition_test.rb:94-146]()

The system handles text normalization by trimming and replacing multiple spaces with single spaces during SQL generation to ensure robust matching. [app/models/rule/condition_filter.rb:103-113]()

**Sources:** [app/models/rule/registry/transaction_resource.rb:2-12](), [app/models/rule.rb:161-172](), [test/models/rule/condition_test.rb:94-146](), [app/models/rule/condition_filter.rb:103-113]()

### Action Executors
Actions are carried out by `Rule::ActionExecutor` subclasses. They interact with the `Enrichable` concern to update fields while respecting user locks.

| Action Type | Implementation Class | Target Field |
| :--- | :--- | :--- |
| Set Category | `Rule::ActionExecutor::SetTransactionCategory` | `category_id` |
| Set Merchant | `Rule::ActionExecutor::SetTransactionMerchant` | `merchant_id` |
| Set Name | `Rule::ActionExecutor::SetTransactionName` | `entries.name` |
| Set Tags | `Rule::ActionExecutor::SetTransactionTags` | `tag_ids` |
| Exclude | `Rule::ActionExecutor::ExcludeTransaction` | `excluded` |
| Transfer | `Rule::ActionExecutor::SetAsTransferOrPayment` | `transfer_id` / `kind` |
| Investment Label | `Rule::ActionExecutor::SetInvestmentActivityLabel` | `investment_activity_label` |
| Auto-Categorize | `Rule::ActionExecutor::AutoCategorize` | `category_id` |
| Auto-Detect Merchants | `Rule::ActionExecutor::AutoDetectMerchants` | `merchant_id` |
| Send Notification | `Rule::ActionExecutor::SendEmailNotification` | N/A (External) |

**Sources:** [app/models/rule/registry/transaction_resource.rb:26-44](), [test/models/rule/action_test.rb:22-222](), [app/models/rule/action_executor/set_transaction_category.rb:1-30]()

---

## Auto-Categorization & AI Intelligence

Sure integrates Large Language Models (LLMs) to provide "smart" categorization and merchant detection via specialized services.

### AI Intelligence Workflow

The following diagram maps the high-level AI automation logic to the specific code entities responsible for interacting with LLM providers.

**AI Automation Entity Map**

```mermaid
graph LR
    subgraph "AIServices[app/models/family/]"
        AC["Family::AutoCategorizer"]
        AMD["Family::AutoMerchantDetector"]
    end

    subgraph "LLMBridge[app/models/provider/]"
        Registry["Provider::Registry"]
        OpenAI["Provider::Openai"]
    end

    subgraph "Persistence[app/models/]"
        DataEnrichment["DataEnrichment (source: 'ai')"]
        Txn["Transaction"]
        LlmUsage["LlmUsage"]
    end

    AC -- "preferred_llm_provider" --> Registry
    AMD -- "preferred_llm_provider" --> Registry
    Registry -- "routes to" --> OpenAI
    
    AC -- "enrich_attribute(:category_id)" --> Txn
    AMD -- "enrich_attribute(:merchant_id)" --> Txn
    Txn -- "has_many" --> DataEnrichment
    OpenAI -- "tracks usage" --> LlmUsage
```
**Sources:** [app/models/family/auto_categorizer.rb:63-65](), [app/models/family/auto_merchant_detector.rb:64-70](), [app/models/concerns/enrichable.rb:184-194]()

### AI-Enabled Actions
If an LLM provider is configured (checking for OpenAI), the `TransactionResource` registry enables two additional executors:
1. `AutoCategorize`: Invokes `Family::AutoCategorizer` to map transaction descriptions to the family's existing category tree. [app/models/family/auto_categorizer.rb:9-55]()
2. `AutoDetectMerchants`: Invokes `Family::AutoMerchantDetector` to identify merchants and link them to transactions. [app/models/family/auto_merchant_detector.rb:9-59]()

### AI Cost Estimation & Usage
When rules involving AI are applied or confirmed, the system estimates potential costs based on the number of transactions and the active LLM model. [app/controllers/rules_controller.rb:68-80](), [app/controllers/rules_controller.rb:112-123]()

Detailed usage tracking is available in the `LlmUsage` dashboard, which tracks:
- **Operations**: `auto_categorize`, `auto_detect_merchants`, etc. [app/views/settings/llm_usages/show.html.erb:124-126]()
- **Metrics**: Total tokens, prompt/completion split, and financial cost per request. [app/views/settings/llm_usages/show.html.erb:24-67]()
- **Models**: Usage breakdown by specific LLM model (e.g., `gpt-4o`). [app/views/settings/llm_usages/show.html.erb:87-101]()

**Sources:** [app/models/rule/registry/transaction_resource.rb:38-44](), [app/controllers/rules_controller.rb:68-123](), [app/views/settings/llm_usages/show.html.erb:23-101]()

### AI Cache Management
To prevent redundant API costs, AI-applied attributes are logged as `DataEnrichment` records with `source: "ai"`. [app/models/concerns/enrichable.rb:184-194]() 
- **Resetting**: Users can reset the AI cache via `ClearAiCacheJob`. This calls `record.clear_ai_cache`, which only unlocks attributes if the current value still matches the original AI-set value. [app/models/concerns/enrichable.rb:156-181]()

**Sources:** [app/models/concerns/enrichable.rb:156-181](), [app/controllers/rules_controller.rb:131-134]()

---

## Transaction Protection: The Enrichable Concern

The `Enrichable` module is a core concern that ensures automated rules do not overwrite manual user changes.

### Locked Attributes
When a user manually edits a field, that attribute is stored in the `locked_attributes` JSONB column. [app/models/concerns/enrichable.rb:133-135]()

- **Locking**: The `enrich_attributes` method checks `locked?(attr_key)` before applying any updates. [app/models/concerns/enrichable.rb:66-68]()
- **Persistence**: Once an attribute is locked, it remains locked until explicitly unlocked, preventing future rule runs from reverting user intent. [app/models/concerns/enrichable.rb:141-143]()
- **Bypassing**: An explicit "Re-apply" from the UI can pass `ignore_attribute_locks: true` to force updates even on locked fields. [app/models/concerns/enrichable.rb:63](), [test/models/rule/action_test.rb:41-54]()

**Sources:** [app/models/concerns/enrichable.rb:12-199](), [test/models/rule/action_test.rb:41-54]()

---

## User Interface & Interaction

### Rule Presentation
Rules are displayed using a human-readable `IF / THEN / FOR` syntax. [app/views/rules/_rule.html.erb:11-63]()
- **IF**: Renders the `displayed_condition` (e.g., "IF transaction name like Starbucks"). [app/views/rules/_rule.html.erb:13-27]()
- **THEN**: Shows the primary action and a count of additional actions (e.g., "THEN set category to Coffee and 1 more action"). [app/views/rules/_rule.html.erb:30-49]()
- **FOR**: Defines the temporal scope (e.g., "FOR transactions on or after Jan 1, 2024"). [app/views/rules/_rule.html.erb:50-63]()

### Execution History
The `RulesController` tracks `recent_runs` via the `RuleRun` model. The UI displays:
- **Execution Type**: Manual vs. Scheduled. [app/views/rules/index.html.erb:142-146]()
- **Transaction Counts**: Queued, Processed, Modified, and Blocked (due to attribute locks). [app/views/rules/index.html.erb:127-132]()
- **Status**: Pending, Success, or Failed. [app/views/rules/index.html.erb:149-154]()

**Sources:** [app/views/rules/_rule.html.erb:1-81](), [app/views/rules/index.html.erb:103-160](), [app/controllers/rules_controller.rb:16-23]()

---

## Technical Constraints

- **Compound Limitations**: To maintain system performance and prevent logical loops, compound conditions cannot be nested. [app/models/rule.rb:162-172]()
- **Normalization**: Name-based matching performs whitespace normalization (using PostgreSQL `BTRIM` and `REGEXP_REPLACE`) to ensure that minor string variations do not break pattern matching. [app/models/rule/condition_filter.rb:103-113]()
- **Uniqueness**: Rules cannot contain duplicate action types (e.g., two different "Set Category" actions). [app/models/rule.rb:155-159]()

**Sources:** [app/models/rule.rb:147-172](), [app/models/rule/condition_filter.rb:103-113]()

---

# Page: AI Chat Assistant

# AI Chat Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/chats_controller.rb](app/controllers/chats_controller.rb)
- [app/controllers/concerns/oauth_base.rb](app/controllers/concerns/oauth_base.rb)
- [app/controllers/mcp_controller.rb](app/controllers/mcp_controller.rb)
- [app/controllers/messages_controller.rb](app/controllers/messages_controller.rb)
- [app/controllers/oauth/authorizations_controller.rb](app/controllers/oauth/authorizations_controller.rb)
- [app/controllers/oauth_metadata_controller.rb](app/controllers/oauth_metadata_controller.rb)
- [app/controllers/oauth_registration_controller.rb](app/controllers/oauth_registration_controller.rb)
- [app/controllers/settings/mcp_controller.rb](app/controllers/settings/mcp_controller.rb)
- [app/controllers/tags_controller.rb](app/controllers/tags_controller.rb)
- [app/helpers/custom_confirm.rb](app/helpers/custom_confirm.rb)
- [app/javascript/controllers/chat_controller.js](app/javascript/controllers/chat_controller.js)
- [app/javascript/controllers/clipboard_controller.js](app/javascript/controllers/clipboard_controller.js)
- [app/jobs/assistant_response_job.rb](app/jobs/assistant_response_job.rb)
- [app/jobs/enhance_provider_merchants_job.rb](app/jobs/enhance_provider_merchants_job.rb)
- [app/models/assistant.rb](app/models/assistant.rb)
- [app/models/assistant/base.rb](app/models/assistant/base.rb)
- [app/models/assistant/builtin.rb](app/models/assistant/builtin.rb)
- [app/models/assistant/configurable.rb](app/models/assistant/configurable.rb)
- [app/models/assistant/external.rb](app/models/assistant/external.rb)
- [app/models/assistant/function/get_budget.rb](app/models/assistant/function/get_budget.rb)
- [app/models/assistant/function/get_categories.rb](app/models/assistant/function/get_categories.rb)
- [app/models/assistant/function/get_holdings.rb](app/models/assistant/function/get_holdings.rb)
- [app/models/assistant/function/get_tags.rb](app/models/assistant/function/get_tags.rb)
- [app/models/assistant/function/get_transactions.rb](app/models/assistant/function/get_transactions.rb)
- [app/models/assistant/function/month_resolvable.rb](app/models/assistant/function/month_resolvable.rb)
- [app/models/assistant/function/update_budget.rb](app/models/assistant/function/update_budget.rb)
- [app/models/assistant/function/update_transaction.rb](app/models/assistant/function/update_transaction.rb)
- [app/models/assistant/responder.rb](app/models/assistant/responder.rb)
- [app/models/assistant_message.rb](app/models/assistant_message.rb)
- [app/models/chat.rb](app/models/chat.rb)
- [app/models/message.rb](app/models/message.rb)
- [app/models/provider/llm_concept.rb](app/models/provider/llm_concept.rb)
- [app/models/provider/openai.rb](app/models/provider/openai.rb)
- [app/models/provider/openai/auto_categorizer.rb](app/models/provider/openai/auto_categorizer.rb)
- [app/models/provider/openai/auto_merchant_detector.rb](app/models/provider/openai/auto_merchant_detector.rb)
- [app/models/provider/openai/provider_merchant_enhancer.rb](app/models/provider/openai/provider_merchant_enhancer.rb)
- [app/models/tag.rb](app/models/tag.rb)
- [app/models/user_message.rb](app/models/user_message.rb)
- [app/views/budgets/_budget_header.html.erb](app/views/budgets/_budget_header.html.erb)
- [app/views/budgets/_picker.html.erb](app/views/budgets/_picker.html.erb)
- [app/views/chats/_chat.html.erb](app/views/chats/_chat.html.erb)
- [app/views/chats/_chat_nav.html.erb](app/views/chats/_chat_nav.html.erb)
- [app/views/chats/edit.html.erb](app/views/chats/edit.html.erb)
- [app/views/chats/index.html.erb](app/views/chats/index.html.erb)
- [app/views/chats/new.html.erb](app/views/chats/new.html.erb)
- [app/views/chats/show.html.erb](app/views/chats/show.html.erb)
- [app/views/invite_codes/_invite_code.html.erb](app/views/invite_codes/_invite_code.html.erb)
- [app/views/invite_codes/index.html.erb](app/views/invite_codes/index.html.erb)
- [app/views/reports/_period_picker.html.erb](app/views/reports/_period_picker.html.erb)
- [app/views/settings/hostings/_assistant_settings.html.erb](app/views/settings/hostings/_assistant_settings.html.erb)
- [app/views/settings/mcp/show.html.erb](app/views/settings/mcp/show.html.erb)
- [app/views/shared/_demo_warning.html.erb](app/views/shared/_demo_warning.html.erb)
- [config/locales/defaults/en.yml](config/locales/defaults/en.yml)
- [config/locales/views/invite_codes/en.yml](config/locales/views/invite_codes/en.yml)
- [config/locales/views/messages/en.yml](config/locales/views/messages/en.yml)
- [db/migrate/20260218120001_add_assistant_type_to_families.rb](db/migrate/20260218120001_add_assistant_type_to_families.rb)
- [db/migrate/20260727120000_add_family_name_index_to_tags_and_categories.rb](db/migrate/20260727120000_add_family_name_index_to_tags_and_categories.rb)
- [test/controllers/mcp_controller_test.rb](test/controllers/mcp_controller_test.rb)
- [test/controllers/messages_controller_test.rb](test/controllers/messages_controller_test.rb)
- [test/controllers/oauth_registration_controller_test.rb](test/controllers/oauth_registration_controller_test.rb)
- [test/models/assistant/function/get_budget_test.rb](test/models/assistant/function/get_budget_test.rb)
- [test/models/assistant/function/get_categories_test.rb](test/models/assistant/function/get_categories_test.rb)
- [test/models/assistant/function/get_tags_test.rb](test/models/assistant/function/get_tags_test.rb)
- [test/models/assistant/function/get_transactions_test.rb](test/models/assistant/function/get_transactions_test.rb)
- [test/models/assistant/function/update_budget_test.rb](test/models/assistant/function/update_budget_test.rb)
- [test/models/assistant/function/update_transaction_test.rb](test/models/assistant/function/update_transaction_test.rb)
- [test/models/assistant_message_test.rb](test/models/assistant_message_test.rb)
- [test/models/assistant_test.rb](test/models/assistant_test.rb)
- [test/models/chat_test.rb](test/models/chat_test.rb)
- [test/models/provider/openai_test.rb](test/models/provider/openai_test.rb)
- [test/models/provider/registry_test.rb](test/models/provider/registry_test.rb)
- [test/vcr_cassettes/openai/chat/basic_response.yml](test/vcr_cassettes/openai/chat/basic_response.yml)
- [test/vcr_cassettes/openai/chat/basic_streaming_response.yml](test/vcr_cassettes/openai/chat/basic_streaming_response.yml)
- [test/vcr_cassettes/openai/chat/function_calls.yml](test/vcr_cassettes/openai/chat/function_calls.yml)
- [test/vcr_cassettes/openai/chat/streaming_function_calls.yml](test/vcr_cassettes/openai/chat/streaming_function_calls.yml)

</details>



## Purpose and Scope

The AI Chat Assistant provides users with conversational access to their financial data through natural language queries. It supports two primary execution modes: a **Builtin** assistant that calls internal tools directly via an OpenAI-compatible or Anthropic provider, and an **External** assistant that delegates conversations to remote agents via the Model Context Protocol (MCP). [app/models/assistant.rb:4-7](), [app/models/assistant/builtin.rb:1-10](), [app/models/assistant/external.rb:1-10]()

Beyond the chat interface, the AI infrastructure powers background automation for transaction categorization and merchant detection. These background tasks utilize the configured OpenAI-compatible provider to ensure reliable structured output via JSON schemas. [app/models/provider/openai.rb:132-198](), [app/models/provider/openai/auto_categorizer.rb:1-10]()

---

## System Architecture

Sure implements a dual-pipeline AI architecture. While the Chat Assistant can be toggled between internal and external backends, background tasks (auto-categorization, merchant detection) always utilize the primary LLM provider. [app/models/assistant.rb:71-76](), [app/models/provider/openai.rb:132-166]()

### Component Interaction Flow

Interactive chat sessions are managed via the `Chat` model. When a user sends a message via `MessagesController#create`, it is saved as a `UserMessage` and the UI redirects to a "thinking" state. [app/models/chat.rb:40-48](), [app/controllers/messages_controller.rb:6-17]() The `Assistant::Responder` class orchestrates the iterative loop of sending prompts to the LLM and executing requested tool calls. [app/models/assistant/responder.rb:21-57]()

### AI Architecture Diagram

```mermaid
graph TD
    subgraph "Client_Layer"
        ChatUI["Chat UI (Stimulus chat_controller.js)"]
        ExternalAgent["External Agent (e.g. Claude Desktop)"]
    end

    subgraph "Application_Logic"
        Assistant["Assistant (Module)"]
        Builtin["Assistant::Builtin"]
        External["Assistant::External"]
        Responder["Assistant::Responder"]
        McpController["McpController"]
    end

    subgraph "Security_&_Observability"
        Pipelock["Pipelock Security Proxy (Port 8888/8889)"]
        Langfuse["Langfuse Tracing"]
    end

    subgraph "AI_Providers"
        OpenAIProvider["Provider::Openai"]
        AnthropicProvider["Provider::Anthropic"]
        LocalLLM["Local LLM (Ollama/LM Studio)"]
    end

    ChatUI -->|"POST /chats/:id/messages"| MessagesController
    MessagesController -->|"Assistant.for_chat"| Assistant
    Assistant --> Builtin
    Assistant --> External
    
    Builtin --> Responder
    Responder --> OpenAIProvider
    OpenAIProvider --> Langfuse
    
    OpenAIProvider -->|"Outbound HTTPS_PROXY"| Pipelock
    Pipelock -->|"Scanned Request"| LLM_API["LLM API (OpenAI/Anthropic)"]
    OpenAIProvider -.->|"Local URI"| LocalLLM

    ExternalAgent -->|"MCP JSON-RPC"| Pipelock
    Pipelock -->|"Inbound Scan (DLP/Injection)"| McpController
    McpController -->|"Execute Tools"| Assistant
```

**Sources:** [app/models/assistant.rb:1-23](), [app/models/assistant/responder.rb:1-11](), [app/controllers/messages_controller.rb:1-20](), [app/controllers/mcp_controller.rb:1-20]()

---

## Assistant Implementations

### 1. Builtin Assistant
The `Assistant::Builtin` implementation uses the `Assistant::Responder` to manage multi-turn conversations with tool use. It supports a configurable max tool call iteration (default 8) to prevent infinite loops. [app/models/assistant/responder.rb:8-9](), [app/models/assistant/builtin.rb:1-20]()

**Core Functions (Tools) available to the LLM:**
Sure provides a standard registry of functions exposed to both the internal assistant and external MCP agents. [app/models/assistant.rb:38-67]()

| Tool Name | Description | Source |
|-----------|-------------|--------|
| `get_transactions` | Search transactions with filters (amount, date, account, etc.) | [app/models/assistant/function/get_transactions.rb:7-38]() |
| `get_accounts` | Get account information and current balances | [app/models/assistant.rb:46]() |
| `get_budget` | Retrieve budget status and category allocations | [app/models/assistant/function/get_budget.rb:1-15]() |
| `import_bank_statement` | Triggers the AI extraction pipeline for bank statements | [app/models/assistant.rb:51]() |
| `create_goal` | Create a new financial goal | [app/models/assistant.rb:53]() |
| `get_balance_sheet` | Current assets, liabilities, and net worth | [app/models/assistant.rb:48]() |
| `update_transaction` | Modify transaction details (category, merchant, notes) | [app/models/assistant.rb:61]() |
| `update_budget` | Update budget category limits | [app/models/assistant/function/update_budget.rb:1-10]() |

### 2. External Assistant & MCP
Sure implements the **Model Context Protocol (MCP)** via `McpController`. This allows external agents to query the Sure database directly using the same toolset as the internal assistant. [app/controllers/mcp_controller.rb:1-20](), [test/controllers/mcp_controller_test.rb:4-5]()

- **Authentication:** Supports Doorkeeper-backed OAuth 2.0 (Bearer tokens) and an environment-based `MCP_API_TOKEN`. [app/controllers/mcp_controller.rb:25-50](), [test/controllers/mcp_controller_test.rb:31-50]()
- **Pipelock Integration:** Production deployments route external assistant traffic through Pipelock to scan for prompt injection and sensitive data leaks. [app/controllers/mcp_controller.rb:200-215]() (Note: Pipelock is an external sidecar service).

**Sources:** [app/controllers/mcp_controller.rb:1-60](), [app/models/assistant.rb:38-67](), [test/controllers/mcp_controller_test.rb:1-50]()

---

## Pipelock Security Proxy

Pipelock acts as a specialized security layer for AI workloads. It provides two distinct modes of operation:

1.  **Forward Proxy:** Intercepts outbound HTTPS requests from the Rails app to LLM providers. It applies destination controls and rate/budget limiting. [app/models/provider/openai.rb:21-28]()
2.  **MCP Reverse Proxy:** Scans inbound JSON-RPC traffic from external agents before it reaches the Sure `/mcp` endpoint. It detects prompt injection and tool poisoning. [app/controllers/mcp_controller.rb:183-210]()

**Sources:** [app/models/provider/openai.rb:21-34](), [app/controllers/mcp_controller.rb:183-215]()

---

## Wealth Agent Harness & Preview Tools

For users who enable `preview_features_enabled` in their preferences, the assistant gains access to a specialized set of **Provenance-First** tools. These back the "Wealth Agent Harness" workflow for high-fidelity wealth modeling. [app/models/assistant.rb:9-22](), [app/models/assistant.rb:65-66]()

| Preview Tool | Purpose | Source |
|--------------|---------|--------|
| `upload_account_statement` | Store PDF/CSV in the Statement Vault | [app/models/assistant.rb:15]() |
| `list_account_statements` | List vaulted documents and reconciliation status | [app/models/assistant.rb:16]() |
| `get_statement_coverage` | Identify temporal gaps in account history | [app/models/assistant.rb:18]() |
| `record_valuation` | Record an account's value with source citation | [app/models/assistant.rb:19]() |
| `get_insights` | Read the AI-generated insights feed | [app/models/assistant.rb:21]() |

**Sources:** [app/models/assistant.rb:9-22](), [app/models/assistant.rb:65-66](), [test/models/assistant_test.rb:6-20]()

---

## Configuration & Observability

### LLM Provider Selection
Sure supports OpenAI and Anthropic natively. The configuration priority is `ENV` > `Setting` > `DEFAULT_MODEL`. [app/models/provider/openai.rb:11-15](), [app/models/chat.rb:60-72]()

- **Cloud Inference:** Supports OpenAI (GPT-4/5/o1/o3) and Anthropic (Claude 3/3.5). [app/models/provider/openai.rb:7-9](), [app/models/chat.rb:60-72]()
- **Local Inference:** Supports OpenAI-compatible providers (Ollama, LM Studio) via `uri_base` configuration. [app/models/provider/openai.rb:21-34]()

### Token Budgeting & Timeouts
To support local models with limited context, Sure provides explicit token budget knobs. [app/models/provider/openai.rb:75-130]()
- **Context Window:** Total tokens available. [app/models/provider/openai.rb:75-79]()
- **AI_RESPONSE_TIMEOUT:** Total time for a chat turn, defaulting to 90 seconds. [app/models/chat.rb:140-162]()

### Langfuse Observability
LLM interactions are traced using Langfuse for debugging and evaluation. Traces are created for auto-categorization and merchant detection. [app/models/provider/openai.rb:142-162](), [app/models/provider/openai.rb:172-195]()

**Sources:** [app/models/provider/openai.rb:71-130](), [app/models/chat.rb:140-175](), [app/models/provider/openai.rb:142-195]()

---

## Data Flow: Natural Language to Code Entities

### 1. Builtin Chat Execution Flow
Mapping internal components from a user message to a tool execution.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserMsg["'What is my net worth?'"]
    end

    subgraph "Code_Entity_Space"
        MessagesController["MessagesController#create"]
        ChatModel["Chat (Model)"]
        AssistantResponder["Assistant::Responder"]
        LlmProvider["Provider::Openai / Provider::Anthropic"]
        GetBalanceSheet["Assistant::Function::GetBalanceSheet"]
        BalanceSheet["BalanceSheet (Service/Logic)"]
    end

    UserMsg --> MessagesController
    MessagesController -->|"Saves UserMessage"| ChatModel
    ChatModel -->|"Assistant.for_chat"| AssistantResponder
    AssistantResponder -->|"chat_response"| LlmProvider
    LlmProvider -->|"tool_calls"| AssistantResponder
    AssistantResponder -->|"call"| GetBalanceSheet
    GetBalanceSheet -->|"calculates"| BalanceSheet
    BalanceSheet -->|"JSON Result"| GetBalanceSheet
    GetBalanceSheet -->|"Observation"| AssistantResponder
    AssistantResponder -->|"Final Answer"| ChatModel
```

**Sources:** [app/controllers/messages_controller.rb:6-17](), [app/models/assistant/responder.rb:21-57](), [app/models/assistant.rb:48]()

### 2. External MCP Flow
Mapping how an external agent calls Sure via MCP.

```mermaid
graph TD
    subgraph "External_Agent_Space"
        Agent["External AI Agent"]
    end

    subgraph "Sure_MCP_Endpoint"
        McpController["McpController#create"]
        Doorkeeper["Doorkeeper::AccessToken"]
        AssistantRegistry["Assistant.function_classes"]
        ToolInstance["Assistant::Function Subclass"]
    end

    Agent -->|"JSON-RPC tools/call"| McpController
    McpController -->|"Token Auth"| Doorkeeper
    McpController -->|"Lookup Tool"| AssistantRegistry
    AssistantRegistry -->|"Instantiate"| ToolInstance
    ToolInstance -->|"Execute"| DB[(PostgreSQL)]
    DB --> ToolInstance
    ToolInstance -->|"JSON Result"| McpController
    McpController --> Agent
```

**Sources:** [app/controllers/mcp_controller.rb:1-60](), [app/models/assistant.rb:38-67](), [test/controllers/mcp_controller_test.rb:31-50]()

---

# Page: Vector Store & Document Intelligence

# Vector Store & Document Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/import/uploads_controller.rb](app/controllers/import/uploads_controller.rb)
- [app/controllers/imports_controller.rb](app/controllers/imports_controller.rb)
- [app/helpers/imports_helper.rb](app/helpers/imports_helper.rb)
- [app/javascript/controllers/auto_submit_form_controller.js](app/javascript/controllers/auto_submit_form_controller.js)
- [app/jobs/process_pdf_job.rb](app/jobs/process_pdf_job.rb)
- [app/models/account_statement/account_matcher.rb](app/models/account_statement/account_matcher.rb)
- [app/models/assistant/function/import_bank_statement.rb](app/models/assistant/function/import_bank_statement.rb)
- [app/models/family/vector_searchable.rb](app/models/family/vector_searchable.rb)
- [app/models/family_document.rb](app/models/family_document.rb)
- [app/models/import.rb](app/models/import.rb)
- [app/models/llm_usage.rb](app/models/llm_usage.rb)
- [app/models/pdf_import.rb](app/models/pdf_import.rb)
- [app/models/provider/anthropic.rb](app/models/provider/anthropic.rb)
- [app/models/provider/anthropic/auto_categorizer.rb](app/models/provider/anthropic/auto_categorizer.rb)
- [app/models/provider/anthropic/auto_merchant_detector.rb](app/models/provider/anthropic/auto_merchant_detector.rb)
- [app/models/provider/anthropic/bank_statement_extractor.rb](app/models/provider/anthropic/bank_statement_extractor.rb)
- [app/models/provider/anthropic/concerns/usage_recorder.rb](app/models/provider/anthropic/concerns/usage_recorder.rb)
- [app/models/provider/anthropic/pdf_processor.rb](app/models/provider/anthropic/pdf_processor.rb)
- [app/models/provider/anthropic/provider_merchant_enhancer.rb](app/models/provider/anthropic/provider_merchant_enhancer.rb)
- [app/models/provider/openai/concerns/usage_recorder.rb](app/models/provider/openai/concerns/usage_recorder.rb)
- [app/models/provider/openai/pdf_processor.rb](app/models/provider/openai/pdf_processor.rb)
- [app/models/provider_merchant/enhancer.rb](app/models/provider_merchant/enhancer.rb)
- [app/models/vector_store/base.rb](app/models/vector_store/base.rb)
- [app/models/vector_store/openai.rb](app/models/vector_store/openai.rb)
- [app/models/vector_store/qdrant.rb](app/models/vector_store/qdrant.rb)
- [app/views/budget_categories/_allocation_progress.erb](app/views/budget_categories/_allocation_progress.erb)
- [app/views/import/uploads/show.html.erb](app/views/import/uploads/show.html.erb)
- [app/views/imports/_import_option.html.erb](app/views/imports/_import_option.html.erb)
- [app/views/imports/_pdf_import.html.erb](app/views/imports/_pdf_import.html.erb)
- [app/views/imports/new.html.erb](app/views/imports/new.html.erb)
- [app/views/imports/summary.html.erb](app/views/imports/summary.html.erb)
- [config/locales/views/imports/en.yml](config/locales/views/imports/en.yml)
- [db/migrate/20260525120000_add_anthropic_cache_tokens_to_llm_usages.rb](db/migrate/20260525120000_add_anthropic_cache_tokens_to_llm_usages.rb)
- [db/migrate/20260820120000_add_reconciliation_to_entries.rb](db/migrate/20260820120000_add_reconciliation_to_entries.rb)
- [test/controllers/import/uploads_controller_test.rb](test/controllers/import/uploads_controller_test.rb)
- [test/controllers/imports_controller_test.rb](test/controllers/imports_controller_test.rb)
- [test/fixtures/files/imports/invalid.csv](test/fixtures/files/imports/invalid.csv)
- [test/jobs/process_pdf_job_test.rb](test/jobs/process_pdf_job_test.rb)
- [test/models/pdf_import_test.rb](test/models/pdf_import_test.rb)
- [test/models/provider/anthropic/bank_statement_extractor_test.rb](test/models/provider/anthropic/bank_statement_extractor_test.rb)
- [test/models/provider/anthropic/pdf_processor_test.rb](test/models/provider/anthropic/pdf_processor_test.rb)
- [test/models/provider/openai/pdf_processor_test.rb](test/models/provider/openai/pdf_processor_test.rb)
- [test/models/provider_merchant/enhancer_test.rb](test/models/provider_merchant/enhancer_test.rb)
- [test/system/imports_test.rb](test/system/imports_test.rb)

</details>



Sure utilizes a vector store system to enable semantic search, document retrieval, and AI-driven insights. This infrastructure supports the **PDF Import** workflow, where financial documents are processed, categorized, and stored for future reference by the AI Chat Assistant.

## Vector Store Architecture

The vector store system is designed to be provider-agnostic, supporting both local and cloud-based backends. It handles the storage of document "chunks" and their corresponding high-dimensional embeddings.

### Supported Providers
- **pgvector**: The default for self-hosted deployments. It stores embeddings directly in PostgreSQL using the `vector` extension.
- **Qdrant**: Supported as an external vector database for higher scale or managed environments via the `VectorStore::Qdrant` implementation [app/models/vector_store/qdrant.rb:1-5]().
- **OpenAI**: Support for OpenAI-managed vector stores via the `VectorStore::Openai` class [app/models/vector_store/openai.rb:1-5]().

### Data Model & Retrieval
The vector store is integrated via the `VectorStoreChunk` model (mapped to the `vector_store_chunks` table), which stores content fragments alongside their embeddings.
- **Base Implementation**: All providers inherit from `VectorStore::Base`, ensuring a consistent interface for adding, searching, and deleting vectors [app/models/vector_store/base.rb:1-10]().
- **Family Integration**: The `Family::VectorSearchable` concern provides families with the ability to upload documents and perform similarity searches across their specific data [app/models/family/vector_searchable.rb:1-15]().
- **Metadata**: Each chunk stores metadata to allow scoped retrieval by `Family` or document type, ensuring data isolation between different users.

**Sources:** [app/models/vector_store/base.rb:1-10](), [app/models/vector_store/qdrant.rb:1-5](), [app/models/vector_store/openai.rb:1-5](), [app/models/family/vector_searchable.rb:1-15]()

---

## Document Intelligence & PDF Imports

Sure uses LLMs to transform unstructured PDF documents into structured financial data. This process is managed via `PdfImport` [app/models/pdf_import.rb:1-1]() and involves document classification, transaction extraction, and row generation.

### PDF Processing Pipeline
When a user uploads a PDF, the system initiates an AI-driven workflow managed by `ProcessPdfJob` [app/jobs/process_pdf_job.rb:1-2]():

1.  **Validation**: The system verifies if the PDF is uploaded and not yet processed [app/jobs/process_pdf_job.rb:8-12]().
2.  **Classification**: `pdf_import.process_with_ai` determines the `document_type` (e.g., `bank_statement`) by calling the preferred LLM provider [app/jobs/process_pdf_job.rb:17-18]().
3.  **Vector Store Upload**: The document is uploaded to the vector store with classified type metadata [app/jobs/process_pdf_job.rb:19-19](), [app/jobs/process_pdf_job.rb:68-80]().
4.  **Extraction**: For statements, `pdf_import.extract_transactions` calls the LLM (OpenAI or Anthropic) to identify transaction data [app/jobs/process_pdf_job.rb:24-25](). Anthropic extraction is specifically handled by `Provider::Anthropic::BankStatementExtractor` [app/models/provider/anthropic/bank_statement_extractor.rb:1-10]().
5.  **Row Generation**: Extracted JSON data is converted into `Import::Row` records via `generate_rows_from_extracted_data` [app/jobs/process_pdf_job.rb:27-27]().
6.  **Direct Mapping**: PDF imports often use direct account assignments via `assign_account!` [app/models/pdf_import.rb:159-170](). This method ensures the `AccountStatement` is correctly linked to the account [app/models/pdf_import.rb:166-169]().

### Lifecycle and Cleanup
Imports are subject to background job monitoring. The `Import.clean` method reaps records stuck in `importing` or `reverting` status for over 6 hours [app/models/import.rb:13-14](). `PdfImport` implements its own `clean` logic, treating `importing` as a processing claim that can be released back to `pending` if the job is lost [app/models/pdf_import.rb:18-29]().

### Document Processing Data Flow
The following diagram illustrates how a physical file moves from a user upload into the system's financial records.

**Title: PDF Intelligence Pipeline**
```mermaid
graph TD
    User["User Upload"] -- "create_pdf_import" --> ImportsController["app/controllers/imports_controller.rb"]
    ImportsController -- "PdfImport.create_from_upload!" --> PdfImportClass["app/models/pdf_import.rb"]
    PdfImportClass -- "process_with_ai_later" --> ProcessPdfJob["app/jobs/process_pdf_job.rb"]
    
    subgraph "AI Extraction Space"
        ProcessPdfJob -- "pdf_import.process_with_ai" --> ProviderRegistry["Provider::Registry.preferred_llm_provider"]
        ProviderRegistry -- "returns" --> ProviderAnthropic["app/models/provider/anthropic.rb"]
        ProviderAnthropic -- "process_pdf" --> AnthropicPDFProcessor["app/models/provider/anthropic/pdf_processor.rb"]
        AnthropicPDFProcessor -- "extract_bank_statement" --> AnthropicExtractor["app/models/provider/anthropic/bank_statement_extractor.rb"]
    end
    
    subgraph "Persistence"
        PdfImportClass -- "has_one_attached" --> ActiveStorage["pdf_file (ActiveStorage)"]
        AnthropicExtractor -- "generates" --> ImportRow["Import::Row (Model)"]
        ImportRow -- "import!" --> Transaction["app/models/transaction.rb"]
    end
```
**Sources:** [app/models/pdf_import.rb:1-204](), [app/jobs/process_pdf_job.rb:1-95](), [app/models/provider/anthropic/bank_statement_extractor.rb:1-10](), [app/models/provider/anthropic/pdf_processor.rb:1-10](), [app/controllers/imports_controller.rb:182-193]()

---

## AI Evaluation & Intelligence Framework

To ensure high quality in auto-categorization and chat responses, Sure includes an evaluation framework and specialized intelligence handlers.

### Intelligence Backends
The system supports multiple specialized AI workflows:
1.  **Auto-Categorization**: `Family::AutoCategorizer` routes to the configured LLM provider to assign categories to transactions [app/models/family/auto_categorizer.rb:26-30](). It utilizes `enrich_attribute` to safely update transactions with an "ai" source [app/models/family/auto_categorizer.rb:44-51]().
2.  **Merchant Detection**: `Family::AutoMerchantDetector` identifies business names and URLs [app/models/family/auto_merchant_detector.rb:19-23](). It uses `Provider::Registry.preferred_llm_provider` to perform batch detection [app/models/family/auto_merchant_detector.rb:68-70]().
3.  **Merchant Enhancement**: `ProviderMerchant::Enhancer` and `Provider::Anthropic::ProviderMerchantEnhancer` enrich records with metadata and logos via BrandFetch [app/models/provider/anthropic/provider_merchant_enhancer.rb:1-10](). The `build_logo_url` method handles BrandFetch integration [app/models/family/auto_merchant_detector.rb:130-134]().

### LLM Evals CI Workflow
Sure implements an automated evaluation pipeline in GitHub Actions to test LLM performance against known datasets [.github/workflows/llm-evals.yml:1-19]().
- **Dataset Discovery**: Scans `db/eval_data/*.yml` for test cases [.github/workflows/llm-evals.yml:124-135]().
- **Matrix Testing**: Runs evaluations across multiple models and datasets [.github/workflows/llm-evals.yml:185-190]().
- **Credential Gating**: Validates API tokens and quotas before running expensive eval jobs [.github/workflows/llm-evals.yml:28-61]().

### Usage & Observability
Every AI operation is traced and recorded:
- **Langfuse Integration**: The system uses `create_langfuse_trace` to monitor LLM inputs and outputs [app/models/provider/openai.rb:116-120]().
- **Anthropic Usage Recording**: The `Provider::Anthropic::Concerns::UsageRecorder` concern tracks token usage, including `cache_creation_input_tokens` and `cache_read_input_tokens` [app/models/provider/anthropic/concerns/usage_recorder.rb:1-15]().
- **OpenAI Usage Recording**: Similarly, `Provider::Openai::Concerns::UsageRecorder` tracks tokens and costs [app/models/provider/openai/concerns/usage_recorder.rb:1-10]().
- **Usage Model**: All LLM interactions are persisted in the `LlmUsage` model [app/models/llm_usage.rb:1-5]().

**Title: AI Intelligence & Usage Monitoring**
```mermaid
graph TD
    subgraph "AI Logic"
        AutoCategorizer["app/models/family/auto_categorizer.rb"]
        AutoMerchant["app/models/family/auto_merchant_detector.rb"]
    end

    subgraph "Provider Layer"
        AutoCategorizer -- "llm_provider" --> ProviderRegistry["Provider::Registry"]
        ProviderRegistry -- "preferred_llm_provider" --> ProviderAnthropic["app/models/provider/anthropic.rb"]
        ProviderAnthropic -- "uses" --> UsageRecorder["app/models/provider/anthropic/concerns/usage_recorder.rb"]
    end

    subgraph "Observability"
        CI["CI Workflow (.github/workflows/llm-evals.yml)"] -- "rake evals:import_dataset" --> EvalDataset["Eval::Dataset (Model)"]
        ProviderAnthropic -- "create_langfuse_trace" --> Langfuse["Langfuse Tracing"]
        UsageRecorder -- "persists" --> LlmUsage["app/models/llm_usage.rb"]
    end

    subgraph "Tools"
        AssistantResponder["app/models/assistant/responder.rb"] -- "tool_calls" --> FunctionTool["app/models/assistant/function/import_bank_statement.rb"]
    end
```

**Sources:** [app/models/family/auto_categorizer.rb:1-95](), [app/models/family/auto_merchant_detector.rb:1-158](), [app/models/provider/anthropic.rb:1-20](), [app/models/provider/anthropic/concerns/usage_recorder.rb:1-15](), [.github/workflows/llm-evals.yml:1-190](), [app/models/provider/openai/concerns/usage_recorder.rb:1-10](), [app/models/llm_usage.rb:1-5]()

---

## Configuration Reference

| Variable | Description | Source |
| :--- | :--- | :--- |
| `OPENAI_MODEL` | Overrides the default model used for OpenAI requests | [app/models/provider/openai.rb:14]() |
| `LLM_CONTEXT_WINDOW` | Maximum tokens allowed for LLM context | [app/models/provider/openai.rb:76]() |
| `LLM_MAX_RESPONSE_TOKENS` | Limit for tokens in AI response | [app/models/provider/openai.rb:80]() |
| `EVAL_MODELS` | Comma-separated list of models to use in CI evaluations | [.github/workflows/llm-evals.yml:12]() |
| `BRAND_FETCH_CLIENT_ID` | API key for BrandFetch logo enrichment | [app/models/family/auto_merchant_detector.rb:131]() |
| `DOCUMENT_TYPES` | Allowed types for PDF classification (e.g. bank_statement) | [app/models/import.rb:40]() |
| `MAX_PDF_SIZE` | Hard limit for PDF uploads (25 MB) | [app/models/import.rb:36]() |
| `PRESUMED_LOST_AFTER` | Window before an import job is considered dead (1 hour) | [app/models/import.rb:10]() |
| `STUCK_AFTER` | Window before background cleaner reaps imports (6 hours) | [app/models/import.rb:14]() |

**Sources:** [app/models/provider/openai.rb:71-104](), [.github/workflows/llm-evals.yml:1-50](), [app/models/import.rb:10-40](), [app/models/family/auto_merchant_detector.rb:130-135]()

---

# Page: Security & Access Control

# Security & Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/api/v1/auth_controller.rb](app/controllers/api/v1/auth_controller.rb)
- [app/controllers/concerns/authentication.rb](app/controllers/concerns/authentication.rb)
- [app/controllers/mfa_controller.rb](app/controllers/mfa_controller.rb)
- [app/controllers/oidc_accounts_controller.rb](app/controllers/oidc_accounts_controller.rb)
- [app/controllers/passkey_sessions_controller.rb](app/controllers/passkey_sessions_controller.rb)
- [app/controllers/password_resets_controller.rb](app/controllers/password_resets_controller.rb)
- [app/controllers/passwords_controller.rb](app/controllers/passwords_controller.rb)
- [app/controllers/registrations_controller.rb](app/controllers/registrations_controller.rb)
- [app/controllers/sessions_controller.rb](app/controllers/sessions_controller.rb)
- [app/controllers/settings/webauthn_credentials_controller.rb](app/controllers/settings/webauthn_credentials_controller.rb)
- [app/javascript/controllers/webauthn_authentication_controller.js](app/javascript/controllers/webauthn_authentication_controller.js)
- [app/models/auth_config.rb](app/models/auth_config.rb)
- [app/models/mobile_device.rb](app/models/mobile_device.rb)
- [app/models/user.rb](app/models/user.rb)
- [app/views/layouts/auth.html.erb](app/views/layouts/auth.html.erb)
- [app/views/layouts/imports.html.erb](app/views/layouts/imports.html.erb)
- [app/views/layouts/wizard.html.erb](app/views/layouts/wizard.html.erb)
- [app/views/mfa/verify.html.erb](app/views/mfa/verify.html.erb)
- [app/views/password_resets/edit.html.erb](app/views/password_resets/edit.html.erb)
- [app/views/password_resets/new.html.erb](app/views/password_resets/new.html.erb)
- [app/views/passwords/edit.html.erb](app/views/passwords/edit.html.erb)
- [app/views/registrations/new.html.erb](app/views/registrations/new.html.erb)
- [app/views/sessions/new.html.erb](app/views/sessions/new.html.erb)
- [config/auth.yml](config/auth.yml)
- [config/initializers/auth.rb](config/initializers/auth.rb)
- [config/initializers/rack_attack.rb](config/initializers/rack_attack.rb)
- [config/locales/views/password_resets/en.yml](config/locales/views/password_resets/en.yml)
- [config/locales/views/password_resets/nb.yml](config/locales/views/password_resets/nb.yml)
- [config/locales/views/password_resets/tr.yml](config/locales/views/password_resets/tr.yml)
- [config/locales/views/sessions/en.yml](config/locales/views/sessions/en.yml)
- [db/migrate/20260503180000_rehash_plaintext_mfa_backup_codes.rb](db/migrate/20260503180000_rehash_plaintext_mfa_backup_codes.rb)
- [docs/hosting/webauthn.md](docs/hosting/webauthn.md)
- [spec/requests/api/v1/auth_spec.rb](spec/requests/api/v1/auth_spec.rb)
- [test/controllers/api/v1/auth_controller_test.rb](test/controllers/api/v1/auth_controller_test.rb)
- [test/controllers/mfa_controller_test.rb](test/controllers/mfa_controller_test.rb)
- [test/controllers/oidc_accounts_controller_test.rb](test/controllers/oidc_accounts_controller_test.rb)
- [test/controllers/passkey_sessions_controller_test.rb](test/controllers/passkey_sessions_controller_test.rb)
- [test/controllers/password_resets_controller_test.rb](test/controllers/password_resets_controller_test.rb)
- [test/controllers/registrations_controller_test.rb](test/controllers/registrations_controller_test.rb)
- [test/controllers/sessions_controller_test.rb](test/controllers/sessions_controller_test.rb)
- [test/controllers/settings/webauthn_credentials_controller_test.rb](test/controllers/settings/webauthn_credentials_controller_test.rb)
- [test/fixtures/oidc_identities.yml](test/fixtures/oidc_identities.yml)
- [test/models/mobile_device_test.rb](test/models/mobile_device_test.rb)
- [test/models/user_test.rb](test/models/user_test.rb)

</details>



This page provides a high-level overview of how Sure handles authentication, authorization, and data protection. It describes how the security components fit together and points to sub-pages for implementation detail.

- For the specific authentication methods (local login, OIDC/SSO, MFA, Passkeys): see [Authentication Methods](#8.1)
- For role definitions and Pundit policy enforcement: see [Authorization & Roles](#8.2)
- For encryption, rate limiting, and data protection strategies: see [Data Protection & Encryption](#8.3)
- For the REST API, OAuth tokens, and mobile authentication: see [API Access & Authentication](#8.4)
- For invitations, member management, and account sharing: see [Family & Member Management](#8.5)

---

## Architecture Overview

Security concerns in Sure are enforced at three distinct layers.

| Layer | Mechanism | Primary Code Location |
|---|---|---|
| Request authentication | `Authentication` concern, signed session cookie | [app/controllers/concerns/authentication.rb:1-77]() |
| Action authorization | Pundit policies, role checks | [app/models/user.rb:61-61]() |
| Data protection | Active Record Encryption, `Rack::Attack` | [app/models/user.rb:8-20](), [config/initializers/rack_attack.rb:3-110]() |

Every controller inherits from `ApplicationController`, which includes the `Authentication` concern. That concern installs a `before_action :authenticate_user!` that runs on every request unless explicitly skipped with `skip_authentication` [app/controllers/concerns/authentication.rb:4-15]().

Sources: [app/controllers/concerns/authentication.rb:1-16](), [app/models/user.rb:8-20](), [config/initializers/rack_attack.rb:3-110]()

---

## Authentication Flow

Sure supports traditional session-based authentication for web browsers and token-based authentication for mobile clients. For self-hosted instances, the system includes a "first login" detection that redirects to registration if no users exist [app/controllers/concerns/authentication.rb:56-59]().

**Diagram: Web Request Authentication Pipeline**

```mermaid
flowchart TD
    Request["Incoming HTTP Request"]
    AC["Authentication#authenticate_user!"]
    Cookie["cookies.signed[:session_token]"]
    FirstLogin{"User.count.zero? &&\nself_hosted?"}
    SessionRecord["Session.find_by(id: cookie_value)"]
    CurrentSet["Current.session = session_record"]
    RedirectReg["redirect_to new_registration_url"]
    RedirectLogin["redirect_to new_session_url"]

    Request --> AC
    AC --> Cookie
    Cookie -->|"present"| SessionRecord
    SessionRecord -->|"found"| CurrentSet
    SessionRecord -->|"not found"| FirstLogin
    Cookie -->|"blank"| FirstLogin
    
    FirstLogin -->|"true"| RedirectReg
    FirstLogin -->|"false"| RedirectLogin
```

Sources: [app/controllers/concerns/authentication.rb:18-40](), [app/controllers/concerns/authentication.rb:56-59]()

---

## Supported Authentication Methods

The application allows flexible login strategies, including local credentials, single sign-on (SSO), and passwordless passkeys.

| Method | Guard condition | Controller |
|---|---|---|
| Local email/password | `AuthConfig.local_login_enabled?` | [app/controllers/sessions_controller.rb:48-65]() |
| Passkeys (WebAuthn) | `AuthConfig.passkey_login_enabled?` | [app/controllers/passkey_sessions_controller.rb:1-40]() |
| OIDC / SSO | Provider configured in `sso_providers` | [app/controllers/sessions_controller.rb:126-179]() |
| MFA (TOTP/WebAuthn) | `user.otp_required?` | [app/controllers/sessions_controller.rb:68-72]() |

The `SessionsController` manages the web-based login form, which displays configured SSO providers like Google or generic OpenID Connect [app/views/sessions/new.html.erb:84-113](). Passkey support is integrated via the `webauthn-authentication` Stimulus controller [app/views/sessions/new.html.erb:61-81]().

**Diagram: MFA Verification Workflow**

```mermaid
flowchart TD
    Login["SessionsController#create\n(Successful Credentials)"]
    OTPReq{"User#otp_required?"}
    MFASession["session[:mfa_user_id] = user.id"]
    VerifyPage["MfaController#verify"]
    CodeSubmit["MfaController#verify_code"]
    CodeValid{"User#verify_otp?(params[:code])"}
    FinalSession["complete_mfa_sign_in(user)"]

    Login --> OTPReq
    OTPReq -->|"true"| MFASession
    MFASession --> VerifyPage
    VerifyPage --> CodeSubmit
    CodeSubmit --> CodeValid
    CodeValid -->|"true"| FinalSession
    OTPReq -->|"false"| FinalSession
```

Sources: [app/controllers/sessions_controller.rb:68-72](), [app/controllers/mfa_controller.rb:22-40](), [app/models/user.rb:68-72](), [app/views/sessions/new.html.erb:61-113]()

---

## Mobile & API Authentication

Mobile clients interact with the application through specialized SSO flows or direct API login via the `Api::V1::AuthController` [app/controllers/api/v1/auth_controller.rb:73-108](). The desktop application uses a PKCE-bound exchange to bridge system browser authentication back to the app's webview [app/controllers/sessions_controller.rb:157-190]().

**Diagram: Auth Controller Entity Mapping**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        MobileLogin["Mobile SSO Start"]
        PasskeyAuth["Passkey Sign-in"]
        DesktopApp["Desktop App Auth"]
        APISignup["API User Registration"]
    end

    subgraph "Code Entity Space"
        MobileSSO["SessionsController#mobile_sso_start"]
        PasskeySession["PasskeySessionsController#create"]
        DesktopExchange["SessionsController#desktop_exchange"]
        APISignupFn["Api::V1::AuthController#signup"]
        RackAttack["Rack::Attack.throttle('api/requests')"]
    end

    MobileLogin -.-> MobileSSO
    PasskeyAuth -.-> PasskeySession
    DesktopApp -.-> DesktopExchange
    APISignup -.-> APISignupFn
    DesktopApp -.-> RackAttack
```

Sources: [app/controllers/sessions_controller.rb:126-152](), [app/controllers/sessions_controller.rb:157-190](), [app/controllers/passkey_sessions_controller.rb:1-40](), [app/controllers/api/v1/auth_controller.rb:15-71](), [config/initializers/rack_attack.rb:57-69]()

---

## Authorization & Role Management

Sure uses a role-based access control (RBAC) system defined in the `User` model [app/models/user.rb:61-61](). The first user of an instance is automatically granted the `super_admin` role [app/models/user.rb:81-85]().

| Role | Context | Purpose |
|---|---|---|
| `super_admin` | Instance | Full access. Can bypass local login restrictions via override [app/controllers/sessions_controller.rb:53-64](). |
| `admin` | Family | Can manage family settings, members, and invitations. |
| `member` | Family | Standard access to family data. |
| `guest` | Family | Restricted access, typically for view-only scenarios [test/controllers/registrations_controller_test.rb:115-133](). |

Sources: [app/models/user.rb:61-61](), [app/models/user.rb:81-85](), [app/controllers/sessions_controller.rb:53-64](), [test/controllers/registrations_controller_test.rb:30-42]()

---

## Data Protection & Encryption

Sure prioritizes data privacy through multiple layers:

1.  **At-Rest Encryption**: Sensitive data (emails, names, MFA secrets) is protected using Active Record Encryption [app/models/user.rb:8-20]().
2.  **Rate Limiting**: Throttling is applied to login, MFA, and API endpoints via `Rack::Attack` [config/initializers/rack_attack.rb:8-74]().
3.  **Local Login Gating**: Local password login can be disabled entirely in favor of SSO, with an optional emergency override for `super_admin` accounts [app/controllers/sessions_controller.rb:48-65]().
4.  **SSO-Only Users**: Users authenticated via SSO without a local password (JIT provisioning) are handled by skipping password validation during creation [app/models/user.rb:51-53]().
5.  **MFA Support**: Supports TOTP backup codes and WebAuthn (Passkeys) [app/models/user.rb:136-211](), [app/controllers/mfa_controller.rb:1-60]().
6.  **Audit Logging**: SSO events (login, logout, link, JIT creation) are recorded in `SsoAuditLog` [app/controllers/sessions_controller.rb:110-117](), [app/controllers/oidc_accounts_controller.rb:45-49]().

Sources: [app/models/user.rb:8-20](), [config/initializers/rack_attack.rb:1-110](), [app/controllers/sessions_controller.rb:48-65](), [app/controllers/oidc_accounts_controller.rb:45-49](), [app/models/user.rb:136-211]()

---

## Key Code Entities Summary

| Code Entity | File | Role |
|---|---|---|
| `Authentication` (concern) | [app/controllers/concerns/authentication.rb]() | Core logic for session lookup and `authenticate_user!` guard |
| `SessionsController` | [app/controllers/sessions_controller.rb]() | Handles local login, SSO callbacks, and PKCE-based desktop exchange |
| `RegistrationsController` | [app/controllers/registrations_controller.rb]() | Manages user signup, family creation, and invitation claiming |
| `MfaController` | [app/controllers/mfa_controller.rb]() | Manages TOTP and WebAuthn MFA verification and setup |
| `Api::V1::AuthController` | [app/controllers/api/v1/auth_controller.rb]() | Handles mobile-specific signup, login, and SSO token exchange |
| `Rack::Attack` | [config/initializers/rack_attack.rb]() | Enforces rate limits on authentication and API endpoints |

Sources: [app/controllers/concerns/authentication.rb:1-77](), [app/controllers/sessions_controller.rb:1-200](), [app/controllers/registrations_controller.rb:1-118](), [app/controllers/mfa_controller.rb:1-118](), [app/controllers/api/v1/auth_controller.rb:1-200]()

---

# Page: Authentication Methods

# Authentication Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/api/v1/auth_controller.rb](app/controllers/api/v1/auth_controller.rb)
- [app/controllers/concerns/authentication.rb](app/controllers/concerns/authentication.rb)
- [app/controllers/mfa_controller.rb](app/controllers/mfa_controller.rb)
- [app/controllers/oidc_accounts_controller.rb](app/controllers/oidc_accounts_controller.rb)
- [app/controllers/passkey_sessions_controller.rb](app/controllers/passkey_sessions_controller.rb)
- [app/controllers/password_resets_controller.rb](app/controllers/password_resets_controller.rb)
- [app/controllers/passwords_controller.rb](app/controllers/passwords_controller.rb)
- [app/controllers/registrations_controller.rb](app/controllers/registrations_controller.rb)
- [app/controllers/sessions_controller.rb](app/controllers/sessions_controller.rb)
- [app/controllers/settings/webauthn_credentials_controller.rb](app/controllers/settings/webauthn_credentials_controller.rb)
- [app/javascript/controllers/webauthn_authentication_controller.js](app/javascript/controllers/webauthn_authentication_controller.js)
- [app/jobs/apply_all_rules_job.rb](app/jobs/apply_all_rules_job.rb)
- [app/models/auth_config.rb](app/models/auth_config.rb)
- [app/models/mobile_device.rb](app/models/mobile_device.rb)
- [app/models/oidc_identity.rb](app/models/oidc_identity.rb)
- [app/models/user.rb](app/models/user.rb)
- [app/views/accounts/confirm_unlink.html.erb](app/views/accounts/confirm_unlink.html.erb)
- [app/views/layouts/auth.html.erb](app/views/layouts/auth.html.erb)
- [app/views/layouts/imports.html.erb](app/views/layouts/imports.html.erb)
- [app/views/layouts/wizard.html.erb](app/views/layouts/wizard.html.erb)
- [app/views/mfa/verify.html.erb](app/views/mfa/verify.html.erb)
- [app/views/oidc_accounts/link.html.erb](app/views/oidc_accounts/link.html.erb)
- [app/views/oidc_accounts/new_user.html.erb](app/views/oidc_accounts/new_user.html.erb)
- [app/views/password_resets/edit.html.erb](app/views/password_resets/edit.html.erb)
- [app/views/password_resets/new.html.erb](app/views/password_resets/new.html.erb)
- [app/views/passwords/edit.html.erb](app/views/passwords/edit.html.erb)
- [app/views/registrations/new.html.erb](app/views/registrations/new.html.erb)
- [app/views/rules/confirm_all.html.erb](app/views/rules/confirm_all.html.erb)
- [app/views/sessions/new.html.erb](app/views/sessions/new.html.erb)
- [config/auth.yml](config/auth.yml)
- [config/initializers/auth.rb](config/initializers/auth.rb)
- [config/initializers/omniauth.rb](config/initializers/omniauth.rb)
- [config/initializers/rack_attack.rb](config/initializers/rack_attack.rb)
- [config/locales/views/oidc_accounts/en.yml](config/locales/views/oidc_accounts/en.yml)
- [config/locales/views/password_resets/en.yml](config/locales/views/password_resets/en.yml)
- [config/locales/views/password_resets/nb.yml](config/locales/views/password_resets/nb.yml)
- [config/locales/views/password_resets/tr.yml](config/locales/views/password_resets/tr.yml)
- [config/locales/views/sessions/en.yml](config/locales/views/sessions/en.yml)
- [config/locales/views/sessions/es.yml](config/locales/views/sessions/es.yml)
- [db/migrate/20260503180000_rehash_plaintext_mfa_backup_codes.rb](db/migrate/20260503180000_rehash_plaintext_mfa_backup_codes.rb)
- [docs/hosting/webauthn.md](docs/hosting/webauthn.md)
- [lib/tasks/rules.rake](lib/tasks/rules.rake)
- [spec/requests/api/v1/auth_spec.rb](spec/requests/api/v1/auth_spec.rb)
- [test/controllers/api/v1/auth_controller_test.rb](test/controllers/api/v1/auth_controller_test.rb)
- [test/controllers/mfa_controller_test.rb](test/controllers/mfa_controller_test.rb)
- [test/controllers/oidc_accounts_controller_test.rb](test/controllers/oidc_accounts_controller_test.rb)
- [test/controllers/passkey_sessions_controller_test.rb](test/controllers/passkey_sessions_controller_test.rb)
- [test/controllers/password_resets_controller_test.rb](test/controllers/password_resets_controller_test.rb)
- [test/controllers/registrations_controller_test.rb](test/controllers/registrations_controller_test.rb)
- [test/controllers/sessions_controller_test.rb](test/controllers/sessions_controller_test.rb)
- [test/controllers/settings/webauthn_credentials_controller_test.rb](test/controllers/settings/webauthn_credentials_controller_test.rb)
- [test/fixtures/oidc_identities.yml](test/fixtures/oidc_identities.yml)
- [test/jobs/apply_all_rules_job_test.rb](test/jobs/apply_all_rules_job_test.rb)
- [test/models/mobile_device_test.rb](test/models/mobile_device_test.rb)
- [test/models/oidc_identity_test.rb](test/models/oidc_identity_test.rb)
- [test/models/user_test.rb](test/models/user_test.rb)

</details>



## Purpose and Scope

This document describes the authentication mechanisms available in the Sure application, including local password authentication, SSO providers (Google, GitHub, SAML, OIDC) with dynamic provider management, multi-factor authentication (MFA) with TOTP/WebAuthn, and native client authentication for mobile and desktop apps. It details the implementation of session management, Just-In-Time (JIT) provisioning, and account linking.

---

## Authentication Architecture Overview

The authentication system is centered around the `User` model [app/models/user.rb:1](), which supports multiple concurrent identity methods. Users can authenticate via traditional passwords, external OIDC identities, or Doorkeeper-issued OAuth tokens for mobile access. Authentication state is maintained via a `Session` record [app/models/session.rb:25](), and the current user context is managed by the `Current` singleton. Sensitive fields such as `otp_secret` and `email` are protected using Active Record Encryption [app/models/user.rb:8-20]().

### Authentication Data Flow

The following diagram maps the relationship between user-facing entry points and the underlying code entities responsible for session persistence.

**Diagram: Web, Mobile, and Desktop Authentication Entry Points**
```mermaid
graph TB
    subgraph "Web_Entry_Points"
        S_NEW["SessionsController#new [app/controllers/sessions_controller.rb:18]"]
        R_NEW["RegistrationsController#new [app/controllers/registrations_controller.rb:11]"]
        O_CALLBACK["SessionsController#openid_connect [app/controllers/sessions_controller.rb:230]"]
    end

    subgraph "Native_App_Entry_Points"
        M_SSO["SessionsController#mobile_sso_start [app/controllers/sessions_controller.rb:126]"]
        D_SSO["SessionsController#desktop_sso_start [app/controllers/sessions_controller.rb:157]"]
        D_EXCH["SessionsController#desktop_exchange [app/controllers/sessions_controller.rb:183]"]
    end

    subgraph "Logic_and_Storage"
        U_MODEL["User [app/models/user.rb:1]"]
        O_ID["OidcIdentity [app/models/oidc_identity.rb:1]"]
        S_REC["Session [app/models/session.rb:25]"]
        AUTH_CON["AuthConfig [app/models/auth_config.rb:1]"]
    end

    S_NEW --> U_MODEL
    R_NEW --> U_MODEL
    O_CALLBACK --> O_ID
    
    M_SSO --> O_CALLBACK
    D_SSO --> O_CALLBACK
    D_EXCH --> S_REC

    U_MODEL --> S_REC
    O_ID --> U_MODEL
    AUTH_CON --> S_NEW
```

**Sources:** [app/controllers/sessions_controller.rb:18-230](), [app/models/user.rb:1-35](), [app/models/oidc_identity.rb:1-10](), [app/models/auth_config.rb:1-20]()

---

## Local Password Authentication

### Web Authentication Flow
Local authentication is handled by `SessionsController#create` [app/controllers/sessions_controller.rb:42-86](). If `AuthConfig.local_login_enabled?` is true [app/controllers/sessions_controller.rb:48](), the system uses `User.authenticate_by` to verify credentials [app/controllers/sessions_controller.rb:49](). If the user has MFA enabled (`otp_required?`), they are redirected to a verification step before a session is established [app/controllers/sessions_controller.rb:68-71]().

The application supports an emergency local login for super-admins via `AuthConfig.local_admin_override_enabled?` even if general local login is disabled [app/controllers/sessions_controller.rb:53-65]().

**Diagram: Password Authentication Sequence**
```mermaid
sequenceDiagram
    participant U as "User (Browser)"
    participant C as "SessionsController [app/controllers/sessions_controller.rb]"
    participant M as "User Model [app/models/user.rb]"
    participant S as "Authentication Concern [app/controllers/concerns/authentication.rb]"

    U->>C: "POST /sessions (email, password)"
    C->>M: "authenticate_by(email, password)"
    M-->>C: "user object / nil"
    alt "Success & No MFA"
        C->>S: "create_session_for(user) [app/controllers/concerns/authentication.rb:42]"
        S-->>C: "session_token cookie"
        C->>U: "Redirect to root_path"
    else "Success & MFA Required"
        C->>U: "Redirect to verify_mfa_path (store mfa_user_id in session)"
    else "Failure"
        C->>U: "Render :new (status: 422)"
    end
```

**Sources:** [app/controllers/sessions_controller.rb:42-86](), [app/controllers/sessions_controller.rb:68-71](), [app/models/user.rb:1-54](), [app/controllers/concerns/authentication.rb:42-54]()

### User Roles and Initial Setup
The application uses an enum for roles: `guest`, `member`, `admin`, and `super_admin` [app/models/user.rb:61](). On self-hosted instances, the very first user to register automatically becomes a `super_admin` via `User.role_for_new_family_creator` [app/models/user.rb:81-85](). Subsequent users typically default to `admin` if they are creating a new family [app/controllers/registrations_controller.rb:28](). Registration can be restricted via invite codes [app/views/registrations/new.html.erb:36-38]() and managed by `InviteCode.claim!` [app/controllers/registrations_controller.rb:70]().

---

## SSO and OIDC Providers

Sure supports Google, GitHub, SAML, and generic OIDC providers via OmniAuth. Configuration is dynamically managed via `AuthConfig` [app/models/auth_config.rb:1]().

### Provider Management
SSO providers can be configured in two ways:
1.  **YAML-based:** Defined in `config/auth.yml` [config/auth.yml:1]() and loaded via `config/initializers/omniauth.rb`.
2.  **Database-backed:** Managed via the `SsoProvider` model and the `Admin::SsoProvidersController`.

The `ProviderLoader` service merges these sources based on the `AUTH_PROVIDERS_SOURCE` environment variable.

### Just-In-Time (JIT) Provisioning and Account Linking
When a user signs in via SSO, `SessionsController#openid_connect` checks for an existing `OidcIdentity` [app/controllers/sessions_controller.rb:240]().

1.  **Existing Link:** Attributes are synced from the Identity Provider (IdP) [app/controllers/sessions_controller.rb:244-246](). `OidcIdentity#sync_user_attributes!` ensures that manual name edits within Sure are preserved unless the fields were previously blank.
2.  **New Identity (Email Match):** Users are redirected to link the account by verifying their local password in `OidcAccountsController#link` [app/controllers/oidc_accounts_controller.rb:7-25]().
3.  **New User (JIT Provisioning):** A new account is created via `OidcAccountsController#create_user` [app/controllers/oidc_accounts_controller.rb:103-210](). JIT users are created with `skip_password_validation: true` [app/controllers/oidc_accounts_controller.rb:134]() and no `password_digest` to prevent chained authentication attacks [app/models/user.rb:51-53]().

JIT provisioning modes (e.g., `jit_link_only`) and domain restrictions are enforced via `AuthConfig.allowed_oidc_domain?` [app/controllers/oidc_accounts_controller.rb:119]().

### Multi-Provider OIDC and Role Mapping
Each provider can define a `role_mapping` in its settings. During login, `OidcIdentity#apply_role_mapping!` inspects the `groups` claim from the IdP and updates the user's role accordingly.

**Sources:** [app/controllers/sessions_controller.rb:230-300](), [app/models/oidc_identity.rb:1-10](), [app/controllers/oidc_accounts_controller.rb:7-210](), [app/models/auth_config.rb:1-50]()

---

## Multi-Factor Authentication (MFA)

Sure implements TOTP and WebAuthn (Passkeys) for enhanced security.

### TOTP (Time-based One-Time Password)
Users enable TOTP via `MfaController#create`. `User#enable_mfa!` generates 8 hex backup codes upon successful verification [app/models/user.rb:43, 145-156](). Verification during login occurs in `MfaController#verify_code`.

### WebAuthn (Passkeys)
WebAuthn credentials (passkeys, Touch ID, Windows Hello, hardware security keys) are managed via the `WebauthnCredential` model [app/models/user.rb:29](). The `MfaController` handles WebAuthn verification during login:
- `webauthn_options`: Provides the authentication challenge.
- `verify_webauthn`: Verifies the credential against the stored public key and challenge using the `webauthn` gem.

Passkey login can be used as a standalone authentication method (skipping passwords) if enabled via `AuthConfig.passkey_login_enabled?` [app/views/sessions/new.html.erb:12](). This is facilitated by the `webauthn-authentication` Stimulus controller and conditional mediation in the browser [app/views/sessions/new.html.erb:61-81]().

**Sources:** [app/models/user.rb:136-211](), [app/views/sessions/new.html.erb:61-81](), [app/controllers/passkey_sessions_controller.rb:1-20]()

---

## Native Client Authentication

### Mobile SSO
Mobile SSO starts via `SessionsController#mobile_sso_start` [app/controllers/sessions_controller.rb:126](). It captures device metadata (ID, name, type, OS version) and stores it in the session [app/controllers/sessions_controller.rb:141-147](). After OIDC completion, the system issues tokens and redirects back to the mobile app via `handle_mobile_sso_callback`.

### Desktop SSO (PKCE)
The desktop app uses a PKCE-based flow to ensure secure handoff between the system browser and the app's webview.
1.  **Start:** `desktop_sso_start` stashes a 43-character `code_challenge` in the session [app/controllers/sessions_controller.rb:157-179]().
2.  **Callback:** After SSO, `handle_desktop_sso_callback` generates a one-time code cached in Redis.
3.  **Exchange:** The desktop app POSTs to `desktop_exchange` [app/controllers/sessions_controller.rb:183](). The controller atomically claims the code using `Rails.cache.delete` [app/controllers/sessions_controller.rb:192]() and establishes a web session.

**Sources:** [app/controllers/sessions_controller.rb:126-228](), [app/controllers/api/v1/auth_controller.rb:110-148]()

---

## Session Security and Audit Logging

### Audit Logs
The `SsoAuditLog` tracks authentication lifecycle events:
- `log_login!`: Successful SSO login.
- `log_logout!`: Local session destruction [app/controllers/sessions_controller.rb:117]().
- `log_logout_idp!`: Federated logout initiation [app/controllers/sessions_controller.rb:110]().
- `log_link!`: Successful linking of OIDC identity to existing user [app/controllers/oidc_accounts_controller.rb:45-49]().
- `log_jit_account_created!`: New user created via JIT provisioning [app/controllers/oidc_accounts_controller.rb:191-195]().

### Federated Logout
When a user logs out, the system checks for an OIDC identity and an `id_token_hint` [app/controllers/sessions_controller.rb:90-98](). If present, it builds an IdP logout URL and redirects the user to the provider for a complete sign-out [app/controllers/sessions_controller.rb:106-114]().

### Rate Limiting
`Rack::Attack` is configured to throttle authentication-sensitive endpoints, including `/api/v1/auth/login`, `/registrations`, and password reset paths [config/initializers/rack_attack.rb:1-40]().

**Sources:** [app/controllers/sessions_controller.rb:88-125](), [app/controllers/oidc_accounts_controller.rb:45-195](), [config/initializers/rack_attack.rb:1-40]()

---

# Page: Authorization & Roles

# Authorization & Roles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/admin/users_controller.rb](app/controllers/admin/users_controller.rb)
- [app/controllers/import/cleans_controller.rb](app/controllers/import/cleans_controller.rb)
- [app/helpers/application_helper.rb](app/helpers/application_helper.rb)
- [app/models/balance_sheet/account_totals.rb](app/models/balance_sheet/account_totals.rb)
- [app/models/sso_audit_log.rb](app/models/sso_audit_log.rb)
- [app/policies/user_policy.rb](app/policies/user_policy.rb)
- [app/views/accounts/_account_sidebar_tabs.html.erb](app/views/accounts/_account_sidebar_tabs.html.erb)
- [app/views/accounts/_accountable_group.html.erb](app/views/accounts/_accountable_group.html.erb)
- [app/views/accounts/new.html.erb](app/views/accounts/new.html.erb)
- [app/views/admin/users/index.html.erb](app/views/admin/users/index.html.erb)
- [app/views/impersonation_sessions/_approval_bar.html.erb](app/views/impersonation_sessions/_approval_bar.html.erb)
- [app/views/impersonation_sessions/_super_admin_bar.html.erb](app/views/impersonation_sessions/_super_admin_bar.html.erb)
- [app/views/import/cleans/show.html.erb](app/views/import/cleans/show.html.erb)
- [app/views/import/confirms/_mappings.html.erb](app/views/import/confirms/_mappings.html.erb)
- [app/views/import/confirms/show.html.erb](app/views/import/confirms/show.html.erb)
- [app/views/import/rows/_form.html.erb](app/views/import/rows/_form.html.erb)
- [app/views/layouts/application.html.erb](app/views/layouts/application.html.erb)
- [app/views/simplefin_items/_replacement_prompt.html.erb](app/views/simplefin_items/_replacement_prompt.html.erb)
- [config/locales/views/admin/users/en.yml](config/locales/views/admin/users/en.yml)
- [config/locales/views/imports/hu.yml](config/locales/views/imports/hu.yml)
- [config/locales/views/imports/pl.yml](config/locales/views/imports/pl.yml)
- [db/migrate/20260621000000_add_exclude_from_reports_to_accounts.rb](db/migrate/20260621000000_add_exclude_from_reports_to_accounts.rb)
- [test/controllers/admin/users_controller_test.rb](test/controllers/admin/users_controller_test.rb)
- [test/controllers/impersonation_sessions_controller_test.rb](test/controllers/impersonation_sessions_controller_test.rb)
- [test/fixtures/impersonation_sessions.yml](test/fixtures/impersonation_sessions.yml)
- [test/helpers/application_helper_test.rb](test/helpers/application_helper_test.rb)
- [test/models/impersonation_session_test.rb](test/models/impersonation_session_test.rb)

</details>



This page covers how Sure enforces access control: the user role system, what each role permits, how Pundit policies are integrated, and how administrative actions are gated. For the authentication mechanisms that verify a user's identity before any authorization check runs, see [8.1 Authentication Methods](). For invitation-based member management and role assignment UI, see [8.5 Family & Member Management]().

---

## Role System

Every `User` record carries a `role` column stored as a string enum. Four roles are defined in the system:

```ruby
enum :role, { guest: "guest", member: "member", admin: "admin", super_admin: "super_admin" }, validate: true
```
[app/models/user.rb:60]()

The `admin?` helper method returns `true` for both `admin` and `super_admin`, meaning super admins inherit all admin capabilities in addition to their own.

```ruby
def admin?
  super_admin? || role == "admin"
end
```
[app/models/user.rb:149-151]()

### Role Summary Table

| Role | Scope | Typical User |
|---|---|---|
| `guest` | Read-only, intro UI mode | Assistant-first experience with restricted permissions [config/locales/views/admin/users/en.yml:48](). |
| `member` | Full personal access within the family | Standard household member. Can manage own accounts/transactions [config/locales/views/admin/users/en.yml:49](). |
| `admin` | Manages family settings | Family administrator. Access to API keys, imports, and AI prompts [config/locales/views/admin/users/en.yml:50](). |
| `super_admin` | Instance-wide management | Instance administrator. Manages SSO, roles, and impersonation [config/locales/views/admin/users/en.yml:51](). |

**Sources:** [app/models/user.rb:60](), [app/models/user.rb:149-151](), [config/locales/views/admin/users/en.yml:42-51]()

---

## Role Assignment

**Diagram: Role Assignment Logic**

```mermaid
flowchart TD
    Start["User.role_for_new_family_creator"] --> CheckExist{"User.exists?"}
    CheckExist -- "No (First User)" --> SAdmin["Assign :super_admin"]
    CheckExist -- "Yes" --> AdminRole["Assign :admin (fallback)"]
    
    subgraph "Accepting Invitation"
    InviteRole["Invitation#accept_for"] --> D2["role = Invitation#role"]
    end
```

When an instance is first created, the first user to register is assigned the `super_admin` role. Subsequent family creators default to `admin` [app/models/user.rb:80-84](). For members joining an existing family, the role is determined by the `role` specified on the `Invitation` record.

**Sources:** [app/models/user.rb:80-84](), [app/models/user.rb:30-33]()

---

## Pundit Integration

Sure uses the Pundit gem for policy-based authorization. The application ensures that sensitive administrative actions are gated by checking the `Current.user` role.

**Diagram: Controller Authorization Flow**

```mermaid
sequenceDiagram
    participant Browser
    participant "Admin::UsersController" as Controller
    participant "UserPolicy" as Policy
    participant "Current" as CurrentNamespace

    Browser->>Controller: "DELETE /admin/users/:id"
    Controller->>Controller: "set_user"
    Controller->>Controller: "authorize @user"
    Controller->>Policy: "destroy?"
    Note over Policy: Checks if target is self or last Super Admin
    Policy-->>Controller: "true/false"
    alt Authorized
        Controller->>Controller: "@user.permanently_remove!"
    else Unauthorized
        Controller-->>Browser: Redirect with Alert
    end
```

In `Admin::UsersController`, actions like `update` and `destroy` are gated by `authorize @user` [app/controllers/admin/users_controller.rb:54,92](). The `UserPolicy` specifically prevents self-removal and the removal of the last active super admin [app/controllers/admin/users_controller.rb:87-90, 50]().

**Sources:** [app/controllers/admin/users_controller.rb:54-92](), [app/policies/user_policy.rb]()

---

## Per-Role Capabilities

### guest
Guests receive a restricted UI layout designed for onboarding.
- UI defaults to `ui_layout_intro?` which directs users to `chats_path` (Assistant) instead of the standard dashboard [app/views/layouts/application.html.erb:1-7]().
- Role-based UI defaults are applied during user validation [app/models/user.rb:75]().

### member
Members have access to their family's financial data but their visibility into specific accounts can be limited by `AccountShare` permissions.
- Can view accounts shared with them via `accessible_accounts` [app/models/user.rb:153-155]().
- Can participate in family budgets unless personal budgets are enabled [app/models/family.rb:147-148]().

### admin
Admins act as the family administrator.
- Inherit all member capabilities.
- Can manage family-level settings, integrations, and invite new members.

### super_admin
`super_admin` is the instance administrator.
- **Background Jobs**: Access to the Sidekiq dashboard is restricted to super admins via `SuperAdminConstraint` [config/routes.rb:237-240]().
- **User Management**: Can manage all users across families, including changing roles and scheduling permanent deletion [app/controllers/admin/users_controller.rb:7-51, 83-111]().
- **SSO Management**: Can manage `SsoIdentityBlock` records to allow or block specific SSO identities [app/controllers/admin/users_controller.rb:46]().
- **Impersonation**: Can assume the identity of other users for support purposes [app/models/user.rb:144-147]().

**Sources:** [app/views/layouts/application.html.erb:1-7](), [app/models/user.rb:153-155](), [config/routes.rb:237-240](), [app/controllers/admin/users_controller.rb:7-51](), [app/models/user.rb:144-147]()

---

## UI-Level Role Checks

View templates and helpers check `Current.user` roles and session state to show or hide UI elements:

- **Super Admin Bar**: A persistent debug/admin bar is visible if the `admin` cookie is set to `true` [app/helpers/application_helper.rb:171-177]().
- **Sidekiq Web**: Access to the background job dashboard is conditionally available to super admins [app/helpers/application_helper.rb:179-182]().
- **Preview Features**: Certain UI elements (like Goals) are gated by the `preview_features_enabled` preference, which can be checked via `preview_gated_nav_item` [app/helpers/application_helper.rb:85-88]().

**Sources:** [app/helpers/application_helper.rb:171-182](), [app/helpers/application_helper.rb:85-88]()

---

## Super Admin Impersonation

Super admins can impersonate other users for support. This is managed through `ImpersonationSession` records, linking an `impersonator` to an `impersonated` user.

**Diagram: Super Admin Impersonation UI Flow**

```mermaid
sequenceDiagram
    participant SuperAdmin as "Super Admin (True User)"
    participant Bar as "impersonation_sessions/_super_admin_bar"
    participant Session as "ImpersonationSession"
    participant Current as "Current"

    SuperAdmin->>Bar: Enter User UUID in text_field
    Bar->>Session: POST /impersonation_sessions
    Session-->>Current: Set Current.session.active_impersonator_session
    Bar->>SuperAdmin: Renders Red "Super Admin" Bar
    Note over SuperAdmin, Bar: Bar shows "Impersonating: [email]"
    SuperAdmin->>Bar: Click "Leave"
    Bar->>Session: DELETE /impersonation_sessions/leave
```

**Key Implementation Details:**
- **Model Relationship**: The `User` model tracks both `impersonator_support_sessions` and `impersonated_support_sessions` [app/models/user.rb:31-32]().
- **Active Bar**: When active, a sticky bar appears at the top of the UI to remind the admin they are in an impersonation context [app/views/impersonation_sessions/_super_admin_bar.html.erb:1-5]().
- **Approval Workflow**: In some configurations, impersonation requires an "approval bar" context where the target user must permit the access [app/views/impersonation_sessions/_approval_bar.html.erb:1-5]().
- **Context Isolation**: The `Current.session` stores the `active_impersonator_session` to determine the effective user identity for the request duration [app/views/impersonation_sessions/_super_admin_bar.html.erb:13-20]().

**Sources:** [app/models/user.rb:31-32](), [app/views/impersonation_sessions/_super_admin_bar.html.erb:1-41](), [app/models/user.rb:144-147]()

---

# Page: Data Protection & Encryption

# Data Protection & Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/.bashrc](.devcontainer/.bashrc)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.ruby-version](.ruby-version)
- [Dockerfile](Dockerfile)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [Procfile.dev](Procfile.dev)
- [README.md](README.md)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/jobs/destroy_job.rb](app/jobs/destroy_job.rb)
- [app/jobs/import_job.rb](app/jobs/import_job.rb)
- [app/jobs/sync_job.rb](app/jobs/sync_job.rb)
- [app/jobs/user_purge_job.rb](app/jobs/user_purge_job.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [bin/docker-entrypoint](bin/docker-entrypoint)
- [config/application.rb](config/application.rb)
- [config/database.yml](config/database.yml)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/initializers/codespaces.rb](config/initializers/codespaces.rb)
- [config/puma.rb](config/puma.rb)
- [config/storage.yml](config/storage.yml)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/provider/plaid_test.rb](test/models/provider/plaid_test.rb)
- [test/models/trend_test.rb](test/models/trend_test.rb)

</details>



This page details the mechanisms Sure uses to protect sensitive data at rest and limit the attack surface at the application boundary. It covers Active Record column encryption, encryption key management for application settings, multi-factor authentication (MFA) security, and data lifecycle management.

---

## Active Record Encryption

Sure utilizes Rails Active Record Encryption to encrypt sensitive columns in the database before they are persisted. This ensures that a database dump alone does not expose credentials, personal identifiers, or private financial metadata.

### Encrypted Models and Columns

The application selectively encrypts data in models containing Personally Identifiable Information (PII) or secrets.

| Model | Encrypted Columns | Type | Purpose |
|:---|:---|:---|:---|
| `User` | `email`, `unconfirmed_email` | Deterministic | PII / Lookup [app/models/user.rb:14-15]() |
| `User` | `otp_secret` | Deterministic | MFA Security [app/models/user.rb:11]() |
| `User` | `first_name`, `last_name` | Non-deterministic | PII [app/models/user.rb:18-19]() |

**Encryption Strategy:**
- **Deterministic**: Used for fields like `email` and `otp_secret` to allow the application to perform database lookups or verify secrets without decrypting every record, while keeping data encrypted at rest [app/models/user.rb:11-15]().
- **Non-deterministic**: Used for fields like names where queryability is not required, providing maximum security by ensuring the same value results in different ciphertexts [app/models/user.rb:17-19]().

### Configuration and Key Management
For self-hosted deployments, encryption keys can be provided via Rails credentials. The application checks for the presence of `active_record_encryption` credentials during initialization [config/application.rb:33-35]().

Sources: [app/models/user.rb:1-20](), [config/application.rb:33-35]()

---

## Application Settings Encryption

In addition to standard Active Record Encryption for user data, Sure implements a transparent encryption layer for sensitive application-wide configuration stored in the database.

### Encrypted Settings Logic

The `Setting` model (managed via the `rails-settings-cached` gem) uses a specialized module, `EncryptedSettingFields`, to intercept reads and writes for sensitive API keys [app/models/setting.rb:82-94](). This module uses `ActiveSupport::MessageEncryptor` to handle the transformation [app/models/setting.rb:114]().

**Setting Encryption Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        CONTROLLER["Settings::HostingsController"]
        MODEL["Setting"]
        MODULE["Setting::EncryptedSettingFields"]
        ENCRYPTOR["ActiveSupport::MessageEncryptor"]
    end

    subgraph "Natural Language Space"
        INPUT["User enters API Key in UI"]
        DB["PostgreSQL (settings table)"]
    end

    INPUT --> CONTROLLER
    CONTROLLER -- "update_encrypted_setting" --> MODEL
    MODEL -- "write" --> MODULE
    MODULE -- "encrypt_and_sign" --> ENCRYPTOR
    ENCRYPTOR -- "Ciphertext" --> DB
    
    DB -- "Encrypted String" --> MODULE
    MODULE -- "decrypt_and_verify" --> ENCRYPTOR
    ENCRYPTOR -- "Plaintext" --> MODEL
```
Sources: [app/models/setting.rb:82-132](), [app/controllers/settings/hostings_controller.rb:81](), [app/controllers/settings/hostings_controller.rb:155]()

### Key Derivation for Settings
The encryption key for application settings is derived from the `SECRET_KEY_BASE` environment variable using `ActiveSupport::KeyGenerator` with a 32-byte length and the salt `"setting_encryption"` [app/models/setting.rb:111-114]().

**Encrypted Fields in `Setting` model:**
- `twelve_data_api_key` [app/models/setting.rb:84]()
- `openai_access_token` [app/models/setting.rb:91]()
- `anthropic_access_token` [app/models/setting.rb:92]()
- `external_assistant_token` [app/models/setting.rb:93]()
- `tiingo_api_key`, `eodhd_api_key`, `alpha_vantage_api_key` [app/models/setting.rb:85-87]()
- `rentcast_api_key`, `realie_api_key` [app/models/setting.rb:89-90]()

Sources: [app/models/setting.rb:82-136]()

---

## MFA & Secret Protection

Sure supports multi-factor authentication using TOTP (Time-based One-Time Passwords) and WebAuthn (Passkeys).

**MFA Verification & Storage Logic**
```mermaid
sequenceDiagram
    participant U as "User (Browser)"
    participant C as "SessionsController"
    participant M as "User (Model)"
    participant DB as "PostgreSQL (users table)"

    U->>C: Submit TOTP Code
    C->>M: authenticate_by(email, password)
    M->>DB: Fetch encrypted otp_secret
    Note over M: Check otp_required?
    M->>M: Decrypt secret & verify via ROTP
    alt Code is Valid
        M-->>C: Redirect to root_path
    else Needs MFA
        M-->>C: Redirect to verify_mfa_path
    end
```
Sources: [app/models/user.rb:11](), [app/controllers/sessions_controller.rb:68-71](), [app/controllers/sessions_controller.rb:49]()

- **Secret Storage**: The `otp_secret` is stored as an encrypted column in the `users` table [app/models/user.rb:11]().
- **WebAuthn**: Passkey credentials (Touch ID, Face ID, YubiKeys) are managed via `WebauthnCredential` records associated with the user [app/models/user.rb:28](). The login page supports conditional UI for passkey sign-in [app/controllers/sessions_controller.rb:41-48]().

Sources: [app/models/user.rb:11-40](), [app/controllers/sessions_controller.rb:68-72]()

---

## Data Lifecycle & Infrastructure Security

Sure implements strict data protection policies for user account termination and infrastructure hardening.

### User Deactivation and Purging
When a user record is managed, the application follows a lifecycle that involves deactivating the record and eventually purging data. The `User` model includes associations for `sessions`, `api_keys`, and `webauthn_credentials` with `dependent: :destroy` to ensure sensitive access tokens and credentials are removed when a user is deleted [app/models/user.rb:25-28]().

### Transport Security
In production environments, Sure enforces SSL and secure cookies.
- **Forced SSL**: Configured via `config.force_ssl` based on the `RAILS_FORCE_SSL` environment variable [config/environments/production.rb:45]().
- **Proxy Support**: Supports SSL-terminating reverse proxies via `config.assume_ssl` [config/environments/production.rb:49]().

### Container Security
The production `Dockerfile` implements security best practices by:
- **Non-root Execution**: The application runs under a dedicated `rails` user (UID/GID 1000) rather than root [Dockerfile:50-52]().
- **Minimal Surface Area**: Uses a multi-stage build to ensure build-time dependencies (like `build-essential` and `libpq-dev`) are not present in the final runtime image [Dockerfile:24-57]().

Sources: [app/models/user.rb:25-38](), [config/environments/production.rb:44-50](), [Dockerfile:49-57]()

---

## SSO and Identity Protection

For users authenticating via Single Sign-On (SSO), Sure maintains `OidcIdentity` records and tracks sessions.

**SSO Data Protection Flow**
```mermaid
graph LR
    subgraph "Auth Boundary"
        OIDC["OIDC Provider (Google/GitHub)"]
        SC["SessionsController"]
        SU["User"]
    end
    
    subgraph "Storage"
        ID["OidcIdentity"]
        LOG["SsoAuditLog"]
    end

    OIDC -- "Callback" --> SC
    SC -- "Find/Create" --> SU
    SU -- "Has Many" --> ID
    SC -- "Log Event" --> LOG
```
Sources: [app/models/user.rb:33-34](), [app/controllers/sessions_controller.rb:106]()

- **JIT Provisioning**: Users can be provisioned "Just-In-Time" via SSO. These users are identified by their `oidc_identities` [app/models/user.rb:33]().
- **SSO Audit Logs**: The system tracks SSO events via `SsoAuditLog` for security monitoring, logging both successful logins and logouts [app/controllers/sessions_controller.rb:106](), [app/controllers/sessions_controller.rb:113]().
- **Desktop/Mobile SSO**: Sure implements PKCE-bound flows for desktop and mobile clients to ensure that authentication codes can only be redeemed by the specific instance that initiated the request [app/controllers/sessions_controller.rb:162-172]().

Sources: [app/models/user.rb:33-34](), [app/controllers/sessions_controller.rb:102-115](), [app/controllers/sessions_controller.rb:162-180]()

---

# Page: API Access & Authentication

# API Access & Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/api/v1/base_controller.rb](app/controllers/api/v1/base_controller.rb)
- [app/controllers/api/v1/imports_controller.rb](app/controllers/api/v1/imports_controller.rb)
- [app/controllers/budget_categories_controller.rb](app/controllers/budget_categories_controller.rb)
- [app/controllers/passkey_sessions_controller.rb](app/controllers/passkey_sessions_controller.rb)
- [app/controllers/password_resets_controller.rb](app/controllers/password_resets_controller.rb)
- [app/controllers/passwords_controller.rb](app/controllers/passwords_controller.rb)
- [app/controllers/settings/webauthn_credentials_controller.rb](app/controllers/settings/webauthn_credentials_controller.rb)
- [app/javascript/controllers/webauthn_authentication_controller.js](app/javascript/controllers/webauthn_authentication_controller.js)
- [app/models/auth_config.rb](app/models/auth_config.rb)
- [app/models/budget_category.rb](app/models/budget_category.rb)
- [app/models/family/data_exporter.rb](app/models/family/data_exporter.rb)
- [app/models/family/data_importer.rb](app/models/family/data_importer.rb)
- [app/models/import/preflight.rb](app/models/import/preflight.rb)
- [app/models/rule/condition_filter/transaction_tag.rb](app/models/rule/condition_filter/transaction_tag.rb)
- [app/models/sure_import.rb](app/models/sure_import.rb)
- [app/models/sure_import/preflight.rb](app/models/sure_import/preflight.rb)
- [app/views/budget_categories/_budget_category_form.html.erb](app/views/budget_categories/_budget_category_form.html.erb)
- [app/views/layouts/auth.html.erb](app/views/layouts/auth.html.erb)
- [app/views/layouts/imports.html.erb](app/views/layouts/imports.html.erb)
- [app/views/layouts/wizard.html.erb](app/views/layouts/wizard.html.erb)
- [app/views/password_resets/edit.html.erb](app/views/password_resets/edit.html.erb)
- [app/views/password_resets/new.html.erb](app/views/password_resets/new.html.erb)
- [app/views/passwords/edit.html.erb](app/views/passwords/edit.html.erb)
- [app/views/registrations/new.html.erb](app/views/registrations/new.html.erb)
- [app/views/sessions/new.html.erb](app/views/sessions/new.html.erb)
- [config/auth.yml](config/auth.yml)
- [config/initializers/auth.rb](config/initializers/auth.rb)
- [config/initializers/rack_attack.rb](config/initializers/rack_attack.rb)
- [config/locales/models/sure_import/preflight/en.yml](config/locales/models/sure_import/preflight/en.yml)
- [config/locales/views/budgets/en.yml](config/locales/views/budgets/en.yml)
- [config/locales/views/budgets/fr.yml](config/locales/views/budgets/fr.yml)
- [config/locales/views/password_resets/en.yml](config/locales/views/password_resets/en.yml)
- [config/locales/views/password_resets/nb.yml](config/locales/views/password_resets/nb.yml)
- [config/locales/views/password_resets/tr.yml](config/locales/views/password_resets/tr.yml)
- [config/locales/views/sessions/en.yml](config/locales/views/sessions/en.yml)
- [db/migrate/20260823000000_add_rollover_to_budget_categories.rb](db/migrate/20260823000000_add_rollover_to_budget_categories.rb)
- [docs/api/openapi.yaml](docs/api/openapi.yaml)
- [docs/hosting/webauthn.md](docs/hosting/webauthn.md)
- [spec/requests/api/v1/imports_spec.rb](spec/requests/api/v1/imports_spec.rb)
- [spec/swagger_helper.rb](spec/swagger_helper.rb)
- [test/controllers/api/v1/base_controller_test.rb](test/controllers/api/v1/base_controller_test.rb)
- [test/controllers/api/v1/budget_categories_controller_test.rb](test/controllers/api/v1/budget_categories_controller_test.rb)
- [test/controllers/api/v1/imports_controller_test.rb](test/controllers/api/v1/imports_controller_test.rb)
- [test/controllers/budget_categories_controller_test.rb](test/controllers/budget_categories_controller_test.rb)
- [test/controllers/passkey_sessions_controller_test.rb](test/controllers/passkey_sessions_controller_test.rb)
- [test/controllers/password_resets_controller_test.rb](test/controllers/password_resets_controller_test.rb)
- [test/controllers/sessions_controller_test.rb](test/controllers/sessions_controller_test.rb)
- [test/controllers/settings/webauthn_credentials_controller_test.rb](test/controllers/settings/webauthn_credentials_controller_test.rb)
- [test/fixtures/oidc_identities.yml](test/fixtures/oidc_identities.yml)
- [test/models/budget_category_test.rb](test/models/budget_category_test.rb)
- [test/models/family/data_exporter_test.rb](test/models/family/data_exporter_test.rb)
- [test/models/family/data_importer_test.rb](test/models/family/data_importer_test.rb)
- [test/models/sure_import_test.rb](test/models/sure_import_test.rb)

</details>



## Purpose and Scope

This page documents the programmatic API access mechanisms for the Sure application. Sure provides a RESTful API (v1) and data export/import endpoints secured through multiple layers: **Doorkeeper OAuth 2.0** for mobile and third-party integrations, **API Keys** for simplified programmatic access (e.g., spreadsheet integrations or scripts), and **Rack::Attack** for rate limiting and security filtering.

For interactive user authentication (passwords, SSO, MFA), see [Section 8.1](). For role-based authorization and Pundit policies, see [Section 8.2]().

---

## System Overview

The API architecture bridges internal Rails controllers with external consumers through a standardized authentication layer. The system supports two primary authentication methods: OAuth 2.0 (via Doorkeeper) and custom API Keys.

### Architecture Diagram: Client to Controller

```mermaid
graph TB
    subgraph "Clients"
        Mobile["Mobile App (Flutter)"]
        Scripts["External Scripts/Tools"]
        Sheets["Google Sheets / Excel"]
    end

    subgraph "Authentication Layer"
        DK["Doorkeeper (OAuth 2.0)"]
        AK["ApiKey (Model)"]
        RA["Rack::Attack (Middleware)"]
    end

    subgraph "Code Entities"
        API_Base["Api::V1::BaseController"]
        Tx_Ctrl["Api::V1::TransactionsController"]
        Imp_Ctrl["Api::V1::ImportsController"]
        Auth_Ctrl["Api::V1::AuthController"]
    end

    Mobile -->|Bearer Token| DK
    Scripts -->|X-Api-Key Header| AK
    Sheets -->|X-Api-Key Header| AK
    
    DK --> RA
    AK --> RA
    
    RA --> API_Base
    API_Base --> Tx_Ctrl
    API_Base --> Imp_Ctrl
    
    Mobile -.->|Signup/Login| Auth_Ctrl
```

**Sources:** [app/controllers/api/v1/base_controller.rb:3-29](), [app/controllers/api/v1/auth_controller.rb:1-13]()

---

## API Key Authentication

Sure provides a dedicated API key system for developers. These keys are associated with a specific `User` and their `Family` context.

### Key Management & Storage
API keys are managed via the `Settings::ApiKeysController` and stored in the `api_keys` table.

*   **Model:** `ApiKey` handles the generation of secure tokens and scope management [app/models/api_key.rb:1-30]().
*   **Header:** Authentication is performed via the `X-Api-Key` header as defined in the security schemes [docs/api/openapi.yaml:14-18](), [spec/swagger_helper.rb:28-34]().
*   **Authentication Logic:** `Api::V1::BaseController` implements `authenticate_api_key`, which verifies the key is active, updates usage timestamps via `update_last_used!`, and initializes the `ApiRateLimiter` [app/controllers/api/v1/base_controller.rb:105-123]().

### Scopes and Permissions
The API enforces scope checks using `authorize_scope!` [app/controllers/api/v1/base_controller.rb:193-210]():
*   **Read:** Access to GET endpoints such as listing transactions [test/controllers/api/v1/transactions_controller_test.rb:80-83]().
*   **Write:** Required for POST/PATCH/DELETE actions. For example, `Api::V1::AuthController` requires `read_write` for enabling AI features [app/controllers/api/v1/auth_controller.rb:10]().
*   **Hierarchical Scopes:** The system implements hierarchical checking where `read_write` automatically satisfies requirements for `read` access [app/controllers/api/v1/base_controller.rb:193-210]().

**Sources:** [app/controllers/api/v1/base_controller.rb:105-123](), [app/controllers/api/v1/base_controller.rb:193-210](), [spec/swagger_helper.rb:28-34](), [test/controllers/api/v1/transactions_controller_test.rb:25-31]()

---

## Mobile Authentication & OAuth 2.0

The application uses **Doorkeeper** as an OAuth 2.0 provider, primarily for mobile device access [app/controllers/api/v1/base_controller.rb:4-5]().

### Mobile Session Management
*   **Token Verification:** `Api::V1::BaseController#authenticate_oauth` manually verifies tokens via `Doorkeeper::AccessToken.by_token` to bypass scope issues in default helpers [app/controllers/api/v1/base_controller.rb:58-63]().
*   **Scope Enforcement:** It checks if the token has `read` or `read_write` scopes [app/controllers/api/v1/base_controller.rb:65-71]().
*   **Resource Owner:** The controller resolves the `current_user` from the token's `resource_owner_id` and ensures the user is active [app/controllers/api/v1/base_controller.rb:76-89]().
*   **Device Tokens:** The `MobileDevice` model facilitates issuing tokens via `issue_token!`, which creates a `Doorkeeper::AccessToken` linked to a specific device [app/models/mobile_device.rb:69-88]().

### Authentication Flow (OAuth)

```mermaid
sequenceDiagram
    participant Client as "Mobile App (Flutter)"
    participant DK as "Doorkeeper"
    participant Base as "Api::V1::BaseController"
    participant User as "User Model"
    
    Client->>DK: Request Token (via AuthController Flow)
    DK-->>Client: Access Token
    Client->>Base: API Request (Authorization: Bearer <token>)
    Base->>DK: AccessToken.by_token(token)
    Base->>User: User.find_by(id: token.resource_owner_id)
    User-->>Base: @current_user
    Base-->>Client: 200 OK / JSON Data
```

**Sources:** [app/controllers/api/v1/base_controller.rb:58-98](), [app/models/mobile_device.rb:69-88](), [app/controllers/api/v1/auth_controller.rb:72-107]()

---

## Rate Limiting & Protection

Sure employs multiple layers of protection to ensure API stability.

### API Key Rate Limiting
For authenticated API key requests, a granular `ApiRateLimiter` is used [app/controllers/api/v1/base_controller.rb:120]().
*   **Enforcement:** `Api::V1::BaseController` calls `check_api_key_rate_limit` before processing the request [app/controllers/api/v1/base_controller.rb:126-140]().
*   **Headers:** Responses include standard rate limit headers: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and `X-RateLimit-Reset` [app/controllers/api/v1/base_controller.rb:163-167]().
*   **Exceeded Response:** Returns `429 Too Many Requests` via `render_rate_limit_exceeded` with specific reset time details [app/controllers/api/v1/base_controller.rb:143-160]().

### Global Rate Limiting (Rack::Attack)
The application uses `Rack::Attack` to prevent brute-force attacks and general API abuse. This middleware sits in front of the Rails routing layer to throttle requests by IP address or specific authentication tokens.

**Sources:** [app/controllers/api/v1/base_controller.rb:120-167](), [config/initializers/rack_attack.rb]()

---

## REST API v1 Endpoints

The API follows RESTful conventions and is documented via OpenAPI 3.0.3 [docs/api/openapi.yaml:2-6]().

### Core Resources

| Resource | Controller | Capabilities |
| :--- | :--- | :--- |
| **Transactions** | `Api::V1::TransactionsController` | List history, filter by accounts/dates, search, and bulk update [test/controllers/api/v1/transactions_controller_test.rb:39-54](). |
| **Imports** | `Api::V1::ImportsController` | Manage life-cycle of programmatic and file-based data imports [app/controllers/api/v1/imports_controller.rb:1-15](). |
| **Auth** | `Api::V1::AuthController` | Signup, login, SSO exchange, and device registration for mobile clients [app/controllers/api/v1/auth_controller.rb:14-107](). |

### Import & Export System
The API provides deep integration with the application's data portability features using NDJSON and CSV formats.

*   **Family::DataExporter:** Generates a ZIP archive containing specific CSV files (`accounts.csv`, `transactions.csv`, `trades.csv`, `categories.csv`, `merchants.csv`, `rules.csv`) and a full system state `all.ndjson` [app/models/family/data_exporter.rb:11-49]().
*   **Family::DataImporter:** Processes the NDJSON file in dependency order (Accounts -> Balances -> Categories -> etc.) to rebuild a family's financial state [app/models/family/data_importer.rb:97-119]().
*   **Attachment Manifest:** The exporter includes an `attachments.json` manifest describing transaction and family document attachments, though binary payloads are excluded by default [app/models/family/data_exporter.rb:180-186]().
*   **Idempotency:** The importer handles duplicate balance records idempotently by checking account, date, and currency [app/models/family/data_importer.rb:435-452](), [test/models/family/data_importer_test.rb:148-185]().

### Import Dependency Flow

```mermaid
graph TD
    subgraph "Family::DataImporter Pipeline"
        Acc["import_accounts"]
        Bal["import_balances"]
        Cat["import_categories"]
        Tag["import_tags"]
        Merch["import_merchants"]
        Tx["import_transactions"]
        Trans["import_transfers"]
        Trade["import_trades"]
        Val["import_valuations"]
        Rule["import_rules"]
    end

    Acc --> Bal
    Acc --> Tx
    Cat --> Tx
    Tag --> Tx
    Tx --> Trans
    Acc --> Trade
    Acc --> Val
    Acc --> Rule
```

**Sources:** [app/models/family/data_exporter.rb:11-49](), [app/models/family/data_importer.rb:97-121](), [test/models/family/data_exporter_test.rb:52-64](), [test/models/family/data_importer_test.rb:8-32](), [app/models/family/data_importer.rb:435-452]()

---

# Page: Family & Member Management

# Family & Member Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/admin/users_controller.rb](app/controllers/admin/users_controller.rb)
- [app/controllers/invitations_controller.rb](app/controllers/invitations_controller.rb)
- [app/controllers/settings/profiles_controller.rb](app/controllers/settings/profiles_controller.rb)
- [app/models/invitation.rb](app/models/invitation.rb)
- [app/models/sso_audit_log.rb](app/models/sso_audit_log.rb)
- [app/policies/user_policy.rb](app/policies/user_policy.rb)
- [app/views/admin/users/index.html.erb](app/views/admin/users/index.html.erb)
- [app/views/invitations/accept_choice.html.erb](app/views/invitations/accept_choice.html.erb)
- [config/locales/models/user/en.yml](config/locales/models/user/en.yml)
- [config/locales/views/admin/users/en.yml](config/locales/views/admin/users/en.yml)
- [config/locales/views/invitations/en.yml](config/locales/views/invitations/en.yml)
- [db/migrate/20241108150422_add_unique_email_index_to_invitations.rb](db/migrate/20241108150422_add_unique_email_index_to_invitations.rb)
- [test/controllers/admin/users_controller_test.rb](test/controllers/admin/users_controller_test.rb)
- [test/controllers/invitations_controller_test.rb](test/controllers/invitations_controller_test.rb)
- [test/controllers/settings/profiles_controller_test.rb](test/controllers/settings/profiles_controller_test.rb)
- [test/fixtures/invitations.yml](test/fixtures/invitations.yml)
- [test/models/invitation_test.rb](test/models/invitation_test.rb)

</details>



This page documents the family-centric data model and member management system in Sure. It covers family creation, user roles, member invitations, role assignment, account sharing, and user lifecycle operations (deactivation, reset, and purging).

For authentication methods (passwords, SSO, MFA), see [8.1 Authentication Methods](). For authorization policies and permissions, see [8.2 Authorization & Roles]().

---

## Overview

Sure uses a **family-centric architecture** where all financial data is scoped to a `Family` aggregate root. Multiple users can belong to a single family, each with different role-based permissions. This design supports household financial management where spouses, partners, or family members share access to the same financial accounts and data.

The system includes:

- **Family as aggregate root**: All accounts, transactions, and budgets belong to a family [app/models/user.rb:22](), [app/models/family.rb:31-33]().
- **Multi-user support**: Families can have multiple members with different access levels [app/models/family.rb:31](), [app/views/settings/profiles/show.html.erb:48-67]().
- **Role-based access**: Roles (`guest`, `member`, `admin`, `super_admin`) determine management capabilities [app/models/user.rb:60]().
- **Invitation system**: Token-based workflow for adding new family members [app/models/invitation.rb:1-43]().
- **Account Sharing**: Granular control over which family members can see specific accounts [app/models/account.rb:18-19](), [app/models/user.rb:36-37]().
- **Lifecycle Management**: Support for member removal [app/controllers/settings/profiles_controller.rb:14-44](), account resets [app/controllers/users_controller.rb:55-63](), and deactivation [app/controllers/users_controller.rb:65-72]().

**Sources:** [app/models/user.rb:1-60](), [app/models/family.rb:1-55](), [app/models/invitation.rb:1-43](), [app/controllers/settings/profiles_controller.rb:1-44](), [app/controllers/users_controller.rb:55-72]()

---

## Family-User Relationship

### Entity Relationship Model

```mermaid
erDiagram
    "Family" ||--o{ "User" : "contains"
    "Family" ||--o{ "Invitation" : "issues"
    "User" ||--o{ "Invitation" : "invites_as_inviter"
    "User" ||--o{ "AccountShare" : "manages"
    "Account" ||--o{ "AccountShare" : "shared_via"
    
    "User" {
        string email
        string role
        string first_name
        string last_name
        jsonb preferences
    }
    
    "Family" {
        uuid id
        string moniker
        string currency
        integer month_start_day
    }
    
    "Invitation" {
        string email
        string role
        string token
        datetime accepted_at
        datetime expires_at
    }

    "AccountShare" {
        uuid user_id
        uuid account_id
        string permission
        boolean include_in_finances
    }
```
**Sources:** [app/models/user.rb:22-37](), [app/models/family.rb:31-33](), [app/models/invitation.rb:4-5](), [db/schema.rb:34-46](), [app/models/user.rb:60]()

### Code Entity Space: Profile & Family Settings

This diagram maps the UI components in the Settings Profile view to the underlying Rails controllers and models.

```mermaid
graph TD
    subgraph "UI Space (app/views/settings/profiles/show.html.erb)"
        A["Profile & Family View"]
        B["Invite Member Button"]
        C["Remove Member Button"]
        D["Reset Account Button"]
    end

    subgraph "Code Space"
        E["Settings::ProfilesController#show"]
        F["InvitationsController#new"]
        G["Settings::ProfilesController#destroy"]
        H["UsersController#reset"]
        I["User Model"]
        J["Family Model"]
        K["FamilyResetJob"]
    end

    A -- "fetches data via" --> E
    B -- "GET /invitations/new" --> F
    C -- "DELETE /settings/profile?user_id=:id" --> G
    D -- "DELETE /users/:id/reset" --> H
    G -- "removes record" --> I
    H -- "enqueues" --> K
    K -- "purges data in" --> J
```
**Sources:** [app/views/settings/profiles/show.html.erb:31-125](), [app/controllers/settings/profiles_controller.rb:4-12](), [app/controllers/users_controller.rb:55-58](), [app/jobs/family_reset_job.rb:1-10]()

---

## User Roles & Permissions

### Role Hierarchy

Roles are defined as an enum in the `User` model [app/models/user.rb:60]().

| Role | Permissions | UI & Logic Impact |
|------|-------------|-------------------|
| `guest` | Restricted access. | Forced "intro" layout; limited sidebar access [app/models/user.rb:72](), [config/locales/views/admin/users/en.yml:48](). |
| `member` | Standard access. | Full financial tracking; can manage their own accounts [app/models/user.rb:60](), [config/locales/views/admin/users/en.yml:49](). |
| `admin` | Family management. | Can invite/remove members, change family name/currency [app/models/user.rb:149-151](), [config/locales/views/admin/users/en.yml:50](). |
| `super_admin` | Instance management. | First user of an instance becomes `super_admin` [app/models/user.rb:80-84](). Can manage SSO, user roles, and impersonate others [app/models/user.rb:144-147](), [config/locales/views/admin/users/en.yml:51](). |

**Sources:** [app/models/user.rb:60-84](), [app/models/user.rb:144-151](), [config/locales/views/admin/users/en.yml:47-51]()

---

## Invitation System

### Invitation Lifecycle

The invitation system facilitates adding users to a family while protecting data integrity. If the invited email already exists in the system, the user is automatically added to the family if they don't own conflicting data [app/controllers/invitations_controller.rb:22-23]().

```mermaid
sequenceDiagram
    participant Admin as "InvitationsController"
    participant InvModel as "Invitation"
    participant User as "User (Invitee)"
    
    Admin->>InvModel: create(email, role) [app/controllers/invitations_controller.rb:14]
    InvModel->>InvModel: before_validation: normalize_email [app/models/invitation.rb:20]
    InvModel->>InvModel: before_create: generate_token [app/models/invitation.rb:21]
    InvModel->>InvModel: before_create: set_expiration (3 days) [app/models/invitation.rb:23]
    
    Note over Admin, User: If user exists, auto-accept logic triggers
    Admin->>InvModel: accept_for(existing_user) [app/models/invitation.rb:32]
    InvModel->>InvModel: transaction do [app/models/invitation.rb:38]
    InvModel->>User: update!(family_id, role) [app/models/invitation.rb:39]
    InvModel->>InvModel: update!(accepted_at) [app/models/invitation.rb:40]
```
**Sources:** [app/models/invitation.rb:20-44](), [app/controllers/invitations_controller.rb:14-35]()

### Validation & Safety Mechanisms

- **Orphan Protection**: `would_orphan_owned_accounts?` prevents a user from joining a new family if they own accounts in their current family that are not part of the target family [app/models/invitation.rb:46-52]().
- **Exclusivity**: `no_other_pending_invitation` ensures a user cannot have pending invites from multiple families at once [app/models/invitation.rb:100-112]().
- **Encryption**: Emails and tokens are encrypted for privacy if ActiveRecord encryption is configured [app/models/invitation.rb:8-11]().
- **Stale Cleanup**: `remove_expired_duplicates_in_family` automatically deletes expired, unaccepted invitations when a new one is sent to the same email to avoid unique index collisions [app/models/invitation.rb:81-94]().
- **Raced Submissions**: The `save_invitation` method rescues `ActiveRecord::RecordNotUnique` to handle concurrent duplicate requests gracefully [app/controllers/invitations_controller.rb:76-80]().

**Sources:** [app/models/invitation.rb:8-16](), [app/models/invitation.rb:46-52](), [app/models/invitation.rb:81-112](), [app/controllers/invitations_controller.rb:76-80]()

---

## Account Sharing

Sure supports sharing accounts between family members using the `AccountShare` model [db/schema.rb:34-46]().

- **Accessibility Scopes**:
    - `accessible_by(user)`: Accounts owned by the user OR shared with them [app/models/account.rb:70-74]().
    - `writable_by(user)`: Accounts owned by the user OR shared with `full_control` permission [app/models/account.rb:77-81]().
    - `included_in_finances_for(user)`: Accounts owned by the user OR shared with `include_in_finances: true` [app/models/account.rb:84-92]().
- **Permissions**: Sharing permissions include `full_control`, `read_write`, and `read_only` [db/schema.rb:45]().

**Sources:** [app/models/account.rb:70-92](), [db/schema.rb:34-46]()

---

## User Lifecycle & Data Management

### Instance-Wide User Management
Super admins can manage all users and families via the Admin interface. This includes filtering by role or trial status [app/controllers/admin/users_controller.rb:13-14](), updating roles [app/controllers/admin/users_controller.rb:53-67](), and performing permanent removals [app/controllers/admin/users_controller.rb:83-111]().

### User Purging & Revocation
Super admins can permanently remove a user, which triggers:
1. Revocation of all active sessions [app/controllers/admin/users_controller_test.rb:96]().
2. Revocation of OAuth access tokens [app/controllers/admin/users_controller_test.rb:99]().
3. Blocking of SSO identities via `SsoIdentityBlock` [app/controllers/admin/users_controller_test.rb:100]().
4. Enqueuing of `UserPurgeJob` for data deletion [app/controllers/admin/users_controller_test.rb:88]().
5. Audit logging in `SsoAuditLog` [app/controllers/admin/users_controller.rb:102]().

### Family Reset
Admins can trigger a complete data reset for their family. This enqueues a `FamilyResetJob` which purges all family-related data (accounts, transactions, entries) while keeping the users intact [app/controllers/users_controller.rb:55-58]().

### Member Removal
Family admins can remove other members via `Settings::ProfilesController#destroy`. The system checks if the member owns data in other families before allowing removal to prevent accidental data loss [app/controllers/settings/profiles_controller.rb:29-33]().

**Sources:** [app/controllers/admin/users_controller.rb:7-111](), [app/controllers/users_controller.rb:55-72](), [app/controllers/settings/profiles_controller.rb:14-44](), [app/controllers/admin/users_controller_test.rb:66-111]()

---

## Preferences & Regional Settings

Each family and user can customize their financial context via the Preferences view [app/views/settings/preferences/show.html.erb:1-4]().

- **Timezone & Date Format**: Managed at the family level [app/models/family.rb:142-149]().
- **Currencies**: Families define a `primary_currency_code` and can enable multiple `enabled_currencies` [app/models/family.rb:153-155](), [app/models/family.rb:183-190]().
- **Month Start Day**: Families can set a custom start day (1-28) for their financial month [app/models/family.rb:143]().
- **Moniker**: Families can choose to be referred to as a "Family" or a "Group" [app/models/family.rb:27](), [app/models/family.rb:144]().

**Sources:** [app/models/family.rb:141-190](), [app/views/settings/preferences/show.html.erb:1-100]()

---

# Page: Configuration & Deployment

# Configuration & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.local.example](.env.local.example)
- [.env.test.example](.env.test.example)
- [README.md](README.md)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/controllers/settings/hostings_controller.rb](app/controllers/settings/hostings_controller.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/provider/registry.rb](app/models/provider/registry.rb)
- [app/models/setting.rb](app/models/setting.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/settings/hostings/_openai_settings.html.erb](app/views/settings/hostings/_openai_settings.html.erb)
- [app/views/settings/hostings/show.html.erb](app/views/settings/hostings/show.html.erb)
- [config/application.rb](config/application.rb)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/locales/views/settings/hostings/en.yml](config/locales/views/settings/hostings/en.yml)
- [config/storage.yml](config/storage.yml)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [test/controllers/settings/hostings_controller_test.rb](test/controllers/settings/hostings_controller_test.rb)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/snaptrade_item_oauth_test.rb](test/models/snaptrade_item_oauth_test.rb)
- [test/models/trend_test.rb](test/models/trend_test.rb)
- [test/system/settings_test.rb](test/system/settings_test.rb)

</details>



This page documents the configuration options and deployment strategies for the Sure application. It covers environment variables, infrastructure dependencies (PostgreSQL, Redis), deployment modes (Docker, Kubernetes), and application-level settings managed via the `Setting` model.

## Deployment Architecture Overview

The Sure application is built on Rails 7.2 [[README.md:73-75]()] and supports containerized deployment via Docker and production-grade Kubernetes deployment via Helm charts. It requires a PostgreSQL database (ideally >9.3 [[README.md:76-76]()]), a Redis instance (>5.4 [[README.md:77-77]()]) for caching and background jobs [[config/environments/production.rb:72-113]()], and an object storage service for file persistence.

### Natural Language to Code Entity Mapping: Infrastructure

The following diagram maps high-level infrastructure requirements to the specific code entities and configurations that manage them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        DB["PostgreSQL Database"]
        Cache["Redis Cache & Queue"]
        Storage["Object Storage (S3/R2/Disk)"]
        Mail["SMTP Email Server"]
        AI["AI Assistant / LLM"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        AR["ActiveRecord::Base"]
        Sidekiq["Sidekiq (ActiveJob)"]
        AS["ActiveStorage::Service"]
        AM["ActionMailer::Base"]
        ConfigProd["config/environments/production.rb"]
        AppSetting["app/models/setting.rb"]
    end

    DB --- AR
    Cache --- Sidekiq
    Storage --- AS
    Mail --- AM
    AI --- AppSetting

    ConfigProd -->|"config.active_storage.service"| AS
    ConfigProd -->|"config.cache_store"| Cache
    ConfigProd -->|"config.action_mailer.smtp_settings"| AM
    AppSetting -->|"field :llm_provider"| AI
```

**Sources:** [[config/environments/production.rb:34-113]()] [[.env.example:132-148]()] [[app/models/setting.rb:1-30]()]

## Configuration Hierarchy

Sure follows a three-tier configuration system for managing environment-specific behavior and secrets.

| Priority | Source | Purpose | Example |
|----------|--------|---------|---------|
| 1 | Environment Variables | Runtime secrets and infrastructure URLs | `SECRET_KEY_BASE`, `REDIS_URL` |
| 2 | Dynamic Application Settings | User-configurable toggles stored in DB via `Setting` | `Setting.onboarding_state` |
| 3 | Static Defaults | Hardcoded fallbacks in code/config | `ONBOARDING_STATE=open` |

The application mode is determined at boot time based on the `SELF_HOSTED` environment variable [[.env.example:11]()]. Sensitive settings like API keys are protected using `EncryptedSettingFields` in the `Setting` model [[app/models/setting.rb:82-132]()], which uses `ActiveSupport::MessageEncryptor` derived from the `Rails.application.secret_key_base` [[app/models/setting.rb:109-116]()].

**Sources:** [[.env.example:1-11]()] [[app/models/setting.rb:82-136]()] [[app/controllers/settings/hostings_controller.rb:26-27]()]

## Application Modes & Settings

### Self-Hosted vs Managed Mode
- **Self-Hosted:** Enables self-hosting features and administration UI. Set via `SELF_HOSTED=true` [[.env.example:11]()]. This mode allows access to the `Settings::HostingsController` for managing instance-wide settings [[app/controllers/settings/hostings_controller.rb:14-14]()].
- **Managed:** The codebase supports a "managed" mode (historical legacy from Maybe Finance) where features like Stripe subscriptions are active [[app/models/demo/generator.rb:168-168]()].

### Onboarding & Branding
Onboarding flow is controlled via `ONBOARDING_STATE` (valid: `open`, `closed`, `invite_only`) [[.env.example:14-14]()]. Administrators can manage invite codes and default families for new users through the UI [[config/locales/views/settings/hostings/en.yml:5-19]()]. The `Settings::HostingsController` handles updates to these global states [[app/controllers/settings/hostings_controller.rb:59-71]()].

For details, see [Application Modes & Settings](#9.2).

**Sources:** [[.env.example:11-14]()] [[app/controllers/settings/hostings_controller.rb:58-71]()] [[config/locales/views/settings/hostings/en.yml:5-19]()] [[app/models/demo/generator.rb:158-191]()]

## Infrastructure Configuration

### Database & Redis
- **PostgreSQL:** Configured via `DB_HOST`, `DB_PORT`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` [[.env.example:133-136]()]. 
- **Redis:** Used for the Rails cache and Sidekiq background jobs [[config/environments/production.rb:72-113]()]. Supports standard `REDIS_URL` [[.env.example:140-140]()] or High Availability via Sentinel `REDIS_SENTINEL_HOSTS` [[.env.example:144-144]()].

For details, see [Database & Redis Configuration](#9.4).

**Sources:** [[.env.example:132-148]()] [[config/environments/production.rb:72-113]()]

### Storage & External Services
- **Active Storage:** Supports `local` disk, `amazon` S3, `cloudflare` R2, or `google` Cloud Storage via the `ACTIVE_STORAGE_SERVICE` variable [[config/environments/production.rb:34-34]()].
- **Email:** SMTP configuration is required for production delivery [[config/environments/production.rb:79-88]()].
- **AI Integration:** Supports OpenAI and Anthropic providers [[app/models/setting.rb:16-16]()]. LLM token budgets (context windows, max tokens) are configurable [[app/models/setting.rb:22-24]()]. Sure also supports an **External Assistant** mode where chat is delegated to a remote agent via MCP [[.env.example:78-91]()].
- **Market Data:** Supports multiple securities and exchange rate providers including TwelveData, Yahoo Finance, Tiingo, EODHD, and Alpha Vantage [[app/controllers/settings/hostings_controller.rb:26-34]()].

For details, see [Storage & External Services](#9.3).

**Sources:** [[config/environments/production.rb:34-88]()] [[app/models/setting.rb:8-24]()] [[.env.example:78-91]()] [[app/controllers/settings/hostings_controller.rb:26-39]()]

## Environment Variables Reference

The application relies on environment variables for initial setup and secret management.

### Code Entity to Environment Variable Mapping

```mermaid
graph LR
    subgraph "EnvVars"["Environment Variables"]
        SKB["SECRET_KEY_BASE"]
        RU["REDIS_URL"]
        AD["APP_DOMAIN"]
        OAT["OPENAI_ACCESS_TOKEN"]
        SH["SELF_HOSTED"]
    end

    subgraph "AppCode"["Application Code"]
        ConfigProd["config/environments/production.rb"]
        SettingModel["app/models/setting.rb"]
    end

    SKB --> SettingModel
    RU --> ConfigProd
    AD --> ConfigProd
    OAT --> SettingModel
    SH --> ConfigProd
```

| Category | Key Examples |
|----------|--------------|
| **Core** | `SECRET_KEY_BASE`, `SELF_HOSTED`, `APP_DOMAIN`, `PORT` |
| **Auth** | `OIDC_CLIENT_ID`, `OIDC_ISSUER`, `WEBAUTHN_RP_ID` |
| **AI** | `OPENAI_ACCESS_TOKEN`, `ANTHROPIC_ACCESS_TOKEN`, `LLM_CONTEXT_WINDOW`, `ASSISTANT_TYPE` |
| **Financial** | `TWELVE_DATA_API_KEY`, `EXCHANGE_RATE_PROVIDER`, `SECURITIES_PROVIDERS` |
| **Storage** | `ACTIVE_STORAGE_SERVICE`, `SMTP_ADDRESS`, `BRAND_FETCH_CLIENT_ID` |

For a full list, see [Environment Variables Reference](#9.1).

**Sources:** [[.env.example:1-158]()] [[app/models/setting.rb:8-73]()]

## Deployment Options

### Docker Compose
Self-hosting with Docker Compose is the recommended approach for standard users [[README.md:43-45]()]. The `README.md` provides instructions for using `bin/setup` and `bin/dev` for local development, which mirrors the containerized setup [[README.md:79-88]()].

### Kubernetes & Helm
The official Helm chart supports production-grade deployments. This includes support for:
- **CloudNativePG:** Manages PostgreSQL clusters.
- **Redis Operator:** Manages Redis replication or sentinel setups.
- **Pipelock:** Integration for security scanning and proxying [[README.md:4-4]()].

For details, see [Helm Chart Configuration](#9.5).

**Sources:** [[README.md:4-45]()] [[.env.example:132-148]()]

---

# Page: Environment Variables Reference

# Environment Variables Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.local.example](.env.local.example)
- [.env.test.example](.env.test.example)
- [app/controllers/settings/hostings_controller.rb](app/controllers/settings/hostings_controller.rb)
- [app/models/provider/registry.rb](app/models/provider/registry.rb)
- [app/models/setting.rb](app/models/setting.rb)
- [app/views/settings/hostings/_openai_settings.html.erb](app/views/settings/hostings/_openai_settings.html.erb)
- [app/views/settings/hostings/show.html.erb](app/views/settings/hostings/show.html.erb)
- [config/locales/views/settings/hostings/en.yml](config/locales/views/settings/hostings/en.yml)
- [test/controllers/settings/hostings_controller_test.rb](test/controllers/settings/hostings_controller_test.rb)
- [test/models/snaptrade_item_oauth_test.rb](test/models/snaptrade_item_oauth_test.rb)
- [test/system/settings_test.rb](test/system/settings_test.rb)

</details>



This document provides a complete reference of all environment variables supported by the Sure personal finance application for self-hosted deployments. Each variable is documented with its purpose, default value, required/optional status, and usage context.

For deployment-specific configuration including Kubernetes Helm chart values, see [9.5 Helm Chart Configuration](). For application mode settings and onboarding states, see [9.2 Application Modes & Settings](). For storage backend configuration details, see [9.3 Storage & External Services]().

## Configuration Loading Architecture

Environment variables are loaded and processed through the application stack. Variables are initially loaded from the system environment or `.env` files and then mapped to Rails configuration or the `Setting` model for dynamic access. The `Setting` model uses `rails-settings-cached` to store and retrieve values, often falling back to environment variables as defaults [[app/models/setting.rb:1-16]]().

Title: Environment Variable Data Flow
```mermaid
graph TB
    ["'.env' file<br/>(docker-compose, local)"] --> [RailsEnv]
    ["Kubernetes Secret<br/>(Helm deployment)"] --> [RailsEnv]
    ["System Environment<br/>(OS Level)"] --> [RailsEnv]
    
    [RailsEnv] --> AppMode{"SELF_HOSTED<br/>'true?'"}
    AppMode -->|"true"| ["Self-hosted Mode<br/>auto-generate encryption keys"]
    AppMode -->|"false"| ["Managed Mode<br/>require explicit encryption keys"]
    
    [RailsEnv] --> ["'Setting' Model<br/>Dynamic Config Registry"]
    ["'Setting' Model<br/>Dynamic Config Registry"] --> ["'EncryptedSettingFields'<br/>AES Encryption for Keys"]
    
    [RailsEnv] --> ["Action Mailer<br/>'SMTP_*' variables"]
    [RailsEnv] --> ["Cache Store<br/>'REDIS_URL'"]
    
    ["'Setting' Model<br/>Dynamic Config Registry"] --> ["'Provider::Openai'<br/>LLM Configuration"]
    ["'Setting' Model<br/>Dynamic Config Registry"] --> ["'Provider::Registry'<br/>Market Data Providers"]
```

**Sources:** [[.env.example:1-186]](), [[app/models/setting.rb:1-16]](), [[app/models/setting.rb:75-98]]()

## Service Dependency Map

This diagram associates environment variables with specific code entities and external service integrations.

Title: Code Entity to Environment Mapping
```mermaid
graph LR
    subgraph "Infrastructure Entities"
        ["'Rails.application'"]
        ["'Sidekiq' Worker"]
        ["'Setting' Class"]
    end

    subgraph "Data Storage"
        ["'Postgres' DB<br/>'DB_HOST', 'POSTGRES_USER'"]
        ["'Redis' Store<br/>'REDIS_URL', 'REDIS_SENTINEL_HOSTS'"]
    end
    
    subgraph "External Providers"
        ["'Provider::Openai'<br/>'OPENAI_ACCESS_TOKEN'"]
        ["'Provider::Anthropic'<br/>'ANTHROPIC_ACCESS_TOKEN'"]
        ["'TwelveData'<br/>'TWELVE_DATA_API_KEY'"]
        ["'BrandFetch'<br/>'BRAND_FETCH_CLIENT_ID'"]
    end
    
    subgraph "Communication"
        ["'ActionMailer::Base'<br/>'SMTP_ADDRESS', 'SMTP_PORT'"]
    end

    ["'Rails.application'"] --> ["'Postgres' DB<br/>'DB_HOST', 'POSTGRES_USER'"]
    ["'Rails.application'"] --> ["'Redis' Store<br/>'REDIS_URL', 'REDIS_SENTINEL_HOSTS'"]
    ["'Setting' Class"] --> ["'Provider::Openai'<br/>'OPENAI_ACCESS_TOKEN'"]
    ["'Setting' Class"] --> ["'Provider::Anthropic'<br/>'ANTHROPIC_ACCESS_TOKEN'"]
    ["'Setting' Class"] --> ["'TwelveData'<br/>'TWELVE_DATA_API_KEY'"]
    ["'Rails.application'"] --> ["'ActionMailer::Base'<br/>'SMTP_ADDRESS', 'SMTP_PORT'"]
    ["'Setting' Class"] --> ["'BrandFetch'<br/>'BRAND_FETCH_CLIENT_ID'"]
    ["'Sidekiq' Worker"] --> ["'Redis' Store<br/>'REDIS_URL', 'REDIS_SENTINEL_HOSTS'"]
```

**Sources:** [[.env.example:1-186]](), [[app/models/setting.rb:7-30]](), [[app/controllers/settings/hostings_controller.rb:24-38]]()

## Core Application Settings

These variables control fundamental application behavior and must be configured for all deployments.

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `SELF_HOSTED` | Boolean | `true` | **Yes** | Enables self-hosting features. [[.env.example:11]]() |
| `ONBOARDING_STATE` | Enum | `open` | **Yes** | Controls user registration (`open`, `closed`, `invite_only`). [[.env.example:14]]() |
| `SECRET_KEY_BASE` | String | None | **Yes** | Rails secret key for session encryption and key derivation. [[.env.example:18]]() |
| `PORT` | Integer | `3000` | No | Port for Puma web server. [[.env.example:117]]() |
| `APP_DOMAIN` | String | None | No | Hostname for link generation in emails. [[.env.example:158]]() |
| `PRODUCT_NAME` | String | None | No | Displayed product name across the UI. [[.env.example:177]]() |
| `BRAND_NAME` | String | None | No | Displayed brand name. [[.env.example:178]]() |

**Sources:** [[.env.example:7-18]](), [[.env.example:115-118]](), [[.env.example:156-159]](), [[.env.example:176-179]]()

## Data Protection & Encryption

Sensitive data like API keys are encrypted at rest using the `EncryptedSettingFields` module in the `Setting` model. This module intercepts reads and writes to perform AES encryption using a key derived from `SECRET_KEY_BASE` [[app/models/setting.rb:75-125]]().

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `ACTIVE_RECORD_ENCRYPTION_PRIMARY_KEY` | String | Derived | Primary encryption key for ActiveRecord fields. |
| `ACTIVE_RECORD_ENCRYPTION_DETERMINISTIC_KEY` | String | Derived | Deterministic key for searchable encrypted fields. |
| `ACTIVE_RECORD_ENCRYPTION_KEY_DERIVATION_SALT` | String | Derived | Salt for key derivation. |

**Sources:** [[app/models/setting.rb:75-98]](), [[app/models/setting.rb:102-132]]()

## Database & Redis Configuration

### PostgreSQL
The application connects to PostgreSQL using these variables.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `DB_HOST` | String | `localhost` | Database hostname. [[.env.example:133]]() |
| `DB_PORT` | Integer | `5432` | Database port. [[.env.example:134]]() |
| `POSTGRES_USER` | String | `postgres` | Database username. [[.env.example:136]]() |
| `POSTGRES_PASSWORD` | String | `postgres` | Database password. [[.env.example:135]]() |

### Redis
Used for Sidekiq job queues, Rails caching, and LLM usage tracking.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `REDIS_URL` | String | `redis://localhost:6379/1` | Standard connection URL. [[.env.example:140]]() |
| `REDIS_SENTINEL_HOSTS` | String | None | Comma-separated Sentinel hosts for High Availability. [[.env.example:144]]() |
| `REDIS_SENTINEL_MASTER` | String | `mymaster` | Sentinel master name. [[.env.example:145]]() |
| `REDIS_PASSWORD` | String | None | Redis auth password. [[.env.example:147]]() |

**Sources:** [[.env.example:132-148]]()

## AI & Assistant Configuration

### LLM Providers
Sure supports multiple LLM backends. `OPENAI_ACCESS_TOKEN` is required for background tasks like auto-categorization even if another provider is used for chat [[app/models/provider/registry.rb:21-33]]().

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `LLM_PROVIDER` | Enum | `openai` | Active provider for chat (`openai`, `anthropic`). [[app/models/setting.rb:16]]() |
| `OPENAI_ACCESS_TOKEN` | String | None | API key for OpenAI or compatible endpoint. [[.env.example:24]]() |
| `OPENAI_MODEL` | String | None | Model name for OpenAI calls. [[app/models/setting.rb:11]]() |
| `OPENAI_URI_BASE` | String | None | Custom API endpoint for local models (Ollama, etc.). [[.env.example:26]]() |
| `ANTHROPIC_ACCESS_TOKEN` | String | None | API key for Anthropic (Claude). [[app/models/setting.rb:13]]() |
| `LLM_CONTEXT_WINDOW` | Integer | `2048` | Total token limit. Default tuned for local models. [[app/models/setting.rb:22]]() |
| `LLM_MAX_RESPONSE_TOKENS`| Integer | `512` | Tokens reserved for model output. [[app/models/setting.rb:23]]() |
| `LLM_MAX_ITEMS_PER_CALL` | Integer | `25` | Batch size for transaction processing. [[app/models/setting.rb:24]]() |
| `OPENAI_REQUEST_TIMEOUT` | Integer | `60` | HTTP timeout for LLM requests. [[.env.example:62]]() |
| `OPENAI_SUPPORTS_PDF_PROCESSING` | Boolean | `true` | Enables vision-based PDF extraction. [[.env.example:63]]() |
| `LLM_JSON_MODE` | Enum | None | OpenAI-compatible JSON mode (`auto`, `strict`, `json_object`, `none`). [[.env.example:65]]() |
| `AI_RESPONSE_TIMEOUT` | Integer | `90` | Whole-turn budget for assistant response. [[app/models/setting.rb:31]]() |

### Assistant Modes
Sure supports both a built-in assistant and an external agent mode that communicates via the Model Context Protocol (MCP).

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `ASSISTANT_TYPE` | Enum | `builtin` | `builtin` (direct LLM) or `external` (remote agent). [[.env.example:81]]() |
| `EXTERNAL_ASSISTANT_URL` | String | None | URL of the remote AI agent. [[.env.example:82]]() |
| `EXTERNAL_ASSISTANT_TOKEN` | String | None | Auth token for external agent. [[.env.example:83]]() |
| `MCP_API_TOKEN` | String | None | Bearer token for the Model Context Protocol endpoint. [[.env.example:90]]() |
| `MCP_USER_EMAIL` | String | None | Email of the user the MCP agent acts as. [[.env.example:91]]() |

**Sources:** [[app/models/setting.rb:8-31]](), [[.env.example:23-92]]()

## Market Data & Financial Providers

Sure allows selecting providers for exchange rates and securities. These can be configured via environment variables or the UI [[app/controllers/settings/hostings_controller.rb:24-38]]().

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `EXCHANGE_RATE_PROVIDER`| Enum | `yahoo_finance` | Provider for currency rates (`twelve_data`, `yahoo_finance`). [[app/models/setting.rb:59]]() |
| `SECURITIES_PROVIDER` | Enum | `yahoo_finance` | Primary provider for security prices. [[app/models/setting.rb:60]]() |
| `SECURITIES_PROVIDERS` | String | None | Comma-separated list of multiple enabled price providers. [[app/models/setting.rb:63]]() |
| `TWELVE_DATA_API_KEY` | String | None | API key for Twelve Data integration. [[.env.example:101]]() |
| `BRAND_FETCH_CLIENT_ID`| String | None | Key for fetching bank and merchant logos. [[.env.example:113]]() |
| `TIINGO_API_KEY` | String | None | API key for Tiingo securities data. [[app/models/setting.rb:66]]() |
| `EODHD_API_KEY` | String | None | API key for EODHD securities data. [[app/models/setting.rb:67]]() |
| `ALPHA_VANTAGE_API_KEY` | String | None | API key for Alpha Vantage. [[app/models/setting.rb:68]]() |
| `TINKOFF_INVEST_API_KEY` | String | None | Token for Russian market data and brand logos. [[app/models/setting.rb:69]]() |
| `RENTCAST_API_KEY` | String | None | API key for RentCast property valuation. [[app/models/setting.rb:72]]() |
| `REALIE_API_KEY` | String | None | API key for Realie property valuation. [[app/models/setting.rb:73]]() |

**Sources:** [[app/models/setting.rb:58-73]](), [[app/controllers/settings/hostings_controller.rb:24-38]](), [[.env.example:98-113]]()

## Email & SMTP

Outgoing email configuration for system notifications and financial reports.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `SMTP_ADDRESS` | String | None | SMTP server address. [[.env.example:122]]() |
| `SMTP_PORT` | Integer | `465` | SMTP server port. [[.env.example:123]]() |
| `SMTP_USERNAME` | String | None | Authentication username. [[.env.example:124]]() |
| `SMTP_PASSWORD` | String | None | Authentication password. [[.env.example:125]]() |
| `SMTP_TLS_ENABLED` | Boolean | `true` | Enables TLS for SMTP connections. [[.env.example:126]]() |
| `SMTP_TLS_SKIP_VERIFY` | Boolean | `false` | Skips SSL verification (not recommended). [[.env.example:127]]() |
| `EMAIL_SENDER` | String | None | The "From" address for all app emails. [[.env.example:130]]() |

**Sources:** [[.env.example:119-131]]()

## Authentication & Security

### OpenID Connect (SSO)
Sure supports OIDC for external authentication.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `OIDC_CLIENT_ID` | String | None | OAuth2 client ID. [[.env.local.example:75]]() |
| `OIDC_CLIENT_SECRET` | String | None | OAuth2 client secret. [[.env.local.example:76]]() |
| `OIDC_ISSUER` | String | None | Discovery URL for the OIDC provider. [[.env.local.example:77]]() |
| `OIDC_REDIRECT_URI` | String | None | Callback URL for OIDC flow. [[.env.local.example:78]]() |

### WebAuthn (Passkeys)
Used for multi-factor authentication. The `WEBAUTHN_RP_ID` must be the registrable domain of your instance [[.env.local.example:82]]().

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `WEBAUTHN_RP_ID` | String | None | Relying Party ID (domain). [[.env.local.example:82]]() |
| `WEBAUTHN_ALLOWED_ORIGINS` | String | None | Full HTTPS origins allowed for MFA. [[.env.local.example:83]]() |

**Sources:** [[.env.local.example:74-84]]()

## Monitoring & Observability

Sure integrates with several monitoring platforms to track errors, performance, and AI behavior.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `LANGFUSE_HOST` | String | `https://cloud.langfuse.com` | Host for LLM tracing. [[.env.example:94]]() |
| `LANGFUSE_PUBLIC_KEY` | String | None | Langfuse public API key. [[.env.example:95]]() |
| `LANGFUSE_SECRET_KEY` | String | None | Langfuse secret API key. [[.env.example:96]]() |
| `SSL_CA_FILE` | String | None | Path to custom CA certificate for outbound connections. [[.env.local.example:110]]() |
| `SSL_VERIFY` | Boolean | `true` | Enable/disable SSL verification for outbound requests. [[.env.local.example:116]]() |
| `SSL_DEBUG` | Boolean | `false` | Enable verbose SSL logging. [[.env.local.example:122]]() |

**Sources:** [[.env.example:93-97]](), [[.env.local.example:101-122]]()

---

# Page: Application Modes & Settings

# Application Modes & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.local.example](.env.local.example)
- [.env.test.example](.env.test.example)
- [README.md](README.md)
- [app/controllers/concerns/onboardable.rb](app/controllers/concerns/onboardable.rb)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/controllers/onboardings_controller.rb](app/controllers/onboardings_controller.rb)
- [app/controllers/settings/hostings_controller.rb](app/controllers/settings/hostings_controller.rb)
- [app/controllers/settings/payments_controller.rb](app/controllers/settings/payments_controller.rb)
- [app/controllers/subscriptions_controller.rb](app/controllers/subscriptions_controller.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/family/subscribeable.rb](app/models/family/subscribeable.rb)
- [app/models/provider/registry.rb](app/models/provider/registry.rb)
- [app/models/provider/stripe.rb](app/models/provider/stripe.rb)
- [app/models/provider/stripe/subscription_event_processor.rb](app/models/provider/stripe/subscription_event_processor.rb)
- [app/models/setting.rb](app/models/setting.rb)
- [app/models/subscription.rb](app/models/subscription.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/onboardings/_onboarding_nav.html.erb](app/views/onboardings/_onboarding_nav.html.erb)
- [app/views/onboardings/goals.html.erb](app/views/onboardings/goals.html.erb)
- [app/views/onboardings/trial.html.erb](app/views/onboardings/trial.html.erb)
- [app/views/settings/hostings/_openai_settings.html.erb](app/views/settings/hostings/_openai_settings.html.erb)
- [app/views/settings/hostings/show.html.erb](app/views/settings/hostings/show.html.erb)
- [app/views/settings/payments/show.html.erb](app/views/settings/payments/show.html.erb)
- [app/views/subscriptions/upgrade.html.erb](app/views/subscriptions/upgrade.html.erb)
- [config/application.rb](config/application.rb)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/locales/views/settings/hostings/en.yml](config/locales/views/settings/hostings/en.yml)
- [config/storage.yml](config/storage.yml)
- [db/migrate/20260123000000_add_cancel_at_period_end_to_subscriptions.rb](db/migrate/20260123000000_add_cancel_at_period_end_to_subscriptions.rb)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [test/controllers/concerns/onboardable_test.rb](test/controllers/concerns/onboardable_test.rb)
- [test/controllers/settings/hostings_controller_test.rb](test/controllers/settings/hostings_controller_test.rb)
- [test/controllers/settings/payments_controller_test.rb](test/controllers/settings/payments_controller_test.rb)
- [test/controllers/subscriptions_controller_test.rb](test/controllers/subscriptions_controller_test.rb)
- [test/fixtures/families.yml](test/fixtures/families.yml)
- [test/fixtures/subscriptions.yml](test/fixtures/subscriptions.yml)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/users.yml](test/fixtures/users.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/family/subscribeable_test.rb](test/models/family/subscribeable_test.rb)
- [test/models/provider/stripe/subscription_event_processor_test.rb](test/models/provider/stripe/subscription_event_processor_test.rb)
- [test/models/snaptrade_item_oauth_test.rb](test/models/snaptrade_item_oauth_test.rb)
- [test/models/trend_test.rb](test/models/trend_test.rb)
- [test/system/settings_test.rb](test/system/settings_test.rb)

</details>



This document describes the configuration system for the Sure application, including deployment modes, system-wide settings, onboarding states, and application-level configuration for self-hosted environments. The platform supports a hierarchy of settings stored in environment variables, database tables, and encrypted fields.

---

## Application Deployment Modes

Sure operates in two distinct deployment modes that affect feature availability and default behaviors. The mode is determined at application initialization in `config/application.rb`.

### Mode Detection

```mermaid
graph TD
    AppInit["config/application.rb"]
    CheckMode["config.app_mode"]
    SelfHosted["'self_hosted'.inquiry"]
    Managed["'managed'.inquiry"]

    AppInit --> CheckMode
    CheckMode -->|"ENV['SELF_HOSTED'] == 'true'"| SelfHosted
    CheckMode -->|"Default"| Managed

    subgraph "Code_Entity_Space"
        SH_Controller["app/controllers/settings/hostings_controller.rb"]
        SH_Helper["app/helpers/settings_helper.rb"]
        M_Sub["app/controllers/subscriptions_controller.rb"]
        M_Stripe["app/models/provider/stripe.rb"]
        Onboardable["app/controllers/concerns/onboardable.rb"]
        Nav["app/views/settings/_settings_nav.html.erb"]
        SettingModel["app/models/setting.rb"]
    end

    CheckMode --> SelfHosted
    SelfHosted --> SH_Controller
    SelfHosted --> SH_Helper
    SelfHosted --> Nav
    SelfHosted --> SettingModel

    CheckMode --> Managed
    Managed --> M_Sub
    M_Sub --> M_Stripe
    Managed --> Nav
    
    SelfHosted --> Onboardable
    Managed --> Onboardable
```
**Sources:** [config/application.rb:1-20](), [app/helpers/settings_helper.rb:10-12](), [app/views/settings/_settings_nav.html.erb:12-12](), [app/controllers/subscriptions_controller.rb:1-5](), [app/controllers/concerns/onboardable.rb:1-21](), [.env.example:11-11]()

### Self-Hosted Mode
Enabled when the `SELF_HOSTED` environment variable is set to `true` [.env.example:11-11](). In this mode:
- **Hosting Settings:** Admins can access the Self-Hosting settings page to configure API keys for LLMs, financial data providers, and property valuation services [app/controllers/settings/hostings_controller.rb:1-16]().
- **Subscription Bypass:** Billing and subscription routes are disabled. The `payment_label` is hidden in the navigation if `self_hosted?` returns true [app/views/settings/_settings_nav.html.erb:12-12]().
- **Dynamic Configuration:** The `Setting` model (powered by `rails-settings-cached`) allows modifying provider keys and system behavior at runtime without restarting the application [app/models/setting.rb:1-25]().

### Managed Mode
The default mode. In this mode:
- **Payments:** The application uses Stripe for contributions and subscriptions [app/models/provider/stripe.rb:1-10]().
- **Subscription Management:** Families use the `Family::Subscribeable` concern to track `subscription_status` and `trial_ends_at` [app/models/family/subscribeable.rb:1-10]().
- **Managed Onboarding:** Users may be directed to managed trial screens to start their experience [app/views/onboardings/trial.html.erb:1-5]().

---

## Onboarding & Instance States

The application manages the transition from a new signup to an active user through the `Onboardable` concern and instance-wide onboarding states.

### Onboarding Flow Logic

```mermaid
graph TD
    Start["User Signs Up"]
    CheckState["Setting.onboarding_state"]
    CheckOnboarded["User#onboarded?"]
    CheckSub["Family#subscribed?"]
    
    CheckState -->|"open"| SignupPermitted["Allow Registration"]
    CheckState -->|"invite_only"| CheckInvite["Require Valid Invite"]
    CheckState -->|"closed"| Deny["Registration Blocked"]

    SignupPermitted --> CheckOnboarded
    CheckOnboarded -->|No| ProfileFlow["onboarding_path"]
    ProfileFlow --> Goals["app/views/onboardings/goals.html.erb"]
    Goals --> MarkOnboarded["User#onboarded_at = Time.current"]
    
    MarkOnboarded --> CheckSub
    CheckSub -->|No| ManagedTrial["app/views/onboardings/trial.html.erb"]
    CheckSub -->|Yes/Self-Hosted| Dashboard["dashboard_path"]

    subgraph "Data_Entities"
        User["app/models/user.rb"]
        Family["app/models/family.rb"]
        Setting["app/models/setting.rb"]
        HostingsCtrl["app/controllers/settings/hostings_controller.rb"]
    end
```
**Sources:** [app/controllers/concerns/onboardable.rb:5-18](), [app/models/demo/generator.rb:171-178](), [app/models/setting.rb:163-170](), [app/controllers/settings/hostings_controller.rb:59-62](), [.env.example:14-14]()

- **Onboarding States:** The `ONBOARDING_STATE` can be `open`, `closed`, or `invite_only` [.env.example:14-14](). In `invite_only` mode, the `Setting.require_invite_for_signup` helper returns true [app/models/setting.rb:163-170]().
- **Super Admin Control:** The first user created on a self-hosted instance is typically a `super_admin` and can manage these states via `Settings::HostingsController#update` [app/controllers/settings/hostings_controller.rb:17-18]().
- **Demo Seeding:** The `Demo::Generator` can bypass onboarding for testing by setting `onboarded_at` and `subscribed` flags during family creation [app/models/demo/generator.rb:158-191]().

---

## Application-Level Configuration

In self-hosted mode, administrators configure the platform's external dependencies via environment variables or the "Self-Hosting" settings UI.

### Encrypted Settings & Providers
Sensitive API keys are stored in the `settings` table but are encrypted at rest using `ActiveSupport::MessageEncryptor` derived from `SECRET_KEY_BASE` [app/models/setting.rb:82-132]().

| Setting Category | Configurable Options |
| :--- | :--- |
| **LLM Provider** | OpenAI, Anthropic, or External (MCP) [app/models/setting.rb:8-16]() |
| **Exchange Rates** | Twelve Data, Yahoo Finance (Free) [app/models/setting.rb:59-60]() |
| **Securities** | Twelve Data, Yahoo Finance, Tiingo, EODHD, Alpha Vantage, MFAPI, Binance, MOEX [app/models/setting.rb:62-70](), [config/locales/views/settings/hostings/en.yml:50-59]() |
| **Valuations** | RentCast, Realie [app/models/setting.rb:72-73]() |
| **Branding** | BrandFetch Client ID (for bank/merchant logos) [app/models/setting.rb:35-39]() |

### AI Assistant Configuration
Sure supports multiple modes for the AI Assistant, configured via `ASSISTANT_TYPE` [.env.example:81-81]():
1. **Builtin (Direct LLM):** Calls OpenAI or Anthropic directly using keys stored in `Setting` [app/models/setting.rb:8-16]().
2. **External (Remote Agent):** Delegates chat to a remote URL which then calls back to Sure via the Model Context Protocol (MCP) endpoint [app/models/setting.rb:32-34]().
3. **LLM Budgeting:** Administrators can tune the `llm_context_window` (default 2048) and `ai_response_timeout` (default 90s) to accommodate slow local models like Ollama [app/models/setting.rb:22-31](), [.env.example:32-55]().

### Sync & Background Jobs
Instance-wide synchronization behavior is controlled through:
- **Auto-Sync:** `auto_sync_enabled` and `auto_sync_time` (default 02:22) [app/models/setting.rb:156-157](). Timezone is automatically set to the current user's timezone upon update [app/controllers/settings/hostings_controller.rb:147-148]().
- **Pending Transactions:** `syncs_include_pending` determines if providers like Plaid or SimpleFin should fetch non-cleared transactions by default [app/models/setting.rb:150-155]().

**Sources:** [app/models/setting.rb:1-160](), [app/controllers/settings/hostings_controller.rb:81-127](), [config/locales/views/settings/hostings/en.yml:34-60](), [.env.example:87-102](), [.env.local.example:41-69]()

---

# Page: Storage & External Services

# Storage & External Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.local.example](.env.local.example)
- [.env.test.example](.env.test.example)
- [README.md](README.md)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/controllers/settings/hostings_controller.rb](app/controllers/settings/hostings_controller.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/provider/registry.rb](app/models/provider/registry.rb)
- [app/models/setting.rb](app/models/setting.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/settings/hostings/_openai_settings.html.erb](app/views/settings/hostings/_openai_settings.html.erb)
- [app/views/settings/hostings/show.html.erb](app/views/settings/hostings/show.html.erb)
- [config/application.rb](config/application.rb)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/locales/views/settings/hostings/en.yml](config/locales/views/settings/hostings/en.yml)
- [config/storage.yml](config/storage.yml)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [test/controllers/settings/hostings_controller_test.rb](test/controllers/settings/hostings_controller_test.rb)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/snaptrade_item_oauth_test.rb](test/models/snaptrade_item_oauth_test.rb)
- [test/models/trend_test.rb](test/models/trend_test.rb)
- [test/system/settings_test.rb](test/system/settings_test.rb)

</details>



This page documents the configuration of file storage backends and external service integrations in the Sure application. It covers Active Storage configuration for file uploads, SMTP settings for email delivery, and external services including BrandFetch for visual assets, market data providers, and LLM services for transaction enrichment and AI chat.

---

## Active Storage Configuration

Active Storage handles file uploads for documents, PDF imports, and transaction attachments. The application supports multiple storage backends through a unified configuration interface defined in `config/storage.yml` [config/storage.yml:1-39]().

### Storage Service Selection

The storage backend is selected via the `ACTIVE_STORAGE_SERVICE` environment variable, which references a service name defined in `config/storage.yml`. The application defaults to `local` disk storage if no value is specified [config/environments/production.rb:34-34](). In production, signed URLs are configured to expire after 7 days [config/environments/production.rb:37-37]().

**Storage Service Selection Flow**

```mermaid
graph TB
    ["ENV: ACTIVE_STORAGE_SERVICE"] -- "Defaults to 'local'" --> [Fetch_Configuration]
    [Fetch_Configuration] -- "Assigns Symbol" --> ["config.active_storage.service"]
    ["config.active_storage.service"] -- "Look up in" --> ["config/storage.yml"]
    
    subgraph "Service_Definitions"
        ["local"] -- "Disk Service" --> ["storage/ directory"]
        ["amazon"] -- "S3 Service" --> ["AWS S3 Bucket"]
        ["cloudflare"] -- "S3 Service" --> ["Cloudflare R2 Bucket"]
        ["generic_s3"] -- "S3 Service" --> ["Custom S3 Endpoint"]
        ["google"] -- "GCS Service" --> ["Google Cloud Storage"]
    end
    
    ["config/storage.yml"] --> ["local"]
    ["config/storage.yml"] --> ["amazon"]
    ["config/storage.yml"] --> ["cloudflare"]
    ["config/storage.yml"] --> ["generic_s3"]
    ["config/storage.yml"] --> ["google"]
```

**Sources:** [config/environments/production.rb:34-37](), [config/storage.yml:1-39](), [config/environments/development.rb:37-43]()

### Storage Backend Configurations

#### Local Disk Storage
The default backend for development and simple self-hosted deployments. Files are stored in the `storage/` directory within the Rails root [config/storage.yml:1-3](). In development, the host and port default to `localhost:3000` [config/environments/development.rb:39-39]().

#### Cloudflare R2 Storage
Cloudflare's S3-compatible object storage. Configuration uses the R2-specific endpoint pattern and sets checksum validation to `when_required` [config/storage.yml:16-24]().

| Environment Variable | Description |
|---------------------|-------------|
| `ACTIVE_STORAGE_SERVICE` | Must be set to `cloudflare` |
| `CLOUDFLARE_ACCOUNT_ID` | Cloudflare account ID for endpoint construction |
| `CLOUDFLARE_ACCESS_KEY_ID` | R2 access key ID |
| `CLOUDFLARE_SECRET_ACCESS_KEY` | R2 secret access key |
| `CLOUDFLARE_BUCKET` | R2 bucket name |

#### Generic S3-Compatible Storage
Supports any S3-compatible provider (MinIO, etc.) via custom endpoints. It allows forcing path-style URLs via `GENERIC_S3_FORCE_PATH_STYLE` [config/storage.yml:26-33]().

**Sources:** [config/storage.yml:1-39](), [config/environments/production.rb:34-34](), [config/environments/development.rb:36-40]()

---

## SMTP Email Delivery

Email delivery is used for password resets, invitations, and system notifications. In production, the application uses SMTP [config/environments/production.rb:79-79](). In development, the application uses `letter_opener` to intercept emails locally [config/environments/development.rb:47-47]().

### SMTP Configuration Flow

```mermaid
graph TB
    ["SMTP Environment Variables"] -- "Mapped to Hash" --> ["config.action_mailer.smtp_settings"]
    
    subgraph "Variable_Mapping"
        ["SMTP_ADDRESS"]
        ["SMTP_PORT"]
        ["SMTP_USERNAME"]
        ["SMTP_PASSWORD"]
        ["SMTP_TLS_ENABLED"] -- "Cast to Boolean" --> ["tls"]
        ["SMTP_TLS_SKIP_VERIFY"] -- "Sets OpenSSL Mode" --> ["openssl_verify_mode"]
    end
    
    ["config.action_mailer.smtp_settings"] -- "Configures" --> ["ActionMailer::Base"]
    ["APP_DOMAIN"] -- "Sets" --> ["default_url_options"]
    
    ["ActionMailer::Base"] -- "Delivery Method" --> ["SMTP Server"]
```

**Sources:** [config/environments/production.rb:77-88](), [config/environments/development.rb:46-53]()

### Key SMTP Settings
*   **TLS Configuration:** Enabled if `SMTP_TLS_ENABLED` is "true" [config/environments/production.rb:85-85]().
*   **SSL Verification:** If `SMTP_TLS_SKIP_VERIFY` is "true", the mode is set to `OpenSSL::SSL::VERIFY_NONE`, otherwise it defaults to `VERIFY_PEER` [config/environments/production.rb:86-86]().
*   **URL Options:** The `APP_DOMAIN` environment variable is critical for ensuring links in emails (like password resets) point to the correct host [config/environments/production.rb:78-78]().

---

## External Service Integrations

### BrandFetch Logo Integration
Sure integrates with BrandFetch to retrieve logos for merchants and financial institutions.

*   **Configuration:** Managed via `Setting.brand_fetch_client_id` [app/models/setting.rb:35-35]().
*   **Logo Size:** Supports standard (40px) and high-res (120px) logos based on `Setting.brand_fetch_high_res_logos` [app/models/setting.rb:36-39]().
*   **URL Transformation:** The `Setting.transform_brand_fetch_url` method dynamically rewrites stored BrandFetch URLs to match the current resolution preference using the `BRAND_FETCH_URL_PATTERN` regex [app/models/setting.rb:44-56]().
*   **UI Implementation:** The `Settings::HostingsController` allows admins to update these settings via the web interface [app/controllers/settings/hostings_controller.rb:73-79]().

**Sources:** [app/models/setting.rb:35-56](), [app/controllers/settings/hostings_controller.rb:73-79](), [config/locales/views/settings/hostings/en.yml:87-98]()

### LLM Enrichment & Chat Services
The application utilizes Large Language Models (LLMs) for automated data cleanup, merchant detection, and conversational AI.

*   **Provider Architecture:** The system supports multiple providers including OpenAI and Anthropic (Claude). The active provider is determined by `Setting.llm_provider`, defaulting to `openai` [app/models/setting.rb:16-16]().
*   **Token Budgeting:** Fine-grained control over `llm_context_window`, `llm_max_response_tokens`, and `llm_max_items_per_call` allows tuning for cloud providers or local models (Ollama/LM Studio) [app/models/setting.rb:22-24]().
*   **Response Timeouts:** Self-hosted users on slow hardware can adjust `ai_response_timeout` (defaulting to `AI_RESPONSE_TIMEOUT` env or 90s) to prevent the chat UI from timing out prematurely [app/models/setting.rb:31-31](), [app/controllers/settings/hostings_controller.rb:11-12]().
*   **External Assistant:** The chat assistant can be delegated to a remote agent via `ASSISTANT_TYPE=external`, which interacts with Sure via the Model Context Protocol (MCP) [app/models/setting.rb:32-34](), [.env.example:78-87]().

**Sources:** [app/models/setting.rb:9-34](), [app/controllers/settings/hostings_controller.rb:155-179](), [.env.example:23-66]()

### Financial Data & Property Valuation
*   **Market Data:** Supports Twelve Data, Yahoo Finance, Tiingo, Alpha Vantage, and EODHD for securities and exchange rates [app/controllers/settings/hostings_controller.rb:30-34]().
*   **Russian Markets:** Supports MOEX Public (free) and Tinkoff Invest (requires token) for Russian stocks, bonds, and brand logos [config/locales/views/settings/hostings/en.yml:48-49]().
*   **Property AVM:** Integrates with RentCast and Realie for automated property valuations [app/controllers/settings/hostings_controller.rb:54-55]().
*   **Security:** Sensitive API keys for these services (Twelve Data, Tiingo, OpenAI, etc.) are encrypted at rest using `ActiveSupport::MessageEncryptor` within the `EncryptedSettingFields` module [app/models/setting.rb:82-132]().

**Sources:** [app/models/setting.rb:65-94](), [app/controllers/settings/hostings_controller.rb:25-56](), [app/models/setting.rb:109-116]()

---

## Service Integration Architecture

The following diagram maps the configuration flow from raw environment variables and database settings to the specific classes responsible for service execution.

**Natural Language to Code Entity Map**

```mermaid
graph TD
    ["ENV Variables"] -- "configures" --> ["config/environments/production.rb"]
    ["Database Settings"] -- "managed by" --> ["Setting Class"]
    
    subgraph "Infrastructure_Services"
        ["config/environments/production.rb"] -- "initializes" --> ["ActiveStorage::Service"]
        ["config/environments/production.rb"] -- "initializes" --> ["ActionMailer::Base"]
    end
    
    subgraph "AI_Enrichment_Logic"
        ["Setting Class"] -- "llm_provider" --> ["Provider::Registry"]
        ["Provider::Registry"] -- "instantiates" --> ["Provider::Openai"]
        ["Provider::Registry"] -- "instantiates" --> ["Provider::Anthropic"]
        ["Setting Class"] -- "external_assistant_url" --> ["External Assistant Mode"]
    end
    
    subgraph "External_API_Endpoints"
        ["ActiveStorage::Service"] -- "PUT/GET" --> ["S3 / R2 / GCS"]
        ["Setting Class"] -- "brand_fetch_client_id" --> ["cdn.brandfetch.io"]
        ["Provider::Openai"] -- "POST" --> ["OpenAI API / Local LLM"]
        ["External Assistant Mode"] -- "MCP Protocol" --> ["Remote AI Agent"]
        ["Setting Class"] -- "twelve_data_api_key" --> ["TwelveData API"]
    end
```

**Sources:** [config/environments/production.rb:34-114](), [app/models/setting.rb:1-136](), [app/models/provider/registry.rb:1-10](), [.env.example:1-120]()

---

# Page: Database & Redis Configuration

# Database & Redis Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/.bashrc](.devcontainer/.bashrc)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.github/workflows/pipelock.yml](.github/workflows/pipelock.yml)
- [.ruby-version](.ruby-version)
- [Dockerfile](Dockerfile)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [Procfile.dev](Procfile.dev)
- [app/jobs/destroy_job.rb](app/jobs/destroy_job.rb)
- [app/jobs/import_job.rb](app/jobs/import_job.rb)
- [app/jobs/sync_job.rb](app/jobs/sync_job.rb)
- [app/jobs/user_purge_job.rb](app/jobs/user_purge_job.rb)
- [bin/docker-entrypoint](bin/docker-entrypoint)
- [charts/sure/CHANGELOG.md](charts/sure/CHANGELOG.md)
- [charts/sure/README.md](charts/sure/README.md)
- [charts/sure/templates/_env.tpl](charts/sure/templates/_env.tpl)
- [charts/sure/templates/_helpers.tpl](charts/sure/templates/_helpers.tpl)
- [charts/sure/templates/pipelock-configmap.yaml](charts/sure/templates/pipelock-configmap.yaml)
- [charts/sure/templates/pipelock-deployment.yaml](charts/sure/templates/pipelock-deployment.yaml)
- [charts/sure/values.yaml](charts/sure/values.yaml)
- [compose.example.ai.yml](compose.example.ai.yml)
- [compose.example.yml](compose.example.yml)
- [config/database.yml](config/database.yml)
- [config/initializers/codespaces.rb](config/initializers/codespaces.rb)
- [config/puma.rb](config/puma.rb)
- [docs/hosting/ai.md](docs/hosting/ai.md)
- [docs/hosting/docker.md](docs/hosting/docker.md)
- [docs/hosting/hetzner.md](docs/hosting/hetzner.md)
- [docs/hosting/mcp.md](docs/hosting/mcp.md)
- [docs/hosting/pipelock.md](docs/hosting/pipelock.md)
- [pipelock.example.yaml](pipelock.example.yaml)
- [test/models/provider/plaid_test.rb](test/models/provider/plaid_test.rb)

</details>



This page details how to configure PostgreSQL and Redis for the Sure application, covering standalone deployments, connection management via environment variables, and integration with the background processing layer.

---

## Overview

Sure requires two primary data stores to function. The application is built on Rails 8.1 [Gemfile:6]() and utilizes these stores for persistence, background processing, and caching.

| Store | Purpose | Required |
|-------|---------|----------|
| **PostgreSQL** | Primary relational database for accounts, transactions, users, and financial data. | Yes |
| **Redis** | Session storage, cache store, and Sidekiq job queue management. | Yes |

**Sources:** [Gemfile:6-10](), [config/database.yml:1-20]()

---

## PostgreSQL Configuration

### Connection Management

Sure uses the `postgresql` adapter [config/database.yml:2](). Connections are managed via `config/database.yml`, which dynamically fetches configuration from environment variables. In production, the application defaults to `sure_production` as the database name [config/database.yml:20]().

**Data Flow: Environment to Rails Database Configuration**

```mermaid
graph TD
    subgraph "Environment_Variables"
        DB_HOST["ENV['DB_HOST']"]
        DB_PORT["ENV['DB_PORT']"]
        POSTGRES_USER["ENV['POSTGRES_USER']"]
        POSTGRES_PASSWORD["ENV['POSTGRES_PASSWORD']"]
        POSTGRES_DB["ENV['POSTGRES_DB']"]
        MAX_THREADS["ENV['RAILS_MAX_THREADS']"]
    end

    subgraph "Code_Entity_config_database_yml"
        Default["&default_anchor"]
        Dev["development_env"]
        Prod["production_env"]
        Test["test_env"]
    end

    DB_HOST --> Default
    DB_PORT --> Default
    POSTGRES_USER --> Default
    POSTGRES_PASSWORD --> Default
    MAX_THREADS --> Default
    
    POSTGRES_DB --> Dev
    POSTGRES_DB --> Prod
    POSTGRES_DB --> Test
    
    Default -. "Inheritance" .-> Dev
    Default -. "Inheritance" .-> Prod
    Default -. "Inheritance" .-> Test
```

| Variable | Description | Default |
|----------|-------------|---------|
| `DB_HOST` | PostgreSQL server hostname | `127.0.0.1` [config/database.yml:5]() |
| `DB_PORT` | PostgreSQL server port | `5432` [config/database.yml:6]() |
| `POSTGRES_USER` | Database username | `nil` [config/database.yml:7]() |
| `POSTGRES_PASSWORD` | Database password | `nil` [config/database.yml:8]() |
| `POSTGRES_DB` | Database name | `sure_production` (in prod) [config/database.yml:20]() |
| `RAILS_MAX_THREADS` | Sets the connection pool size | `3` [config/database.yml:4]() |

For local development using the provided devcontainer, these default to `postgres` for user, database, and password [.devcontainer/docker-compose.yml:2-4]().

**Sources:** [config/database.yml:1-20](), [.devcontainer/docker-compose.yml:1-5]()

### Deployment & Persistence

In Docker-based environments, PostgreSQL data is persisted via volumes. The standard setup uses `postgres:16` or higher [.devcontainer/docker-compose.yml:57](). The application image includes `postgresql-client` to facilitate database operations [Dockerfile:12](). For production self-hosting, data is stored in a persistent host volume named `postgres-data` mapped to `/var/lib/postgresql/data` [compose.example.yml:124, 171]().

**Sources:** [.devcontainer/docker-compose.yml:56-65](), [Dockerfile:12](), [compose.example.yml:120-133, 171]()

---

## Redis Configuration

Redis is critical for the Sidekiq background job system, which handles tasks like financial data synchronization, automated insights, and data purging.

### Connection Logic

The application configures Redis through environment variables. In Docker Compose and Helm environments, the `REDIS_URL` is the primary configuration point [compose.example.yml:58]().

**Architecture: Redis & Sidekiq Integration**

```mermaid
graph TD
    subgraph "Redis_Infrastructure"
        RedisURL["ENV['REDIS_URL']"]
    end

    subgraph "Code_Entity_Rails_Config"
        GemRedis["gem redis"]
        GemSidekiq["gem sidekiq"]
        SidekiqUnique["gem sidekiq-unique-jobs"]
    end

    subgraph "Data_Stores"
        RedisInstance["Redis Server"]
    end

    RedisURL --> GemRedis
    RedisURL --> GemSidekiq

    GemRedis -- "connects to" --> RedisInstance
    GemSidekiq -- "manages queues in" --> RedisInstance
    SidekiqUnique -- "coordinates locks in" --> RedisInstance
```

#### 1. Standalone Mode
- **Docker Compose:** Typically uses `redis://redis:6379/1` [compose.example.yml:58]().
- **Health Checks:** The standard Docker setup uses `redis-cli ping` to verify service health [compose.example.yml:162]().

#### 2. Replication & Sentinel (Helm)
When deploying via Helm, Redis can be configured in `replication` or `sentinel` modes using the `redisOperator` [charts/sure/values.yaml:163-174]().
- **Replication:** Deploys a `RedisReplication` CR [charts/sure/values.yaml:171]().
- **Sentinel:** Deploys a `RedisSentinel` CR for high-availability failover [charts/sure/values.yaml:175-179]().

**Sources:** [Gemfile:10, 35-37](), [compose.example.yml:58, 156-167](), [charts/sure/values.yaml:163-182]()

---

## Background Job Integration

The database and Redis layers converge in the background job system. Sidekiq manages the queues in Redis, while the jobs themselves interact with PostgreSQL.

### Sidekiq Infrastructure
The application uses several gems to enhance Sidekiq functionality:
- `sidekiq-cron`: For scheduled tasks like recurring transaction detection [Gemfile:36]().
- `sidekiq-unique-jobs`: To prevent duplicate processing of sync jobs [Gemfile:37]().
- `connection_pool`: To manage concurrent connections to Redis, pinned to `~> 2.5` to avoid breaking Sidekiq 8.x [Gemfile:34]().

**Entity Map: Job Processing to Infrastructure**

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        Sidekiq_Gem["gem sidekiq"]
        Sidekiq_Cron["gem sidekiq-cron"]
        Sidekiq_Unique["gem sidekiq-unique-jobs"]
    end

    subgraph "Infrastructure_Space"
        Redis_Queue["Redis (Sidekiq Queues & Locks)"]
        Postgres_Persistence["PostgreSQL (Application Data)"]
    end

    Sidekiq_Gem -- "manages queues in" --> Redis_Queue
    Sidekiq_Cron -- "schedules tasks in" --> Redis_Queue
    Sidekiq_Unique -- "stores locks in" --> Redis_Queue
    Sidekiq_Gem -- "updates records in" --> Postgres_Persistence
```

### Data Seeding & Vector Store
During initial setup or development, the database is prepared via the `docker-entrypoint` script [Dockerfile:59](). For AI features, the database can also serve as a vector store using `pgvector` if the `VECTOR_STORE_PROVIDER` is set to `pgvector` [compose.example.ai.yml:115-116](). This requires a Docker image for the database that includes the `pgvector` extension [compose.example.ai.yml:115]().

**Sources:** [Gemfile:34-37](), [Dockerfile:59](), [compose.example.ai.yml:115-116]()

---

# Page: Helm Chart Configuration

# Helm Chart Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/chart-ci.yml](.github/workflows/chart-ci.yml)
- [.github/workflows/chart-release.yml](.github/workflows/chart-release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/flutter-build.yml](.github/workflows/flutter-build.yml)
- [.github/workflows/google-play-upload.yml](.github/workflows/google-play-upload.yml)
- [.github/workflows/helm-publish.yml](.github/workflows/helm-publish.yml)
- [.github/workflows/ios-testflight.yml](.github/workflows/ios-testflight.yml)
- [.github/workflows/llm-evals.yml](.github/workflows/llm-evals.yml)
- [.github/workflows/mobile-build.yml](.github/workflows/mobile-build.yml)
- [.github/workflows/mobile-release.yml](.github/workflows/mobile-release.yml)
- [.github/workflows/pipelock.yml](.github/workflows/pipelock.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.sure-version](.sure-version)
- [app/views/users/_user_menu.html.erb](app/views/users/_user_menu.html.erb)
- [charts/sure/CHANGELOG.md](charts/sure/CHANGELOG.md)
- [charts/sure/Chart.yaml](charts/sure/Chart.yaml)
- [charts/sure/README.md](charts/sure/README.md)
- [charts/sure/templates/_env.tpl](charts/sure/templates/_env.tpl)
- [charts/sure/templates/_helpers.tpl](charts/sure/templates/_helpers.tpl)
- [charts/sure/templates/cnpg-cluster.yaml](charts/sure/templates/cnpg-cluster.yaml)
- [charts/sure/templates/pipelock-configmap.yaml](charts/sure/templates/pipelock-configmap.yaml)
- [charts/sure/templates/pipelock-deployment.yaml](charts/sure/templates/pipelock-deployment.yaml)
- [charts/sure/templates/redis-operator-replication.yaml](charts/sure/templates/redis-operator-replication.yaml)
- [charts/sure/templates/redis-operator-sentinel.yaml](charts/sure/templates/redis-operator-sentinel.yaml)
- [charts/sure/tests/cnpg-backup_test.yaml](charts/sure/tests/cnpg-backup_test.yaml)
- [charts/sure/tests/cnpg-plugins_test.yaml](charts/sure/tests/cnpg-plugins_test.yaml)
- [charts/sure/values.yaml](charts/sure/values.yaml)
- [compose.example.ai.yml](compose.example.ai.yml)
- [compose.example.yml](compose.example.yml)
- [config/initializers/version.rb](config/initializers/version.rb)
- [db/migrate/20240206031739_replace_money_field.rb](db/migrate/20240206031739_replace_money_field.rb)
- [db/migrate/20240209174912_redo_money_storage.rb](db/migrate/20240209174912_redo_money_storage.rb)
- [docs/hosting/ai.md](docs/hosting/ai.md)
- [docs/hosting/docker.md](docs/hosting/docker.md)
- [docs/hosting/hetzner.md](docs/hosting/hetzner.md)
- [docs/hosting/mcp.md](docs/hosting/mcp.md)
- [docs/hosting/pipelock.md](docs/hosting/pipelock.md)
- [mobile/assets/icon/app_icon.png](mobile/assets/icon/app_icon.png)
- [pipelock.example.yaml](pipelock.example.yaml)

</details>



This page provides a comprehensive reference for configuring the Sure Helm chart for Kubernetes deployments. It covers chart structure, deployment configuration, optional in-cluster PostgreSQL (CloudNativePG), Redis (Redis Operator), the Pipelock AI security proxy, and ingress setup.

For step-by-step deployment instructions, see [2.2. Kubernetes/Helm Deployment](). For environment variable configuration that applies to all deployment methods, see [9.1. Environment Variables Reference](). For database and Redis connection settings outside Kubernetes, see [9.4. Database & Redis Configuration]().

---

## Chart Structure & Dependencies

The Sure Helm chart is located at [charts/sure/]() and follows the standard Helm v2 layout. The chart version and `appVersion` track the application version defined in the Rails initializer [config/initializers/version.rb:1-5]() and the version file [.sure-version:1]().

**Chart Metadata**

The chart metadata is defined in [charts/sure/Chart.yaml:1-8]():

| Property | Value | Description |
|----------|-------|-------------|
| `apiVersion` | `v2` | Helm 3 chart format |
| `name` | `sure` | Chart name |
| `version` | `0.7.4-alpha.10` | Chart version |
| `appVersion` | `0.7.4-alpha.10` | Application version |
| `kubeVersion` | `>=1.25.0-0` | Minimum Kubernetes version required |

**Chart Dependencies**

Chart dependencies are managed via subcharts, allowing for turnkey self-hosting of infrastructure components.

Sure Helm Chart Dependencies
```mermaid
graph TB
    subgraph "Sure_Helm_Chart"
        SureChart["sure<br/>(charts/sure/Chart.yaml)"]
    end

    subgraph "Optional_Dependencies"
        CNPG["cloudnative-pg<br/>version: ~0.27<br/>condition: cnpg.enabled"]
        RedisOp["redis-operator<br/>alias: redisOperator<br/>version: ~0.23.0<br/>condition: redisOperator.enabled"]
    end

    subgraph "External_Repositories"
        CNPGRepo["cloudnative-pg.github.io/charts"]
        RedisRepo["ot-container-kit.github.io/helm-charts"]
    end

    SureChart -->|optional_subchart| CNPG
    SureChart -->|optional_subchart| RedisOp
    CNPG -.->|requires_helm_repo_add| CNPGRepo
    RedisOp -.->|requires_helm_repo_add| RedisRepo
```

The chart defines two optional subcharts in [charts/sure/Chart.yaml:25-34]():
- **cloudnative-pg**: Manages HA PostgreSQL clusters. Enabled via `cnpg.enabled` [charts/sure/values.yaml:77]().
- **redis-operator**: Manages Redis clusters via OT Container Kit. Enabled via `redisOperator.enabled` [charts/sure/values.yaml:164]().

**Sources:** [charts/sure/Chart.yaml:1-34](), [charts/sure/values.yaml:72-164](), [config/initializers/version.rb:1-5](), [.sure-version:1]()

---

## Core Application Components

The Helm chart deploys multiple workloads to run the Rails stack. Environment variables are managed centrally via the `sure.env` helper.

Workload and Configuration Flow
```mermaid
graph TB
    subgraph "Kubernetes_Workloads"
        WebDeploy["Deployment<br/>{{.fullname}}-web"]
        WorkerDeploy["Deployment<br/>{{.fullname}}-worker"]
        PipelockDeploy["Deployment<br/>{{.fullname}}-pipelock"]
        MigrationJob["Job<br/>{{.fullname}}-migrations"]
    end

    subgraph "Template_Logic"
        EnvHelper["sure.env<br/>(_env.tpl)"]
        DbUrlHelper["sure.databaseUrl<br/>(_helpers.tpl)"]
        RedisUrlHelper["sure.redisUrl<br/>(_helpers.tpl)"]
    end

    EnvHelper -->|injects_env_vars| WebDeploy
    EnvHelper -->|injects_env_vars| WorkerDeploy
    DbUrlHelper --> EnvHelper
    RedisUrlHelper --> EnvHelper

    subgraph "Secret_Management"
        AppSecret["Secret<br/>{{.fullname}}-app"]
        ExistingSecret["ExistingSecret<br/>(rails.existingSecret)"]
    end

    AppSecret --> EnvHelper
    ExistingSecret --> EnvHelper
```

**Key Components:**
1. **Web Deployment**: Runs the Rails application server (Puma).
2. **Worker Deployment**: Runs Sidekiq background processing [charts/sure/values.yaml:101-103]().
3. **Pipelock Deployment**: Optional security proxy for AI traffic [charts/sure/templates/pipelock-deployment.yaml]().
4. **Migration Job**: Helm-hook for running database migrations before application startup.

**Sources:** [charts/sure/values.yaml:1-50](), [charts/sure/templates/pipelock-deployment.yaml](), [compose.example.yml:101-118]()

---

## PostgreSQL Configuration (CloudNativePG)

When `cnpg.cluster.enabled` is `true`, the chart renders a `Cluster` custom resource.

**Core Configuration [charts/sure/values.yaml:77-161]():**
- **Instances**: Number of database replicas (set 3+ for HA) [charts/sure/values.yaml:81]().
- **Storage**: PVC size for data (default `10Gi`) [charts/sure/values.yaml:83]().
- **Credentials**: Managed via `appUser` and `appDatabase` [charts/sure/values.yaml:142-143]().

**Backup & Plugins:**
The chart supports `volumeSnapshot` and `barmanObjectStore` backup methods [charts/sure/values.yaml:87-111](). It also allows configuring plugins like `barman-cloud` for WAL archiving [charts/sure/values.yaml:123-140]().

**Secret Management:**
The chart can auto-generate a database Secret with random credentials if `cnpg.cluster.secret.enabled` is true [charts/sure/values.yaml:147](). If using an existing secret, it must contain `username` and `password` keys [charts/sure/values.yaml:149-150]().

**Sources:** [charts/sure/values.yaml:77-161]()

---

## Redis Configuration & Sentinel HA

The chart supports high availability for Redis via the `redis-operator`.

### Redis Sentinel Support
The application supports Sentinel configuration if `redisOperator.mode=sentinel` and `redisOperator.sentinel.enabled=true` [charts/sure/values.yaml:174-179]().

**Sentinel Logic:**
- **Master Group**: Defaults to the value of `redisOperator.sentinel.masterGroupName` (default "mymaster") [charts/sure/values.yaml:180]().
- **Image**: Uses the dedicated `ot-container-kit` image that understands `SERVER_MODE` [charts/sure/values.yaml:181]().

**Environment Injection:**
When Sentinel is enabled, the chart automatically injects `REDIS_SENTINEL_HOSTS` and `REDIS_SENTINEL_MASTER` into the application pods via the `sure.env` helper defined in `_env.tpl`.

**Sources:** [charts/sure/values.yaml:164-181](), [charts/sure/templates/redis-operator-sentinel.yaml](), [charts/sure/templates/redis-operator-replication.yaml]()

---

## Pipelock Security Proxy

Pipelock is an optional security proxy (enabled via `pipelock.enabled=true`) that provides scanning layers for AI traffic.

### Proxy Architecture

Pipelock Traffic Flow
```mermaid
graph LR
    subgraph "Sure_Cluster"
        AppPod["Rails_App_Pod<br/>(Web/Worker)"]
        PipelockPod["Pipelock_Pod<br/>(Deployment)"]
        SureSvc["Sure_Service<br/>(Port 80/3000)"]
    end

    subgraph "External_AI"
        LLM["LLM_Provider<br/>(OpenAI/Ollama)"]
        Agent["External_AI_Agent<br/>(MCP_Client)"]
    end

    AppPod -->|HTTPS_PROXY<br/>Port_8888| PipelockPod
    PipelockPod -->|Scanned_Outbound| LLM

    Agent -->|Inbound_MCP<br/>Port_8889| PipelockPod
    PipelockPod -->|Scanned_Upstream| SureSvc
```

### Configuration Highlights
- **Forward Proxy (Outbound)**: Scans outbound HTTPS traffic from Faraday-based clients (like `ruby-openai`). Listens on port `8888` [compose.example.ai.yml:13-17, 88-89](). 
- **MCP Reverse Proxy (Inbound)**: Scans inbound Model Context Protocol traffic for prompt injection and tool poisoning. Listens on port `8889` [compose.example.ai.yml:18-23, 82]().
- **Environment Integration**: Outbound proxying is activated by setting `HTTPS_PROXY` to the Pipelock service [compose.example.ai.yml:88](). Internal services like `db` and `redis` should be excluded via `NO_PROXY` [compose.example.ai.yml:91]().
- **Enforcement**: The Helm chart includes validation to ensure that if an `externalAssistant` is enabled, Pipelock must also be enabled unless explicitly overridden by `pipelock.requireForExternalAssistant=false` [.github/workflows/pipelock.yml:101-121]().
- **Config Management**: Pipelock configuration is managed via a ConfigMap rendered from `pipelock.yaml` [charts/sure/templates/pipelock-configmap.yaml]().

**Sources:** [compose.example.ai.yml:11-23](), [compose.example.ai.yml:85-91](), [.github/workflows/pipelock.yml:83-121](), [charts/sure/templates/pipelock-deployment.yaml]()

---

## Configuration Reference

### Sensitive Values (Rails)
Defined in [charts/sure/values.yaml:34-50](). In production, use `rails.existingSecret` [charts/sure/values.yaml:31]().

| Key | Description |
|-----|-------------|
| `SECRET_KEY_BASE` | Rails secret key for session cookie encryption |
| `ACTIVE_RECORD_ENCRYPTION_PRIMARY_KEY` | Primary key for database-level encryption |
| `ACTIVE_RECORD_ENCRYPTION_DETERMINISTIC_KEY` | Key for deterministic encryption |
| `ACTIVE_RECORD_ENCRYPTION_KEY_DERIVATION_SALT` | Salt for key derivation |
| `OPENAI_ACCESS_TOKEN` | Token for OpenAI API calls |
| `OIDC_CLIENT_ID` | Client ID for OpenID Connect |
| `OIDC_CLIENT_SECRET` | Client Secret for OpenID Connect |
| `OIDC_ISSUER` | Issuer URL for OpenID Connect |
| `LANGFUSE_PUBLIC_KEY` | Public key for Langfuse observability |
| `LANGFUSE_SECRET_KEY` | Secret key for Langfuse observability |
| `LANGFUSE_HOST` | Host for Langfuse (default: `https://cloud.langfuse.com`) |

### External Assistant Settings
If delegating chat to a remote AI agent, configure the following in [charts/sure/values.yaml:59-70]():
- **URL**: The remote agent's chat endpoint [charts/sure/values.yaml:61]().
- **Token**: Bearer token for authentication (can be provided via `tokenSecretRef`) [charts/sure/values.yaml:62-69]().
- **Agent ID**: Routing identifier for the agent (default: "main") [charts/sure/values.yaml:63]().
- **Session Key**: Key for persistent agent sessions (default: "agent:main:main") [charts/sure/values.yaml:64]().
- **Allowed Emails**: Comma-separated emails allowed to use the external assistant [charts/sure/values.yaml:65]().

**Sources:** [charts/sure/values.yaml:1-70](), [compose.example.ai.yml:121-130](), [docs/hosting/ai.md:18-37]()

---

# Page: Development & Operations

# Development & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/chart-ci.yml](.github/workflows/chart-ci.yml)
- [.github/workflows/chart-release.yml](.github/workflows/chart-release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/flutter-build.yml](.github/workflows/flutter-build.yml)
- [.github/workflows/google-play-upload.yml](.github/workflows/google-play-upload.yml)
- [.github/workflows/helm-publish.yml](.github/workflows/helm-publish.yml)
- [.github/workflows/ios-testflight.yml](.github/workflows/ios-testflight.yml)
- [.github/workflows/llm-evals.yml](.github/workflows/llm-evals.yml)
- [.github/workflows/mobile-build.yml](.github/workflows/mobile-build.yml)
- [.github/workflows/mobile-release.yml](.github/workflows/mobile-release.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.sure-version](.sure-version)
- [README.md](README.md)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/users/_user_menu.html.erb](app/views/users/_user_menu.html.erb)
- [charts/sure/Chart.yaml](charts/sure/Chart.yaml)
- [charts/sure/templates/cnpg-cluster.yaml](charts/sure/templates/cnpg-cluster.yaml)
- [charts/sure/templates/redis-operator-replication.yaml](charts/sure/templates/redis-operator-replication.yaml)
- [charts/sure/templates/redis-operator-sentinel.yaml](charts/sure/templates/redis-operator-sentinel.yaml)
- [charts/sure/tests/cnpg-backup_test.yaml](charts/sure/tests/cnpg-backup_test.yaml)
- [charts/sure/tests/cnpg-plugins_test.yaml](charts/sure/tests/cnpg-plugins_test.yaml)
- [config/application.rb](config/application.rb)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/initializers/version.rb](config/initializers/version.rb)
- [config/storage.yml](config/storage.yml)
- [db/migrate/20240206031739_replace_money_field.rb](db/migrate/20240206031739_replace_money_field.rb)
- [db/migrate/20240209174912_redo_money_storage.rb](db/migrate/20240209174912_redo_money_storage.rb)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [mobile/assets/icon/app_icon.png](mobile/assets/icon/app_icon.png)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/trend_test.rb](test/models/trend_test.rb)

</details>



This page provides an overview of the development workflow, testing infrastructure, CI/CD pipelines, and operational practices for the Sure application. It covers the complete lifecycle from local development through production deployment, including code quality checks, automated testing, multi-platform builds, and release management.

For detailed instructions on specific topics:
- Setting up a local development environment: see [Local Development Setup](#10.1)
- Test suite structure and execution: see [Testing Strategy](#10.2)
- Detailed CI/CD pipeline configuration: see [CI/CD Pipeline](#10.3)
- Error tracking and analytics setup: see [Monitoring & Observability](#10.4)
- Generating sample data: see [Demo Data & Development Tools](#10.5)
- Extending financial providers: see [Provider Generator & Extension Points](#10.6)

---

## Development Lifecycle Overview

Sure follows a modern Rails development lifecycle enhanced by containerization and automated GitHub Actions workflows. The project uses a Rails 8.1 stack with PostgreSQL and Redis [config/application.rb:12](). The development environment is managed primarily through `bin/` stubs and can be run via native Ruby environment, Dev Containers, or Docker.

### Workflow Diagram: Code to Deployment

Titled: Development and Deployment Pipeline
```mermaid
graph TB
    subgraph "Local_Development_Space"
        bin_setup["bin/setup"] --> bin_dev["bin/dev"]
        bin_rails_test["bin/rails test"]
    end
    
    subgraph "CI_CD_Pipeline_GitHub_Actions"
        ci_yml["ci.yml"] --> scan_ruby["scan_ruby (bin/brakeman)"]
        ci_yml --> scan_js["scan_js (bin/importmap audit)"]
        ci_yml --> test_unit["test_unit (bin/rails test)"]
        ci_yml --> test_system["test_system (bin/rails test:system)"]
        
        test_unit --> publish_yml["publish.yml"]
        publish_yml --> build_docker["build (Docker Buildx)"]
        build_docker --> merge_multiarch["merge (Multi-arch Manifest)"]
    end
    
    subgraph "Artifact_Registry"
        ghcr_io["ghcr.io"] -- "Multi-arch_Images" --> Docker_Compose["Docker_Compose"]
        ghcr_io -- "Helm_Charts" --> K8s_Deployment["Kubernetes/Helm"]
    end

    bin_rails_test -.-> ci_yml
    merge_multiarch --> ghcr_io
```

**Sources:** [.github/workflows/ci.yml:7-133](), [.github/workflows/publish.yml:12-169](), [README.md:80-84]()

---

## Local Development Environment

The core stack is defined for Rails 8.1, requiring PostgreSQL (>9.3) and Redis (>5.4) [README.md:75-78](). The application version is managed via a dedicated `.sure-version` file [config/initializers/version.rb:19-20]().

### Core Development Stack & Commands

| Tool / Command | Purpose | Implementation Reference |
|---------|---------|----------------|
| `bin/setup` | Initial setup | Prepares environment [README.md:83]() |
| `bin/dev` | Start dev server | Runs app via Foreman [README.md:84]() |
| `rake demo_data:default` | Seed test data | Populates realistic accounts [lib/tasks/demo_data.rake:25-38]() |
| `PostgreSQL` | Primary Database | Persistence layer [README.md:76]() |
| `Redis` | Background Jobs | Sidekiq storage [config/environments/production.rb:72-74]() |
| `Sidekiq` | Async Processing | Background worker adapter [config/environments/production.rb:113]() |

**Sources:** [README.md:73-90](), [config/application.rb:10-65](), [config/initializers/version.rb:1-25]()

---

## Testing Strategy

The application employs a multi-layered testing strategy including unit, integration, and system tests. The CI pipeline executes these in parallel using GitHub Actions services for PostgreSQL and Redis [.github/workflows/ci.yml:94-109]().

### Test Space Mapping

Titled: Testing Infrastructure and Entity Mapping
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        test_unit["bin/rails test"] --> unit_integration["Unit/Integration Tests"]
        test_system["bin/rails test:system"] --> chrome["System Tests (Chrome)"]
        fixtures["test/fixtures/*.yml"] --> models["ActiveRecord Models"]
    end

    subgraph "Quality_Tools"
        rubocop["bin/rubocop"] -- "Linting" --> code_style["Ruby Style Guide"]
        brakeman["bin/brakeman"] -- "Security" --> vuln_scan["Vulnerability Scan"]
        importmap_audit["bin/importmap audit"] -- "JS Security" --> js_scan["JS Vulnerabilities"]
    end
```

**Sources:** [.github/workflows/ci.yml:7-183](), [test/fixtures/transactions.yml:1-5](), [test/fixtures/valuations.yml:1-2]()

---

## CI/CD Pipeline

The Sure project uses GitHub Actions for a comprehensive CI/CD pipeline.

- **Docker Publishing**: Multi-arch images (amd64/arm64) are built using `docker/build-push-action` and pushed to `ghcr.io` [.github/workflows/publish.yml:54-62]().
- **Automated Versioning**: The application version is tracked in `.sure-version` [.sure-version:1]() and exposed via `Sure.version` [config/initializers/version.rb:3-5]().
- **Helm Releases**: Official charts are maintained for Kubernetes deployments, including optional subcharts for `cloudnative-pg` and `redis-operator` [charts/sure/Chart.yaml:25-34]().
- **Mobile Releases**: Workflows handle Flutter builds and uploads to Google Play and TestFlight [.github/workflows/mobile-release.yml:74-91]().

**Sources:** [.github/workflows/publish.yml:12-169](), [charts/sure/Chart.yaml:1-34](), [.github/workflows/mobile-release.yml:1-202]()

---

## Demo Data & Development Tools

The `Demo::Generator` class provides sophisticated tools for populating development environments with deterministic or random datasets [app/models/demo/generator.rb:3-29]().

- **Seeding**: Basic application data is loaded via `db/seeds.rb`.
- **Realistic Data**: The generator creates realistic categories, accounts, and transactions for a "Demo Family" [app/models/demo/generator.rb:102-105]().
- **Validation**: The `validate_demo_data` helper ensures the generated dataset meets specific criteria for transaction coverage and entry counts [lib/tasks/demo_data.rake:43-67]().

**Sources:** [app/models/demo/generator.rb:3-114](), [lib/tasks/demo_data.rake:1-74]()

---

## Monitoring & Observability

Sure integrates several services for production monitoring, primarily configured in the production environment [config/environments/production.rb:51-62]().

- **Logging**: **Logtail** is used for hosted log management, falling back to STDOUT in standard production environments [config/environments/production.rb:52-60]().
- **Performance**: **Skylight** provides instrumentation for request endpoints and background jobs [config/application.rb:44-49]().
- **Error Tracking**: Integration for Sentry is standard for Rails/Sidekiq apps.
- **Diagnostics**: The `config.x.debug_log` system manages sync diagnostics with a configurable retention period [config/application.rb:58-60]().

**Sources:** [config/environments/production.rb:51-70](), [config/application.rb:42-65](), [README.md:2-4]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/cursor_rules.mdc](.cursor/rules/cursor_rules.mdc)
- [.cursor/rules/general-rules.mdc](.cursor/rules/general-rules.mdc)
- [.cursor/rules/project-conventions.mdc](.cursor/rules/project-conventions.mdc)
- [.cursor/rules/project-design.mdc](.cursor/rules/project-design.mdc)
- [.cursor/rules/self_improve.mdc](.cursor/rules/self_improve.mdc)
- [.cursor/rules/stimulus_conventions.mdc](.cursor/rules/stimulus_conventions.mdc)
- [.cursor/rules/testing.mdc](.cursor/rules/testing.mdc)
- [.cursor/rules/ui-ux-design-guidelines.mdc](.cursor/rules/ui-ux-design-guidelines.mdc)
- [.cursor/rules/view_conventions.mdc](.cursor/rules/view_conventions.mdc)
- [.devcontainer/.bashrc](.devcontainer/.bashrc)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.ruby-version](.ruby-version)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [Procfile.dev](Procfile.dev)
- [README.md](README.md)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/javascript/controllers/transaction_form_controller.js](app/javascript/controllers/transaction_form_controller.js)
- [app/jobs/destroy_job.rb](app/jobs/destroy_job.rb)
- [app/jobs/import_job.rb](app/jobs/import_job.rb)
- [app/jobs/sync_job.rb](app/jobs/sync_job.rb)
- [app/jobs/user_purge_job.rb](app/jobs/user_purge_job.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/pages/dashboard/_no_accounts_graph_placeholder.html.erb](app/views/pages/dashboard/_no_accounts_graph_placeholder.html.erb)
- [bin/docker-entrypoint](bin/docker-entrypoint)
- [config/application.rb](config/application.rb)
- [config/database.yml](config/database.yml)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/initializers/codespaces.rb](config/initializers/codespaces.rb)
- [config/locales/views/pages/ca.yml](config/locales/views/pages/ca.yml)
- [config/puma.rb](config/puma.rb)
- [config/storage.yml](config/storage.yml)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/provider/plaid_test.rb](test/models/provider/plaid_test.rb)
- [test/models/trend_test.rb](test/models/trend_test.rb)

</details>



## Purpose and Scope

This document guides developers through setting up a local development environment for the Sure application. It covers prerequisite installation, initial project setup using `bin/setup`, running the development environment with `bin/dev`, and utilizing provided development tools like Dev Containers and demo data generators.

This page is specifically for **local development** and **contributing to the codebase**. For deploying Sure for production use, see [Docker Compose Deployment](2.1) or [Kubernetes/Helm Deployment](2.2).

## System Requirements

### Required Software

The following software must be installed on your development machine for a native setup:

| Component | Version | Notes |
|-----------|---------|-------|
| Ruby | `3.4.9` | Matches version in `.ruby-version`, `Gemfile`, and `Dockerfile` [[.ruby-version:1]](), [[Gemfile:3]](), [[Dockerfile:4]]() |
| PostgreSQL | `>9.3` | Core database; version 16 recommended [[README.md:76]](), [[config/database.yml:1-21]](), [[.devcontainer/docker-compose.yml:57]]() |
| Redis | `>5.4` | Used for Sidekiq background jobs and caching [[README.md:77]](), [[Gemfile:10]](), [[.devcontainer/docker-compose.yml:51]]() |
| Node.js | `20.x` | Necessary for asset compilation and development tooling [[.devcontainer/Dockerfile:29-32]]() |
| libvips | - | Required for image processing and Active Storage variants [[Dockerfile:12]](), [[.devcontainer/Dockerfile:17]]() |

**Sources:** [[.ruby-version:1]](), [[Gemfile:3, 10]](), [[README.md:76-77]](), [[.devcontainer/docker-compose.yml:51, 57]](), [[.devcontainer/Dockerfile:17, 29-32]](), [[Dockerfile:4, 12]](), [[config/database.yml:1-21]]()

## Development Stack Overview

### Process Orchestration

The development environment is managed by `bin/dev`, which orchestrates the Rails server, Sidekiq background workers, and asset watchers [[README.md:84]](). The project uses `foreman` in development to manage these multiple processes [[Gemfile:132]]().

Title: "Local Development Process Flow"
```mermaid
graph TD
    subgraph "Entry_Points"
        ["bin/setup"]
        ["bin/dev"]
    end
    
    subgraph "Orchestrated_Processes"
        ["web: bin/rails server"]
        ["css: tailwindcss:watch"]
        ["worker: sidekiq"]
    end
    
    subgraph "Infrastructure_Dependencies"
        ["PostgreSQL (db)"]
        ["Redis (redis)"]
    end
    
    ["bin/setup"] -->|Prepares DB| ["PostgreSQL (db)"]
    ["bin/dev"] --> ["web: bin/rails server"]
    ["bin/dev"] --> ["css: tailwindcss:watch"]
    ["bin/dev"] --> ["worker: sidekiq"]
    
    ["web: bin/rails server"] --> ["PostgreSQL (db)"]
    ["web: bin/rails server"] --> ["Redis (redis)"]
    ["worker: sidekiq"] --> ["PostgreSQL (db)"]
    ["worker: sidekiq"] --> ["Redis (redis)"]
```

**Sources:** [[Gemfile:35, 132]](), [[README.md:83-84]]()

## Initial Setup Workflow

### Step 1: Environment Configuration

The application requires several environment variables. For local development, copy the example file to `.env.local` [[README.md:82]](). Key variables include:

- `DB_HOST`: Defaults to `127.0.0.1` in development [[config/database.yml:5]]().
- `REDIS_URL`: Used for caching and background jobs [[config/environments/production.rb:72-74]](), [[.devcontainer/docker-compose.yml:14]]().
- `SKYLIGHT_ENABLED`: Optional opt-in for local performance monitoring [[Gemfile:47-48]](), [[config/application.rb:46-48]]().
- `SELF_HOSTED`: Set to `true` to enable self-hosted application mode [[config/application.rb:30]]().

**Sources:** [[config/database.yml:5]](), [[config/environments/production.rb:72-74]](), [[config/application.rb:30, 46-48]](), [[.devcontainer/docker-compose.yml:14]](), [[README.md:82]]()

### Step 2: Automated Setup

Run the setup script to install dependencies and prepare the database:

```bash
bin/setup
```

This command automates the initial environment preparation, including gem installation and database initialization [[README.md:83]]().

### Step 3: Start the Environment

Launch the integrated development server:

```bash
bin/dev
```

This starts the Rails server, Sidekiq, and Tailwind CSS watcher. The app will be accessible at `http://localhost:3000` [[README.md:84, 90]]().

## Dev Container Setup

For a zero-configuration environment, Sure supports VSCode Dev Containers. This setup includes all infrastructure dependencies including PostgreSQL 16, Redis, and Selenium for system tests [[.devcontainer/docker-compose.yml:17-76]]().

Title: "Dev Container Entity Mapping"
```mermaid
graph LR
    subgraph "VSCode_Configuration"
        ["devcontainer.json"]
    end

    subgraph "Docker_Compose_Services"
        ["app (Dockerfile)"]
        ["worker (sidekiq)"]
        ["db (postgres:16)"]
        ["redis (redis:latest)"]
        ["selenium (standalone-chromium)"]
    end

    subgraph "Internal_Variables"
        ["BINDING: '0.0.0.0'"]
        ["DB_HOST: 'db'"]
        ["SELENIUM_REMOTE_URL"]
    end

    ["devcontainer.json"] -- "orchestrates" --> ["app (Dockerfile)"]
    ["app (Dockerfile)"] -- "links to" --> ["db (postgres:16)"]
    ["app (Dockerfile)"] -- "links to" --> ["redis (redis:latest)"]
    ["app (Dockerfile)"] -- "links to" --> ["selenium (standalone-chromium)"]
    ["app (Dockerfile)"] -- "sets" --> ["BINDING: '0.0.0.0'"]
    ["app (Dockerfile)"] -- "sets" --> ["DB_HOST: 'db'"]
    ["app (Dockerfile)"] -- "sets" --> ["SELENIUM_REMOTE_URL"]
    ["worker (sidekiq)"] -- "links to" --> ["redis (redis:latest)"]
```

**Sources:** [[.devcontainer/docker-compose.yml:1-81]](), [[.devcontainer/Dockerfile:1-35]]()

## Demo Data Generation

To quickly populate the application with realistic data for development, use the `demo_data` Rake tasks. These tasks utilize the `Demo::Generator` class [[app/models/demo/generator.rb:3]]().

| Command | Purpose |
|---------|---------|
| `rake demo_data:default` | Loads a full realistic dataset with multi-currency support [[lib/tasks/demo_data.rake:25]](), [[app/models/demo/generator.rb:87]]() |
| `rake demo_data:empty` | Creates a demo family and user with no financial data [[lib/tasks/demo_data.rake:3]](), [[app/models/demo/generator.rb:35]]() |
| `rake demo_data:new_user` | Creates a family that requires onboarding [[lib/tasks/demo_data.rake:14]](), [[app/models/demo/generator.rb:50]]() |

The `Demo::Generator` supports repeatable datasets using a `seed` value [[app/models/demo/generator.rb:13]](). By default, the login for demo data is `user@example.com` with password `Password1!` [[README.md:94-95]](), [[app/models/demo/generator.rb:171-177]]().

**Sources:** [[app/models/demo/generator.rb:3, 13, 35, 50, 87, 171-177]](), [[lib/tasks/demo_data.rake:3, 14, 25]](), [[README.md:87, 94-95]]()

## Project Conventions & IDE Rules

Contributors are encouraged to use the rules defined in `.cursor/rules/` to maintain codebase consistency.

### Core Conventions

1.  **Application Mode**: The application operates in either `self_hosted` or `managed` mode, determined by the `SELF_HOSTED` or `SELF_HOSTING_ENABLED` environment variables [[config/application.rb:30]]().
2.  **View Components**: Sure uses `ViewComponent` for UI building. Previews are managed via `Lookbook` [[config/application.rb:37-40]](), [[Gemfile:25, 29]]().
3.  **Background Processing**: `Sidekiq` is the primary adapter for `ActiveJob` [[config/environments/production.rb:113]](), [[Gemfile:35]]().
4.  **Security Middleware**: `Rack::Attack` is used for API rate limiting [[config/application.rb:52]](), [[Gemfile:68]]().

**Sources:** [[config/application.rb:30, 37-40, 52]](), [[Gemfile:25, 29, 35, 68]](), [[config/environments/production.rb:113]]()

## Testing and Quality Assurance

### Test Suite

Sure utilizes `minitest` for its core test suite and `rspec-rails` for request/API specs [[Gemfile:79, 136]](). System tests use `selenium-webdriver` and `capybara` [[Gemfile:143-144]]().

| Tool | Purpose |
|------|---------|
| `brakeman` | Static analysis security vulnerability scanner [[Gemfile:112]]() |
| `rubocop` | Ruby code style enforcement [[Gemfile:113]]() |
| `erb_lint` | Linting for ERB templates [[Gemfile:115]]() |
| `rspec` | API and integration testing [[Gemfile:136]]() |

**Sources:** [[Gemfile:79, 112-115, 136, 143-144]]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/chart-ci.yml](.github/workflows/chart-ci.yml)
- [.github/workflows/chart-release.yml](.github/workflows/chart-release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/flutter-build.yml](.github/workflows/flutter-build.yml)
- [.github/workflows/google-play-upload.yml](.github/workflows/google-play-upload.yml)
- [.github/workflows/helm-publish.yml](.github/workflows/helm-publish.yml)
- [.github/workflows/ios-testflight.yml](.github/workflows/ios-testflight.yml)
- [.github/workflows/llm-evals.yml](.github/workflows/llm-evals.yml)
- [.github/workflows/mobile-build.yml](.github/workflows/mobile-build.yml)
- [.github/workflows/mobile-release.yml](.github/workflows/mobile-release.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.gitignore](.gitignore)
- [.sure-version](.sure-version)
- [app/controllers/securities_controller.rb](app/controllers/securities_controller.rb)
- [app/models/import/row.rb](app/models/import/row.rb)
- [app/models/mint_import.rb](app/models/mint_import.rb)
- [app/models/provider/binance_public.rb](app/models/provider/binance_public.rb)
- [app/models/security.rb](app/models/security.rb)
- [app/models/security/combobox_option.rb](app/models/security/combobox_option.rb)
- [app/models/security/provided.rb](app/models/security/provided.rb)
- [app/models/security/resolver.rb](app/models/security/resolver.rb)
- [app/models/trade_import.rb](app/models/trade_import.rb)
- [app/models/transaction_import.rb](app/models/transaction_import.rb)
- [app/views/securities/_combobox_security.turbo_stream.erb](app/views/securities/_combobox_security.turbo_stream.erb)
- [app/views/transactions/convert_to_trade.html.erb](app/views/transactions/convert_to_trade.html.erb)
- [app/views/users/_user_menu.html.erb](app/views/users/_user_menu.html.erb)
- [charts/sure/Chart.yaml](charts/sure/Chart.yaml)
- [charts/sure/templates/cnpg-cluster.yaml](charts/sure/templates/cnpg-cluster.yaml)
- [charts/sure/templates/redis-operator-replication.yaml](charts/sure/templates/redis-operator-replication.yaml)
- [charts/sure/templates/redis-operator-sentinel.yaml](charts/sure/templates/redis-operator-sentinel.yaml)
- [charts/sure/tests/cnpg-backup_test.yaml](charts/sure/tests/cnpg-backup_test.yaml)
- [charts/sure/tests/cnpg-plugins_test.yaml](charts/sure/tests/cnpg-plugins_test.yaml)
- [config/initializers/version.rb](config/initializers/version.rb)
- [config/locales/views/securities/en.yml](config/locales/views/securities/en.yml)
- [db/migrate/20240206031739_replace_money_field.rb](db/migrate/20240206031739_replace_money_field.rb)
- [db/migrate/20240209174912_redo_money_storage.rb](db/migrate/20240209174912_redo_money_storage.rb)
- [mobile/assets/icon/app_icon.png](mobile/assets/icon/app_icon.png)
- [test/application_system_test_case.rb](test/application_system_test_case.rb)
- [test/models/mint_import_test.rb](test/models/mint_import_test.rb)
- [test/models/provider/binance_public_test.rb](test/models/provider/binance_public_test.rb)
- [test/models/security/resolver_test.rb](test/models/security/resolver_test.rb)
- [test/models/security_test.rb](test/models/security_test.rb)
- [test/models/trade_import_test.rb](test/models/trade_import_test.rb)
- [test/models/transaction_import_test.rb](test/models/transaction_import_test.rb)
- [test/test_helper.rb](test/test_helper.rb)

</details>



This page describes the structure, conventions, and tooling of the Sure test suite. It covers how tests are organized, how HTTP interactions are recorded, how fixtures are used, and how to run the suite.

---

## Overview

Sure uses **Minitest** as its primary test framework for the core application, supplemented by **RSpec** and **RSwag** specifically for external API documentation and request validation [test/test_helper.rb:20-23](). The suite is layered with support libraries for mocking, HTTP recording, and parallel execution.

### Test Suite Layout

| Directory | Purpose |
|---|---|
| `test/fixtures/` | YAML fixture data for all models [test/test_helper.rb:80]() |
| `test/models/` | Unit tests for ActiveRecord models and POROs [test/models/security_test.rb:1-5]() |
| `test/controllers/` | ActionDispatch integration tests for web controllers [test/test_helper.rb:92]() |
| `test/system/` | Capybara browser-based system tests [test/application_system_test_case.rb:4]() |
| `spec/requests/api/` | RSpec request specs for OpenAPI generation [spec/swagger_helper.rb:5-9]() |
| `test/interfaces/` | Interface compliance tests for imports and other polymorphic systems [test/test_helper.rb:154]() |

Sources: [test/test_helper.rb:1-30](), [test/test_helper.rb:80](), [test/test_helper.rb:154](), [test/application_system_test_case.rb:1-10]()

---

## Test Layers

The suite is divided into functional layers to balance speed and execution fidelity.

### Model & Unit Tests
Model tests focus on business logic, validations, and state transitions. A significant portion of the logic resides in data processing and security resolution. For example, `Security::Provided` handles concurrent provider searches for tickers using `Concurrent::Promises.future` [app/models/security/provided.rb:51-67](). The `Security` model itself validates provider keys against the `Provider::Registry` [app/models/security.rb:17-19]().

### Integration & API Tests
Sure employs two distinct integration testing strategies:
1.  **Internal Integration:** Standard `ActionDispatch::IntegrationTest` classes verify internal web controllers. The `test_helper.rb` provides a `sign_in` helper to simulate user sessions by posting to `sessions_path` [test/test_helper.rb:92-94]().
2.  **External API (OpenAPI):** The `/api/v1/` namespace is tested using RSpec and RSwag. These tests serve as executable documentation, generating the `openapi.yaml` file [spec/swagger_helper.rb:9-15](). Authentication for these tests is handled via the `X-Api-Key` header [spec/swagger_helper.rb:29-34]().

### System Tests
System tests drive a real browser via Capybara. In CI, these run on Ubuntu with `google-chrome-stable` [.github/workflows/ci.yml:163](). The `test_system` job in GitHub Actions executes these tests with `DISABLE_PARALLELIZATION=true` to ensure stability [.github/workflows/ci.yml:183](). If a system test fails, screenshots are uploaded as artifacts [.github/workflows/ci.yml:185-191]().

### Import & Data Portability Tests
Given the importance of data integrity, Sure has extensive tests for the import systems, including `TransactionImportTest` [test/models/transaction_import_test.rb:1-5]() and `TradeImportTest` [test/models/trade_import_test.rb:1-5](). These verify that financial data can be correctly parsed and associated with the polymorphic `Entry` model.

Sources: [test/test_helper.rb:92-126](), [app/models/security/provided.rb:51-67](), [.github/workflows/ci.yml:163-191](), [test/models/transaction_import_test.rb:1-5]()

---

## Test Infrastructure Diagram

**How the test layers and support libraries connect:**

Title: "Test Infrastructure and Dependencies"
```mermaid
graph TD
    subgraph "Infrastructure_Entry"
        [TH] -- "test/test_helper.rb"
        [SH] -- "spec/swagger_helper.rb"
    end

    subgraph "Test_Frameworks"
        [MT] -- "Minitest\n(Unit/System)"
        [RS] -- "RSpec/RSwag\n(OpenAPI Docs)"
    end

    subgraph "Support_Libraries"
        [VCR] -- "VCR gem\n(test/vcr_cassettes)"
        [WM] -- "WebMock\n(HTTP Interceptor)"
        [MOCHA] -- "Mocha\n(Mocks/Stubs)"
        [SC] -- "SimpleCov\n(Coverage)"
        [SQC] -- "SqlQueryCapture\n(Query Profiling)"
        [AASM_MT] -- "AASM Minitest Support"
    end

    subgraph "Data_Sources"
        [FX] -- "test/fixtures/*.yml"
    end

    [TH] --> [MT]
    [SH] --> [RS]
    [MT] --> [VCR]
    [MT] --> [MOCHA]
    [MT] --> [SC]
    [MT] --> [SQC]
    [MT] --> [AASM_MT]
    [VCR] --> [WM]
    [MT] --> [FX]
    [RS] --> [FX]
```

Sources: [test/test_helper.rb:1-89](), [test/test_helper.rb:20-25](), [spec/swagger_helper.rb:1-10]()

---

## Fixtures & Helpers

Sure utilizes static fixtures for automated testing and shared conventions for data setup.

### Test Helpers
The `ActiveSupport::TestCase` class is extended with common utilities:
- **Authentication:** `sign_in(user)` for controller tests [test/test_helper.rb:92-94]().
- **Environment:** `with_env_overrides` (via ClimateControl) to test configuration variations [test/test_helper.rb:102-104]().
- **File Uploads:** `uploaded_file` helper for testing CSV/PDF imports [test/test_helper.rb:119-126]().
- **Database Hygiene:** `Setting.clear_cache` is called in `setup` to prevent order-dependent failures caused by `rails-settings-cached` [test/test_helper.rb:82-87]().
- **Security Testing:** `family_guest` helper creates a user with a `guest` role for authorization testing [test/test_helper.rb:128-138]().

**Natural Language to Code Mapping:**

Title: "Mapping Test Concepts to Code Entities"
```mermaid
graph LR
    subgraph "Natural_Language_Concept"
        [N1] -- "API Key Auth"
        [N2] -- "API Documentation"
        [N3] -- "HTTP Recording"
        [N4] -- "Security Search Logic"
        [N5] -- "Plaid Sandbox"
        [N6] -- "CI Workflow"
    end

    subgraph "Code_Entity_Space"
        [API_AUTH] -- "ActiveSupport::TestCase#api_headers in test/test_helper.rb"
        [RSWAG] -- "RSpec in spec/swagger_helper.rb"
        [VCR_LIB] -- "VCR in test/test_helper.rb"
        [SEC_SEARCH] -- "Security::Provided#search_provider in app/models/security/provided.rb"
        [PLAID_SANDBOX] -- "PLAID_ENV=sandbox in test/test_helper.rb"
        [CI_YAML] -- ".github/workflows/ci.yml"
    end

    [N1] --> [API_AUTH]
    [N2] --> [RSWAG]
    [N3] --> [VCR_LIB]
    [N4] --> [SEC_SEARCH]
    [N5] --> [PLAID_SANDBOX]
    [N6] --> [CI_YAML]
```

Sources: [test/test_helper.rb:1-151](), [app/models/security/provided.rb:40-45](), [.github/workflows/ci.yml:1-6]()

---

## VCR Cassettes & Mocking

External HTTP calls are intercepted and recorded using the **VCR** gem with **WebMock** [test/test_helper.rb:31-33]().

### Redaction and Environment
Sensitive data is filtered from cassette files to prevent secrets from leaking.
- **Sensitive Data Filtering:** VCR replaces `OPENAI_ACCESS_TOKEN`, `STRIPE_SECRET_KEY`, and `PLAID_SECRET` with placeholders [test/test_helper.rb:50-55]().
- **Plaid Sandbox:** Tests are forced into `sandbox` mode for Plaid to prevent accidental production API calls [test/test_helper.rb:13-15]().
- **Parallelization:** Tests run in parallel by default using `:number_of_processors`, but can be disabled via `DISABLE_PARALLELIZATION=true` [test/test_helper.rb:65-66]().

### Continuous Integration (CI)
The CI pipeline executes tests in isolated environments using Docker services for PostgreSQL and Redis [.github/workflows/ci.yml:94-109](). The pipeline is split into `scan_ruby`, `scan_js`, `lint`, `test_unit`, and `test_system` jobs [.github/workflows/ci.yml:7-134]().

Title: "CI Test Execution Flow"
```mermaid
graph TD
    subgraph "GitHub_Actions_Workflow"
        [START] -- "Push/PR Trigger"
        [LINT] -- "Linting (Rubocop/NPM)"
        [UNIT] -- "Unit/Integration Tests"
        [SYSTEM] -- "System Tests (Chrome)"
    end

    subgraph "Environment_Setup"
        [PG] -- "PostgreSQL Service"
        [RD] -- "Redis Service"
        [DB_SETUP] -- "bin/rails db:setup"
    end

    [START] --> [LINT]
    [START] --> [UNIT]
    [START] --> [SYSTEM]
    [UNIT] --> [DB_SETUP]
    [SYSTEM] --> [DB_SETUP]
    [DB_SETUP] --> [PG]
    [DB_SETUP] --> [RD]
```

Sources: [.github/workflows/ci.yml:43-132](), [.github/workflows/ci.yml:134-184]()

---

## Mobile & Client Testing

While the core Rails suite covers the backend, separate workflows handle client application builds and releases.
- **Mobile Builds:** GitHub Actions build Flutter apps for Android and iOS [.github/workflows/mobile-release.yml:69-72]().
- **TestFlight:** Signed IPAs are uploaded to Apple TestFlight for beta testing [.github/workflows/ios-testflight.yml:25-27]().
- **Play Store:** Android AABs are uploaded to Google Play internal tracks [.github/workflows/mobile-release.yml:74-82]().

Sources: [.github/workflows/mobile-release.yml:1-82](), [.github/workflows/ios-testflight.yml:1-27]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/other.md](.github/ISSUE_TEMPLATE/other.md)
- [.github/workflows/chart-ci.yml](.github/workflows/chart-ci.yml)
- [.github/workflows/chart-release.yml](.github/workflows/chart-release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/flutter-build.yml](.github/workflows/flutter-build.yml)
- [.github/workflows/google-play-upload.yml](.github/workflows/google-play-upload.yml)
- [.github/workflows/helm-publish.yml](.github/workflows/helm-publish.yml)
- [.github/workflows/ios-testflight.yml](.github/workflows/ios-testflight.yml)
- [.github/workflows/llm-evals.yml](.github/workflows/llm-evals.yml)
- [.github/workflows/mobile-build.yml](.github/workflows/mobile-build.yml)
- [.github/workflows/mobile-release.yml](.github/workflows/mobile-release.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.sure-version](.sure-version)
- [app/assets/images/ai-dark.svg](app/assets/images/ai-dark.svg)
- [app/assets/images/ai.svg](app/assets/images/ai.svg)
- [app/assets/images/claw-dark.svg](app/assets/images/claw-dark.svg)
- [app/assets/images/claw.svg](app/assets/images/claw.svg)
- [app/javascript/controllers/money_field_controller.js](app/javascript/controllers/money_field_controller.js)
- [app/models/provider/github.rb](app/models/provider/github.rb)
- [app/views/chats/_ai_avatar.html.erb](app/views/chats/_ai_avatar.html.erb)
- [app/views/chats/_ai_consent.html.erb](app/views/chats/_ai_consent.html.erb)
- [app/views/chats/_ai_greeting.html.erb](app/views/chats/_ai_greeting.html.erb)
- [app/views/holdings/_missing_price_tooltip.html.erb](app/views/holdings/_missing_price_tooltip.html.erb)
- [app/views/investments/_value_tooltip.html.erb](app/views/investments/_value_tooltip.html.erb)
- [app/views/invitations/new.html.erb](app/views/invitations/new.html.erb)
- [app/views/pages/changelog.html.erb](app/views/pages/changelog.html.erb)
- [app/views/pages/feedback.html.erb](app/views/pages/feedback.html.erb)
- [app/views/settings/hostings/_danger_zone_settings.html.erb](app/views/settings/hostings/_danger_zone_settings.html.erb)
- [app/views/shared/_money_field.html.erb](app/views/shared/_money_field.html.erb)
- [app/views/shared/_text_tooltip.erb](app/views/shared/_text_tooltip.erb)
- [app/views/shared/notifications/_alert.html.erb](app/views/shared/notifications/_alert.html.erb)
- [app/views/shared/notifications/_cta.html.erb](app/views/shared/notifications/_cta.html.erb)
- [app/views/shared/notifications/_notice.html.erb](app/views/shared/notifications/_notice.html.erb)
- [app/views/users/_user_menu.html.erb](app/views/users/_user_menu.html.erb)
- [charts/sure/Chart.yaml](charts/sure/Chart.yaml)
- [charts/sure/templates/cnpg-cluster.yaml](charts/sure/templates/cnpg-cluster.yaml)
- [charts/sure/templates/redis-operator-replication.yaml](charts/sure/templates/redis-operator-replication.yaml)
- [charts/sure/templates/redis-operator-sentinel.yaml](charts/sure/templates/redis-operator-sentinel.yaml)
- [charts/sure/tests/cnpg-backup_test.yaml](charts/sure/tests/cnpg-backup_test.yaml)
- [charts/sure/tests/cnpg-plugins_test.yaml](charts/sure/tests/cnpg-plugins_test.yaml)
- [config/initializers/version.rb](config/initializers/version.rb)
- [db/migrate/20240206031739_replace_money_field.rb](db/migrate/20240206031739_replace_money_field.rb)
- [db/migrate/20240209174912_redo_money_storage.rb](db/migrate/20240209174912_redo_money_storage.rb)
- [mobile/assets/icon/app_icon.png](mobile/assets/icon/app_icon.png)

</details>



## Purpose

This document describes the continuous integration and deployment pipeline for the Sure application. The pipeline is implemented using GitHub Actions workflows and handles security scanning, multi-architecture Docker builds, Helm chart publishing, mobile application distribution, and automated versioning.

---

## Workflow Architecture

The CI/CD pipeline consists of multiple GitHub Actions workflows that coordinate to build, test, and release the application across multiple platforms.

### Complete Workflow Map

```mermaid
graph TB
    subgraph "Triggers"
        PUSH_MAIN["Push to main"]
        PUSH_TAG["Push tag v*"]
        SCHEDULE["Daily schedule"]
        PR["Pull request"]
        MANUAL["workflow_dispatch"]
        MOBILE_TAG["Push tag mobile-v*"]
    end
    
    subgraph "CI Workflows"
        CI["ci.yml<br/>Security & Tests"]
        LLM_EVAL["llm-evals.yml<br/>AI Benchmarking"]
    end
    
    subgraph "Build & Publish"
        PUBLISH["publish.yml<br/>Main Orchestrator"]
        DOCKER_BUILD["Docker Build<br/>amd64 + arm64"]
        MERGE["Multi-arch Merge"]
        HELM_PUB["helm-publish.yml<br/>Chart Package"]
        FLUTTER_BUILD["flutter-build.yml<br/>Android + iOS"]
    end
    
    subgraph "Release & Previews"
        MOBILE_REL["mobile-release.yml"]
        CHART_REL["chart-release.yml"]
    end
    
    subgraph "Artifacts"
        GHCR["GHCR<br/>ghcr.io/we-promise/sure"]
        GH_PAGES["GitHub Pages<br/>Helm Repo"]
        GH_RELEASE["GitHub Releases<br/>Downloads"]
        PLAY_STORE["Google Play Store"]
        TESTFLIGHT["TestFlight"]
    end
    
    PUSH_MAIN --> CI
    PUSH_TAG --> CI
    SCHEDULE --> CI
    PR --> CI
    
    CI -->|success| PUBLISH
    PUBLISH --> DOCKER_BUILD
    DOCKER_BUILD --> MERGE
    MERGE --> GHCR
    
    PUSH_TAG --> HELM_PUB
    HELM_PUB --> GH_PAGES
    
    MOBILE_TAG --> MOBILE_REL
    MOBILE_REL --> FLUTTER_BUILD
    FLUTTER_BUILD --> MOBILE_REL
    MOBILE_REL --> PLAY_STORE
    MOBILE_REL --> TESTFLIGHT
    MOBILE_REL --> GH_RELEASE
    
    MANUAL --> PUBLISH
    MANUAL --> MOBILE_REL
```

**Sources:** `[.github/workflows/publish.yml:14-36]()`, `[.github/workflows/ci.yml:1-5]()`, `[.github/workflows/mobile-release.yml:1-8]()`

---

## Continuous Integration

The `ci.yml` workflow performs parallel checks before any artifacts are built. It is called as a prerequisite for the `publish.yml` workflow and for pull requests.

### CI Job Matrix

| Job | Purpose | Tools | Failure Impact |
|-----|---------|-------|----------------|
| `scan_ruby` | Ruby security vulnerabilities | `bin/brakeman` | Blocks publish `[.github/workflows/ci.yml:23]()` |
| `scan_js` | JavaScript security vulnerabilities | `bin/importmap audit` | Blocks publish `[.github/workflows/ci.yml:41]()` |
| `lint` | Ruby code style consistency | `bin/rubocop` | Blocks publish `[.github/workflows/ci.yml:59]()` |
| `lint_js` | JavaScript code style | `npm run lint` | Blocks publish `[.github/workflows/ci.yml:81]()` |
| `test_unit` | Unit and integration tests | `bin/rails test` | Blocks publish `[.github/workflows/ci.yml:132]()` |
| `test_system` | System/End-to-end tests | `bin/rails test:system` | Blocks publish `[.github/workflows/ci.yml:183]()` |

### Environment Configuration
Tests are executed against a real PostgreSQL and Redis stack defined as GitHub Action services `[.github/workflows/ci.yml:94-109]()`. System tests use `google-chrome-stable` and have parallelization disabled to ensure stability in the CI environment `[.github/workflows/ci.yml:163, 183]()`.

**Sources:** `[.github/workflows/ci.yml:7-191]()`

---

## Docker Image Build & Publish

The Docker build process creates multi-architecture images for both `linux/amd64` and `linux/arm64` platforms using a multi-stage `Dockerfile`.

### Build Matrix Configuration
The `build` job parallelizes architecture builds:
- **amd64**: Runs on `ubuntu-24.04` `[.github/workflows/publish.yml:60]()`.
- **arm64**: Runs on `ubuntu-24.04-arm` `[.github/workflows/publish.yml:62]()`.

### Multi-Arch Manifest Merge
Individual platform images are pushed by digest `[.github/workflows/publish.yml:149]()`. A subsequent `merge` job creates the multi-arch manifest list using `docker buildx imagetools create` `[.github/workflows/publish.yml:200-208]()`.

### Dockerfile Structure
The `Dockerfile` uses a three-stage build to minimize the final image size:
1.  **Base**: Installs runtime dependencies like `libvips`, `postgresql-client`, and `libjemalloc2` `[Dockerfile:10-13]()`.
2.  **Build**: Installs build-essential tools and compiles gems and assets `[Dockerfile:24-44]()`.
3.  **Final**: Copies only the necessary artifacts and sets up a non-root `rails` user for execution `[Dockerfile:47-56]()`.

**Sources:** `[.github/workflows/publish.yml:50-210]()`, `[Dockerfile:1-63]()`

---

## Mobile Application Pipeline

The mobile application is a Flutter-based client. The pipeline handles automated testing, signing, and distribution to app stores.

### Mobile Release Flow

```mermaid
graph TD
    subgraph "Preparation"
        PREP["mobile-release.yml<br/>prepare_release"]
        TAG_RES["Resolve Release Tag"]
    end

    subgraph "Build Phase"
        BUILD_JOB["flutter-build.yml<br/>build-android / build-ios"]
        SIGN_AND["Decode Keystore<br/>KEYSTORE_BASE64"]
        BUILD_IPA["Build signed IPA<br/>ios-testflight.yml"]
    end

    subgraph "Distribution"
        PLAY["Upload Android to Google Play<br/>track: internal"]
        TF["Upload iOS to TestFlight<br/>xcrun altool"]
        GH_REL["Create Mobile GitHub Release<br/>Upload APK/Unsigned Zip"]
    end

    PREP --> TAG_RES
    TAG_RES --> BUILD_JOB
    BUILD_JOB --> SIGN_AND
    BUILD_IPA --> TF
    SIGN_AND --> PLAY
    PLAY --> GH_REL
    TF --> GH_REL
```

### Build and Signing
- **Android**: Produces signed release AAB/APK using secrets for the keystore `[.github/workflows/flutter-build.yml:71-110]()`.
- **iOS**: Uses `IOS_PROVISIONING_PROFILE_BASE64` and `IOS_DISTRIBUTION_P12_BASE64` to sign the IPA for TestFlight `[.github/workflows/ios-testflight.yml:118-149]()`. It dynamically patches the `PRODUCT_BUNDLE_IDENTIFIER` and build versions in the Xcode project using a Python script during the build `[.github/workflows/ios-testflight.yml:168-185]()`.

**Sources:** `[.github/workflows/mobile-release.yml:1-173]()`, `[.github/workflows/ios-testflight.yml:24-185]()`

---

## Helm Chart Publishing

The Helm chart management involves validation and automated repository updates.

- **Chart Configuration**: The chart defines dependencies on `cloudnative-pg` and `redis-operator` for optional high-availability setups `[charts/sure/Chart.yaml:25-34]()`.
- **Version Sync**: The version in `Chart.yaml` `[charts/sure/Chart.yaml:5-6]()` is kept in sync with the root `.sure-version` file `[.sure-version:1]()`.
- **Repository Indexing**: The `helm-publish.yml` workflow packages the chart and updates the `index.yaml` on the `gh-pages` branch `[.github/workflows/helm-publish.yml:119-174]()`.

**Sources:** `[.github/workflows/helm-publish.yml:1-174]()`, `[charts/sure/Chart.yaml:1-34]()`, `[.sure-version:1]()`

---

## Versioning and Metadata

The application version is synchronized across all build artifacts.

- **App Version**: Sourced from the `.sure-version` file `[.sure-version:1]()`. The `Sure.version` method parses this file to return a `Semver` object `[config/initializers/version.rb:3-5, 18-23]()`.
- **Commit Tracking**: The `BUILD_COMMIT_SHA` environment variable is injected into Docker images `[Dockerfile:21]()`. In production, `Sure.commit_sha` reads this variable; in development, it shells out to `git rev-parse HEAD` `[config/initializers/version.rb:7-15]()`.
- **Metadata**: Docker images are labeled with standard OCI annotations including version and build date `[.github/workflows/publish.yml:127-133]()`.
- **User Interface**: The version and commit SHA are displayed in the user menu to assist with debugging and support `[app/views/users/_user_menu.html.erb:33-44]()`.

**Sources:** `[.github/workflows/publish.yml:120-140]()`, `[config/initializers/version.rb:1-25]()`, `[.sure-version:1]()`, `[app/views/users/_user_menu.html.erb:33-44]()`

---

# Page: Monitoring & Observability

# Monitoring & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/javascript/controllers/theme_controller.js](app/javascript/controllers/theme_controller.js)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/plaid_account.rb](app/models/plaid_account.rb)
- [app/models/plaid_account/importer.rb](app/models/plaid_account/importer.rb)
- [app/models/plaid_account/investments/balance_calculator.rb](app/models/plaid_account/investments/balance_calculator.rb)
- [app/models/plaid_account/investments/holdings_processor.rb](app/models/plaid_account/investments/holdings_processor.rb)
- [app/models/plaid_account/investments/security_resolver.rb](app/models/plaid_account/investments/security_resolver.rb)
- [app/models/plaid_account/investments/transactions_processor.rb](app/models/plaid_account/investments/transactions_processor.rb)
- [app/models/plaid_item/syncer.rb](app/models/plaid_item/syncer.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/layouts/_dark_mode_check.html.erb](app/views/layouts/_dark_mode_check.html.erb)
- [app/views/layouts/shared/_head.html.erb](app/views/layouts/shared/_head.html.erb)
- [app/views/plaid_items/_auto_link_opener.html.erb](app/views/plaid_items/_auto_link_opener.html.erb)
- [config/application.rb](config/application.rb)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/initializers/sentry.rb](config/initializers/sentry.rb)
- [config/storage.yml](config/storage.yml)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/plaid_account/importer_test.rb](test/models/plaid_account/importer_test.rb)
- [test/models/plaid_account/investments/balance_calculator_test.rb](test/models/plaid_account/investments/balance_calculator_test.rb)
- [test/models/plaid_account/investments/holdings_processor_test.rb](test/models/plaid_account/investments/holdings_processor_test.rb)
- [test/models/plaid_account/investments/transactions_processor_test.rb](test/models/plaid_account/investments/transactions_processor_test.rb)
- [test/models/trend_test.rb](test/models/trend_test.rb)

</details>



## Purpose and Scope

This document describes the monitoring and observability stack integrated into the Sure application. It covers error tracking, analytics, application performance monitoring (APM), structured logging, AI tracing, and diagnostic systems. The configuration of these services is primarily environment-variable driven.

Sure integrates several third-party observability platforms to provide a comprehensive view of application health, from low-level Ruby exceptions to high-level AI usage costs and financial provider synchronization diagnostics.

---

## Observability Stack Overview

The Sure application integrates several primary observability services, with different subsets enabled based on environment (development vs production).

### Service Matrix

| Service | Purpose | Environments | Gem | Configuration Env Vars |
|---------|---------|--------------|-----|----------------------|
| **Sentry** | Error tracking & exception monitoring | All | `sentry-ruby`, `sentry-rails`, `sentry-sidekiq` | `SENTRY_DSN` |
| **PostHog** | Product analytics & feature flags | Production | `posthog-ruby` | `POSTHOG_KEY`, `POSTHOG_HOST` |
| **Skylight** | APM (request profiling, database queries) | Production/Opt-in Dev | `skylight` | `SKYLIGHT_AUTHENTICATION`, `SKYLIGHT_ENABLED` |
| **Logtail** | Structured logging aggregation | Production | `logtail-rails` | `LOGTAIL_API_KEY`, `LOGTAIL_INGESTING_HOST` |
| **Langfuse** | LLM observability & trace tracking | AI-enabled | `langfuse-ruby` | `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` |
| **DebugLogEntry** | Provider sync diagnostics | All | Internal | `DEBUG_LOG_RETENTION_DAYS` |
| **Vernier** | Next-generation Ruby profiling | All | `vernier` | Integrated via Sentry |

---

## Architecture Diagram: Natural Language to Code Entity Space

The following diagrams map high-level monitoring concepts to the specific Ruby classes and configuration files that implement them.

### Monitoring Infrastructure Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageConcepts" ["Natural Language Concepts"]
        ErrorTracking["Error Tracking"]
        Performance["Performance (APM)"]
        Analytics["Product Analytics"]
        AIObservability["AI Observability"]
        Logging["Structured Logging"]
        SyncDiagnostics["Sync Diagnostics"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        SentryInit["config/initializers/sentry.rb"]
        SkylightGem["skylight gem"]
        PostHogSnippet["app/views/shared/_posthog.html.erb"]
        LangfuseClient["langfuse-ruby gem"]
        LogtailGem["logtail-rails gem"]
        DebugLog["app/models/debug_log_entry.rb"]
    end

    ErrorTracking --> SentryInit
    Performance --> SkylightGem
    Analytics --> PostHogSnippet
    AIObservability --> LangfuseClient
    Logging --> LogtailGem
    SyncDiagnostics --> DebugLog

    SentryInit --- SentrySDK["Sentry.init"]
```

### Provider Sync & Error Diagnostic Flow
This diagram maps how external provider data flows through the system and where diagnostics are captured.

```mermaid
graph LR
    subgraph "ExternalInputs" ["External Inputs"]
        PlaidAPI["Plaid API"]
    end

    subgraph "ProcessingLogic" ["Processing Logic"]
        PI["PlaidAccount::Investments::TransactionsProcessor"]
        PS["PlaidItem::Syncer"]
    end

    subgraph "DiagnosticStorage" ["Diagnostic Storage"]
        SentryCap["Sentry.capture_exception"]
        DebugLog["DebugLogEntry"]
        EncSnapshot["PlaidAccount encrypted snapshots"]
    end

    PlaidAPI --> PS
    PS --> PI
    
    PI -- "SecurityNotFoundError" --> SentryCap
    PI -- "Sync Errors" --> DebugLog
    PI -- "Raw Payloads" --> EncSnapshot
```

**Sources:** [app/models/plaid_account/investments/transactions_processor.rb:55-59](), [config/initializers/sentry.rb:1-25](), [app/models/plaid_account.rb:5-11]()

---

## Error Tracking with Sentry

### Integration Components
The Sentry integration is initialized if the `SENTRY_DSN` environment variable is present [config/initializers/sentry.rb:1-3](). The application uses a suite of gems to cover the entire stack: `sentry-ruby`, `sentry-rails`, and `sentry-sidekiq`.

### Configuration & Profiling
Sentry is initialized in `config/initializers/sentry.rb` [config/initializers/sentry.rb:1-25](). It leverages the `vernier` gem for continuous profiling in production via `Sentry::Vernier::Profiler` [config/initializers/sentry.rb:24-24]().

- **Sampling**: Traces and profiles are sampled at 25% by default in production [config/initializers/sentry.rb:16-21]().
- **Breadcrumbs**: Includes `active_support_logger` and `http_logger` [config/initializers/sentry.rb:5-5]().
- **Logging Patch**: The Ruby logger is patched to forward logs to Sentry via the `:logger` patch [config/initializers/sentry.rb:11-11]().
- **Environments**: Restricted to `production` [config/initializers/sentry.rb:6-6]().
- **Release Version**: Set from the `.sure-version` file [config/initializers/sentry.rb:23-23]().

### Manual Exception Capture
Specific domain logic captures exceptions manually to provide better context. For example, when a security cannot be resolved during a Plaid investment sync, a `SecurityNotFoundError` is sent to Sentry with the `plaid_account_id` as a tag [app/models/plaid_account/investments/transactions_processor.rb:55-59]().

**Sources:** [config/initializers/sentry.rb:1-25](), [app/models/plaid_account/investments/transactions_processor.rb:55-59]()

---

## Performance Monitoring (Skylight)

Skylight provides deep instrumentation for the Rails application, including web requests and database queries.

- **ActiveJob Instrumentation**: Instrumentation is enabled for background workers by adding the `active_job` probe [config/application.rb:45-45]().
- **Environment Control**: Developers can opt-in to Skylight locally by setting `SKYLIGHT_ENABLED=true`, which adds `development` to the monitored environments [config/application.rb:46-48]().
- **Public Dashboard**: A public Skylight dashboard is maintained for the demo instance [README.md:2-2](), showing problematic requests and stacktraces [README.md:61-63]().

**Sources:** [config/application.rb:44-49](), [README.md:2-2](), [README.md:61-63]()

---

## Product Analytics (PostHog)

PostHog is used for frontend analytics and event tracking in production.

- **Initialization**: The PostHog snippet is rendered in the document `<head>` if `Rails.env.production?` and the `posthog.api_key` configuration is present [app/views/layouts/shared/_head.html.erb:36-38]().
- **Configuration**: Managed via `Rails.configuration.x.posthog` which holds the `api_key` and `host` [app/views/layouts/shared/_head.html.erb:37-37]().

**Sources:** [app/views/layouts/shared/_head.html.erb:36-38]()

---

## Structured Logging (Logtail)

In production, Sure uses Logtail for structured log aggregation if the `LOGTAIL_API_KEY` environment variable is present [config/environments/production.rb:52-56]().

- **Logger Creation**: The system uses `Logtail::Logger.create_default_logger` with the provided API key and `ingesting_host` [config/environments/production.rb:53-56]().
- **Fallback**: If the API key is missing, it falls back to a standard `ActiveSupport::Logger` writing to `STDOUT` [config/environments/production.rb:58-60]().
- **Tagging**: All log lines are prepended with a `:request_id` tag [config/environments/production.rb:65-65]().

**Sources:** [config/environments/production.rb:51-62](), [config/environments/production.rb:65-65]()

---

## AI Observability (Langfuse)

For AI-powered features like the AI Chat Assistant and Financial Insights, Sure uses Langfuse for tracing LLM calls.

- **Configuration**: Enabled via `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` environment variables.

---

## Provider Sync Diagnostics (DebugLogEntry)

The `DebugLogEntry` system is a specialized diagnostic tool for provider synchronization and data import failures.

### Internal Logging System
The application maintains an internal `DebugLogEntry` model for tracking granular sync events. These logs are stored in the database to allow administrators to troubleshoot specific family or account sync issues.

- **Retention**: The retention period is configurable via `DEBUG_LOG_RETENTION_DAYS`, defaulting to 90 days [config/application.rb:59-60]().
- **Configuration Storage**: Retention settings are stored in `config.x.debug_log.retention_days` [config/application.rb:60-60]().

### Plaid Snapshots
During Plaid account processing, snapshots of raw payloads are stored in `PlaidAccount`. These snapshots are encrypted using `ActiveRecord` encryption if configured [app/models/plaid_account.rb:5-11]().

- **Payload Management**: Methods like `upsert_plaid_snapshot!`, `upsert_plaid_transactions_snapshot!`, and `upsert_plaid_holdings_snapshot!` capture the state of external data at the time of sync [app/models/plaid_account.rb:30-67]().
- **Encryption**: Sensitive payloads such as `raw_payload`, `raw_transactions_payload`, and `raw_holdings_payload` are encrypted at rest [app/models/plaid_account.rb:6-10]().

**Sources:** [config/application.rb:58-61](), [app/models/plaid_account.rb:5-11](), [app/models/plaid_account.rb:30-67]()

---

## Environment Variable Reference

| Variable | Description | Source |
|----------|-------------|--------|
| `SENTRY_DSN` | Sentry project DSN for error reporting | [config/initializers/sentry.rb:3-3]() |
| `SKYLIGHT_ENABLED` | Enables Skylight in development mode | [config/application.rb:46-46]() |
| `LOGTAIL_API_KEY` | API key for Logtail logging service | [config/environments/production.rb:54-54]() |
| `LOGTAIL_INGESTING_HOST` | Host for Logtail log ingestion | [config/environments/production.rb:55-55]() |
| `DEBUG_LOG_RETENTION_DAYS` | Number of days to keep internal debug logs | [config/application.rb:59-59]() |
| `POSTHOG_KEY` | API Key for PostHog analytics | [app/views/layouts/shared/_head.html.erb:37-37]() |

**Sources:** [config/initializers/sentry.rb:1-25](), [config/application.rb:44-61](), [config/environments/production.rb:51-60](), [app/views/layouts/shared/_head.html.erb:36-38]()

---

# Page: Demo Data & Development Tools

# Demo Data & Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/family_exports/index.html.erb](app/views/family_exports/index.html.erb)
- [app/views/imports/index.html.erb](app/views/imports/index.html.erb)
- [config/application.rb](config/application.rb)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/locales/views/family_exports/ca.yml](config/locales/views/family_exports/ca.yml)
- [config/locales/views/family_exports/de.yml](config/locales/views/family_exports/de.yml)
- [config/locales/views/family_exports/en.yml](config/locales/views/family_exports/en.yml)
- [config/locales/views/family_exports/es.yml](config/locales/views/family_exports/es.yml)
- [config/locales/views/family_exports/fr.yml](config/locales/views/family_exports/fr.yml)
- [config/locales/views/family_exports/nb.yml](config/locales/views/family_exports/nb.yml)
- [config/locales/views/family_exports/nl.yml](config/locales/views/family_exports/nl.yml)
- [config/locales/views/family_exports/pt-BR.yml](config/locales/views/family_exports/pt-BR.yml)
- [config/locales/views/family_exports/ro.yml](config/locales/views/family_exports/ro.yml)
- [config/locales/views/family_exports/tr.yml](config/locales/views/family_exports/tr.yml)
- [config/locales/views/family_exports/zh-CN.yml](config/locales/views/family_exports/zh-CN.yml)
- [config/locales/views/family_exports/zh-TW.yml](config/locales/views/family_exports/zh-TW.yml)
- [config/storage.yml](config/storage.yml)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/trend_test.rb](test/models/trend_test.rb)

</details>



This page documents the demo data generation system, environment configuration, and development helpers available for maintaining and testing the Sure codebase. These tools allow developers to populate environments with realistic financial data and manage the lifecycle of background data processes.

---

## Demo Data System

Sure provides a sophisticated demo data loading system that populates a fresh instance with realistic financial data. This allows developers to explore the application's features—including complex investment tracking, multi-currency support, and the budget system—without manually creating records.

### Loading Demo Data

The demo data system is primarily invoked via Rake tasks defined in `lib/tasks/demo_data.rake` [lib/tasks/demo_data.rake:1-74](). These tasks are designed to be run after initial environment setup (e.g., after `bin/setup` [README.md:83]()).

| Task | Command | Description |
| :--- | :--- | :--- |
| **Default (Full)** | `rake demo_data:default` | Creates a fully-populated family with 8k–12k entries, trades, and budgets [lib/tasks/demo_data.rake:25-38](). |
| **Empty** | `rake demo_data:empty` | Creates a family and users but no financial data [lib/tasks/demo_data.rake:3-11](). |
| **New User** | `rake demo_data:new_user` | Creates a family that has not yet completed the onboarding flow [lib/tasks/demo_data.rake:14-22](). |

**Demo Account Credentials:**
By default, the generator creates an admin user and a member user for the "Demo Family" [app/models/demo/generator.rb:158-191]().
- **Admin Email:** `user@example.com` [app/models/demo/generator.rb:87]()
- **Member Email:** `partner_user@example.com` [app/models/demo/generator.rb:182]()
- **Password:** `Password1!` [app/models/demo/generator.rb:176]()

**Sources:**
- [lib/tasks/demo_data.rake:1-74]()
- [app/models/demo/generator.rb:87-191]()
- [README.md:79-96]()

### Implementation: Demo::Generator

The core logic resides in `Demo::Generator` [app/models/demo/generator.rb:3](). It uses a seeded Pseudo-Random Number Generator (PRNG) to ensure that demo datasets are deterministic and repeatable for debugging purposes.

- **Seeding:** The generator accepts a `seed` parameter. If not provided, it defaults to the `DEMO_DATA_SEED` environment variable or a random seed [app/models/demo/generator.rb:13-17](). It calls `srand(seed)` to ensure Ruby's global RNG (used by gems like `faker` and `Array#sample`) is also deterministic [app/models/demo/generator.rb:28-29]().
- **Data Clearing:** By default, the generator clears existing data using `Demo::DataCleaner` before generating new sets, unless `SKIP_CLEAR=1` is passed as an environment variable [lib/tasks/demo_data.rake:28]() [app/models/demo/generator.rb:88-93]().
- **Data Cleaning Logic:** `Demo::DataCleaner` performs a cascading `destroy_all` on `Family`, `Setting`, `Security`, and other global records [app/models/demo/data_cleaner.rb:23-29](). It specifically handles the bypass of `ApiKey` protection for the demo monitoring key by using `delete_all` to avoid abort signals from model callbacks [app/models/demo/data_cleaner.rb:14-21](). It is strictly restricted to `development` and `test` environments [app/models/demo/data_cleaner.rb:2-7]().
- **Timing:** The `with_timing` helper monitors performance. If generation exceeds `max_seconds` (e.g., 1000s for full data), it raises a `RuntimeError` to prevent CI or dev machine hangs [app/models/demo/generator.rb:122-133]().

### Data Generation Flow

The following diagram maps the natural language intent of "populating demo data" to the specific code entities and data flow.

**Diagram: Demo Data Population Flow**
```mermaid
graph TD
    subgraph "TaskEntry [lib/tasks/demo_data.rake]"
        T1["rake demo_data:default"]
    end

    subgraph "LogicLayer [app/models/demo/generator.rb]"
        G1["Demo::Generator#initialize(seed)"]
        G2["Demo::Generator#clear_all_data!"]
        G3["Demo::Generator#create_family_and_users!"]
        G4["Demo::Generator#create_monitoring_api_key!"]
        G5["Demo::Generator#create_realistic_categories!"]
        G6["Demo::Generator#create_realistic_accounts!"]
        G7["Demo::Generator#create_realistic_transactions!"]
        G8["Demo::Generator#generate_budget_auto_fill!"]
        G9["Demo::Generator#generate_goals!"]
    end

    subgraph "CodeEntitySpace [app/models/]"
        E1["Family"]
        E2["User"]
        E3["Account"]
        E4["Entry"]
        E5["Category"]
        E6["Goal"]
    end

    T1 --> G1
    G1 --> G2
    G2 --> G3
    G3 --> G4
    G4 --> G5
    G5 --> G6
    G6 --> G7
    G7 --> G8
    G8 --> G9

    G3 --> E1
    G3 --> E2
    G6 --> E3
    G7 --> E4
    G5 --> E5
    G9 --> E6
```

**Sources:**
- [app/models/demo/generator.rb:3-133]()
- [app/models/demo/data_cleaner.rb:1-40]()
- [lib/tasks/demo_data.rake:1-74]()

---

## Development Workflow & Configuration

### Application Stack Configuration
The application behavior is heavily influenced by environment-specific configurations and initializers.

- **Background Workers:** In production, background jobs are handled by **Sidekiq** [config/environments/production.rb:113](). 
- **Storage:** Active Storage is configured to use the `local` Disk service by default in development [config/environments/development.rb:37](). For production, it supports `amazon` (S3), `cloudflare` (R2), `generic_s3`, and `google` (GCS) [config/storage.yml:1-39]().
- **Security:** The app uses `Rack::Attack` middleware for API rate limiting [config/application.rb:52]() and `OmniauthErrorHandler` to manage OIDC/SSO failures gracefully [config/application.rb:63-64]().

### Common Development Commands
Standard tools for maintaining the environment as defined in the project setup guides [README.md:79-104]():
- **Setup:** `bin/setup` installs dependencies, copies environment files, and prepares the database [README.md:83]().
- **Server:** `bin/dev` starts the Rails development server and background workers [README.md:84]().
- **Demo Data:** `rake demo_data:default` populates the database [README.md:87]().

### Development Environment Features
In the `development` environment, Sure is configured for a high-productivity loop:
- **Code Reloading:** `config.enable_reloading = true` allows changes to be reflected without server restarts [config/environments/development.rb:9]().
- **Caching:** Disabled by default, but can be toggled via `rails dev:cache` which creates a `tmp/caching-dev.txt` file [config/environments/development.rb:21-34]().
- **Email:** Uses `letter_opener` to intercept outgoing emails and display them in the browser instead of sending them [config/environments/development.rb:47]().
- **Monitoring:** Developers can opt-in to **Skylight** instrumentation locally by setting `SKYLIGHT_ENABLED=true` [config/application.rb:46-48]().

### Maintenance & Exports
The application provides tools for data lifecycle management and debugging:
- **Family Exports:** Users can generate CSV/JSON exports of their family data. The UI uses a `polling` controller to monitor export status [app/views/family_exports/index.html.erb:7-10]().
- **Import Management:** The imports system allows for reverting or deleting import sessions [app/views/imports/index.html.erb:77-110](). Stuck imports can be manually marked as failed if they are "presumed lost" [app/views/imports/index.html.erb:89-99]().
- **Logging:** In production, Sure supports **Logtail** for centralized logging if `LOGTAIL_API_KEY` is present [config/environments/production.rb:52-60]().

### Code Entity Mapping

The following diagram bridges the conceptual "Development Workflow" to the actual code entities and files that manage it.

**Diagram: Development Workflow Entity Mapping**
```mermaid
classDiagram
    class DeveloperAction {
        +rake demo_data:default
        +bin/setup
        +bin/dev
    }
    class Demo_Generator {
        +generate_default_data()
        +create_realistic_transactions()
        -seed: Integer
    }
    class Entry {
        +entryable_type: String
        +amount: Decimal
    }
    class DataCleaner {
        +destroy_everything()
        -ensure_safe_environment()
    }
    class Family {
        +name: String
        +currency: String
    }
    class Valuation {
        +kind: Enum
        +build_reconciliation_name()
    }

    DeveloperAction --> Demo_Generator : invokes via Rake
    DeveloperAction --> DataCleaner : cleans env
    Demo_Generator --> Family : creates demo family
    Demo_Generator --> Entry : creates Transaction/Trade
    DataCleaner --> Family : destroys all
    Entry --> Valuation : uses for balance anchors
```

**Sources:**
- [lib/tasks/demo_data.rake:25-38]()
- [app/models/demo/generator.rb:3-32]()
- [app/models/demo/data_cleaner.rb:1-31]()
- [README.md:79-88]()
- [config/environments/development.rb:1-88]()
- [config/storage.yml:1-39]()
- [app/models/valuation.rb:1-23]()
- [app/views/imports/index.html.erb:1-143]()

---

# Page: Provider Generator & Extension Points

# Provider Generator & Extension Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.local.example](.env.local.example)
- [.env.test.example](.env.test.example)
- [app/controllers/concerns/auto_sync.rb](app/controllers/concerns/auto_sync.rb)
- [app/controllers/plaid_items_controller.rb](app/controllers/plaid_items_controller.rb)
- [app/controllers/settings/hostings_controller.rb](app/controllers/settings/hostings_controller.rb)
- [app/controllers/webhooks_controller.rb](app/controllers/webhooks_controller.rb)
- [app/javascript/controllers/plaid_controller.js](app/javascript/controllers/plaid_controller.js)
- [app/jobs/application_job.rb](app/jobs/application_job.rb)
- [app/jobs/identify_recurring_transactions_job.rb](app/jobs/identify_recurring_transactions_job.rb)
- [app/models/concerns/syncable.rb](app/models/concerns/syncable.rb)
- [app/models/family/plaid_connectable.rb](app/models/family/plaid_connectable.rb)
- [app/models/plaid_item.rb](app/models/plaid_item.rb)
- [app/models/plaid_item/webhook_processor.rb](app/models/plaid_item/webhook_processor.rb)
- [app/models/provider/plaid.rb](app/models/provider/plaid.rb)
- [app/models/provider/plaid_sandbox.rb](app/models/provider/plaid_sandbox.rb)
- [app/models/provider/registry.rb](app/models/provider/registry.rb)
- [app/models/setting.rb](app/models/setting.rb)
- [app/models/sync.rb](app/models/sync.rb)
- [app/views/settings/hostings/_openai_settings.html.erb](app/views/settings/hostings/_openai_settings.html.erb)
- [app/views/settings/hostings/show.html.erb](app/views/settings/hostings/show.html.erb)
- [config/locales/views/plaid_items/en.yml](config/locales/views/plaid_items/en.yml)
- [config/locales/views/settings/hostings/en.yml](config/locales/views/settings/hostings/en.yml)
- [db/migrate/20250518181619_add_auto_sync_preference_to_family.rb](db/migrate/20250518181619_add_auto_sync_preference_to_family.rb)
- [test/controllers/concerns/auto_sync_test.rb](test/controllers/concerns/auto_sync_test.rb)
- [test/controllers/plaid_items_controller_test.rb](test/controllers/plaid_items_controller_test.rb)
- [test/controllers/settings/hostings_controller_test.rb](test/controllers/settings/hostings_controller_test.rb)
- [test/interfaces/syncable_interface_test.rb](test/interfaces/syncable_interface_test.rb)
- [test/jobs/application_job_test.rb](test/jobs/application_job_test.rb)
- [test/jobs/destroy_job_test.rb](test/jobs/destroy_job_test.rb)
- [test/jobs/identify_recurring_transactions_job_test.rb](test/jobs/identify_recurring_transactions_job_test.rb)
- [test/models/plaid_item_test.rb](test/models/plaid_item_test.rb)
- [test/models/snaptrade_item_oauth_test.rb](test/models/snaptrade_item_oauth_test.rb)
- [test/models/sync_test.rb](test/models/sync_test.rb)
- [test/system/settings_test.rb](test/system/settings_test.rb)

</details>



This page documents the architecture for adding and managing financial data providers within the Sure platform. It covers the registry system for global and family-scoped providers, the configuration workflow for external adapters, and the extension points for new integrations.

## Overview

Sure supports two primary categories of providers:
1.  **Global Providers**: System-wide integrations (e.g., OpenAI, TwelveData, Yahoo Finance) configured by admins via the **Self-Hosting** settings UI [app/controllers/settings/hostings_controller.rb:25-38](). These power market data, exchange rates, and AI features.
2.  **Family-Scoped Providers**: User-specific connections (e.g., Plaid, SimpleFIN, Akahu, Lunchflow, Coinstats) where each `Family` manages its own credentials and "Items". These represent the source of truth for a user's financial data.

## Provider Registry

The `Provider::Registry` serves as the central hub for accessing provider instances. It organizes providers by "concepts" to ensure the application uses the correct adapter for the task at hand [app/models/provider/registry.rb:6-13]().

### Concept Mapping
The registry categorizes providers into specific functional roles [app/models/provider/registry.rb:202-216]():
- `:exchange_rates`: Twelve Data, Yahoo Finance, MOEX Public, Frankfurter [app/models/provider/registry.rb:205]().
- `:securities`: Twelve Data, Yahoo Finance, Tiingo, EODHD, Alpha Vantage, MFAPI, Binance Public, MOEX Public, Tinkoff Invest [app/models/provider/registry.rb:207]().
- `:llm`: OpenAI, Anthropic [app/models/provider/registry.rb:209]().
- `:property_valuations`: RentCast, Realie [app/models/provider/registry.rb:211]().

### Code Entity Mapping: Provider Resolution Architecture
This diagram shows how the system resolves a provider instance from the registry based on user settings or environment variables.

**Title: Provider Resolution Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        "UserSetting"["User Setting"]
        "EnvVar"["Environment Variable"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        "ProviderRegistry"["Provider::Registry"]
        "SettingModel"["Setting"]
        "TwelveData"["Provider::TwelveData"]
        "YahooFinance"["Provider::YahooFinance"]
        "HostingsController"["Settings::HostingsController"]
    end

    "UserSetting" --> "SettingModel"
    "SettingModel" -->|twelve_data_api_key| "ProviderRegistry"
    "EnvVar" -->|EXCHANGE_RATE_PROVIDER| "ProviderRegistry"
    "ProviderRegistry" -->|get_provider| "TwelveData"
    "ProviderRegistry" -->|get_provider| "YahooFinance"
    "TwelveData" -->|usage| "HostingsController"
    "YahooFinance" -->|health_status| "HostingsController"
```
Sources: [app/models/provider/registry.rb:15-19](), [app/controllers/settings/hostings_controller.rb:40-49](), [app/models/setting.rb:59-61](), [app/models/provider/registry.rb:49-55]()

## Provider Configuration & Settings

Providers are configured through the **Self-Hosting** and **Bank Sync** settings panels.

### Global Provider Configuration
Global providers are managed via `Settings::HostingsController` and `Setting`. The system supports transparent encryption for sensitive API keys [app/models/setting.rb:82-132]().

- **Encrypted Settings**: Fields like `twelve_data_api_key`, `tiingo_api_key`, `openai_access_token`, and `anthropic_access_token` are automatically encrypted at rest using `ActiveSupport::MessageEncryptor` [app/models/setting.rb:83-94]().
- **Multi-Provider Securities**: Users can enable multiple securities providers simultaneously [app/models/setting.rb:62-63](). The application queries enabled providers and merges results [config/locales/views/settings/hostings/en.yml:38-39]().
- **Provider Health & Fallbacks**: If a previously assigned provider becomes unavailable (e.g., the API key is removed), the system marks affected securities as `offline` with the reason `provider_disabled` to prevent incorrect price lookups [app/controllers/settings/hostings_controller.rb:107-110]().
- **Yahoo Finance Health Checks**: Unlike API-key-based providers, Yahoo Finance uses a background health check job (`YahooFinanceHealthCheckJob`) to verify connectivity and crumb acquisition [app/models/provider/yahoo_finance.rb:60-65](). It tracks status transitions between `:healthy`, `:rate_limited`, and `:unavailable` [app/models/provider/yahoo_finance.rb:22-26]().

### Code Entity Mapping: Security Search & Provider Ranking
This diagram illustrates how `Security` orchestrates searches across multiple providers defined in the registry.

**Title: Concurrent Security Search Flow**
```mermaid
graph TD
    subgraph "CodeEntitySpace"["Code Entity Space"]
        "SecurityModel"["Security"]
        "Registry"["Provider::Registry"]
        "TwelveData"["Provider::TwelveData"]
        "Tiingo"["Provider::Tiingo"]
        "Setting"["Setting"]
    end

    "SecurityModel" -->|enabled_securities_providers| "Setting"
    "Setting" -->|lookup| "Registry"
    "Registry" -->|twelve_data| "TwelveData"
    "Registry" -->|tiingo| "Tiingo"
```
Sources: [app/models/provider/registry.rb:49-55](), [app/models/provider/registry.rb:112-118](), [app/models/provider/registry.rb:206-207](), [app/models/setting.rb:138-146]()

## Sync Architecture & Protection

Financial data providers often interact with the `Sync` model to track progress and handle errors during data ingestion.

- **Sync State Machine**: The `Sync` model uses `AASM` to manage states: `:pending`, `:syncing`, `:completed`, `:failed`, and `:stale` [app/models/sync.rb:31-56]().
- **Polymorphic Syncables**: Any model (e.g., `PlaidItem`, `Account`, `Family`) can be a `syncable` if it implements `perform_sync` [app/models/sync.rb:13](), [app/models/sync.rb:208]().
- **Error Propagation**: Failures in child syncs (e.g., an individual account) can bubble up to parent syncs (e.g., a `PlaidItem`) to mark the entire operation as failed [test/models/sync_test.rb:90-134]().
- **Stale Protection**: Syncs not resolved within 24 hours are marked stale by a cleanup job [app/models/sync.rb:2-4](), [app/models/sync.rb:59-61]().

**Title: Sync Lifecycle & Data Flow**
```mermaid
graph LR
    subgraph "CodeEntitySpace"["Code Entity Space"]
        "SyncModel"["Sync"]
        "SyncableConcern"["Syncable"]
        "PlaidItem"["PlaidItem"]
        "Sidekiq"["SyncJob / Sidekiq"]
    end

    "PlaidItem" -->|includes| "SyncableConcern"
    "SyncableConcern" -->|creates| "SyncModel"
    "SyncModel" -->|enqueues| "Sidekiq"
    "Sidekiq" -->|calls perform| "SyncModel"
    "SyncModel" -->|calls perform_sync| "PlaidItem"
```
Sources: [app/models/sync.rb:1-56](), [app/models/plaid_item.rb:2](), [app/models/sync.rb:179-208]()

## Extension Points

### Market Data & Securities
To add a new market data provider, the class must be registered in the `Provider::Registry` and integrated into the `Settings::HostingsController` view logic [app/controllers/settings/hostings_controller.rb:29-38]().

| Component | Role | Implementation Detail |
| :--- | :--- | :--- |
| `Provider::Registry` | Resolution | Central method for instantiating provider adapters [app/models/provider/registry.rb:15-19](). |
| `Setting.securities_providers` | Configuration | Comma-separated list of active provider keys [app/models/setting.rb:63](). |
| `BrandFetch` | Logos | Integrated as a secondary data source for logos, independent of the price provider [app/models/setting.rb:35-36](). |
| `SslConfigurable` | Security | Mixin for providers needing custom CA files or SSL verification toggles [app/models/provider/yahoo_finance.rb:5](). |

### AI & LLM Integration
The platform supports multiple LLM providers, primarily OpenAI and Anthropic.

- **Preferred Provider**: `Provider::Registry.preferred_llm_provider` resolves the active LLM by checking `Setting.llm_provider` and falling back to any configured provider with credentials [app/models/provider/registry.rb:26-33]().
- **Token Budgets**: Global limits for context windows (`llm_context_window`), response tokens (`llm_max_response_tokens`), and items per call (`llm_max_items_per_call`) are managed via `Setting` [app/models/setting.rb:22-24]().
- **Custom Endpoints**: The `Provider::Openai` adapter supports custom `uri_base` for local inference tools like Ollama or LM Studio [app/models/setting.rb:10]().

### Adding a New Securities Provider
To extend the system with a new provider:
1.  **Define the Adapter**: Create a class in `app/models/provider/` (e.g., `app/models/provider/new_provider.rb`) inheriting from `Provider`.
2.  **Register in Registry**: Add the provider method to `Provider::Registry` [app/models/provider/registry.rb:15-19]() and include it in the `available_providers` list for the `:securities` concept [app/models/provider/registry.rb:207]().
3.  **Update Settings**: If the provider requires an API key, add the field to `Setting` [app/models/setting.rb:66-70]() and include it in `EncryptedSettingFields` [app/models/setting.rb:83-94]().
4.  **Controller Integration**: Update `Settings::HostingsController#show` to include visibility flags for the new provider [app/controllers/settings/hostings_controller.rb:29-38]().
5.  **Locales**: Add display names and hints to `config/locales/views/settings/hostings/en.yml` under `settings.hostings.provider_selection.providers` [config/locales/views/settings/hostings/en.yml:50-59]().
6.  **Form Partial**: Add the configuration fields to the hosting settings view (e.g., `app/views/settings/hostings/_new_provider_settings.html.erb`) and render it in `show.html.erb` [app/views/settings/hostings/show.html.erb:30-41]().

Sources: [app/models/provider/registry.rb:1-216](), [app/models/setting.rb:1-170](), [app/controllers/settings/hostings_controller.rb:1-178](), [app/models/provider/yahoo_finance.rb:1-101](), [config/locales/views/settings/hostings/en.yml:1-115](), [app/views/settings/hostings/show.html.erb:1-60](), [app/models/sync.rb:1-230]()

---

# Page: Client Applications

# Client Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobile/.gitignore](mobile/.gitignore)
- [mobile/README.md](mobile/README.md)
- [mobile/android/app/src/main/java/io/flutter/plugins/GeneratedPluginRegistrant.java](mobile/android/app/src/main/java/io/flutter/plugins/GeneratedPluginRegistrant.java)
- [mobile/android/gradle/wrapper/gradle-wrapper.properties](mobile/android/gradle/wrapper/gradle-wrapper.properties)
- [mobile/android/settings.gradle](mobile/android/settings.gradle)
- [mobile/docs/TECHNICAL_GUIDE.md](mobile/docs/TECHNICAL_GUIDE.md)
- [mobile/docs/iOS_TESTFLIGHT.md](mobile/docs/iOS_TESTFLIGHT.md)
- [mobile/ios/Flutter/AppFrameworkInfo.plist](mobile/ios/Flutter/AppFrameworkInfo.plist)
- [mobile/ios/Flutter/Debug.xcconfig](mobile/ios/Flutter/Debug.xcconfig)
- [mobile/ios/Flutter/Profile.xcconfig](mobile/ios/Flutter/Profile.xcconfig)
- [mobile/ios/Flutter/Release.xcconfig](mobile/ios/Flutter/Release.xcconfig)
- [mobile/ios/Podfile](mobile/ios/Podfile)
- [mobile/ios/Runner.xcodeproj/project.pbxproj](mobile/ios/Runner.xcodeproj/project.pbxproj)
- [mobile/ios/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme](mobile/ios/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme)
- [mobile/ios/Runner/GeneratedPluginRegistrant.h](mobile/ios/Runner/GeneratedPluginRegistrant.h)
- [mobile/ios/Runner/GeneratedPluginRegistrant.m](mobile/ios/Runner/GeneratedPluginRegistrant.m)
- [mobile/lib/main.dart](mobile/lib/main.dart)
- [mobile/lib/models/offline_transaction.dart](mobile/lib/models/offline_transaction.dart)
- [mobile/lib/models/transaction.dart](mobile/lib/models/transaction.dart)
- [mobile/lib/providers/auth_provider.dart](mobile/lib/providers/auth_provider.dart)
- [mobile/lib/providers/transactions_provider.dart](mobile/lib/providers/transactions_provider.dart)
- [mobile/lib/screens/backend_config_screen.dart](mobile/lib/screens/backend_config_screen.dart)
- [mobile/lib/screens/login_screen.dart](mobile/lib/screens/login_screen.dart)
- [mobile/lib/screens/settings_screen.dart](mobile/lib/screens/settings_screen.dart)
- [mobile/lib/services/api_config.dart](mobile/lib/services/api_config.dart)
- [mobile/lib/services/auth_service.dart](mobile/lib/services/auth_service.dart)
- [mobile/lib/services/biometric_service.dart](mobile/lib/services/biometric_service.dart)
- [mobile/lib/services/database_helper.dart](mobile/lib/services/database_helper.dart)
- [mobile/lib/services/offline_storage_service.dart](mobile/lib/services/offline_storage_service.dart)
- [mobile/lib/services/preferences_service.dart](mobile/lib/services/preferences_service.dart)
- [mobile/lib/services/sync_service.dart](mobile/lib/services/sync_service.dart)
- [mobile/lib/services/transactions_service.dart](mobile/lib/services/transactions_service.dart)
- [mobile/pubspec.lock](mobile/pubspec.lock)
- [mobile/pubspec.yaml](mobile/pubspec.yaml)
- [mobile/test/models/transaction_metadata_test.dart](mobile/test/models/transaction_metadata_test.dart)
- [mobile/test/services/transactions_service_test.dart](mobile/test/services/transactions_service_test.dart)
- [mobile/test/widgets/api_key_login_dialog_test.dart](mobile/test/widgets/api_key_login_dialog_test.dart)
- [mobile/web/favicon.png](mobile/web/favicon.png)

</details>



The Sure personal finance system provides native client applications for mobile (iOS and Android) and desktop (macOS) to complement the core web application. These clients offer platform-specific features like biometric security, native notifications, and offline-first capabilities.

This page provides a high-level overview of the client application landscape. For deep technical details, refer to the child pages:

- **[Mobile App (iOS & Android)](#11.1)** — Detailed Flutter architecture, design tokens, offline storage, and mobile-specific features like the transaction calendar.
- **[Mobile Authentication & API Integration](#11.2)** — OAuth 2.0 flows via Doorkeeper, mobile device registration, and the AI chat interface.
- **[Desktop App (macOS)](#11.3)** — Tauri-based native shell, multi-server management, deep linking (`sure://`), and macOS integration.
- **[Native iOS App (SwiftUI)](#11.4)** — Document the native SwiftUI application (bitrig/): architecture using `SureStore` observable state and `KeychainStore`.

---

## Mobile Application (Flutter)

The mobile application is a cross-platform Flutter client located in the `mobile/` directory [mobile/pubspec.yaml:1-2](). It provides a mobile-optimized interface for tracking balances and managing transactions with offline-first capabilities [mobile/lib/main.dart:75-100]().

### Key Mobile Features
- **Offline-First Management**: Transactions are managed via `TransactionsProvider` which utilizes `OfflineStorageService` and `SyncService` to handle local state and connectivity-aware updates via `ConnectivityService` [mobile/lib/providers/transactions_provider.dart:11-20]().
- **Biometric Security**: Support for Face ID/Fingerprint app locking via `BiometricService` and the `local_auth` package [mobile/lib/screens/settings_screen.dart:145-146]() [mobile/pubspec.yaml:32]().
- **Privacy Mode**: A "Hide amounts" feature managed by `PrivacyProvider` that masks financial values app-wide, defaulting to a fail-closed masked state [mobile/lib/main.dart:38-40]() [mobile/lib/providers/privacy_provider.dart:13-14]().
- **Flexible Auth**: Supports standard email/password, API keys, and MFA via `AuthProvider` and `AuthService` [mobile/lib/providers/auth_provider.dart:132-205]() [mobile/lib/services/auth_service.dart:87-144]().
- **AI Integration**: A dedicated `ChatProvider` facilitates interaction with the AI assistant directly from the mobile interface [mobile/lib/main.dart:68]().
- **Automated Updates**: Integrated update checking via the `upgrader` package to notify users of new releases [mobile/lib/screens/settings_screen.dart:68-104]() [mobile/pubspec.yaml:35]().

**Diagram: Mobile Component Architecture**

```mermaid
graph TD
    subgraph "UI Layer [mobile/lib/screens/]"
        MNS["MainNavigationScreen<br/>(main_navigation_screen.dart)"]
        LS["LoginScreen<br/>(login_screen.dart)"]
        SS["SettingsScreen<br/>(settings_screen.dart)"]
        BCS["BackendConfigScreen<br/>(backend_config_screen.dart)"]
    end

    subgraph "State Management [mobile/lib/providers/]"
        AP["AuthProvider<br/>(auth_provider.dart)"]
        TP["TransactionsProvider<br/>(transactions_provider.dart)"]
        PP["PrivacyProvider<br/>(privacy_provider.dart)"]
        ACP["AccountsProvider<br/>(accounts_provider.dart)"]
        CP["ChatProvider<br/>(chat_provider.dart)"]
    end

    subgraph "Services [mobile/lib/services/]"
        AS["AuthService<br/>(auth_service.dart)"]
        AC["ApiConfig<br/>(api_config.dart)"]
        OSS["OfflineStorageService<br/>(offline_storage_service.dart)"]
        BS["BiometricService<br/>(biometric_service.dart)"]
        TS["TelemetryService<br/>(telemetry_service.dart)"]
    end

    MNS --> TP
    MNS --> PP
    MNS --> CP
    LS --> AP
    SS --> BS
    TP --> OSS
    AP --> AS
    AS --> AC
    LS --> BCS
    AP --> TS
```
**Sources:** [mobile/lib/main.dart:63-101](), [mobile/lib/screens/settings_screen.dart:145-156](), [mobile/lib/providers/auth_provider.dart:14-26](), [mobile/lib/services/telemetry_service.dart:48-50](), [mobile/lib/services/offline_storage_service.dart:8-11]()

---

## Data Synchronization Strategy

The mobile app employs an offline-first strategy for transactions. The `TransactionsProvider` acts as the coordinator between the UI, the local SQLite database via `OfflineStorageService`, and the remote API via `SyncService` [mobile/lib/providers/transactions_provider.dart:11-15]().

**Diagram: Mobile Data Flow & Sync**

```mermaid
graph LR
    subgraph "Local Device"
        UI["Transaction UI"]
        DB[("SQLite DB<br/>(database_helper.dart)")]
        OSS["OfflineStorageService"]
        TP["TransactionsProvider"]
    end

    subgraph "Network"
        SYN["SyncService"]
        CON["ConnectivityService"]
    end

    subgraph "Remote Server"
        API["Rails API<br/>(/api/v1/transactions)"]
    end

    UI --> TP
    TP --> OSS
    OSS --> DB
    TP -- "triggers if online" --> SYN
    SYN -- "POST/GET" --> API
    CON -- "notifies" --> TP
```
**Sources:** [mobile/lib/providers/transactions_provider.dart:90-157](), [mobile/lib/services/offline_storage_service.dart:14-71](), [mobile/lib/services/sync_service.dart:136-200](), [mobile/lib/services/database_helper.dart:5]()

---

## Desktop Application (macOS/Tauri)

The desktop application is built using **Tauri 2** and **WKWebView**. It acts as a native macOS shell that wraps the Sure web application while providing deeper OS integration.

### Key Desktop Features
- **Multi-Server Support**: Ability to remember and switch between different Sure server instances.
- **Native Integration**: Support for macOS dock badges, system notifications, and native menu bars.
- **Secure Authentication**: Implements SSO with PKCE for secure login flows, distinct from the mobile OAuth implementation.
- **Deep Linking**: Registers the `sure://` protocol to handle external links and authentication callbacks.

---

## Tech Stack Comparison

| Feature | Mobile (Flutter) | Desktop (Tauri) | Native iOS (SwiftUI) |
|---|---|---|---|
| **Language** | Dart [mobile/pubspec.yaml:7]() | Rust / TypeScript | Swift |
| **UI Framework** | Material 3 [mobile/pubspec.yaml:44]() | Web-based (React/Tailwind) | SwiftUI |
| **Storage** | SQLite (`sqflite`) [mobile/pubspec.yaml:24]() | Native Key-Value / SQLite | `SureStore` / Core Data |
| **Security** | `flutter_secure_storage` [mobile/pubspec.yaml:19]() | OS Keychain | `KeychainStore` |
| **Deep Links** | `app_links` [mobile/pubspec.yaml:28]() | Tauri Deep Link Plugin | Native Universal Links |
| **Telemetry** | `sentry_flutter` [mobile/pubspec.yaml:34]() | Sentry Rust/JS | Sentry Cocoa |
| **Biometrics** | `local_auth` [mobile/pubspec.yaml:32]() | Native macOS APIs | LocalAuthentication |

**Sources:** [mobile/pubspec.yaml:10-35](), [mobile/lib/main.dart:109-111](), [mobile/lib/services/auth_service.dart:12-16](), [mobile/lib/services/biometric_service.dart:50]()

---

# Page: Mobile App (iOS & Android)

# Mobile App (iOS & Android)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobile/.gitignore](mobile/.gitignore)
- [mobile/README.md](mobile/README.md)
- [mobile/android/app/src/main/java/io/flutter/plugins/GeneratedPluginRegistrant.java](mobile/android/app/src/main/java/io/flutter/plugins/GeneratedPluginRegistrant.java)
- [mobile/android/gradle/wrapper/gradle-wrapper.properties](mobile/android/gradle/wrapper/gradle-wrapper.properties)
- [mobile/android/settings.gradle](mobile/android/settings.gradle)
- [mobile/assets/icons/lucide/chevron-right.svg](mobile/assets/icons/lucide/chevron-right.svg)
- [mobile/docs/TECHNICAL_GUIDE.md](mobile/docs/TECHNICAL_GUIDE.md)
- [mobile/docs/iOS_TESTFLIGHT.md](mobile/docs/iOS_TESTFLIGHT.md)
- [mobile/ios/Flutter/AppFrameworkInfo.plist](mobile/ios/Flutter/AppFrameworkInfo.plist)
- [mobile/ios/Flutter/Debug.xcconfig](mobile/ios/Flutter/Debug.xcconfig)
- [mobile/ios/Flutter/Profile.xcconfig](mobile/ios/Flutter/Profile.xcconfig)
- [mobile/ios/Flutter/Release.xcconfig](mobile/ios/Flutter/Release.xcconfig)
- [mobile/ios/Podfile](mobile/ios/Podfile)
- [mobile/ios/Runner.xcodeproj/project.pbxproj](mobile/ios/Runner.xcodeproj/project.pbxproj)
- [mobile/ios/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme](mobile/ios/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme)
- [mobile/ios/Runner/GeneratedPluginRegistrant.h](mobile/ios/Runner/GeneratedPluginRegistrant.h)
- [mobile/ios/Runner/GeneratedPluginRegistrant.m](mobile/ios/Runner/GeneratedPluginRegistrant.m)
- [mobile/lib/l10n/app_en.arb](mobile/lib/l10n/app_en.arb)
- [mobile/lib/l10n/app_localizations.dart](mobile/lib/l10n/app_localizations.dart)
- [mobile/lib/l10n/app_localizations_en.dart](mobile/lib/l10n/app_localizations_en.dart)
- [mobile/lib/main.dart](mobile/lib/main.dart)
- [mobile/lib/models/offline_transaction.dart](mobile/lib/models/offline_transaction.dart)
- [mobile/lib/models/transaction.dart](mobile/lib/models/transaction.dart)
- [mobile/lib/models/user.dart](mobile/lib/models/user.dart)
- [mobile/lib/providers/accounts_provider.dart](mobile/lib/providers/accounts_provider.dart)
- [mobile/lib/providers/auth_provider.dart](mobile/lib/providers/auth_provider.dart)
- [mobile/lib/providers/transactions_provider.dart](mobile/lib/providers/transactions_provider.dart)
- [mobile/lib/screens/backend_config_screen.dart](mobile/lib/screens/backend_config_screen.dart)
- [mobile/lib/screens/calendar_screen.dart](mobile/lib/screens/calendar_screen.dart)
- [mobile/lib/screens/dashboard_screen.dart](mobile/lib/screens/dashboard_screen.dart)
- [mobile/lib/screens/login_screen.dart](mobile/lib/screens/login_screen.dart)
- [mobile/lib/screens/main_navigation_screen.dart](mobile/lib/screens/main_navigation_screen.dart)
- [mobile/lib/screens/more_screen.dart](mobile/lib/screens/more_screen.dart)
- [mobile/lib/screens/recent_transactions_screen.dart](mobile/lib/screens/recent_transactions_screen.dart)
- [mobile/lib/screens/settings_screen.dart](mobile/lib/screens/settings_screen.dart)
- [mobile/lib/screens/transaction_form_screen.dart](mobile/lib/screens/transaction_form_screen.dart)
- [mobile/lib/screens/transactions_list_screen.dart](mobile/lib/screens/transactions_list_screen.dart)
- [mobile/lib/services/api_config.dart](mobile/lib/services/api_config.dart)
- [mobile/lib/services/auth_service.dart](mobile/lib/services/auth_service.dart)
- [mobile/lib/services/biometric_service.dart](mobile/lib/services/biometric_service.dart)
- [mobile/lib/services/database_helper.dart](mobile/lib/services/database_helper.dart)
- [mobile/lib/services/offline_storage_service.dart](mobile/lib/services/offline_storage_service.dart)
- [mobile/lib/services/preferences_service.dart](mobile/lib/services/preferences_service.dart)
- [mobile/lib/services/sync_service.dart](mobile/lib/services/sync_service.dart)
- [mobile/lib/services/transactions_service.dart](mobile/lib/services/transactions_service.dart)
- [mobile/lib/widgets/account_card.dart](mobile/lib/widgets/account_card.dart)
- [mobile/lib/widgets/account_detail_header.dart](mobile/lib/widgets/account_detail_header.dart)
- [mobile/lib/widgets/net_worth_card.dart](mobile/lib/widgets/net_worth_card.dart)
- [mobile/lib/widgets/sure_icon.dart](mobile/lib/widgets/sure_icon.dart)
- [mobile/pubspec.lock](mobile/pubspec.lock)
- [mobile/pubspec.yaml](mobile/pubspec.yaml)
- [mobile/test/models/transaction_metadata_test.dart](mobile/test/models/transaction_metadata_test.dart)
- [mobile/test/services/transactions_service_test.dart](mobile/test/services/transactions_service_test.dart)
- [mobile/test/widgets/account_card_test.dart](mobile/test/widgets/account_card_test.dart)
- [mobile/test/widgets/api_key_login_dialog_test.dart](mobile/test/widgets/api_key_login_dialog_test.dart)
- [mobile/test/widgets/sure_list_group_test.dart](mobile/test/widgets/sure_list_group_test.dart)
- [mobile/web/favicon.png](mobile/web/favicon.png)

</details>



This page describes the Flutter mobile companion application for Sure — its architecture, Provider-based state management, offline-first synchronization logic, and the automated distribution pipeline via GitHub Actions. For authentication flows and API integration specifics, see **11.2 Mobile Authentication & API Integration**.

---

## Technology Stack

The mobile app lives in the `mobile/` directory and is a standard Flutter project targeting Android and iOS [mobile/README.md:1-29](). It integrates with the Sure Rails backend via a REST API using the `http` package [mobile/pubspec.yaml:16]().

| Attribute | Value |
|---|---|
| Package name | `sure_mobile` [mobile/pubspec.yaml:1]() |
| Flutter SDK | `>= 3.27.0` [mobile/pubspec.yaml:8]() |
| Dart SDK | `>= 3.3.0` [mobile/pubspec.yaml:7]() |
| Version | `0.6.9+20260402` [mobile/pubspec.yaml:4]() |

**Key runtime dependencies** [mobile/pubspec.yaml:10-35]():

| Package | Purpose |
|---|---|
| `provider` | State management and dependency injection [mobile/pubspec.yaml:17]() |
| `flutter_secure_storage` | Encrypted storage for sensitive OAuth tokens [mobile/pubspec.yaml:19]() |
| `sqflite` | Local SQLite database for offline data persistence [mobile/pubspec.yaml:24]() |
| `connectivity_plus` | Network state detection for sync logic [mobile/pubspec.yaml:26]() |
| `app_links` | Deep link handling for OAuth/SSO callbacks [mobile/pubspec.yaml:28]() |
| `local_auth` | Biometric authentication support (FaceID/Fingerprint) [mobile/pubspec.yaml:32]() |
| `upgrader` | Handles app update prompts via App Store/Play Store [mobile/pubspec.yaml:35]() |
| `sentry_flutter` | Error tracking and performance monitoring [mobile/pubspec.yaml:34]() |

**Sources:** [mobile/pubspec.yaml:1-75](), [mobile/README.md:23-29]()

---

## Application Architecture

The app uses the **Provider** pattern for state management, separating UI logic from data services. It implements an offline-first strategy where data is always written to local storage before attempting network synchronization.

### Initialization and Routing Flow

The `main()` function initializes core services like `ApiConfig` and `TelemetryService` before mounting the `MultiProvider` tree [mobile/lib/main.dart:28-51](). It also reads privacy preferences (masking money values) before the first frame to prevent unmasked flashes [mobile/lib/main.dart:38-46]().

#### System Startup and Provider Lifecycle
```mermaid
graph TD
    subgraph "Startup_Phase"
        ["Start"] --> ["WidgetsFlutterBinding.ensureInitialized()"]
        ["WidgetsFlutterBinding.ensureInitialized()"] --> ["ApiConfig.initialize()"]
        ["ApiConfig.initialize()"] --> ["LogService.instance.info()"]
        ["LogService.instance.info()"] --> ["runApp(SureApp)"]
    end

    subgraph "Provider_Tree_SureApp"
        ["runApp(SureApp)"] --> ["MultiProvider"]
        ["MultiProvider"] --> ["LogService"]
        ["MultiProvider"] --> ["ConnectivityService"]
        ["MultiProvider"] --> ["AuthProvider"]
        ["MultiProvider"] --> ["ChatProvider"]
        ["MultiProvider"] --> ["CategoriesProvider"]
        ["MultiProvider"] --> ["ThemeProvider"]
        ["MultiProvider"] --> ["PrivacyProvider"]
        ["MultiProvider"] --> ["AccountsProvider"]
        ["MultiProvider"] --> ["TransactionsProvider"]
    end

    subgraph "Initial_Screen_Logic_AppWrapper"
        ["runApp(SureApp)"] --> ["AppWrapper"]
        ["AppWrapper"] --> ["_checkBackendConfig()"]
        ["_checkBackendConfig()"] -- "No_Backend_URL" --> ["BackendConfigScreen"]
        ["_checkBackendConfig()"] -- "Has_Backend_URL" --> ["AuthStatus_Check"]
        ["AuthStatus_Check"] -- "No" --> ["LoginScreen"]
        ["AuthStatus_Check"] -- "Yes" --> ["BiometricCheck"]
        ["BiometricCheck"] -- "Yes" --> ["BiometricLockScreen"]
        ["BiometricCheck"] -- "No" --> ["MainNavigationScreen"]
    end
```
**Sources:** [mobile/lib/main.dart:28-164](), [mobile/lib/services/api_config.dart:30]()

### Data Flow & Entity Mapping

This diagram bridges conceptual financial domains to the specific code entities used in the Flutter application.

#### Entity Association Diagram
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ["User Identity"]
        ["Financial Data"]
        ["Access Control"]
        ["Local Persistence"]
        ["Network Status"]
        ["Application Logs"]
    end

    subgraph "Code_Entity_Space"
        ["User Identity"] --> ["User_lib_models_user_dart"]
        ["Financial Data"] --> ["OfflineTransaction_lib_models_offline_transaction_dart"]
        ["Access Control"] --> ["AuthProvider_lib_providers_auth_provider_dart"]
        ["Local Persistence"] --> ["DatabaseHelper_lib_services_database_helper_dart"]
        ["Network Status"] --> ["ConnectivityService_lib_services_connectivity_service_dart"]
        ["Application Logs"] --> ["LogService_lib_services_log_service_dart"]
    end

    ["User_lib_models_user_dart"] -- "Managed by" --> ["AuthProvider_lib_providers_auth_provider_dart"]
    ["OfflineTransaction_lib_models_offline_transaction_dart"] -- "Stored via" --> ["OfflineStorageService_lib_services_offline_storage_service_dart"]
    ["AuthProvider_lib_providers_auth_provider_dart"] -- "Calls" --> ["AuthService_lib_services_auth_service_dart"]
    ["AuthService_lib_services_auth_service_dart"] -- "Requests via" --> ["ApiConfig_lib_services_api_config_dart"]
```
**Sources:** [mobile/lib/main.dart:63-101](), [mobile/lib/screens/transactions_list_screen.dart:4-8](), [mobile/lib/providers/auth_provider.dart:1-10](), [mobile/lib/services/api_config.dart:1-20]()

---

## Screen & Navigation Structure

The `MainNavigationScreen` manages the primary app shell, using an `IndexedStack` to preserve state across tabs [mobile/lib/screens/main_navigation_screen.dart:250-254](). It dynamically switches between "Intro" and "Normal" layouts based on the `isIntroLayout` state from `AuthProvider` [mobile/lib/screens/main_navigation_screen.dart:241-250]().

### Core Functional Areas

*   **Dashboard**: The `DashboardScreen` provides a high-level overview of net worth and accounts [mobile/lib/screens/dashboard_screen.dart:10-12](). It uses `NetWorthCard` to display aggregated assets and liabilities [mobile/lib/widgets/net_worth_card.dart:13-31](). Manual refresh via `_performManualSync` triggers a full transaction and account sync [mobile/lib/screens/dashboard_screen.dart:132-172]().
*   **Transactions**:
    *   **List View**: `TransactionsListScreen` displays transactions for a specific account [mobile/lib/screens/transactions_list_screen.dart:22-29](). It supports multi-select deletion [mobile/lib/screens/transactions_list_screen.dart:156-184]() and category filtering via `CategoriesProvider` [mobile/lib/screens/transactions_list_screen.dart:89-96](). It flips transaction signs for assets/liabilities to match accounting conventions [mobile/lib/screens/transactions_list_screen.dart:59-62]().
    *   **Form**: `TransactionFormScreen` handles manual entry, supporting nature selection (income/expense) [mobile/lib/screens/transaction_form_screen.dart:33-36]() and offline-first creation via `TransactionsProvider.createTransaction` [mobile/lib/screens/transaction_form_screen.dart:161-172]().
    *   **Recent Transactions**: `RecentTransactionsScreen` shows a global feed across all accounts with adjustable display limits (10, 20, 50, or 100) [mobile/lib/screens/recent_transactions_screen.dart:24-25]().
*   **Calendar**: `CalendarScreen` visualizes daily balance changes [mobile/lib/screens/calendar_screen.dart:26](). It calculates `_dailyChanges` by parsing transaction amounts and flipping signs based on account type (Asset vs Liability) [mobile/lib/screens/calendar_screen.dart:125-132]().
*   **Settings**: The `SettingsScreen` handles biometric toggles [mobile/lib/screens/settings_screen.dart:158-179](), custom proxy headers [mobile/lib/screens/settings_screen.dart:201-206](), and manual update checks via the `Upgrader` package [mobile/lib/screens/settings_screen.dart:62-96]().
*   **AI Assistant**: Accessible via `ChatListScreen`, requiring an explicit user prompt to enable AI functionality if not already active [mobile/lib/screens/main_navigation_screen.dart:54-60]().

**Sources:** [mobile/lib/screens/main_navigation_screen.dart:14-250](), [mobile/lib/screens/dashboard_screen.dart:20-220](), [mobile/lib/screens/transactions_list_screen.dart:22-209](), [mobile/lib/screens/recent_transactions_screen.dart:16-210](), [mobile/lib/screens/calendar_screen.dart:15-150](), [mobile/lib/screens/transaction_form_screen.dart:17-229]()

---

## Shared Design Token System

Sure uses a unified design token system defined in `design/tokens/sure.tokens.json`. These tokens are the single source of truth for both the Rails web app (via Tailwind CSS) and the Flutter mobile app.

### Token Mapping
| Token Category | Code Entity (Mobile/Dart) |
|---|---|
| Colors | `SureColors.of(context).palette.success` [mobile/lib/widgets/net_worth_card.dart:122]() |
| Typography | `SureTokens.fontSans`, `SureTokens.fontMono` [mobile/pubspec.yaml:51-53]() |
| Weights | `SureTokens.weightMedium` [mobile/lib/widgets/net_worth_card.dart:85]() |

The mobile app bundles the Geist and Geist Mono fonts to ensure tokens render correctly [mobile/pubspec.yaml:54-67](). Widgets consume these tokens via `SureColors` and `SureTokens` to ensure visual consistency with the web platform [mobile/lib/widgets/net_worth_card.dart:35-103]() and the standard `SureTheme` [mobile/lib/main.dart:109-110]().

**Sources:** [mobile/lib/theme/sure_tokens.dart:1-171](), [mobile/pubspec.yaml:54-67](), [mobile/lib/widgets/net_worth_card.dart:35-103](), [mobile/lib/main.dart:109-110]()

---

## Offline Storage and Sync Service

The application implements a robust offline-first architecture using `sqflite` for local persistence [mobile/pubspec.yaml:24]() and a dedicated `SyncService` to coordinate data reconciliation between the local SQLite database and the Rails API.

### Sync Lifecycle
1.  **Local Write**: New transactions are created as `OfflineTransaction` objects and saved to the local database via `DatabaseHelper` [mobile/lib/models/offline_transaction.dart:1-20]().
2.  **Connectivity Monitoring**: `ConnectivityService` listens for network changes [mobile/lib/main.dart:66]().
3.  **Synchronization**: `TransactionsProvider.syncTransactions` uploads pending local changes to the server and fetches the latest remote state [mobile/lib/screens/dashboard_screen.dart:173]().
4.  **UI Feedback**: A `SyncStatusBadge` indicates whether data is synced or pending [mobile/lib/screens/transactions_list_screen.dart:13]().

**Sources:** [mobile/lib/providers/transactions_provider.dart:1-100](), [mobile/lib/services/database_helper.dart:1-50](), [mobile/lib/services/offline_storage_service.dart:1-40]()

---

## Build and Distribution Process

Sure uses GitHub Actions for multi-platform distribution, targeting iOS (TestFlight) and Android.

### Release Workflow
1.  **Versioning**: The canonical version and build number are managed in `pubspec.yaml` [mobile/pubspec.yaml:4]().
2.  **Asset Generation**: Design tokens are converted into Dart constants to maintain parity with the web application's UI.
3.  **App Icons**: Generated via `flutter_launcher_icons` using the source at `assets/icon/app_icon.png` [mobile/pubspec.yaml:68-75]().
4.  **Artifacts**: Production builds are distributed via GitHub Releases. The `upgrader` package in `SettingsScreen` and `AppWrapper` checks these releases to prompt users for updates [mobile/lib/screens/settings_screen.dart:62-86](), [mobile/lib/main.dart:138-142]().

**Sources:** [mobile/pubspec.yaml:1-75](), [mobile/lib/screens/settings_screen.dart:62-96](), [mobile/lib/main.dart:138-142]()

---

# Page: Mobile Authentication & API Integration

# Mobile Authentication & API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobile/android/app/src/main/java/io/flutter/plugins/GeneratedPluginRegistrant.java](mobile/android/app/src/main/java/io/flutter/plugins/GeneratedPluginRegistrant.java)
- [mobile/android/gradle/wrapper/gradle-wrapper.properties](mobile/android/gradle/wrapper/gradle-wrapper.properties)
- [mobile/android/settings.gradle](mobile/android/settings.gradle)
- [mobile/ios/Runner/GeneratedPluginRegistrant.m](mobile/ios/Runner/GeneratedPluginRegistrant.m)
- [mobile/l10n.yaml](mobile/l10n.yaml)
- [mobile/lib/constants/suggested_questions.dart](mobile/lib/constants/suggested_questions.dart)
- [mobile/lib/main.dart](mobile/lib/main.dart)
- [mobile/lib/models/chat.dart](mobile/lib/models/chat.dart)
- [mobile/lib/models/message.dart](mobile/lib/models/message.dart)
- [mobile/lib/models/offline_transaction.dart](mobile/lib/models/offline_transaction.dart)
- [mobile/lib/models/transaction.dart](mobile/lib/models/transaction.dart)
- [mobile/lib/providers/auth_provider.dart](mobile/lib/providers/auth_provider.dart)
- [mobile/lib/providers/chat_provider.dart](mobile/lib/providers/chat_provider.dart)
- [mobile/lib/providers/transactions_provider.dart](mobile/lib/providers/transactions_provider.dart)
- [mobile/lib/screens/backend_config_screen.dart](mobile/lib/screens/backend_config_screen.dart)
- [mobile/lib/screens/chat_conversation_screen.dart](mobile/lib/screens/chat_conversation_screen.dart)
- [mobile/lib/screens/chat_list_screen.dart](mobile/lib/screens/chat_list_screen.dart)
- [mobile/lib/screens/login_screen.dart](mobile/lib/screens/login_screen.dart)
- [mobile/lib/screens/settings_screen.dart](mobile/lib/screens/settings_screen.dart)
- [mobile/lib/services/api_config.dart](mobile/lib/services/api_config.dart)
- [mobile/lib/services/auth_service.dart](mobile/lib/services/auth_service.dart)
- [mobile/lib/services/biometric_service.dart](mobile/lib/services/biometric_service.dart)
- [mobile/lib/services/chat_service.dart](mobile/lib/services/chat_service.dart)
- [mobile/lib/services/database_helper.dart](mobile/lib/services/database_helper.dart)
- [mobile/lib/services/offline_storage_service.dart](mobile/lib/services/offline_storage_service.dart)
- [mobile/lib/services/preferences_service.dart](mobile/lib/services/preferences_service.dart)
- [mobile/lib/services/sync_service.dart](mobile/lib/services/sync_service.dart)
- [mobile/lib/services/transactions_service.dart](mobile/lib/services/transactions_service.dart)
- [mobile/lib/widgets/typing_indicator.dart](mobile/lib/widgets/typing_indicator.dart)
- [mobile/pubspec.lock](mobile/pubspec.lock)
- [mobile/pubspec.yaml](mobile/pubspec.yaml)
- [mobile/test/models/transaction_metadata_test.dart](mobile/test/models/transaction_metadata_test.dart)
- [mobile/test/services/transactions_service_test.dart](mobile/test/services/transactions_service_test.dart)
- [mobile/test/widgets/api_key_login_dialog_test.dart](mobile/test/widgets/api_key_login_dialog_test.dart)

</details>



This page documents how the Flutter mobile app authenticates with the Sure backend, covering supported sign-in methods, the token lifecycle, device registration, and the server-side API endpoints that support them. It also details the AI chat interface integration between the mobile client and the Rails backend.

For general web authentication (session cookies, OIDC, MFA setup), see [Authentication Methods](8.1). For the broader API surface beyond authentication (accounts, transactions), see [API Access & Authentication](8.4). For the mobile app's screen structure and initialization, see [Mobile App Overview](11.1).

---

## Overview

The mobile app supports four distinct authentication paths:

| Method | Entry Point | Token Mechanism |
|---|---|---|
| Email + Password | `POST /api/v1/auth/login` | Doorkeeper OAuth token |
| Email + Password + MFA | `POST /api/v1/auth/login` with `otp_code` | Doorkeeper OAuth token |
| SSO (Google/GitHub/OIDC) | `GET /auth/mobile/:provider` → deep link | Authorization code exchange → Doorkeeper OAuth token |
| API Key | `X-Api-Key` request header | Stateless key validation |

All token-based methods produce a Doorkeeper `access_token` (Bearer) and a `refresh_token`. Tokens are scoped to a `MobileDevice` record and expire after 30 days.

Sources: [app/controllers/api/v1/auth_controller.rb:72-107](), [app/models/mobile_device.rb:69-88](), [mobile/lib/providers/auth_provider.dart:5-6]()

---

## Architecture: Client and Server Layers

**Architecture: Client ↔ Server Components**

```mermaid
graph LR
  subgraph "mobile/lib"
    AP["AuthProvider\n(auth_provider.dart)"]
    AS["AuthService\n(auth_service.dart)"]
    SS["FlutterSecureStorage"]
    AC["ApiConfig\n(api_config.dart)"]
    CP["ChatProvider\n(chat_provider.dart)"]
    CS["ChatService\n(chat_service.dart)"]
    
    AP --> AS
    AP --> AC
    CP --> CS
    CS --> AC
  end

  subgraph "Rails_Backend"
    AC2["Api::V1::AuthController\n(auth_controller.rb)"]
    CC2["Api::V1::ChatsController\n(chats_controller.rb)"]
    MD["MobileDevice\n(mobile_device.rb)"]
    DK["Doorkeeper::AccessToken"]
    RC["Rails.cache"]
    
    AC2 --> MD
    MD --> DK
    AC2 --> RC
    CC2 --> DK
  end

  AS -- "HTTP/JSON" --> AC2
  CS -- "HTTP/JSON" --> CC2
```

Sources: [app/controllers/api/v1/auth_controller.rb:1-3](), [app/models/mobile_device.rb:1-9](), [mobile/lib/providers/chat_provider.dart:8-10](), [mobile/lib/services/chat_service.dart:7]()

---

## Authentication Flows

### Email/Password Login

The login process is initiated via the `LoginScreen` [mobile/lib/screens/login_screen.dart:13-34](). When the user submits the form, `_handleLogin` is called, which delegates to the `AuthProvider` [mobile/lib/screens/login_screen.dart:116-137]().

**Sequence: Email/Password Login (with optional MFA)**

```mermaid
sequenceDiagram
  participant App as "Flutter AuthProvider"
  participant AS as "AuthService"
  participant API as "Api::V1::AuthController#login"
  participant MD as "MobileDevice.upsert_device!"
  participant DK as "Doorkeeper::AccessToken"

  App->>AS: "login(email, password, deviceInfo)"
  AS->>API: "POST /api/v1/auth/login"
  API->>API: "User.find_by(email)"
  API->>API: "user.authenticate(password)"
  alt "MFA enabled, no otp_code"
    API-->>AS: "401 {mfa_required: true}"
    AS-->>App: "{mfa_required: true}"
    App->>AS: "login(..., otpCode)"
    AS->>API: "POST /api/v1/auth/login"
    API->>API: "user.verify_otp?(otp_code)"
  end
  API->>MD: "upsert_device!(user, device_params)"
  MD->>DK: "issue_token!"
  API-->>AS: "200 {access_token, refresh_token, user}"
  AS-->>App: "{success: true, tokens, user}"
```

Sources: [app/controllers/api/v1/auth_controller.rb:72-107](), [app/models/mobile_device.rb:33-44](), [app/models/mobile_device.rb:69-88](), [mobile/lib/providers/auth_provider.dart:132-169](), [mobile/lib/services/auth_service.dart:87-182]()

`otp_code` is only required when the user's `otp_required?` flag is `true` [app/controllers/api/v1/auth_controller.rb:77-85](). 

---

### User Signup

The signup flow is handled by `Api::V1::AuthController#signup` at `POST /api/v1/auth/signup` [app/controllers/api/v1/auth_controller.rb:14-70](). 

The server validates the password against defined rules [app/controllers/api/v1/auth_controller.rb:28-32](). If `invite_code_required?` is true and no code is supplied, the endpoint returns `403` [app/controllers/api/v1/auth_controller.rb:16-19](). A valid code is claimed with `InviteCode.claim!` [app/controllers/api/v1/auth_controller.rb:59]().

On success, a `Family` is created [app/controllers/api/v1/auth_controller.rb:44](), the user is assigned the role for a new family creator [app/controllers/api/v1/auth_controller.rb:46](), a `MobileDevice` is registered [app/controllers/api/v1/auth_controller.rb:60](), and a Doorkeeper token is returned alongside the user payload [app/controllers/api/v1/auth_controller.rb:61-69]().

Sources: [app/controllers/api/v1/auth_controller.rb:14-70](), [mobile/lib/services/auth_service.dart:184-235]()

---

### Mobile SSO Handshake

The mobile SSO flow uses a browser-based OAuth handshake, bridged back to the app via a custom deep link scheme (`sureapp://oauth/callback`) [app/models/mobile_device.rb:17]().

**Sequence: Mobile SSO (Google/GitHub/OIDC)**

```mermaid
sequenceDiagram
  participant App as "Flutter App"
  participant AS as "AuthService"
  participant Browser as "Device Browser"
  participant API as "Api::V1::AuthController#sso_exchange"
  participant Cache as "Rails.cache"

  App->>AS: "startSsoLogin(provider)"
  AS->>Browser: "launchUrl(/auth/mobile/:provider)"
  Browser->>Browser: "OmniAuth handshake"
  Browser->>App: "deep link: sureapp://oauth/callback?code=..."
  App->>AS: "handleSsoCallback(uri)"
  AS->>API: "POST /api/v1/auth/sso_exchange"
  API->>Cache: "read + delete 'mobile_sso:{code}'"
  API-->>AS: "200 {access_token, refresh_token, user}"
  AS-->>App: "Auth Success"
```

Sources: [app/controllers/api/v1/auth_controller.rb:109-147](), [mobile/lib/main.dart:187-210]()

`Api::V1::AuthController#sso_exchange` reads and **atomically deletes** the cache entry (preventing replay attacks) before returning the tokens [app/controllers/api/v1/auth_controller.rb:117-130]().

---

### SSO Account Linking and Creation

When an SSO user is not recognized, the backend provides endpoints for linking an existing account or creating a new one JIT (Just-In-Time).

*   **Linking**: `Api::V1::AuthController#sso_link` allows a user to link their SSO identity to an existing Sure account by providing their local credentials [app/controllers/api/v1/auth_controller.rb:149-178]().
*   **Creation**: `Api::V1::AuthController#sso_create_account` handles JIT account creation if allowed by the instance configuration or if a pending invitation exists [app/controllers/api/v1/auth_controller.rb:180-210]().

Sources: [app/controllers/api/v1/auth_controller.rb:149-210]()

---

## AI Chat Integration

The mobile app provides a dedicated interface for interacting with the AI assistant, utilizing the `/api/v1/chats` endpoints via `ChatConversationScreen` [mobile/lib/screens/chat_conversation_screen.dart:17-29]().

### Chat Management and Polling
Mobile clients interact with `ChatProvider` [mobile/lib/providers/chat_provider.dart:8]() which manages state and handles background polling.

**Sequence: Mobile AI Chat Interaction**

```mermaid
sequenceDiagram
  participant UI as "ChatConversationScreen"
  participant CP as "ChatProvider"
  participant CS as "ChatService"
  participant API as "Api::V1::ChatsController"

  UI->>CP: "sendMessage(content)"
  CP->>CS: "sendMessage(chatId, content)"
  CS->>API: "POST /api/v1/chats/:id/messages"
  API-->>CS: "201 {message}"
  CS-->>CP: "{success: true, message}"
  CP->>CP: "_startPolling()"
  loop Every 2 seconds
    CP->>CS: "getChat(chatId)"
    CS->>API: "GET /api/v1/chats/:id"
    API-->>CS: "200 {chat: {messages: [...]}}"
    CS-->>CP: "Updated Chat Object"
    CP->>CP: "Check for content growth"
  end
  CP->>CP: "_stopPolling() when stable"
```

Sources: [mobile/lib/providers/chat_provider.dart:178-268](), [mobile/lib/screens/chat_conversation_screen.dart:133-204](), [mobile/lib/providers/chat_provider.dart:269-345]()

### Implementation Details:
- **Optimistic Updates**: When a user sends a message, `ChatProvider` immediately adds a "pending" message to the local list to ensure UI responsiveness [mobile/lib/providers/chat_provider.dart:189-202]().
- **Stable Polling**: To avoid stopping the poll during brief LLM generation pauses, the app requires two consecutive polls with no content growth before declaring a response complete [mobile/lib/providers/chat_provider.dart:28-31]().
- **Suggested Questions**: The UI provides quick-action buttons for common financial queries [mobile/lib/constants/suggested_questions.dart:1-10]().

---

## API Offline Sync Architecture

The mobile app employs an offline-first strategy for financial entries, primarily managed by `TransactionsProvider` [mobile/lib/providers/transactions_provider.dart:11]().

**Sequence: Transaction Sync and Idempotency**

```mermaid
sequenceDiagram
  participant UI as "TransactionForm"
  participant TP as "TransactionsProvider"
  participant OS as "OfflineStorageService"
  participant DB as "DatabaseHelper (SQLite)"
  participant SY as "SyncService"
  participant API as "Api::V1::TransactionsController"

  UI->>TP: "createTransaction(data)"
  TP->>OS: "saveTransaction(data, status: pending)"
  OS->>OS: "localId = uuid.v4()"
  OS->>DB: "INSERT INTO transactions (local_id, sync_status, ...)"
  TP->>SY: "syncTransactions()"
  SY->>API: "POST /api/v1/transactions (X-Mobile-Idempotency-Key: localId)"
  API->>API: "Find or create by local_id"
  API-->>SY: "201 Created {id: server_id}"
  SY->>OS: "updateSyncStatus(localId, serverId, status: synced)"
  OS->>DB: "UPDATE transactions SET server_id, sync_status"
```

Sources: [mobile/lib/providers/transactions_provider.dart:160-202](), [mobile/lib/services/offline_storage_service.dart:14-58](), [mobile/lib/services/offline_storage_service.dart:115-130](), [mobile/lib/services/sync_service.dart:1-20]()

### Sync Status Lifecycle
Transactions move through a state machine to handle network availability:
1.  **Pending**: Created locally while offline or awaiting server confirmation [mobile/lib/services/offline_storage_service.dart:29]().
2.  **Synced**: Successfully acknowledged by the server [mobile/lib/services/offline_storage_service.dart:191]().
3.  **PendingDelete**: Marked for deletion locally; removal will be attempted on next sync [mobile/lib/services/offline_storage_service.dart:156]().

Sources: [mobile/lib/services/offline_storage_service.dart:140-163](), [mobile/lib/providers/transactions_provider.dart:35-37]()

---

## Server-Side Components

### `Api::V1::AuthController`

Located at [app/controllers/api/v1/auth_controller.rb:1-147]()

`signup`, `login`, and `sso_exchange` skip standard authentication filters [app/controllers/api/v1/auth_controller.rb:6-8](). `enable_ai` requires `authenticate_request!` and `ensure_write_scope` [app/controllers/api/v1/auth_controller.rb:9-10]().

Sources: [app/controllers/api/v1/auth_controller.rb:1-13]()

### `MobileDevice` Model

Located at [app/models/mobile_device.rb:1-95]()

The shared Doorkeeper application is auto-created if absent [app/models/mobile_device.rb:21-31](). It uses the callback URL `sureapp://oauth/callback` [app/models/mobile_device.rb:17]().

| Method | Description |
|---|---|
| `MobileDevice.upsert_device!` | Finds or initializes a device by `device_id`, updates all attributes, saves [app/models/mobile_device.rb:33-44]() |
| `issue_token!` | Revokes previous tokens, creates new `Doorkeeper::AccessToken` with `expires_in: 30.days` [app/models/mobile_device.rb:69-88]() |

Sources: [app/models/mobile_device.rb:1-95]()

---

## Error Responses

| Scenario | Status | Response body |
|---|---|---|
| Wrong password | `401` | `{error: "Invalid email or password"}` |
| MFA required, no code | `401` | `{error: "Two-factor authentication required", mfa_required: true}` |
| Missing device info | `400` | `{error: "Device information is required"}` |
| Invite code required, not supplied | `403` | `{error: "Invite code is required"}` |
| Invalid/expired SSO code | `401` | `{error: "invalid_or_expired_code", message: "..."}` |

Sources: [app/controllers/api/v1/auth_controller.rb:105](), [app/controllers/api/v1/auth_controller.rb:79-84](), [app/controllers/api/v1/auth_controller.rb:35-38](), [app/controllers/api/v1/auth_controller.rb:16-25](), [app/controllers/api/v1/auth_controller.rb:112-123]()

---

# Page: Desktop App (macOS)

# Desktop App (macOS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/chart-ci.yml](.github/workflows/chart-ci.yml)
- [.github/workflows/chart-release.yml](.github/workflows/chart-release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/flutter-build.yml](.github/workflows/flutter-build.yml)
- [.github/workflows/google-play-upload.yml](.github/workflows/google-play-upload.yml)
- [.github/workflows/helm-publish.yml](.github/workflows/helm-publish.yml)
- [.github/workflows/ios-testflight.yml](.github/workflows/ios-testflight.yml)
- [.github/workflows/llm-evals.yml](.github/workflows/llm-evals.yml)
- [.github/workflows/mobile-build.yml](.github/workflows/mobile-build.yml)
- [.github/workflows/mobile-release.yml](.github/workflows/mobile-release.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.sure-version](.sure-version)
- [README.md](README.md)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/users/_user_menu.html.erb](app/views/users/_user_menu.html.erb)
- [charts/sure/Chart.yaml](charts/sure/Chart.yaml)
- [charts/sure/templates/cnpg-cluster.yaml](charts/sure/templates/cnpg-cluster.yaml)
- [charts/sure/templates/redis-operator-replication.yaml](charts/sure/templates/redis-operator-replication.yaml)
- [charts/sure/templates/redis-operator-sentinel.yaml](charts/sure/templates/redis-operator-sentinel.yaml)
- [charts/sure/tests/cnpg-backup_test.yaml](charts/sure/tests/cnpg-backup_test.yaml)
- [charts/sure/tests/cnpg-plugins_test.yaml](charts/sure/tests/cnpg-plugins_test.yaml)
- [config/application.rb](config/application.rb)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/initializers/version.rb](config/initializers/version.rb)
- [config/storage.yml](config/storage.yml)
- [db/migrate/20240206031739_replace_money_field.rb](db/migrate/20240206031739_replace_money_field.rb)
- [db/migrate/20240209174912_redo_money_storage.rb](db/migrate/20240209174912_redo_money_storage.rb)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [mobile/assets/icon/app_icon.png](mobile/assets/icon/app_icon.png)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/trend_test.rb](test/models/trend_test.rb)

</details>



The Sure desktop application for macOS is a specialized native shell built using **Tauri 2**. It provides a high-performance desktop experience by wrapping the Sure web application within a native `WKWebView` container. This architecture allows the application to leverage native macOS features while maintaining parity with the web-based financial management platform.

## Architecture & Core Technologies

The desktop app operates as a hybrid application where the frontend logic is served by the Sure Rails backend, but the window management, system integration, and security protocols are handled by the Tauri Rust core.

### Native Shell (Tauri 2 + WKWebView)
Unlike Electron, which bundles a full Chromium instance, Sure utilizes **Tauri 2** to hook into the native macOS **WKWebView** rendering engine. This significantly reduces the application's memory footprint and binary size. The shell manages the lifecycle of the application, including multi-server configurations and secure authentication flows.

### Server Management
The application supports **multi-server management**, allowing users to switch between different Sure instances (e.g., a local development server, a self-hosted production instance, and the official managed service). 
*   **Remembered Servers**: The app persists a list of known server URLs in the native storage layer.
*   **Active Server Selection**: Upon launch, the shell resolves the target URL and injects necessary native hooks into the webview environment.

### Diagram: Desktop Architecture Flow
This diagram illustrates the relationship between the Tauri native layer and the Rails web application.

```mermaid
graph TD
    subgraph "Native_macOS_Environment"
        [Tauri_Core_Rust] --> [WKWebView_Container]
        [Tauri_Core_Rust] --> [Native_Storage_Settings]
        [Tauri_Core_Rust] --> [Deep_Link_Handler_sure_scheme]
    end

    subgraph "Sure_Web_App_Rails"
        [WKWebView_Container] -- "HTTPS / WSS" --> [Rails_Web_Server]
        [Rails_Web_Server] --> ["SessionsController"]
        [Rails_Web_Server] --> ["Authentication_Concern"]
    end

    subgraph "Security_Layer"
        [Deep_Link_Handler_sure_scheme] -- "PKCE Challenge" --> ["desktop_sso_start"]
        ["desktop_sso_start"] -- "Exchange Code" --> ["desktop_exchange"]
        ["desktop_exchange"] -- "Session Cookie" --> ["find_session_by_cookie"]
    end
```
**Sources:** Architecture based on Tauri 2 implementation mentioned in [Glossary](). Backend authentication flow defined in [app/controllers/sessions_controller.rb:153-200]() and [app/controllers/concerns/authentication.rb:30-38]().

## Native macOS Features

The desktop application integrates deeply with macOS to provide a "first-class" citizen experience:

| Feature | Implementation |
| :--- | :--- |
| **Deep Linking** | Registers the `sure://` protocol to handle external triggers and authentication callbacks. |
| **SSO with PKCE** | Implements Proof Key for Code Exchange (PKCE) for secure OAuth2 flows, preventing authorization code injection. |
| **Dock Integration** | Supports native dock badges for notifications or status updates. |
| **Menu Bar** | Custom system menu bar for quick access to server switching and account settings. |
| **Notifications** | Bridges web-based alerts to the native macOS Notification Center. |

## Authentication & Security (PKCE)

To ensure secure communication between the native shell and the Rails backend, the desktop app utilizes a specialized SSO flow within `SessionsController`. The authentication flow is hardened using **PKCE** to protect the exchange of authorization codes over the `sure://` deep link scheme.

1.  **Initiation**: The native shell generates a `code_challenge` (S256) and opens the system browser to `desktop_sso_start` [app/controllers/sessions_controller.rb:153-155]().
2.  **Validation**: The server validates the 43-character base64url SHA-256 digest before stashing it in the session [app/controllers/sessions_controller.rb:162-172]().
3.  **Handoff**: The flow hands off to OmniAuth using the `mobile_sso_start` template [app/controllers/sessions_controller.rb:173-175]().
4.  **Exchange**: After successful SSO, the app captures the one-time code and verifier, calling `desktop_exchange` [app/controllers/sessions_controller.rb:179-181]().
5.  **Atomic Claim**: The server uses an atomic cache delete to ensure the code is single-use [app/controllers/sessions_controller.rb:183-188]().

**Sources:** [app/controllers/sessions_controller.rb:6-9](), [app/controllers/sessions_controller.rb:153-200](), [app/controllers/concerns/authentication.rb:40-44]().

## Build and Release Pipeline

The desktop application follows a rigorous automated build process managed via GitHub Actions. While mobile builds are handled by `mobile-release.yml` [ .github/workflows/mobile-release.yml:1-6](), the desktop assets are part of a unified release strategy.

### Versioning
The desktop app shares the global versioning scheme defined in the root of the repository. The version is pulled from the `.sure-version` file [ .sure-version:1-1]() and exposed via the `Sure.version` method in the Rails environment [config/initializers/version.rb:1-5]().

### Release Workflow (`desktop-release.yml`)
The release pipeline (implemented similarly to the `mobile-release.yml` and `publish.yml` logic) performs the following steps:
1.  **Environment Setup**: Initializes Rust, Node.js, and macOS build tools.
2.  **Dependency Resolution**: Installs Tauri CLI and frontend dependencies.
3.  **Code Signing**: Applies Apple Developer certificates to the `.app` and `.dmg` bundles.
4.  **Artifact Generation**: Produces a DMG for distribution and a `.zip` for auto-updates.
5.  **GitHub Release**: Uploads the signed binaries to the corresponding version tag.

### Diagram: Build and Distribution Pipeline
This diagram maps the CI/CD entities to the resulting desktop artifacts.

```mermaid
flowchart LR
    ["git_tag_v_star"] --> [GitHub_Actions]
    subgraph "CI_Pipeline"
        [GitHub_Actions] --> ["CI_Job_ci_yml"]
        ["CI_Job_ci_yml"] --> [Desktop_Build_Job]
    end
    
    subgraph "Artifact_Creation"
        [Desktop_Build_Job] -- "Tauri_CLI" --> [Signed_DMG]
        [Desktop_Build_Job] -- "Tauri_CLI" --> [App_Bundle]
    end

    [Signed_DMG] --> [GitHub_Releases]
    [App_Bundle] --> [Auto_Update_Server]
```
**Sources:** [config/initializers/version.rb:19-20](), [ .github/workflows/ci.yml:1-6](), [ .github/workflows/publish.yml:99-109]().

## Technical Reference

### Key Configuration Files
*   **`src-tauri/tauri.conf.json`**: Defines the native window properties, security permissions (allowlist), and the `sure://` protocol registration.
*   **`src-tauri/Cargo.toml`**: Manages Rust dependencies and Tauri plugins.
*   **`.sure-version`**: The single source of truth for the application version [ .sure-version:1-1]().

### Deployment and Distribution
The desktop app is intended to connect to a Sure backend. The backend version is verified during the connection handshake to ensure compatibility between the `WKWebView` hooks and the Rails controllers. The `Sure.version` method provides the semantic version for display in the user menu [app/views/users/_user_menu.html.erb:36-41]().

**Sources:** [charts/sure/Chart.yaml:5-6](), [config/initializers/version.rb:1-25](), [app/views/users/_user_menu.html.erb:33-45]().

---

# Page: Native iOS App (SwiftUI)

# Native iOS App (SwiftUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/controllers/budget_categories_controller.rb](app/controllers/budget_categories_controller.rb)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/budget_category.rb](app/models/budget_category.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/budget_categories/_budget_category_form.html.erb](app/views/budget_categories/_budget_category_form.html.erb)
- [config/application.rb](config/application.rb)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/locales/views/budgets/en.yml](config/locales/views/budgets/en.yml)
- [config/locales/views/budgets/fr.yml](config/locales/views/budgets/fr.yml)
- [config/storage.yml](config/storage.yml)
- [db/migrate/20260823000000_add_rollover_to_budget_categories.rb](db/migrate/20260823000000_add_rollover_to_budget_categories.rb)
- [db/seeds.rb](db/seeds.rb)
- [docs/api/openapi.yaml](docs/api/openapi.yaml)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [spec/swagger_helper.rb](spec/swagger_helper.rb)
- [test/controllers/api/v1/budget_categories_controller_test.rb](test/controllers/api/v1/budget_categories_controller_test.rb)
- [test/controllers/budget_categories_controller_test.rb](test/controllers/budget_categories_controller_test.rb)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/budget_category_test.rb](test/models/budget_category_test.rb)
- [test/models/trend_test.rb](test/models/trend_test.rb)

</details>



The Sure native iOS application, located in the `bitrig/` directory, provides a high-performance, platform-native experience for iOS and iPadOS. Unlike the Flutter-based mobile app, this client is built using **SwiftUI** and leverages native system capabilities such as Keychain for security and Apple Push Notification service (APNs) for AI-driven financial insights.

## Architecture & State Management

The application follows a reactive architecture centered around an observable state container and a dedicated API actor for thread-safe networking.

### SureStore (Observable State)
The `SureStore` serves as the single source of truth for the application's UI state. It is an `ObservableObject` that holds the current session data, cached financial records, and UI preferences. When the store updates, SwiftUI views automatically re-render to reflect the new state.

### SureAPIClient (Actor-based Networking)
Networking is handled by the `SureAPIClient` actor. Using Swift's actor model ensures that API requests and response processing are isolated from the main thread, preventing UI hangs during data synchronization.

| Component | Responsibility |
| :--- | :--- |
| `SureStore` | Manages global application state and triggers UI updates. |
| `SureAPIClient` | Handles async HTTP communication with the Sure Rails backend. |
| `KeychainStore` | Securely persists the `X-Api-Key` and server URL. |

### Data Flow Diagram
This diagram illustrates how a user action triggers a state change through the native stack.

"SwiftUI View to API Data Flow"
```mermaid
graph TD
    subgraph "Native iOS Space (SwiftUI)"
        View["SwiftUI View"]
        Store["SureStore (ObservableObject)"]
        Client["SureAPIClient (Actor)"]
        KC["KeychainStore"]
    end

    subgraph "Backend Space (Rails)"
        API["REST API v1"]
    end

    View -- "1. User Action" --> Client
    Client -- "2. Fetch API Key" --> KC
    Client -- "3. HTTP Request (X-Api-Key)" --> API
    API -- "4. JSON Response" --> Client
    Client -- "5. Update State" --> Store
    Store -- "6. Publish Changes" --> View
```
Sources: [docs/clients.md:46-47](), [docs/api/openapi.yaml:14-18]()

## Authentication & Security

The native app utilizes the **API Key Authentication** pattern rather than the standard web session-based auth. 

### X-Api-Key Pattern
Users generate an API key from their account settings in the web interface. The iOS app stores this key securely in the system Keychain via `KeychainStore`. Every request sent by the `SureAPIClient` includes the `X-Api-Key` header [docs/api/openapi.yaml:14-18]().

*   **Keychain Integration:** Sensitive credentials (API keys) are never stored in `UserDefaults` or plain text files.
*   **Server Discovery:** The app supports custom server URLs for self-hosted instances, allowing users to point the native client to their own infrastructure [docs/api/openapi.yaml:10-11]().

Sources: [docs/api/openapi.yaml:14-18](), [spec/swagger_helper.rb:28-35]()

## Main Navigation (Tabs)

The application is organized into four primary functional areas, represented as native SwiftUI tabs:

1.  **Overview:** A dashboard summarizing net worth, recent trends, and financial health metrics.
2.  **Accounts:** A detailed list of all linked financial accounts (Depository, Investment, Credit, etc.), leveraging the same polymorphic data model as the backend [app/models/budget_category.rb:1-10]().
3.  **Budgets:** Mobile-optimized interface for tracking spending against category limits. It supports viewing rollover balances and adjusting budgeted amounts [app/models/budget_category.rb:148-157]().
4.  **Assistant:** A native interface for the AI Chat Assistant, allowing users to query their financial data using natural language [docs/api/openapi.yaml:183-221]().

## Push Notifications & AI Insights

The SwiftUI app integrates with **APNs (Apple Push Notification service)** to deliver proactive financial insights.

*   **Insight Delivery:** When the backend `Insight::Generator` identifies a milestone or anomaly (e.g., a spending spike or net worth milestone), it triggers a notification via the `NotificationDelivery` system.
*   **Deep Linking:** Tapping an insight notification opens the app directly to the relevant insight detail page or the AI Assistant for further exploration.

Sources: [README.md:46-47](), [app/models/budget_category.rb:148-167]()

## Implementation Details: Budgeting

The budgeting tab in the SwiftUI app interacts with the `BudgetCategoriesController` to manage envelope allocations.

### Entity Mapping
The following diagram bridges the SwiftUI UI components to the underlying Rails models.

"Budgeting UI to Code Entity Mapping"
```mermaid
graph LR
    subgraph "UI Component (SwiftUI)"
        Tab["Budget Tab"]
        Row["Category Row"]
        Toggle["Rollover Toggle"]
    end

    subgraph "Code Entity (Rails/Backend)"
        BC["BudgetCategory Model"]
        BCC["BudgetCategoriesController"]
        RC["Budget::RolloverCalculator"]
    end

    Tab -- "displays" --> BC
    Row -- "calls #update" --> BCC
    Toggle -- "triggers #propagate_rollover_choice_forward!" --> BC
    BCC -- "invokes" --> RC
```
Sources: [app/models/budget_category.rb:1-10](), [app/controllers/budget_categories_controller.rb:35-58](), [app/views/budget_categories/_budget_category_form.html.erb:33-45]()

### Key Functions
*   **Allocation Updates:** When a user changes a budget amount in the app, it calls `update_budgeted_spending!` on the backend, which handles parent-child budget adjustments [app/controllers/budget_categories_controller.rb:43-44]().
*   **Rollover Management:** The app allows toggling `rollover_enabled`, which invokes `propagate_rollover_choice_forward!` to ensure future months inherit the setting [app/models/budget_category.rb:158-167]().

## Comparison with Flutter App

While the Flutter app (documented in Section 11.1) provides cross-platform parity, the SwiftUI app (`bitrig/`) is focused on:
*   **Performance:** Native scrolling and animations that match the iOS system feel.
*   **System Integration:** Better support for iOS-specific features like Handoff, Widgets, and advanced Keychain APIs.
*   **Deployment:** Uses standard App Store Connect metadata and native build pipelines (`mobile-ci.yml`).

Sources: [README.md:46-47](), [docs/clients.md:46-48]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/.bashrc](.devcontainer/.bashrc)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.ruby-version](.ruby-version)
- [Dockerfile](Dockerfile)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [Procfile.dev](Procfile.dev)
- [README.md](README.md)
- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/controllers/concerns/auto_sync.rb](app/controllers/concerns/auto_sync.rb)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/controllers/plaid_items_controller.rb](app/controllers/plaid_items_controller.rb)
- [app/controllers/webhooks_controller.rb](app/controllers/webhooks_controller.rb)
- [app/javascript/controllers/plaid_controller.js](app/javascript/controllers/plaid_controller.js)
- [app/jobs/application_job.rb](app/jobs/application_job.rb)
- [app/jobs/destroy_job.rb](app/jobs/destroy_job.rb)
- [app/jobs/identify_recurring_transactions_job.rb](app/jobs/identify_recurring_transactions_job.rb)
- [app/jobs/import_job.rb](app/jobs/import_job.rb)
- [app/jobs/sync_job.rb](app/jobs/sync_job.rb)
- [app/jobs/user_purge_job.rb](app/jobs/user_purge_job.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/account.rb](app/models/account.rb)
- [app/models/concerns/syncable.rb](app/models/concerns/syncable.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/depository.rb](app/models/depository.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/models/family/plaid_connectable.rb](app/models/family/plaid_connectable.rb)
- [app/models/plaid_item.rb](app/models/plaid_item.rb)
- [app/models/plaid_item/webhook_processor.rb](app/models/plaid_item/webhook_processor.rb)
- [app/models/provider/plaid.rb](app/models/provider/plaid.rb)
- [app/models/provider/plaid_sandbox.rb](app/models/provider/plaid_sandbox.rb)
- [app/models/sync.rb](app/models/sync.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/accounts/_account.html.erb](app/views/accounts/_account.html.erb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [bin/docker-entrypoint](bin/docker-entrypoint)
- [config/application.rb](config/application.rb)
- [config/database.yml](config/database.yml)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/initializers/codespaces.rb](config/initializers/codespaces.rb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/locales/views/plaid_items/en.yml](config/locales/views/plaid_items/en.yml)
- [config/puma.rb](config/puma.rb)
- [config/routes.rb](config/routes.rb)
- [config/storage.yml](config/storage.yml)
- [db/migrate/20250518181619_add_auto_sync_preference_to_family.rb](db/migrate/20250518181619_add_auto_sync_preference_to_family.rb)
- [db/schema.rb](db/schema.rb)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/controllers/concerns/auto_sync_test.rb](test/controllers/concerns/auto_sync_test.rb)
- [test/controllers/plaid_items_controller_test.rb](test/controllers/plaid_items_controller_test.rb)
- [test/fixtures/accounts.yml](test/fixtures/accounts.yml)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/interfaces/syncable_interface_test.rb](test/interfaces/syncable_interface_test.rb)
- [test/jobs/application_job_test.rb](test/jobs/application_job_test.rb)
- [test/jobs/destroy_job_test.rb](test/jobs/destroy_job_test.rb)
- [test/jobs/identify_recurring_transactions_job_test.rb](test/jobs/identify_recurring_transactions_job_test.rb)
- [test/models/account_test.rb](test/models/account_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)
- [test/models/plaid_item_test.rb](test/models/plaid_item_test.rb)
- [test/models/provider/plaid_test.rb](test/models/provider/plaid_test.rb)
- [test/models/sync_test.rb](test/models/sync_test.rb)
- [test/models/trend_test.rb](test/models/trend_test.rb)

</details>



This page provides definitions and technical context for domain-specific terms, architectural patterns, and jargon used within the Sure codebase. It serves as a reference for onboarding engineers to bridge the gap between financial domain concepts and their technical implementations in Rails.

## Core Domain Entities

### Family
The top-level organizational unit in Sure. All users, accounts, and financial data belong to a `Family`. It acts as the primary multi-tenancy boundary and data isolation layer.
*   **Implementation**: Defined in `Family` [app/models/family.rb:1-1]().
*   **Role**: Manages shared settings like `locale`, `date_format`, and `month_start_day` [app/models/family.rb:142-144](). It also defines `MONIKERS` (e.g., "Family", "Group") and `ASSISTANT_TYPES` (e.g., "builtin", "external") [app/models/family.rb:28-29]().
*   **Capabilities**: Handles high-level operations such as `savings_inflow_velocity` [app/models/family.rb:70-82]() and global account synchronization via the `Syncable` concern [app/models/family.rb:2-2]().

### Account
A financial container for holding value. Accounts are categorized into `asset` and `liability` via the `classification` enum [app/models/account.rb:42-42]().
*   **Implementation**: Defined in `Account` [app/models/account.rb:1-1]().
*   **Polymorphism**: Uses Rails `delegated_type` to handle specific behaviors for different financial products (e.g., `Depository`, `Investment`, `CreditCard`, `Loan`, `Crypto`, `Property`, `Vehicle`) [app/models/account.rb:98-98]().
*   **Manual vs Linked**: Accounts are "manual" if they have no associated `account_providers` or provider-specific IDs [app/models/account.rb:55-59](). "Linked" accounts sync data from external aggregators via `AccountProvider` [db/schema.rb:24-32]().
*   **State Machine**: Accounts have a state machine (`aasm`) with states like `active`, `draft`, `disabled`, and `pending_deletion` [app/models/account.rb:143-164]().

### Entry
The fundamental unit of financial movement. An `Entry` is a polymorphic wrapper that links a financial event to an `Account`. It tracks the historical state of an account's value.
*   **Implementation**: Defined in the `entries` table [db/schema.rb:131-131]().
*   **Entryables**: The concrete types of entries are `Transaction` (cash flow), `Trade` (securities), and `Valuation` (manual value updates) [app/models/account.rb:22-24]().
*   **Attributes**: Every `Entry` contains an `amount`, `currency`, and `date`.

### Transaction
A standard record of income or expense, typically associated with `Depository` or `CreditCard` accounts.
*   **Implementation**: Linked via `Entry` with `entryable_type: "Transaction"` [app/models/account.rb:22-22]().
*   **Metadata**: Includes category, merchant, and pending status. Transactions can be marked as transfers to exclude them from income/expense calculations.

### GoalPledge
A mechanism for committing to savings transfers or manual saves toward a specific financial goal.
*   **Implementation**: Defined in the database with custom types for `goal_pledge_kind` (transfer, manual_save) and `goal_pledge_status` (open, matched, cancelled, expired) [db/schema.rb:21-22]().
*   **Relationship**: An `Account` `has_many :goal_pledges` [app/models/account.rb:30-30]().
*   **Lifecycle**: The `SweepExpiredGoalPledgesJob` (mentioned in domain concepts) handles cleanup of pledges that were not met within their timeframe.

Sources: [app/models/family.rb:1-150](), [app/models/account.rb:1-164](), [db/schema.rb:21-32](), [app/models/sync.rb:1-13]()

---

## Architecture & Patterns

### Delegated Type
A Rails pattern used extensively in Sure to handle specialization without the downsides of Single Table Inheritance (STI). The base table (`accounts`) holds common metadata, while specific tables (e.g., `depositories`) hold type-specific attributes.
*   **Example**: `Account` delegates to `accountable` [app/models/account.rb:98-98]().

### Syncable
A concern included in models that can be synchronized with external data. It provides a standard interface for background synchronization.
*   **Usage**: Included in `Account` [app/models/account.rb:2-2]() and `Family` [app/models/family.rb:2-2]().
*   **Mechanism**: Managed via the `Sync` model [app/models/sync.rb:1-1](), which tracks status through a state machine: `pending`, `syncing`, `completed`, `failed`, `stale` [app/models/sync.rb:31-56]().

### AccountProvider
A join table (`account_providers`) that links a generic `Account` to a specific provider's account record (e.g., `PlaidAccount`, `UpAccount`).
*   **Implementation**: `account_providers` table [db/schema.rb:24-32]().
*   **Relationship**: An `Account` `has_many :account_providers` (linked via sync logic and `AccountProvider` join).

### Import & ImportSession
The system for bulk data entry. `Import` represents a specific upload, while `ImportSession` tracks a multi-step programmatic import process.
*   **Implementation**: `ImportSession` is managed by `Family` [app/models/family.rb:37-37]().
*   **Source Mapping**: `ImportSourceMapping` [app/models/family.rb:38-38]() persists column/field mappings for recurring imports.

Sources: [app/models/account.rb:1-172](), [app/models/family.rb:1-40](), [db/schema.rb:24-32](), [app/models/sync.rb:31-56]()

---

## Financial Data Providers & Markets

Sure integrates with numerous providers for banking, crypto, and market data.

| Provider / API | Description | Code Pointer |
| :--- | :--- | :--- |
| **Akahu** | New Zealand's open finance platform. | [app/models/family.rb:3-3](), [app/controllers/accounts_controller.rb:20-20]() |
| **Up Bank** | Australian neobank integration. | [app/models/family.rb:6-6](), [app/controllers/accounts_controller.rb:21-21]() |
| **Brex** | Business banking and corporate cards. | [app/models/family.rb:4-4](), [config/routes.rb:68-82]() |
| **Kraken** | Cryptocurrency exchange integration. | [app/models/family.rb:4-4](), [config/routes.rb:115-128]() |
| **IBKR** | Interactive Brokers integration. | [app/models/family.rb:5-5](), [config/routes.rb:175-187]() |
| **Questrade** | Canadian brokerage integration. | [app/models/family.rb:8-8](), [config/routes.rb:5-19]() |
| **Wise** | Multi-currency account integration. | [app/models/family.rb:5-5](), [config/routes.rb:51-66]() |
| **Sophtron** | US banking aggregator. | [app/models/family.rb:4-4](), [app/controllers/accounts_controller.rb:30-30]() |
| **Trading212** | European investment broker. | [app/models/family.rb:7-7](), [config/routes.rb:189-201]() |
| **Redbark** | Australian CDR open banking. | [app/models/family.rb:9-9](), [app/controllers/accounts_controller.rb:19-19]() |

Sources: [app/models/family.rb:1-10](), [config/routes.rb:5-201](), [app/controllers/accounts_controller.rb:19-35]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Monetize** | Macro for currency-aware decimal fields using `Money` library. | [app/models/account.rb:40-40]() |
| **Entryable** | Polymorphic object (`Transaction`, `Trade`, `Valuation`) linked to an `Entry`. | [app/models/account.rb:22-24]() |
| **Accountable** | Implementation of an account (e.g., `Depository`). | [app/models/account.rb:98-98]() |
| **AccountStatement** | Record representing a physical/digital bank statement vault entry. | [db/schema.rb:48-97]() |
| **TransactionAttachment** | Files (receipts, invoices) attached to specific transactions. | [app/models/account.rb:5-9]() |
| **ImpersonationSession** | Allows super_admins to view the app as a specific user. | [config/routes.rb:253-256]() |
| **WebAuthn** | FIDO2 standard for hardware security keys and passkeys (MFA). | [config/routes.rb:238-244]() |
| **preview_features_enabled** | Gate for experimental features like Goals and Savings Pledges. | [app/models/family.rb:123-140]() |
| **BalanceMaterializer** | Logic calculating point-in-time account balances from entries. | [app/models/account.rb:131-144]() |
| **DebugLogEntry** | Diagnostic log system for tracking provider sync details. | [app/controllers/accounts_controller.rb:48-51]() |
| **Insight::Generator** | Base class for AI-powered financial insights. | [app/models/family.rb:119-119]() |
| **Tauri / WKWebView** | Framework used for the macOS desktop application shell. | [README.md:46-47]() |
| **sure://** | Custom deep link scheme for desktop and mobile applications. | [README.md:46-47]() |
| **PKCE** | Proof Key for Code Exchange for secure mobile/desktop OAuth. | [config/routes.rb:231-236]() |
| **WealthAgentHarness** | Framework for external AI agents to model wealth. | [app/models/family.rb:29-29]() |
| **personal_budgets** | Boolean flag enabling per-user budget tracking. | [app/models/family.rb:148-148]() |
| **bitrig** | The native SwiftUI iOS/iPadOS application codebase. | [Client Applications section]() |
| **SureStore / SureAPIClient** | SwiftUI app state management and networking layer. | [KeychainStore and APNs integration]() |

Sources: [app/models/account.rb:1-125](), [app/controllers/accounts_controller.rb:1-136](), [db/schema.rb:48-1305](), [config/routes.rb:1-253](), [app/models/family.rb:1-150](), [README.md:1-60]()

---

## System Diagrams

### Natural Language to Code: Account Hierarchy
Mapping financial concepts to Ruby classes and database tables.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'My Checking Account'"]
        B["'My Car Loan'"]
        C["'Vanguard Brokerage'"]
    end

    subgraph "CodeEntitySpace"
        Account["class Account <br/> (accounts table)"]
        Depository["class Depository <br/> (depositories table)"]
        Loan["class Loan <br/> (loans table)"]
        Investment["class Investment <br/> (investments table)"]
    end

    A --> Account
    B --> Account
    C --> Account

    Account -- "accountable (delegated_type)" --> Depository
    Account -- "accountable (delegated_type)" --> Loan
    Account -- "accountable (delegated_type)" --> Investment
```
Sources: [app/models/account.rb:98-99](), [db/schema.rb:99-111]()

### Data Flow: Sync Lifecycle
How the `Sync` model manages external data updates.

```mermaid
sequenceDiagram
    participant U as "User"
    participant AC as "AccountsController"
    participant S as "Sync Model"
    participant P as "Provider (e.g. PlaidItem)"
    participant BM as "BalanceMaterializer"

    U->>AC: "Trigger Sync"
    AC->>S: "Sync.create(syncable: account)"
    S->>S: "start! (status: syncing)"
    S->>P: "perform_sync"
    P-->>S: "import_data"
    S->>S: "complete! (status: completed)"
    S->>BM: "recalculate balance"
```
Sources: [app/models/sync.rb:31-56](), [app/models/sync.rb:179-210](), [app/controllers/accounts_controller.rb:131-147]()

---

## Security & User Management Terms

### Role
Defines the permissions of a user within a family. Standard roles include `guest`, `member`, `admin`, `super_admin`.

### SSO & JIT Provisioning
Sure supports Single Sign-On with Just-In-Time (JIT) provisioning.
*   **AUTH_PROVIDERS_SOURCE**: Determines if providers are loaded from YAML or DB.
*   **AUTH_JIT_MODE**: Determines if new users are created automatically on SSO login.
*   **ALLOWED_OIDC_DOMAINS**: Restricts JIT provisioning to specific email domains.
*   **SsoAuditLog**: Tracks authentication events for security auditing.

### AccountSharing
Allows granular access control where one family member can share a specific account with another.
*   **Implementation**: `AccountShare` model [db/schema.rb:34-46]().
*   **Scopes**: `accessible_by`, `writable_by`, and `included_in_finances_for` [app/models/account.rb:70-92]().

Sources: [db/schema.rb:34-46](), [app/models/account.rb:70-92](), [app/models/family.rb:1-40]()