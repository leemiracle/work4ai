<!-- source: DeepWiki mcp.deepwiki.com · repo yubowen123/AIYOU_open-ai-video-drama-generator · page 6 Desktop Application · fetched 2026-11-12 -->

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-desktop.yml
- README.md
- scripts/build-server.js
- src-tauri/src/lib.rs
- src-tauri/tauri.conf.json

</details>



This document provides an overview of the Tauri-based desktop application architecture for AIYOU. It covers the application structure, runtime environment, and how the various components (Rust backend, Node.js sidecar, React frontend) integrate to create a native desktop experience.

For detailed information about the build process and automated releases, see [Build System and CI/CD](#6.1). For the Node.js server implementation, see [Sidecar Server Architecture](#6.2). For platform-specific packaging details, see [Platform-Specific Implementation](#6.3).

## Application Architecture

AIYOU is distributed as a native desktop application using Tauri, which wraps a React frontend in a Rust-based WebView container. The application follows a three-layer architecture where the Tauri runtime manages both the UI and a Node.js sidecar server process.

**Desktop Application Architecture**

```mermaid
graph TB
    subgraph TauriApp["Tauri Application Process"]
        RustBackend["lib.rs<br/>Tauri Runtime"]
        WebView["WebView Container<br/>React Frontend (dist/)"]
        ShellPlugin["tauri_plugin_shell<br/>Process Manager"]
    end
    
    subgraph SidecarProcess["Sidecar Process (Port 3001)"]
        NodeExe["Node.js Executable"]
        ServerBundle["server-bundle.cjs<br/>Express Application"]
        SQLite["better-sqlite3<br/>Native Module"]
    end
    
    subgraph BuildArtifacts["Build Artifacts"]
        WindowsExe["AIYOU.exe<br/>Windows NSIS Installer"]
        MacDMG["AIYOU.dmg<br/>macOS Installer"]
        BinariesDir["binaries/<br/>Sidecar + Resources"]
    end
    
    RustBackend -->|"spawn()"| ShellPlugin
    ShellPlugin -->|"sidecar command"| NodeExe
    NodeExe -->|"execute"| ServerBundle
    ServerBundle -->|"require()"| SQLite
    
    RustBackend -->|"health check<br/>localhost:3001/api/health"| ServerBundle
    WebView -->|"API requests<br/>localhost:3001/api/*"| ServerBundle
    
    RustBackend -.package.-> WindowsExe
    RustBackend -.package.-> MacDMG
    BinariesDir -.include.-> WindowsExe
    BinariesDir -.include.-> MacDMG
```

Sources: [src-tauri/src/lib.rs:1-125](), [src-tauri/tauri.conf.json:1-66](), [scripts/build-server.js:1-154]()

## Tauri Configuration

The application is configured through `tauri.conf.json`, which defines the application metadata, window properties, bundle settings, and plugin configurations.

| Configuration Aspect | Details |
|---------------------|---------|
| **Product Name** | `AIYOU` |
| **Identifier** | `com.aiyou.app` |
| **Window Dimensions** | 1400×900 (min: 1024×768) |
| **Frontend Source** | Dev: `http://localhost:5173`, Prod: `../dist` |
| **Bundle Targets** | All platforms (Windows NSIS, macOS DMG/app) |
| **External Binary** | `binaries/aiyou-server` (sidecar executable) |
| **Resources** | `server-bundle.cjs`, `node_modules/**/*` |

The configuration specifies the sidecar executable through the `externalBin` field and shell plugin scope [src-tauri/tauri.conf.json:39-63](). The sidecar name `aiyou-server` is resolved to platform-specific executables during build (e.g., `aiyou-server-x86_64-pc-windows-msvc.exe` on Windows).

Sources: [src-tauri/tauri.conf.json:1-66]()

## Application Lifecycle

**Startup and Health Check Sequence**

```mermaid
sequenceDiagram
    participant User
    participant TauriApp as "Tauri App<br/>(lib.rs)"
    participant ShellPlugin as "Shell Plugin"
    participant Sidecar as "Sidecar Process<br/>(aiyou-server)"
    participant HealthEndpoint as "Health Endpoint<br/>/api/health"
    participant Frontend as "WebView<br/>(React App)"
    
    User->>TauriApp: Launch application
    TauriApp->>TauriApp: setup() hook
    TauriApp->>ShellPlugin: resolve resource_dir
    TauriApp->>ShellPlugin: sidecar("aiyou-server")
    
    alt Windows Platform
        ShellPlugin->>Sidecar: spawn node.exe server-bundle.cjs
    else macOS/Linux Platform
        ShellPlugin->>Sidecar: spawn shell script wrapper
    end
    
    TauriApp->>TauriApp: Store child PID
    TauriApp->>TauriApp: Spawn log receiver
    
    loop Health Check (60 attempts × 500ms)
        TauriApp->>HealthEndpoint: GET localhost:3001/api/health
        alt Success
            HealthEndpoint-->>TauriApp: 200 OK
            TauriApp->>TauriApp: Server ready
        else Timeout/Error
            HealthEndpoint-->>TauriApp: Error
            TauriApp->>TauriApp: Sleep 500ms, retry
        end
    end
    
    TauriApp->>Frontend: Load WebView (localhost:3001 or file://)
    Frontend->>Sidecar: API requests
    User->>Frontend: Interact with application
```

Sources: [src-tauri/src/lib.rs:30-120]()

The Rust backend spawns the sidecar process during the `setup()` hook [src-tauri/src/lib.rs:30-31]() and performs a health check loop that polls `http://localhost:3001/api/health` up to 60 times with 500ms intervals [src-tauri/src/lib.rs:94-112](). This ensures the server is fully operational before the frontend loads.

## Runtime Environment

The Tauri runtime manages several critical aspects of the application environment:

**Environment Variables**

The sidecar process is launched with specific environment variables configured in Rust:

- `NODE_PATH`: Set to `{resource_dir}/binaries/node_modules` to resolve native modules [src-tauri/src/lib.rs:59]()
- `DB_CLIENT`: Set to `sqlite` for database client selection [src-tauri/src/lib.rs:60]()

On Windows, the sidecar receives `server-bundle.cjs` as a command-line argument since the executable is a copy of `node.exe` [src-tauri/src/lib.rs:51-55]().

**Resource Directory Resolution**

The Tauri application resolves the resource directory differently in development vs production:

- **Development**: `src-tauri/binaries/` directory
- **Production (macOS)**: `Contents/Resources/binaries/` within the `.app` bundle
- **Production (Windows)**: Adjacent to the executable in the installation directory

Sources: [src-tauri/src/lib.rs:37-42]()

## Application Bundle Structure

**Windows Bundle Structure**

```
AIYOU/
├── AIYOU.exe                          (Tauri application)
├── binaries/
│   ├── aiyou-server-*.exe             (Node.exe copy)
│   ├── server-bundle.cjs              (Express server bundle)
│   ├── .env                           (Environment configuration)
│   └── node_modules/
│       └── better-sqlite3/            (Native SQLite module)
└── resources/                         (Icons, assets)
```

**macOS Bundle Structure**

```
AIYOU.app/
├── Contents/
│   ├── MacOS/
│   │   ├── AIYOU                      (Tauri executable)
│   │   └── aiyou-server-*             (Shell script sidecar)
│   ├── Resources/
│   │   ├── binaries/
│   │   │   ├── server-bundle.cjs      (Express server bundle)
│   │   │   ├── .env                   (Environment configuration)
│   │   │   └── node_modules/
│   │   │       └── better-sqlite3/    (Native SQLite module)
│   │   └── icons/
│   └── Info.plist
```

The bundle structure varies by platform due to operating system conventions. macOS follows the standard `.app` bundle format with binaries in `MacOS/` and resources in `Resources/`, while Windows uses a flat directory structure.

Sources: [scripts/build-server.js:115-145](), [src-tauri/tauri.conf.json:29-52]()

## Development vs Production Modes

**Development Mode**

In development, the application runs with:

- **Frontend**: Vite dev server at `http://localhost:5173` with HMR [src-tauri/tauri.conf.json:7-8]()
- **Backend**: Manually started Node.js server at `http://localhost:3001`
- **Tauri**: Launches via `pnpm tauri dev` command [src-tauri/tauri.conf.json:7]()
- **No sidecar**: Developer runs backend separately for easier debugging

**Production Mode**

In production, the application runs with:

- **Frontend**: Static files bundled in `dist/` directory loaded via `file://` protocol [src-tauri/tauri.conf.json:10]()
- **Backend**: Sidecar process automatically spawned by Tauri runtime [src-tauri/src/lib.rs:34-91]()
- **Single executable**: All components packaged into platform-specific installer
- **Health monitoring**: Rust backend verifies sidecar availability before showing UI

Sources: [src-tauri/tauri.conf.json:6-10](), [src-tauri/src/lib.rs:30-120]()

## State Management

The Tauri runtime maintains application state through the `ServerState` struct, which tracks the spawned sidecar process:

```rust
struct ServerState {
    child_id: Mutex<Option<u32>>,
}
```

This state is managed by Tauri and accessible to command handlers via the `app.state::<ServerState>()` API [src-tauri/src/lib.rs:5-7](). The child PID is stored after spawning to enable proper cleanup on application termination [src-tauri/src/lib.rs:65-66]().

**Command Handlers**

The Rust backend exposes a single Tauri command for frontend-to-backend communication:

- `check_server_health()`: Async function that pings the health endpoint and returns server status [src-tauri/src/lib.rs:9-21]()

This command is registered via `tauri::generate_handler![]` macro [src-tauri/src/lib.rs:121]() and can be invoked from the frontend JavaScript using the Tauri API.

Sources: [src-tauri/src/lib.rs:5-29]()

## Logging and Error Handling

The Tauri runtime spawns a dedicated async task to consume sidecar stdout/stderr streams [src-tauri/src/lib.rs:69-91]():

| Event Type | Handler | Purpose |
|-----------|---------|---------|
| `CommandEvent::Stdout` | Print to console with `[server]` prefix | Monitor normal operation |
| `CommandEvent::Stderr` | Print to stderr with `[server:err]` prefix | Capture error messages |
| `CommandEvent::Terminated` | Log exit code and signal | Detect abnormal termination |

If the health check fails after 60 attempts (30 seconds total), the application prints an error message but does not terminate [src-tauri/src/lib.rs:114-116](). This allows for manual troubleshooting while the UI loads.

Sources: [src-tauri/src/lib.rs:69-116]()

## Plugin System

AIYOU uses the `tauri_plugin_shell` plugin to manage the sidecar process [src-tauri/src/lib.rs:2](), [src-tauri/tauri.conf.json:53-64]():

**Shell Plugin Configuration**

```json
{
  "plugins": {
    "shell": {
      "open": true,
      "scope": [
        {
          "name": "aiyou-server",
          "cmd": "binaries/aiyou-server",
          "args": true
        }
      ]
    }
  }
}
```

The scope configuration grants permission to execute the `aiyou-server` binary with arbitrary arguments [src-tauri/tauri.conf.json:56-62](). This is required for the Windows platform where command-line arguments specify the server bundle path.

Sources: [src-tauri/tauri.conf.json:53-64](), [src-tauri/src/lib.rs:1-2]()

## Security Considerations

The application configures a `null` Content Security Policy to allow all resources [src-tauri/tauri.conf.json:25-27](). This is necessary because:

1. The React frontend loads from `localhost:3001` in production (served by sidecar)
2. External AI APIs require unrestricted fetch permissions
3. Dynamic media URLs from cloud storage need to be loadable

For local-first operation, all sensitive API keys are stored in browser LocalStorage rather than being embedded in the binary, maintaining security even with relaxed CSP.

Sources: [src-tauri/tauri.conf.json:25-27]()

---

