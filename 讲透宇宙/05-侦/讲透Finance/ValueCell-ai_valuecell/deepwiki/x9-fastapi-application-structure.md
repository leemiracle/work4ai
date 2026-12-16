<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page FastAPI Application Structure · fetched 2026-11-12 -->

# FastAPI Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/valuecell/core/agent/connect.py](python/valuecell/core/agent/connect.py)
- [python/valuecell/core/agent/tests/test_connect.py](python/valuecell/core/agent/tests/test_connect.py)
- [python/valuecell/server/api/app.py](python/valuecell/server/api/app.py)
- [python/valuecell/server/services/agent_stream_service.py](python/valuecell/server/services/agent_stream_service.py)

</details>



## Purpose and Scope

This document describes the FastAPI application factory and configuration in ValueCell's backend server. It covers the `create_app()` function, lifespan management, middleware setup, exception handling, and router organization. For details on streaming agent responses, see [Agent Streaming Service](#2.4.2). For database layer implementation, see [Database Models and Repositories](#2.4.3).

---

## Application Factory Pattern

The ValueCell server uses the **application factory pattern** to create and configure the FastAPI application instance. The `create_app()` function in [python/valuecell/server/api/app.py:90-160]() is the central entry point that orchestrates all application setup.

### Application Creation Flow

```mermaid
flowchart TD
    create_app["create_app()"]
    ensure_env["_ensure_system_env_and_load()"]
    get_settings["get_settings()"]
    lifespan["lifespan(app)"]
    fastapi["FastAPI(...)"]
    add_exc["_add_exception_handlers(app)"]
    add_mid["_add_middleware(app, settings)"]
    add_routes["_add_routes(app, settings)"]
    return_app["return app"]
    
    create_app --> ensure_env
    ensure_env --> get_settings
    get_settings --> lifespan
    lifespan --> fastapi
    fastapi --> add_exc
    add_exc --> add_mid
    add_mid --> add_routes
    add_routes --> return_app
    
    ensure_env -.->|"Loads .env from"| system_env["get_system_env_path()"]
    ensure_env -.->|"Copies if missing"| env_example[".env.example"]
```

**Sources:** [python/valuecell/server/api/app.py:90-160]()

### Environment Configuration

Before any application setup occurs, the `_ensure_system_env_and_load()` function ensures environment variables are available:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `get_system_env_path()` | Locate OS-specific system `.env` path |
| 2 | File existence check | Determine if system `.env` exists |
| 3 | Copy `.env.example` | If missing, copy from repository root |
| 4 | `load_dotenv()` | Load environment variables with `override=True` |
| 5 | Fallback parsing | Manual parsing if `dotenv` unavailable |

The system explicitly avoids creating or loading `.env` from the repository root, ensuring all configuration resides in the system-specific location (see [Environment Configuration](#4.1)).

**Sources:** [python/valuecell/server/api/app.py:40-88]()

---

## Lifespan Management

The `lifespan()` async context manager handles startup and shutdown logic using FastAPI's lifespan protocol. This approach ensures resources are properly initialized before serving requests and cleaned up on shutdown.

### Lifespan Execution Sequence

```mermaid
sequenceDiagram
    participant Uvicorn
    participant FastAPI
    participant lifespan
    participant init_database
    participant get_adapter_manager
    participant YFinance as "Yahoo Finance Adapter"
    participant AKShare as "AKShare Adapter"
    
    Uvicorn->>FastAPI: Start application
    FastAPI->>lifespan: Enter context
    
    rect rgb(245, 245, 245)
        Note over lifespan,AKShare: Startup Phase
        lifespan->>lifespan: Print startup message
        lifespan->>init_database: init_database(force=False)
        init_database-->>lifespan: success/failure
        lifespan->>lifespan: Print database status
        
        lifespan->>get_adapter_manager: get_adapter_manager()
        get_adapter_manager-->>lifespan: manager
        
        lifespan->>YFinance: manager.configure_yfinance()
        YFinance-->>lifespan: configured
        lifespan->>lifespan: Print "✓ Yahoo Finance"
        
        lifespan->>AKShare: manager.configure_akshare()
        AKShare-->>lifespan: configured
        lifespan->>lifespan: Print "✓ AKShare"
    end
    
    lifespan-->>FastAPI: yield
    FastAPI->>FastAPI: Serve requests...
    
    Uvicorn->>FastAPI: Shutdown signal
    FastAPI->>lifespan: Exit context
    
    rect rgb(245, 245, 245)
        Note over lifespan: Shutdown Phase
        lifespan->>lifespan: Print shutdown message
    end
    
    lifespan-->>FastAPI: Complete
```

**Sources:** [python/valuecell/server/api/app.py:96-141]()

### Startup Activities

The startup phase performs three critical initialization tasks:

1. **Database Initialization**
   - Calls `init_database(force=False)` from [python/valuecell/server/db/__init__.py]()
   - Creates tables if they don't exist
   - Prints success/failure status to console
   - See [Database Models and Repositories](#2.4.3) for schema details

2. **Yahoo Finance Adapter**
   - Configures free market data source
   - No API key required
   - Handles US stock data

3. **AKShare Adapter**
   - Configures optimized Chinese/Hong Kong market data
   - Free, no authentication required
   - Supports CN and HK equities

**Sources:** [python/valuecell/server/api/app.py:98-137]()

### Error Handling in Lifespan

Each initialization step is wrapped in individual `try-except` blocks, ensuring one failure doesn't prevent other components from initializing. Console output clearly indicates success (✓) or failure (✗) for each component.

**Sources:** [python/valuecell/server/api/app.py:104-136]()

---

## Middleware Configuration

The `_add_middleware()` function configures FastAPI middleware. Currently, only CORS middleware is active.

### CORS Middleware

```python
CORSMiddleware(
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `allow_origins` | `settings.CORS_ORIGINS` | Whitelist of allowed origins |
| `allow_credentials` | `True` | Enable cookie/auth header support |
| `allow_methods` | `["*"]` | Allow all HTTP methods |
| `allow_headers` | `["*"]` | Allow all request headers |

The CORS configuration enables the Tauri desktop frontend (running on `localhost:1420`) to communicate with the backend API server.

**Sources:** [python/valuecell/server/api/app.py:163-173]()

---

## Exception Handling

The `_add_exception_handlers()` function registers three global exception handlers that ensure consistent error responses across the API.

### Exception Handler Hierarchy

```mermaid
graph TB
    request["Incoming HTTP Request"]
    route["Route Handler Execution"]
    
    validation["RequestValidationError"]
    api_exc["APIException"]
    general["Exception"]
    
    val_handler["validation_exception_handler"]
    api_handler["api_exception_handler"]
    gen_handler["general_exception_handler"]
    
    response["ErrorResponse"]
    
    request --> route
    
    route -->|"Pydantic validation fails"| validation
    route -->|"Business logic error"| api_exc
    route -->|"Unexpected error"| general
    
    validation --> val_handler
    api_exc --> api_handler
    general --> gen_handler
    
    val_handler --> response
    api_handler --> response
    gen_handler --> response
    
    response --> client["HTTP Response to Client"]
```

**Sources:** [python/valuecell/server/api/app.py:177-181](), [python/valuecell/server/api/exceptions.py]()

### Exception Handler Mapping

| Exception Type | Handler Function | Use Case | Status Code |
|----------------|-----------------|----------|-------------|
| `RequestValidationError` | `validation_exception_handler` | Pydantic schema validation failures | 422 |
| `APIException` | `api_exception_handler` | Business logic errors (custom) | Variable |
| `Exception` | `general_exception_handler` | Uncaught exceptions | 500 |

The handlers ensure all errors return responses conforming to the `ErrorResponse` schema defined in [python/valuecell/server/api/schemas/base.py]().

**Sources:** [python/valuecell/server/api/app.py:177-181]()

---

## Router Organization

The `_add_routes()` function registers all API routers with a common prefix (`/api/v1`) and defines root endpoints.

### API Structure

```mermaid
graph TB
    root["/"]
    healthz["/api/v1/healthz"]
    
    subgraph "API Routers (prefix: /api/v1)"
        i18n["create_i18n_router()"]
        system["create_system_router()"]
        models["create_models_router()"]
        watchlist["create_watchlist_router()"]
        conversation["create_conversation_router()"]
        user_profile["create_user_profile_router()"]
        agent_stream["create_agent_stream_router()"]
        strategy_api["create_strategy_api_router()"]
        agent["create_agent_router()"]
        task["create_task_router()"]
        trading["create_trading_router()"]
    end
    
    app["FastAPI app"] --> root
    app --> healthz
    app --> i18n
    app --> system
    app --> models
    app --> watchlist
    app --> conversation
    app --> user_profile
    app --> agent_stream
    app --> strategy_api
    app --> agent
    app --> task
    app --> trading
```

**Sources:** [python/valuecell/server/api/app.py:187-243]()

### Root Endpoints

Two endpoints are defined directly in `_add_routes()`:

1. **`GET /`**
   - Returns `AppInfoData` with application name, version, and environment
   - Response model: `SuccessResponse[AppInfoData]`
   - Welcome message: "Welcome to ValueCell Server API"

2. **`GET /api/v1/healthz`**
   - Simple health check endpoint
   - Returns: `SuccessResponse` with message "Welcome to ValueCell!"

**Sources:** [python/valuecell/server/api/app.py:191-204]()

### Router Registry

The following table maps router factory functions to their purposes:

| Factory Function | Import Path | Purpose | Registration Order |
|-----------------|-------------|---------|-------------------|
| `create_i18n_router()` | `.routers.i18n` | Internationalization services | 1 |
| `create_system_router()` | `.routers.system` | System configuration endpoints | 2 |
| `create_models_router()` | `.routers.models` | LLM model configuration | 3 |
| `create_watchlist_router()` | `.routers.watchlist` | Watchlist management | 4 |
| `create_conversation_router()` | `.routers.conversation` | Conversation history | 5 |
| `create_user_profile_router()` | `.routers.user_profile` | User profile CRUD | 6 |
| `create_agent_stream_router()` | `.routers.agent_stream` | SSE streaming for agents | 7 |
| `create_strategy_api_router()` | `.routers.strategy_api` | Strategy trading endpoints | 8 |
| `create_agent_router()` | `.routers.agent` | Agent discovery/management | 9 |
| `create_task_router()` | `.routers.task` | Background task control | 10 |
| `create_trading_router()` | `.routers.trading` | Direct trading operations | 11 (optional) |

All routers are registered with the prefix `API_PREFIX = "/api/v1"`.

**Sources:** [python/valuecell/server/api/app.py:184-243]()

### Trading Router Exception Handling

The trading router registration is wrapped in a try-except block because it has optional dependencies. If import fails, the server continues without trading endpoints:

```python
try:
    from .routers.trading import create_trading_router
    app.include_router(create_trading_router(), prefix=API_PREFIX)
except Exception as e:
    print(f"Skip trading router because of import error: {e}")
```

**Sources:** [python/valuecell/server/api/app.py:237-242]()

---

## FastAPI Configuration

The `FastAPI` instance is created with the following configuration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `title` | "ValueCell Server API" | OpenAPI documentation title |
| `description` | "A community-driven, multi-agent platform for financial applications" | API description |
| `version` | `settings.APP_VERSION` | Version string from settings |
| `lifespan` | `lifespan` | Async context manager for startup/shutdown |
| `docs_url` | `"/docs"` or `None` | Swagger UI path (debug mode only) |
| `redoc_url` | `"/redoc"` or `None` | ReDoc path (debug mode only) |

The `docs_url` and `redoc_url` are conditionally enabled based on `settings.API_DEBUG`, preventing documentation exposure in production.

**Sources:** [python/valuecell/server/api/app.py:142-149]()

---

## Application Entry Point

The FastAPI application is instantiated at module level for Uvicorn:

```python
# For uvicorn
app = create_app()
```

This allows Uvicorn to import and run the application using:
```bash
uvicorn valuecell.server.api.app:app
```

The main entry point in [python/valuecell/server/main.py:1-25]() also uses `create_app()` when running via the `main()` function.

**Sources:** [python/valuecell/server/api/app.py:245-247](), [python/valuecell/server/main.py:1-25]()

---

## Schema Organization

API schemas are centralized in [python/valuecell/server/api/schemas/__init__.py:1-121](). The module exports all schema classes grouped by domain:

| Schema Category | Key Classes | Purpose |
|----------------|-------------|---------|
| Base | `BaseResponse`, `SuccessResponse`, `ErrorResponse`, `StatusCode` | Standard response wrappers |
| Application | `AppInfoData`, `HealthCheckData` | Application metadata |
| I18n | `I18nConfigData`, `SupportedLanguage`, `TranslationRequest`, etc. | Internationalization |
| Conversation | `ConversationListData`, `ConversationListItem` | Chat history |
| Watchlist | `WatchlistData`, `AssetInfoData`, `AssetPriceData` | Asset tracking |
| User Profile | `UserProfileData`, `CreateUserProfileRequest` | User management |
| Task | `TaskCancelData` | Background task control |
| Model | `LLMModelConfigData` | LLM configuration |

All response models inherit from `BaseResponse`, ensuring consistent structure across endpoints. See the base schema implementation for the response wrapper pattern.

**Sources:** [python/valuecell/server/api/schemas/__init__.py:1-121]()

---

## Database Integration

The application integrates with the database layer through the `get_db()` dependency and repository pattern. Key integration points:

1. **Startup**: `init_database(force=False)` creates tables during lifespan
2. **Runtime**: Routers use `get_db()` to obtain SQLAlchemy sessions
3. **Models**: All models inherit from `Base` defined in [python/valuecell/server/db/models/base.py]()
4. **Repositories**: Encapsulate data access logic (e.g., `StrategyRepository`, `WatchlistRepository`)

The database package exports core components:

```python
from .connection import DatabaseManager, get_database_manager, get_db
from .init_db import DatabaseInitializer, init_database
from .models import Agent, Asset, Base
```

**Sources:** [python/valuecell/server/db/__init__.py:1-24](), [python/valuecell/server/db/models/__init__.py:1-39]()

---

## Settings Management

Application configuration is managed through the `get_settings()` function, which returns a singleton settings instance. Key settings used in application setup:

| Setting | Usage | Default |
|---------|-------|---------|
| `APP_NAME` | Application title in responses | "ValueCell" |
| `APP_VERSION` | OpenAPI version string | From `pyproject.toml` |
| `APP_ENVIRONMENT` | Environment identifier | "development" |
| `API_HOST` | Server bind address | "127.0.0.1" |
| `API_PORT` | Server port | 8000 |
| `API_DEBUG` | Enable debug features | `False` |
| `CORS_ORIGINS` | Allowed CORS origins | `["*"]` |

Settings are loaded from the system `.env` file during application creation.

**Sources:** [python/valuecell/server/api/app.py:94](), [python/valuecell/server/config/settings.py]()

---

## Summary

The FastAPI application structure follows these principles:

1. **Factory pattern**: `create_app()` provides clean application instantiation
2. **Lifespan management**: Async context manager handles startup/shutdown
3. **Modular routers**: Each domain has a dedicated router factory
4. **Consistent errors**: Global exception handlers ensure uniform error responses
5. **Configuration-driven**: Settings control debug features, CORS, and server binding
6. **Environment isolation**: System `.env` separation prevents repository pollution

The application serves as the HTTP layer for the ValueCell platform, exposing agent orchestration, strategy trading, and market data functionality through a RESTful API with SSE streaming support.

---

