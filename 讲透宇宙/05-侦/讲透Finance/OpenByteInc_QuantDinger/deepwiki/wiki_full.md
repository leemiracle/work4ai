# Page: QuantDinger Overview

# QuantDinger Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [TRADEMARKS.md](TRADEMARKS.md)
- [VERSION](VERSION)
- [backend_api_python/VERSION](backend_api_python/VERSION)
- [backend_api_python/app/openapi/__init__.py](backend_api_python/app/openapi/__init__.py)
- [backend_api_python/app/routes/settings.py](backend_api_python/app/routes/settings.py)
- [backend_api_python/app/services/settings/branding.py](backend_api_python/app/services/settings/branding.py)
- [backend_api_python/env.example](backend_api_python/env.example)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/agent/AGENT_ENVIRONMENT_DESIGN.md](docs/agent/AGENT_ENVIRONMENT_DESIGN.md)
- [docs/deployment/CLOUD_DEPLOYMENT_CN.md](docs/deployment/CLOUD_DEPLOYMENT_CN.md)
- [docs/deployment/CLOUD_DEPLOYMENT_EN.md](docs/deployment/CLOUD_DEPLOYMENT_EN.md)

</details>



QuantDinger is an **open-source AI Trading OS** designed for independent traders and small teams. It provides a self-hosted, "local-first" environment that integrates market research, strategy development, and live execution into a single unified stack [README.md:6-10]().

The platform allows users to transform trading ideas into Python-based strategies through an AI-assisted workflow, supporting backtesting, paper trading, and live execution across multiple asset classes including cryptocurrencies and traditional equities [README.md:54-69]().

## Design Philosophy

QuantDinger is built on the principles of data sovereignty and transparency. Unlike black-box signal services, QuantDinger keeps market data, strategy source code, and broker credentials under the operator's direct control [README.md:57-59]().

Key architectural tenets include:
*   **Local-First & Self-Hosted**: All core components run in a containerized environment controlled by the user [README.md:57-59]().
*   **Process Isolation**: Starting in v5, long-running trading loops are decoupled from the HTTP API to ensure system stability and performance [README.md:75-78]().
*   **Durable State**: A PostgreSQL-backed state machine manages strategy runtimes, pending orders, and heartbeats [README.md:123-125]().
*   **Multi-Interface Access**: Supports Web, Mobile H5, a Human-facing REST API, and an Agent Gateway for AI agents [README.md:67]().

## System Components

The system operates as a multi-process architecture orchestrated via Docker Compose. While all components share a common backend image, they are assigned distinct roles at runtime [README.md:137-146]().

### Core Service Topology

The following diagram illustrates the relationship between client interfaces, backend workers, and the persistence layer.

**QuantDinger Runtime Topology**
```mermaid
graph TB
    subgraph Clients ["Client Interfaces"]
        C_Web["Web / Mobile H5"]
        C_Agent["AI Agents / MCP"]
    end

    subgraph API_Layer ["API & Gateway"]
        API["Flask + Gunicorn API"]
        FE["Nginx Frontend"]
    end

    subgraph Workers ["Specialized Workers"]
        TW["Trading Worker"]
        SW["Scheduler Worker"]
        CW["Celery Worker"]
    end

    subgraph Persistence ["Data & State"]
        PG[("PostgreSQL")]
        CACHE[("Redis Cache")]
        JOBS[("Redis Jobs")]
    end

    C_Web --> FE --> API
    C_Agent --> API
    API --> PG
    API --> CACHE
    API -->|"Durable Commands"| PG
    TW -->|"Leases/Orders"| PG
    SW -->|"Schedules"| PG
    API -->|"Async Jobs"| JOBS
    JOBS --> CW
```
Sources: [README.md:104-135](), [docs/README_CN.md:96-127]()

### Process Roles

| Process | Entity / Code Symbol | Responsibility |
| :--- | :--- | :--- |
| **Migration** | `migration` | Applies SQL schema from `migrations/init.sql` [README.md:141](), [backend_api_python/env.example:132-135]() |
| **API** | `backend` | Handles HTTP requests and `HumanBlueprint` routes [README.md:142](), [backend_api_python/app/routes/settings.py:21]() |
| **Trading** | `trading-worker` | Manages `StrategyV2` runtimes and broker sessions [README.md:143]() |
| **Scheduler** | `scheduler-worker` | Executes portfolio monitoring and signal schedules [README.md:144]() |
| **Celery** | `celery-worker` | Handles finite AI analysis and backtest reports [README.md:145]() |

Sources: [README.md:139-146](), [backend_api_python/app/routes/settings.py:21-30]()

## Key Capabilities

*   **Strategy API V2**: A Python-based contract for developing automated strategies with built-in risk controls [README.md:64]().
*   **Multi-Provider AI**: Integration with OpenAI, DeepSeek, OpenRouter, and others for market analysis and code generation [backend_api_python/env.example:167-171]().
*   **Broker Integration**: Support for crypto exchanges (Binance, OKX, etc.) and traditional brokers like IBKR and Alpaca [README.md:66]().
*   **Observability**: Optional Prometheus and Grafana stack for monitoring system health and strategy performance [README.md:83-84]().

## Configuration & Branding

QuantDinger uses a two-layer environment variable system. Project-level settings (ports, image tags) reside in the root `.env`, while application-specific logic (API keys, DB URLs) is managed in `backend_api_python/.env` [backend_api_python/env.example:1-7](). The platform supports white-labeling via the `BRAND_CONFIG` settings, allowing operators to customize logos, names, and support links [backend_api_python/app/routes/settings.py:84-132]().

**Configuration Flow**
```mermaid
graph LR
    subgraph EnvFiles ["Environment Files"]
        RootEnv[".env (Root)"]
        BackendEnv["backend.env / .env (Backend)"]
    end

    subgraph Logic ["System Logic"]
        ConfigLoader["utils/config_loader.py"]
        SettingsAPI["routes/settings.py"]
    end

    RootEnv -->|"Docker Ports/Tags"| DockerCompose["Docker Compose"]
    BackendEnv --> ConfigLoader
    ConfigLoader --> SettingsAPI
    SettingsAPI -->|"CONFIG_SCHEMA"| UI["Settings Dashboard"]
```
Sources: [backend_api_python/env.example:1-15](), [backend_api_python/app/routes/settings.py:79-84]()

## Further Exploration

For detailed technical guides and reference material, see the following child pages:

*   **[Getting Started](#1.1)**: Step-by-step installation via Docker or source, and initial admin setup.
*   **[Configuration Reference](#1.2)**: Full documentation of `CONFIG_SCHEMA`, environment variables, and branding options.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [backend_api_python/Dockerfile](backend_api_python/Dockerfile)
- [backend_api_python/app/openapi/__init__.py](backend_api_python/app/openapi/__init__.py)
- [docker-compose.ghcr.yml](docker-compose.ghcr.yml)
- [docker-compose.yml](docker-compose.yml)
- [docs/agent/AGENT_ENVIRONMENT_DESIGN.md](docs/agent/AGENT_ENVIRONMENT_DESIGN.md)
- [docs/agent/AI_INTEGRATION_DESIGN.md](docs/agent/AI_INTEGRATION_DESIGN.md)
- [docs/deployment/CLOUD_DEPLOYMENT_CN.md](docs/deployment/CLOUD_DEPLOYMENT_CN.md)
- [docs/deployment/CLOUD_DEPLOYMENT_EN.md](docs/deployment/CLOUD_DEPLOYMENT_EN.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [mcp_server/pyproject.toml](mcp_server/pyproject.toml)
- [scripts/generate-secret-key.ps1](scripts/generate-secret-key.ps1)
- [scripts/generate-secret-key.sh](scripts/generate-secret-key.sh)

</details>



This page provides a technical guide for initializing a QuantDinger environment. QuantDinger is a containerized, local-first quantitative trading workspace that utilizes a multi-process architecture to coordinate market data ingestion, strategy execution, and AI-assisted analysis.

## 1. Installation Prerequisites

Before deployment, ensure the host environment meets the following minimum specifications and has the required toolchains installed.

| Tool | Minimum Version | Notes |
| :--- | :--- | :--- |
| **Docker** | 20.10+ | Required for container orchestration [DEVELOPMENT.md:7]() |
| **Docker Compose** | v2.0+ | Required for stack management [install.sh:218]() |
| **Python** | 3.10+ | Only required for local (non-Docker) development [DEVELOPMENT.md:8]() |
| **RAM** | 4GB | 8GB+ recommended for heavy LLM/AI workloads [docs/deployment/CLOUD_DEPLOYMENT_EN.md:26]() |

Sources: [DEVELOPMENT.md:3-10](), [install.sh:200-220](), [docs/deployment/CLOUD_DEPLOYMENT_EN.md:21-30]()

---

## 2. Deployment Modes

QuantDinger supports two primary deployment pathways depending on the user's role:

### 2.1 GHCR Prebuilt (Recommended for Users)
This mode utilizes `docker-compose.ghcr.yml` to pull pre-compiled images from the GitHub Container Registry. It is "zero-clone," requiring only the compose file and an environment configuration [docker-compose.ghcr.yml:1-5]().

### 2.2 Local Source Build (Recommended for Developers)
This mode utilizes `docker-compose.yml` to build the `backend` service from the local `backend_api_python` directory. This is necessary for modifying the Strategy Engine or API logic [DEVELOPMENT.md:104-142]().

---

## 3. Step-by-Step Configuration

### Step 1: Clone and Environment Setup
Clone the repository and prepare the dual-layer environment files. QuantDinger distinguishes between **Orchestration Variables** (ports, image tags) and **Runtime Variables** (API keys, secrets) [docs/deployment/CLOUD_DEPLOYMENT_EN.md:134-145]().

```bash
# Clone the repository
git clone https://github.com/OpenByteInc/QuantDinger.git
cd QuantDinger

# 1. Setup Runtime Config (Backend)
cp backend_api_python/env.example backend_api_python/.env

# 2. Setup Orchestration Config (Project Root)
cp .env.example .env
```

### Step 2: Security Initialization
The system enforces a security check: the `backend` container will not start if `SECRET_KEY` is set to the default value [docker-compose.yml:15-16]().

```bash
# Generate a secure 32-byte hex key
# For Linux/macOS:
export SEC_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
sed -i "s/SECRET_KEY=.*/SECRET_KEY=$SEC_KEY/" backend_api_python/.env
```
Alternatively, use the provided helper scripts: `scripts/generate-secret-key.sh` or `scripts/generate-secret-key.ps1`.

### Step 3: Launching the Stack
Execute the compose command to initialize the network, volumes, and services.

```bash
docker compose up -d --build
```

Sources: [DEVELOPMENT.md:13-28](), [docker-compose.yml:1-16](), [docs/deployment/CLOUD_DEPLOYMENT_EN.md:58-132]()

---

## 4. Implementation & Data Flow

QuantDinger uses a specialized startup sequence to ensure database integrity. The `migration` service acts as a synchronization barrier using the `service_completed_successfully` condition [docker-compose.ghcr.yml:165]().

### Deployment Architecture & Code Entity Mapping

The following diagram illustrates how the Docker services map to specific code entrypoints and environment files.

**Diagram: System Bootstrap and Entity Mapping**
```mermaid
graph TD
    subgraph "Host_Filesystem"
        ROOT_ENV[".env (Orchestration)"]
        BACKEND_ENV["backend_api_python/.env (Runtime)"]
    end

    subgraph "Docker_Stack"
        MIGRATION["migration service"]
        BACKEND["backend service"]
        POSTGRES["postgres (quantdinger-db)"]
        REDIS["redis (quantdinger-redis)"]
    end

    subgraph "Code_Entities"
        MIG_CMD["app.commands.migrate"]
        ENTRYPOINT["docker-entrypoint.sh"]
        APP_START["run.py (Flask)"]
    end

    ROOT_ENV -->|Configures| MIGRATION
    ROOT_ENV -->|Configures| BACKEND
    BACKEND_ENV -->|Bind-Mounted /app/.env| BACKEND
    
    MIGRATION -->|Executes| MIG_CMD
    MIG_CMD -->|Idempotent Init| POSTGRES
    
    BACKEND -->|Wait for Migration| MIGRATION
    BACKEND -->|ENTRYPOINT| ENTRYPOINT
    ENTRYPOINT -->|Starts| APP_START
    APP_START -->|Connects| POSTGRES
    APP_START -->|Connects| REDIS
```
Sources: [docker-compose.yml:160-185](), [docker-compose.ghcr.yml:124-180](), [backend_api_python/Dockerfile:90-91]()

---

## 5. Verifying the Installation

Once the containers are running, verify the service health and access the interfaces.

### Service Ports
| Service | Internal Port | Default External Port | Description |
| :--- | :--- | :--- | :--- |
| `frontend` | 80 | 8888 | Vue SPA (Nginx) [DEVELOPMENT.md:34]() |
| `backend` | 5000 | 5000 | Flask API (Gunicorn) [DEVELOPMENT.md:35]() |
| `mobile` | 80 | 8889 | Mobile H5 Interface [docker-compose.ghcr.yml:211]() |

### Health Checks
1. **Logs**: Check for successful database connection and worker initialization.
   `docker compose logs -f backend` [docs/deployment/CLOUD_DEPLOYMENT_EN.md:262]()
2. **API Status**: Access the health endpoint: `http://localhost:5000/api/health`.
3. **Web UI**: Open `http://localhost:8888` and log in with the `ADMIN_USER` and `ADMIN_PASSWORD` defined in your runtime environment file [install.sh:237-239]().

### Data Flow for Verification
**Diagram: Request Flow from UI to Database**
```mermaid
sequenceDiagram
    participant User as "Browser (Port 8888)"
    participant FE as "Frontend (Nginx)"
    participant BE as "Backend (Flask/Gunicorn)"
    participant DB as "PostgreSQL (quantdinger-db)"

    User->>FE: GET / (Load SPA)
    User->>FE: POST /api/v1/auth/login
    FE->>BE: Proxy to backend:5000
    BE->>DB: Query User Table
    DB-->>BE: User Record
    BE-->>User: JWT Token (using SECRET_KEY)
```
Sources: [DEVELOPMENT.md:30-38](), [docs/deployment/CLOUD_DEPLOYMENT_EN.md:231](), [docker-compose.yml:183-200]()

---

## 6. Common Environment Variables

The system relies on a two-tier environment variable strategy. Below are the critical keys required for a functional installation.

| Variable | File Location | Purpose |
| :--- | :--- | :--- |
| `SECRET_KEY` | `backend_api_python/.env` | JWT signing and sensitive data encryption [docker-compose.yml:15]() |
| `ADMIN_USER` | `backend_api_python/.env` | Initial administrator username [install.sh:237]() |
| `DATABASE_URL` | Generated | Internal connection string for SQLAlchemy [docker-compose.yml:53]() |
| `IMAGE_PREFIX` | `.env` (root) | Optional mirror for Docker Hub pulls (e.g., Aliyun) [.env.example:59]() |

Sources: [docker-compose.yml:50-75](), [.env.example:1-61](), [install.sh:236-250]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)
- [backend_api_python/app/config/database.py](backend_api_python/app/config/database.py)
- [backend_api_python/app/config/redis_urls.py](backend_api_python/app/config/redis_urls.py)
- [backend_api_python/app/routes/settings.py](backend_api_python/app/routes/settings.py)
- [backend_api_python/app/routes/strategy_executor_routes.py](backend_api_python/app/routes/strategy_executor_routes.py)
- [backend_api_python/app/routes/universe.py](backend_api_python/app/routes/universe.py)
- [backend_api_python/app/services/settings/branding.py](backend_api_python/app/services/settings/branding.py)
- [backend_api_python/app/services/settings/env_file.py](backend_api_python/app/services/settings/env_file.py)
- [backend_api_python/app/services/settings/runtime.py](backend_api_python/app/services/settings/runtime.py)
- [backend_api_python/app/utils/resource_guard.py](backend_api_python/app/utils/resource_guard.py)
- [backend_api_python/env.example](backend_api_python/env.example)
- [docs/README_CN.md](docs/README_CN.md)

</details>



QuantDinger utilizes a hierarchical configuration system designed for containerized environments. It balances static environment variables with a dynamic Settings API that allows administrators to modify system behavior without rebuilding images or restarting the entire stack.

## Two-Layer Environment System

QuantDinger distinguishes between infrastructure-level settings and application-level logic through two primary `.env` files.

### 1. Project Root `.env`
Located at the repository root, this file manages the container orchestration layer. It defines passwords for the database and message brokers, which are then passed into the various service containers via Docker Compose.
- **Key Variables:** `POSTGRES_PASSWORD`, `REDIS_PASSWORD`, `CELERY_REDIS_PASSWORD`, `GRAFANA_ADMIN_PASSWORD` [docs/README_CN.md:183-183]().

### 2. Backend `.env`
Located at `backend_api_python/.env`, this file controls the application runtime. It is automatically loaded by the Python process [backend_api_python/env.example:2-2]().
- **Key Variables:** `SECRET_KEY`, `CREDENTIAL_ENCRYPTION_KEY`, `DATABASE_URL`, `QD_PROCESS_ROLE` [backend_api_python/env.example:51-65]().

### Data Flow and Loading Logic
The `reload_runtime_env` function ensures that the backend `.env` takes precedence over the root `.env` if keys overlap [backend_api_python/app/services/settings/runtime.py:16-22]().

#### Configuration Loading Sequence
```mermaid
graph TD
    subgraph "Process Startup"
        A["run.py / Gunicorn"] --> B["load_dotenv(root/.env)"]
        B --> C["load_dotenv(backend/.env, override=True)"]
        C --> D["app.config initialization"]
    end
    subgraph "Runtime Update"
        E["Settings API POST"] --> F["write_env_file()"]
        F --> G["reload_runtime_env()"]
        G --> H["refresh_runtime_services()"]
        H --> I["Reset Singletons (None)"]
    end
```
**Sources:** [backend_api_python/app/services/settings/runtime.py:16-51](), [backend_api_python/app/services/settings/env_file.py:36-78]()

---

## The CONFIG_SCHEMA and Settings API

QuantDinger exposes a `CONFIG_SCHEMA` in `backend_api_python/app/routes/settings.py` which defines how environment variables are presented in the Administrative UI.

### Schema Structure
The schema categorizes variables into groups (e.g., `brand`, `contact`, `ai`) and provides metadata for validation and UI rendering [backend_api_python/app/routes/settings.py:79-152]().

| Field | Description | Example |
| :--- | :--- | :--- |
| `key` | The actual environment variable name. | `BRAND_APP_NAME` |
| `type` | UI input type (text, password, boolean). | `text` |
| `required` | Whether the value must be present. | `False` |
| `description` | Help text shown to the administrator. | "Product name shown in..." |

### Advanced vs. Basic Keys
To prevent configuration fatigue, the system separates "Advanced" keys (rarely changed internals like `MAKER_WAIT_SEC` or `DB_POOL_MAX`) from "Basic" keys [backend_api_python/app/routes/settings.py:26-77]().

**Sources:** [backend_api_python/app/routes/settings.py:26-152]()

---

## Branding Configuration

The system supports white-labeling via `BRAND_*` variables. These are surfaced to the frontend via the `/api/settings/brand-config` endpoint [backend_api_python/app/routes/settings.py:81-83]().

### Implementation: `build_brand_config`
The `build_brand_config` function aggregates these variables, falling back to hardcoded defaults defined in `BRAND_DEFAULTS` if the environment variables are empty [backend_api_python/app/services/settings/branding.py:9-62]().

| Variable | Default Value | Role |
| :--- | :--- | :--- |
| `BRAND_APP_NAME` | `QuantDinger` | Browser tab title and footer [backend_api_python/app/routes/settings.py:94-94]() |
| `BRAND_LOGO_LIGHT_URL` | Bundled asset | Wide logo for light theme [backend_api_python/app/routes/settings.py:108-108]() |
| `BRAND_SOCIAL_GITHUB` | Project URL | Sidebar footer icon [backend_api_python/app/services/settings/branding.py:16-16]() |

**Sources:** [backend_api_python/app/services/settings/branding.py:9-62](), [backend_api_python/app/routes/settings.py:89-131]()

---

## Core Infrastructure Variables

### Database and Connection Pooling
QuantDinger uses `psycopg2.pool.ThreadedConnectionPool`. The pool size is managed by `DB_POOL_MAX`, which defaults to `auto` [backend_api_python/env.example:142-148]().
- **Auto-Capping:** When set to `auto`, the backend probes the PostgreSQL `max_connections` and reserves slots for other clients (e.g., CLI, Grafana) [backend_api_python/env.example:151-153]().

### Redis and Caching
The system utilizes two distinct Redis configurations:
1. **Cache Redis:** Configured via `RedisConfig` for K-lines and price data [backend_api_python/app/config/database.py:36-45]().
2. **Jobs Redis:** Configured via `CELERY_REDIS_*` for the Celery message broker [backend_api_python/env.example:81-85]().

### Resource Guardrails
To prevent cascading failures during OS resource exhaustion (e.g., `EMFILE` - Too many open files), the `ResourceExhaustedError` circuit breaker triggers a cooldown period (default 180s) defined by `RESOURCE_FD_COOLDOWN_SEC` [backend_api_python/app/utils/resource_guard.py:43-86]().

**Sources:** [backend_api_python/env.example:142-160](), [backend_api_python/app/config/database.py:4-45](), [backend_api_python/app/utils/resource_guard.py:43-93]()

---

## Security and Authentication

Critical security settings are mandatory for production environments. The `check_production_config.py` script validates these before startup [docs/README_CN.md:209-212]().

- **`SECRET_KEY`**: Used for JWT signing. Must be 32+ random bytes [backend_api_python/env.example:48-51]().
- **`CREDENTIAL_ENCRYPTION_KEY`**: A stable key used to encrypt broker API keys in the database. If omitted, the container generates one, but it must be persisted to avoid losing access to encrypted credentials [backend_api_python/env.example:52-54]().
- **`ADMIN_PASSWORD`**: Defaults to `123456`. If unchanged, the system triggers a mandatory password reset on first login [backend_api_python/env.example:56-58]().

**Sources:** [backend_api_python/env.example:46-60](), [docs/README_CN.md:209-212]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [backend_api_python/Dockerfile](backend_api_python/Dockerfile)
- [backend_api_python/app/openapi/__init__.py](backend_api_python/app/openapi/__init__.py)
- [backend_api_python/app/routes/settings.py](backend_api_python/app/routes/settings.py)
- [backend_api_python/env.example](backend_api_python/env.example)
- [docker-compose.ghcr.yml](docker-compose.ghcr.yml)
- [docker-compose.yml](docker-compose.yml)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/agent/AGENT_ENVIRONMENT_DESIGN.md](docs/agent/AGENT_ENVIRONMENT_DESIGN.md)
- [docs/deployment/CLOUD_DEPLOYMENT_CN.md](docs/deployment/CLOUD_DEPLOYMENT_CN.md)
- [docs/deployment/CLOUD_DEPLOYMENT_EN.md](docs/deployment/CLOUD_DEPLOYMENT_EN.md)

</details>



QuantDinger v5 utilizes a multi-process, containerized architecture designed for high availability and strict separation of concerns [README.md:73-89](). The system is organized into distinct functional roles, ensuring that high-frequency trading loops, heavy AI computations, and HTTP request handling do not interfere with one another.

## Multi-Process Topology

The architecture is centered around a single backend Docker image that is reused across multiple containers, each assuming a specific role defined by its entrypoint command [README.md:137-146](). This approach simplifies deployment while allowing for independent scaling and resource allocation.

### Component Interaction Diagram
The following diagram illustrates the relationship between the client layer, the core API, and the specialized worker processes.

**QuantDinger Runtime Topology**
```mermaid
flowchart TB
    subgraph Clients["Client Layer"]
        C["Web / Mobile / API / MCP"]
    end

    subgraph Frontend["Ingress"]
        FE["Nginx frontend services"]
    end

    subgraph Core["Backend Services"]
        API["Flask + Gunicorn API"]
        TW["trading-worker"]
        SW["scheduler-worker"]
        CW["celery-worker"]
        BEAT["celery-beat"]
        MIG["migration"]
    end

    subgraph Persistence["State & Messaging"]
        PG[("PostgreSQL 18")]
        CACHE[("Redis cache")]
        JOBS[("Redis jobs")]
    end

    C --> FE --> API
    API --> PG
    API --> CACHE
    API -->|"durable commands"| PG
    TW -->|"leases, orders, heartbeats"| PG
    SW -->|"schedules, heartbeats"| PG
    API -->|"finite async jobs"| JOBS
    BEAT --> JOBS --> CW
    CW --> PG
    MIG --> PG
```
Sources: [README.md:104-135](), [docker-compose.yml:160-260]()

## Process Roles and Ownership

QuantDinger enforces strict ownership rules to prevent race conditions and duplicate trade execution.

| Process Role | Primary Responsibility | Code Reference |
| :--- | :--- | :--- |
| `migration` | Idempotent schema application using `init.sql`. | [docker-compose.yml:160-166]() |
| `backend` | HTTP API, authentication, and command submission. | [docker-compose.yml:186-192]() |
| `trading-worker` | Long-lived strategy runtimes and order reconciliation. | [README.md:143-143]() |
| `scheduler-worker` | Periodic portfolio and deployment management. | [README.md:144-144]() |
| `celery-worker` | Finite AI analysis, backtests, and report generation. | [README.md:145-145]() |

For a deep dive into startup ordering and health check logic, see [Process Roles and Worker Model](#2.1).

Sources: [README.md:139-146](), [backend_api_python/env.example:64-73]()

## Concurrency and Lease Model

To coordinate multiple workers without a centralized orchestrator, QuantDinger uses a **Durable Command Pattern** and a **Lease Model** backed by PostgreSQL. 

1.  **Durable Commands**: The API writes "intents" to the database rather than calling workers directly.
2.  **Strategy Leases**: Workers must acquire a lease in the `qd_strategy_runtime_leases` table to execute a strategy [backend_api_python/env.example:71-71]().
3.  **Fencing**: Heartbeats and fencing tokens prevent "zombie" workers from executing trades after a network partition.

For details on how race conditions are prevented, see [Concurrency and Lease Model](#2.2).

Sources: [README.md:123-125](), [backend_api_python/env.example:66-71]()

## Data Persistence Strategy

The system distinguishes between **Durable State** (PostgreSQL), **Transient Cache** (Redis Cache), and **Task Messaging** (Redis Jobs).

*   **PostgreSQL**: Stores the source of truth, including strategy code, trade history, and account credentials.
*   **Redis Cache**: Used for high-frequency market data and UI state to reduce DB load [docker-compose.yml:116-136]().
*   **Redis Jobs**: A separate Redis instance with `noeviction` policies specifically for Celery task queuing [docker-compose.yml:138-158]().

For the complete schema overview and table relationships, see [Database Schema and Persistence](#2.3).

Sources: [README.md:77-81](), [docker-compose.yml:78-158]()

## System Entity Mapping
This diagram maps logical system components to their specific implementation entities in the codebase.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Space"
        API_Layer["HTTP API Surface"]
        Strategy_Exec["Strategy Execution"]
        Task_Queue["Async Task Queue"]
        DB_Schema["Schema Management"]
    end

    subgraph "Code Space"
        API_Layer --> Flask_App["run.py"]
        API_Layer --> Routes["app/routes/"]
        
        Strategy_Exec --> TW_Proc["QD_PROCESS_ROLE=trading-worker"]
        Strategy_Exec --> Lease_Table["qd_strategy_runtime_leases"]
        
        Task_Queue --> Celery_App["app/services/celery.py"]
        Task_Queue --> Redis_Jobs["redis-jobs container"]
        
        DB_Schema --> Mig_Cmd["app.commands.migrate"]
        DB_Schema --> Init_SQL["migrations/init.sql"]
    end
```
Sources: [DEVELOPMENT.md:41-55](), [docker-compose.yml:160-200](), [backend_api_python/env.example:65-71]()

---

### Child Pages
*   **[Process Roles and Worker Model](#2.1)**: Container roles, heartbeats, and the command pipeline.
*   **[Concurrency and Lease Model](#2.2)**: Fencing tokens, `SKIP LOCKED` semantics, and idempotency.
*   **[Database Schema and Persistence](#2.3)**: PostgreSQL table structures and migration logic.

---

# Page: Process Roles and Worker Model

# Process Roles and Worker Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [backend_api_python/.dockerignore](backend_api_python/.dockerignore)
- [backend_api_python/Dockerfile](backend_api_python/Dockerfile)
- [backend_api_python/app/celery_app.py](backend_api_python/app/celery_app.py)
- [backend_api_python/app/commands/worker_health.py](backend_api_python/app/commands/worker_health.py)
- [backend_api_python/app/routes/settings.py](backend_api_python/app/routes/settings.py)
- [backend_api_python/app/services/fast_analysis_tasks.py](backend_api_python/app/services/fast_analysis_tasks.py)
- [backend_api_python/app/startup.py](backend_api_python/app/startup.py)
- [backend_api_python/app/utils/db.py](backend_api_python/app/utils/db.py)
- [backend_api_python/env.example](backend_api_python/env.example)
- [backend_api_python/requirements-windows.txt](backend_api_python/requirements-windows.txt)
- [docker-compose.ghcr.yml](docker-compose.ghcr.yml)
- [docker-compose.yml](docker-compose.yml)
- [docs/README_CN.md](docs/README_CN.md)

</details>



QuantDinger v5 utilizes a multi-process, containerized architecture to separate concerns between request handling, long-lived strategy execution, and periodic background tasks. This model ensures that high-latency trading operations or CPU-intensive AI tasks do not block the responsiveness of the HTTP API [README.md:74-81]().

## Process Topology

The system is composed of six distinct roles, all sharing a single backend Python image but executing different entrypoint commands [README.md:137-146]().

### Core Service Roles

| Role | Command | Responsibility |
| :--- | :--- | :--- |
| `migration` | `python -m app.commands.migrate` | Idempotent schema application and permission probing [docker-compose.yml:166](). |
| `backend` | `gunicorn -c gunicorn_config.py run:app` | HTTP API, authentication, and durable command submission [docker-compose.yml:211](). |
| `trading-worker` | `python run_worker.py --role trading` | Owns strategy runtimes, pending orders, and broker sessions [README.md:143](). |
| `scheduler-worker` | `python run_worker.py --role scheduler` | Portfolio monitoring, deployment, and signal schedules [README.md:144](). |
| `celery-worker` | `celery -A app.celery_app worker` | Executes finite jobs: AI analysis, backtests, and reports [README.md:145](). |
| `celery-beat` | `celery -A app.celery_app beat` | Periodic dispatch of Celery tasks [README.md:146](). |

### Runtime Data Flow
The following diagram maps the process roles to their primary data stores and communication patterns.

**Process Interaction Diagram**
```mermaid
flowchart TB
    subgraph "Clients"
        C["Web / Mobile / MCP"]
    end

    subgraph "Service Layer"
        API["API (Flask/Gunicorn)"]
        TW["Trading Worker"]
        SW["Scheduler Worker"]
        CW["Celery Worker"]
        BEAT["Celery Beat"]
    end

    subgraph "Persistence Layer"
        PG[("PostgreSQL (Durable State)")]
        CACHE[("Redis (Cache)")]
        JOBS[("Redis (Broker)")]
    end

    C --> API
    API --> PG
    API --> CACHE
    API -- "Durable Commands" --> PG
    TW -- "Leases / Orders / Heartbeats" --> PG
    SW -- "Schedules / Heartbeats" --> PG
    BEAT --> JOBS
    JOBS --> CW
    CW --> PG
```
Sources: [README.md:104-135](), [docker-compose.yml:183-280]()

## Startup and Lifecycle Management

### Dependency Order
QuantDinger enforces a strict startup sequence via Docker health checks to prevent workers from starting before the database is ready or schema migrations are applied.

1.  **Infrastructure**: `postgres`, `redis`, and `redis-jobs` must pass their respective health checks (e.g., `pg_isready` for PostgreSQL) [docker-compose.yml:107-111](), [docker-compose.yml:132-136]().
2.  **Migration**: The `migration` container runs `app.commands.migrate`. It applies `migrations/init.sql` idempotently and probes critical tables like `qd_strategies_trading` and `pending_orders` for `SELECT` permissions [backend_api_python/app/utils/db.py:34-44](), [backend_api_python/app/utils/db.py:57-89]().
3.  **Application**: The `backend` and all `workers` wait for the `migration` container to exit successfully (`service_completed_successfully`) before starting [docker-compose.yml:201-203]().

### Health Checks
The system uses a heartbeat mechanism to monitor worker health. Each worker periodically updates the `qd_worker_heartbeats` table [backend_api_python/app/utils/db.py:43](). A dedicated health check script, `app.commands.worker_health`, verifies these heartbeats [backend_api_python/app/commands/worker_health.py:1-12]().

**Worker Health Verification**
```mermaid
sequenceDiagram
    participant W as Worker (Trading/Scheduler)
    participant DB as PostgreSQL (qd_worker_heartbeats)
    participant H as Health Check Script
    
    W->>DB: UPDATE heartbeat_at = NOW(), status = 'running'
    Note over H: Docker interval (10s)
    H->>DB: SELECT COUNT(*) WHERE role = %s AND heartbeat_at >= NOW() - 45s
    DB-->>H: row count
    alt count < 1
        H->>H: sys.exit(1)
        Note right of H: Container Unhealthy
    else count >= 1
        H->>H: sys.exit(0)
        Note right of H: Container Healthy
    end
```
Sources: [backend_api_python/app/commands/worker_health.py:12-43](), [docker-compose.yml:234-240]()

## Durable Command Pattern

To coordinate between the `backend` (which receives user requests) and the `trading-worker` (which manages strategy execution), QuantDinger uses a **Durable Command Pattern** backed by PostgreSQL.

Instead of the API directly manipulating strategy threads, it inserts a command into the `qd_strategy_commands` table [backend_api_python/app/utils/db.py:41]().

### Command Flow Implementation
1.  **Submission**: The API receives a "Start Strategy" request. It validates the request and writes a record to `qd_strategy_commands`.
2.  **Polling**: The `TradingExecutor` inside the `trading-worker` polls the database at an interval defined by `STRATEGY_COMMAND_WORKER_POLL_SEC` (default 0.5s) [backend_api_python/env.example:70]().
3.  **Execution**: The worker claims the command, executes the lifecycle change (e.g., spawning a `StrategyV2LiveSession`), and updates the command status.
4.  **Leasing**: To prevent multiple workers from executing the same strategy, a lease model is used via the `qd_strategy_runtime_leases` table [backend_api_python/app/utils/db.py:42]().

### Task Execution Logic
For finite, asynchronous tasks (like AI analysis), the system supports a hybrid model:
- **Celery Enabled**: If `CELERY_TASKS_ENABLED` is true, tasks are dispatched to the `celery-worker` via Redis [backend_api_python/app/services/fast_analysis_tasks.py:152-156]().
- **Standalone/Legacy**: If Celery is disabled, the system falls back to spawning local daemon threads via `threading.Thread` [backend_api_python/app/services/fast_analysis_tasks.py:157-159]().

Sources: [README.md:148-151](), [backend_api_python/env.example:65-72](), [backend_api_python/app/services/fast_analysis_tasks.py:152-160]()

---

# Page: Concurrency and Lease Model

# Concurrency and Lease Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/routes/strategy.py](backend_api_python/app/routes/strategy.py)
- [backend_api_python/app/services/pending_order_worker.py](backend_api_python/app/services/pending_order_worker.py)
- [backend_api_python/app/services/strategy.py](backend_api_python/app/services/strategy.py)
- [backend_api_python/app/services/strategy_direction.py](backend_api_python/app/services/strategy_direction.py)
- [backend_api_python/app/services/strategy_live_guard.py](backend_api_python/app/services/strategy_live_guard.py)
- [backend_api_python/app/services/strategy_runtime/robot_v2.py](backend_api_python/app/services/strategy_runtime/robot_v2.py)
- [backend_api_python/app/services/strategy_v2/deployment.py](backend_api_python/app/services/strategy_v2/deployment.py)
- [backend_api_python/app/services/strategy_v2/models.py](backend_api_python/app/services/strategy_v2/models.py)
- [backend_api_python/app/services/trading_executor.py](backend_api_python/app/services/trading_executor.py)
- [backend_api_python/migrations/init.sql](backend_api_python/migrations/init.sql)
- [backend_api_python/tests/test_executor_strategy_contract.py](backend_api_python/tests/test_executor_strategy_contract.py)
- [backend_api_python/tests/test_hedged_live_strategy_contract.py](backend_api_python/tests/test_hedged_live_strategy_contract.py)
- [backend_api_python/tests/test_strategy_v2_deployment_direction.py](backend_api_python/tests/test_strategy_v2_deployment_direction.py)

</details>



QuantDinger employs a multi-layered concurrency and lease model to ensure that trading strategies are executed exactly once across a distributed worker cluster. The system prevents race conditions, duplicate order placement, and conflicting instrument access through the use of database-level locking, fencing tokens, and a lease-based runtime supervisor.

## 1. Strategy Runtime Leases
QuantDinger uses a "Lease" pattern to manage the lifecycle of a running strategy. When a `trading-worker` starts a strategy thread, it must first acquire a lease in the `qd_strategy_runtime_leases` table.

### Implementation Details
The `TradingExecutor` class in `backend_api_python/app/services/trading_executor.py` manages the lifecycle of strategy threads [backend_api_python/app/services/trading_executor.py:51-58](). Before a thread begins its execution loop, the system calls `ensure_strategy_run` [backend_api_python/app/services/trading_executor.py:20-20]().

*   **Heartbeats**: Running strategies periodically update a heartbeat timestamp in the database via `record_runtime_heartbeat` [backend_api_python/app/services/trading_executor.py:19-19]().
*   **Fencing**: If a worker loses its connection or crashes, the heartbeat stops. Another worker can only claim the strategy after a timeout period, ensuring that "zombie" processes do not continue to place orders.
*   **Identity Management**: The `ensure_strategy_run` function generates a unique `run_id` which acts as a fencing token for all downstream operations [backend_api_python/app/services/strategy_runtime/identity.py]().

### Sources
* `backend_api_python/app/services/trading_executor.py:19-21`()
* `backend_api_python/app/services/trading_executor.py:51-94`()

---

## 2. Live Strategy Guard (Instrument Locking)
To prevent two different strategies from managing the same trading pair on the same account (which would lead to conflicting orders and corrupted position tracking), QuantDinger implements a `StrategyLiveGuard`.

### Conflict Detection Logic
Before a strategy starts in `live` mode, `TradingExecutor._preflight_live_strategy` calls `find_live_strategy_conflict` [backend_api_python/app/services/trading_executor.py:105-122](). This check uses a unique composite key consisting of:
` (user_id, credential_id, exchange_id, market_type, symbol, position_side) ` [backend_api_python/app/services/strategy_live_guard.py:161-168]().

### Code Entity Mapping: Live Guard Flow
This diagram shows how the system moves from an HTTP request to a locked execution state.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User clicks 'Start'"]
        B["System checks for conflicts"]
        C["Strategy starts running"]
    end

    subgraph "Code Entity Space"
        D["strategy_blp.start_strategy"]
        E["TradingExecutor.start_strategy"]
        F["TradingExecutor._preflight_live_strategy"]
        G["strategy_live_guard.find_live_strategy_conflict"]
        H["qd_strategies_trading (DB Table)"]
        
        D --> E
        E --> F
        F --> G
        G -- "SELECT ... WHERE status='running'" --> H
    end

    A -.-> D
    B -.-> G
    C -.-> E
```
*Sources: [backend_api_python/app/routes/strategy.py:142-163](), [backend_api_python/app/services/trading_executor.py:96-167](), [backend_api_python/app/services/strategy_live_guard.py:174-186]()*

---

## 3. Pending Order Concurrency
The `PendingOrderWorker` handles the transition of `OrderIntent` objects (generated by strategies) into real exchange orders. It uses a **Claim-Before-Dispatch** pattern to ensure multiple worker instances do not process the same order.

### SKIP LOCKED Semantics
The worker polls the `pending_orders` table using PostgreSQL's `FOR UPDATE SKIP LOCKED` syntax. This allows multiple workers to process different orders in parallel without waiting for each other's locks.

1.  **Poll**: The worker selects orders where `status = 'pending'`.
2.  **Claim**: It immediately updates the status to `processing` and assigns its own `worker_id`.
3.  **Execute**: Only the worker that successfully updated the row proceeds to call the exchange API via `place_order_from_signal` [backend_api_python/app/services/pending_order_worker.py:20-20]().

### Idempotency Keys
For exchange interactions, QuantDinger generates a `client_order_id` using `make_client_order_id` [backend_api_python/app/services/pending_order_worker.py:70-70](). This ID is derived from the `pending_order` primary key, ensuring that even if a network timeout occurs and the worker retries, the exchange will recognize the duplicate request and prevent double-filling.

### Sources
* `backend_api_python/app/services/pending_order_worker.py:1-72`()
* `backend_api_python/app/services/pending_order_worker.py:170-188`()

---

## 4. Single-Flight Position Sync
To avoid hammering exchange APIs with redundant requests for the same account positions, the system implements a single-flight cache pattern in the `PendingOrderPositionSyncMixin` [backend_api_python/app/services/pending_order_worker.py:88-88]().

### Implementation: `position_sync_cache`
*   **Cache Key**: Derived from the `credential_id` and `market_type` [backend_api_python/app/services/pending_orders/position_sync_cache.py:84-84]().
*   **Coalescing**: If multiple strategies share an account, the first strategy to trigger a sync will fetch data from the exchange and populate the cache. Subsequent strategies within the TTL (typically 1-5 seconds) will read from `get_position_sync_snapshot` [backend_api_python/app/services/pending_orders/position_sync_cache.py:80-80]().
*   **Invalidation**: Any successful order placement immediately calls `invalidate_position_sync_snapshot_for_exchange` to ensure the next sync reflects the new state [backend_api_python/app/services/pending_orders/position_sync_cache.py:81-81]().

### Data Flow: Position Synchronization
```mermaid
sequenceDiagram
    participant S as StrategyThread
    participant C as PositionSyncCache
    participant E as ExchangeAPI

    S->>C: get_position_sync_snapshot(key)
    alt Cache Hit
        C-->>S: Return cached positions
    else Cache Miss / Expired
        C->>E: Fetch account positions
        E-->>C: JSON Position Data
        C->>C: set_position_sync_snapshot(key, data)
        C-->>S: Return fresh positions
    end
```
*Sources: [backend_api_python/app/services/pending_orders/position_sync_cache.py:78-87](), [backend_api_python/app/services/pending_order_worker.py:29-35]()*

---

## 5. Database Table Summary
The following tables are central to the concurrency and lease model:

| Table Name | Purpose | Concurrency Mechanism |
| :--- | :--- | :--- |
| `qd_strategies_trading` | Stores strategy metadata and status. | `UPDATE ... WHERE status = 'stopped'` to prevent double-start [backend_api_python/app/services/strategy.py:120-140](). |
| `qd_strategy_runtime_leases` | Active execution locks for workers. | Heartbeat-based fencing tokens. |
| `pending_orders` | Queue for exchange execution. | `FOR UPDATE SKIP LOCKED` for worker sharding. |
| `qd_analysis_memory` | AI-generated strategy insights. | Idempotency keys based on symbol/timeframe. |

### Sources
* `backend_api_python/migrations/init.sql:1-151`()
* `backend_api_python/app/services/strategy.py:109-140`()

---

# Page: Database Schema and Persistence

# Database Schema and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/commands/worker_health.py](backend_api_python/app/commands/worker_health.py)
- [backend_api_python/app/config/database.py](backend_api_python/app/config/database.py)
- [backend_api_python/app/services/ai_calibration.py](backend_api_python/app/services/ai_calibration.py)
- [backend_api_python/app/services/analysis_memory.py](backend_api_python/app/services/analysis_memory.py)
- [backend_api_python/app/services/settings/runtime.py](backend_api_python/app/services/settings/runtime.py)
- [backend_api_python/app/services/strategy.py](backend_api_python/app/services/strategy.py)
- [backend_api_python/app/utils/db.py](backend_api_python/app/utils/db.py)
- [backend_api_python/app/utils/db_postgres.py](backend_api_python/app/utils/db_postgres.py)
- [backend_api_python/app/utils/resource_guard.py](backend_api_python/app/utils/resource_guard.py)
- [backend_api_python/migrations/init.sql](backend_api_python/migrations/init.sql)
- [backend_api_python/migrations/market_symbols_master.sql](backend_api_python/migrations/market_symbols_master.sql)
- [backend_api_python/scripts/generate_market_symbols_seed_sql.py](backend_api_python/scripts/generate_market_symbols_seed_sql.py)
- [backend_api_python/tests/test_db_pool_limits.py](backend_api_python/tests/test_db_pool_limits.py)

</details>



QuantDinger utilizes **PostgreSQL** as its primary system of record for strategy lifecycles, order auditing, AI analysis memory, and user state. The system is designed for high-concurrency trading environments, employing a robust connection pooling strategy and an idempotent migration system that ensures schema consistency across diverse deployment environments.

## Database Connectivity and Pooling

The persistence layer is managed via `psycopg2` with a sophisticated threading-aware connection pool. The system automatically tunes its pool size based on the available PostgreSQL capacity and the number of active Gunicorn workers to prevent connection exhaustion.

### Connection Lifecycle
*   **Initialization**: The pool is established in `backend_api_python/app/utils/db_postgres.py` [127-185](). It enforces `timezone=UTC` and aggressive TCP keepalives to prune dead sockets [167-171]().
*   **Auto-Capping**: The system probes the database's `max_connections` and `superuser_reserved_connections` [207-235]() to calculate an `effective_max` for the pool, ensuring the application does not exceed DB limits [258-295]().
*   **Resource Guard**: A process-wide circuit breaker in `backend_api_python/app/utils/resource_guard.py` monitors for "Too many open files" (`errno 24`) errors [28-40](). If triggered, external requests are paused to allow the OS to reclaim file descriptors [50-66]().

### Code Entity to Infrastructure Mapping

The following diagram illustrates how Python service classes interact with the PostgreSQL connection utility to reach the physical tables.

Title: Persistence Layer Data Flow
```mermaid
graph TD
    subgraph "Python Application Space"
        [StrategyService] -->|calls| [get_db_connection]
        [AnalysisMemory] -->|calls| [get_db_connection]
        [WorkerHealth] -->|calls| [get_db_connection]
        
        [get_db_connection] -->|re-exports| [get_pg_connection]
        [get_pg_connection] -->|acquires from| [_connection_pool]
    end

    subgraph "Infrastructure Space (PostgreSQL)"
        [_connection_pool] -->|TCP/IP| [PG_INSTANCE]
        [PG_INSTANCE] --> [qd_strategies_trading]
        [PG_INSTANCE] --> [qd_analysis_memory]
        [PG_INSTANCE] --> [qd_worker_heartbeats]
    end

    style [PG_INSTANCE] stroke-dasharray: 5 5
```
Sources: `backend_api_python/app/utils/db.py:23-28`(), `backend_api_python/app/utils/db_postgres.py:127-132`(), `backend_api_python/app/services/strategy.py:128-130`().

## Migration and Schema System

QuantDinger uses an idempotent migration strategy. On every backend startup, the system attempts to apply `migrations/init.sql` [1-107]().

### Key Tables Overview

| Table Name | Purpose | Critical Columns |
| :--- | :--- | :--- |
| `qd_users` | Core user and auth state | `credits`, `token_version`, `vip_expires_at` |
| `qd_strategies_trading` | Live strategy configuration | `status`, `trading_config`, `execution_mode` |
| `pending_orders` | Active orders awaiting fill | `order_id`, `status`, `strategy_id` |
| `qd_strategy_runtime_leases` | Concurrency fencing | `lease_key`, `owner_id`, `expires_at` |
| `qd_analysis_memory` | AI decision persistence | `consensus_score`, `indicators_snapshot`, `was_correct` |
| `qd_worker_heartbeats` | Health monitoring | `role`, `heartbeat_at`, `status` |

### Critical Table Verification
To prevent "silent" failures where the application starts but lacks permissions, `init_database` performs a `SELECT 1 LIMIT 0` probe on a list of `_CRITICAL_TABLES` [34-44](). If a table is missing or the user lacks permissions, the system logs a high-visibility warning banner [162-186]().

Sources: `backend_api_python/migrations/init.sql:8-107`(), `backend_api_python/app/utils/db.py:34-44`(), `backend_api_python/app/utils/db.py:162-186`().

## Domain-Specific Persistence

### Strategy Lifecycle
Strategies are managed via `StrategyService`. This service handles the persistence of JSONB blobs for `exchange_config` and `trading_config`.
*   **Security**: Before persistence, `StrategyService` redacts or rejects inline secrets to ensure API keys are not stored in plaintext within standard strategy logs [71-106]().
*   **Status Updates**: Status transitions (e.g., `running` to `stopped`) are atomic and timestamped [120-140]().

### AI Analysis Memory
The `AnalysisMemory` system in `backend_api_python/app/services/analysis_memory.py` persists AI-generated signals for future calibration.
*   **Schema Evolution**: The `_ensure_table` method dynamically adds columns like `consensus_score` and `quality_multiplier` if they are missing from older installations [82-150]().
*   **Calibration**: The `AICalibrationService` reads from `qd_analysis_memory` to calculate optimal thresholds (e.g., `buy_threshold`) and stores them in `qd_ai_calibration` [57-88]().

Title: AI Memory and Calibration Schema Relationship
```mermaid
erDiagram
    "qd_analysis_memory" {
        int id PK
        varchar symbol
        decimal consensus_score
        jsonb indicators_snapshot
        boolean was_correct
    }
    "qd_ai_calibration" {
        int id PK
        varchar market
        decimal buy_threshold
        decimal sell_threshold
        timestamp validated_at
    }
    "qd_analysis_memory" ||--o| "qd_ai_calibration" : "provides training data for"
```
Sources: `backend_api_python/app/services/strategy.py:109-140`(), `backend_api_python/app/services/analysis_memory.py:52-150`(), `backend_api_python/app/services/ai_calibration.py:67-85`().

## Health Checks and Heartbeats

Container orchestration health is tied directly to database state. The `worker_health.py` script [12-43]() is used by Docker health checks to verify that a specific worker role (e.g., `trading`) has updated its heartbeat in the `qd_worker_heartbeats` table within the last `N` seconds.

```sql
SELECT COUNT(*) FROM qd_worker_heartbeats 
WHERE role = %s AND status = 'running' 
AND heartbeat_at >= NOW() - (%s * INTERVAL '1 second')
```
Sources: `backend_api_python/app/commands/worker_health.py:30-43`().

---

# Page: Backend API Layer

# Backend API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [backend_api_python/app/openapi/__init__.py](backend_api_python/app/openapi/__init__.py)
- [backend_api_python/app/openapi/register.py](backend_api_python/app/openapi/register.py)
- [backend_api_python/app/openapi/tags.py](backend_api_python/app/openapi/tags.py)
- [backend_api_python/app/routes/__init__.py](backend_api_python/app/routes/__init__.py)
- [backend_api_python/app/routes/global_market.py](backend_api_python/app/routes/global_market.py)
- [backend_api_python/app/routes/policy.py](backend_api_python/app/routes/policy.py)
- [docs/agent/AGENT_ENVIRONMENT_DESIGN.md](docs/agent/AGENT_ENVIRONMENT_DESIGN.md)
- [docs/api/openapi.yaml](docs/api/openapi.yaml)
- [docs/deployment/CLOUD_DEPLOYMENT_CN.md](docs/deployment/CLOUD_DEPLOYMENT_CN.md)
- [docs/deployment/CLOUD_DEPLOYMENT_EN.md](docs/deployment/CLOUD_DEPLOYMENT_EN.md)

</details>



The Backend API Layer provides the primary interface for interacting with the QuantDinger system. It is built using **Flask** and served via **Gunicorn** in production [DEVELOPMENT.md:35-35](). The layer is architected into two distinct surfaces: the **Human Web API** (supporting the Vue SPA and mobile H5) and the **Agent Gateway** (optimized for LLM-based autonomous tools) [docs/api/openapi.yaml:2-3]().

## API Architecture Overview

The API is structured around **Flask Blueprints** which are registered centrally to ensure consistent routing and OpenAPI documentation [backend_api_python/app/openapi/register.py:2-6]().

### Dual API Surfaces

| Surface | Path Prefix | Security Scheme | Specification |
|:---|:---|:---|:---|
| **Human Web API** | `/api/*` | `HumanJWT` (Bearer) | `docs/api/openapi.yaml` |
| **Agent Gateway** | `/api/agent/v1/*` | `AgentToken` (qd_agent_xxx) | `docs/agent/agent-openapi.json` |

Sources: [docs/api/openapi.yaml:11-23](), [backend_api_python/app/openapi/register.py:5-6]()

### API Registration and Discovery
The `init_openapi` function initializes `flask-smorest` and mounts blueprints for the Human Web API [backend_api_python/app/openapi/__init__.py:29-30](). Blueprints are mapped to OpenAPI tags to provide a structured documentation experience in Swagger and ReDoc [backend_api_python/app/openapi/register.py:16-42]().

**API Entity Mapping**
The following diagram illustrates how high-level system concepts map to specific Python code entities within the API layer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Request"]
        B["API Specification"]
        C["Global Dashboard"]
    end

    subgraph "Code Entity Space"
        A --> D["app.routes.auth.auth_blp"]
        A --> E["app.routes.strategy.strategy_blp"]
        B --> F["docs/api/openapi.yaml"]
        B --> G["app.openapi.register.register_human_blueprints"]
        C --> H["app.routes.global_market.global_market_blp"]
    end

    D -- "JWT Auth" --> I["app.utils.auth.login_required"]
    E -- "CRUD Ops" --> J["qd_strategies_trading"]
    H -- "Cache Layer" --> K["app.data_providers.cached_or_compute"]
```
Sources: [backend_api_python/app/openapi/register.py:56-110](), [backend_api_python/app/routes/global_market.py:61-69](), [backend_api_python/app/utils/auth.py:29-29]()

## Response Conventions

QuantDinger enforces strict response envelopes to ensure predictability for both frontend parsers and AI agents.

### Envelope Structures

*   **Human Success (`HumanSuccessEnvelope`):** Uses `code: 1` for success and `msg: "success"` [docs/api/openapi.yaml:67-76]().
*   **Human Error (`HumanErrorEnvelope`):** Uses `code: 0` for errors [docs/api/openapi.yaml:80-86]().
*   **Agent Success (`AgentSuccessEnvelope`):** Uses `code: 0` for success and includes a `message` field [docs/api/openapi.yaml:92-100]().
*   **Agent Error (`AgentError`):** Includes a `retriable` boolean to assist LLM agents in error recovery [docs/api/openapi.yaml:104-115]().

### Pagination
Standardized pagination metadata is provided via `PaginationMeta`, including `page`, `page_size`, and `total` counts [docs/api/openapi.yaml:116-125]().

Sources: [docs/api/openapi.yaml:67-125]()

## Core Route Groups

The API is partitioned into logical groups, each handled by specific child pages:

### [Authentication, Users, and Billing](#3.1)
Handles user lifecycle, including `POST /api/auth/login` for JWT issuance, MFA/TOTP, and the USDT payment system [docs/api/openapi.yaml:17-18](), [backend_api_python/app/openapi/register.py:18-19]().

### [Strategy and Backtest Routes](#3.2)
Provides endpoints for strategy CRUD and backtesting via prefixes like `/api/backtest` and `/api/strategies` [backend_api_python/app/openapi/register.py:21-29]().

### [Market Data, Indicators, and Portfolio Routes](#3.3)
Exposes market data and technical indicators. Key routes include `/api/market` and `/api/global-market/overview` which utilize the `cached_or_compute` pattern to minimize upstream latency [backend_api_python/app/routes/global_market.py:61-70](), [backend_api_python/app/openapi/register.py:22-37]().

### [Quick Trade and Broker Routes](#3.4)
Manages manual trade execution via `/api/quick-trade` and broker-specific integrations for IBKR and Alpaca [backend_api_python/app/openapi/register.py:35-41](). It also provides capability discovery via `/api/policy/broker-market` [backend_api_python/app/routes/policy.py:18-20]().

### [Agent Gateway and MCP Server](#3.5)
The specialized `/api/agent/v1` surface designed for machine consumption, supporting tools and scoped tokens [docs/api/openapi.yaml:19-23](), [docs/agent/AGENT_ENVIRONMENT_DESIGN.md:97-103]().

## Data Flow: Request to Provider

The API layer acts as a thin orchestration tier. Most data-heavy routes follow a "Cache-First" pattern.

```mermaid
sequenceDiagram
    participant C as Client (Web/Agent)
    participant R as Blueprint Route
    participant P as Data Provider
    participant S as Cache (Redis)
    participant E as External API (Exchange/YF)

    C->>R: GET /api/global-market/overview
    R->>P: cached_or_compute("market_overview")
    P->>S: Check Cache
    alt Cache Miss
        S-->>P: None
        P->>E: Fetch Raw Data
        E-->>P: Raw JSON
        P->>S: Store Result (TTL)
    else Cache Hit
        S-->>P: Cached Data
    end
    P-->>R: Processed Data
    R-->>C: HumanSuccessEnvelope (data)
```
Sources: [backend_api_python/app/routes/global_market.py:33-40](), [backend_api_python/app/routes/global_market.py:67-70]()

## Policy and Capability Discovery
To avoid hard-coding broker rules in the UI, the API provides a policy matrix via `/api/policy/broker-market` [backend_api_python/app/routes/policy.py:18-19](). This exposes compatibility between brokers (e.g., Alpaca, IBKR), market types (e.g., USStock, Crypto), and available bot types (e.g., Grid, DCA) [backend_api_python/app/routes/policy.py:26-40]().

Sources: [backend_api_python/app/routes/policy.py:1-43]()

---

# Page: Authentication, Users, and Billing

# Authentication, Users, and Billing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/__init__.py](backend_api_python/app/__init__.py)
- [backend_api_python/app/config/settings.py](backend_api_python/app/config/settings.py)
- [backend_api_python/app/routes/auth.py](backend_api_python/app/routes/auth.py)
- [backend_api_python/app/routes/billing.py](backend_api_python/app/routes/billing.py)
- [backend_api_python/app/routes/dashboard.py](backend_api_python/app/routes/dashboard.py)
- [backend_api_python/app/routes/user.py](backend_api_python/app/routes/user.py)
- [backend_api_python/app/services/billing_config.py](backend_api_python/app/services/billing_config.py)
- [backend_api_python/app/services/billing_service.py](backend_api_python/app/services/billing_service.py)
- [backend_api_python/app/services/community_kpis.py](backend_api_python/app/services/community_kpis.py)
- [backend_api_python/app/services/live_trading/gate.py](backend_api_python/app/services/live_trading/gate.py)
- [backend_api_python/app/services/login_notify.py](backend_api_python/app/services/login_notify.py)
- [backend_api_python/app/services/mfa_service.py](backend_api_python/app/services/mfa_service.py)
- [backend_api_python/app/services/oauth_service.py](backend_api_python/app/services/oauth_service.py)
- [backend_api_python/app/services/security_service.py](backend_api_python/app/services/security_service.py)
- [backend_api_python/app/services/strategy_runtime/health.py](backend_api_python/app/services/strategy_runtime/health.py)
- [backend_api_python/app/services/strategy_runtime/state.py](backend_api_python/app/services/strategy_runtime/state.py)
- [backend_api_python/app/services/strategy_v2/market_data.py](backend_api_python/app/services/strategy_v2/market_data.py)
- [backend_api_python/app/services/usdt_payment/service.py](backend_api_python/app/services/usdt_payment/service.py)
- [backend_api_python/app/services/usdt_payment/watchers/evm.py](backend_api_python/app/services/usdt_payment/watchers/evm.py)
- [backend_api_python/app/services/usdt_payment_service.py](backend_api_python/app/services/usdt_payment_service.py)
- [backend_api_python/app/services/user_service.py](backend_api_python/app/services/user_service.py)
- [backend_api_python/app/utils/strategy_runtime_logs.py](backend_api_python/app/utils/strategy_runtime_logs.py)
- [backend_api_python/tests/test_db_log_noise_fixes.py](backend_api_python/tests/test_db_log_noise_fixes.py)
- [backend_api_python/tests/test_log_noise_reduction.py](backend_api_python/tests/test_log_noise_reduction.py)
- [backend_api_python/tests/test_strategy_runtime_health.py](backend_api_python/tests/test_strategy_runtime_health.py)
- [backend_api_python/tests/test_strategy_v2_market_data.py](backend_api_python/tests/test_strategy_v2_market_data.py)
- [backend_api_python/tests/test_usdt_payment_evm_watcher.py](backend_api_python/tests/test_usdt_payment_evm_watcher.py)

</details>



This page details the security infrastructure, user lifecycle management, and the credit-based billing system within QuantDinger. It covers the transition from legacy single-user mode to a multi-tenant architecture with robust authentication (JWT, MFA, OAuth) and an on-chain USDT payment gateway.

## Authentication and Security

QuantDinger employs a multi-layered authentication strategy managed primarily by the `security_service.py` and `auth_session.py` modules.

### Authentication Flow
The system supports three primary login methods:
1.  **Standard Login**: Username/password verification with optional Turnstile protection [backend_api_python/app/routes/auth.py:144-182]().
2.  **OAuth 2.0**: Integration with Google and GitHub, managed by the `OAuthService` [backend_api_python/app/services/oauth_service.py:27-35]().
3.  **Legacy/Single-User**: A fallback mode controlled by `SINGLE_USER_MODE=true` for local-only deployments [backend_api_python/app/routes/auth.py:36-38]().

### Multi-Factor Authentication (MFA)
The `MfaService` provides TOTP-based (Google Authenticator compatible) security [backend_api_python/app/services/mfa_service.py:1-6]().
*   **Storage**: Secrets are stored in the `qd_user_mfa` table, encrypted using `encrypt_credential_blob` [backend_api_python/app/services/mfa_service.py:136-156]().
*   **Challenges**: The system issues short-lived challenges in the `qd_mfa_challenges` table for high-risk actions or logins from new IPs [backend_api_python/app/services/mfa_service.py:94-107]().

### Cloudflare Turnstile Integration
To prevent brute-force attacks, the `SecurityService` validates Turnstile tokens before processing login or registration requests [backend_api_python/app/routes/auth.py:112-134](). It can also issue a `turnstile_clearance` cookie to reduce friction for legitimate users [backend_api_python/app/routes/auth.py:131-133]().

### Diagram: Authentication Entity Mapping
This diagram maps the logical authentication steps to the specific service methods and database tables.

```mermaid
sequenceDiagram
    participant Client
    participant AuthRoute as "auth.py (login)"
    participant SecuritySvc as "SecurityService"
    participant UserSvc as "UserService"
    participant DB as "PostgreSQL (qd_users)"

    Client->>AuthRoute: POST /login (credentials + turnstile_token)
    AuthRoute->>SecuritySvc: verify_turnstile_or_clearance()
    SecuritySvc-->>AuthRoute: OK
    AuthRoute->>SecuritySvc: check_login_allowed(username, ip)
    AuthRoute->>UserSvc: authenticate(username, password)
    UserSvc->>DB: SELECT password_hash FROM qd_users
    UserSvc-->>AuthRoute: User Object
    AuthRoute->>AuthRoute: issue_login_token()
    AuthRoute-->>Client: JWT + UserInfo
```
**Sources:** [backend_api_python/app/routes/auth.py:144-210](), [backend_api_python/app/services/user_service.py:60-128](), [backend_api_python/app/services/security_service.py:1-20]().

---

## User Lifecycle and Roles

The `UserService` handles the transition from First Time User Experience (FTUE) to active trading.

### Roles and Permissions
QuantDinger uses a hierarchical RBAC (Role-Based Access Control) model [backend_api_python/app/services/user_service.py:68-76]():

| Role | Permissions |
| :--- | :--- |
| `viewer` | Dashboard access, read-only viewing. |
| `user` | Indicators, backtesting, strategy execution, portfolio management. |
| `manager` | All `user` perms + system settings management. |
| `admin` | Full system control, user management, and broker credential access. |

### First Time User Experience (FTUE)
Upon first login, the system performs several "bootstrap" actions:
*   **Admin Creation**: Automatically ensures an admin user exists based on `ADMIN_USER` and `ADMIN_PASSWORD` env vars [backend_api_python/app/__init__.py:112-115]().
*   **Watchlist Seeding**: Inserts a default set of symbols (BTC, ETH, AAPL, etc.) into `qd_watchlist` for the new user [backend_api_python/app/services/user_service.py:40-58]().
*   **Password Enforcement**: If the default `123456` password is used, the `must_change_initial_password` flag is set to true [backend_api_python/app/routes/auth.py:51-58]().

### Token Versioning
To support global logout or security revocations, the system tracks `password_changed_at`. JWTs are validated against this timestamp; if the password is changed, older tokens become invalid [backend_api_python/app/services/user_service.py:78-109]().

**Sources:** [backend_api_python/app/services/user_service.py:60-110](), [backend_api_python/app/routes/user.py:50-84]().

---

## Billing and Credits

The `BillingService` manages the internal economy of QuantDinger. Billing is disabled by default and can be activated via `BILLING_ENABLED=true` [backend_api_python/app/services/billing_service.py:45-49]().

### Credit System
*   **Consumption**: Features like AI strategy generation or backtesting can be assigned a cost in credits [backend_api_python/app/services/billing_service.py:50-54]().
*   **VIP Tiers**: Users can hold VIP status with an expiration date stored in `qd_users.vip_expires_at` [backend_api_python/app/services/billing_service.py:75-108]().
*   **Membership Plans**: Supports `monthly`, `yearly`, and `lifetime` plans. Lifetime members receive a recurring monthly credit stipend [backend_api_python/app/services/billing_service.py:111-120]().

### USDT On-Chain Payment System
QuantDinger includes a self-hosted USDT payment gateway that reconciles on-chain transfers with internal user credits.

| Component | Responsibility |
| :--- | :--- |
| `UsdtPaymentService` | Manages order creation and business logic [backend_api_python/app/services/usdt_payment/service.py:10-15](). |
| `UsdtOrderWorker` | Background process that polls for on-chain confirmations [backend_api_python/app/services/usdt_payment/service.py:11](). |
| `EVM Watcher` | Reconciles BEP20 (BSC) and ERC20 (Ethereum) transfers via JSON-RPC fallback or Etherscan API [backend_api_python/app/services/usdt_payment/watchers/evm.py:1-32](). |

### Diagram: USDT Payment Data Flow
This diagram shows how an on-chain transaction is reconciled to grant user credits.

```mermaid
graph TD
    subgraph "External Blockchain"
        TX["USDT Transfer (BEP20/ERC20)"]
    end

    subgraph "QuantDinger Backend"
        Watcher["evm.py (Watcher)"]
        Worker["UsdtOrderWorker"]
        Svc["BillingService"]
        DB[("PostgreSQL")]
    end

    TX -- "Detected via eth_getLogs" --> Watcher
    Watcher -- "IncomingTransfer" --> Worker
    Worker -- "Verify Amount/Address" --> DB
    Worker -- "fulfillment_ref" --> Svc
    Svc -- "UPDATE qd_users SET credits += X" --> DB
```
**Sources:** [backend_api_python/app/services/usdt_payment/watchers/evm.py:66-88](), [backend_api_python/app/services/billing_service.py:122-135](), [backend_api_python/app/services/usdt_payment/service.py:1-15]().

### Implementation Details: EVM Reconciliation
The EVM watcher prioritizes public JSON-RPC `eth_getLogs` for BSC (BEP20) to avoid Etherscan API limitations [backend_api_python/app/services/usdt_payment/watchers/evm.py:107-125](). It calculates the block lookback window based on average block times (e.g., ~0.75s for BSC post-Maxwell) [backend_api_python/app/services/usdt_payment/watchers/evm.py:92-99]().

**Sources:** [backend_api_python/app/services/billing_service.py:20-56](), [backend_api_python/app/services/usdt_payment/watchers/evm.py:1-140]().

---

# Page: Strategy and Backtest Routes

# Strategy and Backtest Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/routes/backtest_center.py](backend_api_python/app/routes/backtest_center.py)
- [backend_api_python/app/routes/script_source_routes.py](backend_api_python/app/routes/script_source_routes.py)
- [backend_api_python/app/routes/strategy.py](backend_api_python/app/routes/strategy.py)
- [backend_api_python/app/routes/strategy_logs_routes.py](backend_api_python/app/routes/strategy_logs_routes.py)
- [backend_api_python/app/routes/strategy_review_routes.py](backend_api_python/app/routes/strategy_review_routes.py)
- [backend_api_python/app/services/backtest_limits.py](backend_api_python/app/services/backtest_limits.py)
- [backend_api_python/app/services/pending_order_worker.py](backend_api_python/app/services/pending_order_worker.py)
- [backend_api_python/app/services/strategy.py](backend_api_python/app/services/strategy.py)
- [backend_api_python/app/services/strategy_lifecycle.py](backend_api_python/app/services/strategy_lifecycle.py)
- [backend_api_python/app/services/trading_executor.py](backend_api_python/app/services/trading_executor.py)
- [backend_api_python/migrations/init.sql](backend_api_python/migrations/init.sql)
- [backend_api_python/tests/test_backtest_limits.py](backend_api_python/tests/test_backtest_limits.py)
- [backend_api_python/tests/test_strategy_lifecycle.py](backend_api_python/tests/test_strategy_lifecycle.py)

</details>



This page details the HTTP endpoints and underlying services responsible for the strategy lifecycle—from script authoring and AI generation to backtesting and live execution management. These routes interface primarily with the `StrategyService`, `TradingExecutor`, and `StrategyV2BacktestService`.

## Strategy Lifecycle Management

The system manages strategies through the `qd_strategies_trading` table [migrations/init.sql:194-224](). The lifecycle is governed by the `TradingExecutor`, which supervises dedicated worker threads for each active strategy [backend_api_python/app/services/trading_executor.py:51-58]().

### CRUD and Configuration
Strategies are managed via the `/strategies` blueprint [backend_api_python/app/routes/strategy.py:13]().
*   **List/Get**: Returns enriched strategy rows including `runtime_health` and daily PnL metrics [backend_api_python/app/routes/strategy.py:76-99]().
*   **Create/Update**: Validates investment amounts (Min $10, Max $1M) [backend_api_python/app/services/strategy.py:14-15]() and rejects inline exchange secrets to enforce the use of credential IDs [backend_api_python/app/services/strategy.py:71-78]().
*   **Delete**: Permitted only if the strategy is not currently running in the `TradingExecutor` [backend_api_python/app/routes/strategy.py:135-136]().

### Start/Stop Logic
The transition from a "stopped" to "running" state involves a preflight check to prevent execution conflicts.

| Endpoint | Logic | Key Components |
| :--- | :--- | :--- |
| `/start` | Performs `_preflight_live_strategy` to check for symbol/direction conflicts on the same account [backend_api_python/app/services/trading_executor.py:96-123](). Spawns a `threading.Thread` [backend_api_python/app/services/trading_executor.py:79-85](). | `TradingExecutor.start_strategy` |
| `/stop` | Signals the thread to exit and optionally flattens positions if `close_positions` is requested [backend_api_python/app/routes/strategy.py:173-181](). | `TradingExecutor.stop_strategy_with_policy` |

### Auto-Stop System
The system implements a safety "circuit breaker" that automatically moves a strategy to `stopped` status in the database and terminates its thread if fatal exchange errors (e.g., `401 Unauthorized`, `Invalid API Key`) or repeated connectivity failures occur [backend_api_python/app/services/strategy_lifecycle.py:23-72]().

**Sources:**
* `backend_api_python/app/routes/strategy.py`
* `backend_api_python/app/services/trading_executor.py`
* `backend_api_python/app/services/strategy_lifecycle.py`

---

## Backtest Center

The Backtest Center provides high-performance simulation using the `StrategyV2BacktestService` [backend_api_python/app/routes/backtest_center.py:41-45]().

### Backtest Execution Flow
The system bridges natural language requirements (timeframes, markets) to code entities (data fetchers, repositories) via a strict validation layer.

**Backtest Submission Pipeline:**
1.  **Preparation**: Parses `startDate`, `endDate`, and `params`.
2.  **Billing**: Checks user credits via `BillingService`. Backtests consume credits based on the `backtest` feature cost [backend_api_python/app/routes/backtest_center.py:121-140]().
3.  **Range Validation**: Enforces data provider limits (e.g., 1-minute data is often capped at 30 days) [backend_api_python/app/services/backtest_limits.py:43-53]().
4.  **Execution**: Runs the strategy in a sandbox, returning PnL, drawdowns, and trade logs.

### Range Policy and Metadata
To prevent engine overload and upstream data provider 400 errors, the `BacktestRangePolicy` defines the maximum allowable window per timeframe and market [backend_api_python/app/services/backtest_limits.py:37-41]().

**Entity Mapping: Natural Language to Code**
The following diagram illustrates how user-facing backtest parameters map to internal validation logic and data entities.

```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        UI_TF["'15m' Timeframe"]
        UI_MKT["'US Stock' Market"]
        UI_DATE["Date Range (e.g. 1 Year)"]
    end

    subgraph "Code Entity Space"
        BRP["BacktestRangePolicy [backtest_limits.py]"]
        VBR["validate_backtest_range()"]
        DSF["DataSourceFactory.normalize_market()"]
        SVB["StrategyV2BacktestService.run()"]
    end

    UI_TF --> VBR
    UI_MKT --> DSF
    DSF --> BRP
    UI_DATE --> VBR
    VBR -->|Check Policy| BRP
    BRP -->|Return Limit| VBR
    VBR -->|Success| SVB
```

**Sources:**
* `backend_api_python/app/routes/backtest_center.py`
* `backend_api_python/app/services/backtest_limits.py`
* `backend_api_python/app/services/strategy_v2/service.py`

---

## Script and Source Management

The system maintains a library of script sources in the `qd_script_sources` table. These are distinct from "Deployed Strategies" in that they represent the raw Python source code and metadata.

### Compilation and Verification
The `/strategies/script-sources/compile` route uses `compile_strategy_v2` to extract a `StrategyManifest` from the Python code [backend_api_python/app/routes/script_source_routes.py:162-163](). This manifest identifies:
*   Required markets and symbols.
*   Primary execution frequency.
*   User-defined parameters (`@param` syntax).
*   Indicator warmup requirements [backend_api_python/app/routes/script_source_routes.py:164-168]().

### Strategy Review Reports
The system can generate AI-assisted review reports for live strategies by analyzing factual trade records from the database [backend_api_python/app/routes/strategy_review_routes.py:89-90]().
*   **Rule-based**: Basic statistical analysis of trades.
*   **AI-assisted**: Uses LLMs to provide qualitative feedback on strategy performance. This requires `ai_review` credits [backend_api_python/app/routes/strategy_review_routes.py:25-28]().

**Code Entity Association: Source to Execution**

```mermaid
graph LR
    subgraph "Authoring (Source Space)"
        SS["qd_script_sources"]
        CSS["compile_strategy_v2()"]
        SM["StrategyManifest"]
    end

    subgraph "Deployment (Live Space)"
        QST["qd_strategies_trading"]
        TE["TradingExecutor"]
        POW["PendingOrderWorker"]
    end

    SS -->|Compile| CSS
    CSS -->|Extract| SM
    SM -->|Deploy| QST
    QST -->|Run| TE
    TE -->|Generate Signals| POW
```

**Sources:**
* `backend_api_python/app/routes/script_source_routes.py`
* `backend_api_python/app/routes/strategy_review_routes.py`
* `backend_api_python/app/services/strategy_v2/__init__.py`

---

## Runtime Logs and Observability

Strategy runtime logs are persisted in `qd_strategy_logs` [backend_api_python/app/routes/strategy_logs_routes.py:49]().

*   **Log Retrieval**: The `/strategies/logs` endpoint fetches the latest logs for a specific strategy ID [backend_api_python/app/routes/strategy_logs_routes.py:29-31]().
*   **Level Normalization**: To prevent UI "noise," certain expected rejections (like direction mode violations) are downgraded from `error` to `warning` [backend_api_python/app/routes/strategy_logs_routes.py:19-26]().
*   **Filtering**: High-frequency "tick price" logs are filtered out of the API response to maintain performance [backend_api_python/app/routes/strategy_logs_routes.py:65-66]().

**Sources:**
* `backend_api_python/app/routes/strategy_logs_routes.py`
* `backend_api_python/app/utils/strategy_runtime_logs.py`

---

# Page: Market Data, Indicators, and Portfolio Routes

# Market Data, Indicators, and Portfolio Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/data_sources/asia_stock_kline.py](backend_api_python/app/data_sources/asia_stock_kline.py)
- [backend_api_python/app/data_sources/factory.py](backend_api_python/app/data_sources/factory.py)
- [backend_api_python/app/markets/registry.py](backend_api_python/app/markets/registry.py)
- [backend_api_python/app/routes/__init__.py](backend_api_python/app/routes/__init__.py)
- [backend_api_python/app/routes/global_market.py](backend_api_python/app/routes/global_market.py)
- [backend_api_python/app/routes/indicator.py](backend_api_python/app/routes/indicator.py)
- [backend_api_python/app/routes/kline.py](backend_api_python/app/routes/kline.py)
- [backend_api_python/app/routes/market.py](backend_api_python/app/routes/market.py)
- [backend_api_python/app/routes/portfolio.py](backend_api_python/app/routes/portfolio.py)
- [backend_api_python/app/services/ai_report_pdf.py](backend_api_python/app/services/ai_report_pdf.py)
- [backend_api_python/app/services/broker_market_policy.py](backend_api_python/app/services/broker_market_policy.py)
- [backend_api_python/app/services/community_service.py](backend_api_python/app/services/community_service.py)
- [backend_api_python/app/services/exchange_execution.py](backend_api_python/app/services/exchange_execution.py)
- [backend_api_python/app/services/indicator_params.py](backend_api_python/app/services/indicator_params.py)
- [backend_api_python/app/services/indicator_workspace.py](backend_api_python/app/services/indicator_workspace.py)
- [backend_api_python/app/services/market/symbol_search.py](backend_api_python/app/services/market/symbol_search.py)
- [backend_api_python/app/services/market/watchlist.py](backend_api_python/app/services/market/watchlist.py)
- [backend_api_python/app/services/signal_notifier.py](backend_api_python/app/services/signal_notifier.py)
- [backend_api_python/app/services/strategy_review.py](backend_api_python/app/services/strategy_review.py)
- [backend_api_python/tests/test_broker_market_policy.py](backend_api_python/tests/test_broker_market_policy.py)
- [backend_api_python/tests/test_community_schema_migration.py](backend_api_python/tests/test_community_schema_migration.py)
- [backend_api_python/tests/test_strategy_deployment_payload.py](backend_api_python/tests/test_strategy_deployment_payload.py)
- [backend_api_python/tests/test_watchlist_symbol_validation.py](backend_api_python/tests/test_watchlist_symbol_validation.py)

</details>



This section covers the API routes and backend services responsible for delivering real-time and historical market data, managing technical indicators (including AI-assisted generation), and providing portfolio monitoring for both manual and automated positions.

## 1. Market Data Architecture

QuantDinger employs a multi-tier market data architecture to ensure resilience across various asset classes (Crypto, US/CN/HK Stocks, Forex, Futures).

### 1.1 Data Source Factory
The `DataSourceFactory` [backend_api_python/app/data_sources/factory.py:71-75]() is the central dispatcher. It maps a normalized market category to a specific implementation of `BaseDataSource`.

*   **Normalization**: Market strings are normalized (e.g., "us_stock" -> "USStock") to ensure consistent routing [backend_api_python/app/data_sources/factory.py:102-140]().
*   **Provider Fallback**: For Asian stocks (CN/HK), the system uses a tiered fallback strategy: Twelve Data (Paid) → Tencent (Free Daily) → yfinance → AkShare [backend_api_python/app/data_sources/asia_stock_kline.py:4-14]().

### 1.2 K-Line (OHLCV) Service
The `/api/kline` endpoint [backend_api_python/app/routes/kline.py:64-65]() provides historical price bars. To protect backend resources, it utilizes a `guarded_cached` pattern [backend_api_python/app/routes/kline.py:115-131]() which enforces:
*   **TTL Management**: Dynamic cache expiration based on timeframe (e.g., 1m = 3s TTL, 1D = 30s TTL) [backend_api_python/app/routes/kline.py:21-37]().
*   **Concurrency Limits**: Prevents "thundering herd" issues by limiting simultaneous requests for the same symbol [backend_api_python/app/routes/kline.py:40-61]().

**Market Data Flow Diagram**

```mermaid
graph TD
    Client["Frontend/Agent"] -- "GET /api/kline" --> KRoute["kline.py:get_kline"]
    KRoute -- "guarded_cached" --> KService["KlineService"]
    KService -- "get_source(market)" --> DSFactory["DataSourceFactory"]
    
    subgraph Providers ["Data Sources"]
        DSFactory --> CryptoDS["CryptoDataSource (CCXT)"]
        DSFactory --> USStockDS["USStockDataSource (yfinance/TwelveData)"]
        DSFactory --> AsiaDS["AsiaStockKline (Tencent/AkShare)"]
    end
    
    AsiaDS -- "Fallback" --> TD["TwelveData"]
    AsiaDS -- "Fallback" --> TNC["Tencent fqkline"]
    AsiaDS -- "Fallback" --> AK["AkShare"]
```
Sources: [backend_api_python/app/routes/kline.py:64-162](), [backend_api_python/app/data_sources/factory.py:143-205](), [backend_api_python/app/data_sources/asia_stock_kline.py:4-14]()

## 2. Technical Indicators and IDE

The Indicator subsystem supports local development via an IDE, version control, and AI-assisted code generation.

### 2.1 Indicator Contract and Parsing
Indicators are defined in Python. The `IndicatorParamsParser` [backend_api_python/app/services/indicator_params.py:14-15]() extracts metadata and user-adjustable parameters using the `# @param` syntax:
*   **Grammar**: Supports `int`, `float`, `bool`, and `str` [backend_api_python/app/services/indicator_params.py:17-20]().
*   **Sweep Support**: Can parse `range=lo:hi:step` or `values=a,b,c` for optimization [backend_api_python/app/services/indicator_params.py:25-26]().

### 2.2 AI Generation and Repair
The `/api/indicator/ai-generate` [backend_api_python/app/routes/indicator.py:533]() and `/api/indicator/ai-repair` [backend_api_python/app/routes/indicator.py:633]() routes bridge natural language to executable code.
1.  **Generation**: Uses `INDICATOR_GENERATION_CONTRACT` to prompt the LLM for code containing `my_indicator_name` and logic [backend_api_python/app/routes/indicator.py:24-27]().
2.  **Validation**: Generated code is passed to `validate_indicator_code` [backend_api_python/app/services/indicator_validation.py](), which runs the code against a `mock_df` to ensure it produces the expected `output` dictionary [backend_api_python/app/routes/indicator.py:133-138]().

**Natural Language to Indicator Code Flow**

```mermaid
sequenceDiagram
    participant User
    participant Route as indicator.py:ai_generate
    participant LLM as LLMService
    participant Val as indicator_validation.py:validate_indicator_code
    
    User->>Route: "Create a 20-period SMA"
    Route->>LLM: Prompt + INDICATOR_GENERATION_CONTRACT
    LLM-->>Route: Python Code String
    Route->>Val: Execution Test (mock_df)
    Val-->>Route: Validation Result (Success/Fail)
    Route-->>User: Validated Code + Preview Data
```
Sources: [backend_api_python/app/routes/indicator.py:533-630](), [backend_api_python/app/services/indicator_params.py:29-82](), [backend_api_python/app/services/indicator_validation.py:37-42]()

## 3. Portfolio and Watchlist Management

QuantDinger tracks two types of holdings: manual positions (user-entered) and strategy-managed positions.

### 3.1 Manual Positions
The `/api/portfolio/positions` routes [backend_api_python/app/routes/portfolio.py:80-146]() manage the `qd_manual_positions` table.
*   **Enrichment**: When positions are fetched, the system calls `fetch_price_map` [backend_api_python/app/services/portfolio/pricing.py]() to get real-time prices and calculate unrealized PnL, market value, and cost basis [backend_api_python/app/routes/portfolio.py:138-140]().
*   **Normalization**: Crypto symbols are normalized (e.g., `BTC` -> `BTC/USDT`) via `normalize_crypto_symbol` to prevent duplicate entries for the same asset [backend_api_python/app/routes/portfolio.py:174-176]().

### 3.2 Watchlists
Watchlists provide the foundation for the global market dashboard.
*   **Symbol Search**: The `/api/market/symbols/search` route [backend_api_python/app/routes/market.py:157-172]() provides lightweight lookup across markets.
*   **Visibility**: Market types (Crypto, USStock, etc.) are filtered through `filter_market_items` based on the `ENABLED_MARKETS` configuration [backend_api_python/app/routes/market.py:128-129]().

Sources: [backend_api_python/app/routes/portfolio.py:80-146](), [backend_api_python/app/routes/market.py:77-129](), [backend_api_python/app/services/symbol_name.py:22-23]()

## 4. Strategy Review and Reporting

The `StrategyReviewService` [backend_api_python/app/services/strategy_review.py:78-79]() generates post-trade analysis reports.

*   **Data Aggregation**: Combines trade records (`_load_trades`), current positions, and strategy logs [backend_api_python/app/services/strategy_review.py:106-109]().
*   **AI Insights**: If enabled, the report is sent to the `LLMService` to generate a qualitative diagnosis and recommendations [backend_api_python/app/services/strategy_review.py:161-165]().
*   **Export**: Reports can be rendered as PDFs using `build_ai_report_pdf` [backend_api_python/app/services/ai_report_pdf.py:163](), which includes CJK font support for international users [backend_api_python/app/services/ai_report_pdf.py:30-62]().

Sources: [backend_api_python/app/services/strategy_review.py:84-181](), [backend_api_python/app/services/ai_report_pdf.py:163-204]()

## 5. Community Marketplace

The `CommunityService` [backend_api_python/app/services/community_service.py:116-117]() manages the publication and discovery of indicators and strategies.

*   **Ranking**: The marketplace supports a `score` sort, which is a composite metric derived from backtest results (KPIs) via `fetch_market_asset_kpis` [backend_api_python/app/services/community_service.py:142-155]().
*   **Revenue Split**: The system calculates platform fees and seller proceeds using `_split_marketplace_amounts` based on the `MARKETPLACE_PLATFORM_FEE_RATE` environment variable [backend_api_python/app/services/community_service.py:108-113]().

Sources: [backend_api_python/app/services/community_service.py:81-113](), [backend_api_python/app/services/community_service.py:125-163]()

---

# Page: Quick Trade and Broker Routes

# Quick Trade and Broker Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/routes/alpaca.py](backend_api_python/app/routes/alpaca.py)
- [backend_api_python/app/routes/community.py](backend_api_python/app/routes/community.py)
- [backend_api_python/app/routes/credentials.py](backend_api_python/app/routes/credentials.py)
- [backend_api_python/app/routes/ibkr.py](backend_api_python/app/routes/ibkr.py)
- [backend_api_python/app/routes/quick_trade.py](backend_api_python/app/routes/quick_trade.py)
- [backend_api_python/app/services/alpaca_trading/README.md](backend_api_python/app/services/alpaca_trading/README.md)
- [backend_api_python/app/services/alpaca_trading/__init__.py](backend_api_python/app/services/alpaca_trading/__init__.py)
- [backend_api_python/app/services/alpaca_trading/symbols.py](backend_api_python/app/services/alpaca_trading/symbols.py)
- [backend_api_python/app/services/live_trading/execution.py](backend_api_python/app/services/live_trading/execution.py)
- [backend_api_python/app/services/live_trading/factory.py](backend_api_python/app/services/live_trading/factory.py)
- [backend_api_python/app/services/live_trading/spot_sizing.py](backend_api_python/app/services/live_trading/spot_sizing.py)
- [backend_api_python/app/services/live_trading/symbols.py](backend_api_python/app/services/live_trading/symbols.py)
- [backend_api_python/app/utils/auth.py](backend_api_python/app/utils/auth.py)
- [backend_api_python/app/utils/broker_session.py](backend_api_python/app/utils/broker_session.py)
- [backend_api_python/app/utils/credential_crypto.py](backend_api_python/app/utils/credential_crypto.py)
- [backend_api_python/docker-entrypoint.sh](backend_api_python/docker-entrypoint.sh)
- [backend_api_python/tests/test_quick_trade_parse_positions.py](backend_api_python/tests/test_quick_trade_parse_positions.py)

</details>



The Quick Trade and Broker Routes layer provides the interface for manual, discretionary trading and the management of exchange credentials. It bridges the gap between AI-driven analysis and immediate execution, allowing users to place orders without the overhead of creating a full strategy. This layer also handles the multi-tenant isolation of stateful broker connections (IBKR, Alpaca) and enforces compatibility policies across different market types.

## Quick Trade System

Quick Trade allows for immediate order placement directly from the UI or AI analysis pages. It supports market and limit orders, position closing, and real-time balance/position fetching.

### Data Flow and Execution
When a user submits a quick trade, the request flows through `quick_trade_blp` to the `place_order` endpoint. The system performs the following steps:
1.  **Credential Retrieval**: Fetches and decrypts the user's exchange credentials from the `qd_exchange_credentials` table [backend_api_python/app/routes/quick_trade.py:34]().
2.  **Client Instantiation**: Uses `create_exchange_client` to generate a transient exchange client [backend_api_python/app/routes/quick_trade.py:34]().
3.  **Quantity Conversion**: If the user specifies an amount in USDT, the system converts it to the base asset quantity using `_convert_usdt_to_base_qty`, which fetches the latest ticker price from the exchange [backend_api_python/app/routes/quick_trade.py:60-162]().
4.  **Order Execution**: Calls `place_order_from_signal` to translate the request into an exchange-specific API call [backend_api_python/app/services/live_trading/execution.py:96-106]().

### Position Parsing Logic
Because different exchanges return position data in varying formats (e.g., Binance "BOTH" vs OKX "net"), the system uses `_infer_position_side_from_row` to normalize the data into a standard "long" or "short" representation [backend_api_python/tests/test_quick_trade_parse_positions.py:8-60]().

**Sources:**
- [backend_api_python/app/routes/quick_trade.py:1-54]()
- [backend_api_python/app/services/live_trading/execution.py:96-190]()
- [backend_api_python/tests/test_quick_trade_parse_positions.py:1-190]()

---

## Broker Routes and Session Management

Unlike crypto exchanges which are typically stateless REST-based integrations, traditional brokers like Interactive Brokers (IBKR) often require stateful connections (e.g., TWS/Gateway sockets).

### Multi-Tenancy via BrokerSessionRegistry
To prevent cross-user order leakage in SaaS deployments, QuantDinger uses the `BrokerSessionRegistry`. This class maintains a thread-safe map of `(user_id, broker_name)` to active client instances [backend_api_python/app/utils/broker_session.py:31-51]().

- **IBKR**: Managed via `ibkr_blp`. Connections are established to a local or remote TWS/Gateway instance using `IBKRClient` [backend_api_python/app/routes/ibkr.py:21-92]().
- **Alpaca**: Managed via `alpaca_blp`. While Alpaca is REST-based, the registry is used to cache authenticated sessions for performance [backend_api_python/app/routes/alpaca.py:25-28]().

### Connection Lifecycle
1.  **Connect**: User provides credentials/host details; a client is created and stored in the registry [backend_api_python/app/routes/ibkr.py:67-95]().
2.  **Status**: Routes like `/api/ibkr/status` check the registry for an active, connected client [backend_api_python/app/routes/ibkr.py:47-58]().
3.  **Disconnect**: Explicitly removes the client from the registry and calls its `disconnect()` method [backend_api_python/app/utils/broker_session.py:95-108]().

**Sources:**
- [backend_api_python/app/utils/broker_session.py:1-117]()
- [backend_api_python/app/routes/ibkr.py:1-105]()
- [backend_api_python/app/routes/alpaca.py:1-200]()

---

## Credential Management and Security

All trading credentials (API keys, secrets, passphrases) are stored in the `qd_exchange_credentials` table.

### Encryption
Sensitive fields are stored as Fernet-encrypted blobs using a `CREDENTIAL_ENCRYPTION_KEY` [backend_api_python/app/routes/credentials.py:22](). This key is independent of the JWT `SECRET_KEY` to allow for independent rotation [backend_api_python/docker-entrypoint.sh:89-102]().

### Validation and Probing
When a user adds a new credential, the system performs a "probe" to ensure the keys have the necessary permissions (e.g., `get_account`, `get_balance`) before saving [backend_api_python/app/routes/credentials.py:137-156]().

### Egress IP Detection
To facilitate IP whitelisting on exchanges, the `/api/credentials/egress-ip` route provides the public IPv4 and IPv6 addresses of the API server [backend_api_python/app/routes/credentials.py:172-191]().

**Sources:**
- [backend_api_python/app/routes/credentials.py:1-191]()
- [backend_api_python/app/utils/credential_crypto.py:1-30]()
- [backend_api_python/docker-entrypoint.sh:89-102]()

---

## Broker-Market Compatibility Matrix

The `factory.py` and `capabilities.py` modules enforce which environments and market types are supported per broker.

| Broker/Exchange | Supported Environments | Market Scopes | Notes |
| :--- | :--- | :--- | :--- |
| **Binance** | Live, Demo | Spot, Swap | [backend_api_python/app/services/live_trading/factory.py:139]() |
| **OKX** | Live, Demo | Spot, Swap | [backend_api_python/app/services/live_trading/factory.py:140]() |
| **Gate.io** | Live, Testnet | Spot, Swap | [backend_api_python/app/services/live_trading/factory.py:143]() |
| **HTX** | Live | Spot, Swap | Demo not supported [backend_api_python/app/services/live_trading/factory.py:148]() |
| **IBKR** | Live, Paper | US Stocks, Futures | Requires local TWS/Gateway [backend_api_python/app/routes/ibkr.py:75]() |
| **Alpaca** | Live, Paper | US Stocks, Crypto | REST-based [backend_api_python/app/routes/alpaca.py:4]() |

### Local Desktop Broker Policy
For security and architectural reasons, local desktop brokers (like IBKR) may be restricted in cloud deployments. The `desktop-brokers-policy` route communicates these restrictions to the frontend [backend_api_python/app/routes/credentials.py:37-56]().

**Sources:**
- [backend_api_python/app/services/live_trading/factory.py:80-153]()
- [backend_api_python/app/routes/credentials.py:37-56]()

---

## System Integration Diagrams

### Quick Trade Order Flow
The following diagram illustrates the path of a manual order from the API layer to the exchange.

```mermaid
graph TD
    subgraph "API Layer"
        QT_ROUTE["quick_trade.py:place_order"]
        EXEC_SVC["execution.py:place_order_from_signal"]
    end

    subgraph "Service Layer"
        CRED_VAL["credentials.py:decrypt_credential_blob"]
        FACT["factory.py:create_client"]
        SPOT_SIZ["spot_sizing.py:clamp_spot_close_quantity"]
    end

    subgraph "External"
        EXCH["Exchange API (Binance/OKX/etc)"]
    end

    QT_ROUTE -->|1. Get Creds| CRED_VAL
    QT_ROUTE -->|2. Create Client| FACT
    QT_ROUTE -->|3. Route Signal| EXEC_SVC
    EXEC_SVC -->|4. Normalize Size| SPOT_SIZ
    EXEC_SVC -->|5. Request| EXCH
```
**Sources:**
- [backend_api_python/app/routes/quick_trade.py:34]()
- [backend_api_python/app/services/live_trading/execution.py:96-137]()
- [backend_api_python/app/services/live_trading/factory.py:212]()

### Multi-Tenant Broker Session Management
This diagram shows how `BrokerSessionRegistry` isolates stateful connections between different users.

```mermaid
graph LR
    subgraph "Flask Request Context"
        U1["User 1 (g.user_id=101)"]
        U2["User 2 (g.user_id=102)"]
    end

    subgraph "BrokerSessionRegistry (ibkr)"
        REG["_clients: Dict[Tuple[int, str], Any]"]
    end

    subgraph "Active Connections"
        CONN1["IBKRClient (Account A)"]
        CONN2["IBKRClient (Account B)"]
    end

    U1 -->|get/set| REG
    U2 -->|get/set| REG
    REG -->|Key: (101, 'ibkr')| CONN1
    REG -->|Key: (102, 'ibkr')| CONN2
```
**Sources:**
- [backend_api_python/app/utils/broker_session.py:31-68]()
- [backend_api_python/app/routes/ibkr.py:24-42]()

---

# Page: Agent Gateway and MCP Server

# Agent Gateway and MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/routes/agent_v1/__init__.py](backend_api_python/app/routes/agent_v1/__init__.py)
- [backend_api_python/app/routes/agent_v1/_helpers.py](backend_api_python/app/routes/agent_v1/_helpers.py)
- [backend_api_python/app/routes/agent_v1/_security.py](backend_api_python/app/routes/agent_v1/_security.py)
- [backend_api_python/app/routes/agent_v1/admin.py](backend_api_python/app/routes/agent_v1/admin.py)
- [backend_api_python/app/routes/agent_v1/backtests.py](backend_api_python/app/routes/agent_v1/backtests.py)
- [backend_api_python/app/routes/agent_v1/quick_trade.py](backend_api_python/app/routes/agent_v1/quick_trade.py)
- [backend_api_python/app/routes/agent_v1/runtime.py](backend_api_python/app/routes/agent_v1/runtime.py)
- [backend_api_python/app/routes/agent_v1/strategies.py](backend_api_python/app/routes/agent_v1/strategies.py)
- [backend_api_python/app/routes/agent_v1/strategy_sources.py](backend_api_python/app/routes/agent_v1/strategy_sources.py)
- [backend_api_python/tests/test_agent_strategy_sources.py](backend_api_python/tests/test_agent_strategy_sources.py)
- [backend_api_python/tests/test_initial_password_policy.py](backend_api_python/tests/test_initial_password_policy.py)
- [docs/agent/AGENT_QUICKSTART.md](docs/agent/AGENT_QUICKSTART.md)
- [docs/agent/AI_INTEGRATION_DESIGN.md](docs/agent/AI_INTEGRATION_DESIGN.md)
- [docs/agent/MCP_SETUP.md](docs/agent/MCP_SETUP.md)
- [docs/agent/agent-openapi.json](docs/agent/agent-openapi.json)
- [docs/agent/cursor-mcp.example.json](docs/agent/cursor-mcp.example.json)
- [docs/deployment/INSTALL_TROUBLESHOOTING.md](docs/deployment/INSTALL_TROUBLESHOOTING.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [mcp_server/.dockerignore](mcp_server/.dockerignore)
- [mcp_server/Dockerfile](mcp_server/Dockerfile)
- [mcp_server/LICENSE](mcp_server/LICENSE)
- [mcp_server/README.md](mcp_server/README.md)
- [mcp_server/RELEASE.md](mcp_server/RELEASE.md)
- [mcp_server/pyproject.toml](mcp_server/pyproject.toml)
- [mcp_server/railway.json](mcp_server/railway.json)
- [mcp_server/src/quantdinger_mcp/security.py](mcp_server/src/quantdinger_mcp/security.py)
- [mcp_server/src/quantdinger_mcp/server.py](mcp_server/src/quantdinger_mcp/server.py)
- [mcp_server/tests/test_security_and_tools.py](mcp_server/tests/test_security_and_tools.py)

</details>



The Agent Gateway provides a versioned, scoped API surface specifically designed for AI agents and programmatic consumers [docs/agent/agent-openapi.json:4-6](). It serves as a stable abstraction layer over the core trading services, enforcing strict security boundaries through capability scopes and tenant-level isolation [docs/agent/AI_INTEGRATION_DESIGN.md:102-103](). Accompanying this gateway is a standalone Model Context Protocol (MCP) server that wraps the API for use in tools like Cursor and Claude Code [mcp_server/src/quantdinger_mcp/server.py:3-6]().

## Agent Gateway Architecture

The Agent Gateway is implemented as a Flask blueprint (`agent_v1_bp`) within the `backend_api_python` service [backend_api_python/app/routes/agent_v1/__init__.py](). It acts as a thin proxy to existing business logic, adding identity management, rate limiting, and audit logging [docs/agent/AI_INTEGRATION_DESIGN.md:102-103]().

### Data Flow and Layering

The following diagram illustrates how external agents interact with the system compared to human users.

**Agent vs Human Access Flow**
```mermaid
graph TD
    subgraph "External Space"
        Agent["AI Agent / MCP Client"]
        Human["Human Trader (Browser)"]
    end

    subgraph "QuantDinger API Layer"
        Gateway["Agent Gateway (/api/agent/v1/...)"]
        WebAPI["Human Web API (/api/...)"]
        
        AuthA["agent_required (Scope Check)"]
        AuthH["login_required (JWT Check)"]
    end

    subgraph "Service Layer"
        SS["ScriptSourceService"]
        BE["BacktestEngine"]
        TE["TradingExecutor"]
    end

    Agent -->|qd_agent_xxx token| Gateway
    Human -->|JWT Session| WebAPI
    
    Gateway --> AuthA
    WebAPI --> AuthH
    
    AuthA --> SS
    AuthA --> BE
    AuthH --> SS
    AuthH --> BE
    AuthA -.->|T-Scope Only| TE
```
Sources: [docs/agent/AI_INTEGRATION_DESIGN.md:68-100](), [backend_api_python/app/routes/agent_v1/strategy_sources.py:9-11]()

## Security and Scoping Model

The gateway utilizes a capability-based security model. Tokens are generated by administrators and assigned specific scopes that restrict the agent's influence on the system [backend_api_python/app/routes/agent_v1/admin.py:35-49]().

### Capability Classes
| Class | Scope | Examples | Default |
| :--- | :--- | :--- | :--- |
| **R** | Read | Market data, listing strategies, job status | Allowed |
| **W** | Write | Saving strategy source code, updating metadata | Allowed |
| **B** | Backtest | Running Strategy API V2 backtest jobs | Allowed |
| **N** | Notify | Side-effects like test notifications | Allowed |
| **C** | Credentials | Managing exchange/LLM API keys | **Denied** |
| **T** | Trading | Placing orders, stopping live strategies | **Denied** |

Sources: [docs/agent/AI_INTEGRATION_DESIGN.md:45-60](), [backend_api_python/app/utils/agent_auth.py]()

### Token Constraints
- **Prefixing**: Tokens use the `qd_agent_` prefix and are hashed at rest [docs/agent/AI_INTEGRATION_DESIGN.md:120-121]().
- **Paper-Only**: Tokens with `T` scope default to `paper_only=True` to prevent accidental live execution [docs/agent/AI_INTEGRATION_DESIGN.md:119-120]().
- **Market Allowlist**: Access can be restricted to specific market types (e.g., `crypto` or `ibkr`) [docs/agent/AI_INTEGRATION_DESIGN.md:113-118]().

## Strategy Workspace for Agents

The gateway provides a dedicated workspace for managing **Strategy API V2** code. This allows agents to compile, validate, and save strategies before deployment [backend_api_python/app/routes/agent_v1/strategy_sources.py:1-10]().

### Key Entities and Routes
- `GET /strategy-sources/authoring-contract`: Returns the `Strategy API V2` contract and starter template [backend_api_python/app/routes/agent_v1/strategy_sources.py:34-38]().
- `POST /strategy-sources/compile`: Validates code and returns the strategy manifest without saving [backend_api_python/app/routes/agent_v1/strategy_sources.py:82-109]().
- `POST /strategy-sources`: Creates a new private strategy source [backend_api_python/app/routes/agent_v1/strategy_sources.py:135-163]().
- `POST /strategy-sources/{id}/versions/{v}/restore`: Restores an older version of the source, requiring an explicit `confirm=true` flag [backend_api_python/app/routes/agent_v1/strategy_sources.py:207-227]().

Sources: [backend_api_python/app/routes/agent_v1/strategy_sources.py:19-31](), [backend_api_python/tests/test_agent_strategy_sources.py:114-136]()

## MCP Server

The `quantdinger-mcp` package is a standalone Python application that implements the Model Context Protocol [mcp_server/pyproject.toml:6-8](). It allows LLMs to use QuantDinger as a toolset via a standard interface.

### Implementation Details
The MCP server uses `FastMCP` to register tools that map directly to the Agent Gateway endpoints [mcp_server/src/quantdinger_mcp/server.py:196-201]().

**MCP Tool Mapping**
```mermaid
graph LR
    subgraph "MCP Client (Cursor/Claude)"
        ToolCall["Tool Call: submit_backtest"]
    end

    subgraph "quantdinger-mcp Server"
        MCP_Func["submit_backtest()"]
        Security["security.assert_code_size()"]
    end

    subgraph "QuantDinger Backend"
        GatewayAPI["POST /api/agent/v1/backtest/run"]
    end

    ToolCall --> MCP_Func
    MCP_Func --> Security
    Security -->|HTTP Request| GatewayAPI
```
Sources: [mcp_server/src/quantdinger_mcp/server.py:537-561](), [mcp_server/src/quantdinger_mcp/security.py]()

### Tool Surface Overview
The MCP server exposes 34 tools [mcp_server/src/quantdinger_mcp/server.py:31-66](), categorized into:
1.  **Market Data**: `get_klines`, `search_symbols`, `get_price`.
2.  **Strategy Lifecycle**: `save_strategy_source`, `compile_strategy_code`, `create_strategy`.
3.  **Backtesting**: `submit_backtest`, `wait_for_job`, `stream_job_until_done`.
4.  **Execution**: `place_quick_order` (requires `confirm_order=true`), `stop_strategy`.
5.  **Portfolio**: `list_portfolio_positions`, `list_paper_orders`.

Sources: [mcp_server/README.md:37-51](), [mcp_server/tests/test_security_and_tools.py:29-34]()

### Deployment and Configuration
The MCP server can be run via `stdio` (default) or network transports (`sse`, `streamable-http`) [mcp_server/README.md:7-16]().

**Required Environment Variables:**
- `QUANTDINGER_BASE_URL`: URL of the QuantDinger API [mcp_server/src/quantdinger_mcp/server.py:103]().
- `QUANTDINGER_AGENT_TOKEN`: The `qd_agent_xxx` token [mcp_server/src/quantdinger_mcp/server.py:104]().
- `QUANTDINGER_MCP_AUTH_TOKEN`: (Optional) Bearer token for securing the MCP network transport [mcp_server/src/quantdinger_mcp/server.py:111]().

Sources: [mcp_server/src/quantdinger_mcp/server.py:69-113](), [mcp_server/README.md:18-27]()

---

# Page: Strategy Engine

# Strategy Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/routes/strategy.py](backend_api_python/app/routes/strategy.py)
- [backend_api_python/app/services/ai_generation_contracts.py](backend_api_python/app/services/ai_generation_contracts.py)
- [backend_api_python/app/services/llm.py](backend_api_python/app/services/llm.py)
- [backend_api_python/app/services/pending_order_worker.py](backend_api_python/app/services/pending_order_worker.py)
- [backend_api_python/app/services/strategy_v2/contract.py](backend_api_python/app/services/strategy_v2/contract.py)
- [backend_api_python/app/services/trading_executor.py](backend_api_python/app/services/trading_executor.py)
- [backend_api_python/tests/test_ai_generation_prompt_contracts.py](backend_api_python/tests/test_ai_generation_prompt_contracts.py)
- [backend_api_python/tests/test_llm_litellm_provider.py](backend_api_python/tests/test_llm_litellm_provider.py)
- [backend_api_python/tests/test_strategy_v2_contract.py](backend_api_python/tests/test_strategy_v2_contract.py)
- [docs/trading/STRATEGY_DEV_GUIDE.md](docs/trading/STRATEGY_DEV_GUIDE.md)
- [docs/trading/STRATEGY_DEV_GUIDE_CN.md](docs/trading/STRATEGY_DEV_GUIDE_CN.md)

</details>



The Strategy Engine is the core execution subsystem of QuantDinger, responsible for the full lifecycle of a quantitative strategy. It bridges the gap between Python-authored code and live exchange execution through a unified contract called **Strategy API V2**. The engine handles code compilation into a static manifest, manages a multi-threaded runtime for live execution, and orchestrates an asynchronous order pipeline with integrated risk controls.

## Strategy Lifecycle Overview

The following diagram illustrates the transition from a user-authored Python script to a running live session.

### From Code to Execution
```mermaid
graph TD
    subgraph "Natural Language & Authoring"
        User["User/AI Agent"] -- "Writes Python" --> Source["Strategy Source Code"]
    end

    subgraph "Code Entity Space: Compilation"
        Source -- "compile_strategy_v2()" --> Compiled["CompiledStrategyV2"]
        Compiled -- "Extracts" --> Manifest["StrategyManifest"]
        Manifest -- "Validates" --> AST["AST Validation"]
    end

    subgraph "Code Entity Space: Runtime"
        Manifest -- "start_strategy()" --> Executor["TradingExecutor"]
        Executor -- "Spawns" --> Thread["Strategy Thread"]
        Thread -- "Instantiates" --> Session["StrategyV2LiveSession"]
    end

    subgraph "Execution & Orders"
        Session -- "OrderIntent" --> Pipeline["Pending Order Pipeline"]
        Pipeline -- "place_order()" --> Broker["Exchange/Broker Adapter"]
    end
```
**Sources:** [backend_api_python/app/services/strategy_v2/contract.py:176-216](), [backend_api_python/app/services/trading_executor.py:62-94]()

---

## 4.1 Strategy API V2 Contract and Compilation
Every strategy in QuantDinger must adhere to the **Strategy API V2** contract. This contract ensures that the same source code can be used for both backtesting and live trading without modification.

*   **Contract Structure**: Requires an `initialize(context)` function and at least one handler like `handle_data(context, data)` or a scheduled callback.
*   **Compilation Pipeline**: The `compile_strategy_v2` function performs static analysis using Python's `ast` module to prevent unsafe operations (e.g., file I/O, network access) and validates API call signatures.
*   **Manifest Discovery**: During a "dry run" of `initialize`, the engine populates a `StrategyManifest` which records the required universe, data frequency, and metadata.

For details, see [Strategy API V2 Contract and Compilation](#4.1).

**Sources:** [backend_api_python/app/services/strategy_v2/contract.py:35-41](), [backend_api_python/app/services/strategy_v2/contract.py:176-186](), [backend_api_python/app/services/ai_generation_contracts.py:3-69]()

---

## 4.2 Strategy Runtime and Execution Loop
The `TradingExecutor` is the supervisor for all active live strategies. It manages a pool of worker threads, each running a `StrategyV2LiveSession`.

*   **Preflight Checks**: Before starting, the engine verifies account balances, exchange connectivity, and checks for conflicting strategies on the same instrument.
*   **The Polling Loop**: The runtime operates on a heartbeat. In each cycle, it performs:
    1.  **Position Sync**: Aligning internal state with the exchange.
    2.  **Protection Evaluation**: Checking Stop-Loss, Take-Profit, and Trailing Stops.
    3.  **Signal Generation**: Executing the user's `handle_data` or scheduled tasks.
    4.  **Intent Dispatch**: Converting strategy signals into `OrderIntent` objects.

For details, see [Strategy Runtime and Execution Loop](#4.2).

**Sources:** [backend_api_python/app/services/trading_executor.py:51-61](), [backend_api_python/app/services/trading_executor.py:96-167](), [backend_api_python/app/services/trading_executor.py:194-250]()

---

## 4.3 Pending Order Pipeline and Fill Reconciliation
QuantDinger uses an asynchronous, durable order pipeline to ensure execution reliability even during network instability.

*   **Pending Orders**: Strategy intents are persisted in the `pending_orders` table.
*   **Worker Model**: The `PendingOrderWorker` polls this table, claims orders, and dispatches them using specific execution algorithms (e.g., `MarketOrderExecutor`, `LimitThenMarketExecutor`).
*   **Reconciliation**: The system monitors order status and performs "fill recovery" to handle partial fills and calculate precise fees and cost basis.

For details, see [Pending Order Pipeline and Fill Reconciliation](#4.3).

**Sources:** [backend_api_python/app/services/pending_order_worker.py:1-7](), [backend_api_python/app/services/pending_order_worker.py:38-42](), [backend_api_python/app/services/pending_order_worker.py:169-185]()

---

## 4.4 Risk Controls and Protection System
The engine implements a multi-layer risk architecture to protect capital at both the strategy and account levels.

*   **Server-Side Protections**: Implements Stop-Loss (SL), Take-Profit (TP), and Trailing Stops that are monitored by the `TradingExecutor` even if the exchange doesn't support native bracket orders.
*   **Direction Guards**: Prevents "flipping" positions or opening opposite-side trades in one-way margin accounts.
*   **Reduce-Only Semantics**: Ensures that exit orders can only decrease a position size, never accidentally open a new one.

For details, see [Risk Controls and Protection System](#4.4).

**Sources:** [backend_api_python/app/services/trading_executor.py:105-123](), [backend_api_python/app/services/pending_order_worker.py:139-155](), [backend_api_python/app/services/pending_order_worker.py:46-46]()

---

## 4.5 Grid and DCA Bot Runtimes
In addition to general-purpose CTA strategies, the engine provides specialized runtimes for high-frequency or structured trading.

*   **Grid Engine**: Managed by `GridRestingRunner`, it handles thousands of resting limit orders across multiple "cells" and manages the ledger reconciliation as they are filled.
*   **DCA Logic**: Optimized for Dollar-Cost Averaging with specific logic for base orders, safety orders, and volume multipliers.

For details, see [Grid and DCA Bot Runtimes](#4.5).

**Sources:** [backend_api_python/app/services/trading_executor.py:126-135](), [backend_api_python/app/services/pending_order_worker.py:77-77]()

---

### System Entity Mapping
The following diagram maps high-level engine concepts to their specific implementations in the codebase.

```mermaid
classDiagram
    class StrategyAPI {
        <<Contract>>
        initialize(context)
        handle_data(context, data)
        compile_strategy_v2()
    }
    class Runtime {
        <<Process>>
        TradingExecutor
        StrategyV2LiveSession
        RuntimeStateStore
    }
    class OrderPipeline {
        <<Worker>>
        PendingOrderWorker
        MarketOrderExecutor
        LimitThenMarketExecutor
    }
    class Persistence {
        <<Database>>
        qd_strategies_trading
        pending_orders
        qd_strategy_runtime_leases
    }

    StrategyAPI ..> Runtime : Compiles for
    Runtime ..> OrderPipeline : Dispatches to
    OrderPipeline ..> Persistence : Reads/Writes
    Runtime ..> Persistence : Leases/Heartbeats
```
**Sources:** [backend_api_python/app/services/strategy_v2/contract.py:1-32](), [backend_api_python/app/services/trading_executor.py:51-58](), [backend_api_python/app/services/pending_order_worker.py:169-172]()

---

# Page: Strategy API V2 Contract and Compilation

# Strategy API V2 Contract and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/services/ai_generation_contracts.py](backend_api_python/app/services/ai_generation_contracts.py)
- [backend_api_python/app/services/llm.py](backend_api_python/app/services/llm.py)
- [backend_api_python/app/services/strategy_daily_pnl.py](backend_api_python/app/services/strategy_daily_pnl.py)
- [backend_api_python/app/services/strategy_direction.py](backend_api_python/app/services/strategy_direction.py)
- [backend_api_python/app/services/strategy_live_guard.py](backend_api_python/app/services/strategy_live_guard.py)
- [backend_api_python/app/services/strategy_runtime/robot_v2.py](backend_api_python/app/services/strategy_runtime/robot_v2.py)
- [backend_api_python/app/services/strategy_v2/contract.py](backend_api_python/app/services/strategy_v2/contract.py)
- [backend_api_python/app/services/strategy_v2/deployment.py](backend_api_python/app/services/strategy_v2/deployment.py)
- [backend_api_python/app/services/strategy_v2/models.py](backend_api_python/app/services/strategy_v2/models.py)
- [backend_api_python/app/services/strategy_v2/runtime.py](backend_api_python/app/services/strategy_v2/runtime.py)
- [backend_api_python/app/services/strategy_v2/service.py](backend_api_python/app/services/strategy_v2/service.py)
- [backend_api_python/tests/test_ai_generation_prompt_contracts.py](backend_api_python/tests/test_ai_generation_prompt_contracts.py)
- [backend_api_python/tests/test_executor_strategy_contract.py](backend_api_python/tests/test_executor_strategy_contract.py)
- [backend_api_python/tests/test_hedged_live_strategy_contract.py](backend_api_python/tests/test_hedged_live_strategy_contract.py)
- [backend_api_python/tests/test_llm_litellm_provider.py](backend_api_python/tests/test_llm_litellm_provider.py)
- [backend_api_python/tests/test_strategy_v2_contract.py](backend_api_python/tests/test_strategy_v2_contract.py)
- [backend_api_python/tests/test_strategy_v2_deployment_direction.py](backend_api_python/tests/test_strategy_v2_deployment_direction.py)
- [backend_api_python/tests/test_strategy_v2_runtime.py](backend_api_python/tests/test_strategy_v2_runtime.py)
- [backend_api_python/tests/test_strategy_v2_service.py](backend_api_python/tests/test_strategy_v2_service.py)
- [docs/examples/multi_indicator_composite.py](docs/examples/multi_indicator_composite.py)
- [docs/trading/STRATEGY_DEV_GUIDE.md](docs/trading/STRATEGY_DEV_GUIDE.md)
- [docs/trading/STRATEGY_DEV_GUIDE_CN.md](docs/trading/STRATEGY_DEV_GUIDE_CN.md)

</details>



The **Strategy API V2** is the modern Python contract for QuantDinger strategies. It replaces legacy script formats with a strictly validated, event-driven architecture that separates strategy logic (source code) from execution parameters (initial capital, date range). This API is designed for safe execution within a restricted sandbox while providing high-level abstractions for multi-asset trading, technical indicators, and automated risk management.

## 1. Strategy API V2 Contract Structure

A valid Strategy API V2 script must adhere to a specific structure that allows the system to discover its requirements (the "Manifest") before execution.

### Required Handlers
Every V2 strategy must define an `initialize(context)` function. Depending on the strategy type (CTA or Portfolio), it may implement several other lifecycle handlers:

| Handler | Purpose |
| :--- | :--- |
| `initialize(context)` | **Required.** Defines the universe, data subscriptions, and schedules. [backend_api_python/app/services/strategy_v2/contract.py:210-214]() |
| `handle_data(context, data)` | Called on every bar for the primary frequency. Used for signal generation. [backend_api_python/app/services/strategy_v2/contract.py:38-38]() |
| `before_trading_start` | Called once per day before the market opens. [backend_api_python/app/services/strategy_v2/contract.py:37-37]() |
| `after_trading_end` | Called once per day after the market closes. [backend_api_python/app/services/strategy_v2/contract.py:39-39]() |
| `on_rebalance` | Custom callback for scheduled rebalancing events. [backend_api_python/app/services/strategy_v2/contract.py:40-40]() |

### The `DiscoveryContext`
During the compilation phase, the `initialize` function is called with a `DiscoveryContext` object. This object captures the strategy's static requirements.

*   **`set_universe(symbols)`**: Defines the static list of assets or platform pools (e.g., 'sp500'). [backend_api_python/app/services/strategy_v2/contract.py:107-124]()
*   **`subscribe(frequency, fields)`**: Requests market data (e.g., '1m', '1d'). [backend_api_python/app/services/strategy_v2/contract.py:129-143]()
*   **`allow_leverage(max_leverage)`**: Explicitly permits the use of leverage (only for `@swap` instruments). [backend_api_python/app/services/strategy_v2/contract.py:148-151]()
*   **`set_metadata(direction_mode)`**: Declares the trading capability (e.g., `long_only`, `both`). [backend_api_python/app/services/strategy_v2/contract.py:153-154]()

**Sources:** [backend_api_python/app/services/strategy_v2/contract.py:87-155](), [backend_api_python/app/services/ai_generation_contracts.py:3-69]()

---

## 2. Compilation and Validation Pipeline

The `compile_strategy_v2` function serves as the gatekeeper for all strategy execution. It performs a multi-stage validation to ensure safety and contract compliance.

### The Compilation Flow
1.  **Static AST Validation**: The code is parsed into an Abstract Syntax Tree (AST). The system rejects scripts using dangerous patterns (e.g., `import os`, `eval`, or dunder access). [backend_api_python/app/services/strategy_v2/contract.py:180-181]()
2.  **API Call Verification**: Specific checks prevent common errors, such as using a DataFrame as a boolean condition or passing `context` to global order helpers. [backend_api_python/tests/test_strategy_v2_contract.py:6-18]()
3.  **Safe Execution (Discovery)**: The script is executed in a restricted sandbox (`safe_exec_with_validation`). The `initialize` function is called to populate the `StrategyManifest`. [backend_api_python/app/services/strategy_v2/contract.py:183-206]()
4.  **Manifest Generation**: A `StrategyManifest` is produced, containing the universe, frequencies, and metadata required for the runtime to fetch data. [backend_api_python/app/services/strategy_v2/contract.py:75-80]()

### Logic to Entity Mapping (Compilation)
Title: Compilation Pipeline Logic Mapping
```mermaid
graph TD
    subgraph "Natural Language / User Input"
        A["Python Source Code"]
        B["@param Annotations"]
    end

    subgraph "Code Entity Space (Compilation)"
        C["compile_strategy_v2()"]
        D["_validate_dataframe_truthiness()"]
        E["_validate_strategy_api_calls()"]
        F["safe_exec_with_validation()"]
        G["DiscoveryContext"]
        H["StrategyManifest"]
    end

    A --> C
    C --> D
    C --> E
    C --> F
    F --> G
    G --> H
    B --> H
```
**Sources:** [backend_api_python/app/services/strategy_v2/contract.py:176-209](), [backend_api_python/tests/test_strategy_v2_contract.py:1-132]()

---

## 3. Parameter Syntax (`@param`)

V2 strategies support tunable parameters declared via a specialized comment syntax. These are automatically parsed into the `StrategyManifest` and made available to the user in the UI.

**Syntax:**
`# @param <name> <type> <default> <description>`

**Example:**
```python
# @param fast_period int 10 "Period for fast MA"
# @param slow_period int 30 "Period for slow MA"
# @param allow_short bool False "Enable shorting"
```

In the strategy code, these are accessed via `context.params.get("name", default)`. Note that `context.params` is only available in handlers like `handle_data`, not during `initialize`. [backend_api_python/app/services/ai_generation_contracts.py:31-33]()

**Sources:** [backend_api_python/app/services/ai_generation_contracts.py:30-36](), [backend_api_python/app/services/strategy_v2/contract.py:1-20]()

---

## 4. Safe Sandbox Execution

Strategies run in a restricted environment to prevent system interference.

*   **Restricted Builtins**: Only safe Python builtins are provided via `build_safe_builtins()`. [backend_api_python/app/services/strategy_v2/contract.py:188-188]()
*   **Global `g` Namespace**: A `StateNamespace` (SimpleNamespace) provided for users to store state across bars. [backend_api_python/app/services/strategy_v2/contract.py:189-189]()
*   **Timeout Protection**: The discovery execution is capped at 10 seconds. [backend_api_python/app/services/strategy_v2/contract.py:206-206]()
*   **Memory Guard**: `Position` objects and `DataView` objects are wrappers that prevent users from modifying the underlying portfolio or market data frames directly. [backend_api_python/app/services/strategy_v2/runtime.py:85-124]()

### Data Flow: Discovery to Manifest
Title: Strategy Metadata Discovery Flow
```mermaid
sequenceDiagram
    participant User as User Code
    participant DC as DiscoveryContext
    participant C as compile_strategy_v2
    participant M as StrategyManifest

    C->>User: Call initialize(context)
    User->>DC: context.set_universe(["BTC/USDT@swap"])
    User->>DC: context.subscribe(frequency="1h")
    User->>DC: context.allow_leverage(max_leverage=10)
    DC-->>C: Capture InstrumentSpec & SubscriptionSpec
    C->>M: Serialize to StrategyManifest
```
**Sources:** [backend_api_python/app/services/strategy_v2/contract.py:176-214](), [backend_api_python/app/services/strategy_v2/models.py:26-32]()

---

## 5. Order and Position API

The V2 contract provides a set of global helper functions for trading. These are "runtime-bound," meaning they are injected into the strategy's namespace during execution.

| Function | Description |
| :--- | :--- |
| `order(symbol, amount)` | Buy/Sell a specific quantity. [backend_api_python/app/services/strategy_v2/runtime.py:147-148]() |
| `order_target_percent(symbol, %)` | Adjust position to a percentage of total equity. [backend_api_python/app/services/strategy_v2/runtime.py:159-160]() |
| `get_position(symbol)` | Returns a `Position` object with `amount`, `avg_cost`, and `last_price`. [backend_api_python/app/services/strategy_v2/runtime.py:162-187]() |

**Validation Rules:**
*   `get_position` returns an object, not a dict. Subscripting it (e.g., `pos["amount"]`) will fail compilation. [backend_api_python/tests/test_strategy_v2_contract.py:150-170]()
*   Legacy attributes like `.quantity` or `.cost_basis` are rejected in favor of `.amount` and `.avg_cost`. [backend_api_python/tests/test_strategy_v2_contract.py:203-219]()

**Sources:** [backend_api_python/app/services/strategy_v2/runtime.py:144-200](), [backend_api_python/tests/test_strategy_v2_contract.py:150-219]()

---

## 6. Factor and Indicator Integration

Strategies can access 129+ TA-Lib indicators and custom factors through the `indicator()` and `factor()` functions.

*   **`indicator(name, symbol, **params)`**: High-level access to technical indicators.
*   **`get_history(count, frequency, field, security_list)`**: Retrieves historical data as a pandas DataFrame (for single symbols) or a dict (for multiple symbols). [backend_api_python/app/services/strategy_v2/runtime.py:202-214]()

**Sources:** [backend_api_python/app/services/ai_generation_contracts.py:42-45](), [backend_api_python/app/services/strategy_v2/runtime.py:202-214]()

---

# Page: Strategy Runtime and Execution Loop

# Strategy Runtime and Execution Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/config/settings.py](backend_api_python/app/config/settings.py)
- [backend_api_python/app/routes/strategy.py](backend_api_python/app/routes/strategy.py)
- [backend_api_python/app/services/billing_config.py](backend_api_python/app/services/billing_config.py)
- [backend_api_python/app/services/billing_service.py](backend_api_python/app/services/billing_service.py)
- [backend_api_python/app/services/community_kpis.py](backend_api_python/app/services/community_kpis.py)
- [backend_api_python/app/services/pending_order_worker.py](backend_api_python/app/services/pending_order_worker.py)
- [backend_api_python/app/services/strategy_daily_pnl.py](backend_api_python/app/services/strategy_daily_pnl.py)
- [backend_api_python/app/services/strategy_direction.py](backend_api_python/app/services/strategy_direction.py)
- [backend_api_python/app/services/strategy_live_guard.py](backend_api_python/app/services/strategy_live_guard.py)
- [backend_api_python/app/services/strategy_runtime/health.py](backend_api_python/app/services/strategy_runtime/health.py)
- [backend_api_python/app/services/strategy_runtime/robot_v2.py](backend_api_python/app/services/strategy_runtime/robot_v2.py)
- [backend_api_python/app/services/strategy_runtime/state.py](backend_api_python/app/services/strategy_runtime/state.py)
- [backend_api_python/app/services/strategy_v2/deployment.py](backend_api_python/app/services/strategy_v2/deployment.py)
- [backend_api_python/app/services/strategy_v2/market_data.py](backend_api_python/app/services/strategy_v2/market_data.py)
- [backend_api_python/app/services/strategy_v2/models.py](backend_api_python/app/services/strategy_v2/models.py)
- [backend_api_python/app/services/strategy_v2/runtime.py](backend_api_python/app/services/strategy_v2/runtime.py)
- [backend_api_python/app/services/strategy_v2/service.py](backend_api_python/app/services/strategy_v2/service.py)
- [backend_api_python/app/services/trading_executor.py](backend_api_python/app/services/trading_executor.py)
- [backend_api_python/tests/test_executor_strategy_contract.py](backend_api_python/tests/test_executor_strategy_contract.py)
- [backend_api_python/tests/test_hedged_live_strategy_contract.py](backend_api_python/tests/test_hedged_live_strategy_contract.py)
- [backend_api_python/tests/test_strategy_runtime_health.py](backend_api_python/tests/test_strategy_runtime_health.py)
- [backend_api_python/tests/test_strategy_v2_deployment_direction.py](backend_api_python/tests/test_strategy_v2_deployment_direction.py)
- [backend_api_python/tests/test_strategy_v2_market_data.py](backend_api_python/tests/test_strategy_v2_market_data.py)
- [backend_api_python/tests/test_strategy_v2_runtime.py](backend_api_python/tests/test_strategy_v2_runtime.py)
- [backend_api_python/tests/test_strategy_v2_service.py](backend_api_python/tests/test_strategy_v2_service.py)

</details>



The Strategy Runtime is the operational heart of QuantDinger, responsible for supervising the lifecycle of live strategies. It transitions compiled strategy code into active execution threads, maintaining a continuous polling loop that synchronizes positions, evaluates risk protections, and generates trade signals.

## TradingExecutor: The Strategy Supervisor

The `TradingExecutor` class acts as the central manager for all active strategy threads. It handles the transition from a stored strategy configuration to a running daemon thread, enforcing resource limits and performing safety checks before execution begins.

### Key Responsibilities
*   **Thread Management**: Spawns and tracks `threading.Thread` instances for each strategy, limited by `STRATEGY_MAX_THREADS` [backend_api_python/app/services/trading_executor.py:54-57]().
*   **Live Preflight Checks**: Validates that a strategy is fit for live execution, including checking for symbol/account conflicts and verifying exchange hedge mode requirements [backend_api_python/app/services/trading_executor.py:96-167]().
*   **Heartbeat Monitoring**: Tracks the operational health and loop latency of each running strategy [backend_api_python/app/services/strategy_runtime/health.py:50-83]().

### Strategy Lifecycle State Machine
The following diagram illustrates how `TradingExecutor` manages the transition of a strategy from a database record to a running thread.

**TradingExecutor Lifecycle Flow**
```mermaid
graph TD
    subgraph "API Space"
        A["POST /strategies/:id/start"] --> B["TradingExecutor.start_strategy()"]
    end

    subgraph "Preflight Phase"
        B --> C["_preflight_live_strategy()"]
        C --> C1["find_live_strategy_conflict()"]
        C1 -- "Conflict Found" --> C2["Raise RuntimeError"]
        C --> C3["detect_hedge_position_mode()"]
        C3 -- "Mode Mismatch" --> C4["Raise RuntimeError"]
    end

    subgraph "Execution Phase"
        C -- "Success" --> D["Spawn threading.Thread"]
        D --> E["_run_strategy_loop()"]
        E --> F["StrategyV2LiveSession.process()"]
        F --> G["record_runtime_heartbeat()"]
    end

    C2 --> H["Return 409 Conflict"]
    C4 --> H
```
Sources: [backend_api_python/app/services/trading_executor.py:62-94](), [backend_api_python/app/services/strategy_live_guard.py:174-186](), [backend_api_python/app/routes/strategy.py:142-163]()

---

## The Strategy Execution Loop

Once started, a strategy enters a continuous polling loop within `_run_strategy_loop`. This loop is designed to ensure that the strategy's internal state is always synchronized with the exchange reality before any logic is executed.

### Polling Loop Steps
1.  **Position Synchronization**: The loop calls `synchronize_positions` on the `StrategyV2LiveSession` to update internal `PortfolioState` with real-time data from the exchange [backend_api_python/app/services/strategy_v2/live_execution.py:172-194]().
2.  **Protection Evaluation**: The `ProtectionEngine` checks for server-side Stop Loss, Take Profit, or Trailing Stop triggers [backend_api_python/app/services/strategy_v2/runtime.py:24-24]().
3.  **Signal Generation**: The compiled strategy's `handle_data` or scheduled functions are executed to generate `OrderIntent` objects [backend_api_python/app/services/strategy_v2/runtime.py:138-161]().
4.  **Intent Execution**: New intents are dispatched to the `StrategyV2OrderGateway`, which persists them as `pending_orders` for the `PendingOrderWorker` to process [backend_api_python/app/services/trading_executor.py:58-58](), [backend_api_python/app/services/strategy_v2/live_execution.py:28-28]().
5.  **Heartbeat**: The loop records its latency and current price to `qd_strategy_runtime_state` [backend_api_python/app/services/strategy_runtime/health.py:69-79]().

### Execution Loop Logic
```mermaid
sequenceDiagram
    participant TE as TradingExecutor Loop
    participant LS as StrategyV2LiveSession
    participant PE as ProtectionEngine
    participant OG as StrategyV2OrderGateway
    participant DB as PostgreSQL (pending_orders)

    loop Every Poll Interval
        TE->>LS: synchronize_positions(exchange_positions)
        TE->>LS: evaluate_protections(current_prices)
        LS->>PE: check_triggers()
        PE-->>TE: return exit_intents
        
        TE->>LS: process(market_data)
        Note right of LS: Runs handle_data()
        LS-->>TE: return signal_intents
        
        TE->>OG: execute_intents(combined_intents)
        OG->>DB: INSERT INTO pending_orders
        TE->>TE: record_runtime_heartbeat()
    end
```
Sources: [backend_api_python/app/services/trading_executor.py:194-250](), [backend_api_python/app/services/strategy_v2/live_execution.py:112-160]()

---

## StrategyV2LiveSession and State Persistence

The `StrategyV2LiveSession` is the stateful container for a running strategy. Unlike backtests, which use a simulated broker, the live session interacts with real market data and exchange positions.

### State Management
*   **PortfolioState**: Tracks `available_cash` and a dictionary of `Position` objects [backend_api_python/app/services/strategy_v2/runtime.py:50-54]().
*   **Protection Snapshot**: Serializes the state of active trailing stops and protections so they can survive strategy restarts [backend_api_python/tests/test_executor_strategy_contract.py:184-187]().
*   **RuntimeStateStore**: A utility for persisting arbitrary strategy state into the `qd_strategy_runtime_state` table [backend_api_python/app/services/strategy_runtime/state.py:21-21]().

| Component | Class/Entity | Role |
| :--- | :--- | :--- |
| **Context** | `StrategyRuntimeContext` | The `context` object passed to strategy functions (`initialize`, `handle_data`) [backend_api_python/app/services/strategy_v2/runtime.py:124-142](). |
| **Data Portal** | `MultiAssetDataPortal` | Provides `history()` and `current()` data access with point-in-time safety [backend_api_python/app/services/strategy_v2/data.py:23-34](). |
| **Orders** | `OrderIntent` | Immutable record of a strategy's trading desire (e.g., `target_percent`) [backend_api_python/app/services/strategy_v2/runtime.py:68-83](). |

Sources: [backend_api_python/app/services/strategy_v2/runtime.py:38-83](), [backend_api_python/app/services/strategy_v2/live_execution.py:65-110]()

---

## Operational Monitoring: Heartbeats and Health

The system monitors the "liveness" of strategies via the `load_runtime_health` service. This is critical because Python threads can occasionally hang due to network I/O or intensive computations.

### Health Metrics
*   **Loop Latency**: Measured in milliseconds, representing the time taken to complete one full execution loop [backend_api_python/app/services/strategy_runtime/health.py:182-184]().
*   **Heartbeat Age**: The difference between the current time and `last_heartbeat_at`. If this exceeds a threshold, the strategy is marked as `degraded` or `dead` [backend_api_python/app/services/strategy_runtime/health.py:130-135]().
*   **Failed Orders**: Strategies are penalized if they produce orders that are rejected by the exchange within the `FAILED_ORDER_ATTENTION_WINDOW_SEC` (default 300s) [backend_api_python/app/services/strategy_runtime/health.py:18-20]().

### Health State Calculation
A strategy's health is determined by evaluating the `strategy_runtime_state` against its intended status in the `qd_strategies_trading` table.

| State | Condition |
| :--- | :--- |
| **Healthy** | Status is `running` and heartbeat age < 60s and no recent failed orders [backend_api_python/app/services/strategy_runtime/health.py:130-134](). |
| **Degraded** | Heartbeat is fresh, but `failed_orders > 0` [backend_api_python/tests/test_strategy_runtime_health.py:130-131](). |
| **Dead** | Status is `running` but heartbeat age > 120s. |

Sources: [backend_api_python/app/services/strategy_runtime/health.py:21-47](), [backend_api_python/tests/test_strategy_runtime_health.py:69-86]()

---

# Page: Pending Order Pipeline and Fill Reconciliation

# Pending Order Pipeline and Fill Reconciliation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/routes/strategy.py](backend_api_python/app/routes/strategy.py)
- [backend_api_python/app/services/live_trading/contracts.py](backend_api_python/app/services/live_trading/contracts.py)
- [backend_api_python/app/services/live_trading/htx.py](backend_api_python/app/services/live_trading/htx.py)
- [backend_api_python/app/services/live_trading/position_row_parse.py](backend_api_python/app/services/live_trading/position_row_parse.py)
- [backend_api_python/app/services/live_trading/spot_wallet_snapshot.py](backend_api_python/app/services/live_trading/spot_wallet_snapshot.py)
- [backend_api_python/app/services/pending_order_worker.py](backend_api_python/app/services/pending_order_worker.py)
- [backend_api_python/app/services/pending_orders/fee_reconciliation.py](backend_api_python/app/services/pending_orders/fee_reconciliation.py)
- [backend_api_python/app/services/pending_orders/live_order_phases.py](backend_api_python/app/services/pending_orders/live_order_phases.py)
- [backend_api_python/app/services/pending_orders/live_order_support.py](backend_api_python/app/services/pending_orders/live_order_support.py)
- [backend_api_python/app/services/pending_orders/sent_order_recovery.py](backend_api_python/app/services/pending_orders/sent_order_recovery.py)
- [backend_api_python/app/services/strategy_runtime/executors.py](backend_api_python/app/services/strategy_runtime/executors.py)
- [backend_api_python/app/services/trading_executor.py](backend_api_python/app/services/trading_executor.py)
- [backend_api_python/tests/test_live_exchange_fees.py](backend_api_python/tests/test_live_exchange_fees.py)
- [backend_api_python/tests/test_live_order_support.py](backend_api_python/tests/test_live_order_support.py)
- [backend_api_python/tests/test_pending_order_worker_live_sync.py](backend_api_python/tests/test_pending_order_worker_live_sync.py)
- [backend_api_python/tests/test_position_row_parse.py](backend_api_python/tests/test_position_row_parse.py)
- [backend_api_python/tests/test_spot_wallet_snapshot.py](backend_api_python/tests/test_spot_wallet_snapshot.py)

</details>



The QuantDinger order pipeline is an asynchronous, durable system designed to bridge strategy signals with exchange execution. It ensures that every trade intent generated by a strategy is tracked, executed according to a specific algorithm (Market, Limit, or Hybrid), and reconciled against real exchange fills and fees to prevent position drift.

## Order Pipeline Overview

The pipeline transitions an `OrderIntent` through several database states within the `pending_orders` table. This decoupled architecture allows the strategy execution thread to remain responsive while a dedicated worker handles the complexities of network latency, exchange rate limits, and partial fills.

### Data Flow: From Intent to Fill

1.  **Generation**: A strategy running in `TradingExecutor` calls `place_order`, creating an `OrderIntent` [backend_api_python/app/services/strategy_v2/live_execution.py:28-28]().
2.  **Persistence**: The intent is saved as a row in `pending_orders` with `status='pending'`.
3.  **Claiming**: The `PendingOrderWorker` polls the database and uses `SKIP LOCKED` semantics to claim orders by transitioning them to `status='processing'` [backend_api_python/app/services/pending_order_worker.py:169-175]().
4.  **Dispatch**: Based on the `order_type` (Market, Limit, etc.), the worker invokes a specific `Executor` [backend_api_python/app/services/pending_order_worker.py:38-42]().
5.  **Reconciliation**: As fills occur, the worker updates the `filled` and `avg_price` columns and persists individual trades into `qd_strategy_trades` [backend_api_python/app/services/pending_orders/fill_records.py:50-52]().

### Pipeline State Machine Diagram

The following diagram maps the logical flow to the code entities responsible for each transition.

**Order State Transition and Code Ownership**
```mermaid
graph TD
    subgraph "Strategy Runtime"
        A["Strategy.handle_data()"] -- "OrderIntent" --> B["TradingExecutor"]
        B -- "INSERT" --> DB[("PostgreSQL: pending_orders")]
    end

    subgraph "PendingOrderWorker Loop"
        DB -- "Claim (SKIP LOCKED)" --> C["_run_loop()"]
        C -- "Dispatch" --> D{"Execution Mode"}
        
        D -- "Market" --> E["MarketOrderExecutor"]
        D -- "Limit" --> F["RestingLimitExecutor"]
        D -- "LimitThenMarket" --> G["LimitThenMarketExecutor"]
        
        E & F & G -- "Fill Callback" --> H["_mark_sent() / _mark_filled()"]
        H -- "UPDATE" --> DB
    end

    subgraph "Reconciliation"
        H -- "persist_strategy_fill()" --> I[("qd_strategy_trades")]
        H -- "fee_reconciliation" --> J["backfill_zero_commission_trades()"]
    end
```
Sources: [backend_api_python/app/services/trading_executor.py:51-58](), [backend_api_python/app/services/pending_order_worker.py:169-185](), [backend_api_python/app/services/pending_orders/fill_records.py:50-52]()

---

## Execution Algorithms

QuantDinger supports multiple execution strategies to balance between slippage control and fill certainty.

| Algorithm | Code Class | Behavior |
| :--- | :--- | :--- |
| **Market** | `MarketOrderExecutor` | Immediate execution at the best available price. |
| **Limit** | `RestingLimitExecutor` | Places a limit order at a specific price and waits for fills. |
| **LimitThenMarket** | `LimitThenMarketExecutor` | Attempts a Maker (Limit) fill for a timeout period, then crosses the spread with a Market order for the remainder. |

### The "Claim-Before-Dispatch" Pattern
To prevent duplicate orders in a multi-worker environment, the `PendingOrderWorker` implements a strict claim pattern. It first updates the row status to `processing` (or `syncing` for recovery) within a transaction before attempting any network I/O with the exchange [backend_api_python/app/services/pending_order_worker.py:178-182]().

---

## Fill Recovery and Reconciliation

Live trading is prone to network interruptions. QuantDinger uses "Durable Reconciliation" to ensure that if a worker crashes after sending an order but before recording the fill, the state is recovered.

### Sent Order Recovery
If a worker finds an order in `status='sent'` or `status='processing'` that has exceeded `PENDING_ORDER_STALE_SEC`, it enters a recovery flow:
1.  **Identify**: Locates the `exchange_order_id` in the `pending_orders` row.
2.  **Query**: Calls the exchange API (e.g., `client.get_order_status`) to find the actual filled quantity [backend_api_python/app/services/pending_orders/sent_order_recovery.py:32-38]().
3.  **Sync**: Compares the exchange's `filled_qty` with the database's `filled`.
4.  **Incremental Fill**: Only the delta (incremental fill) is recorded to avoid duplicating trade history [backend_api_python/tests/test_pending_order_worker_live_sync.py:44-59]().

### Fee Reconciliation
Exchange fees often arrive asynchronously or in different currencies (e.g., BNB on Binance). 
- **Multi-Currency Support**: `FillAccumulator` tracks fees across multiple assets in `fees_by_ccy` [backend_api_python/app/services/pending_orders/live_order_support.py:58-63]().
- **Quote Conversion**: `fee_to_quote` converts non-quote fees (like BNB) into the strategy's quote currency using current market tickers [backend_api_python/app/services/pending_orders/fee_reconciliation.py:85-91]().
- **Backfilling**: `backfill_zero_commission_trades` repairs historical trade records once the authoritative fee data is retrieved from the exchange's trade history [backend_api_python/app/services/pending_orders/fee_reconciliation.py:107-112]().

---

## Position Drift Detection

QuantDinger maintains a local "Position Ledger" to track strategy-specific exposure, but it periodically reconciles this against the exchange's actual reported positions.

**Reconciliation Logic**
```mermaid
sequenceDiagram
    participant W as PendingOrderWorker
    participant DB as PostgreSQL
    participant EX as Exchange API

    W->>DB: Fetch Strategy Local Position
    W->>EX: Fetch Account Actual Position
    W->>W: Calculate Drift (Local vs Actual)
    alt Drift > Threshold
        W->>DB: Append Warning Log
        W->>W: Trigger strategy_position_sync
    else Matches
        W->>W: Update last_sync_timestamp
    end
```
Sources: [backend_api_python/app/services/pending_order_worker.py:29-35](), [backend_api_python/app/services/live_trading/strategy_position_sync.py:29-31]()

### Key Functions
- `fetch_allocated_position_size`: Retrieves the strategy's expected position from the internal ledger [backend_api_python/app/services/live_trading/records.py:24-24]().
- `sync_account_positions`: Fetches the ground truth from the exchange and updates the local cache [backend_api_python/app/services/live_trading/account_positions.py:32-35]().
- `is_final_fill`: Determines if an order is complete based on status strings or if the filled quantity is within a 0.01% epsilon of the requested quantity [backend_api_python/app/services/pending_orders/sent_order_recovery.py:22-29]().

Sources:
- `backend_api_python/app/services/pending_order_worker.py`
- `backend_api_python/app/services/trading_executor.py`
- `backend_api_python/app/services/pending_orders/live_order_support.py`
- `backend_api_python/app/services/pending_orders/fee_reconciliation.py`
- `backend_api_python/app/services/pending_orders/sent_order_recovery.py`

---

# Page: Risk Controls and Protection System

# Risk Controls and Protection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/routes/strategy.py](backend_api_python/app/routes/strategy.py)
- [backend_api_python/app/services/live_trading/account_positions.py](backend_api_python/app/services/live_trading/account_positions.py)
- [backend_api_python/app/services/live_trading/position_query.py](backend_api_python/app/services/live_trading/position_query.py)
- [backend_api_python/app/services/pending_order_worker.py](backend_api_python/app/services/pending_order_worker.py)
- [backend_api_python/app/services/strategy_direction.py](backend_api_python/app/services/strategy_direction.py)
- [backend_api_python/app/services/strategy_live_guard.py](backend_api_python/app/services/strategy_live_guard.py)
- [backend_api_python/app/services/strategy_runtime/robot_v2.py](backend_api_python/app/services/strategy_runtime/robot_v2.py)
- [backend_api_python/app/services/strategy_v2/deployment.py](backend_api_python/app/services/strategy_v2/deployment.py)
- [backend_api_python/app/services/strategy_v2/models.py](backend_api_python/app/services/strategy_v2/models.py)
- [backend_api_python/app/services/trading_executor.py](backend_api_python/app/services/trading_executor.py)
- [backend_api_python/app/utils/safe_exec.py](backend_api_python/app/utils/safe_exec.py)
- [backend_api_python/app/utils/trade_close_reason.py](backend_api_python/app/utils/trade_close_reason.py)
- [backend_api_python/tests/test_account_mirror_for_strategy.py](backend_api_python/tests/test_account_mirror_for_strategy.py)
- [backend_api_python/tests/test_executor_strategy_contract.py](backend_api_python/tests/test_executor_strategy_contract.py)
- [backend_api_python/tests/test_hedged_live_strategy_contract.py](backend_api_python/tests/test_hedged_live_strategy_contract.py)
- [backend_api_python/tests/test_position_query.py](backend_api_python/tests/test_position_query.py)
- [backend_api_python/tests/test_safe_exec.py](backend_api_python/tests/test_safe_exec.py)
- [backend_api_python/tests/test_strategy_v2_deployment_direction.py](backend_api_python/tests/test_strategy_v2_deployment_direction.py)

</details>



The Risk Controls and Protection System in QuantDinger is a multi-layer architecture designed to protect capital through both software-defined logic (server-side) and native exchange features (broker-side). It ensures that strategies operate within declared boundaries, prevents conflicting orders on the same account instrument, and provides automated exit mechanisms like trailing stops and hard stop losses.

## Multi-Layer Risk Architecture

QuantDinger implements risk management at four distinct levels of the execution pipeline:

1.  **Strategy Live Guard (Pre-flight):** Validates that a strategy won't conflict with existing live strategies and checks if the exchange account is configured correctly (e.g., Hedge Mode for dual-direction strategies) [backend_api_python/app/services/trading_executor.py:96-166]().
2.  **Directional Enforcement:** Rejects signals that violate the strategy's declared `direction_mode` (e.g., a "short" signal from a "long_only" strategy) [backend_api_python/app/services/strategy_live_guard.py:103-114]().
3.  **Server-Side Protections:** The `StrategyV2LiveSession` evaluates Stop Loss (SL), Take Profit (TP), and Trailing Stops on every tick during the polling loop [backend_api_python/app/services/strategy_v2/live_execution.py:254-282]().
4.  **Native Broker Protections:** Orders sent to brokers like IBKR or Alpaca include bracket order parameters, offloading the protection logic to the broker's matching engine [backend_api_python/app/services/pending_order_worker.py:139-155]().

### Protection Data Flow

The following diagram illustrates how a strategy signal is processed through various risk gates before reaching an exchange.

**Signal to Execution Risk Flow**
```mermaid
graph TD
    subgraph "Strategy Runtime"
        A["StrategyV2LiveSession.process()"] --> B["Signal Generation"]
        B --> C["OrderIntent Created"]
    end

    subgraph "Direction Guard"
        C --> D["validate_strategy_signal_direction()"]
        D -- "Violation" --> E["Raise StrategyDirectionModeViolation"]
        D -- "Allowed" --> F["PendingOrderWorker.claim()"]
    end

    subgraph "Execution Guard"
        F --> G["resolve_reduce_only_quantity()"]
        G --> H["Account Risk Limits Check"]
        H --> I["Exchange/Broker Client"]
    end

    E --> J["Log Error & Skip"]
    I --> K["Native Bracket Orders (SL/TP)"]
```
Sources: [backend_api_python/app/services/strategy_live_guard.py:103-114](), [backend_api_python/app/services/pending_order_worker.py:46-47](), [backend_api_python/app/services/pending_order_worker.py:139-155]()

---

## Strategy Live Guard and Directional Control

The `strategy_live_guard` prevents "strategy collisions" where multiple bots attempt to manage the same position leg on a single account.

### Key Logic and Constraints
*   **Live Lock Key:** A unique key is generated based on `user_id`, `credential_id`, `exchange_id`, `market_type`, `symbol`, and `position_side` [backend_api_python/app/services/strategy_live_guard.py:116-168]().
*   **Hedge Mode Enforcement:** For "swap" (futures) markets, if a strategy is "neutral" or "both" (dual-direction), the system verifies the exchange is in **Hedge Mode** via `detect_hedge_position_mode` [backend_api_python/app/services/trading_executor.py:148-156]().
*   **Direction Modes:** Supported modes include `long_only`, `short_only`, `both`, and `neutral` [backend_api_python/app/services/strategy_direction.py:9-33]().

### Code Entity Association

| Logic Component | Code Entity | File |
| :--- | :--- | :--- |
| Pre-flight Checks | `_preflight_live_strategy` | [backend_api_python/app/services/trading_executor.py:96]() |
| Conflict Detection | `find_live_strategy_conflict` | [backend_api_python/app/services/strategy_live_guard.py:174]() |
| Direction Validation | `validate_strategy_signal_direction` | [backend_api_python/app/services/strategy_live_guard.py:103]() |
| Mode Inference | `infer_direction_mode_from_code` | [backend_api_python/app/services/strategy_direction.py:90]() |

Sources: [backend_api_python/app/services/trading_executor.py:96-166](), [backend_api_python/app/services/strategy_live_guard.py:103-114](), [backend_api_python/app/services/strategy_direction.py:9-33]()

---

## Server-Side Protections (StrategyV2)

The Strategy API V2 provides a robust `ProtectionContext` managed within the `StrategyV2LiveSession`. This allows for complex protection logic that exchanges might not natively support (e.g., custom trailing activations).

### Trailing Stop Logic
Trailing stops in QuantDinger use two parameters:
1.  **Activation Pct:** The price move required to start trailing.
2.  **Callback Pct:** The distance from the peak price to trigger an exit.

When `evaluate_protections` is called, the system checks the `last_price` against the `high_water_mark` (for longs) or `low_water_mark` (for shorts) to determine if a pullback has occurred [backend_api_python/app/services/strategy_v2/live_execution.py:254-282]().

### Protection State Persistence
The protection state (watermarks, activation status) is snapshotted and can be restored if the execution thread restarts, ensuring continuity [backend_api_python/tests/test_executor_strategy_contract.py:179-190]().

**Protection Evaluation Logic**
```mermaid
graph TD
    A["evaluate_protections(prices)"] --> B{"Active Position?"}
    B -- "No" --> C["Return Empty"]
    B -- "Yes" --> D{"Hard Stop Hit?"}
    D -- "Yes" --> E["Return Exit Intent"]
    D -- "No" --> F{"Take Profit Hit?"}
    F -- "Yes" --> E
    F -- "No" --> G{"Trailing Active?"}
    G -- "Yes" --> H{"Pullback > Callback?"}
    H -- "Yes" --> E
    H -- "No" --> I["Update Watermark"]
    G -- "No" --> J{"Price > Activation?"}
    J -- "Yes" --> K["Set Trailing Active"]
```
Sources: [backend_api_python/app/services/strategy_v2/live_execution.py:254-282](), [backend_api_python/tests/test_executor_strategy_contract.py:179-190]()

---

## Reduce-Only Semantics and Position Sync

To prevent strategies from accidentally opening unintended opposite positions (e.g., trying to close a long but opening a short because the exchange position was already flat), the system uses **Reduce-Only** semantics.

### `resolve_reduce_only_quantity`
This function is critical for safety. It queries the actual exchange position size before dispatching a "close" or "reduce" order. It ensures the order size does not exceed the currently held position, effectively capping the order to "Reduce-Only" [backend_api_python/app/services/live_trading/position_query.py:37-49]().

### Implementation Details:
*   **Spot Markets:** "Close" for a spot long is resolved by fetching the free base balance of the asset [backend_api_python/app/services/live_trading/position_query.py:60-71]().
*   **Futures Markets:** Queries the specific position leg (long or short) for the instrument ID [backend_api_python/app/services/live_trading/position_query.py:86-102]().

Sources: [backend_api_python/app/services/live_trading/position_query.py:37-193]()

---

## Account Risk Limits

Strategies can be configured with `account_risk` parameters during deployment. These limits act as a final circuit breaker in the `PendingOrderWorker`.

| Limit | Description | Code Reference |
| :--- | :--- | :--- |
| `max_notional` | Maximum dollar value for a single order. | [backend_api_python/app/services/strategy_v2/deployment.py:70]() |
| `min_notional` | Minimum order size (default 1.0 USD). | [backend_api_python/app/services/trading_executor.py:36]() |
| `leverage_limit` | Maximum allowed leverage per strategy manifest. | [backend_api_python/app/services/strategy_v2/deployment.py:48]() |

Sources: [backend_api_python/app/services/strategy_v2/deployment.py:19-112](), [backend_api_python/app/services/trading_executor.py:36]()

---

## Safe Execution Sandbox

User-provided strategy code is executed in a restricted environment to prevent system-level risks (e.g., file access, network calls, or resource exhaustion).

*   **Whitelisted Builtins:** Only safe computational builtins (e.g., `len`, `abs`, `int`) are allowed [backend_api_python/app/utils/safe_exec.py:24-52]().
*   **Module Proxying:** Whitelisted modules like `pandas` and `numpy` are wrapped in a `_SafeModuleProxy` to block access to dangerous internal attributes (like `__builtins__` or `to_csv`) [backend_api_python/app/utils/safe_exec.py:118-138]().
*   **Timeouts:** Code execution is wrapped in a `timeout` context manager to prevent infinite loops from hanging the trading worker [backend_api_python/app/utils/safe_exec.py:17-19]().

Sources: [backend_api_python/app/utils/safe_exec.py:1-150]()

---

# Page: Grid and DCA Bot Runtimes

# Grid and DCA Bot Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/services/grid/config.py](backend_api_python/app/services/grid/config.py)
- [backend_api_python/app/services/grid/engine.py](backend_api_python/app/services/grid/engine.py)
- [backend_api_python/app/services/grid/exchange_orders.py](backend_api_python/app/services/grid/exchange_orders.py)
- [backend_api_python/app/services/grid/exchange_requirements.py](backend_api_python/app/services/grid/exchange_requirements.py)
- [backend_api_python/app/services/grid/fill_units.py](backend_api_python/app/services/grid/fill_units.py)
- [backend_api_python/app/services/grid/ledger_reconcile.py](backend_api_python/app/services/grid/ledger_reconcile.py)
- [backend_api_python/app/services/grid/poller.py](backend_api_python/app/services/grid/poller.py)
- [backend_api_python/app/services/grid/resting_orders_repo.py](backend_api_python/app/services/grid/resting_orders_repo.py)
- [backend_api_python/app/services/grid/runner.py](backend_api_python/app/services/grid/runner.py)
- [backend_api_python/app/services/live_trading/account_snapshot.py](backend_api_python/app/services/live_trading/account_snapshot.py)
- [backend_api_python/app/services/live_trading/strategy_position_sync.py](backend_api_python/app/services/live_trading/strategy_position_sync.py)
- [backend_api_python/scripts/reconcile_grid_phantom_ledger.py](backend_api_python/scripts/reconcile_grid_phantom_ledger.py)
- [backend_api_python/tests/test_grid_cancel_bitget.py](backend_api_python/tests/test_grid_cancel_bitget.py)
- [backend_api_python/tests/test_grid_engine.py](backend_api_python/tests/test_grid_engine.py)
- [backend_api_python/tests/test_grid_exchange_requirements.py](backend_api_python/tests/test_grid_exchange_requirements.py)
- [backend_api_python/tests/test_okx_position_base_size.py](backend_api_python/tests/test_okx_position_base_size.py)
- [backend_api_python/tests/test_strategy_position_sync.py](backend_api_python/tests/test_strategy_position_sync.py)
- [backend_api_python/tests/test_trade_close_reason.py](backend_api_python/tests/test_trade_close_reason.py)

</details>



The Grid and DCA bot runtimes provide specialized execution environments for strategies that rely on high-frequency resting limit orders or scheduled incremental entries. Unlike the standard `TradingExecutor` polling loop, these runtimes manage complex state machines for order-pairing, cell-based reconciliation, and exchange-native position modes (e.g., Hedge Mode).

## Grid Resting Runner

The `GridRestingRunner` is the primary orchestrator for professional grid strategies. It bridges the `GridEngine` with the live trading infrastructure, managing the lifecycle from bootstrap to shutdown [backend_api_python/app/services/grid/runner.py:80-95]().

### Startup and Validation
During `startup`, the runner performs several critical checks:
1.  **Configuration Validation**: Uses `validate_grid_config` to ensure bounds, capital, and fee rates are viable [backend_api_python/app/services/grid/runner.py:136-141]().
2.  **Exchange Requirements**: Verifies if the exchange supports the required position mode. For example, neutral grids on swaps typically require "Hedge Mode" (dual-leg) [backend_api_python/app/services/grid/runner.py:162-170]().
3.  **Bootstrap**: Initializes the `GridEngine` which generates the price levels and cells [backend_api_python/app/services/grid/runner.py:148-150]().

### Data Flow: Runner to Exchange
The following diagram illustrates how the `GridRestingRunner` coordinates between the internal engine and external exchange clients.

**Grid Runtime Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Grid Configuration"]
        B["Price Levels"]
        C["Trading Cells"]
        D["Resting Orders"]
    end

    subgraph "Code Entity Space"
        A --> GridBotConfig["GridBotConfig (app.services.grid.config)"]
        B --> generate_levels["generate_levels (app.services.grid.levels)"]
        C --> GridCellRepository["GridCellRepository (app.services.live_trading.grid_cells)"]
        D --> GridRestingOrder["GridRestingOrder (app.services.grid.resting_orders_repo)"]
    end

    GridRestingRunner["GridRestingRunner (app.services.grid.runner)"] --> GridEngine["GridEngine (app.services.grid.engine)"]
    GridEngine --> GridBotConfig
    GridEngine --> GridCellRepository
    GridEngine --> place_grid_limit_order["place_grid_limit_order (app.services.grid.exchange_orders)"]
```
Sources: [backend_api_python/app/services/grid/runner.py:80-111](), [backend_api_python/app/services/grid/engine.py:31-50](), [backend_api_python/app/services/grid/config.py:42-58]()

## Grid Engine Mechanics

The `GridEngine` manages the core logic of the grid, including arithmetic/geometric level generation and the pairing of buy/sell orders within "cells."

### Level and Cell Generation
Levels are generated based on `upper_price`, `lower_price`, and `grid_count` [backend_api_python/app/services/grid/levels.py:18-18]().
*   **Arithmetic**: Equal price distance between levels [backend_api_python/tests/test_grid_engine.py:12-17]().
*   **Geometric**: Equal percentage distance between levels.
*   **Cells**: A grid with $N$ levels contains $N-1$ cells. Each cell tracks its own state (e.g., `long_filled`, `short_filled`) [backend_api_python/app/services/live_trading/grid_cells.py:21-21]().

### Order Management and Recovery
The engine uses `GridRestingOrderRepository` to persist the state of every limit order placed on the exchange [backend_api_python/app/services/grid/resting_orders_repo.py:112-113](). 
*   **Idempotency**: Client Order IDs (COIDs) are generated using `make_grid_client_order_id`, incorporating the strategy ID and cell index to prevent duplicate orders during restarts [backend_api_python/app/services/grid/exchange_orders.py:34-46]().
*   **Boundary Actions**: If the price moves outside the grid bounds, the engine executes a `boundary_action`: `pause` (stop placing new orders), `stop_loss` (close positions and stop strategy), or `hold` [backend_api_python/app/services/grid/config.py:71-73]().

Sources: [backend_api_python/app/services/grid/engine.py:127-131](), [backend_api_python/app/services/grid/resting_orders_repo.py:24-46](), [backend_api_python/tests/test_grid_engine.py:178-188]()

## Fill Polling and Reconciliation

Because grid bots rely on "Maker" orders, the system must asynchronously detect when these orders are filled on the exchange.

### Grid Fill Poller
The `GridFillPoller` is a background thread that monitors open orders across all active grid strategies [backend_api_python/app/services/grid/poller.py:35-44]().
*   **Rate Limiting**: It implements per-credential request budgets (`GRID_FILL_MAX_REQ_PER_CREDENTIAL_PER_MIN`) to avoid exchange 429 errors in multi-tenant deployments [backend_api_python/app/services/grid/poller.py:53-55]().
*   **Normalization**: Fill quantities are normalized to base-asset units using `extract_grid_fill_base_qty`, handling exchange-specific quirks like OKX "contracts" vs Binance "quantity" [backend_api_python/app/services/grid/fill_units.py:123-131]().

### Ledger Reconciliation
When a fill is detected, the `record_grid_market_fill` function updates the local strategy ledger (`qd_strategy_positions`) [backend_api_python/app/services/grid/fill_handler.py:17-17](). This ensures the UI and risk systems reflect the current position even if the standard position sync hasn't run yet.

**Grid Fill and Reconciliation Logic**
```mermaid
sequenceDiagram
    participant P as GridFillPoller
    participant E as Exchange API
    participant R as GridRestingOrderRepository
    participant L as Strategy Ledger (L3)

    P->>R: list_open()
    R-->>P: List[GridRestingOrder]
    P->>E: query_grid_order_fill(coid)
    E-->>P: {status: "filled", filled_qty: 1.0}
    P->>R: update_status(id, "filled")
    P->>L: upsert_position(strategy_id, symbol, size)
```
Sources: [backend_api_python/app/services/grid/poller.py:123-155](), [backend_api_python/app/services/live_trading/strategy_position_sync.py:35-49](), [backend_api_python/app/services/grid/fill_units.py:161-165]()

## DCA Bot Logic

DCA (Dollar Cost Averaging) bots utilize a simplified version of the grid logic but focus on "Safety Orders" and "Base Orders" rather than a continuous resting grid.

*   **Initial Position**: Uses `_target_initial_base_qty` to calculate the first entry based on `initial_position_pct` [backend_api_python/app/services/grid/engine.py:110-116]().
*   **Incremental Entries**: Managed through the `enqueue_market` signal function, which allows the bot to transition from resting limit orders to immediate market execution if specific price triggers are met [backend_api_python/app/services/grid/engine.py:40-41]().
*   **Position Sync**: DCA bots often use the `fills` ledger mode, where the local position is calculated strictly from executed trades to avoid noise from other strategies on the same account [backend_api_python/app/services/live_trading/strategy_position_sync.py:25-32]().

Sources: [backend_api_python/app/services/grid/engine.py:200-210](), [backend_api_python/app/services/live_trading/strategy_position_sync.py:108-123]()

---

# Page: Exchange and Broker Integrations

# Exchange and Broker Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/data_sources/rate_limiter.py](backend_api_python/app/data_sources/rate_limiter.py)
- [backend_api_python/app/data_sources/tencent.py](backend_api_python/app/data_sources/tencent.py)
- [backend_api_python/app/routes/credentials.py](backend_api_python/app/routes/credentials.py)
- [backend_api_python/app/services/live_trading/base.py](backend_api_python/app/services/live_trading/base.py)
- [backend_api_python/app/services/live_trading/binance.py](backend_api_python/app/services/live_trading/binance.py)
- [backend_api_python/app/services/live_trading/binance_spot.py](backend_api_python/app/services/live_trading/binance_spot.py)
- [backend_api_python/app/services/live_trading/bitget.py](backend_api_python/app/services/live_trading/bitget.py)
- [backend_api_python/app/services/live_trading/bitget_spot.py](backend_api_python/app/services/live_trading/bitget_spot.py)
- [backend_api_python/app/services/live_trading/bybit.py](backend_api_python/app/services/live_trading/bybit.py)
- [backend_api_python/app/services/live_trading/execution.py](backend_api_python/app/services/live_trading/execution.py)
- [backend_api_python/app/services/live_trading/factory.py](backend_api_python/app/services/live_trading/factory.py)
- [backend_api_python/app/services/live_trading/okx.py](backend_api_python/app/services/live_trading/okx.py)
- [backend_api_python/app/services/live_trading/symbols.py](backend_api_python/app/services/live_trading/symbols.py)
- [backend_api_python/app/services/portfolio_monitor.py](backend_api_python/app/services/portfolio_monitor.py)
- [backend_api_python/tests/test_bitget_spot_sizing.py](backend_api_python/tests/test_bitget_spot_sizing.py)
- [backend_api_python/tests/test_exchange_fee_rate_params.py](backend_api_python/tests/test_exchange_fee_rate_params.py)
- [backend_api_python/tests/test_okx_fee_rate.py](backend_api_python/tests/test_okx_fee_rate.py)

</details>



QuantDinger provides a unified live trading adapter layer that abstracts the complexities of different exchange and broker APIs. This layer is responsible for normalizing order placement, position queries, and fill reconciliation across a variety of crypto exchanges and traditional financial brokers.

## Live Trading Adapter Architecture

The integration layer is built around a factory pattern that instantiates specialized clients based on user credentials. These clients inherit from a common base and implement a standardized interface to ensure that the strategy engine can interact with any supported venue without platform-specific logic.

### Base Interface and REST Client
The `BaseRestClient` provides the foundational logic for all direct exchange connections, handling low-level concerns such as SSL verification, timeout management, and file descriptor exhaustion guards.

*   **Standardized Results**: Adapters return `LiveOrderResult` objects containing normalized fields like `filled` quantity and `avg_price` [backend_api_python/app/services/live_trading/base.py:89-95]().
*   **Resource Protection**: The system includes specific checks for file descriptor exhaustion to prevent cascading failures during high-frequency trading [backend_api_python/app/services/live_trading/base.py:102-108]().
*   **Security**: All clients ensure that sensitive headers are Latin-1 compatible to prevent crashes in the underlying HTTP libraries [backend_api_python/app/services/live_trading/base.py:154-163]().

### Client Factory and Environment Management
The `create_client` factory is the entry point for generating trading adapters. It handles the mapping between internal exchange IDs and their respective implementation classes [backend_api_python/app/services/live_trading/factory.py:212-250]().

*   **Environment Detection**: The system distinguishes between `live`, `demo` (paper trading), and `testnet` environments based on the provided configuration [backend_api_python/app/services/live_trading/factory.py:80-123]().
*   **Market Scope**: Supports filtering by `spot`, `swap` (perpetual futures), or `both` [backend_api_python/app/services/live_trading/factory.py:125-132]().

### Logic Flow: Strategy to Exchange
The following diagram illustrates how a generic order intent from a strategy is processed through the factory and normalized by the specific adapter.

**Order Execution Flow**
```mermaid
graph TD
    subgraph "Strategy Space"
        A["OrderIntent"] --> B["PendingOrderWorker"]
    end

    subgraph "Adapter Layer"
        B --> C["factory.create_client()"]
        C --> D["BaseRestClient Implementation"]
        D --> E["_dec_str() / _floor_to_step()"]
    end

    subgraph "Exchange Space"
        E --> F["Binance / OKX / IBKR API"]
    end

    style D stroke-width:2px
    style C stroke-width:2px
```
**Sources:** [backend_api_python/app/services/live_trading/factory.py:212-220](), [backend_api_python/app/services/live_trading/base.py:111-120]()

## Normalization and Precision Handling

A critical role of the adapters is normalizing quantities and prices to meet strict exchange requirements (e.g., `LOT_SIZE` or `PRICE_FILTER`).

*   **Precision Control**: Each adapter implements `_dec_str` to convert Python `Decimal` objects into strings with the exact precision required by the exchange, avoiding scientific notation that many APIs reject [backend_api_python/app/services/live_trading/binance.py:61-105]().
*   **Step Size Rounding**: The `_floor_to_step` utility ensures that order quantities are rounded down to the nearest valid increment allowed by the exchange [backend_api_python/app/services/live_trading/okx.py:172-180]().
*   **Symbol Normalization**: Adapters use a centralized `symbols.py` utility to convert internal symbol formats (e.g., `BTC/USDT:USDT`) into exchange-specific strings like `BTCUSDT` or `BTC-USDT-SWAP` [backend_api_python/tests/test_exchange_fee_rate_params.py:24-35]().

## Supported Integrations

QuantDinger categorizes its integrations into Crypto Exchanges and Traditional Brokers.

### Crypto Exchange Adapters
These adapters connect directly to REST and WebSocket APIs for high-speed execution and real-time data.
*   **Binance**: Supports both Spot and USDT-M Futures [backend_api_python/app/services/live_trading/binance.py:24-30]().
*   **OKX**: Specialized for perpetual swap orders with support for simulated trading modes [backend_api_python/app/services/live_trading/okx.py:25-56]().
*   **Bitget**: Separate implementations for Spot and "Mix" (Futures) contracts [backend_api_python/app/services/live_trading/bitget.py:26-38]().
*   **Bybit**: V5 API implementation for unified account support [backend_api_python/app/services/live_trading/bybit.py:27-41]().

For implementation details on order placement and fee handling for these venues, see [Crypto Exchange Adapters](#5.1).

### Stock and Futures Broker Adapters
Traditional brokerages often require specialized session management and different order types (e.g., fractional shares or bracket orders).
*   **Interactive Brokers (IBKR)**: Managed via `ib_insync` with support for TWS/Gateway socket connections.
*   **Alpaca**: REST-based integration for US equities and crypto with native paper trading support.

For details on broker session management and asset-specific quirks, see [Stock and Futures Broker Adapters](#5.2).

## Entity Mapping

The following diagram maps the logical concepts used in the documentation to the specific Python classes and files in the codebase.

**Code Entity Map**
```mermaid
classDiagram
    class "BaseRestClient" {
        <<File: base.py>>
        _request()
        _now_ms()
    }
    class "BinanceFuturesClient" {
        <<File: binance.py>>
        place_order()
        get_position()
    }
    class "OkxClient" {
        <<File: okx.py>>
        set_leverage()
        _dec_str()
    }
    class "factory.py" {
        create_client()
        exchange_trading_environment()
    }

    "BaseRestClient" <|-- "BinanceFuturesClient"
    "BaseRestClient" <|-- "OkxClient"
    "factory.py" ..> "BaseRestClient" : creates
```
**Sources:** [backend_api_python/app/services/live_trading/base.py:111-115](), [backend_api_python/app/services/live_trading/factory.py:212-215](), [backend_api_python/app/services/live_trading/binance.py:24-27](), [backend_api_python/app/services/live_trading/okx.py:25-27]()

---

**Sources:**
- `BaseRestClient` and `LiveOrderResult`: [backend_api_python/app/services/live_trading/base.py:89-120]()
- Factory Logic: [backend_api_python/app/services/live_trading/factory.py:1-250]()
- Precision Logic: [backend_api_python/app/services/live_trading/binance.py:61-105]()
- Fee Rate Normalization: [backend_api_python/tests/test_exchange_fee_rate_params.py:1-126]()

---

# Page: Crypto Exchange Adapters

# Crypto Exchange Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/routes/auth.py](backend_api_python/app/routes/auth.py)
- [backend_api_python/app/routes/billing.py](backend_api_python/app/routes/billing.py)
- [backend_api_python/app/routes/dashboard.py](backend_api_python/app/routes/dashboard.py)
- [backend_api_python/app/routes/user.py](backend_api_python/app/routes/user.py)
- [backend_api_python/app/services/live_trading/binance.py](backend_api_python/app/services/live_trading/binance.py)
- [backend_api_python/app/services/live_trading/binance_spot.py](backend_api_python/app/services/live_trading/binance_spot.py)
- [backend_api_python/app/services/live_trading/bitget.py](backend_api_python/app/services/live_trading/bitget.py)
- [backend_api_python/app/services/live_trading/bitget_spot.py](backend_api_python/app/services/live_trading/bitget_spot.py)
- [backend_api_python/app/services/live_trading/bybit.py](backend_api_python/app/services/live_trading/bybit.py)
- [backend_api_python/app/services/live_trading/coinbase_exchange.py](backend_api_python/app/services/live_trading/coinbase_exchange.py)
- [backend_api_python/app/services/live_trading/funding_reconciliation.py](backend_api_python/app/services/live_trading/funding_reconciliation.py)
- [backend_api_python/app/services/live_trading/gate.py](backend_api_python/app/services/live_trading/gate.py)
- [backend_api_python/app/services/live_trading/kraken.py](backend_api_python/app/services/live_trading/kraken.py)
- [backend_api_python/app/services/live_trading/kraken_futures.py](backend_api_python/app/services/live_trading/kraken_futures.py)
- [backend_api_python/app/services/live_trading/okx.py](backend_api_python/app/services/live_trading/okx.py)
- [backend_api_python/app/services/live_trading/records.py](backend_api_python/app/services/live_trading/records.py)
- [backend_api_python/app/services/oauth_service.py](backend_api_python/app/services/oauth_service.py)
- [backend_api_python/app/services/usdt_payment_service.py](backend_api_python/app/services/usdt_payment_service.py)
- [backend_api_python/app/services/user_service.py](backend_api_python/app/services/user_service.py)
- [backend_api_python/tests/test_bitget_spot_sizing.py](backend_api_python/tests/test_bitget_spot_sizing.py)
- [backend_api_python/tests/test_exchange_fee_rate_params.py](backend_api_python/tests/test_exchange_fee_rate_params.py)
- [backend_api_python/tests/test_okx_fee_rate.py](backend_api_python/tests/test_okx_fee_rate.py)

</details>



The Crypto Exchange Adapters in QuantDinger provide a normalized interface for interacting with various cryptocurrency exchanges. These adapters handle the complexities of direct REST API communication, request signing, symbol normalization, and exchange-specific constraints like lot size and price filters.

## Core Adapter Architecture

All crypto adapters inherit from `BaseRestClient` and implement the `BaseLiveTrading` interface. This ensures a consistent contract for the `TradingExecutor` regardless of the underlying exchange.

### Class Relationship Diagram

This diagram maps the natural language concepts of exchange adapters to their specific code entities.

```mermaid
graph TD
    subgraph "Base Layer"
        BaseLiveTrading["BaseLiveTrading Interface"]
        BaseRestClient["BaseRestClient (HTTP Utilities)"]
    end

    subgraph "Implementations"
        BinanceFuturesClient["BinanceFuturesClient"]
        BinanceSpotClient["BinanceSpotClient"]
        OkxClient["OkxClient"]
        BitgetMixClient["BitgetMixClient (Futures)"]
        BitgetSpotClient["BitgetSpotClient"]
        BybitClient["BybitClient (v5)"]
    end

    BinanceFuturesClient --|> BaseRestClient
    BinanceSpotClient --|> BaseRestClient
    OkxClient --|> BaseRestClient
    BitgetMixClient --|> BaseRestClient
    BitgetSpotClient --|> BaseRestClient
    BybitClient --|> BaseRestClient

    BinanceFuturesClient -.-> BaseLiveTrading
    BinanceSpotClient -.-> BaseLiveTrading
    OkxClient -.-> BaseLiveTrading
    BitgetMixClient -.-> BaseLiveTrading
    BitgetSpotClient -.-> BaseLiveTrading
    BybitClient -.-> BaseLiveTrading
```
**Sources:** 
- `backend_api_python/app/services/live_trading/binance.py:24-32`
- `backend_api_python/app/services/live_trading/binance_spot.py:21-29`
- `backend_api_python/app/services/live_trading/okx.py:25-57`
- `backend_api_python/app/services/live_trading/bitget.py:26-51`
- `backend_api_python/app/services/live_trading/bybit.py:27-42`

## Implementation Details by Exchange

### Binance (Spot & Futures)
Binance adapters utilize HMAC SHA256 signing for all private endpoints. A key feature is the `_time_offset_ms` management to prevent `-1021` errors (Timestamp for this request is outside of the recvWindow) caused by clock drift [backend_api_python/app/services/live_trading/binance.py:49-51]().

*   **Precision Handling:** Binance requires strict adherence to `LOT_SIZE` and `PRICE_FILTER`. The `_dec_str` method [backend_api_python/app/services/live_trading/binance.py:61-105]() ensures quantities are quantized correctly using `ROUND_DOWN` to avoid exceeding exchange limits.
*   **Broker Identification:** QuantDinger identifies itself using specific Broker IDs: `HBpUbQjT` for Futures [backend_api_python/app/services/live_trading/binance.py:25]() and `A2NAPZAC` for Spot [backend_api_python/app/services/live_trading/binance_spot.py:22]().

### OKX
The `OkxClient` focuses on Perpetual Swaps and Spot. It implements a unique `_ensure_header_safe_ascii` check [backend_api_python/app/services/live_trading/okx.py:29-44]() because OKX credentials (API Key, Passphrase) are sent in HTTP headers, which crash if they contain non-ASCII characters (e.g., smart quotes or Chinese characters).

*   **Caching:** To reduce API latency and rate-limit hits, the client caches instrument metadata (`_inst_cache`) and account configurations (`_acct_cfg_cache`) for 300 and 30 seconds respectively [backend_api_python/app/services/live_trading/okx.py:67-75]().
*   **Signing:** Uses Base64 encoded HMAC SHA256: `base64(hmac_sha256(secret, timestamp + method + request_path + body))` [backend_api_python/app/services/live_trading/okx.py:5]().

### Bitget (Spot & Futures)
Bitget implementation is split into `BitgetSpotClient` and `BitgetMixClient` (for USDT-margined futures).

*   **Fee Handling:** The `_parse_fee_detail` function [backend_api_python/app/services/live_trading/bitget.py:82-117]() handles Bitget's complex fee reporting, which may arrive as a JSON string or a list of dictionaries, summing multiple fee components (e.g., deduction fees).
*   **Channel Codes:** Both clients use the channel code `qvz9x` [backend_api_python/app/services/live_trading/bitget.py:27]() for order placement paths.

### Bybit
The `BybitClient` implements the V5 API. It supports both `linear` (perpetual) and `spot` categories [backend_api_python/app/services/live_trading/bybit.py:37]().

*   **Clock Sync:** Similar to Binance, Bybit is sensitive to clock drift. The adapter implements a `_time_sync_ttl_sec` of 55 seconds to periodically refresh the server time offset [backend_api_python/app/services/live_trading/bybit.py:71]().
*   **Hedge Mode:** Supports explicit hedge mode configuration via `_pos_mode_cache` [backend_api_python/app/services/live_trading/bybit.py:74]().

## Order Execution Flow

The following diagram illustrates how a generic order intent flows through the adapter layer to a remote exchange.

```mermaid
sequenceDiagram
    participant Worker as PendingOrderWorker
    participant Adapter as ExchangeAdapter (e.g. OkxClient)
    participant Signer as _sign()
    participant Remote as Exchange API

    Worker->>Adapter: place_order(symbol, side, qty, price)
    Adapter->>Adapter: _get_inst_info() (Cache Lookup)
    Adapter->>Adapter: _dec_str() (Normalize Precision)
    Adapter->>Signer: Generate Signature (HMAC-SHA256)
    Adapter->>Remote: POST /api/v5/trade/order
    Remote-->>Adapter: JSON Response (ordId)
    Adapter-->>Worker: LiveOrderResult(order_id, status)
```
**Sources:** 
- `backend_api_python/app/services/live_trading/okx.py:83-162` (Precision)
- `backend_api_python/app/services/live_trading/okx.py:5` (Signing)
- `backend_api_python/app/services/live_trading/base.py:18` (Result Contract)

## Common Utilities and Quirks

### Precision and Sizing
Every exchange has specific rules for quantity steps. The adapters provide a `_floor_to_step` utility to ensure orders are not rejected for invalid sizes.
*   **Binance:** Uses `LOT_SIZE` filter [backend_api_python/app/services/live_trading/binance_spot.py:172]().
*   **Bitget:** Uses `sizeStep` or `quantityScale` [backend_api_python/app/services/live_trading/bitget.py:123]().
*   **OKX:** Uses `lotSz` precision [backend_api_python/app/services/live_trading/okx.py:86]().

### Symbol Normalization
QuantDinger uses a standard internal symbol format (e.g., `BTC/USDT`). Each adapter uses a translation utility to convert these to exchange-native strings:
*   `to_binance_futures_symbol` [backend_api_python/app/services/live_trading/binance.py:21]()
*   `to_okx_swap_inst_id` [backend_api_python/app/services/live_trading/okx.py:22]()
*   `to_bitget_um_symbol` [backend_api_python/app/services/live_trading/bitget.py:23]()
*   `to_bybit_symbol` [backend_api_python/app/services/live_trading/bybit.py:24]()

### Error Handling
Adapters wrap network and API errors into a unified `LiveTradingError` [backend_api_python/app/services/live_trading/base.py:18](). This allows the `PendingOrderWorker` to implement consistent retry and failover logic without knowing the specific error codes of each exchange.

**Sources:**
- `backend_api_python/app/services/live_trading/base.py:1-20`
- `backend_api_python/app/services/live_trading/binance.py:1-171`
- `backend_api_python/app/services/live_trading/okx.py:1-180`
- `backend_api_python/app/services/live_trading/bitget.py:1-152`
- `backend_api_python/app/services/live_trading/bybit.py:1-178`

---

# Page: Stock and Futures Broker Adapters

# Stock and Futures Broker Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/routes/alpaca.py](backend_api_python/app/routes/alpaca.py)
- [backend_api_python/app/routes/community.py](backend_api_python/app/routes/community.py)
- [backend_api_python/app/routes/ibkr.py](backend_api_python/app/routes/ibkr.py)
- [backend_api_python/app/services/alpaca_trading/README.md](backend_api_python/app/services/alpaca_trading/README.md)
- [backend_api_python/app/services/alpaca_trading/__init__.py](backend_api_python/app/services/alpaca_trading/__init__.py)
- [backend_api_python/app/services/alpaca_trading/client.py](backend_api_python/app/services/alpaca_trading/client.py)
- [backend_api_python/app/services/alpaca_trading/symbols.py](backend_api_python/app/services/alpaca_trading/symbols.py)
- [backend_api_python/app/services/ibkr_trading/README.md](backend_api_python/app/services/ibkr_trading/README.md)
- [backend_api_python/app/services/ibkr_trading/__init__.py](backend_api_python/app/services/ibkr_trading/__init__.py)
- [backend_api_python/app/services/ibkr_trading/client.py](backend_api_python/app/services/ibkr_trading/client.py)
- [backend_api_python/app/utils/broker_session.py](backend_api_python/app/utils/broker_session.py)
- [backend_api_python/app/utils/credential_crypto.py](backend_api_python/app/utils/credential_crypto.py)
- [backend_api_python/scripts/backend_quality_baseline.json](backend_api_python/scripts/backend_quality_baseline.json)
- [backend_api_python/tests/test_agent_v1_saas_guard.py](backend_api_python/tests/test_agent_v1_saas_guard.py)
- [backend_api_python/tests/test_global_market_adanos.py](backend_api_python/tests/test_global_market_adanos.py)
- [backend_api_python/tests/test_settings_secret_masking.py](backend_api_python/tests/test_settings_secret_masking.py)

</details>



QuantDinger provides specialized adapters for US equities and futures trading through **Alpaca Markets** and **Interactive Brokers (IBKR)**. Unlike the unified CCXT-based crypto exchange layer, these adapters handle broker-specific authentication (REST vs. TWS Socket), asset class normalization (US Stocks, ETFs, Crypto, Futures), and multi-tenant session management.

## Multi-Tenant Session Management

To support SaaS deployments where multiple users may be connected to different broker accounts simultaneously, QuantDinger uses the `BrokerSessionRegistry`. This utility prevents the "single-global-client" bug where orders from User B could accidentally be routed through User A's connection.

### BrokerSessionRegistry
The `BrokerSessionRegistry` is a thread-safe map that keys broker client instances by a tuple of `(user_id, broker_name)` [app/utils/broker_session.py:31-52](). 

*   **Isolation**: Every authenticated request retrieves its specific client via `flask.g.user_id` [app/utils/broker_session.py:54-68]().
*   **Lifecycle**: When a user reconnects or updates credentials, the registry calls `disconnect()` on the old client before replacing it [app/utils/broker_session.py:75-89]().
*   **Persistence**: Credentials for these sessions are stored in the `qd_exchange_credentials` table, encrypted using `Fernet` via the `CREDENTIAL_ENCRYPTION_KEY` [app/utils/credential_crypto.py:48-53](), [app/routes/alpaca.py:124-179]().

**Sources**: [app/utils/broker_session.py:1-117](), [app/utils/credential_crypto.py:1-82](), [app/routes/alpaca.py:27-29]()

---

## Alpaca Adapter

The Alpaca adapter uses the `alpaca-py` SDK to interact with Alpaca's REST API. It supports US stocks, ETFs, and crypto [app/services/alpaca_trading/client.py:1-6]().

### Key Features
*   **Mode Detection**: Automatically detects "Paper" vs "Live" modes based on the API Key prefix (`PK` for Paper, `AK` for Live) [app/routes/alpaca.py:50-51]().
*   **Asset Normalization**: The `normalize_symbol` function converts common formats (e.g., `BTC/USDT`) to Alpaca-specific requirements (e.g., `BTC/USD`) and handles class-share dots (e.g., `BRK/B` to `BRK.B`) [app/services/alpaca_trading/symbols.py:69-110]().
*   **Fractional Shares**: Supports placing orders by quantity or notional value [app/services/alpaca_trading/README.md:13]().

### Alpaca Implementation Data Flow

The following diagram illustrates the flow from a REST request to the Alpaca SDK.

Title: Alpaca Order Execution Flow
```mermaid
graph TD
    subgraph "Web API Layer"
        R["app/routes/alpaca.py"] -- "place_order()" --> SR["BrokerSessionRegistry"]
    end

    subgraph "Service Layer"
        SR -- "get()" --> AC["AlpacaClient"]
        AC -- "uses" --> CFG["AlpacaConfig"]
        AC -- "calls" --> TC["alpaca.trading.client.TradingClient"]
    end

    subgraph "Normalization"
        AC -- "normalize_symbol()" --> SYM["app/services/alpaca_trading/symbols.py"]
    end

    TC -- "REST HTTPS" --> M["Alpaca Markets API"]
```
**Sources**: [app/routes/alpaca.py:207-240](), [app/services/alpaca_trading/client.py:170-190](), [app/services/alpaca_trading/symbols.py:69-74]()

---

## Interactive Brokers (IBKR) Adapter

The IBKR adapter facilitates trading via **Trader Workstation (TWS)** or **IB Gateway**. Unlike Alpaca's stateless REST approach, IBKR requires a stateful socket connection.

### Connection Management
Connections are established via `IBKRClient` using `host`, `port`, and `clientId` [app/routes/ibkr.py:67-89]().
*   **TWS Live**: Port 7496
*   **TWS Paper**: Port 7497
*   **Gateway Live**: Port 4001
*   **Gateway Paper**: Port 4002

### Implementation Details
*   **Hedge Mode**: Supports IBKR's specific account configurations for hedging.
*   **Bracket Orders**: Wraps complex order types including Take Profit and Stop Loss attached to a parent order [app/routes/ibkr.py:207-220]().
*   **Status Monitoring**: The `get_connection_status()` method provides real-time feedback on the socket state [app/routes/ibkr.py:47-58]().

**Sources**: [app/routes/ibkr.py:1-42](), [app/services/ibkr_trading/client.py:1-20]()

---

## Technical Comparison

| Feature | Alpaca Adapter | IBKR Adapter |
| :--- | :--- | :--- |
| **Communication** | REST (Stateless) | TCP Socket (Stateful) |
| **Primary Library** | `alpaca-py` | `ib_insync` |
| **ID Format** | UUID String | Integer |
| **Crypto Support** | Native (BTC/USD) | Via IBKR Crypto (Limited) |
| **Extended Hours** | Supported (Limit orders) | Supported (Configurable) |
| **Authentication** | API Key & Secret | Host/Port/Client ID |

**Sources**: [app/services/alpaca_trading/README.md:125-133](), [app/routes/alpaca.py:64-79](), [app/routes/ibkr.py:70-79]()

---

## System Mapping: Code Entities to Broker Logic

This diagram bridges the natural language concepts of "Broker Management" to the specific classes and files in the codebase.

Title: Broker Adapter Entity Map
```mermaid
classDiagram
    class BrokerSessionRegistry {
        +get() Any
        +set(client)
        +disconnect_current() bool
        -_clients Dict
    }
    class AlpacaClient {
        +connect() bool
        +place_market_order() OrderResult
        +get_positions() List
        -config AlpacaConfig
    }
    class IBKRClient {
        +connect() bool
        +place_order() OrderResult
        +get_account_summary() Dict
    }
    class CredentialCrypto {
        +encrypt_credential_blob(json)
        +decrypt_credential_blob(stored)
    }

    BrokerSessionRegistry ..> AlpacaClient : manages
    BrokerSessionRegistry ..> IBKRClient : manages
    AlpacaClient ..> CredentialCrypto : uses for persistence
    IBKRClient ..> CredentialCrypto : uses for persistence

    style BrokerSessionRegistry fill:#f9f,stroke:#333,stroke-width:2px
```
**Sources**: [app/utils/broker_session.py:31-52](), [app/services/alpaca_trading/client.py:170-184](), [app/utils/credential_crypto.py:48-56](), [app/routes/ibkr.py:16-18]()

## Error Handling and Normalization

Both adapters implement custom error formatting to provide actionable feedback to users, particularly for common connectivity issues.

*   **Alpaca 400 Errors**: `_format_alpaca_error` specifically identifies WebSocket authentication failures and symbol format issues (e.g., reminding users to use `BTC/USD` instead of `BTC/USDT`) [app/services/alpaca_trading/client.py:60-78]().
*   **Symbol Inference**: The system can heuristicly determine if a symbol is a stock or crypto based on the presence of slashes or known crypto bases (BTC, ETH, etc.) via `infer_asset_class` [app/services/alpaca_trading/symbols.py:52-66]().

**Sources**: [app/services/alpaca_trading/client.py:60-78](), [app/services/alpaca_trading/symbols.py:16-23]()

---

# Page: Market Data Layer

# Market Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/data_sources/__init__.py](backend_api_python/app/data_sources/__init__.py)
- [backend_api_python/app/data_sources/asia_stock_kline.py](backend_api_python/app/data_sources/asia_stock_kline.py)
- [backend_api_python/app/data_sources/base.py](backend_api_python/app/data_sources/base.py)
- [backend_api_python/app/data_sources/cache_manager.py](backend_api_python/app/data_sources/cache_manager.py)
- [backend_api_python/app/data_sources/circuit_breaker.py](backend_api_python/app/data_sources/circuit_breaker.py)
- [backend_api_python/app/data_sources/cn_stock.py](backend_api_python/app/data_sources/cn_stock.py)
- [backend_api_python/app/data_sources/factory.py](backend_api_python/app/data_sources/factory.py)
- [backend_api_python/app/data_sources/forex.py](backend_api_python/app/data_sources/forex.py)
- [backend_api_python/app/data_sources/futures.py](backend_api_python/app/data_sources/futures.py)
- [backend_api_python/app/data_sources/us_stock.py](backend_api_python/app/data_sources/us_stock.py)
- [backend_api_python/app/markets/registry.py](backend_api_python/app/markets/registry.py)
- [backend_api_python/app/routes/kline.py](backend_api_python/app/routes/kline.py)
- [backend_api_python/app/routes/market.py](backend_api_python/app/routes/market.py)
- [backend_api_python/app/services/kline.py](backend_api_python/app/services/kline.py)
- [backend_api_python/tests/test_three_minute_timeframe.py](backend_api_python/tests/test_three_minute_timeframe.py)

</details>



The Market Data Layer in QuantDinger is a unified, multi-tier system designed to provide consistent OHLCV (K-line) and ticker data across diverse asset classes, including Crypto, US Stocks, CN Stocks, HK Stocks, Forex, Futures, and MOEX [backend_api_python/app/markets/registry.py:21-29](). It abstracts the complexities of multiple upstream APIs (CCXT, yfinance, Twelve Data, Tiingo, AkShare) into a standardized interface for both the frontend UI and the Strategy Engine.

## Two-Tier Architecture

QuantDinger separates market data concerns into two distinct layers:

1.  **Data Sources (`data_sources`)**: Low-level adapters that implement the `BaseDataSource` interface. They handle raw API communication, normalization of vendor-specific data shapes, and specific error handling for each provider [backend_api_python/app/data_sources/base.py:28-56]().
2.  **Data Providers & Services**: Higher-level services like `KlineService` that coordinate caching, fallback logic, and complex data types like macroeconomics or news [backend_api_python/app/services/kline.py:14-18]().

### Data Flow Overview

The following diagram illustrates how a request for market data flows from the API through the factory to the specific adapters.

**Market Data Entity Mapping**
```mermaid
graph TD
    subgraph "API Space"
        R["/api/kline"] --> KS["KlineService"]
        R2["/api/market/symbols/search"] --> SS["SymbolSearch"]
    end

    subgraph "Service Space"
        KS --> DSF["DataSourceFactory.get_source()"]
        KS --> CM["CacheManager (Redis/Local)"]
    end

    subgraph "Adapter Space (data_sources)"
        DSF --> CDS["CryptoDataSource (CCXT)"]
        DSF --> USDS["USStockDataSource (yfinance/Finnhub)"]
        DSF --> CNDS["CNStockDataSource (Multi-Tier)"]
        DSF --> FXDS["ForexDataSource (TwelveData/Tiingo)"]
    end

    subgraph "External Providers"
        CDS --> BIN["Binance/OKX/etc"]
        USDS --> YF["yfinance"]
        USDS --> FH["Finnhub"]
        CNDS --> AK["AkShare"]
        FXDS --> TD["Twelve Data"]
    end

    style DSF stroke-width:4px
    style CDS stroke-width:2px
```
**Sources:** [backend_api_python/app/routes/kline.py:64-131](), [backend_api_python/app/data_sources/factory.py:71-156](), [backend_api_python/app/services/kline.py:21-69]()

## DataSourceFactory

The `DataSourceFactory` is the central registry for all market data adapters. It uses a normalization process to map various input strings (e.g., "us_stock", "equity", "alpaca") to canonical market keys like `USStock` [backend_api_python/app/data_sources/factory.py:30-68]().

*   **Normalization**: The `normalize_market` method ensures that regardless of the source (web UI or AI agent), the correct adapter is selected [backend_api_python/app/data_sources/factory.py:102-134]().
*   **Source Mapping**: Maps canonical markets to specific class implementations, such as `CryptoDataSource` for "Crypto" or `ForexDataSource` for "Forex" [backend_api_python/app/data_sources/factory.py:186-202]().

**Sources:** [backend_api_python/app/data_sources/factory.py:71-202]()

## Resiliency and Performance

To ensure high availability and minimize latency, the Market Data Layer implements several protective patterns:

### Caching and Request Guarding
QuantDinger uses a multi-layered caching strategy. 
*   **Application Cache**: `DataCache` provides thread-safe LRU eviction and TTL management for real-time quotes and K-lines [backend_api_python/app/data_sources/cache_manager.py:43-64]().
*   **Request Guard**: The `guarded_cached` utility in the API layer prevents "cache stampedes" by managing concurrency and providing stale-while-revalidate capabilities [backend_api_python/app/routes/kline.py:115-131]().

### Rate Limiting and Circuit Breakers
*   **Circuit Breakers**: Individual data sources are wrapped in circuit breakers to prevent failing upstreams from hanging the system [backend_api_python/app/data_sources/__init__.py:18-21]().
*   **Rate Limiting**: Adapters include logic for exponential backoff and "transient error" detection to handle API rate limits gracefully [backend_api_python/app/data_sources/asia_stock_kline.py:50-74]().
*   **Resource Guard**: Monitors file descriptor (FD) availability before initiating expensive network calls to prevent system exhaustion [backend_api_python/app/data_sources/asia_stock_kline.py:216-220]().

### Multi-Tier Fallback
For complex markets like China A-Shares, the system uses a tiered fallback mechanism:
1.  **Tier 1**: Paid, reliable providers (e.g., Twelve Data) [backend_api_python/app/data_sources/cn_stock.py:65-68]().
2.  **Tier 2**: Fast, free regional providers (e.g., Tencent) [backend_api_python/app/data_sources/cn_stock.py:78-82]().
3.  **Tier 3**: Global fallbacks (e.g., yfinance) [backend_api_python/app/data_sources/cn_stock.py:93-96]().
4.  **Tier 4**: Fragile/Community scrapers (e.g., AkShare) [backend_api_python/app/data_sources/cn_stock.py:106-110]().

**Sources:** [backend_api_python/app/data_sources/cache_manager.py:43-139](), [backend_api_python/app/data_sources/cn_stock.py:30-124](), [backend_api_python/app/data_sources/asia_stock_kline.py:50-74]()

## Sub-Topics

### [Market Data Sources](#6.1)
Detailed documentation on raw market data adapters. Covers CCXT for crypto, yfinance/Finnhub for US stocks, and the specialized fallback logic for Asian markets. Includes details on timeframe resampling (e.g., creating 3m bars from 1m data) and symbol normalization.
For details, see [Market Data Sources](#6.1).

### [Data Providers: Macro, News, and Sentiment](#6.2)
Overview of non-price data streams. Covers the integration with FRED/BLS for economic indicators, news sentiment via Adanos, and the multi-provider search service (Tavily/GDELT) used by AI agents for market context.
For details, see [Data Providers: Macro, News, and Sentiment](#6.2).

**Sources:** [backend_api_python/app/markets/registry.py:36-198](), [backend_api_python/app/routes/market.py:157-175]()

---

# Page: Market Data Sources

# Market Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/data_sources/asia_stock_kline.py](backend_api_python/app/data_sources/asia_stock_kline.py)
- [backend_api_python/app/data_sources/base.py](backend_api_python/app/data_sources/base.py)
- [backend_api_python/app/data_sources/crypto.py](backend_api_python/app/data_sources/crypto.py)
- [backend_api_python/app/data_sources/factory.py](backend_api_python/app/data_sources/factory.py)
- [backend_api_python/app/data_sources/forex.py](backend_api_python/app/data_sources/forex.py)
- [backend_api_python/app/data_sources/futures.py](backend_api_python/app/data_sources/futures.py)
- [backend_api_python/app/data_sources/moex.py](backend_api_python/app/data_sources/moex.py)
- [backend_api_python/app/data_sources/rate_limiter.py](backend_api_python/app/data_sources/rate_limiter.py)
- [backend_api_python/app/data_sources/tencent.py](backend_api_python/app/data_sources/tencent.py)
- [backend_api_python/app/data_sources/us_stock.py](backend_api_python/app/data_sources/us_stock.py)
- [backend_api_python/app/markets/registry.py](backend_api_python/app/markets/registry.py)
- [backend_api_python/app/routes/kline.py](backend_api_python/app/routes/kline.py)
- [backend_api_python/app/routes/market.py](backend_api_python/app/routes/market.py)
- [backend_api_python/app/services/kline.py](backend_api_python/app/services/kline.py)
- [backend_api_python/app/services/live_trading/base.py](backend_api_python/app/services/live_trading/base.py)
- [backend_api_python/app/services/portfolio_monitor.py](backend_api_python/app/services/portfolio_monitor.py)
- [backend_api_python/app/services/symbol_name.py](backend_api_python/app/services/symbol_name.py)
- [backend_api_python/app/utils/logger.py](backend_api_python/app/utils/logger.py)
- [backend_api_python/scripts/verify_moex.py](backend_api_python/scripts/verify_moex.py)
- [backend_api_python/tests/test_crypto_timeframe_resample.py](backend_api_python/tests/test_crypto_timeframe_resample.py)
- [backend_api_python/tests/test_moex_data_source.py](backend_api_python/tests/test_moex_data_source.py)
- [backend_api_python/tests/test_three_minute_timeframe.py](backend_api_python/tests/test_three_minute_timeframe.py)

</details>



The Market Data layer in QuantDinger is a multi-tier architecture designed to provide normalized OHLCV (Open, High, High, Low, Close, Volume) data and real-time quotes across diverse asset classes. It abstracts away the complexities of exchange-specific APIs, rate limiting, and region-specific connectivity issues.

## Data Source Architecture

QuantDinger utilizes a Factory pattern to resolve the appropriate adapter based on the market category. Each adapter inherits from `BaseDataSource` and implements a standardized contract for fetching K-lines and tickers.

### DataSourceFactory Logic
The `DataSourceFactory` [backend_api_python/app/data_sources/factory.py:71-75]() is the central entry point. It maps market strings (e.g., "Crypto", "USStock") to specific implementation classes. It also handles market alias normalization to ensure consistency between the frontend and backend [backend_api_python/app/data_sources/factory.py:30-68]().

**Market Selection Flow:**
1.  **Normalization**: The input string is cleaned and matched against canonical markets [backend_api_python/app/data_sources/factory.py:102-140]().
2.  **Instantiation**: If the source doesn't exist in the singleton `_sources` cache, it is created via `_create_source` [backend_api_python/app/data_sources/factory.py:186-210]().
3.  **Return**: A `BaseDataSource` instance is returned for data retrieval.

**System Entity Mapping: Data Source Resolution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Get Bitcoin data'"]
        MarketType["'Crypto'"]
    end

    subgraph "Code Entity Space"
        Factory["DataSourceFactory.get_source(market)"]
        Registry["_MARKET_ALIASES"]
        CryptoAdapter["CryptoDataSource"]
        USAdapter["USStockDataSource"]
        CNAdapter["CNStockDataSource"]
    end

    UserRequest --> MarketType
    MarketType --> Factory
    Factory --> Registry
    Registry -- "Matches 'crypto'" --> CryptoAdapter
    Registry -- "Matches 'usstock'" --> USAdapter
    Registry -- "Matches 'cnstock'" --> CNAdapter
```
Sources: [backend_api_python/app/data_sources/factory.py:30-156](), [backend_api_python/app/data_sources/base.py:28-31]()

---

## Supported Market Adapters

### 1. Crypto (CCXT)
The `CryptoDataSource` [backend_api_python/app/data_sources/crypto.py:122]() leverages the CCXT library to connect to major exchanges.
- **Default Exchange**: Configurable via `CCXTConfig.DEFAULT_EXCHANGE` (defaults to Binance) [backend_api_python/app/data_sources/crypto.py:147-152]().
- **Scoped Instances**: For live trading, the factory creates "scoped" instances bound to a specific exchange and product type (Spot vs. Swap) to maintain state and rate limits [backend_api_python/app/data_sources/crypto.py:155-178]().
- **Symbol Normalization**: Converts standard symbols to CCXT-compatible strings (e.g., `BTC/USDT:USDT` for linear swaps) [backend_api_python/app/data_sources/crypto.py:200-210]().

### 2. US Stocks
The `USStockDataSource` [backend_api_python/app/data_sources/us_stock.py:18]() uses a prioritized fallback mechanism:
- **Quotes**: Priority is Finnhub (real-time) → Nasdaq API → yfinance `fast_info` [backend_api_python/app/data_sources/us_stock.py:99-145]().
- **K-lines**: Primary source is `yfinance` [backend_api_python/app/data_sources/us_stock.py:21](). It handles symbol variations like preferred shares (e.g., `BRK.B` to `BRK-B`) [backend_api_python/app/data_sources/us_stock.py:86-93]().

### 3. Asia Stocks (CN/HK)
Managed by `AsiaStockKline` [backend_api_python/app/data_sources/asia_stock_kline.py](), which implements a complex multi-tier fallback to handle the "Great Firewall" and data reliability:
- **Tier 1**: Twelve Data (Paid/Global) [backend_api_python/app/data_sources/asia_stock_kline.py:127-138]().
- **Tier 2**: Tencent `fqkline` (Fast, Chinese domestic) [backend_api_python/app/data_sources/asia_stock_kline.py:8-11]().
- **Tier 3**: yfinance.
- **Tier 4**: AkShare (Eastmoney/Sina) [backend_api_python/app/data_sources/asia_stock_kline.py:38-49]().

### 4. MOEX (Moscow Exchange)
The `MOEXDataSource` [backend_api_python/app/data_sources/moex.py]() connects to the MOEX ISS (Information Statistical Server).
- **Timezone**: Explicitly handles Moscow Time (MSK, UTC+3) for candle alignment [backend_api_python/tests/test_moex_data_source.py:64-68]().
- **Policy**: Restricted to "Analysis-Only" mode; live trading is blocked via the `BrokerMarketPolicy` [backend_api_python/tests/test_moex_data_source.py:154-163]().

Sources: [backend_api_python/app/data_sources/crypto.py:122-178](), [backend_api_python/app/data_sources/us_stock.py:18-145](), [backend_api_python/app/data_sources/asia_stock_kline.py:2-14](), [backend_api_python/tests/test_moex_data_source.py:26-32]()

---

## Data Processing Features

### Timeframe Resampling
QuantDinger supports resampling lower-frequency data into higher-frequency buckets when the source does not natively support the requested timeframe (e.g., creating 3m bars from 1m data).
- **Crypto**: Defined in `_RESAMPLE_CANDIDATES` (e.g., 3m from 1m, 4h from 1h) [backend_api_python/app/data_sources/crypto.py:129-133]().
- **MOEX**: Implements custom logic to aggregate 1m bars into 15m or hourly buckets [backend_api_python/tests/test_moex_data_source.py:89-114]().

### Cache Management and Request Guarding
To prevent API rate limit exhaustion (especially during high-concurrency AI analysis), the system uses a `guarded_cached` pattern in `KlineService` [backend_api_python/app/routes/kline.py:115-131]().
- **TTL Logic**: Short intervals (1m) have low TTL (3s), while daily intervals have higher TTL (30s+) [backend_api_python/app/routes/kline.py:21-37]().
- **Concurrency Control**: Limits the number of simultaneous external requests per symbol/market [backend_api_python/app/routes/kline.py:40-61]().

### Rate Limiting and Circuit Breakers
- **Resource Guard**: Monitors process file descriptors (FD). If FD exhaustion is detected, requests are aborted to prevent system instability [backend_api_python/app/data_sources/rate_limiter.py:108-142]().
- **Jitter**: `RateLimiter` adds random sleep intervals between requests to avoid detection by anti-bot systems [backend_api_python/app/data_sources/rate_limiter.py:75-102]().
- **Backoff**: Exponential backoff is applied on transient errors (e.g., 429 Too Many Requests) [backend_api_python/app/data_sources/rate_limiter.py:108-164]().

**Data Flow: Market Data Request**
```mermaid
sequenceDiagram
    participant API as kline_blp (Route)
    participant Guard as RequestGuard (Cache)
    participant SVC as KlineService
    participant Factory as DataSourceFactory
    participant Adapter as Crypto/US/CN Adapter
    participant External as External API (Binance/YF)

    API->>Guard: get_kline(symbol, timeframe)
    alt Cache Hit
        Guard-->>API: Return Cached Data
    else Cache Miss
        Guard->>SVC: Fetch Data
        SVC->>Factory: get_source(market)
        Factory-->>SVC: Return Adapter Instance
        SVC->>Adapter: get_kline(...)
        Adapter->>External: REST/CCXT Request
        External-->>Adapter: Raw JSON
        Adapter->>Adapter: format_kline() (Normalization)
        Adapter-->>SVC: List[Dict]
        SVC-->>Guard: Return Normalized Data
        Guard->>Guard: Store in Redis/Memory
        Guard-->>API: Final Data
    end
```
Sources: [backend_api_python/app/routes/kline.py:64-131](), [backend_api_python/app/data_sources/rate_limiter.py:108-170](), [backend_api_python/app/data_sources/base.py:67-84]()

---

## Technical Constraints & Error Handling

| Feature | Implementation Detail |
| :--- | :--- |
| **Normalization** | `BaseDataSource.format_kline` ensures all prices are rounded to 4 decimals and volumes to 2 [backend_api_python/app/data_sources/base.py:67-84](). |
| **FD Guard** | `assert_fd_available` is called before every external network request [backend_api_python/app/services/live_trading/base.py:134-137](). |
| **Proxy Handling** | `_bypass_proxy` context manager is used for AkShare to ensure domestic Chinese traffic doesn't route through international proxies [backend_api_python/app/data_sources/asia_stock_kline.py:36-49](). |
| **Logging** | `_log_limited` prevents log flooding by deduplicating noisy market data failures within a 60-second window [backend_api_python/app/data_sources/factory.py:86-99](). |

Sources: [backend_api_python/app/data_sources/base.py:67-84](), [backend_api_python/app/services/live_trading/base.py:134-137](), [backend_api_python/app/data_sources/factory.py:86-99]()

---

# Page: Data Providers: Macro, News, and Sentiment

# Data Providers: Macro, News, and Sentiment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitleaksignore](.gitleaksignore)
- [backend_api_python/README.md](backend_api_python/README.md)
- [backend_api_python/app/config/api_keys.py](backend_api_python/app/config/api_keys.py)
- [backend_api_python/app/config/data_sources.py](backend_api_python/app/config/data_sources.py)
- [backend_api_python/app/data_providers/adanos_sentiment.py](backend_api_python/app/data_providers/adanos_sentiment.py)
- [backend_api_python/app/data_providers/economic_calendar.py](backend_api_python/app/data_providers/economic_calendar.py)
- [backend_api_python/app/data_providers/macro_series.py](backend_api_python/app/data_providers/macro_series.py)
- [backend_api_python/app/data_providers/news.py](backend_api_python/app/data_providers/news.py)
- [backend_api_python/app/routes/fast_analysis.py](backend_api_python/app/routes/fast_analysis.py)
- [backend_api_python/app/services/ai_skill_registry.py](backend_api_python/app/services/ai_skill_registry.py)
- [backend_api_python/app/services/fast_analysis.py](backend_api_python/app/services/fast_analysis.py)
- [backend_api_python/app/services/market_data_collector.py](backend_api_python/app/services/market_data_collector.py)
- [backend_api_python/app/services/search.py](backend_api_python/app/services/search.py)
- [backend_api_python/app/utils/config_loader.py](backend_api_python/app/utils/config_loader.py)
- [backend_api_python/pytest.ini](backend_api_python/pytest.ini)
- [backend_api_python/requirements.txt](backend_api_python/requirements.txt)
- [backend_api_python/scripts/migrate_canonical_symbols.py](backend_api_python/scripts/migrate_canonical_symbols.py)
- [backend_api_python/tests/test_data_providers.py](backend_api_python/tests/test_data_providers.py)
- [backend_api_python/tests/test_economic_calendar.py](backend_api_python/tests/test_economic_calendar.py)
- [backend_api_python/tests/test_high_risk_api_contracts.py](backend_api_python/tests/test_high_risk_api_contracts.py)

</details>



This page details the aggregated data layer of QuantDinger, which resides in `app/data_providers/` [backend_api_python/README.md:44-44](). Unlike the raw adapters in `data_sources`, these providers offer high-level, multi-source data including macroeconomic series (FRED, BLS, BEA), economic calendars, news feeds, and social sentiment analysis.

## Overview and Data Flow

The data provider layer serves as an abstraction for non-price market data. It is primarily consumed by the `MarketDataCollector` [backend_api_python/app/services/market_data_collector.py:43-54]() and the `FastAnalysisService` [backend_api_python/app/services/fast_analysis.py:19-27]() to provide context for AI-driven market analysis.

### System Mapping: Logic to Implementation

The following diagram maps high-level data requirements to specific code entities and external APIs.

**Data Provider Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Macro Trends"]
        B["Economic Events"]
        C["Market Sentiment"]
        D["Web Search"]
    end

    subgraph "Code Entity Space (app/data_providers/)"
        A1["macro_series.py"]
        B1["economic_calendar.py"]
        C1["adanos_sentiment.py"]
        D1["search.py"]
    end

    subgraph "External Providers"
        A2["FRED / BLS / BEA"]
        B2["Trading Economics"]
        C2["Adanos / Reddit / X"]
        D2["Tavily / SerpAPI / GDELT"]
    end

    A --> A1 --> A2
    B --> B1 --> B2
    C --> C1 --> C2
    D --> D1 --> D2
```
**Sources:** [backend_api_python/app/services/market_data_collector.py:10-15](), [backend_api_python/app/data_providers/adanos_sentiment.py:22-27](), [backend_api_python/app/services/search.py:21-31]()

---

## Macroeconomic and Calendar Data

QuantDinger integrates with official US government APIs and commercial calendars to track global economic health.

### Macro Series (FRED, BLS, BEA)
The system fetches time-series data for indicators like GDP, CPI, and unemployment rates.
*   **FRED:** Federal Reserve Economic Data for US macro series [backend_api_python/app/config/api_keys.py:57-64]().
*   **BLS:** Bureau of Labor Statistics for official labor and inflation data [backend_api_python/app/config/api_keys.py:67-75]().
*   **BEA:** Bureau of Economic Analysis for national accounts [backend_api_python/app/config/api_keys.py:78-85]().

### Economic Calendar
The `get_economic_calendar` function retrieves upcoming events using the **Trading Economics** API [backend_api_python/app/config/data_sources.py:85-120](). It supports a "guest" mode for limited access without a paid key [backend_api_python/app/utils/config_loader.py:155-160]().

**Sources:** [backend_api_python/app/config/api_keys.py:57-85](), [backend_api_python/app/config/data_sources.py:85-189](), [backend_api_python/tests/test_data_providers.py:25-59]()

---

## Sentiment and News Analysis

### Adanos Sentiment Provider
The `fetch_adanos_market_sentiment` function provides social media sentiment scores (Reddit, X/Twitter) for US stocks [backend_api_python/app/data_providers/adanos_sentiment.py:135-150]().
*   **Fail-Open Design:** If `ADANOS_API_KEY` is missing, the provider returns `enabled=false` rather than crashing, allowing the system to operate without it [backend_api_python/app/data_providers/adanos_sentiment.py:169-174]().
*   **Normalization:** It converts raw scores into a standard format including `sentiment_score`, `buzz_score`, and `trend_history` [backend_api_python/app/data_providers/adanos_sentiment.py:96-122]().

### News Aggregation
News is primarily sourced via the **Finnhub API** for structured company news [backend_api_python/app/services/market_data_collector.py:13-13](). For broader context, **AlphaVantage** is used for news sentiment data [backend_api_python/app/config/api_keys.py:87-94]().

**Sources:** [backend_api_python/app/data_providers/adanos_sentiment.py:1-204](), [backend_api_python/app/services/market_data_collector.py:13-15](), [backend_api_python/app/config/api_keys.py:87-94]()

---

## Search Service and Multi-Provider Fallback

The `SearchService` in `app/services/search.py` provides a unified interface for AI agents to browse the web. It implements a fallback mechanism to ensure reliability.

**Search Execution Flow**
```mermaid
sequenceDiagram
    participant S as SearchService
    participant T as TavilySearchProvider
    participant G as SerpAPISearchProvider
    participant D as GDELTProvider

    S->>T: _do_search(query)
    alt Tavily Success
        T-->>S: SearchResponse
    else Tavily Quota Exhausted / Fail
        S->>G: _do_search(query)
        alt SerpAPI Success
            G-->>S: SearchResponse
        else SerpAPI Fail
            S->>D: Fetch News Fallback
            D-->>S: SearchResponse
        end
    end
```
**Sources:** [backend_api_python/app/services/search.py:1-15](), [backend_api_python/app/services/search.py:21-212]()

### Supported Search Providers
| Provider | Implementation Class | Use Case |
| :--- | :--- | :--- |
| **Tavily** | `TavilySearchProvider` | AI-optimized search results [backend_api_python/app/services/search.py:21-31]() |
| **SerpAPI** | `SerpAPISearchProvider` | Google/Bing search scraping [backend_api_python/app/services/search.py:140-149]() |
| **GDELT** | `GDELTConfig` | Global news and event fallback [backend_api_python/app/config/data_sources.py:192-212]() |
| **SearXNG** | `SearXNGConfig` | Self-hosted metasearch fallback [backend_api_python/app/config/data_sources.py:215-243]() |

---

## Caching and Performance

To minimize API costs and latency, the data provider layer utilizes a centralized cache.

*   **Cache Management:** Functions `get_cached` and `set_cached` handle data persistence in Redis or local memory [backend_api_python/tests/test_data_providers.py:16-22]().
*   **Concurrency:** `MarketDataCollector` uses a `NonBlockingThreadPoolExecutor` to fetch macro, news, and price data in parallel [backend_api_python/app/services/market_data_collector.py:35-40](). It enforces strict timeouts (e.g., 8-15 seconds) to prevent slow providers from blocking the AI analysis pipeline [backend_api_python/app/services/market_data_collector.py:127-154]().
*   **Data Normalization:** `safe_float` and `_to_float` utilities ensure that non-finite numbers (NaN, Inf) from external APIs do not crash the downstream logic [backend_api_python/tests/test_data_providers.py:5-13](), [backend_api_python/app/data_providers/adanos_sentiment.py:64-72]().

**Sources:** [backend_api_python/app/services/market_data_collector.py:35-40](), [backend_api_python/app/services/market_data_collector.py:127-154](), [backend_api_python/app/data_providers/adanos_sentiment.py:64-72](), [backend_api_python/tests/test_data_providers.py:1-22]()

---

# Page: AI and Copilot System

# AI and Copilot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/config/api_keys.py](backend_api_python/app/config/api_keys.py)
- [backend_api_python/app/config/data_sources.py](backend_api_python/app/config/data_sources.py)
- [backend_api_python/app/data_providers/macro_series.py](backend_api_python/app/data_providers/macro_series.py)
- [backend_api_python/app/routes/ai_chat.py](backend_api_python/app/routes/ai_chat.py)
- [backend_api_python/app/services/ai_generation_contracts.py](backend_api_python/app/services/ai_generation_contracts.py)
- [backend_api_python/app/services/ai_skill_registry.py](backend_api_python/app/services/ai_skill_registry.py)
- [backend_api_python/app/services/ai_tool_registry.py](backend_api_python/app/services/ai_tool_registry.py)
- [backend_api_python/app/services/llm.py](backend_api_python/app/services/llm.py)
- [backend_api_python/app/services/search.py](backend_api_python/app/services/search.py)
- [backend_api_python/app/services/strategy_v2/contract.py](backend_api_python/app/services/strategy_v2/contract.py)
- [backend_api_python/app/utils/config_loader.py](backend_api_python/app/utils/config_loader.py)
- [backend_api_python/requirements.txt](backend_api_python/requirements.txt)
- [backend_api_python/tests/test_ai_generation_prompt_contracts.py](backend_api_python/tests/test_ai_generation_prompt_contracts.py)
- [backend_api_python/tests/test_llm_litellm_provider.py](backend_api_python/tests/test_llm_litellm_provider.py)
- [backend_api_python/tests/test_strategy_v2_contract.py](backend_api_python/tests/test_strategy_v2_contract.py)

</details>



QuantDinger's AI subsystem provides a unified framework for LLM-assisted trading, encompassing market analysis, automated strategy generation, and an extensible Copilot interface. The system is designed to be provider-agnostic, supporting a wide range of LLMs while enforcing strict code contracts for financial safety and reliability.

## LLM Service and Provider Abstraction

The `LLMService` class acts as the central gateway for all AI interactions. It abstracts away the differences between various LLM providers, offering a unified interface for both standard chat and structured JSON output.

*   **Supported Providers:** Includes OpenRouter, OpenAI, Google Gemini, DeepSeek, xAI Grok, AtlasCloud, MiniMax, and LiteLLM [backend_api_python/app/services/llm.py:29-40]().
*   **Auto-Detection:** The system automatically selects a provider based on configured API keys with a defined priority order (DeepSeek > AtlasCloud > Grok > ...) [backend_api_python/app/services/llm.py:129-143]().
*   **Failover Logic:** Includes mechanisms for provider failover and model normalization to ensure high availability during API outages [backend_api_python/tests/test_llm_litellm_provider.py:169-205]().

For details on configuration and model routing, see [LLM Service and Provider Abstraction](#7.1).

**Sources:** [backend_api_python/app/services/llm.py:92-146](), [backend_api_python/app/config/api_keys.py:7-104]().

## Copilot Skills, Tools, and AI Chat

The AI Copilot is an interactive interface that combines natural language processing with QuantDinger's internal toolset. It uses a registry-based approach to match user intent with specific system capabilities.

*   **Tool Registry:** Tools like `market_data.lookup`, `watchlist.add`, and `script_strategy.generate` are defined with explicit `risk_level`, `requires`, and `produces` metadata [backend_api_python/app/services/ai_tool_registry.py:66-148]().
*   **Skill Matching:** The system uses heuristics to detect intent (e.g., `market_analysis`, `strategy_build`, `diagnosis`) and routes the request to the appropriate internal workflow [backend_api_python/app/routes/ai_chat.py:135-158]().
*   **Chat Interface:** Supports blocking and SSE streaming responses via the `/api/ai/chat` routes [backend_api_python/app/routes/ai_chat.py:59-130]().

For details on the tool registry and MCP integration, see [Copilot Skills, Tools, and AI Chat](#7.2).

**Sources:** [backend_api_python/app/services/ai_tool_registry.py:14-51](), [backend_api_python/app/routes/ai_chat.py:135-166]().

## AI Strategy Generation and Reflection

QuantDinger leverages LLMs to bridge the gap between natural language descriptions and executable code through strict "Generation Contracts."

*   **Strategy Contracts:** The `SCRIPT_STRATEGY_SYSTEM_PROMPT` enforces the use of **Strategy API V2**, requiring specific structures like `initialize(context)` and source-owned universes [backend_api_python/app/services/ai_generation_contracts.py:3-69]().
*   **Self-Repair Loop:** If a generated strategy fails static validation (e.g., via `compile_strategy_v2`), the system initiates a repair loop, feeding the error back to the LLM to produce valid code [backend_api_python/tests/test_ai_generation_prompt_contracts.py:116-148]().
*   **Analysis Memory:** The system maintains a `qd_analysis_memory` to provide context-aware responses and calibrate confidence based on historical outcomes.

For details on the generation prompts and the reflection worker, see [AI Strategy Generation and Reflection](#7.3).

**Sources:** [backend_api_python/app/services/ai_generation_contracts.py:3-77](), [backend_api_python/app/services/strategy_v2/contract.py:176-216]().

## System Mapping: Language to Code

The following diagrams illustrate how user intents and AI requests are mapped to specific backend entities and code structures.

### Intent Routing to Tool Execution
This diagram shows how natural language intent is resolved to specific `ToolDefinition` objects and their associated API routes.

```mermaid
graph TD
    User["User Natural Language"] -- "Regex/LLM Intent Detection" --> Intent["_detect_intent"]
    
    subgraph "AI Tool Registry"
        Intent -- "strategy_build" --> T1["script_strategy.generate"]
        Intent -- "market_analysis" --> T2["market_data.lookup"]
        Intent -- "diagnosis" --> T3["mcp.check_health"]
    end

    T1 -- "produces" --> C1["StrategyV2 Source"]
    T2 -- "route" --> R1["/api/indicator/kline"]
    T3 -- "route" --> R2["/api/agent/v1/health"]

    style T1 stroke-dasharray: 5 5
    style T2 stroke-dasharray: 5 5
    style T3 stroke-dasharray: 5 5
```
**Sources:** [backend_api_python/app/routes/ai_chat.py:135-158](), [backend_api_python/app/services/ai_tool_registry.py:66-175]().

### Strategy Generation Contract Mapping
This diagram shows how requirements in the `SCRIPT_STRATEGY_SYSTEM_PROMPT` map to the `Strategy API V2` code entities.

```mermaid
graph LR
    subgraph "Natural Language Space (Prompt)"
        P1["'Required structure: initialize'"]
        P2["'Universe ownership'"]
        P3["'Historical-bar signatures'"]
    end

    subgraph "Code Entity Space (API V2)"
        E1["def initialize(context):"]
        E2["context.set_universe()"]
        E3["get_history() / data.history()"]
    end

    P1 -.-> E1
    P2 -.-> E2
    P3 -.-> E3

    E1 --> Manifest["StrategyManifest"]
    E2 --> Manifest
    E3 --> Runtime["TradingExecutor"]
```
**Sources:** [backend_api_python/app/services/ai_generation_contracts.py:3-69](), [backend_api_python/app/services/strategy_v2/contract.py:87-155]().

## Sub-Component Overview

| Component | Primary File | Responsibility |
| :--- | :--- | :--- |
| **LLM Service** | `llm.py` | Provider abstraction, API key management, and failover. |
| **Tool Registry** | `ai_tool_registry.py` | Metadata for system capabilities available to the AI. |
| **Chat Routes** | `ai_chat.py` | Handling `/api/ai/chat`, intent detection, and credit billing. |
| **Contracts** | `ai_generation_contracts.py` | System prompts for generating Strategy V2 and Indicators. |
| **Strategy V2** | `contract.py` | Static analysis and compilation of AI-generated code. |

**Sources:** [backend_api_python/app/services/llm.py:1-91](), [backend_api_python/app/services/ai_tool_registry.py:1-148](), [backend_api_python/app/services/ai_generation_contracts.py:1-77]().

---

# Page: LLM Service and Provider Abstraction

# LLM Service and Provider Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/config/settings.py](backend_api_python/app/config/settings.py)
- [backend_api_python/app/services/ai_generation_contracts.py](backend_api_python/app/services/ai_generation_contracts.py)
- [backend_api_python/app/services/billing_config.py](backend_api_python/app/services/billing_config.py)
- [backend_api_python/app/services/billing_service.py](backend_api_python/app/services/billing_service.py)
- [backend_api_python/app/services/community_kpis.py](backend_api_python/app/services/community_kpis.py)
- [backend_api_python/app/services/llm.py](backend_api_python/app/services/llm.py)
- [backend_api_python/app/services/strategy_runtime/health.py](backend_api_python/app/services/strategy_runtime/health.py)
- [backend_api_python/app/services/strategy_runtime/state.py](backend_api_python/app/services/strategy_runtime/state.py)
- [backend_api_python/app/services/strategy_v2/contract.py](backend_api_python/app/services/strategy_v2/contract.py)
- [backend_api_python/app/services/strategy_v2/market_data.py](backend_api_python/app/services/strategy_v2/market_data.py)
- [backend_api_python/tests/test_ai_generation_prompt_contracts.py](backend_api_python/tests/test_ai_generation_prompt_contracts.py)
- [backend_api_python/tests/test_llm_litellm_provider.py](backend_api_python/tests/test_llm_litellm_provider.py)
- [backend_api_python/tests/test_strategy_runtime_health.py](backend_api_python/tests/test_strategy_runtime_health.py)
- [backend_api_python/tests/test_strategy_v2_contract.py](backend_api_python/tests/test_strategy_v2_contract.py)
- [backend_api_python/tests/test_strategy_v2_market_data.py](backend_api_python/tests/test_strategy_v2_market_data.py)

</details>



The `LLMService` class is the central gateway for all Large Language Model (LLM) interactions within QuantDinger. It provides a unified interface that abstracts away provider-specific API quirks, handles model normalization, implements failover logic, and manages structured output parsing.

## Architecture and Provider Support

QuantDinger supports a wide range of LLM providers through a plugin-like architecture. Each provider is defined in the `LLMProvider` enum [backend_api_python/app/services/llm.py:29-39]().

### Supported Providers
| Provider | Base URL | Default Model |
| :--- | :--- | :--- |
| **OpenRouter** | `https://openrouter.ai/api/v1` | `openai/gpt-5.4` |
| **OpenAI** | `https://api.openai.com/v1` | `gpt-5.4` |
| **Google** | `.../v1beta` | `gemini-1.5-flash` |
| **DeepSeek** | `https://api.deepseek.com/v1` | `deepseek-chat` |
| **Grok** | `https://api.x.ai/v1` | `grok-beta` |
| **AtlasCloud** | `https://api.atlascloud.ai/v1` | `openai/gpt-5.4` |
| **MiniMax** | `https://api.minimax.io/v1` | `MiniMax-M2.7` |
| **LiteLLM** | Managed by SDK | `openai/gpt-5.4` |

Sources: [backend_api_python/app/services/llm.py:43-89]()

### Service Data Flow
The following diagram illustrates how a request for an LLM completion flows through the `LLMService` to a specific provider.

**LLM Request Pipeline**
```mermaid
graph TD
    subgraph "Application Logic"
        A["call_llm_api()"] --> B{"Provider Selection"}
    end

    subgraph "LLMService Logic"
        B -- "Explicit" --> C["Use Requested Provider"]
        B -- "None" --> D["Auto-detect via API Keys"]
        
        C --> E["_normalize_model_for_provider()"]
        D --> E
        
        E --> F{"Provider Type"}
        F -- "Google" --> G["_call_google_gemini()"]
        F -- "Standard/OpenAI" --> H["_call_openai_compatible()"]
        F -- "LiteLLM" --> I["_call_litellm()"]
    end

    subgraph "External API Space"
        G --> G_API["Google API"]
        H --> O_API["OpenAI/DeepSeek/Grok API"]
        I --> L_SDK["LiteLLM SDK Proxy"]
    end
```
Sources: [backend_api_python/app/services/llm.py:207-254](), [backend_api_python/app/services/llm.py:346-384]()

## Key Implementation Details

### Auto-Detection and Priority
If no provider is explicitly specified in the environment variable `LLM_PROVIDER` or the addon configuration, the service attempts to auto-detect an available provider by checking for configured API keys in the following priority order:
1. DeepSeek
2. AtlasCloud
3. Grok
4. MiniMax
5. OpenAI
6. Google
7. OpenRouter

Sources: [backend_api_python/app/services/llm.py:126-145]()

### Model Normalization
The service performs "model normalization" to ensure that model strings are compatible with the selected provider. For example, if a user provides a model string like `atlascloud/deepseek-v3` but the active provider is already `ATLASCLOUD`, the service strips the prefix to send only `deepseek-v3` to the endpoint [backend_api_python/tests/test_llm_litellm_provider.py:52-55]().

### Provider Failover (402/403)
The `call_llm_api` method includes logic to handle "Payment Required" (402) or "Forbidden" (403) errors. If `try_alternative_providers` is enabled, and the primary provider fails due to credits or permissions, the service will attempt to fall back to other providers in the priority list [backend_api_python/app/services/llm.py:260-275]().

### Structured Output: `safe_call_llm`
For features requiring JSON (like strategy parameter extraction), `safe_call_llm` is used. It:
1. Forces `use_json_mode=True`.
2. Wraps the call in a retry loop.
3. Attempts to parse the resulting string into a Python dictionary.
4. Cleans common LLM artifacts like markdown code fences (```json ... ```) before parsing.

Sources: [backend_api_python/app/services/llm.py:314-344]()

## AI Generation Contracts

The LLM abstraction is heavily utilized by the **Copilot** and **Strategy Generation** systems. These systems rely on strict "Contracts" passed as system prompts to ensure the LLM produces valid `Strategy API V2` code.

**System Prompt to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space (System Prompts)"
        SP["SCRIPT_STRATEGY_SYSTEM_PROMPT"]
        RP["SCRIPT_STRATEGY_REPAIR_REQUIREMENTS"]
    end

    subgraph "Code Entity Space (API V2)"
        INIT["initialize(context)"]
        HD["handle_data(context, data)"]
        G["g (Global State)"]
        PARAM["# @param syntax"]
        ORD["order_target_percent()"]
    end

    SP -- "Enforces" --> INIT
    SP -- "Enforces" --> HD
    SP -- "Defines State" --> G
    RP -- "Fixes Missing" --> INIT
    SP -- "Defines Tunables" --> PARAM
    SP -- "Restricts Signatures" --> ORD
```
Sources: [backend_api_python/app/services/ai_generation_contracts.py:3-69](), [backend_api_python/tests/test_ai_generation_prompt_contracts.py:13-19]()

### Code Repair Loop
When the AI generates a strategy, the system immediately attempts to compile it using `compile_strategy_v2`. If compilation fails (e.g., missing `initialize`), the `LLMService` is called again with the error message and the `SCRIPT_STRATEGY_REPAIR_REQUIREMENTS` prompt to perform an automated "repair" of the source code.

Sources: [backend_api_python/tests/test_ai_generation_prompt_contracts.py:116-148]()

## Error Handling
The service uses a specialized `LLMAPIError` class which preserves:
- **Status Code**: The HTTP status returned by the provider (e.g., 429 for rate limit).
- **Request ID**: The provider-specific request identifier for debugging.
- **Metadata**: Information about which model and provider were being used at the time of failure.

Sources: [backend_api_python/app/services/llm.py:20-27](), [backend_api_python/tests/test_llm_litellm_provider.py:114-143]()

---

# Page: Copilot Skills, Tools, and AI Chat

# Copilot Skills, Tools, and AI Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/config/api_keys.py](backend_api_python/app/config/api_keys.py)
- [backend_api_python/app/config/data_sources.py](backend_api_python/app/config/data_sources.py)
- [backend_api_python/app/data_providers/macro_series.py](backend_api_python/app/data_providers/macro_series.py)
- [backend_api_python/app/routes/ai_chat.py](backend_api_python/app/routes/ai_chat.py)
- [backend_api_python/app/routes/fast_analysis.py](backend_api_python/app/routes/fast_analysis.py)
- [backend_api_python/app/services/ai_skill_registry.py](backend_api_python/app/services/ai_skill_registry.py)
- [backend_api_python/app/services/ai_tool_registry.py](backend_api_python/app/services/ai_tool_registry.py)
- [backend_api_python/app/services/fast_analysis.py](backend_api_python/app/services/fast_analysis.py)
- [backend_api_python/app/services/market_data_collector.py](backend_api_python/app/services/market_data_collector.py)
- [backend_api_python/app/services/search.py](backend_api_python/app/services/search.py)
- [backend_api_python/app/services/strategy_authoring.py](backend_api_python/app/services/strategy_authoring.py)
- [backend_api_python/app/utils/config_loader.py](backend_api_python/app/utils/config_loader.py)
- [backend_api_python/requirements.txt](backend_api_python/requirements.txt)
- [backend_api_python/tests/test_ai_chat_snapshot_quality.py](backend_api_python/tests/test_ai_chat_snapshot_quality.py)

</details>



The AI Copilot framework provides a natural language interface for market analysis, strategy generation, and system operations. It bridges high-level user intent with low-level system actions through a structured registry of skills and tools, a persistent memory layer, and a high-performance market analysis pipeline.

## AI Copilot Framework

The Copilot architecture is designed to be "thin," delegating heavy reasoning to LLMs while maintaining strict control over data flow and execution safety [backend_api_python/app/routes/ai_chat.py:1-6]().

### Skill and Tool Registry
QuantDinger distinguishes between **Skills** (complex workflows/prompts) and **Tools** (system API endpoints).

1.  **SkillDefinition**: Defines high-level capabilities. It includes metadata for matching user intent and templates for prompt construction [backend_api_python/app/services/ai_skill_registry.py:1-28]().
2.  **ToolDefinition**: Describes system routes and actions that the AI can plan around. Each tool specifies its risk level and required parameters [backend_api_python/app/services/ai_tool_registry.py:13-31]().

| Attribute | Description |
| :--- | :--- |
| `action_type` | The nature of the operation (e.g., `market_analysis`, `strategy_build`) [backend_api_python/app/routes/ai_chat.py:135-158](). |
| `risk_level` | Safety tier: `read`, `write_draft`, or `write_config` [backend_api_python/app/services/ai_tool_registry.py:26](). |
| `requires` | Tuple of mandatory input entities (e.g., `market`, `symbol`) [backend_api_python/app/services/ai_tool_registry.py:24](). |
| `produces` | Tuple of output entities generated by the tool [backend_api_python/app/services/ai_tool_registry.py:25](). |

### Intent Detection and Skill Matching
The system uses a heuristic-based intent detector to route messages before LLM processing. If the LLM is unavailable, a `_fallback_agent_intent` mechanism ensures basic workflows (like strategy generation) can still be identified [backend_api_python/app/routes/ai_chat.py:135-166]().

**Natural Language to Tool Mapping**
The following diagram illustrates how user input is transformed into executable tool definitions.

Title: Intent Routing and Tool Mapping
```mermaid
graph TD
    User["User Message"] -- "POST /api/ai/chat/message" --> Route["ai_chat_blp"]
    Route -- "detect_intent()" --> Intent["Intent (e.g. strategy_build)"]
    Intent -- "match_skills()" --> Registry["ai_skill_registry.py"]
    Registry -- "build_tool_prompt()" --> Prompt["LLM System Prompt"]
    
    subgraph "Tool Registry Space"
        T1["ToolDefinition: market_data.lookup"]
        T2["ToolDefinition: script_strategy.generate"]
        T3["ToolDefinition: watchlist.add"]
    end
    
    Prompt -.-> T1
    Prompt -.-> T2
    Prompt -.-> T3
    
    T1 -- "route" --> K["/api/indicator/kline"]
    T2 -- "route" --> S["/strategy-ide"]
    T3 -- "route" --> W["/api/market/watchlist/add"]
```
Sources: [backend_api_python/app/routes/ai_chat.py:135-158](), [backend_api_python/app/services/ai_tool_registry.py:66-148]()

---

## AI Chat and Streaming Routes

The chat system supports both blocking responses and Server-Sent Events (SSE) for real-time streaming.

### Chat Implementation
- **Session Management**: Conversations are stored via `ai_copilot_store`, which handles message persistence and title generation [backend_api_python/app/routes/ai_chat.py:30-43]().
- **Context Enrichment**: Messages are automatically enriched with market data (K-lines) and technical indicators if a specific symbol is detected [backend_api_python/tests/test_ai_chat_snapshot_quality.py:13-26]().
- **Billing**: The `billing_service` enforces credit consumption per message or per analysis task [backend_api_python/app/routes/fast_analysis.py:76-103]().

### Multi-Language Support
The system normalizes UI locales into specific language names (e.g., `zh-CN` to "Simplified Chinese") to instruct the LLM on the response language [backend_api_python/app/routes/ai_chat.py:65-77]().

Sources: [backend_api_python/app/routes/ai_chat.py:1-50](), [backend_api_python/app/services/billing_service.py:1-20]()

---

## Fast Analysis Pipeline

The `FastAnalysisService` replaces legacy multi-agent systems with a high-performance, single-pass orchestration layer [backend_api_python/app/services/fast_analysis.py:1-27]().

### Data Collection Layer
The `MarketDataCollector` aggregates data from multiple sources concurrently using a `NonBlockingThreadPoolExecutor` [backend_api_python/app/services/market_data_collector.py:35-54]().

1.  **Core Data**: Prices and K-lines via `KlineService` [backend_api_python/app/services/market_data_collector.py:128-130]().
2.  **Fundamental Data**: Company info and financials via `Finnhub` or `AkShare` [backend_api_python/app/services/market_data_collector.py:133-138]().
3.  **Macro Data**: VIX, DXY, and Treasury yields [backend_api_python/app/services/market_data_collector.py:174-181]().
4.  **Sentiment**: News feeds and structured sentiment scores [backend_api_python/app/services/market_data_collector.py:183-198]().

### Analysis Orchestration
Title: Fast Analysis Data Flow
```mermaid
graph LR
    Req["POST /analyze"] --> Service["FastAnalysisService"]
    Service --> Collector["MarketDataCollector"]
    
    subgraph "Parallel Collection"
        Collector --> KS["KlineService"]
        Collector --> DS["DataSourceFactory"]
        Collector --> MS["MacroSeriesProvider"]
        Collector --> SS["SearchService"]
    end
    
    KS --> Ind["Technical Indicators"]
    DS --> Fund["Fundamentals"]
    MS --> Macro["Macro Context"]
    SS --> News["News/Sentiment"]
    
    Ind & Fund & Macro & News --> LLM["LLM (Single Call)"]
    LLM --> Memory["qd_analysis_memory"]
    Memory --> Res["JSON Result"]
```
Sources: [backend_api_python/app/services/fast_analysis.py:36-62](), [backend_api_python/app/services/market_data_collector.py:81-154]()

### Analysis Scoring
The service includes a `FastAnalysisScoringMixin` that applies rule-based logic to technical indicators (RSI, MACD, MA) to generate "actionable signals" (e.g., `oversold`, `golden_cross`) before sending them to the LLM [backend_api_python/app/services/fast_analysis.py:64-124]().

---

## Tool Registry and Safety

The registry enforces safety by categorizing tools and requiring confirmation for high-risk actions.

### Tool Categories
- **Market**: `market_data.lookup`, `mcp.search_symbols` [backend_api_python/app/services/ai_tool_registry.py:67-79]().
- **Strategy**: `indicator.generate`, `script_strategy.generate` [backend_api_python/app/services/ai_tool_registry.py:120-147]().
- **Operations**: `settings.preflight`, `mcp.check_health` [backend_api_python/app/services/ai_tool_registry.py:80-91]().

### Risk Levels
- **read**: No side effects (e.g., looking up prices).
- **write_draft**: Creates non-executable drafts (e.g., generating strategy code).
- **write_config**: Modifies system state (e.g., adding to watchlist or creating scheduled tasks) [backend_api_python/app/services/ai_tool_registry.py:92-119]().

### Search Service
The `SearchService` provides the Copilot with real-time web access using a provider fallback chain:
1.  **Tavily**: Optimized for AI/LLM structured results [backend_api_python/app/services/search.py:21-31]().
2.  **SerpAPI**: Google/Bing search fallback [backend_api_python/app/services/search.py:140-149]().
3.  **SearXNG**: Self-hosted metasearch [backend_api_python/app/config/data_sources.py:215-243]().

Sources: [backend_api_python/app/services/ai_tool_registry.py:1-148](), [backend_api_python/app/services/search.py:1-15]()

---

# Page: AI Strategy Generation and Reflection

# AI Strategy Generation and Reflection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/routes/portfolio.py](backend_api_python/app/routes/portfolio.py)
- [backend_api_python/app/services/ai_calibration.py](backend_api_python/app/services/ai_calibration.py)
- [backend_api_python/app/services/ai_generation_contracts.py](backend_api_python/app/services/ai_generation_contracts.py)
- [backend_api_python/app/services/ai_report_pdf.py](backend_api_python/app/services/ai_report_pdf.py)
- [backend_api_python/app/services/analysis_memory.py](backend_api_python/app/services/analysis_memory.py)
- [backend_api_python/app/services/indicator_params.py](backend_api_python/app/services/indicator_params.py)
- [backend_api_python/app/services/llm.py](backend_api_python/app/services/llm.py)
- [backend_api_python/app/services/signal_notifier.py](backend_api_python/app/services/signal_notifier.py)
- [backend_api_python/app/services/strategy_review.py](backend_api_python/app/services/strategy_review.py)
- [backend_api_python/app/services/strategy_v2/contract.py](backend_api_python/app/services/strategy_v2/contract.py)
- [backend_api_python/app/utils/db_postgres.py](backend_api_python/app/utils/db_postgres.py)
- [backend_api_python/tests/test_ai_generation_prompt_contracts.py](backend_api_python/tests/test_ai_generation_prompt_contracts.py)
- [backend_api_python/tests/test_db_pool_limits.py](backend_api_python/tests/test_db_pool_limits.py)
- [backend_api_python/tests/test_llm_litellm_provider.py](backend_api_python/tests/test_llm_litellm_provider.py)
- [backend_api_python/tests/test_strategy_v2_contract.py](backend_api_python/tests/test_strategy_v2_contract.py)

</details>



The AI Strategy Generation and Reflection system provides a closed-loop environment for authoring, validating, and optimizing trading strategies. It leverages Large Language Models (LLMs) constrained by strict API contracts to transform natural language intent into executable Python code, utilizing a "repair loop" for syntax and contract validation, and a reflection mechanism to tune strategy performance against historical data.

## AI Strategy Generation Pipeline

Strategy generation is governed by the `SCRIPT_STRATEGY_SYSTEM_PROMPT`, which defines the **Strategy API V2** contract. This contract ensures that the generated code is compatible with the QuantDinger sandbox and runtime.

### Generation Workflow

1.  **Intent Capture**: The user provides a natural language description of a strategy.
2.  **LLM Invocation**: `LLMService` calls the configured provider (e.g., OpenRouter, DeepSeek) using `SCRIPT_STRATEGY_SYSTEM_PROMPT` [backend_api_python/app/services/ai_generation_contracts.py:3-69]().
3.  **Code Extraction**: The system extracts Python code from the LLM response, stripping markdown fences.
4.  **Repair Loop**: If the generated code fails compilation via `compile_strategy_v2`, the system enters a repair cycle using `SCRIPT_STRATEGY_REPAIR_REQUIREMENTS` [backend_api_python/app/services/ai_generation_contracts.py:79-84]().
5.  **Compilation & Discovery**: The `compile_strategy_v2` function performs static analysis and executes the `initialize(context)` function within a `DiscoveryContext` to extract the `StrategyManifest` [backend_api_python/app/services/strategy_v2/contract.py:176-214]().

### Strategy API V2 Contract Requirements
| Requirement | Implementation Detail |
| :--- | :--- |
| **Structure** | Must include `initialize(context)` and `handle_data(context, data)` or a schedule [backend_api_python/app/services/ai_generation_contracts.py:8-12](). |
| **Universe** | Defined via `context.set_universe([...])` or platform pools like `pool='sp500'` [backend_api_python/app/services/ai_generation_contracts.py:14-20](). |
| **Parameters** | Declared using `# @param <name> <type> <default> <desc>` syntax [backend_api_python/app/services/ai_generation_contracts.py:31-34](). |
| **Data Access** | Exact signatures for `get_history` and `data.history` [backend_api_python/app/services/ai_generation_contracts.py:38-41](). |
| **Orders** | Global helpers like `order_target_percent(symbol, percent)` [backend_api_python/app/services/ai_generation_contracts.py:49-50](). |

### Natural Language to Code Entity Mapping

This diagram illustrates how high-level AI instructions map to specific code components and validation logic.

**AI Strategy Generation Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Strategy Intent"]
        B["LLM (OpenRouter/DeepSeek)"]
    end

    subgraph "Code Entity Space"
        C["SCRIPT_STRATEGY_SYSTEM_PROMPT"]
        D["compile_strategy_v2"]
        E["DiscoveryContext"]
        F["StrategyManifest"]
        G["_compile_or_repair_generated_strategy"]
    end

    A --> B
    B -- "Uses Prompt" --> C
    B -- "Generates Code" --> G
    G -- "Validates via" --> D
    D -- "Runs initialize()" --> E
    E -- "Produces" --> F
    D -- "Error Found" --> G
    G -- "Repair Prompt" --> B
```
Sources: [backend_api_python/app/services/ai_generation_contracts.py:3-84](), [backend_api_python/app/services/strategy_v2/contract.py:176-214](), [backend_api_python/tests/test_ai_generation_prompt_contracts.py:116-148]()

## Analysis Memory and Calibration

The system maintains a persistent "memory" of market conditions and strategy performance to ground future AI decisions.

### qd_analysis_memory
This table stores historical analysis snapshots, allowing the AI to "remember" previous market regimes.
*   **Implementation**: Managed by `AnalysisMemoryService` (in `analysis_memory.py`).
*   **Data Flow**: `AnalysisService` (via Copilot) writes to `qd_analysis_memory` after processing market data or backtest results.

### Confidence Calibration
The `AI_CALIBRATION_CONTRACT` ensures that AI-generated signals and outlooks include a confidence score (0.0 - 1.0).
*   **Calibration Logic**: The system compares AI predicted outlooks (Bullish/Bearish) against actual price action over a specific window.
*   **Implementation**: `AICalibrationService` calculates the Brier score or simple accuracy to adjust the "Confidence" metric displayed in reports [backend_api_python/app/services/ai_report_pdf.py:101-120]().

## Reflection and Threshold Tuning

The Reflection Worker is a background process that analyzes historical strategy outcomes to suggest optimizations for signal thresholds and parameters.

### Parameter Parsing
The `IndicatorParamsParser` extracts tunable knobs from code using the `@param` decorator. It supports `range` and `values` syntax for parameter sweeping [backend_api_python/app/services/indicator_params.py:17-28]().

### The Reflection Loop
1.  **Performance Review**: `StrategyReviewService` aggregates trade logs and metrics [backend_api_python/app/services/strategy_review.py:78-92]().
2.  **Diagnostic Generation**: The system builds a "Rule Review" that identifies underperforming signal conditions [backend_api_python/app/services/strategy_review.py:119-125]().
3.  **AI Recommendation**: An LLM (using the strategy source and metrics) suggests specific parameter changes (e.g., "Increase RSI threshold from 30 to 35 to reduce false positives").
4.  **Application**: Users can apply these recommendations directly in the IDE via `apply_defaults_to_code` [backend_api_python/app/services/indicator_params.py:189-194]().

**Reflection and Optimization Flow**
```mermaid
graph LR
    subgraph "Execution Space"
        H["qd_strategy_trading"]
        I["Trade Logs / Metrics"]
    end

    subgraph "Reflection Space"
        J["StrategyReviewService"]
        K["LLM Review (ai_review)"]
        L["IndicatorParamsParser"]
    end

    subgraph "Optimization Space"
        M["IDE / Code Editor"]
        N["apply_defaults_to_code"]
    end

    H --> J
    I --> J
    J -- "Context" --> K
    K -- "Suggested Params" --> L
    L -- "Parse @param" --> N
    N -- "Update Source" --> M
```
Sources: [backend_api_python/app/services/strategy_review.py:78-181](), [backend_api_python/app/services/indicator_params.py:29-82](), [backend_api_python/app/services/indicator_params.py:189-194]()

## Technical Implementation Details

### LLM Provider Abstraction
The `LLMService` provides a unified interface for multiple providers, supporting automatic failover and model normalization [backend_api_python/app/services/llm.py:92-145]().

| Function | Role |
| :--- | :--- |
| `get_code_generation_model` | Selects the specific model for strategy/indicator authoring (defaults to `AI_CODE_GEN_MODEL` env) [backend_api_python/app/services/llm.py:194-199](). |
| `call_llm_api` | Handles the HTTP request, retries, and alternative provider logic [backend_api_python/app/services/llm.py:313-330](). |
| `_call_openai_compatible` | Low-level wrapper for OpenAI-style JSON APIs [backend_api_python/tests/test_llm_litellm_provider.py:79-87](). |

### Code Repair Logic
The internal function `_compile_or_repair_generated_strategy` implements the recursive repair logic:
1.  Attempt `compile_strategy_v2(code)`.
2.  If `ValueError` (Contract Error) or `SyntaxError` occurs, pass the error message and original code back to the LLM.
3.  Request a fix based on `SCRIPT_STRATEGY_REPAIR_REQUIREMENTS`.
4.  Repeat once before failing.
Sources: [backend_api_python/tests/test_ai_generation_prompt_contracts.py:116-148]()

Sources:
- `backend_api_python/app/services/llm.py`
- `backend_api_python/app/services/ai_generation_contracts.py`
- `backend_api_python/app/services/strategy_v2/contract.py`
- `backend_api_python/app/services/indicator_params.py`
- `backend_api_python/app/services/strategy_review.py`
- `backend_api_python/tests/test_ai_generation_prompt_contracts.py`

---

# Page: Infrastructure and Operations

# Infrastructure and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/basic-ci.yml](.github/workflows/basic-ci.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/openapi-ci.yml](.github/workflows/openapi-ci.yml)
- [.github/workflows/security-ci.yml](.github/workflows/security-ci.yml)
- [backend_api_python/Dockerfile](backend_api_python/Dockerfile)
- [docker-compose.build.yml](docker-compose.build.yml)
- [docker-compose.ghcr.yml](docker-compose.ghcr.yml)
- [docker-compose.yml](docker-compose.yml)
- [scripts/check_mojibake.py](scripts/check_mojibake.py)

</details>



This section describes the deployment architecture, continuous integration pipelines, observability stack, and security hardening measures for QuantDinger. The system is designed to be "cloud-native by default," utilizing container orchestration to manage the lifecycle of its multi-process backend and supporting services.

### Operational Overview

QuantDinger's infrastructure is built around a containerized model that separates stateful services (PostgreSQL, Redis) from stateless application workers. The deployment lifecycle is managed through Docker Compose for orchestration and GitHub Actions for automated quality gates and image publishing.

The following diagram maps the high-level infrastructure components to their respective code entities and configuration blocks:

**Infrastructure Component Mapping**
```mermaid
graph TD
    subgraph "Orchestration Space"
        DC["docker-compose.yml"]
        GHCR["docker-compose.ghcr.yml"]
        PROD["docker-compose.production.yml"]
    end

    subgraph "Code Entity Space (Backend)"
        API["Process: API (Gunicorn)"]
        MIG["Process: Migration"]
        SCHED["Process: Scheduler"]
        WORK["Process: Trading Worker"]
        DOCKER["backend_api_python/Dockerfile"]
    end

    subgraph "External Resources"
        PG[("PostgreSQL:18.3-alpine")]
        RD[("Redis:8-alpine (Cache)")]
        RDJ[("Redis:8-alpine (Jobs)")]
    end

    DC -->|defines| DOCKER
    DOCKER -->|builds| API
    DOCKER -->|builds| MIG
    GHCR -->|pulls| API
    
    API -->|depends_on| PG
    API -->|depends_on| RD
    WORK -->|depends_on| RDJ
    
    MIG -->|runs| MIG_CMD["app.commands.migrate"]
    API -->|runs| RUN_APP["run:app"]
```
**Sources:** [docker-compose.yml:29-181](), [docker-compose.ghcr.yml:124-180](), [backend_api_python/Dockerfile:90-91]()

---

### 8.1 Docker Deployment and Container Architecture
QuantDinger provides multiple entry points for deployment depending on the environment. The primary orchestration is handled via `docker-compose.yml`, which defines the service dependency graph and build arguments.

*   **Standard Deployment:** Uses local source for the backend and GHCR images for the frontend [docker-compose.yml:11-13]().
*   **Zero-Repo Deployment:** `docker-compose.ghcr.yml` allows users to deploy the entire stack using only the Compose file and an environment configuration, pulling all images from the GitHub Container Registry [docker-compose.ghcr.yml:1-12]().
*   **Regional Optimization:** The backend Dockerfile supports a `BUILD_REGION=cn` argument to switch to Aliyun mirrors for Apt and PyPI, significantly improving build speeds in mainland China [backend_api_python/Dockerfile:18-37]().

For details, see [Docker Deployment and Container Architecture](#8.1).

**Sources:** [docker-compose.yml:1-37](), [docker-compose.ghcr.yml:1-37](), [backend_api_python/Dockerfile:6-12]()

---

### 8.2 CI/CD Pipelines and Quality Gates
The project utilizes GitHub Actions to enforce code quality and automate releases. The pipeline is divided into specialized workflows:

*   **Backend CI:** Handles linting via `ruff`, Python syntax checks, and sharded `pytest` execution [ .github/workflows/basic-ci.yml:14-145]().
*   **Docker Publish:** Builds multi-arch (amd64/arm64) images and handles semantic version tagging for releases [ .github/workflows/docker-publish.yml:83-100]().
*   **OpenAPI CI:** Ensures the generated `openapi.yaml` remains in sync with the code and detects breaking changes using `oasdiff` [ .github/workflows/openapi-ci.yml:49-94]().
*   **Encoding Guard:** A specialized `check_mojibake.py` script prevents UTF-8 corruption in the repository [scripts/check_mojibake.py:35-52]().

For details, see [CI/CD Pipelines and Quality Gates](#8.2).

**Sources:** [ .github/workflows/basic-ci.yml:1-185](), [ .github/workflows/docker-publish.yml:1-121](), [ .github/workflows/openapi-ci.yml:1-100](), [scripts/check_mojibake.py:1-121]()

---

### 8.3 Observability Stack
QuantDinger supports an optional observability layer via `docker-compose.observability.yml`. This stack integrates Prometheus for metrics collection and Grafana for visualization.

*   **Metrics:** The backend exposes an internal metrics endpoint, while `postgres-exporter` and `redis-exporter` provide infrastructure-level insights.
*   **Logging:** Containers are configured with `json-file` logging drivers and `X-Request-ID` propagation to ensure traceability across services [docker-compose.yml:44-48]().
*   **Dashboards:** Bundled Grafana JSON definitions provide a "Runtime Overview" of strategy performance and system health.

For details, see [Observability Stack](#8.3).

**Sources:** [docker-compose.yml:44-48](), [ .env.example:26-30]()

---

### 8.4 Production Hardening and Security
Security is enforced at both the container and application levels. The system includes a production-specific override (`docker-compose.production.yml`) to apply hardening measures.

*   **Container Security:** Services run as a non-root user (`UID 10001`), use `no-new-privileges:true`, and implement `pids_limit` to prevent fork bombs [backend_api_python/Dockerfile:70-71](), [docker-compose.yml:40-42]().
*   **Credential Protection:** Sensitive data is encrypted at rest using `CREDENTIAL_ENCRYPTION_KEY`. A mandatory `SECRET_KEY` check prevents the application from starting with default, insecure values [docker-compose.yml:15-16]().
*   **Preflight Checks:** The system includes a `check_production_config.py` script to validate environment variables before deployment.

**Security Architecture Flow**
```mermaid
graph LR
    subgraph "Inbound Security"
        TLS["TLS Termination (Reverse Proxy)"]
        JWT["JWT Validation (app.auth)"]
    end

    subgraph "Runtime Security"
        USER["Non-Root User (UID:10001)"]
        PRIV["no-new-privileges: true"]
        LIMIT["pids_limit: 512"]
    end

    subgraph "Data Security"
        ENC["Credential Encryption (AES-256)"]
        REDIS_ISO["Redis Tier Separation"]
    end

    TLS --> JWT
    JWT --> USER
    USER --> PRIV
    PRIV --> LIMIT
    LIMIT --> ENC
    ENC --> REDIS_ISO
```

For details, see [Production Hardening and Security](#8.4).

**Sources:** [backend_api_python/Dockerfile:70-71](), [docker-compose.yml:15-16](), [docker-compose.yml:40-42](), [docker-compose.ghcr.yml:41-43]()

---

# Page: Docker Deployment and Container Architecture

# Docker Deployment and Container Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [backend_api_python/.dockerignore](backend_api_python/.dockerignore)
- [backend_api_python/Dockerfile](backend_api_python/Dockerfile)
- [backend_api_python/app/startup.py](backend_api_python/app/startup.py)
- [backend_api_python/railway.json](backend_api_python/railway.json)
- [backend_api_python/start.sh](backend_api_python/start.sh)
- [docker-compose.build.yml](docker-compose.build.yml)
- [docker-compose.ghcr.yml](docker-compose.ghcr.yml)
- [docker-compose.yml](docker-compose.yml)

</details>



QuantDinger utilizes a containerized micro-process architecture orchestrated via Docker Compose. The system is designed for "one-click" deployment while maintaining strict process isolation, security hardening, and regional build optimizations.

## Service Dependency Graph

The system architecture is composed of core infrastructure (PostgreSQL, Redis), a shared backend image running multiple roles, and frontend interfaces.

### Container Relationship and Data Flow
The following diagram illustrates how the various services interact and the dependencies required for a successful boot sequence.

**Diagram: Service Orchestration and Dependencies**
```mermaid
graph TD
    subgraph "Infrastructure Layer"
        postgres["postgres (PostgreSQL 18.3)"]
        redis["redis (Cache)"]
        redis_jobs["redis-jobs (Celery Broker)"]
    end

    subgraph "Backend Services (quantdinger-backend image)"
        migration["migration (One-shot)"]
        backend["backend (Flask API)"]
        trading_worker["trading-worker"]
        celery_worker["celery-worker"]
        celery_beat["celery-beat"]
    end

    subgraph "Frontend Layer"
        frontend["frontend (Web)"]
        mobile["mobile (H5)"]
    end

    %% Dependencies
    migration -->|depends_on: healthy| postgres
    backend -->|depends_on: healthy| postgres
    backend -->|depends_on: healthy| redis
    backend -->|depends_on: healthy| redis_jobs
    backend -->|depends_on: completed| migration
    
    trading_worker -->|depends_on: healthy| postgres
    celery_worker -->|depends_on: healthy| redis_jobs
    
    frontend -->|proxy_pass| backend
    mobile -->|proxy_pass| backend

    %% Named Volumes
    postgres --- vol_pg[(postgres_data)]
    backend --- vol_logs[(backend_logs)]
    backend --- vol_data[(backend_data)]
    redis_jobs --- vol_celery[(celery_redis_data)]
```
Sources: [docker-compose.yml:77-260](), [docker-compose.ghcr.yml:51-220]()

## Docker Compose Configurations

QuantDinger provides multiple Compose files to support different deployment scenarios:

| File | Purpose | Primary Use Case |
| :--- | :--- | :--- |
| `docker-compose.yml` | Standard local build | Developers modifying backend source code. |
| `docker-compose.ghcr.yml` | Prebuilt GHCR images | Production users who do not need to clone the full repo. |
| `docker-compose.build.yml` | Local frontend builds | Developers modifying Vue/Mobile frontend source. |
| `observability/docker-compose.yml` | Monitoring stack | Production monitoring (Prometheus/Grafana). |

### Standard Deployment (`docker-compose.yml`)
The standard configuration builds the backend from local source using the `Dockerfile` in `backend_api_python/` [docker-compose.yml:29-37](). It defines common runtime settings such as `no-new-privileges` and PID limits to harden the containers [docker-compose.yml:38-49]().

### Zero-Repo Deployment (`docker-compose.ghcr.yml`)
Users can deploy QuantDinger by downloading only this file and a `backend.env`. It pulls prebuilt multi-arch images from the GitHub Container Registry (`ghcr.io`) [docker-compose.ghcr.yml:1-12]().

### Named Volumes and Persistence
The system uses named volumes to ensure data persistence across container restarts:
*   `postgres_data`: PostgreSQL database files [docker-compose.yml:101]().
*   `backend_logs`: Application logs for debugging and auditing [docker-compose.yml:171]().
*   `backend_data`: Strategy state, analysis memory, and persistent local data [docker-compose.yml:172]().
*   `celery_redis_data`: Persistent task queue data for Redis [docker-compose.yml:151]().

Sources: [docker-compose.yml:1-28](), [docker-compose.ghcr.yml:1-38](), [docker-compose.build.yml:1-11]()

## Regional Build Optimization (Aliyun Mirrors)

To address network latency and connectivity issues in mainland China, the `Dockerfile` and `docker-compose.yml` include a `BUILD_REGION` toggle.

### Implementation Logic
When `BUILD_REGION=cn` is passed as a build argument:
1.  **Apt Sources**: The `Dockerfile` replaces `deb.debian.org` with `mirrors.aliyun.com`. It includes a fallback mechanism to restore official sources if the mirror update fails [backend_api_python/Dockerfile:18-37]().
2.  **Pip Index**: Python packages are installed using the Aliyun PyPI mirror [backend_api_python/Dockerfile:50-60]().
3.  **Base Image**: The default `PYTHON_BASE_IMAGE` is set to `docker.1ms.run/library/python:3.12-slim-bookworm` to provide a reliable mirror for the official Python image [docker-compose.yml:33]().

Sources: [backend_api_python/Dockerfile:1-67](), [docker-compose.yml:23-27](), [.env.example:63-74]()

## Container Architecture and Process Roles

The backend image is versatile, capable of assuming different roles based on the `command` passed in `docker-compose.yml`.

**Diagram: Backend Image Roles to Code Entities**
```mermaid
graph LR
    subgraph "Docker Container Role"
        R_MIG["migration"]
        R_API["backend (API)"]
        R_TW["trading-worker"]
        R_CW["celery-worker"]
    end

    subgraph "Code Entry Points"
        E_MIG["app.commands.migrate"]
        E_RUN["run:app (Gunicorn)"]
        E_TW["app.commands.trading_worker"]
        E_CEL["celery -A app.celery_app worker"]
    end

    subgraph "Service Singletons (app/startup.py)"
        S_TE["TradingExecutor"]
        S_POW["PendingOrderWorker"]
        S_PM["PortfolioMonitor"]
    end

    R_MIG --> E_MIG
    R_API --> E_RUN
    R_TW --> E_TW
    R_CW --> E_CEL

    E_RUN --> S_TE
    E_RUN --> S_POW
    E_RUN --> S_PM
```

### Key Service Singletons
*   **`TradingExecutor`**: Manages the lifecycle of trading strategies. In the API process, this acts as a `StrategyCommandClient` proxy [backend_api_python/app/startup.py:21-33]().
*   **`PendingOrderWorker`**: Handles the asynchronous execution and reconciliation of orders [backend_api_python/app/startup.py:36-42]().
*   **`PortfolioMonitor`**: Periodically syncs account positions and balances from exchanges [backend_api_python/app/startup.py:50-62]().

Sources: [backend_api_python/app/startup.py:1-125](), [docker-compose.yml:160-260]()

## Railway Deployment Support

QuantDinger includes native support for [Railway](https://railway.app) via a `railway.json` configuration.

*   **Build**: Uses the project's `Dockerfile` [backend_api_python/railway.json:3-6]().
*   **Deploy**: Configures a health check at `/api/health` and a restart policy that allows up to 3 retries on failure [backend_api_python/railway.json:7-12]().

Sources: [backend_api_python/railway.json:1-14]()

## Security Hardening

The container architecture implements several security measures by default:
1.  **Non-Root User**: The backend runs as the `quantdinger` user (UID 10001) rather than root [backend_api_python/Dockerfile:70-71]().
2.  **Privilege Escalation**: Containers are configured with `no-new-privileges:true` to prevent setuid/setgid attacks [docker-compose.yml:41]().
3.  **Secret Key Enforcement**: The system will refuse to start if the default `SECRET_KEY` is detected, forcing users to generate a secure hex string [docker-compose.yml:5-16]().
4.  **Resource Limits**: Default `pids_limit` and memory policies for Redis (LRU for cache, no-eviction for jobs) prevent resource exhaustion [docker-compose.yml:42, 127, 149]().

Sources: [backend_api_python/Dockerfile:70-91](), [docker-compose.yml:38-49](), [docker-compose.yml:116-159]()

---

# Page: CI/CD Pipelines and Quality Gates

# CI/CD Pipelines and Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/basic-ci.yml](.github/workflows/basic-ci.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/openapi-ci.yml](.github/workflows/openapi-ci.yml)
- [.github/workflows/security-ci.yml](.github/workflows/security-ci.yml)
- [backend_api_python/app/_version.py](backend_api_python/app/_version.py)
- [backend_api_python/app/services/alpaca_trading/client.py](backend_api_python/app/services/alpaca_trading/client.py)
- [backend_api_python/scripts/backend_quality_baseline.json](backend_api_python/scripts/backend_quality_baseline.json)
- [backend_api_python/scripts/export_openapi.py](backend_api_python/scripts/export_openapi.py)
- [backend_api_python/tests/test_agent_v1_saas_guard.py](backend_api_python/tests/test_agent_v1_saas_guard.py)
- [backend_api_python/tests/test_app_version.py](backend_api_python/tests/test_app_version.py)
- [backend_api_python/tests/test_global_market_adanos.py](backend_api_python/tests/test_global_market_adanos.py)
- [backend_api_python/tests/test_openapi.py](backend_api_python/tests/test_openapi.py)
- [backend_api_python/tests/test_settings_secret_masking.py](backend_api_python/tests/test_settings_secret_masking.py)
- [scripts/bump_version.py](scripts/bump_version.py)
- [scripts/check_mojibake.py](scripts/check_mojibake.py)
- [scripts/check_version.py](scripts/check_version.py)

</details>



QuantDinger employs a multi-layered CI/CD strategy to ensure code quality, security, and deployment consistency. The system utilizes GitHub Actions to execute linting, sharded testing, security audits, and multi-arch container builds. These pipelines serve as the final authority before code is merged into protected branches or published to the GitHub Container Registry (GHCR).

## Backend CI (backend-ci)

The `Backend CI` workflow is the primary quality gate for all pull requests and pushes to the `main` and `master` branches [.github/workflows/basic-ci.yml:3-7](). It is divided into three functional areas: Quality Guardrails, Sharded Testing, and Infrastructure Validation.

### Quality and Structure Guardrails
This job ensures that the codebase adheres to strict structural and stylistic standards.
*   **Documentation Check**: Validates documentation structure and links using `scripts/check_docs.py` [.github/workflows/basic-ci.yml:27-27]().
*   **Linting**: Uses `ruff` (version >= 0.12.0) for high-performance Python linting [.github/workflows/basic-ci.yml:31-41]().
*   **Quality Baseline**: Executes `scripts/backend_quality_check.py` to enforce file and function length limits defined in `backend_api_python/scripts/backend_quality_baseline.json` [.github/workflows/basic-ci.yml:45-45](). This prevents the growth of "God Objects" like `trading_executor.py` or `pending_order_worker.py` beyond their established baselines [backend_api_python/scripts/backend_quality_baseline.json:2-15]().
*   **Dependency Lock**: Ensures `requirements.lock` is consistent using `scripts/check_requirements_lock.py` [.github/workflows/basic-ci.yml:49-49]().

### Sharded Pytest Execution
To maintain fast feedback loops, the backend test suite is sharded into two parallel jobs [.github/workflows/basic-ci.yml:57-62]().
*   **Environment**: Each shard runs against live `postgres:18-alpine` and `redis:8-alpine` service containers [.github/workflows/basic-ci.yml:64-85]().
*   **Logic**: The workflow dynamically splits test files by calculating `index % 2` against the sorted list of files in the `tests` directory [.github/workflows/basic-ci.yml:128-134]().
*   **Release Gates**: Shard 0 independently executes the `tests/release_gate` suite, which contains critical checks that must pass before any deployment [.github/workflows/basic-ci.yml:142-144]().

### Infrastructure and Encoding
*   **Compose Validation**: Validates all Docker Compose variants (standard, GHCR, build, observability, and production) using `docker compose config -q` [.github/workflows/basic-ci.yml:153-166]().
*   **Mojibake Check**: A specialized script, `scripts/check_mojibake.py`, scans tracked files for common UTF-8/GBK encoding corruption markers (e.g., `\u951f` or `\ufffd`) to prevent character encoding issues in strategy code or logs [.github/workflows/basic-ci.yml:184-184](), [scripts/check_mojibake.py:35-52]().

**Sources:** [.github/workflows/basic-ci.yml:1-185](), [backend_api_python/scripts/backend_quality_baseline.json:1-21](), [scripts/check_mojibake.py:1-122]()

---

## Docker Publish and Versioning

The `docker-publish.yml` workflow manages the lifecycle of the `quantdinger-backend` image.

### Build and Tagging Strategy
The pipeline builds multi-arch images (`linux/amd64` and `linux/arm64`) using Docker Buildx [.github/workflows/docker-publish.yml:88-88]().
*   **Version Resolution**: The `resolve_app_version` function in `backend_api_python/app/_version.py` determines the application version by checking environment variables (`APP_VERSION`), Git tags, or the fallback `VERSION` file [backend_api_python/app/_version.py:98-150]().
*   **GHCR Tagging**: Images are tagged with the specific SemVer (e.g., `v5.0.1`), the major/minor version, the short Git SHA, and `latest` for tag-based triggers [.github/workflows/docker-publish.yml:62-67]().

### Release Automation
When a version tag matching `v*` is pushed, the workflow automatically creates a GitHub Release and appends the multi-arch pull command to the release notes [.github/workflows/docker-publish.yml:103-121]().

**Sources:** [.github/workflows/docker-publish.yml:1-121](), [backend_api_python/app/_version.py:1-151](), [scripts/check_version.py:1-91]()

---

## OpenAPI and Contract Integrity

The `openapi-ci` workflow ensures that the API documentation remains in sync with the implementation and prevents breaking changes for external clients or AI agents.

### Specification Sync
The workflow uses `backend_api_python/scripts/export_openapi.py` to generate a fresh spec from the Flask-Smorest definitions [.github/workflows/openapi-ci.yml:55-55](). It then performs a `diff` against the committed `docs/api/openapi.yaml` to ensure developers have updated the static documentation [.github/workflows/openapi-ci.yml:58-62]().

### Breaking Change Detection
The `oasdiff` tool is used to compare the committed spec against the generated one. The job is configured to fail on any detected breaking changes (`--fail-on ERR`), forcing developers to explicitly document or version-bump intentional API changes [.github/workflows/openapi-ci.yml:87-93]().

### Agent Gateway Validation
Beyond the human-readable API, the workflow lints the `docs/agent/agent-openapi.json` using Spectral to ensure the AI Agent Gateway remains compatible with tools like Cursor or Claude Code [.github/workflows/openapi-ci.yml:76-77]().

**Sources:** [.github/workflows/openapi-ci.yml:1-100]()

---

## Security Auditing

The `Security CI` workflow runs on every PR and a weekly schedule to detect vulnerabilities across the stack [.github/workflows/security-ci.yml:3-9]().

### Security Tools Matrix
| Tool | Scope | Action |
| :--- | :--- | :--- |
| **Bandit** | Source Code | Scans `app` directory for high-severity Python security issues [.github/workflows/security-ci.yml:44-44]() |
| **pip-audit** | Dependencies | Checks `requirements.lock` against the PyPI vulnerability database [.github/workflows/security-ci.yml:40-40]() |
| **Gitleaks** | Secrets | Scans full Git history for leaked API keys or credentials [.github/workflows/security-ci.yml:55-61]() |
| **CodeQL** | Static Analysis | Performs deep semantic analysis of the Python codebase [.github/workflows/security-ci.yml:63-77]() |

**Sources:** [.github/workflows/security-ci.yml:1-77]()

---

## Data Flow: Code to Artifact

The following diagram illustrates how code progresses through the quality gates to become a deployable container image.

### Pipeline Data Flow
```mermaid
graph TD
    "Git_Push"["Git Push / PR"] --> "Backend_CI"["Backend CI Workflow"]
    "Git_Push" --> "Security_CI"["Security CI Workflow"]
    
    subgraph "Backend_CI_Jobs"["Backend CI Jobs"]
        "Lint"["Ruff & Structure Check"]
        "Tests"["Sharded Pytest (Postgres/Redis)"]
        "Compose"["Docker Compose Validation"]
    end
    
    subgraph "Security_CI_Jobs"["Security CI Jobs"]
        "Bandit"["Bandit Source Scan"]
        "Audit"["pip-audit Dependencies"]
        "Leaks"["Gitleaks Secret Scan"]
    end
    
    "Backend_CI_Jobs" --> "Merge_Gate"{"Quality Gate Passed?"}
    "Security_CI_Jobs" --> "Merge_Gate"
    
    "Merge_Gate" -- "Yes" --> "Tag_Push"["Push Version Tag (vX.Y.Z)"]
    "Tag_Push" --> "Docker_Publish"["Docker Publish Workflow"]
    
    subgraph "Publish_Steps"["Publish Steps"]
        "Buildx"["Build Multi-arch (amd64/arm64)"]
        "Version"["resolve_app_version()"]
        "Push"["Push to ghcr.io"]
    end
    
    "Docker_Publish" --> "Publish_Steps"
    "Publish_Steps" --> "GH_Release"["GitHub Release Created"]
```
**Sources:** [.github/workflows/basic-ci.yml:14-185](), [.github/workflows/docker-publish.yml:37-121](), [.github/workflows/security-ci.yml:20-77]()

---

## Logic Mapping: CI Entities to Code

This diagram maps the CI configuration entities to the specific scripts and functions they execute within the repository.

### CI-to-Code Mapping
```mermaid
graph LR
    subgraph "GitHub_Actions"["GitHub Actions"]
        "CI_Quality"["quality job"]
        "CI_Version"["version-check job"]
        "CI_OpenAPI"["openapi job"]
        "CI_Security"["python-security job"]
    end

    subgraph "Code_Entities"["Code Entities"]
        "script_baseline"["scripts/backend_quality_check.py"]
        "script_mojibake"["scripts/check_mojibake.py"]
        "script_version"["scripts/check_version.py"]
        "script_openapi"["scripts/export_openapi.py"]
        "func_version"["resolve_app_version()"]
        "bandit_tool"["bandit -r app"]
    end

    "CI_Quality" -- "executes" --> "script_baseline"
    "CI_Quality" -- "executes" --> "script_mojibake"
    "CI_Version" -- "executes" --> "script_version"
    "CI_OpenAPI" -- "executes" --> "script_openapi"
    "CI_Security" -- "executes" --> "bandit_tool"
    
    "script_version" -- "validates" --> "func_version"
```
**Sources:** [.github/workflows/basic-ci.yml:45-184](), [.github/workflows/openapi-ci.yml:55-55](), [.github/workflows/security-ci.yml:44-44](), [backend_api_python/app/_version.py:98-98](), [scripts/check_version.py:44-44]()

---

# Page: Observability Stack

# Observability Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.spectral.agent.yaml](.spectral.agent.yaml)
- [.spectral.yaml](.spectral.yaml)
- [backend_api_python/Dockerfile](backend_api_python/Dockerfile)
- [backend_api_python/app/openapi/routes/health.py](backend_api_python/app/openapi/routes/health.py)
- [docker-compose.ghcr.yml](docker-compose.ghcr.yml)
- [docker-compose.yml](docker-compose.yml)
- [docs/badges/docker-compose.svg](docs/badges/docker-compose.svg)
- [docs/badges/latest-release.svg](docs/badges/latest-release.svg)
- [docs/badges/python-3.12.svg](docs/badges/python-3.12.svg)
- [docs/badges/telegram-group.svg](docs/badges/telegram-group.svg)
- [docs/badges/x-quantdinger.svg](docs/badges/x-quantdinger.svg)

</details>



The QuantDinger Observability Stack provides a comprehensive monitoring overlay for the trading platform. It integrates metrics collection, dashboarding, alerting, and structured logging to ensure operational visibility across distributed containers. While optional, it is recommended for production environments to track strategy performance, system latency, and resource utilization.

### Data Flow and Architecture

The observability stack follows a pull-based metrics architecture centered around Prometheus. The backend API and various exporters serve as scrape targets, while Grafana provides the visualization layer.

**Observability Data Flow**
```mermaid
graph TD
    subgraph "Monitored Entities"
        API["Backend API (:5000/metrics)"]
        PG_EXP["postgres-exporter (:9187)"]
        REDIS_EXP["redis-exporter (:9121)"]
        CELERY_EXP["celery-exporter (:9808)"]
    end

    subgraph "Metrics Storage & Processing"
        PROM["Prometheus Server (:9090)"]
        AM["Alertmanager (:9093)"]
    end

    subgraph "Visualization"
        GRAF["Grafana (:3000)"]
    end

    API -- "Scrape" --> PROM
    PG_EXP -- "Scrape" --> PROM
    REDIS_EXP -- "Scrape" --> PROM
    CELERY_EXP -- "Scrape" --> PROM
    
    PROM -- "Alerts" --> AM
    GRAF -- "Query (PromQL)" --> PROM
    
    AM -- "Notifications" --> Slack["Slack/Discord/Email"]
```
**Sources:** [docker-compose.yml:26-30](), [backend_api_python/app/openapi/routes/health.py:115-123]()

---

### Metrics Collection

The backend exposes a Prometheus-compatible endpoint at `/metrics`. This endpoint aggregates internal application metrics, including request latencies, database pool status, and worker heartbeats.

#### Application Metrics Endpoint
The metrics are rendered via the `render_metrics` function and served through a dedicated Flask blueprint route.

*   **Endpoint:** `GET /metrics` [[backend_api_python/app/openapi/routes/health.py:115-123]()]
*   **Function:** `metrics()` in `app.openapi.routes.health` [[backend_api_python/app/openapi/routes/health.py:121-123]()]
*   **Implementation:** The route calls `render_metrics()` which formats internal registry data into the Prometheus text format [[backend_api_python/app/openapi/routes/health.py:119-122]()].

#### Infrastructure Exporters
The stack includes specialized exporters to provide deep visibility into the supporting infrastructure:
*   **PostgreSQL Exporter:** Tracks `max_connections`, `shared_buffers`, and query performance [[docker-compose.yml:94-99]()].
*   **Redis Exporter:** Monitors memory usage (`maxmemory-policy`), eviction rates, and key counts for both the cache and job tiers [[docker-compose.yml:127-149]()].

**Sources:** [backend_api_python/app/openapi/routes/health.py:115-123](), [docker-compose.yml:94-149]()

---

### Visualization and Dashboards

Grafana serves as the primary visualization interface. The stack comes with a pre-configured **QuantDinger Runtime Overview** dashboard.

#### Configuration and Access
*   **Port:** Default access is via `GRAFANA_PORT` (typically `127.0.0.1:3000`) [[.env.example:29]()].
*   **Authentication:** Controlled via `GRAFANA_ADMIN_USER` and `GRAFANA_ADMIN_PASSWORD` environment variables [[.env.example:16-17]()].
*   **Data Sources:** Prometheus is automatically provisioned as the default data source.

#### Key Dashboard Panels
1.  **Worker Health:** Displays real-time status of `trading-worker`, `scheduler-worker`, and `celery-worker` based on `qd_worker_heartbeats` [[backend_api_python/app/openapi/routes/health.py:93-105]()].
2.  **Database Pool:** Monitors `DB_POOL_MIN` and `DB_POOL_MAX` utilization to prevent exhaustion [[docker-compose.yml:68-69]()].
3.  **API Latency:** Tracks request duration across the Human Web API and Agent Gateway.

**Sources:** [.env.example:16-29](), [backend_api_python/app/openapi/routes/health.py:84-112]()

---

### Structured Logging and Tracing

QuantDinger implements a structured logging strategy to facilitate log aggregation and correlation across services.

#### JSON Logging
In production environments, logs are formatted as JSON objects. This is controlled by the `LOG_FORMAT` environment variable.
*   **Configuration:** `LOG_FORMAT: ${LOG_FORMAT:-json}` [[docker-compose.yml:52]()].
*   **Output:** Logs are written to `/app/logs` within the container, which is typically mounted as a named volume `backend_logs` [[docker-compose.yml:171]()].
*   **Rotation:** Docker's `json-file` driver manages rotation with `max-size` (default 20m) and `max-file` (default 5) settings [[docker-compose.yml:44-48]()].

#### Request Correlation
The system uses `X-Request-ID` propagation to trace requests as they flow through the stack.
*   **Propagation:** The ID is generated or captured at the API layer and propagated to background tasks.
*   **Context:** This ID is included in every JSON log entry, allowing developers to correlate a specific API call with subsequent database queries or worker actions.

**Sources:** [docker-compose.yml:44-52](), [docker-compose.yml:171]()

---

### Health Monitoring and Alerting

The stack utilizes Alertmanager for handling alerts generated by Prometheus rules.

#### Health Check Implementation
The system provides tiered health checks via `app.openapi.routes.health`:

| Endpoint | Purpose | Logic |
| :--- | :--- | :--- |
| `/health` | Liveness | Returns `200 OK` if the process is running [[backend_api_python/app/openapi/routes/health.py:50-55]()]. |
| `/api/health/ready` | Readiness | Checks PostgreSQL and Redis connectivity [[backend_api_python/app/openapi/routes/health.py:71-81]()]. |
| `/api/health/workers` | Operational | Queries `qd_worker_heartbeats` for stale workers (>45s) [[backend_api_python/app/openapi/routes/health.py:84-112]()]. |

**Code Entity Mapping**
```mermaid
classDiagram
    class HealthRoutes {
        +index()
        +health_check()
        +readiness_check()
        +worker_health_check()
        +metrics()
    }
    class HealthChecks {
        +_postgres_ready()
        +_celery_broker_ready()
        +_health_payload()
    }
    HealthRoutes --> HealthChecks : uses
    HealthRoutes : blueprint blp
```

#### Alerting Rules
Bundled rules include:
*   **StaleWorker:** Triggered if a worker role has 0 healthy instances in the `qd_worker_heartbeats` table [[backend_api_python/app/openapi/routes/health.py:96-98]()].
*   **DatabaseHighLoad:** Triggered if PostgreSQL connections exceed 80% of `PG_MAX_CONNECTIONS` [[docker-compose.yml:97]()].
*   **RedisMemoryHigh:** Triggered if Redis usage approaches `REDIS_CACHE_MAXMEMORY` or `REDIS_JOBS_MAXMEMORY` [[docker-compose.yml:127,149]()].

**Sources:** [backend_api_python/app/openapi/routes/health.py:29-112](), [docker-compose.yml:97-149]()

---

# Page: Production Hardening and Security

# Production Hardening and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [backend_api_python/Dockerfile](backend_api_python/Dockerfile)
- [backend_api_python/app/routes/settings.py](backend_api_python/app/routes/settings.py)
- [backend_api_python/env.example](backend_api_python/env.example)
- [backend_api_python/scripts/check_production_config.py](backend_api_python/scripts/check_production_config.py)
- [docker-compose.ghcr.yml](docker-compose.ghcr.yml)
- [docker-compose.yml](docker-compose.yml)
- [docs/README_CN.md](docs/README_CN.md)

</details>



QuantDinger is designed with a "local-first, self-hosted" philosophy, placing the responsibility for infrastructure security on the operator [SECURITY.md:3-6](). To support this, the system includes a multi-layered security architecture encompassing container isolation, credential encryption, and configuration validation.

## Container Hardening and Isolation

The production environment utilizes a specialized Docker Compose overlay (`docker-compose.production.yml`) and specific `Dockerfile` instructions to minimize the attack surface of the backend processes.

### Non-Root Execution and User ID
The backend image creates a dedicated non-privileged user `quantdinger` with UID/GID `10001` [backend_api_python/Dockerfile:70-71](). All application processes, including the API and workers, are configured to run as this user to prevent container breakout exploits from gaining root access to the host.

### Filesystem and Privilege Constraints
QuantDinger applies several kernel-level constraints via Docker's `security_opt` and `ulimits`:
*   **No New Privileges**: The `no-new-privileges:true` flag is set to prevent processes from gaining additional permissions via `setuid` or `setgid` binaries [docker-compose.yml:40-41]().
*   **PIDs Limit**: To mitigate fork bombs or resource exhaustion attacks, the number of process IDs is restricted (default `512`) [docker-compose.yml:42]().
*   **Read-Only Filesystem**: In production mode, the root filesystem is typically mounted as read-only, with specific write access granted only to `/app/logs` and `/app/data` [backend_api_python/Dockerfile:80-81]().

### Production Runtime Configuration
The following Mermaid diagram maps the security constraints defined in the orchestration layer to the resulting runtime environment.

**Diagram: Container Security Mapping**
```mermaid
graph TD
    subgraph "Orchestration (Code Entity Space)"
        DOCKERFILE["backend_api_python/Dockerfile"]
        COMPOSE["docker-compose.yml"]
        PROD_OVERLAY["docker-compose.production.yml"]
    end

    subgraph "Runtime Enforcement (Security Space)"
        UID["UID 10001 (quantdinger)"]
        NNP["no-new-privileges"]
        PLIM["pids_limit: 512"]
        RO_FS["Read-Only Root FS"]
    end

    DOCKERFILE -- "useradd --uid 10001" --> UID
    COMPOSE -- "security_opt" --> NNP
    COMPOSE -- "pids_limit" --> PLIM
    PROD_OVERLAY -- "read_only: true" --> RO_FS
```
Sources: [backend_api_python/Dockerfile:70-71](), [docker-compose.yml:38-43](), [README.md:85-86]()

---

## Credential and Secret Management

QuantDinger distinguishes between session security (JWT) and persistent data security (Broker Credentials).

### Key Secrets
1.  **`SECRET_KEY`**: Used by Flask for signing session cookies and JWT tokens [backend_api_python/env.example:51](). The API will refuse to start if this is empty or uses the legacy default [docker-compose.yml:15-16]().
2.  **`CREDENTIAL_ENCRYPTION_KEY`**: A stable, 32-byte key used to encrypt broker API keys and MFA secrets stored in PostgreSQL [backend_api_python/env.example:52-54](). This must remain unchanged even if the `SECRET_KEY` is rotated.

### Encryption Implementation
The system uses the `CREDENTIAL_ENCRYPTION_KEY` to ensure that even if the database is compromised, sensitive broker credentials remain encrypted at rest. The `check_production_config.py` script enforces a minimum length of 32 bytes for this key [backend_api_python/scripts/check_production_config.py:41-42]().

Sources: [backend_api_python/env.example:48-54](), [backend_api_python/scripts/check_production_config.py:11-17]()

---

## Infrastructure Hardening

### Redis Tier Separation
QuantDinger implements a two-tier Redis architecture to prevent data eviction conflicts between ephemeral caching and durable job queues [README.md:77-81]():
*   **`redis` (Cache Tier)**: Used for market data and UI state. Configured with `allkeys-lru` eviction policy [docker-compose.yml:127]().
*   **`redis-jobs` (Durable Tier)**: Used for Celery task brokering and result storage. Configured with `noeviction` and `appendonly yes` to ensure task persistence [docker-compose.yml:149]().

### Network Isolation and Reverse Proxy
In a production deployment, only the frontend ports (8888, 8889) and the API port (5000) should be exposed via a TLS-terminating reverse proxy (e.g., Nginx) [docs/README_CN.md:228-230]().
*   **Internal Services**: PostgreSQL (5432) and Redis (6379) are bound to the internal `quantdinger-network` and should not be exposed to the public internet [docker-compose.yml:103-106]().
*   **TLS Requirement**: Production deployments must use HTTPS. The `FRONTEND_URL` variable is used to configure CORS and OAuth redirect allow-lists [backend_api_python/env.example:94-110]().

**Diagram: Production Data Flow & Security Boundaries**
```mermaid
flowchart LR
    subgraph "Public Internet"
        USER["User Client"]
    end

    subgraph "DMZ / Edge"
        PROXY["TLS Reverse Proxy (Nginx)"]
    end

    subgraph "Application Tier (Non-Root)"
        API["Flask API (quantdinger user)"]
        TW["Trading Worker"]
    end

    subgraph "Data Tier (Isolated)"
        PG[("PostgreSQL\n(Encrypted Creds)")]
        RJ[("Redis Jobs\n(AOF Persistence)")]
    end

    USER -- "HTTPS (443)" --> PROXY
    PROXY -- "HTTP (5000)" --> API
    API -- "CREDENTIAL_ENCRYPTION_KEY" --> PG
    API -- "CELERY_BROKER_URL" --> RJ
    TW -- "Heartbeats" --> PG
```
Sources: [README.md:104-135](), [docker-compose.yml:81-158](), [docs/README_CN.md:226-235]()

---

## Preflight Configuration Validation

The `check_production_config.py` script is a critical security gate. It scans environment files and current environment variables to reject known unsafe defaults before deployment [backend_api_python/scripts/check_production_config.py:1-2]().

### Validation Checks
The script validates the following variables against a list of `UNSAFE_VALUES` [backend_api_python/scripts/check_production_config.py:11-17]():
*   `SECRET_KEY`: Rejects defaults like "quantdinger-secret-key-change-me".
*   `ADMIN_PASSWORD`: Rejects "123456", "admin", "password".
*   `POSTGRES_PASSWORD`: Rejects "quantdinger123".
*   `GRAFANA_ADMIN_PASSWORD`: Rejects "change-me-before-production".

### Usage in Deployment
Operators should run the check as part of their CI/CD or manual deployment workflow:
```bash
python backend_api_python/scripts/check_production_config.py \
  --env-file .env \
  --env-file backend_api_python/.env
```
Sources: [backend_api_python/scripts/check_production_config.py:20-62](), [docs/README_CN.md:208-212]()

---

## Production Security Checklist

| Category | Requirement | Implementation Detail |
| :--- | :--- | :--- |
| **Identity** | Non-root User | `USER quantdinger` in Dockerfile [backend_api_python/Dockerfile:70-71]() |
| **Secrets** | `SECRET_KEY` | Min 32 random bytes [backend_api_python/env.example:50-51]() |
| **Encryption** | `CREDENTIAL_ENCRYPTION_KEY` | 32-byte stable key for broker data [backend_api_python/env.example:52-54]() |
| **Filesystem** | Read-Only Root | `read_only: true` in production compose overlay [README.md:85-86]() |
| **Networking** | TLS Termination | Reverse proxy with 80/443 only [docs/README_CN.md:228]() |
| **Storage** | Redis Separation | Separate `redis` (cache) and `redis-jobs` (durable) [docker-compose.yml:116-158]() |
| **Validation** | Preflight Check | `check_production_config.py` [backend_api_python/scripts/check_production_config.py:1-66]() |

Sources: [README.md:73-89](), [docs/README_CN.md:226-235](), [backend_api_python/env.example:45-60]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/basic-ci.yml](.github/workflows/basic-ci.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/openapi-ci.yml](.github/workflows/openapi-ci.yml)
- [.github/workflows/security-ci.yml](.github/workflows/security-ci.yml)
- [backend_api_python/app/data_providers/economic_calendar.py](backend_api_python/app/data_providers/economic_calendar.py)
- [backend_api_python/app/data_providers/news.py](backend_api_python/app/data_providers/news.py)
- [backend_api_python/pytest.ini](backend_api_python/pytest.ini)
- [backend_api_python/scripts/migrate_canonical_symbols.py](backend_api_python/scripts/migrate_canonical_symbols.py)
- [backend_api_python/tests/conftest.py](backend_api_python/tests/conftest.py)
- [backend_api_python/tests/test_economic_calendar.py](backend_api_python/tests/test_economic_calendar.py)
- [scripts/check_mojibake.py](scripts/check_mojibake.py)

</details>



The QuantDinger test infrastructure is designed to ensure the reliability of high-frequency trading operations, AI-assisted strategy generation, and multi-exchange integrations. The suite is powered by `pytest` and integrated into the GitHub Actions CI/CD pipeline, utilizing a sharding strategy to maintain fast feedback loops while running against live database instances.

## Test Suite Configuration

The test environment is configured primarily through `backend_api_python/pytest.ini` and `backend_api_python/tests/conftest.py`.

*   **Pytest Configuration**: Global timeouts are set to 120 seconds to prevent hanging tests in the trading runtime [backend_api_python/pytest.ini:2-2]().
*   **Environment Isolation**: The `conftest.py` file initializes a minimal environment, disabling caches and startup hooks to ensure unit tests remain deterministic [backend_api_python/tests/conftest.py:9-15]().
*   **Async Support**: Since many trading dependencies initialize loops at import time, the test session provides a global event loop to prevent `RuntimeError` on Python 3.13+ [backend_api_python/tests/conftest.py:20-23]().

### Core Fixtures
| Fixture | Scope | Description |
|:---|:---|:---|
| `app` | Session | Initializes the Flask application with `testing` config [backend_api_python/tests/conftest.py:29-35](). |
| `client` | Function | Provides a `FlaskClient` for simulating HTTP requests to the API [backend_api_python/tests/conftest.py:37-41](). |

Sources: [backend_api_python/pytest.ini:1-6](), [backend_api_python/tests/conftest.py:1-41]()

## Test Categories and Sharding

Tests are categorized using `pytest` markers and directory structures to separate fast unit tests from heavy integration tests.

*   **Unit Tests**: Located in `tests/`, these cover logic like `economic_calendar` normalization [backend_api_python/tests/test_economic_calendar.py:13-39]() and core service functions.
*   **Contract Tests**: Ensure that the Strategy API V2 and LLM providers adhere to expected schemas and behaviors.
*   **Integration Tests**: Marked with `@pytest.mark.integration`. These require live exchange API keys or local database connectivity [backend_api_python/pytest.ini:3-4]().
*   **Stress Tests**: Marked with `@pytest.mark.stress` for long-running synthetic market simulations [backend_api_python/pytest.ini:5-5]().

### CI Sharding Strategy
To optimize execution time, the `Backend CI` workflow splits tests into multiple shards (e.g., 1/2 and 2/2). It uses a modulo-based selection logic on the sorted list of test files to distribute the load across runners [.github/workflows/basic-ci.yml:127-134]().

Sources: [.github/workflows/basic-ci.yml:51-62](), [backend_api_python/pytest.ini:1-6]()

## Quality and Release Gates

QuantDinger employs several "guardrail" scripts and specialized test suites that must pass before a release is considered stable.

### Automated Guardrails
The `quality` job in the CI pipeline runs several non-functional checks:
*   **Ruff Critical Lint**: Enforces coding standards across the app, scripts, and tests [.github/workflows/basic-ci.yml:39-41]().
*   **Structure Guardrail**: `backend_quality_check.py` ensures the project follows architectural rules [.github/workflows/basic-ci.yml:43-45]().
*   **Mojibake Check**: `check_mojibake.py` scans for encoding corruption (e.g., UTF-8 text saved as GBK) [scripts/check_mojibake.py:35-52]().
*   **OpenAPI Sync**: Verifies that the committed `openapi.yaml` matches the current Flask-Smorest export [.github/workflows/openapi-ci.yml:57-62]().

### Release Gate Suite
A specialized directory `tests/release_gate/` contains high-priority tests that run independently of the main shards. These tests must pass to satisfy the final quality gate before deployment [.github/workflows/basic-ci.yml:141-144]().

### Testing Architecture Overview
The following diagram illustrates how the testing infrastructure interacts with the system components.

**Test Execution Flow**
```mermaid
graph TD
    subgraph "CI_Environment"
        GH["GitHub Actions Runner"]
        PG[("PostgreSQL 18")]
        RD[("Redis 8")]
    end

    subgraph "Test_Suites"
        UT["Unit Tests (tests/test_*.py)"]
        RG["Release Gates (tests/release_gate/)"]
        CT["Contract Tests (tests/test_openapi.py)"]
    end

    GH -->|"1. Setup"| PG
    GH -->|"1. Setup"| RD
    GH -->|"2. Migrate"| MIG["app.commands.migrate"]
    MIG --> PG
    
    GH -->|"3. Execute Shard"| UT
    GH -->|"4. Execute Gates"| RG
    GH -->|"5. Verify API"| CT

    UT -->|"Mocked/Real"| PROVIDER["app.data_providers"]
    RG -->|"Real DB"| SERVICE["app.services"]
```
Sources: [.github/workflows/basic-ci.yml:63-95](), [.github/workflows/basic-ci.yml:118-124](), [.github/workflows/openapi-ci.yml:95-99]()

## Test-to-Code Mapping

The following diagram bridges the test files to the functional logic they validate within the codebase.

**Code Entity Association**
```mermaid
graph LR
    subgraph "Test_Files"
        TEC["test_economic_calendar.py"]
        TOA["test_openapi.py"]
        TCI["basic-ci.yml"]
    end

    subgraph "Code_Entities"
        ECP["app.data_providers.economic_calendar"]
        OAM["app.openapi"]
        MIG_CMD["app.commands.migrate"]
    end

    TEC -->|"Validates"| ECP
    TOA -->|"Validates"| OAM
    TCI -->|"Triggers"| MIG_CMD
    
    ECP -->|"Function"| GEC["get_economic_calendar()"]
    ECP -->|"Function"| NFH["_normalize_finnhub_event()"]
```
Sources: [backend_api_python/tests/test_economic_calendar.py:4-10](), [.github/workflows/basic-ci.yml:122-122](), [backend_api_python/app/data_providers/economic_calendar.py:178-178]()

---

## Detailed Test Documentation

For more specific information on different test layers, see the following child pages:

### [Unit and Contract Tests](#9.1)
Covers the Strategy API V2 contract validation, LLM provider mocks, exchange fee logic, and the `safe_exec` sandbox security tests.

### [Integration and Release Gate Tests](#9.2)
Covers tests requiring live PostgreSQL/Redis, the `PendingOrderWorker` synchronization tests, and the `test_high_risk_api_contracts` guardrails.

---

# Page: Unit and Contract Tests

# Unit and Contract Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/config/settings.py](backend_api_python/app/config/settings.py)
- [backend_api_python/app/services/ai_generation_contracts.py](backend_api_python/app/services/ai_generation_contracts.py)
- [backend_api_python/app/services/billing_config.py](backend_api_python/app/services/billing_config.py)
- [backend_api_python/app/services/billing_service.py](backend_api_python/app/services/billing_service.py)
- [backend_api_python/app/services/community_kpis.py](backend_api_python/app/services/community_kpis.py)
- [backend_api_python/app/services/grid/engine.py](backend_api_python/app/services/grid/engine.py)
- [backend_api_python/app/services/grid/runner.py](backend_api_python/app/services/grid/runner.py)
- [backend_api_python/app/services/live_trading/account_snapshot.py](backend_api_python/app/services/live_trading/account_snapshot.py)
- [backend_api_python/app/services/live_trading/binance.py](backend_api_python/app/services/live_trading/binance.py)
- [backend_api_python/app/services/live_trading/binance_spot.py](backend_api_python/app/services/live_trading/binance_spot.py)
- [backend_api_python/app/services/live_trading/bitget.py](backend_api_python/app/services/live_trading/bitget.py)
- [backend_api_python/app/services/live_trading/bitget_spot.py](backend_api_python/app/services/live_trading/bitget_spot.py)
- [backend_api_python/app/services/live_trading/bybit.py](backend_api_python/app/services/live_trading/bybit.py)
- [backend_api_python/app/services/live_trading/okx.py](backend_api_python/app/services/live_trading/okx.py)
- [backend_api_python/app/services/live_trading/position_query.py](backend_api_python/app/services/live_trading/position_query.py)
- [backend_api_python/app/services/llm.py](backend_api_python/app/services/llm.py)
- [backend_api_python/app/services/strategy_runtime/health.py](backend_api_python/app/services/strategy_runtime/health.py)
- [backend_api_python/app/services/strategy_runtime/state.py](backend_api_python/app/services/strategy_runtime/state.py)
- [backend_api_python/app/services/strategy_v2/contract.py](backend_api_python/app/services/strategy_v2/contract.py)
- [backend_api_python/app/services/strategy_v2/market_data.py](backend_api_python/app/services/strategy_v2/market_data.py)
- [backend_api_python/app/utils/safe_exec.py](backend_api_python/app/utils/safe_exec.py)
- [backend_api_python/tests/test_ai_generation_prompt_contracts.py](backend_api_python/tests/test_ai_generation_prompt_contracts.py)
- [backend_api_python/tests/test_bitget_spot_sizing.py](backend_api_python/tests/test_bitget_spot_sizing.py)
- [backend_api_python/tests/test_exchange_fee_rate_params.py](backend_api_python/tests/test_exchange_fee_rate_params.py)
- [backend_api_python/tests/test_grid_engine.py](backend_api_python/tests/test_grid_engine.py)
- [backend_api_python/tests/test_grid_exchange_requirements.py](backend_api_python/tests/test_grid_exchange_requirements.py)
- [backend_api_python/tests/test_llm_litellm_provider.py](backend_api_python/tests/test_llm_litellm_provider.py)
- [backend_api_python/tests/test_okx_fee_rate.py](backend_api_python/tests/test_okx_fee_rate.py)
- [backend_api_python/tests/test_position_query.py](backend_api_python/tests/test_position_query.py)
- [backend_api_python/tests/test_safe_exec.py](backend_api_python/tests/test_safe_exec.py)
- [backend_api_python/tests/test_strategy_log_levels.py](backend_api_python/tests/test_strategy_log_levels.py)
- [backend_api_python/tests/test_strategy_runtime_health.py](backend_api_python/tests/test_strategy_runtime_health.py)
- [backend_api_python/tests/test_strategy_v2_contract.py](backend_api_python/tests/test_strategy_v2_contract.py)
- [backend_api_python/tests/test_strategy_v2_market_data.py](backend_api_python/tests/test_strategy_v2_market_data.py)

</details>



This page details the unit and contract test suites within QuantDinger. These tests ensure that individual components (like LLM providers or grid engines) behave correctly in isolation and that complex interfaces (like the Strategy V2 API) adhere to their defined contracts.

## Strategy V2 Contract Tests

The Strategy V2 contract tests validate that user-provided Python scripts conform to the QuantDinger runtime requirements before execution. This involves static analysis and discovery-phase execution.

### Key Validations
*   **API Usage:** Ensures `get_history` and `data.history` are called with the correct argument order (e.g., `count` before `frequency` in specific contexts) [backend_api_python/tests/test_strategy_v2_contract.py:35-46]().
*   **Data Integrity:** Rejects ambiguous boolean checks on DataFrames, requiring explicit `len(df) == 0` checks [backend_api_python/tests/test_strategy_v2_contract.py:6-18]().
*   **Object Attributes:** Validates that `get_position()` returns a Position object and prevents legacy dictionary-style access or unsupported attributes like `quantity` [backend_api_python/tests/test_strategy_v2_contract.py:150-170](), [backend_api_python/tests/test_strategy_v2_contract.py:203-220]().
*   **Discovery:** Verifies that the `initialize` function correctly populates the `StrategyManifest` (universe, frequencies, and schedules) [backend_api_python/app/services/strategy_v2/contract.py:176-214]().

### Data Flow: Strategy Compilation
The diagram below illustrates how `compile_strategy_v2` transforms raw script into a `CompiledStrategyV2` object.

**Strategy Compilation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserScript["Python Strategy Script"]
    end

    subgraph "Code Entity Space"
        compile_strategy_v2["compile_strategy_v2()"]
        DiscoveryContext["DiscoveryContext"]
        AST["AST Validation"]
        SafeExec["safe_exec_with_validation()"]
        Manifest["StrategyManifest"]
    end

    UserScript --> compile_strategy_v2
    compile_strategy_v2 --> AST
    AST --> SafeExec
    SafeExec -- "Runs initialize()" --> DiscoveryContext
    DiscoveryContext --> Manifest
    Manifest --> CompiledStrategyV2["CompiledStrategyV2"]
```
Sources: [backend_api_python/app/services/strategy_v2/contract.py:176-209](), [backend_api_python/tests/test_strategy_v2_contract.py:6-32]()

---

## LLM Provider and LiteLLM Tests

The LLM service tests verify the abstraction layer for various AI providers, ensuring model normalization and failover logic work across OpenRouter, OpenAI, Google, DeepSeek, and AtlasCloud.

### Implementation Details
*   **Provider Detection:** Tests the priority-based auto-detection of providers based on available API keys (DeepSeek > AtlasCloud > Grok, etc.) [backend_api_python/app/services/llm.py:126-145]().
*   **Model Normalization:** Validates that provider-specific prefixes (e.g., `atlascloud/`) are correctly stripped or mapped to the underlying engine [backend_api_python/tests/test_llm_litellm_provider.py:42-62]().
*   **Error Handling:** Ensures `LLMAPIError` preserves HTTP status codes and provider-specific error messages (like `x-request-id` from AtlasCloud) [backend_api_python/tests/test_llm_litellm_provider.py:114-142]().
*   **LiteLLM Integration:** Verifies environment variable mapping for the `LITELLM` provider [backend_api_python/tests/test_llm_litellm_provider.py:16-27]().

Sources: [backend_api_python/app/services/llm.py:92-146](), [backend_api_python/tests/test_llm_litellm_provider.py:1-62]()

---

## Exchange Fee and Sizing Tests

These tests ensure that orders sent to exchanges like Binance, OKX, and Bitget are correctly normalized to meet exchange-specific `LOT_SIZE`, `PRICE_FILTER`, and precision requirements.

### Key Logic Tested
*   **Precision Control:** `_dec_str` logic is tested to ensure it strictly limits decimal places without scientific notation, which causes exchange API rejections [backend_api_python/app/services/live_trading/binance.py:61-105](), [backend_api_python/app/services/live_trading/okx.py:83-122]().
*   **Step Size Rounding:** `_floor_to_step` validates that quantities are rounded down to the nearest `stepSize` [backend_api_python/app/services/live_trading/binance.py:151-167]().
*   **Fee Calculation:** Tests the parsing of `feeDetail` structures from Bitget and OKX to reconcile fills [backend_api_python/app/services/live_trading/bitget.py:82-117]().

Sources: [backend_api_python/app/services/live_trading/binance.py:61-167](), [backend_api_python/app/services/live_trading/okx.py:83-122](), [backend_api_python/app/services/live_trading/bitget.py:82-117]()

---

## Grid Engine and Runner Tests

The grid engine tests validate the complex state machine used for resting limit order bots, focusing on cell pairing and initial position bootstrapping.

### Implementation Detail
*   **Level Generation:** Validates that `generate_levels` and `generate_cells` create the correct arithmetic or geometric grid based on upper/lower bounds [backend_api_python/app/services/grid/engine.py:127-130]().
*   **Bootstrap Logic:** Tests the `bootstrap` method to ensure the `GridCellRepository` is correctly initialized with idle cells [backend_api_python/app/services/grid/engine.py:132-146]().
*   **Boundary Handling:** Tests `handle_boundary` to verify the bot pauses entries or shuts down when price exits the grid range [backend_api_python/app/services/grid/runner.py:187-192]().

**Grid Engine Component Mapping**
```mermaid
graph LR
    subgraph "Grid Logic"
        GridEngine["GridEngine (engine.py)"]
        GridRestingRunner["GridRestingRunner (runner.py)"]
    end

    subgraph "Persistence"
        GridCellRepository["GridCellRepository (L2 DB)"]
        GridRestingOrderRepository["GridRestingOrderRepository (RAM)"]
    end

    GridRestingRunner --> GridEngine
    GridEngine --> GridCellRepository
    GridEngine --> GridRestingOrderRepository
    GridEngine -- "Bootstrap" --> generate_levels["generate_levels()"]
```
Sources: [backend_api_python/app/services/grid/engine.py:31-50](), [backend_api_python/app/services/grid/runner.py:80-111]()

---

## SafeExec Sandbox and Health Tests

### SafeExec Sandbox
QuantDinger uses a restricted execution environment for strategy code.
*   **Validation:** `safe_exec_with_validation` is tested to ensure it blocks dangerous built-ins (like `os` or `open`) while allowing safe mathematical and trading operations [backend_api_python/app/services/strategy_v2/contract.py:187-206]().
*   **Timeouts:** Ensures the execution is killed if it exceeds the `timeout` parameter [backend_api_python/app/services/strategy_v2/contract.py:206]().

### Strategy Runtime Health
Tests in `test_strategy_runtime_health.py` monitor the operational state of running strategies.
*   **Heartbeats:** Validates that `qd_strategy_runtime_leases` are updated periodically.
*   **Auto-Stop:** Tests the `maybe_auto_stop_on_exchange_error` logic, which shuts down strategies after a configurable threshold of consecutive exchange failures (default: 5) [backend_api_python/app/services/grid/engine.py:88-106]().

Sources: [backend_api_python/app/services/grid/engine.py:75-109](), [backend_api_python/app/services/strategy_v2/contract.py:187-208]()

---

## Running the Tests

Tests are executed using `pytest`. 

1.  **Unit Tests:**
    ```bash
    pytest tests/test_strategy_v2_contract.py
    pytest tests/test_llm_litellm_provider.py
    ```
2.  **Exchange Logic Tests:**
    ```bash
    pytest tests/test_bitget_spot_sizing.py
    pytest tests/test_okx_fee_rate.py
    ```
3.  **Grid Engine Tests:**
    ```bash
    pytest tests/test_grid_engine.py
    ```

Sources: [backend_api_python/tests/test_strategy_v2_contract.py:1-5](), [backend_api_python/tests/test_llm_litellm_provider.py:1-6]()

---

# Page: Integration and Release Gate Tests

# Integration and Release Gate Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitleaksignore](.gitleaksignore)
- [backend_api_python/README.md](backend_api_python/README.md)
- [backend_api_python/app/data_providers/adanos_sentiment.py](backend_api_python/app/data_providers/adanos_sentiment.py)
- [backend_api_python/app/services/alpaca_trading/client.py](backend_api_python/app/services/alpaca_trading/client.py)
- [backend_api_python/app/services/grid/fill_units.py](backend_api_python/app/services/grid/fill_units.py)
- [backend_api_python/app/services/grid/poller.py](backend_api_python/app/services/grid/poller.py)
- [backend_api_python/app/services/grid/resting_orders_repo.py](backend_api_python/app/services/grid/resting_orders_repo.py)
- [backend_api_python/app/services/live_trading/strategy_position_sync.py](backend_api_python/app/services/live_trading/strategy_position_sync.py)
- [backend_api_python/app/services/pending_orders/sent_order_recovery.py](backend_api_python/app/services/pending_orders/sent_order_recovery.py)
- [backend_api_python/scripts/backend_quality_baseline.json](backend_api_python/scripts/backend_quality_baseline.json)
- [backend_api_python/tests/test_agent_v1_saas_guard.py](backend_api_python/tests/test_agent_v1_saas_guard.py)
- [backend_api_python/tests/test_data_providers.py](backend_api_python/tests/test_data_providers.py)
- [backend_api_python/tests/test_exchange_environments.py](backend_api_python/tests/test_exchange_environments.py)
- [backend_api_python/tests/test_global_market_adanos.py](backend_api_python/tests/test_global_market_adanos.py)
- [backend_api_python/tests/test_high_risk_api_contracts.py](backend_api_python/tests/test_high_risk_api_contracts.py)
- [backend_api_python/tests/test_okx_position_base_size.py](backend_api_python/tests/test_okx_position_base_size.py)
- [backend_api_python/tests/test_pending_order_worker_live_sync.py](backend_api_python/tests/test_pending_order_worker_live_sync.py)
- [backend_api_python/tests/test_settings_secret_masking.py](backend_api_python/tests/test_settings_secret_masking.py)
- [backend_api_python/tests/test_strategy_position_sync.py](backend_api_python/tests/test_strategy_position_sync.py)
- [backend_api_python/tests/test_trade_close_reason.py](backend_api_python/tests/test_trade_close_reason.py)

</details>



This page details the high-level testing infrastructure used to validate QuantDinger's end-to-end workflows. Unlike unit tests, these suites require a live environment (PostgreSQL and Redis) to verify the interaction between background workers, database state transitions, and external exchange contracts.

## Integration Testing Infrastructure

Integration tests in QuantDinger focus on the synchronization between the system of record (PostgreSQL) and external state (Exchanges/Brokers). They validate that the `Trading` process role can correctly manage state across process restarts and network interruptions.

### Database and Worker Synchronization
The core of the integration suite validates the `PendingOrderWorker` and its ability to reconcile fills. The `_sync_one_live_sent_order` function is tested against various exchange response scenarios to ensure incremental partial fills are persisted without duplication [backend_api_python/tests/test_pending_order_worker_live_sync.py:44-59]().

Key synchronization behaviors tested include:
*   **Claiming Logic**: Ensuring the worker uses `SKIP LOCKED` semantics or status transitions (e.g., `status = 'syncing'`) to prevent multiple workers from processing the same order [backend_api_python/tests/test_pending_order_worker_live_sync.py:61-94]().
*   **Terminal Fill Guardrails**: Verifying that orders remain open if critical data like `avg_price` is missing from the exchange response, preventing orphaned positions [backend_api_python/tests/test_pending_order_worker_live_sync.py:131-144]().
*   **Position Reconciliation**: The `strategy_position_sync` service is tested to ensure it correctly filters unrelated wallet balances (e.g., dust) and only upserts positions belonging to the strategy's allowed universe [backend_api_python/tests/test_strategy_position_sync.py:52-73]().

### Grid and Resting Order Polling
The `GridFillPoller` manages high-concurrency polling for resting limit orders. Integration tests verify its rate-limiting logic, ensuring it respects the `GRID_FILL_MAX_REQ_PER_CREDENTIAL_PER_MIN` threshold while processing orders across different credentials [backend_api_python/app/services/grid/poller.py:53-55]().

### Natural Language to Code Entity Space: Worker Sync
The following diagram illustrates how the natural language concept of "Order Reconciliation" maps to specific code entities during an integration test.

| Concept | Code Entity |
| :--- | :--- |
| **Worker Process** | `PendingOrderWorker` [backend_api_python/app/services/pending_order_worker.py]() |
| **Sync Logic** | `_sync_one_live_sent_order` [backend_api_python/tests/test_pending_order_worker_live_sync.py:52-52]() |
| **State Persistence** | `persist_strategy_fill` [backend_api_python/tests/test_pending_order_worker_live_sync.py:39-39]() |
| **Recovery Logic** | `is_final_fill` [backend_api_python/app/services/pending_orders/sent_order_recovery.py]() |

**Sources:** [backend_api_python/tests/test_pending_order_worker_live_sync.py:1-210](), [backend_api_python/app/services/grid/poller.py:35-180](), [backend_api_python/tests/test_strategy_position_sync.py:83-113]()

---

## Release Gate Test Suite

Release gates are independent test suites located in `tests/release_gate/`. These must pass before any deployment to production or merging of major architectural changes. They are designed to be run as standalone commands [backend_api_python/README.md:200-206]().

### Key Release Gate Components
1.  **CTA Backtest Release Gate**: Validates that the backtesting engine produces consistent results for Trend Following (CTA) strategies across different timeframes.
2.  **Live Execution Release Gate**: Simulates a full trade lifecycle from signal generation to `OrderIntent` and final `pending_orders` resolution.
3.  **Robot Strategy Unification**: Ensures that standard strategies and specialized Grid/DCA bots share the same underlying risk and ledger logic.

### High-Risk API Contract Guardrails
The `test_high_risk_api_contracts.py` suite acts as a "safety net" for sensitive operations. It specifically monitors:
*   **SaaS/Self-Hosted Policy**: Ensuring that certain scopes (like `C-scope` for full account control) are restricted based on the `QUANTDINGER_DEPLOYMENT_MODE` [backend_api_python/tests/test_agent_v1_saas_guard.py:216-228]().
*   **Secret Masking**: Verifying that the `/api/settings/values` endpoint never returns raw passwords or API keys, even to administrators [backend_api_python/tests/test_settings_secret_masking.py:1-31]().
*   **Risk Acknowledgments**: Enforcing that live trading via the Agent API requires an explicit `ack_live_trading_risk` flag when running in hosted environments [backend_api_python/tests/test_agent_v1_saas_guard.py:186-198]().

**Sources:** [backend_api_python/README.md:189-208](), [backend_api_python/tests/test_agent_v1_saas_guard.py:1-242](), [backend_api_python/tests/test_settings_secret_masking.py:1-58]()

---

## Data Flow: Release Gate Validation

The following diagram demonstrates the flow of a release gate test validating the security and risk boundaries of the Agent Gateway.

**Security Guardrail Data Flow**
```mermaid
graph TD
    subgraph "Test Runner (pytest)"
        A["test_saas_mode_live_T_requires_ack"]
    end

    subgraph "API Layer"
        B["/api/agent/v1/admin/tokens"]
        C["_is_saas_mode()"]
    end

    subgraph "Service Layer"
        D["agent_token_service"]
        E["agent_auth.TOKEN_PREFIX"]
    end

    subgraph "Security Guard"
        F["ack_live_trading_risk check"]
    end

    A -- "POST {paper_only: false}" --> B
    B -- "Query Mode" --> C
    C -- "Check ENV" --> D
    B -- "Validate Payload" --> F
    F -- "Reject if Missing Ack" --> A
```
**Sources:** [backend_api_python/tests/test_agent_v1_saas_guard.py:186-214](), [backend_api_python/app/routes/agent_v1/admin.py](), [backend_api_python/app/services/agent_token_service.py]()

---

## Execution Guide

Integration and release gate tests are excluded from the default `pytest` run to speed up local development cycles.

### Running Integration Tests
Integration tests are marked with the `integration` marker. To run them, you must have a live PostgreSQL and Redis instance configured in your `.env` file.
```bash
python -m pytest -m "integration"
```

### Running Release Gates
Release gates are executed individually to ensure isolation:
```bash
# Validate CTA Backtesting
python -m pytest tests/release_gate/test_cta_backtest_release_gate.py -q

# Validate Live Execution Pipeline
python -m pytest tests/release_gate/test_live_execution_release_gate.py -q
```

### Quality Baseline Checks
In addition to functional tests, the `backend_quality_check.py` script enforces architectural limits (e.g., maximum file lengths for `trading_executor.py`) defined in the quality baseline [backend_api_python/scripts/backend_quality_baseline.json:1-8]().

**Sources:** [backend_api_python/README.md:189-208](), [backend_api_python/scripts/backend_quality_baseline.json:1-20]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [backend_api_python/Dockerfile](backend_api_python/Dockerfile)
- [backend_api_python/app/openapi/__init__.py](backend_api_python/app/openapi/__init__.py)
- [backend_api_python/app/openapi/register.py](backend_api_python/app/openapi/register.py)
- [backend_api_python/app/openapi/tags.py](backend_api_python/app/openapi/tags.py)
- [backend_api_python/app/routes/agent_v1/strategy_sources.py](backend_api_python/app/routes/agent_v1/strategy_sources.py)
- [backend_api_python/app/routes/auth.py](backend_api_python/app/routes/auth.py)
- [backend_api_python/app/routes/billing.py](backend_api_python/app/routes/billing.py)
- [backend_api_python/app/routes/dashboard.py](backend_api_python/app/routes/dashboard.py)
- [backend_api_python/app/routes/policy.py](backend_api_python/app/routes/policy.py)
- [backend_api_python/app/routes/settings.py](backend_api_python/app/routes/settings.py)
- [backend_api_python/app/routes/strategy.py](backend_api_python/app/routes/strategy.py)
- [backend_api_python/app/routes/user.py](backend_api_python/app/routes/user.py)
- [backend_api_python/app/services/ai_generation_contracts.py](backend_api_python/app/services/ai_generation_contracts.py)
- [backend_api_python/app/services/grid/engine.py](backend_api_python/app/services/grid/engine.py)
- [backend_api_python/app/services/grid/runner.py](backend_api_python/app/services/grid/runner.py)
- [backend_api_python/app/services/live_trading/account_snapshot.py](backend_api_python/app/services/live_trading/account_snapshot.py)
- [backend_api_python/app/services/live_trading/gate.py](backend_api_python/app/services/live_trading/gate.py)
- [backend_api_python/app/services/llm.py](backend_api_python/app/services/llm.py)
- [backend_api_python/app/services/oauth_service.py](backend_api_python/app/services/oauth_service.py)
- [backend_api_python/app/services/pending_order_worker.py](backend_api_python/app/services/pending_order_worker.py)
- [backend_api_python/app/services/strategy.py](backend_api_python/app/services/strategy.py)
- [backend_api_python/app/services/strategy_v2/contract.py](backend_api_python/app/services/strategy_v2/contract.py)
- [backend_api_python/app/services/trading_executor.py](backend_api_python/app/services/trading_executor.py)
- [backend_api_python/app/services/usdt_payment_service.py](backend_api_python/app/services/usdt_payment_service.py)
- [backend_api_python/app/services/user_service.py](backend_api_python/app/services/user_service.py)
- [backend_api_python/env.example](backend_api_python/env.example)
- [backend_api_python/migrations/init.sql](backend_api_python/migrations/init.sql)
- [backend_api_python/tests/test_agent_strategy_sources.py](backend_api_python/tests/test_agent_strategy_sources.py)
- [backend_api_python/tests/test_ai_generation_prompt_contracts.py](backend_api_python/tests/test_ai_generation_prompt_contracts.py)
- [backend_api_python/tests/test_grid_engine.py](backend_api_python/tests/test_grid_engine.py)
- [backend_api_python/tests/test_grid_exchange_requirements.py](backend_api_python/tests/test_grid_exchange_requirements.py)
- [backend_api_python/tests/test_llm_litellm_provider.py](backend_api_python/tests/test_llm_litellm_provider.py)
- [backend_api_python/tests/test_strategy_v2_contract.py](backend_api_python/tests/test_strategy_v2_contract.py)
- [docker-compose.ghcr.yml](docker-compose.ghcr.yml)
- [docker-compose.yml](docker-compose.yml)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/agent/AGENT_ENVIRONMENT_DESIGN.md](docs/agent/AGENT_ENVIRONMENT_DESIGN.md)
- [docs/agent/agent-openapi.json](docs/agent/agent-openapi.json)
- [docs/api/openapi.yaml](docs/api/openapi.yaml)
- [docs/deployment/CLOUD_DEPLOYMENT_CN.md](docs/deployment/CLOUD_DEPLOYMENT_CN.md)
- [docs/deployment/CLOUD_DEPLOYMENT_EN.md](docs/deployment/CLOUD_DEPLOYMENT_EN.md)
- [mcp_server/src/quantdinger_mcp/server.py](mcp_server/src/quantdinger_mcp/server.py)
- [mcp_server/tests/test_security_and_tools.py](mcp_server/tests/test_security_and_tools.py)

</details>



This page provides definitions for QuantDinger-specific terminology, domain concepts, and architectural patterns. It serves as a technical reference for onboarding engineers to navigate the codebase and understand the relationships between various entities.

## Core Architectural Concepts

### Process Roles
QuantDinger uses a multi-process container architecture where a single Docker image is reused for different functional roles by overriding the entrypoint command.

*   **`backend`**: The Flask/Gunicorn API server. It handles HTTP requests, authentication, and submits "durable commands" to the database [README.md:142-142]().
*   **`trading-worker`**: The stateful supervisor for long-running strategy threads. It owns broker sessions and order reconciliation [README.md:143-143]().
*   **`scheduler-worker`**: Manages periodic system tasks like portfolio snapshots and signal schedules [README.md:144-144]().
*   **`celery-worker`**: Executes finite, CPU-intensive, or asynchronous jobs like backtests and AI research [README.md:145-145]().
*   **`migration`**: A short-lived container that applies PostgreSQL schema updates before other services start [README.md:141-141]().

### Runtime Leases
A distributed locking mechanism to ensure that a strategy or worker is only active in one process at a time.
*   **Strategy Lease**: Prevents duplicate execution of the same strategy ID. The `trading-worker` must maintain a heartbeat in the `qd_strategy_runtime_leases` table [backend_api_python/env.example:71-71]().
*   **Fencing Token**: A versioning counter used to invalidate stale workers that have lost their lease but are still attempting to write to the database.

### System Data Flow
The following diagram bridges the high-level system components to their respective code entities and persistence layers.

**Diagram: System Entity Mapping**
```mermaid
graph LR
    subgraph "Clients"
        WEB["Web/H5"]
        MCP["MCP Server"]
    end

    subgraph "API Layer (Flask)"
        API_BLP["Blueprint Registration"]
        AUTH["Auth Service"]
    end

    subgraph "Persistence (PostgreSQL)"
        USERS[("qd_users")]
        STRATS[("qd_strategies_trading")]
        ORDERS[("pending_orders")]
    end

    subgraph "Execution Layer"
        TW["TradingExecutor"]
        POW["PendingOrderWorker"]
    end

    WEB --> API_BLP
    MCP --> API_BLP
    API_BLP --> AUTH
    AUTH --> USERS
    API_BLP --> STRATS
    TW -- "Supervises" --> STRATS
    TW -- "Submits" --> ORDERS
    POW -- "Polls" --> ORDERS
```
Sources: [README.md:104-135](), [backend_api_python/app/services/trading_executor.py:51-61](), [backend_api_python/app/services/pending_order_worker.py:169-176]()

---

## Strategy Engine Terms

### Strategy API V2
The current standard for strategy development in QuantDinger. It uses a class-based contract with `initialize`, `handle_data`, and `on_rebalance` methods [backend_api_python/app/services/strategy_v2/contract.py:1-20]().
*   **`DiscoveryContext`**: The object passed to `initialize` containing strategy metadata and parameters.
*   **`StrategyManifest`**: A static definition generated during compilation that describes the strategy's requirements (symbols, timeframes, parameters).

### TradingExecutor
The supervisor class within the `trading-worker` process that manages a pool of Python threads, each running a `StrategyV2LiveSession` [backend_api_python/app/services/trading_executor.py:51-61](). It performs "preflight checks" to ensure no conflicting strategies are running for the same account/symbol [backend_api_python/app/services/trading_executor.py:96-102]().

### Pending Order Pipeline
The asynchronous path for order execution.
1.  **OrderIntent**: A strategy generates an "intent" (e.g., "Buy 1 BTC at Market") [backend_api_python/app/services/live_trading/contracts.py:1-10]().
2.  **Pending Order**: The intent is persisted in the `pending_orders` table [backend_api_python/app/services/pending_order_worker.py:4-7]().
3.  **Claiming**: A `PendingOrderWorker` picks up the order using a `SKIP LOCKED` query to ensure exclusive processing [backend_api_python/app/services/pending_order_worker.py:169-173]().
4.  **Execution**: The worker dispatches the order via an exchange-specific adapter.

**Diagram: Order Lifecycle Implementation**
```mermaid
sequenceDiagram
    participant S as Strategy Thread
    participant DB as PostgreSQL (pending_orders)
    participant W as PendingOrderWorker
    participant EX as Exchange Adapter

    S->>DB: INSERT OrderIntent
    loop Polling
        W->>DB: SELECT FOR UPDATE SKIP LOCKED
    end
    DB-->>W: Claimed Order Row
    W->>EX: place_order_from_signal()
    EX-->>W: Fill Report
    W->>DB: UPDATE status='filled'
```
Sources: [backend_api_python/app/services/pending_order_worker.py:1-20](), [backend_api_python/app/services/trading_executor.py:58-58]()

---

## Market Data & AI Terms

### DataSource vs DataProvider
*   **DataSource**: Low-level adapters (e.g., CCXT, yfinance) that fetch raw OHLCV k-lines or order book data [backend_api_python/app/services/trading_executor.py:16-16]().
*   **DataProvider**: High-level services that provide processed or macro data, such as FRED (economic data) or news sentiment [backend_api_python/env.example:73-73]().

### LLMService
A provider-agnostic wrapper for Large Language Models. It handles auto-detection of API keys across providers like OpenRouter, OpenAI, and DeepSeek [backend_api_python/app/services/llm.py:92-102]().
*   **Provider Priority**: The service checks keys in a specific order (DeepSeek > AtlasCloud > Grok, etc.) if no explicit provider is set [backend_api_python/app/services/llm.py:129-137]().

### Analysis Memory
Stored in the `qd_analysis_memory` table, this represents the AI's "context" or "short-term memory" regarding specific symbols or market conditions, used to maintain continuity in AI-assisted trading [README.md:68-68]().

---

## Domain Vocabulary

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Credential ID** | A UUID referring to encrypted broker API keys stored in the database. | [backend_api_python/app/services/strategy.py:74-75]() |
| **Hedge Mode** | A broker setting (common in IBKR/Binance Futures) allowing simultaneous Long and Short positions on one symbol. | [backend_api_python/app/services/trading_executor.py:148-153]() |
| **Notional Value** | The total value of a position (Quantity * Price). | [backend_api_python/app/services/pending_order_worker.py:47-47]() |
| **Reduce-Only** | An order flag ensuring the trade only decreases or closes an existing position, never opening a new one. | [backend_api_python/app/services/pending_order_worker.py:46-46]() |
| **Script Source** | The raw Python code of a strategy, versioned separately from the "Deployment" (the running instance). | [backend_api_python/app/services/trading_executor.py:18-18]() |
| **USDT Suffix** | A unique decimal offset (e.g., $100.000123) used to identify a specific user's deposit on a shared wallet address. | [migrations/init.sql:80-84]() |
| **VIP Tier** | User levels that define credit limits and access to advanced features like high-frequency backtesting. | [migrations/init.sql:18-21]() |

Sources: [backend_api_python/app/services/trading_executor.py:1-160](), [backend_api_python/app/services/pending_order_worker.py:1-100](), [migrations/init.sql:1-120]()