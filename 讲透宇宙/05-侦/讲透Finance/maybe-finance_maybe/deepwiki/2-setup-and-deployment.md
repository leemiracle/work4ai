<!-- source: DeepWiki mcp.deepwiki.com · repo maybe-finance/maybe · page 2 Setup and Deployment · fetched 2026-11-12 -->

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

