<!-- source: DeepWiki mcp.deepwiki.com · repo dramaclaw/dramaclaw · page 10 Frontend Application Shell · fetched 2026-11-12 -->

# Frontend Application Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/public/brand/dclogo.png
- frontend/src/__tests__/components/layout/header.test.tsx
- frontend/src/__tests__/lib/chunk-load-recovery.test.ts
- frontend/src/__tests__/lib/dom-reconciliation-guard.test.ts
- frontend/src/__tests__/lib/reset-region-state.test.ts
- frontend/src/components/layout/header.tsx
- frontend/src/i18n/index.ts
- frontend/src/lib/api.ts
- frontend/src/lib/dom-reconciliation-guard.ts
- frontend/src/lib/query-keys.ts
- frontend/src/lib/reset-region-state.ts
- frontend/src/main.tsx

</details>



The DramaClaw frontend is a React-based Single Page Application (SPA) designed for high-performance creative workflows. It serves as the primary interface for managing the novel-to-video production pipeline, the Freezone infinite canvas, and the Director World 3D scene builder.

## Application Bootstrap and Entry Point

The application entry point is [frontend/src/main.tsx:1-125](), which initializes the core services before rendering the React tree. The bootstrap process follows a strict sequence to ensure configuration is available to all components.

1.  **Config Loading**: Asynchronously loads cluster and runtime configurations via `loadClusterConfig` and `loadRuntimeConfig` [frontend/src/main.tsx:108-108]().
2.  **Service Wiring**: Injects the `QueryClient` into the API module to allow the network layer to trigger cache purges [frontend/src/main.tsx:91-91]().
3.  **Safety Guards**: Installs the `DomReconciliationGuard` to prevent crashes caused by browser translation plugins [frontend/src/main.tsx:95-95]().
4.  **Rendering**: Wraps the application in `QueryClientProvider`, `ThemeProvider`, and the `AppRouterShell` [frontend/src/main.tsx:114-119]().

### Component Hierarchy and Providers

The shell utilizes several providers to manage global state and UI behavior:

| Provider | Purpose |
| :--- | :--- |
| `QueryClientProvider` | Manages server state and caching via TanStack Query [frontend/src/main.tsx:114-114](). |
| `ThemeProvider` | Handles dark/light mode and CSS variable injection [frontend/src/main.tsx:115-115](). |
| `RouterProvider` | Manages client-side routing and prefetching [frontend/src/main.tsx:101-101](). |
| `ThemedToaster` | Global notification system using `sonner` [frontend/src/main.tsx:68-87](). |

**Sources:** [frontend/src/main.tsx:1-125]()

---

## Routing and State Management

The application uses **TanStack Router** for type-safe routing. The route tree is defined in `routeTree.gen` and supports preloading "on intent" (hover/focus) to ensure instant navigation [frontend/src/main.tsx:41-54]().

### Global State Purging
A critical aspect of the shell is its ability to handle session transitions (logout or region switching). The system implements a "full purge" strategy to prevent data leakage between users or project regions.
*   **`resetRegionState`**: Clears all region-scoped data, including the `QueryClient` cache and specific `localStorage` keys starting with `supertale-` or `st.episode.` [frontend/src/lib/reset-region-state.ts:60-62]().
*   **`resetUserSessionState`**: Used during logout; similar to a region reset but preserves the selected region ID so users aren't forced to re-pick it [frontend/src/lib/reset-region-state.ts:73-75]().

For details on route structure and Zustand store implementation, see [Routing, API Client, and State Management](#10.1).

**Sources:** [frontend/src/main.tsx:41-60](), [frontend/src/lib/reset-region-state.ts:1-76]()

---

## API Client Layer

The frontend communicates with the backend using a specialized `ky` instance named `api` [frontend/src/lib/api.ts:29-114]().

### Key Features
*   **Credentials**: Set to `include` to support HttpOnly cookie-based authentication (`st_session`) [frontend/src/lib/api.ts:31-31]().
*   **Request Interceptors**: Automatically attaches a `regionAbortController` signal to every request, allowing the UI to cancel all in-flight requests if the user switches regions [frontend/src/lib/api.ts:36-60]().
*   **Response Interceptors**:
    *   **400 `no_region`**: Triggers a full state purge and redirects to `/login` if the region cookie is invalid [frontend/src/lib/api.ts:63-96]().
    *   **401 Unauthorized**: Clears the auth store and redirects to `/login` [frontend/src/lib/api.ts:97-111]().

**Sources:** [frontend/src/lib/api.ts:1-114]()

---

## Application Header

The `Header` component [frontend/src/components/layout/header.tsx:48-191]() acts as the primary navigation and status hub.

### Integrated Systems
*   **Account Panel**: Displays the current username and avatar. In environments where `authRequired()` is true, it provides a logout action that invokes `handleLogout` to purge caches [frontend/src/components/layout/header.tsx:72-75]().
*   **Internationalization**: A language switcher allows toggling between English (`en`) and Chinese (`zh`) [frontend/src/components/layout/header.tsx:187-190]().
*   **Credit Balance**: Displays the `CreditBalanceBadge` for usage metering [frontend/src/components/layout/header.tsx:27-27]().
*   **Notifications**: Integrates the `NotificationDrawer` and release update nudges [frontend/src/components/layout/header.tsx:28-29]().
*   **Settings**: A `SettingsDialog` is available, with a warning bubble that appears if the Model Gateway is not configured [frontend/src/components/layout/header.tsx:96-105]().

**Sources:** [frontend/src/components/layout/header.tsx:1-191]()

---

## System Resilience: DOM Reconciliation Guard

DramaClaw implements a unique `installDomReconciliationGuard` to handle errors caused by external DOM mutations (e.g., Chrome/Edge "Translate this page" features).

### The Problem
Translation plugins often wrap text nodes in `<font>` tags. When React attempts to update or remove these nodes, it finds the `parentNode` has changed, throwing a `NotFoundError` that crashes the entire SPA [frontend/src/lib/dom-reconciliation-guard.ts:4-9]().

### The Solution
The guard patches `Node.prototype.removeChild` and `Node.prototype.insertBefore` to check if the child's parent matches the current context. If they mismatch, the operation is skipped or downgraded to an append, preventing the crash [frontend/src/lib/dom-reconciliation-guard.ts:24-54]().

**Sources:** [frontend/src/lib/dom-reconciliation-guard.ts:1-60](), [frontend/src/__tests__/lib/dom-reconciliation-guard.test.ts:26-41]()

---

## Architectural Mapping

### Shell Initialization Flow
This diagram shows how the application bootstraps from the entry point to a fully functional shell.

```mermaid
graph TD
    subgraph "Entry Space (main.tsx)"
        START["bootstrap()"] --> CFG["loadRuntimeConfig()"]
        CFG --> GUARD["installDomReconciliationGuard()"]
        GUARD --> ROUTER["setAppRouter(router)"]
        ROUTER --> RENDER["root.render()"]
    end

    subgraph "Provider Space"
        RENDER --> QCP["QueryClientProvider"]
        QCP --> TP["ThemeProvider"]
        TP --> ARS["AppRouterShell"]
    end

    subgraph "Code Entities"
        ARS -- "uses" --> TSR["TanStack Router"]
        ARS -- "renders" --> HDR["Header Component"]
        HDR -- "accesses" --> AUTH["useAuthStore"]
        HDR -- "accesses" --> APP["useAppStore"]
    end
```
**Sources:** [frontend/src/main.tsx:107-122](), [frontend/src/components/layout/header.tsx:67-82]()

### State Purge and Reset Logic
Associates the reset functions with the specific storage entities they clear.

```mermaid
graph LR
    subgraph "Logic"
        RRS["resetRegionState()"]
        RUSS["resetUserSessionState()"]
    end

    subgraph "Code Entity Space (Stores)"
        AS["useAuthStore"]
        EWS["useEpisodeWorkbenchStore"]
        TC["useTaskCenterStore"]
        QC["QueryClient Cache"]
    end

    subgraph "Browser Space"
        LS["localStorage (supertale-*)"]
        CK["Region Cookie"]
    end

    RRS --> AS
    RRS --> EWS
    RRS --> TC
    RRS --> QC
    RRS --> LS
    RRS --> CK

    RUSS --> AS
    RUSS --> QC
    RUSS --> LS
    RUSS -- "EXCLUDES" --> CK
```
**Sources:** [frontend/src/lib/reset-region-state.ts:34-76](), [frontend/src/lib/api.ts:73-93]()

---

## Child Pages

*   [Routing, API Client, and State Management](#10.1)
    Details on TanStack Router configurations, the `api` client hooks, and Zustand store definitions for auth and workbench state.
*   [Internationalization and Localization](#10.2)
    Explains the `i18next` setup, translation file structure, and how the frontend maps backend task types to localized strings.

---

