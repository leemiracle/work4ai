# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [docs/images/wechat-group-20260815.png](docs/images/wechat-group-20260815.png)
- [package.json](package.json)
- [src/main/index.ts](src/main/index.ts)

</details>



DSH Desktop is a local-first, cross-platform desktop shell for **DeepSeek Harness (DSH)**. It packages the DSH web experience into a production-ready application for macOS and Windows, handling the complexities of process management, local port orchestration, and persistent storage [README.md:3-9](), [README.md:25-26]().

The project aims to provide a seamless desktop experience that extends beyond the official DeepSeek models to support third-party providers, while ensuring user data like profiles, plugins, and sessions remain persistent across application updates [README.md:23-25](), [README.md:52-53]().

### Host-Guest Architecture

DSH Desktop operates on a **Host-Guest model**. The Electron Main process acts as the **Host**, managing the application lifecycle and security. The DeepSeek Harness instance runs as a **Guest** within a dedicated child process [README.md:115-133]().

#### High-Level System Map

This diagram illustrates how the Electron Main process coordinates the internal Harness runtime and the user-facing renderer.

```mermaid
graph TD
    subgraph "Host (Electron Main Process)"
        Main["src/main/index.ts"]
        Runtime["HarnessRuntime class"]
        Update["UpdateManager"]
        Bridge["LanMobileBridge"]
    end

    subgraph "Guest (Child Process)"
        Harness["harness-node-entry.mjs"]
        DSH["@deepseek-ai/dsh"]
    end

    subgraph "Renderer (BrowserWindow)"
        UI["DeepSeek Harness Web UI"]
        Preload["src/preload/index.cjs"]
    end

    Main -->|"spawns"| Runtime
    Runtime -->|"executes"| Harness
    Harness -->|"runs"| DSH
    Main -->|"manages"| UI
    UI <-->|"IPC Bridge"| Preload
    Preload <-->|"IPC"| Main
    Update -->|"notifies"| Preload
    Bridge -->|"serves mobile UI"| UI
```
**Sources:** [src/main/index.ts:15-31](), [src/main/index.ts:123-127](), [README.md:118-124]()

### Key Subsystems

The codebase is organized into several functional domains that handle the transition from a CLI-based harness to a desktop product:

| Subsystem | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Runtime Management** | Spawning the Harness process, health checks, and lifecycle coordination. | `HarnessRuntime`, `harnessNodeEntryPath` |
| **State & Storage** | Managing the `launch-root` directory and persisting user data. | `ensureLaunchRoot`, `app.setPath('userData', ...)` |
| **Security** | Hardening the `BrowserWindow` and restricting navigation. | `secureWindow`, `shouldLoadHarnessUrl`, `contextIsolation` |
| **Mobile Integration** | Bridging the desktop agent to mobile devices via LAN. | `LanMobileBridge`, `renderMobilePage` |
| **Auto-Update** | Handling background updates and UI notifications. | `UpdateManager`, `updates:status` |
| **UI Customization** | Applying branding and feature patches to upstream DSH. | `patch-package`, `install-brand-assets.mjs` |

**Sources:** [src/main/index.ts:15-26](), [src/main/index.ts:51-64](), [src/main/index.ts:172-179](), [package.json:26]()

### Data and Process Layout

The application ensures that user data is decoupled from the installation directory, facilitating safe updates.

```mermaid
graph LR
    subgraph "Electron UserData Directory"
        LR["launch-root/"]
        LOG["logs/harness.log"]
        subgraph "harness/"
            PROF["profiles/"]
            SESS["sessions/"]
            PLUG["plugins/"]
        end
    end

    subgraph "Process Space"
        HOST["DSH Desktop (Main)"]
        GUEST["Harness (Node Child)"]
    end

    HOST -->|"writes logs to"| LOG
    GUEST -->|"persists data in"| harness/
    HOST -->|"manages"| LR
```
**Sources:** [README.md:126-133](), [src/main/index.ts:63-64]()

### Wiki Navigation

This wiki is structured to guide you from high-level concepts to specific implementation details:

*   **[Getting Started](#1.1)**: Setup your environment, understand `npm` scripts, and the `postinstall` pipeline that applies UI patches [package.json:25-41]().
*   **[Architecture Overview](#1.2)**: A deeper look at the Host-Guest model and how the processes communicate.
*   **Electron Main Process (Section 2)**: Details on the `HarnessRuntime` [src/main/runtime/harness-runtime.ts](), security policies [src/main/security.ts](), and the auto-update system.
*   **Preload & Renderer (Section 3)**: How the `contextBridge` exposes secure APIs to the web frontend.
*   **LAN Mobile Integration (Section 4)**: The architecture of the `LanMobileBridge` and the server-side rendered mobile pages.
*   **Customization & Build (Sections 5 & 6)**: Information on the `patch-package` workflow and the CI/CD pipeline for multi-platform releases.

**Sources:** [README.md:137-146](), [package.json:78-157]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [docs/images/wechat-group-20260815.png](docs/images/wechat-group-20260815.png)
- [electron.vite.config.ts](electron.vite.config.ts)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



DSH Desktop is a cross-platform desktop shell for DeepSeek Harness (DSH). It serves as a host environment that manages the Harness lifecycle, local loopback ports, and persistent user data while providing a hardened Electron renderer for the Web UI [README.md:7-9](), [README.md:25-26](), [README.md:46-54]().

## Prerequisites

Before setting up the project, ensure your environment meets the following requirements:

*   **Node.js**: Version 22 or later [README.md:76]().
*   **Package Manager**: `npm` [README.md:77]().
*   **Operating System**: 
    *   macOS (Apple Silicon or Intel) [README.md:78]().
    *   Windows x64 [README.md:78]().
    *   *Note: Windows ARM64 is not currently supported [README.md:153]().*

## Local Development Setup

To begin development, clone the repository and install dependencies. The installation process includes a custom postinstall pipeline that prepares the environment.

```bash
git clone https://github.com/dataelement/dsh-desktop.git
cd dsh-desktop
npm install
npm run dev
```
[README.md:82-87]()

### Postinstall Pipeline

The `postinstall` script in `package.json` is critical for applying DSH-specific customizations and branding. It executes three main steps:

1.  **`patch-package`**: Applies reproducible UI customizations to the pinned version of `@deepseek-ai/dsh@0.1.0-rc.6` [package.json:26](), [README.md:158](). These patches modify the sidebar branding, model provider onboarding, and preset transfer logic [README.md:89]().
2.  **`node scripts/install-brand-assets.mjs`**: Installs DSH-specific brand assets into the local environment [package.json:26]().
3.  **`install-electron --no`**: Ensures the Electron binary is available for the current platform [package.json:26]().

### Development Data Flow

The following diagram illustrates the transition from the development environment setup to the running application.

**Development Bootstrapping Flow**
```mermaid
graph TD
    subgraph "Setup Phase"
        A["npm install"] --> B["patch-package"]
        B --> C["install-brand-assets.mjs"]
        C --> D["install-electron"]
    end

    subgraph "Execution Phase (npm run dev)"
        E["electron-vite dev"] --> F["Main Process (src/main/index.ts)"]
        F --> G["HarnessRuntime"]
        G --> H["Child Process: harness-node-entry.mjs"]
        F --> I["BrowserWindow (Renderer)"]
    end

    D -.-> E
```
**Sources:** [package.json:25-27](), [README.md:89](), [README.md:118-124](), [README.md:140-146]()

## NPM Scripts

### Development and Testing
*   `npm run dev`: Starts the application in development mode using `electron-vite` [package.json:27]().
*   `npm run build`: Compiles the main and preload scripts [package.json:28]().
*   `npm test`: Runs the test suite using `vitest` [package.json:32]().
*   `npm run typecheck`: Performs static type checking via `tsc` [package.json:31]().

### Packaging
Harness includes architecture-specific native modules. Consequently, dependencies must be built on the matching platform/architecture to function correctly [README.md:113]().

| Script | Platform | Target |
| :--- | :--- | :--- |
| `npm run package:mac` | macOS | Unsigned DMG/ZIP for current arch [package.json:37]() |
| `npm run package:mac:arm64` | macOS (ARM) | Verified ARM64 build [package.json:38]() |
| `npm run package:mac:x64` | macOS (Intel) | Verified x64 build [package.json:39]() |
| `npm run package:win` | Windows | NSIS/Portable x64 build [package.json:40]() |

The `scripts/verify-target.mjs` utility is used in packaging scripts to ensure the current `process.platform` and `process.arch` match the intended target before proceeding with `electron-builder` [package.json:38-40]().

## Project Structure

The codebase is organized to separate the Electron host logic from the patched Harness guest logic.

| Directory | Responsibility |
| :--- | :--- |
| `src/main/` | Electron main process, window management, and Harness lifecycle [README.md:140](). |
| `src/shared/` | Shared types and constants between main and renderer processes [README.md:141](). |
| `patches/` | Reproducible UI customizations for `@deepseek-ai/dsh` [README.md:142](). |
| `scripts/` | Utility scripts for branding and platform verification [README.md:143](). |
| `build/` | Static assets, splash screens, and the Harness bootloader [package.json:100-117](). |

**Code Entity Mapping: Setup to Runtime**
```mermaid
graph LR
    subgraph "Filesystem / Code Entities"
        P1["patches/"]
        S1["scripts/install-brand-assets.mjs"]
        B1["build/harness-node-entry.mjs"]
        M1["src/main/index.ts"]
    end

    subgraph "Runtime Concepts"
        R1["Customized UI Components"]
        R2["Branded Assets"]
        R3["Harness Child Process"]
        R4["Electron Host"]
    end

    P1 -- "Applied by patch-package" --> R1
    S1 -- "Copies assets" --> R2
    B1 -- "Entry point for" --> R3
    M1 -- "Bootstraps" --> R4
```
**Sources:** [package.json:26](), [package.json:106-107](), [README.md:89](), [README.md:140-146]()

## Runtime Architecture Overview

DSH Desktop operates as a host-guest system:
1.  **Host (Electron Main)**: Manages the application-owned `launch-root` directory (stored in `userData`), spawns the Harness child process, and performs readiness checks on a random loopback port [README.md:118-124]().
2.  **Guest (Harness Child)**: Runs the DeepSeek Harness runtime. It is granted `--expose-internals` for HMR, but this privilege is strictly isolated from the web renderer [README.md:135]().
3.  **Renderer (BrowserWindow)**: A hardened environment with `contextIsolation` and `sandbox` enabled, restricted to navigating only to the local Harness URL [README.md:63](), [README.md:123-124]().

**Sources:** [README.md:25-28](), [README.md:46-54](), [README.md:115-136](), [package.json:1-158]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/index.ts](src/main/index.ts)
- [src/preload/index.ts](src/preload/index.ts)
- [src/shared/contracts.ts](src/shared/contracts.ts)
- [tsconfig.node.json](tsconfig.node.json)

</details>



DSH Desktop utilizes a **Host-Guest Architecture** designed to wrap the DSH (DeepSeek Harness) Node.js application within a secure, desktop-native environment. This model separates the heavy-lifting application logic (Guest) from the system-level integrations and window management (Host).

## Host-Guest Model

The system is partitioned into three distinct execution environments:

1.  **Host (Main Process):** The Electron main process responsible for lifecycle management, security enforcement, and spawning the Harness runtime.
2.  **Guest (Harness Process):** A child Node.js process running the `@deepseek-ai/dsh` package. It manages the core logic, LLM providers, and data persistence.
3.  **Renderer (BrowserWindow):** The visual interface that displays the Guest's web output, augmented by a **Preload Bridge** for native capabilities.

### Process Interaction Map

The following diagram illustrates the relationship between these entities and the code responsible for their orchestration.

**Diagram: System Process Relationships**
```mermaid
graph TD
    subgraph "Host Space (Electron Main)"
        Main["index.ts"]
        Runtime["HarnessRuntime (runtime/harness-runtime.ts)"]
        Updater["UpdateManager (update/update-manager.ts)"]
        Bridge["LanMobileBridge (mobile/lan-mobile-bridge.ts)"]
    end

    subgraph "Guest Space (Child Process)"
        HarnessNode["harness-node-entry.mjs"]
        DSHBin["@deepseek-ai/dsh/lib/bin.js"]
    end

    subgraph "Renderer Space (BrowserWindow)"
        Preload["preload/index.ts"]
        WebUI["DSH Web Frontend"]
    end

    Main -->|"spawns"| Runtime
    Runtime -->|"executes"| HarnessNode
    HarnessNode -->|"requires"| DSHBin
    Main -->|"manages"| WebUI
    WebUI <-->|"IPC Bridge"| Preload
    Preload <-->|"IPC"| Main
    Bridge <-->|"LAN RPC"| MobileApp["Mobile Client"]
```
Sources: [src/main/index.ts:1-31](), [src/main/runtime/harness-runtime.ts:1-20](), [src/preload/index.ts:1-23]()

---

## Core Components

### 1. Harness Runtime (The Guest)
The Host does not run the DSH logic directly. Instead, it uses `HarnessRuntime` to spawn a separate Node.js process using a bundled Node binary [src/main/index.ts:118-121](). This process executes `harness-node-entry.mjs`, which acts as a bootloader for the `@deepseek-ai/dsh` core [src/main/index.ts:123-127]().

*   **Lifecycle Phases:** The runtime transitions through `idle`, `starting`, `ready`, `stopping`, and `failed` states [src/shared/contracts.ts:1-6]().
*   **Port Management:** The Host dynamically assigns a port for the Guest to listen on, which is then loaded into the `BrowserWindow` via `openHarness(url)` [src/main/index.ts:196-211]().

### 2. Main Process (The Host)
The `src/main/index.ts` file serves as the entry point. Its primary responsibilities include:
*   **Identity & State:** Configuring `userData` paths based on build channel (Dev vs. Production) [src/main/index.ts:51-64]().
*   **Window Management:** Creating the `BrowserWindow` with hardened security settings, including `contextIsolation`, `sandbox`, and `webSecurity` [src/main/index.ts:161-179]().
*   **Theme Synchronization:** Injecting CSS and background colors into the renderer to match the system theme and Harness preferences [src/main/index.ts:66-101]().

### 3. Preload Bridge
The preload script (`src/preload/index.ts`) acts as a secure intermediary. It uses `contextBridge` and `ipcRenderer` to expose specific native APIs to the renderer without exposing the entire Electron API.

*   **Update UI:** Injects a Shadow DOM-based notification card into the renderer to handle application updates [src/preload/index.ts:88-110]().
*   **Mobile Integration:** Uses a `MutationObserver` to watch the DSH sidebar and inject a "Mobile Connect" button [src/preload/index.ts:25-49]().

**Diagram: Data Flow & IPC Contracts**
```mermaid
sequenceDiagram
    participant R as Renderer (Web UI)
    participant P as Preload (Bridge)
    participant M as Main (Host)
    participant G as Guest (Harness)

    M->>G: spawn(harness-node-entry.mjs)
    G-->>M: RuntimePhase: ready (Port 1234)
    M->>R: loadURL("http://localhost:1234")
    
    Note over R,M: Update Check Flow
    M->>P: IPC: updates:status-changed
    P->>P: renderUpdateCard(UpdateStatus)
    P->>M: invoke("updates:install")
    
    Note over R,M: Mobile Pairing Flow
    P->>M: invoke("mobile:open-pairing")
    M->>M: createMobilePairingWindow()
```
Sources: [src/main/index.ts:221-224](), [src/preload/index.ts:112-120](), [src/shared/contracts.ts:8-14](), [src/shared/contracts.ts:26-33]()

---

## Data and State Layout

The application maintains a strict directory structure within the `userData` path to ensure persistence across updates.

| Path Component | Responsibility | Source |
| :--- | :--- | :--- |
| `launch-root/` | Root for Harness workspace and settings | [src/main/state/launch-root.ts]() |
| `harness/settings.yaml` | User preferences (locale, theme) | [src/main/index.ts:150-159]() |
| `node_modules/@deepseek-ai/dsh` | Bundled Guest application logic | [src/main/index.ts:103-116]() |

## Key Implementation Details

### Security Enforcement
Every `BrowserWindow` is passed through `secureWindow(window)` [src/main/index.ts:188](). This ensures that navigation is restricted to the local Harness URL and that external links are opened in the default system browser via `shell.openExternal` rather than inside the app.

### Branding and UI Customization
The Host handles macOS-specific UI adjustments, such as creating a transparent drag region (`dsh-desktop-drag-region`) to allow window dragging while maintaining the custom sidebar layout [src/main/index.ts:74-98](). It also manages the visibility of macOS traffic lights [src/main/index.ts:180-183]().

---

## Further Reading

*   **2.1 Harness Runtime**: Detailed mechanics of process spawning and health checks.
*   **3. Preload Layer**: Deep dive into the IPC bridge and UI injection.
*   **4.1 LAN Mobile Bridge**: How the Host proxies requests to the Guest for mobile access.
*   **5. UI Customization**: How the codebase uses `patch-package` to modify the Guest UI.

---

# Page: Electron Main Process

# Electron Main Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/index.ts](src/main/index.ts)
- [src/shared/contracts.ts](src/shared/contracts.ts)
- [tsconfig.node.json](tsconfig.node.json)

</details>



The Electron Main Process serves as the host and orchestrator for the DSH Desktop application. It is responsible for bootstrapping the environment, managing the lifecycle of the Harness child process, enforcing security policies, and coordinating communication between the system and the renderer windows.

## Core Responsibilities

The main process entry point is defined in `src/main/index.ts`. Its execution flow involves several critical phases:

1.  **Identity Configuration**: Determining if the app is a development or production build to set the correct `userData` paths [src/main/index.ts:36-64]().
2.  **State Initialization**: Ensuring the `launch-root` directory exists to house persistent data [src/main/index.ts:18-18]().
3.  **Runtime Management**: Spawning and monitoring the `@deepseek-ai/dsh` guest process via the `HarnessRuntime` [src/main/index.ts:221-224]().
4.  **Window Orchestration**: Managing the `BrowserWindow` lifecycle, including a splash screen during boot and the main application window [src/main/index.ts:213-219]().
5.  **Subsystem Integration**: Initializing the LAN Mobile bridge and the Auto-Update manager [src/main/index.ts:22-31]().

### System Architecture Overview

The following diagram illustrates how the Main Process (`src/main/index.ts`) coordinates various internal subsystems and external entities.

**Main Process Orchestration**
```mermaid
graph TD
    subgraph "Electron Main Process"
        Main["src/main/index.ts"]
        HR["HarnessRuntime"]
        LMB["LanMobileBridge"]
        UM["UpdateManager"]
        SW["secureWindow"]
    end

    subgraph "External Entities"
        DSH["@deepseek-ai/dsh (Guest Process)"]
        FS["File System (Launch Root)"]
        Net["Update Server / Mobile Client"]
    end

    Main -->|spawns| HR
    HR -->|manages| DSH
    Main -->|initializes| LMB
    LMB -->|listens| Net
    Main -->|starts| UM
    UM -->|polls| Net
    Main -->|configures| FS
    Main -->|hardens| SW
```
Sources: [src/main/index.ts:15-25](), [src/main/index.ts:221-224](), [src/main/index.ts:188-188]()

## Subsystems

The Main Process delegates specific domains to specialized classes and modules. Detailed documentation for each is available in the child pages.

### Harness Runtime
The `HarnessRuntime` class manages the "Guest" process. It handles port reservation, spawns the Node.js child process using `harness-node-entry.mjs`, and monitors health via polling. It transitions through several `RuntimePhase` states: `idle`, `starting`, `ready`, `stopping`, and `failed` [src/shared/contracts.ts:1-7]().
*   For details, see [Harness Runtime](#2.1).

### Security and Navigation
DSH Desktop employs a hardened security model. The `secureWindow` function applies strict `webPreferences`, including `contextIsolation`, `sandbox`, and `webSecurity` [src/main/index.ts:172-178](). Navigation is restricted to trusted URLs to prevent unauthorized redirects or data exfiltration [src/main/index.ts:19-19]().
*   For details, see [Security Policy and Window Navigation](#2.2).

### Launch Root and State
Before the UI or Harness process starts, the main process executes `ensureLaunchRoot` to prepare the `userData` directory [src/main/index.ts:18-18](). This directory acts as the persistent storage for all user profiles, settings, and plugins.
*   For details, see [Launch Root and State Management](#2.3).

### Auto-Update System
The `UpdateManager` handles the background check, download, and installation of application updates. It communicates status changes to the renderer via IPC channels like `updates:status-changed` [src/main/index.ts:22-25]().
*   For details, see [Auto-Update System](#2.4).

## Window and Theme Coordination

The main process manages the visual transition from the native OS to the web-based UI. This includes handling macOS traffic lights and synchronizing the native window background color with the Harness theme to prevent "white flashes" during load [src/main/index.ts:66-101]().

**Entity Mapping: Window Management**
```mermaid
graph LR
    subgraph "Code Entities"
        CW["createWindow()"]
        SN["syncNativeTheme()"]
        OH["openHarness()"]
        RS["RuntimeSnapshot"]
    end

    subgraph "System Roles"
        Win["BrowserWindow Instance"]
        Theme["Native Background Sync"]
        Nav["URL Navigation Logic"]
        State["Phase & URL State"]
    end

    CW -->|returns| Win
    SN -->|updates| Win
    OH -->|triggers| Nav
    RS -->|provides| State
    Nav -->|depends on| State
```
Sources: [src/main/index.ts:161-194](), [src/main/index.ts:66-101](), [src/shared/contracts.ts:8-14]()

## IPC and Lifecycle Summary

The Main Process listens for various IPC events to coordinate between the UI and the system.

| Channel | Function | Source |
| :--- | :--- | :--- |
| `runtime:snapshot` | Returns the current status of the Harness process. | [src/main/index.ts:246-248]() |
| `updates:status` | Returns the current auto-update phase. | [src/main/index.ts:22-25]() |
| `mobile:status` | Returns the LAN mobile pairing status. | [src/main/index.ts:296-298]() |

Sources: [src/main/index.ts:246-320](), [src/shared/contracts.ts:1-33]()

---

# Page: Harness Runtime

# Harness Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/dsh-desktop.patch.yml](build/dsh-desktop.patch.yml)
- [build/harness-node-entry.mjs](build/harness-node-entry.mjs)
- [build/splash.html](build/splash.html)
- [src/main/runtime/harness-runtime.ts](src/main/runtime/harness-runtime.ts)
- [test/runtime.test.ts](test/runtime.test.ts)

</details>



The `HarnessRuntime` is the core management layer in the Electron Main process responsible for the lifecycle of the DeepSeek Harness (DSH) guest process. It handles process spawning, port negotiation, health monitoring, and log aggregation, ensuring the DSH web server is available before the Electron `BrowserWindow` attempts to load the application UI.

## Process Spawning and Bootstrapping

DSH Desktop executes the Harness guest using the bundled Node.js runtime included with Electron. To bypass environment conflicts and ensure a clean diagnostic environment, the runtime uses a specialized bootloader: `harness-node-entry.mjs`.

### The Bootloader: harness-node-entry.mjs
The `harness-node-entry.mjs` script acts as an intermediary entry point. It performs the following tasks:
1.  **Environment Logging**: Captures and prints the Node.js version, platform, architecture, and `DSH_HOME` to `stdout` for debugging [build/harness-node-entry.mjs:12-17]().
2.  **Argument Re-mapping**: It intercepts `process.argv`, extracts the path to the actual DSH entry script, and re-constructs `process.argv` so the guest application perceives itself as being launched directly [build/harness-node-entry.mjs:24-24]().
3.  **Dynamic Import**: It uses `await import()` to load the DSH entry point within an ESM context [build/harness-node-entry.mjs:26-26]().
4.  **Error Handling**: Catches uncaught exceptions and unhandled rejections, reporting them to `stderr` with a `[harness-node]` prefix [build/harness-node-entry.mjs:9-10]().

### Spawn Configuration
The runtime constructs the child process using `buildHarnessSpawnOptions`. Key configurations include:
*   **DSH_HOME**: Set to the harness directory within the user data path [src/main/runtime/harness-runtime.ts:48-48]().
*   **ELECTRON_RUN_AS_NODE**: This environment variable is explicitly stripped from the child process to ensure the bundled executable behaves as a standard Node.js runtime rather than an Electron process [src/main/runtime/harness-runtime.ts:41-41]().
*   **Port Reservation**: A random loopback port is reserved via `reservePort()` before spawning to avoid collisions [src/main/runtime/harness-runtime.ts:118-118]().

**Harness Launch Data Flow**

```mermaid
graph TD
    subgraph "Electron Main Process"
        A["HarnessRuntime.start()"] --> B["reservePort()"]
        B --> C["buildNodeArguments()"]
        C --> D["options.launchProcess()"]
    end

    subgraph "Child Process (Bundled Node)"
        D --> E["harness-node-entry.mjs"]
        E --> F["DSH Entry (bin.js)"]
        F --> G["Web Server (127.0.0.1:PORT)"]
    end

    G -.-> H["waitUntilReady() Polling"]
    H -.-> I["Phase: ready"]
```
**Sources:** [src/main/runtime/harness-runtime.ts:92-189](), [build/harness-node-entry.mjs:1-32]()

## Lifecycle Phases

The `HarnessRuntime` transitions through five distinct phases, represented by the `RuntimePhase` type [src/main/runtime/harness-runtime.ts:74-74]().

| Phase | Description |
| :--- | :--- |
| `idle` | The initial state or state after a clean shutdown [src/main/runtime/harness-runtime.ts:195-195](). |
| `starting` | The process has been spawned; the runtime is waiting for the health check to pass [src/main/runtime/harness-runtime.ts:132-132](). |
| `ready` | The DSH web server is responding to HTTP requests [src/main/runtime/harness-runtime.ts:188-188](). |
| `stopping` | A shutdown has been requested; the runtime is sending `SIGTERM` [src/main/runtime/harness-runtime.ts:199-199](). |
| `failed` | The process crashed, failed to start, or timed out during health checks [src/main/runtime/harness-runtime.ts:98-112](). |

### Health Check Polling
After spawning, the runtime executes `waitUntilReady`. This function polls the local URL (e.g., `http://127.0.0.1:43127`) until a successful response is received or the `startupTimeoutMs` is reached [src/main/runtime/harness-runtime.ts:171-175](). The timeout is platform-dependent: 120 seconds on Windows and 45 seconds on other platforms [src/main/runtime/harness-runtime.ts:127-128]().

**Sources:** [src/main/runtime/harness-runtime.ts:71-205](), [test/runtime.test.ts:14-35]()

## Log Management

The runtime aggregates logs from three sources into a single stream, which is persisted to the `logPath` defined in `HarnessRuntimeOptions` [src/main/runtime/harness-runtime.ts:14-14]().

1.  **Desktop Logs (`[desktop]`)**: Internal runtime events such as port reservation and launch directory configuration [src/main/runtime/harness-runtime.ts:129-131]().
2.  **Node Logs (`[node]`)**: Captured from the child process `stdout` and `stderr` [src/main/runtime/harness-runtime.ts:149-150]().
3.  **Utility Logs (`[utility]`)**: Errors during the spawning process itself [src/main/runtime/harness-runtime.ts:143-143]().

Logs are written to a `WriteStream` with the `a` (append) flag [src/main/runtime/harness-runtime.ts:116-116](). A rolling buffer of the most recent log lines is maintained in memory and exposed via `snapshot()` for the UI to display during the `starting` or `failed` phases [src/main/runtime/harness-runtime.ts:82-90]().

**Sources:** [src/main/runtime/harness-runtime.ts:78-90](), [src/main/runtime/harness-runtime.ts:149-164]()

## Runtime Configuration and Arguments

The runtime applies specific patches and arguments to the DSH guest to ensure it operates correctly in a desktop environment.

### Desktop Patching
The `--patch` argument points to `dsh-desktop.patch.yml` [src/main/runtime/harness-runtime.ts:27-27](). This patch is critical for:
*   **Native Directory Picker**: Disabling the web-based fallback and enabling `@deepseek-ai/dsh-host-directory-picker-native` [build/dsh-desktop.patch.yml:3-15]().
*   **Composition**: Injecting desktop-specific UI components into the Harness workspace.

### Argument Construction
The `buildNodeArguments` function assembles the final command line for the child process [src/main/runtime/harness-runtime.ts:57-69]():
1.  `--expose-internals`: Enables Node.js internal module access.
2.  `nodeEntryPath`: Path to `harness-node-entry.mjs`.
3.  `dshEntryPath`: Path to the DSH `bin.js`.
4.  `web`: The DSH command to start the web server.
5.  `--host 127.0.0.1`: Forces binding to the loopback interface for security.
6.  `--port`: The reserved random port.

**Code Entity Mapping**

```mermaid
classDiagram
    class HarnessRuntime {
        -child: ChildProcess
        -phase: RuntimePhase
        -logLines: string[]
        +start(launchDirectory)
        +stop()
        +snapshot() RuntimeSnapshot
    }

    class HarnessRuntimeOptions {
        +dshEntryPath: string
        +nodeExecutablePath: string
        +dshPatchPath: string
        +onChanged(snapshot)
    }

    class RuntimeSnapshot {
        +phase: RuntimePhase
        +url: string
        +logs: string[]
    }

    HarnessRuntime ..> HarnessRuntimeOptions : uses
    HarnessRuntime ..> RuntimeSnapshot : produces
    HarnessRuntime --|> buildNodeArguments : calls
    HarnessRuntime --|> buildHarnessSpawnOptions : calls
```

**Sources:** [src/main/runtime/harness-runtime.ts:8-80](), [test/runtime.test.ts:57-82](), [build/dsh-desktop.patch.yml:1-15]()

## Error Handling and Diagnostics

The runtime translates OS-level exit codes into human-readable diagnostics via `formatExitCode`. This is particularly important on Windows, where hex codes like `0xFFFF7003` are mapped to specific issues like "Crashpad handler unavailable" [test/runtime.test.ts:84-88]().

If the Harness process exits unexpectedly, the runtime captures the exit code or signal and transitions to the `failed` state, triggering a notification to the UI via the `onChanged` callback [src/main/runtime/harness-runtime.ts:158-164]().

**Sources:** [src/main/runtime/harness-runtime.ts:158-164](), [test/runtime.test.ts:84-88]()

---

# Page: Security Policy and Window Navigation

# Security Policy and Window Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron-builder.dev.cjs](electron-builder.dev.cjs)
- [src/main/security-policy.ts](src/main/security-policy.ts)
- [src/main/security.ts](src/main/security.ts)
- [src/main/window-navigation.ts](src/main/window-navigation.ts)
- [test/runtime.test.ts](test/runtime.test.ts)

</details>



The DSH Desktop application implements a strict security model to isolate the Harness guest process and the Electron renderer from the host system. This is achieved through a combination of hardened `BrowserWindow` configurations, URL trust validation, and restricted navigation policies.

## Security Boundary Architecture

The application defines a clear trust boundary based on the origin of the content. Only local resources (file system) and the loopback-bound Harness server are considered trusted.

### Trust Validation Functions
*   **`isTrustedAppUrl`**: Validates if a URL belongs to the application's trusted zone. It returns `true` for `file:` protocols and HTTP connections to `127.0.0.1` or `localhost` [src/main/security-policy.ts:13-20]().
*   **`isHarnessUrl`**: A private utility that specifically checks if a URL is an unencrypted HTTP connection to the loopback interface [src/main/security-policy.ts:1-11]().

### Permission Management
The application implements a "least privilege" model for browser permissions.
*   **`canGrantWindowPermission`**: This function restricts permissions to a single capability: `clipboard-sanitized-write`. This permission is only granted if the request originates from the `isMainFrame` and the URL satisfies `isHarnessUrl` [src/main/security-policy.ts:22-33]().
*   **Clipboard Restrictions**: Specifically, `clipboard-read` is explicitly denied even for trusted URLs to prevent sensitive data leakage from the host to the guest [test/runtime.test.ts:116-118]().

### Logical Flow: Navigation Security

The following diagram illustrates how the `secureWindow` function handles navigation and window opening requests.

**Navigation and Permission Enforcement**
```mermaid
graph TD
    subgraph "Navigation Logic"
        A["Navigation Request (URL)"] --> B{"isTrustedAppUrl?"}
        B -- "Yes" --> C["Allow Navigation"]
        B -- "No" --> D{"Is HTTP/HTTPS?"}
        D -- "Yes" --> E["shell.openExternal(url)"]
        D -- "No" --> F["Deny/Block"]
    end

    subgraph "Permission Logic"
        P["Permission Request"] --> Q{"Is 'clipboard-sanitized-write'?"}
        Q -- "No" --> R["Deny Permission"]
        Q -- "Yes" --> S{"isMainFrame && isHarnessUrl?"}
        S -- "Yes" --> T["Grant Permission"]
        S -- "No" --> R
    end
```
**Sources:** [src/main/security.ts:4-33](), [src/main/security-policy.ts:22-33]()

## Window Navigation Control

Navigation within the Electron renderer is managed to ensure that unnecessary reloads do not occur when the Harness instance is already active, while also handling specific Electron error states.

### Harness Activation Logic
*   **`shouldLoadHarnessUrl`**: Determines if the `BrowserWindow` needs to perform a new load operation. It returns `true` if the window is currently empty (`about:blank`) or if the origin of the `targetUrl` differs from the `currentUrl` (e.g., after a Harness restart on a different port) [src/main/window-navigation.ts:1-9]().
*   **State Preservation**: If the Harness instance is focused and the origins match, the current page state is preserved instead of reloading the root URL [test/runtime.test.ts:140-147]().

### Error Handling
*   **`isAbortedNavigationError`**: Electron frequently throws `ERR_ABORTED` (errno -3) when a navigation is cancelled (e.g., by a new navigation starting immediately after). This utility identifies these non-fatal errors to prevent them from triggering failure UI components [src/main/window-navigation.ts:11-21]().

**Navigation Control Entity Mapping**
```mermaid
classDiagram
    class "window-navigation.ts" {
        +shouldLoadHarnessUrl(currentUrl, targetUrl)
        +isAbortedNavigationError(error)
    }
    class "security-policy.ts" {
        +isTrustedAppUrl(rawUrl)
        +canGrantWindowPermission(permission, requestingUrl, isMainFrame)
    }
    class "security.ts" {
        +secureWindow(window)
    }

    "security.ts" ..> "security-policy.ts" : calls
    "window-navigation.ts" <.. "test/runtime.test.ts" : validates
```
**Sources:** [src/main/window-navigation.ts:1-21](), [src/main/security-policy.ts:1-33](), [src/main/security.ts:1-33]()

## Hardened Window Configuration

The `secureWindow` function applies several layers of protection to every `BrowserWindow` instance:

| Feature | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Window Open Handler** | Redirects untrusted URLs to the system default browser via `shell.openExternal`. | [src/main/security.ts:5-9]() |
| **Navigation Guard** | Prevents `will-navigate` for untrusted URLs and invokes `event.preventDefault()`. | [src/main/security.ts:11-15]() |
| **WebView Blocking** | Disables the creation of `<webview>` tags by blocking `will-attach-webview`. | [src/main/security.ts:17-17]() |
| **Permission Checks** | Overrides `setPermissionCheckHandler` and `setPermissionRequestHandler` using `canGrantWindowPermission`. | [src/main/security.ts:18-32]() |

### Sandbox and Context Isolation
Although not explicitly detailed in the provided snippets, the application architecture relies on `contextIsolation` and `sandbox: true` within the `BrowserWindow` constructor (implied by the use of `contextBridge` in the preload layer). The `secureWindow` function complements these Electron-native features by managing the lifecycle of navigation events [src/main/security.ts:4-33]().

**Sources:** [src/main/security.ts:4-33](), [test/runtime.test.ts:91-137]()

---

# Page: Launch Root and State Management

# Launch Root and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/state/launch-root.ts](src/main/state/launch-root.ts)
- [src/shared/contracts.ts](src/shared/contracts.ts)
- [test/launch-root.test.ts](test/launch-root.test.ts)
- [tsconfig.node.json](tsconfig.node.json)

</details>



The `launch-root` directory is a critical persistent storage location within the DSH Desktop environment. It serves as the primary data directory for the Harness child process, ensuring that user profiles, session data, and plugin configurations persist across application restarts and updates. This page details the implementation of the launch root and the shared state contracts used to communicate the health and status of the runtime to the UI.

## The Launch Root Directory

The application utilizes a specific subdirectory within the standard Electron `userData` path to isolate Harness-related data from the host Electron application's metadata (like cache and cookies).

### Implementation and Location

The path is deterministically generated by joining the `userData` path with the string `launch-root` [src/main/state/launch-root.ts:4-6](). During the bootstrapping phase, the application invokes `ensureLaunchRoot` to verify the directory exists or create it recursively if it does not [src/main/state/launch-root.ts:8-12]().

| Function | Purpose |
| :--- | :--- |
| `launchRootPath(userDataPath)` | Returns the absolute path to the `launch-root` folder [src/main/state/launch-root.ts:4-6](). |
| `ensureLaunchRoot(userDataPath)` | Asynchronously ensures the directory exists on disk and returns the path [src/main/state/launch-root.ts:8-12](). |

### Logical Data Flow: Directory Initialization

The following diagram illustrates how the `HarnessRuntime` interacts with the `launch-root` utility during startup.

**Launch Root Initialization Sequence**
```mermaid
sequenceDiagram
    participant M as "Electron Main Process"
    participant L as "launch-root.ts"
    participant FS as "Node.js File System"
    participant H as "HarnessRuntime"

    M->>L: "ensureLaunchRoot(app.getPath('userData'))"
    L->>FS: "mkdir(launchRoot, { recursive: true })"
    FS-->>L: Success
    L-->>M: return launchRootPath
    M->>H: "initialize(launchRootPath)"
    Note over H: Harness process starts using<br/>launch-root as its CWD/Data Dir
```
**Sources:** [src/main/state/launch-root.ts:8-12](), [test/launch-root.test.ts:20-29]()

---

## Shared State Contracts

DSH Desktop uses standardized interfaces to synchronize state between the Main process (Host), the Harness process (Guest), and the Renderer (UI). These are defined in `src/shared/contracts.ts`.

### RuntimeSnapshot

The `RuntimeSnapshot` interface represents the point-in-time health and configuration of the Harness child process [src/shared/contracts.ts:8-14]().

*   **`phase`**: A `RuntimePhase` union type (`idle`, `starting`, `ready`, `stopping`, `failed`) [src/shared/contracts.ts:1-6]().
*   **`message`**: A human-readable status string [src/shared/contracts.ts:10]().
*   **`launchDirectory`**: The absolute path to the `launch-root` currently in use [src/shared/contracts.ts:11]().
*   **`logs`**: An array of recent log strings captured from the Harness process [src/shared/contracts.ts:12]().
*   **`url`**: The local URL where the Harness server is listening (once `ready`) [src/shared/contracts.ts:13]().

### UpdateStatus

The `UpdateStatus` interface tracks the lifecycle of the auto-update system [src/shared/contracts.ts:26-33]().

*   **`phase`**: An `UpdatePhase` union type ranging from `checking` to `downloaded` or `error` [src/shared/contracts.ts:16-24]().
*   **`percent`**: Numerical progress of the download [src/shared/contracts.ts:30]().
*   **`manual`**: Boolean indicating if the update check was triggered by the user [src/shared/contracts.ts:32]().

**Entity Mapping: State Contracts**
```mermaid
classDiagram
    class "RuntimeSnapshot" {
        +RuntimePhase phase
        +string message
        +string launchDirectory
        +string[] logs
        +string url
    }
    class "UpdateStatus" {
        +UpdatePhase phase
        +string currentVersion
        +string availableVersion
        +number percent
        +boolean manual
    }
    class "RuntimePhase" <<enumeration>> {
        idle
        starting
        ready
        stopping
        failed
    }
    class "UpdatePhase" <<enumeration>> {
        checking
        available
        downloading
        downloaded
        error
    }

    "RuntimeSnapshot" ..> "RuntimePhase"
    "UpdateStatus" ..> "UpdatePhase"
```
**Sources:** [src/shared/contracts.ts:1-33]()

---

## Persistence and Idempotency

The `ensureLaunchRoot` function is designed to be idempotent, meaning it can be called multiple times (e.g., on every app launch or window reload) without causing errors or data loss if the directory already exists [test/launch-root.test.ts:20-29]().

### Data Layout in Launch Root
While the internal structure of the `launch-root` is managed by the Harness guest process, it typically contains:
1.  **Profiles**: User-specific settings and configurations.
2.  **Sessions**: Database files or JSON stores for chat history.
3.  **Plugins**: Downloaded or sideloaded extensions for the DSH environment.

By centralizing these in `userData/launch-root`, the application ensures that deleting the Electron `Cache` or `Local Storage` (via system tools) does not inadvertently wipe the user's primary DSH data, as it resides in a sibling directory managed explicitly by the host [test/launch-root.test.ts:14-18]().

**Sources:** [src/main/state/launch-root.ts:1-12](), [test/launch-root.test.ts:1-30]()

---

# Page: Auto-Update System

# Auto-Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/merge-mac-update-metadata.mjs](scripts/merge-mac-update-metadata.mjs)
- [src/main/update/update-manager.ts](src/main/update/update-manager.ts)
- [src/main/update/update-policy.ts](src/main/update/update-policy.ts)
- [src/main/update/update-state.ts](src/main/update/update-state.ts)
- [src/preload/update-view.ts](src/preload/update-view.ts)
- [test/update-state.test.ts](test/update-state.test.ts)
- [test/update-ui.test.ts](test/update-ui.test.ts)
- [test/update.test.ts](test/update.test.ts)

</details>



The Auto-Update System provides a managed lifecycle for detecting, downloading, and installing application updates. It leverages `electron-updater` for transport while implementing a custom state machine to coordinate background checks, manual triggers, and UI synchronization across multiple windows.

### Sources:
- [src/main/update/update-manager.ts:1-185]()
- [src/main/update/update-state.ts:1-46]()

---

## Update Lifecycle and State Machine

The update process is governed by a central state machine defined in `update-state.ts`. The `UpdateStatus` object tracks the current `phase`, version information, download progress, and whether the check was user-initiated (`manual`).

### Update Phases
The system transitions through the following phases:
| Phase | Description |
| :--- | :--- |
| `idle` | Initial state; no update activity. |
| `checking` | Querying the update server for new releases. |
| `available` | A new version has been found and download is starting. |
| `downloading` | Update payload is being transferred (includes `percent` progress). |
| `downloaded` | Update is staged locally and ready for installation. |
| `up-to-date` | No updates available for the current version. |
| `unsupported` | Update system disabled (e.g., Linux or dev environment). |
| `error` | A failure occurred during checking or downloading. |

### State Transition Diagram
This diagram maps the `UpdateStateEvent` types to the resulting `UpdateStatus` phases managed by the `reduceUpdateStatus` function.

```mermaid
graph TD
    "initialUpdateStatus()" --> [phase: "idle"]
    [phase: "idle"] -- "{ type: 'check' }" --> [phase: "checking"]
    [phase: "checking"] -- "{ type: 'available' }" --> [phase: "available"]
    [phase: "checking"] -- "{ type: 'not-available' }" --> [phase: "up-to-date"]
    [phase: "available"] -- "{ type: 'progress' }" --> [phase: "downloading"]
    [phase: "downloading"] -- "{ type: 'downloaded' }" --> [phase: "downloaded"]
    [phase: "downloaded"] -- "installDownloadedUpdate()" --> "App Restart"
    [phase: "any"] -- "{ type: 'error' }" --> [phase: "error"]
    [phase: "any"] -- "{ type: 'reset' }" --> [phase: "idle"]
```

### Sources:
- [src/main/update/update-state.ts:3-41]()
- [src/main/update/update-manager.ts:132-152]()
- [test/update-state.test.ts:8-29]()

---

## UpdateManager Implementation

The `UpdateManager` (in `src/main/update/update-manager.ts`) coordinates the `electron-updater` logic with the application's lifecycle.

### Key Functions
- `startUpdateManager`: Initializes the updater, configures event listeners, and schedules the initial check with a jittered delay [src/main/update/update-manager.ts:42-62]().
- `checkForUpdates`: Triggers a check. If `manual: true`, the UI will display transient states like `checking` or `up-to-date` [src/main/update/update-manager.ts:64-95]().
- `installDownloadedUpdate`: Invokes `autoUpdater.quitAndInstall` after executing a `prepareToInstall` callback (typically used to shut down the Harness guest process) [src/main/update/update-manager.ts:97-109]().
- `transition`: Updates the internal `status` using the reducer and broadcasts the new state to all open `BrowserWindow` instances via the `updates:status-changed` IPC channel [src/main/update/update-manager.ts:154-167]().

### Policy Constants
Update behavior is constrained by policies defined in `update-policy.ts`:
- **Interval**: Checks occur every 6 hours (`UPDATE_CHECK_INTERVAL_MS`) [src/main/update/update-policy.ts:1]().
- **Startup Delay**: The first check is delayed by 15s + random jitter to prevent resource contention during boot [src/main/update/update-policy.ts:2-3]().
- **Resume Check**: The `powerMonitor` triggers a check on system wake if the interval has elapsed [src/main/update/update-manager.ts:175-177]().

### Platform Support
Auto-updates are strictly limited to packaged builds on macOS (`darwin`) and Windows (`win32`) [src/main/update/update-policy.ts:5-7]().

### Sources:
- [src/main/update/update-manager.ts:35-40]()
- [src/main/update/update-policy.ts:1-11]()
- [test/update.test.ts:23-35]()

---

## IPC Communication Bridge

The system uses three primary IPC channels to communicate between the Main process and the Preload/Renderer layers.

| Channel | Type | Direction | Purpose |
| :--- | :--- | :--- | :--- |
| `updates:status` | Handle | Renderer -> Main | Requests the current `UpdateStatus` snapshot. |
| `updates:install` | Handle | Renderer -> Main | Triggers the installation of a downloaded update. |
| `updates:status-changed` | Send | Main -> Renderer | Broadcasts status changes (e.g., progress updates). |

### Data Flow Entity Mapping
The following diagram associates code entities with the data flow across the IPC boundary.

```mermaid
sequenceDiagram
    participant R as "Renderer (UI)"
    participant P as "Preload (update-view.ts)"
    participant M as "Main (UpdateManager)"
    participant U as "electron-updater"

    Note over M,U: "startUpdateManager()"
    U->>M: "update-available"
    M->>M: "transition({ type: 'available' })"
    M-->>R: "IPC: updates:status-changed"
    R->>P: "shouldShowUpdate(status)"
    
    Note over R,M: "User clicks 'Install'"
    R->>M: "IPC: invoke('updates:install')"
    M->>M: "installing = true"
    M->>U: "quitAndInstall(false, true)"
```

### Sources:
- [src/main/update/update-manager.ts:35-40]()
- [src/main/update/update-manager.ts:164-166]()
- [src/preload/update-view.ts:5-8]()

---

## Preload Update UI

The update UI is managed by the preload layer to ensure it remains functional even if the Harness guest process fails or is unresponsive.

### Visibility Logic
The `shouldShowUpdate` function determines if the update card should be visible [src/preload/update-view.ts:5-8]():
1. **Always Show**: If `phase` is `available`, `downloading`, or `downloaded`.
2. **Manual Only**: If the user clicked "Check for Updates", show `checking`, `up-to-date`, `error`, or `unsupported` states.

### Localization
The `updateMessage` function provides localized strings for the update card in English (`en`) and Chinese (`zh`) [src/preload/update-view.ts:19-43]().

### Sources:
- [src/preload/update-view.ts:1-43]()
- [test/update-ui.test.ts:18-40]()

---

## macOS Metadata Merging

Because DSH Desktop produces separate builds for Apple Silicon (`arm64`) and Intel (`x64`), the update metadata must be merged into a single `latest-mac.yml` file to allow the `autoUpdater` to select the correct architecture payload.

The script `scripts/merge-mac-update-metadata.mjs` performs this task by:
1. Verifying both architectures have matching version numbers [scripts/merge-mac-update-metadata.mjs:8-10]().
2. Deduplicating the file list and ensuring `.zip` payloads exist for both [scripts/merge-mac-update-metadata.mjs:12-16]().
3. Selecting the most recent `releaseDate` [scripts/merge-mac-update-metadata.mjs:23]().

### Sources:
- [scripts/merge-mac-update-metadata.mjs:5-25]()
- [test/update.test.ts:37-74]()

---

# Page: Preload Layer and Renderer Bridge

# Preload Layer and Renderer Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/preload/index.ts](src/preload/index.ts)
- [src/preload/update-view.ts](src/preload/update-view.ts)

</details>



The Preload Layer serves as the secure communication bridge between the sandboxed renderer (the DSH user interface) and the privileged Electron main process. Because the renderer is configured with `contextIsolation: true` and `sandbox: true`, it cannot access Node.js APIs or Electron's `ipcRenderer` directly. The preload script, executed in a separate context, injects specific UI elements and IPC handlers to extend the functionality of the upstream web application.

## Bridge Architecture

The bridge is implemented in `src/preload/index.ts`. It performs two primary roles:
1.  **IPC Orchestration**: Relaying status events from the Main process (such as update progress or mobile connection states) to the UI.
2.  **DOM Injection**: Using `MutationObserver` and direct DOM manipulation to insert desktop-specific features into the upstream React-based application without modifying the core source code.

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level bridge responsibilities map to specific code entities within the preload script.

| System Name | Code Entity | Role |
| :--- | :--- | :--- |
| **Update Manager** | `applyStatus` | Receives `UpdateStatus` and triggers UI re-renders [src/preload/index.ts:112-120]() |
| **Update View Logic** | `shouldShowUpdate` | Determines if the update card should be visible [src/preload/update-view.ts:5-8]() |
| **Mobile Integration** | `mountMobileButton` | Injects the phone connection button into the sidebar footer [src/preload/index.ts:25-49]() |
| **Mobile Polling** | `refreshMobileStatus` | Periodically invokes `mobile:status` via IPC [src/preload/index.ts:65-73]() |

### Bridge Interaction Flow

The diagram below shows the data flow from the Main process through the Preload bridge into the injected UI components.

```mermaid
graph TD
    subgraph "Main Process"
        UP[UpdateManager]
        MB[LanMobileBridge]
    end

    subgraph "Preload Script (src/preload/index.ts)"
        IPC[ipcRenderer.on]
        MO["MutationObserver (mobileButtonObserver)"]
        UI["render() / mount()"]
    end

    subgraph "Renderer DOM"
        SDK["Upstream DSH UI"]
        UC["Update Card (Shadow DOM)"]
        CB["Mobile Connect Button"]
    end

    UP -- "updates:status-changed" --> IPC
    IPC -- "applyStatus()" --> UI
    UI -- "Injects" --> UC
    
    MB -- "mobile:status" --> IPC
    MO -- "Observes Sidebar" --> CB
    IPC -- "refreshMobileStatus()" --> CB
```
Sources: [src/preload/index.ts:23-25](), [src/preload/index.ts:75-86](), [src/preload/index.ts:112-115]()

## Key Subsystems

### Update Notification UI
The preload script manages a persistent update notification card that appears at the bottom-right of the window. This UI is encapsulated within a **closed Shadow DOM** to prevent CSS leakage from the main application. It tracks the lifecycle of an update from "checking" to "downloaded" and provides a "Restart and install" action that triggers the `updates:install` IPC call.

For details, see [Update Notification UI](#3.1).

### Mobile Connect Button
To facilitate the LAN Mobile feature, the preload script monitors the application's sidebar for the presence of a footer element (`[data-dsh-sidebar-footer]`). Once found, it injects a "Connect phone" button. The button's visibility and state (connected/disconnected) are synchronized with the `LanMobileBridge` in the main process through a 1-second polling interval.

For details, see [Mobile Connect Button](#3.2).

## Implementation Details

### UI Initialization
The `initializeUi` function bootstraps the bridge by mounting the update root and starting the `MutationObserver` for the mobile button. It also initiates the polling timer for mobile status.

*   **Update Root**: Created with `ROOT_ID = 'dsh-desktop-update-root'` [src/preload/index.ts:10-15]().
*   **Mobile Button**: Identified by `MOBILE_BUTTON_ID = 'dsh-desktop-mobile-button'` [src/preload/index.ts:11-11]().
*   **Polling**: `mobileStatusTimer` runs every 1000ms [src/preload/index.ts:85-85]().

### State Synchronization
The bridge maintains local variables to track UI state that isn't stored in the Main process, such as whether a specific update version has been dismissed by the user.

*   `dismissedVersion`: Stores the version string of an update the user chose to hide [src/preload/index.ts:17-17]().
*   `installing`: A boolean flag to prevent multiple clicks on the "Restart and install" button [src/preload/index.ts:19-19]().

Sources: [src/preload/index.ts:10-23](), [src/preload/index.ts:75-86](), [src/preload/update-view.ts:10-17]()

---

# Page: Update Notification UI

# Update Notification UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/preload/index.ts](src/preload/index.ts)
- [src/preload/update-view.ts](src/preload/update-view.ts)
- [test/update-ui.test.ts](test/update-ui.test.ts)

</details>



The Update Notification UI is a self-contained, sandboxed interface injected into the renderer process via the preload script. It provides real-time feedback on the auto-update lifecycle without requiring modifications to the guest application's source code. The UI is implemented using a **Shadow DOM** to ensure style isolation and prevent conflicts with the host application's CSS.

## Overview and Injection Mechanism

The update UI is managed by the preload script, which listens for IPC events from the `UpdateManager` in the main process. It creates a fixed-position container at the bottom-right of the viewport and encapsulates the notification card within a closed Shadow Root [src/preload/index.ts:91-108]().

### Data Flow: Main to Preload

The communication follows a specific IPC pattern:
1.  **Subscription**: The preload script listens on the `updates:status-changed` channel [src/preload/index.ts:246-248]().
2.  **State Sync**: Upon receiving a new `UpdateStatus` object, the `applyStatus` function updates the local state and triggers a re-render [src/preload/index.ts:112-120]().
3.  **Action**: When a user clicks "Restart and install", the preload script invokes the `updates:install` IPC handler [src/preload/index.ts:184-189]().

### UI Lifecycle Diagram

The following diagram illustrates the transition from the "Natural Language" update states to the internal code entities and IPC triggers.

"Update UI Lifecycle and IPC Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'New Update Available'"]
        B["'Downloading...'"]
        C["'Ready to Install'"]
        D["'Error occurred'"]
    end

    subgraph "Code Entity Space (Preload & Shared)"
        S["UpdateStatus (Contract)"]
        P["applyStatus()"]
        R["render()"]
        SH["shouldShowUpdate()"]
        IS["isUpdateDismissed()"]
    end

    subgraph "Main Process IPC"
        IPC_S["updates:status-changed"]
        IPC_I["updates:install"]
    end

    A -->|phase: 'available'| S
    B -->|phase: 'downloading'| S
    C -->|phase: 'downloaded'| S
    D -->|phase: 'error'| S

    IPC_S -.->|Status Object| P
    P --> R
    R --> SH
    R --> IS
    
    R -->|User Clicks Install| IPC_I
```
Sources: [src/preload/index.ts:112-120](), [src/preload/index.ts:122-132](), [src/preload/update-view.ts:5-17](), [src/shared/contracts.ts]()

## Rendering Logic and Visibility

The visibility of the update card is determined by two primary factors: the current phase of the update and whether the user has manually requested a check.

### Visibility Rules
The `shouldShowUpdate` function defines the visibility logic [src/preload/update-view.ts:5-8]():
*   **Automatic Display**: Shown during `available`, `downloading`, and `downloaded` phases.
*   **Manual Display**: If `status.manual` is true, it also shows `checking`, `up-to-date`, `error`, and `unsupported` phases.
*   **Background Silence**: Automatic background checks (`checking` phase where `manual: false`) remain hidden to minimize user interruption [test/update-ui.test.ts:19-27]().

### Dismissal Logic
Users can dismiss the notification. The dismissal is tracked by `dismissedVersion` or `dismissedTransientPhase` [src/preload/index.ts:209-217]().
*   If an `availableVersion` exists, the UI stays hidden for that specific version until a new version is detected [src/preload/update-view.ts:10-17]().
*   Transient phases (like an error message) are dismissed by phase type [src/preload/index.ts:214-215]().

## UI Components

The UI is constructed using vanilla DOM APIs to avoid external dependencies in the preload layer.

| Component | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Container** | Fixed `div` with `z-index: 2147483646` and `ROOT_ID`. | [src/preload/index.ts:91-101]() |
| **Shadow Root** | Created with `{ mode: 'closed' }` for strict isolation. | [src/preload/index.ts:103]() |
| **Progress Bar** | ARIA-compliant `progressbar` using `status.percent`. | [src/preload/index.ts:156-166]() |
| **Action Buttons** | Primary (Install) and Secondary (Later) buttons. | [src/preload/index.ts:168-194]() |
| **Indicator** | A `spinner` for busy states or a `dot` for static states. | [src/preload/index.ts:140-143]() |

### Localization
The UI supports English (`en`) and Chinese (`zh`) based on `navigator.language` [src/preload/index.ts:12](). Strings are resolved via `updateMessage()` [src/preload/update-view.ts:19-43]().

"Update UI Component Data Flow"
```mermaid
flowchart LR
    subgraph "UpdateStatus Object"
        Phase["phase"]
        Ver["availableVersion"]
        Pct["percent"]
        Msg["message"]
    end

    subgraph "DOM Construction"
        UM["updateMessage()"]
        Card["element('aside', 'card')"]
        Prog["Progress Bar"]
        Act["Action Buttons"]
    end

    Phase --> UM
    Ver --> UM
    Pct -->|width %| Prog
    Phase -->|'downloading'| Prog
    Phase -->|'downloaded'| Act
    UM -->|textContent| Card
```
Sources: [src/preload/index.ts:146-194](), [src/preload/update-view.ts:19-43]()

## Technical Implementation Details

### Shadow DOM Mounting
The UI is injected into the `document.documentElement` to ensure it persists across body replacements in the guest app [src/preload/index.ts:108](). The `mount()` function ensures the root element is only created once [src/preload/index.ts:88-90]().

### Busy State Detection
The UI displays a spinner if the update process is in a "busy" phase. This is calculated by `isBusy()`:
*   Phases: `checking`, `downloading` [src/preload/index.ts:219-221]().

### Error Handling
If the `UpdateStatus` contains an `error` phase, the UI displays the `status.message` (if available) to provide technical context for the failure [src/preload/index.ts:150-154]().

Sources: [src/preload/index.ts:88-120](), [src/preload/update-view.ts:38-39](), [test/update-ui.test.ts:42-58]()

---

# Page: Mobile Connect Button

# Mobile Connect Button

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/index.ts](src/main/index.ts)
- [src/preload/index.ts](src/preload/index.ts)

</details>



The **Mobile Connect Button** is a UI component injected by the preload script into the sandboxed renderer's sidebar. It serves as the entry point for the **LAN Mobile Integration**, allowing users to pair their mobile devices with the desktop application to access chat sessions over a local network.

## Implementation Overview

Because the DSH Desktop renderer (the "Guest") is a third-party web application, the desktop-specific mobile pairing features are injected at runtime via the preload script. This script uses a `MutationObserver` to detect when the sidebar footer is available in the DOM and then mounts a custom button that communicates with the Electron Main process via IPC.

### Key Logic Flow
1.  **Injection**: The preload script watches for the presence of the `[data-dsh-sidebar-footer]` element [src/preload/index.ts:33-34]().
2.  **State Management**: The button's visual state (connected vs. disconnected) is determined by polling the Main process via `mobile:status` [src/preload/index.ts:65-73]().
3.  **Interaction**: Clicking the button triggers the `mobile:open-pairing` IPC call [src/preload/index.ts:41-45](), which opens the pairing management window.

## Component Architecture

The following diagram illustrates how the preload script bridges the gap between the DSH Web Frontend DOM and the Electron Main process.

### Mobile Button Injection Bridge
```mermaid
graph TD
    subgraph "Renderer Process (DSH Web Frontend)"
        DOM["Document DOM"]
        MO["MutationObserver"]
        Btn["Mobile Connect Button (#dsh-desktop-mobile-button)"]
    end

    subgraph "Preload Script (Context Isolated)"
        Init["initializeUi()"]
        Mount["mountMobileButton()"]
        Refresh["refreshMobileStatus()"]
    end

    subgraph "Main Process"
        IPCHandler["IPC Main Handlers"]
        Bridge["LanMobileBridge"]
    end

    Init --> MO
    MO -- "detects [data-dsh-sidebar-footer]" --> Mount
    Mount -- "injects" --> Btn
    Refresh -- "ipcRenderer.invoke('mobile:status')" --> IPCHandler
    IPCHandler -- "queries" --> Bridge
    Btn -- "click -> mobile:open-pairing" --> IPCHandler
```
**Sources:** [src/preload/index.ts:25-49](), [src/preload/index.ts:65-73](), [src/preload/index.ts:75-86]()

## Mounting and Observation

The button cannot be injected immediately on page load because the DSH sidebar is rendered dynamically by the guest application. The preload script uses a `MutationObserver` to handle the lifecycle of the sidebar.

| Entity | Role |
| :--- | :--- |
| `mobileButtonObserver` | A `MutationObserver` watching `document.documentElement` for child list and attribute changes [src/preload/index.ts:23](), [src/preload/index.ts:78-83](). |
| `mountMobileButton` | Finds the `[data-dsh-sidebar-footer]` element and appends the button if it doesn't exist [src/preload/index.ts:33-47](). |
| `data-dsh-sidebar-wide` | An attribute on the sidebar root used to determine if the button should be hidden when the sidebar is collapsed [src/preload/index.ts:53-56](). |

### Styles and Assets
The button uses a custom SVG icon (`phoneIcon`) and styles defined in `mobileButtonStyles` [src/preload/index.ts:30](). These are injected into the document head as a style tag with the ID `dsh-desktop-mobile-button-style` to avoid duplication [src/preload/index.ts:26-32]().

**Sources:** [src/preload/index.ts:25-49](), [src/preload/index.ts:285-334]() (for styles/icons).

## IPC Data Flow

The button relies on two primary IPC channels to synchronize its state with the `LanMobileBridge` running in the Main process.

### Mobile Connectivity Sequence
```mermaid
sequenceDiagram
    participant P as Preload Script
    participant M as Main Process (index.ts)
    participant B as LanMobileBridge

    Note over P: window.setInterval (1000ms)
    P->>M: invoke("mobile:status")
    M->>B: isConnected()
    B-->>M: boolean
    M-->>P: { connected: boolean }
    
    alt Status Changed
        P->>P: renderMobileButton()
        Note right of P: Update CSS class .is-connected
    end

    P->>M: invoke("mobile:open-pairing")
    Note over M: Opens pairing window/tab
```
**Sources:** [src/preload/index.ts:65-73](), [src/preload/index.ts:85](), [src/main/index.ts:291-293]()

## State and Localization

The button's appearance and accessibility labels change based on the `phoneConnected` state and the user's locale.

### State Transitions
| State | `is-connected` class | Label (EN) | Label (ZH) | Visibility |
| :--- | :--- | :--- | :--- | :--- |
| **Connected** | Present | Manage phone connection | 管理手机连接 | Always visible |
| **Disconnected** | Absent | Connect phone | 连接手机 | Hidden if sidebar is collapsed |

The `renderMobileButton` function handles these updates by checking `root.dataset.dshSidebarWide` and the local `phoneConnected` variable [src/preload/index.ts:51-63]().

**Sources:** [src/preload/index.ts:51-63](), [src/preload/index.ts:12]()

---

# Page: LAN Mobile Integration

# LAN Mobile Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/mobile/lan-mobile-bridge.ts](src/main/mobile/lan-mobile-bridge.ts)
- [src/main/mobile/lan-mobile-pages.ts](src/main/mobile/lan-mobile-pages.ts)

</details>



The **LAN Mobile Integration** allows users to control their DSH Desktop instance from a mobile device within the same local network. It facilitates a secure pairing mechanism, a proxied RPC interface for interacting with the Harness process, and a server-side-rendered mobile UI.

## System Overview

The integration consists of a lightweight HTTP server (`LanMobileBridge`) that serves three primary purposes:
1.  **Pairing**: Generating short-lived tokens and QR codes to establish a trusted connection between the desktop and a mobile device.
2.  **RPC Proxy**: Providing a restricted gateway to the Harness backend, allowing the mobile client to list workspaces, manage sessions, and send prompts.
3.  **UI Delivery**: Serving no-framework, server-side-rendered (SSR) HTML pages for the mobile chat interface and the desktop pairing management screen.

### High-Level Interaction Flow

The following diagram illustrates the relationship between the desktop host, the bridge server, and the mobile client:

```mermaid
graph TD
    subgraph "Desktop Host (Electron Main)"
        [LanMobileBridge]
        [HarnessProcess]
    end

    subgraph "Mobile Device"
        [MobileBrowser]
    end

    [MobileBrowser] -- "1. Scan QR / GET /pair?token=..." --> [LanMobileBridge]
    [LanMobileBridge] -- "2. Notify Desktop" --> [LanMobileBridge]
    [MobileBrowser] -- "3. Long-poll /wait/:id" --> [LanMobileBridge]
    [LanMobileBridge] -- "4. POST /rpc (restricted)" --> [HarnessProcess]
    [HarnessProcess] -- "5. Return Data" --> [LanMobileBridge]
    [LanMobileBridge] -- "6. Proxy JSON" --> [MobileBrowser]
```

**Sources:**
- [src/main/mobile/lan-mobile-bridge.ts:50-61]() (Class definition and constructor)
- [src/main/mobile/lan-mobile-bridge.ts:101-109]() (Pairing URL generation)
- [src/main/mobile/lan-mobile-bridge.ts:12-19]() (RPC allowlist definition)

---

## LanMobileBridge Server

The `LanMobileBridge` class implements a Node.js `http.Server` that handles all mobile-related traffic. It enforces strict security boundaries, including IP filtering to ensure only private network addresses can connect, and timing-safe token comparisons for session validation.

Key responsibilities include:
*   **Token Lifecycle**: Rotating pairing tokens every 5 minutes (`PAIRING_TTL_MS`) [src/main/mobile/lan-mobile-bridge.ts:10-10]().
*   **Endpoint Routing**: Distinguishing between loopback-only `/desktop` routes and LAN-accessible `/mobile` routes [src/main/mobile/lan-mobile-bridge.ts:162-210]().
*   **Security**: Verifying `isPrivateAddress` and `isLoopbackAddress` for every request [src/main/mobile/lan-mobile-bridge.ts:127-128]().

For technical details on the server implementation, security checks, and RPC forwarding, see **[LanMobileBridge Server](#4.1)**.

**Sources:**
- [src/main/mobile/lan-mobile-bridge.ts:70-79]() (Server creation and listening)
- [src/main/mobile/lan-mobile-bridge.ts:112-115]() (Token rotation)

---

## Mobile UI Pages

Instead of shipping a heavy frontend framework to the mobile device, the bridge generates static HTML strings with embedded CSS and minimal vanilla JavaScript. This ensures fast loading over LAN and eliminates the need for a complex mobile build pipeline.

The system renders three distinct views:
1.  **Mobile Chat SPA**: A single-page application for interacting with the AI [src/main/mobile/lan-mobile-pages.ts:5-29]().
2.  **Desktop Pairing Page**: Displays the QR code and active connection status [src/main/mobile/lan-mobile-pages.ts:31-45]().
3.  **Approval Wait Screen**: A polling-based UI shown on the mobile device while waiting for the user to approve the connection on the desktop [src/main/mobile/lan-mobile-pages.ts:47-60]().

For details on the CSS-in-JS approach, markdown rendering, and the polling architecture, see **[Mobile UI Pages](#4.2)**.

**Sources:**
- [src/main/mobile/lan-mobile-pages.ts:1-60]() (UI rendering functions)

---

## Code Entity Map

This diagram maps the natural language concepts of the mobile integration to their specific code entities in the `src/main/mobile` directory.

```mermaid
classDiagram
    class "Pairing System" {
        LanMobileBridge.rotatePairingToken()
        LanMobileBridge.pendingPairings
        renderDesktopPairingPage()
    }
    class "Security Gateway" {
        isPrivateAddress()
        isLoopbackAddress()
        verifySameOrigin()
        RPC_ALLOWLIST
    }
    class "UI Generation" {
        renderMobilePage()
        renderPairingWaitPage()
        MobilePageOptions
    }
    class "Network Bridge" {
        LanMobileBridge.handle()
        preferredLanAddress()
        LanMobileBridgeSnapshot
    }

    "Pairing System" --> "Network Bridge" : Uses
    "UI Generation" <-- "Network Bridge" : Calls
    "Security Gateway" -- "Network Bridge" : Protects
```

**Sources:**
- [src/main/mobile/lan-mobile-bridge.ts:12-19]() (RPC_ALLOWLIST)
- [src/main/mobile/lan-mobile-bridge.ts:30-37]() (Snapshot interface)
- [src/main/mobile/lan-mobile-pages.ts:1-3]() (Options interface)

---

# Page: LanMobileBridge Server

# LanMobileBridge Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/mobile/lan-mobile-bridge.ts](src/main/mobile/lan-mobile-bridge.ts)
- [test/lan-mobile-bridge.test.ts](test/lan-mobile-bridge.test.ts)

</details>



The `LanMobileBridge` is a specialized HTTP server designed to facilitate secure, local-network communication between the DSH Desktop application and mobile devices. It enables users to interact with the DSH chat interface and perform allowlisted RPC operations from a mobile browser without exposing the desktop application to the public internet.

## Architecture and Lifecycle

The bridge operates as a standalone HTTP server within the Electron Main process. It manages a pairing lifecycle that requires physical proximity (via QR code) and explicit user approval on the desktop.

### Server Lifecycle
The server is managed by the `LanMobileBridge` class, which handles startup, shutdown, and token rotation.

*   **Startup**: The `start()` method initializes the `http.createServer` instance, binds to `0.0.0.0` on a random available port (or a specified one), and generates an initial pairing token [src/main/mobile/lan-mobile-bridge.ts:63-82]().
*   **Token Rotation**: To prevent stale pairing links from being reused, `rotatePairingToken()` generates a new 32-byte `base64url` token and sets a Time-To-Live (TTL) of 5 minutes [src/main/mobile/lan-mobile-bridge.ts:112-115]().
*   **Shutdown**: The `stop()` method clears all active sessions, pending pairings, and closes the server [src/main/mobile/lan-mobile-bridge.ts:84-94]().

### Code Entity Mapping: Server Components
The following diagram maps the logical server components to their implementation entities.

```mermaid
graph TD
    subgraph "LanMobileBridge Class"
        Server["http.Server (this.server)"]
        Sessions["Map<string, MobileSession> (this.sessions)"]
        Pending["Map<string, PendingPairing> (this.pendingPairings)"]
        Handle["handle(request, response)"]
    end

    subgraph "Request Routing"
        Handle --> DesktopRoute["/desktop/* (Loopback Only)"]
        Handle --> MobileRoute["/pair, /api/* (LAN)"]
        Handle --> AssetRoute["/brand-logo/*, /app-icon"]
    end

    subgraph "Security Layer"
        Handle --> IPFilter["isPrivateAddress()"]
        Handle --> SameOrigin["verifySameOrigin()"]
        Handle --> TokenComp["timingSafeEqual()"]
    end

    DesktopRoute --> RenderDPP["renderDesktopPairingPage"]
    MobileRoute --> RenderMP["renderMobilePage"]
```
Sources: [src/main/mobile/lan-mobile-bridge.ts:50-61](), [src/main/mobile/lan-mobile-bridge.ts:117-130](), [src/main/mobile/lan-mobile-bridge.ts:7-7]()

## Security Protections

The bridge implements several layers of security to ensure that only authorized local devices can access the DSH instance.

### IP Filtering and Network Policy
The server enforces a "Private Network Only" policy.
*   **`isPrivateAddress`**: Verifies that the `remoteAddress` belongs to RFC1918 private ranges (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`) or the loopback address (`127.0.0.1`) [src/main/mobile/lan-mobile-bridge.ts:316-324]().
*   **Loopback Enforcement**: Sensitive desktop management endpoints (e.g., `/desktop/decide`, `/desktop/disconnect`) are strictly limited to the loopback address using `isLoopbackAddress` [src/main/mobile/lan-mobile-bridge.ts:163-163](), [src/main/mobile/lan-mobile-bridge.ts:180-180]().

### CSRF and Origin Verification
*   **`verifySameOrigin`**: For `POST` requests, the server checks the `Origin` or `Referer` headers against the bridge's own host to prevent Cross-Site Request Forgery [src/main/mobile/lan-mobile-bridge.ts:303-314]().
*   **Security Headers**: Every response includes strict headers: `x-frame-options: DENY`, `x-content-type-options: nosniff`, and a restrictive `content-security-policy` [src/main/mobile/lan-mobile-bridge.ts:118-125]().

### Timing-Safe Token Comparison
When validating session tokens, the bridge uses `timingSafeEqual` from the `node:crypto` module to prevent timing attacks that could reveal the session secret [src/main/mobile/lan-mobile-bridge.ts:293-298]().

Sources: [src/main/mobile/lan-mobile-bridge.ts:118-128](), [src/main/mobile/lan-mobile-bridge.ts:293-298](), [src/main/mobile/lan-mobile-bridge.ts:303-324](), [test/lan-mobile-bridge.test.ts:20-38]()

## Pairing and Session Management

The pairing flow ensures that a mobile device cannot connect without the desktop user's consent.

### The Pairing Flow
1.  **QR Generation**: The desktop renders a QR code containing the `pairingUrl` (including the `pairingToken`) [src/main/mobile/lan-mobile-bridge.ts:166-166]().
2.  **Mobile Request**: The mobile device hits `/pair?token=...`. The bridge validates the token and creates a `PendingPairing` entry [src/main/mobile/lan-mobile-bridge.ts:223-238]().
3.  **Desktop Approval**: The desktop UI polls `/desktop/pending`. Once a pending request is found, the user is prompted to approve [src/main/mobile/lan-mobile-bridge.ts:181-185]().
4.  **Decision**: The desktop sends a `POST` to `/desktop/decide`. If approved, the bridge marks the `PendingPairing` as `decision: true` [src/main/mobile/lan-mobile-bridge.ts:202-212]().
5.  **Session Establishment**: The mobile device, polling `/pair/status`, receives the approval and is issued a session cookie containing a unique `MobileSession` token [src/main/mobile/lan-mobile-bridge.ts:246-260]().

### Single-Session Enforcement
The bridge currently enforces a simplified session model where calling `this.sessions.clear()` (e.g., during disconnect) terminates all mobile access [src/main/mobile/lan-mobile-bridge.ts:194-194]().

```mermaid
sequenceDiagram
    participant Mobile as Mobile Browser
    participant Bridge as LanMobileBridge
    participant Desktop as Desktop UI

    Desktop->>Bridge: start()
    Bridge-->>Desktop: pairingUrl (with token)
    Mobile->>Bridge: GET /pair?token=XYZ
    Bridge->>Bridge: Create PendingPairing
    Desktop->>Bridge: GET /desktop/pending
    Bridge-->>Desktop: { id: "pair_123", remoteAddress: "192.168.1.5" }
    Desktop->>Bridge: POST /desktop/decide { approved: true }
    Mobile->>Bridge: GET /pair/status?id=pair_123
    Bridge-->>Mobile: Set-Cookie: session=ABC
```
Sources: [src/main/mobile/lan-mobile-bridge.ts:162-260](), [test/lan-mobile-bridge.test.ts:63-102]()

## RPC Forwarding and Allowlist

Once paired, the mobile device communicates with the DSH Harness via the bridge's RPC proxy.

### RPC Proxy Mechanism
Requests to `/api/rpc` are parsed and validated. If the session is valid, the bridge forwards the request to the `harnessUrl` provided in the `LanMobileBridgeOptions` [src/main/mobile/lan-mobile-bridge.ts:262-286]().

### RPC Allowlist
To prevent mobile devices from executing sensitive system operations (like opening local file paths), the bridge enforces a strict `RPC_ALLOWLIST`. Only the following methods are permitted:
*   `workspace.list`
*   `session.list`, `session.history`, `session.create`, `session.prompt`, `session.cancel`

If a mobile device attempts to call a method not in this list (e.g., `host.openPath`), the bridge returns a `403 Forbidden` [src/main/mobile/lan-mobile-bridge.ts:12-19](), [src/main/mobile/lan-mobile-bridge.ts:272-272]().

### Data Flow: Mobile RPC to Harness
| Step | Action | Entity |
| :--- | :--- | :--- |
| 1 | `POST /api/rpc` | Mobile Client |
| 2 | Session Validation | `getSession(request)` |
| 3 | Method Validation | `RPC_ALLOWLIST.has(body.method)` |
| 4 | Forwarding | `fetch(harnessUrl, ...)` |
| 5 | Response Proxying | `json(response, 200, harnessResult)` |

Sources: [src/main/mobile/lan-mobile-bridge.ts:12-19](), [src/main/mobile/lan-mobile-bridge.ts:262-291](), [test/lan-mobile-bridge.test.ts:111-159]()

---

# Page: Mobile UI Pages

# Mobile UI Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/mobile/lan-mobile-pages.ts](src/main/mobile/lan-mobile-pages.ts)
- [test/lan-mobile-pages.test.ts](test/lan-mobile-pages.test.ts)

</details>



The Mobile UI subsystem is responsible for generating and serving the web-based interfaces that allow users to interact with DSH Desktop via a mobile device on the same local network. Unlike the main Electron application, these pages are server-side-rendered (SSR) strings of HTML, CSS, and vanilla JavaScript, designed to be lightweight, framework-free, and highly responsive.

## Overview

The system provides three distinct pages served by the `LanMobileBridge`:
1.  **Mobile Chat SPA**: A functional chat interface for mobile browsers.
2.  **Desktop Pairing Page**: The QR code and connection management interface shown in the Electron window.
3.  **Mobile Pairing Wait Screen**: A placeholder shown on the phone while waiting for desktop approval.

### Design Philosophy: No-Framework Approach
To ensure maximum compatibility and zero build-time overhead for the mobile assets, the pages are implemented as template strings in `src/main/mobile/lan-mobile-pages.ts` [src/main/mobile/lan-mobile-pages.ts:5-7](). 
- **Vanilla JS**: Uses standard DOM APIs (`document.getElementById`, `fetch`).
- **CSS Variables**: Implements theming (Light/Dark mode) using `:root` variables [src/main/mobile/lan-mobile-pages.ts:19-20]().
- **Zero Dependencies**: No external React/Vue runtime is loaded on the mobile client.

---

## 1. The Mobile Chat SPA (`renderMobilePage`)

The `renderMobilePage` function generates a Single Page Application (SPA) that mimics the core chat functionality of the desktop client.

### Key Features
*   **Viewport Synchronizer**: Uses `visualViewport` and CSS variables (`--app-height`) to handle mobile keyboard overlays and "rubber-banding" effects on iOS [src/main/mobile/lan-mobile-pages.ts:11-22]().
*   **Polling Architecture**: Since WebSockets are not used to minimize bridge complexity, the client performs aggressive polling:
    *   **Status Check**: Calls `/api/status` every 1500ms to monitor connection health [test/lan-mobile-pages.test.ts:58-59]().
    *   **Message Streaming**: When an agent is running, it polls for message chunks at high frequency (250ms), backing off to 750ms when idle [test/lan-mobile-pages.test.ts:23]().
*   **Markdown Renderer**: Includes a custom, lightweight `markdown(text)` function that handles headers, code blocks, lists, and tables without external libraries [test/lan-mobile-pages.test.ts:41-43]().

### Data Flow: Mobile to Desktop
The mobile client communicates with the `LanMobileBridge` via standard REST-like endpoints:

| Action | Endpoint | Implementation Detail |
| :--- | :--- | :--- |
| **List Workspaces** | `/api/workspaces` | Fetches available project contexts. |
| **List Sessions** | `/api/sessions` | Retrieves chat history for a workspace. |
| **Send Message** | `/api/chat` | Proxies the prompt to the Harness runtime. |
| **Status** | `/api/status` | Heartbeat check for the pairing token. |

**Sources:** [src/main/mobile/lan-mobile-pages.ts:5-29](), [test/lan-mobile-pages.test.ts:8-61]()

---

## 2. Desktop Pairing & Management (`renderDesktopPairingPage`)

This page is rendered inside the Electron `BrowserWindow` when the user clicks the "Mobile Connect" button. It handles the lifecycle of the pairing token and allows for disconnection.

### Implementation Details
*   **QR Code Integration**: Accepts a `qrSvg` string generated by the bridge to display the pairing URL [src/main/mobile/lan-mobile-pages.ts:1]().
*   **Dual State**: The page handles two distinct UI states via the `connected` boolean [test/lan-mobile-pages.test.ts:104-116]():
    1.  **Pairing Mode**: Shows the QR code and instructions.
    2.  **Management Mode**: Shows "Phone connected" and a "Disconnect" button [test/lan-mobile-pages.test.ts:80-83]().
*   **Auto-Close**: Includes a "Done" button that invokes `window.close()` once pairing is confirmed [test/lan-mobile-pages.test.ts:83]().

**Sources:** [src/main/mobile/lan-mobile-pages.ts:1-4](), [test/lan-mobile-pages.test.ts:63-85]()

---

## 3. Pairing Wait Screen (`renderPairingWaitPage`)

When a mobile device scans the QR code, it is initially directed to a "Waiting" screen while the desktop user is prompted to approve the connection.

*   **Approval Loop**: The page polls the bridge using the `pairing-id` to check if the desktop has granted access [test/lan-mobile-pages.test.ts:71-72]().
*   **Localization**: Content is localized (English/Chinese) based on the desktop's system settings [test/lan-mobile-pages.test.ts:95-102]().

**Sources:** [src/main/mobile/lan-mobile-pages.ts:5-6](), [test/lan-mobile-pages.test.ts:87-102]()

---

## Technical Architecture Diagrams

### UI Rendering Flow
This diagram maps the natural language concepts of "Pairing" and "Chatting" to the specific rendering functions in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User scans QR Code"]
        B["User chats on Phone"]
        C["User manages connection"]
    end

    subgraph "Code Entity Space (lan-mobile-pages.ts)"
        A --> F1["renderPairingWaitPage()"]
        B --> F2["renderMobilePage()"]
        C --> F3["renderDesktopPairingPage()"]
    end

    subgraph "Output (HTML/JS/CSS)"
        F1 --> O1["'Please confirm on Desktop'"]
        F2 --> O2["Chat SPA (vanilla JS)"]
        F3 --> O3["QR Code + Disconnect UI"]
    end

    style F1 stroke-dasharray: 5 5
    style F2 stroke-dasharray: 5 5
    style F3 stroke-dasharray: 5 5
```
**Sources:** [src/main/mobile/lan-mobile-pages.ts:5-10]()

### Mobile Client Polling & State Sync
This diagram illustrates how the `renderMobilePage` client maintains synchronization with the `HarnessRuntime` via the `LanMobileBridge`.

```mermaid
sequenceDiagram
    participant M as Mobile Browser (renderMobilePage)
    participant B as LanMobileBridge (HTTP Server)
    participant H as HarnessRuntime (DSH Guest)

    Note over M: setInterval(checkConnection, 1500)
    M->>B: GET /api/status
    B-->>M: 200 OK { connected: true }

    Note over M: Polling for Chat Updates
    loop Every 250ms (if agentRunning)
        M->>B: GET /api/sessions/:id
        B->>H: RPC call (get_session)
        H-->>B: Session Data + Messages
        B-->>M: JSON (Markdown formatted on client)
    end

    Note over M: User sends message
    M->>B: POST /api/chat { prompt }
    B->>H: RPC call (append_message)
    H-->>B: Success
    B-->>M: 200 OK
```
**Sources:** [test/lan-mobile-pages.test.ts:23-26](), [test/lan-mobile-pages.test.ts:58-60]()

---

## Key Functions Reference

| Function | Purpose | Key Logic |
| :--- | :--- | :--- |
| `renderMobilePage` | Generates the Chat SPA. | Implements `markdown()` parser, `relativeTime()` formatter, and `visualViewport` listeners [src/main/mobile/lan-mobile-pages.ts:5-28](). |
| `renderDesktopPairingPage` | Generates the Electron-side pairing UI. | Toggles `.phone-connected` class based on bridge state [test/lan-mobile-pages.test.ts:84](). |
| `renderPairingWaitPage` | Generates the mobile-side "Approval Pending" screen. | Displays localization-aware strings like "Please confirm connection request" [test/lan-mobile-pages.test.ts:101](). |

**Sources:** [src/main/mobile/lan-mobile-pages.ts:1-29](), [test/lan-mobile-pages.test.ts:1-117]()

---

# Page: UI Customization and Patching

# UI Customization and Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [docs/images/wechat-group-20260815.png](docs/images/wechat-group-20260815.png)
- [patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch)
- [patches/@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch)
- [scripts/install-brand-assets.mjs](scripts/install-brand-assets.mjs)
- [test/branding-patch.test.ts](test/branding-patch.test.ts)

</details>



DSH Desktop uses a reproducible patching workflow to customize the upstream `@deepseek-ai/dsh` packages. Instead of maintaining a long-lived fork of the Harness monorepo, the project applies surgical modifications to `node_modules` during the installation phase. This ensures that the desktop shell remains compatible with the official DeepSeek Harness while providing a native-first user experience.

### Patching Workflow

The project utilizes `patch-package` to manage UI changes. These patches are stored in the `patches/` directory and are automatically reapplied during `npm install` [README.md:89-90]().

1.  **Modification**: Changes are made directly to the source code within `node_modules`.
2.  **Capture**: The `patch-package` tool generates a `.patch` file representing the diff.
3.  **Persistence**: The `.patch` files are committed to the repository [README.md:142]().
4.  **Application**: The `postinstall` script ensures these changes are present before the build starts [README.md:89-90]().

### Core Customization Areas

The patching system targets three primary functional areas to transform the Harness web experience into a desktop product:

#### 1. Branding and Sidebar
Customizes the visual identity of the application. This includes replacing the standard Harness logo with the **DSH Desktop** brand, adjusting sidebar widths for macOS "traffic light" window controls, and injecting a native-style drag region [test/branding-patch.test.ts:7-24]().
*   For details, see [Branding and Sidebar Patches](#5.1).

#### 2. Model Provider and Onboarding
Overrides the default provider configuration to support third-party models (e.g., SiliconFlow, DeepSeek API) and introduces a desktop-specific onboarding dialog for first-run users [README.md:23-25]().
*   For details, see [Model Provider and Onboarding Patches](#5.2).

#### 3. Native Integration and Presets
Enables desktop-specific features such as the native directory picker, local path link handling for deliverables, and a secure import flow for `.dshpreset` files with trust warnings [README.md:65-66]().
*   For details, see [Preset Transfer, Local Path Links, and Directory Picker Patches](#5.3).

### System Architecture: Patch Injection

The following diagram illustrates how patches and brand assets are injected into the upstream dependency tree during the setup process.

**Patch and Asset Pipeline**
```mermaid
graph TD
    subgraph "Local Workspace"
        [patches_dir] --> |"patch-package"| [node_modules]
        [build_assets] --> |"install-brand-assets.mjs"| [frontend_dist]
    end

    subgraph "Target Packages (@deepseek-ai)"
        [node_modules] --- [@dsh-client-ui-sidebar]
        [node_modules] --- [@dsh-client-ui-layout]
        [node_modules] --- [@dsh-web-frontend]
    end

    [frontend_dist] --- [@dsh-web-frontend]

    style [patches_dir] stroke-dasharray: 5 5
    style [build_assets] stroke-dasharray: 5 5
```
**Sources:** [README.md:140-146](), [scripts/install-brand-assets.mjs:1-18]()

### Branding Asset Pipeline

In addition to code patches, the `scripts/install-brand-assets.mjs` script handles the physical replacement of static assets (favicons, logos) within the `@deepseek-ai/dsh-web-frontend` distribution folder [scripts/install-brand-assets.mjs:9-20](). This ensures that the `index.html` and `manifest.webmanifest` correctly reference the DSH Desktop icons [scripts/install-brand-assets.mjs:35-55]().

**Branding Entity Mapping**
| Feature | Code Entity / Constant | File Source |
| :--- | :--- | :--- |
| Sidebar Width | `COLLAPSED_SIDEBAR_WIDTH` | [@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch:9]() |
| Logo Components | `DshDesktopLogo`, `DshDesktopBrand` | [@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch:32-33]() |
| Drag Region | `dsh-desktop-drag-region` | [test/branding-patch.test.ts:19]() |
| Theme Sync | `data-ds-dark-theme` | [test/branding-patch.test.ts:12]() |
| Asset Script | `install-brand-assets.mjs` | [scripts/install-brand-assets.mjs:1-5]() |

**Sources:** [test/branding-patch.test.ts:32-49](), [scripts/install-brand-assets.mjs:1-61](), [patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch:9-18]()

---

# Page: Branding and Sidebar Patches

# Branding and Sidebar Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/app-icon.png](build/app-icon.png)
- [build/logo-dark.png](build/logo-dark.png)
- [build/logo-light.png](build/logo-light.png)
- [patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch)
- [patches/@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch)
- [scripts/generate-app-icons.mjs](scripts/generate-app-icons.mjs)
- [scripts/install-brand-assets.mjs](scripts/install-brand-assets.mjs)
- [test/branding-patch.test.ts](test/branding-patch.test.ts)

</details>



This section details the modifications applied to the upstream `@deepseek-ai/dsh` packages to transform the generic web interface into the DSH Desktop experience. These patches handle visual identity, layout adjustments for native windowing, and theme synchronization between the Electron host and the Harness guest.

## Branding Asset Pipeline

DSH Desktop uses a custom pipeline to inject brand assets into the Harness frontend distribution. This ensures that the application icon and logos are consistent across the web-based UI and the native OS shell.

### install-brand-assets.mjs
This script is executed during the `postinstall` phase `[package.json:88-88]()`. It performs the following operations:
1.  **Asset Copying**: Copies `icon.png`, `logo-light.png`, and `logo-dark.png` from the `build/` directory into the node_modules distribution of `@deepseek-ai/dsh-web-frontend` `[scripts/install-brand-assets.mjs:30-33]()`.
2.  **HTML Patching**: Modifies the `index.html` of the frontend to replace the default SVG favicon with the desktop PNG logo `[scripts/install-brand-assets.mjs:35-44]()`.
3.  **Manifest Update**: Updates `manifest.webmanifest` to point to the new desktop assets and sets the correct icon sizes (1254x1254) `[scripts/install-brand-assets.mjs:46-55]()`.

**Sources:** `[scripts/install-brand-assets.mjs:1-61]()`, `[test/branding-patch.test.ts:79-97]()`

---

## Sidebar and Logo Patches

The sidebar is modified via `@deepseek-ai/dsh-client-ui-sidebar` patches to incorporate the DSH Desktop identity and accommodate macOS-specific window controls.

### DshDesktopLogo and DshDesktopBrand
The patch replaces the standard brand components with desktop-specific versions:
*   **Logo Pairing**: The `DshDesktopLogo` is paired with the `DshDesktopBrand` (containing the `BrandWordmark`) in the expanded sidebar `[test/branding-patch.test.ts:26-34]()`.
*   **Themed Logos**: The sidebar uses `/dsh-desktop-logo-light.png` and `/dsh-desktop-logo-dark.png` depending on the active theme `[test/branding-patch.test.ts:35-36]()`.
*   **Visual Adjustments**: The brand wordmark is shifted (`transform:translateX(-24px)`) and the sidebar top padding is increased to `32px` on macOS to prevent overlap with the native window buttons `[test/branding-patch.test.ts:39-44]()`.

### macOS Rail and Traffic Lights
On macOS, the sidebar width and padding are adjusted to account for the "traffic light" window controls:
*   **COLLAPSED_SIDEBAR_WIDTH**: This constant is patched in `dsh-client-ui-layout` to be `80` pixels on macOS (compared to `56` on other platforms) `[patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch:9-9]()`.
*   **Padding**: The collapsed sidebar root (`.hHd-Xa_root.hHd-Xa_collapsed`) uses `46px 22px 6px` padding on macOS to clear the traffic light region `[test/branding-patch.test.ts:46-46]()`.

**Sources:** `[patches/@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch:1-10]()`, `[patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch:1-21]()`, `[test/branding-patch.test.ts:26-59]()`

---

## Native Layout and Theme Sync

The Electron Main process coordinates with the patched frontend to ensure the native window surface matches the guest's visual state.

### Window Chrome and Drag Regions
*   **Frameless Window**: On macOS, the window is created with `frame: false` to allow for a custom title bar and sidebar integration `[test/branding-patch.test.ts:11-11]()`.
*   **Drag Region Injection**: A `dsh-desktop-drag-region` element is injected into the DOM with `-webkit-app-region: drag` `[test/branding-patch.test.ts:19-20]()`. This region is positioned between `left: 80px` and `right: 220px` with a height of `24px` to allow window dragging without interfering with sidebar buttons or the user profile area `[test/branding-patch.test.ts:21-23]()`.

### Theme Synchronization
The Main process polls the guest's `document.body` for the `data-ds-dark-theme` attribute to synchronize the native window background:
*   **Background Color**: The window background is set to `#141416` for dark mode and `#ffffff` for light mode `[test/branding-patch.test.ts:13-13]()`. This prevents "white flashes" during window resizing or initial load.
*   **Button Positioning**: Native macOS buttons are positioned at `{ x: 12, y: 9 }` `[test/branding-patch.test.ts:15-15]()`.

### Layout Logic Flow
The following diagram illustrates how the Electron Main process and the patched Sidebar UI coordinate the window layout.

**Title: Native Window and Sidebar Coordination**
```mermaid
graph TD
    subgraph "Electron Main Process"
        [BrowserWindow] --> |"frame: false (macOS)"| [NativeSurface]
        [NativeSurface] --> |"setBackgroundColor"| [ThemeSync]
    end

    subgraph "Renderer / Harness Guest"
        [SidebarRoot.module.css] --> |"padding-top: 32px"| [MacOSTrafficLights]
        [LayoutConstants] --> |"COLLAPSED_SIDEBAR_WIDTH: 80"| [SidebarRail]
        [DOM] --> |"id: dsh-desktop-drag-region"| [DragRegion]
    end

    [ThemeSync] -.-> |"Detect data-ds-dark-theme"| [DOM]
    [DragRegion] --> |"-webkit-app-region: drag"| [NativeSurface]
```
**Sources:** `[test/branding-patch.test.ts:8-24]()`, `[patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch:9-18]()`

---

## Mobile Entry Integration

The sidebar patch includes hooks for the LAN Mobile feature, specifically providing a mounting point for the phone connection status.

*   **Data Attributes**: The patch adds `data-dsh-sidebar-root`, `data-dsh-sidebar-wide`, and `data-dsh-sidebar-footer` to the sidebar DOM structure `[test/branding-patch.test.ts:69-71]()`.
*   **Preload Interaction**: The preload script uses these attributes to locate the sidebar and inject the `MobileConnectButton`. The button visibility is toggled based on the `wide` (expanded) state and the `phoneConnected` state `[test/branding-patch.test.ts:72-73]()`.

### Mobile Sidebar Flow
The following diagram shows the relationship between the Sidebar patch and the Mobile Bridge IPC.

**Title: Mobile Entry Injection Flow**
```mermaid
sequenceDiagram
    participant S as Patched Sidebar
    participant P as Preload Script
    participant M as Main Process (MobileBridge)

    S->>P: Exposes [data-dsh-sidebar-footer]
    P->>M: invoke('mobile:status')
    M-->>P: phoneConnected = true
    P->>S: Mount MobileConnectButton
    Note over P,S: button.classList.toggle('is-connected', true)
    S->>P: Click Button
    P->>M: invoke('mobile:open-pairing')
```
**Sources:** `[test/branding-patch.test.ts:61-77]()`

---

# Page: Model Provider and Onboarding Patches

# Model Provider and Onboarding Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch)
- [test/model-picker-patch.test.ts](test/model-picker-patch.test.ts)
- [test/onboarding-patch.test.ts](test/onboarding-patch.test.ts)

</details>



The DSH Desktop application utilizes the `patch-package` workflow to extend the upstream `@deepseek-ai/dsh-client-ui-settings-models` package. These patches introduce a custom onboarding flow, a provider selection interface, and enhanced multi-model adoption capabilities to streamline the initial configuration for desktop users.

## Provider Priority and Ranking

To ensure a consistent user experience, the patch introduces a deterministic sorting mechanism for AI providers within the settings and onboarding interfaces.

### `SETTINGS_PROVIDER_PRIORITY`
The system defines a specific order for common providers, ensuring that preferred services (like DeepSeek Official) appear first, followed by major global and regional providers.

| Rank | Provider ID |
| :--- | :--- |
| 1 | `deepseek-official` |
| 2 | `deepseek` |
| 3 | `openai` |
| 4 | `anthropic` |
| 5 | `google` |
| ... | ... |

The implementation uses `SETTINGS_PROVIDER_RANK` (a `Map`) to perform O(1) lookups during sorting operations [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:63-81]().

### Sorting Logic
When rendering the list of addable providers, the UI sorts them first by their rank in `SETTINGS_PROVIDER_PRIORITY`. If a provider is not in the priority list, it is assigned `Number.MAX_SAFE_INTEGER`. Ties or unknown providers are then sorted alphabetically by their `displayName` [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:99-103]().

**Sources:**
- [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:63-81]()
- [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:99-103]()
- [test/onboarding-patch.test.ts:38-40]()

---

## Onboarding Flow

The onboarding flow is designed to guide first-run users through configuring their initial model provider. This is primarily managed via the `DeepSeekOnboardingDialog` and the `dshProviderPicker`.

### Provider Picker Implementation
The `dshProviderPicker` is a custom UI component injected via the patch to replace the standard dropdown or list view. It includes:
- **Search Functionality**: A `dshProviderSearch` input that filters providers by `displayName` or `provider` ID [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:107-108]().
- **Grid Layout**: A responsive `dshProviderGrid` that displays providers as cards (`dshProviderCard`) [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:14-14]().
- **State Management**: Uses `providerPickerOpen` and `providerQuery` React states to handle visibility and filtering [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:89-90]().

### Visual Styling
The patch injects a CSS block directly into the document head using a unique tag ID `@deepseek-ai/dsh-client-ui-settings-models/ProviderPicker` to style the desktop-specific components [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:9-16]().

### Entity Relationship: Onboarding UI
The following diagram illustrates how natural language concepts map to specific code entities within the onboarding patch.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Onboarding Dialog"]
        B["Provider Search"]
        C["Provider List"]
    end

    subgraph "Code Entity Space"
        A1["DeepSeekOnboardingDialog"]
        B1["dshProviderSearch (class)"]
        C1["dshProviderGrid (class)"]
        D1["visibleAddable (variable)"]
        E1["providerQuery (state)"]
    end

    A --> A1
    B --> B1
    B --> E1
    C --> C1
    C --> D1
    E1 --"filters"--> D1
```

**Sources:**
- [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:9-16]()
- [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:107-108]()
- [test/onboarding-patch.test.ts:31-37]()

---

## Multi-Model Adoption

The patch enhances the "Model Catalog" section, allowing users to quickly adopt multiple models from a provider's metadata.

### Select All / Deselect All
A significant UX improvement is the addition of a "Select All" toggle for candidate models.
- **`allCandidatesPicked`**: A boolean derived state that checks if every candidate in the list is currently in the `picked` Set [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:24]().
- **`toggleAllCandidates`**: A function that either clears the `picked` Set or populates it with all available `candidate.id` values [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:25-28]().

### UI Injection
The toggle button is injected into the `editorActions` container within the model catalog section, using localized strings `fetchSelectAll` and `fetchDeselectAll` [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:37-44]().

### Data Flow: Model Selection
```mermaid
sequenceDiagram
    participant User
    participant UI as "ModelCatalog UI"
    participant State as "picked (Set)"
    participant Controller as "ModelController"

    User->>UI: Clicks "Select All"
    UI->>State: toggleAllCandidates()
    Note over State: Map candidates to IDs
    State-->>UI: Update 'picked' Set
    User->>UI: Clicks "Adopt"
    UI->>Controller: adoptPicked(picked)
    Controller-->>UI: Refresh Catalog
```

**Sources:**
- [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:24-28]()
- [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:37-44]()
- [test/model-picker-patch.test.ts:13-24]()

---

## Localization Support

The patch includes comprehensive localization for both English (`en-US`) and Chinese (`zh-CN`) for all newly introduced UI elements.

| Key | English | Chinese |
| :--- | :--- | :--- |
| `fetchSelectAll` | "Select all" | "全选" |
| `fetchDeselectAll` | "Deselect all" | "取消全选" |
| `providerSearch` | "Search provider" | "搜索提供方" |
| `onboardingTitle` | "Connect Model Provider" | "接入模型提供方" |

**Sources:**
- [test/model-picker-patch.test.ts:26-33]()
- [test/onboarding-patch.test.ts:31-36]()
- [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:180-200]() (inferred from patch structure)

---

# Page: Preset Transfer, Local Path Links, and Directory Picker Patches

# Preset Transfer, Local Path Links, and Directory Picker Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/dsh-desktop.patch.yml](build/dsh-desktop.patch.yml)
- [build/splash.html](build/splash.html)
- [docs/preset-packages.md](docs/preset-packages.md)
- [docs/preset-square-mvp.md](docs/preset-square-mvp.md)
- [patches/@deepseek-ai+dsh-client-ui-agent-preset+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-agent-preset+0.1.0-rc.6.patch)
- [patches/@deepseek-ai+dsh-client-ui-deliverables+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-deliverables+0.1.0-rc.6.patch)
- [patches/@deepseek-ai+dsh-host-apiproxy+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-host-apiproxy+0.1.0-rc.6.patch)
- [patches/@deepseek-ai+dsh-host-directory-picker-auto+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-host-directory-picker-auto+0.1.0-rc.6.patch)
- [test/directory-picker.test.ts](test/directory-picker.test.ts)
- [test/local-path-links.test.ts](test/local-path-links.test.ts)
- [test/preset-transfer-patch.test.ts](test/preset-transfer-patch.test.ts)

</details>



This page details the specialized patches applied to DSH Desktop to enable local environment interactions that are typically restricted or unavailable in a standard web-based agent environment. These include secure preset package exchange, intelligent local filesystem path detection in chat, and a native directory picker implementation optimized for desktop platforms.

## 1. Agent Preset Transfer (.dshpreset)

DSH Desktop introduces a custom `.dshpreset` format to allow users to export and share Agent configurations. This system bypasses the standard JSON-RPC carrier for large binary transfers, utilizing a dedicated two-phase import flow to ensure security and filesystem integrity.

### 1.1 Package Format and Validation
A `.dshpreset` file is a ZIP archive containing a `manifest.json` and a `preset/` directory [docs/preset-packages.md:3-11](). The `manifest.json` includes metadata such as the format version, agent ID, and the DSH version used during export [docs/preset-packages.md:13-25]().

The host enforces strict limits during both export and import:
* **Size Limits**: Max 16 MB compressed, 32 MB uncompressed [patches/@deepseek-ai+dsh-host-apiproxy+0.1.0-rc.6.patch:35-36]().
* **File Limits**: Max 512 files, max 12 MB per file [patches/@deepseek-ai+dsh-host-apiproxy+0.1.0-rc.6.patch:37-38]().
* **Security**: Rejects absolute paths, parent traversal (`..`), symbolic links, and OS metadata like `.DS_Store` [patches/@deepseek-ai+dsh-host-apiproxy+0.1.0-rc.6.patch:48-52, 73-78]().

### 1.2 Import Flow and Trust Warnings
Importing is a two-step process managed by `ImportDialog` [test/preset-transfer-patch.test.ts:93]().
1. **Preview**: The archive is read into memory, validated, and scanned for potential risks [docs/preset-packages.md:29]().
2. **Analysis**: The system checks for `absolute-paths` (which might break on a different machine) and `possible-secrets` (API keys or tokens) [patches/@deepseek-ai+dsh-host-apiproxy+0.1.0-rc.6.patch:53-66]().
3. **Confirmation**: The user is presented with a trust warning: "Custom presets can run tools and commands with the same access as the agent" [patches/@deepseek-ai+dsh-client-ui-agent-preset+0.1.0-rc.6.patch:20]().
4. **Atomic Install**: If confirmed, the files are written to a temporary directory, validated via `scanRoot`, and atomically moved to the user's preset directory using `rename` [patches/@deepseek-ai+dsh-host-apiproxy+0.1.0-rc.6.patch:175-177]().

### 1.3 Transfer Data Flow
The transfer utilizes the Harness loopback API, exposed to online Skills via the `DSH_WEB_URL` environment variable [docs/preset-packages.md:37]().

| Action | Endpoint | Method | Description |
| :--- | :--- | :--- | :--- |
| **Export** | `/api/agent-preset.export` | `GET` | Exports a preset as a binary stream [test/preset-transfer-patch.test.ts:20-22](). |
| **Preview** | `/api/agent-preset.import` | `POST` | Validates binary and returns metadata/warnings [test/preset-transfer-patch.test.ts:28-33](). |
| **Install** | `/api/agent-preset.import?install=1` | `POST` | Performs atomic move into the preset root [test/preset-transfer-patch.test.ts:42-45](). |

**Sources:** [docs/preset-packages.md:1-43](), [patches/@deepseek-ai+dsh-host-apiproxy+0.1.0-rc.6.patch:32-177](), [test/preset-transfer-patch.test.ts:8-57]()

## 2. Assistant Local Path Links

The `dsh-client-ui-deliverables` patch enables the renderer to recognize and link local filesystem paths mentioned by the assistant, even if those files were not explicitly produced as "deliverables" in the current turn [test/local-path-links.test.ts:7-8]().

### 2.1 Implementation: `localPathReference`
The patch introduces `localPathReference(value)` to resolve Codex-style path references [patches/@deepseek-ai+dsh-client-ui-deliverables+0.1.0-rc.6.patch:24](). It uses regex to distinguish valid paths from generic code symbols or URLs.

**Path Detection Logic:**
* **Exclusions**: Rejects empty strings, multi-line strings, and protocol-prefixed URLs (`http`, `data`, etc.) [patches/@deepseek-ai+dsh-client-ui-deliverables+0.1.0-rc.6.patch:26]().
* **Line Numbers**: Strips trailing line/column markers like `#L10` or `:10:5` before validation [patches/@deepseek-ai+dsh-client-ui-deliverables+0.1.0-rc.6.patch:27]().
* **Positive Matches**:
    * Absolute paths: `/`, `~`, `C:\`, `\\` [patches/@deepseek-ai+dsh-client-ui-deliverables+0.1.0-rc.6.patch:28]().
    * Relative paths containing slashes: `src/main.ts` [patches/@deepseek-ai+dsh-client-ui-deliverables+0.1.0-rc.6.patch:29]().
    * Files with extensions: `config.json` [patches/@deepseek-ai+dsh-client-ui-deliverables+0.1.0-rc.6.patch:30]().

When a match is found, the UI provides an "Open" action that calls `owner.openFile` [patches/@deepseek-ai+dsh-client-ui-deliverables+0.1.0-rc.6.patch:13, 38]().

**Sources:** [patches/@deepseek-ai+dsh-client-ui-deliverables+0.1.0-rc.6.patch:1-45](), [test/local-path-links.test.ts:7-23]()

## 3. Directory Picker Configuration

DSH Desktop overrides the default directory picker behavior to favor native OS dialogs when the Host and Client are on the same machine (127.0.0.1).

### 3.1 Runtime Configuration (`dsh-desktop.patch.yml`)
The `dsh-desktop.patch.yml` file explicitly enables the native directory picker modules:
* Disables the generic `directory-picker` [build/dsh-desktop.patch.yml:3-4]().
* Inserts `@deepseek-ai/dsh-host-directory-picker-native` for the Host [build/dsh-desktop.patch.yml:7-8]().
* Inserts `@deepseek-ai/dsh-client-ui-directory-picker-native` for the UI [build/dsh-desktop.patch.yml:14-15]().

### 3.2 Backend Selection Logic
The `resolveDirectoryPickerBackend` function in `@deepseek-ai/dsh-host-directory-picker-auto` determines which backend to mount based on host facts [test/directory-picker.test.ts:5-8]().

**Backend Decision Matrix:**
| Platform | Condition | Result | Reason |
| :--- | :--- | :--- | :--- |
| **Any** | `bindHost !== "127.0.0.1"` | `browse` | Remote hosts cannot open local dialogs [patches/@deepseek-ai+dsh-host-directory-picker-auto+0.1.0-rc.6.patch:20](). |
| **Any** | `SSH_CONNECTION` present | `browse` | Prevents dialogs opening on headless servers [patches/@deepseek-ai+dsh-host-directory-picker-auto+0.1.0-rc.6.patch:21](). |
| **macOS** | Local host | `native` | Uses macOS native Cocoa dialogs [patches/@deepseek-ai+dsh-host-directory-picker-auto+0.1.0-rc.6.patch:23](). |
| **Windows** | Local host | `browse` | **Patched**: Reverted to `browse` to avoid Electron Koffi crashes with external ArrayBuffers [patches/@deepseek-ai+dsh-host-directory-picker-auto+0.1.0-rc.6.patch:12-14, 23](). |
| **Linux** | `DISPLAY` or `WAYLAND_DISPLAY` | `native` | Uses GTK/Portal dialogs if a display is available [patches/@deepseek-ai+dsh-host-directory-picker-auto+0.1.0-rc.6.patch:25](). |

**Sources:** [build/dsh-desktop.patch.yml:1-15](), [patches/@deepseek-ai+dsh-host-directory-picker-auto+0.1.0-rc.6.patch:1-26](), [test/directory-picker.test.ts:5-45]()

## 4. Architectural Diagrams

### 4.1 Preset Import Logic Flow
This diagram maps the natural language "Importing a Preset" to the code entities responsible for the flow.

```mermaid
graph TD
    User["User clicks '.dshpreset'"] --> ImportDialog["ImportDialog (@dsh-client-ui-agent-preset)"]
    ImportDialog --> previewImport["previewImport() calls /api/agent-preset.import"]
    previewImport --> parseArchive["parsePresetArchive (@dsh-host-apiproxy)"]
    parseArchive --> Validation{"Validation (Size, Paths, Manifest)"}
    Validation -- Invalid --> Failure["presetArchiveFailure (400)"]
    Validation -- Valid --> Warnings["presetArchiveWarnings (Secrets, Absolute Paths)"]
    Warnings --> UIPreview["UI displays Contents, Version, and Warnings"]
    UIPreview -- User Confirms --> confirmImport["confirmImport() calls /api/agent-preset.import?install=1"]
    confirmImport --> AtomicInstall["Atomic Install (mkdtemp -> scanRoot -> rename)"]
    AtomicInstall --> Success["New Preset available in UI"]
```
**Sources:** [patches/@deepseek-ai+dsh-host-apiproxy+0.1.0-rc.6.patch:42-177](), [patches/@deepseek-ai+dsh-client-ui-agent-preset+0.1.0-rc.6.patch:18-33](), [docs/preset-packages.md:29-31]()

### 4.2 Path Linking Resolution
This diagram shows how raw chat text is transformed into interactive file links.

```mermaid
graph TD
    ChatText["Assistant: 'Check /etc/hosts'"] --> producedFileMentions["producedFileMentions (@dsh-client-ui-deliverables)"]
    producedFileMentions --> CheckProduced{"Is it a turn deliverable?"}
    CheckProduced -- No --> localPathReference["localPathReference(value)"]
    localPathReference --> RegexMatch{"Regex: Absolute/Relative/Extension?"}
    RegexMatch -- Match --> Link["Render as blue file link"]
    Link -- Click --> openFile["owner.openFile (via contextBridge)"]
    RegexMatch -- No Match --> Inert["Render as plain code/text"]
```
**Sources:** [patches/@deepseek-ai+dsh-client-ui-deliverables+0.1.0-rc.6.patch:7-32](), [test/local-path-links.test.ts:8-23]()

---

# Page: Build, Packaging, and Release

# Build, Packaging, and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [package.json](package.json)
- [scripts/prepare-macos-signing-keychain.mjs](scripts/prepare-macos-signing-keychain.mjs)
- [test/release.test.ts](test/release.test.ts)

</details>



The DSH Desktop build pipeline transforms the TypeScript source code and patched upstream dependencies into signed, notarized, and auto-updatable installers for macOS (Intel/Silicon) and Windows (x64). The process integrates `electron-vite` for compilation, `electron-builder` for packaging, and GitHub Actions for secure CI/CD distribution.

### Build Pipeline Overview

The build process follows a structured sequence from local development to production-ready artifacts. It ensures that branding assets are correctly injected, security policies are applied, and platform-specific requirements (like macOS Notarization) are met before release.

#### Build Workflow
1.  **Post-install**: `patch-package` applies custom modifications to `@deepseek-ai/dsh` packages, and `install-brand-assets.mjs` sets up the visual identity [package.json:26-26]().
2.  **Compilation**: `electron-vite build` compiles the Main, Preload, and Renderer source into the `out/` directory [package.json:28-28]().
3.  **Packaging**: `electron-builder` bundles the compiled code, `node_modules`, and `extraResources` (like `splash.html` and `harness-node-entry.mjs`) into platform-specific formats [package.json:78-117]().
4.  **Verification**: The `verify-target.mjs` script ensures the build environment matches the intended target architecture [package.json:38-40]().

### CI/CD Release Pipeline
The production release is managed via the `.github/workflows/release.yml` workflow. This pipeline handles the complexity of cross-platform signing and metadata generation.

*   **Multi-Platform Jobs**: Separate jobs run for `macos-apple-silicon` (on `macos-15`), `macos-intel` (on `macos-15-intel`), and `windows-x64` (on `windows-latest`) [.github/workflows/release.yml:25-180]().
*   **macOS Security**: Uses `prepare-macos-signing-keychain.mjs` to dynamically create a temporary keychain for signing [.github/workflows/release.yml:75-75](). It also performs `notarytool` submission and `stapler` validation [.github/workflows/release.yml:97-103]().
*   **Metadata Merging**: Since macOS builds happen on separate runners, `merge-mac-update-metadata.mjs` combines the `latest-mac.yml` files to ensure auto-updates work for both architectures [.github/workflows/release.yml:257-257]().

For details, see [CI/CD Release Pipeline](#6.1).

### Packaging Configuration and Artifacts
Packaging is configured in `package.json` under the `build` key, with a separate `electron-builder.dev.cjs` for development-specific builds.

*   **Artifact Naming**: Production installers follow the pattern `dsh-desktop-${os}-${arch}.${ext}` [package.json:124-124]().
*   **Update System**: `electron-updater` is used for delta updates via `.blockmap` files [package.json:63-63](), targeting a generic provider at `dshdesktop.com` [package.json:121-121]().
*   **Development Channel**: A dedicated `io.dsh.desktop.dev` AppID allows side-by-side installation of development builds without interfering with production user data [test/release.test.ts:159-166]().

For details, see [Packaging Configuration and Artifacts](#6.2).

### System Component Mapping

The following diagram maps the logical build phases to the specific scripts and tools responsible for execution.

**Build Phase to Script Mapping**
```mermaid
graph TD
    subgraph "Preparation"
        A["npm install"] --> B["patch-package"]
        B --> C["install-brand-assets.mjs"]
    end

    subgraph "Compilation"
        C --> D["electron-vite build"]
        D --> E["/out directory"]
    end

    subgraph "Packaging (electron-builder)"
        E --> F["verify-target.mjs"]
        F --> G["electron-builder --mac/--win"]
        H["extraResources"] -.-> G
    end

    subgraph "Release (GitHub Actions)"
        G --> I["prepare-macos-signing-keychain.mjs"]
        I --> J["notarytool / stapler"]
        J --> K["merge-mac-update-metadata.mjs"]
        K --> L["Tencent COS Upload"]
    end

    style A stroke-dasharray: 5 5
    style L stroke-dasharray: 5 5
```
Sources: [package.json:26-40](), [.github/workflows/release.yml:75-257](), [test/release.test.ts:58-76]()

### Release Contract and Integrity
The project maintains a strict release contract verified by `test/release.test.ts`. This ensures that versions are aligned across `package.json` and `package-lock.json` [test/release.test.ts:14-24](), and that all required `@deepseek-ai` peer packages are included in the production bundle [test/release.test.ts:26-43]().

**Artifact and Resource Integrity**
| Artifact / Resource | Code Reference | Purpose |
| :--- | :--- | :--- |
| `dsh-desktop.patch.yml` | [package.json:110-112]() | Runtime patch configuration for Harness. |
| `harness-node-entry.mjs` | [package.json:106-108]() | Entry point for the Harness child process. |
| `splash.html` | [package.json:114-116]() | Native HTML splash screen shown during boot. |
| `latest.yml` | [test/release.test.ts:119-119]() | Update metadata for Windows. |
| `latest-mac.yml` | [test/release.test.ts:118-118]() | Merged update metadata for macOS (Universal). |

**Release Integrity Mapping**
```mermaid
graph LR
    subgraph "Integrity Checks (release.test.ts)"
        T1["keeps_package_and_lockfile_aligned"]
        T2["uses_stable_platform_specific_artifact_names"]
        T3["declares_required_DSH_peer_packages"]
    end

    subgraph "Code Entities"
        E1["package.json"]
        E2["package-lock.json"]
        E3["release.yml"]
    end

    T1 --> E1
    T1 --> E2
    T2 --> E1
    T3 --> E2
    T2 --> E3
```
Sources: [test/release.test.ts:14-76](), [.github/workflows/release.yml:1-20]()

---

# Page: CI/CD Release Pipeline

# CI/CD Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [scripts/prepare-macos-signing-keychain.mjs](scripts/prepare-macos-signing-keychain.mjs)
- [test/release.test.ts](test/release.test.ts)

</details>



The DSH Desktop release pipeline is a multi-platform GitHub Actions workflow designed to build, sign, notarize, and distribute installers for macOS (Apple Silicon and Intel) and Windows (x64). It ensures version integrity, executes security verification, and generates update metadata compatible with `electron-updater`.

## Workflow Architecture

The pipeline, defined in `.github/workflows/release.yml`, is triggered by version tags (e.g., `v1.0.0`), pull requests to `main`, or manual dispatch. It orchestrates three parallel build jobs followed by a metadata merging and publishing phase.

### Release Workflow Stages

```mermaid
graph TD
    Trigger["Trigger (Tag v* / PR / Manual)"] --> MacOS_ARM["macos-apple-silicon (macOS 15)"]
    Trigger --> MacOS_x64["macos-intel (macOS 15-intel)"]
    Trigger --> Win_x64["windows-x64 (windows-latest)"]

    subgraph "macOS Build Process"
        M1["prepare-macos-signing-keychain.mjs"]
        M2["npm run package:mac"]
        M3["Notarize & Staple (xcrun)"]
        M4["Verify (spctl/codesign)"]
        M1 --> M2 --> M3 --> M4
    end

    subgraph "Windows Build Process"
        W1["npm run package:win"]
        W2["Windows Smoke Test (PowerShell)"]
        W1 --> W2
    end

    MacOS_ARM --> Merge["merge-mac-update-metadata.mjs"]
    MacOS_x64 --> Merge
    Win_x64 --> Publish["Publish to GitHub & Mirror to COS"]
    Merge --> Publish
```
**Sources:** [ .github/workflows/release.yml:1-24 ](), [ .github/workflows/release.yml:25-141 ](), [ .github/workflows/release.yml:142-258 ](), [ .github/workflows/release.yml:259-335 ]()

---

## macOS Signing and Notarization

macOS builds require a complex security ceremony to pass Gatekeeper. This is managed through a combination of a custom helper script and native Apple tools.

### Keychain Preparation
The script `scripts/prepare-macos-signing-keychain.mjs` automates the creation of a temporary, isolated keychain on the GitHub runner.
1.  **Identity Import**: It reads `CSC_LINK` (base64 P12 certificate) and `CSC_KEY_PASSWORD` from secrets to import the Developer ID Application certificate [ scripts/prepare-macos-signing-keychain.mjs:73-95 ]().
2.  **Intermediate Certificate**: It downloads and verifies the `DeveloperIDG2CA.cer` from Apple to ensure the trust chain is complete [ scripts/prepare-macos-signing-keychain.mjs:96-102 ]().
3.  **Partition List**: It sets the key partition list using `set-key-partition-list` to prevent interactive UI prompts during the `codesign` process [ scripts/prepare-macos-signing-keychain.mjs:103-111 ]().

### Notarization and Stapling
Once `electron-builder` generates the `.dmg`, the workflow manually performs notarization to ensure the installer is cleared by Apple's servers:
-   **Submission**: Uses `xcrun notarytool submit` with Apple API credentials [ .github/workflows/release.yml:97-102 ]().
-   **Stapling**: Uses `xcrun stapler staple` to attach the notarization ticket to the DMG, allowing offline verification [ .github/workflows/release.yml:103-103 ]().
-   **Verification**: The workflow runs `spctl --assess` and `codesign --verify` to confirm the final artifact is valid [ .github/workflows/release.yml:124-131 ]().

**Sources:** [ scripts/prepare-macos-signing-keychain.mjs:1-141 ](), [ .github/workflows/release.yml:88-103 ]()

---

## Windows Build and Smoke Test

The Windows job (`windows-x64`) builds a NSIS installer. Unlike macOS, the Windows build includes a "Smoke Test" to verify the generated executable can actually launch in the CI environment.

### Smoke Test Implementation
After building the installer, the workflow executes a PowerShell script that:
1.  Identifies the generated `.exe` in the `dist/` folder.
2.  Attempts to start the process.
3.  Waits for 10 seconds to ensure it doesn't immediately crash.
4.  Forcefully terminates the process and checks the exit code.

**Sources:** [ .github/workflows/release.yml:304-323 ]()

---

## Metadata Management

For Electron's auto-update system to work across different architectures on macOS, the metadata files must be merged.

### Merging Strategy
`electron-builder` produces a `latest-mac.yml` for each architecture. The pipeline renames these to `latest-mac-arm64.yml` and `latest-mac-x64.yml` [ .github/workflows/release.yml:87-87 ]().
The `merge-mac-update-metadata.mjs` script (invoked in the `publish` job) combines these into a single `latest-mac.yml` that lists both artifacts, allowing the client-side `electron-updater` to select the correct binary for the user's machine.

### Artifact Naming Contract
The pipeline enforces strict naming conventions verified by `test/release.test.ts`:
| Platform | Artifact Name Pattern |
| :--- | :--- |
| macOS (ARM) | `dsh-desktop-mac-arm64.dmg` |
| macOS (Intel) | `dsh-desktop-mac-x64.dmg` |
| Windows | `dsh-desktop-windows-x64-setup.exe` |

**Sources:** [ test/release.test.ts:45-76 ](), [ .github/workflows/release.yml:365-375 ]()

---

## Mirroring and Distribution

The final `publish` job handles the distribution of assets to two primary locations:
1.  **GitHub Releases**: Assets are uploaded to the release associated with the git tag [ .github/workflows/release.yml:376-383 ]().
2.  **Tencent COS**: A mirror is maintained for faster access in specific regions. This includes the installers, `.blockmap` files for differential updates, and the `.yml` metadata files [ .github/workflows/release.yml:384-411 ]().

### Data Flow: Code to Artifacts

```mermaid
classDiagram
    class ReleaseWorkflow {
        +macos-apple-silicon()
        +macos-intel()
        +windows-x64()
        +publish()
    }
    class PrepareKeychain {
        +writeCertificate()
        +downloadVerifiedCertificate()
        +security_import()
    }
    class MetadataMerger {
        +merge-mac-update-metadata.mjs
    }
    class UpdateMetadata {
        latest.yml
        latest-mac.yml
        blockmap
    }

    ReleaseWorkflow --> PrepareKeychain : "Invokes via node"
    ReleaseWorkflow --> MetadataMerger : "Invokes in publish job"
    MetadataMerger --> UpdateMetadata : "Generates unified"
    ReleaseWorkflow --> UpdateMetadata : "Uploads to COS/GitHub"
```
**Sources:** [ .github/workflows/release.yml:75-75 ](), [ .github/workflows/release.yml:365-375 ](), [ scripts/prepare-macos-signing-keychain.mjs:30-55 ]()

---

## Release Integrity Checks

The `test/release.test.ts` suite validates the release contract before the CI proceeds:
-   **Version Alignment**: Ensures `package.json` and `package-lock.json` versions match [ test/release.test.ts:14-24 ]().
-   **Dependency Check**: Verifies that `@deepseek-ai` peer packages are correctly treated as production dependencies [ test/release.test.ts:26-43 ]().
-   **Publish Settings**: Confirms that standard build scripts use `--publish never` to prevent accidental auto-publishing during local builds [ test/release.test.ts:129-142 ]().
-   **Resource Inclusion**: Checks that critical files like `splash.html` and `dsh-desktop.patch.yml` are included in `extraResources` [ test/release.test.ts:59-70 ]().

**Sources:** [ test/release.test.ts:1-170 ]()

---

# Page: Packaging Configuration and Artifacts

# Packaging Configuration and Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/icon.icns](build/icon.icns)
- [build/icon.ico](build/icon.ico)
- [electron-builder.dev.cjs](electron-builder.dev.cjs)
- [scripts/verify-target.mjs](scripts/verify-target.mjs)
- [src/main/window-navigation.ts](src/main/window-navigation.ts)
- [test/release.test.ts](test/release.test.ts)

</details>



This page details the technical implementation of the DSH Desktop packaging pipeline, focusing on `electron-builder` configurations, artifact naming conventions, and the mechanisms used to generate and verify release metadata.

## Overview of Packaging Strategy

DSH Desktop utilizes a non-ASAR packaging strategy to maintain compatibility with the Harness child process and local resource access. The build process is strictly platform-specific, enforced by verification scripts to ensure artifact integrity.

### Key Configuration Directives

The `package.json` file defines the core packaging behavior for production releases:

*   **`asar: false`**: Disables the Electron Archive format. This is required because the Harness runtime needs to spawn a node process pointing to entry scripts within the package, and the `dsh-desktop.patch.yml` must be readable by standard filesystem APIs [package.json:49-55](), [test/release.test.ts:78-93]().
*   **`extraResources`**: Injects critical runtime assets outside the main bundle, including the application icon, the splash screen HTML, and the patch configuration YAML [test/release.test.ts:59-70]().
*   **`hardenedRuntime`**: Enabled for macOS builds to comply with Apple's notarization requirements, ensuring the binary is signed with security flags that prevent unauthorized code injection.

**Sources:** [package.json](), [test/release.test.ts:45-76](), [test/release.test.ts:78-93]()

---

## Artifact Naming and Metadata

To support a multi-platform update system, DSH Desktop follows a rigid naming convention for its installers and update metadata files.

### Naming Conventions
The `artifactName` template ensures that CI-generated files match the expectations of the `electron-updater` and the update server [test/release.test.ts:58-73]().

| Platform | Artifact Name Template | Example Result |
| :--- | :--- | :--- |
| **Generic** | `dsh-desktop-${os}-${arch}.${ext}` | `dsh-desktop-mac-arm64.dmg` |
| **Windows (NSIS)** | `dsh-desktop-windows-${arch}-setup.${ext}` | `dsh-desktop-windows-x64-setup.exe` |

### Update Metadata Files
The release pipeline generates several metadata files used by the `UpdateManager` to detect and download new versions [test/release.test.ts:115-123]():

1.  **`latest.yml`**: Primary metadata for Windows updates.
2.  **`latest-mac.yml`**: Unified metadata for macOS (generated by merging architecture-specific files).
3.  **`.blockmap` files**: Used for differential updates, allowing the client to download only changed chunks of the installer.

**Sources:** [test/release.test.ts:45-62](), [test/release.test.ts:71-74](), [test/release.test.ts:115-127]()

---

## Development Channel (DSH Desktop Dev)

For internal testing and development, the project maintains an isolated "Development" channel. This allows developers to install a test version of the app without overwriting their production data.

### `electron-builder.dev.cjs`
This configuration overrides the standard production settings to create a distinct application identity [electron-builder.dev.cjs:3-21]().

*   **`appId`**: Set to `io.dsh.desktop.dev` [electron-builder.dev.cjs:5]().
*   **`productName`**: Set to `DSH Desktop Dev` [electron-builder.dev.cjs:6]().
*   **`dshDesktopChannel`**: Injected into `extraMetadata` as `development` [electron-builder.dev.cjs:14]().

### Data Isolation
The `Main` process detects the `developmentBuild` flag and sets a unique `userData` path to prevent profile collision [test/release.test.ts:162-168]().

```mermaid
graph TD
    subgraph "Main Process Boot"
        A["app.on('ready')"] --> B{"Is Dev Build?"}
        B -- "Yes" --> C["setPath('userData', .../dsh-desktop-dev)"]
        B -- "No" --> D["setPath('userData', .../dsh-desktop)"]
    end
    
    subgraph "Config Entities"
        E["electron-builder.dev.cjs"] -->|Overrides| F["appId: io.dsh.desktop.dev"]
        F --> B
    end
```

**Sources:** [electron-builder.dev.cjs:1-21](), [test/release.test.ts:144-169]()

---

## Target Verification Script

The `verify-target.mjs` script is a safety mechanism integrated into the `npm run package` scripts. It prevents cross-compilation errors by ensuring the current runtime matches the intended build target.

### Logic Flow
The script accepts two arguments: `expectedPlatform` and `expectedArch` [scripts/verify-target.mjs:1](). It compares these against `process.platform` and `process.arch` [scripts/verify-target.mjs:8]().

```mermaid
sequenceDiagram
    participant NPM as "npm run package:dev:win"
    participant V as "verify-target.mjs"
    participant EB as "electron-builder"

    NPM->>V: node verify-target.mjs win32 x64
    alt Platform Mismatch
        V-->>NPM: process.exit(1)
        Note right of V: Error: Must be built on win32/x64
    else Platform Match
        V-->>NPM: Packaging target verified
        NPM->>EB: build --config electron-builder.dev.cjs
    end
```

**Sources:** [scripts/verify-target.mjs:1-16](), [test/release.test.ts:156-157]()

---

## Production Dependencies and Peer Packages

The packaging pipeline enforces strict rules regarding dependencies to ensure the runtime environment is stable.

*   **Peer Packages**: All `@deepseek-ai/` packages required at runtime must be promoted to production `dependencies`. The build system includes a test to ensure no `peerDependencies` are left unbundled in the final artifact [test/release.test.ts:26-43]().
*   **Version Alignment**: A release contract check ensures that `package.json` and `package-lock.json` versions are perfectly aligned before an artifact is produced [test/release.test.ts:14-24]().

**Sources:** [test/release.test.ts:14-43]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/install-brand-assets.mjs](scripts/install-brand-assets.mjs)
- [test/branding-patch.test.ts](test/branding-patch.test.ts)
- [test/release.test.ts](test/release.test.ts)
- [test/runtime.test.ts](test/runtime.test.ts)

</details>



The DSH Desktop test suite is built using `vitest` and focuses on verifying the integration between the Electron host, the patched guest application, and the specialized runtime environment. The suite ensures that security boundaries remain intact, patches are correctly applied to upstream packages, and the release artifacts meet the deployment contract.

### Test Architecture

The testing strategy is divided into three primary domains: core runtime/security, mobile/patch verification, and release integrity.

"Test Domain to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        RTS["Runtime & Security"]
        MPS["Mobile & Patches"]
        URS["Updates & Releases"]
    end

    subgraph "Code Entity Space"
        RTS --- T_RT["test/runtime.test.ts"]
        RTS --- T_LR["test/launch-root.test.ts"]
        
        MPS --- T_MB["test/lan-mobile-bridge.test.ts"]
        MPS --- T_BP["test/branding-patch.test.ts"]
        MPS --- T_PP["test/preset-transfer-patch.test.ts"]
        
        URS --- T_US["test/update-state.test.ts"]
        URS --- T_REL["test/release.test.ts"]
    end
```

Sources: [test/runtime.test.ts:1-12](), [test/release.test.ts:1-5]()

---

## 7.1 Runtime and Security Tests
These tests validate the low-level orchestration of the Harness child process and the enforcement of the Electron security model.

Key coverage areas include:
*   **Harness Launch Contract**: Verifies that `buildHarnessArguments` correctly binds to loopback ports and applies the desktop composition patch [test/runtime.test.ts:15-35]().
*   **Process Isolation**: Ensures `buildHarnessSpawnOptions` strips sensitive environment variables like `ELECTRON_RUN_AS_NODE` [test/runtime.test.ts:37-60]().
*   **Navigation Trust**: Validates `isTrustedAppUrl` to ensure only local loopback and internal `file://` protocols are permitted [test/runtime.test.ts:91-99]().
*   **Permission Guarding**: Tests `canGrantWindowPermission` to ensure clipboard access is restricted to the trusted main frame [test/runtime.test.ts:101-136]().

For details, see [Runtime and Security Tests](#7.1).

Sources: [test/runtime.test.ts:15-167]()

---

## 7.2 Mobile and Patch Tests
This domain verifies the modifications made to the `@deepseek-ai` upstream packages via `patch-package` and the functionality of the LAN mobile bridge.

Key coverage areas include:
*   **Branding Verification**: Ensures `DshDesktopLogo` and `DshDesktopBrand` are correctly injected into the sidebar via patches [test/branding-patch.test.ts:26-49]().
*   **UI Layout**: Validates that the macOS traffic-light clearing logic (80px rail) is active in the layout patch [test/branding-patch.test.ts:51-59]().
*   **Mobile Bridge**: Tests the RPC proxy and pairing flow within `test/lan-mobile-bridge.test.ts`.
*   **Feature Patches**: Verifies the native directory picker is pinned and the preset transfer trust warnings are implemented [test/release.test.ts:78-93]().

For details, see [Mobile and Patch Tests](#7.2).

Sources: [test/branding-patch.test.ts:7-77](), [test/release.test.ts:78-93]()

---

## 7.3 Update and Release Tests
These tests ensure the integrity of the build pipeline and the reliability of the auto-update mechanism.

"Release Contract Verification"
```mermaid
graph LR
    subgraph "CI Contract"
        T_REL["test/release.test.ts"]
    end

    subgraph "Build Artifacts"
        PKG["package.json"]
        WKF[".github/workflows/release.yml"]
        META["latest.yml"]
    end

    T_REL -- "Validates Version" --> PKG
    T_REL -- "Checks Asset Names" --> WKF
    T_REL -- "Verifies Update URL" --> PKG
    T_REL -- "Ensures Blockmaps" --> WKF
```

Key coverage areas include:
*   **Version Alignment**: Confirms `package.json` and `package-lock.json` versions are synchronized [test/release.test.ts:14-24]().
*   **Artifact Naming**: Validates stable naming conventions for `.dmg` and `.exe` installers [test/release.test.ts:45-76]().
*   **Update State**: Tests the `reduceUpdateStatus` reducer to ensure the UI correctly reflects the download and installation progress.
*   **Release Pipeline**: Verifies that the GitHub Actions workflow contains all necessary metadata files (e.g., `latest-mac.yml`, `.blockmap`) [test/release.test.ts:95-127]().

For details, see [Update and Release Tests](#7.3).

Sources: [test/release.test.ts:7-170]()

---

# Page: Runtime and Security Tests

# Runtime and Security Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/state/launch-root.ts](src/main/state/launch-root.ts)
- [test/launch-root.test.ts](test/launch-root.test.ts)
- [test/runtime.test.ts](test/runtime.test.ts)

</details>



This page details the test suite for the DSH Desktop runtime environment and its security boundary enforcement. These tests ensure that the Harness process is spawned with correct arguments, the application filesystem is initialized properly, and navigation/permission policies are strictly followed to prevent unauthorized access.

## Harness Launch and Runtime Configuration

The runtime tests verify the logic responsible for spawning the Harness child process and configuring its environment. This includes port binding, argument construction for the bundled Node.js runtime, and platform-specific exit code formatting.

### Harness Argument Construction
The system uses `buildHarnessArguments` to generate the command-line flags passed to the Harness entry point. It ensures the web server binds to the local loopback address (`127.0.0.1`) for security [test/runtime.test.ts:15-23](). If a desktop composition patch is provided (via `dsh-desktop.patch.yml`), it is injected before the standard web arguments [test/runtime.test.ts:25-35]().

### Node.js Spawn Options
When spawning the Harness, the `buildHarnessSpawnOptions` function configures the process environment. Key behaviors tested include:
*   **Environment Scrubbing**: The `ELECTRON_RUN_AS_NODE` variable is explicitly removed to ensure the child process behaves as a standard Node.js instance [test/runtime.test.ts:53-59]().
*   **Process Isolation**: `windowsHide` is set to `true` to prevent terminal flickering on Windows, and `stdio` is piped for log capture [test/runtime.test.ts:51-52]().
*   **DSH_HOME**: The `DSH_HOME` environment variable is mapped to the application's harness directory [test/runtime.test.ts:53-57]().

### Exit Code Diagnostics
On Windows, process termination codes can be large unsigned integers. The `formatExitCode` function converts these into human-readable hex strings and provides descriptions for known system failures, such as Crashpad handler unavailability (`0xFFFF7003`) [test/runtime.test.ts:84-88]().

**Harness Launch Logic Flow**

```mermaid
graph TD
    subgraph "Logic Space"
        A["Harness Port Selection"] --> B["buildHarnessArguments"]
        B --> C["buildNodeArguments"]
        D["Launch Root Path"] --> E["buildHarnessSpawnOptions"]
    end

    subgraph "Code Entity Space"
        B["buildHarnessArguments()"] -- "generates" --> B_OUT["['web', '--host', '127.0.0.1', ...]"]
        C["buildNodeArguments()"] -- "includes" --> C_FLAG["--expose-internals"]
        E["buildHarnessSpawnOptions()"] -- "sets" --> E_ENV["env.DSH_HOME"]
    end
    
    B_OUT -.- B
    C_FLAG -.- C
    E_ENV -.- E
```
**Sources:** [test/runtime.test.ts:14-89](), [src/main/runtime/harness-runtime.ts:3-7]()

---

## Security Policy and Trust Boundaries

Security tests validate the `isTrustedAppUrl` and `canGrantWindowPermission` functions, which act as the gatekeepers for Electron's capability-based security model.

### URL Trust Verification
`isTrustedAppUrl` enforces a strict allowlist. Only `file://` URLs pointing to the local application bundle and `http://` loopback addresses (`127.0.0.1` or `localhost`) are trusted [test/runtime.test.ts:92-99](). Encrypted loopback (`https`) is explicitly distrusted to avoid certificate validation complexities for local services [test/runtime.test.ts:96]().

### Permission Granting
The `canGrantWindowPermission` function restricts sensitive Web APIs. Currently, it only allows `clipboard-sanitized-write` and only when the request originates from a trusted loopback URL in the main frame [test/runtime.test.ts:101-136]().
*   **Denied**: `clipboard-read` is never granted [test/runtime.test.ts:116-118]().
*   **Denied**: Requests from sub-frames (iframes) are rejected [test/runtime.test.ts:120-125]().
*   **Denied**: Requests from external domains or non-app `file://` paths are rejected [test/runtime.test.ts:126-135]().

**Security Boundary Enforcement**

| Feature | Requirement | Code Reference |
| :--- | :--- | :--- |
| **Trusted Origin** | `127.0.0.1` or `localhost` | [test/runtime.test.ts:94-95]() |
| **Clipboard Write** | Must be `clipboard-sanitized-write` | [test/runtime.test.ts:102-108]() |
| **Clipboard Read** | Always `false` | [test/runtime.test.ts:116-118]() |
| **Frame Integrity** | `isMainFrame` must be `true` | [test/runtime.test.ts:120-125]() |

**Sources:** [test/runtime.test.ts:91-137](), [src/main/security-policy.ts:8]()

---

## Window Navigation and Lifecycle

These tests cover the logic that decides when the `BrowserWindow` should perform a full reload versus when it should simply focus the existing page.

### Navigation Logic
*   **shouldLoadHarnessUrl**: Returns `false` if the browser is already on a sub-path of the target Harness URL (e.g., focusing the window while on `/settings/models` shouldn't reset the user to the homepage) [test/runtime.test.ts:140-147](). It returns `true` if the Harness port has changed (indicating a restart) or if the window is currently empty [test/runtime.test.ts:149-154]().
*   **isAbortedNavigationError**: Identifies `ERR_ABORTED` codes (often caused by rapid navigation or manual stops) so they can be ignored by error handlers without masking real connection failures like `ERR_CONNECTION_REFUSED` [test/runtime.test.ts:156-166]().

**Sources:** [test/runtime.test.ts:139-167](), [src/main/window-navigation.ts:9-12]()

---

## Launch Root Management

The `launch-root` is a dedicated directory within the Electron `userData` path where the Harness process executes.

### Directory Initialization
The `ensureLaunchRoot` function is responsible for creating this directory. Tests verify that:
1.  The path is correctly derived by appending `launch-root` to the system's `userData` path [test/launch-root.test.ts:14-18]().
2.  The creation is **idempotent**; calling it multiple times does not throw errors and returns the same path [test/launch-root.test.ts:20-29]().

**Launch Root Structure**

```mermaid
graph LR
    subgraph "FileSystem"
        UD["Electron userData"]
        LR["launch-root"]
        UD --> LR
    end

    subgraph "Code Entities"
        F1["launchRootPath()"] -- "defines" --> LR
        F2["ensureLaunchRoot()"] -- "mkdir -p" --> LR
    end
```

**Sources:** [test/launch-root.test.ts:1-30](), [src/main/state/launch-root.ts:1-12]()

---

# Page: Mobile and Patch Tests

# Mobile and Patch Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patches/@deepseek-ai+dsh-client-ui-agent-preset+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-agent-preset+0.1.0-rc.6.patch)
- [patches/@deepseek-ai+dsh-client-ui-deliverables+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-deliverables+0.1.0-rc.6.patch)
- [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch)
- [patches/@deepseek-ai+dsh-host-directory-picker-auto+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-host-directory-picker-auto+0.1.0-rc.6.patch)
- [scripts/install-brand-assets.mjs](scripts/install-brand-assets.mjs)
- [test/branding-patch.test.ts](test/branding-patch.test.ts)
- [test/directory-picker.test.ts](test/directory-picker.test.ts)
- [test/lan-mobile-bridge.test.ts](test/lan-mobile-bridge.test.ts)
- [test/lan-mobile-pages.test.ts](test/lan-mobile-pages.test.ts)
- [test/local-path-links.test.ts](test/local-path-links.test.ts)
- [test/model-picker-patch.test.ts](test/model-picker-patch.test.ts)
- [test/onboarding-patch.test.ts](test/onboarding-patch.test.ts)
- [test/preset-transfer-patch.test.ts](test/preset-transfer-patch.test.ts)

</details>



This page details the test suites responsible for validating the LAN mobile connectivity features and the extensive patching system used to customize upstream components for the DSH Desktop environment.

## Overview and Scope

The test suite for mobile and patches ensures that:
1.  **LAN Mobile Bridge**: The pairing flow, security policies (IP filtering, token validation), and RPC proxying function correctly across the network bridge [test/lan-mobile-bridge.test.ts:1-8]().
2.  **Mobile UI Pages**: The server-side rendered HTML pages for mobile interaction and pairing are correctly localized and brand-compliant [test/lan-mobile-pages.test.ts:1-7]().
3.  **UI Customization**: Patches applied to `@deepseek-ai/dsh-client-ui-*` packages correctly inject branding, adjust layouts for macOS, and modify onboarding/model selection flows [test/branding-patch.test.ts:1-6](), [test/model-picker-patch.test.ts:1-10]().
4.  **System Integration**: Specialized patches for directory picking, local path linking, and preset transfers maintain system stability and security [test/local-path-links.test.ts:1-5](), [test/directory-picker.test.ts:1-4]().

---

## LAN Mobile Bridge and Pages

The `LanMobileBridge` facilitates communication between a mobile device and the desktop's internal Harness process. Tests verify the lifecycle of this bridge, from IP address validation to RPC forwarding.

### Address Policy and Security
The bridge strictly enforces private network boundaries. It uses `isPrivateAddress` to allow loopback and RFC1918 addresses while rejecting public IPs [test/lan-mobile-bridge.test.ts:21-33](). IPv4-mapped IPv6 addresses are normalized to ensure consistent policy application [test/lan-mobile-bridge.test.ts:35-37]().

### Pairing Flow and RPC Proxying
The pairing sequence requires explicit approval from the desktop user. Tests simulate the two-phase handshake:
1.  **Discovery**: The bridge serves the desktop pairing page only on loopback [test/lan-mobile-bridge.test.ts:41-51]().
2.  **Authorization**: A pairing ID is generated and must be approved via the `/desktop/decide` endpoint [test/lan-mobile-bridge.test.ts:86-96]().
3.  **Session Management**: Once paired, a cookie is issued. The bridge then forwards only allowlisted RPC methods (e.g., `workspace.list`) and blocks sensitive ones (e.g., `host.openPath`) [test/lan-mobile-bridge.test.ts:102-146]().

### Page Rendering
The `lan-mobile-pages.ts` functions generate standalone HTML. Tests verify:
*   **JavaScript Integrity**: Emitted scripts are parseable and valid [test/lan-mobile-pages.test.ts:9-14]().
*   **Branding**: Correct brand colors (`--brand:#4d6bfe`) and dark mode support are embedded [test/lan-mobile-pages.test.ts:16-20]().
*   **Localization**: Content is correctly localized based on the desktop preference (e.g., Chinese strings for pairing instructions) [test/lan-mobile-pages.test.ts:88-102]().

**LAN Mobile Bridge Data Flow**

Title: LAN Mobile Bridge Interaction
```mermaid
sequenceDiagram
    participant Mobile as "Mobile Browser"
    participant Bridge as "LanMobileBridge (Main Process)"
    participant Harness as "Harness (Guest Process)"

    Mobile->>Bridge: GET /pair?token=...
    Bridge-->>Mobile: renderPairingWaitPage
    Note over Bridge: User approves pairing on Desktop UI
    Mobile->>Bridge: GET /pair/status?id=...
    Bridge-->>Mobile: 200 OK (approved: true) + Set-Cookie
    Mobile->>Bridge: POST /api/rpc (method: workspace.list)
    Bridge->>Bridge: verifySameOrigin & check allowlist
    Bridge->>Harness: Proxy RPC Request
    Harness-->>Bridge: RPC Response
    Bridge-->>Mobile: Forwarded Result
```
Sources: [test/lan-mobile-bridge.test.ts:63-159](), [test/lan-mobile-pages.test.ts:3-6]()

---

## Branding and Layout Patches

The desktop application uses `patch-package` to modify upstream UI components. Tests in `branding-patch.test.ts` ensure these patches remain valid after dependency updates.

### Sidebar and Logo Integration
Patches for `@deepseek-ai/dsh-client-ui-sidebar` inject the `DshDesktopLogo` and `DshDesktopBrand` components [test/branding-patch.test.ts:32-34](). The logo is swapped based on the theme (light/dark) using CSS variables [test/branding-patch.test.ts:35-36]().

### macOS Platform Adjustments
Specific adjustments are made for macOS to accommodate the native traffic-light window controls:
*   **Rail Width**: The sidebar rail is expanded to 80px on macOS compared to 56px on other platforms [test/branding-patch.test.ts:57]().
*   **Padding**: Collapsed sidebar padding is adjusted to `46px 22px 6px` to clear window buttons [test/branding-patch.test.ts:46]().
*   **Drag Region**: A custom drag region (`dsh-desktop-drag-region`) is injected into the DOM to allow window dragging while maintaining UI interactivity [test/branding-patch.test.ts:19-23]().

**Branding and UI Patch Entities**

Title: UI Patch Entity Mapping
```mermaid
graph TD
    subgraph "Code Entities"
        P_SIDEBAR["@deepseek-ai/dsh-client-ui-sidebar.patch"]
        P_LAYOUT["@deepseek-ai/dsh-client-ui-layout.patch"]
        S_INSTALL["install-brand-assets.mjs"]
    end

    subgraph "Visual/Functional Changes"
        LOGO["DshDesktopLogo"]
        RAIL["COLLAPSED_SIDEBAR_WIDTH (80px Mac)"]
        DRAG["-webkit-app-region: drag"]
        ASSETS["dsh-desktop-logo-light.png"]
    end

    P_SIDEBAR --> LOGO
    P_SIDEBAR --> RAIL
    P_LAYOUT --> RAIL
    P_LAYOUT --> DRAG
    S_INSTALL --> ASSETS
```
Sources: [test/branding-patch.test.ts:26-59](), [scripts/install-brand-assets.mjs:1-18]()

---

## Functional Patches

### Model Picker and Onboarding
The model settings UI is patched to support multi-model adoption and improved provider discovery.
*   **Select All**: Adds a `toggleAllCandidates` function to the model picker, allowing users to batch-select available models [test/model-picker-patch.test.ts:13-24]().
*   **Provider Priority**: The `SETTINGS_PROVIDER_PRIORITY` constant ensures that official DeepSeek providers and major LLM providers appear at the top of the list [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:63-80]().

### Agent Preset Transfers
The `.dshpreset` system enables exporting and importing agent configurations.
*   **Security**: The patch adds a trust warning: "Custom presets can run tools and commands with the same access as the agent" [test/preset-transfer-patch.test.ts:99-100]().
*   **Validation**: The `dsh-host-apiproxy` is patched to enforce strict archive boundaries, ignoring files like `.DS_Store` and preventing symbolic link attacks [test/preset-transfer-patch.test.ts:69-75]().
*   **Binary Handling**: Export and import requests are routed outside the standard JSON RPC carrier to handle binary data efficiently [test/preset-transfer-patch.test.ts:9-18]().

### Local Path Links and Directory Picker
*   **Local Path References**: The deliverables UI is patched to recognize "Codex-style" path references (e.g., `/path/to/file#L10`) even when they aren't explicitly produced as turn deliverables [test/local-path-links.test.ts:8-23]().
*   **Directory Picker**: On Windows, the system is patched to use the `browse` backend instead of `native` to avoid an Electron/Koffi crash related to external `ArrayBuffer` usage [test/directory-picker.test.ts:6-14](). On macOS and Linux, the `native` picker is preserved [test/directory-picker.test.ts:17-33]().

Sources: [test/model-picker-patch.test.ts:13-33](), [test/preset-transfer-patch.test.ts:9-107](), [test/local-path-links.test.ts:8-23](), [test/directory-picker.test.ts:6-44]().

---

# Page: Update and Release Tests

# Update and Release Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/merge-mac-update-metadata.mjs](scripts/merge-mac-update-metadata.mjs)
- [src/main/update/update-policy.ts](src/main/update/update-policy.ts)
- [test/release.test.ts](test/release.test.ts)
- [test/update-state.test.ts](test/update-state.test.ts)
- [test/update-ui.test.ts](test/update-ui.test.ts)
- [test/update.test.ts](test/update.test.ts)

</details>



This section covers the test suites responsible for verifying the integrity of the auto-update lifecycle, the packaging contract for GitHub releases, and the metadata merging logic required for multi-architecture macOS updates.

## Update Policy and State Management

The update system is governed by a set of policy functions and a state reducer that ensures the UI remains synchronized with the background download process.

### Update Policy Verification
Tests in `test/update.test.ts` verify the `supportsAutoUpdates` and `shouldCheckAfterResume` logic. The policy restricts auto-updates to packaged builds on `darwin` (macOS) and `win32` (Windows) platforms [src/main/update/update-policy.ts:5-7](). It also enforces a check interval, currently set to 6 hours [src/main/update/update-policy.ts:1-1](), which is validated against the system clock [test/update.test.ts:30-34]().

### State Reducer Implementation
The `reduceUpdateStatus` function manages the transition between update phases (e.g., `checking`, `downloading`, `downloaded`). Tests ensure that:
*   **Progress Clamping**: Invalid percentages (e.g., negative numbers or `NaN`) are clamped between 0 and 100 [test/update-state.test.ts:40-51]().
*   **Manual Flags**: The system distinguishes between background checks and user-initiated checks from the application menu to determine UI visibility [test/update-state.test.ts:31-38]().
*   **Transition Integrity**: The state correctly moves from `discovery` through `progress` to `downloaded` [test/update-state.test.ts:8-29]().

### Update Logic Data Flow
The following diagram illustrates how update events flow through the reducer to update the system state.

**Update State Transition Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User clicks Check for Updates" --> "Manual Trigger"
        "6-hour timer expires" --> "Auto Trigger"
        "Download hits 50%" --> "Progress Update"
    end

    subgraph "Code Entity Space"
        "Manual Trigger" --> |"type: 'check', manual: true"| REDUCER["reduceUpdateStatus()"]
        "Auto Trigger" --> |"type: 'check', manual: false"| REDUCER
        REDUCER --> |"Phase: 'downloading'"| STATUS["UpdateStatus Object"]
        "Progress Update" --> |"type: 'progress', percent: 50"| REDUCER
        STATUS --> |"percent: 50.0"| UI["Update Notification UI"]
    end
```
**Sources:** [src/main/update/update-state.ts:4-5](), [test/update-state.test.ts:8-29](), [src/main/update/update-policy.ts:1-3]()

---

## Update UI and Preload Security

The Update UI is rendered via a Shadow DOM injected by the preload script. The tests in `test/update-ui.test.ts` verify both the visual logic and the security constraints of this bridge.

### UI Visibility Logic
*   **Quiet Background Checks**: `shouldShowUpdate` returns `false` for automatic background checks to avoid interrupting the user, but returns `true` if the check was `manual` [test/update-ui.test.ts:19-27]().
*   **Dismissal Persistence**: `isUpdateDismissed` ensures that if a user closes a notification for version `1.1.0`, it stays hidden even as the download progress changes, until a new version (e.g., `1.2.0`) is discovered [test/update-ui.test.ts:29-34]().
*   **Localization**: Verifies that progress messages are correctly formatted for English (`en`) and Chinese (`zh`) [test/update-ui.test.ts:36-39]().

### Preload Security Contract
The suite verifies that the `Harness` (the main chat UI) is isolated from Node.js while still receiving update events:
*   `nodeIntegration` must be `false` [test/update-ui.test.ts:52-52]().
*   The preload script must listen for `updates:status-changed` and invoke `updates:install` via `ipcRenderer` [test/update-ui.test.ts:53-54]().

**Sources:** [src/preload/update-view.ts:5-8](), [test/update-ui.test.ts:19-57]()

---

## Release Integrity and CI Contract

`test/release.test.ts` acts as a guardian for the production build pipeline, ensuring that the `electron-builder` configuration and GitHub Actions workflow remain consistent.

### Version and Dependency Alignment
The suite enforces that `package.json` and `package-lock.json` versions are perfectly aligned [test/release.test.ts:14-24](). It also checks that `@deepseek-ai/` peer packages are not accidentally stripped from the production runtime [test/release.test.ts:26-43]().

### Artifact and Metadata Standards
*   **Naming Conventions**: Artifacts must follow the pattern `dsh-desktop-${os}-${arch}.${ext}` for macOS and `dsh-desktop-windows-${arch}-setup.${ext}` for Windows [test/release.test.ts:58-73]().
*   **Update Metadata**: The GitHub release workflow is scanned to ensure it publishes all required metadata files, including architecture-specific `.yml` files and `.blockmap` files for differential updates [test/release.test.ts:115-125]().
*   **Generic Provider**: The update provider is locked to a generic URL (`https://dshdesktop.com/updates/latest/`) to facilitate mirroring [test/release.test.ts:111-113]().

### Isolated Development Channel
To prevent development builds from interfering with production data, the suite verifies the `io.dsh.desktop.dev` AppID and ensures that the `userData` path is redirected to a separate `dsh-desktop-dev` directory [test/release.test.ts:144-169]().

**Sources:** [test/release.test.ts:7-12](), [test/release.test.ts:45-76](), [test/release.test.ts:144-169]()

---

## macOS Metadata Merging

Because macOS builds are performed on separate runners (Apple Silicon and Intel), `electron-builder` generates two distinct `latest-mac.yml` files. The script `scripts/merge-mac-update-metadata.mjs` combines these into a single file so the `electron-updater` can handle both architectures from one endpoint.

### Merging Logic
1.  **Version Check**: Validates that both architectures have the same version string [scripts/merge-mac-update-metadata.mjs:8-10]().
2.  **Payload Filtering**: Filters out `.dmg` files, keeping only `.zip` files for the auto-update payload [scripts/merge-mac-update-metadata.mjs:12-14]().
3.  **Deduplication**: Merges the `files` arrays and selects the Apple Silicon (`arm64`) ZIP as the primary path [scripts/merge-mac-update-metadata.mjs:15-24]().

**Metadata Merging Data Flow**
```mermaid
graph LR
    subgraph "Code Entities (Input)"
        A["latest-mac-arm64.yml"]
        B["latest-mac-x64.yml"]
    end

    subgraph "Logic: merge-mac-update-metadata.mjs"
        A --> M["mergeMacUpdateMetadata()"]
        B --> M
        M --> V["assertMetadata()"]
        V --> D["deduplicateFiles()"]
    end

    subgraph "Output"
        D --> O["latest-mac.yml"]
    end
```
**Sources:** [scripts/merge-mac-update-metadata.mjs:5-25](), [test/update.test.ts:37-73]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [build/harness-node-entry.mjs](build/harness-node-entry.mjs)
- [docs/images/wechat-group-20260815.png](docs/images/wechat-group-20260815.png)
- [package.json](package.json)
- [patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch)
- [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch)
- [patches/@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch)
- [src/main/index.ts](src/main/index.ts)
- [src/main/mobile/lan-mobile-bridge.ts](src/main/mobile/lan-mobile-bridge.ts)
- [src/main/mobile/lan-mobile-pages.ts](src/main/mobile/lan-mobile-pages.ts)
- [src/main/runtime/harness-runtime.ts](src/main/runtime/harness-runtime.ts)
- [src/shared/contracts.ts](src/shared/contracts.ts)
- [test/model-picker-patch.test.ts](test/model-picker-patch.test.ts)
- [test/onboarding-patch.test.ts](test/onboarding-patch.test.ts)
- [test/release.test.ts](test/release.test.ts)
- [tsconfig.node.json](tsconfig.node.json)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used throughout the DSH Desktop codebase. It serves as a reference for onboarding engineers to understand the relationship between system concepts and their implementation in code.

## Core System Concepts

### Harness (DeepSeek Harness)
The upstream agent runtime and web interface that DSH Desktop wraps. The desktop application manages the lifecycle of a Harness instance as a child process.
*   **Implementation**: Defined as a `HarnessRuntime` class that handles spawning and health-checks [src/main/runtime/harness-runtime.ts:71-80]().
*   **Entry Point**: The application locates the Harness CLI at `lib/bin.js` within the `@deepseek-ai/dsh` package [src/main/index.ts:103-116]().

### Host-Guest Architecture
The relationship between the Electron Main process (Host) and the Harness process (Guest).
*   **Host**: Responsible for window management, security policies, and update orchestration [src/main/index.ts:28-34]().
*   **Guest**: The `HarnessRuntime` which executes the actual AI agent logic and serves the Web UI via a local loopback address [src/main/runtime/harness-runtime.ts:118-125]().

### Launch Root
A specific directory within the Electron `userData` path where Harness stores its persistent state, including profiles, sessions, and plugins.
*   **Function**: `ensureLaunchRoot` creates and validates this directory at startup [src/main/index.ts:18-18]().
*   **Pathing**: Typically located at `appData/dsh-desktop/launch-root` to ensure user data survives application updates [src/main/index.ts:51-64]().

### Patch-Package Pipeline
A build-time mechanism to modify upstream `@deepseek-ai` node modules without maintaining a fork. Patches are stored in the `patches/` directory and applied during `npm install`.
*   **Key Patches**:
    *   `dsh-client-ui-sidebar`: Customizes branding and macOS traffic light spacing [patches/@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch:1-10]().
    *   `dsh-client-ui-settings-models`: Implements the `SETTINGS_PROVIDER_PRIORITY` and model onboarding flow [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:63-81]().

---

## Process & Runtime Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Runtime Phase** | The current state of the Harness process (idle, starting, ready, stopping, failed). | [src/shared/contracts.ts:1-6]() |
| **Loopback Port** | A random TCP port reserved on `127.0.0.1` for the Harness web server to prevent conflicts. | [src/main/runtime/harness-runtime.ts:118-119]() |
| **Harness Node Entry** | A bootloader script (`harness-node-entry.mjs`) used to launch Harness with specific Node flags. | [src/main/index.ts:123-127]() |
| **Expose Internals** | A Node.js flag (`--expose-internals`) required by Harness for certain runtime capabilities, granted only to the child process. | [src/main/runtime/harness-runtime.ts:63-69]() |

### Runtime Lifecycle Diagram
This diagram bridges the natural language "Startup Flow" to the code entities in `HarnessRuntime`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Starts App"] --> B["Initialize Filesystem"]
        B --> C["Spawn Harness"]
        C --> D["Wait for Web Server"]
        D --> E["Show UI"]
    end

    subgraph "Code Entity Space"
        C1["ensureLaunchRoot()"] --> C2["HarnessRuntime.start()"]
        C2 --> C3["reservePort()"]
        C3 --> C4["spawn(nodeExecutablePath, args)"]
        C4 --> C5["waitUntilReady(url)"]
        C5 --> C6["openHarness(url)"]
    end

    B -.-> C1
    C -.-> C2
    C -.-> C4
    D -.-> C5
    E -.-> C6
```
**Sources**: [src/main/index.ts:221-224](), [src/main/runtime/harness-runtime.ts:92-189](), [src/main/state/launch-root.ts]()

---

## LAN Mobile Integration Terms

### LAN Mobile Bridge
An HTTP server within the desktop app that allows mobile devices on the same local network to control the desktop agent.
*   **Implementation**: `LanMobileBridge` class [src/main/mobile/lan-mobile-bridge.ts:50-61]().
*   **Security**: Uses `isPrivateAddress` and `isLoopbackAddress` to filter traffic [src/main/mobile/lan-mobile-bridge.ts:127-128]().

### Pairing Token
A cryptographically random `base64url` string used to authorize a mobile connection.
*   **Lifecycle**: Rotated via `rotatePairingToken()` and expires after `PAIRING_TTL_MS` (5 minutes) [src/main/mobile/lan-mobile-bridge.ts:112-115]().

### RPC Proxy
The bridge forwards a restricted set of commands (e.g., `session.prompt`, `workspace.list`) from the mobile UI to the Harness instance.
*   **Allowlist**: Defined in `RPC_ALLOWLIST` to prevent unauthorized actions [src/main/mobile/lan-mobile-bridge.ts:12-19]().

### Mobile Bridge Data Flow
Associating the networking concepts with the server implementation in `LanMobileBridge`.

```mermaid
sequenceDiagram
    participant M as Mobile Browser
    participant B as LanMobileBridge (HTTP Server)
    participant H as Harness (Guest Process)

    Note over M, B: Pairing via QR Code
    M->>B: GET /pair?token=...
    B->>B: verifySameOrigin()
    B->>B: timingSafeEqual(token)
    B-->>M: renderMobilePage()

    Note over M, B: Command Execution
    M->>B: POST /rpc (session.prompt)
    B->>B: RPC_ALLOWLIST.has(method)
    B->>H: Forward to 127.0.0.1:port
    H-->>B: Response
    B-->>M: JSON Result
```
**Sources**: [src/main/mobile/lan-mobile-bridge.ts:12-19](), [src/main/mobile/lan-mobile-bridge.ts:70-82](), [src/main/mobile/lan-mobile-pages.ts:5-6]()

---

## Packaging & Release Terms

### Artifact Name
The naming convention for generated installers, ensuring stability for update metadata.
*   **Format**: `dsh-desktop-${os}-${arch}.${ext}` [package.json:124-124]().
*   **Windows Setup**: `dsh-desktop-windows-${arch}-setup.${ext}` [package.json:151-151]().

### Development Channel
An isolated build configuration used for internal testing, using a separate `appId` and `userData` path.
*   **App ID**: `io.dsh.desktop.dev` [test/release.test.ts:159-159]().
*   **User Data**: `dsh-desktop-dev` [src/main/index.ts:52-55]().

### Blockmap
Files (`.blockmap`) generated by `electron-builder` to support differential updates, allowing users to download only the changed parts of the application [test/release.test.ts:120-122]().

**Sources**: [package.json:78-158](), [test/release.test.ts:7-11](), [test/release.test.ts:45-76]()