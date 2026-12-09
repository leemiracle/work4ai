<!-- source: DeepWiki mcp.deepwiki.com · repo clearml/clearml · page 7 Backend and API · fetched 2026-11-28 -->

# Backend and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_api/api_proxy.py](clearml/backend_api/api_proxy.py)
- [clearml/backend_api/config/default/api.conf](clearml/backend_api/config/default/api.conf)
- [clearml/backend_api/schema/service.py](clearml/backend_api/schema/service.py)
- [clearml/backend_api/session/callresult.py](clearml/backend_api/session/callresult.py)
- [clearml/backend_api/session/datamodel.py](clearml/backend_api/session/datamodel.py)
- [clearml/backend_api/session/defs.py](clearml/backend_api/session/defs.py)
- [clearml/backend_api/session/jsonmodels/builders.py](clearml/backend_api/session/jsonmodels/builders.py)
- [clearml/backend_api/session/jsonmodels/parsers.py](clearml/backend_api/session/jsonmodels/parsers.py)
- [clearml/backend_api/session/request.py](clearml/backend_api/session/request.py)
- [clearml/backend_api/session/response.py](clearml/backend_api/session/response.py)
- [clearml/backend_api/session/session.py](clearml/backend_api/session/session.py)
- [clearml/backend_config/config.py](clearml/backend_config/config.py)
- [clearml/backend_config/environment.py](clearml/backend_config/environment.py)
- [clearml/debugging/timer.py](clearml/debugging/timer.py)

</details>



This document provides a comprehensive overview of the ClearML Backend and API system, which forms the communication layer between ClearML clients and the ClearML server. It covers the core components responsible for API communication, authentication, request/response handling, background processing, and event reporting.

For detailed information on specific subsystems, see:
- [API Communication](#7.1) — Detailed session lifecycle, JWT authentication, and retry logic.
- [Background Processing](#7.2) — Mechanics of the `BackgroundMonitor`, metrics batching, and fork-safe primitives.

## Core Backend Architecture

The ClearML backend architecture is built around a client-server model. The client SDK communicates with the server via HTTP requests, with authentication provided through API keys or tokens.

```mermaid
flowchart TD
    Client["ClearML Client SDK"]
    
    subgraph "Backend Communication Layer"
        Session["clearml.backend_api.session.Session"] 
        TokenManager["clearml.backend_api.session.TokenManager"]
        Request["clearml.backend_api.session.Request"]
        CallResult["clearml.backend_api.session.CallResult"]
    end
    
    subgraph "Background Processing"
        BackgroundMonitor["clearml.utilities.process.mp.BackgroundMonitor"]
        BackgroundReportService["clearml.backend_interface.metrics.reporter.BackgroundReportService"]
        BackgroundLogService["clearml.backend_interface.task.log.BackgroundLogService"]
    end
    
    subgraph "API Server"
        APIEndpoints["API Endpoints"]
        Auth["Authentication"]
        DB["Database"]
        Storage["Storage Service"]
    end
    
    Client --> |"Creates"| Request
    Client --> |"Initializes"| Session
    
    Session --> |"Manages"| TokenManager
    Session --> |"Sends"| Request
    Session --> |"Receives"| CallResult
    
    Session --> |"Communicates with"| APIEndpoints
    APIEndpoints --> |"Validate"| Auth
    APIEndpoints --> |"Store/Retrieve"| DB
    APIEndpoints --> |"Upload/Download"| Storage
    
    Client --> |"Initializes"| BackgroundMonitor
    BackgroundMonitor --> |"Powers"| BackgroundReportService
    BackgroundMonitor --> |"Powers"| BackgroundLogService
    BackgroundReportService --> |"Reports to"| APIEndpoints
    BackgroundLogService --> |"Reports to"| APIEndpoints
```

Sources:
- [clearml/backend_api/session/session.py:67-110]()
- [clearml/backend_api/session/request.py:23-47]()
- [clearml/backend_api/session/callresult.py:14-64]()

## Session Management

The `Session` class in `clearml/backend_api/session/session.py` is the primary entry point for backend communication. It inherits from `TokenManager` to handle authentication tokens and manages the underlying `requests.Session` with specific retry and timeout configurations.

```mermaid
classDiagram
    class Session {
        +access_key: str
        +secret_key: str
        +auth_token: Optional[str]
        +host: str
        +api_version: str
        +__init__(worker, api_key, secret_key, host)
        +send(req_obj, async_enable)
        +send_request(service, action, json)
    }
    
    class TokenManager {
        +token: str
        +refresh_token()
    }
    
    class Request {
        +method: str
        +to_dict()
        +validate()
    }
    
    class CallResult {
        +meta: ResponseMeta
        +response: Response
        +ok() bool
        +wait(timeout)
    }
    
    TokenManager <|-- Session
    Session --> Request : validates and sends
    Session --> CallResult : returns
```

For details on how the session handles JWT tokens and secure handshakes, see [API Communication](#7.1).

Sources:
- [clearml/backend_api/session/session.py:67-176]()
- [clearml/backend_api/session/request.py:23-45]()
- [clearml/backend_api/session/callresult.py:14-64]()

## API Service Proxies and Versioning

ClearML uses a proxy mechanism to handle multiple API versions. The `ApiServiceProxy` dynamically imports the correct service version based on the `Session.api_version`.

- **Versioned Stubs**: Service definitions are located in `clearml.backend_api.services.vX_Y`.
- **Dynamic Loading**: `ApiServiceProxy.__getattr__` resolves calls to the appropriate versioned module [clearml/backend_api/api_proxy.py:22-41]().
- **Schema Validation**: Data models utilize `jsonschema` for validation via the `DataModel` class [clearml/backend_api/session/datamodel.py:49-106]().

Sources:
- [clearml/backend_api/api_proxy.py:10-41]()
- [clearml/backend_api/schema/service.py:11-48]()

## Background Processing and Synchronization

To prevent experiment code from blocking on network I/O, ClearML offloads logging and metric reporting to background services.

- **BackgroundMonitor**: A base class that manages a background thread or process for non-blocking tasks [clearml/utilities/process/mp.py:515-866]().
- **Reporting Services**: `BackgroundReportService` and `BackgroundLogService` batch data locally before flushing to the API server.
- **Concurrency**: The SDK uses `ForkQueue` and `SafeEvent` to ensure communication remains stable even when the user script forks [clearml/utilities/process/mp.py:42-287]().

For details on the batching pipeline and heartbeat mechanism, see [Background Processing](#7.2).

Sources:
- [clearml/backend_interface/metrics/reporter.py:64-274]()
- [clearml/backend_interface/task/log.py:27-208]()

## API Configuration and Settings

API behavior is governed by `api.conf` and environment variables defined in `defs.py`.

| Setting | Environment Variable | Purpose |
|---------|----------------------|---------|
| `api_server` | `CLEARML_API_HOST` | Target API URL [clearml/backend_api/session/defs.py:6-6]() |
| `credentials` | `CLEARML_API_ACCESS_KEY` | Authentication access key [clearml/backend_api/session/defs.py:9-9]() |
| `retries` | `CLEARML_API_EXTRA_RETRY_CODES` | HTTP retry behavior [clearml/backend_api/session/defs.py:54-54]() |

The `Config` class in `clearml/backend_config/config.py` merges these settings from local files, environment variables, and defaults [clearml/backend_config/config.py:119-181]().

Sources:
- [clearml/backend_api/session/defs.py:6-56]()
- [clearml/backend_api/config/default/api.conf:1-62]()
- [clearml/backend_config/config.py:59-181]()

---

