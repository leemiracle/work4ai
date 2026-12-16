<!-- source: DeepWiki mcp.deepwiki.com · repo fleetbase/fleetbase · page 3 Development Environment · fetched 2026-11-17 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [scripts/docker-install.sh](scripts/docker-install.sh)

</details>



This page provides an overview of the local development environment for Fleetbase, including prerequisites, setup procedures, and the architecture of the development stack. For detailed information on specific aspects, see [Docker Configuration](#3.1), [Configuration Management](#3.2), [Local Installation](#3.3), and [Development Tools and Build System](#3.4).

## Purpose and Scope

This document covers the complete local development environment setup for Fleetbase, including:

- System prerequisites and tooling requirements
- Docker Compose service architecture
- Environment configuration structure
- Development vs production setup differences
- Port mappings and service access points

This page focuses on the **initial setup and architecture** of the development environment. For deployment to staging or production environments, see [Deployment](#7).

Sources: [README.md:98-124](), [scripts/docker-install.sh:1-170]()

---

## Prerequisites

Fleetbase requires the following tools to be installed on your development machine:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| **Docker** | Latest stable | Container runtime for all services |
| **Docker Compose** | v2 | Multi-container orchestration |
| **Node.js** | v14+ | Frontend console build system |
| **Git** | Any | Version control |
| **OpenSSL** | Any | Application key generation |

### Backend Dependencies

The core API is built with PHP 8.2 and runs on the FrankenPHP server as specified in the Docker configuration [docker/Dockerfile:3-26](). It requires several extensions for logistics operations, including GEOS for spatial geometry [docker/Dockerfile:28-50]().

### Frontend Dependencies

The console application requires Node.js for its build system. The development environment globally installs `pnpm` and `ember-cli` to manage frontend builds [docker/Dockerfile:58]().

Sources: [README.md:102-105](), [docker/Dockerfile:3-58](), [scripts/docker-install.sh:48-61]()

---

## Quick Start

The fastest way to get Fleetbase running locally is via the Fleetbase CLI or the provided installation script:

```bash
git clone git@github.com:fleetbase/fleetbase.git
cd fleetbase && ./scripts/docker-install.sh
```

The script will prompt for:
1. **Host binding** (default: `localhost`) [scripts/docker-install.sh:87-88]()
2. **Environment type** (development or production) [scripts/docker-install.sh:91-98]()
3. **Database Configuration** (Internal Docker MySQL or External) [scripts/docker-install.sh:130-135]()

After installation completes, access:
- **Console**: `http://localhost:4200`
- **API**: `http://localhost:8000`

Sources: [README.md:107-124](), [scripts/docker-install.sh:80-158]()

---

## Docker Compose Service Architecture

The development environment consists of multiple interconnected services orchestrated via Docker Compose. The following diagram illustrates the service dependencies and port mappings:

```mermaid
graph TB
    subgraph "Frontend Services"
        Console["console<br/>Port 4200<br/>Ember.js App"]
        HTTPD["httpd<br/>Port 8000<br/>Nginx/Caddy Proxy"]
    end
    
    subgraph "Backend Services"
        App["application<br/>FrankenPHP/Octane<br/>Internal: 8000"]
        Scheduler["scheduler<br/>go-crond<br/>No exposed port"]
        Queue["queue<br/>php artisan queue:work<br/>No exposed port"]
    end
    
    subgraph "Infrastructure Services"
        Redis["cache<br/>Redis 4-alpine"]
        MySQL["database<br/>Port 3306<br/>MySQL 8.0"]
        Socket["socket<br/>Port 38000<br/>SocketCluster v17.4.0"]
    end
    
    Console -->|API Requests| HTTPD
    Console -->|WebSocket| Socket
    HTTPD -->|Proxy| App
    
    App -->|Queue Jobs| Redis
    App -->|Persistent Data| MySQL
    App -->|Cache| Redis
    
    Queue -->|Read Jobs| Redis
    Queue -->|Write Results| MySQL
    
    Scheduler -->|Scheduled Tasks| MySQL
    
    Socket -->|Pub/Sub| Redis
```

Sources: [docker-compose.yml:1-119]()

### Service Details

| Service | Image / Build Context | Purpose |
|---------|-----------------------|---------|
| **console** | `./console` | Frontend Ember.js application [docker-compose.yml:76-85]() |
| **httpd** | `./docker/httpd` | Reverse proxy for the API [docker-compose.yml:112-119]() |
| **application** | `fleetbase-api:latest` | Main Laravel API running on FrankenPHP [docker-compose.yml:87-110]() |
| **scheduler** | `fleetbase-api:latest` | Cron runner for Laravel scheduled tasks [docker-compose.yml:41-54]() |
| **queue** | `fleetbase-api:latest` | Background job processor [docker-compose.yml:56-74]() |
| **cache** | `redis:4-alpine` | Cache and queue driver [docker-compose.yml:2-9]() |
| **database** | `mysql:8.0-oracle` | Primary SQL database [docker-compose.yml:11-26]() |
| **socket** | `socketcluster/socketcluster` | Real-time communication server [docker-compose.yml:28-39]() |

Sources: [docker-compose.yml:1-119]()

---

## Development Architecture: Code Entity Mapping

The following diagram maps the Docker services to their corresponding code entry points and configuration files:

```mermaid
graph TB
    subgraph "Console Service"
        ConsoleApp["console/app/"]
        FleetbaseConfig["console/fleetbase.config.json"]
    end
    
    subgraph "Application Service"
        OctaneCmd["php artisan octane:frankenphp<br/>--watch"]
        Caddyfile["/fleetbase/Caddyfile"]
        LaravelApp["/fleetbase/api"]
        EnvFile["api/.env"]
        DeployScript["api/deploy.sh"]
    end
    
    subgraph "Scheduler Service"
        CrondCmd["go-crond --verbose<br/>root:./crontab"]
        CrontabFile["docker/crontab"]
    end
    
    subgraph "Queue Service"
        QueueCmd["php artisan queue:work"]
    end
    
    subgraph "Configuration Files"
        DockerCompose["docker-compose.yml"]
        DockerOverride["docker-compose.override.yml"]
        InstallScript["scripts/docker-install.sh"]
    end
    
    InstallScript -->|"Generates secrets"| DockerOverride
    InstallScript -->|"Configures"| FleetbaseConfig
    
    DockerCompose -->|"Starts"| OctaneCmd
    DockerCompose -->|"Starts"| CrondCmd
    DockerCompose -->|"Starts"| QueueCmd
    
    OctaneCmd --> Caddyfile
    OctaneCmd --> LaravelApp
    LaravelApp --> EnvFile
    LaravelApp --> DeployScript
    
    CrondCmd --> CrontabFile
```

Sources: [docker/Dockerfile:134-172](), [docker-compose.yml:87-110](), [scripts/docker-install.sh:28-36]()

### Key Configuration Files

| File Path | Service | Purpose |
|-----------|---------|---------|
| `console/fleetbase.config.json` | console | Runtime API and WebSocket configuration [docker-compose.yml:85]() |
| `api/.env` | application | Laravel environment variables [docker-compose.yml:90]() |
| `docker-compose.override.yml` | all | Local environment customizations [docker-compose.override.yml.example:1-25]() |
| `docker/crontab` | scheduler | Scheduled task definitions [docker/Dockerfile:135]() |
| `api/deploy.sh` | application | Post-deployment migration and setup script [docker/Dockerfile:131]() |

Sources: [docker-compose.yml:85-90](), [docker/Dockerfile:131-135](), [docker-compose.override.yml.example:1-25]()

---

## Environment Configuration Flow

The installation script `docker-install.sh` orchestrates the configuration of both frontend and backend services by generating secrets and setting environment variables:

```mermaid
sequenceDiagram
    participant Script as docker-install.sh
    participant Override as docker-compose.override.yml
    participant App as application container
    
    Script->>Script: Prompt for HOST and ENVIRONMENT
    Script->>Script: gen_secret() for DB and App Keys
    
    Script->>Override: Write database credentials
    Script->>Override: Set CONSOLE_HOST and APP_DEBUG
    
    Script->>App: docker compose up -d
    Script->>App: Wait for Database Healthcheck
    Script->>App: Execute api/deploy.sh
```

Sources: [scripts/docker-install.sh:28-158]()

### Generated Configuration

The `docker-install.sh` script generates secure credentials for the internal database and application keys [scripts/docker-install.sh:152-158](). It also allows overriding service settings via `docker-compose.override.yml` for things like `SOCKETCLUSTER_OPTIONS` to handle CORS in development [docker-compose.override.yml.example:19-25]().

---

## Development vs Production Mode

The `docker/Dockerfile` provides specific stages for development that include features like file watching:

| Aspect | Development (`app-dev`) | Production (`app`) |
|--------|-----------------------|-------------------|
| **Entrypoint** | `docker-php-entrypoint` [docker/Dockerfile:160]() | `/sbin/ssm-parent` [docker/Dockerfile:170]() |
| **Command** | `php artisan octane:frankenphp --watch` [docker/Dockerfile:161]() | `php artisan octane:frankenphp` [docker/Dockerfile:171]() |
| **Hot Reload** | Enabled via `--watch` | Disabled |
| **Config Source** | Local `.env` and environment vars | AWS SSM (via `ssm-parent`) |

Sources: [docker/Dockerfile:158-172]()

---

## PHP Extension: GEOS Compilation

The development environment includes a custom compilation of the `php-geos` extension, which is critical for spatial logistics operations [docker/Dockerfile:28-50](). This is compiled from source within the Docker build process to ensure compatibility with the PHP 8.2 base image.

Sources: [docker/Dockerfile:28-50]()

---

## Next Steps

For detailed information on specific aspects of the development environment:

- **[Docker Configuration](#3.1)**: Deep dive into docker-compose.yml and multi-stage Dockerfile builds
- **[Configuration Management](#3.2)**: Environment variables and runtime configuration system
- **[Local Installation](#3.3)**: Step-by-step guide to installing Fleetbase locally
- **[Development Tools and Build System](#3.4)**: Ember CLI build process and development tooling

For deployment to production environments, see [Deployment](#7).

---

