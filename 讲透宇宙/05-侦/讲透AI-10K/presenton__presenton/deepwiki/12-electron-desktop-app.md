<!-- source: DeepWiki mcp.deepwiki.com · repo presenton/presenton · page 12 Electron Desktop App · fetched 2026-11-19 -->

# Electron Desktop App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/app/main.ts](electron/app/main.ts)
- [electron/package.json](electron/package.json)

</details>



The Presenton desktop application is a cross-platform Electron-based shell that orchestrates a multi-service architecture. It bundles a **Next.js** frontend and a **FastAPI** backend, providing a native experience while managing complex local dependencies like LibreOffice, Puppeteer, and ImageMagick.

The app handles the lifecycle of these internal servers, manages local storage in the user's home directory (e.g., `AppData` or `.config`), and provides a unified installation experience for required system binaries.

### Service Orchestration

The Electron main process is responsible for starting and stopping the underlying services. It dynamically finds unused ports using `findUnusedPorts` [electron/app/main.ts:6-6]() and injects environment variables into the child processes to ensure they can communicate.

```mermaid
graph TD
    subgraph "Electron Main Process [electron/app/main.ts]"
        Main["main.ts"]
        IPC["IPC Handlers [electron/app/ipc/index.ts]"]
        DepCheck["Dependency Checker [electron/app/utils/setup-dependencies.ts]"]
        Update["Update Checker [electron/app/utils/update-checker.ts]"]
    end

    subgraph "Local Services"
        FastAPI["FastAPI Server (Python/PyInstaller)"]
        NextJS["Next.js Server (Node.js/Static)"]
    end

    Main -->|"spawn"| FastAPI
    Main -->|"spawn"| NextJS
    Main -->|"createWindow"| UI["BrowserWindow (Next.js UI)"]
    UI <-->|"IPC"| IPC
    DepCheck -->|"setup-installer.html"| UI
    Update -.->|"Inject Banner"| UI
```

Sources: [electron/app/main.ts:1-29](), [electron/app/main.ts:187-210](), [electron/package.json:44-45]()

---

## Electron Architecture
The application uses a standard Electron structure with a **Main Process** for system-level operations and a **Renderer Process** for the user interface. 

- **Main Process**: Located in `electron/app/main.ts`, it manages the application lifecycle, initializes IPC handlers, and monitors the health of the FastAPI and Next.js child processes.
- **Service Management**: The app uses `startFastApiServer` and `startNextJsServer` [electron/app/main.ts:7-7]() to launch the backend logic and the web UI. It passes critical paths like `SOFFICE_PATH`, `IMAGEMAGICK_BINARY`, and `LITEPARSE_RUNNER_PATH` via environment variables to the backend.
- **Hardware Configuration**: Hardware acceleration is disabled via `app.disableHardwareAcceleration()` to prevent GPU compositor issues on certain Linux/driver combinations [electron/app/main.ts:163-163]().
- **Linux Sandbox**: Special handling is included for Linux systems to manage `chrome-sandbox` permissions and shared memory usage [electron/app/main.ts:53-72]().

For details, see [Electron Architecture](#12.1).

Sources: [electron/app/main.ts:163-205](), [electron/package.json:6-6](), [electron/app/main.ts:53-72]()

---

## IPC Handlers & Native Integration
Presenton utilizes Electron's Inter-Process Communication (IPC) to bridge the web-based frontend with the local file system and OS-level utilities.

- **System Integration**: Handlers manage operations such as opening external URLs in the system browser using `openExternalUrl` [electron/app/main.ts:40-40]().
- **Configuration**: IPC is used to get and set user configurations via `setUserConfig` [electron/app/main.ts:6-6]() and specialized handlers in `setupIpcHandlers` [electron/app/main.ts:20-20]().
- **Startup Status**: A dedicated `startup:get-status` handler allows the UI to query the state of dependency checks (LibreOffice, ImageMagick) during the boot sequence [electron/app/main.ts:173-173]().
- **Export Management**: Active export processes are tracked and can be stopped via `stopActiveExportProcesses` [electron/app/main.ts:22-22]().

For details, see [IPC Handlers & Native Integration](#12.2).

Sources: [electron/app/main.ts:20-24](), [electron/app/main.ts:173-173](), [electron/app/main.ts:40-42]()

---

## Dependency Management & Updates
Because Presenton performs heavy-duty document conversion and PDF rendering, it requires specific local binaries.

| Dependency | Purpose | Detection Logic |
| :--- | :--- | :--- |
| **LibreOffice** | PPTX to Image/Template conversion | `isLibreOfficeInstalled` [electron/app/main.ts:26-26]() |
| **ImageMagick** | Asset processing and manipulation | `isImageMagickInstalled` [electron/app/main.ts:28-28]() |
| **LiteParse** | Document parsing | `getLiteParseRunnerPath` [electron/app/main.ts:27-27]() |

### Update System
The application includes an `UpdateChecker` [electron/app/main.ts:29-29]() that periodically checks for new versions. It can be started and stopped during the app lifecycle to ensure the user is notified of the latest features and bug fixes [electron/app/main.ts:29-29]().

For details, see [Dependency Management & Updates](#12.3).

Sources: [electron/app/main.ts:25-29](), [electron/package.json:40-43]()

---

## Code Entity Mapping

This diagram maps high-level desktop concepts to their specific implementations in the codebase.

```mermaid
classDiagram
    class AppLifecycle {
        +main.ts [electron/app/main.ts]
        +createWindow()
        +startFastApiServer() [electron/app/utils/servers.ts]
        +startNextJsServer() [electron/app/utils/servers.ts]
    }
    class DependencyChecks {
        +libreoffice-check.ts [electron/app/utils/libreoffice-check.ts]
        +imagemagick-check.ts [electron/app/utils/imagemagick-check.ts]
        +liteparse-check.ts [electron/app/utils/liteparse-check.ts]
    }
    class NativeBridge {
        +setupIpcHandlers() [electron/app/ipc/index.ts]
        +setupLibreOfficeInstallHandlers() [electron/app/ipc/libreoffice_install_handlers.ts]
        +setupSetupInstallHandlers() [electron/app/ipc/setup_install_handlers.ts]
    }
    class BuildSystem {
        +package.json [electron/package.json]
        +build_nextjs_resources.js
        +copy_fastapi_assets.js
        +sync_export_runtime.js
    }

    AppLifecycle --> DependencyChecks : "validate environment"
    AppLifecycle --> NativeBridge : "initialize contextBridge"
    BuildSystem --> AppLifecycle : "bundles into app_dist"
```

Sources: [electron/app/main.ts:1-30](), [electron/package.json:27-51](), [electron/app/main.ts:187-210]()

---

