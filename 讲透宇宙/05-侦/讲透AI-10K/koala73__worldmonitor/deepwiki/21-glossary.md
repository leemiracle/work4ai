<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 21 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [api/bootstrap-auth.test.mjs](api/bootstrap-auth.test.mjs)
- [api/bootstrap.js](api/bootstrap.js)
- [api/health.js](api/health.js)
- [api/mcp/registry/cache-tools.ts](api/mcp/registry/cache-tools.ts)
- [api/seed-health.js](api/seed-health.js)
- [deploy/nginx/brotli-api-proxy.conf](deploy/nginx/brotli-api-proxy.conf)
- [docs/api/ForecastService.openapi.json](docs/api/ForecastService.openapi.json)
- [docs/api/ForecastService.openapi.yaml](docs/api/ForecastService.openapi.yaml)
- [docs/api/worldmonitor.openapi.yaml](docs/api/worldmonitor.openapi.yaml)
- [docs/methodology/country-resilience-index.mdx](docs/methodology/country-resilience-index.mdx)
- [docs/methodology/indicator-sources.yaml](docs/methodology/indicator-sources.yaml)
- [docs/panels/forecast.mdx](docs/panels/forecast.mdx)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [proto/worldmonitor/forecast/v1/forecast.proto](proto/worldmonitor/forecast/v1/forecast.proto)
- [proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto](proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto)
- [proto/worldmonitor/forecast/v1/get_simulation_outcome.proto](proto/worldmonitor/forecast/v1/get_simulation_outcome.proto)
- [public/textures/earth-blue-marble.jpg](public/textures/earth-blue-marble.jpg)
- [scripts/ais-relay.cjs](scripts/ais-relay.cjs)
- [scripts/compare-resilience-current-vs-proposed.mjs](scripts/compare-resilience-current-vs-proposed.mjs)
- [scripts/seed-forecasts.mjs](scripts/seed-forecasts.mjs)
- [scripts/seed-forecasts.types.d.ts](scripts/seed-forecasts.types.d.ts)
- [scripts/seed-resilience-static.mjs](scripts/seed-resilience-static.mjs)
- [scripts/shared/wgi-indicator-keys.json](scripts/shared/wgi-indicator-keys.json)
- [server/_shared/cache-keys.ts](server/_shared/cache-keys.ts)
- [server/worldmonitor/forecast/v1/get-simulation-outcome.ts](server/worldmonitor/forecast/v1/get-simulation-outcome.ts)
- [server/worldmonitor/resilience/v1/_dimension-scorers.ts](server/worldmonitor/resilience/v1/_dimension-scorers.ts)
- [server/worldmonitor/resilience/v1/_indicator-registry.ts](server/worldmonitor/resilience/v1/_indicator-registry.ts)
- [settings.html](settings.html)
- [shared/wgi-indicator-keys.json](shared/wgi-indicator-keys.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/sidecar/local-api-server.mjs](src-tauri/sidecar/local-api-server.mjs)
- [src-tauri/sidecar/local-api-server.test.mjs](src-tauri/sidecar/local-api-server.test.mjs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/App.ts](src/App.ts)
- [src/app/data-loader.ts](src/app/data-loader.ts)
- [src/app/event-handlers.ts](src/app/event-handlers.ts)
- [src/app/panel-layout.ts](src/app/panel-layout.ts)
- [src/app/search-manager.ts](src/app/search-manager.ts)
- [src/components/DeckGLMap.ts](src/components/DeckGLMap.ts)
- [src/components/ForecastPanel.ts](src/components/ForecastPanel.ts)
- [src/components/GlobeMap.ts](src/components/GlobeMap.ts)
- [src/components/Map.ts](src/components/Map.ts)
- [src/components/MapContainer.ts](src/components/MapContainer.ts)
- [src/components/MapPopup.ts](src/components/MapPopup.ts)
- [src/components/RuntimeConfigPanel.ts](src/components/RuntimeConfigPanel.ts)
- [src/components/SearchModal.ts](src/components/SearchModal.ts)
- [src/components/UnifiedSettings.ts](src/components/UnifiedSettings.ts)
- [src/components/forecast-case-files.ts](src/components/forecast-case-files.ts)
- [src/components/index.ts](src/components/index.ts)
- [src/config/commands.ts](src/config/commands.ts)
- [src/config/panels.ts](src/config/panels.ts)
- [src/config/variants/base.ts](src/config/variants/base.ts)
- [src/generated/client/worldmonitor/forecast/v1/service_client.ts](src/generated/client/worldmonitor/forecast/v1/service_client.ts)
- [src/generated/server/worldmonitor/forecast/v1/service_server.ts](src/generated/server/worldmonitor/forecast/v1/service_server.ts)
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
- [src/services/bootstrap.ts](src/services/bootstrap.ts)
- [src/services/cyber/index.ts](src/services/cyber/index.ts)
- [src/services/forecast.ts](src/services/forecast.ts)
- [src/services/globe-render-settings.ts](src/services/globe-render-settings.ts)
- [src/services/index.ts](src/services/index.ts)
- [src/services/runtime-config.ts](src/services/runtime-config.ts)
- [src/services/runtime.ts](src/services/runtime.ts)
- [src/settings-main.ts](src/settings-main.ts)
- [src/styles/main.css](src/styles/main.css)
- [src/styles/settings-window.css](src/styles/settings-window.css)
- [src/types/index.ts](src/types/index.ts)
- [tests/bootstrap.test.mjs](tests/bootstrap.test.mjs)
- [tests/docker-sidecar-auth-config.test.mjs](tests/docker-sidecar-auth-config.test.mjs)
- [tests/embed-public-data-auth.test.mts](tests/embed-public-data-auth.test.mts)
- [tests/forecast-detectors.test.mjs](tests/forecast-detectors.test.mjs)
- [tests/forecast-get-forecasts.test.mts](tests/forecast-get-forecasts.test.mts)
- [tests/forecast-get-simulation-outcome.test.mts](tests/forecast-get-simulation-outcome.test.mts)
- [tests/forecast-health-registration.test.mjs](tests/forecast-health-registration.test.mjs)
- [tests/forecast-integrity-provenance.test.mjs](tests/forecast-integrity-provenance.test.mjs)
- [tests/forecast-trace-export.test.mjs](tests/forecast-trace-export.test.mjs)
- [tests/helpers/resilience-fixtures.mts](tests/helpers/resilience-fixtures.mts)
- [tests/helpers/resilience-release-fixtures.mts](tests/helpers/resilience-release-fixtures.mts)
- [tests/helpers/resilience-scorer-doc-parity-specs.mts](tests/helpers/resilience-scorer-doc-parity-specs.mts)
- [tests/mcp-bootstrap-parity.test.mjs](tests/mcp-bootstrap-parity.test.mjs)
- [tests/resilience-confidence-averaging.test.mts](tests/resilience-confidence-averaging.test.mts)
- [tests/resilience-dimension-monotonicity.test.mts](tests/resilience-dimension-monotonicity.test.mts)
- [tests/resilience-dimension-scorers.test.mts](tests/resilience-dimension-scorers.test.mts)
- [tests/resilience-doc-parity.test.mts](tests/resilience-doc-parity.test.mts)
- [tests/resilience-indicator-extraction-plan.test.mjs](tests/resilience-indicator-extraction-plan.test.mjs)
- [tests/resilience-indicator-registry.test.mts](tests/resilience-indicator-registry.test.mts)
- [tests/resilience-release-gate.test.mts](tests/resilience-release-gate.test.mts)
- [tests/resilience-retired-dimensions-parity.test.mts](tests/resilience-retired-dimensions-parity.test.mts)
- [tests/resilience-scorers.test.mts](tests/resilience-scorers.test.mts)
- [tests/resilience-static-seed.test.mjs](tests/resilience-static-seed.test.mjs)
- [tests/search-mobile-first-paint.test.mts](tests/search-mobile-first-paint.test.mts)
- [tests/simulation-outcome-by-run-write.test.mjs](tests/simulation-outcome-by-run-write.test.mjs)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used within the World Monitor project. It serves as a technical reference for onboarding engineers to understand the internal nomenclature and its implementation in the code.

## System Architecture Terms

### Variant
A specific build-time configuration of the application (e.g., `full`, `tech`, `finance`, `commodity`, `happy`, `energy`). Variants control which panels are enabled by default, which map layers are visible, and the primary data sources.
*   **Implementation**: Controlled via `SITE_VARIANT` in `src/config/index.ts` [src/App.ts:10-10]() and `VITE_VARIANT` environment variable in the build scripts [package.json:34-38]().
*   **Code Pointer**: `getEffectivePanelConfig` [src/App.ts:13-13]() and `sanitizeLayersForVariant` [src/App.ts:19-19]().

### Manager Layer
A set of singleton classes orchestrated by the `App` class that handle specific domains of application logic.
*   **PanelLayoutManager**: Manages the grid, drag-and-drop, and visibility of dashboard panels [src/app/panel-layout.ts:104-104]().
*   **DataLoaderManager**: Orchestrates parallel fetching of data from edge functions and relays [src/app/data-loader.ts:105-105]().
*   **RefreshScheduler**: Handles periodic background updates based on viewport visibility [src/app/refresh-scheduler.ts:103-103]().
*   **CountryIntelManager**: Aggregates per-country data for briefings and the instability index [src/app/country-intel.ts:98-98]().
*   **SearchManager**: Manages the global search index and command palette [src/app/search-manager.ts:102-102]().
*   **EventHandlerManager**: Centralizes global event listeners for the application lifecycle [src/app/event-handlers.ts:106-106]().

### Relay Server
A Node.js process (typically hosted on Railway) that acts as a stateful proxy for real-time streams like AIS (maritime) and OREF (sirens), providing HTTP snapshots to the client to reduce WebSocket overhead.
*   **Implementation**: `scripts/ais-relay.cjs` [scripts/ais-relay.cjs:1-16]().

### Sidecar (Desktop)
A local Node.js server bundled with the Tauri desktop application. It provides local API endpoints, handles secrets from the OS keychain, and provides a bridge to native capabilities.
*   **Implementation**: `local-api-server.mjs` [src-tauri/sidecar/local-api-server.mjs:1-10]().

Sources: [src/App.ts](), [src/app/panel-layout.ts](), [scripts/ais-relay.cjs](), [package.json](), [src-tauri/sidecar/local-api-server.mjs]()

---

## Domain Concepts

### CII (Country Instability Index)
A composite risk score calculated for countries based on 12 categories of signals including unrest, military activity, outages, and conflict events.
*   **Implementation**: Managed via `CountryIntelManager` [src/app/country-intel.ts:98-98]() and fed by data ingestion services [src/app/data-loader.ts:86-86]().
*   **UI Component**: `CIIPanel` [src/app/panel-layout.ts:152-152]() and `countryBrief` locale strings [src/locales/en.json:78-78]().

### CRI (Country Resilience Index)
A 6-domain, 20-dimension scoring model that measures a nation's ability to withstand shocks, distinct from the active-threat focus of the CII.
*   **Implementation**: Logic in `_dimension-scorers.ts` [server/worldmonitor/resilience/v1/_dimension-scorers.ts:1-10]() and visualized in the `ResilienceWidget` [src/components/DeckGLMap.ts:155-155]().

### Strategic Posture
An AI-deduced level of military readiness and theater tension, derived from real-time flight tracking, naval movements, and GDELT intelligence.
*   **Implementation**: Tracked via `fetchCachedTheaterPosture` [src/app/data-loader.ts:85-85]() and rendered in `StrategicPosturePanel` [src/app/panel-layout.ts:133-133]().

### Cascade Group
A set of related data sources where the failure of a primary source triggers a fallback or a "degraded" status in the system health monitor.
*   **Implementation**: Defined in the health service bootstrap keys [api/health.js:71-144]().

### Hotspot
A specific geographic coordinate associated with active geopolitical tension or conflict, often enriched with "breaking news" status.
*   **Code Pointer**: `INTEL_HOTSPOTS` configuration [src/components/DeckGLMap.ts:90-90]() and usage in `DeckGLMap` [src/components/DeckGLMap.ts:132-133]().

Sources: [src/app/data-loader.ts](), [api/health.js](), [src/app/panel-layout.ts](), [src/components/DeckGLMap.ts](), [server/worldmonitor/resilience/v1/_dimension-scorers.ts](), [src/locales/en.json]()

---

## Data & Processing Terms

### Sebuf (Service Buffer)
The internal name for the Protocol Buffer (Protobuf) schema and HTTP annotation system used to define API contracts between the client and edge functions.
*   **Implementation**: Handled by `build:sidecar-sebuf` [package.json:58-58]() and enforced by `lint:api-contract` [package.json:11-11]().

### Jaccard Similarity
The algorithm used by the `analysisWorker` to cluster news headlines. It measures the overlap between sets of tokens to group similar stories together.
*   **Threshold**: Typically set to `> 0.6` for story grouping.
*   **Code Pointer**: `analysisWorker` integration [src/app/data-loader.ts:51-51]().

### Bootstrap Hydration
The process of loading a large initial payload of data (Tiers 1-3) to populate the map and panels immediately upon application start.
*   **Implementation**: `fetchBootstrapData` and `getBootstrapHydrationState` [src/App.ts:89-90]().

Sources: [src/App.ts](), [package.json](), [src/app/data-loader.ts]()

---

## Visual & Interaction Space

### Map Engine Facade
The `MapContainer` component acts as a switcher between rendering engines based on device capability and user preference.

| Engine | Technology | Target |
| :--- | :--- | :--- |
| `GlobeMap` | Three.js / globe.gl | 3D Visualization [src/components/GlobeMap.ts:1-10]() |
| `DeckGLMap` | WebGL2 / deck.gl | High-performance 2D layers [src/components/DeckGLMap.ts:2-8]() |
| `MapComponent` | SVG / D3.js | Mobile / Low-power fallback [src/components/Map.ts:117-117]() |

### Semantic Colors
Standardized CSS variables used to represent severity, threat levels, and DEFCON states across the UI.
*   **Implementation**: Defined in `src/styles/main.css` [src/styles/main.css:82-119]().

Sources: [src/components/DeckGLMap.ts](), [src/components/Map.ts](), [src/styles/main.css](), [src/components/GlobeMap.ts]()

---

## Technical Mapping Diagrams

### Logic Flow: From Source to UI
This diagram maps the data flow from external entities to internal code managers and finally to UI components.

Title: Data Flow and Entity Mapping
```mermaid
graph TD
    subgraph "External Space"
        A["External APIs (GDELT, AIS, RSS)"]
        B["Relay Server [scripts/ais-relay.cjs]"]
    end

    subgraph "Code Entity Space (Manager Layer)"
        C["DataLoaderManager [src/app/data-loader.ts]"]
        D["RefreshScheduler [src/app/refresh-scheduler.ts]"]
        E["CountryIntelManager [src/app/country-intel.ts]"]
    end

    subgraph "UI Component Space"
        F["PanelLayoutManager [src/app/panel-layout.ts]"]
        G["MapContainer [src/components/MapContainer.ts]"]
        H["CIIPanel [src/components/CIIPanel.ts]"]
    end

    A -->|Fetch| C
    B -->|Snapshot| C
    C -->|Distribute| F
    C -->|Update Layers| G
    D -->|Trigger| C
    C -->|Aggregate| E
    E -->|Display| H
```
Sources: [src/app/data-loader.ts:105-105](), [src/app/refresh-scheduler.ts:103-103](), [src/app/country-intel.ts:98-98](), [src/app/panel-layout.ts:104-104](), [scripts/ais-relay.cjs:1-10]()

### System State: Bootstrap and Caching
This diagram bridges the natural language concept of "loading the app" to specific code functions and storage keys.

Title: Initialization and Persistence Mapping
```mermaid
graph LR
    subgraph "Lifecycle Stages"
        Start["App Initialization"]
        Hydrate["Bootstrap Hydration"]
        Ready["Live Monitoring"]
    end

    subgraph "Code Entities"
        AppInit["App Class [src/App.ts]"]
        BootSrv["bootstrap.js [api/bootstrap.js]"]
        CacheSrv["persistent-cache.ts [src/services/persistent-cache.ts]"]
    end

    subgraph "Storage Keys [src/config/index.ts]"
        SK_BOOT["STORAGE_KEYS.BOOTSTRAP_DATA"]
        SK_PANEL["STORAGE_KEYS.PANEL_LAYOUT"]
    end

    Start --> AppInit
    AppInit -->|calls| BootSrv
    BootSrv -->|checks| CacheSrv
    CacheSrv -->|reads/writes| SK_BOOT
    AppInit -->|restores| SK_PANEL
    BootSrv --> Hydrate
    Hydrate --> Ready
```
Sources: [src/App.ts:89-94](), [api/bootstrap.js:1-10](), [src/App.ts:9-18]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DEFCON** | Defense Readiness Condition levels (1-5) used for threat visualization. | [src/styles/main.css:99-105]() |
| **FIRMS** | Fire Information for Resource Management System (satellite fire data). | [src/app/data-loader.ts:83-83]() |
| **Ollama** | Local LLM runner supported for private summarization. | [src/App.ts:35-35]() |
| **PMTiles** | Cloud-optimized tile format used for vector basemaps. | [src/components/DeckGLMap.ts:11-12]() |
| **UCDP** | Uppsala Conflict Data Program; source for conflict event points. | [src/app/data-loader.ts:100-101]() |
| **MCP** | Model Context Protocol; used for connecting AI agents to data. | [src/App.ts:99-99]() |
| **Chokepoint** | Strategic maritime waterways (e.g., Suez, Hormuz) tracked for transit risk. | [src/components/DeckGLMap.ts:130-131]() |
| **Theater** | A specific geographic region of military focus (e.g., Taiwan Strait). | [src/app/data-loader.ts:84-85]() |

Sources: [src/styles/main.css](), [src/app/data-loader.ts](), [src/App.ts](), [src/components/DeckGLMap.ts](), [scripts/seed-forecasts.mjs]()