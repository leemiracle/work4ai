<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/seed-freshness-monitor.yml](.github/workflows/seed-freshness-monitor.yml)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [deploy/nginx/brotli-api-proxy.conf](deploy/nginx/brotli-api-proxy.conf)
- [docs/COMMUNITY-PROMOTION-GUIDE.md](docs/COMMUNITY-PROMOTION-GUIDE.md)
- [docs/Docs_To_Review/DOCUMENTATION.md](docs/Docs_To_Review/DOCUMENTATION.md)
- [docs/PRESS_KIT.md](docs/PRESS_KIT.md)
- [docs/ai-intelligence.mdx](docs/ai-intelligence.mdx)
- [docs/api-key-deployment.mdx](docs/api-key-deployment.mdx)
- [docs/architecture.mdx](docs/architecture.mdx)
- [docs/cors.mdx](docs/cors.mdx)
- [docs/desktop-app.mdx](docs/desktop-app.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/documentation.mdx](docs/documentation.mdx)
- [docs/features.mdx](docs/features.mdx)
- [docs/finance-data.mdx](docs/finance-data.mdx)
- [docs/geographic-convergence.mdx](docs/geographic-convergence.mdx)
- [docs/getting-started.mdx](docs/getting-started.mdx)
- [docs/hotspots.mdx](docs/hotspots.mdx)
- [docs/map-engine.mdx](docs/map-engine.mdx)
- [docs/maps-and-geocoding.mdx](docs/maps-and-geocoding.mdx)
- [docs/orbital-surveillance.mdx](docs/orbital-surveillance.mdx)
- [docs/overview.mdx](docs/overview.mdx)
- [docs/relay-parameters.mdx](docs/relay-parameters.mdx)
- [docs/solutions/integration-issues/railway-seeder-watch-paths-can-skip-deployments.md](docs/solutions/integration-issues/railway-seeder-watch-paths-can-skip-deployments.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/data/country-boundary-overrides.geojson](public/data/country-boundary-overrides.geojson)
- [public/textures/earth-blue-marble.jpg](public/textures/earth-blue-marble.jpg)
- [scripts/audit-railway-watch-paths.mjs](scripts/audit-railway-watch-paths.mjs)
- [scripts/check-seed-freshness.mjs](scripts/check-seed-freshness.mjs)
- [scripts/fetch-country-boundary-overrides.mjs](scripts/fetch-country-boundary-overrides.mjs)
- [settings.html](settings.html)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/sidecar/local-api-server.mjs](src-tauri/sidecar/local-api-server.mjs)
- [src-tauri/sidecar/local-api-server.test.mjs](src-tauri/sidecar/local-api-server.test.mjs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/App.ts](src/App.ts)
- [src/app/event-handlers.ts](src/app/event-handlers.ts)
- [src/app/panel-layout.ts](src/app/panel-layout.ts)
- [src/app/search-manager.ts](src/app/search-manager.ts)
- [src/components/DeckGLMap.ts](src/components/DeckGLMap.ts)
- [src/components/GlobeMap.ts](src/components/GlobeMap.ts)
- [src/components/Map.ts](src/components/Map.ts)
- [src/components/MapContainer.ts](src/components/MapContainer.ts)
- [src/components/MapPopup.ts](src/components/MapPopup.ts)
- [src/components/RuntimeConfigPanel.ts](src/components/RuntimeConfigPanel.ts)
- [src/components/SearchModal.ts](src/components/SearchModal.ts)
- [src/components/UnifiedSettings.ts](src/components/UnifiedSettings.ts)
- [src/components/index.ts](src/components/index.ts)
- [src/config/commands.ts](src/config/commands.ts)
- [src/config/panels.ts](src/config/panels.ts)
- [src/config/variants/base.ts](src/config/variants/base.ts)
- [src/services/globe-render-settings.ts](src/services/globe-render-settings.ts)
- [src/services/index.ts](src/services/index.ts)
- [src/services/runtime-config.ts](src/services/runtime-config.ts)
- [src/services/runtime.ts](src/services/runtime.ts)
- [src/settings-main.ts](src/settings-main.ts)
- [src/styles/main.css](src/styles/main.css)
- [src/styles/settings-window.css](src/styles/settings-window.css)
- [src/types/index.ts](src/types/index.ts)
- [tests/docker-sidecar-auth-config.test.mjs](tests/docker-sidecar-auth-config.test.mjs)
- [tests/docs-signal-alignment.test.mts](tests/docs-signal-alignment.test.mts)
- [tests/railway-watch-path-audit.test.mjs](tests/railway-watch-path-audit.test.mjs)
- [tests/search-mobile-first-paint.test.mts](tests/search-mobile-first-paint.test.mts)
- [tests/seed-freshness-monitor.test.mjs](tests/seed-freshness-monitor.test.mjs)

</details>



## Purpose and Scope

World Monitor is a real-time global intelligence dashboard that aggregates data from **500+ curated news feeds** across 15 categories, performing multi-signal analysis to present unified situational awareness [README.md:5-53](). The system utilizes an interactive map with **56 toggleable data layers** and 60+ specialized panels [README.md:54](). It serves **6 distinct variants** from a single codebase: world, tech, finance, commodity, happy, and energy [README.md:18-23]().

**Architecture Philosophy:**
The system follows a **thick-client architecture** where data processing, clustering, and intelligence scoring occur in the browser to minimize backend dependency. It utilizes a three-tier model:
1.  **Client Layer:** A TypeScript SPA built with Vite, supporting dual-runtimes (Web/PWA and Tauri Desktop) [package.json:57-59]().
2.  **Edge Layer:** Vercel Edge Functions for API proxying and secret injection, including 50+ service endpoints [package.json:27]().
3.  **Relay Layer:** Dedicated Node.js relay servers for WebSocket streams (AIS maritime data), Telegram polling, and notification delivery [src/App.ts:25-31]().

**Key Features:**
-   **Dual Map Engine:** Automatic selection between `DeckGLMap` (WebGL2) for high-performance desktop rendering and a D3/SVG-based `MapComponent` for mobile/low-power devices [src/components/DeckGLMap.ts:1-5]().
-   **Intelligence Analysis:** Real-time calculation of the **Country Instability Index (CII)** and **Country Resilience Index (CRI)** [src/App.ts:98-100]().
-   **AI Integration:** A 4-tier LLM fallback chain and browser-side embeddings using `Transformers.js` via `mlWorker` [src/App.ts:34-35]().
-   **Multi-Language:** Support for 25 languages with lazy-loaded translation bundles and RTL support [README.md:61](), [src/styles/main.css:1-3]().

**Sources:** [README.md:1-65](), [src/App.ts:1-135](), [src/components/DeckGLMap.ts:1-10](), [src/styles/main.css:1-71]()

## Variant System

World Monitor serves multiple distinct products from a single codebase using build-time configuration (`VITE_VARIANT`) and runtime detection [package.json:60-65]().

### Variant Architecture

```mermaid
graph TB
    subgraph "Build Time Configuration [package.json]"
        EnvVar["VITE_VARIANT\nEnvironment Variable"]
        EnvVar --> FullBuild["full"]
        EnvVar --> TechBuild["tech"]
        EnvVar --> FinBuild["finance"]
        EnvVar --> HappyBuild["happy"]
    end
    
    subgraph "Code Entity Space [src/config/panels.ts]"
        FullCfg["FULL_PANELS\nsrc/config/panels.ts:24-100"]
        TechCfg["TECH_PANELS\nsrc/config/panels.ts:101-150"]
        FinCfg["FINANCE_PANELS\nsrc/config/panels.ts:151-200"]
    end
    
    FullBuild --> FullCfg
    TechBuild --> TechCfg
    FinBuild --> FinCfg

    subgraph "Runtime Behavior"
        Panels["DEFAULT_PANELS\nsrc/config/index.ts"]
        Layers["DEFAULT_MAP_LAYERS\nsrc/config/index.ts"]
        Feeds["FEEDS\nsrc/config/feeds.ts"]
    end

    FullCfg --> Panels
    TechCfg --> Layers
    FinCfg --> Feeds
```

### Variant Profiles

| Variant | Focus | Key Panels | Key Map Layers |
| :--- | :--- | :--- | :--- |
| **Full** | Geopolitics | `StrategicPosturePanel`, `CIIPanel` | `conflicts`, `bases`, `military` |
| **Tech** | Technology | `ServiceStatusPanel`, `TechEventsPanel` | `datacenters`, `startupHubs` |
| **Finance** | Markets | `MacroSignalsPanel`, `MarketPanel` | `stockExchanges`, `centralBanks` |
| **Commodity** | Resources | `CommoditiesPanel`, `EnergyComplexPanel` | `miningSites`, `ports` |
| **Energy** | Infrastructure | `EnergyCrisisPanel`, `PipelineStatusPanel` | `pipelines`, `nuclear` |

**Sources:** [src/config/panels.ts:1-200](), [package.json:33-38](), [src/app/panel-layout.ts:26-38]()

## System Architecture

The application implements a **manager-orchestrator pattern** with the `App` class as the root orchestrator [src/App.ts:88-107]().

### High-Level Data Flow

```mermaid
graph TD
    subgraph "Data Sources"
        RSS["RSS Feeds"]
        AIS["AIS Maritime (WS)"]
        Av["Aviation (Wingbits)"]
        Conf["Conflict (UCDP/ACLED)"]
    end

    subgraph "Backend Services"
        Edge["Edge Functions\n(Vercel)"]
        Relay["Relay Server\n(Railway)"]
    end

    subgraph "Client Orchestrator [src/App.ts]"
        DLM["DataLoaderManager\nsrc/app/data-loader.ts"]
        PLM["PanelLayoutManager\nsrc/app/panel-layout.ts"]
        EHM["EventHandlerManager\nsrc/app/event-handlers.ts"]
    end

    subgraph "Processing Logic"
        MLW["mlWorker\nsrc/services/ml-worker.ts"]
        CII["CountryIntelManager\nsrc/app/country-intel.ts"]
    end

    subgraph "UI Rendering"
        Map["MapContainer.ts"]
        Panels["Panel.ts Base Class"]
    end

    RSS --> Edge --> DLM
    AIS --> Relay --> DLM
    Av --> DLM
    Conf --> DLM

    DLM --> MLW
    DLM --> CII
    
    CII --> Map
    MLW --> Panels
    EHM --> DLM
```

### Core Code Entities

| Entity | File Path | Responsibility |
| :--- | :--- | :--- |
| **Root Orchestrator** | [src/App.ts]() | Lifecycle management, manager instantiation, and global state coordination [src/App.ts:1-150](). |
| **Data Loader** | [src/app/data-loader.ts]() | Orchestrates parallel fetching, circuit breakers, and data freshness tracking. |
| **Panel Layout** | [src/app/panel-layout.ts]() | Manages grid layout, panel lifecycle, and premium gating via `WEB_PREMIUM_PANELS` [src/app/panel-layout.ts:107-119](). |
| **Event Handlers** | [src/app/event-handlers.ts]() | Global event listeners, settings management, and UI state synchronization [src/app/event-handlers.ts:204-210](). |
| **Map Facade** | [src/components/MapContainer.ts]() | High-level facade for switching between `DeckGLMap`, `MapComponent`, and `GlobeMap`. |
| **Desktop Backend** | [src-tauri/src/main.rs]() | Native OS integration, IPC command handling, and window management. |

**Sources:** [src/App.ts:88-107](), [src/app/panel-layout.ts:1-150](), [src/app/event-handlers.ts:1-210]()

## Desktop vs Web Runtime

World Monitor supports two distinct runtimes from the same source, detected via `isDesktopRuntime` [src/App.ts:77]().

### Runtime Differences

| Feature | Web Runtime (PWA) | Desktop Runtime (Tauri) |
| :--- | :--- | :--- |
| **API Layer** | Vercel Edge Functions | `local-api-server.mjs` (Sidecar) [src-tauri/tauri.conf.json:56]() |
| **Secret Management** | `localStorage` | OS Keychain / `runtime-config` [src/config/panels.ts:4-6]() |
| **AI Integration** | Cloud APIs (Groq/OpenRouter) | Local LLM (Ollama/LM Studio) [README.md:58]() |
| **Persistence** | IndexedDB / Cache API | `PersistentCache` on disk [src/App.ts:96]() |

### Desktop Sidecar Architecture

```mermaid
graph LR
    subgraph "Tauri Process (Rust) [src-tauri/src/main.rs]"
        Main["main.rs"]
        IPC["IPC Commands"]
    end

    subgraph "Sidecar (Node.js) [src-tauri/sidecar/]"
        Server["local-api-server.mjs"]
        Auth["Secret Validation"]
    end

    subgraph "Frontend (TS) [src/services/runtime.ts]"
        Fetch["installRuntimeFetchPatch()"]
    end

    Fetch --> IPC
    IPC --> Main
    Main --> Server
    Server --> External["External APIs"]
```

**Sources:** [src/App.ts:77](), [src-tauri/tauri.conf.json:1-79](), [src/config/panels.ts:1-10](), [src/services/runtime.ts:1-50]()

## Key Implementation Details

### Intelligence & Resilience Scoring
The system calculates the **Country Instability Index (CII)** to track stress signals [src/App.ts:36]() and the **Country Resilience Index (CRI)** using a 6-domain/20-dimension model [src/components/DeckGLMap.ts:148-154]().

### Map Rendering & Popups
The map system supports 56+ layers defined in `map-layer-definitions.ts`. `DeckGLMap` uses WebGL for performance [src/components/DeckGLMap.ts:1-10](), while `MapPopup.ts` provides a unified interface for over 40 distinct marker types, including `conflict`, `militaryFlight`, and `ais` [src/components/MapPopup.ts:89-164]().

### Real-Time Streaming
Maritime data is handled via an AIS stream initiated in the `App` lifecycle [src/App.ts:26](). The `DataLoaderManager` manages the `upstreamQueue` to handle backpressure for real-time WebSocket data.

**Sources:** [src/App.ts:26-100](), [src/components/DeckGLMap.ts:1-160](), [src/components/MapPopup.ts:1-180]()

---

