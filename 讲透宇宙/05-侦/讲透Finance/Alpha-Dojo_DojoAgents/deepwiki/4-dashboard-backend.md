<!-- source: DeepWiki mcp.deepwiki.com · repo Alpha-Dojo/DojoAgents · page 4 Dashboard: Backend · fetched 2026-11-12 -->

# Dashboard: Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/providers.py](dojoagents/agent/providers.py)
- [dojoagents/agent/runtime.py](dojoagents/agent/runtime.py)
- [dojoagents/config/loader.py](dojoagents/config/loader.py)
- [dojoagents/config/models.py](dojoagents/config/models.py)
- [dojoagents/dashboard/deps.py](dojoagents/dashboard/deps.py)
- [dojoagents/dashboard/server.py](dojoagents/dashboard/server.py)
- [dojoagents/dashboard/services/chat_session_service.py](dojoagents/dashboard/services/chat_session_service.py)
- [dojoagents/gateway/runner.py](dojoagents/gateway/runner.py)
- [tests/test_runtime_multi_agent_plan.py](tests/test_runtime_multi_agent_plan.py)
- [tests/test_service_contracts.py](tests/test_service_contracts.py)

</details>



The DojoAgents backend is a high-performance **FastAPI** application designed to serve both the React-based Single Page Application (SPA) and the agentic API infrastructure. It acts as the orchestration layer that wires together the `Runtime` (agent loop, tools, and providers), financial data services, and persistent storage.

The backend is responsible for session management, real-time event streaming via Server-Sent Events (SSE), and providing a unified data gateway for financial market analysis.

## Application Architecture

The application is initialized via an app factory in `dojoagents/dashboard/server.py`. It manages a complex `lifespan` that preloads financial data, initializes the agent `Runtime`, and starts background maintenance tasks.

### Server Factory and Lifespan
The `create_app` function [dojoagents/dashboard/server.py:228-306]() configures the FastAPI instance, including:
*   **Middleware**: CORS for frontend communication and `PyInstrumentProfilerMiddleware` for performance debugging [dojoagents/dashboard/server.py:236-248]().
*   **Lifespan Management**: An `asynccontextmanager` handles the startup and shutdown sequences, including starting the `start_refresh_loop` for market data [dojoagents/dashboard/server.py:215-224]().
*   **Static Assets**: Serving the compiled React frontend via `setup_frontend_static_files` [dojoagents/dashboard/server.py:302-304]().

### Backend System Context
The following diagram illustrates how the Backend serves as the bridge between the user interface and the core agent logic.

**Diagram: Backend Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User/Frontend)"
        User["User Prompt"]
        UI["React Dashboard"]
    end

    subgraph "Code Entity Space (Backend)"
        FastAPI["FastAPI App (server.py)"]
        RT["Runtime (runtime.py)"]
        Loop["AgentLoop (loop.py)"]
        Registry["FinancialDomainRegistry"]
        RunMgr["AgentRunManager"]
    end

    User -->|POST /api/chat| FastAPI
    UI -->|GET /api/market| FastAPI
    FastAPI --> RunMgr
    RunMgr --> RT
    RT --> Loop
    FastAPI --> Registry
```
Sources: [dojoagents/dashboard/server.py:16-58](), [dojoagents/agent/runtime.py:34-44](), [dojoagents/dashboard/agent_runs.py:31-31]()

## Router Organization

The backend is modularized into specialized routers, each handling a specific domain of the dashboard or agent API.

| Router | Purpose | Key Routes |
| :--- | :--- | :--- |
| `chat_sessions` | Session lifecycle and history | `GET /api/chat/sessions`, `DELETE /api/chat/sessions/{id}` |
| `market` / `markets` | Real-time and historical market data | `GET /api/market/quote`, `GET /api/markets/indices` |
| `sector` / `sectors` | Industry taxonomy and analysis | `GET /api/sectors/tree`, `GET /api/sector/{id}/performance` |
| `portfolio` | Portfolio CRUD and performance | `POST /api/portfolio/orders`, `GET /api/portfolio/stats` |
| `utility` | System configuration and health | `GET /api/health`, `GET /api/config/llm` |

Sources: [dojoagents/dashboard/server.py:16-29](), [dojoagents/dashboard/deps.py:30-148]()

## Core Backend Services

The backend functionality is divided into three primary areas, detailed in the child pages:

### 1. Chat and Run API
This service handles the core interaction with the AI. It supports standard OpenAI-compatible requests and a specialized "Runs" API for long-running agentic tasks. It uses an `AgentEventSink` to stream internal agent thoughts and tool executions to the frontend via SSE.
*   **Key Class**: `AgentRunManager` [dojoagents/dashboard/agent_runs.py:31-31]()
*   **For details, see [Chat and Run API](#4.1)**

### 2. Financial Data Services
A data access layer that abstracts multiple financial data providers. It utilizes a `FinancialDomainRegistry` to manage specialized stores for K-lines, tickers, and sectors. It also manages the `start_refresh_loop` to keep dashboard data current.
*   **Key Class**: `FinancialDomainRegistry` [dojoagents/dashboard/services/financial_registry.py:34-34]()
*   **For details, see [Financial Data Services](#4.2)**

### 3. Portfolio Service
Provides the logic for managing virtual portfolios, calculating risk metrics (Sharpe, Volatility), and executing simulated orders. It integrates with the agent loop to allow AI-driven portfolio rebalancing.
*   **Key Class**: `PortfolioService` [dojoagents/dashboard/services/portfolio_service.py:10-10]()
*   **For details, see [Portfolio Service](#4.3)**

## Runtime Synchronization

A critical role of the backend is ensuring the `Runtime` stays in sync with user configuration changes made via the Dashboard UI. The function `_sync_runtime_agent_from_config` [dojoagents/dashboard/server.py:91-144]() dynamically updates the `AgentLoop` provider and model settings whenever the underlying `ConfigStore` is updated, allowing users to switch between models (e.g., OpenAI to Gemini) without restarting the server.

**Diagram: Configuration Flow**
```mermaid
graph LR
    Config["~/.dojo/agents.yaml"] -->|Load| CS["ConfigStore"]
    CS -->|Snapshot| RT["Runtime"]
    RT -->|Sync| Provider["OpenAI/Gemini Provider"]
    UI["Dashboard Settings"] -->|POST /api/utility/config| CS
```
Sources: [dojoagents/dashboard/server.py:91-144](), [dojoagents/config/loader.py:117-125]()

## Dependency Injection

The backend uses a dependency injection pattern via `dojoagents/dashboard/deps.py` to provide services to FastAPI routes. This ensures that components like the `KlineStore` or `PortfolioService` are only accessed when the application lifespan is active [dojoagents/dashboard/deps.py:24-27]().

Sources: [dojoagents/dashboard/deps.py:1-148]()

---

