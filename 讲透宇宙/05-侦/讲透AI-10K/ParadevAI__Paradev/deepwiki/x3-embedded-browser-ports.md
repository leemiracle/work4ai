<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · extra page Embedded Browser & Ports · fetched 2026-11-19 -->

# Embedded Browser & Ports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/scripts/cdp-smoke-popups.ts](apps/desktop/scripts/cdp-smoke-popups.ts)
- [apps/desktop/src/lib/trpc/routers/browser/browser.ts](apps/desktop/src/lib/trpc/routers/browser/browser.ts)
- [apps/desktop/src/lib/trpc/routers/ports/ports.ts](apps/desktop/src/lib/trpc/routers/ports/ports.ts)
- [apps/desktop/src/main/lib/browser/browser-bridge.test.ts](apps/desktop/src/main/lib/browser/browser-bridge.test.ts)
- [apps/desktop/src/main/lib/browser/browser-bridge.ts](apps/desktop/src/main/lib/browser/browser-bridge.ts)
- [apps/desktop/src/main/lib/browser/browser-manager.test.ts](apps/desktop/src/main/lib/browser/browser-manager.test.ts)
- [apps/desktop/src/main/lib/browser/browser-manager.ts](apps/desktop/src/main/lib/browser/browser-manager.ts)
- [apps/desktop/src/main/lib/browser/popup-window.test.ts](apps/desktop/src/main/lib/browser/popup-window.test.ts)
- [apps/desktop/src/main/lib/browser/popup-window.ts](apps/desktop/src/main/lib/browser/popup-window.ts)
- [apps/desktop/src/main/lib/static-ports/index.ts](apps/desktop/src/main/lib/static-ports/index.ts)
- [apps/desktop/src/main/lib/terminal/port-manager.ts](apps/desktop/src/main/lib/terminal/port-manager.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useConsumeOpenUrlRequest/useConsumeOpenUrlRequest.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useConsumeOpenUrlRequest/useConsumeOpenUrlRequest.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/BrowserPane/browserRuntimeRegistry.test.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/BrowserPane/browserRuntimeRegistry.test.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/BrowserPane/browserRuntimeRegistry.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/BrowserPane/browserRuntimeRegistry.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/utils/openUrlInV2Workspace/openUrlInV2Workspace.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/utils/openUrlInV2Workspace/openUrlInV2Workspace.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/workspace/$workspaceId/hooks/usePresetHotkeys.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/workspace/$workspaceId/hooks/usePresetHotkeys.ts)
- [apps/desktop/src/renderer/routes/_authenticated/components/GlobalBrowserLifecycle/hooks/useBrowserOpenRequests/useBrowserOpenRequests.ts](apps/desktop/src/renderer/routes/_authenticated/components/GlobalBrowserLifecycle/hooks/useBrowserOpenRequests/useBrowserOpenRequests.ts)
- [apps/desktop/src/renderer/routes/_authenticated/components/GlobalBrowserLifecycle/hooks/useBrowserOpenRequests/utils/openBackgroundBrowser/openBackgroundBrowser.ts](apps/desktop/src/renderer/routes/_authenticated/components/GlobalBrowserLifecycle/hooks/useBrowserOpenRequests/utils/openBackgroundBrowser/openBackgroundBrowser.ts)
- [apps/desktop/src/renderer/routes/_authenticated/components/GlobalPaneLayoutRequests/hooks/usePaneLayoutRequests/usePaneLayoutRequests.ts](apps/desktop/src/renderer/routes/_authenticated/components/GlobalPaneLayoutRequests/hooks/usePaneLayoutRequests/usePaneLayoutRequests.ts)
- [apps/desktop/src/renderer/routes/_authenticated/components/GlobalPaneLayoutRequests/hooks/usePaneLayoutRequests/utils/describePaneLayout/describePaneLayout.ts](apps/desktop/src/renderer/routes/_authenticated/components/GlobalPaneLayoutRequests/hooks/usePaneLayoutRequests/utils/describePaneLayout/describePaneLayout.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/PortsList.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/PortsList.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/components/MergedPortBadge/MergedPortBadge.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/components/MergedPortBadge/MergedPortBadge.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/components/WorkspacePortGroup/WorkspacePortGroup.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/components/WorkspacePortGroup/WorkspacePortGroup.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/hooks/useKillPort.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/hooks/useKillPort.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/hooks/usePortsData.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/hooks/usePortsData.ts)
- [apps/desktop/src/renderer/stores/ports/store.ts](apps/desktop/src/renderer/stores/ports/store.ts)
- [apps/desktop/src/shared/types/ports.ts](apps/desktop/src/shared/types/ports.ts)
- [packages/shared/src/pane-layout-ops.ts](packages/shared/src/pane-layout-ops.ts)

</details>



## Purpose and Scope
This document covers the technical architecture of the embedded browser subsystem and port management in the Paradev desktop application. It details how the main process (`BrowserManager`), renderer runtime (`BrowserRuntimeRegistryImpl`), loopback bridge (`BrowserBridge`), and tRPC routers handle persistent webviews, Chrome DevTools Protocol (CDP) interactions, navigation guards, and dynamic port scanning/forwarding surfaced through the sidebar UI (`PortsList`).

---

## 1. BrowserManager & Main Process Runtime
The main process coordinates browser lifecycle, event filtering, and security controls via `BrowserManager` [apps/desktop/src/main/lib/browser/browser-manager.ts:1-195](). 

### Key Responsibilities
- **Navigation Guarding**: Enforces strict URL sanitization and checks against `ALLOWED_GUEST_SCHEMES` (`http:`, `https:`, `about:`) and intercepts deep links (`DEEP_LINK_SCHEMES`) to prevent untrusted content from accessing local resources via `attachNavigationGuard` [apps/desktop/src/main/lib/browser/browser-manager.ts:103-188]().
- **State & Console Logging**: Captures console output (`ConsoleEntry`) up to a maximum threshold (`MAX_CONSOLE_ENTRIES = 500`) and streams them via event emitters [apps/desktop/src/main/lib/browser/browser-manager.ts:29-87]().
- **Design Mode & Element Selection**: Integrates with `DesignModeController` and script injectors (`TRACK_FORM_EDITS_SCRIPT`, `NEXT_MOUSEDOWN_SCRIPT`) to allow AI agents or users to inspect, select, and screenshot specific DOM elements [apps/desktop/src/main/lib/browser/browser-manager.ts:24-150]().

```mermaid
graph TD
    subgraph "Natural Language Space: Main Process Browser Management"
      A["URL Sanitizer & Guard"] --> B["BrowserManager"]
      B --> C["DesignModeController"]
      B --> D["CDP Target Shims"]
    end
    subgraph "Code Entity Space"
      E["sanitizeUrl(url)"] --> F["BrowserManager"]
      F --> G["DesignModeController"]
      F --> H["tagEventSession()"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Sources: `apps/desktop/src/main/lib/browser/browser-manager.ts:1-195`*

---

## 2. BrowserRuntimeRegistry & Renderer Webview Management
In the renderer process, `BrowserRuntimeRegistryImpl` manages `webview` tags, overlays, memory budgets, and layout synchronization [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/BrowserPane/browserRuntimeRegistry.ts:1-128]().

### Hidden Webview Pool & Memory Budgeting
To optimize memory consumption across multiple workspaces, hidden webviews participate in an LRU eviction pool (`HIDDEN_POOL`) bounded by a memory share budget (`0.06`), minimum loaded panes (`3`), and maximum loaded panes (`20`) [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/BrowserPane/browserRuntimeRegistry.ts:66-72](). 

Panes marked as active by an agent (`agentActivePaneIds`), playing audio, or containing unsaved form inputs (`unsavedInput`) are exempt from automatic hidden eviction.

```mermaid
graph TD
    subgraph "Natural Language Space: Renderer Webview Pool"
      I["Hidden Webview Pool"] --> J["Memory Budget Evaluator"]
      J --> K["LRU Eviction Check"]
      K --> L["Exempt Active Agent Panes"]
    end
    subgraph "Code Entity Space"
      M["HIDDEN_POOL"] --> N["selectWebviewsToUnload()"]
      N --> O["evictExcessHiddenWebviews()"]
      O --> P["agentActivePaneIds"]
    end
    I -.-> M
    J -.-> N
    K -.-> O
    L -.-> P
```
*Sources: `apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/BrowserPane/browserRuntimeRegistry.ts:1-128`, `apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/BrowserPane/browserRuntimeRegistry.test.ts:44-156`*

---

## 3. CDP Bridge & Loopback Control Surface
The `BrowserBridge` exposes an isolated loopback HTTP and WebSocket server for in-app browser panes [apps/desktop/src/main/lib/browser/browser-bridge.ts:1-133]().

- **Authentication**: Secured via a runtime-generated token/secret passed exclusively to child processes through `BROWSER_BRIDGE_URL` and `BROWSER_BRIDGE_SECRET` [apps/desktop/src/main/lib/browser/browser-bridge.ts:1-10](). Requests are authenticated using constant-time comparison (`timingSafeEqual`) via `isAuthorized` [apps/desktop/src/main/lib/browser/browser-bridge.ts:126-133]().
- **CDP Routing & WebSockets**: Handles WebSocket connections matching `/^\\/panes\\/([^/]+)\\/cdp$/` to forward raw Chrome DevTools Protocol commands directly to the target pane's `webContents` [apps/desktop/src/main/lib/browser/browser-bridge.ts:49-51]() [apps/desktop/src/main/lib/browser/browser-bridge.ts:139-172]().

```mermaid
graph TD
    subgraph "Natural Language Space: Loopback Bridge"
      Q["Host Service Client"] --> R["BrowserBridge HTTP/WS"]
      R --> S["Token Authentication"]
      R --> T["CDP WebSocket Proxy"]
    end
    subgraph "Code Entity Space"
      U["BrowserBridge"] --> V["isAuthorized()"]
      V --> W["CDP_PATH"]
      W --> X["liveWebContents()"]
    end
    Q -.-> U
    R -.-> V
    S -.-> W
    T -.-> X
```
*Sources: `apps/desktop/src/main/lib/browser/browser-bridge.ts:1-172`*

---

## 4. Browser tRPC IPC Routers
The desktop tRPC layer defines procedures for controlling embedded browser instances under `createBrowserRouter` [apps/desktop/src/lib/trpc/routers/browser/browser.ts:15-220]().

### Core Procedures
- `register` / `unregister`: Links a pane's `webContentsId` and `workspaceId` to the `BrowserManager` state [apps/desktop/src/lib/trpc/routers/browser/browser.ts:19-43]().
- `navigate`: Triggers URL transitions for a specific `paneId` [apps/desktop/src/lib/trpc/routers/browser/browser.ts:45-50]().
- `screenshot` / `capturePreview`: Captures bitmaps of the current pane view for workspace previews [apps/desktop/src/lib/trpc/routers/browser/browser.ts:81-92]().
- `designModeSet` / `designModeAwaitSelection`: Coordinates interactive DOM element inspection for agent tools [apps/desktop/src/lib/trpc/routers/browser/browser.ts:106-122]().
- `consoleStream`: Publishes real-time console log entries via tRPC subscriptions [apps/desktop/src/lib/trpc/routers/browser/browser.ts:157-177]().

```
Sources: apps/desktop/src/lib/trpc/routers/browser/browser.ts:1-220
```

---

## 5. Port Scanning, Management & Ports List UI
Port management integrates backend scanning (`PortManager`) with reactive sidebar components (`PortsList`) [apps/desktop/src/main/lib/terminal/port-manager.ts:1-6]().

### Port Subsystem Architecture
- **PortManager**: Powered by `@superset/port-scanner`, backed by `treeKillWithEscalation` for terminating bound processes safely [apps/desktop/src/main/lib/terminal/port-manager.ts:1-6]().
- **PortsList Component**: Renders active ports grouped by workspace in the sidebar, providing quick actions to open links internally (via `openInBrowserPane`) or externally, and kill lingering processes [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/PortsList.tsx:1-68](), [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/components/MergedPortBadge/MergedPortBadge.tsx:1-123]().
- **Data Hook (`usePortsData`)**: Queries `ports.getAll` with a fallback refetch interval (`10,000ms`) and subscribes to real-time `ports.subscribe` events to invalidate caches [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/hooks/usePortsData.ts:1-79]().

```mermaid
graph TD
    subgraph "Natural Language Space: Ports Management"
      Y["Port Scanner Daemon"] --> Z["PortManager"]
      Z --> AA["PortsList Sidebar UI"]
      AA --> AB["MergedPortBadge Actions"]
    end
    subgraph "Code Entity Space"
      AC["PortManager"] --> AD["usePortsData()"]
      AD --> AE["PortsList"]
      AE --> AF["MergedPortBadge"]
    end
    Y -.-> AC
    Z -.-> AD
    AA -.-> AE
    AB -.-> AF
```
*Sources: `apps/desktop/src/main/lib/terminal/port-manager.ts:1-7`, `apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/PortsList.tsx:1-68`, `apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/hooks/usePortsData.ts:1-79`, `apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/PortsList/components/MergedPortBadge/MergedPortBadge.tsx:1-123`*

---

