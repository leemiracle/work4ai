<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · extra page Renderer Sections and Components · fetched 2026-11-19 -->

# Renderer Sections and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/electron/updates.test.ts](app/electron/updates.test.ts)
- [app/electron/updates.ts](app/electron/updates.ts)
- [app/renderer/components/AboutModal.tsx](app/renderer/components/AboutModal.tsx)
- [app/renderer/components/ActivityHeatmap.tsx](app/renderer/components/ActivityHeatmap.tsx)
- [app/renderer/components/Hint.tsx](app/renderer/components/Hint.tsx)
- [app/renderer/components/ProviderPop.tsx](app/renderer/components/ProviderPop.tsx)
- [app/renderer/components/Sankey.tsx](app/renderer/components/Sankey.tsx)
- [app/renderer/components/SegTabs.tsx](app/renderer/components/SegTabs.tsx)
- [app/renderer/components/Sidebar.test.tsx](app/renderer/components/Sidebar.test.tsx)
- [app/renderer/components/Sidebar.tsx](app/renderer/components/Sidebar.tsx)
- [app/renderer/components/Skeleton.test.tsx](app/renderer/components/Skeleton.test.tsx)
- [app/renderer/components/Skeleton.tsx](app/renderer/components/Skeleton.tsx)
- [app/renderer/components/Splash.test.tsx](app/renderer/components/Splash.test.tsx)
- [app/renderer/components/Splash.tsx](app/renderer/components/Splash.tsx)
- [app/renderer/components/StackedBars.test.tsx](app/renderer/components/StackedBars.test.tsx)
- [app/renderer/components/StackedBars.tsx](app/renderer/components/StackedBars.tsx)
- [app/renderer/components/Stat.tsx](app/renderer/components/Stat.tsx)
- [app/renderer/components/SwitchingBanner.test.tsx](app/renderer/components/SwitchingBanner.test.tsx)
- [app/renderer/components/SwitchingBanner.tsx](app/renderer/components/SwitchingBanner.tsx)
- [app/renderer/components/TeamRegistry.tsx](app/renderer/components/TeamRegistry.tsx)
- [app/renderer/components/ToastHost.test.tsx](app/renderer/components/ToastHost.test.tsx)
- [app/renderer/components/ToastHost.tsx](app/renderer/components/ToastHost.tsx)
- [app/renderer/components/TopBar.tsx](app/renderer/components/TopBar.tsx)
- [app/renderer/components/UpdateBanner.test.tsx](app/renderer/components/UpdateBanner.test.tsx)
- [app/renderer/components/UpdateBanner.tsx](app/renderer/components/UpdateBanner.tsx)
- [app/renderer/components/Window.tsx](app/renderer/components/Window.tsx)
- [app/renderer/hooks/usePolled.test.ts](app/renderer/hooks/usePolled.test.ts)
- [app/renderer/hooks/usePolled.ts](app/renderer/hooks/usePolled.ts)
- [app/renderer/hooks/useUpdateStatus.test.ts](app/renderer/hooks/useUpdateStatus.test.ts)
- [app/renderer/hooks/useUpdateStatus.ts](app/renderer/hooks/useUpdateStatus.ts)
- [app/renderer/lib/format.test.ts](app/renderer/lib/format.test.ts)
- [app/renderer/lib/format.ts](app/renderer/lib/format.ts)
- [app/renderer/lib/modelSeries.ts](app/renderer/lib/modelSeries.ts)
- [app/renderer/lib/motion.test.tsx](app/renderer/lib/motion.test.tsx)
- [app/renderer/lib/motion.ts](app/renderer/lib/motion.ts)
- [app/renderer/lib/overviewSnapshot.test.ts](app/renderer/lib/overviewSnapshot.test.ts)
- [app/renderer/lib/overviewSnapshot.ts](app/renderer/lib/overviewSnapshot.ts)
- [app/renderer/lib/period.test.ts](app/renderer/lib/period.test.ts)
- [app/renderer/lib/period.ts](app/renderer/lib/period.ts)
- [app/renderer/lib/platform.ts](app/renderer/lib/platform.ts)
- [app/renderer/lib/testMatchMedia.ts](app/renderer/lib/testMatchMedia.ts)
- [app/renderer/lib/toast.ts](app/renderer/lib/toast.ts)
- [app/renderer/sections/Compare.test.tsx](app/renderer/sections/Compare.test.tsx)
- [app/renderer/sections/Compare.tsx](app/renderer/sections/Compare.tsx)
- [app/renderer/sections/InstallFlow.tsx](app/renderer/sections/InstallFlow.tsx)
- [app/renderer/sections/Models.test.tsx](app/renderer/sections/Models.test.tsx)
- [app/renderer/sections/Models.tsx](app/renderer/sections/Models.tsx)
- [app/renderer/sections/Optimize.test.tsx](app/renderer/sections/Optimize.test.tsx)
- [app/renderer/sections/Optimize.tsx](app/renderer/sections/Optimize.tsx)
- [app/renderer/sections/Overview.test.tsx](app/renderer/sections/Overview.test.tsx)
- [app/renderer/sections/Overview.tsx](app/renderer/sections/Overview.tsx)
- [app/renderer/sections/PluginDetails.tsx](app/renderer/sections/PluginDetails.tsx)
- [app/renderer/sections/Plugins.module.css](app/renderer/sections/Plugins.module.css)
- [app/renderer/sections/Plugins.test.tsx](app/renderer/sections/Plugins.test.tsx)
- [app/renderer/sections/Plugins.tsx](app/renderer/sections/Plugins.tsx)
- [app/renderer/sections/Sessions.test.tsx](app/renderer/sections/Sessions.test.tsx)
- [app/renderer/sections/Sessions.tsx](app/renderer/sections/Sessions.tsx)
- [app/renderer/sections/SettingsSharing.tsx](app/renderer/sections/SettingsSharing.tsx)
- [app/renderer/sections/Spend.test.tsx](app/renderer/sections/Spend.test.tsx)
- [app/renderer/sections/Spend.tsx](app/renderer/sections/Spend.tsx)
- [app/renderer/styles/indigo.css](app/renderer/styles/indigo.css)
- [app/renderer/styles/plain.css](app/renderer/styles/plain.css)
- [perf/README.md](perf/README.md)
- [tests/live-sessions.test.ts](tests/live-sessions.test.ts)
- [tests/sessions-report.test.ts](tests/sessions-report.test.ts)

</details>



### Purpose and Scope
This document provides full technical documentation for the CodeBurn Electron React renderer architecture located in `app/renderer/`. It details the state management (`usePolled` hook and `App.tsx`), the global CSS design tokens and theming system, layout components (`Sidebar`, `TopBar`, `Splash`), and the core feature sections (`Overview`, `Spend`, `Models`, `Optimize`, `Sessions`, `PullRequests`, `Compare`, `Plans`, `Plugins`). 

---

## 1. CSS Design Tokens and Styling Architecture

The renderer styling system relies on CSS variables defined at the `:root` scope and overridden in dark mode or via explicit `[data-theme='dark']` / `[data-theme='light']` attributes (`[app/renderer/styles/plain.css:1-106]()`). It includes a defined type ladder, spacing scale, and color palettes (`[app/renderer/styles/plain.css:31-39]()`). The Dash0-inspired dark theme variant (`[app/renderer/styles/indigo.css:1-107]`) establishes distinct panel backgrounds and multi-series color mappings.

| Token Category | Key Variables | Description |
| :--- | :--- | :--- |
| **Canvas & Surfaces** | `--canvas`, `--side`, `--panel`, `--phead`, `--bg` | Background surfaces for windows, sidebars, cards, and section headers. |
| **Typography** | `--fs-hero`, `--fs-stat`, `--fs-kpi`, `--fs-subhead`, `--fs-body` | Type ladder sizing (from 40px hero down to 9.5px micro). |
| **Spacing Scale** | `--sp-1` (4px) to `--sp-7` (32px) | Standardized layout padding and gap increments. |
| **Model Series** | `--s-opus`, `--s-fable`, `--s-sonnet`, `--s-haiku`, `--s-gpt`, `--s-other` | Distinct series colors used in stacked bars and model badges. |

```mermaid
graph TD
    Root["Root Stylesheet (:root)"] --> Plain["plain.css Base Tokens"]
    Root --> Indigo["indigo.css Indigo/Dash0 Theme"]
    Plain --> DarkMode["@media (prefers-color-scheme: dark)"]
    Plain --> AttrTheme[":root[data-theme='dark'|'light']"]
    DarkMode --> Vars["Resolved CSS Properties (--canvas, --panel, --accent, --ink)"]
    AttrTheme --> Vars
    
    Sources["Sources: app/renderer/styles/plain.css:1-116, app/renderer/styles/indigo.css:1-107"]
```

> Sources: `[app/renderer/styles/plain.css:1-116](), [app/renderer/styles/indigo.css:1-107]()`

---

## 2. App State Management and Lifecycle (`usePolled` Hook)

Data fetching and reactivity in the renderer are driven by the `usePolled` hook (`[app/renderer/hooks/usePolled.ts]()`), which wraps IPC bridge calls to the resident CodeBurn process. It handles background polling intervals, window focus/blur revalidation, loading states, error boundaries, and memoized cache keys via `reportMemoKey` (`[app/renderer/lib/reportMemoKey.ts]()`).

```mermaid
graph TD
    Trigger["Component Mount or Dependency Change"] --> Invoke["codeburn IPC Bridge Method"]
    Invoke --> PollState["usePolled Hook Execution"]
    PollState --> CheckMemo["Memo Key Lookup"]
    CheckMemo --> FetchData["Fetch Payload from CLI Bridge"]
    FetchData --> Success["Update Data & LastSuccessAt"]
    FetchData --> Error["Catch CliError & Set StaleBanner"]
    
    Sources["Sources: app/renderer/hooks/usePolled.ts"]
```

> Sources: `[app/renderer/hooks/usePolled.ts]()`

---

## 3. Navigation and Shell Layout (`Sidebar`, `TopBar`, `Splash`)

The application shell organizes navigation across all major surfaces using `Sidebar` (`[app/renderer/components/Sidebar.tsx:44-88]()`) and renders headers via `TopBar` (`[app/renderer/components/TopBar.tsx]()`). 

### Navigation Items (`NAV_ITEMS`)
The sidebar defines ten primary route sections with keyboard shortcuts (`[app/renderer/components/Sidebar.tsx:11-42]()`):
1. `overview` (`1`) — Overview dashboard, efficiency scorecard, and activity heatmap.
2. `sessions` (`2`) — Session ledger and inspection.
3. `pullRequests` (`3`) — Git-correlated pull request insights.
4. `spend` (`4`) — Cost breakdown, stacked bars, Sankey flow, and punchcards.
5. `optimize` (`5`) — Waste detection, findings, and applied fixes.
6. `models` (`6`) — Model usage lenses and audits.
7. `compare` (`7`) — Model comparison and context analysis.
8. `plans` (`8`) — Plans, budgets, and quota tracking.
9. `settings` (`,`) — Configuration and preferences.
10. `plugins` (`.`) — Provider plugin management.

```mermaid
graph TD
    Shell["AppShell Container"] --> Sidebar["SidebarComponent (Sidebar.tsx)"]
    Shell --> TopBar["TopBarComponent (TopBar.tsx)"]
    Shell --> Body["Active Section Body"]
    Sidebar --> NavList["NAV_ITEMS Array"]
    NavList --> OnNavigate["onNavigate(Section ID)"]
    OnNavigate --> Body
    
    Sources["Sources: app/renderer/components/Sidebar.tsx:1-194"]
```

> Sources: `[app/renderer/components/Sidebar.tsx:1-193](), [app/renderer/components/TopBar.tsx]()`

---

## 4. Core Sections and Dashboards

### Overview Section (`Overview.tsx`)
The `Overview` section (`[app/renderer/sections/Overview.tsx:1-289]()`) aggregates primary metrics, efficiency ratings, and usage summaries.
* **Efficiency Scorecard**: Calculates a 0-100 composite score weighting `oneShotRate`, `cacheHitPercent`, and `retryTax` (`[app/renderer/sections/Overview.tsx:57-96]()`).
* **Cost Per Outcome**: Correlates session spend with git commits and productive vs. reverted/abandoned workflows (`[app/renderer/sections/Overview.tsx:99-134]()`).
* **Activity Heatmap**: Visualizes temporal density across the selected period (`[app/renderer/components/ActivityHeatmap.tsx]()`).

### Spend Section (`Spend.tsx`)
The `Spend` section (`[app/renderer/sections/Spend.tsx:1-263]()`) analyzes cost distribution:
* **StackedBars**: Renders multi-series daily spend broken down by model family (`[app/renderer/components/StackedBars.tsx:1-109]()`).
* **Sankey Flow**: Visualizes model-to-project cost routing (`[app/renderer/components/Sankey.tsx]()`).
* **Spend Punchcard**: Correlates spend by hour of day and weekday (`[app/renderer/components/Punchcard.tsx]()`).

### Models Section (`Models.tsx`)
The `Models` section (`[app/renderer/sections/Models.tsx:1-363]()`) provides three distinct lenses:
1. **By Model (`model`)**: Aggregated token counts, costs, and savings per model (`[app/renderer/sections/Models.tsx:80-121]()`).
2. **By Task (`task`)**: Model distribution grouped by task categories (`coding`, `debugging`, etc.).
3. **Audit (`audit`)**: Detailed inspection of raw vs. normalized tokens, reasoning tokens, and cache creation/read throughput (`[app/renderer/sections/Models.tsx:131-168]()`).

### Optimize Section (`Optimize.tsx`)
The `Optimize` section (`[app/renderer/sections/Optimize.tsx:1-305]()`) presents optimization findings and remediation actions:
* **Waste Tab**: Lists actionable findings categorized by class (`fix`, `nudge`, `keep`) with health scores (`[app/renderer/sections/Optimize.tsx:97-112]()`).
* **Reverts & Abandoned Tabs**: Summarizes spend lost to unproductive sessions.
* **Fixes Tab**: Tracks applied fixes and their realized token savings using verification verdicts (`worked`, `partial`, `no-effect`, `pending`) (`[app/renderer/sections/Optimize.tsx:132-154]()`).

```mermaid
graph TD
    NaturalLanguage["User Navigation & UI Actions"] --> CodeBridge["ipc.ts Bridge Wrappers"]
    CodeBridge --> Polled["usePolled.ts Hook"]
    Polled --> OverviewSec["Overview.tsx (Overview & Efficiency)"]
    Polled --> SpendSec["Spend.tsx (StackedBars & Sankey)"]
    Polled --> ModelsSec["Models.tsx (Model, Task, Audit Lenses)"]
    Polled --> OptimizeSec["Optimize.tsx (Waste, Reverts, Fixes)"]
    
    Sources["Sources: app/renderer/sections/Overview.tsx:1-154, app/renderer/sections/Spend.tsx:1-264, app/renderer/sections/Models.tsx:1-364, app/renderer/sections/Optimize.tsx:1-306"]
```

> Sources: `[app/renderer/sections/Overview.tsx:1-154](), [app/renderer/sections/Spend.tsx:1-263](), [app/renderer/sections/Models.tsx:1-363](), [app/renderer/sections/Optimize.tsx:1-305]()`

---

## 5. System to Code Entity Mapping

To bridge natural language concepts with underlying code entities, the following mapping defines how UI components correspond to module files and functions:

| UI System Component | File Path | Key Functions / Classes |
| :--- | :--- | :--- |
| **Sidebar Navigation** | `app/renderer/components/Sidebar.tsx` | `Sidebar()`, `CompanionSwitches()`, `SocialGlyphs()` |
| **Overview Dashboard** | `app/renderer/sections/Overview.tsx` | `Overview()`, `EfficiencyScorecard()`, `CostPerOutcome()` |
| **Spend Analysis** | `app/renderer/sections/Spend.tsx` | `Spend()`, `SpendContent()`, `SpendPunchcard()` |
| **Models Lenses** | `app/renderer/sections/Models.tsx` | `Models()`, `ModelsUsage()`, `AuditLens()`, `AuditTable()` |
| **Optimize Findings** | `app/renderer/sections/Optimize.tsx` | `Optimize()`, `OptimizeContent()`, `WasteRows()`, `AppliedFixRows()` |
| **Data Polling Hook** | `app/renderer/hooks/usePolled.ts` | `usePolled()`, `normalizeCliError()` |

```mermaid
graph TD
    UIOverview["UI: Overview Section"] --> CodeOverview["app/renderer/sections/Overview.tsx"]
    UISpend["UI: Spend Section"] --> CodeSpend["app/renderer/sections/Spend.tsx"]
    UIModels["UI: Models Lenses"] --> CodeModels["app/renderer/sections/Models.tsx"]
    UIOptimize["UI: Optimize Findings"] --> CodeOptimize["app/renderer/sections/Optimize.tsx"]
    UISidebar["UI: Sidebar Navigation"] --> CodeSidebar["app/renderer/components/Sidebar.tsx"]
    
    CodeOverview --> Hook["app/renderer/hooks/usePolled.ts"]
    CodeSpend --> Hook
    CodeModels --> Hook
    CodeOptimize --> Hook
    
    Hook --> IPC["app/renderer/lib/ipc.ts"]
    
    Sources["Sources: app/renderer/components/Sidebar.tsx, app/renderer/sections/Overview.tsx, app/renderer/sections/Spend.tsx, app/renderer/sections/Models.tsx, app/renderer/sections/Optimize.tsx, app/renderer/hooks/usePolled.ts"]
```

> Sources: `[app/renderer/components/Sidebar.tsx](), [app/renderer/sections/Overview.tsx](), [app/renderer/sections/Spend.tsx](), [app/renderer/sections/Models.tsx](), [app/renderer/sections/Optimize.tsx](), [app/renderer/hooks/usePolled.ts]()`

---

