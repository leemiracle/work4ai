<!-- source: DeepWiki mcp.deepwiki.com · repo adityatelange/frida-ui · page 4 Backend Architecture · fetched 2026-11-16 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/modules/codeshare.py](frida_ui/modules/codeshare.py)
- [frida_ui/modules/frida_manager.py](frida_ui/modules/frida_manager.py)
- [frida_ui/server.py](frida_ui/server.py)

</details>



## Purpose and Scope

This document describes the backend architecture of frida-ui, which provides a REST API layer over the Frida Python library. The backend implements a three-layer design that separates HTTP request handling, Frida operations, and external script fetching into distinct modules. 

For information about the REST API endpoints and their request/response formats, see [REST API Server](#4.1). For details on session lifecycle and script execution flows, see [Core Workflows](#5). For frontend-backend communication patterns, see [API Communication Layer](#3.3).

## Architectural Overview

The backend follows a layered architecture where each module has a single, well-defined responsibility:

| Module | File | Primary Responsibility |
|--------|------|------------------------|
| REST API Layer | `frida_ui/server.py` | Expose HTTP endpoints, validate requests, delegate to FridaManager |
| Frida Abstraction Layer | `frida_ui/modules/frida_manager.py` | Manage devices, sessions, scripts; provide thread-safe state tracking |
| External Integration Layer | `frida_ui/modules/codeshare.py` | Fetch community scripts from codeshare.frida.re |

### Component Interaction Diagram

```mermaid
graph TB
    subgraph "FastAPI Application Layer"
        App["FastAPI app<br/>(server.py)"]
        StaticMount["/static mount<br/>StaticFiles"]
        IndexRoute["GET /<br/>index()"]
        
        subgraph "Device Management Endpoints"
            GetDevices["GET /api/devices<br/>devices()"]
            AddRemote["POST /api/devices/remote<br/>add_remote_device()"]
            RemoveRemote["DELETE /api/devices/remote/:id<br/>remove_remote_device()"]
            GetApps["GET /api/devices/:id/apps<br/>apps()"]
            GetProcs["GET /api/devices/:id/processes<br/>processes()"]
        end
        
        subgraph "Session Management Endpoints"
            PostAttach["POST /api/attach<br/>attach()"]
            PostSpawn["POST /api/spawn<br/>spawn()"]
            PostSpawnRun["POST /api/spawn_and_run<br/>spawn_and_run()"]
            GetAlive["GET /api/session/:id/alive<br/>session_alive()"]
            PostDetach["POST /api/detach<br/>detach()"]
            PostKill["POST /api/kill<br/>kill()"]
        end
        
        subgraph "Script Management Endpoints"
            PostScript["POST /api/script<br/>create_script()"]
            PostCodeshare["POST /api/codeshare/load<br/>load_codeshare()"]
            GetMessages["GET /api/scripts/:id/messages<br/>script_messages()"]
        end
    end
    
    subgraph "Frida Abstraction Layer"
        FridaMgr["FridaManager instance<br/>(frida_mgr)"]
        
        subgraph "FridaManager State"
            Sessions["sessions: Dict[str, Any]<br/>{session_id: {device, session, pid}}"]
            Scripts["scripts: Dict[str, Any]<br/>{script_id: {session_id, script}}"]
            MsgQueues["message_queues: Dict[str, List]<br/>{script_id: [messages]}"]
            RemoteDevs["remote_devices: Dict[str, Any]<br/>{device_id: {host, port, device}}"]
            Lock["lock: threading.Lock<br/>(thread safety)"]
        end
        
        subgraph "FridaManager Methods"
            DevMethods["add_remote_device()<br/>remove_remote_device()<br/>list_devices()<br/>get_device_by_id()"]
            AppMethods["list_applications()<br/>list_processes()"]
            SessMethods["attach()<br/>spawn_and_attach()<br/>spawn_and_run()<br/>spawn_and_run_with_payload()<br/>detach()<br/>is_session_alive()"]
            ScriptMethods["create_script()<br/>list_script_messages()"]
            ProcMethods["kill_process()"]
        end
    end
    
    subgraph "External Integration"
        CodeShare["fetch_codeshare_script()<br/>(codeshare.py)"]
        CSService["codeshare.frida.re<br/>API"]
    end
    
    subgraph "Frida Library"
        FridaLib["frida Python package<br/>- get_device_manager()<br/>- enumerate_devices()<br/>- Device.attach()<br/>- Device.spawn()"]
    end
    
    GetDevices --> FridaMgr
    AddRemote --> FridaMgr
    RemoveRemote --> FridaMgr
    GetApps --> FridaMgr
    GetProcs --> FridaMgr
    
    PostAttach --> FridaMgr
    PostSpawn --> FridaMgr
    PostSpawnRun --> FridaMgr
    PostSpawnRun --> CodeShare
    GetAlive --> FridaMgr
    PostDetach --> FridaMgr
    PostKill --> FridaMgr
    
    PostScript --> FridaMgr
    PostCodeshare --> FridaMgr
    PostCodeshare --> CodeShare
    GetMessages --> FridaMgr
    
    FridaMgr --> Sessions
    FridaMgr --> Scripts
    FridaMgr --> MsgQueues
    FridaMgr --> RemoteDevs
    FridaMgr --> Lock
    
    DevMethods --> FridaLib
    AppMethods --> FridaLib
    SessMethods --> FridaLib
    ScriptMethods --> FridaLib
    ProcMethods --> FridaLib
    
    CodeShare --> CSService
```

**Sources:** [frida_ui/server.py:1-259](), [frida_ui/modules/frida_manager.py:1-432](), [frida_ui/modules/codeshare.py:1-54]()

The architecture maintains strict separation of concerns:
- **server.py** handles HTTP routing, request validation with Pydantic models, and error translation to HTTP status codes
- **frida_manager.py** encapsulates all Frida library interactions and maintains thread-safe state
- **codeshare.py** isolates external HTTP requests to the CodeShare service

## REST API Layer (server.py)

The `server.py` module creates a FastAPI application and exposes 15 REST endpoints organized into three functional groups. A single `FridaManager` instance (`frida_mgr`) is created at module initialization and shared across all requests.

### FastAPI Application Initialization

```mermaid
graph TB
    ServerPy["server.py module"]
    AppInit["app = FastAPI(title='frida-ui')"]
    StaticMount["app.mount('/static', StaticFiles)"]
    FridaMgrInit["frida_mgr = FridaManager()"]
    
    ServerPy --> AppInit
    ServerPy --> StaticMount
    ServerPy --> FridaMgrInit
    
    StaticMount --> StaticDir["STATIC_DIR<br/>os.path.join(__file__, 'static')"]
    
    FridaMgrInit -.-> InitCheck{"Initialization<br/>successful?"}
    InitCheck -->|No| Exit["exit('Fatal error')"]
    InitCheck -->|Yes| Ready["Server ready<br/>frida_mgr available"]
```

**Sources:** [frida_ui/server.py:16-28]()

The module performs critical initialization checks at [frida_ui/server.py:24-28](). If `FridaManager` construction fails (e.g., Frida library not installed), the server exits immediately rather than starting without Frida capabilities.

### Endpoint Organization and Pydantic Models

The REST API uses Pydantic `BaseModel` classes for request validation. Each endpoint function receives a typed request object and returns a dictionary that FastAPI automatically serializes to JSON:

| Endpoint Group | Endpoints | Request Models | Purpose |
|----------------|-----------|----------------|---------|
| Device Management | `GET /api/devices`<br/>`POST /api/devices/remote`<br/>`DELETE /api/devices/remote/:id`<br/>`GET /api/devices/:id/apps`<br/>`GET /api/devices/:id/processes` | `AddRemoteDeviceRequest` | Enumerate devices, add/remove remote connections, list applications/processes |
| Session Lifecycle | `POST /api/attach`<br/>`POST /api/spawn`<br/>`POST /api/spawn_and_run`<br/>`GET /api/session/:id/alive`<br/>`POST /api/detach` | `AttachRequest`<br/>`SpawnRequest`<br/>`SpawnAndRunRequest`<br/>`DetachRequest` | Create sessions by attaching or spawning, check liveness, terminate sessions |
| Script Management | `POST /api/script`<br/>`POST /api/codeshare/load`<br/>`GET /api/scripts/:id/messages` | `ScriptRequest`<br/>`CodeShareRequest` | Inject scripts, load from CodeShare, retrieve messages |
| Process Control | `POST /api/kill` | `KillRequest` | Terminate processes on devices |

**Sources:** [frida_ui/server.py:36-223]()

### Request Validation Example

The Pydantic models provide automatic validation and documentation:

```mermaid
graph LR
    Client["Client Request"]
    FastAPI["FastAPI Framework"]
    PydanticModel["SpawnAndRunRequest<br/>- device_id: str<br/>- identifier: str<br/>- script: str<br/>- codeshare_uris: List[str]"]
    Validation{"Valid?"}
    Handler["spawn_and_run()<br/>endpoint handler"]
    Error422["HTTP 422<br/>Validation Error"]
    
    Client --> FastAPI
    FastAPI --> PydanticModel
    PydanticModel --> Validation
    Validation -->|Yes| Handler
    Validation -->|No| Error422
```

**Sources:** [frida_ui/server.py:110-115](), [frida_ui/server.py:117-144]()

### Error Handling Pattern

All endpoints follow a consistent error handling pattern where `FridaError` exceptions from `frida_manager.py` are caught and translated to HTTP 400 responses:

**Sources:** [frida_ui/server.py:86-92](), [frida_ui/server.py:100-107](), [frida_ui/server.py:162-168]()

The custom `FridaError` exception class defined at [frida_ui/modules/frida_manager.py:12-13]() enables clean separation between Frida-related errors and HTTP error responses.

### Static File Serving

The root path `GET /` at [frida_ui/server.py:31-33]() returns the `index.html` file, while the `/static` mount at [frida_ui/server.py:21]() serves CSS, JavaScript, and other assets. The `STATIC_DIR` path is resolved relative to the `server.py` module location at [frida_ui/server.py:18]().

## Frida Abstraction Layer (frida_manager.py)

The `FridaManager` class provides a thread-safe abstraction over the Frida Python API. It maintains all session state and ensures concurrent API requests can safely access shared data structures.

### FridaManager Class Structure

```mermaid
classDiagram
    class FridaManager {
        +str version
        +Dict sessions
        +Dict scripts
        +Dict message_queues
        +Dict remote_devices
        +Lock lock
        
        +add_remote_device(host, port) dict
        +remove_remote_device(device_id) bool
        +list_devices() List
        +get_device_by_id(device_id) Device
        +list_processes(device_id) List
        +list_applications(device_id) List
        +attach(device_id, target) Tuple
        +spawn_and_attach(device_id, identifier) Tuple
        +spawn_and_run(device_id, identifier, script_source) Tuple
        +spawn_and_run_with_payload(device_id, identifier, final_script) Tuple
        +detach(session_id) bool
        +kill_process(device_id, pid) bool
        +create_script(session_id, script_source) str
        +list_script_messages(script_id, clear) List
        +is_session_alive(session_id) bool
    }
    
    class FridaError {
        <<exception>>
    }
    
    FridaManager ..> FridaError : raises
```

**Sources:** [frida_ui/modules/frida_manager.py:16-432]()

### State Tracking Dictionaries

The `FridaManager.__init__()` method at [frida_ui/modules/frida_manager.py:19-25]() initializes four dictionaries for state tracking:

| Dictionary | Key | Value | Purpose |
|------------|-----|-------|---------|
| `sessions` | `session_id` (UUID) | `{"device": device_id, "session": Session, "pid": int}` | Track active Frida sessions by unique identifier |
| `scripts` | `script_id` (UUID) | `{"session_id": str, "script": Script}` | Map script IDs to their session and Script object |
| `message_queues` | `script_id` (UUID) | `[{"message": dict, "data": bytes}, ...]` | Queue messages from injected scripts |
| `remote_devices` | `device_id` (str) | `{"id": str, "name": str, "host": str, "port": int, ...}` | Track manually-added remote devices for disconnect capability |

**Sources:** [frida_ui/modules/frida_manager.py:19-25]()

### Thread Safety Mechanism

A `threading.Lock` instance at [frida_ui/modules/frida_manager.py:25]() protects shared state from concurrent modifications. Critical sections use context managers:

**Lock usage patterns:**
- Reading/writing `remote_devices`: [frida_ui/modules/frida_manager.py:52-53](), [frida_ui/modules/frida_manager.py:60-80]()
- Querying `sessions` for device filtering: [frida_ui/modules/frida_manager.py:87-90]()
- Detaching sessions: [frida_ui/modules/frida_manager.py:329-330]()
- Appending to `message_queues`: [frida_ui/modules/frida_manager.py:397-398]()
- Reading/clearing message queues: [frida_ui/modules/frida_manager.py:407-410]()

**Sources:** [frida_ui/modules/frida_manager.py:25](), [frida_ui/modules/frida_manager.py:52-53](), [frida_ui/modules/frida_manager.py:329-330](), [frida_ui/modules/frida_manager.py:397-398](), [frida_ui/modules/frida_manager.py:407-410]()

### Device Management Operations

The device management methods interact with `frida.get_device_manager()` and `frida.enumerate_devices()`:

**Remote device management flow:**
```mermaid
sequenceDiagram
    participant Client
    participant FridaMgr as "FridaManager"
    participant DevMgr as "frida.get_device_manager()"
    participant Device as "Frida Device"
    
    Client->>FridaMgr: add_remote_device(host, port)
    FridaMgr->>DevMgr: add_remote_device(address)
    DevMgr-->>FridaMgr: Device object
    FridaMgr->>Device: query_system_parameters()
    Device-->>FridaMgr: params or exception
    alt Connection successful
        FridaMgr->>FridaMgr: Store in remote_devices dict
        FridaMgr-->>Client: device_info dict
    else Connection failed
        FridaMgr->>DevMgr: remove_remote_device(address)
        FridaMgr-->>Client: FridaError exception
    end
```

**Sources:** [frida_ui/modules/frida_manager.py:27-56]()

The `list_devices()` method at [frida_ui/modules/frida_manager.py:83-123]() implements custom sorting logic that prioritizes devices with active sessions and orders by type (remote, USB, other).

### Session Lifecycle Methods

Three methods create sessions with different initialization strategies:

| Method | Signature | Behavior | Return Value |
|--------|-----------|----------|--------------|
| `attach()` | `attach(device_id, target)` | Attach to existing process by PID or name | `(session_id, pid)` |
| `spawn_and_attach()` | `spawn_and_attach(device_id, identifier)` | Spawn app, attach, then resume immediately | `(session_id, pid)` |
| `spawn_and_run()` | `spawn_and_run(device_id, identifier, script_source)` | Spawn app, attach, load script, then resume | `(session_id, pid, script_id)` |
| `spawn_and_run_with_payload()` | `spawn_and_run_with_payload(device_id, identifier, final_script)` | Like `spawn_and_run()` but accepts pre-assembled script | `(session_id, pid, script_id)` |

**Sources:** [frida_ui/modules/frida_manager.py:199-225](), [frida_ui/modules/frida_manager.py:227-256](), [frida_ui/modules/frida_manager.py:258-288](), [frida_ui/modules/frida_manager.py:290-319]()

The distinction between `spawn_and_run()` and `spawn_and_run_with_payload()` exists to support CodeShare integration. The `/api/spawn_and_run` endpoint at [frida_ui/server.py:117-144]() fetches CodeShare scripts and concatenates them with the user script before calling `spawn_and_run_with_payload()`.

### Script Creation and Console Forwarding

The `create_script()` method at [frida_ui/modules/frida_manager.py:359-403]() wraps user scripts with console forwarding logic:

**Console forwarding mechanism:**
```mermaid
graph TB
    UserScript["User-provided<br/>JavaScript"]
    Forwarder["Console Forwarder<br/>(lines 371-388)"]
    WrappedScript["wrapped_source =<br/>forwarder + user_script"]
    CreateScript["session.create_script()"]
    ScriptLoad["script.load()"]
    OnMessage["script.on('message', on_message)"]
    
    UserScript --> Forwarder
    Forwarder --> WrappedScript
    WrappedScript --> CreateScript
    CreateScript --> ScriptLoad
    CreateScript --> OnMessage
    
    OnMessage --> MsgCallback["on_message callback<br/>(lines 394-398)"]
    MsgCallback --> Queue["Append to<br/>message_queues[script_id]"]
```

**Sources:** [frida_ui/modules/frida_manager.py:359-403]()

The console forwarder defined at [frida_ui/modules/frida_manager.py:371-388]() replaces `console.log`, `console.error`, `console.warn`, and `console.info` with functions that serialize arguments and send them via Frida's `send()` mechanism. The wrapper uses a `safe_serialize()` helper to handle objects that cannot be stringified. Importantly, it does **not** call the original console methods, preventing output from appearing in the target process's stdout.

The `on_message` callback at [frida_ui/modules/frida_manager.py:394-398]() appends received messages to the `message_queues` dictionary under lock protection. Messages are retrieved via the `list_script_messages()` method at [frida_ui/modules/frida_manager.py:405-411]().

### Session Liveness Checking

The `is_session_alive()` method at [frida_ui/modules/frida_manager.py:413-431]() determines whether a session's target process still exists by enumerating device processes and searching for the tracked PID. The frontend polls `GET /api/session/:id/alive` every second to detect process termination.

**Sources:** [frida_ui/modules/frida_manager.py:413-431](), [frida_ui/server.py:147-154]()

### Process Termination and Cleanup

The `kill_process()` method at [frida_ui/modules/frida_manager.py:333-357]() calls `device.kill(pid)` and performs comprehensive cleanup:

1. Terminate the process via `device.kill(pid)` at [frida_ui/modules/frida_manager.py:338]()
2. Handle `frida.ProcessNotFoundError` as success at [frida_ui/modules/frida_manager.py:339-340]()
3. Iterate through all sessions to find matching device/PID at [frida_ui/modules/frida_manager.py:347-348]()
4. Detach sessions and remove from tracking at [frida_ui/modules/frida_manager.py:349-355]()

**Sources:** [frida_ui/modules/frida_manager.py:333-357]()

## External Integration Layer (codeshare.py)

The `codeshare.py` module provides a single function `fetch_codeshare_script()` that retrieves JavaScript source code from the Frida CodeShare community repository.

### URI Parsing and Normalization

The function accepts multiple URI formats and normalizes them to owner/slug format:

| Input Format | Example | Normalization |
|--------------|---------|---------------|
| Owner/slug | `frida/universal-android-ssl-pinning-bypass-with-frida` | Used as-is |
| Full URL | `https://codeshare.frida.re/@frida/universal-android-ssl-pinning-bypass-with-frida/` | Extract owner/slug, remove `@` prefix |
| URL with trailing slash | `https://codeshare.frida.re/@owner/slug/` | Strip slashes and `@` |

**Sources:** [frida_ui/modules/codeshare.py:18-35]()

The normalization logic at [frida_ui/modules/codeshare.py:24-30]() handles the `@` prefix that appears in CodeShare URLs and removes trailing slashes. Validation ensures at least two path components (owner and slug) exist at [frida_ui/modules/codeshare.py:33-35]().

### HTTP Request Implementation

The function constructs the API URL `https://codeshare.frida.re/api/project/{uri}/` and makes a request with proper headers:

```mermaid
graph LR
    Input["URI input"]
    Normalize["Normalize to<br/>owner/slug"]
    Construct["Construct API URL<br/>/api/project/{uri}/"]
    Request["urllib.request.urlopen<br/>User-Agent: frida-ui/version"]
    Response["JSON response"]
    Extract["Extract 'source' field"]
    Return["Return script source"]
    
    Input --> Normalize
    Normalize --> Construct
    Construct --> Request
    Request --> Response
    Response --> Extract
    Extract --> Return
    
    Request -.->|HTTPError/URLError| ErrorHandler["Raise RuntimeError"]
```

**Sources:** [frida_ui/modules/codeshare.py:38-53]()

The implementation at [frida_ui/modules/codeshare.py:40-46]() uses `urllib.request` with a custom `User-Agent` header that includes the frida-ui version from [frida_ui/modules/codeshare.py:6](). The timeout is set to 5 seconds at [frida_ui/modules/codeshare.py:42]().

Error handling at [frida_ui/modules/codeshare.py:50-53]() catches `HTTPError`, `URLError`, and generic exceptions, wrapping them in `RuntimeError` with descriptive messages. These exceptions propagate to the calling endpoint (`POST /api/spawn_and_run` or `POST /api/codeshare/load`) where they are translated to HTTP 400 or 500 responses.

## Request Flow Patterns

### Complete Spawn & Run Request Flow

The most complex workflow involves spawning an application with multiple scripts from the CodeShare queue:

```mermaid
sequenceDiagram
    participant Frontend as "Frontend<br/>(script.js)"
    participant Server as "server.py<br/>/api/spawn_and_run"
    participant CodeShare as "codeshare.py<br/>fetch_codeshare_script()"
    participant FridaMgr as "frida_manager.py<br/>spawn_and_run_with_payload()"
    participant Frida as "Frida Library"
    
    Frontend->>Server: POST {device_id, identifier,<br/>script, codeshare_uris[]}
    
    alt codeshare_uris not empty
        loop For each URI
            Server->>CodeShare: fetch_codeshare_script(uri)
            CodeShare->>CodeShare: Normalize URI
            CodeShare->>CodeShare: HTTP GET to CodeShare API
            CodeShare-->>Server: Script source
        end
        Server->>Server: parts.append(each script)
        Server->>Server: parts.append(user script)
        Server->>Server: final_script = "\n\n".join(parts)
    else codeshare_uris empty
        Server->>Server: final_script = req.script
    end
    
    Server->>FridaMgr: spawn_and_run_with_payload(device_id,<br/>identifier, final_script)
    FridaMgr->>Frida: device.spawn(identifier)
    Frida-->>FridaMgr: pid
    FridaMgr->>Frida: device.attach(pid)
    Frida-->>FridaMgr: session
    FridaMgr->>FridaMgr: Generate session_id UUID
    FridaMgr->>FridaMgr: Wrap script with console forwarder
    FridaMgr->>Frida: session.create_script(wrapped_source)
    FridaMgr->>Frida: script.load()
    FridaMgr->>FridaMgr: Register on_message callback
    FridaMgr->>FridaMgr: Store in sessions/scripts/message_queues
    FridaMgr->>Frida: device.resume(pid)
    FridaMgr-->>Server: (session_id, pid, script_id)
    Server-->>Frontend: {session_id, pid, script_id}
```

**Sources:** [frida_ui/server.py:117-144](), [frida_ui/modules/codeshare.py:9-53](), [frida_ui/modules/frida_manager.py:290-319]()

The concatenation logic at [frida_ui/server.py:124-137]() fetches all CodeShare scripts sequentially, validates that each returns source code, appends them to a `parts` list, adds the user script if non-empty, and joins with double newlines. This allows multiple CodeShare scripts to be loaded in a single operation.

### Message Polling and Retrieval Flow

The frontend polls for messages every second to update the console:

```mermaid
sequenceDiagram
    participant Frontend as "Frontend<br/>pollMessages()"
    participant Server as "server.py<br/>/api/scripts/:id/messages"
    participant FridaMgr as "frida_manager.py<br/>list_script_messages()"
    participant MsgQueue as "message_queues<br/>dictionary"
    
    loop Every 1 second
        Frontend->>Server: GET /api/scripts/{script_id}/messages?clear=true
        Server->>FridaMgr: list_script_messages(script_id, clear=True)
        FridaMgr->>MsgQueue: Read with lock
        FridaMgr->>FridaMgr: Copy messages to list
        alt clear=True
            FridaMgr->>MsgQueue: Empty the queue
        end
        FridaMgr-->>Server: messages[]
        Server-->>Frontend: messages[]
        Frontend->>Frontend: Display in console
    end
    
    Note over MsgQueue: Messages appended by<br/>on_message callback<br/>(async, separate thread)
```

**Sources:** [frida_ui/modules/frida_manager.py:405-411](), [frida_ui/server.py:191-194]()

The `clear` parameter at [frida_ui/modules/frida_manager.py:409-410]() is critical for preventing memory leaks. The frontend always passes `clear=true` to empty the queue after retrieval. The lock at [frida_ui/modules/frida_manager.py:407]() ensures thread safety since the `on_message` callback appends to the same dictionary from a different thread.

### Device Addition and Verification Flow

Adding a remote device involves connection verification before tracking:

```mermaid
sequenceDiagram
    participant Frontend
    participant Server as "server.py<br/>/api/devices/remote"
    participant FridaMgr as "frida_manager.py<br/>add_remote_device()"
    participant DevMgr as "frida.get_device_manager()"
    participant Device as "Remote Device"
    
    Frontend->>Server: POST {host, port}
    Server->>FridaMgr: add_remote_device(host, port)
    FridaMgr->>FridaMgr: address = f"{host}:{port}"
    FridaMgr->>DevMgr: add_remote_device(address)
    DevMgr-->>FridaMgr: device
    
    FridaMgr->>Device: query_system_parameters()
    
    alt Connection successful
        Device-->>FridaMgr: parameters dict
        FridaMgr->>FridaMgr: Store in remote_devices[device.id]
        FridaMgr-->>Server: device_info dict
        Server-->>Frontend: 200 OK with device_info
    else Connection failed
        Device-->>FridaMgr: Exception
        FridaMgr->>DevMgr: remove_remote_device(address)
        FridaMgr-->>Server: FridaError
        Server-->>Frontend: 400 Bad Request
    end
```

**Sources:** [frida_ui/modules/frida_manager.py:27-56](), [frida_ui/server.py:46-53]()

The verification step at [frida_ui/modules/frida_manager.py:38-42]() calls `query_system_parameters()` immediately after adding the device. If this fails, the device is removed from the device manager before raising an exception, preventing invalid devices from appearing in the device list.

## Summary

The backend architecture achieves clean separation of concerns through three focused modules:

- **server.py**: Thin REST API layer with 15 endpoints, Pydantic validation, and consistent error handling
- **frida_manager.py**: Thread-safe Frida abstraction with session/script/message tracking, console forwarding, and lifecycle management
- **codeshare.py**: Isolated external integration for community script fetching

The singleton `FridaManager` instance maintains all state using dictionaries protected by a `threading.Lock`, enabling concurrent API requests and asynchronous Frida callbacks. The design allows the frontend to remain stateless while the backend coordinates between multiple sessions, scripts, and devices through UUID-based identifiers.

---

