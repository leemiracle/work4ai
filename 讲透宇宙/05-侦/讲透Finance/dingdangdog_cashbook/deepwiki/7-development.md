<!-- source: DeepWiki mcp.deepwiki.com · repo dingdangdog/cashbook · page 7 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.github/workflows/release-docker.yaml](.github/workflows/release-docker.yaml)
- [.github/workflows/release-mysql-docker.yaml](.github/workflows/release-mysql-docker.yaml)
- [.github/workflows/release-pgsql-docker.yaml](.github/workflows/release-pgsql-docker.yaml)
- [.github/workflows/release-sqlite-docker.yaml](.github/workflows/release-sqlite-docker.yaml)
- [.github/workflows/release-sqlserver-docker.yaml](.github/workflows/release-sqlserver-docker.yaml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/manifest.json](public/manifest.json)

</details>



This document provides technical information for developers contributing to or extending the Cashbook application. It covers the development environment setup, build processes, containerization, and CI/CD pipeline architecture.

For information about setting up a local development environment, see [Development Setup](#7.1). For details about the automated build and deployment processes, see [CI/CD Pipeline](#7.2). For contribution guidelines and community standards, see [Contributing Guidelines](#7.3).

## Technology Stack Overview

The Cashbook application is built using a modern full-stack JavaScript architecture with the following core technologies:

| Component | Technology | Version |
|-----------|------------|---------|
| Frontend Framework | Nuxt.js | 3.15.4 |
| UI Framework | Vue.js | latest |
| Component Library | Vuetify | - |
| ORM | Prisma | 6.9.0 |
| Authentication | JWT | 9.0.2 |
| Charts | ECharts | 5.6.0 |
| Build Tool | Node.js | 20 |
| Containerization | Docker | Multi-platform |

**Development Architecture Overview**

```mermaid
graph TB
    subgraph "Development Environment"
        DEV_SERVER[nuxt dev --host 0.0.0.0]
        HOT_RELOAD["Hot Module Replacement"]
        ENV_CONFIG[".env Configuration"]
    end
    
    subgraph "Build System"
        NUXT_BUILD["nuxt build"]
        PRISMA_GENERATE["npx prisma generate"]
        OUTPUT_DIR[".output Directory"]
    end
    
    subgraph "Database Layer"
        PRISMA_SCHEMA["prisma/schema.prisma"]
        DB_MIGRATIONS["Database Migrations"]
        MULTI_DB["PostgreSQL | MySQL | SQLite | SQL Server"]
    end
    
    subgraph "Container System"
        DOCKERFILE_BUILD["Docker Multi-stage Build"]
        NODE_ALPINE["node:20-alpine3.21"]
        ENTRYPOINT_SH["docker/entrypoint.sh"]
    end
    
    DEV_SERVER --> HOT_RELOAD
    ENV_CONFIG --> DEV_SERVER
    
    NUXT_BUILD --> OUTPUT_DIR
    PRISMA_GENERATE --> NUXT_BUILD
    PRISMA_SCHEMA --> PRISMA_GENERATE
    
    DB_MIGRATIONS --> MULTI_DB
    PRISMA_SCHEMA --> DB_MIGRATIONS
    
    OUTPUT_DIR --> DOCKERFILE_BUILD
    DOCKERFILE_BUILD --> NODE_ALPINE
    ENTRYPOINT_SH --> NODE_ALPINE
    
    style DEV_SERVER fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style NUXT_BUILD fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style MULTI_DB fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style DOCKERFILE_BUILD fill:#ffebee,stroke:#c62828,stroke-width:2px
```

Sources: [package.json:1-32](), [Dockerfile:1-57](), [.env:1-11]()

## Development Scripts and Commands

The application provides several npm scripts for development workflow:

**Core Development Commands**

```mermaid
graph LR
    subgraph "Development Commands"
        NPM_DEV["npm run dev"]
        NPM_BUILD["npm run build"]
        NPM_GENERATE["npm run generate"]
        NPM_PREVIEW["npm run preview"]
        NPM_POSTINSTALL["npm run postinstall"]
    end
    
    subgraph "Underlying Processes"
        NUXT_DEV["nuxt dev --host 0.0.0.0"]
        NUXT_BUILD_CMD["nuxt build"]
        NUXT_GENERATE_CMD["nuxt generate"]
        NUXT_PREVIEW_CMD["nuxt preview"]
        NUXT_PREPARE["nuxt prepare"]
    end
    
    subgraph "Database Operations"
        PRISMA_GEN["prisma generate"]
        PRISMA_MIGRATE["prisma migrate"]
        PRISMA_STUDIO["prisma studio"]
    end
    
    NPM_DEV --> NUXT_DEV
    NPM_BUILD --> NUXT_BUILD_CMD
    NPM_GENERATE --> NUXT_GENERATE_CMD
    NPM_PREVIEW --> NUXT_PREVIEW_CMD
    NPM_POSTINSTALL --> NUXT_PREPARE
    
    NUXT_BUILD_CMD --> PRISMA_GEN
    NUXT_DEV --> PRISMA_GEN
```

| Command | Purpose | Port/Output |
|---------|---------|-------------|
| `npm run dev` | Start development server with hot reload | localhost:3000 (--host 0.0.0.0) |
| `npm run build` | Build production application | `.output/` directory |
| `npm run generate` | Generate static site | Static files |
| `npm run preview` | Preview production build | Preview server |
| `npm run postinstall` | Prepare Nuxt environment | Nuxt preparation |

Sources: [package.json:7-12]()

## Multi-Database Architecture

The Cashbook application supports multiple database providers through a branch-based architecture:

**Database Branch Structure**

```mermaid
graph TB
    subgraph "Repository Branches"
        MAIN_BRANCH["main (PostgreSQL)"]
        MYSQL_BRANCH["main-mysql"]
        SQLITE_BRANCH["main-sqlite"]
        SQLSERVER_BRANCH["main-sqlserver"]
        PGSQL_BRANCH["main-pgsql"]
    end
    
    subgraph "Docker Images"
        LATEST_IMAGE["dingdangdog/cashbook:latest"]
        MYSQL_IMAGE["dingdangdog/cashbook:latest-mysql"]
        SQLITE_IMAGE["dingdangdog/cashbook:latest-sqlite"]
        SQLSERVER_IMAGE["dingdangdog/cashbook:latest-sqlserver"]
        PGSQL_IMAGE["dingdangdog/cashbook:latest-pgsql"]
    end
    
    subgraph "Database Connections"
        POSTGRESQL_DB["PostgreSQL Database"]
        MYSQL_DB["MySQL Database"]
        SQLITE_DB["SQLite Database"]
        SQLSERVER_DB["SQL Server Database"]
    end
    
    MAIN_BRANCH --> LATEST_IMAGE
    MYSQL_BRANCH --> MYSQL_IMAGE
    SQLITE_BRANCH --> SQLITE_IMAGE
    SQLSERVER_BRANCH --> SQLSERVER_IMAGE
    PGSQL_BRANCH --> PGSQL_IMAGE
    
    LATEST_IMAGE --> POSTGRESQL_DB
    MYSQL_IMAGE --> MYSQL_DB
    SQLITE_IMAGE --> SQLITE_DB
    SQLSERVER_IMAGE --> SQLSERVER_DB
    PGSQL_IMAGE --> POSTGRESQL_DB
    
    style MAIN_BRANCH fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style LATEST_IMAGE fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style POSTGRESQL_DB fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

Sources: [README.md:45-51]()

## Docker Build System

The application uses a multi-stage Docker build process optimized for production deployment:

**Docker Build Architecture**

```mermaid
graph TB
    subgraph "Builder Stage"
        BUILDER_BASE["FROM node:20-alpine3.21"]
        COPY_PACKAGE["COPY package*.json"]
        NPM_INSTALL_BUILD["npm install"]
        COPY_SOURCE["COPY . ."]
        PRISMA_GENERATE_BUILD["npx prisma generate"]
        NPM_BUILD_STAGE["npm run build"]
    end
    
    subgraph "Runner Stage"
        RUNNER_BASE["FROM node:20-alpine3.21"]
        COPY_OUTPUT["COPY --from=builder /app/.output/"]
        COPY_MODULES["COPY --from=builder /app/.output/server/node_modules/"]
        COPY_PRISMA["COPY --from=builder /app/.output/server/node_modules/.prisma/"]
        COPY_SCHEMA["COPY ./prisma/"]
        COPY_ENTRYPOINT["COPY ./docker/entrypoint.sh"]
        INSTALL_PRISMA_CLI["npm install -g prisma@6.2.1"]
    end
    
    subgraph "Environment Variables"
        DATABASE_URL_ENV["DATABASE_URL"]
        NUXT_APP_VERSION_ENV["NUXT_APP_VERSION=4.2.0"]
        NUXT_DATA_PATH_ENV["NUXT_DATA_PATH=/app/data"]
        NUXT_AUTH_SECRET_ENV["NUXT_AUTH_SECRET"]
        NUXT_ADMIN_USERNAME_ENV["NUXT_ADMIN_USERNAME"]
        NUXT_ADMIN_PASSWORD_ENV["NUXT_ADMIN_PASSWORD"]
        PORT_ENV["PORT=9090"]
    end
    
    subgraph "Runtime Configuration"
        VOLUME_DATA["VOLUME /app/data/"]
        EXPOSE_PORT["EXPOSE 9090"]
        ENTRYPOINT_EXEC["ENTRYPOINT /app/entrypoint.sh"]
    end
    
    BUILDER_BASE --> COPY_PACKAGE
    COPY_PACKAGE --> NPM_INSTALL_BUILD
    NPM_INSTALL_BUILD --> COPY_SOURCE
    COPY_SOURCE --> PRISMA_GENERATE_BUILD
    PRISMA_GENERATE_BUILD --> NPM_BUILD_STAGE
    
    RUNNER_BASE --> COPY_OUTPUT
    COPY_OUTPUT --> COPY_MODULES
    COPY_MODULES --> COPY_PRISMA
    COPY_PRISMA --> COPY_SCHEMA
    COPY_SCHEMA --> COPY_ENTRYPOINT
    COPY_ENTRYPOINT --> INSTALL_PRISMA_CLI
    
    NPM_BUILD_STAGE --> COPY_OUTPUT
    
    INSTALL_PRISMA_CLI --> DATABASE_URL_ENV
    DATABASE_URL_ENV --> VOLUME_DATA
    VOLUME_DATA --> EXPOSE_PORT
    EXPOSE_PORT --> ENTRYPOINT_EXEC
    
    style BUILDER_BASE fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style RUNNER_BASE fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style DATABASE_URL_ENV fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

**Environment Variables Configuration**

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `DATABASE_URL` | `postgresql://postgres:123456@localhost:5432/cashbook?schema=public` | Database connection string |
| `NUXT_APP_VERSION` | `4.2.0` | Application version identifier |
| `NUXT_DATA_PATH` | `/app/data` | Data storage path for uploads |
| `NUXT_AUTH_SECRET` | `auth123` | JWT token encryption secret |
| `NUXT_ADMIN_USERNAME` | `admin` | Admin interface username |
| `NUXT_ADMIN_PASSWORD` | (encrypted hash) | Admin interface password hash |
| `PORT` | `9090` | Application server port |

Sources: [Dockerfile:1-57](), [docker/docker-compose.yaml:12-18]()

## CI/CD Pipeline Architecture

The project implements automated build and deployment through GitHub Actions with support for multiple database variants:

**GitHub Actions Workflow Structure**

```mermaid
graph TB
    subgraph "Trigger Events"
        TAG_PUSH["push: tags: v*.*.*"]
    end
    
    subgraph "Parallel Workflows"
        MAIN_WORKFLOW["release-docker.yaml"]
        MYSQL_WORKFLOW["release-mysql-docker.yaml"]
        PGSQL_WORKFLOW["release-pgsql-docker.yaml"]
        SQLITE_WORKFLOW["release-sqlite-docker.yaml"]
        SQLSERVER_WORKFLOW["release-sqlserver-docker.yaml"]
    end
    
    subgraph "Build Process"
        CHECKOUT_CODE["Checkout code"]
        GET_VERSION["Get version from tag"]
        DOCKER_LOGIN["Log in to Docker Hub"]
        SETUP_BUILDX["Set up Docker Buildx"]
        BUILD_PUSH["Build and push multi-platform"]
        CLEANUP["Clean up Docker images"]
    end
    
    subgraph "Docker Images Output"
        MAIN_IMAGES["latest, {VERSION}"]
        MYSQL_IMAGES["latest-mysql, {VERSION}-mysql"]
        PGSQL_IMAGES["latest-pgsql, {VERSION}-pgsql"]
        SQLITE_IMAGES["latest-sqlite, {VERSION}-sqlite"]
        SQLSERVER_IMAGES["latest-sqlserver, {VERSION}-sqlserver"]
    end
    
    TAG_PUSH --> MAIN_WORKFLOW
    TAG_PUSH --> MYSQL_WORKFLOW
    TAG_PUSH --> PGSQL_WORKFLOW
    TAG_PUSH --> SQLITE_WORKFLOW
    TAG_PUSH --> SQLSERVER_WORKFLOW
    
    MAIN_WORKFLOW --> CHECKOUT_CODE
    CHECKOUT_CODE --> GET_VERSION
    GET_VERSION --> DOCKER_LOGIN
    DOCKER_LOGIN --> SETUP_BUILDX
    SETUP_BUILDX --> BUILD_PUSH
    BUILD_PUSH --> CLEANUP
    
    BUILD_PUSH --> MAIN_IMAGES
    MYSQL_WORKFLOW --> MYSQL_IMAGES
    PGSQL_WORKFLOW --> PGSQL_IMAGES
    SQLITE_WORKFLOW --> SQLITE_IMAGES
    SQLSERVER_WORKFLOW --> SQLSERVER_IMAGES
    
    style TAG_PUSH fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style BUILD_PUSH fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style MAIN_IMAGES fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

**Multi-Platform Build Configuration**

The CI/CD system builds for multiple architectures simultaneously:

| Platform | Architecture | Workflow Command |
|----------|--------------|------------------|
| Linux AMD64 | x86_64 | `--platform linux/amd64,linux/arm64` |
| Linux ARM64 | aarch64 | `--platform linux/amd64,linux/arm64` |

**Version Management**

```bash
# Version extraction from Git tags
VERSION=$(git describe --tags --always --match 'v*' | sed -n 's|^v\([0-9]*\.[0-9]*\.[0-9]*\)\(-.*\)\{0,1\}|\1|p')
```

Sources: [.github/workflows/release-docker.yaml:1-44](), [.github/workflows/release-mysql-docker.yaml:1-47](), [.github/workflows/release-pgsql-docker.yaml:1-47](), [.github/workflows/release-sqlite-docker.yaml:1-47](), [.github/workflows/release-sqlserver-docker.yaml:1-47]()

## Development Environment Configuration

The development environment uses environment variables for configuration management:

**Local Development Configuration**

```mermaid
graph LR
    subgraph "Environment Files"
        ENV_FILE[".env"]
        ENV_EXAMPLE[".env.example"]
    end
    
    subgraph "Configuration Categories"
        NODE_ENV_CONFIG["NODE_ENV=development"]
        DATABASE_CONFIG["Database Configuration"]
        APP_CONFIG["Application Configuration"]
        AUTH_CONFIG["Authentication Configuration"]
        ADMIN_CONFIG["Admin Configuration"]
    end
    
    subgraph "Database Settings"
        DB_PROVIDER["DATEBASE_PROVIDER=postgresql"]
        DB_URL["DATABASE_URL"]
    end
    
    subgraph "Application Settings"
        APP_VERSION["NUXT_APP_VERSION=4.1.7"]
        DATA_PATH["NUXT_DATA_PATH"]
    end
    
    subgraph "Security Settings"
        AUTH_SECRET["NUXT_AUTH_SECRET=auth123"]
        ADMIN_USERNAME["NUXT_ADMIN_USERNAME=admin"]
        ADMIN_PASSWORD["NUXT_ADMIN_PASSWORD (hashed)"]
    end
    
    ENV_FILE --> NODE_ENV_CONFIG
    NODE_ENV_CONFIG --> DATABASE_CONFIG
    DATABASE_CONFIG --> DB_PROVIDER
    DATABASE_CONFIG --> DB_URL
    
    NODE_ENV_CONFIG --> APP_CONFIG
    APP_CONFIG --> APP_VERSION
    APP_CONFIG --> DATA_PATH
    
    NODE_ENV_CONFIG --> AUTH_CONFIG
    AUTH_CONFIG --> AUTH_SECRET
    
    NODE_ENV_CONFIG --> ADMIN_CONFIG
    ADMIN_CONFIG --> ADMIN_USERNAME
    ADMIN_CONFIG --> ADMIN_PASSWORD
    
    style ENV_FILE fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style DATABASE_CONFIG fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style AUTH_CONFIG fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

**Environment Variable Mapping**

| Local Development | Production Container | Purpose |
|-------------------|---------------------|---------|
| `NODE_ENV=development` | `production` | Runtime environment |
| `DATABASE_URL` (local) | `DATABASE_URL` (container) | Database connection |
| `NUXT_DATA_PATH` (local path) | `/app/data` | File storage location |
| Development auth secrets | Production auth secrets | Security configuration |

Sources: [.env:1-11]()

## Progressive Web App (PWA) Configuration

The application includes PWA capabilities through manifest configuration:

**PWA Manifest Structure**

```json
{
  "name": "Cashbook",
  "short_name": "Cashbook", 
  "description": "Cashbook, 快速记账!",
  "start_url": ".",
  "display": "standalone",
  "background_color": "#ffffff"
}
```

The PWA configuration includes multiple icon sizes for different device contexts, supporting both standard and maskable icon formats at 192x192 and 512x512 resolutions.

Sources: [public/manifest.json:1-35]()

## Development Workflow Integration

The development system integrates multiple tools and processes for efficient development:

**Integration Points**

```mermaid
graph TB
    subgraph "Code Management"
        GIT_REPO["Git Repository"]
        BRANCH_STRATEGY["Multi-branch Strategy"]
        TAG_VERSIONING["Semantic Versioning Tags"]
    end
    
    subgraph "Local Development"
        LOCAL_ENV["Local Environment"]
        HOT_RELOAD_DEV["Hot Reload Development"]
        PRISMA_STUDIO_ACCESS["Prisma Studio Access"]
    end
    
    subgraph "Database Development"
        SCHEMA_CHANGES["Schema Changes"]
        MIGRATION_GENERATION["Migration Generation"]
        DATABASE_SEEDING["Database Seeding"]
    end
    
    subgraph "Build Verification"
        LOCAL_BUILD["Local Build Testing"]
        DOCKER_BUILD_TEST["Docker Build Testing"]
        MULTI_PLATFORM_VERIFY["Multi-platform Verification"]
    end
    
    subgraph "Deployment Pipeline"
        CI_TRIGGERS["CI/CD Triggers"]
        AUTOMATED_TESTING["Automated Testing"]
        IMAGE_PUBLISHING["Image Publishing"]
    end
    
    GIT_REPO --> BRANCH_STRATEGY
    BRANCH_STRATEGY --> TAG_VERSIONING
    
    LOCAL_ENV --> HOT_RELOAD_DEV
    LOCAL_ENV --> PRISMA_STUDIO_ACCESS
    
    SCHEMA_CHANGES --> MIGRATION_GENERATION
    MIGRATION_GENERATION --> DATABASE_SEEDING
    
    LOCAL_BUILD --> DOCKER_BUILD_TEST
    DOCKER_BUILD_TEST --> MULTI_PLATFORM_VERIFY
    
    TAG_VERSIONING --> CI_TRIGGERS
    CI_TRIGGERS --> AUTOMATED_TESTING
    AUTOMATED_TESTING --> IMAGE_PUBLISHING
    
    style GIT_REPO fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style LOCAL_ENV fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style CI_TRIGGERS fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

This integrated workflow supports continuous development while maintaining production stability across multiple database variants and deployment architectures.

Sources: [package.json:1-32](), [Dockerfile:1-57](), [.github/workflows/release-docker.yaml:1-44]()

---

