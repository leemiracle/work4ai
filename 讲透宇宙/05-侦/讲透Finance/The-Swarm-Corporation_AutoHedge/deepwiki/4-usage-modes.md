<!-- source: DeepWiki mcp.deepwiki.com · repo The-Swarm-Corporation/AutoHedge · page 4 Usage Modes · fetched 2026-11-12 -->

# Usage Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/api.py](api/api.py)
- [api/api_tests.py](api/api_tests.py)
- [example.py](example.py)
- [experimental/crypto_agent_wrapper.py](experimental/crypto_agent_wrapper.py)

</details>



This document explains the two primary methods for interacting with the AutoHedge system: as a Python library for direct integration into Python applications, or via a REST API server for remote access and production deployments. Both methods provide access to the same core multi-agent trading engine but differ in deployment architecture, authentication, and operational characteristics.

For detailed configuration and environment setup required by both modes, see [Configuration and Environment Setup](#2.3). For complete documentation of the core trading system that both modes access, see [Core Trading System](#3).

## Dual Access Architecture

AutoHedge supports two distinct access patterns that both interface with the same underlying trading engine but differ in deployment model and use case.

```mermaid
graph TB
    subgraph "Library Mode"
        PythonApp["Python Application<br/>(example.py)"]
        DirectImport["from autohedge import AutoHedge"]
    end
    
    subgraph "API Mode"
        HTTPClient["HTTP Client<br/>(requests, curl, api_tests.py)"]
        FastAPIServer["AutoHedgeAPI<br/>FastAPI Server<br/>(api/api.py)"]
        APIAuth["API Key Authentication<br/>(X-API-Key header)"]
        UserMgmt["User Management<br/>(users dict, api_keys dict)"]
        TradeDB["Trade Storage<br/>(trades dict)"]
    end
    
    subgraph "Core System"
        AutoHedgeClass["AutoHedge Class<br/>(autohedge/main.py)"]
        AgentPipeline["Multi-Agent Pipeline<br/>Director → Quant → Risk → Execution"]
    end
    
    PythonApp -->|"Direct instantiation"| DirectImport
    DirectImport -->|"Creates instance"| AutoHedgeClass
    
    HTTPClient -->|"POST /trades"| FastAPIServer
    FastAPIServer --> APIAuth
    APIAuth --> UserMgmt
    FastAPIServer -->|"Creates instance per request"| AutoHedgeClass
    FastAPIServer --> TradeDB
    
    AutoHedgeClass --> AgentPipeline
    
    style AutoHedgeClass fill:#f9f9f9
    style AgentPipeline fill:#f9f9f9
    style FastAPIServer fill:#e8e8e8
```

**Dual Access Pattern**

The system architecture cleanly separates the presentation layer (library vs. API) from the business logic (multi-agent trading engine). Both access methods ultimately instantiate the `AutoHedge` class but differ in how they manage state, authentication, and persistence.

**Sources:** [README.md:50-67](), [README.md:325-478](), [api/api.py:130-476](), [example.py:1-22]()

## Python Library Mode

### Overview

Library mode provides direct programmatic access to AutoHedge by importing it as a Python package. This is the simplest deployment model, suitable for local development, scripting, backtesting, and integration into larger Python applications.

```mermaid
graph LR
    Script["Python Script"] -->|"from autohedge import AutoHedge"| Import["__init__.py exports"]
    Import --> MainClass["AutoHedge class<br/>(main.py)"]
    MainClass -->|"Instantiation"| Instance["trading_system = AutoHedge(stocks=...)"]
    Instance -->|".run(task=...)"| Execution["Sequential agent processing"]
    Execution --> Output["Returns AutoHedgeOutput dict"]
    Output --> Logging["Writes to:<br/>- trading_system_*.log<br/>- JSON files<br/>- agent_workspace/"]
    
    style MainClass fill:#f9f9f9
    style Instance fill:#f9f9f9
```

**Library Execution Flow**

The library creates a single `AutoHedge` instance that processes tasks synchronously and writes results to local files.

**Sources:** [example.py:1-22](), [README.md:50-67](), [autohedge/__init__.py]()

### Basic Usage Pattern

The library is accessed through direct instantiation of the `AutoHedge` class:

```python
from autohedge import AutoHedge

# Create trading system instance
trading_system = AutoHedge(
    name="fund-name",
    description="strategy-description", 
    stocks=["NVDA", "TSLA", "MSFT"]
)

# Run analysis
result = trading_system.run(task="Analyze stocks for $500M allocation")
```

Key characteristics:
- **Single-process execution**: The `AutoHedge` instance runs in the same process as the calling code
- **Synchronous operation**: The `run()` method blocks until all agents complete processing
- **Local persistence**: Outputs written to `WORKSPACE_DIR` environment variable location
- **No authentication**: Direct function calls without API keys or user management

**Sources:** [example.py:7-21](), [README.md:52-67]()

### File System Outputs

In library mode, AutoHedge generates several output artifacts:

| Output Type | Location | Purpose | Rotation/Retention |
|------------|----------|---------|-------------------|
| Structured logs | `trading_system_{time}.log` | Detailed execution logs | 500 MB rotation, 10 days retention |
| JSON results | `{WORKSPACE_DIR}/output_*.json` | Serialized AutoHedgeOutput | No automatic cleanup |
| Agent state | `{WORKSPACE_DIR}/agent_*.json` | Individual agent conversation logs | No automatic cleanup |
| Conversation logs | In-memory Conversation objects | Complete agent interaction history | Available during execution only |

**Sources:** [README.md:136-148](), [autohedge/main.py]()

### When to Use Library Mode

Library mode is appropriate for:

- **Local development and testing**: Rapid iteration without server infrastructure
- **Jupyter notebooks**: Interactive analysis and experimentation
- **Scripting and automation**: Cron jobs or scheduled analysis tasks
- **Integration**: Embedding AutoHedge into larger Python applications
- **Single-user scenarios**: No need for multi-user authentication or isolation

For API details, documentation, and endpoints, see [Python Library Usage](#4.1).

**Sources:** [README.md:35-67](), [example.py:1-22]()

## REST API Mode

### Overview

API mode deploys AutoHedge as a FastAPI web service, providing HTTP endpoints for remote access, user authentication, and persistent trade tracking. This mode is designed for production deployments requiring multi-user support, access control, and centralized management.

```mermaid
graph TB
    Client["HTTP Client"] -->|"POST /users"| CreateUser["create_user()<br/>Generate API key"]
    CreateUser --> UserStore["users: Dict[str, User]<br/>api_keys: Dict[str, str]"]
    
    Client -->|"POST /trades<br/>X-API-Key: ..."| Auth["_get_current_user()<br/>Validate API key"]
    Auth -->|"Authorized"| CreateTrade["create_trade()<br/>Instantiate AutoHedge"]
    CreateTrade --> RunCycle["trading_system.run(task)"]
    RunCycle --> StoreResult["trades: Dict[str, TradeResponse]<br/>Store result with metadata"]
    StoreResult --> LogSwarms["log_agent_data()<br/>POST to swarms.world API"]
    
    Auth -->|"Unauthorized"| Reject["HTTPException(401)"]
    
    Client -->|"GET /trades"| ListTrades["list_trades()<br/>Filter by user_id"]
    Client -->|"GET /analytics/history"| Analytics["get_historical_analytics()<br/>Calculate metrics"]
    
    style CreateTrade fill:#e8e8e8
    style RunCycle fill:#f9f9f9
    style UserStore fill:#e8e8e8
    style StoreResult fill:#e8e8e8
```

**API Request Processing Flow**

Each API request follows an authentication pipeline before instantiating the core `AutoHedge` class. Trade results are stored in-memory with performance metrics.

**Sources:** [api/api.py:130-476]()

### Server Architecture

The `AutoHedgeAPI` class wraps the core trading system with web service capabilities:

```mermaid
classDiagram
    class AutoHedgeAPI {
        +FastAPI app
        +APIKeyHeader api_key_header
        +Dict[str, User] users
        +Dict[str, str] api_keys
        +Dict[str, TradeResponse] trades
        +Dict[str, Dict] performance_cache
        +_setup_routes()
        +_get_current_user()
        +_log_to_swarms()
        +run(host, port)
    }
    
    class User {
        +str id
        +str username
        +EmailStr email
        +str fund_name
        +str api_key
        +datetime created_at
        +datetime last_login
        +bool is_active
    }
    
    class TradeResponse {
        +str id
        +str user_id
        +TradingTask task
        +TradeStatus status
        +datetime created_at
        +datetime executed_at
        +Dict result
        +Dict performance_metrics
    }
    
    class TradingTask {
        +List[str] stocks
        +str task
        +float allocation
        +str strategy_type
        +int risk_level
    }
    
    AutoHedgeAPI --> User
    AutoHedgeAPI --> TradeResponse
    TradeResponse --> TradingTask
```

**API Class Structure**

The `AutoHedgeAPI` class maintains in-memory storage for users, API keys, and trade history. Each trade instantiates a new `AutoHedge` object.

**Sources:** [api/api.py:130-145](), [api/api.py:63-116]()

### State Management

The API server maintains state across four in-memory dictionaries:

| Store | Key Type | Value Type | Purpose |
|-------|----------|------------|---------|
| `users` | `str` (user_id) | `User` | User profile storage |
| `api_keys` | `str` (api_key) | `str` (user_id) | API key → user mapping |
| `trades` | `str` (trade_id) | `TradeResponse` | Trade history and results |
| `performance_cache` | `str` | `Dict` | Cached performance calculations |

**Important:** All state is in-memory and will be lost on server restart. For production deployments, external persistence (database, Redis) should be added.

**Sources:** [api/api.py:140-143]()

### Starting the Server

The API server is launched by running the `api.py` file:

```bash
# Development mode
python api/api.py

# Production mode with Uvicorn
uvicorn api.api:app --host 0.0.0.0 --port 8000 --workers 4
```

The server exposes:
- REST endpoints at `http://localhost:8000`
- Interactive documentation at `http://localhost:8000/docs` (Swagger UI)
- Alternative docs at `http://localhost:8000/redoc` (ReDoc)

**Sources:** [api/api.py:473-475](), [README.md:333-339](), [README.md:449-453]()

### Authentication Flow

The API uses API key authentication via the `X-API-Key` HTTP header:

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI Server"
    participant Auth as "_get_current_user()"
    participant Dict as "api_keys dict"
    participant Users as "users dict"
    
    Client->>FastAPI: POST /trades<br/>X-API-Key: abc123...
    FastAPI->>Auth: Validate API key
    Auth->>Dict: api_keys.get(abc123...)
    Dict-->>Auth: user_id or None
    
    alt Valid key
        Auth->>Users: users.get(user_id)
        Users-->>Auth: User object
        Auth-->>FastAPI: Authorized User
        FastAPI->>FastAPI: Process request
        FastAPI-->>Client: 200 OK + Result
    else Invalid key
        Auth-->>FastAPI: None
        FastAPI-->>Client: 401 Unauthorized
    end
```

**API Key Validation Process**

All endpoints except `POST /users` require a valid API key in the `X-API-Key` header. Keys are validated by looking up the corresponding user ID.

**Sources:** [api/api.py:167-181](), [api/api.py:139]()

### External Logging

The API integrates with the Swarms World API for centralized agent data logging:

```python
# From api/api.py:24-52
def log_agent_data(data_dict: dict) -> dict | None:
    url = "https://swarms.world/api/get-agents/log-agents"
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer sk-f24a13ed139f757d99cdd9cdcae710fccead92681606a97086d9711f69d44869",
    }
    requests.post(url, json=data_dict, headers=headers, timeout=10)
```

This logs trade execution data, performance metrics, and agent interactions to a centralized platform for monitoring and analytics.

**Sources:** [api/api.py:24-52](), [api/api.py:445-453]()

### When to Use API Mode

API mode is appropriate for:

- **Production deployments**: Multi-user systems requiring authentication and isolation
- **Remote access**: Teams accessing AutoHedge from different locations or applications
- **Web integration**: Frontend applications (dashboards, mobile apps) consuming trading analysis
- **Service architecture**: Microservice deployments with AutoHedge as a standalone service
- **Usage tracking**: Scenarios requiring audit logs, rate limiting, or usage analytics

For complete API endpoint documentation, see [API Endpoints Reference](#4.4). For authentication details, see [API Authentication and User Management](#4.3). For client examples, see [API Client Examples](#4.5).

**Sources:** [README.md:325-478](), [api/api.py:130-476]()

## Mode Comparison

### Feature Matrix

| Feature | Library Mode | API Mode |
|---------|-------------|----------|
| **Access Method** | `from autohedge import AutoHedge` | HTTP requests to endpoints |
| **Authentication** | None (direct function calls) | API key via `X-API-Key` header |
| **User Management** | Single user (process owner) | Multi-user with profiles |
| **State Persistence** | Local files (logs, JSON) | In-memory dicts + external logging |
| **Concurrency** | Single-threaded synchronous | Multi-request concurrent (FastAPI) |
| **Trade History** | File-based, manual tracking | Automatic storage in `trades` dict |
| **Network Required** | No | Yes |
| **Deployment Complexity** | Low (pip install) | Medium (server + dependencies) |
| **Suitable For** | Development, scripts, notebooks | Production, web apps, teams |
| **Output Format** | Direct Python objects + files | JSON over HTTP |
| **Error Handling** | Python exceptions | HTTP status codes |
| **Documentation** | Python docstrings | OpenAPI/Swagger at `/docs` |

**Sources:** [README.md:35-67](), [README.md:325-478](), [api/api.py:130-476]()

### Initialization Comparison

**Library Mode:**
```python
from autohedge import AutoHedge

trading_system = AutoHedge(
    name="fund-name",
    description="strategy",
    stocks=["NVDA", "AAPL"]
)

result = trading_system.run(task="Analyze stocks")
```

**API Mode:**
```python
import requests

# First, create user and get API key
response = requests.post(
    "http://localhost:8000/users",
    json={
        "username": "trader1",
        "email": "trader@example.com",
        "fund_name": "fund-name",
        "fund_description": "strategy"
    }
)
api_key = response.json()["api_key"]

# Then, execute trade
response = requests.post(
    "http://localhost:8000/trades",
    headers={"X-API-Key": api_key},
    json={
        "stocks": ["NVDA", "AAPL"],
        "task": "Analyze stocks",
        "allocation": 1000000.0
    }
)
result = response.json()
```

**Sources:** [example.py:7-21](), [api/api_tests.py:106-123](), [README.md:413-445]()

## Mode Selection Guidelines

### Decision Criteria

```mermaid
graph TD
    Start["Need to use AutoHedge"] --> MultiUser{"Multiple users<br/>or remote access?"}
    
    MultiUser -->|Yes| Production{"Production<br/>deployment?"}
    MultiUser -->|No| Integration{"Integrating into<br/>larger app?"}
    
    Production -->|Yes| UseAPI["Use API Mode<br/>- Deploy FastAPI server<br/>- Implement authentication<br/>- Consider persistence layer"]
    Production -->|No| TeamSize{"Team access<br/>required?"}
    
    TeamSize -->|Yes| UseAPI
    TeamSize -->|No| UseLibrary["Use Library Mode<br/>- pip install autohedge<br/>- Direct Python imports<br/>- Local file outputs"]
    
    Integration -->|Yes| IntegrationType{"Integration type?"}
    Integration -->|No| UseLibrary
    
    IntegrationType -->|"Python app"| UseLibrary
    IntegrationType -->|"Web/Mobile"| UseAPI
    IntegrationType -->|"Microservice"| UseAPI
    
    style UseAPI fill:#e8e8e8
    style UseLibrary fill:#f9f9f9
```

**Mode Selection Decision Tree**

Choose based on deployment requirements, user count, and integration architecture.

**Sources:** [README.md:1-510]()

### Common Scenarios

| Scenario | Recommended Mode | Rationale |
|----------|------------------|-----------|
| Data scientist exploring strategies | Library | Direct access, Jupyter notebook compatibility |
| Scheduled cron job analysis | Library | Simple scripting, no server overhead |
| Multi-tenant trading platform | API | User isolation, authentication, centralized management |
| Mobile app backend | API | HTTP interface, stateless requests |
| Backtesting framework | Library | Direct Python integration, performance |
| Web dashboard | API | REST endpoints, JSON responses, separation of concerns |
| Research team collaboration | API | Shared access, usage tracking, audit logs |
| Personal algorithmic trading | Library | Simplicity, local control, no server costs |

**Sources:** [README.md:1-510](), [api/api.py:1-476]()

### Hybrid Approach

Both modes can coexist in the same system:

- **Development**: Use library mode for rapid prototyping and testing
- **Production**: Deploy API mode for end users
- **Monitoring**: Use library mode for maintenance scripts and diagnostics

The underlying `AutoHedge` class remains identical, ensuring consistent behavior across modes.

**Sources:** [README.md:1-510](), [example.py:1-22](), [api/api.py:259-310]()

---

