<!-- source: DeepWiki mcp.deepwiki.com · repo decolua/9router · page 12 Deployment · fetched 2026-11-22 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.npmignore](.npmignore)
- [.nvmrc](.nvmrc)
- [DOCKER.md](DOCKER.md)
- [Dockerfile](Dockerfile)
- [cli/README.md](cli/README.md)
- [src/app/api/usage/stream/route.js](src/app/api/usage/stream/route.js)
- [tests/unit/provider-pricing-claude-fable.test.js](tests/unit/provider-pricing-claude-fable.test.js)

</details>



## Purpose and Scope

This document provides a high-level overview of deployment strategies and considerations for the 9Router system. It covers the deployment architecture, environment configuration, and available deployment targets. 9Router is designed to be flexible, supporting local execution via Node.js, containerized environments, and serverless edge deployments.

For detailed instructions on specific deployment scenarios, refer to the child pages:
- [Local Deployment](#12.1) — Instructions for running 9Router locally via npm, the CLI, or from source; `custom-server.js` and app initialization.
- [Docker Deployment](#12.2) — Docker setup, volume management, container configuration, and the `docker-publish` GitHub Actions workflow.
- [Environment Variables](#12.3) — Complete reference of environment variables and their effects (ports, `INITIAL_PASSWORD`, data dir, tracing mode, proxies).

---

## Deployment Architecture

9Router is a Next.js application that functions as a smart proxy and management dashboard. It bridges local tools to a variety of AI providers through a unified OpenAI-compatible interface. The system uses a standalone build mode for efficient production distribution, where `custom-server.js` acts as the entry point to handle real-IP preservation and request forwarding [Dockerfile:74-75]().

### Logic to Code Mapping

The following diagram associates system components with their corresponding code entities to assist in navigation.

```mermaid
graph TB
    subgraph "Request Ingress"
        V1[""/v1 API Endpoint""]
        Dashboard["Dashboard UI<br/>src/app/(dashboard)"]
        CLI_App["CLI Terminal App<br/>cli/cli.js"]
    end

    subgraph "Core Routing & Logic"
        Standalone["Standalone Server<br/>.next/standalone"]
        CustomServer["Real-IP Wrapper<br/>custom-server.js"]
        UsageStream["Usage SSE<br/>src/app/api/usage/stream/route.js"]
    end

    subgraph "Persistence Layer"
        DataDir["Data Directory Logic<br/>Dockerfile:70-70"]
        SQLite["SQLite Database<br/>src/lib/db/"]
    end

    subgraph "Background Services"
        MITM["MITM Proxy Server<br/>src/mitm/"]
        BaseExecutor["Provider Executor<br/>open-sse/executors/base.js"]
    end

    V1 --> CustomServer
    CLI_App --> CustomServer
    CustomServer --> Standalone
    Standalone --> DataDir
    DataDir --> SQLite
    
    Dashboard --> UsageStream
    MITM -->|Intercept| Standalone
    Standalone -->|Execute| BaseExecutor
```

Sources: [Dockerfile:70-75](), [src/app/api/usage/stream/route.js:1-5]()

---

## Deployment Targets

9Router supports multiple environments depending on the user's needs for persistence, portability, and accessibility.

### Code Entity to Deployment Environment

This diagram shows how specific code artifacts are utilized across different deployment targets.

```mermaid
graph LR
    subgraph "Build Artifacts"
        Standalone[".next/standalone"]
        MITM_Bundle["src/mitm/"]
        CustomServer["custom-server.js"]
    end

    subgraph "Local / CLI"
        NPM_Pkg["npm install -g 9router<br/>package.json"]
        CLI_App_Entry["cli/cli.js"]
        NPM_Pkg --- CLI_App_Entry
        CLI_App_Entry --- CustomServer
        CustomServer --- Standalone
    end

    subgraph "Docker"
        Entrypoint["/entrypoint.sh<br/>Dockerfile:98-100"]
        Volume["/app/data Volume<br/>Dockerfile:70-70"]
        Entrypoint --- CustomServer
        Volume --- Standalone
        Entrypoint --- MITM_Bundle
        CustomServer --- Standalone
    end
```

Sources: [Dockerfile:70-100](), [cli/README.md:76-81]()

---

## Deployment Options Overview

### 1. Local Deployment (npm/Source)
The recommended way for desktop users is via the `9router` CLI package. It provides a Terminal UI (TUI) for managing the server and configurations directly from the command line [cli/README.md:76-81]().
- **Quick Start:** `npm install -g 9router` followed by `9router` [cli/README.md:43-48]().
- **Interactive Setup:** The CLI uses an arrow-key menu system for initial configuration.
- **From Source:** For development or custom setups, 9Router can be run directly from the source code using `npm run dev` or `npm run start` after building.
- For details, see [Local Deployment](#12.1).

### 2. Docker Deployment
Ideal for servers, NAS devices, or isolated environments. The official image `decolua/9router` supports `amd64` and `arm64` architectures [DOCKER.md:3-3]().
- **Base Image:** `node:22-alpine` [Dockerfile:2-2]().
- **Volume Management:** Mount host directory to `/app/data` to persist settings and the SQLite database [DOCKER.md:13-15]().
- **Runtime Security:** Includes an `entrypoint.sh` to fix permissions on mounted volumes and execute as the `node` user [Dockerfile:98-100]().
- For details, see [Docker Deployment](#12.2).

### 3. Environment Configuration
A complete reference of configuration options, environment variables, and fallback settings is detailed in the dedicated environment configuration guide.
- For details, see [Environment Variables](#12.3).

Sources: [cli/README.md:43-81](), [DOCKER.md:3-15](), [Dockerfile:2-100]()

---

## Runtime Configuration

9Router is configured primarily through environment variables. These control networking, security, and data persistence.

| Variable | Purpose | Default |
|----------|---------|---------|
| `PORT` | Server listening port | `20128` [Dockerfile:67-67]() |
| `HOSTNAME` | Bind address (0.0.0.0 for all interfaces) | `0.0.0.0` [Dockerfile:68-68]() |
| `DATA_DIR` | Location for database and config files | `/app/data` (Docker) [Dockerfile:70-70]() |
| `NEXT_TELEMETRY_DISABLED` | Disable Next.js telemetry collection | `1` [Dockerfile:69-69]() |
| `NODE_ENV` | Runtime environment mode | `production` [Dockerfile:66-66]() |

Sources: [Dockerfile:66-70]()

For a full reference of all supported variables, see [Environment Variables](#12.3).

---

## Data Persistence Strategy

9Router uses a centralized data directory for all stateful information, primarily centered around a SQLite database [DOCKER.md:43-48]().

### Data Layout
- **`db/data.sqlite`**: The primary database for provider connections, model aliases, and system settings [DOCKER.md:43-48]().
- **`db/backups/`**: Automated database backups to prevent data loss [DOCKER.md:43-48]().
- **`certs/`**: Root CA and leaf certificates for the MITM proxy system [DOCKER.md:43-48]().
- **`logs/`**: Runtime logs and request details [DOCKER.md:43-48]().

In Docker, ensure the `/app/data` path is mounted to a persistent host volume to avoid losing configuration when the container is recreated [DOCKER.md:13-15](). The `chown -R node:node /app/data` command in the entrypoint script ensures correct permissions for the `node` user [Dockerfile:98-100]().

Sources: [DOCKER.md:13-48](), [Dockerfile:98-100]()

For details on the internal file structure, see [Environment Variables](#12.3).

---

