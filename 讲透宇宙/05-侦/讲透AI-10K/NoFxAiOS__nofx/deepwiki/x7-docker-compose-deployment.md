<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Docker Compose Deployment · fetched 2026-11-19 -->

# Docker Compose Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/pr-checks-comment.yml](.github/workflows/pr-checks-comment.yml)
- [.github/workflows/pr-docker-check.yml](.github/workflows/pr-docker-check.yml)
- [.github/workflows/pr-docker-compose-healthcheck.yml](.github/workflows/pr-docker-compose-healthcheck.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [cli.go](cli.go)
- [docker-compose.prod.yml](docker-compose.prod.yml)
- [docker-compose.stable.yml](docker-compose.stable.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile.backend](docker/Dockerfile.backend)
- [install-stable.sh](install-stable.sh)
- [install.sh](install.sh)
- [logger/config.go](logger/config.go)
- [logger/logger.go](logger/logger.go)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)

</details>



## Purpose & Scope

This document provides comprehensive technical documentation for deploying NOFX using Docker Compose. Docker Compose serves as the recommended deployment mechanism for local development, self-hosted VPS environments, and production installations that do not utilize cloud-managed platforms.

The deployment establishes a multi-container topology comprising backend and frontend services connected via a dedicated bridge network (`nofx-network`) [docker-compose.yml:1-59](). This structure ensures operational isolation, clear dependency management, and persistent data storage through host-mounted volumes.

Sources: [docker-compose.yml:1-59](), [start.sh:1-65]()

---

## Architecture & Service Topology

The Docker Compose configuration defines two primary services: the Go-based backend (`nofx`) and the Nginx-based frontend (`nofx-frontend`) [docker-compose.yml:1-56](). In production setups, pre-built images from the GitHub Container Registry are utilized [docker-compose.prod.yml:1-53]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"["Natural Language Space: Deployment Environment"]
        User["User Administrator"]
        ManagementScript["Management Script<br/>start.sh / install.sh"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space: Docker Compose & Containers"]
        EnvFile[".env File<br/>.env.example"]
        DataVolume["Host Volume<br/>./data/data.db"]
        
        subgraph "docker-compose.yml"
            BackendService["Service: nofx<br/>docker/Dockerfile.backend"]
            FrontendService["Service: nofx-frontend<br/>docker/Dockerfile.frontend"]
        end

        subgraph "Containers"
            GoApp["Go Backend Server<br/>nofx-trading :8080"]
            NginxServer["Nginx Frontend<br/>nofx-frontend :3000->80"]
        end
    end

    User -->|Executes| ManagementScript
    ManagementScript -->|Reads/Writes| EnvFile
    EnvFile -->|env_file config| GoApp
    DataVolume -->|Mounts /app/data| GoApp
    BackendService -->|Builds| GoApp
    FrontendService -->|Builds| NginxServer
    NginxServer -->|Proxy /api/*| GoApp
```

Sources: [docker-compose.yml:1-56](), [docker-compose.prod.yml:1-53](), [docker/Dockerfile.backend:1-70]()

### Service Specification Table

| Service Name | Container Name | Source / Image | Internal Port | Host Port Mapping | Health Check Endpoint |
|--------------|----------------|----------------|---------------|-------------------|----------------------|
| `nofx` | `nofx-trading` | `./docker/Dockerfile.backend` (or `ghcr.io/.../nofx-backend:latest`) [docker-compose.yml:4-6](), [docker-compose.prod.yml:13]() | `8080` | `${NOFX_BACKEND_PORT:-8080}:8080` [docker-compose.yml:10-11]() | `http://localhost:8080/api/health` [docker-compose.yml:31]() |
| `nofx-frontend` | `nofx-frontend` | `./docker/Dockerfile.frontend` (or `ghcr.io/.../nofx-frontend:latest`) [docker-compose.yml:39-41](), [docker-compose.prod.yml:38]() | `80` | `${NOFX_FRONTEND_PORT:-3000}:80` [docker-compose.yml:44-45]() | `http://127.0.0.1/health` [docker-compose.yml:51]() |

Sources: [docker-compose.yml:1-56](), [docker-compose.prod.yml:1-53]()

---

## Volume & Data Persistence Mapping

To prevent data loss across container lifecycle events, NOFX mounts host directories into the backend container [docker-compose.yml:14-22]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"["Data Persistence Layer"]
        HostData["Host Directory: ./data"]
        HostEnv["Host Configuration: .env"]
        HostTime["Host Timezone: /etc/localtime"]
    end

    subgraph "CodeEntitySpace"["Container Mount Points (nofx-trading)"]
        ContainerData["/app/data<br/>SQLiteDB: data.db & Logs"]
        ContainerEnv["/app/.env<br/>Runtime Env & Wallet Keys"]
        ContainerTime["/etc/localtime<br/>Read-Only TZ Sync"]
    end

    HostData -->|Volume Mount| ContainerData
    HostEnv -->|Bind Mount| ContainerEnv
    HostTime -->|Read-Only Mount| ContainerTime
```

Sources: [docker-compose.yml:14-22](), [logger/logger.go:88-95]()

### Volume Breakdown

- **`.env` Bind Mount**: The host `.env` file is mounted directly into `/app/.env`. This enables onboarding routines (such as `persistBeginnerWalletEnv`) to write generated `CLAW402_WALLET_*` keys back to the host, preventing key regeneration on every container restart [docker-compose.yml:15-20]().
- **`./data` Volume**: Maps the SQLite database (`data.db`) and log files (`nofx_YYYY-MM-DD.log`) to the host [docker-compose.yml:21](), [logger/logger.go:88-95]().
- **Timezone Sync**: `/etc/localtime` is mounted in read-only mode to ensure log timestamps align with the host system timezone [docker-compose.yml:22]().

Sources: [docker-compose.yml:14-22](), [logger/logger.go:88-95]()

---

## Environment Configuration & Key Generation

The application depends on strict environment parameters defined in `.env` (seeded from `.env.example`) [.env.example:1-66](). Management scripts (`start.sh` and `install.sh`) automatically generate missing cryptographic keys using `openssl` [start.sh:129-171](), [install.sh:81-122]().

### Required Cryptographic Keys

1. **`JWT_SECRET`**: 32-byte Base64-encoded string used for signing authentication tokens [start.sh:134-140](), [.env.example:21-23]().
2. **`DATA_ENCRYPTION_KEY`**: 32-byte Base64-encoded AES key used for at-rest encryption of exchange API keys within the database [start.sh:142-148](), [.env.example:29-32]().
3. **`RSA_PRIVATE_KEY`**: 2048-bit RSA private key (PEM format, single-line escaped with `\n`) for end-to-end transport encryption from the browser [start.sh:150-156](), [.env.example:34-38]().

### Configuration Environment Variables Reference

| Variable | Default Value | Description |
|----------|---------------|-------------|
| `NOFX_BACKEND_PORT` | `8080` | Port exposed by the Go API server [docker-compose.yml:11]() |
| `NOFX_FRONTEND_PORT` | `3000` | Port exposed by the Nginx frontend container [docker-compose.yml:45]() |
| `TZ` | `Asia/Shanghai` | Runtime timezone for logging and scheduler [docker-compose.yml:26]() |
| `AI_MAX_TOKENS` | `8000` | Maximum token ceiling for LLM completions [docker-compose.yml:27]() |
| `DB_TYPE` | `sqlite` | Persistence engine selection (`sqlite` or `postgres`) [.env.example:55, 65]() |
| `DB_PATH` | `data/data.db` | File path for SQLite backend storage [.env.example:66]() |
| `TRANSPORT_ENCRYPTION` | `false` | Enables Web Crypto API client-side payload encryption [.env.example:44-49]() |

Sources: [start.sh:129-190](), [.env.example:1-66](), [docker-compose.yml:1-36]()

---

## Networking & Nginx Frontend Container

The frontend container (`nofx-frontend`) runs Nginx to serve static React assets and reverse-proxy API requests to the backend service [docker-compose.yml:37-56]().

- **Bridge Network**: Both `nofx` and `nofx-frontend` reside on `nofx-network` [docker-compose.yml:28-29, 46-47](). Nginx resolves the backend service internally via the container hostname `nofx` or `http://nofx:8080`.
- **Health Checks**: The frontend container runs a health check against `http://127.0.0.1/health` [docker-compose.yml:50-55](), while the backend verifies `http://localhost:8080/api/health` [docker-compose.yml:30-35]().

Sources: [docker-compose.yml:28-56]()

---

## Deployment Workflows

### Manual Management via `start.sh`

The `./start.sh` script validates Docker availability, checks environment files, ensures cryptographic keys are present, and controls container lifecycles [start.sh:42-171, 208-237]().

```bash
# Start Docker Compose services in detached mode
./start.sh start

# Stop running services
./start.sh stop

# Restart services
./start.sh restart

# Stream container logs
./start.sh logs
```

Sources: [start.sh:1-237]()

### One-Click Production Installation

For automated production setup, the `install.sh` script fetches `docker-compose.prod.yml`, initializes the `.env` file, pulls images, and offers an interactive option to clear legacy trading tables (`trader_fills`, `trader_orders`, `trader_positions`) from SQLite before startup [install.sh:1-218]().

Sources: [install.sh:1-218](), [docker-compose.prod.yml:1-53]()

---

Sources: [docker-compose.yml:1-59](), [docker-compose.prod.yml:1-53](), [start.sh:1-237](), [install.sh:1-218](), [.env.example:1-66](), [logger/logger.go:1-120](), [docker/Dockerfile.backend:1-70]()

---

