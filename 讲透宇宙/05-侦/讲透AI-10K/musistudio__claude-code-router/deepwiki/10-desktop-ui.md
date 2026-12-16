<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 10 Desktop UI · fetched 2026-11-19 -->

# Desktop UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/platform/windows-system.ts](packages/core/src/platform/windows-system.ts)
- [packages/electron/src/main/tray-controller.ts](packages/electron/src/main/tray-controller.ts)
- [packages/electron/src/main/update-service.ts](packages/electron/src/main/update-service.ts)
- [packages/ui/src/pages/home/components/dashboard.tsx](packages/ui/src/pages/home/components/dashboard.tsx)
- [packages/ui/src/pages/home/components/index.ts](packages/ui/src/pages/home/components/index.ts)
- [packages/ui/src/pages/home/components/layout.tsx](packages/ui/src/pages/home/components/layout.tsx)
- [packages/ui/src/pages/home/components/update.tsx](packages/ui/src/pages/home/components/update.tsx)
- [packages/ui/src/pages/home/shared/controls.tsx](packages/ui/src/pages/home/shared/controls.tsx)
- [packages/ui/src/pages/home/shared/provider-accounts.ts](packages/ui/src/pages/home/shared/provider-accounts.ts)
- [packages/ui/src/styles/globals.css](packages/ui/src/styles/globals.css)
- [packages/ui/test/component/layout.test.tsx](packages/ui/test/component/layout.test.tsx)
- [packages/ui/test/component/observability.test.tsx](packages/ui/test/component/observability.test.tsx)
- [packages/ui/test/component/overview-components.test.tsx](packages/ui/test/component/overview-components.test.tsx)

</details>



Claude Code Router (CCR) Desktop is a local gateway and control plane designed to orchestrate AI agent requests. Moving beyond a simple CLI, the Desktop UI provides a comprehensive observability and management suite, including a high-performance system tray, an overview dashboard with usage analytics, request logs, settings management, onboarding workflows, and extension browsing.

The UI is built using **Electron** with a **React** renderer (`packages/ui/src/pages/home/App.tsx`). It persists data via typed IPC channels to local SQLite databases for configuration, API keys, request logs, and usage statistics.

## Main Window Architecture and Layout

The Desktop UI follows a single-page application (SPA) architecture managed by the root layout components (`MainLayout`, `OnboardingLayout`) in `packages/ui/src/pages/home/components/layout.tsx`. It coordinates state between the local gateway service and the visual interface using a central sidebar navigation grouped into workspace, setup, monitor, and advanced modules [packages/ui/src/pages/home/components/layout.tsx:32-41]().

**UI View and Layout Architecture**

```mermaid
graph TB
    subgraph "Renderer Process (React)"
        MainLayout["MainLayout (layout.tsx)"]
        OnboardingLayout["OnboardingLayout (layout.tsx)"]
        
        subgraph "Views"
            DashboardView["OverviewView (dashboard.tsx)"]
            LogsView["LogsView & NetworkingView (network-logs.tsx)"]
            SettingsDialog["AppSettingsDialog (settings.tsx)"]
            UpdateDialog["UpdateDialog (update.tsx)"]
        end
        
        subgraph "Controls & Shared"
            ServiceButton["ServiceControlButton"]
            SidebarToggle["sidebarOpen state"]
        end
    end

    subgraph "Main Process (Electron)"
        MainEntry["main.ts"]
        IPCBridge["ipc.ts (IPC_CHANNELS)"]
        WindowsManager["windows.ts"]
    end

    MainLayout --> DashboardView
    MainLayout --> LogsView
    MainLayout --> SettingsDialog
    MainLayout -- "window.ccr.toggleGateway()" --> IPCBridge
    IPCBridge --> WindowsManager
```
Sources: [packages/ui/src/pages/home/components/layout.tsx:32-143](), [packages/ui/src/pages/home/components/index.ts:1-14]()

## Overview Dashboard

The Overview dashboard (`OverviewView`) is the primary landing page of the application [packages/ui/src/pages/home/components/dashboard.tsx:48-72](). It features a customizable widget grid supporting drag-and-drop rearrangement, resizable bento tiles, status strips, token activity heatmaps, usage charts, and shareable wrap/receipt cards [packages/ui/test/component/overview-components.test.tsx:14-33]().

For detailed widget configurations, metric definitions, and share card layouts, see [Overview Dashboard](#10.1).

Sources: [packages/ui/src/pages/home/components/dashboard.tsx:48-72](), [packages/ui/test/component/overview-components.test.tsx:14-33]()

## Network Logs and Networking View

The request logs and networking pages (`LogsView`, `NetworkingView`) provide deep visibility into proxy traffic, request parameters, response bodies, route hops, and latency breakdowns [packages/ui/test/component/observability.test.tsx:58-76](). Users can filter by status codes, models, and providers, or inspect detailed payload attributes.

For details on request log schemas, body worker protocols, trace graphs, and log retention, see [Network Logs View](#10.2).

Sources: [packages/ui/src/pages/home/components/network-logs.tsx](), [packages/ui/test/component/observability.test.tsx:58-76]()

## System Tray Integration

The system tray (`TrayController`) provides at-a-glance status and quick-launch capabilities without requiring the main application window to be open [packages/electron/src/main/tray-controller.ts:36-95](). It supports live token rate polling, mascot tray icon preferences (cyan, orange, violet), balance progress indicators, and popover detail panels [packages/electron/src/main/tray-controller.ts:26-95]().

**Tray Controller & IPC Synchronization**

```mermaid
graph TB
    subgraph "Electron Main Process"
        TrayCtrl["TrayController (tray-controller.ts)"]
        AppUpdate["AppUpdateService (update-service.ts)"]
        Store["SQLite Persistence"]
    end

    subgraph "Core Observability & Usage"
        TokenRate["getLiveTokenRateSnapshot()"]
        UsageStore["getTodayUsageTotals()"]
    end

    subgraph "Tray Renderer / Popover"
        TrayApp["TrayDetailApp (popover window)"]
    end

    TrayCtrl -- "Polls every 250ms" --> TokenRate
    TrayCtrl -- "Polls every 15s" --> UsageStore
    TrayCtrl -- "Renders popover" --> TrayApp
    TrayApp -- "IPC requests" --> TrayCtrl
```
Sources: [packages/electron/src/main/tray-controller.ts:36-95](), [packages/electron/src/main/update-service.ts:15-44]()

For details on tray widgets, popover architecture, and live polling, see [System Tray](#10.3).

Sources: [packages/electron/src/main/tray-controller.ts:36-95](), [packages/electron/src/main/update-service.ts:15-44]()

## Settings and Preferences

The settings subsystem manages global application behavior, appearance themes, internationalization, database paths, and update management (`AppSettingsDialog`, `UpdateDialog`) [packages/ui/src/pages/home/components/update.tsx:12-30](). Users can configure observability toggles, export backup data, manage bot gateway integrations, and customize tray layouts [packages/ui/src/styles/globals.css:100-152]().

For details on configuration options, storage locations, and preferences, see [Settings and Preferences](#10.4).

Sources: [packages/ui/src/pages/home/components/update.tsx:12-30](), [packages/ui/src/styles/globals.css:100-152]()

## Onboarding and Built-in Browser

The onboarding flow (`OnboardingView`) guides new users through initial provider configuration, gateway startup, and client verification. Additionally, the extensions page and built-in browser window handle plugin marketplaces, bundled plugin apps (such as `claude-design`), and OAuth authentication callbacks [packages/ui/src/pages/home/components/index.ts:1-14]().

For details on the new user setup wizard, update notifications, and the plugin browser, see [Onboarding and Built-in Browser](#10.5).

Sources: [packages/ui/src/pages/home/components/index.ts:1-14]()

## Child Pages

For detailed documentation on specific Desktop UI subsystems, refer to the following sub-pages:

*   [Overview Dashboard](#10.1) — OverviewView widget grid, bento tiles, heatmap, and share cards.
*   [Network Logs View](#10.2) — Log fields, filters, detail inspector, and route trace graph.
*   [System Tray](#10.3) — TrayApp/TrayDetailApp, mascots, progress icon, and live token rate polling.
*   [Settings and Preferences](#10.4) — Theme, language, observability toggles, and data export.
*   [Onboarding and Built-in Browser](#10.5) — Onboarding flow, update center, and plugin marketplace browser.

---

