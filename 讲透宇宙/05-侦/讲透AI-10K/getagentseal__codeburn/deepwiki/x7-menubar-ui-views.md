<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · extra page Menubar UI Views · fetched 2026-11-19 -->

# Menubar UI Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mac/Sources/CodeBurnMenubar/AppStore.swift](mac/Sources/CodeBurnMenubar/AppStore.swift)
- [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift](mac/Sources/CodeBurnMenubar/CodeBurnApp.swift)
- [mac/Sources/CodeBurnMenubar/CurrencyState.swift](mac/Sources/CodeBurnMenubar/CurrencyState.swift)
- [mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift](mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift)
- [mac/Sources/CodeBurnMenubar/Data/DataClient.swift](mac/Sources/CodeBurnMenubar/Data/DataClient.swift)
- [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift](mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift)
- [mac/Sources/CodeBurnMenubar/Data/ProviderStripPagingState.swift](mac/Sources/CodeBurnMenubar/Data/ProviderStripPagingState.swift)
- [mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift](mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift)
- [mac/Sources/CodeBurnMenubar/Theme/Theme.swift](mac/Sources/CodeBurnMenubar/Theme/Theme.swift)
- [mac/Sources/CodeBurnMenubar/Theme/ThemeState.swift](mac/Sources/CodeBurnMenubar/Theme/ThemeState.swift)
- [mac/Sources/CodeBurnMenubar/Views/FindingsSection.swift](mac/Sources/CodeBurnMenubar/Views/FindingsSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift](mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift](mac/Sources/CodeBurnMenubar/Views/HeroSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift](mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift)
- [mac/Sources/CodeBurnMenubar/Views/PeriodSegmentedControl.swift](mac/Sources/CodeBurnMenubar/Views/PeriodSegmentedControl.swift)
- [mac/Sources/CodeBurnMenubar/Views/SettingsView.swift](mac/Sources/CodeBurnMenubar/Views/SettingsView.swift)
- [mac/Tests/CodeBurnMenubarTests/AgentTabProviderVisibilityTests.swift](mac/Tests/CodeBurnMenubarTests/AgentTabProviderVisibilityTests.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift](mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift)
- [mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift](mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift)
- [mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift](mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ProviderStripPagingStateTests.swift](mac/Tests/CodeBurnMenubarTests/ProviderStripPagingStateTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift](mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift)

</details>



The CodeBurn macOS application provides a high-density, interactive dashboard via a native SwiftUI menubar interface. This page documents the view hierarchy, data flow, and specialized UI components that render the parsed session data and insights.

## View Hierarchy and Data Flow

The menubar UI is structured as a vertical stack of specialized sections within a `VStack` inside `MenuBarContent` [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:5-10](). Data is propagated from the `AppStore` (the central `@Observable` state container) via the SwiftUI `@Environment` [mac/Sources/CodeBurnMenubar/AppStore.swift:48-50](), [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:6]().

### Hierarchy Overview
1.  **Header**: App branding and update notifications [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:10]().
2.  **AgentTabStrip**: Horizontal provider filtering (Claude, Cursor, etc.) [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:15]().
3.  **HeroSection**: Primary KPIs (Cost, Calls, Sessions) [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:22]().
4.  **PeriodSegmentedControl**: Time-range filtering (Today, 7D, 30D, Month, All) [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:32]().
5.  **HeatmapSection**: Swappable visualizations (Trends, Forecast, Pulse, Plan) [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:39-42]().
6.  **ActivitySection**: Project-level breakdown [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:44]().
7.  **ModelsSection**: Model-level cost and token breakdown [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:46]().
8.  **FindingsSection**: AI-generated optimization tips [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:51]().
9.  **FooterBar**: App settings and external links [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:93]().

### Data Flow Diagram: Natural Language to Code Entities

The following diagram maps user interface concepts to the specific SwiftUI views and data structures that implement them.

**UI Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Tabs at the top""]
        B[""Big dollar amount""]
        C[""Daily bar chart""]
        D[""Project list""]
        E[""Loading spinner""]
    end

    subgraph "Code Entity Space"
        A --> AgentTabStrip["AgentTabStrip.swift"]
        B --> HeroSection["HeroSection.swift"]
        C --> HeatmapSection["HeatmapSection.swift"]
        D --> ActivitySection["ActivitySection.swift"]
        E --> BurnLoadingOverlay["MenuBarContent.swift:BurnLoadingOverlay"]
    end

    subgraph "Data Sources"
        AppStore["AppStore.swift"]
        Payload["MenubarPayload"]
        AppStore --> AgentTabStrip
        AppStore --> HeroSection
        Payload --> HeatmapSection
        Payload --> ActivitySection
    end
```
Sources: [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:5-88](), [mac/Sources/CodeBurnMenubar/AppStore.swift:48-50]()

---

## Primary Layout Components

### MenuBarContent
The root popover view. It manages the global layout and handles the "Empty State" logic when a specific provider has no data for a selected period [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:5-110](). It also manages the `BurnLoadingOverlay` and `FetchErrorOverlay` which are triggered when data is missing or loading fails [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:61-86]().

### AgentTabStrip
A horizontal scrollable view containing tab buttons that filter the entire dashboard by provider (e.g., Claude, Cursor, Codex, etc.).
*   **Visibility Logic**: Tabs are shown when cached providers are present or when the daily payload contains detected providers [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:125-132]().
*   **Data Binding**: Selection updates `store.selectedProvider`, triggering targeted data refreshes [mac/Sources/CodeBurnMenubar/AppStore.swift:51]().

### PeriodSegmentedControl
A custom segment control for switching the time window of the data (`today`, `sevenDays`, `thirtyDays`, `month`, `all`) [mac/Sources/CodeBurnMenubar/Views/PeriodSegmentedControl.swift:1-30]().

Sources: [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:5-134](), [mac/Sources/CodeBurnMenubar/AppStore.swift:48-75]()

---

## Visualization Sections

### HeatmapSection
This section implements an `InsightPillSwitcher` to toggle between different analytical visualization modes [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:39-48]().

| View Mode | Implementation | Description |
| :--- | :--- | :--- |
| **Trend** | `TrendInsight` | A multi-day bar chart showing daily spend or token usage [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:95]() |
| **Calendar** | `ContributionHeatmapInsight` | GitHub-style contribution heat map grid [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:96]() |
| **Forecast** | `ForecastInsight` | Projects future burn based on recent velocity [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:97]() |
| **Pulse** | `PulseInsight` | Efficiency KPIs like cache hit rate and token efficiency [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:98]() |
| **Stats** | `StatsInsight` | Summary statistical metrics [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:99]() |
| **Optimize** | `OptimizeInsight` | Waste metrics and cost-saving opportunities [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:100]() |
| **Plan** | `PlanInsight` / Provider specific | Live subscription quota and credit tracking [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:81-94]() |

### Visual Data Flow Diagram

```mermaid
graph LR
    subgraph "Input Data"
        D["DailyHistoryEntry"]
    end

    subgraph "Visual Logic"
        TS["computeTrendStats"]
        TB["buildTrendBars"]
    end

    subgraph "UI Entities"
        TC["TrendInsight"]
        CS["ContributionHeatmapInsight"]
    end

    D --> TB
    TB --> TS
    TS --> TC
    D --> CS
```
Sources: [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:39-103]()

---

## Breakdown Sections

### HeroSection
Renders primary KPI aggregates at the top of the popover view, presenting either cost formatted in currency or token totals based on `store.displayMetric` [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift:3-105](). It also surfaces threshold alerts like `isOverDailyBudget` [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift:56-67]() and local-model savings captions [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift:81-89]().

### FindingsSection
Renders optimization findings and actionable suggestions derived from the CLI analysis engine [mac/Sources/CodeBurnMenubar/Views/FindingsSection.swift:1-50]().

Sources: [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift:3-151](), [mac/Sources/CodeBurnMenubar/Views/FindingsSection.swift:1-100]()

---

## SettingsView and Theme State

### SettingsView
A system settings-style window hosting a split pane interface with a fixed-width sidebar for categories and provider panes, driving detail panes via `store.settingsTab` [mac/Sources/CodeBurnMenubar/Views/SettingsView.swift:8-98]().

### Theme State
`ThemeState` manages UI color accents and presets across views, binding directly with `AppStore.accentPreset` [mac/Sources/CodeBurnMenubar/AppStore.swift:77-79]().

Sources: [mac/Sources/CodeBurnMenubar/Views/SettingsView.swift:1-163](), [mac/Sources/CodeBurnMenubar/AppStore.swift:70-90]()

---

