<!-- source: DeepWiki mcp.deepwiki.com · repo adityatelange/frida-ui · page 7 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/server.py](frida_ui/server.py)
- [frida_ui/static/script.js](frida_ui/static/script.js)

</details>



This document provides a comprehensive reference for all REST API endpoints exposed by the Frida-UI backend server. The API is implemented using FastAPI and follows RESTful conventions for resource management. For information about how the frontend consumes these endpoints, see [Frontend Architecture](#3). For implementation details of the backend services that handle these requests, see [Backend Architecture](#4).

## API Overview

The Frida-UI server exposes a JSON-based REST API on port 8000 (configurable via `--port` flag). All endpoints except the root path return JSON responses. There is no authentication mechanism - the server is designed to run locally and communicate with local or remote Frida servers.

**Base URL**: `http://127.0.0.1:8000` (default, configurable via `--host` and `--port`)

**Content Type**: All POST/PUT/DELETE requests must include `Content-Type: application/json`

**Error Handling**: Errors return standard HTTP status codes (400, 404, 500) with JSON body containing a `detail` field describing the error.

Sources: [frida_ui/server.py:1-259]()

### API Endpoint Groups

```mermaid
graph TB
    subgraph "Device Management"
        GET_devices["GET /api/devices"]
        POST_remote["POST /api/devices/remote"]
        DELETE_remote["DELETE /api/devices/remote/:id"]
        GET_processes["GET /api/devices/:id/processes"]
        GET_apps["GET /api/devices/:id/apps"]
    end
    
    subgraph "Session Lifecycle"
        POST_attach["POST /api/attach"]
        POST_spawn["POST /api/spawn"]
        POST_spawn_run["POST /api/spawn_and_run"]
        GET_alive["GET /api/session/:id/alive"]
        POST_detach["POST /api/detach"]
    end
    
    subgraph "Script Management"
        POST_script["POST /api/script"]
        POST_codeshare["POST /api/codeshare/load"]
        GET_messages["GET /api/scripts/:id/messages"]
    end
    
    subgraph "Process Control"
        POST_kill["POST /api/kill"]
    end
    
    subgraph "Static Resources"
        GET_root["GET /"]
        GET_static["GET /static/*"]
    end
    
    Client[Frontend script.js]
    
    Client -->|Device Discovery| GET_devices
    Client -->|Add Remote| POST_remote
    Client -->|Remove Remote| DELETE_remote
    Client -->|List Apps| GET_apps
    Client -->|Session Creation| POST_attach
    Client -->|Session Creation| POST_spawn
    Client -->|Quick Start| POST_spawn_run
    Client -->|Polling Loop| GET_alive
    Client -->|Polling Loop| GET_messages
    Client -->|Script Injection| POST_script
    Client -->|Script Injection| POST_codeshare
    Client -->|Cleanup| POST_detach
    Client -->|Force Stop| POST_kill
```

Sources: [frida_ui/server.py:31-223](), [frida_ui/static/script.js:63-77]()

---

## Device Management Endpoints

These endpoints handle device enumeration, remote device connections, and application/process listing.

### GET /api/devices

List all available Frida devices (USB, network, local).

**Request**: None

**Response**: `200 OK`
```json
[
  {
    "id": "local",
    "name": "Local System",
    "type": "local",
    "icon": "[1, 2, 3, ...]",
    "parameters": {
      "platform": "linux",
      "arch": "x64",
      "os": {"name": "Linux", "version": "5.15.0"},
      "access": "full"
    },
    "can_disconnect": false
  },
  {
    "id": "192.168.1.100:27042",
    "name": "Android Device",
    "type": "remote",
    "icon": "[...]",
    "parameters": {
      "platform": "android",
      "arch": "arm64",
      "os": {"name": "Android", "version": "12"},
      "api-level": 31,
      "access": "jailed"
    },
    "can_disconnect": true
  }
]
```

**Response Fields**:
- `id`: Unique device identifier
- `name`: Human-readable device name
- `type`: Device type (`local`, `usb`, `remote`)
- `icon`: Raw RGBA byte array (16x16 pixels, 1024 bytes) as JSON array
- `parameters`: Device-specific metadata from Frida
- `can_disconnect`: Whether device can be removed via DELETE endpoint

Sources: [frida_ui/server.py:36-38](), [frida_ui/modules/frida_manager.py]()

---

### POST /api/devices/remote

Add a remote Frida server to the device list.

**Request**: `AddRemoteDeviceRequest`
```json
{
  "host": "192.168.1.100",
  "port": 27042
}
```

**Request Fields**:
- `host` (required): Hostname or IP address of the remote Frida server
- `port` (optional): Port number, defaults to `27042`

**Response**: `200 OK`
```json
{
  "id": "192.168.1.100:27042",
  "name": "Android Device",
  "type": "remote",
  "icon": "[...]",
  "parameters": {...},
  "can_disconnect": true
}
```

**Error Responses**:
- `400 Bad Request`: Connection failed or invalid host/port
  ```json
  {"detail": "unable to connect to remote frida-server at 192.168.1.100:27042"}
  ```

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/devices/remote \
  -H "Content-Type: application/json" \
  -d '{"host": "192.168.1.100", "port": 27042}'
```

Sources: [frida_ui/server.py:41-53](), [frida_ui/static/script.js:143-171]()

---

### DELETE /api/devices/remote/{device_id}

Remove a previously added remote device from tracking.

**Request**: URL parameter `device_id`

**Response**: `200 OK`
```json
{"ok": true}
```

**Error Responses**:
- `404 Not Found`: Device ID not found in remote devices registry
  ```json
  {"detail": "Remote device not found"}
  ```

**Example**:
```bash
curl -X DELETE http://127.0.0.1:8000/api/devices/remote/192.168.1.100:27042
```

Sources: [frida_ui/server.py:56-62](), [frida_ui/static/script.js:185-209]()

---

### GET /api/devices/{device_id}/processes

List all running processes on a device.

**Request**: URL parameter `device_id`

**Response**: `200 OK`
```json
[
  {
    "pid": 1234,
    "name": "com.example.app",
    "parameters": {}
  },
  {
    "pid": 5678,
    "name": "system_server",
    "parameters": {}
  }
]
```

**Error Responses**:
- `400 Bad Request`: Invalid device ID or device unavailable
  ```json
  {"detail": "Device not found: invalid_id"}
  ```

**Example**:
```bash
curl http://127.0.0.1:8000/api/devices/local/processes
```

Sources: [frida_ui/server.py:65-70]()

---

### GET /api/devices/{device_id}/apps

List all installed applications on a device.

**Request**: URL parameter `device_id`

**Response**: `200 OK`
```json
[
  {
    "identifier": "com.example.app",
    "name": "Example App",
    "pid": 1234,
    "parameters": {}
  },
  {
    "identifier": "com.another.app",
    "name": "Another App",
    "pid": 0,
    "parameters": {}
  }
]
```

**Response Fields**:
- `identifier`: Bundle ID or package name
- `name`: Human-readable application name
- `pid`: Process ID if currently running, `0` if not running
- `parameters`: App-specific metadata from Frida

**Example**:
```bash
curl http://127.0.0.1:8000/api/devices/local/apps
```

Sources: [frida_ui/server.py:73-78](), [frida_ui/static/script.js:264-304]()

---

## Session Lifecycle Endpoints

These endpoints manage the lifecycle of Frida instrumentation sessions - attaching to processes, spawning applications, and maintaining session state.

### Session Lifecycle Flow

```mermaid
sequenceDiagram
    participant C as "Client (script.js)"
    participant S as "Server (server.py)"
    participant FM as "FridaManager"
    participant FS as "frida-server"
    
    Note over C,FS: Scenario 1: Attach to Running Process
    C->>S: POST /api/attach<br/>{device_id, target}
    S->>FM: attach(device_id, target)
    FM->>FS: device.attach(pid)
    FS-->>FM: Session object
    FM-->>S: (session_id, pid)
    S-->>C: {session_id, pid}
    
    Note over C,FS: Scenario 2: Spawn Application
    C->>S: POST /api/spawn<br/>{device_id, identifier}
    S->>FM: spawn_and_attach(device_id, identifier)
    FM->>FS: device.spawn(identifier)
    FS-->>FM: pid (paused)
    FM->>FS: device.attach(pid)
    FM->>FS: device.resume(pid)
    FM-->>S: (session_id, pid)
    S-->>C: {session_id, pid}
    
    Note over C,FS: Scenario 3: Spawn + Run Script
    C->>S: POST /api/spawn_and_run<br/>{device_id, identifier, script, codeshare_uris}
    S->>FM: spawn_and_run_with_payload(...)
    FM->>FS: spawn + attach + create_script + resume
    FM-->>S: (session_id, pid, script_id)
    S-->>C: {session_id, pid, script_id}
    
    Note over C,FS: Monitor Session
    loop Every 1 second
        C->>S: GET /api/session/{session_id}/alive
        S->>FM: is_session_alive(session_id)
        FM-->>S: {alive: true/false}
        S-->>C: {alive: true/false}
    end
    
    Note over C,FS: Cleanup
    C->>S: POST /api/detach<br/>{session_id}
    S->>FM: detach(session_id)
    FM->>FS: session.detach()
    FM-->>S: ok
    S-->>C: {ok: true}
```

Sources: [frida_ui/server.py:81-223](), [frida_ui/static/script.js:591-751]()

---

### POST /api/attach

Attach to a running process on the device.

**Request**: `AttachRequest`
```json
{
  "device_id": "local",
  "target": "1234"
}
```

**Request Fields**:
- `device_id` (required): Device identifier from GET /api/devices
- `target` (required): Process ID (numeric string) or process name

**Response**: `200 OK`
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "pid": 1234
}
```

**Error Responses**:
- `400 Bad Request`: Process not found or attach failed
  ```json
  {"detail": "Failed to attach: process not found"}
  ```

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/attach \
  -H "Content-Type: application/json" \
  -d '{"device_id": "local", "target": "com.example.app"}'
```

Sources: [frida_ui/server.py:81-92](), [frida_ui/static/script.js:591-634]()

---

### POST /api/spawn

Spawn an installed application and attach to it in suspended state.

**Request**: `SpawnRequest`
```json
{
  "device_id": "local",
  "identifier": "com.example.app"
}
```

**Request Fields**:
- `device_id` (required): Device identifier
- `identifier` (required): Bundle ID (iOS) or package name (Android)

**Response**: `200 OK`
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "pid": 5678
}
```

**Behavior**: The process is spawned in a **paused state** and automatically resumed after attachment. No script is injected by this endpoint.

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/spawn \
  -H "Content-Type: application/json" \
  -d '{"device_id": "local", "identifier": "com.example.app"}'
```

Sources: [frida_ui/server.py:95-107](), [frida_ui/static/script.js:636-665]()

---

### POST /api/spawn_and_run

Spawn an application, inject script(s), and resume execution in a single operation.

**Request**: `SpawnAndRunRequest`
```json
{
  "device_id": "local",
  "identifier": "com.example.app",
  "script": "console.log('Hello from user script');",
  "codeshare_uris": [
    "owner/frida-script-example",
    "another-owner/android-ssl-pinning-bypass"
  ]
}
```

**Request Fields**:
- `device_id` (required): Device identifier
- `identifier` (required): Application bundle ID/package name
- `script` (optional): JavaScript code to inject
- `codeshare_uris` (optional): Array of CodeShare URIs to fetch and concatenate

**Script Execution Order**:
1. All CodeShare scripts are fetched and concatenated in array order
2. User-provided `script` is appended to the end
3. Combined payload is wrapped with console forwarding wrapper
4. Final script is injected before process resumes

**Response**: `200 OK`
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "pid": 5678,
  "script_id": "script-uuid-1234"
}
```

**Error Responses**:
- `400 Bad Request`: Spawn failed, script compilation error, or CodeShare fetch failed
  ```json
  {"detail": "Script source not found on codeshare for uri: invalid/script"}
  ```

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/spawn_and_run \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "local",
    "identifier": "com.example.app",
    "script": "console.log(\"Injected\");",
    "codeshare_uris": ["owner/ssl-bypass"]
  }'
```

Sources: [frida_ui/server.py:110-144](), [frida_ui/static/script.js:667-701]()

---

### GET /api/session/{session_id}/alive

Check if a session's target process is still running.

**Request**: URL parameter `session_id`

**Response**: `200 OK`
```json
{"alive": true}
```

or

```json
{"alive": false}
```

**Usage**: The frontend polls this endpoint every 1 second to detect process termination and update UI state accordingly.

**Error Responses**:
- `400 Bad Request`: Unknown session ID
  ```json
  {"detail": "Session not found: invalid-session-id"}
  ```

**Example**:
```bash
curl http://127.0.0.1:8000/api/session/550e8400-e29b-41d4-a716-446655440000/alive
```

Sources: [frida_ui/server.py:147-154](), [frida_ui/static/script.js:794-810]()

---

### POST /api/detach

Detach from an active session, cleaning up resources.

**Request**: `DetachRequest`
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response**: `200 OK`
```json
{"ok": true}
```

**Behavior**: 
- Detaches the Frida session from the target process
- Removes session from internal tracking
- Clears associated message queues
- Process continues running after detach

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/detach \
  -H "Content-Type: application/json" \
  -d '{"session_id": "550e8400-e29b-41d4-a716-446655440000"}'
```

Sources: [frida_ui/server.py:197-207](), [frida_ui/static/script.js:703-722]()

---

## Script Management Endpoints

These endpoints handle script injection and message retrieval from injected scripts.

### Script Message Flow

```mermaid
graph LR
    subgraph "Target Process"
        JS["Injected JavaScript<br/>console.log()"]
        Wrapper["Console Wrapper<br/>send({__console: {...}})"]
    end
    
    subgraph "FridaManager (server-side)"
        Callback["on_message callback"]
        Queue["message_queues[script_id]"]
    end
    
    subgraph "Client Polling"
        Poll["GET /api/scripts/:id/messages"]
        Console["Console UI Display"]
    end
    
    JS -->|"intercepts"| Wrapper
    Wrapper -->|"frida.send()"| Callback
    Callback -->|"append"| Queue
    Poll -->|"fetch & clear"| Queue
    Queue -->|"messages array"| Console
```

Sources: [frida_ui/modules/frida_manager.py](), [frida_ui/static/script.js:789-872]()

---

### POST /api/script

Create and load a script into an existing session.

**Request**: `ScriptRequest`
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "script": "console.log('Runtime injection');\nInterceptor.attach(...);"
}
```

**Request Fields**:
- `session_id` (required): Active session ID from attach/spawn endpoints
- `script` (required): JavaScript code to inject

**Response**: `200 OK`
```json
{
  "script_id": "script-uuid-5678"
}
```

**Behavior**: The script is wrapped with a console forwarding wrapper before injection. All `console.log()`, `console.warn()`, `console.error()` calls are intercepted and sent as Frida messages.

**Error Responses**:
- `400 Bad Request`: Session not found or script compilation error
  ```json
  {"detail": "Script compilation failed: SyntaxError at line 5"}
  ```

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/script \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "script": "console.log(\"Injected at runtime\");"
  }'
```

Sources: [frida_ui/server.py:157-168](), [frida_ui/static/script.js:753-784]()

---

### POST /api/codeshare/load

Fetch a script from codeshare.frida.re and inject it into a session.

**Request**: `CodeShareRequest`
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "uri": "owner/script-slug"
}
```

**Request Fields**:
- `session_id` (required): Active session ID
- `uri` (required): CodeShare URI in `owner/slug` format or full URL

**Supported URI Formats**:
- `owner/script-slug`
- `https://codeshare.frida.re/owner/script-slug`
- `/owner/script-slug`
- `@owner/script-slug`

**Response**: `200 OK`
```json
{
  "script_id": "script-uuid-9012"
}
```

**Error Responses**:
- `400 Bad Request`: Invalid URI or script not found on CodeShare
  ```json
  {"detail": "Script source not found on codeshare for uri: invalid/script"}
  ```
- `500 Internal Server Error`: Network error fetching from codeshare.frida.re

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/codeshare/load \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "uri": "owner/android-ssl-unpinning"
  }'
```

Sources: [frida_ui/server.py:171-188](), [frida_ui/modules/codeshare.py]()

---

### GET /api/scripts/{script_id}/messages

Retrieve queued messages from an injected script.

**Request**: 
- URL parameter: `script_id`
- Query parameter: `clear` (optional, boolean, default: `false`)

**Response**: `200 OK`
```json
[
  {
    "message": {
      "type": "send",
      "payload": {
        "__console": {
          "level": "log",
          "payload": ["Hello", "from", "script"]
        }
      }
    }
  },
  {
    "message": {
      "type": "error",
      "description": "TypeError: Cannot read property 'x' of undefined",
      "stack": "at <eval>:5:10\n...",
      "fileName": "<eval>",
      "lineNumber": 5,
      "columnNumber": 10
    }
  }
]
```

**Query Parameters**:
- `clear=true`: Clear the message queue after retrieval (default behavior in frontend)
- `clear=false`: Retrieve messages without clearing queue

**Message Types**:
| Type | Description | Fields |
|------|-------------|--------|
| `send` | User-initiated message via `send()` | `payload` |
| `log` | Frida internal log | `payload` (string) |
| `error` | Runtime error in script | `description`, `stack`, `fileName`, `lineNumber` |

**Console Forwarding Format**: Messages from `console.log()`, `console.warn()`, `console.error()` are wrapped:
```json
{
  "type": "send",
  "payload": {
    "__console": {
      "level": "log",
      "payload": ["arg1", "arg2", "arg3"]
    }
  }
}
```

**Example**:
```bash
# Fetch and clear messages
curl http://127.0.0.1:8000/api/scripts/script-uuid-5678/messages?clear=true

# Fetch without clearing
curl http://127.0.0.1:8000/api/scripts/script-uuid-5678/messages?clear=false
```

Sources: [frida_ui/server.py:191-194](), [frida_ui/static/script.js:818-847]()

---

## Process Control Endpoints

### POST /api/kill

Forcefully terminate a process on the device.

**Request**: `KillRequest`
```json
{
  "device_id": "local",
  "pid": 1234
}
```

**Request Fields**:
- `device_id` (required): Device identifier
- `pid` (required): Process ID to terminate

**Response**: `200 OK`
```json
{"ok": true}
```

**Behavior**:
- Sends SIGKILL to the process (on Unix-like systems)
- Terminates process immediately without cleanup
- Any active sessions attached to this PID become invalid

**Error Responses**:
- `400 Bad Request`: Process not found or insufficient permissions
  ```json
  {"detail": "Failed to kill process 1234: permission denied"}
  ```

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/kill \
  -H "Content-Type: application/json" \
  -d '{"device_id": "local", "pid": 1234}'
```

Sources: [frida_ui/server.py:210-222](), [frida_ui/static/script.js:724-751]()

---

## Request/Response Models

The API uses Pydantic models for request validation and response serialization. All models are defined in [frida_ui/server.py]().

### Request Models Summary

| Model | Fields | Used By |
|-------|--------|---------|
| `AddRemoteDeviceRequest` | `host: str`, `port: int` | POST /api/devices/remote |
| `AttachRequest` | `device_id: str`, `target: str` | POST /api/attach |
| `SpawnRequest` | `device_id: str`, `identifier: str` | POST /api/spawn |
| `SpawnAndRunRequest` | `device_id: str`, `identifier: str`, `script: str`, `codeshare_uris: List[str]` | POST /api/spawn_and_run |
| `ScriptRequest` | `session_id: str`, `script: str` | POST /api/script |
| `CodeShareRequest` | `session_id: str`, `uri: str` | POST /api/codeshare/load |
| `DetachRequest` | `session_id: str` | POST /api/detach |
| `KillRequest` | `device_id: str`, `pid: int` | POST /api/kill |

Sources: [frida_ui/server.py:41-213]()

---

## Error Handling

All endpoints follow consistent error response patterns:

### Error Response Format

```json
{
  "detail": "Human-readable error message"
}
```

### HTTP Status Codes

| Code | Meaning | Common Causes |
|------|---------|---------------|
| `200` | Success | Request completed successfully |
| `400` | Bad Request | Invalid parameters, device/session not found, Frida operation failed |
| `404` | Not Found | Remote device not found (DELETE endpoint only) |
| `500` | Internal Server Error | Unexpected server error, network issues with CodeShare |

### FridaError Exception

Most backend errors originate from the `FridaError` exception raised by `FridaManager`. These are caught and converted to `400 Bad Request` responses.

**Example Error Scenarios**:
- Attaching to non-existent process: `"Failed to attach: process not found"`
- Invalid device ID: `"Device not found: invalid_id"`
- Script compilation error: `"Script compilation failed: SyntaxError at line 5"`
- CodeShare fetch failure: `"Script source not found on codeshare for uri: invalid/script"`

Sources: [frida_ui/server.py:52-53, 69-70, 77-78, 91-92, 106-107, 143-144, 153-154, 167-168, 185-188, 206-207, 221-222](), [frida_ui/modules/frida_manager.py]()

---

## Complete API Endpoint Reference Table

| Method | Path | Purpose | Request Body | Response |
|--------|------|---------|--------------|----------|
| GET | `/` | Serve index.html | - | HTML file |
| GET | `/static/*` | Serve static assets | - | File |
| GET | `/api/devices` | List all devices | - | Device[] |
| POST | `/api/devices/remote` | Add remote device | `{host, port}` | Device |
| DELETE | `/api/devices/remote/:id` | Remove remote device | - | `{ok}` |
| GET | `/api/devices/:id/processes` | List processes | - | Process[] |
| GET | `/api/devices/:id/apps` | List applications | - | Application[] |
| POST | `/api/attach` | Attach to process | `{device_id, target}` | `{session_id, pid}` |
| POST | `/api/spawn` | Spawn and attach | `{device_id, identifier}` | `{session_id, pid}` |
| POST | `/api/spawn_and_run` | Spawn + inject + run | `{device_id, identifier, script, codeshare_uris}` | `{session_id, pid, script_id}` |
| GET | `/api/session/:id/alive` | Check session liveness | - | `{alive}` |
| POST | `/api/script` | Inject script | `{session_id, script}` | `{script_id}` |
| POST | `/api/codeshare/load` | Load CodeShare script | `{session_id, uri}` | `{script_id}` |
| GET | `/api/scripts/:id/messages` | Get script messages | Query: `clear` | Message[] |
| POST | `/api/detach` | Detach session | `{session_id}` | `{ok}` |
| POST | `/api/kill` | Kill process | `{device_id, pid}` | `{ok}` |

Sources: [frida_ui/server.py:31-223]()

---

## Example Workflow: Complete Session with Script Injection

This example demonstrates a complete workflow from device selection to script execution:

```bash
# 1. List available devices
curl http://127.0.0.1:8000/api/devices

# 2. List apps on selected device
curl http://127.0.0.1:8000/api/devices/local/apps

# 3. Spawn app with script and CodeShare queue
curl -X POST http://127.0.0.1:8000/api/spawn_and_run \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "local",
    "identifier": "com.example.app",
    "script": "console.log(\"User script loaded\");",
    "codeshare_uris": ["owner/ssl-bypass", "owner/root-detection"]
  }'
# Response: {"session_id": "abc123", "pid": 5678, "script_id": "def456"}

# 4. Poll for messages
curl "http://127.0.0.1:8000/api/scripts/def456/messages?clear=true"

# 5. Inject additional runtime script
curl -X POST http://127.0.0.1:8000/api/script \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "abc123",
    "script": "console.log(\"Runtime injection\");"
  }'
# Response: {"script_id": "ghi789"}

# 6. Check session is alive
curl http://127.0.0.1:8000/api/session/abc123/alive
# Response: {"alive": true}

# 7. Detach when done
curl -X POST http://127.0.0.1:8000/api/detach \
  -H "Content-Type: application/json" \
  -d '{"session_id": "abc123"}'
# Response: {"ok": true}
```

Sources: [frida_ui/server.py:31-223](), [frida_ui/static/script.js:667-872]()

---

