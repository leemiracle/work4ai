<!-- source: DeepWiki mcp.deepwiki.com · repo actualbudget/actual · page 3 Application Lifecycle · fetched 2026-11-12 -->

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/accounts/accountsSlice.ts](packages/desktop-client/src/accounts/accountsSlice.ts)
- [packages/desktop-client/src/app/appSlice.ts](packages/desktop-client/src/app/appSlice.ts)
- [packages/desktop-client/src/browser-server.js](packages/desktop-client/src/browser-server.js)
- [packages/desktop-client/src/components/App.tsx](packages/desktop-client/src/components/App.tsx)
- [packages/desktop-client/src/components/FatalError.tsx](packages/desktop-client/src/components/FatalError.tsx)
- [packages/desktop-client/src/components/FinancesApp.tsx](packages/desktop-client/src/components/FinancesApp.tsx)
- [packages/desktop-client/src/components/budget/BudgetSummaries.tsx](packages/desktop-client/src/components/budget/BudgetSummaries.tsx)
- [packages/desktop-client/src/components/gocardless/GoCardlessLink.tsx](packages/desktop-client/src/components/gocardless/GoCardlessLink.tsx)
- [packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx](packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx)
- [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx](packages/desktop-client/src/components/mobile/MobileNavTabs.tsx)
- [packages/desktop-client/src/components/mobile/payees/MobilePayeesPage.tsx](packages/desktop-client/src/components/mobile/payees/MobilePayeesPage.tsx)
- [packages/desktop-client/src/components/mobile/payees/PayeesList.tsx](packages/desktop-client/src/components/mobile/payees/PayeesList.tsx)
- [packages/desktop-client/src/components/mobile/payees/PayeesListItem.tsx](packages/desktop-client/src/components/mobile/payees/PayeesListItem.tsx)
- [packages/desktop-client/src/components/modals/EditRuleModal.tsx](packages/desktop-client/src/components/modals/EditRuleModal.tsx)
- [packages/desktop-client/src/components/payees/PayeeRuleCountLabel.tsx](packages/desktop-client/src/components/payees/PayeeRuleCountLabel.tsx)
- [packages/desktop-client/src/components/responsive/narrow.ts](packages/desktop-client/src/components/responsive/narrow.ts)
- [packages/desktop-client/src/components/responsive/wide.ts](packages/desktop-client/src/components/responsive/wide.ts)
- [packages/desktop-client/src/components/sidebar/BudgetName.tsx](packages/desktop-client/src/components/sidebar/BudgetName.tsx)
- [packages/desktop-client/src/components/sidebar/Sidebar.tsx](packages/desktop-client/src/components/sidebar/Sidebar.tsx)
- [packages/desktop-client/src/components/sidebar/index.tsx](packages/desktop-client/src/components/sidebar/index.tsx)
- [packages/desktop-client/src/global-events.ts](packages/desktop-client/src/global-events.ts)
- [packages/desktop-client/src/hooks/usePayeeRuleCounts.ts](packages/desktop-client/src/hooks/usePayeeRuleCounts.ts)
- [packages/desktop-client/src/hooks/useResizeObserver.ts](packages/desktop-client/src/hooks/useResizeObserver.ts)
- [packages/desktop-client/src/hooks/useSyncServerStatus.ts](packages/desktop-client/src/hooks/useSyncServerStatus.ts)
- [packages/desktop-client/src/hooks/useUrlParam.ts](packages/desktop-client/src/hooks/useUrlParam.ts)
- [packages/desktop-client/src/index.tsx](packages/desktop-client/src/index.tsx)
- [packages/desktop-client/src/redux/store.ts](packages/desktop-client/src/redux/store.ts)
- [packages/desktop-client/src/sync-events.ts](packages/desktop-client/src/sync-events.ts)
- [upcoming-release-notes/complete-mobile-error-boundaries.md](upcoming-release-notes/complete-mobile-error-boundaries.md)

</details>



This document covers the complete lifecycle of the Actual Budget desktop client, from initial bootstrap to runtime event handling. It explains how the application initializes, establishes database connections, loads user data, handles routing between different views, processes events, and manages errors.

For details on the server-side handler system and API layer, see [Server Core & Handler System](#2.1). For information about synchronization processes, see [Synchronization & Cloud Storage](#2.3).

---

## Application Entry Point

The desktop client application begins at [packages/desktop-client/src/index.tsx](). This file serves as the entry point that initializes the React application in a browser environment.

**Key Initialization Steps:**

| Step | Component | Purpose |
|------|-----------|---------|
| 1 | `QueryClient` | Initializes TanStack Query for server state caching [packages/desktop-client/src/index.tsx:31-32]() |
| 2 | Redux `store` | Configures application state management via `configureAppStore` [packages/desktop-client/src/index.tsx:34]() |
| 3 | Action Binding | Binds Redux actions to store dispatch for menu access [packages/desktop-client/src/index.tsx:36-48]() |
| 4 | Global Exposure | Exposes utilities (`$send`, `$query`, `$q`) for debugging [packages/desktop-client/src/index.tsx:79-82]() |
| 5 | Root Rendering | Creates React root and renders provider hierarchy [packages/desktop-client/src/index.tsx:84-99]() |

Actual Budget Application Entry Point
```mermaid
graph TB
    Entry["index.tsx<br/>Entry Point"]
    QC["QueryClient<br/>Created"]
    Store["Redux Store<br/>configureAppStore()"]
    Actions["Bound Actions<br/>window.__actionsForMenu"]
    Root["React Root<br/>createRoot()"]
    Providers["Provider Hierarchy<br/>QueryClientProvider<br/>Redux Provider<br/>ServerProvider<br/>AuthProvider"]
    App["&lt;App /&gt;<br/>Main Component"]
    
    Entry --> QC
    Entry --> Store
    Store --> Actions
    Entry --> Root
    Root --> Providers
    Providers --> App
    
    Actions -.Exposed for.-> Menu["Electron Menu Items"]
```

**Sources:** [packages/desktop-client/src/index.tsx:1-118]()

---

## Provider Hierarchy

The application uses a nested provider structure to manage different aspects of application state and context. Each provider wraps its children with specific functionality.

Actual Budget Provider Hierarchy
```mermaid
graph TB
    subgraph "Provider Stack (Outer to Inner)"
        QCP["QueryClientProvider<br/>TanStack Query state"]
        RP["Provider (Redux)<br/>Application state"]
        SP["ServerProvider<br/>Server connection context"]
        AP["AuthProvider<br/>Authentication state"]
        BR["BrowserRouter<br/>Routing context"]
        HP["HotkeysProvider<br/>Keyboard shortcuts"]
        SPR["SpreadsheetProvider<br/>Budget calculations"]
        SBP["SidebarProvider<br/>Sidebar state"]
        BMCP["BudgetMonthCountProvider<br/>Month display count"]
        DND["DndProvider<br/>Drag & drop"]
        AppComp["App Component<br/>Main rendering"]
    end
    
    QCP --> RP
    RP --> SP
    SP --> AP
    AP --> BR
    BR --> HP
    HP --> SPR
    SPR --> SBP
    SBP --> BMCP
    BMCP --> DND
    DND --> AppComp
```

**Provider Responsibilities:**

| Provider | Source | Purpose |
|----------|--------|---------|
| `QueryClientProvider` | `@tanstack/react-query` | Manages server state cache and query invalidation |
| `Provider` (Redux) | `react-redux` | Provides Redux store to all components |
| `ServerProvider` | [packages/desktop-client/src/components/ServerContext.tsx]() | Manages server connection metadata and multiuser state |
| `AuthProvider` | [packages/desktop-client/src/auth/AuthProvider.tsx]() | Handles user authentication state |
| `BrowserRouter` | `react-router` | Enables client-side routing |
| `HotkeysProvider` | `react-hotkeys-hook` | Manages global keyboard shortcuts |
| `SpreadsheetProvider` | [packages/desktop-client/src/hooks/useSpreadsheet.ts]() | Provides spreadsheet calculation context |
| `SidebarProvider` | [packages/desktop-client/src/components/sidebar/SidebarProvider.tsx]() | Manages sidebar visibility state |
| `BudgetMonthCountProvider` | [packages/desktop-client/src/components/budget/BudgetMonthCountContext.tsx]() | Controls number of months displayed |
| `DndProvider` | `react-dnd` | Enables drag-and-drop functionality |

**Sources:** [packages/desktop-client/src/index.tsx:90-99](), [packages/desktop-client/src/components/App.tsx:197-228]()

---

## Initialization Sequence

The `App` component contains an `AppInner` component that orchestrates the initialization sequence. This process occurs once when the application first loads.

App Initialization Sequence
```mermaid
sequenceDiagram
    participant User
    participant AppInner
    participant Connection as "initConnection()"
    participant LoadPrefs as "loadGlobalPrefs()"
    participant Backend as "Backend Handler"
    participant LoadBudget as "loadBudget()"
    participant RemoteFiles as "Remote File Check"
    
    User->>AppInner: Load Application
    
    AppInner->>AppInner: Check for pending update
    alt Update Ready
        AppInner->>AppInner: applyAppUpdate()
    end
    
    AppInner->>Connection: Initialize backend connection
    Connection-->>AppInner: Connection established
    
    AppInner->>LoadPrefs: Load global preferences
    LoadPrefs->>Backend: send('prefs-get-global')
    Backend-->>LoadPrefs: Global prefs
    LoadPrefs-->>AppInner: Preferences loaded
    
    AppInner->>Backend: send('get-last-opened-backup')
    Backend-->>AppInner: budgetId
    
    opt Budget ID exists
        AppInner->>LoadBudget: dispatch(loadBudget)
        LoadBudget->>Backend: Open budget file
        Backend-->>LoadBudget: Budget loaded
        
        AppInner->>RemoteFiles: send('get-remote-files')
        RemoteFiles-->>AppInner: Check if deleted
        
        alt Remote file deleted
            AppInner->>AppInner: closeBudget()
        end
    end
    
    AppInner->>AppInner: Clear loading state
    AppInner->>User: Show UI
```

**Initialization Steps in Detail:**

1. **Update Check** [packages/desktop-client/src/components/App.tsx:61-71]()
   - Checks if an update is ready for download via `global.Actual.isUpdateReadyForDownload()`
   - If ready, displays loading message and applies update via `global.Actual.applyAppUpdate()`

2. **Connection Initialization** [packages/desktop-client/src/components/App.tsx:82]()
   - Calls `initConnection()` from `@actual-app/core/platform/client/connection`
   - Establishes connection to the backend worker (kcab)

3. **Global Preferences** [packages/desktop-client/src/components/App.tsx:90]()
   - Dispatches `loadGlobalPrefs()` action to retrieve user settings

4. **Last Opened Budget** [packages/desktop-client/src/components/App.tsx:98-119]()
   - Retrieves last opened budget ID via `send('get-last-opened-backup')`
   - If exists, dispatches `loadBudget({ id: budgetId })` action
   - Checks remote files via `send('get-remote-files')` to verify the budget hasn't been deleted remotely

5. **Cleanup** [packages/desktop-client/src/components/App.tsx:124]()
   - Clears loading text from Redux state via `setAppState({ loadingText: null })`

**Sources:** [packages/desktop-client/src/components/App.tsx:48-155]()

---

## Routing Architecture

Once initialized, the application renders either `FinancesApp` or `ManagementApp` based on whether a budget is currently loaded.

```mermaid
graph LR
    AppInner["AppInner Component"]
    BudgetCheck{"budgetId exists?"}
    FinancesApp["FinancesApp<br/>Budget UI"]
    ManagementApp["ManagementApp<br/>Budget Selection"]
    
    AppInner --> BudgetCheck
    BudgetCheck -->|Yes| FinancesApp
    BudgetCheck -->|No| ManagementApp
```

### FinancesApp Routing Structure

The `FinancesApp` component provides the main routing for budget operations. It uses `react-router` to define routes for different features.

**Primary Routes:**

| Route | Component | Purpose | Responsive Behavior |
|-------|-----------|---------|---------------------|
| `/` | Redirect | Redirects to `/budget` or `/accounts` | Based on account existence |
| `/budget` | `NarrowAlternate` | Budget table view | Different component for mobile |
| `/accounts` | `NarrowAlternate` | All accounts list | Different component for mobile |
| `/accounts/:id` | `NarrowAlternate` | Account detail with transactions | Different component for mobile |
| `/schedules` | `NarrowAlternate` | Scheduled transactions | Different component for mobile |
| `/payees` | `NarrowAlternate` | Payee management | Different component for mobile |
| `/rules` | `NarrowAlternate` | Transaction rules | Different component for mobile |
| `/reports/*` | `Reports` | Financial reports | Nested routing |
| `/settings` | `Settings` | Application settings | Same for all widths |
| `/bank-sync` | `NarrowAlternate` | Bank sync management | Different component for mobile |
| `/tags` | `ManageTagsPage` | Tag management | Same for all widths |

**Sources:** [packages/desktop-client/src/components/FinancesApp.tsx:219-374]()

---

## Event Handling System

The application uses a comprehensive event handling system that processes various types of events from the backend. The `handleGlobalEvents` function sets up listeners that respond to backend events and update the UI accordingly.

Global Event Flow
```mermaid
graph TB
    Backend["Backend Events<br/>(loot-core)"]
    GlobalEvents["handleGlobalEvents()<br/>global-events.ts"]
    SyncEvents["listenForSyncEvent()<br/>sync-events.ts"]
    
    subgraph "Event Types"
        ServerError["server-error"]
        OrphanedPayees["orphaned-payees"]
        SchedulesOffline["schedules-offline"]
        SyncEvent["sync-event"]
        UndoEvent["undo-event"]
        FallbackError["fallback-write-error"]
        LoadEvents["start-load<br/>finish-load<br/>start-import<br/>finish-import"]
        ShowBudgets["show-budgets"]
        ApiFetch["api-fetch-redirected"]
    end
    
    subgraph "Actions"
        Notification["addNotification()"]
        Modal["pushModal()<br/>closeModal()"]
        Invalidate["queryClient.invalidateQueries()"]
        Reload["window.Actual.reload()"]
        Navigate["window.__navigate()"]
    end
    
    Backend --> GlobalEvents
    Backend --> SyncEvents
    
    ServerError --> Notification
    OrphanedPayees --> Modal
    SchedulesOffline --> Modal
    SyncEvent --> SyncEvents
    UndoEvent --> Invalidate
    UndoEvent --> Modal
    UndoEvent --> Navigate
    FallbackError --> Notification
    LoadEvents --> Modal
    ShowBudgets --> Modal
    ApiFetch --> Reload
```

### Global Event Listeners

The following table describes each global event listener and its purpose:

| Event | Handler | Action | Purpose |
|-------|---------|--------|---------|
| `server-error` | `handleGlobalEvents` | Display generic error notification | Notify user of backend errors [packages/desktop-client/src/global-events.ts:23-25]() |
| `orphaned-payees` | `handleGlobalEvents` | Open `merge-unused-payees` modal | Prompt user to merge duplicate payees [packages/desktop-client/src/global-events.ts:27-43]() |
| `schedules-offline` | `handleGlobalEvents` | Show offline notification modal | Inform user schedules posted while offline [packages/desktop-client/src/global-events.ts:45-49]() |
| `sync-event` | `listenForSyncEvent` | Handle sync errors/success | Process synchronization events [packages/desktop-client/src/global-events.ts:51]() |
| `undo-event` | `handleGlobalEvents` | Invalidate queries, navigate | Update UI after undo/redo [packages/desktop-client/src/global-events.ts:53-125]() |
| `fallback-write-error` | `handleGlobalEvents` | Show multi-tab warning | Warn user about multiple tabs [packages/desktop-client/src/global-events.ts:127-141]() |
| `start-load` | `handleGlobalEvents` | Close budget UI, show loading | Prepare UI for budget load [packages/desktop-client/src/global-events.ts:151-154]() |
| `finish-load` | `handleGlobalEvents` | Close modals, load prefs | Complete budget loading process [packages/desktop-client/src/global-events.ts:156-160]() |
| `api-fetch-redirected` | `handleGlobalEvents` | Reload application | Handle redirect responses [packages/desktop-client/src/global-events.ts:177-179]() |

**Sources:** [packages/desktop-client/src/global-events.ts:22-196]()

### Sync Event Processing

Sync events are handled through `listenForSyncEvent` in `sync-events.ts`, which processes synchronization-related events and errors. For details, see [Event Handling & Sync Events](#3.2).

---

## Notification System

The notification system displays messages to users about various application events, errors, and actions that require attention.

**Notification Configuration:**

| Property | Purpose |
|----------|---------|
| `type` | Determines color scheme (`message`, `error`, `warning`) |
| `title` | Bold header text |
| `message` | Main notification content |
| `sticky` | If `true`, requires manual dismissal [packages/desktop-client/src/components/FinancesApp.tsx:127]() |
| `button` | Optional action button (e.g., "Update now") [packages/desktop-client/src/components/FinancesApp.tsx:129-134]() |

**Sources:** [packages/desktop-client/src/notifications/notificationsSlice.ts](), [packages/desktop-client/src/components/FinancesApp.tsx:118-140]()

---

## Error Handling

The application implements multiple layers of error handling to provide a robust user experience.

### Error Boundary Architecture

The application uses `react-error-boundary` to catch fatal errors in the component tree.

1. **Root Error Boundary** [packages/desktop-client/src/components/App.tsx:220]()
   - Wraps the main application content
   - Catches fatal errors and renders the `ErrorFallback` component
   - `ErrorFallback` displays the `FatalError` component [packages/desktop-client/src/components/App.tsx:157-164]()

2. **FatalError Component** [packages/desktop-client/src/components/FatalError.tsx:194-236]()
   - Detects specific failure types like `IDBFailure` (IndexedDB) or `SharedArrayBufferMissing` [packages/desktop-client/src/components/FatalError.tsx:37-71]()
   - Provides an "Advanced options" link to override `SharedArrayBuffer` requirements [packages/desktop-client/src/components/FatalError.tsx:147-192]()
   - Offers a "Restart app" button via `window.Actual.relaunch()` [packages/desktop-client/src/components/FatalError.tsx:230-232]()

**Sources:** [packages/desktop-client/src/components/App.tsx:157-164](), [packages/desktop-client/src/components/FatalError.tsx:1-236]()

---

## Lifecycle Events and Cleanup

The application registers and cleans up various lifecycle event listeners to maintain proper resource management.

### Browser-Level Events

**Window Focus Events** [packages/desktop-client/src/components/App.tsx:183-192]():
- `focus` event: Checks for scrollbar visibility changes via `hasHiddenScrollbars()`
- `visibilitychange` (via `useOnVisible`): Triggers sync when app becomes visible [packages/desktop-client/src/components/App.tsx:178-181]()

### Update Management

The application monitors for updates in two ways:

1. **Service Worker Update**: Uses `virtual:pwa-register` to monitor for new versions.
2. **UI Notification** [packages/desktop-client/src/components/FinancesApp.tsx:116-140]()
   - Waits for update via `global.Actual.waitForUpdateReadyForDownload()`
   - Adds a sticky notification with an "Update now" button that calls `global.Actual.applyAppUpdate()`

**Sources:** [packages/desktop-client/src/components/App.tsx:178-192](), [packages/desktop-client/src/components/FinancesApp.tsx:109-192]()

---

## Summary

The Actual Budget application lifecycle follows a structured initialization process:

1. **Bootstrap**: Entry point creates QueryClient and Redux store.
2. **Providers**: Nested provider hierarchy establishes contexts.
3. **Initialization**: Connection, preferences, and budget loading.
4. **Routing**: Dynamic routing based on budget state.
5. **Event Handling**: Global listeners for sync, undo, and system events.
6. **Error Handling**: Fatal error detection and recovery options.

For detailed information about initialization and routing specifics, see [App Initialization & Routing](#3.1). For event handling details, see [Event Handling & Sync Events](#3.2). For notification system details, see [Notifications & Error Handling](#3.3).

---

