<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-agent/SWE-ReX · page 5 Server Component · fetched 2026-12-02 -->

# Server Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/server.py](src/swerex/server.py)
- [tests/test_local_runtime.py](tests/test_local_runtime.py)

</details>



The Server Component is a FastAPI-based HTTP server that wraps a `LocalRuntime` instance and exposes its functionality over HTTP. This enables remote deployments (Modal, Fargate, Daytona) to interact with shell environments through the `RemoteRuntime` client. The server acts as a bridge between the client-server architecture and local execution.

For information about the client-side HTTP communication, see [Remote Runtime](#3.2). For details about the runtime interface being exposed, see [Abstract Runtime Interface](#3.3). For endpoint-level documentation, see [API Endpoints](#5.1). For authentication and middleware details, see [Authentication and Middleware](#5.2).

**Sources:** [src/swerex/server.py:1-222]()

## Server Architecture

The server is implemented as a FastAPI application that instantiates a single `LocalRuntime` instance and delegates all runtime operations to it. This design allows multiple remote clients to share the same runtime environment while maintaining session isolation through the `LocalRuntime`'s session management.

```mermaid
graph TB
    subgraph "Server Process (Modal/Fargate/Daytona)"
        FastAPI["FastAPI Application<br/>(app)"]
        LocalRuntime["LocalRuntime Instance<br/>(runtime)"]
        ResponseManager["ResponseManager<br/>(response_manager)"]
        
        FastAPI -->|"delegates to"| LocalRuntime
        FastAPI -->|"checks cache"| ResponseManager
    end
    
    subgraph "Incoming Requests"
        Client1["RemoteRuntime Client 1"]
        Client2["RemoteRuntime Client 2"]
        ClientN["RemoteRuntime Client N"]
    end
    
    subgraph "Middleware Stack"
        Auth["authenticate middleware<br/>X-API-Key validation"]
        ReqID["handle_request_id middleware<br/>X-Request-ID idempotency"]
        ExcHandler["exception_handler<br/>_ExceptionTransfer serialization"]
    end
    
    Client1 & Client2 & ClientN -->|HTTP POST| Auth
    Auth --> ReqID
    ReqID --> FastAPI
    FastAPI -->|on exception| ExcHandler
    
    LocalRuntime -->|manages| Sessions["BashSession instances"]
```

**Sources:** [src/swerex/server.py:31-32](), [src/swerex/server.py:42-64](), [src/swerex/server.py:67-102](), [src/swerex/server.py:105-119]()

### Global State

The server maintains three global objects:

| Global Variable | Type | Purpose | Initialization |
|----------------|------|---------|----------------|
| `app` | `FastAPI` | Main application instance | Line 31 |
| `runtime` | `LocalRuntime` | Shared runtime for all clients | Line 32 |
| `AUTH_TOKEN` | `str` | API key for authentication | Set via CLI argument |
| `response_manager` | `ResponseManager` | Request idempotency cache | Line 64 |

**Sources:** [src/swerex/server.py:31-35](), [src/swerex/server.py:64]()

## Runtime Delegation Pattern

The server exposes HTTP endpoints that directly map to `AbstractRuntime` methods. Each endpoint deserializes the request body, calls the corresponding runtime method, and serializes the response back to JSON.

```mermaid
sequenceDiagram
    participant Client as RemoteRuntime
    participant Endpoint as FastAPI Endpoint
    participant Runtime as LocalRuntime
    participant Session as BashSession
    
    Client->>Endpoint: POST /run_in_session<br/>Action (JSON)
    Endpoint->>Endpoint: Deserialize Action
    Endpoint->>Runtime: runtime.run_in_session(action)
    Runtime->>Session: Execute in session
    Session-->>Runtime: BashObservation
    Runtime-->>Endpoint: Observation object
    Endpoint->>Endpoint: Serialize to JSON
    Endpoint-->>Client: Observation (JSON)
```

The `serialize_model` helper function handles serialization of Pydantic models, supporting both `model_dump()` (Pydantic v2) and `dict()` (Pydantic v1) methods:

**Sources:** [src/swerex/server.py:38-39](), [src/swerex/server.py:132-159]()

## Request Lifecycle

```mermaid
graph LR
    Req["HTTP Request"]
    Auth["authenticate middleware"]
    ReqID["handle_request_id middleware"]
    Cache{"Response<br/>cached?"}
    Endpoint["Endpoint Handler"]
    Delegate["LocalRuntime method"]
    Serialize["serialize_model"]
    Cache2["Store in cache"]
    Resp["HTTP Response"]
    
    Req --> Auth
    Auth -->|"valid token"| ReqID
    Auth -->|"invalid"| Reject["401 Unauthorized"]
    ReqID --> Cache
    Cache -->|"yes"| CachedResp["Return cached response"]
    Cache -->|"no"| Endpoint
    Endpoint --> Delegate
    Delegate --> Serialize
    Serialize --> Cache2
    Cache2 --> Resp
    
    CachedResp --> Resp
```

### Request Processing Steps

1. **Authentication** ([src/swerex/server.py:67-74]()): The `authenticate` middleware extracts the `X-API-Key` header and validates it against `AUTH_TOKEN` if configured.

2. **Idempotency Check** ([src/swerex/server.py:77-102]()): The `handle_request_id` middleware checks if a request with the same `X-Request-ID` has been processed. If so, returns the cached response immediately.

3. **Endpoint Execution**: The endpoint handler deserializes the request body into the appropriate Pydantic model and calls the corresponding `LocalRuntime` method.

4. **Response Caching**: After execution, the response is stored in `ResponseManager` for future idempotent requests.

5. **Serialization**: The response object is serialized to JSON using `serialize_model`.

**Sources:** [src/swerex/server.py:67-102]()

## Response Manager

The `ResponseManager` class implements a simple caching mechanism for idempotent requests:

```mermaid
classDiagram
    class ResponseManager {
        -last_processed_request_id: str | None
        -last_processed_response: Response | None
        +get_response(request_id: str) Response | None
        +set_response(request_id: str, response: Response) None
    }
```

**Key characteristics:**
- Stores only the **most recent** request/response pair
- Not thread-safe; concurrent clients may break idempotency guarantees
- Used to handle network retries when `X-Request-ID` header is provided
- Responses include full HTTP status, headers, and body content

**Sources:** [src/swerex/server.py:42-64]()

## Endpoint-to-Runtime Mapping

The server exposes 10 HTTP endpoints that map directly to `AbstractRuntime` methods:

| Endpoint | HTTP Method | Request Type | Runtime Method | Response Type |
|----------|-------------|--------------|----------------|---------------|
| `/` | GET | None | N/A | JSON message |
| `/is_alive` | GET | None | `is_alive()` | `IsAliveResponse` |
| `/create_session` | POST | `CreateSessionRequest` | `create_session()` | `CreateSessionResponse` |
| `/run_in_session` | POST | `Action` | `run_in_session()` | `Observation` |
| `/close_session` | POST | `CloseSessionRequest` | `close_session()` | `CloseSessionResponse` |
| `/execute` | POST | `Command` | `execute()` | `CommandResponse` |
| `/read_file` | POST | `ReadFileRequest` | `read_file()` | `ReadFileResponse` |
| `/write_file` | POST | `WriteFileRequest` | `write_file()` | `WriteFileResponse` |
| `/upload` | POST | Multipart form | `upload()` | `UploadResponse` |
| `/close` | POST | None | `close()` | `CloseResponse` |

**Sources:** [src/swerex/server.py:122-190]()

### Special Case: File Upload

The `/upload` endpoint is unique because it accepts multipart form data instead of JSON. This is necessary for efficient binary file transfers:

```mermaid
graph TB
    Client["RemoteRuntime.upload()"]
    Upload["POST /upload<br/>multipart/form-data"]
    TempDir["Temporary Directory"]
    TempFile["temp_file_transfer"]
    Unzip{"unzip=True?"}
    Extract["zipfile.ZipFile.extractall()"]
    Move["shutil.move()"]
    Target["Target Path"]
    
    Client -->|"aiohttp FormData"| Upload
    Upload --> TempDir
    TempDir --> TempFile
    TempFile --> Unzip
    Unzip -->|"yes"| Extract
    Unzip -->|"no"| Move
    Extract --> Target
    Move --> Target
```

**Form fields:**
- `file`: The uploaded file (required)
- `target_path`: Destination path on the server (required)
- `unzip`: Boolean flag to extract zip files (default: `False`)

**Sources:** [src/swerex/server.py:162-184]()

## Exception Handling

The server implements custom exception handling to propagate runtime exceptions back to clients:

```mermaid
sequenceDiagram
    participant Client as RemoteRuntime
    participant Endpoint as Endpoint Handler
    participant Runtime as LocalRuntime
    participant Handler as exception_handler
    
    Client->>Endpoint: POST /run_in_session
    Endpoint->>Runtime: runtime.run_in_session()
    Runtime->>Runtime: Raises NonZeroExitCode
    Runtime-->>Endpoint: Exception
    Endpoint->>Handler: Exception caught by FastAPI
    Handler->>Handler: Create _ExceptionTransfer
    Handler->>Handler: Serialize exception details
    Handler-->>Client: 511 Custom Error<br/>{"swerexception": {...}}
    Client->>Client: Deserialize and re-raise
```

The exception handler performs the following steps:

1. **HTTP Exception Pass-through**: Standard HTTP exceptions (401, 404, etc.) are handled normally
2. **Exception Serialization**: Other exceptions are wrapped in `_ExceptionTransfer` objects containing:
   - `message`: String representation of the exception
   - `class_path`: Fully qualified class name (e.g., `swerex.exceptions.NonZeroExitCode`)
   - `traceback`: Full traceback string
   - `extra_info`: Additional exception-specific data (if present)
3. **Status Code 511**: Custom status code signals to `RemoteRuntime` that this is a serialized exception
4. **JSON Response**: The `_ExceptionTransfer` object is returned as JSON

**Sources:** [src/swerex/server.py:105-119]()

## Server Startup

The server is launched via the `swerex-remote` CLI command, which invokes the `main()` function:

```mermaid
graph TB
    CLI["swerex-remote CLI"]
    VerParser["Version Parser<br/>--version"]
    MainParser["Main Parser<br/>--host, --port, --auth-token"]
    SetToken["Set AUTH_TOKEN global"]
    Uvicorn["uvicorn.run(app)"]
    
    CLI --> VerParser
    VerParser -->|"version flag"| PrintVer["Print version and exit"]
    VerParser -->|"no version flag"| MainParser
    MainParser --> SetToken
    SetToken --> Uvicorn
```

### Command-line Arguments

| Argument | Default | Required | Description |
|----------|---------|----------|-------------|
| `--version` / `-v` | N/A | No | Print version and exit |
| `--host` | `0.0.0.0` | No | Host to bind the server to |
| `--port` | `8000` | No | Port to run the server on |
| `--auth-token` | N/A | **Yes** | Authentication token for API key validation |

The `--auth-token` argument is required to prevent unauthorized access. This token is stored in the global `AUTH_TOKEN` variable and checked by the `authenticate` middleware.

**Sources:** [src/swerex/server.py:193-221]()

### Entry Point

The server is registered as a console script entry point in `pyproject.toml`:
- Command: `swerex-remote`
- Function: `swerex.server:main`

**Sources:** [src/swerex/server.py:220-221]()

## Relationship to Remote Deployments

The server component is automatically deployed by cloud deployment types:

```mermaid
graph TB
    subgraph "Cloud Infrastructure"
        Modal["Modal Sandbox"]
        Fargate["AWS Fargate Task"]
        Daytona["Daytona Workspace"]
    end
    
    subgraph "Deployment Logic"
        ModalDeploy["ModalDeployment"]
        FargateDeploy["FargateDeployment"]
        DaytonaDeploy["DaytonaDeployment"]
    end
    
    subgraph "Server Process"
        Server["swerex-remote<br/>--auth-token=xxx"]
        Runtime["LocalRuntime"]
    end
    
    subgraph "Client Side"
        RemoteRuntime["RemoteRuntime<br/>base_url, api_key"]
    end
    
    ModalDeploy -->|"deploys to"| Modal
    FargateDeploy -->|"deploys to"| Fargate
    DaytonaDeploy -->|"deploys to"| Daytona
    
    Modal & Fargate & Daytona -->|"runs"| Server
    Server --> Runtime
    
    RemoteRuntime -.HTTP requests.-> Server
    
    ModalDeploy & FargateDeploy & DaytonaDeploy -->|"creates"| RemoteRuntime
```

**Deployment process:**
1. Deployment class (e.g., `ModalDeployment`) provisions infrastructure
2. Server is started with a randomly generated authentication token
3. Deployment creates a `RemoteRuntime` with the server's URL and token
4. `RemoteRuntime` communicates with the server over HTTP

**Sources:** [src/swerex/server.py:31-32]()

## Code Entity Reference

### Key Classes and Functions

| Entity | Type | Location | Purpose |
|--------|------|----------|---------|
| `app` | `FastAPI` | [src/swerex/server.py:31]() | Main application instance |
| `runtime` | `LocalRuntime` | [src/swerex/server.py:32]() | Shared runtime for all clients |
| `ResponseManager` | Class | [src/swerex/server.py:42-62]() | Request idempotency cache |
| `authenticate` | Middleware | [src/swerex/server.py:67-74]() | API key authentication |
| `handle_request_id` | Middleware | [src/swerex/server.py:77-102]() | Request ID-based caching |
| `exception_handler` | Exception Handler | [src/swerex/server.py:105-119]() | Custom exception serialization |
| `serialize_model` | Function | [src/swerex/server.py:38-39]() | Pydantic model serialization |
| `main` | Function | [src/swerex/server.py:193-218]() | Server startup logic |

### Endpoint Functions

All endpoint functions are decorated with `@app.post()` or `@app.get()` and defined in [src/swerex/server.py:122-190]():
- `root()` - Health check endpoint
- `is_alive()` - Runtime liveness check
- `create_session()` - Session creation
- `run()` - Command execution in session
- `close_session()` - Session termination
- `execute()` - Direct command execution
- `read_file()` - File reading
- `write_file()` - File writing
- `upload()` - File upload with optional unzip
- `close()` - Runtime cleanup

**Sources:** [src/swerex/server.py:122-190]()

---

