<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · page 7 REST API Reference · fetched 2026-11-12 -->

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.rst](docs/api.rst)
- [frontend/app/public/assets/images/protocols/monerium.svg](frontend/app/public/assets/images/protocols/monerium.svg)
- [rotkehlchen/api/rest.py](rotkehlchen/api/rest.py)
- [rotkehlchen/api/server.py](rotkehlchen/api/server.py)
- [rotkehlchen/api/services/history.py](rotkehlchen/api/services/history.py)
- [rotkehlchen/api/services/integrations.py](rotkehlchen/api/services/integrations.py)
- [rotkehlchen/api/v1/fields.py](rotkehlchen/api/v1/fields.py)
- [rotkehlchen/api/v1/resources.py](rotkehlchen/api/v1/resources.py)
- [rotkehlchen/api/v1/schemas.py](rotkehlchen/api/v1/schemas.py)
- [rotkehlchen/chain/ethereum/modules/monerium/__init__.py](rotkehlchen/chain/ethereum/modules/monerium/__init__.py)
- [rotkehlchen/chain/ethereum/modules/monerium/constants.py](rotkehlchen/chain/ethereum/modules/monerium/constants.py)
- [rotkehlchen/chain/ethereum/modules/monerium/decoder.py](rotkehlchen/chain/ethereum/modules/monerium/decoder.py)
- [rotkehlchen/chain/evm/decoding/monerium/__init__.py](rotkehlchen/chain/evm/decoding/monerium/__init__.py)
- [rotkehlchen/chain/evm/decoding/monerium/constants.py](rotkehlchen/chain/evm/decoding/monerium/constants.py)
- [rotkehlchen/chain/evm/decoding/monerium/decoder.py](rotkehlchen/chain/evm/decoding/monerium/decoder.py)
- [rotkehlchen/chain/gnosis/modules/monerium/__init__.py](rotkehlchen/chain/gnosis/modules/monerium/__init__.py)
- [rotkehlchen/chain/gnosis/modules/monerium/decoder.py](rotkehlchen/chain/gnosis/modules/monerium/decoder.py)
- [rotkehlchen/chain/manager.py](rotkehlchen/chain/manager.py)
- [rotkehlchen/chain/polygon_pos/modules/monerium/__init__.py](rotkehlchen/chain/polygon_pos/modules/monerium/__init__.py)
- [rotkehlchen/chain/polygon_pos/modules/monerium/decoder.py](rotkehlchen/chain/polygon_pos/modules/monerium/decoder.py)
- [rotkehlchen/db/dbhandler.py](rotkehlchen/db/dbhandler.py)
- [rotkehlchen/db/filtering.py](rotkehlchen/db/filtering.py)
- [rotkehlchen/db/history_events.py](rotkehlchen/db/history_events.py)
- [rotkehlchen/db/minimized_schema.py](rotkehlchen/db/minimized_schema.py)
- [rotkehlchen/db/schema.py](rotkehlchen/db/schema.py)
- [rotkehlchen/db/settings.py](rotkehlchen/db/settings.py)
- [rotkehlchen/db/upgrade_manager.py](rotkehlchen/db/upgrade_manager.py)
- [rotkehlchen/db/upgrades/v52_v53.py](rotkehlchen/db/upgrades/v52_v53.py)
- [rotkehlchen/externalapis/monerium.py](rotkehlchen/externalapis/monerium.py)
- [rotkehlchen/rotkehlchen.py](rotkehlchen/rotkehlchen.py)
- [rotkehlchen/serialization/serialize.py](rotkehlchen/serialization/serialize.py)
- [rotkehlchen/tests/api/test_ethereum_transactions.py](rotkehlchen/tests/api/test_ethereum_transactions.py)
- [rotkehlchen/tests/api/test_external_services.py](rotkehlchen/tests/api/test_external_services.py)
- [rotkehlchen/tests/api/test_history_base_entry.py](rotkehlchen/tests/api/test_history_base_entry.py)
- [rotkehlchen/tests/api/test_query_online_events.py](rotkehlchen/tests/api/test_query_online_events.py)
- [rotkehlchen/tests/api/test_settings.py](rotkehlchen/tests/api/test_settings.py)
- [rotkehlchen/tests/data/pnl_debug.json](rotkehlchen/tests/data/pnl_debug.json)
- [rotkehlchen/tests/db/test_db.py](rotkehlchen/tests/db/test_db.py)
- [rotkehlchen/tests/db/test_db_upgrades.py](rotkehlchen/tests/db/test_db_upgrades.py)
- [rotkehlchen/tests/db/test_history_events.py](rotkehlchen/tests/db/test_history_events.py)
- [rotkehlchen/tests/external_apis/test_monerium.py](rotkehlchen/tests/external_apis/test_monerium.py)
- [rotkehlchen/tests/unit/decoders/test_monerium.py](rotkehlchen/tests/unit/decoders/test_monerium.py)
- [rotkehlchen/types.py](rotkehlchen/types.py)

</details>



This document provides a high-level overview of rotki's REST API, describing its architectural components, request/response conventions, authentication mechanisms, asynchronous query handling, request validation, error handling, and endpoint organization patterns. Detailed documentation of individual endpoint groups is delegated to dedicated child pages:

- [User Management Endpoints](#7.1) — User creation, login, logout, password changes, and session management.
- [Asset and Price Endpoints](#7.2) — Asset querying, ignored assets management, and price retrieval.
- [Exchange and Blockchain Endpoints](#7.3) — Exchange connections, balance queries, and blockchain account management.
- [History and Reporting Endpoints](#7.4) — History events, transaction queries, and PnL report generation.

This page is intended to serve developers and integrators by clarifying the API design and its relationship to backend services.

---

## API Architecture

rotki exposes its backend API as a Flask web application organized through a versioned blueprint structure. The current API version prefix is `/api/1/`.

The API handles synchronous and asynchronous requests, validates input with marshmallow schemas, enforces authentication via session cookies linked to an encrypted user database, and dispatches requests to resource classes implementing specific endpoint logic.

### REST API Layer Architecture

```mermaid
graph TB
    Client["HTTP Client<br/>(Frontend/CLI)"]
    
    subgraph "Flask Server"
        WSGIServer["gevent.pywsgi.WSGIServer<br/>rotkehlchen/api/server.py:294-299"]
        FlaskApp["Flask Application<br/>rotkehlchen/api/server.py:230-250"]
        Blueprint["Blueprint v1<br/>rotkehlchen/api/v1/resources.py:476-480"]
        
        subgraph "Middleware"
            CORS["flask_cors.CORS<br/>rotkehlchen/api/server.py:236-237"]
            ErrorHandler["@parser.error_handler<br/>rotkehlchen/api/v1/parser.py:32-57"]
            AfterRequest["@app.after_request<br/>rotkehlchen/api/server.py:252-268"]
        end
    end
    
    subgraph "Request Processing"
        Parser["webargs.flaskparser.parser<br/>rotkehlchen/api/v1/resources.py:308-325"]
        Schemas["Marshmallow Schemas<br/>rotkehlchen/api/v1/schemas.py"]
        Decorators["@require_loggedin_user<br/>@async_api_call<br/>rotkehlchen/api/v1/resources.py:420-435"]
    end
    
    subgraph "API Handler"
        RestAPI["RestAPI<br/>rotkehlchen/api/rest.py:432-446"]
        TaskManager["Task Management<br/>task_id tracking<br/>greenlets"]
        Rotkehlchen["Rotkehlchen Core<br/>rotkehlchen/rotkehlchen.py:144"]
    end
    
    Client -->|"HTTP Request"| WSGIServer
    WSGIServer --> FlaskApp
    FlaskApp --> CORS
    FlaskApp --> Blueprint
    Blueprint -->|"route to resource"| Parser
    Parser --> Schemas
    Schemas --> Decorators
    Decorators -->|"authenticated"| RestAPI
    RestAPI -->|"sync or async"| TaskManager
    TaskManager --> Rotkehlchen
    
    RestAPI -->|"response"| AfterRequest
    AfterRequest -->|"JSON"| Client
    
    ErrorHandler -.->|"on validation error"| Client
```

Sources: [rotkehlchen/api/server.py:1-400](), [rotkehlchen/api/rest.py:1-100](), [rotkehlchen/api/v1/resources.py:1-500]()

---

## Request and Response Format

### Standard Response Wrapper

All API responses are wrapped in a JSON envelope with two fields: `result` containing the successful data or `null`, and `message` with error or informational messages.

**Success Example:**
```json
{
    "result": <actual_data>,
    "message": ""
}
```

**Error Example:**
```json
{
    "result": null,
    "message": "Error description"
}
```

This standardization is implemented with functions `_wrap_in_ok_result()` and `wrap_in_fail_result()` in [rotkehlchen/api/rest.py:328-344]().

### HTTP Status Codes Summary

| Status Code | Use Case | Implementation Reference |
|-------------|----------|--------------------------|
| 200 OK | Request successful | `api_response()` with `HTTPStatus.OK` |
| 400 Bad Request | Validation or input errors | `wrap_in_fail_result()` response |
| 401 Unauthorized | Not authenticated | `@require_loggedin_user` decorator |
| 403 Forbidden | Missing premium or insufficient permissions | `@require_premium_user` decorator |
| 404 Not Found | Missing resource | HTTP 404 response |
| 409 Conflict | Resource conflict detected | HTTP 409 response |
| 500 Internal Server Error | Server error or DB upgrade failure | HTTP 500 response |
| 542 (Custom) | Database internal error | Constant `HTTP_STATUS_INTERNAL_DB_ERROR` |

Sources: [rotkehlchen/api/rest.py:328-377](), [rotkehlchen/constants/misc.py:57]()

---

## Authentication and Session Management

### User Login Flow

rotki uses a session-based authentication system where the user database, encrypted via SQLCipher with the user's password, serves as proof of authentication.

Clients submit their username and password via the login endpoint. The backend attempts to unlock the user's database. Success signals authentication and session creation; failures return `401 Unauthorized`.

#### User Authentication Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant API as RestAPI
    participant Data as DataHandler
    participant DB as DBHandler (SQLCipher)
    
    C->>API: POST /api/1/users/{username}<br/>{password, sync_approval}
    API->>Data: unlock(username, password)
    Data->>DB: DBHandler(user_data_dir, password)
    DB->>DB: _connect()<br/>unlock_database()
    
    alt Password Correct
        DB-->>Data: Connection established
        Data-->>API: user_directory
        API->>API: user_is_logged_in = True
        API-->>C: 200 OK<br/>{exchanges, settings}
    else Password Wrong
        DB-->>Data: AuthenticationError
        Data-->>API: AuthenticationError
        API-->>C: 401 Unauthorized<br/>{message: "Wrong password"}
    end
```

Sources: [rotkehlchen/api/v1/resources.py:420-435](), [rotkehlchen/data_handler.py:1-100](), [rotkehlchen/db/dbhandler.py:458-495]()

### Session Protection Decorator

The `@require_loggedin_user` decorator guards endpoints that need authentication, returning 401 if no user is logged in.

```python
# rotkehlchen/api/v1/resources.py:420-435
def require_loggedin_user() -> Callable:
    def _require_loggedin_user(f: Callable) -> Callable:
        @wraps(f)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            view_class = args[0]
            rest_api = view_class.rest_api
            if rest_api.rotkehlchen.user_is_logged_in is False:
                result_dict = wrap_in_fail_result('No user is currently logged in')
                return api_response(result_dict, status_code=HTTPStatus.UNAUTHORIZED)
            return f(*args, **kwargs)
        return wrapper
    return _require_loggedin_user
```

Only user creation, login, and public info endpoints omit this decorator.

Sources: [rotkehlchen/api/v1/resources.py:420-435]()

---

## Asynchronous Query Pattern

To accommodate time-consuming queries and avoid HTTP timeouts, rotki supports asynchronous API requests. Clients initiate queries with `"async_query": true` to receive a task ID immediately and poll for results later.

### Async Query Handling

- The `@async_api_call` decorator checks for `async_query` in request data.
- If present, a new greenlet task runs the query asynchronously.
- The API immediately returns: `{"result": {"task_id": numeric_id}, "message": ""}`
- Clients query `/api/1/tasks/{task_id}` to check status and retrieve results.

#### Async Query Processing Diagram

```mermaid
graph LR
    subgraph "Client Side"
        Request["POST /api/1/history<br/>{async_query: true}"]
        Poll["GET /api/1/tasks/{task_id}"]
        Result["Result Available"]
    end
    
    subgraph "API Layer"
        AsyncDecorator["@async_api_call()<br/>rest.py:380-405"]
        QueryAsync["_query_async()<br/>rest.py:498-509"]
        NewTaskId["_new_task_id()<br/>rest.py:448-452"]
    end
    
    subgraph "Task Execution"
        Greenlet["gevent.spawn()<br/>_do_query_async"]
        TaskResults["task_results[task_id]<br/>rest.py:445"]
        Endpoint["Actual endpoint logic"]
    end
    
    Request --> AsyncDecorator
    AsyncDecorator --> QueryAsync
    QueryAsync --> NewTaskId
    QueryAsync --> Greenlet
    Greenlet --> Endpoint
    Endpoint -->|"on completion"| TaskResults
    
    Poll -->|"GET /tasks/{id}"| TaskResults
    TaskResults -->|"status: completed"| Result
    TaskResults -.->|"status: pending"| Poll
```

Key components:

- Task ID generation uses a thread-safe counter protected by a semaphore.
- Task results are stored in-memory keyed by task ID.
- Polling provides the client with either `"status": "pending"` or `"status": "completed"` and results.
- Exceptions in tasks are caught and converted to error results.

### WebSocket Progress Updates

For more responsive clients, progress updates can be sent over WebSockets during task execution to inform ongoing task status interactively.

Sources: [rotkehlchen/api/rest.py:380-509](), [rotkehlchen/api/rest.py:544-597]()

---

## Endpoint Organization

API endpoints are implemented as resource classes subclassing `BaseMethodView`. They are registered on the Flask blueprint `v1_resources` with associated URL routes.

The following diagram depicts the main blueprint and resource structure.

### Blueprint and Resource Structure

```mermaid
graph TB
    subgraph "Blueprint Registration"
        CreateBlueprint["create_blueprint(url_prefix)<br/>resources.py:476-480"]
        Blueprint["Blueprint('v1_resources')"]
    end
    
    subgraph "URL Patterns"
        URLS["URLS_V1: list[tuple]<br/>resources.py:180-320"]
    end
    
    subgraph "Resource Classes"
        BaseMethodView["BaseMethodView<br/>common_resources.py:20-24"]
        
        subgraph "User Management"
            UsersResource["UsersResource<br/>GET, PUT"]
            UsersByName["UsersByNameResource<br/>POST, PATCH"]
            PasswordChange["UserPasswordChangeResource<br/>PATCH"]
        end
        
        subgraph "Settings & Tasks"
            SettingsResource["SettingsResource<br/>GET, PUT"]
            AsyncTasksResource["AsyncTasksResource<br/>GET, DELETE"]
        end
        
        subgraph "Balances"
            AllBalances["AllBalancesResource<br/>GET (async)"]
            BlockchainBalances["BlockchainBalancesResource<br/>GET (async)"]
            ExchangeBalances["ExchangeBalancesResource<br/>GET (async)"]
        end
        
        subgraph "History"
            HistoryProcessing["HistoryProcessingResource<br/>GET, PUT, PATCH, DELETE"]
            HistoryEvent["HistoryEventResource<br/>GET, PUT, PATCH, DELETE"]
            TransactionsDecode["TransactionsDecodingResource<br/>PUT (async)"]
        end
    end
    
    CreateBlueprint --> Blueprint
    Blueprint --> URLS
    URLS -->|"register routes"| BaseMethodView
    BaseMethodView --> UsersResource
    BaseMethodView --> SettingsResource
    BaseMethodView --> AsyncTasksResource
    BaseMethodView --> AllBalances
    BaseMethodView --> HistoryProcessing
    
    UsersResource -.->|"('/users')"| URLS
    AsyncTasksResource -.->|"('/tasks/<int:task_id>')"| URLS
    AllBalances -.->|"('/balances')"| URLS
```

Each resource class organizes API endpoints by HTTP verbs (GET, POST, PUT, PATCH, DELETE) using method definitions decorated for input schema validation and authentication:

```python
class SettingsResource(BaseMethodView):
    put_schema = EditSettingsSchema()
    
    @require_loggedin_user()
    @use_kwargs(put_schema, location='json')
    def put(self, settings: ModifiableDBSettings) -> Response:
        return self.rest_api.set_settings(settings=settings)
    
    @require_loggedin_user()
    def get(self) -> Response:
        return self.rest_api.get_settings()
```

Sources: [rotkehlchen/api/v1/resources.py:180-320](), [rotkehlchen/api/v1/resources.py:497-511](), [rotkehlchen/api/server.py:180-400]()

---

## Request Validation

rotki employs the `webargs` framework combined with marshmallow schemas for comprehensive input validation and deserialization.

### Validation Flow

```mermaid
graph LR
    subgraph "Request Data Sources"
        JSON["request.json"]
        QueryString["request.args"]
        ViewArgs["request.view_args"]
        Files["request.files"]
    end
    
    subgraph "Parser Layer"
        CustomParsers["Custom Location Loaders<br/>json_and_view_args<br/>json_and_query<br/>form_and_file<br/>resources.py:308-357"]
        WebArgsParser["webargs.flaskparser.parser<br/>@use_kwargs decorator"]
    end
    
    subgraph "Schema Layer"
        SchemaBase["marshmallow.Schema"]
        
        CustomFields["Custom Fields<br/>AssetField<br/>EvmAddressField<br/>TimestampField<br/>schemas.py:161-198"]
        
        Validators["@validates_schema<br/>Cross-field validation<br/>schemas.py:240-250"]
        
        PostLoad["@post_load<br/>Data transformation<br/>schemas.py:318-341"]
    end
    
    subgraph "Validated Output"
        TypedData["Typed Python Objects<br/>ModifiableDBSettings<br/>OptionalBlockchainAccount<br/>HistoryEventFilterQuery"]
    end
    
    JSON --> CustomParsers
    QueryString --> CustomParsers
    ViewArgs --> CustomParsers
    Files --> CustomParsers
    
    CustomParsers --> WebArgsParser
    WebArgsParser --> SchemaBase
    SchemaBase --> CustomFields
    CustomFields --> Validators
    Validators --> PostLoad
    PostLoad --> TypedData
```

### Common Schema Patterns

| Schema Name                 | Purpose                  | Key Fields                                   |
|-----------------------------|--------------------------|----------------------------------------------|
| `AsyncQueryArgumentSchema`  | Support asynchronous API  | `async_query: bool`                           |
| `TimestampRangeSchema`      | Filter results by time    | `from_timestamp`, `to_timestamp`             |
| `DBPaginationSchema`        | Pagination support        | `limit`, `offset`                             |
| `DBOrderBySchema`           | Control result ordering   | `order_by_attributes`, `ascending: bool`     |

### Custom Field Types

- `AssetField`: Resolves string asset IDs to `Asset` objects, validating asset existence.
- `EvmAddressField`: Validates Ethereum addresses and produces checksum format.
- `TimestampField`: Converts integer or string timestamps to normalized `Timestamp` type.
- `AmountField`: Parses and validates numeric amounts with precision to `FVal`.

These support robust, strongly typed request data for backend processing.

Sources: [rotkehlchen/api/v1/schemas.py:1-200](), [rotkehlchen/api/v1/resources.py:308-357](), [rotkehlchen/api/v1/fields.py:1-200]()

---

## Error Handling

### Validation Errors

Request validation exceptions (`ValidationError`) from marshmallow are centrally caught by the error handler registered as `@parser.error_handler`. They produce structured error JSON with HTTP 400 status.

```python
# rotkehlchen/api/v1/parser.py:32-57
@parser.error_handler
def handle_error(
    error: ValidationError,
    req: Request,
    schema: Schema,
    *,
    error_status_code: int | None,
    error_headers: dict | None,
) -> None:
    msg = str(error)
    if isinstance(error, ValidationError):
        msg = json.dumps(error.messages)
    raise InvalidRequest(description=msg)
```

Clients receive:

```json
{
    "result": null,
    "message": "{\"field_name\": [\"error message\"]}"
}
```

### Exception to Status Code Mapping

| Exception Class                 | HTTP Status  | Context or Handler Location                |
|--------------------------------|--------------|--------------------------------------------|
| `AuthenticationError`           | 401          | Raised in authentication decorators        |
| `PremiumAuthenticationError`   | 403          | Premium endpoints requiring subscription   |
| `RotkehlchenPermissionError`   | 403          | Permission checks for restricted features  |
| `InputError`                   | 400          | Invalid input or data                      |
| `RemoteError`                  | 502          | External dependencies or API failures      |
| `DBUpgradeError`               | 500 or 409   | Database versioning and migration errors   |

### Greenlet Exception Handling in Async Tasks

Background async tasks run in greenlets. Exceptions are caught and converted into API error results stored with the task ID.

```python
# rotkehlchen/api/rest.py:458-491
def _handle_killed_greenlets(self, greenlet: gevent.Greenlet) -> None:
    if isinstance(greenlet.exception, GreenletKilledError):
        # Expected death (cancelled)
        self._write_task_result(task_id, {'result': None, 'message': ''})
        return
    
    # Unexpected exceptions
    result = {
        'result': None,
        'message': f'The backend query task died unexpectedly: {greenlet.exception!s}',
    }
    self._write_task_result(task_id, result)
```

Sources: [rotkehlchen/api/v1/parser.py:32-57](), [rotkehlchen/api/rest.py:458-491]()

---

## Key Decorators and Patterns

- **Authentication Check**: `@require_loggedin_user()` ensures a user is logged in before endpoint invocation.
- **Request Validation**: `@use_kwargs(schema)` parses and validates incoming data.
- **Async Call Support**: `@async_api_call()` enables async query pattern transparently.

Example usage on a resource method:

```python
class HistoryProcessingResource(BaseMethodView):
    get_schema = HistoryProcessingSchema()
    
    @require_loggedin_user()           # 1. Verify authentication
    @use_kwargs(get_schema, location='json')       # 2. Validate input
    @async_api_call()                  # 3. Async handling
    def get(self, ...validated_params) -> Response:
        return self.rest_api.process_history(...)
```

### Serialization Utilities

The API uses `process_result()` in [rotkehlchen/serialization/serialize.py]() to convert complex backend objects (e.g., `Asset`, `FVal`) into JSON-serializable representations prior to response sending.

```python
# rotkehlchen/serialization/serialize.py:75-150
def process_result(result: Any) -> Any:
    if isinstance(result, Asset):
        return result.identifier
    elif isinstance(result, FVal):
        return str(result)
    elif isinstance(result, dict):
        return {k: process_result(v) for k, v in result.items()}
    # ... handles many types recursively
```

### Login Lock

To avoid concurrency issues during user login and creation, a lock guard decorator is applied:

```python
# rotkehlchen/api/rest.py:408-418
def login_lock() -> Callable:
    def wrapper(func: Callable[..., Response]) -> Callable[..., Response]:
        def inner(rest_api: 'RestAPI', **kwargs: Any) -> Response:
            with rest_api.login_lock:
                return func(rest_api, **kwargs)
        return inner
    return wrapper
```

---

## Example End-to-End Request Flow

```mermaid
sequenceDiagram
    participant C as HTTP Client
    participant F as Flask App
    participant P as Parser/Schema
    participant D as @require_loggedin_user
    participant A as @async_api_call
    participant R as RestAPI
    participant G as Greenlet
    participant Core as Rotkehlchen Core
    
    C->>F: POST /api/1/balances<br/>{async_query: true, ...}
    F->>P: route to AllBalancesResource.get()
    P->>P: load_json_query_data()
    P->>P: AllBalancesQuerySchema.load()
    
    alt Validation Fails
        P-->>C: 400 Bad Request<br/>{validation errors}
    end
    
    P->>D: @require_loggedin_user check
    
    alt Not Logged In
        D-->>C: 401 Unauthorized<br/>"No user is logged in"
    end
    
    D->>A: @async_api_call wrapper
    A->>R: _query_async()
    R->>R: _new_task_id() → 42
    R->>G: gevent.spawn(_do_query_async, ...)
    R-->>C: 200 OK<br/>{"result": {"task_id": 42}}
    
    G->>Core: query_balances(save_data, ignore_errors, ...)
    Core->>Core: Query exchanges, blockchains
    Core-->>G: balance_result
    G->>R: _write_task_result(42, balance_result)
    
    Note over C: Poll for result later
    C->>R: GET /api/1/tasks/42
    R->>R: Check task_results[42]
    alt Still Running
        R-->>C: {"status": "pending"}
    else Complete
        R-->>C: {"status": "completed",<br/>"outcome": balance_result}
    end
```

Sources: [rotkehlchen/api/rest.py:380-509](), [rotkehlchen/api/v1/resources.py:420-435](), [rotkehlchen/api/rest.py:635-647]()

---

## Key Classes and Files

| Class/File            | Location                                         | Purpose                                    |
|----------------------|-------------------------------------------------|--------------------------------------------|
| `RestAPI`            | [rotkehlchen/api/rest.py:432-446]()             | Core Request Dispatcher and Logic          |
| `create_blueprint()`  | [rotkehlchen/api/v1/resources.py:476-480]()     | Constructs API Flask Blueprint              |
| `BaseMethodView`      | [rotkehlchen/api/v1/common_resources.py:13]()| Base Class for API Endpoint Resources       |
| `resource_parser`     | [rotkehlchen/api/v1/parser.py:60-70]()          | Custom parser for request argument handling |
| Marshmallow Schemas   | [rotkehlchen/api/v1/schemas.py:1-5472]()       | Validation and Deserialization of API inputs |
| `api_response()`      | [rotkehlchen/api/rest.py:347-367]()              | Standardized response wrapping              |
| `URLS_V1`             | [rotkehlchen/api/server.py:180-320]()            | URL-route mappings to resources             |

---

## Navigation to Detailed Endpoint Documentation

For comprehensive information on specific endpoint functionality, request/response parameters, and examples, consult the following pages:

| Section | Title                        | Description                                       |
|---------|------------------------------|-------------------------------------------------|
| 7.1     | User Management Endpoints    | User creation, login, logout, password change, session management |
| 7.2     | Asset and Price Endpoints    | Querying assets, ignored assets, current and historical prices |
| 7.3     | Exchange and Blockchain Endpoints | Exchange API connections, balance queries, blockchain account management |
| 7.4     | History and Reporting Endpoints | History events, transaction queries, profit & loss report generation |

---

This high-level overview offers a comprehensive introduction to rotki's REST API infrastructure and conventions. For development or integration beyond this scope, please refer to the detailed child pages and source code.

Sources: [rotkehlchen/api/rest.py](), [rotkehlchen/api/server.py](), [rotkehlchen/api/v1/resources.py](), [rotkehlchen/api/v1/schemas.py](), [rotkehlchen/api/v1/parser.py](), [rotkehlchen/api/v1/common_resources.py]()

---

