<!-- source: DeepWiki mcp.deepwiki.com · repo adityatelange/frida-ui · page 5 Core Workflows · fetched 2026-11-16 -->

# Core Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/modules/frida_manager.py](frida_ui/modules/frida_manager.py)
- [frida_ui/server.py](frida_ui/server.py)
- [frida_ui/static/script.js](frida_ui/static/script.js)

</details>



## Purpose and Scope

This page describes the end-to-end operational flows in frida-ui, showing how user actions trigger coordinated interactions between the browser frontend, FastAPI backend, and Frida instrumentation layer. Each workflow section details the complete request-response cycle, state transitions, and component interactions required to accomplish common instrumentation tasks.

For detailed information about specific subsystems, see:
- Device enumeration and remote device management: [Device and Application Discovery](#5.1)
- Session creation, attachment, and termination: [Session Lifecycle Management](#5.2)
- Script creation and injection mechanics: [Script Injection and Execution](#5.3)
- Console output and message queuing: [Message Handling and Console Output](#5.4)
- CodeShare URI management: [CodeShare Queue System](#5.5)

## Workflow Categories

Frida-ui workflows fall into five primary categories:

| Category | User Operations | Frontend Entry Points | Backend Endpoints |
|----------|----------------|----------------------|-------------------|
| **Device Discovery** | Select device, add remote device, disconnect | `loadDevices()`, `addRemoteDevice()` | `GET /api/devices`, `POST /api/devices/remote` |
| **Application Discovery** | Browse apps, search, select app | `loadApps()`, `selectApp()` | `GET /api/devices/{id}/apps` |
| **Session Management** | Attach, spawn, spawn & run, detach, kill | `doAttach()`, `doSpawn()`, `doSpawnAndRun()` | `POST /api/attach`, `POST /api/spawn`, `POST /api/spawn_and_run` |
| **Script Execution** | Load script, run script, load from file | `runScript()`, `loadCodeshareSequence()` | `POST /api/script`, `POST /api/codeshare/load` |
| **Real-time Monitoring** | View console output, check session status | `pollMessages()`, `logConsole()` | `GET /api/session/{id}/alive`, `GET /api/scripts/{id}/messages` |

Sources: [frida_ui/static/script.js:1-1405](), [frida_ui/server.py:1-259]()

## User Action to Code Entity Mapping

```mermaid
graph TB
    subgraph "User Actions"
        UA1["Click 'Refresh Devices'"]
        UA2["Click 'Attach'"]
        UA3["Click 'Spawn'"]
        UA4["Click 'Spawn & Run'"]
        UA5["Click 'Run Script'"]
        UA6["Select Application"]
    end
    
    subgraph "Frontend Functions (script.js)"
        FN1["loadDevices()"]
        FN2["doAttach()"]
        FN3["doSpawn()"]
        FN4["doSpawnAndRun()"]
        FN5["runScript()"]
        FN6["selectApp(app)"]
    end
    
    subgraph "API Endpoints (server.py)"
        EP1["GET /api/devices"]
        EP2["POST /api/attach"]
        EP3["POST /api/spawn"]
        EP4["POST /api/spawn_and_run"]
        EP5["POST /api/script"]
        EP6["GET /api/devices/{id}/apps"]
    end
    
    subgraph "FridaManager Methods (frida_manager.py)"
        FM1["list_devices()"]
        FM2["attach(device_id, target)"]
        FM3["spawn_and_attach(device_id, identifier)"]
        FM4["spawn_and_run_with_payload(...)"]
        FM5["create_script(session_id, script)"]
        FM6["list_applications(device_id)"]
    end
    
    subgraph "Frida Python Library"
        FR1["frida.enumerate_devices()"]
        FR2["device.attach(pid)"]
        FR3["device.spawn(identifier)"]
        FR4["session.create_script(source)"]
        FR5["device.enumerate_applications()"]
    end
    
    UA1 --> FN1
    UA2 --> FN2
    UA3 --> FN3
    UA4 --> FN4
    UA5 --> FN5
    UA6 --> FN6
    
    FN1 -->|"apiCall()"| EP1
    FN2 -->|"apiCall()"| EP2
    FN3 -->|"apiCall()"| EP3
    FN4 -->|"apiCall()"| EP4
    FN5 -->|"apiCall()"| EP5
    FN6 -->|"apiCall()"| EP6
    
    EP1 --> FM1
    EP2 --> FM2
    EP3 --> FM3
    EP4 --> FM4
    EP5 --> FM5
    EP6 --> FM6
    
    FM1 --> FR1
    FM2 --> FR2
    FM3 --> FR3
    FM4 --> FR4
    FM5 --> FR4
    FM6 --> FR5
```

**Diagram: User Action to Code Entity Mapping**

This diagram shows the complete call chain from user interaction to Frida library invocation, bridging the UI layer with the instrumentation layer.

Sources: [frida_ui/static/script.js:213-304](), [frida_ui/static/script.js:591-784](), [frida_ui/server.py:36-223](), [frida_ui/modules/frida_manager.py:83-403]()

## Request-Response Flow Pattern

All workflows follow a consistent pattern for communication between tiers:

```mermaid
sequenceDiagram
    participant User
    participant DOM as "DOM Elements<br/>(els.*)"
    participant Handler as "Event Handler<br/>(do* functions)"
    participant API as "apiCall()<br/>helper"
    participant FastAPI as "FastAPI Endpoint<br/>(@app.post/get)"
    participant FridaMgr as "FridaManager<br/>instance"
    participant State as "Global State<br/>(appSessions, etc)"
    
    User->>DOM: Clicks button/selects item
    DOM->>Handler: Triggers onclick handler
    Handler->>Handler: setLoading(btn, true)
    Handler->>API: apiCall(endpoint, method, body)
    API->>FastAPI: HTTP Request + JSON payload
    FastAPI->>FridaMgr: Calls method with parameters
    FridaMgr->>FridaMgr: Executes Frida operations
    FridaMgr-->>FastAPI: Returns result/raises FridaError
    FastAPI-->>API: JSON response / HTTPException
    API-->>Handler: Parsed JSON / Error
    Handler->>State: Updates appSessions/selectedApp
    Handler->>DOM: Updates UI elements
    Handler->>Handler: setLoading(btn, false)
```

**Diagram: Standard Request-Response Flow**

Sources: [frida_ui/static/script.js:80-93](), [frida_ui/static/script.js:562-587](), [frida_ui/server.py:86-223]()

### Error Handling Pattern

Every workflow follows this error handling convention:

1. **Frontend**: Wraps API calls in `try-catch` blocks
2. **API Helper**: The `apiCall()` function at [frida_ui/static/script.js:80-93]() extracts error messages from HTTP responses
3. **Backend**: Catches `FridaError` exceptions and converts them to `HTTPException` with status code 400
4. **Display**: Errors are shown via `alert()` or logged to console via `logConsole('Error', message)`

Sources: [frida_ui/static/script.js:591-633](), [frida_ui/server.py:86-92](), [frida_ui/modules/frida_manager.py:12-13]()

## State Management Across Workflows

```mermaid
stateDiagram-v2
    [*] --> NoDevice: Initial Load
    NoDevice --> DeviceSelected: loadDevices() + select
    DeviceSelected --> AppListLoaded: loadApps()
    AppListLoaded --> AppSelected: selectApp(app)
    
    AppSelected --> AttachedSession: doAttach() / doSpawn()
    AppSelected --> SpawnedWithScript: doSpawnAndRun()
    
    AttachedSession --> ScriptLoaded: runScript()
    SpawnedWithScript --> ScriptLoaded: [script auto-loaded]
    
    ScriptLoaded --> Polling: startSession() → pollMessages()
    Polling --> Polling: Every 1000ms
    Polling --> SessionEnded: Process killed / detached
    
    SessionEnded --> AppSelected: Process restarted
    AppSelected --> NoApp: deselectApp()
    NoApp --> AppSelected: selectApp(different_app)
    
    note right of Polling
        appSession.pollInterval
        Checks alive status
        Fetches messages
    end note
    
    note right of AppSelected
        appSessions[identifier]
        Session state persisted
        per-app basis
    end note
```

**Diagram: Application State Transitions**

The global state variables manage workflow progression:

| State Variable | Scope | Purpose | Persistence |
|---------------|-------|---------|-------------|
| `els.devices.value` | Global | Currently selected device ID | `localStorage[SELECTED_DEVICE_KEY]` |
| `selectedApp` | Global | Currently selected application object | `localStorage[SELECTED_APP_KEY]` |
| `appSessions[identifier]` | Per-app | Session ID, script IDs, console log, poll interval | Memory (cleared on detach) |
| `allApps[]` | Device | All applications on selected device | Memory (refreshed per device) |
| `codeshareQueue[]` | Global | Queued CodeShare URIs | `localStorage[QUEUE_KEY]` |

Sources: [frida_ui/static/script.js:3-16](), [frida_ui/static/script.js:103-119](), [frida_ui/static/script.js:341-505]()

## Button State Management

The UI adapts based on application and session state:

```mermaid
graph TB
    subgraph "UI State Determination"
        Check["updateSessionUI()"]
    end
    
    subgraph "Conditions"
        HasSession["appSession &&<br/>appSession.sessionId"]
        HasPID["selectedApp.pid"]
    end
    
    subgraph "Button Visibility"
        AttachBtn["attachBtn.hidden = false"]
        SpawnBtn["spawnBtn.hidden = false"]
        DetachBtn["detachBtn.hidden = false"]
        KillBtn["killBtn.hidden = false"]
        SpawnRunBtn["spawnRunBtn.hidden = false"]
    end
    
    Check --> HasSession
    
    HasSession -->|"true"| DetachBtn
    HasSession -->|"true"| HideOthers1["Hide: attach, spawn,<br/>kill, spawnRun"]
    
    HasSession -->|"false"| SpawnRunBtn
    HasSession -->|"false"| HasPID
    
    HasPID -->|"true"| AttachBtn
    HasPID -->|"true"| KillBtn
    HasPID -->|"true"| HideSpawn["Hide: spawn"]
    
    HasPID -->|"false"| SpawnBtn
    HasPID -->|"false"| HideAttachKill["Hide: attach, kill"]
```

**Diagram: Button State Logic**

The `updateSessionUI()` function at [frida_ui/static/script.js:536-560]() determines which action buttons are visible based on two key conditions:
1. Whether an active session exists (`appSession.sessionId !== null`)
2. Whether the selected app has a running process (`selectedApp.pid !== null`)

Sources: [frida_ui/static/script.js:536-560]()

## Polling Mechanism

The `pollMessages()` function runs continuously during active sessions:

```mermaid
sequenceDiagram
    participant Poll as "pollMessages()"
    participant Session as "Session Alive API"
    participant Messages as "Script Messages API"
    participant State as "appSession"
    participant Console as "Console Output"
    
    loop Every 1000ms
        Poll->>Session: GET /api/session/{id}/alive
        Session-->>Poll: {alive: true/false}
        
        alt Session dead
            Poll->>State: Clear sessionId, scriptIds
            Poll->>Poll: clearTimeout(pollInterval)
            Poll->>Console: Log "Session ended"
        else Session alive
            loop For each scriptId
                Poll->>Messages: GET /api/scripts/{id}/messages?clear=true
                Messages-->>Poll: Array of message objects
                Poll->>Poll: Parse message types
                Poll->>Console: logConsole(level, text)
                Poll->>State: Append to consoleLog[]
            end
            Poll->>State: Set pollInterval = setTimeout(pollMessages, 1000)
        end
    end
```

**Diagram: Real-time Polling Loop**

The polling mechanism serves two purposes:
1. **Liveness checking**: Verifies the target process still exists via `is_session_alive()` at [frida_ui/modules/frida_manager.py:413-431]()
2. **Message fetching**: Retrieves queued messages from `message_queues[script_id]` at [frida_ui/modules/frida_manager.py:405-411]()

The `clear=true` parameter ensures messages are removed from the server-side queue after being fetched, preventing duplicate delivery.

Sources: [frida_ui/static/script.js:789-872](), [frida_ui/server.py:147-154](), [frida_ui/server.py:191-194](), [frida_ui/modules/frida_manager.py:405-431]()

## Workflow Coordination Helpers

Several helper functions coordinate workflow execution:

### Session Management Helpers

| Function | Purpose | Returns | Location |
|----------|---------|---------|----------|
| `getCurrentAppSession()` | Retrieves session state for selected app | `appSession` object or `null` | [frida_ui/static/script.js:103-106]() |
| `ensureAppSession()` | Creates session state if it doesn't exist | `appSession` object | [frida_ui/static/script.js:108-119]() |
| `startSession(sid, name, pid)` | Initializes session and starts polling | `void` | [frida_ui/static/script.js:524-533]() |

### UI State Helpers

| Function | Purpose | Effect | Location |
|----------|---------|--------|----------|
| `updateSessionUI()` | Updates button visibility | Shows/hides attach/spawn/detach/kill buttons | [frida_ui/static/script.js:536-560]() |
| `setLoading(btn, loading, text)` | Shows loading spinner | Disables button, shows spinner | [frida_ui/static/script.js:563-587]() |
| `logConsole(source, text)` | Adds message to console | Appends to DOM and `consoleLog[]` | [frida_ui/static/script.js:874-895]() |

### Application Selection

The `selectApp()` function at [frida_ui/static/script.js:341-352]() handles:
1. **Stopping previous polling**: Clears `pollInterval` for the previously selected app
2. **Persistence**: Saves selection to `localStorage[SELECTED_APP_KEY]`
3. **State restoration**: Calls `restoreConsoleForApp()` to reload cached console output
4. **UI update**: Calls `renderApps()` to highlight the selected app in the list
5. **Polling resumption**: Restarts `pollMessages()` if an active session exists

Sources: [frida_ui/static/script.js:103-521]()

## Asynchronous Operations

All Frida operations are asynchronous, requiring careful coordination:

### Auto-attach Pattern

Several operations auto-attach if no session exists:

```javascript
// From runScript() and loadCodeshareSequence()
if (!appSession || !appSession.sessionId) {
    if (selectedApp.pid) await doAttach();
    else await doSpawn();
}
```

This pattern appears in:
- `runScript()` at [frida_ui/static/script.js:757-767]()
- `loadCodeshareSequence()` at [frida_ui/static/script.js:1046-1055]()

### Loading State Management

The `setLoading()` function provides three modes:

1. **Button with text**: `setLoading(btn, true, "Attaching...")`
2. **Spinner only**: `setLoading(btn, true, null)` - adds `spinner-only` class
3. **Restore**: `setLoading(btn, false)` - restores original button text

Sources: [frida_ui/static/script.js:563-587]()

## Thread Safety in Backend

The `FridaManager` class uses a `threading.Lock` to synchronize access to shared state:

```python
# Initialization
self.lock = threading.Lock()

# Usage in add_remote_device()
with self.lock:
    self.remote_devices[device.id] = device_info

# Usage in on_message callback
with self.lock:
    self.message_queues[script_id].append(entry)
```

The lock protects:
- `self.sessions` - Active session dictionary
- `self.scripts` - Loaded scripts dictionary
- `self.message_queues` - Message buffers per script
- `self.remote_devices` - Remote device tracking

This ensures thread-safe access when:
1. HTTP request handlers modify session state
2. Frida's `on_message()` callbacks append to message queues asynchronously
3. Multiple concurrent API requests access device/session state

Sources: [frida_ui/modules/frida_manager.py:19-26](), [frida_ui/modules/frida_manager.py:52-54](), [frida_ui/modules/frida_manager.py:396-398]()

## Workflow-Specific State Transitions

### Device Selection Workflow

When a device is selected via `els.devices.onchange`:

1. Save device ID to `localStorage[SELECTED_DEVICE_KEY]` at [frida_ui/static/script.js:1294]()
2. Call `updateDisconnectButton()` to show/hide disconnect button at [frida_ui/static/script.js:1295]()
3. Call `loadApps()` to fetch applications for the new device at [frida_ui/static/script.js:1296]()
4. Update device info panel via `updateDeviceInfo()` at [frida_ui/static/script.js:271]()

### Application Selection Workflow

The `selectApp(app, persist)` function coordinates:

```mermaid
flowchart TD
    Start["selectApp(app, persist=true)"] --> CheckPrev["Previous app selected?"]
    CheckPrev -->|"Yes"| StopPoll["clearTimeout(prevSession.pollInterval)"]
    CheckPrev -->|"No"| Continue
    StopPoll --> Continue["continueSelectApp(app, persist)"]
    Continue --> UpdateState["selectedApp = app"]
    UpdateState --> Persist["Save to localStorage"]
    Persist --> RenderUI["renderApps() - highlight selection"]
    RenderUI --> ShowSession["Show sessionView, hide emptyState"]
    ShowSession --> RestoreConsole["restoreConsoleForApp()"]
    RestoreConsole --> UpdateButtons["updateSessionUI()"]
    UpdateButtons --> CheckActive["Active session exists?"]
    CheckActive -->|"Yes"| ResumePoll["pollMessages()"]
    CheckActive -->|"No"| End["End"]
    ResumePoll --> End
```

**Diagram: Application Selection Flow**

Sources: [frida_ui/static/script.js:341-505]()

### Session Creation Workflows

Three distinct session creation paths exist:

| Operation | API Endpoint | FridaManager Method | Process State After | Script Loaded? |
|-----------|-------------|---------------------|---------------------|----------------|
| **Attach** | `POST /api/attach` | `attach(device_id, target)` | Already running | No |
| **Spawn** | `POST /api/spawn` | `spawn_and_attach(device_id, identifier)` | Spawned, resumed, running | No |
| **Spawn & Run** | `POST /api/spawn_and_run` | `spawn_and_run_with_payload(...)` | Spawned, script injected, resumed | Yes |

The key difference in "Spawn & Run":
1. Process spawned in **paused** state at [frida_ui/modules/frida_manager.py:297]()
2. Script created and loaded **before** resume at [frida_ui/modules/frida_manager.py:310]()
3. Process resumed **after** script injection at [frida_ui/modules/frida_manager.py:312]()

This ensures the instrumentation script is active from the first instruction of the target process.

Sources: [frida_ui/static/script.js:591-701](), [frida_ui/server.py:86-144](), [frida_ui/modules/frida_manager.py:199-319]()

## Console Forwarding Mechanism

Scripts injected by frida-ui have their `console.log()` calls intercepted:

```mermaid
sequenceDiagram
    participant Script as "Injected Script<br/>(target process)"
    participant Wrapper as "Console Wrapper<br/>(frida_manager.py:371-388)"
    participant Callback as "on_message()<br/>(frida_manager.py:394-399)"
    participant Queue as "message_queues[script_id]"
    participant Poll as "pollMessages()"
    participant UI as "Console Output"
    
    Script->>Wrapper: console.log("Hello")
    Wrapper->>Wrapper: Serialize arguments
    Wrapper->>Callback: send({__console: {level: 'log', payload: [...]}})
    Callback->>Queue: Append message with lock
    
    Poll->>Queue: GET /api/scripts/{id}/messages?clear=true
    Queue-->>Poll: Array of messages
    Poll->>Poll: Check for __console payload
    Poll->>UI: logConsole('LOG', 'Hello')
```

**Diagram: Console Log Forwarding**

The console wrapper at [frida_ui/modules/frida_manager.py:371-388]() replaces `console.log`, `console.error`, `console.warn`, and `console.info` with custom implementations that:
1. Serialize all arguments safely
2. Send via Frida's `send()` with a special `__console` marker
3. Do **not** call the original console methods (prevents stdout pollution)

The frontend recognizes this format at [frida_ui/static/script.js:828-833]() and displays it with the appropriate log level.

Sources: [frida_ui/modules/frida_manager.py:359-403](), [frida_ui/static/script.js:818-847]()

## CodeShare Integration Workflow

The CodeShare queue enables batch script loading:

```mermaid
flowchart LR
    AddURI["addCodeshare()"] --> Validate["Validate URI format"]
    Validate --> Queue["codeshareQueue.push(uri)"]
    Queue --> Save["localStorage.setItem(QUEUE_KEY)"]
    Save --> Render["renderCodeshareQueue()"]
    
    User["User clicks<br/>'Spawn & Run'"] --> Collect["Collect editor script<br/>+ codeshare_uris"]
    Collect --> API["POST /api/spawn_and_run"]
    API --> Loop["For each URI:<br/>fetch_codeshare_script(uri)"]
    Loop --> Concat["Concatenate all scripts"]
    Concat --> Inject["spawn_and_run_with_payload()"]
```

**Diagram: CodeShare Queue Workflow**

The `doSpawnAndRun()` function at [frida_ui/static/script.js:667-701]() passes the entire `codeshareQueue` array to the backend, which:

1. Fetches each script from codeshare.frida.re via [frida_ui/modules/codeshare.py]()
2. Concatenates them with the editor script at [frida_ui/server.py:122-137]()
3. Injects the combined payload before process resume

The queue persists in localStorage and survives page reloads, but is **not** cleared after use (allowing repeated spawn operations with the same script set).

Sources: [frida_ui/static/script.js:667-679](), [frida_ui/static/script.js:994-1027](), [frida_ui/server.py:117-144]()

## Workflow Error Recovery

Common failure scenarios and recovery mechanisms:

| Scenario | Detection | Recovery | Code Location |
|----------|-----------|----------|---------------|
| **Session dies** | `GET /api/session/{id}/alive` returns `false` | Clear session state, stop polling, call `updateSessionUI()` | [frida_ui/static/script.js:796-807]() |
| **Device disconnects** | `FridaError` on API call | Show alert, call `loadDevices()` to refresh list | [frida_ui/static/script.js:256-258]() |
| **Script injection fails** | `FridaError` from `create_script()` | Log error to console, don't add to `scriptIds[]` | [frida_ui/static/script.js:772-780]() |
| **Attach fails (process not found)** | `FridaError` from `attach()` | Clear PID, reset session state, call `loadApps()` | [frida_ui/static/script.js:616-630]() |

The backend raises `FridaError` for all Frida-related failures, which FastAPI converts to HTTP 400 responses. The frontend's `apiCall()` helper extracts the error message and throws a JavaScript `Error`, which workflows catch and display via `alert()` or `logConsole()`.

Sources: [frida_ui/static/script.js:80-93](), [frida_ui/static/script.js:591-750](), [frida_ui/server.py:86-92](), [frida_ui/modules/frida_manager.py:12-13]()

---

