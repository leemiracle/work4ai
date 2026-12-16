<!-- source: DeepWiki mcp.deepwiki.com · repo spree/spree · page 8 Deployment and Operations · fetched 2026-11-17 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.mintlify/Assistant.md](docs/.mintlify/Assistant.md)
- [docs/api-reference/store-api/localization.mdx](docs/api-reference/store-api/localization.mdx)
- [docs/api-reference/store-api/migrating-from-storefront-api-v2.mdx](docs/api-reference/store-api/migrating-from-storefront-api-v2.mdx)
- [docs/api-reference/store-api/relations.mdx](docs/api-reference/store-api/relations.mdx)
- [docs/api-reference/v2/introduction.mdx](docs/api-reference/v2/introduction.mdx)
- [docs/developer/dashboard/customization/theming.mdx](docs/developer/dashboard/customization/theming.mdx)
- [docs/developer/deployment/aws.mdx](docs/developer/deployment/aws.mdx)
- [docs/developer/deployment/aws_ecs.mdx](docs/developer/deployment/aws_ecs.mdx)
- [docs/developer/deployment/background_jobs.mdx](docs/developer/deployment/background_jobs.mdx)
- [docs/developer/deployment/caching.mdx](docs/developer/deployment/caching.mdx)
- [docs/developer/deployment/cdn.mdx](docs/developer/deployment/cdn.mdx)
- [docs/developer/deployment/database.mdx](docs/developer/deployment/database.mdx)
- [docs/developer/deployment/docker.mdx](docs/developer/deployment/docker.mdx)
- [docs/developer/deployment/emails.mdx](docs/developer/deployment/emails.mdx)
- [docs/developer/deployment/environment_variables.mdx](docs/developer/deployment/environment_variables.mdx)
- [docs/developer/deployment/quickstart.mdx](docs/developer/deployment/quickstart.mdx)
- [docs/developer/deployment/render.mdx](docs/developer/deployment/render.mdx)
- [docs/developer/storefront/nextjs/deployment.mdx](docs/developer/storefront/nextjs/deployment.mdx)
- [docs/developer/storefront/nextjs/emails.mdx](docs/developer/storefront/nextjs/emails.mdx)
- [docs/developer/storefront/nextjs/quickstart.mdx](docs/developer/storefront/nextjs/quickstart.mdx)
- [docs/developer/storefront/nextjs/testing.mdx](docs/developer/storefront/nextjs/testing.mdx)
- [docs/developer/storefront/nextjs/wallet-payments.mdx](docs/developer/storefront/nextjs/wallet-payments.mdx)
- [docs/plans/6.0-6.1-loyalty-gift-cards-store-credits.md](docs/plans/6.0-6.1-loyalty-gift-cards-store-credits.md)
- [docs/user/settings/zones.mdx](docs/user/settings/zones.mdx)
- [docs/user/using-spree.mdx](docs/user/using-spree.mdx)
- [docs/user/what-is-spree-commerce.mdx](docs/user/what-is-spree-commerce.mdx)
- [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb](spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/http_caching_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/http_caching_spec.rb)

</details>



This document covers the deployment architecture, infrastructure requirements, and operational considerations for running Spree Commerce applications in production. It provides an overview of deployment strategies, required services, configuration management, and performance optimization techniques.

For detailed installation instructions, see [Installation and Setup](#1.2). For development environment setup, see [Development Environment Setup](#9.1).

## Purpose and Scope

This section explains how to deploy and operate Spree Commerce applications in production environments. As a parent page, it provides a high-level overview of deployment targets, environment configuration, database management, and caching. 

Topics include:
- Infrastructure requirements and deployment targets (Docker, Render, AWS).
- Environment configuration and Active Record Encryption.
- Database migrations, seeds, and maintenance tasks.
- HTTP caching, Redis/Solid Cache, and CDN setup.

For detailed technical guides, refer to the child pages:
- [Deployment Options](#8.1) — Document Docker, AWS, Render and other deployment paths, the spree eject/build workflow, dashboard deployment and cloud scripts.
- [Environment Configuration](#8.2) — Document environment variables, `Spree::Configuration` and `Spree::Api::Configuration` options, Active Record Encryption setup, email/CDN settings and telemetry.
- [Database, Seeds and Sample Data](#8.3) — Document migrations under `spree/core/db`, sample data loader and CSV seeds, maintenance rake tasks and CLI db commands.
- [Caching and Performance](#8.4) — Explain HTTP caching concerns (`ETag`/`Last-Modified`), cache keys, background queues, CDN and rate limiting.

Sources: [docs/developer/deployment/environment_variables.mdx:1-110](), [docs/developer/deployment/docker.mdx:1-35]()

## Production Architecture Overview

Spree Commerce applications run as containerized Rails applications with external service dependencies. The following diagram shows the typical production deployment architecture:

```mermaid
graph TB
    subgraph "Load Balancer / CDN"
        LB["Application Load Balancer"]
        CDN["CDN / Cloudflare"]
    end
    
    subgraph "Application Layer"
        Web1["Web Container (Puma)<br/>PORT=3000<br/>RAILS_MAX_THREADS=3"]
        Web2["Web Container (Puma)<br/>PORT=3000<br/>RAILS_MAX_THREADS=3"]
        Worker1["Worker Container (Solid Queue)<br/>bin/jobs"]
    end
    
    subgraph "Data Layer"
        DB[("PostgreSQL Database<br/>DATABASE_URL")]
        Cache[("Solid Cache / Redis<br/>Cache Store")]
    end
    
    subgraph "Storage Layer"
        S3["Active Storage / S3<br/>Product Images<br/>Digital Assets"]
    end
    
    CDN --> LB
    LB --> Web1
    LB --> Web2
    
    Web1 --> DB
    Web2 --> DB
    Web1 --> Cache
    Web2 --> Cache
    Web1 --> S3
    
    Worker1 --> DB
    Worker1 --> Cache
```

Sources: [docs/developer/deployment/docker.mdx:25-88](), [docs/developer/deployment/environment_variables.mdx:7-80]()

## 8.1 Deployment Options

Spree projects built with `create-spree-app` package into a single production Docker image where the web server and background jobs run in a single-node topology by default [docs/developer/deployment/docker.mdx:6-9](). You can eject your app using `spree eject` to customize the generated `server/Dockerfile` and build production images using `spree build --production` [docs/developer/deployment/docker.mdx:10-21]().

Production targets include:
- **Render**: Deploys natively using the included `render.yaml` blueprint [docs/developer/deployment/render.mdx:6-13]().
- **AWS**: Run via EC2 and RDS using Docker Compose with Caddy handling TLS [docs/developer/deployment/aws.mdx:6-10](), or scale out using ECS Fargate.

For details, see [Deployment Options](#8.1).

Sources: [docs/developer/deployment/docker.mdx:6-30](), [docs/developer/deployment/render.mdx:6-15](), [docs/developer/deployment/aws.mdx:6-15]()

## 8.2 Environment Configuration

Spree relies strictly on environment variables for configuration following 12-factor principles [docs/developer/deployment/environment_variables.mdx:6-16](). Essential variables include `DATABASE_URL` and `SECRET_KEY_BASE` [docs/developer/deployment/environment_variables.mdx:10-15](). 

Key configuration areas covered in detail in the child page include:
- **Active Record Encryption**: Securing payment gateway credentials, webhook secrets, and OAuth tokens using `ACTIVE_RECORD_ENCRYPTION_PRIMARY_KEY`, `ACTIVE_RECORD_ENCRYPTION_DETERMINISTIC_KEY`, and `ACTIVE_RECORD_ENCRYPTION_KEY_DERIVATION_SALT` [docs/developer/deployment/environment_variables.mdx:19-28]().
- **Hosts and URLs**: Configuring `SPREE_HOST` and `CDN_HOST` for email links and API asset URLs [docs/developer/deployment/environment_variables.mdx:74-90]().
- **Email & CDN Settings**: Setting up SMTP credentials and CDN rule integration [docs/developer/deployment/emails.mdx:84-100](), [docs/developer/deployment/cdn.mdx:1-53]().

For details, see [Environment Configuration](#8.2).

Sources: [docs/developer/deployment/environment_variables.mdx:1-110](), [docs/developer/deployment/emails.mdx:84-140]()

## 8.3 Database, Seeds and Sample Data

Database schema definitions and migrations reside within `spree/core/db` and are executed automatically upon container boot in official deployment targets [docs/developer/deployment/docker.mdx:29-30](). Spree provides rake tasks and CLI commands to manage database creation, schema migrations, CSV seed data imports, and maintenance routines.

For details, see [Database, Seeds and Sample Data](#8.3).

Sources: [docs/developer/deployment/docker.mdx:25-30]()

## 8.4 Caching and Performance

Spree utilizes multi-layer caching strategies to optimize request handling:
- **Application Cache**: Uses Solid Cache by default (storing cache entries in PostgreSQL), with an easy one-line configuration swap to Redis or Valkey [docs/developer/deployment/caching.mdx:8-25]().
- **HTTP Caching**: `Spree::Api::V3::HttpCaching` manages `ETag`, `Last-Modified`, and `Vary` headers for guest API requests, yielding high-performance CDN edge caching [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:4-60]().
- **Background Processing**: Solid Queue handles asynchronous jobs, with scaling options to separate worker containers [docs/developer/deployment/docker.mdx:88-107]().

For details, see [Caching and Performance](#8.4).

Sources: [docs/developer/deployment/caching.mdx:1-45](), [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:1-60]()

---

