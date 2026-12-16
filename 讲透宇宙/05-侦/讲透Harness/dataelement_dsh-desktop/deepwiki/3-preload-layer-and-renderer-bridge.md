<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/dsh-desktop · page 3 Preload Layer and Renderer Bridge · fetched 2026-11-13 -->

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

