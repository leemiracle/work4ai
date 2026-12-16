<!-- source: DeepWiki mcp.deepwiki.com · repo we-promise/sure · page 1 Overview · fetched 2026-11-12 -->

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

