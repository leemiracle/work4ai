<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 9 Web Dashboard and API · fetched 2026-11-12 -->

# Web Dashboard and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/__init__.py](jesse/__init__.py)
- [jesse/controllers/file_controller.py](jesse/controllers/file_controller.py)
- [jesse/controllers/notification_controller.py](jesse/controllers/notification_controller.py)
- [jesse/controllers/system_controller.py](jesse/controllers/system_controller.py)
- [jesse/modes/data_provider.py](jesse/modes/data_provider.py)
- [jesse/services/web.py](jesse/services/web.py)
- [jesse/static/_nuxt/-GAgPltI.js](jesse/static/_nuxt/-GAgPltI.js)
- [jesse/static/_nuxt/2Hw4931b.js](jesse/static/_nuxt/2Hw4931b.js)
- [jesse/static/_nuxt/4Mf7C0D3.js](jesse/static/_nuxt/4Mf7C0D3.js)
- [jesse/static/_nuxt/4OucEjoo.js](jesse/static/_nuxt/4OucEjoo.js)
- [jesse/static/_nuxt/5zVuxQ1w.js](jesse/static/_nuxt/5zVuxQ1w.js)
- [jesse/static/_nuxt/B-LnxVnd.js](jesse/static/_nuxt/B-LnxVnd.js)
- [jesse/static/_nuxt/B39W0dQi.js](jesse/static/_nuxt/B39W0dQi.js)
- [jesse/static/_nuxt/B3S91Nkh.js](jesse/static/_nuxt/B3S91Nkh.js)
- [jesse/static/_nuxt/B5HUNpoA.js](jesse/static/_nuxt/B5HUNpoA.js)

</details>



The Jesse trading framework provides a comprehensive web interface and REST API for interacting with the system. This document details the high-level architecture, the organization of API endpoints, and the real-time communication mechanisms. The web dashboard enables users to manage strategies, execute backtests, perform optimizations, and monitor live trades through a modern graphical interface.

## System Architecture

The Jesse web system is built on a decoupled architecture consisting of a **FastAPI** backend and a **Nuxt.js** frontend. The backend acts as a coordinator, managing long-running worker processes and providing a unified interface to the database and Redis-based real-time messaging.

### API and Process Coordination

```mermaid
graph TD
    subgraph "Frontend Space"
        Browser["Web Browser (Nuxt.js)"]
    end

    subgraph "API & Controller Space"
        fastapi_app["fastapi_app (FastAPI)"]
        auth["auth.py (Auth Service)"]
        Controllers["Controllers (Backtest, Live, etc.)"]
    end

    subgraph "Execution Space"
        PM["process_manager.py"]
        Worker["Worker Processes (Backtest/Live)"]
    end

    subgraph "Persistence & Messaging"
        DB[("PostgreSQL (database)")]
        Redis["Redis (Pub/Sub)"]
    end

    Browser -- "HTTP REST" --> fastapi_app
    Browser -- "WebSockets" --> Controllers
    fastapi_app -- "Validate" --> auth
    Controllers -- "Start/Stop" --> PM
    PM -- "Spawn" --> Worker
    Worker -- "Persist Results" --> DB
    Worker -- "Stream Progress" --> Redis
    Redis -- "Forward" --> Controllers
    Controllers -- "Push" --> Browser
```

Sources: [jesse/services/web.py:8-20](), [jesse/__init__.py:6-10](), [jesse/__init__.py:63-80](), [jesse/controllers/system_controller.py:10-12]()

## Frontend Architecture

The web dashboard is a Single Page Application (SPA) built with **Nuxt.js**. It is pre-compiled into static assets located in the `jesse/static` directory and served by FastAPI. The frontend features a responsive design, multi-theme support (light/dark modes), and integrated editors like Monaco for strategy development.

For details, see [Frontend Architecture](#9.1).

### Static Asset Serving
The dashboard is mounted at the root URL of the FastAPI application.
```python
# jesse/__init__.py
fastapi_app.mount("/", StaticFiles(directory=f"{JESSE_DIR}/static"), name="static")
```
Sources: [jesse/__init__.py:31-33](), [jesse/__init__.py:93-93]()

## API Endpoints and Controllers

Jesse organizes its API into functional controllers, each handling a specific domain of the framework. These controllers use **Pydantic** models to validate incoming JSON requests and return structured responses.

### Key Controller Domains

| Controller | Purpose | Key Code Entity |
|------------|---------|-----------------|
| **Backtest** | Execute and manage backtesting sessions | `backtest_router` |
| **Optimization** | Hyperparameter search management | `optimization_router` |
| **Strategy** | CRUD operations for strategy files | `strategy_router` |
| **Candles** | Data import and candle management | `candles_router` |
| **System** | CPU/RAM stats and general info | `system_router` |
| **Auth** | Password verification and token generation | `auth_router` |

For details, see [API Endpoints and Controllers](#9.2).

### Request Validation
The API uses strict typing for all incoming payloads to ensure system stability.
```python
class BacktestRequestJson(BaseModel):
    id: str
    exchange: str
    routes: List[Dict[str, str]]
    # ... other fields
```
Sources: [jesse/services/web.py:23-38](), [jesse/__init__.py:43-60]()

## WebSocket and Real-time Communication

Because trading operations like backtesting and live trading are long-running, Jesse uses WebSockets to stream real-time updates. This prevents the browser from timing out on standard HTTP requests and provides a highly responsive UI.

### Real-time Data Flow

```mermaid
graph LR
    subgraph "Backend Entities"
        Worker["Worker Process"]
        Redis["Redis Channel"]
        WSC["websocket_controller.py"]
    end

    subgraph "Frontend Entities"
        WS_Client["WebSocket Client"]
        Store["Nuxt Store"]
    end

    Worker -- "jh.publish_to_redis()" --> Redis
    Redis -- "Subscription" --> WSC
    WSC -- "JSON Message" --> WS_Client
    WS_Client -- "Update State" --> Store
```

For details, see [WebSocket and Real-time Communication](#9.3).

Sources: [jesse/controllers/websocket_controller.py:1-20](), [jesse/services/web.py:68-70]()

## System Information and Monitoring

The API provides endpoints to monitor the health of the Jesse instance, including hardware utilization and worker activity. This is primarily handled by the `system_controller.py`.

### Monitoring Metrics
- **CPU/RAM:** logical core count and percentage usage via `psutil`.
- **Worker Status:** List of active subprocesses managed by the `process_manager`.
- **User Activity:** Historical counts of backtests, optimizations, and live sessions.

Sources: [jesse/controllers/system_controller.py:122-147](), [jesse/controllers/system_controller.py:150-187]()

---

