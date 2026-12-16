<!-- source: DeepWiki mcp.deepwiki.com · repo OpenByteInc/QuantDinger · page 3 Backend API Layer · fetched 2026-11-12 -->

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

