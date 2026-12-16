<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Tauri Integration · fetched 2026-11-12 -->

# Tauri Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/bun.lock](frontend/bun.lock)
- [frontend/package.json](frontend/package.json)
- [frontend/src-tauri/Cargo.lock](frontend/src-tauri/Cargo.lock)
- [frontend/src-tauri/Cargo.toml](frontend/src-tauri/Cargo.toml)
- [frontend/src-tauri/capabilities/default.json](frontend/src-tauri/capabilities/default.json)
- [frontend/src-tauri/hooks.nsh](frontend/src-tauri/hooks.nsh)
- [frontend/src-tauri/src/backend.rs](frontend/src-tauri/src/backend.rs)
- [frontend/src-tauri/src/lib.rs](frontend/src-tauri/src/lib.rs)
- [frontend/src-tauri/src/system.rs](frontend/src-tauri/src/system.rs)
- [frontend/src/app/agent/components/agent-view/common-agent-area.tsx](frontend/src/app/agent/components/agent-view/common-agent-area.tsx)
- [frontend/src/root.tsx](frontend/src/root.tsx)

</details>



## Purpose and Scope

This document describes the **Tauri desktop application layer** that wraps the React frontend and manages the Python backend process lifecycle. Tauri serves as the native application shell, providing OS integration, window management, and inter-process communication between the frontend and backend services.

For information about the React frontend architecture and state management, see [Application Structure](#4.1). For backend service initialization and API endpoints, see [API Server](#3.3).

---

## System Overview

ValueCell uses Tauri 2.x to package the React frontend as a native desktop application. The Tauri layer is responsible for:

- **Process lifecycle management**: Spawning and monitoring the Python backend via `uv`
- **Platform integration**: Native dialogs, file system access, deep linking, auto-updates
- **Security**: Capability-based permission model for frontend access to system resources
- **Single-instance enforcement**: Preventing multiple app instances from running simultaneously

**Architecture Diagram**

```mermaid
graph TB
    subgraph "Tauri Runtime"
        LibRS["lib.rs<br/>Application Entry"]
        Backend["BackendManager<br/>backend.rs"]
        System["System Utilities<br/>system.rs"]
        
        LibRS --> Backend
        LibRS --> System
    end
    
    subgraph "Plugin System"
        Shell["tauri-plugin-shell<br/>Process spawning"]
        Store["tauri-plugin-store<br/>Persistent storage"]
        DeepLink["tauri-plugin-deep-link<br/>URL handling"]
        Process["tauri-plugin-process<br/>Process control"]
        Updater["tauri-plugin-updater<br/>Auto-updates"]
        Dialog["tauri-plugin-dialog"]
        FS["tauri-plugin-fs"]
        OS["tauri-plugin-os"]
    end
    
    subgraph "Managed Resources"
        UVSidecar["UV Sidecar<br/>Python package manager"]
        PythonBackend["Python Backend Process<br/>FastAPI server"]
        LogFiles["Log Files<br/>backend/backend.log"]
    end
    
    LibRS --> Shell
    LibRS --> Store
    LibRS --> DeepLink
    LibRS --> Process
    LibRS --> Updater
    LibRS --> Dialog
    LibRS --> FS
    LibRS --> OS
    
    Backend --> Shell
    Backend --> UVSidecar
    UVSidecar --> PythonBackend
    Backend --> LogFiles
    
    System --> Store
    System --> FS
```

**Sources**: [frontend/src-tauri/src/lib.rs:1-71](), [frontend/src-tauri/src/backend.rs:1-304](), [frontend/src-tauri/Cargo.toml:1-41]()

---

## Application Lifecycle

### Initialization Sequence

The Tauri application follows a structured initialization sequence defined in `lib.rs`:

```mermaid
sequenceDiagram
    participant Main as main.rs
    participant LibRS as lib.rs::run()
    participant Builder as tauri::Builder
    participant Backend as BackendManager
    participant UVSync as uv sync
    participant PythonProc as Python Backend
    participant Window as WebView Window
    
    Main->>LibRS: run()
    LibRS->>Builder: Create builder
    
    Note over Builder: Plugin registration phase
    Builder->>Builder: plugin(tauri_plugin_fs)
    Builder->>Builder: plugin(tauri_plugin_dialog)
    Builder->>Builder: plugin(tauri_plugin_os)
    Builder->>Builder: plugin(tauri_plugin_single_instance)
    Builder->>Builder: plugin(tauri_plugin_deep_link)
    Builder->>Builder: plugin(tauri_plugin_store)
    Builder->>Builder: plugin(tauri_plugin_process)
    Builder->>Builder: plugin(tauri_plugin_updater)
    Builder->>Builder: plugin(tauri_plugin_log)
    Builder->>Builder: plugin(tauri_plugin_shell)
    
    Note over Builder: Setup phase
    Builder->>Backend: BackendManager::new(handle)
    Backend->>Backend: Resolve resource_root path
    Backend->>Backend: Create log directory
    
    Builder->>Backend: start_all()
    Backend->>UVSync: install_dependencies()
    UVSync->>UVSync: Detect region for index-url
    UVSync->>UVSync: Run "uv sync --frozen"
    UVSync-->>Backend: Dependencies ready
    
    Backend->>PythonProc: spawn_backend_process()
    Note over Backend,PythonProc: Command: uv run -m valuecell.server.main
    PythonProc-->>Backend: Process handle + event receiver
    Backend->>Backend: stream_backend_logs(rx)
    
    Builder->>Builder: manage(backend_manager)
    Builder->>Window: Create main window
    Window-->>LibRS: Application running
```

**Sources**: [frontend/src-tauri/src/lib.rs:9-71](), [frontend/src-tauri/src/backend.rs:139-248]()

### Plugin Registration

The application registers multiple Tauri plugins during initialization:

| Plugin | Purpose | Key Features |
|--------|---------|--------------|
| `tauri-plugin-fs` | File system access | Read/write app data, user files with permissions |
| `tauri-plugin-dialog` | Native dialogs | File pickers, message boxes |
| `tauri-plugin-os` | OS information | Platform detection, client analytics |
| `tauri-plugin-single-instance` | Instance control | Ensures only one app instance runs |
| `tauri-plugin-deep-link` | URL scheme handling | Launch app via `valuecell://` URLs |
| `tauri-plugin-store` | Key-value storage | Persistent settings across sessions |
| `tauri-plugin-process` | Process management | Graceful shutdown handling |
| `tauri-plugin-updater` | Auto-updates | Check and install app updates |
| `tauri-plugin-log` | Logging infrastructure | Structured logging to files |
| `tauri-plugin-shell` | Shell commands | Execute external processes (uv, pkill) |

**Sources**: [frontend/src-tauri/src/lib.rs:11-30](), [frontend/src-tauri/Cargo.toml:20-35]()

### Shutdown Sequence

The application implements a graceful shutdown mechanism with multiple cleanup hooks:

```mermaid
sequenceDiagram
    participant User
    participant Window as Window Event Handler
    participant RunEvent as Run Event Handler
    participant Backend as BackendManager
    participant Process as Python Process
    participant Descendants as Child Processes
    
    alt User closes window
        User->>Window: Close window
        Window->>Window: WindowEvent::Destroyed
        Window->>Backend: stop_all()
    else User quits app (Cmd+Q)
        User->>RunEvent: Quit signal
        RunEvent->>RunEvent: RunEvent::Exit
        RunEvent->>Backend: stop_all()
    end
    
    Backend->>Process: request_graceful_then_kill()
    Backend->>Process: write(EXIT_COMMAND)
    Note over Backend,Process: Write "__EXIT__\n" to stdin
    Backend->>Backend: sleep(3 seconds)
    
    alt Unix (macOS/Linux)
        Backend->>Descendants: pkill -INT -P {pid}
        Note over Backend,Descendants: Send SIGINT (Ctrl+C)
        Backend->>Backend: sleep(3 seconds)
        Backend->>Descendants: pkill -KILL -P {pid}
        Note over Backend,Descendants: Escalate to SIGKILL
    else Windows
        Backend->>Descendants: taskkill /F /T /PID {pid}
        Note over Backend,Descendants: Force terminate process tree
    end
    
    Backend->>Process: kill()
    Process-->>Backend: Process terminated
```

**Sources**: [frontend/src-tauri/src/lib.rs:51-70](), [frontend/src-tauri/src/backend.rs:113-137](), [frontend/src-tauri/src/backend.rs:37-95]()

---

## Backend Process Management

The `BackendManager` struct is the core component responsible for spawning, monitoring, and terminating the Python backend process.

### BackendManager Structure

```mermaid
classDiagram
    class BackendManager {
        -Mutex~Vec~CommandChild~~ processes
        -PathBuf backend_path
        -PathBuf log_dir
        -AppHandle app
        
        +new(app: AppHandle) Result~Self~
        +start_all() Result~()~
        +stop_all()
        -spawn_backend_process() Result~(Receiver, CommandChild)~
        -install_dependencies() Result~()~
        -decide_index_url() bool
        -request_graceful_then_kill(process: CommandChild)
        -kill_descendants_best_effort(parent_pid: u32)
        -stream_backend_logs(rx: Receiver)
        -stream_to_file(rx: Receiver, log_path: PathBuf)
    }
    
    class CommandChild {
        +pid() u32
        +write(data: &[u8]) Result
        +kill() Result
    }
    
    class CommandEvent {
        <<enumeration>>
        Stdout(Vec~u8~)
        Stderr(Vec~u8~)
        Error(String)
        Terminated(TerminatedPayload)
    }
    
    BackendManager --> CommandChild : manages
    BackendManager --> CommandEvent : processes
```

**Sources**: [frontend/src-tauri/src/backend.rs:16-22](), [frontend/src-tauri/src/backend.rs:28-297]()

### Dependency Installation

Before spawning the backend, the `BackendManager` ensures all Python dependencies are installed using `uv sync`:

**Key Implementation Details**:

- **Region detection**: Queries `ipapi.co` to detect if user is in China, then uses Aliyun mirror for faster package downloads
- **Frozen lockfile**: Uses `--frozen` flag to ensure reproducible builds from `uv.lock`
- **Blocking execution**: Waits for `uv sync` to complete before proceeding

**Sources**: [frontend/src-tauri/src/backend.rs:169-231]()

### Process Spawning

The backend process is spawned using the Tauri Shell plugin's sidecar mechanism:

**Command Structure**:
```
uv run -m valuecell.server.main
```

**Configuration**:
- **Working directory**: `{resource_root}/backend` (contains `pyproject.toml` and source code)
- **Sidecar binary**: `uv` is bundled as a platform-specific sidecar executable
- **Event streaming**: Returns a `Receiver<CommandEvent>` for stdout/stderr/termination monitoring

**Sources**: [frontend/src-tauri/src/backend.rs:97-111](), [frontend/src-tauri/src/backend.rs:24]()

### Log Streaming

Backend logs are captured and written to persistent files for debugging:

**Log File Location**: `{app_log_dir}/backend/backend.log`

**Event Processing**:
```mermaid
flowchart LR
    Receiver["Receiver&lt;CommandEvent&gt;"]
    Thread["Background Thread"]
    LogFile["backend.log"]
    
    Receiver -->|"blocking_recv()"| Thread
    Thread -->|"Stdout/Stderr"| LogFile
    Thread -->|"Error"| Log["log::error!"]
    Thread -->|"Terminated"| Stop["Break loop"]
```

**Sources**: [frontend/src-tauri/src/backend.rs:258-296]()

### Platform-Specific Shutdown

The shutdown logic handles platform differences in process termination:

#### Windows Strategy

Uses `taskkill` with the following flags:
- `/F`: Force termination
- `/T`: Terminate entire process tree
- `/PID`: Target specific process ID

**Implementation**: [frontend/src-tauri/src/backend.rs:40-54]()

#### Unix Strategy (macOS/Linux)

Uses `pkill` with a two-phase approach:
1. **Phase 1 (Graceful)**: Send `SIGINT` (Ctrl+C equivalent) to all descendants
2. **Wait**: 3-second grace period for processes to clean up
3. **Phase 2 (Forceful)**: Send `SIGKILL` to any remaining processes

**Implementation**: [frontend/src-tauri/src/backend.rs:58-94]()

**Process Tree Termination**:
```
Main Python Process (PID 1234)
├─ uvicorn worker (PID 1235)
├─ strategy runtime (PID 1236)
│  ├─ decision cycle (PID 1237)
│  └─ market data fetcher (PID 1238)
└─ agent worker (PID 1239)
```

**Sources**: [frontend/src-tauri/src/backend.rs:37-95]()

---

## System Utilities

The `system.rs` module provides application-level utilities for client identification and analytics.

### Client ID Generation

Each installation generates a unique client ID using **UUID v7** (timestamp-based):

**Persistence Strategy**:
- **Location**: `{app_data_dir}/client_id.txt`
- **Format**: Plain text UUID string
- **Generation**: `Uuid::now_v7()` ensures uniqueness across devices and time

**Lifecycle**:
```mermaid
flowchart TD
    Start["get_or_create_client_id()"]
    CheckFile{"File exists?"}
    ReadFile["Read client_id.txt"]
    CheckEmpty{"Content valid?"}
    ReturnExisting["Return existing ID"]
    GenerateNew["Generate UUID v7"]
    WriteFile["Write to client_id.txt"]
    SendAnalytics["Send analytics event<br/>(fire-and-forget)"]
    ReturnNew["Return new ID"]
    
    Start --> CheckFile
    CheckFile -->|Yes| ReadFile
    CheckFile -->|No| GenerateNew
    ReadFile --> CheckEmpty
    CheckEmpty -->|Valid| ReturnExisting
    CheckEmpty -->|Invalid| GenerateNew
    GenerateNew --> WriteFile
    WriteFile --> SendAnalytics
    SendAnalytics --> ReturnNew
```

**Sources**: [frontend/src-tauri/src/system.rs:1-83]()

### Analytics Integration

When a new client ID is created, the application sends an anonymous initialization event to the ValueCell analytics endpoint:

**Endpoint**: `https://backend.valuecell.ai/api/v1/analytics/event`

**Payload Structure**:
```json
{
  "event": "init",
  "client_id": "019x-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "os": "macos" // or "windows", "linux"
}
```

**Non-blocking**: The analytics request is spawned in a background task and errors are logged but do not affect application startup.

**Sources**: [frontend/src-tauri/src/system.rs:8-75]()

### Tauri Command Exposure

The client ID is exposed to the frontend via a Tauri command:

**Command Registration**: [frontend/src-tauri/src/lib.rs:31]()  
**Command Implementation**: [frontend/src-tauri/src/system.rs:77-82]()

**Frontend Usage Pattern**:
```typescript
import { invoke } from '@tauri-apps/api/core';

const clientId = await invoke<string>('get_client_id');
```

---

## Permission Model

Tauri uses a **capability-based permission system** to control frontend access to native APIs. Permissions are defined in JSON configuration files.

### Default Capabilities

The main window's permissions are defined in `default.json`:

**Permission Groups**:

| Permission | Scope | Purpose |
|------------|-------|---------|
| `core:default` | Window APIs | Basic window operations |
| `opener:default` | URL opening | Open external links in browser |
| `store:default` | Key-value store | Read/write persistent settings |
| `deep-link:default` | URL schemes | Handle `valuecell://` URLs |
| `dialog:default` | Native dialogs | File pickers, alerts |
| `fs:default` | File system | Basic file operations |
| `fs:allow-app-write` | Write access | Write to app data directory |
| `opener:allow-open-path` | Scoped paths | Open files in `$HOME/**` |
| `core:window:allow-set-focus` | Window focus | Bring window to foreground |

**Configuration**: [frontend/src-tauri/capabilities/default.json:1-26]()

### Security Boundaries

```mermaid
graph TB
    subgraph "Untrusted Zone"
        Frontend["React Frontend<br/>(JavaScript)"]
    end
    
    subgraph "Trusted Zone"
        Tauri["Tauri Core<br/>(Rust)"]
        FS["File System"]
        Process["Process Manager"]
        OS["Operating System"]
    end
    
    Frontend -->|"Capability check"| Tauri
    Tauri -->|"Permitted operations only"| FS
    Tauri -->|"Permitted operations only"| Process
    Tauri -->|"Permitted operations only"| OS
    
    Frontend -.->|"Blocked without capability"| FS
    Frontend -.->|"Blocked without capability"| Process
```

**Key Security Features**:
- Frontend cannot directly access file system without declaring `fs:allow-*` permissions
- Process spawning is restricted to sidecar binaries only
- Deep link handling requires explicit registration
- All IPC calls are validated against declared capabilities

**Sources**: [frontend/src-tauri/capabilities/default.json:1-26]()

---

## Build Configuration

### Cargo Manifest

The Rust application is configured as both a library and binary:

**Library Configuration**:
- **Name**: `valuecell_lib` (suffixed to avoid Windows naming conflicts)
- **Types**: `staticlib`, `cdylib`, `rlib` for maximum compatibility

**Dependencies**:
- **Core**: `tauri = { version = "2", features = ["devtools"] }`
- **Plugins**: 10+ official Tauri plugins for various functionality
- **Utilities**: `anyhow`, `log`, `serde`, `serde_json`, `reqwest`, `uuid`

**Platform-Specific Dependencies**:
- Desktop-only plugins (`tauri-plugin-process`, `tauri-plugin-single-instance`, `tauri-plugin-updater`) are conditionally included for non-mobile targets

**Sources**: [frontend/src-tauri/Cargo.toml:1-41]()

### Frontend Dependencies

The frontend declares Tauri API packages for TypeScript integration:

**Core APIs**:
- `@tauri-apps/api`: Core Tauri APIs (invoke, window, event)
- `@tauri-apps/plugin-*`: Type-safe plugin interfaces

**Development Tools**:
- `@tauri-apps/cli`: Command-line interface for building and bundling

**Sources**: [frontend/package.json:42-50](), [frontend/package.json:80]()

### Sidecar Binaries

The application bundles `uv` as a sidecar binary for Python package management. The Tauri bundler automatically includes platform-specific `uv` executables in the app resources.

**Sidecar Configuration**: Defined in `tauri.conf.json` (not shown in provided files)

---

## Cleanup Hooks

### NSIS Installer Hook

On Windows, the NSIS installer includes a pre-uninstall hook to remove the backend directory:

**Purpose**: The backend directory contains:
- `.venv`: Python virtual environment (can be large, 100MB+)
- `.cache`: uv cache files
- Runtime-generated files

**Implementation**: [frontend/src-tauri/hooks.nsh:1-5]()

**Why Required**: Standard uninstaller doesn't remove user-generated or cache files. This hook ensures clean removal of all application data.

---

## Communication Flow

While Tauri provides IPC capabilities, ValueCell primarily uses HTTP/SSE for frontend-backend communication:

```mermaid
sequenceDiagram
    participant React as React Frontend
    participant Tauri as Tauri Runtime
    participant Backend as Python Backend
    
    Note over React,Backend: Application Startup
    React->>Tauri: invoke('get_client_id')
    Tauri-->>React: Client ID
    
    Note over React,Backend: Regular Operation
    React->>Backend: HTTP GET /api/agents
    Backend-->>React: Agent list
    
    React->>Backend: POST /api/agent/stream
    Backend-->>React: SSE events
    
    Note over React,Backend: Tauri is transparent for HTTP/SSE
```

**Rationale**: 
- HTTP/SSE provides consistent API access across desktop and potential future web deployment
- Tauri's IPC is reserved for system-level operations (file access, client ID, etc.)
- Backend can be developed and tested independently of Tauri

**Sources**: [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:86-141]()

---

## Error Handling

### Backend Startup Failures

If the backend fails to start, the application logs the error but continues running to allow users to access diagnostic information:

**Error Recovery**: [frontend/src-tauri/src/lib.rs:35-45]()

**Frontend Detection**: The React application includes a `BackendHealthCheck` component that polls the backend and displays error UI if unreachable: [frontend/src/root.tsx:44-50]()

### Log Access

All backend logs are written to:
- **Path**: `{app_log_dir}/backend/backend.log`
- **Format**: Raw stdout/stderr from Python process
- **Rotation**: No automatic rotation (manual cleanup required)

Users can access logs for troubleshooting by navigating to the application log directory.

**Sources**: [frontend/src-tauri/src/backend.rs:150-159]()

---

## Summary

The Tauri integration provides a robust native application shell for ValueCell with the following key characteristics:

1. **Lifecycle Management**: Handles Python backend process spawning, monitoring, and graceful shutdown with platform-specific process tree termination
2. **Plugin Ecosystem**: Leverages 10+ official Tauri plugins for file system, dialogs, updates, and system integration
3. **Security Model**: Capability-based permissions ensure frontend can only access explicitly authorized system resources
4. **Dependency Management**: Automated `uv sync` ensures Python dependencies are installed with region-aware mirror selection
5. **Observability**: All backend output is captured and logged to persistent files for debugging
6. **Client Identity**: UUID v7-based client IDs enable anonymous analytics while maintaining privacy

The design prioritizes **reliability** (multi-phase shutdown, process tree cleanup) and **developer experience** (consistent HTTP/SSE API, independent backend testing).

**Sources**: [frontend/src-tauri/src/lib.rs:1-71](), [frontend/src-tauri/src/backend.rs:1-304](), [frontend/src-tauri/src/system.rs:1-83]()

---

