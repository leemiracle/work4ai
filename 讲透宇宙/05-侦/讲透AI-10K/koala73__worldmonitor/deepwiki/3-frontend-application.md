<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 3 Frontend Application · fetched 2026-11-19 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pro-test/src/debugbear-rum.ts](pro-test/src/debugbear-rum.ts)
- [public/textures/earth-blue-marble.jpg](public/textures/earth-blue-marble.jpg)
- [src/App.ts](src/App.ts)
- [src/app/event-handlers.ts](src/app/event-handlers.ts)
- [src/app/panel-layout.ts](src/app/panel-layout.ts)
- [src/app/search-manager.ts](src/app/search-manager.ts)
- [src/bootstrap/debugbear-rum.ts](src/bootstrap/debugbear-rum.ts)
- [src/bootstrap/sentry-defer.ts](src/bootstrap/sentry-defer.ts)
- [src/bootstrap/sentry-init.ts](src/bootstrap/sentry-init.ts)
- [src/components/DeckGLMap.ts](src/components/DeckGLMap.ts)
- [src/components/GlobeMap.ts](src/components/GlobeMap.ts)
- [src/components/Map.ts](src/components/Map.ts)
- [src/components/MapContainer.ts](src/components/MapContainer.ts)
- [src/components/MapPopup.ts](src/components/MapPopup.ts)
- [src/components/SearchModal.ts](src/components/SearchModal.ts)
- [src/components/UnifiedSettings.ts](src/components/UnifiedSettings.ts)
- [src/components/index.ts](src/components/index.ts)
- [src/config/commands.ts](src/config/commands.ts)
- [src/config/panels.ts](src/config/panels.ts)
- [src/config/variants/base.ts](src/config/variants/base.ts)
- [src/locales/ar.json](src/locales/ar.json)
- [src/locales/de.json](src/locales/de.json)
- [src/locales/en.json](src/locales/en.json)
- [src/locales/es.json](src/locales/es.json)
- [src/locales/fr.json](src/locales/fr.json)
- [src/locales/it.json](src/locales/it.json)
- [src/locales/nl.json](src/locales/nl.json)
- [src/locales/pl.json](src/locales/pl.json)
- [src/locales/pt.json](src/locales/pt.json)
- [src/locales/ru.json](src/locales/ru.json)
- [src/locales/sv.json](src/locales/sv.json)
- [src/locales/zh.json](src/locales/zh.json)
- [src/main.ts](src/main.ts)
- [src/services/globe-render-settings.ts](src/services/globe-render-settings.ts)
- [src/services/index.ts](src/services/index.ts)
- [src/styles/main.css](src/styles/main.css)
- [src/types/index.ts](src/types/index.ts)
- [tests/csp-filter.test.mjs](tests/csp-filter.test.mjs)
- [tests/debugbear-rum.test.mts](tests/debugbear-rum.test.mts)
- [tests/search-mobile-first-paint.test.mts](tests/search-mobile-first-paint.test.mts)
- [tests/search-open-state-machine.test.mjs](tests/search-open-state-machine.test.mjs)
- [tests/sentry-beforesend.test.mjs](tests/sentry-beforesend.test.mjs)
- [tests/sentry-defer-replay.test.mts](tests/sentry-defer-replay.test.mts)

</details>



## Purpose and Scope

This page documents the **client-side TypeScript application** that runs in both web browsers and as a Tauri desktop application. It covers the overall application structure, component hierarchy, state management patterns, and the TypeScript type system that enforces data contracts throughout the codebase.

For information about the application's initialization sequence and manager orchestration, see [Application Orchestration & Lifecycle](#2.1). For details on the multi-variant build system, see [Multi-Variant System](#2.2). For component lifecycle patterns, see [Component Architecture & Base Classes](#3.1).

---

## Application Architecture Overview

The frontend implements a **manager-orchestrator pattern** where a central `App` class delegates specialized responsibilities to manager modules, which in turn coordinate panels, the map, and UI components. All components receive a shared `AppContext` object containing application state.

### Core Application Components

```mermaid
graph TB
    App["App<br/>(src/App.ts)"]
    AppContext["AppContext<br/>(app-context.ts)"]
    
    subgraph ManagerLayer ["Manager Layer"]
        PanelLayout["PanelLayoutManager"]
        DataLoader["DataLoaderManager"]
        EventHandler["EventHandlerManager"]
        RefreshScheduler["RefreshScheduler"]
        SearchManager["SearchManager"]
        CountryIntel["CountryIntelManager"]
    end
    
    subgraph RenderingLayer ["Rendering Layer"]
        MapContainer["MapContainer"]
        DeckGLMap["DeckGLMap"]
        SVGMap["MapComponent"]
        GlobeMap["GlobeMap"]
    end
    
    subgraph PanelComponents ["Panel Components"]
        NewsPanel["NewsPanel"]
        LiveNews["LiveNewsPanel"]
        Markets["MarketPanel"]
        Posture["StrategicPosturePanel"]
        CII["CIIPanel"]
        OtherPanels["40+ Other Panels"]
    end
    
    subgraph UIComponents ["UI Components"]
        Settings["UnifiedSettings"]
        Search["SearchModal"]
        Signals["SignalModal"]
    end
    
    App --> AppContext
    App --> PanelLayout
    App --> DataLoader
    App --> EventHandler
    App --> RefreshScheduler
    App --> SearchManager
    App --> CountryIntel
    
    PanelLayout --> MapContainer
    PanelLayout --> NewsPanel
    PanelLayout --> LiveNews
    PanelLayout --> Markets
    PanelLayout --> Posture
    PanelLayout --> CII
    PanelLayout --> OtherPanels
    
    MapContainer --> DeckGLMap
    MapContainer --> SVGMap
    MapContainer --> GlobeMap
    
    EventHandler --> Settings
    EventHandler --> Search
    EventHandler --> Signals
    
    AppContext -. "injected into" .-> PanelLayout
    AppContext -. "injected into" .-> DataLoader
    AppContext -. "injected into" .-> EventHandler
    AppContext -. "injected into" .-> MapContainer
```

**Sources:** [src/App.ts:98-107](), [src/main.ts:11-13](), [src/app/panel-layout.ts:68-72]()

---

## TypeScript Application Structure

### App Class Orchestrator

The `App` class serves as the **root orchestrator**, responsible for instantiating manager modules, coordinating initialization phases, and managing application lifecycle [src/App.ts:140-300](). It handles variant-specific configurations, such as the `happy` theme variant [src/App.ts:10-18](), and manages the transition between web and desktop runtimes [src/App.ts:77-79]().

### AppContext State Container

`AppContext` is a **centralized state container** passed to managers and components. It maintains global state, including panel configurations, map layers, and intelligence data [src/App.ts:1-9]().

### Manager Specialization Pattern

Each manager module implements an initialization and destruction sequence:
- **PanelLayoutManager**: Handles the rendering of the grid, panel lifecycle, and premium gating [src/app/panel-layout.ts:90-137]().
- **DataLoaderManager**: Orchestrates data ingestion, parallel fetching, and hydration from `bootstrap` data [src/App.ts:87-94]().
- **EventHandlerManager**: Manages UI interactions, lazy-loading the `UnifiedSettings` component, and handling global keyboard commands [src/app/event-handlers.ts:125-184]().

**Sources:** [src/App.ts:102-108](), [src/app/panel-layout.ts:1-73](), [src/app/event-handlers.ts:204-210]()

---

## Component Hierarchy

### Panel Component Tree

All panels extend a base `Panel` class that provides common functionality like lifecycle management, loading states, and resize detection.

```mermaid
graph TB
    PanelBase["Panel Base Class<br/>(src/components/Panel.ts)"]
    
    NewsPanel["NewsPanel<br/>(src/components/NewsPanel.ts)"]
    LiveNews["LiveNewsPanel<br/>(src/components/LiveNewsPanel.ts)"]
    CII["CIIPanel<br/>(src/components/CIIPanel.ts)"]
    Risk["StrategicRiskPanel<br/>(src/components/StrategicRiskPanel.ts)"]
    Webcams["LiveWebcamsPanel<br/>(src/components/LiveWebcamsPanel.ts)"]
    
    PanelBase --> NewsPanel
    PanelBase --> LiveNews
    PanelBase --> CII
    PanelBase --> Risk
    PanelBase --> Webcams
```

**Base Panel Features**:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Loading State** | `showLoading()` | Display skeleton loader during data fetch |
| **Error Handling** | `showError()` | Render error UI in panel header |
| **Persistence** | `loadPanelSpans()` | Restore row/col spans from storage [src/app/panel-layout.ts:71]() |
| **Premium Gating** | `premium: 'locked'` | Gate features behind subscription [src/config/panels.ts:57-63]() |

**Sources:** [src/app/panel-layout.ts:90-137](), [src/config/panels.ts:24-101]()

### Specialized Panels

- **LiveNewsPanel**: Manages a grid of YouTube and HLS streams. It includes an "Eco Mode" via `IDLE_PAUSE_MS` to save bandwidth when the user is inactive [src/app/event-handlers.ts:38-42]().
- **CIIPanel**: Displays the Country Instability Index, calculating scores and contribution metrics [src/types/index.ts:236-250]().
- **StrategicRiskPanel**: Aggregates military, economic, and disaster convergence signals [src/config/panels.ts:34-41]().
- **LiveWebcamsPanel**: Provides region-filtered views for verified live feeds [src/config/panels.ts:27-28]().

**Sources:** [src/config/panels.ts:24-101](), [src/types/index.ts:236-250]()

---

## State Management Pattern

### Global Search & Commands

The `SearchManager` handles application-wide navigation and feature discovery.

- **Fuzzy Matching**: Uses keywords to filter actions and intelligence data [src/App.ts:85-86]().
- **Command Palette**: Triggered by global event handlers to open search overlays [src/app/event-handlers.ts:187-190]().

### Data Distribution

The application uses a push-based data distribution model. The `DataLoaderManager` fetches data and pushes it to specific panel instances. Panels like `StrategicPosturePanel` receive updates from the military surge service to recalculate posture levels [src/App.ts:51-64]().

**Sources:** [src/App.ts:102-106](), [src/app/event-handlers.ts:187-202]()

---

## Theming and Styling

The application uses a centralized CSS architecture with CSS Variables for theme switching.
- **Theme Colors**: Defined in `:root` and overridden by `[data-theme="light"]` [src/styles/main.css:8-204]().
- **Semantic Colors**: Mapped to threat levels (e.g., `--threat-critical`) and DEFCON levels [src/styles/main.css:82-119]().
- **Transitions**: Smooth 200ms animation for theme switches [src/styles/main.css:242-249]().
- **Variants**: Build-time variants (e.g., `happy` theme) inject specific stylesheets [src/main.ts:14-18]().

**Sources:** [src/styles/main.css:1-249](), [src/main.ts:1-38]()

---

## Sources
- [src/App.ts:1-300]()
- [src/main.ts:1-180]()
- [src/app/panel-layout.ts:1-160]()
- [src/app/event-handlers.ts:1-210]()
- [src/styles/main.css:1-250]()
- [src/config/panels.ts:1-110]()
- [src/types/index.ts:1-280]()

---

