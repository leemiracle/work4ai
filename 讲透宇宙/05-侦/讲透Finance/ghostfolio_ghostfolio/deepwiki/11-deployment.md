<!-- source: DeepWiki mcp.deepwiki.com · repo ghostfolio/ghostfolio · page 11 Deployment · fetched 2026-11-12 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.dev](.env.dev)
- [.env.example](.env.example)
- [.github/workflows/build-code.yml](.github/workflows/build-code.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.nvmrc](.nvmrc)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [apps/client/localhost.cert](apps/client/localhost.cert)
- [apps/client/localhost.pem](apps/client/localhost.pem)
- [apps/client/src/app/pages/faq/overview/faq-overview-page.html](apps/client/src/app/pages/faq/overview/faq-overview-page.html)
- [apps/client/src/app/pages/faq/saas/saas-page.html](apps/client/src/app/pages/faq/saas/saas-page.html)
- [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html](apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html)
- [docker/docker-compose.build.yml](docker/docker-compose.build.yml)
- [docker/docker-compose.dev.yml](docker/docker-compose.dev.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/entrypoint.sh](docker/entrypoint.sh)

</details>



This document provides comprehensive guidance on deploying Ghostfolio in production environments. It covers Docker-based deployment methods, configuration options, and environment setup requirements. For information about local development setup, see [CI/CD Pipeline](#11.2).

## Overview of Deployment Architecture

Ghostfolio follows a containerized deployment model, with the application packaged as a Docker image that includes both the NestJS API backend and the Angular client frontend. The system depends on PostgreSQL for database storage and Redis for caching and background processing queues.

```mermaid
graph TD
    subgraph "Ghostfolio_Docker_Container"["Ghostfolio Docker Container"]
        API["NestJS API (apps/api)"]
        Client["Angular Client (apps/client)"]
        Entrypoint["entrypoint.sh"]
    end

    subgraph "External_Dependencies"["External Dependencies"]
        PostgreSQL[("PostgreSQL Database (gf-postgres)")]
        Redis[("Redis Cache (gf-redis)")]
    end

    subgraph "Data_Providers"["Data Providers"]
        YahooFinance["YAHOO"]
        CoinGecko["COINGECKO"]
        ManualData["MANUAL"]
    end

    User["User Browser"] --> Client
    Client --> API
    API --> PostgreSQL
    API --> Redis
    Entrypoint -->|"1. prisma migrate deploy"| PostgreSQL
    Entrypoint -->|"2. prisma db seed"| PostgreSQL
    Entrypoint -->|"3. node main"| API
    API --> YahooFinance
    API --> CoinGecko
    API --> ManualData
```

Sources: [Dockerfile:61-66](), [docker/entrypoint.sh:1-13](), [README.md:68-74](), [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html:142-152]()

## Docker Deployment Options

Ghostfolio provides official Docker images on [Docker Hub](https://hub.docker.com/r/ghostfolio/ghostfolio) that support multiple architectures: `linux/amd64`, `linux/arm/v7`, and `linux/arm64`.

### Running with Docker Compose

The simplest method to deploy Ghostfolio is using the provided Docker Compose configurations. For a detailed breakdown of the multi-container orchestration and health checks, see [Docker Infrastructure](#11.1).

#### Option 1: Using pre-built images from Docker Hub

```bash
# Create and populate .env file
cp .env.example .env
# Edit .env with your configuration

# Start the services
docker compose -f docker/docker-compose.yml up -d
```

#### Option 2: Building the image locally

```bash
# Build the image using the build configuration
docker compose -f docker/docker-compose.build.yml build

# Start the services
docker compose -f docker/docker-compose.build.yml up -d
```

#### Docker Compose Service Architecture

```mermaid
graph TB
    subgraph "Docker_Compose_Stack"["Docker Compose Stack"]
        GF["ghostfolio (Service)\nImage: ghostfolio/ghostfolio:latest\nPort: 3333:3333"]
        PG["postgres (Service)\nImage: postgres:15-alpine\nContainer: gf-postgres"]
        RD["redis (Service)\nImage: redis:alpine\nContainer: gf-redis"]
    end
    
    GF -->|"depends_on: service_healthy"| PG
    GF -->|"depends_on: service_healthy"| RD
    
    GF -->|"Health check: curl /api/v1/health"| GF
    PG -->|"Health check: pg_isready"| PG
    RD -->|"Health check: redis-cli ping"| RD
    
    Env[".env file"] -.-> GF
    Env -.-> PG
    Env -.-> RD
```

Sources: [docker/docker-compose.yml:1-73](), [docker/docker-compose.build.yml:1-21](), [README.md:78-84]()

## Docker Image Architecture

The Ghostfolio Docker image uses a multi-stage build process to create an optimized production image based on `node:22-slim`. It compiles the Nx workspace and prepares the `dist` artifacts for the NestJS API and Angular frontend.

```mermaid
flowchart TD
    subgraph "Dockerfile_Build_Stages"["Dockerfile Build Stages"]
        Builder["builder stage (node:22-slim)\nNX_DAEMON=false"]
        Final["final stage (node:22-slim)\nNODE_ENV=production"]
        
        Builder -->|"npm install"| Deps["node_modules"]
        Deps -->|"npm run build:production"| Artifacts["dist/apps/api\ndist/apps/client"]
        Artifacts -->|"COPY --from=builder"| Final
        Final -->|"CMD"| Entry["/ghostfolio/entrypoint.sh"]
    end
```

Sources: [Dockerfile:1-66](), [README.md:66-74]()

## Entrypoint Process

When the container starts, `entrypoint.sh` handles database readiness and initialization. This ensures that the PostgreSQL schema is up-to-date before the NestJS server begins accepting traffic.

1.  **Migrations**: Runs `npx prisma migrate deploy` to apply schema changes.
2.  **Seeding**: Runs `npx prisma db seed` to populate initial data.
3.  **Startup**: Executes `node main` to start the API server.

Sources: [docker/entrypoint.sh:1-13](), [Dockerfile:66]()

## Configuration via Environment Variables

Ghostfolio is configured primarily through environment variables. These control database connections, security salts, and feature flags.

### Core Variables

| Variable | Description | Source |
|----------|-------------|--------|
| `ACCESS_TOKEN_SALT` | Salt for access tokens | [README.md:90]() |
| `DATABASE_URL` | Prisma connection string | [README.md:93]() |
| `JWT_SECRET_KEY` | Secret for JSON Web Tokens | [README.md:96]() |
| `REDIS_PASSWORD` | Password for Redis auth | [docker/docker-compose.yml:66]() |

For a complete list of all supported variables and their default values, see [Environment Configuration](#10.1).

## Deployment Targets

Beyond standard Docker deployments, Ghostfolio is supported on several home server ecosystems:

*   **CasaOS**: Community-maintained via Big Bear Tech World.
*   **Home Assistant**: Available as an add-on.
*   **Umbrel / Unraid**: Community-supported app store entries.

Sources: [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html:29-41]()

## CI/CD and Automation

The project utilizes GitHub Actions for automated testing and image publishing.
*   **Code Validation**: Every PR triggers `npm run lint` and `npm test`.
*   **Image Publishing**: Pushes to `main` or new tags trigger multi-arch builds for Docker Hub.

For details on the pipeline configuration, see [CI/CD Pipeline](#11.2).

Sources: [.github/workflows/build-code.yml:1-43](), [.github/workflows/docker-image.yml:1-51]()

---

