<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 5 Panel System · fetched 2026-11-19 -->

# Panel System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/issue-4336-dashboard-cls-desktop.png](docs/images/issue-4336-dashboard-cls-desktop.png)
- [docs/images/issue-4336-dashboard-cls-mobile.png](docs/images/issue-4336-dashboard-cls-mobile.png)
- [e2e/country-deep-dive-visibility.spec.ts](e2e/country-deep-dive-visibility.spec.ts)
- [e2e/dashboard-cls.spec.ts](e2e/dashboard-cls.spec.ts)
- [e2e/mobile-map-native.spec.ts](e2e/mobile-map-native.spec.ts)
- [public/favico/android-chrome-96x96.png](public/favico/android-chrome-96x96.png)
- [src/app/panel-mount-deferral.ts](src/app/panel-mount-deferral.ts)
- [src/components/AirlineIntelPanel.ts](src/components/AirlineIntelPanel.ts)
- [src/components/CIIPanel.ts](src/components/CIIPanel.ts)
- [src/components/CascadePanel.ts](src/components/CascadePanel.ts)
- [src/components/ClimateAnomalyPanel.ts](src/components/ClimateAnomalyPanel.ts)
- [src/components/DisplacementPanel.ts](src/components/DisplacementPanel.ts)
- [src/components/ETFFlowsPanel.ts](src/components/ETFFlowsPanel.ts)
- [src/components/GdeltIntelPanel.ts](src/components/GdeltIntelPanel.ts)
- [src/components/GeoHubsPanel.ts](src/components/GeoHubsPanel.ts)
- [src/components/GivingPanel.ts](src/components/GivingPanel.ts)
- [src/components/GulfEconomiesPanel.ts](src/components/GulfEconomiesPanel.ts)
- [src/components/LiveNewsPanel.ts](src/components/LiveNewsPanel.ts)
- [src/components/LiveWebcamsPanel.ts](src/components/LiveWebcamsPanel.ts)
- [src/components/MacroSignalsPanel.ts](src/components/MacroSignalsPanel.ts)
- [src/components/McpDataPanel.ts](src/components/McpDataPanel.ts)
- [src/components/Panel.ts](src/components/Panel.ts)
- [src/components/PopulationExposurePanel.ts](src/components/PopulationExposurePanel.ts)
- [src/components/RegulationPanel.ts](src/components/RegulationPanel.ts)
- [src/components/SatelliteFiresPanel.ts](src/components/SatelliteFiresPanel.ts)
- [src/components/ServiceStatusPanel.ts](src/components/ServiceStatusPanel.ts)
- [src/components/StablecoinPanel.ts](src/components/StablecoinPanel.ts)
- [src/components/StrategicPosturePanel.ts](src/components/StrategicPosturePanel.ts)
- [src/components/TechEventsPanel.ts](src/components/TechEventsPanel.ts)
- [src/components/TechHubsPanel.ts](src/components/TechHubsPanel.ts)
- [src/components/UcdpEventsPanel.ts](src/components/UcdpEventsPanel.ts)
- [src/live-channels-window.ts](src/live-channels-window.ts)
- [src/services/cached-theater-posture.ts](src/services/cached-theater-posture.ts)
- [src/services/infrastructure-cascade.ts](src/services/infrastructure-cascade.ts)
- [src/services/military-surge.ts](src/services/military-surge.ts)
- [src/styles/happy-theme.css](src/styles/happy-theme.css)
- [src/styles/header.css](src/styles/header.css)
- [src/styles/panels.css](src/styles/panels.css)
- [src/utils/panel-grid.ts](src/utils/panel-grid.ts)
- [src/utils/panel-storage.ts](src/utils/panel-storage.ts)
- [src/utils/user-location.ts](src/utils/user-location.ts)
- [tests/app-destroy-lifecycle.test.mjs](tests/app-destroy-lifecycle.test.mjs)
- [tests/helpers/runtime-config-panel-harness.mjs](tests/helpers/runtime-config-panel-harness.mjs)
- [tests/panel-config-guardrails.test.mjs](tests/panel-config-guardrails.test.mjs)
- [tests/panel-mount-deferral.test.mts](tests/panel-mount-deferral.test.mts)
- [tests/panel-storage-cache.test.mts](tests/panel-storage-cache.test.mts)
- [tests/runtime-config-panel-visibility.test.mjs](tests/runtime-config-panel-visibility.test.mjs)
- [tests/spa-lifecycle-recovery.test.mts](tests/spa-lifecycle-recovery.test.mts)

</details>



The Panel System is a modular, grid-based UI framework for displaying 40+ specialized intelligence panels. Each panel is an independent component that manages its own data lifecycle, rendering, and user interactions while adhering to a unified layout and configuration system.

For detailed documentation on specific panel implementations, see:
- [News Panel & Clustering](#5.1) — News aggregation, Jaccard similarity clustering, and virtual scrolling.
- [Live News Panel & Streaming](#5.2) — YouTube/HLS video integration, eco mode, and channel management.
- [Strategic Posture Panel](#5.3) — Military theater analysis and AI-driven posture calculations.
- [Intelligence & Analysis Panels](#5.4) — Strategic risk, AI insights, and infrastructure cascade analysis.
- [Market & Economic Panels](#5.5) — Commodities, sector heatmaps, and ETF tracking.
- [Live Webcams Panel](#5.6) — Global camera feeds with staggered loading and intersection observers.

---

## Grid Layout & Management

The application uses a responsive CSS Grid container (`.panels-grid`) to organize panels. The layout is managed by the `PanelLayoutManager` class, which handles the instantiation, positioning, and reordering of panels based on the active `SITE_VARIANT` and user preferences.

### Layout Architecture

```mermaid
graph TD
    subgraph "Panel_Orchestration"
        PLM["PanelLayoutManager<br/>src/app/panel-layout.ts"]
        APP["App.ts"]
        CTX["AppContext"]
    end

    subgraph "Grid_Container"
        GRID["panels-grid<br/>(CSS Grid)"]
        P1["Panel: col-span-1"]
        P2["Panel: col-span-2 (Wide)"]
        P3["Panel: span-3 (Tall)"]
    end

    APP --> PLM
    PLM --> CTX
    PLM -->|"renderLayout()"| GRID
    GRID --> P1
    GRID --> P2
    GRID --> P3

    subgraph "Code_Entities"
        CLASS_PANEL["Panel Base Class<br/>src/components/Panel.ts"]
        CSS_PANELS["Panel Styles<br/>src/styles/panels.css"]
    end

    P1 -.-> CLASS_PANEL
    GRID -.-> CSS_PANELS
```
**Sources:** [src/styles/panels.css:1-40](), [src/utils/panel-grid.ts:1-30]()

### Panel Sizing & Spans
Panels support dynamic resizing through grid-row and grid-column spans. Users can drag resize handles to modify these spans, which are then persisted to `localStorage` via `panel-storage.ts` utilities.

| CSS Class | Grid Dimension | Logic | Persistence Key |
| :--- | :--- | :--- | :--- |
| `.span-[1-4]` | Rows | `deltaToRowSpan` | `worldmonitor-panel-spans` |
| `.col-span-[1-3]` | Columns | `deltaToColSpan` | `worldmonitor-panel-col-spans` |
| `.panel-wide`| Default 2 cols | `getDefaultColSpan` | N/A (Default) |

**Sources:** [src/components/Panel.ts:54-80](), [src/components/Panel.ts:82-101](), [src/utils/panel-storage.ts:1-25]()

---

## Panel Base Class & Lifecycle

All UI panels inherit from the `Panel` base class, which provides standardized methods for header rendering, loading states, error handling, and premium feature locking.

### Component Hierarchy

```mermaid
classDiagram
    class Panel {
        #element: HTMLElement
        #content: HTMLElement
        #header: HTMLElement
        +showLoading(message)
        +showError(message, retry)
        +setCount(count)
        +render()
    }
    class StrategicPosturePanel {
        -postures: TheaterPostureSummary[]
        +fetchAndRender()
    }
    class CIIPanel {
        -scores: CountryScore[]
        +rerenderRows()
    }
    class ETFFlowsPanel {
        -data: ETFFlowsResult
        +fetchData()
    }

    Panel <|-- StrategicPosturePanel
    Panel <|-- CIIPanel
    Panel <|-- ETFFlowsPanel
```
**Sources:** [src/components/Panel.ts:102-163](), [src/components/StrategicPosturePanel.ts:11-30](), [src/components/CIIPanel.ts:21-58](), [src/components/ETFFlowsPanel.ts:31-37]()

### Lifecycle & UI Helpers
- **`constructor(options: PanelOptions)`**: Initializes the DOM structure, setting up the `panel-header` with titles, info tooltips, and optional count badges. [src/components/Panel.ts:164-250]()
- **`showLoading(message)`**: Replaces panel content with a loading spinner and message. [src/components/Panel.ts:466-475]()
- **`showError(message, retry)`**: Displays an error state with an optional retry callback. [src/components/Panel.ts:477-495]()
- **`setCount(count)`**: Updates the numeric badge in the panel header, often used to show the number of active signals or news items. [src/components/Panel.ts:430-445]()
- **`freshnessBadgeEl`**: A specialized element that displays how recently the data was updated, managed via the `dataFreshness` service. [src/components/Panel.ts:109-111]()

---

## Interactive Features

### Country Intelligence
Clicking a country name in a panel (like `CIIPanel`) triggers navigation or details. The `CIIPanel` specifically supports "following" countries, which partitions the list to keep followed countries at the top.
**Sources:** [src/components/CIIPanel.ts:55-66](), [src/components/CIIPanel.ts:115-135]()

### Strategic Posture & Military Surge
The `StrategicPosturePanel` provides a radar-like visualization of military theater activity. It integrates server-side aircraft data with client-side AIS vessel augmentation to calculate theater posture levels.
**Sources:** [src/components/StrategicPosturePanel.ts:55-86](), [src/components/StrategicPosturePanel.ts:166-185](), [src/services/military-surge.ts:111-151]()

### Economic & Market Visualization
Specialized panels like `ETFFlowsPanel` and `MacroSignalsPanel` use custom SVG visualizations (sparklines, donut gauges) to represent complex financial data streams.
- **`MacroSignalsPanel`**: Renders donut gauges for "Fear & Greed" indices and sparklines for technical trends. [src/components/MacroSignalsPanel.ts:81-109]()
- **`ETFFlowsPanel`**: Displays net direction (inflow/outflow) for major ETFs with color-coded sentiment. [src/components/ETFFlowsPanel.ts:93-105]()

### Data Freshness & Transparency
Panels utilize the `dataFreshness` service to provide transparency on data age. The `Panel` base class includes a `FRESHNESS_BADGE_REFRESH_MS` timer to periodically update the UI indicators of data staleness.
**Sources:** [src/components/Panel.ts:52-53](), [src/services/data-freshness.ts:1-20]()

---

