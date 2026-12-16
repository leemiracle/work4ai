<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/dsh-desktop · page 2 Electron Main Process · fetched 2026-11-13 -->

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

