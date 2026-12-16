<!-- source: DeepWiki mcp.deepwiki.com · repo OpenByteInc/QuantDinger · page 10 Glossary · fetched 2026-11-12 -->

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