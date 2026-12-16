<!-- source: DeepWiki mcp.deepwiki.com · repo Purewhiter/mobilegym · page 3 Apps Layer · fetched 2026-12-07 -->

# Apps Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [apps/Alipay/AlipayApp.tsx](apps/Alipay/AlipayApp.tsx)
- [apps/Alipay/manifest.ts](apps/Alipay/manifest.ts)

</details>



The **Apps Layer** comprises the simulated application ecosystem within MobileGym. It is divided into third-party applications (located in `apps/`) and system-level applications (located in `system/`). These apps are built using a standardized React-based contract that allows the OS to manage their lifecycles, navigation, and state snapshots for benchmarking.

The layer is designed for **automatic discovery** and **declarative behavior**, ensuring that adding a new app requires zero manual registration in the OS core.

## App Architecture Overview

Every application in MobileGym is a self-contained module. The OS integrates these modules by scanning the filesystem at build time to populate the `appRegistry`.

### Integration & Discovery
The `data/appRegistry.tsx` uses Vite's `import.meta.glob` to automatically find and load app manifests and entry points [os/data/appRegistry.tsx:1-20](). This mechanism ensures that as long as an app follows the folder structure conventions, it is instantly available in the App Drawer and via Intents.

### Visual and Functional Structure
Apps are rendered within a `SystemShell` container. When an app is backgrounded, it remains mounted in the DOM but is hidden via `display: none`, preserving its internal React state [os/SystemShell.tsx:60-75]().

#### App-to-OS Relationship
The following diagram illustrates how an individual app (e.g., Alipay) connects to the OS Layer via standardized hooks and registries.

**App Integration Diagram**
```mermaid
graph TD
    subgraph "App Module (e.g., apps/Alipay/)"
        A["AlipayApp.tsx"] --> B["manifest.ts"]
        A --> C["navigation.declaration.ts"]
        A --> D["state.ts (Zustand)"]
        A --> E["hooks/useAppNavigationHandler"]
    end

    subgraph "OS Layer (os/)"
        F["appRegistry.tsx"] -- "auto-discovers" --> B
        G["AppNavigatorRegistry.ts"] -- "registers" --> E
        H["TaskManager.ts"] -- "manages activity" --> G
        I["OsStateStore.ts"] -- "collects state" --> D
    end

    E -- "syncs history" --> J["HistoryTracker.ts"]
```
Sources: [os/data/appRegistry.tsx:1-20](), [os/hooks/useAppNavigationHandler.ts:1-30](), [apps/Alipay/AlipayApp.tsx:50-55]()

---

## Core Components of the Apps Layer

### 1. App Module Contract
To ensure compatibility with the OS and the benchmark judge, every app must implement a specific file structure. This includes a `manifest.ts` for metadata (package name, icons, intent filters) and a main entry component (e.g., `AlipayApp.tsx`) that uses a `MemoryRouter`.
*   **For details, see [App Module Contract](#3.1)**

### 2. Declarative Navigation System
Navigation in MobileGym is not just about changing URLs; it is a Finite State Machine (FSM) defined in `navigation.declaration.ts`. This allows the system to generate navigation graphs used by agents and judges to understand valid transitions and UI states.
*   **For details, see [Declarative Navigation System](#3.2)**

### 3. App Data & State Model
Apps distinguish between **World Data** (static JSON in `data/` representing a populated world) and **Runtime Overlay** (dynamic state in `state.ts` managed by Zustand). This split allows the benchmark to reset user actions while keeping the large-scale simulated world intact.
*   **For details, see [App Data & State Model](#3.3)**

### 4. Built-in Apps Catalogue
MobileGym comes pre-loaded with a diverse set of apps ranging from social media (WeChat, X) to utility (Maps, Settings) and system tools (FileManager, SMS).
*   **For details, see [Built-in Apps Catalogue](#3.4)**

---

## Code Entity Mapping

The following table and diagram bridge the conceptual "Apps Layer" to specific code entities used during development.

| Concept | Code Entity | Purpose |
| :--- | :--- | :--- |
| **App Metadata** | `AppManifest` [os/types/manifest.ts]() | Defines package name, theme colors, and Intent filters. |
| **Navigation Hook** | `useAppNavigationHandler` [os/hooks/useAppNavigationHandler.ts]() | Connects the app's internal router to the OS Task Manager. |
| **State Persistence** | `createAppStore` [os/utils/createAppStore.ts]() | Factory for Zustand stores that the OS can snapshot. |
| **Interaction** | `useTriggerGestures` [os/hooks/useTriggerGestures.ts]() | Produces `data-trigger-*` attributes for trajectory synthesis. |

**Navigation & Interaction Flow**
```mermaid
graph LR
    subgraph "Navigation Space"
        N1["navigation.declaration.ts"] -- "defines" --> N2["Routes & Transitions"]
        N2 -- "compiled to" --> N3["*_nav_graph.json"]
    end

    subgraph "Runtime Execution"
        R1["useAppNavigationHandler"] -- "intercepts" --> R2["MemoryRouter"]
        R2 -- "updates" --> R3["HistoryTracker.ts"]
        R3 -- "notifies" --> R4["AppNavigatorRegistry.ts"]
    end

    subgraph "UI Space"
        U1["useTriggerGestures"] -- "injects" --> U2["data-trigger-id"]
        U2 -- "captured by" --> U3["Trajectory Synthesis"]
    end
```
Sources: [os/hooks/useAppNavigationHandler.ts:10-50](), [os/hooks/useTriggerGestures.ts:1-25](), [apps/Alipay/manifest.ts:4-55]()

---

## Key Rules for App Development

1.  **No Native Dates:** Apps must use `TimeService` instead of `new Date()` or `Date.now()` to ensure benchmark reproducibility [AGENTS.md:22-23]().
2.  **Resource Isolation:** All strings, colors, and dimensions should be stored in the `res/` folder and accessed via hooks like `useAppStrings` to support i18n and theme switching [AGENTS.md:9-10]().
3.  **State Constraints:** App stores must not use "getters" inside actions, as this interferes with state snapshotting and diffing [os/utils/createAppStore.ts]().
4.  **Back Button:** Apps should never handle the hardware "back" button directly; they must register with the `BackDispatcher` via `useAppNavigationHandler` [os/hooks/useTriggerGestures.ts:74-75]().

**Sources:**
*   [AGENTS.md:5-75]()
*   [os/data/appRegistry.tsx:1-30]()
*   [apps/Alipay/AlipayApp.tsx:1-130]()
*   [apps/Alipay/manifest.ts:1-55]()

---

