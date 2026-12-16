<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page One-Click Local Installation · fetched 2026-11-19 -->

# One-Click Local Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [cli.go](cli.go)
- [docker-compose.prod.yml](docker-compose.prod.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile.backend](docker/Dockerfile.backend)
- [install.sh](install.sh)
- [logger/config.go](logger/config.go)
- [logger/logger.go](logger/logger.go)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)

</details>



## Purpose and Scope

This document specifies the implementation of the one-click local installation mechanism for NOFX using `start.sh` and `install.sh`. It covers dependency validation, automated environment bootstrapping, cryptographic key generation (`JWT_SECRET`, `DATA_ENCRYPTION_KEY`, `RSA_PRIVATE_KEY`), directory permission hardening, and Docker Compose orchestration (`docker-compose.yml`, `docker-compose.prod.yml`) on Linux and macOS hosts.

---

## Prerequisites & System Requirements

### Required Software & Binaries

| Requirement | Minimum Version | Code/Binary Reference | Purpose |
|-------------|----------------|------------------------|---------|
| **Docker** | 20.10+ | `check_docker()` [start.sh:57-65]() | Container runtime engine daemon |
| **Docker Compose** | 2.0+ or 1.29+ | `detect_compose_cmd()` [start.sh:42-52]() | Multi-container service orchestration |
| **OpenSSL** | 1.1+ | `check_encryption()` [start.sh:129-171]() | Cryptographic key generation |
| **curl** | Any recent | `install.sh` [install.sh:7-10]() | Remote script retrieval |
| **Bash** | 4.0+ | `start.sh` [start.sh:1-1]() | Shell execution environment |

### Supported Operating Systems & Resources

- **Linux**: Ubuntu 18.04+, Debian 10+, CentOS 8+, Fedora 32+ (uses standard GNU `sed`)
- **macOS**: 10.15+ (Catalina or newer) (uses BSD `sed` in-place handling via `set_env_var()`) [start.sh:112-114]()
- **Hardware Resources**: Minimum 2 GB RAM, 2 CPU cores, 5 GB free disk space.

Sources: [start.sh:42-65](), [start.sh:112-114](), [start.sh:129-171](), [install.sh:7-10]()

---

## Installation & Execution Scripts

The repository provides two primary entry points for deployment:
1. **`start.sh`**: Local management wrapper script used when cloning the repository directly.
2. **`install.sh`**: Remote one-line installer that downloads production compose specifications (`docker-compose.prod.yml`) and initializes local `.env` variables.

### Local Execution via `start.sh`

```bash
chmod +x start.sh
./start.sh start
```

### Automated Setup Flow Implementation

The installation script executes a deterministic validation and bootstrap pipeline:
1. **Docker Engine Check**: `check_docker()` verifies the Docker daemon is responsive and resolves the compose command (`docker compose` or `docker-compose`) [start.sh:42-65]().
2. **Environment File Bootstrapping**: `check_env()` inspects for an existing `.env` file; if absent, it clones `.env.example` [start.sh:70-77]().
3. **Cryptographic Key Generation**: `check_encryption()` evaluates `JWT_SECRET`, `DATA_ENCRYPTION_KEY`, and `RSA_PRIVATE_KEY`. If unconfigured or containing placeholder values, it invokes `openssl rand -base64 32` and `openssl genrsa 2048` [start.sh:129-171]().
4. **Data Directory Preparation**: `check_database()` creates the `data/` persistence directory with `700` permission mode [start.sh:195-203]().
5. **Container Orchestration**: Invokes `$COMPOSE_CMD up -d` to spin up backend (`nofx`) and frontend (`nofx-frontend`) services [start.sh:213-237]().

---

## Installation Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Script as "start.sh"
    participant Env as ".env"
    participant Docker as "DockerEngine"

    User->>Script: "./start.sh start"
    Script->>Script: "check_docker()"
    Note right of Script: Resolves COMPOSE_CMD
    
    Script->>Script: "check_env()"
    alt ".env missing"
        Script->>Env: "cp .env.example .env"
    end

    Script->>Script: "check_encryption()"
    alt "Keys missing or placeholder"
        Script->>Script: "openssl rand -base64 32"
        Script->>Env: "set_env_var JWT_SECRET"
        Script->>Env: "set_env_var DATA_ENCRYPTION_KEY"
        Script->>Script: "openssl genrsa 2048"
        Script->>Env: "set_env_var RSA_PRIVATE_KEY"
    end

    Script->>Script: "check_database()"
    Script->>Docker: "install -m 700 -d data"
    
    Script->>Docker: "$COMPOSE_CMD up -d"
    Docker-->>User: "Services running on NOFX_FRONTEND_PORT and NOFX_BACKEND_PORT"
```

Sources: [start.sh:42-65](), [start.sh:70-77](), [start.sh:129-171](), [start.sh:195-203](), [start.sh:213-237]()

---

## Running System Architecture

```mermaid
graph TB
    subgraph "Host_System"
        FS_DATA["./data/ (Volume)"]
        FS_ENV[".env (Config)"]
    end
    
    subgraph "Docker_Network: nofx-network"
        direction TB
        FE["Container: nofx-frontend"]
        BE["Container: nofx-trading"]
    end

    User((UserBrowser)) -->|":3000 (NOFX_FRONTEND_PORT)"| FE
    FE -->|Proxy /api| BE
    BE -->|Mounts /app/data| FS_DATA
    BE -->|Mounts /app/.env| FS_ENV
    
    subgraph "Backend_Entity: nofx-trading"
        API["API Server (:8080)"]
        Health["/api/health"]
    end
    
    BE --- API
    BE --- Health
```

Sources: [docker-compose.yml:1-59](), [start.sh:176-190]()

---

## Verification & Health Checking

### 1. Container Health Status
The backend service (`nofx-trading`) defines an internal container health check executing a `wget` probe against `http://localhost:8080/api/health` every 30 seconds [docker-compose.yml:30-35]().

### 2. Port Binding Validation
Port mappings are resolved from environment variables:
- **Frontend Port**: `NOFX_FRONTEND_PORT` (default `3000`) mapped to container port `80` [docker-compose.yml:45-45]().
- **Backend Port**: `NOFX_BACKEND_PORT` (default `8080`) mapped to container port `8080` [docker-compose.yml:11-11]().

### 3. Cryptographic Verification
Ensure keys are securely populated in `.env` [start.sh:129-171]():
- `JWT_SECRET`: Used by Gin middleware for session verification [.env.example:23-23]().
- `DATA_ENCRYPTION_KEY`: Used for AES-256 field-level encryption of exchange API keys in SQLite/PostgreSQL [.env.example:32-32]().
- `RSA_PRIVATE_KEY`: Used for end-to-end payload decryption from the browser client [.env.example:38-38]().

Sources: [docker-compose.yml:11-35](), [docker-compose.yml:45-45](), [start.sh:129-171](), [.env.example:21-38]()

---

## Management Commands Reference

The `start.sh` script exposes operational subcommands wrapping Docker Compose:

| Command | Action Performed | Implementation Source |
|---------|------------------|----------------------|
| `./start.sh start` | Starts all services in background | `$COMPOSE_CMD up -d` [start.sh:213]() |
| `./start.sh stop` | Gracefully stops containers | `$COMPOSE_CMD down` [start.sh:239]() |
| `./start.sh restart` | Restarts container cluster | `stop` followed by `start` [start.sh:246]() |
| `./start.sh logs` | Tails container logs | `$COMPOSE_CMD logs -f` [start.sh:253]() |
| `./start.sh status` | Inspects container health | `docker ps` & health probes [start.sh:260]() |
| `./start.sh update` | Pulls latest registry images | `$COMPOSE_CMD pull` [start.sh:290]() |

Sources: [start.sh:213-290]()

---

## Data Persistence & Security Hardening

- **Database Storage**: SQLite database persists at `./data/data.db`, bind-mounted into `/app/data` inside the backend container [docker-compose.yml:21-21]().
- **File Permissions**: `check_encryption()` sets `.env` file permissions to `600` (Owner read/write only) [start.sh:170-170]().
- **Environment Bind-Mount**: `.env` is explicitly mounted into the container to allow beginner onboarding flows to persist agent wallets back to the host filesystem [docker-compose.yml:15-20]().
- **Timezone Synchronization**: Container timezones are synchronized with the host via `/etc/localtime:ro` and the `TZ` environment variable [docker-compose.yml:22-26]().

Sources: [docker-compose.yml:15-26](), [start.sh:170-170]()

---

