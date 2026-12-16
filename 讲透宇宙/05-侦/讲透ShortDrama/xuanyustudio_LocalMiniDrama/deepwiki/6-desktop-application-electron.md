<!-- source: DeepWiki mcp.deepwiki.com · repo xuanyustudio/LocalMiniDrama · page 6 Desktop Application (Electron) · fetched 2026-11-12 -->

# Desktop Application (Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- desktop/README.md
- desktop/main.js
- desktop/package.json
- docs/changelog.md

</details>



The **LocalMiniDrama Desktop Application** serves as the containerized distribution of the system, wrapping the Node.js backend and Vue 3 frontend into a cross-platform executable. It manages the application lifecycle, orchestrates the startup of the Express server, and ensures that critical binary dependencies like FFmpeg and SQLite are correctly initialized within the user's environment.

## Application Architecture

The Electron wrapper acts as a bridge between the operating system and the web-based production pipeline. It uses a single-process entry point (`main.js`) to bootstrap a local Express server and then loads the frontend assets into a `BrowserWindow`.

### Process Orchestration
The desktop application manages two primary environments:
1.  **Development Mode**: Directly references `backend-node/` and `frontweb/dist/` for rapid iteration.
2.  **Packaged Mode**: Uses `backend-app/` (a bundled copy of the backend) and resources stored in the `process.resourcesPath`.

### System Initialization Flow

The diagram below illustrates the sequence from the initial execution of the Electron binary to the appearance of the user interface.

**Startup Sequence and Port Arbitration**
```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Main as "main.js (Electron Main)"
    participant FS as "File System (userData)"
    participant Net as "Network (Port Probe)"
    participant Backend as "Express Server (app.js)"
    participant UI as "BrowserWindow"

    OS->>Main: Execute Binary
    Main->>FS: setPath('userData', 'localminidrama-desktop')
    Main->>FS: migrateOldUserData()
    Main->>FS: ensureBackendCwd() (Init configs/data/logs)
    Main->>FS: ensureFfmpeg() (Extract from extraResources)
    Main->>Net: findFreePort(5679)
    Net-->>Main: Returns Available Port (e.g., 5679 or random)
    Main->>Backend: startBackend(port, backendCwd)
    Backend-->>Main: Server Listening
    Main->>UI: createWindow(port)
    UI->>Backend: Load http://127.0.0.1:{port}
    UI-->>OS: Show Window
```
**Sources:** [desktop/main.js:5-176](), [desktop/package.json:5-15]()

## Core Responsibilities

### Port Arbitration and Networking
To avoid conflicts with other software, the application uses `findFreePort` [desktop/main.js:160-176](). It attempts to bind to the default port `5679` [desktop/main.js:42](), but if occupied, it requests a random free port from the OS. This dynamic port is then passed to the backend and used as the `loadURL` target for the `BrowserWindow` [desktop/main.js:201]().

### Data Persistence and Migration
The application explicitly fixes the `userData` directory to `localminidrama-desktop` [desktop/main.js:6-7]() to prevent path drift if the product name changes. It includes a migration helper, `migrateOldUserData` [desktop/main.js:29-38](), which moves data from legacy directory names to the current standard.

### Vendor Lock and Config Sync
To support specialized distributions (e.g., "Company Edition"), the application implements a `vendor_lock` synchronization mechanism. On every startup, it reads the `vendor_lock` section from the bundled `config.yaml` and overwrites the corresponding section in the user's local configuration [desktop/main.js:84-98](). This ensures that specific AI provider restrictions or defaults remain enforced even after user updates.

### Binary Asset Management (FFmpeg)
Since the production pipeline relies heavily on FFmpeg for video merging and post-processing, the Electron wrapper handles the extraction of these binaries.
*   **Source**: Binaries are bundled via `extraResources` in the build config [desktop/package.json:67-70]().
*   **Extraction**: The `ensureFfmpeg` function [desktop/main.js:106-147]() copies `ffmpeg` and `ffprobe` to the `userData/backend/tools/ffmpeg/` directory on the first run, setting appropriate execution permissions on macOS/Linux.

## Distribution and Packaging

The application uses `electron-builder` to produce installers and portable binaries.

| Target | Command | Output Artifact |
| :--- | :--- | :--- |
| **Windows (Standard)** | `npm run dist` | NSIS Installer (.exe) |
| **Windows (Portable)** | `npm run dist` | Single-file executable (.exe) |
| **macOS** | `npm run dist:mac` | DMG (Intel/Silicon) |
| **China Optimized** | `npm run dist:cn` | Uses `npmmirror` for binary downloads |

**Build Configuration Summary**
```mermaid
graph TD
    subgraph "Build Process"
        PB["prepare-backend"] --> CB["copy-backend.js"]
        BF["build:front"] --> CF["copy-front.js"]
        CB --> EB["electron-builder"]
        CF --> EB
    end

    subgraph "Output (release/)"
        EB --> NSIS["NSIS Installer"]
        EB --> Port["Portable EXE"]
        EB --> ASAR["app.asar (Unpacked: better-sqlite3, sharp)"]
    end

    subgraph "External Resources"
        FF["FFmpeg Binaries"] --> EB
        EX["Example Drama"] --> EB
    end
```
**Sources:** [desktop/package.json:38-81](), [desktop/README.md:69-82]()

## Child Pages

For more granular technical details on the Electron implementation, refer to the following child pages:

*   **[Electron Main Process and Lifecycle](#6.1)**: Detailed analysis of `main.js`, environment variable injection, error handling, and the backend startup logic.
*   **[Build and Distribution](#6.2)**: Comprehensive guide to the build pipeline, `asarUnpack` for native modules (`better-sqlite3`, `sharp`), and platform-specific packaging scripts.

---

