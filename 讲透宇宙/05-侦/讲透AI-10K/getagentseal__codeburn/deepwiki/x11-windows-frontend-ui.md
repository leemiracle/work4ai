<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · extra page Windows Frontend UI · fetched 2026-11-19 -->

# Windows Frontend UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [windows/src-tauri/capabilities/default.json](windows/src-tauri/capabilities/default.json)
- [windows/src-tauri/src/cli.rs](windows/src-tauri/src/cli.rs)
- [windows/src-tauri/src/usage_guard.rs](windows/src-tauri/src/usage_guard.rs)
- [windows/src/App.tsx](windows/src/App.tsx)
- [windows/src/components/AgentTabStrip.tsx](windows/src/components/AgentTabStrip.tsx)
- [windows/src/components/CalendarInsight.tsx](windows/src/components/CalendarInsight.tsx)
- [windows/src/components/DropMenu.tsx](windows/src/components/DropMenu.tsx)
- [windows/src/components/EmptyProviderState.tsx](windows/src/components/EmptyProviderState.tsx)
- [windows/src/components/FetchErrorOverlay.tsx](windows/src/components/FetchErrorOverlay.tsx)
- [windows/src/components/FooterBar.tsx](windows/src/components/FooterBar.tsx)
- [windows/src/components/Header.tsx](windows/src/components/Header.tsx)
- [windows/src/components/HeroSection.tsx](windows/src/components/HeroSection.tsx)
- [windows/src/components/Icons.tsx](windows/src/components/Icons.tsx)
- [windows/src/components/InsightPills.tsx](windows/src/components/InsightPills.tsx)
- [windows/src/components/NoDataState.tsx](windows/src/components/NoDataState.tsx)
- [windows/src/components/OptimizeInsight.tsx](windows/src/components/OptimizeInsight.tsx)
- [windows/src/components/PeriodTabs.tsx](windows/src/components/PeriodTabs.tsx)
- [windows/src/components/PulseInsight.tsx](windows/src/components/PulseInsight.tsx)
- [windows/src/components/QuotaPopover.tsx](windows/src/components/QuotaPopover.tsx)
- [windows/src/components/QuotaWarningRow.tsx](windows/src/components/QuotaWarningRow.tsx)
- [windows/src/components/ScopeControl.tsx](windows/src/components/ScopeControl.tsx)
- [windows/src/components/TrendInsight.tsx](windows/src/components/TrendInsight.tsx)
- [windows/src/lib/accent.ts](windows/src/lib/accent.ts)
- [windows/src/lib/appSettings.ts](windows/src/lib/appSettings.ts)
- [windows/src/lib/cache.ts](windows/src/lib/cache.ts)
- [windows/src/lib/currency.ts](windows/src/lib/currency.ts)
- [windows/src/lib/payload.ts](windows/src/lib/payload.ts)
- [windows/src/lib/platform.ts](windows/src/lib/platform.ts)
- [windows/src/lib/settings.ts](windows/src/lib/settings.ts)
- [windows/src/lib/watched.ts](windows/src/lib/watched.ts)
- [windows/src/main.tsx](windows/src/main.tsx)
- [windows/src/styles.css](windows/src/styles.css)

</details>



## Purpose and Scope

This document details the architecture, component hierarchy, state management, and styling of the CodeBurn Windows frontend UI, built with React, TypeScript, and Tailwind/CSS design tokens running inside a Tauri webview container (`windows/src/App.tsx`). It covers the tray popover application shell, payload caching strategies, provider filter tabs, summary hero metrics, modular insight components (trend charts, pulse stats, calendar views), and how the frontend interacts with the Tauri backend bridge and filesystem change guards.

---

## 1. Main Application Shell (`App.tsx`) and Data Hydration

The root component `App` (`[windows/src/App.tsx:108-130]()`) manages the primary window state for the Tauri application, including period selection, calendar day filters (`days`), scopes (`local` vs `combined`), and active provider filters. 

Data fetching relies on a stale-while-revalidate pattern governed by `PayloadCache` (`[windows/src/lib/cache.ts:31-67]`). The cache keys are formed by combining selection parameters into a stable string via `selectionKey` (`[windows/src/lib/cache.ts:18-20]()`):

```ts
export type Selection = {
  period: Period
  provider: string
  days: string[]
  scope: Scope
  claudeConfigSourceId: string | null
}
```

```mermaid
graph TD
    subgraph "UI Layer"
        A["App.tsx"] -->|Reads/Writes| B["PayloadCache"]
        A -->|Selects Period/Scope| C["PeriodTabs.tsx & ScopeControl.tsx"]
    end
    subgraph "Cache Layer"
        B -->|Computes Key| D["selectionKey(s: Selection)"]
        B -->|Tracks Flight Status| E["isInFlight() & markInFlight()"]
    end
    subgraph "Bridge Layer"
        A -->|Invokes Command| F["cli.rs / Tauri IPC"]
    end
    
    Sources: windows/src/App.tsx, windows/src/lib/cache.ts, windows/src-tauri/src/cli.rs
```

Sources: `windows/src/App.tsx`, `windows/src/lib/cache.ts`, `windows/src-tauri/src/cli.rs`

### Stuck-Load Recovery & Background Polling
To protect against hanging CLI sub-processes or threadlocks, `App.tsx` implements a doubling backoff recovery sequence (`RECOVERY_FIRST_MS = 8000`, `RECOVERY_MAX_MS = 60000`) and a flight watchdog (`FLIGHT_WATCHDOG_MS = 120000`) that clears stale in-flight marks if a child process stops responding.

---

## 2. Agent Tab Strip and Provider Filtering

The component `AgentTabStrip` (`[windows/src/components/AgentTabStrip.tsx:125-175]`) renders horizontal filter chips allowing users to slice usage statistics by AI provider (`claude`, `cursor`, `codex`, `copilot`, `gemini`, etc.) or view aggregate totals via `ALL_PROVIDER` (`[windows/src/components/AgentTabStrip.tsx:14]`).

### Provider Tab Resolution
The function `providerTabs` (`[windows/src/components/AgentTabStrip.tsx:82-106]`) inspects `payload.current.providerDetails`. If active providers with usage are present, it sorts them by cost descending. Otherwise, it falls back to a predefined set of known tools (`KNOWN_TOOLS`) to ensure first-run users see watched targets even with empty corpora.

```mermaid
graph TD
    subgraph "Provider Tab Routing"
        PT["providerTabs(payload)"] -->|Has providerDetails| ACT["Filter Active Providers & Sort by Cost"]
        PT -->|Empty Details| LEG["Fallback to KNOWN_TOOLS & Legacy payload.current.providers"]
        ACT --> OUT["Return ProviderTab[] Array"]
        LEG --> OUT
    end
    
    Sources: windows/src/components/AgentTabStrip.tsx
```

Sources: `windows/src/components/AgentTabStrip.tsx`

---

## 3. Hero Summary and Quota Integration

The `HeroSection` component (`[windows/src/components/HeroSection.tsx:23-106]`) displays primary financial or token metrics for the selected window. 

- **Headline Rendering**: Depending on the user's display preference (`metric`), it renders monetary figures formatted via `formatCurrency` (`[windows/src/lib/currency.ts]`) or token totals via `formatTokens`.
- **Combined Scope Support**: When `combinedScope` is active, it reads `payload.combined` (`[windows/src/lib/payload.ts:67-78]`) and renders a `DeviceBreakdown` sub-component displaying per-device cost, token counts, and reachability errors.
- **Budget Alerts**: Evaluates whether `measured >= dailyBudget` for today's period, rendering warning indicators if spend exceeds the user-configured daily cap.

```mermaid
graph TD
    subgraph "Hero Computation"
        HS["HeroSection.tsx"] -->|Check Metric Type| MT{"metric === tokens?"}
        MT -->|Yes| TKM["Sum inputTokens + outputTokens"]
        MT -->|No| CSM["Read payload.current.cost"]
        HS -->|Evaluate Combined| CBM["combinedScope ? payload.combined : local"]
        HS -->|Evaluate Budget| BDG["dailyBudget !== null && measured >= dailyBudget"]
    end
    
    Sources: windows/src/components/HeroSection.tsx, windows/src/lib/payload.ts
```

Sources: `windows/src/components/HeroSection.tsx`, `windows/src/lib/payload.ts`

---

## 4. Insight Panels and Component Pipeline

The frontend supports modular insight views managed by `InsightPills` (`[windows/src/components/InsightPills.tsx]`), allowing users to toggle between trends, calendar heatmaps, forecasting, and pulse metrics.

### Trend Insights (`TrendInsight.tsx`)
`TrendInsight` (`[windows/src/components/TrendInsight.tsx:73-171]`) computes sparkline bar widths over historical daily entries. It calculates period deltas against prior windows:
- `trendDayCount` (`[windows/src/components/TrendInsight.tsx:13-23]`) adjusts span depth depending on the selected period (`today`, `week`, `30days`, `month`, `all`).
- Hover states render interactive tooltips (`bar-tooltip`) breaking down top models by input/output token usage per day.

### Pulse Insights (`PulseInsight.tsx`)
`PulseInsight` (`[windows/src/components/PulseInsight.tsx:11-36]`) highlights operational efficiency metrics:
- **Cache Hit Rate**: Percentage of cached prompt tokens.
- **One-Shot Rate**: Frequency of tasks completed without iterative correction turns.
- **Cost Per Session**: Average expenditure per conversational session.
- **Cost-Per-Edit (`CostPerEdit`)**: Computes per-edit costs across the cheapest and dearest models active in the period, providing actionable model-routing insight (`[windows/src/components/PulseInsight.tsx:41-65]`).

```mermaid
graph TD
    subgraph "Insights Architecture"
        IP["InsightPills.tsx"] -->|Select Mode| TR["TrendInsight.tsx"]
        IP -->|Select Mode| PL["PulseInsight.tsx"]
        IP -->|Select Mode| CL["CalendarInsight.tsx"]
        IP -->|Select Mode| OP["OptimizeInsight.tsx"]
        TR -->|Builds Bars| BE["buildBars(days, dayCount)"]
        PL -->|Ranks Models| CPE["CostPerEdit() modelEfficiency"]
    end
    
    Sources: windows/src/components/TrendInsight.tsx, windows/src/components/PulseInsight.tsx
```

Sources: `windows/src/components/TrendInsight.tsx`, `windows/src/components/PulseInsight.tsx`

---

## 5. Design Tokens, Theming, and Styling

The styling engine relies on CSS custom properties defined in `windows/src/styles.css` (`[windows/src/styles.css:1-81]`), mirroring macOS SF Symbol styling guidelines and native Windows Fluent design tokens (`Segoe UI Variable Text`, `Cascadia Mono`).

### Theme Variables and Accents
Themes support automatic system detection, forced light mode, or dark mode (`[windows/src/styles.css:83-167]`). Brand colors use the CodeBurn terracotta accent (`--brand-accent: #C9521D`), while status severity tiers (`--sev-normal`, `--sev-warning`, `--sev-critical`, `--sev-danger`) govern quota progress indicators.

Preferences are synchronized through `AppSettings` (`[windows/src/lib/appSettings.ts:95-105]`), persisting options such as `menubarPeriod`, `menubarScope`, `usageRefreshSeconds`, and preferred console terminal (`TerminalId`).

```mermaid
graph TD
    subgraph "Theme & Settings Architecture"
        ST["styles.css"] -->|Defines CSS Variables| CSS["--brand-accent, --surface, --sev-warning"]
        AS["appSettings.ts"] -->|Parses Raw Config| PRS["parseSettings(raw)"]
        AS -->|Publishes Changes| PUB["subscribeSettings()"]
        PUB -->|Applies Theme| THM["applyTheme() / applyAccent()"]
    end
    
    Sources: windows/src/styles.css, windows/src/lib/appSettings.ts
```

Sources: `windows/src/styles.css`, `windows/src/lib/appSettings.ts`

---

## 6. Tauri Backend Communication and Change Guard

The frontend communicates with the Tauri backend via `@tauri-apps/api/core` (`invoke`) and `@tauri-apps/api/event` (`listen`). The Rust backend coordinates CLI invocation limits, payload serialization, and filesystem monitoring.

### CLI Watchdog & Change Guard (`cli.rs`, `usage_guard.rs`)
- **`cli.rs`**: Implements silent-child reapers, byte limits (`MAX_PAYLOAD_BYTES`), and version compatibility checks (`MIN_CLI_VERSION = (0, 9, 9)`) (`[windows/src-tauri/src/cli.rs:17-95]`).
- **`usage_guard.rs`**: Tracks modification timestamps (`snapshot_of`) on provider roots to determine if conversational logs have changed since the last successful parse, avoiding redundant CLI executions on background ticks (`[windows/src-tauri/src/usage_guard.rs:23-90]`).

```mermaid
graph TD
    subgraph "Backend Bridge Pipeline"
        FE["App.tsx / Tauri IPC"] -->|Invoke Command| RS["cli.rs CodeburnCli"]
        RS -->|Checks Version & Spawns| SP["Tokio Command Process"]
        UG["usage_guard.rs"] -->|Inspects File Mtimes| FS["Provider Roots (~/.claude, etc.)"]
        UG -->|Unchanged?| SKP["Skip Spawns / Save CPU"]
        UG -->|Modified?| RUN["Trigger Full CLI Parse"]
    end
    
    Sources: windows/src-tauri/src/cli.rs, windows/src-tauri/src/usage_guard.rs
```

Sources: `windows/src-tauri/src/cli.rs`, `windows/src-tauri/src/usage_guard.rs`

---

