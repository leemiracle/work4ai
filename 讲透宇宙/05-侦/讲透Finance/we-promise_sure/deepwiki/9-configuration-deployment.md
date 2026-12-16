<!-- source: DeepWiki mcp.deepwiki.com · repo we-promise/sure · page 9 Configuration & Deployment · fetched 2026-11-12 -->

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

