<!-- source: DeepWiki mcp.deepwiki.com · repo we-promise/sure · page 2 Getting Started · fetched 2026-11-12 -->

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

