<!-- source: DeepWiki mcp.deepwiki.com · repo OpenByteInc/QuantDinger · page 1 QuantDinger Overview · fetched 2026-11-12 -->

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

